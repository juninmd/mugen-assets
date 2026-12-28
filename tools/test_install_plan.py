import contextlib
import functools
import hashlib
import http.server
import io
import json
import os
import subprocess
import tempfile
import threading
import unittest

import install_plan


def entry(name, data, pack="Pack A", kind="umf"):
    return {
        "kind": kind,
        "name": name,
        "pack": pack,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "zip": f"{kind}/{name}.zip",
    }


def write_repo(root, catalog, packs):
    os.makedirs(os.path.join(root, "tools"), exist_ok=True)
    with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f)
    with open(os.path.join(root, "tools", "packs.json"), "w", encoding="utf-8") as f:
        json.dump(packs, f)


def quiet_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = install_plan.main(argv, root)
    return code, out.getvalue()


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class InstallPlan(unittest.TestCase):
    def test_deterministic_script_for_two_zips_and_sh_syntax(self):
        with tempfile.TemporaryDirectory() as root:
            catalog = [entry("A_UMF", b"alpha"), entry("B_UMF", b"beta")]
            packs = [{"name": "Pack A", "url": "", "chars": [], "stages": [], "umf": ["*_UMF"]}]
            write_repo(root, catalog, packs)
            self.assertEqual(quiet_main([], root)[0], 0)
            folder = os.path.join(root, "install")
            script = os.path.join(folder, "01-pack-a.sh")
            first = read_bytes(script)
            self.assertEqual(quiet_main([], root)[0], 0)
            self.assertEqual(first, read_bytes(script))
            text = first.decode("utf-8")
            self.assertTrue(text.startswith("#!/bin/sh\n# Gerado por tools/install_plan.py"))
            self.assertIn('fetch "umf/A_UMF.zip" "umf/A_UMF.zip" "' + catalog[0]["sha256"] + '" 5', text)
            self.assertIn('echo "pronto: 2 zips verificados em $out"', text)
            self.assertEqual(os.stat(script).st_mode & 0o777, 0o755)
            self.assertIn("all.sh", os.listdir(folder))
            self.assertEqual(subprocess.run(["sh", "-n", script]).returncode, 0)
            self.assertEqual(subprocess.run(["sh", "-n", os.path.join(folder, "all.sh")]).returncode, 0)
            self.assertEqual(quiet_main(["--check"], root), (0, "install: OK (2 scripts, 2 zips)\n"))

    def test_check_passes_after_write_and_fails_on_drift_and_unknown_file(self):
        with tempfile.TemporaryDirectory() as root:
            catalog = [entry("A_UMF", b"alpha")]
            packs = [{"name": "Pack A", "url": "", "chars": [], "stages": [], "umf": ["A_UMF"]}]
            write_repo(root, catalog, packs)
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("missing: install/all.sh", out)
            self.assertEqual(quiet_main([], root)[0], 0)
            self.assertEqual(quiet_main(["--check"], root)[0], 0)
            script = os.path.join(root, "install", "01-pack-a.sh")
            with open(script, "a", encoding="utf-8") as f:
                f.write("# drift\n")
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date: install/01-pack-a.sh", out)
            self.assertEqual(quiet_main([], root)[0], 0)
            with open(os.path.join(root, "install", "extra.sh"), "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\n")
            code, out = quiet_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("unknown file: install/extra.sh", out)

    def test_rejects_invalid_entries_selection_and_unknown_pack_or_name(self):
        good = entry("A_UMF", b"alpha")
        bad_sha = dict(good, sha256="ABC")
        for path in ("../evil.zip", "/abs/umf/A.zip", "umf/../evil.zip", "umf/A B.zip", "umf/x;rm.zip"):
            bad = dict(good, zip=path)
            text, errors = install_plan.render_script([bad])
            self.assertEqual(text, "")
            self.assertTrue(any("invalid zip path" in e for e in errors), path)
        for size in (0, -5, True, "5"):
            bad = dict(good, bytes=size)
            _, errors = install_plan.render_script([bad])
            self.assertTrue(any("invalid bytes" in e for e in errors), size)
        _, errors = install_plan.render_script([bad_sha])
        self.assertTrue(any("invalid sha256" in e for e in errors))
        _, errors = install_plan.render_script([good, dict(good)])
        self.assertTrue(any("duplicate zip" in e for e in errors))
        _, errors = install_plan.render_script([])
        self.assertIn("empty selection", errors)
        with tempfile.TemporaryDirectory() as root:
            write_repo(root, [good], [{"name": "Pack A", "url": "", "chars": [], "stages": [], "umf": ["A_UMF"]}])
            code, out = quiet_main(["--pack", "Nope", "--out", os.path.join(root, "x.sh")], root)
            self.assertEqual(code, 1)
            self.assertIn("unknown pack: Nope", out)
            code, out = quiet_main(["--names", "Nope", "--out", os.path.join(root, "x.sh")], root)
            self.assertEqual(code, 1)
            self.assertIn("unknown name: Nope", out)
            with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
                json.dump([], f)
            self.assertEqual(quiet_main([], root)[0], 1)

    def test_url_encodes_parentheses_and_plus(self):
        catalog = [
            entry("DarkCerebro-X3TOG(GBA)_1.1Zoom", b"x", kind="stages"),
            entry("Plus+Name(1)", b"y", kind="stages"),
        ]
        text, errors = install_plan.render_script(catalog)
        self.assertEqual(errors, [])
        self.assertIn('fetch "stages/DarkCerebro-X3TOG(GBA)_1.1Zoom.zip" '
                      '"stages/DarkCerebro-X3TOG%28GBA%29_1.1Zoom.zip"', text)
        self.assertIn('"stages/Plus%2BName%281%29.zip"', text)

    def test_end_to_end_http_install_is_verified_idempotent_and_rejects_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "repo")
            fixture = os.path.join(tmp, "fixture")
            outdir = os.path.join(tmp, "installed")
            os.makedirs(os.path.join(fixture, "umf"))
            data_a, data_b = b"zip-alpha-bytes", b"zip-beta-bytes-longer"
            for name, data in (("A_UMF", data_a), ("B_UMF", data_b)):
                with open(os.path.join(fixture, "umf", name + ".zip"), "wb") as f:
                    f.write(data)
            catalog = [entry("A_UMF", data_a), entry("B_UMF", data_b)]
            packs = [{"name": "Pack A", "url": "", "chars": [], "stages": [], "umf": ["*_UMF"]}]
            write_repo(root, catalog, packs)
            script = os.path.join(tmp, "plan.sh")
            self.assertEqual(quiet_main(["--names", "A_UMF", "--names", "B_UMF", "--out", script], root)[0], 0)
            handler = functools.partial(Handler, directory=fixture)
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            env = dict(os.environ, MUGEN_ASSETS_BASE=f"http://127.0.0.1:{server.server_address[1]}")
            try:
                first = subprocess.run(["sh", script, outdir], env=env, capture_output=True, text=True, timeout=30)
                self.assertEqual(first.returncode, 0, first.stderr)
                self.assertEqual(first.stdout.count("ok      "), 2)
                self.assertEqual(first.stdout.strip().splitlines()[-1], f"pronto: 2 zips verificados em {outdir}")
                self.assertEqual(read_bytes(os.path.join(outdir, "umf", "A_UMF.zip")), data_a)
                self.assertEqual(read_bytes(os.path.join(outdir, "umf", "B_UMF.zip")), data_b)
                again = subprocess.run(["sh", script, outdir], env=env, capture_output=True, text=True, timeout=30)
                self.assertEqual(again.returncode, 0, again.stderr)
                self.assertEqual(again.stdout.count("ja presente"), 2)
                with open(os.path.join(fixture, "umf", "B_UMF.zip"), "wb") as f:
                    f.write(b"tampered-with-different-length")
                bad_dir = os.path.join(tmp, "installed-bad")
                bad = subprocess.run(["sh", script, bad_dir], env=env, capture_output=True, text=True, timeout=30)
                self.assertNotEqual(bad.returncode, 0)
                self.assertIn("erro: sha256 de umf/B_UMF.zip nao confere", bad.stderr)
                self.assertFalse(os.path.exists(os.path.join(bad_dir, "umf", "B_UMF.zip")))
                self.assertTrue(os.path.exists(os.path.join(bad_dir, "umf", "A_UMF.zip")))
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=5)

    def test_size_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "repo")
            fixture = os.path.join(tmp, "fixture")
            data = b"size-check"
            os.makedirs(os.path.join(fixture, "umf"))
            with open(os.path.join(fixture, "umf", "A_UMF.zip"), "wb") as f:
                f.write(data)
            catalog = [dict(entry("A_UMF", data), bytes=len(data) + 1)]
            write_repo(root, catalog, [{"name": "Pack A", "url": "", "chars": [], "stages": [], "umf": ["A_UMF"]}])
            script = os.path.join(tmp, "plan.sh")
            self.assertEqual(quiet_main(["--names", "A_UMF", "--out", script], root)[0], 0)
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=fixture))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            env = dict(os.environ, MUGEN_ASSETS_BASE=f"http://127.0.0.1:{server.server_address[1]}")
            try:
                bad = subprocess.run(["sh", script, os.path.join(tmp, "out")], env=env,
                                     capture_output=True, text=True, timeout=30)
                self.assertNotEqual(bad.returncode, 0)
                self.assertIn("erro: tamanho de umf/A_UMF.zip nao confere", bad.stderr)
                self.assertFalse(os.path.exists(os.path.join(tmp, "out", "umf", "A_UMF.zip")))
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=5)

    def test_slug_is_stable_for_unicode_and_never_collides(self):
        self.assertEqual(install_plan.slug("Ação & Coração", 0), "01-acao-coracao")
        self.assertEqual(install_plan.slug("Ação & Coração", 0), install_plan.slug("Ação & Coração", 0))
        self.assertNotEqual(install_plan.slug("Ação", 0), install_plan.slug("Acao", 1))
        self.assertEqual(install_plan.slug("x" * 80, 2), "03-" + "x" * 48)
        self.assertEqual(install_plan.slug("Choujin's Mugen Stuff", 5), "06-choujin-s-mugen-stuff")
        with tempfile.TemporaryDirectory() as root:
            catalog = [entry("A_UMF", b"a", pack="Áção"), entry("B_UMF", b"b", pack="Acao")]
            packs = [
                {"name": "Áção", "url": "", "chars": [], "stages": [], "umf": ["A_UMF"]},
                {"name": "Acao", "url": "", "chars": [], "stages": [], "umf": ["B_UMF"]},
            ]
            write_repo(root, catalog, packs)
            self.assertEqual(quiet_main([], root)[0], 0)
            names = sorted(os.listdir(os.path.join(root, "install")))
            self.assertEqual(names, ["01-acao.sh", "02-acao.sh", "all.sh"])

    def test_empty_pack_is_skipped_in_generated_scripts(self):
        with tempfile.TemporaryDirectory() as root:
            catalog = [entry("A_UMF", b"a", pack="Pack A")]
            packs = [
                {"name": "Empty", "url": "", "chars": [], "stages": [], "umf": []},
                {"name": "Pack A", "url": "", "chars": [], "stages": [], "umf": ["A_UMF"]},
            ]
            write_repo(root, catalog, packs)
            self.assertEqual(quiet_main([], root)[0], 0)
            self.assertEqual(sorted(os.listdir(os.path.join(root, "install"))), ["02-pack-a.sh", "all.sh"])


if __name__ == "__main__":
    unittest.main()
