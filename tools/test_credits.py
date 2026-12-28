import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import credits  # noqa: E402

PACKS = [
    {"name": "Pack A", "short": "A", "url": "https://archive.org/details/a", "chars": [], "stages": ["*"], "umf": ["*"]},
    {"name": "Pack Empty", "short": "Empty", "url": "", "chars": [], "stages": [], "umf": []},
    {"name": "Pack B", "short": "B", "url": "", "chars": ["*"], "stages": [], "umf": []},
]

TABLE_HEADER = """# Personagens que não hospedamos

| Personagem | Nome aqui | Autor | Onde baixar | O que o autor pede |
|---|---|---|---|---|
"""


def item(kind, name, pack="Pack A", author="Ana", b=1024, preview=None, title="T"):
    return {
        "kind": kind,
        "name": name,
        "pack": pack,
        "author": author,
        "bytes": b,
        "zip": f"{kind}/{name}.zip",
        "preview": preview or f"previews/{kind}/{name}.png",
        "title": title,
    }


def withheld_rows(names):
    lines = [TABLE_HEADER.rstrip("\n")]
    for name in names:
        lines.append(
            f"| Char {name} | `{name}` | Author {name} | "
            f"[página do autor](https://example.com/{name}) | \"Do not host {name}\" |"
        )
    return "\n".join(lines) + "\n"


