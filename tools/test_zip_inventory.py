import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zip_inventory  # noqa: E402

SHA = "a" * 64


def put_zip(root, rel, files, compress=zipfile.ZIP_DEFLATED):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=compress) as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    with open(path, "rb") as f:
        raw = f.read()
    return os.path.getsize(path), hashlib.sha256(raw).hexdigest()


def item(kind, name, pack="Pack A", size=1024, sha=SHA, rel=None, preview=None):
    return {
        "kind": kind,
        "name": name,
        "pack": pack,
        "author": "Ana",
        "title": name,
        "music": "",
        "bytes": size,
        "sha256": sha,
        "zip": rel or f"{kind}/{name}.zip",
        "preview": preview or f"previews/{kind}/{name}.png",
    }


def repo(root, zips=None, mutate=None):
    catalog = []
    for kind, name, files in zips or []:
        safe = name.replace("é", "e")
        rel = f"{kind}/{safe}.zip"
        size, sha = put_zip(root, rel, files)
        entry = item(kind, name, size=size, sha=sha, rel=rel)
        if mutate:
            mutate(entry)
        catalog.append(entry)
    with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False)
    return catalog


class ZipInventory(unittest.TestCase):
    def test_extension_category_aggregation_and_ratio(self):
        files = {
            "X/a.png": b"1234",
            "X/b.png": b"12",
            "X/sound.ogg": b"12345678",
            "X/mp3.mp3": b"1234",
            "X/s.wav": b"12",
            "X/readme.txt": b"hello",
            "X/data.json": b"{}",
            "X/notes.md": b"# x",
            "X/pal.act": b"0000",
            "X/X.def": b"[Info]",
            "X/X.sff": b"123",
            "X/model.glb": b"1234567890",
            "X/other.bin": b"1",
        }
        with tempfile.TemporaryDirectory() as root:
            repo(root, [("umf", "Hero_UMF", files)])
            data, errors = zip_inventory.build(root)
        self.assertEqual(errors, [])
        z = data["zips"][0]
        self.assertEqual(z["files"], len(files))
        self.assertEqual(z["rawBytes"], sum(len(v) for v in files.values()))
        self.assertEqual(z["ext"], {
            "act": 1, "bin": 1, "def": 1, "glb": 1, "json": 1, "md": 1, "mp3": 1,
            "ogg": 1, "png": 2, "sff": 1, "txt": 1, "wav": 1,
        })
        self.assertEqual(z["cats"], {
            "audio": 3, "data": 4, "defs": 2, "model3d": 1, "other": 1, "sprites": 2,
        })
        self.assertEqual(z["ratio"], round(z["rawBytes"] / z["bytes"], 2))
        t = data["totals"]
        self.assertEqual((t["zips"], t["files"], t["bytes"], t["rawBytes"]),
                         (1, len(files), z["bytes"], z["rawBytes"]))

    def test_largest_and_excerpt_sanitization(self):
        lines = ["", "  \t ", "Primeira linha\x00\x01 com controle", "", "Segunda", "Terceira",
                 "Quarta", "Quinta", "Sexta", "Sétima", "Oitava", "Nona"]
        files = {f"X/f{i}.txt": b"x" * (i + 1) for i in range(7)}
        files["X/README.txt"] = "\n".join(lines).encode("utf-8")
        files["X/long.bin"] = b"y" * 100
        with tempfile.TemporaryDirectory() as root:
            repo(root, [("umf", "Hero_UMF", files)])
            data, errors = zip_inventory.build(root)
        self.assertEqual(errors, [])
        z = data["zips"][0]
        self.assertEqual(len(z["largest"]), 5)
        sizes = [f["bytes"] for f in z["largest"]]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertEqual(z["largest"][0]["path"], "X/long.bin")
        self.assertEqual(z["largest"][0]["ext"], "bin")
        ex = z["excerpt"]
        self.assertNotIn("\x00", ex)
        self.assertNotIn("\x01", ex)
        self.assertNotIn("\t", ex)
        self.assertEqual(ex.splitlines(), ["Primeira linha com controle", "Segunda", "Terceira",
                                           "Quarta", "Quinta", "Sexta", "Sétima", "Oitava"])
        self.assertLessEqual(len(ex), 240)

        long_text = "\n".join(["a" * 300, "b" * 100])
        with tempfile.TemporaryDirectory() as root:
            repo(root, [("stages", "Long", {"Long/Stage.def": long_text.encode()})])
            data, errors = zip_inventory.build(root)
        self.assertEqual(errors, [])
        self.assertLessEqual(len(data["zips"][0]["excerpt"]), 240)
        self.assertEqual(data["zips"][0]["excerpt"], "a" * 240)

    def test_flags_and_totals_with_accented_name(self):
        light = {"A/x.png": b"1" * 100}
        heavy = {f"A/f{i}.png": b"1" * 2000 for i in range(6)}
        with tempfile.TemporaryDirectory() as root:
            # Hand-built catalog: compressibility keeps the zip small, so set
            # catalog sizes to hit the light/heavy thresholds exactly.
            catalog = []
            for name, files, size in [("Leve", light, 999_999), ("Caburé_UMF", heavy, 10_000_001),
                                      ("Mid", {"M/x.png": b"x"}, 5_000_000)]:
                rel = f"umf/{name.replace('é', 'e')}.zip"
                put_zip(root, rel, files)
                catalog.append(item("umf", name, size=size, rel=rel, preview=f"previews/umf/{name}.png"))
            catalog[1]["sha256"] = "b" * 64
            with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
                json.dump(catalog, f, ensure_ascii=False)
            data, errors = zip_inventory.build(root)
        self.assertEqual(errors, [])
        by = {z["name"]: z for z in data["zips"]}
        self.assertEqual(by["Leve"]["flags"], {"3d": False, "voice": False, "light": True, "heavy": False})
        self.assertEqual(by["Caburé_UMF"]["flags"]["heavy"], True)
        self.assertEqual(by["Mid"]["flags"], {"3d": False, "voice": False, "light": False, "heavy": False})
        t = data["totals"]
        self.assertEqual((t["zips"], t["threeD"], t["light"], t["heavy"]), (3, 0, 1, 1))
        self.assertEqual(t["maxRatio"], max(z["ratio"] for z in data["zips"]))

    def test_3d_and_voice_flags(self):
        files = {"Hero/model.glb": b"glb", "Hero/sprites/voice.json": b"{}", "Hero/sprites/voice.ogg": b"o"}
        with tempfile.TemporaryDirectory() as root:
            repo(root, [("umf", "Hero_UMF", files)])
            data, errors = zip_inventory.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["zips"][0]["flags"]["3d"], True)
        self.assertEqual(data["zips"][0]["flags"]["voice"], True)
        self.assertEqual(data["totals"]["threeD"], 1)

    def test_rejects_unsafe_zip_entries(self):
        for bad in ("X/../evil.png", "/abs/x.png", "X\\evil.png", "C:\\x.png"):
            with tempfile.TemporaryDirectory() as root:
                path = os.path.join(root, "umf", "Hero_UMF.zip")
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with zipfile.ZipFile(path, "w") as zf:
                    zf.writestr("X/ok.png", b"ok")
                    zf.writestr(zipfile.ZipInfo(bad), b"x")
                size = os.path.getsize(path)
                with open(path, "rb") as f:
                    sha = hashlib.sha256(f.read()).hexdigest()
                with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
                    json.dump([item("umf", "Hero_UMF", size=size, sha=sha, rel="umf/Hero_UMF.zip")], f)
                data, errors = zip_inventory.build(root)
            self.assertTrue(errors, bad)
            self.assertEqual(data["zips"], [])
            self.assertIn("unsafe entry", errors[0])

    def test_rejects_missing_corrupt_bad_path_and_bad_sha(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "umf"))
            with open(os.path.join(root, "umf", "Corrupt.zip"), "wb") as f:
                f.write(b"not a zip")
            with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
                json.dump([
                    item("umf", "Missing", rel="umf/Missing.zip"),
                    item("umf", "Corrupt", size=10, rel="umf/Corrupt.zip"),
                    item("umf", "Src", rel="src/Src.zip"),
                    item("umf", "Abs", rel="/tmp/Abs.zip"),
                    item("umf", "Sha", rel="umf/Missing.zip", sha="xyz"),
                ], f)
            data, errors = zip_inventory.build(root)
        self.assertEqual(len(errors), 5)
        self.assertEqual(data["zips"], [])
        self.assertTrue(any("missing or corrupt" in e for e in errors))
        self.assertTrue(any("bad zip path" in e for e in errors))
        self.assertTrue(any("bad sha256" in e for e in errors))

    def test_main_write_check_drift_missing_and_out(self):
        with tempfile.TemporaryDirectory() as root, contextlib.redirect_stdout(io.StringIO()) as out:
            repo(root, [("stages", "Dojo", {"Dojo/Dojo.def": b"[Info]"})])
            artifact = os.path.join(root, "zip-inventory.json")
            self.assertEqual(zip_inventory.main([], root), 0)
            self.assertTrue(os.path.exists(artifact))
            self.assertEqual(zip_inventory.main(["--check"], root), 0)
            with open(artifact, "a", encoding="utf-8") as f:
                f.write(" ")
            with open(artifact, "rb") as f:
                drifted = f.read()
            self.assertEqual(zip_inventory.main(["--check"], root), 1)
            with open(artifact, "rb") as f:
                self.assertEqual(f.read(), drifted)
            os.remove(artifact)
            self.assertEqual(zip_inventory.main(["--check"], root), 1)
            self.assertFalse(os.path.exists(artifact))
            other = os.path.join(root, "other.json")
            self.assertEqual(zip_inventory.main(["--out", other], root), 0)
            self.assertTrue(os.path.exists(other))
            self.assertFalse(os.path.exists(artifact))
        self.assertIn("zip-inventory: OK (1 zips, 1 files", out.getvalue())

    def test_deterministic_utf8_sorted_keys_and_lf(self):
        files = {"Caburé_UMF/sprites/01_idle.png": b"x", "Caburé_UMF/README.txt": "Olá, Caburé!".encode()}
        with tempfile.TemporaryDirectory() as root:
            repo(root, [("umf", "Caburé_UMF", files)])
            first, errors = zip_inventory.build(root)
            second, _ = zip_inventory.build(root)
        self.assertEqual(errors, [])
        a, b = zip_inventory.render(first), zip_inventory.render(second)
        self.assertEqual(a, b)
        self.assertIn("Caburé", a)
        self.assertNotIn("\r", a)
        self.assertTrue(a.endswith("\n"))
        self.assertIn('"cats"', a)
        self.assertLess(a.index('"cats"'), a.index('"files"'))
        self.assertEqual(a.encode("utf-8").decode("utf-8"), a)

    def test_empty_catalog_is_an_error(self):
        with tempfile.TemporaryDirectory() as root, contextlib.redirect_stdout(io.StringIO()) as out:
            with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
                json.dump([], f)
            data, errors = zip_inventory.build(root)
            self.assertEqual(zip_inventory.main([], root), 1)
            self.assertFalse(os.path.exists(os.path.join(root, "zip-inventory.json")))
        self.assertTrue(errors)
        self.assertEqual(data["zips"], [])
        self.assertIn("zip-inventory: FAIL (1)", out.getvalue())


if __name__ == "__main__":
    unittest.main()
