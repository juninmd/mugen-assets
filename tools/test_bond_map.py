import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bond_map  # noqa: E402

STORY = bond_map.story


def run_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = bond_map.main(argv, root)
    return code, out.getvalue()


def write_json(root, name, data):
    with open(os.path.join(root, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False)


def catalog_item(actor):
    return {
        "kind": "umf",
        "name": f"{actor}_UMF",
        "pack": "Pack Teste",
        "preview": f"previews/umf/{actor}_UMF.png",
        "zip": f"umf/{actor}_UMF.zip",
        "title": actor.replace("_", " "),
    }


def card(name):
    return {
        "series": "Série Teste",
        "element": "Fogo",
        "color": "#ff0000",
    }


def make_bond(a, b, kind="rival", **turn_overrides):
    bond = {"a": a, "b": b, "kind": kind}
    for turn in STORY.TURNS:
        bond[turn] = [f"{a} {turn} en", f"{a} {turn} pt", f"{a} {turn} es"]
    bond.update(turn_overrides)
    return bond


def toml_list(values):
    return "[" + ", ".join(json.dumps(value, ensure_ascii=False) for value in values) + "]"


def toml_document(bonds):
    blocks = []
    for bond in bonds:
        lines = ["[[bond]]"]
        for key in ("a", "b", "kind"):
            lines.append(f"{key} = {json.dumps(bond[key], ensure_ascii=False)}")
        for turn in STORY.TURNS:
            lines.append(f"{turn} = {toml_list(bond[turn])}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def write_bonds(root, files):
    folder = os.path.join(root, "tools", "native", "bonds")
    os.makedirs(folder, exist_ok=True)
    for name, bonds in files.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(toml_document(bonds))


def repo(root, catalog_actors=("Hero", "Rival", "Ally"), card_actors=None, bond_files=None):
    catalog = [catalog_item(actor) for actor in catalog_actors]
    cards = {f"{actor}_UMF": card(actor) for actor in (card_actors if card_actors is not None else catalog_actors)}
    write_json(root, "catalog.json", catalog)
    write_json(root, "cards.json", cards)
    if bond_files is None:
        bond_files = default_bonds()
    write_bonds(root, bond_files)


def hosted_bond(a, b, kind, prefix):
    bond = {"a": a, "b": b, "kind": kind}
    bond["a_opens"] = [f"{prefix} AO en", f"{prefix} AO pt", f"{prefix} AO es"]
    bond["b_answers"] = [f"{prefix} BA en", f"{prefix} BA pt", f"{prefix} BA es"]
    bond["b_opens"] = [f"{prefix} BO en", f"{prefix} BO pt", f"{prefix} BO es"]
    bond["a_answers"] = [f"{prefix} AA en", f"{prefix} AA pt", f"{prefix} AA es"]
    return bond


def default_bonds():
    loki = make_bond("Hero", "Loki", "enemy", a_opens=["SECRET_LOKI_LINE", "SECRET_LOKI_LINE", "SECRET_LOKI_LINE"])
    return {
        "hero_ally.toml": [hosted_bond("Hero", "Ally", "friend", "HA")],
        "hero_rival.toml": [hosted_bond("Hero", "Rival", "rival", "HR")],
        "hero_loki.toml": [loki],
    }


class BondMap(unittest.TestCase):
    def test_build_hosted_bonds_and_omits_withheld_dialogue(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            data, errors = bond_map.build(root)
            rendered = bond_map.render(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["bonds"], 2)
        self.assertEqual(data["lines"], 24)
        self.assertEqual(data["omitted"], {"bonds": 1, "fighters": 1})
        self.assertEqual(data["generated_by"], "tools/bond_map.py")
        self.assertEqual(sorted(data["fighters"]), ["Ally", "Hero", "Rival"])
        self.assertEqual(data["fighters"]["Hero"]["degree"], 2)
        self.assertEqual(data["fighters"]["Hero"]["kinds"], {"friend": 1, "rival": 1})
        self.assertEqual(data["fighters"]["Ally"]["degree"], 1)
        self.assertEqual(data["fighters"]["Ally"]["kinds"], {"friend": 1})
        self.assertEqual(data["fighters"]["Rival"]["degree"], 1)
        self.assertEqual(data["fighters"]["Rival"]["kinds"], {"rival": 1})
        self.assertEqual(data["fighters"]["Hero"]["id"], "umf/Hero_UMF")
        self.assertEqual(data["fighters"]["Hero"]["title"], "Hero")
        self.assertEqual(data["fighters"]["Hero"]["pack"], "Pack Teste")
        self.assertEqual(data["fighters"]["Hero"]["preview"], "previews/umf/Hero_UMF.png")
        self.assertEqual(data["fighters"]["Hero"]["color"], "#ff0000")
        self.assertEqual(data["fighters"]["Hero"]["element"], "Fogo")
        self.assertEqual(data["fighters"]["Hero"]["series"], "Série Teste")
        kinds = {item["kind"]: item["count"] for item in data["kinds"]}
        self.assertEqual(kinds, {
            "rival": 1, "enemy": 0, "friend": 1, "teammate": 0, "family": 0, "mentor": 0, "love": 0,
        })
        self.assertEqual([(link["a"], link["b"], link["kind"]) for link in data["links"]], [
            ("Hero", "Ally", "friend"),
            ("Hero", "Rival", "rival"),
        ])
        link = data["links"][0]
        self.assertEqual(link["source"], "hero_ally.toml")
        self.assertEqual(len(link["exchanges"]), 2)
        self.assertEqual(link["exchanges"], [
            {
                "en": ["HA AO en", "HA BA en"],
                "pt": ["HA AO pt", "HA BA pt"],
                "es": ["HA AO es", "HA BA es"],
            },
            {
                "en": ["HA BO en", "HA AA en"],
                "pt": ["HA BO pt", "HA AA pt"],
                "es": ["HA BO es", "HA AA es"],
            },
        ])
        self.assertNotIn("SECRET_LOKI_LINE", rendered)
        self.assertNotIn("Loki", rendered)

    def test_validation_rejects_bad_bonds_and_missing_hosted_actors(self):
        long_line = "x" * (STORY.LINE + 1)
        cases = [
            (
                "invalid kind",
                {"bad.toml": [make_bond("Hero", "Rival", "nemesis")]},
                ("Hero", "Rival", "Ally"),
                None,
                "unknown kind",
            ),
            (
                "same fighter",
                {"bad.toml": [make_bond("Hero", "Hero", "rival")]},
                ("Hero", "Rival", "Ally"),
                None,
                "same fighter",
            ),
            (
                "two languages",
                {"bad.toml": [make_bond("Hero", "Rival", "rival", a_opens=["only en", "only pt"])]},
                ("Hero", "Rival", "Ally"),
                None,
                "needs English, Portuguese and Spanish",
            ),
            (
                "long line",
                {"bad.toml": [make_bond("Hero", "Rival", "rival", a_opens=["en", "pt", long_line])]},
                ("Hero", "Rival", "Ally"),
                None,
                f"longer than {STORY.LINE}",
            ),
            (
                "missing catalog actor",
                {"bad.toml": [make_bond("Hero", "Ghost", "rival")]},
                ("Hero", "Rival", "Ally"),
                ("Hero", "Rival", "Ally", "Ghost"),
                "Ghost is not in catalog.json",
            ),
            (
                "missing card actor",
                {"bad.toml": [make_bond("Hero", "Ghost", "rival")]},
                ("Hero", "Rival", "Ally", "Ghost"),
                ("Hero", "Rival", "Ally"),
                "Ghost is not in cards.json",
            ),
            (
                "duplicate pair and kind",
                {"bad.toml": [
                    make_bond("Hero", "Rival", "rival"),
                    make_bond("Rival", "Hero", "rival"),
                ]},
                ("Hero", "Rival", "Ally"),
                None,
                "duplicate bond",
            ),
        ]
        for label, files, catalog_actors, card_actors, expected in cases:
            with self.subTest(label), tempfile.TemporaryDirectory() as root:
                repo(root, catalog_actors=catalog_actors, card_actors=card_actors, bond_files=files)
                _data, errors = bond_map.build(root)
                self.assertTrue(errors)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_main_write_then_check_passes_and_stale_fails_without_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            path = os.path.join(root, "bond-map.json")
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date: bond-map.json", out)
            self.assertFalse(os.path.exists(path))
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("wrote bond-map.json", out)
            self.assertIn("bond-map: OK (2 bonds, 3 fighters, 24 lines)", out)
            self.assertTrue(os.path.exists(path))
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 0)
            self.assertNotIn("out of date", out)
            self.assertIn("bond-map: OK (2 bonds, 3 fighters, 24 lines)", out)
            before = bond_map.read_text(path)
            self.assertEqual(before, bond_map.render(root))
            write_bonds(root, {
                "hero_ally.toml": [hosted_bond("Hero", "Ally", "friend", "ZZ")],
            })
            self.assertNotEqual(bond_map.render(root), before)
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date: bond-map.json", out)
            self.assertEqual(bond_map.read_text(path), before)
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("wrote bond-map.json", out)
            self.assertNotEqual(bond_map.read_text(path), before)

    def test_output_is_deterministic_utf8_lf_and_sorted_keys(self):
        accented = hosted_bond("Hero", "Ally", "friend", "A")
        accented["a_opens"] = ["Herói abre o papo", "Herói abre o papo", "Herói abre o papo"]
        files = default_bonds()
        files["hero_ally.toml"] = [accented]
        with tempfile.TemporaryDirectory() as root:
            repo(root, bond_files=files)
            first = bond_map.render(root)
            second = bond_map.render(root)
            self.assertEqual(run_main([], root)[0], 0)
            written = bond_map.read_text(os.path.join(root, "bond-map.json"))
        self.assertEqual(first, second)
        self.assertEqual(written, first)
        self.assertIn("Herói abre o papo", first)
        self.assertNotIn("\\u", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))

        def check_sorted(pairs):
            keys = [key for key, _value in pairs]
            if keys != sorted(keys):
                raise AssertionError(f"JSON keys not sorted: {keys}")
            return dict(pairs)

        parsed = json.loads(first, object_pairs_hook=check_sorted)
        self.assertEqual(parsed["bonds"], 2)


if __name__ == "__main__":
    unittest.main()
