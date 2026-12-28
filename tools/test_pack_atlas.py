import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack_atlas  # noqa: E402

PACKS = [
    {"name": "Pack A", "short": "A", "url": "https://archive.org/details/a", "chars": [], "stages": ["*"], "umf": ["*"]},
    {"name": "Pack Empty", "short": "Empty", "url": "", "chars": [], "stages": [], "umf": []},
    {"name": "Pack B", "short": "B", "url": "", "chars": ["*"], "stages": [], "umf": []},
]


def item(kind, name, pack, author="Ana", b=1024, music="", preview=None):
    return {
        "kind": kind,
        "name": name,
        "pack": pack,
        "author": author,
        "bytes": b,
        "music": music,
        "preview": preview or f"previews/{kind}/{name}.png",
    }


def repo(root, packs=None, catalog=None):
    os.makedirs(os.path.join(root, "tools"), exist_ok=True)
    with open(os.path.join(root, "tools", "packs.json"), "w", encoding="utf-8") as f:
        json.dump(PACKS if packs is None else packs, f, ensure_ascii=False)
    with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog if catalog is not None else [], f, ensure_ascii=False)


class PackAtlas(unittest.TestCase):
    def test_aggregates_pack_totals_kinds_music_and_keeps_pack_order(self):
        catalog = [
            item("stages", "Dojo", "Pack A", b=2 * 1048576, music="sound/dojo.mp3"),
            item("umf", "Hero_UMF", "Pack A", b=1048576),
            item("chars", "Ken", "Pack B", b=512),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            atlas, errors = pack_atlas.build(root)
        self.assertEqual(errors, [])
        self.assertEqual([p["name"] for p in atlas["packs"]], ["Pack A", "Pack B"])
        a, b = atlas["packs"]
        self.assertEqual((a["zips"], a["bytes"], a["music"]), (2, 3 * 1048576, 1))
        self.assertEqual(a["kinds"], {
            "stages": {"zips": 1, "bytes": 2 * 1048576},
            "umf": {"zips": 1, "bytes": 1048576},
        })
        self.assertEqual((atlas["zips"], atlas["bytes"]), (3, 3 * 1048576 + 512))
        self.assertEqual((b["zips"], b["kinds"]["chars"]["zips"]), (1, 1))

    def test_covers_cycle_kinds_sorted_case_insensitive_max_six(self):
        catalog = [
            item("stages", "zeta", "Pack A"),
            item("stages", "Alpha", "Pack A"),
            item("stages", "beta", "Pack A"),
            item("stages", "Gamma", "Pack A"),
            item("umf", "Hero_UMF", "Pack A"),
            item("umf", "alpha_UMF", "Pack A"),
            item("chars", "Ken", "Pack A"),
            item("chars", "Ann", "Pack A"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            atlas, errors = pack_atlas.build(root)
        self.assertEqual(errors, [])
        covers = atlas["packs"][0]["covers"]
        self.assertEqual(covers, [
            "stages/Alpha.png", "umf/alpha_UMF.png", "chars/Ann.png",
            "stages/beta.png", "umf/Hero_UMF.png", "chars/Ken.png",
        ])
        self.assertEqual(len(covers), 6)
        self.assertEqual(len(set(covers)), 6)

    def test_authors_are_sorted_unique_non_empty_and_keep_accents(self):
        catalog = [
            item("umf", "Cabure_UMF", "Pack A", author="Caburé"),
            item("umf", "Zed_UMF", "Pack A", author="Zed"),
            item("umf", "Empty_UMF", "Pack A", author=""),
            item("umf", "Blank_UMF", "Pack A", author="   "),
            item("umf", "Again_UMF", "Pack A", author="Caburé"),
            item("umf", "Conv_UMF", "Pack A", author="Ana; UMF conversion"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            atlas, errors = pack_atlas.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(atlas["packs"][0]["authors"], ["Ana; UMF conversion", "Caburé", "Zed"])

    def test_url_allows_https_or_empty_and_rejects_other_schemes(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root, packs=[{"name": "Bad", "short": "Bad", "url": "javascript:alert(1)",
                               "chars": [], "stages": [], "umf": []}])
            _, errors = pack_atlas.build(root)
        self.assertTrue(errors)
        for url in ("https://archive.org/details/ok", ""):
            with tempfile.TemporaryDirectory() as root:
                repo(root, packs=[{"name": "Ok", "short": "Ok", "url": url,
                                   "chars": [], "stages": [], "umf": []}])
                _, errors = pack_atlas.build(root)
            self.assertEqual(errors, [])

    def test_invalid_previews_are_rejected(self):
        catalog = [
            item("stages", "A", "Pack A", preview="../x.png"),
            item("stages", "B", "Pack A", preview="https://evil.example/x.png"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            _, errors = pack_atlas.build(root)
        self.assertEqual(len(errors), 2)
        self.assertTrue(all("preview" in e for e in errors))

    def test_unknown_pack_and_invalid_bytes_are_rejected(self):
        catalog = [
            item("stages", "A", "Pack A", b=True),
            item("stages", "B", "Pack A", b=0),
            item("stages", "C", "Pack A", b="12"),
            item("stages", "D", "Missing Pack"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            _, errors = pack_atlas.build(root)
        self.assertEqual(len(errors), 4)
        self.assertTrue(any("unknown pack" in e for e in errors))
        self.assertEqual(sum("bytes" in e for e in errors), 3)

    def test_main_writes_and_checks_then_fails_on_corruption(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=[item("stages", "Dojo", "Pack A")])
            self.assertEqual(pack_atlas.main([], root), 0)
            self.assertTrue(os.path.exists(os.path.join(root, "pack-atlas.json")))
            self.assertEqual(pack_atlas.main(["--check"], root), 0)
            path = os.path.join(root, "pack-atlas.json")
            with open(path, "a", encoding="utf-8") as f:
                f.write(" ")
            self.assertEqual(pack_atlas.main(["--check"], root), 1)

    def test_build_is_deterministic_and_utf8(self):
        catalog = [
            item("umf", "Cabure_UMF", "Pack A", author="Caburé", preview="previews/umf/Cabure_UMF.png"),
            item("stages", "Dojo", "Pack A", author="Mû"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            first, errors = pack_atlas.build(root)
            second, _ = pack_atlas.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(pack_atlas.render(first), pack_atlas.render(second))
        self.assertIn("Caburé", pack_atlas.render(first))
        self.assertEqual(pack_atlas.render(first).encode("utf-8").decode("utf-8"), pack_atlas.render(first))


if __name__ == "__main__":
    unittest.main()
