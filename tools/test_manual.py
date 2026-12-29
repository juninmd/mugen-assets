import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import manual  # noqa: E402
import move_index  # noqa: E402


def run_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = manual.main(argv, root)
    return code, out.getvalue()


CATALOG_ITEM = {
    "kind": "umf",
    "name": "Hero_UMF",
    "pack": "Pack Teste",
    "preview": "previews/umf/Hero_UMF.png",
    "zip": "umf/Hero_UMF.zip",
    "title": "Herói",
}

LEXICON = """\
hud_elements = ["fire", "water"]

[passive.fury]
[passive.fury.rage]
maxMultiplier = 1.8
startRatio = 0.6
exponent = 1.4

[style]
ki = ["Ki and martial arts", "Ki e artes marciais", "Ki y artes marciales"]

[team]
none = ["Fights alone", "Luta sozinho|Luta sozinha", "Lucha en solitario"]

[nation.jp]
people = ["Japanese", "Japonês|Japonesa", "Japonés|Japonesa"]
land = ["Japan", "Japão", "Japón"]
"""

LEVELS = """\
Hero = { level = 120, gain = 2.5, script = 2.0, super = 800, budget = "zoner" }
"""

SPEC = """\
name = "Hero"
series = "Série Teste"
nation = "jp"
team = "none"
style = "ki"
passive = "fury"
feminine = true
"""


