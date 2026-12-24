import json
import os
import tempfile
import unittest
import zipfile

import catalog

PACKS = [
    {"name": "Pack A", "url": "https://example.org/a", "chars": ["Ken"], "stages": ["Dojo*"], "umf": []},
    {"name": "Conversões", "url": "", "chars": [], "stages": [], "umf": ["*_UMF"]},
]
PARITY = "# Parity report: Hero\n\n**Hero: IDENTICAL | data sections identical 9/9 | moves identical 12/12**\n"


def put_zip(root, kind, name, members):
    os.makedirs(os.path.join(root, kind), exist_ok=True)
    with zipfile.ZipFile(os.path.join(root, kind, name + ".zip"), "w") as zf:
        for arc, data in members.items():
            zf.writestr(arc, data)


def repo(root, packs=PACKS):
    os.makedirs(os.path.join(root, "tools"))
    with open(os.path.join(root, "tools", "packs.json"), "w", encoding="utf-8") as f:
        json.dump(packs, f)
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
        f.write("# demo\n\nIntro kept.\n\n## Origem\n\nhand written\n")
    put_zip(root, "chars", "Ken", {"Ken/Ken.def": '[Info]\nname = "Ken M"\nauthor = "Someone"\n'})
    put_zip(root, "stages", "Dojo", {"stages/Dojo.def": "[Music]\nbgmusic = sound/dojo.mp3\n", "sound/dojo.mp3": "m"})
    put_zip(root, "umf", "Hero_UMF", {"Hero_UMF/hero.json": '{"name": "Hero", "author": "A"}', "Hero_UMF/parity.md": PARITY})


class Catalog(unittest.TestCase):
    def test_entries_carry_author_music_pack_and_parity(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            items, errors, _ = catalog.build(root)
        self.assertEqual(errors, [])
        by = {it["name"]: it for it in items}
        self.assertEqual((by["Ken"]["author"], by["Ken"]["title"], by["Ken"]["pack"]), ("Someone", "Ken M", "Pack A"))
        self.assertEqual(by["Dojo"]["music"], "sound/dojo.mp3")
        self.assertEqual(by["Hero_UMF"]["parity"], {"result": "IDENTICAL", "data": "9/9", "moves": "12/12"})
        self.assertEqual(len(by["Ken"]["sha256"]), 64)

    def test_umf_names_and_authors_keep_their_accents(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            put_zip(root, "umf", "Owl_UMF", {"Owl_UMF/owl.json": '{"name": "Caburé", "author": "Mû"}'})
            items, _, _ = catalog.build(root)
        owl = next(it for it in items if it["name"] == "Owl_UMF")
        self.assertEqual((owl["title"], owl["author"]), ("Caburé", "Mû"))

    def test_zip_without_pack_fails_so_credit_is_never_lost(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            put_zip(root, "chars", "Ryu", {"Ryu/Ryu.def": ""})
            _, errors, _ = catalog.build(root)
        self.assertIn("no pack: chars/Ryu.zip is not listed in tools/packs.json", errors)

    def test_pack_entry_matching_nothing_is_reported(self):
        packs = PACKS + [{"name": "Old", "url": "", "chars": ["Gone"], "stages": [], "umf": []}]
        with tempfile.TemporaryDirectory() as root:
            repo(root, packs)
            _, errors, _ = catalog.build(root)
        self.assertTrue(any("stale pack entry: chars 'Gone'" in e for e in errors))

    def test_write_then_check_passes_and_keeps_readme_head(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            self.assertEqual(catalog.main([], root), 0)
            self.assertEqual(catalog.main(["--check"], root), 0)
            text = catalog.read_text(os.path.join(root, "README.md"))
        self.assertTrue(text.startswith("# demo\n\nIntro kept.\n\n<!-- catalog:start -->"))
        self.assertNotIn("hand written", text)
        self.assertIn("## Personagens (1)", text)
        self.assertIn("| [Pack A](https://example.org/a) | 1 chars, 1 stages (1 com música) |", text)
        self.assertIn("paridade IDENTICAL · 12/12 golpes", text)

    def test_check_fails_when_a_zip_is_added_without_regenerating(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            catalog.main([], root)
            put_zip(root, "chars", "Ken", {"Ken/Ken.def": '[Info]\nauthor = "Other"\n'})
            self.assertEqual(catalog.main(["--check"], root), 1)

    def test_gallery_escapes_names_and_quotes_paths(self):
        items = [{"kind": "stages", "name": "Cave(GBA)<b>", "preview": "previews/stages/Cave(GBA)<b>.png"}]
        out = catalog.gallery(items, "stages", 3, 260)
        self.assertIn("Cave%28GBA%29%3Cb%3E.png", out)
        self.assertIn("Cave(GBA)&lt;b&gt;", out)


if __name__ == "__main__":
    unittest.main()
