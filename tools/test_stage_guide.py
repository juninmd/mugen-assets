import json
import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import install_plan  # noqa: E402
import stage_guide  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16


def stage_def(declared=""):
    return "[Info]\nauthor = Ana\ndisplayname = Dojo\n[Music]\nbgmusic = " + declared + "\n"


def write_zip(root, name, declared="", audio=None, files=None):
    os.makedirs(os.path.join(root, "stages"), exist_ok=True)
    path = os.path.join(root, "stages", name + ".zip")
    entries = {"stages/" + name + ".def": stage_def(declared)}
    if audio is not None:
        entries[declared.replace("\\", "/")] = audio
    entries.update(files or {})
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for arc, data in entries.items():
            zf.writestr(arc, data)
    return path


def init_repo(root, pack_names=("Pack A", "Pack B")):
    for folder in ("tools", "stages", "previews/stages", "install"):
        os.makedirs(os.path.join(root, folder), exist_ok=True)
    packs = [
        {"name": name, "short": name, "url": "", "chars": [], "stages": ["*"], "umf": []}
        for name in pack_names
    ]
    with open(os.path.join(root, "tools", "packs.json"), "w", encoding="utf-8") as f:
        json.dump(packs, f, ensure_ascii=False)
    for index, name in enumerate(pack_names):
        script = os.path.join(root, "install", install_plan.slug(name, index) + ".sh")
        with open(script, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n")
    save_catalog(root, [])
    return packs


def save_catalog(root, catalog):
    with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False)


def load_catalog(root):
    with open(os.path.join(root, "catalog.json"), encoding="utf-8") as f:
        return json.load(f)


def add_stage(root, catalog, name, pack, declared="", audio=None, author="Ana",
              title="Dojo", music=None, preview=None, zip_path=None):
    if zip_path is None:
        path = write_zip(root, name, declared, audio)
        zip_path = "stages/" + name + ".zip"
    else:
        path = os.path.join(root, zip_path)
    preview = preview or "previews/stages/" + name + ".png"
    preview_file = os.path.join(root, preview)
    os.makedirs(os.path.dirname(preview_file), exist_ok=True)
    with open(preview_file, "wb") as f:
        f.write(PNG)
    entry = {
        "kind": "stages",
        "name": name,
        "pack": pack,
        "author": author,
        "title": title,
        "music": (declared if audio is not None else "") if music is None else music,
        "bytes": os.path.getsize(path) if os.path.isfile(path) else 1024,
        "preview": preview,
        "zip": zip_path,
    }
    catalog.append(entry)
    save_catalog(root, catalog)
    return entry


