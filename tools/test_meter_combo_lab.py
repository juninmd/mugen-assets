import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meter_combo_lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

CARDS = {
    "Zero_UMF": {
        "color": "#445566",
        "series": "Série Zero",
        "moves": [
            {"d": 12, "c": 0, "i": "x", "k": "normal", "n": "Tap"},
            {"d": 20, "c": 500, "i": "y", "k": "special", "n": "Hit"},
        ],
    },
    "Caburé_UMF": {
        "color": "#112233",
        "series": "Série Ácida",
        "moves": [
            {"d": 10.123, "n": "Jab", "i": "x", "k": "normal"},
            {"d": 0, "i": "F, F", "k": "movement", "n": "Dash"},
            {"d": 75.556, "c": 250, "i": "qcf+y", "k": "special", "n": "Especial"},
            {"d": 300, "c": 1000, "i": "qcf+qcf+x", "k": "super", "n": "Super B"},
            {"d": 300, "c": 1000, "i": "qcf+qcf+y", "k": "super", "n": "Super A"},
            {"d": 0, "c": 3000, "i": "x+y", "k": "super", "n": "Zero Dano"},
            {"d": 50, "c": 0, "i": "z", "k": "special", "n": "Grátis"},
            {"d": 600, "c": 3000, "i": "qcf+qcf+z", "k": "super", "n": "Full Bar"},
        ],
    },
}


def quiet_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = meter_combo_lab.main(argv, root=root)
    return code, out.getvalue()


def fixture(root):
    with open(os.path.join(root, "cards.json"), "w", encoding="utf-8") as f:
        json.dump(CARDS, f, ensure_ascii=False)
    return root


def fighter(data, key):
    return next(f for f in data["fighters"] if f["f"] == key)


def move(f, mid):
    return next(m for m in f["moves"] if m["id"] == mid)


