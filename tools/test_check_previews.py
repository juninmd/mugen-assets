import json
import os
import shutil
import struct
import tempfile
import unittest
import zipfile

import check_previews

PNG = b"\x89PNG\r\n\x1a\n"


def corrupt_first_deflate_member(path):
    with open(path, "rb") as f:
        data = bytearray(f.read())
    fnlen, exlen = struct.unpack_from("<HH", data, 26)
    start = 30 + fnlen + exlen
    for i in range(start, start + 4):
        data[i] ^= 0xFF
    with open(path, "wb") as f:
        f.write(data)


def make(root, kind, name, members):
    os.makedirs(os.path.join(root, kind), exist_ok=True)
    os.makedirs(os.path.join(root, "previews", kind), exist_ok=True)
    with zipfile.ZipFile(os.path.join(root, kind, name + ".zip"), "w") as zf:
        for m in members:
            zf.writestr(m, "x")
    with open(os.path.join(root, "previews", kind, name + ".png"), "wb") as f:
        f.write(PNG)


class CheckZips(unittest.TestCase):
    def run_check(self, kind, name, members):
        with tempfile.TemporaryDirectory() as root:
            for k in ("chars", "stages"):
                os.makedirs(os.path.join(root, k), exist_ok=True)
            make(root, kind, name, members)
            return check_previews.problems(root)

    def test_valid_char_and_stage(self):
        self.assertEqual(self.run_check("chars", "Ken", ["Ken/Ken.def"]), [])
        self.assertEqual(self.run_check("stages", "Dojo", ["stages/Dojo.def", "stages/Dojo.sff"]), [])

    def test_char_without_def(self):
        self.assertTrue(any("no Ken/Ken.def" in p for p in self.run_check("chars", "Ken", ["Ken/readme.txt"])))

    def test_stage_without_def(self):
        self.assertTrue(any("no stages/*.def" in p for p in self.run_check("stages", "Dojo", ["sound/a.mp3"])))

    def test_unsafe_path(self):
        probs = self.run_check("chars", "Ken", ["Ken/Ken.def", "../evil.txt"])
        self.assertTrue(any("unsafe path" in p for p in probs))

    def test_corrupt_zip(self):
        with tempfile.TemporaryDirectory() as root:
            make(root, "chars", "Ken", ["Ken/Ken.def"])
            os.makedirs(os.path.join(root, "stages"))
            with open(os.path.join(root, "chars", "Ken.zip"), "wb") as f:
                f.write(b"not a zip")
            self.assertTrue(any("unreadable zip" in p for p in check_previews.problems(root)))

    def test_corrupt_deflate_member_is_reported(self):
        with tempfile.TemporaryDirectory() as root:
            for k in ("chars", "stages", "previews/chars"):
                os.makedirs(os.path.join(root, k), exist_ok=True)
            with zipfile.ZipFile(os.path.join(root, "chars", "Ken.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("Ken/Ken.def", "[Files]\nsprite = ken.sff\n" * 20)
            corrupt_first_deflate_member(os.path.join(root, "chars", "Ken.zip"))
            with open(os.path.join(root, "previews", "chars", "Ken.png"), "wb") as f:
                f.write(PNG)
            probs = check_previews.problems(root)
            self.assertTrue(any("unreadable zip: chars/Ken.zip" in p for p in probs))


def make_with(root, kind, name, members):
    """Like make, with file contents (dict name -> text)."""
    make(root, kind, name, [])
    with zipfile.ZipFile(os.path.join(root, kind, name + ".zip"), "w") as zf:
        for m, data in members.items():
            zf.writestr(m, data)


class CheckDefReferences(unittest.TestCase):
    def check(self, kind, name, members):
        with tempfile.TemporaryDirectory() as root:
            for k in ("chars", "stages"):
                os.makedirs(os.path.join(root, k), exist_ok=True)
            make_with(root, kind, name, members)
            warnings = []
            return check_previews.problems(root, warnings), warnings

    def test_char_missing_sprite_fails_the_pr(self):
        probs, _ = self.check("chars", "Ken", {"Ken/Ken.def": "[Files]\nsprite = ken.sff\ncmd = ken.cmd\n", "Ken/ken.cmd": ""})
        self.assertEqual(probs, ["missing file: chars/Ken.zip lacks sprite=ken.sff from Ken.def"])

    def test_char_files_resolve_case_insensitively_and_from_engine(self):
        defs = "[Files]\nsprite = KEN.SFF\nst = states\\ken.cns\nstcommon = common1.cns\npal.defaults = 1\n"
        probs, _ = self.check("chars", "Ken", {"Ken/Ken.def": defs, "Ken/ken.sff": "", "Ken/states/ken.cns": ""})
        self.assertEqual(probs, [])

    def test_stage_missing_sprite_fails(self):
        probs, _ = self.check("stages", "Dojo", {"stages/Dojo.def": "[BGdef]\nspr = dojo.sff\n"})
        self.assertTrue(any("lacks spr=dojo.sff" in p for p in probs))

    def test_stage_missing_music_only_warns(self):
        defs = "[Music]\nbgmusic = sound/dojo.mp3\n[BGdef]\nspr = stages/dojo.sff\n"
        probs, warnings = self.check("stages", "Dojo", {"stages/Dojo.def": defs, "stages/dojo.sff": ""})
        self.assertEqual(probs, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("bgmusic=sound/dojo.mp3", warnings[0])

    def test_zip_over_size_limit_fails(self):
        old = check_previews.MAX_ZIP_BYTES
        check_previews.MAX_ZIP_BYTES = 10
        try:
            probs, _ = self.check("chars", "Ken", {"Ken/Ken.def": "x" * 100})
        finally:
            check_previews.MAX_ZIP_BYTES = old
        self.assertTrue(any(p.startswith("too big: chars/Ken.zip") for p in probs))


class CheckUmf(unittest.TestCase):
    def build(self, root, zip_members, folder_files):
        os.makedirs(os.path.join(root, "umf", "Hero"), exist_ok=True)
        for rel, data in folder_files.items():
            full = os.path.join(root, "umf", "Hero", rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as f:
                f.write(data)
        with zipfile.ZipFile(os.path.join(root, "umf", "Hero.zip"), "w") as zf:
            for arc, data in zip_members.items():
                zf.writestr(arc, data)
        os.makedirs(os.path.join(root, "previews", "umf"), exist_ok=True)
        with open(os.path.join(root, "previews", "umf", "Hero.png"), "wb") as f:
            f.write(PNG)
        for k in ("chars", "stages"):
            os.makedirs(os.path.join(root, k), exist_ok=True)
        return check_previews.problems(root)

    def test_exact_umf_pack_has_meta_instead_of_idle(self):
        files = {"hero.json": b'{"format":"umf/2"}', "sprites/meta.json": b"{}"}
        with tempfile.TemporaryDirectory() as root:
            zipped = {"Hero/" + k: v for k, v in files.items()}
            self.assertEqual(self.build(root, zipped, files), [])

    def test_valid_umf_pack(self):
        files = {"hero.json": b'{"format":"umf/2"}', "sprites/01_idle.png": b"png"}
        with tempfile.TemporaryDirectory() as root:
            zipped = {"Hero/" + k: v for k, v in files.items()}
            self.assertEqual(self.build(root, zipped, files), [])

    def test_umf_fighter_never_depends_on_another_one(self):
        for key in ("extends", "spriteSet"):
            files = {"hero.json": b'{"format":"umf/2","id":"hero","%s":"other"}' % key.encode(), "sprites/meta.json": b"{}"}
            with tempfile.TemporaryDirectory() as root:
                probs = self.build(root, {"Hero/" + k: v for k, v in files.items()}, files)
                self.assertTrue(any(f"takes {key}=other" in p for p in probs), probs)

    def test_umf_form_only_turns_into_a_fighter_that_is_hosted_here(self):
        for target, flagged in (("other", True), ("hero", False), ("friend_umf", False)):
            fighter = {"format": "umf/2", "id": "hero", "abilities": {"forms": [{"id": "last", "character": target}]}}
            files = {"hero.json": json.dumps(fighter).encode(), "sprites/meta.json": b"{}"}
            with tempfile.TemporaryDirectory() as root:
                make_with(root, "umf", "Friend", {"Friend/friend_umf.json": '{"format":"umf/2","id":"friend_umf"}', "Friend/sprites/meta.json": "{}"})
                probs = self.build(root, {"Hero/" + k: v for k, v in files.items()}, files)
                self.assertEqual(any("turns into other with form last" in p for p in probs), flagged, probs)
                self.assertEqual(len(probs), int(flagged), probs)

    def test_umf_fighter_may_name_its_own_sprites(self):
        files = {"hero.json": b'{"format":"umf/2","id":"hero","spriteSet":"hero"}', "sprites/meta.json": b"{}"}
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(self.build(root, {"Hero/" + k: v for k, v in files.items()}, files), [])

    def test_zip_only_umf_pack_without_source_folder(self):
        files = {"hero.json": b'{"format":"umf/2"}', "sprites/01_idle.png": b"png"}
        with tempfile.TemporaryDirectory() as root:
            zipped = {"Hero/" + k: v for k, v in files.items()}
            self.build(root, zipped, files)
            shutil.rmtree(os.path.join(root, "umf", "Hero"))
            self.assertEqual(check_previews.problems(root), [])

    def test_zip_only_umf_pack_still_validates_layout(self):
        with tempfile.TemporaryDirectory() as root:
            self.build(root, {"Hero/hero.json": b'{"format":"nope"}'}, {})
            shutil.rmtree(os.path.join(root, "umf", "Hero"))
            probs = check_previews.problems(root)
            self.assertTrue(any("not a umf fighter" in p for p in probs))
            self.assertTrue(any("01_idle.png" in p for p in probs))

    def test_stale_zip_and_bad_format(self):
        files = {"hero.json": b'{"format":"umf/2"}', "sprites/01_idle.png": b"png"}
        with tempfile.TemporaryDirectory() as root:
            zipped = {"Hero/hero.json": b'{"format":"nope"}', "Hero/sprites/01_idle.png": b"png"}
            probs = self.build(root, zipped, files)
            self.assertTrue(any("not a umf fighter" in p for p in probs))
            self.assertTrue(any("stale zip" in p for p in probs))

    def test_missing_idle_sprite(self):
        files = {"hero.json": b'{"format":"umf/2"}'}
        with tempfile.TemporaryDirectory() as root:
            probs = self.build(root, {"Hero/hero.json": files["hero.json"]}, files)
            self.assertTrue(any("01_idle.png" in p for p in probs))

    def test_layout_checks_umf_paths_case_insensitively(self):
        with tempfile.TemporaryDirectory() as root:
            probs = self.build(root, {"Hero/Hero.JSON": b'{"format":"umf/2"}', "Hero/Sprites/01_IDLE.PNG": b"png"}, {})
            shutil.rmtree(os.path.join(root, "umf", "Hero"))
            self.assertEqual(probs, [])

    def test_non_object_json_is_reported_instead_of_crashing(self):
        with tempfile.TemporaryDirectory() as root:
            probs = self.build(root, {"Hero/hero.json": b"[]"}, {})
            self.assertTrue(any("invalid json: Hero/hero.json (expected an object)" in p for p in probs))

    def test_corrupt_deflate_member_is_reported(self):
        with tempfile.TemporaryDirectory() as root:
            self.build(root, {"Hero/hero.json": b'{"format":"umf/2"}', "Hero/sprites/01_idle.png": b"png"}, {})
            corrupt_first_deflate_member(os.path.join(root, "umf", "Hero.zip"))
            probs = check_previews.problems(root)
            self.assertTrue(any("unreadable zip: umf/Hero.zip" in p for p in probs))


if __name__ == "__main__":
    unittest.main()
