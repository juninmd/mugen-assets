import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evolution_tree  # noqa: E402
from story import LINE as MAX_LINE  # noqa: E402
from ladder import SLOTS  # noqa: E402

LINE = ["Namekusei calls.", "Namekusei chama.", "Namekusei llama."]


def step(fighter, name, cost, **more):
    return {
        "fighter": fighter, "name": name, "cost": cost, "attack": 1.0, "defense": 1.1,
        "element": "light", "emblem": "star", "color": "#ffffff", "accent": "#000000",
        "line": list(LINE), **more,
    }


def card(forms, power=1000, color="#4ab8ff"):
    return {"series": "Coração", "element": "light", "color": color, "stats": {"power": power}, "forms": forms}


def cat(name, **overrides):
    item = {
        "kind": "umf", "name": f"{name}_UMF", "pack": "Pack Teste",
        "preview": f"previews/umf/{name}_UMF.png", "zip": f"umf/{name}_UMF.zip",
        "title": f"Herói {name}", "bytes": 100, "sha256": "a" * 64,
    }
    item.update(overrides)
    return item


def fixture():
    found = [
        {"step": [{"fighter": "Hero_Base"}, step("Hero_Power", "Hero Power", 100), step("Hero_Max", "Hero Max", 100)],
         "cost": {"Hero_Power": {"Hero_Max": 40}}},
        {"step": [{"fighter": "Villain_Base"}, step("Villain_Max", "Villain Max", 200)]},
    ]
    cards = {
        "Hero_Base_UMF": card([
            {"n": "Hero Power", "c": 100, "m": 0},
            {"n": "Hero Max", "c": 100, "m": 0},
            {"n": "Own Move", "c": 300, "m": 1},
        ]),
        "Hero_Power_UMF": card([{"n": "Hero Max", "c": 40, "m": 0}], color="#00ff00"),
        "Hero_Max_UMF": card([{"n": "Namekusei", "c": 500, "m": 2}], color="#ff0000"),
        "Villain_Base_UMF": card([{"n": "Villain Max", "c": 200, "m": 0}]),
        "Villain_Max_UMF": card([{"n": "Villain Own", "c": 900, "m": 1}]),
    }
    catalog = [cat(name) for name in ("Hero_Base", "Hero_Power", "Hero_Max", "Villain_Base", "Villain_Max")]
    return copy.deepcopy(found), cards, catalog


