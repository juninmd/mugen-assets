import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import move_index  # noqa: E402


def run_main(argv, root):
    with contextlib.redirect_stdout(io.StringIO()):
        return move_index.main(argv, root)

CATALOG_ITEM = {
    "kind": "umf",
    "name": "Hero_UMF",
    "pack": "Pack Teste",
    "preview": "previews/umf/Hero_UMF.png",
    "zip": "umf/Hero_UMF.zip",
    "title": "Herói",
}


def write_json(root, name, data):
    with open(os.path.join(root, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False)


def repo(root, cards=None, catalog=None):
    cards = cards if cards is not None else {
        "Hero_UMF": {
            "moves": [
                {"n": "Bola", "i": "~D, DF, F, x", "k": "special", "d": 12.5, "c": 300},
                {"n": "Jab", "i": "x", "k": "normal", "d": 5},
            ]
        }
    }
    catalog = catalog if catalog is not None else [dict(CATALOG_ITEM)]
    write_json(root, "cards.json", cards)
    write_json(root, "catalog.json", catalog)


class MoveIndex(unittest.TestCase):
    def test_numpad_converts_real_commands(self):
        cases = {
            "~D, DF, F, x": "~236x",
            "~D, DB, B, D, DF, F, x+y": "~214236x+y",
            "B+x": "4+x",
            "~40$B, F, y": "~40$4, 6y",
            "U, UF, F": "896",
            "x+a": "x+a",
            "": "",
        }
        for command, expected in cases.items():
            with self.subTest(command=command):
                self.assertEqual(move_index.numpad(command), expected)

    def test_numpad_rejects_invalid_token(self):
        with self.assertRaises(ValueError):
            move_index.numpad("~D, Q, x")

    def test_plain_normalizes_accents_case_and_separators(self):
        self.assertEqual(move_index.plain("Caburé_UMF"), "cabure umf")
        self.assertEqual(move_index.plain("FAST-Kick"), "fast kick")

    def test_build_joins_cards_and_catalog_and_fills_fields(self):
        cards = {
            "Hero_UMF": {
                "moves": [
                    {"n": "Bola", "i": "~D, DF, F, x", "k": "special", "d": 12.5, "c": 300},
                    {"n": "Jab", "i": "x", "k": "normal", "d": 5},
                ]
            },
            "NoCatalog_UMF": {"moves": [{"n": "Ghost", "i": "x", "k": "normal", "d": 1}]},
        }
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards)
            index, errors = move_index.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(index["totals"]["fighters"], 1)
        self.assertEqual(index["totals"]["moves"], 2)
        bola = next(move for move in index["moves"] if move["n"] == "Bola")
        self.assertEqual(bola["f"], "Hero_UMF")
        self.assertEqual(bola["p"], "~236x")
        self.assertEqual(bola["c"], 300)
        self.assertEqual(bola["pack"], "Pack Teste")
        self.assertEqual(bola["preview"], "previews/umf/Hero_UMF.png")
        self.assertEqual(bola["zip"], "umf/Hero_UMF.zip")
        self.assertEqual(bola["t"], "hero umf bola ~d df f x ~236x pack teste")
        jab = next(move for move in index["moves"] if move["n"] == "Jab")
        self.assertEqual(jab["c"], 0)

    def test_commands_and_totals_match_entries(self):
        cards = {
            "Hero_UMF": {
                "moves": [
                    {"n": "A", "i": "~D, DF, F, x", "k": "special", "d": 1},
                    {"n": "B", "i": "~D, DF, F, x", "k": "special", "d": 2},
                    {"n": "C", "i": "F, D, DF, y", "k": "special", "d": 3},
                    {"n": "D", "i": "x", "k": "normal", "d": 4},
                    {"n": "E", "i": "B, F, x", "k": "normal", "d": 5},
                    {"n": "F", "i": "", "k": "super", "d": 0},
                ]
            }
        }
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards)
            index, errors = move_index.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(index["commands"], [
            {"p": "~236x", "n": 2},
            {"p": "", "n": 1},
            {"p": "46x", "n": 1},
            {"p": "623y", "n": 1},
            {"p": "x", "n": 1},
        ])
        self.assertEqual(index["totals"], {
            "fighters": 1,
            "moves": 6,
            "numpadCommands": 5,
            "kinds": {"movement": 0, "normal": 2, "special": 3, "super": 1},
        })
        self.assertEqual(sum(item["n"] for item in index["commands"]), index["totals"]["moves"])
        self.assertEqual(sum(index["totals"]["kinds"].values()), index["totals"]["moves"])

    def test_build_rejects_unsafe_paths_and_unknown_kind(self):
        bad_catalogs = [
            dict(CATALOG_ITEM, preview="javascript:alert(1)"),
            dict(CATALOG_ITEM, preview="previews/umf/../evil.png"),
            dict(CATALOG_ITEM, zip="../Hero_UMF.zip"),
        ]
        for catalog_item in bad_catalogs:
            with self.subTest(catalog=catalog_item), tempfile.TemporaryDirectory() as root:
                repo(root, catalog=[catalog_item])
                index, errors = move_index.build(root)
                self.assertTrue(errors)
                self.assertEqual(index["moves"], [])
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards={"Hero_UMF": {"moves": [{"n": "X", "i": "x", "k": "ultimate", "d": 1}]}})
            index, errors = move_index.build(root)
        self.assertTrue(errors)
        self.assertIn("unknown kind", errors[0])
        self.assertEqual(index["moves"], [])

    def test_main_write_then_check_passes_and_stale_fails_without_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            self.assertEqual(run_main([], root), 0)
            self.assertEqual(run_main(["--check"], root), 0)
            path = os.path.join(root, "move-index.json")
            before = move_index.read_text(path)
            write_json(root, "cards.json", {
                "Hero_UMF": {"moves": [{"n": "Bola", "i": "~D, DF, F, x", "k": "special", "d": 999}]}
            })
            self.assertEqual(run_main(["--check"], root), 1)
            self.assertEqual(move_index.read_text(path), before)

    def test_check_fails_when_move_index_is_missing(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            self.assertEqual(run_main(["--check"], root), 1)
            self.assertFalse(os.path.exists(os.path.join(root, "move-index.json")))

    def test_output_is_deterministic_utf8_lf_indent_and_sorted(self):
        cards = {
            "Owl_UMF": {
                "moves": [{"n": "Caburé", "i": "x", "k": "normal", "d": 10}],
            }
        }
        catalog = [dict(CATALOG_ITEM, name="Owl_UMF", preview="previews/umf/Owl_UMF.png", zip="umf/Owl_UMF.zip")]
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=cards, catalog=catalog)
            self.assertEqual(run_main([], root), 0)
            path = os.path.join(root, "move-index.json")
            first = move_index.read_text(path)
            self.assertEqual(run_main([], root), 0)
            second = move_index.read_text(path)
        self.assertEqual(first, second)
        self.assertIn("Caburé", first)
        self.assertNotIn("\\u00e9", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))
        self.assertIn('\n "commands": [\n', first)
        self.assertLess(first.index('"commands"'), first.index('"moves"'))
        self.assertLess(first.index('"moves"'), first.index('"totals"'))
        self.assertLess(first.index('"totals"'), first.index('"version"'))


if __name__ == "__main__":
    unittest.main()