class StageGuide(unittest.TestCase):
    def test_inspect_zip_classifies_ok_silent_and_missing(self):
        with tempfile.TemporaryDirectory() as root:
            ok = write_zip(root, "Dojo", "sound/dojo.mp3", b"ID3audio")
            silent = write_zip(root, "Quiet", "", None)
            missing = write_zip(root, "Magneto", "sound/magneto.mp3", None)
            ok_info, ok_err = stage_guide.inspect_zip(ok, "Dojo")
            silent_info, silent_err = stage_guide.inspect_zip(silent, "Quiet")
            missing_info, missing_err = stage_guide.inspect_zip(missing, "Magneto")
        self.assertEqual((ok_err, silent_err, missing_err), ([], [], []))
        self.assertEqual(ok_info["status"], "ok")
        self.assertEqual(ok_info["declared"], "sound/dojo.mp3")
        self.assertEqual(ok_info["music"], "sound/dojo.mp3")
        self.assertEqual(silent_info["status"], "silent")
        self.assertEqual((silent_info["declared"], silent_info["music"]), ("", ""))
        self.assertEqual(missing_info["status"], "missing")
        self.assertEqual(missing_info["declared"], "sound/magneto.mp3")
        self.assertEqual(missing_info["music"], "")

    def test_inspect_zip_mp3_ogg_sizes_and_rejects_bad_format_or_empty(self):
        with tempfile.TemporaryDirectory() as root:
            mp3 = write_zip(root, "Mp3", "sound/a.mp3", b"abc")
            ogg = write_zip(root, "Ogg", "sound/b.ogg", b"12345")
            bad = write_zip(root, "Bad", "sound/c.txt", b"abc")
            empty = write_zip(root, "Empty", "sound/d.mp3", b"")
            mp3_info, mp3_err = stage_guide.inspect_zip(mp3, "Mp3")
            ogg_info, ogg_err = stage_guide.inspect_zip(ogg, "Ogg")
            bad_info, bad_err = stage_guide.inspect_zip(bad, "Bad")
            empty_info, empty_err = stage_guide.inspect_zip(empty, "Empty")
        self.assertEqual((mp3_err, ogg_err), ([], []))
        self.assertEqual((mp3_info["format"], mp3_info["track_bytes"]), ("mp3", 3))
        self.assertEqual((ogg_info["format"], ogg_info["track_bytes"]), ("ogg", 5))
        self.assertEqual((bad_info["format"], bad_info["track_bytes"]), ("txt", 3))
        self.assertTrue(bad_err)
        self.assertEqual(empty_info["track_bytes"], 0)
        self.assertTrue(empty_err)

    def test_build_joins_repo_orders_by_pack_and_name_and_omits_umf(self):
        with tempfile.TemporaryDirectory() as root:
            # Pack B is index 0, Pack A is index 1: order follows tools/packs.json.
            init_repo(root, ("Pack B", "Pack A"))
            catalog = []
            add_stage(root, catalog, "Zeta", "Pack A", "sound/z.mp3", b"zzz",
                      author="Caburé", title="Zeta Stage")
            add_stage(root, catalog, "Alpha", "Pack B", "", None,
                      author="", title="Alpha Stage")
            add_stage(root, catalog, "Beta", "Pack A", "", None, title="Beta Stage")
            catalog.append({
                "kind": "umf", "name": "Hero_UMF", "pack": "Pack A", "author": "Ana",
                "bytes": 100, "music": "", "preview": "previews/umf/Hero_UMF.png",
                "zip": "umf/Hero_UMF.zip",
            })
            save_catalog(root, catalog)
            doc, errors = stage_guide.build(root)
        self.assertEqual(errors, [])
        self.assertEqual([it["name"] for it in doc["items"]], ["Alpha", "Beta", "Zeta"])
        self.assertEqual(doc["stages"], 3)
        self.assertEqual(doc["statuses"], {"missing": 0, "ok": 1, "silent": 2})
        self.assertEqual(doc["formats"], {"mp3": 1})
        self.assertEqual(doc["tracks"], 1)
        self.assertEqual(doc["track_bytes"], 3)
        beta, zeta = doc["items"][1], doc["items"][2]
        self.assertEqual(beta["author"], "Ana")
        self.assertEqual(beta["title"], "Beta Stage")
        self.assertEqual(beta["pack"], "Pack A")
        self.assertEqual(beta["preview"], "previews/stages/Beta.png")
        self.assertEqual(beta["script"], "install/02-pack-a.sh")
        self.assertIn("pack a", beta["t"])
        self.assertEqual(zeta["author"], "Caburé")
        self.assertEqual(zeta["title"], "Zeta Stage")
        self.assertIn("cabure", zeta["t"])
        self.assertEqual(zeta["declared"], "sound/z.mp3")
        self.assertEqual(zeta["music"], "sound/z.mp3")
        self.assertEqual(zeta["format"], "mp3")
        self.assertEqual(zeta["track_bytes"], 3)
        self.assertIn("sound z mp3", zeta["t"])
        self.assertIn("ok", zeta["t"])

    def test_script_uses_install_plan_slug_and_fails_when_missing_or_unsafe(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ("Pack A", "Dragon Ball x Naruto"))
            catalog = []
            add_stage(root, catalog, "Dojo", "Dragon Ball x Naruto", "sound/dojo.mp3", b"abc")
            doc, errors = stage_guide.build(root)
            expected = "install/" + install_plan.slug("Dragon Ball x Naruto", 1) + ".sh"
            self.assertEqual(errors, [])
            self.assertEqual(doc["items"][0]["script"], expected)
            os.remove(os.path.join(root, expected))
            _, errors = stage_guide.build(root)
            self.assertTrue(any("missing script" in e for e in errors))
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ("!!!",))
            catalog = []
            add_stage(root, catalog, "Dojo", "!!!", "", None)
            _, errors = stage_guide.build(root)
        self.assertTrue(any("unsafe script" in e for e in errors))

    def test_build_fails_on_music_drift_with_catalog(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root)
            catalog = []
            add_stage(root, catalog, "Drift", "Pack A", "sound/x.mp3", None, music="sound/x.mp3")
            _, errors = stage_guide.build(root)
        self.assertTrue(any("music drift" in e for e in errors))
        with tempfile.TemporaryDirectory() as root:
            init_repo(root)
            catalog = []
            add_stage(root, catalog, "Drift", "Pack A", "sound/x.mp3", b"abc", music="")
            _, errors = stage_guide.build(root)
        self.assertTrue(any("music drift" in e for e in errors))

    def test_rejects_unsafe_paths_and_plain_normalizes(self):
        bad_values = ["../x", "a/b", "https://x", "<x>", "javascript:alert(1)"]
        for field in ("name", "zip", "preview", "music"):
            for value in bad_values:
                with self.subTest(field=field, value=value), tempfile.TemporaryDirectory() as root:
                    init_repo(root)
                    catalog = []
                    entry = add_stage(root, catalog, "Dojo", "Pack A", "sound/dojo.mp3", b"abc")
                    if field == "name":
                        entry["name"] = value
                    elif field == "zip":
                        entry["zip"] = value
                    elif field == "preview":
                        entry["preview"] = value
                    else:
                        entry["music"] = value
                    save_catalog(root, catalog)
                    _, errors = stage_guide.build(root)
                    self.assertTrue(errors, f"{field}={value!r} was accepted")
        self.assertEqual(stage_guide.plain("Amy_s_Room"), "amy s room")
        self.assertEqual(stage_guide.plain("Caburé"), "cabure")
        self.assertEqual(stage_guide.plain("A-B_C"), "a b c")

    def test_main_writes_checks_and_fails_without_overwriting(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root)
            catalog = []
            add_stage(root, catalog, "Dojo", "Pack A", "sound/dojo.mp3", b"audio")
            self.assertEqual(stage_guide.main([], root), 0)
            path = os.path.join(root, "stage-guide.json")
            self.assertTrue(os.path.isfile(path))
            self.assertEqual(stage_guide.main(["--check"], root), 0)
            with open(path, "rb") as f:
                original = f.read()
            catalog[0]["title"] = "Changed"
            save_catalog(root, catalog)
            self.assertEqual(stage_guide.main(["--check"], root), 1)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), original)
            catalog[0]["title"] = "Dojo"
            save_catalog(root, catalog)
            write_zip(root, "Dojo", "sound/dojo.mp3", b"much longer audio content")
            self.assertEqual(stage_guide.main(["--check"], root), 1)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), original)

    def test_check_fails_when_artifact_is_missing(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root)
            catalog = []
            add_stage(root, catalog, "Dojo", "Pack A", "", None)
            path = os.path.join(root, "stage-guide.json")
            self.assertEqual(stage_guide.main(["--check"], root), 1)
            self.assertFalse(os.path.exists(path))

    def test_output_is_deterministic_utf8_lf_with_sorted_keys(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root)
            catalog = []
            add_stage(root, catalog, "Dojo", "Pack A", "sound/dojo.mp3", b"abc",
                      author="Caburé", title="Dojo")
            doc, errors = stage_guide.build(root)
            self.assertEqual(errors, [])
            first = stage_guide.render(doc)
            second = stage_guide.render(stage_guide.build(root)[0])
            self.assertEqual(first, second)
            self.assertEqual(stage_guide.main([], root), 0)
            path = os.path.join(root, "stage-guide.json")
            with open(path, "rb") as f:
                data = f.read()
            with open(path, encoding="utf-8", newline="") as f:
                text = f.read()
            self.assertEqual(data, first.encode("utf-8"))
            self.assertIn("Caburé", text)
            self.assertNotIn("\\u00e9", text)
            self.assertNotIn("\r", text)
            self.assertTrue(text.endswith("\n"))
            self.assertIn('\n   "author": "Caburé",', text)
            start = text.index('"items"')
            self.assertLess(text.index('"author"', start), text.index('"bytes"', start))
            self.assertEqual(stage_guide.main([], root), 0)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), data)


if __name__ == "__main__":
    unittest.main()