def write_json(root, name, data):
    with open(os.path.join(root, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False)


def write_text(root, name, text):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def base_moves():
    preview, zip_path = CATALOG_ITEM["preview"], CATALOG_ITEM["zip"]
    return [
        {"f": "Hero_UMF", "n": "Bola", "i": "~D, DF, F, x", "p": "~236x", "k": "special",
         "d": 12.5, "c": 300, "preview": preview, "zip": zip_path},
        {"f": "Hero_UMF", "n": "Bola 2", "i": "~D, DF, F, x", "p": "~236x", "k": "special",
         "d": 20, "c": 0, "preview": preview, "zip": zip_path},
        {"f": "Hero_UMF", "n": "Jab", "i": "x", "p": "x", "k": "normal",
         "d": 5, "c": 0, "preview": preview, "zip": zip_path},
        {"f": "Hero_UMF", "n": "Ultra", "i": "~D, DB, B, D, DF, F, x+y", "p": "~214236x+y", "k": "super",
         "d": 40.25, "c": 1000, "preview": preview, "zip": zip_path},
        {"f": "Hero_UMF", "n": "Dash", "i": "", "p": "", "k": "movement",
         "d": 0, "c": 0, "preview": preview, "zip": zip_path},
    ]


def repo(root, cards=None, catalog=None, moves=None, roster=None, lexicon=LEXICON,
         levels=LEVELS, spec=SPEC):
    cards = cards if cards is not None else {
        "Hero_UMF": {
            "series": "Série Teste",
            "element": "fire",
            "color": "#ff0000",
            "stats": {"attack": 120, "life": 1000},
            "moves": [],
            "forms": [],
        }
    }
    catalog = catalog if catalog is not None else [dict(CATALOG_ITEM)]
    moves = moves if moves is not None else base_moves()
    roster = roster if roster is not None else {
        "elements": ["fire", "water"],
        "fighters": [{
            "f": "Hero_UMF",
            "e": "fire",
            "color": "#ff0000",
            "preview": CATALOG_ITEM["preview"],
            "zip": CATALOG_ITEM["zip"],
        }],
    }
    write_json(root, "cards.json", cards)
    write_json(root, "catalog.json", catalog)
    write_json(root, "move-index.json", {
        "version": 1,
        "totals": {"fighters": 1, "moves": len(moves), "numpadCommands": len({m["p"] for m in moves})},
        "commands": [{"p": p, "n": sum(1 for m in moves if m["p"] == p)} for p in sorted({m["p"] for m in moves})],
        "moves": moves,
    })
    write_json(root, "roster-ranking.json", roster)
    write_text(root, os.path.join("tools", "native", "lexicon.toml"), lexicon)
    write_text(root, os.path.join("tools", "levels.toml"), levels)
    write_text(root, os.path.join("tools", "native", "specs", "Hero.toml"), spec)


class Manual(unittest.TestCase):
    def test_build_aggregates_real_manual_sections(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            data, errors = manual.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["generated_by"], "tools/manual.py")
        self.assertEqual(data["version"], 1)
        self.assertEqual(data["totals"], {
            "commands": 4, "moves": 5, "kinds": 4, "elements": 2,
            "passives": 1, "archetypes": 7, "levels": 1,
            "styles": 1, "teams": 1, "nations": 1, "glossaryTerms": 3,
        })
        self.assertEqual(data["notation"]["directions"]["5"], "Neutro")
        self.assertEqual(data["notation"]["symbols"]["~"], "charge (segure e solte)")
        commands = {item["p"]: item for item in data["notation"]["commands"]}
        self.assertEqual(commands["~236x"]["c"], 2)
        self.assertEqual(commands["~236x"]["example"]["i"], "~D, DF, F, x")
        self.assertEqual(commands["~236x"]["example"]["f"], "Hero_UMF")
        self.assertEqual(commands["~214236x+y"]["c"], 1)
        self.assertIn("", commands)

    def test_kinds_and_elements_aggregate_damage_cost_and_counts(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            data, errors = manual.build(root)
        self.assertEqual(errors, [])
        kinds = {item["id"]: item for item in data["kinds"]}
        self.assertEqual(kinds["special"]["moves"], 2)
        self.assertEqual(kinds["special"]["minDamage"], 12.5)
        self.assertEqual(kinds["special"]["maxDamage"], 20)
        self.assertEqual(kinds["special"]["withCost"], 1)
        self.assertEqual(kinds["special"]["example"], {"n": "Bola 2", "p": "~236x", "f": "Hero_UMF"})
        self.assertEqual(kinds["normal"]["minDamage"], 5)
        self.assertEqual(kinds["super"]["withCost"], 1)
        self.assertEqual(kinds["movement"]["moves"], 1)
        elements = {item["id"]: item for item in data["elements"]}
        self.assertEqual(elements["fire"]["fighters"], 1)
        self.assertEqual(elements["fire"]["motif"], "Ember")
        self.assertTrue(elements["fire"]["color"].startswith("#"))
        self.assertEqual(elements["water"]["fighters"], 0)
        self.assertTrue(elements["water"]["t"].startswith("water"))

    def test_passives_keep_numeric_params_and_count_linked_specs(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            data, errors = manual.build(root)
        self.assertEqual(errors, [])
        passive = data["passives"][0]
        self.assertEqual(passive["id"], "fury")
        self.assertEqual(passive["en"], "Fury")
        self.assertEqual(passive["pt"], "Fúria")
        self.assertEqual(passive["es"], "Furia")
        self.assertEqual(passive["params"], {"rage": {"maxMultiplier": 1.8, "startRatio": 0.6, "exponent": 1.4}})
        self.assertEqual(passive["fighters"], 1)
        self.assertEqual(passive["sample"], ["Hero_UMF"])
        self.assertIn("maxmultiplier", passive["t"])

    def test_levels_join_cards_and_use_balance_attack_constant(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            data, errors = manual.build(root)
        self.assertEqual(errors, [])
        level = data["levels"][0]
        self.assertEqual(level["id"], "Hero_UMF")
        self.assertEqual(level["name"], "Hero")
        self.assertEqual(level["level"], 120)
        self.assertEqual(level["gain"], 2.5)
        self.assertEqual(level["dataAttack"], 300)
        self.assertEqual(level["dataAttack"], round(120 * 2.5))
        self.assertEqual(level["script"], 2.0)
        self.assertEqual(level["super"], 800)
        self.assertEqual(level["budget"], "zoner")
        self.assertEqual(level["series"], "Série Teste")
        self.assertEqual(level["preview"], "previews/umf/Hero_UMF.png")
        self.assertIn("hero umf", level["t"])
        self.assertIn("tiers", data)
        self.assertEqual(data["tiers"]["powerMax"], 3000)
        self.assertEqual(len(data["tiers"]), 13)

    def test_archetypes_and_glossary_include_gender_fit_and_translations(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            data, errors = manual.build(root)
        self.assertEqual(errors, [])
        self.assertEqual([a["id"] for a in data["archetypes"]], [
            "allrounder", "rushdown", "glass", "bruiser", "zoner", "boss", "npc",
        ])
        allrounder = next(a for a in data["archetypes"] if a["id"] == "allrounder")
        self.assertEqual(allrounder["pt"], "Equilibrado")
        self.assertEqual(allrounder["fighters"], 1)
        self.assertEqual(allrounder["sample"], ["Hero_UMF"])
        self.assertEqual(allrounder["budget"]["life"], [990, 1060])
        zoner = next(a for a in data["archetypes"] if a["id"] == "zoner")
        self.assertEqual(zoner["pt"], "Zoner / controle de distância")
        glossary = {(item["group"], item["id"]): item for item in data["glossary"]}
        self.assertEqual(glossary[("style", "ki")]["pt"], "Ki e artes marciais")
        self.assertEqual(glossary[("style", "ki")]["en"], "Ki and martial arts")
        self.assertEqual(glossary[("style", "ki")]["es"], "Ki y artes marciales")
        self.assertEqual(glossary[("team", "none")]["pt"], "Luta sozinho|Luta sozinha")
        self.assertEqual(glossary[("nation", "jp")]["en"], "Japanese")
        self.assertIn("luta sozinha", glossary[("team", "none")]["t"])
        self.assertIn("japonesa", glossary[("nation", "jp")]["t"])
        self.assertEqual(glossary[("team", "none")]["fighters"], 1)
        self.assertEqual(glossary[("team", "none")]["sample"], ["Hero_UMF"])

    def test_numpad_decoding_and_mismatch(self):
        self.assertEqual(move_index.numpad("~D, DF, F, x+y"), "~236x+y")
        self.assertEqual(move_index.numpad("~D, DB, B, D, DF, F, x+y"), "~214236x+y")
        self.assertEqual(move_index.numpad("~40$B, F, y"), "~40$4, 6y")
        moves = base_moves()
        moves[0]["p"] = "~236y"
        with tempfile.TemporaryDirectory() as root:
            repo(root, moves=moves)
            data, errors = manual.build(root)
        self.assertTrue(any("numpad mismatch" in error for error in errors))
        self.assertEqual(data["totals"]["moves"], 4)

    def test_rejects_orphan_reference_unknown_lexicon_and_bad_level(self):
        moves = base_moves()
        moves[0]["f"] = "Ghost_UMF"
        with tempfile.TemporaryDirectory() as root:
            repo(root, moves=moves)
            data, errors = manual.build(root)
        self.assertTrue(any("orphan move" in error for error in errors))
        self.assertEqual(data["totals"]["moves"], 4)

        bad_spec = SPEC.replace('passive = "fury"', 'passive = "nope"')
        with tempfile.TemporaryDirectory() as root:
            repo(root, spec=bad_spec)
            data, errors = manual.build(root)
        self.assertTrue(any("unknown passive" in error for error in errors))

        bad_style = SPEC.replace('style = "ki"', 'style = "nope"')
        with tempfile.TemporaryDirectory() as root:
            repo(root, spec=bad_style)
            data, errors = manual.build(root)
        self.assertTrue(any("unknown style" in error for error in errors))

        bad_level = 'Hero = { level = 0, gain = 2.5 }\n'
        with tempfile.TemporaryDirectory() as root:
            repo(root, levels=bad_level)
            data, errors = manual.build(root)
        self.assertTrue(any("bad level/gain" in error for error in errors))
        self.assertEqual(data["levels"], [])

        bad_attack = {
            "Hero_UMF": {
                "series": "Série Teste", "element": "fire", "stats": {"attack": 99},
            }
        }
        with tempfile.TemporaryDirectory() as root:
            repo(root, cards=bad_attack)
            data, errors = manual.build(root)
        self.assertTrue(any("stats.attack" in error for error in errors))

    def test_rejects_corrupt_json_wrong_shapes_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as root:
            data, errors = manual.build(root)
            self.assertTrue(errors)
            self.assertEqual(data["levels"], [])
            self.assertEqual(data["totals"]["moves"], 0)
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            write_text(root, "cards.json", "{")
            data, errors = manual.build(root)
        self.assertTrue(any("bad cards.json" in error for error in errors))
        self.assertEqual(data["levels"], [])
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            write_text(root, "cards.json", '{"Hero_UMF": {}, "Hero_UMF": {}}')
            data, errors = manual.build(root)
        self.assertTrue(any("duplicate key" in error for error in errors))
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            write_json(root, "catalog.json", {})
            data, errors = manual.build(root)
        self.assertTrue(any("bad catalog.json" in error for error in errors))
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            bad_moves = [{"f": "Hero_UMF", "n": "Bola", "i": "~D, DF, F, x", "p": "~236x",
                          "k": "ultimate", "d": 1, "c": 0,
                          "preview": CATALOG_ITEM["preview"], "zip": CATALOG_ITEM["zip"]}]
            write_json(root, "move-index.json", {"moves": bad_moves, "commands": []})
            data, errors = manual.build(root)
        self.assertTrue(any("unknown kind" in error for error in errors))
        self.assertEqual(data["moves"] if "moves" in data else data["totals"]["moves"], 0)

    def test_rejects_unsafe_preview_zip_and_orphan_cards(self):
        bad_catalog = [dict(CATALOG_ITEM, preview="javascript:alert(1)")]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=bad_catalog)
            data, errors = manual.build(root)
        self.assertTrue(any("unsafe preview/zip" in error for error in errors))
        self.assertTrue(any("orphan card" in error for error in errors))
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=[])
            data, errors = manual.build(root)
        self.assertTrue(any("orphan card" in error for error in errors))

    def test_main_write_check_drift_and_deterministic_output(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            path = os.path.join(root, "manual.json")
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date", out)
            self.assertFalse(os.path.exists(path))
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("wrote manual.json", out)
            self.assertIn(
                "manual: OK (4 commands, 5 moves, 1 passives, 7 archetypes, 1 levels, 3 terms)", out
            )
            first = manual.read_text(path)
            self.assertEqual(run_main(["--check"], root)[0], 0)
            before = manual.read_text(path)
            write_json(root, "cards.json", {
                "Hero_UMF": {
                    "series": "Outra Série", "element": "fire",
                    "stats": {"attack": 120, "life": 1000}, "moves": [], "forms": [],
                }
            })
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date: manual.json", out)
            self.assertEqual(manual.read_text(path), before)
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("wrote manual.json", out)
            self.assertNotEqual(manual.read_text(path), first)
            write_json(root, "cards.json", {
                "Hero_UMF": {
                    "series": "Outra Série", "element": "fire",
                    "stats": {"attack": 121, "life": 1000}, "moves": [], "forms": [],
                }
            })
            stale = manual.read_text(path)
            code, out = run_main([], root)
            self.assertEqual(code, 1)
            self.assertIn("stats.attack", out)
            self.assertEqual(manual.read_text(path), stale)

        with tempfile.TemporaryDirectory() as root:
            cards = {
                "Hero_UMF": {
                    "series": "Coração Caburé", "element": "fire",
                    "stats": {"attack": 120, "life": 1000}, "moves": [], "forms": [],
                }
            }
            repo(root, cards=cards)
            write_text(root, os.path.join("tools", "native", "specs", "Hero.toml"),
                       SPEC.replace('series = "Série Teste"', 'series = "Coração"'))
            self.assertEqual(run_main([], root)[0], 0)
            path = os.path.join(root, "manual.json")
            first = manual.read_text(path)
            self.assertEqual(run_main([], root)[0], 0)
            second = manual.read_text(path)
        self.assertEqual(first, second)
        self.assertIn("Coração", first)
        self.assertIn("Caburé", first)
        self.assertNotIn("\\u00e7", first)
        self.assertNotIn("\\u00e9", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))
        self.assertLess(first.index('"archetypes"'), first.index('"elements"'))
        self.assertLess(first.index('"elements"'), first.index('"generated_by"'))
        self.assertLess(first.index('"generated_by"'), first.index('"totals"'))
        self.assertLess(first.index('"totals"'), first.index('"version"'))

    def test_repository_manual_is_current_and_complete(self):
        root = manual.ROOT
        if not os.path.exists(os.path.join(root, "manual.json")):
            self.skipTest("manual.json not generated yet")
        data, errors = manual.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["totals"], {
            "commands": 110, "moves": 2057, "kinds": 4, "elements": 7,
            "passives": 10, "archetypes": 7, "levels": 95,
            "styles": 40, "teams": 19, "nations": 27, "glossaryTerms": 86,
        })
        self.assertEqual(manual.render(data), manual.read_text(os.path.join(root, "manual.json")))


if __name__ == "__main__":
    unittest.main()