class MeterComboLab(unittest.TestCase):
    def test_move_parsing_rounding_defaults_and_ids(self):
        with tempfile.TemporaryDirectory() as root:
            data = meter_combo_lab.build(fixture(root))
        cab = fighter(data, "Caburé_UMF")
        jab = move(cab, 0)
        self.assertEqual(jab["d"], 10.12)
        self.assertEqual(jab["c"], 0)
        self.assertEqual(jab["k"], "normal")
        self.assertEqual(move(cab, 2)["d"], 75.56)
        self.assertEqual([m["id"] for m in cab["moves"]], [0, 2, 3, 4, 5, 6, 7])
        self.assertEqual(move(cab, 7)["c"], 3000)

    def test_movement_excluded_damaging_and_costed_preserved(self):
        with tempfile.TemporaryDirectory() as root:
            data = meter_combo_lab.build(fixture(root))
        cab = fighter(data, "Caburé_UMF")
        self.assertNotIn("movement", {m["k"] for m in cab["moves"]})
        self.assertNotIn("Dash", {m["n"] for m in cab["moves"]})
        self.assertIn("Grátis", {m["n"] for m in cab["moves"]})
        self.assertTrue(move(cab, 7)["d"] > 0 and move(cab, 7)["c"] == 3000)

    def test_totals(self):
        with tempfile.TemporaryDirectory() as root:
            data = meter_combo_lab.build(fixture(root))
        self.assertEqual(data["totals"], {
            "fighters": 2,
            "moves": 9,
            "damaging": 8,
            "costed": 6,
            "supers": 4,
            "meter_max": 3000,
            "costs": [0, 250, 500, 1000, 3000],
        })
        self.assertEqual(data["version"], 1)
        self.assertEqual(data["generated_by"], "tools/meter_combo_lab.py")

    def test_best_supers_order_exclusions_and_empty(self):
        with tempfile.TemporaryDirectory() as root:
            data = meter_combo_lab.build(fixture(root))
        cab = fighter(data, "Caburé_UMF")
        self.assertEqual([s["id"] for s in cab["best_supers"]], [4, 3, 7])
        self.assertEqual(cab["best_supers"][0]["n"], "Super A")
        self.assertEqual(cab["best_supers"][0]["roi"], 300.0)
        self.assertEqual(cab["best_supers"][2]["roi"], 200.0)
        self.assertNotIn(5, [s["id"] for s in cab["best_supers"]])
        self.assertEqual(fighter(data, "Zero_UMF")["best_supers"], [])

    def test_joins_and_unicode(self):
        with tempfile.TemporaryDirectory() as root:
            data = meter_combo_lab.build(fixture(root))
        self.assertEqual([f["f"] for f in data["fighters"]], ["Caburé_UMF", "Zero_UMF"])
        cab = fighter(data, "Caburé_UMF")
        self.assertEqual(cab["n"], "Caburé")
        self.assertEqual(cab["s"], "Série Ácida")
        self.assertEqual(cab["color"], "#112233")
        self.assertEqual(cab["preview"], "previews/umf/Caburé_UMF.png")
        self.assertEqual(fighter(data, "Zero_UMF")["n"], "Zero")

    def test_full_bar_and_free_moves_without_division_by_zero(self):
        with tempfile.TemporaryDirectory() as root:
            data = meter_combo_lab.build(fixture(root))
        cab = fighter(data, "Caburé_UMF")
        self.assertEqual(move(cab, 6)["c"], 0)
        self.assertEqual(move(cab, 6)["d"], 50)
        full = move(cab, 7)
        self.assertEqual(full["c"], meter_combo_lab.METER_MAX)
        self.assertNotIn(6, [s["id"] for s in cab["best_supers"]])

    def test_deterministic_serialization(self):
        with tempfile.TemporaryDirectory() as root:
            fixture(root)
            first = meter_combo_lab.render(meter_combo_lab.build(root))
            second = meter_combo_lab.render(meter_combo_lab.build(root))
        self.assertEqual(first, second)
        self.assertIn("Caburé", first)
        self.assertNotIn("\\u00e9", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))
        parsed = json.loads(first)
        self.assertEqual(list(parsed), sorted(parsed))

    def test_main_write_and_check(self):
        with tempfile.TemporaryDirectory() as root:
            fixture(root)
            code, out = quiet_main([], root)
            self.assertEqual(code, 0)
            path = os.path.join(root, "meter-combo-lab.json")
            self.assertTrue(os.path.exists(path))
            with open(path, encoding="utf-8") as f:
                good = f.read()
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 0)
            self.assertIn("up to date", out)
            with open(path, "w", encoding="utf-8") as f:
                f.write("{}\n")
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date", out)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), "{}\n")
            self.assertNotEqual(good, "{}\n")

    def test_page_contract_and_nav_link(self):
        with open(os.path.join(ROOT, "site", "meter-combo-lab.html"), encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(ROOT, "site", "index.html"), encoding="utf-8") as f:
            index = f.read()
        link = '<p><a href="meter-combo-lab.html">Laboratório de combos</a> · monte um combo e veja dano e custo de meter</p>'
        self.assertEqual(index.count(link), 1)
        for token in (
            'fetch("meter-combo-lab.json")',
            "<svg",
            'aria-live="polite"',
            "esc(",
            "URLSearchParams",
            ":root{color-scheme:dark;--bg:#120b1c",
            "history.replaceState",
            'role="group"',
            'document.currentScript.textContent = "";',
        ):
            self.assertIn(token, html)
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("eval(", html)

    def test_inline_script_syntax(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not available")
        with open(os.path.join(ROOT, "site", "meter-combo-lab.html"), encoding="utf-8") as f:
            html = f.read()
        match = re.search(r"<script>(.*?)</script>", html, re.S)
        self.assertIsNotNone(match)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "meter-combo-lab.js")
            with open(path, "w", encoding="utf-8") as f:
                f.write(match.group(1))
            res = subprocess.run([node, "--check", path], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)


if __name__ == "__main__":
    unittest.main()