def repo(root, packs=None, catalog=None, withheld=None, bond=None):
    os.makedirs(os.path.join(root, "tools"), exist_ok=True)
    with open(os.path.join(root, "tools", "packs.json"), "w", encoding="utf-8") as f:
        json.dump(PACKS if packs is None else packs, f, ensure_ascii=False)
    with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog if catalog is not None else [], f, ensure_ascii=False)
    names = sorted(credits.WITHHELD) if withheld is None else withheld
    with open(os.path.join(root, "PERSONAGENS-NAO-HOSPEDADOS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(withheld_rows(names))
    if bond is not None:
        with open(os.path.join(root, "bond-map.json"), "w", encoding="utf-8") as f:
            json.dump(bond, f, ensure_ascii=False)


def run_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = credits.main(argv, root)
    return code, out.getvalue()


class Credits(unittest.TestCase):
    def test_normalize_groups_conversion_suffix_and_counts_32(self):
        self.assertEqual(credits.normalize_author("Mikel8888 (M.U.G.E.N); UMF conversion"), "Mikel8888")
        self.assertEqual(credits.normalize_author("  Ana  "), "Ana")
        catalog = [item("umf", "A_UMF", author="Mikel8888")]
        catalog += [item("umf", f"C{i}_UMF", author="Mikel8888 (M.U.G.E.N); UMF conversion", b=100)
                    for i in range(31)]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            data, errors = credits.build(root)
        self.assertEqual(errors, [])
        mikel = [a for a in data["authors"] if a["name"] == "Mikel8888"][0]
        self.assertEqual(mikel["zips"], 32)
        self.assertEqual(mikel["bytes"], 1024 + 31 * 100)
        self.assertEqual(mikel["raw_names"], ["Mikel8888", "Mikel8888 (M.U.G.E.N); UMF conversion"])
        self.assertEqual(data["totals"]["creators"], 1)
        self.assertEqual(data["totals"]["raw_author_strings"], 2)
        self.assertEqual(len({it["id"] for it in mikel["items"]}), 32)

    def test_empty_author_goes_to_uncredited_bucket(self):
        catalog = [
            item("stages", "Dojo", author=""),
            item("stages", "Beach", author="   "),
            item("umf", "Hero_UMF", author="Ana"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            data, errors = credits.build(root)
        self.assertEqual(errors, [])
        bucket = [a for a in data["authors"] if a["name"] == credits.UNCREDITED][0]
        self.assertEqual((bucket["zips"], bucket["bytes"]), (2, 2048))
        self.assertEqual(bucket["kinds"]["stages"], 2)
        self.assertEqual(data["totals"]["creators"], 1)
        self.assertEqual(data["totals"]["uncredited_zips"], 2)
        self.assertEqual(data["totals"]["zips"], 3)

    def test_totals_per_author_and_pack_match_catalog_without_duplicates(self):
        catalog = [
            item("stages", "Dojo", "Pack A", author="Ana", b=2048),
            item("umf", "Hero_UMF", "Pack A", author="Bob (M.U.G.E.N); UMF conversion", b=1024),
            item("stages", "Beach", "Pack A", author="", b=512),
            item("chars", "Ken", "Pack B", author="Ana", b=256),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog, bond={"omitted": {"bonds": 23, "fighters": 9}})
            data, errors = credits.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["totals"]["zips"], len(catalog))
        self.assertEqual(data["totals"]["bytes"], sum(it["bytes"] for it in catalog))
        self.assertEqual(sum(a["zips"] for a in data["authors"]), len(catalog))
        self.assertEqual(sum(a["bytes"] for a in data["authors"]), data["totals"]["bytes"])
        self.assertEqual(sum(p["zips"] for p in data["packs"]), len(catalog))
        self.assertEqual(sum(p["bytes"] for p in data["packs"]), data["totals"]["bytes"])
        self.assertEqual([p["name"] for p in data["packs"]], ["Pack A", "Pack B"])
        self.assertEqual((data["totals"]["packs"], data["totals"]["origin_urls"]), (2, 1))
        self.assertEqual((data["totals"]["omitted_bonds"], data["totals"]["omitted_bond_fighters"]), (23, 9))
        all_ids = [it["id"] for a in data["authors"] for it in a["items"]]
        self.assertEqual(sorted(all_ids), sorted(f"{it['kind']}/{it['name']}" for it in catalog))
        for pack in data["packs"]:
            self.assertNotIn(credits.UNCREDITED, pack["authors"])
            self.assertLessEqual(len(pack["covers"]), 3)

    def test_parse_withheld_table_and_real_repo_matches_withheld_set(self):
        md = os.path.join(credits.ROOT, "PERSONAGENS-NAO-HOSPEDADOS.md")
        rows, errors = credits.parse_withheld(md)
        self.assertEqual(errors, [])
        self.assertEqual(len(rows), 10)
        self.assertEqual({row["name"] for row in rows}, set(credits.WITHHELD))
        for row in rows:
            self.assertTrue(row["url"].startswith(("http://", "https://")))
            self.assertTrue(row["request"])
            self.assertTrue(row["character"])
            self.assertTrue(row["author"])
        with open(os.path.join(credits.ROOT, "catalog.json"), encoding="utf-8") as f:
            catalog = json.load(f)
        names = {it["name"] for it in catalog}
        self.assertFalse(names & set(credits.WITHHELD))

        md = """| Personagem | Nome aqui | Autor | Onde baixar | O que o autor pede |
|---|---|---|---|---|
| Lobo | `Lobo` | Buyog | [site A](https://a.example/x) ou [site B](http://b.example/y) | "Don't host" |
"""
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "w.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(md)
            rows, errors = credits.parse_withheld(path)
        self.assertEqual(errors, [])
        self.assertEqual(rows[0]["url"], "https://a.example/x")
        self.assertEqual(rows[0]["url_label"], "site A")
        self.assertEqual(rows[0]["request"], "Don't host")

    def test_parse_withheld_rejects_bad_urls_short_rows_and_bad_header(self):
        bad_urls = ["javascript:alert(1)", "data:text/html,x", "http://", "ftp://x.example/a"]
        for url in bad_urls:
            md = ("| Personagem | Nome aqui | Autor | Onde baixar | O que o autor pede |\n"
                  "|---|---|---|---|---|\n"
                  f"| X | `Thor_Odinson` | A | [x]({url}) | pede |\n")
            with tempfile.TemporaryDirectory() as root:
                path = os.path.join(root, "w.md")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(md)
                rows, errors = credits.parse_withheld(path)
            self.assertEqual(rows, [])
            self.assertTrue(errors, url)
        short = "| Personagem | Nome aqui | Autor | Onde baixar | O que o autor pede |\n|---|---|---|---|---|\n| X | `A` |\n"
        header = "| Personagem | Nome | Autor | Onde baixar | O que o autor pede |\n|---|---|---|---|---|\n| X | `A` | B | [x](https://x.example) | p |\n"
        for md in (short, header):
            with tempfile.TemporaryDirectory() as root:
                path = os.path.join(root, "w.md")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(md)
                rows, errors = credits.parse_withheld(path)
            self.assertEqual(rows, [])
            self.assertTrue(errors)

    def test_withheld_mismatch_and_character_in_catalog_fail_build(self):
        catalog = [item("umf", "Thor_Odinson", author="Ana")]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog, withheld=["Thor_Odinson"])
            _, errors = credits.build(root)
        self.assertTrue(any("differs" in e for e in errors))
        self.assertTrue(any("withheld character in catalog" in e for e in errors))

    def test_build_rejects_corrupt_json_unknown_pack_and_unsafe_zip(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=[])
            with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
                f.write("{bad")
            _, errors = credits.build(root)
            self.assertTrue(any("catalog.json" in e for e in errors))

        traversal = item("umf", "Traversal_UMF")
        traversal["zip"] = "umf/../evil.zip"
        catalog = [
            item("umf", "Bad_Pack_UMF", "Missing Pack"),
            traversal,
            item("umf", "Bytes_UMF", b=0),
            item("umf", "Preview_UMF", preview="../x.png"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            _, errors = credits.build(root)
        self.assertEqual(len(errors), 4)
        self.assertTrue(any("unknown pack" in e for e in errors))
        self.assertTrue(any("zip path" in e for e in errors))
        self.assertTrue(any("bytes" in e for e in errors))
        self.assertTrue(any("preview" in e for e in errors))

    def test_main_writes_checks_and_does_not_overwrite_on_drift(self):
        catalog = [item("stages", "Dojo", author="Caburé", b=2048),
                   item("umf", "Hero_UMF", author="Ana", b=1024)]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("credits: FAIL", out)
            self.assertFalse(os.path.exists(os.path.join(root, "credits.json")))

            code, out = run_main([], root)
            self.assertEqual(code, 0)
            path = os.path.join(root, "credits.json")
            self.assertTrue(os.path.exists(path))
            self.assertIn("2 zips", out)
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 0)
            self.assertIn("credits: OK (2 autores, 2 zips,", out)

            with open(path, "a", encoding="utf-8") as f:
                f.write(" ")
            with open(path, encoding="utf-8") as f:
                drifted = f.read()
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("credits: FAIL", out)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), drifted)
            code, _ = run_main([], root)
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as f:
                self.assertNotEqual(f.read(), drifted)

    def test_render_is_deterministic_utf8_lf_and_sorted_keys(self):
        catalog = [
            item("umf", "Cabure_UMF", author="Caburé", preview="previews/umf/Cabure_UMF.png"),
            item("stages", "Dojo", author="Mû"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            first, errors = credits.build(root)
            second, _ = credits.build(root)
        self.assertEqual(errors, [])
        text = credits.render(first)
        self.assertEqual(text, credits.render(second))
        self.assertIn("Caburé", text)
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\r", text)
        self.assertTrue(text.startswith('{\n "authors":'))
        self.assertIn('"generated_by": "tools/credits.py"', text)

    def test_covers_round_robin_across_kinds_max_three(self):
        catalog = [
            item("stages", "zeta", "Pack A"),
            item("stages", "Alpha", "Pack A"),
            item("stages", "beta", "Pack A"),
            item("umf", "Hero_UMF", "Pack A"),
            item("umf", "alpha_UMF", "Pack A"),
            item("chars", "Ken", "Pack A"),
        ]
        with tempfile.TemporaryDirectory() as root:
            repo(root, catalog=catalog)
            data, errors = credits.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["packs"][0]["covers"], [
            "previews/stages/Alpha.png",
            "previews/umf/alpha_UMF.png",
            "previews/chars/Ken.png",
        ])

    def test_pack_bad_url_scheme_rejected(self):
        packs = [{"name": "Bad", "short": "Bad", "url": "javascript:alert(1)", "chars": [], "stages": [], "umf": []}]
        with tempfile.TemporaryDirectory() as root:
            repo(root, packs=packs, catalog=[])
            _, errors = credits.build(root)
        self.assertTrue(any("invalid url" in e for e in errors))

    def test_build_uses_module_withheld_patch_for_small_fixture(self):
        with mock.patch.object(credits, "WITHHELD", frozenset({"Thor_Odinson"})):
            with tempfile.TemporaryDirectory() as root:
                repo(root, catalog=[item("umf", "Hero_UMF")], withheld=["Thor_Odinson"])
                data, errors = credits.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["withheld"][0]["name"], "Thor_Odinson")
        self.assertEqual(data["totals"]["withheld"], 1)


if __name__ == "__main__":
    unittest.main()
