import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import matchup_matrix  # noqa: E402

ELEMENTS = ("fire", "lightning", "light", "dark", "earth", "wind", "water", "ice")


def run_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = matchup_matrix.main(argv, root)
    return code, out.getvalue()


def write_spec(root, stem, name, element, weak, **extra):
    folder = os.path.join(root, "tools", "native", "specs")
    os.makedirs(folder, exist_ok=True)
    lines = [
        f'name = {json.dumps(name)}',
        f'element = {json.dumps(element)}',
        f'weak = {json.dumps(weak)}',
    ]
    for key in ("passive", "style", "align"):
        lines.append(f'{key} = {json.dumps(extra.get(key, "x"))}')
    lines.append(f'tags = {json.dumps(extra.get("tags", ["balanced"]))}')
    lines.append(f'title = {json.dumps(extra.get("title", [name, name + " PT", name + " ES"]))}')
    lines.append(f'color = {json.dumps(extra.get("color", "#112233"))}')
    lines.append(f'[balance]\narchetype = {json.dumps(extra.get("archetype", "allrounder"))}')
    with open(os.path.join(folder, f"{stem}.toml"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def write_ranking(root, fighters):
    data = {"version": 1, "elements": [], "series": [], "totals": {}, "fighters": fighters}
    with open(os.path.join(root, "roster-ranking.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False)


def make_repo(root, specs):
    for spec in specs:
        write_spec(root, **spec)
    ranking = []
    for spec in specs:
        fighter = f"{spec['stem']}_UMF"
        ranking.append({
            "f": fighter,
            "n": spec["name"],
            "preview": f"previews/umf/{fighter}.png",
            "color": "#abcdef",
        })
    write_ranking(root, ranking)


class MatchupMatrix(unittest.TestCase):
    def test_94_fighters(self):
        data, errors = matchup_matrix.build(
            os.path.join(ROOT, "tools", "native", "specs"),
            os.path.join(ROOT, "roster-ranking.json"),
        )
        self.assertEqual(errors, [])
        self.assertEqual(len(data["fighters"]), 94)
        for fighter in data["fighters"]:
            self.assertIn(fighter["element"], ELEMENTS)
            self.assertIn(fighter["weak"], ELEMENTS)
            self.assertTrue(fighter["preview"].startswith("previews/umf/"))
            self.assertTrue(fighter["preview"].endswith(".png"))
            self.assertIn("passive", fighter)
            self.assertIn("archetype", fighter)
            self.assertIn("style", fighter)
            self.assertIsInstance(fighter["tags"], list)

    def test_matrix_sums(self):
        data, errors = matchup_matrix.build(
            os.path.join(ROOT, "tools", "native", "specs"),
            os.path.join(ROOT, "roster-ranking.json"),
        )
        self.assertEqual(errors, [])
        total = sum(sum(row.values()) for row in data["matrix"].values())
        self.assertEqual(total, len(data["fighters"]))
        self.assertEqual(total, 94)
        self.assertEqual(data["matrix"]["fire"]["fire"] >= 0, True)

    def test_known_pair(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, [
                {"stem": "Aquaman", "name": "Aquaman", "element": "water", "weak": "lightning"},
                {"stem": "Storm", "name": "Storm", "element": "lightning", "weak": "earth"},
            ])
            data, errors = matchup_matrix.build(
                os.path.join(root, "tools", "native", "specs"),
                os.path.join(root, "roster-ranking.json"),
            )
        self.assertEqual(errors, [])
        self.assertEqual(data["matrix"]["lightning"]["water"], 1)
        by_name = {fighter["f"]: fighter for fighter in data["fighters"]}
        self.assertIn("Storm_UMF", by_name["Aquaman_UMF"]["counteredBy"])
        self.assertIn("Aquaman_UMF", by_name["Storm_UMF"]["counters"])
        self.assertEqual(by_name["Aquaman_UMF"]["threatCount"], 1)
        self.assertEqual(by_name["Storm_UMF"]["targetCount"], 1)
        self.assertEqual(by_name["Aquaman_UMF"]["title_pt"], "Aquaman PT")
        self.assertEqual(by_name["Aquaman_UMF"]["archetype"], "allrounder")

    def test_elements_taxonomy(self):
        data, errors = matchup_matrix.build(
            os.path.join(ROOT, "tools", "native", "specs"),
            os.path.join(ROOT, "roster-ranking.json"),
        )
        self.assertEqual(errors, [])
        self.assertEqual(tuple(data["elements"]), ELEMENTS)
        self.assertTrue(all(data["elements"]))
        self.assertEqual(set(data["matrix"]), set(ELEMENTS))
        for atk in ELEMENTS:
            self.assertEqual(set(data["matrix"][atk]), set(ELEMENTS))

    def test_no_self_counter(self):
        data, errors = matchup_matrix.build(
            os.path.join(ROOT, "tools", "native", "specs"),
            os.path.join(ROOT, "roster-ranking.json"),
        )
        self.assertEqual(errors, [])
        for fighter in data["fighters"]:
            name = fighter["f"]
            self.assertNotIn(name, fighter["counteredBy"])
            self.assertNotIn(name, fighter["counters"])
            self.assertEqual(fighter["threatCount"], len(fighter["counteredBy"]))
            self.assertEqual(fighter["targetCount"], len(fighter["counters"]))

    def test_check_detects_drift(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, [
                {"stem": "Aquaman", "name": "Aquaman", "element": "water", "weak": "lightning"},
                {"stem": "Storm", "name": "Storm", "element": "lightning", "weak": "earth"},
            ])
            code, out = run_main(["--write"], root)
            self.assertEqual(code, 0, out)
            path = os.path.join(root, "matchup-matrix.json")
            self.assertTrue(os.path.exists(path))
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 0, out)
            with open(path, encoding="utf-8") as fh:
                stale = fh.read().replace('"Storm_UMF"', '"Stale_UMF"')
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(stale)
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date", out)
            out_path = os.path.join(root, "custom.json")
            code, out = run_main(["--out", out_path], root)
            self.assertEqual(code, 0, out)
            self.assertTrue(os.path.exists(out_path))


if __name__ == "__main__":
    unittest.main()
