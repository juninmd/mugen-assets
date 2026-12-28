import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roster_ranking  # noqa: E402


def run_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = roster_ranking.main(argv, root)
    return code, out.getvalue()


CATALOG_ITEM = {
    "kind": "umf",
    "name": "Hero_UMF",
    "pack": "Pack Teste",
    "preview": "previews/umf/Hero_UMF.png",
    "zip": "umf/Hero_UMF.zip",
    "bytes": 12345,
    "title": "Herói",
}

HERO_CARD = {
    "series": "Série Teste",
    "element": "Fogo",
    "signature": "Bola",
    "color": "#ff0000",
    "speed": 1.2,
    "stats": {
        "life": 1000,
        "attack": 110,
        "defense": 95,
        "walk": [4.5, 3.0],
        "run": [8.0, 5.0],
        "jump": [-9.2, -2.6],
        "airJumps": 2,
        "airDashes": 1,
        "meterRegen": 0.5,
        "power": 3000,
    },
    "forms": [{"n": "Form 1"}, {"n": "Form 2"}],
    "moves": [
        {"n": "Bola", "i": "~D, DF, F, x", "k": "special", "d": 12.5},
        {"n": "Jab", "i": "x", "k": "normal", "d": 5},
        {"n": "Ultra", "i": "~D, DB, B, x+y", "k": "super", "d": 40.25},
    ],
}


def catalog_item(name, **overrides):
    item = dict(CATALOG_ITEM, name=name, preview=f"previews/umf/{name}.png", zip=f"umf/{name}.zip")
    item.update(overrides)
    return item


