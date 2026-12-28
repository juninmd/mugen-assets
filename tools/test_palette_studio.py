import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palette_studio  # noqa: E402


def quiet_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = palette_studio.main(argv, root)
    return code, out.getvalue()


def write_json(root, rel, data):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False)


def write_zip(root, name, fighter):
    path = os.path.join(root, "umf", name + ".zip")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{name}/data.json", json.dumps(fighter, ensure_ascii=False).encode("utf-8"))
    return path


def make_repo(root):
    write_zip(root, "Foo_UMF", {
        "awakening": {"accent": "#FFD84A", "color": "#FF3B1F"},
        "palettes": [
            {"top": "#AABBCC", "hair": "#112233", "glove": "#00FF00",
             "zeta": "#111111", "alpha": "#222222", "bad": "red"},
            {"top": "#445566", "hair": "#112233", "aura": "#FFE14F"},
        ],
    })
    write_zip(root, "Caburé_UMF", {
        "awakening": {"color": "#ABCdef"},
        "palettes": [{"top2": "#123456", "skin": "#F0C8A8", "hair": "#ABCDEF"}],
    })
    write_zip(root, "Terceiro_UMF", {
        "palettes": [{"belt": "#A1B2C3"}],
    })
    write_zip(root, "NoPal_UMF", {"color": "#000000", "palettes": []})
    write_zip(root, "Inval_UMF", {"palettes": [{"hair": "red"}, "x", {"top": "#1234567"}]})
    write_json(root, "cards.json", {
        "Foo_UMF": {"series": "Série Foo", "color": "#AABBCC"},
        "Caburé_UMF": {"series": "Série Caburé", "color": "#112233"},
        "Terceiro_UMF": {"series": "Série Foo", "color": "#445566"},
        "NoPal_UMF": {"series": "Série Nada", "color": "#000000"},
        "Inval_UMF": {"series": "Série Nada", "color": "#000000"},
    })
    catalog = []
    for name in ("Foo_UMF", "Caburé_UMF", "Terceiro_UMF", "NoPal_UMF", "Inval_UMF"):
        catalog.append({
            "kind": "umf",
            "name": name,
            "preview": f"previews/umf/{name}.png",
        })
    write_json(root, "catalog.json", catalog)


def by_name(data):
    return {f["f"]: f for f in data["fighters"]}


class PaletteStudio(unittest.TestCase):
    def test_load_card_reads_palettes(self):
        with tempfile.TemporaryDirectory() as root:
            path = write_zip(root, "Foo_UMF", {
                "palettes": [{"hair": "#112233", "top": "#aabbcc"}],
            })
            fighter = palette_studio.load_card(path)
        self.assertEqual(len(fighter["palettes"]), 1)
        self.assertEqual(fighter["palettes"][0]["hair"], "#112233")

    def test_slot_order_and_hex_lowercase(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root)
            data = palette_studio.build(root)
        foo = by_name(data)["Foo_UMF"]
        p1 = foo["palettes"][0]
        self.assertEqual(list(p1), ["hair", "top", "glove", "alpha", "zeta"])
        self.assertEqual(p1["top"], "#aabbcc")
        self.assertEqual(p1["glove"], "#00ff00")
        self.assertNotIn("bad", p1)
        cab = by_name(data)["Caburé_UMF"]
        self.assertEqual(list(cab["palettes"][0]), ["hair", "top2", "skin"])
        self.assertEqual(cab["palettes"][0]["hair"], "#abcdef")

    def test_skips_fighters_without_valid_palettes(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root)
            data = palette_studio.build(root)
        names = set(by_name(data))
        self.assertEqual(names, {"Foo_UMF", "Caburé_UMF", "Terceiro_UMF"})
        self.assertNotIn("NoPal_UMF", names)
        self.assertNotIn("Inval_UMF", names)

    def test_totals(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root)
            data = palette_studio.build(root)
        self.assertEqual(data["totals"], {
            "fighters": 3,
            "palettes": 4,
            "slots": 9,
            "series": 2,
        })

    def test_awakening_accent_accent_fallback_and_none(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root)
            data = palette_studio.build(root)
        fighters = by_name(data)
        self.assertEqual(fighters["Foo_UMF"]["awakening_accent"], "#ffd84a")
        self.assertEqual(fighters["Caburé_UMF"]["awakening_accent"], "#abcdef")
        self.assertIsNone(fighters["Terceiro_UMF"]["awakening_accent"])

    def test_joins_cards_and_catalog_fields(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root)
            data = palette_studio.build(root)
        fighters = by_name(data)
        foo = fighters["Foo_UMF"]
        self.assertEqual(foo["n"], "Foo")
        self.assertEqual(foo["s"], "Série Foo")
        self.assertEqual(foo["color"], "#aabbcc")
        self.assertEqual(foo["preview"], "previews/umf/Foo_UMF.png")
        cab = fighters["Caburé_UMF"]
        self.assertEqual(cab["n"], "Caburé")
        self.assertEqual(cab["s"], "Série Caburé")
        self.assertEqual(cab["color"], "#112233")
        self.assertEqual(cab["preview"], "previews/umf/Caburé_UMF.png")

    def test_deterministic_sorted_utf8_lf_output(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root)
            first = palette_studio.render(palette_studio.build(root))
            second = palette_studio.render(palette_studio.build(root))
        self.assertEqual(first, second)
        self.assertIn("Caburé", first)
        self.assertNotIn("\\u00e9", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))
        self.assertEqual(first, json.dumps(json.loads(first), sort_keys=True, indent=1, ensure_ascii=False) + "\n")
        data = json.loads(first)
        self.assertEqual(data["generated_by"], "tools/palette_studio.py")
        self.assertEqual(data["version"], 1)

    def test_main_write_and_check(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root)
            path = os.path.join(root, "palette-studio.json")
            code, out = quiet_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("wrote palette-studio.json", out)
            self.assertTrue(os.path.exists(path))
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 0)
            self.assertIn("palette-studio.json is up to date", out)
            with open(path, "a", encoding="utf-8") as f:
                f.write("\n")
            with open(path, "rb") as f:
                drifted = f.read()
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date", out)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), drifted)
            os.remove(path)
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertFalse(os.path.exists(path))

    def test_page_and_nav_contract(self):
        root = palette_studio.ROOT
        with open(os.path.join(root, "site", "index.html"), encoding="utf-8") as f:
            index = f.read()
        self.assertEqual(index.count('href="palettes.html"'), 1)
        self.assertIn(
            '<p><a href="palettes.html">Paletas e colorways</a> · as 44 colorways oficiais dos lutadores UMF</p>',
            index,
        )
        with open(os.path.join(root, "site", "palettes.html"), encoding="utf-8") as f:
            page = f.read()
        for needle in (
            "<html lang=\"pt-BR\">",
            ':root{color-scheme:dark;--bg:#120b1c',
            '<p class="mut"><a href="index.html">← Galeria</a></p>',
            '<label class="mut hidecmp" for="q">Buscar lutador, série ou cor</label>',
            'aria-live="polite"',
            'fetch("palette-studio.json")',
            "URLSearchParams",
            "history.replaceState",
            "esc(",
            "plain(",
            "document.currentScript.textContent = \"\";",
            ":focus-visible{outline:3px solid var(--acc);outline-offset:2px}",
            "@media(prefers-reduced-motion:reduce)",
            "main{padding-bottom:96px}",
            "colorways",
        ):
            self.assertIn(needle, page)
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)


if __name__ == "__main__":
    unittest.main()
