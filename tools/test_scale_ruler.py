import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scale_ruler  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = os.path.join(ROOT, "tools", "native", "specs")
RANKING = os.path.join(ROOT, "roster-ranking.json")


def run_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = scale_ruler.main(argv, root)
    return code, out.getvalue()


def write_fixture(root, specs, ranking=None):
    specs_dir = os.path.join(root, "tools", "native", "specs")
    os.makedirs(specs_dir)
    for name, text in specs.items():
        with open(os.path.join(specs_dir, name), "w", encoding="utf-8") as f:
            f.write(text)
    ranking = ranking if ranking is not None else {"fighters": []}
    with open(os.path.join(root, "roster-ranking.json"), "w", encoding="utf-8") as f:
        json.dump(ranking, f)


class ScaleRuler(unittest.TestCase):
    def test_count_and_join(self):
        data, errors = scale_ruler.build(SPECS, RANKING)
        self.assertEqual(errors, [])
        self.assertEqual(len(data["fighters"]), 94)
        self.assertEqual(data["totals"]["fighters"], 94)
        for fighter in data["fighters"]:
            self.assertTrue(fighter["f"].endswith("_UMF"))
            self.assertTrue(fighter["preview"])
            self.assertGreater(fighter["height"], 0)
            self.assertGreater(fighter["scale"], 0)
            self.assertIn("title_pt", fighter)
            self.assertIsInstance(fighter["align"], str)
        aquaman = next(f for f in data["fighters"] if f["f"] == "Aquaman_UMF")
        self.assertEqual(aquaman["n"], "Aquaman")
        self.assertEqual(aquaman["preview"], "previews/umf/Aquaman_UMF.png")
        self.assertEqual(aquaman["series"], "DC Comics")

    def test_reference_ratio(self):
        with tempfile.TemporaryDirectory() as root:
            write_fixture(root, {"Hero.toml": 'name = "Hero"\nheight = 113\nscale = 1.0\nelement = "fire"\nalign = "hero"\n'}, {
                "fighters": [{"f": "Hero_UMF", "n": "Hero", "s": "Test", "preview": "previews/umf/Hero_UMF.png", "color": "#fff", "e": "fire"}]
            })
            data, errors = scale_ruler.build(os.path.join(root, "tools", "native", "specs"), os.path.join(root, "roster-ranking.json"))
        self.assertEqual(errors, [])
        fighter = data["fighters"][0]
        self.assertEqual(fighter["ratio"], 1.0)
        self.assertEqual(data["buckets"]["113\u2013129"], 1)

    def test_extremes(self):
        data, errors = scale_ruler.build(SPECS, RANKING)
        self.assertEqual(errors, [])
        heights = []
        for name in os.listdir(SPECS):
            if not name.endswith(".toml"):
                continue
            with open(os.path.join(SPECS, name), "rb") as f:
                heights.append(scale_ruler.tomllib.load(f)["height"])
        self.assertEqual(data["totals"]["minHeight"], min(heights))
        self.assertEqual(data["totals"]["maxHeight"], max(heights))
        self.assertLess(data["totals"]["minHeight"], 113)
        self.assertGreater(data["totals"]["maxHeight"], 113)

    def test_buckets_partition(self):
        data, errors = scale_ruler.build(SPECS, RANKING)
        self.assertEqual(errors, [])
        self.assertEqual(sum(data["buckets"].values()), len(data["fighters"]))
        seen = {}
        for fighter in data["fighters"]:
            bucket = scale_ruler._bucket(fighter["height"])
            self.assertIn(bucket, data["buckets"])
            seen[fighter["f"]] = seen.get(fighter["f"], 0) + 1
        self.assertTrue(all(count == 1 for count in seen.values()))

    def test_check_detects_drift(self):
        with tempfile.TemporaryDirectory() as root:
            write_fixture(root, {"Hero.toml": 'name = "Hero"\nheight = 110\nscale = 1.1\nelement = "fire"\nalign = "hero"\n'}, {
                "fighters": [{"f": "Hero_UMF", "n": "Hero", "s": "Test", "preview": "previews/umf/Hero_UMF.png", "color": "#fff", "e": "fire"}]
            })
            code, _ = run_main(["--write"], root)
            self.assertEqual(code, 0)
            code, _ = run_main(["--check"], root)
            self.assertEqual(code, 0)
            artifact = os.path.join(root, "scale-ruler.json")
            with open(artifact, encoding="utf-8") as f:
                saved = json.load(f)
            saved["totals"]["fighters"] = 999
            with open(artifact, "w", encoding="utf-8") as f:
                json.dump(saved, f)
            code, _ = run_main(["--check"], root)
            self.assertEqual(code, 1)

    def test_safe_names(self):
        with tempfile.TemporaryDirectory() as root:
            write_fixture(root, {"Hero_One-Punch.toml": 'name = "Hero One Punch"\nheight = 120\nscale = 1.0\n'})
            data, errors = scale_ruler.build(os.path.join(root, "tools", "native", "specs"), os.path.join(root, "roster-ranking.json"))
        self.assertEqual(errors, [])
        fighter = data["fighters"][0]
        self.assertEqual(fighter["f"], "Hero_One-Punch_UMF")
        self.assertEqual(fighter["align"], "")
        self.assertEqual(fighter["element"], "")
        self.assertEqual(fighter["preview"], "previews/umf/Hero_One-Punch_UMF.png")


if __name__ == "__main__":
    unittest.main()