def write_json(root, name, data):
    with open(os.path.join(root, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False)


def repo(root, cards=None, catalog=None):
    cards = cards if cards is not None else {"Hero_UMF": dict(HERO_CARD)}
    catalog = catalog if catalog is not None else [dict(CATALOG_ITEM)]
    write_json(root, "cards.json", cards)
    write_json(root, "catalog.json", catalog)


class RosterRanking(unittest.TestCase):
    def test_build_joins_cards_and_umf_catalog_entries(self):
        cards = {
            "Hero_UMF": dict(HERO_CARD),
            "NoCatalog_UMF": {"moves": [{"n": "Ghost", "i": "x", "k": "normal", "d": 1}]},
            "Other_UMF": {"moves": []},
        }
        catalog = [
            dict(CATALOG_ITEM),
            catalog_item("Other_UMF", kind="char"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards, catalog=catalog)
            roster, errors = roster_ranking.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(roster["totals"]["fighters"], 1)
        self.assertEqual([fighter["f"] for fighter in roster["fighters"]], ["Hero_UMF"])

    def test_fighter_metrics_are_derived_from_card_and_moves(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            roster, errors = roster_ranking.build(root)
        self.assertEqual(errors, [])
        fighter = roster["fighters"][0]
        self.assertEqual(fighter["f"], "Hero_UMF")
        self.assertEqual(fighter["n"], "Hero")
        self.assertEqual(fighter["s"], "Série Teste")
        self.assertEqual(fighter["e"], "Fogo")
        self.assertEqual(fighter["sig"], "Bola")
        self.assertEqual(fighter["color"], "#ff0000")
        self.assertEqual(fighter["preview"], "previews/umf/Hero_UMF.png")
        self.assertEqual(fighter["zip"], "umf/Hero_UMF.zip")
        self.assertEqual(fighter["pack"], "Pack Teste")
        self.assertEqual(fighter["bytes"], 12345)
        self.assertEqual(fighter["life"], 1000)
        self.assertEqual(fighter["atk"], 110)
        self.assertEqual(fighter["def"], 95)
        self.assertEqual(fighter["walk"], 4.5)
        self.assertEqual(fighter["run"], 8.0)
        self.assertEqual(fighter["jump"], -9.2)
        self.assertEqual(fighter["airJumps"], 2)
        self.assertEqual(fighter["airDashes"], 1)
        self.assertEqual(fighter["meterRegen"], 0.5)
        self.assertEqual(fighter["power"], 3000)
        self.assertEqual(fighter["speed"], 1.2)
        self.assertEqual(fighter["forms"], 2)
        self.assertEqual(fighter["moves"], 3)
        self.assertEqual(fighter["kinds"], {"normal": 1, "special": 1, "super": 1, "movement": 0})
        self.assertEqual(fighter["damage"], 57.75)
        self.assertEqual(fighter["maxHit"], 40.25)
        self.assertEqual(fighter["topSuper"], {"i": "~D, DB, B, x+y", "n": "Ultra", "d": 40.25})
        self.assertEqual(fighter["t"], "hero umf hero serie teste fogo bola pack teste")

    def test_null_speed_partial_stats_and_empty_moves_are_graceful(self):
        cards = {
            "Hero_UMF": {
                "speed": None,
                "stats": {"life": 900, "walk": [], "run": None, "jump": []},
                "moves": [],
            },
            "Sparse_UMF": {},
        }
        catalog = [dict(CATALOG_ITEM), catalog_item("Sparse_UMF")]
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards, catalog=catalog)
            roster, errors = roster_ranking.build(root)
        self.assertEqual(errors, [])
        hero = next(fighter for fighter in roster["fighters"] if fighter["f"] == "Hero_UMF")
        self.assertIsNone(hero["speed"])
        self.assertEqual(hero["life"], 900)
        for key in ("atk", "def", "walk", "run", "jump", "airJumps", "airDashes", "meterRegen", "power"):
            self.assertIsNone(hero[key], key)
        self.assertEqual(hero["forms"], 0)
        self.assertEqual(hero["moves"], 0)
        self.assertEqual(hero["kinds"], {"normal": 0, "special": 0, "super": 0, "movement": 0})
        self.assertEqual(hero["damage"], 0)
        self.assertEqual(hero["maxHit"], 0)
        self.assertIsNone(hero["topSuper"])
        sparse = next(fighter for fighter in roster["fighters"] if fighter["f"] == "Sparse_UMF")
        self.assertIsNone(sparse["life"])
        self.assertIsNone(sparse["speed"])
        self.assertEqual(roster["totals"]["max"]["life"], 900)
        self.assertEqual(roster["totals"]["max"]["damage"], 0)

    def test_plain_normalizes_accents_case_and_separators(self):
        self.assertEqual(roster_ranking.plain("Caburé_UMF"), "cabure umf")
        self.assertEqual(roster_ranking.plain("FAST-Kick"), "fast kick")

    def test_build_rejects_unsafe_paths_unknown_kind_and_bad_shapes(self):
        bad_catalogs = [
            dict(CATALOG_ITEM, preview="javascript:alert(1)"),
            dict(CATALOG_ITEM, preview="previews/umf/../evil.png"),
            dict(CATALOG_ITEM, zip="../Hero_UMF.zip"),
        ]
        for bad_item in bad_catalogs:
            with self.subTest(catalog=bad_item), tempfile.TemporaryDirectory() as root:
                repo(root, catalog=[bad_item])
                roster, errors = roster_ranking.build(root)
                self.assertTrue(errors)
                self.assertEqual(roster["fighters"], [])
        with tempfile.TemporaryDirectory() as root:
            cards = {"../Evil_UMF": {"moves": []}}
            catalog = [catalog_item("../Evil_UMF")]
            repo(root, cards=cards, catalog=catalog)
            roster, errors = roster_ranking.build(root)
            self.assertTrue(any("unsafe fighter name" in error for error in errors))
            self.assertEqual(roster["fighters"], [])
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards={"Hero_UMF": {"moves": [{"n": "X", "i": "x", "k": "ultimate", "d": 1}]}})
            roster, errors = roster_ranking.build(root)
        self.assertTrue(errors)
        self.assertIn("unknown kind", errors[0])
        self.assertEqual(roster["totals"]["moves"], 0)
        bad_shapes = [
            ({"Hero_UMF": "not-an-object"}, "bad card", 0),
            ({"Hero_UMF": {"moves": "not-a-list"}}, "bad moves", 0),
            ({"Hero_UMF": {"moves": ["not-an-object"]}}, "bad move", 1),
        ]
        for cards, message, expected_fighters in bad_shapes:
            with self.subTest(cards=cards), tempfile.TemporaryDirectory() as root:
                repo(root, cards=cards)
                roster, errors = roster_ranking.build(root)
                self.assertTrue(errors)
                self.assertIn(message, errors[0])
                self.assertEqual(len(roster["fighters"]), expected_fighters)
                self.assertEqual(roster["totals"]["moves"], 0)

    def test_totals_max_and_move_sum_are_consistent(self):
        cards = {
            "Alpha_UMF": {
                "series": "Alfa",
                "element": "Fogo",
                "stats": {"life": 1000, "attack": 120, "defense": 80, "walk": [5.0, 2], "run": [9, 4]},
                "forms": [{"n": "A"}, {"n": "B"}],
                "moves": [
                    {"n": "Jab", "i": "x", "k": "normal", "d": 10},
                    {"n": "Kick", "i": "y", "k": "normal", "d": 15.5},
                ],
            },
            "Beta_UMF": {
                "series": "Beta",
                "element": None,
                "stats": {"life": 900, "attack": 140, "defense": 90, "run": [10.5], "walk": None},
                "forms": [{"n": "C"}],
                "moves": [
                    {"n": "Boom", "i": "~D, DF, F, x", "k": "super", "d": 33.33},
                    {"n": "Dash", "i": "", "k": "movement", "d": 1},
                ],
            },
        }
        catalog = [dict(CATALOG_ITEM), catalog_item("Alpha_UMF"), catalog_item("Beta_UMF")]
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards, catalog=catalog)
            roster, errors = roster_ranking.build(root)
        self.assertEqual(errors, [])
        totals = roster["totals"]
        self.assertEqual(totals["fighters"], 2)
        self.assertEqual(totals["moves"], 4)
        self.assertEqual(totals["moves"], sum(fighter["moves"] for fighter in roster["fighters"]))
        self.assertEqual(totals["series"], 2)
        self.assertEqual(totals["elements"], 1)
        self.assertEqual(roster["series"], ["Alfa", "Beta"])
        self.assertEqual(roster["elements"], ["Fogo"])
        self.assertEqual(totals["max"], {
            "life": 1000,
            "atk": 140,
            "def": 90,
            "walk": 5.0,
            "run": 10.5,
            "damage": 34.33,
            "moves": 2,
            "forms": 2,
        })
        for fighter in roster["fighters"]:
            self.assertEqual(sum(fighter["kinds"].values()), fighter["moves"])

    def test_main_write_then_check_passes_and_stale_fails_without_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            path = os.path.join(root, "roster-ranking.json")
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date", out)
            self.assertFalse(os.path.exists(path))
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("wrote roster-ranking.json", out)
            self.assertIn("roster-ranking: OK (1 fighters, 3 moves, 1 series)", out)
            self.assertTrue(os.path.exists(path))
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 0)
            self.assertNotIn("out of date", out)
            before = roster_ranking.read_text(path)
            write_json(root, "cards.json", {
                "Hero_UMF": dict(HERO_CARD, moves=[{"n": "Bola", "i": "x", "k": "special", "d": 999}])
            })
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date: roster-ranking.json", out)
            self.assertEqual(roster_ranking.read_text(path), before)
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("wrote roster-ranking.json", out)
            self.assertIn("roster-ranking: OK (1 fighters, 1 moves, 1 series)", out)
            self.assertNotEqual(roster_ranking.read_text(path), before)

    def test_output_is_deterministic_utf8_lf_indent_and_sorted(self):
        cards = {
            "Owl_UMF": {
                "series": "Coração",
                "signature": "Caburé",
                "moves": [{"n": "Caburé", "i": "x", "k": "normal", "d": 10}],
            }
        }
        catalog = [catalog_item("Owl_UMF")]
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards, catalog=catalog)
            self.assertEqual(run_main([], root)[0], 0)
            path = os.path.join(root, "roster-ranking.json")
            first = roster_ranking.read_text(path)
            self.assertEqual(run_main([], root)[0], 0)
            second = roster_ranking.read_text(path)
        self.assertEqual(first, second)
        self.assertIn("Caburé", first)
        self.assertIn("Coração", first)
        self.assertNotIn("\\u00e9", first)
        self.assertNotIn("\\u00e7", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))
        self.assertIn('\n "fighters": [\n', first)
        self.assertLess(first.index('"elements"'), first.index('"fighters"'))
        self.assertLess(first.index('"fighters"'), first.index('"series"'))
        self.assertLess(first.index('"series"'), first.index('"totals"'))
        self.assertLess(first.index('"totals"'), first.index('"version"'))

    def test_readable_name_strips_umf_suffix_and_underscores(self):
        cards = {"Goku_SSJ4_UMF": {"moves": []}}
        catalog = [catalog_item("Goku_SSJ4_UMF")]
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards, catalog=catalog)
            roster, errors = roster_ranking.build(root)
        self.assertEqual(errors, [])
        fighter = roster["fighters"][0]
        self.assertEqual(fighter["n"], "Goku SSJ4")
        self.assertTrue(fighter["t"].startswith("goku ssj4 umf goku ssj4"))

    def test_missing_corrupt_or_wrong_shape_files_return_errors_and_empty_structure(self):
        with tempfile.TemporaryDirectory() as root:
            roster, errors = roster_ranking.build(root)
            self.assertTrue(errors)
            self.assertEqual(roster["fighters"], [])
            self.assertEqual(roster["totals"]["fighters"], 0)
        with tempfile.TemporaryDirectory() as root:
            with open(os.path.join(root, "cards.json"), "w", encoding="utf-8") as f:
                f.write("{")
            write_json(root, "catalog.json", [dict(CATALOG_ITEM)])
            roster, errors = roster_ranking.build(root)
            self.assertTrue(any("bad cards.json" in error for error in errors))
            self.assertEqual(roster["fighters"], [])
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            write_json(root, "cards.json", [])
            roster, errors = roster_ranking.build(root)
            self.assertIn("bad cards.json: expected an object", errors)
            self.assertEqual(roster["fighters"], [])
            write_json(root, "cards.json", {})
            write_json(root, "catalog.json", {})
            roster, errors = roster_ranking.build(root)
            self.assertIn("bad catalog.json: expected a list", errors)
            self.assertEqual(roster["fighters"], [])


if __name__ == "__main__":
    unittest.main()