def write_json(root, name, data):
    with open(os.path.join(root, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False)


def repo(root, found=None, cards=None, catalog=None):
    base_found, base_cards, base_catalog = fixture()
    found = base_found if found is None else found
    cards = base_cards if cards is None else cards
    catalog = base_catalog if catalog is None else catalog
    write_json(root, "cards.json", cards)
    write_json(root, "catalog.json", catalog)
    return found


def run_main(argv, root, found):
    out = io.StringIO()
    with mock.patch.object(evolution_tree, "ladders", return_value=found), \
            contextlib.redirect_stdout(out):
        code = evolution_tree.main(argv, root)
    return code, out.getvalue()


class EvolutionTree(unittest.TestCase):
    def test_build_chains_steps_lines_dependencies_forms_and_totals(self):
        with tempfile.TemporaryDirectory() as root:
            found = repo(root)
            data, errors = evolution_tree.build(root, found)
        self.assertEqual(errors, [])
        self.assertEqual([c["id"] for c in data["chains"]], ["Hero_Base", "Villain_Base"])
        self.assertEqual([c["name"] for c in data["chains"]], ["Cadeia do Hero", "Cadeia do Villain"])
        hero = data["chains"][0]
        self.assertEqual(hero["zips"], ["umf/Hero_Base_UMF", "umf/Hero_Power_UMF", "umf/Hero_Max_UMF"])
        self.assertEqual(hero["bytes"], 300)
        self.assertEqual(hero["power"], 1000)
        self.assertEqual(data["dependencies"]["umf/Hero_Max_UMF"], ["umf/Hero_Base_UMF", "umf/Hero_Power_UMF"])
        self.assertEqual(data["dependencies"]["umf/Villain_Max_UMF"], ["umf/Villain_Base_UMF"])
        self.assertEqual(len(data["forms"]), 7)
        chain_forms = [f for f in data["forms"] if f["chain"]]
        self.assertEqual(len(chain_forms), 4)
        max_form = next(f for f in data["forms"] if f["name"] == "Namekusei")
        self.assertEqual(max_form["cost"], 500)
        self.assertEqual(max_form["moves"], 2)
        self.assertIsNone(max_form["chain"])
        self.assertEqual(data["totals"], {
            "chains": 2, "chain_zips": 5, "chain_bytes": 500, "steps": 3,
            "lines": 9, "dependent_zips": 3, "forms": 7, "fighters": 5, "cost_overrides": 1,
        })
        hero_power = hero["steps"][1]
        self.assertEqual(hero_power["line"], {"en": LINE[0], "pt": LINE[1], "es": LINE[2]})
        self.assertEqual(hero_power["required"], True)
        self.assertFalse(hero["steps"][0]["required"])

    def test_cumulative_and_remaining_respect_cost_override(self):
        with tempfile.TemporaryDirectory() as root:
            found = repo(root)
            data, errors = evolution_tree.build(root, found)
        self.assertEqual(errors, [])
        hero = data["chains"][0]
        self.assertEqual(hero["total_cost"], 200)
        self.assertLessEqual(hero["total_cost"], hero["power"])
        base, power, top = hero["steps"]
        self.assertEqual((base["cumulative"], base["remaining"], base["pct"]), (0, 200, 0))
        self.assertEqual((power["cost"], power["cumulative"], power["remaining"]), (100, 100, 40))
        self.assertEqual((top["cost"], top["effective_cost"], top["cumulative"], top["remaining"]), (100, 40, 200, 0))
        self.assertEqual(top["pct"], 20)
        self.assertEqual(power["overrides"], [{"fighter": "Hero_Max", "name": "Hero Max", "cost": 40}])
        self.assertEqual(power["override_total"], 40)
        self.assertEqual(data["totals"]["cost_overrides"], 1)

    def test_dependency_invariant_rejects_different_form_name_or_cost(self):
        for mutate in ("name", "cost"):
            with self.subTest(mutate=mutate), tempfile.TemporaryDirectory() as root:
                found, cards, catalog = fixture()
                form = cards["Hero_Base_UMF"]["forms"][0]
                form["n" if mutate == "name" else "c"] = "Other" if mutate == "name" else 999
                repo(root, found, cards, catalog)
                data, errors = evolution_tree.build(root, found)
                self.assertTrue(any("form" in error for error in errors), errors)

    def test_chain_form_with_own_moves_is_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            found, cards, catalog = fixture()
            cards["Hero_Base_UMF"]["forms"][0]["m"] = 1
            repo(root, found, cards, catalog)
            data, errors = evolution_tree.build(root, found)
        self.assertTrue(any("m=0" in error for error in errors), errors)

    def test_missing_zip_wrong_kind_and_withheld_serialize_nothing(self):
        cases = []
        with tempfile.TemporaryDirectory() as root:
            found, cards, catalog = fixture()
            catalog = [c for c in catalog if c["name"] != "Hero_Power_UMF"]
            repo(root, found, cards, catalog)
            data, errors = evolution_tree.build(root, found)
            self.assertTrue(any("Hero_Power_UMF" in e for e in errors), errors)
            cases.append((root, found))
        with tempfile.TemporaryDirectory() as root:
            found, cards, catalog = fixture()
            for c in catalog:
                if c["name"] == "Hero_Max_UMF":
                    c["kind"] = "char"
            repo(root, found, cards, catalog)
            data, errors = evolution_tree.build(root, found)
            self.assertTrue(any("not 'umf'" in e for e in errors), errors)
        with tempfile.TemporaryDirectory() as root:
            found, cards, catalog = fixture()
            found[0]["step"][1]["fighter"] = "Loki"
            repo(root, found, cards, catalog)
            data, errors = evolution_tree.build(root, found)
            self.assertTrue(any("withheld" in e for e in errors), errors)
            code, out = run_main([], root, found)
            self.assertEqual(code, 1)
            self.assertIn("evolution-tree: FAIL", out)
            self.assertFalse(os.path.exists(os.path.join(root, "evolution-tree.json")))

    def test_invalid_lines_looks_and_too_many_slots_are_rejected(self):
        bad_steps = [
            ("line len", {"line": ["only", "two"]}),
            ("line empty", {"line": ["", "Um.", "Uno."]}),
            ("line long", {"line": ["x" * (MAX_LINE + 1), "Um.", "Uno."]}),
            ("element", {"element": "plasma"}),
            ("emblem", {"emblem": "unknown"}),
        ]
        for label, change in bad_steps:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as root:
                found, cards, catalog = fixture()
                found[0]["step"][1].update(change)
                repo(root, found, cards, catalog)
                data, errors = evolution_tree.build(root, found)
                self.assertTrue(errors, label)
        with tempfile.TemporaryDirectory() as root:
            found, cards, catalog = fixture()
            found[1]["step"] = [{"fighter": "Villain_Base"}] + [
                step(f"V{n}", f"V{n}", 1) for n in range(1, SLOTS + 1)
            ]
            repo(root, found, cards, catalog)
            data, errors = evolution_tree.build(root, found)
            self.assertTrue(any("slots" in e for e in errors), errors)

    def test_unsafe_preview_zip_and_pack_paths_are_rejected(self):
        for field, value in (
            ("preview", "previews/umf/../evil.png"),
            ("preview", "/abs/Hero_Base_UMF.png"),
            ("zip", "../Hero_Base_UMF.zip"),
            ("pack", "../evil"),
            ("pack", "/abs"),
        ):
            with self.subTest(field=field, value=value), tempfile.TemporaryDirectory() as root:
                found, cards, catalog = fixture()
                catalog[0][field] = value
                repo(root, found, cards, catalog)
                data, errors = evolution_tree.build(root, found)
                self.assertTrue(errors, (field, value))

    def test_check_fails_without_overwriting_when_missing_or_stale(self):
        with tempfile.TemporaryDirectory() as root:
            found = repo(root)
            path = os.path.join(root, "evolution-tree.json")
            code, out = run_main(["--check"], root, found)
            self.assertEqual(code, 1)
            self.assertIn("out of date: evolution-tree.json", out)
            self.assertFalse(os.path.exists(path))
            code, out = run_main([], root, found)
            self.assertEqual(code, 0)
            before = evolution_tree.read_text(path)
            found[0]["step"][1]["line"] = ["Novo.", "Novo PT.", "Nuevo."]
            code, out = run_main(["--check"], root, found)
            self.assertEqual(code, 1)
            self.assertIn("out of date: evolution-tree.json", out)
            self.assertEqual(evolution_tree.read_text(path), before)

    def test_main_writes_ok_and_check_passes(self):
        with tempfile.TemporaryDirectory() as root:
            found = repo(root)
            code, out = run_main([], root, found)
            self.assertEqual(code, 0)
            self.assertIn("wrote evolution-tree.json", out)
            self.assertIn("evolution-tree: OK (2 chains, 5 zips, 3 steps, 9 lines, 7 forms)", out)
            code, out = run_main(["--check"], root, found)
            self.assertEqual(code, 0)
            self.assertIn("evolution-tree: OK (2 chains, 5 zips, 3 steps, 9 lines, 7 forms)", out)
            self.assertNotIn("out of date", out)

    def test_output_is_deterministic_utf8_lf_indent_and_dependencies_closed(self):
        with tempfile.TemporaryDirectory() as root:
            found, cards, catalog = fixture()
            catalog[0]["title"] = "Caburé"
            repo(root, found, cards, catalog)
            self.assertEqual(run_main([], root, found)[0], 0)
            path = os.path.join(root, "evolution-tree.json")
            first = evolution_tree.read_text(path)
            self.assertEqual(run_main([], root, found)[0], 0)
            second = evolution_tree.read_text(path)
        self.assertEqual(first, second)
        self.assertIn("Caburé", first)
        self.assertIn("Coração", first)
        self.assertIn("Namekusei", first)
        self.assertNotIn("\\u00e9", first)
        self.assertNotIn("\\u00e7", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))
        self.assertIn('\n "chains": [\n', first)
        self.assertLess(first.index('"chains"'), first.index('"dependencies"'))
        self.assertLess(first.index('"dependencies"'), first.index('"forms"'))
        data = json.loads(first)
        ids = {s["id"] for c in data["chains"] for s in c["steps"]}
        for target, needed in data["dependencies"].items():
            self.assertIn(target, ids)
            self.assertTrue(needed)
            self.assertTrue(set(needed) <= ids)


if __name__ == "__main__":
    unittest.main()
