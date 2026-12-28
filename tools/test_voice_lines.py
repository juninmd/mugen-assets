import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_lines  # noqa: E402


def run_main(argv, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = voice_lines.main(argv, root)
    return code, out.getvalue()


def trio(prefix):
    return [f"{prefix} en", f"{prefix} pt", f"{prefix} es"]


def lines_for(prefix):
    return {
        kind: [trio(f"{prefix} {kind} {slot}") for slot in range(1, count + 1)]
        for kind, count in voice_lines.story.COUNTS.items()
    }


def story_text(prefix, motive=None, lines="default"):
    motive = trio(f"{prefix} motive") if motive is None else motive
    lines = lines_for(prefix) if lines == "default" else lines
    parts = ["motive = " + json.dumps(motive, ensure_ascii=False), "", "[lines]"]
    for kind, pairs in lines.items():
        parts.append(f"{kind} = " + json.dumps(pairs, ensure_ascii=False))
    return "\n".join(parts) + "\n"


def write_json(root, name, data):
    with open(os.path.join(root, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_story(root, folder, name, text):
    directory = os.path.join(root, "tools", "native", folder)
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, f"{name}.toml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def init_repo(root, names=("Hero",), folder="stories", title="Caburé"):
    cards = {}
    catalog = []
    for name in names:
        write_story(root, folder, name, story_text(name))
        fid = f"{name}_UMF"
        cards[fid] = {"series": "Série Teste", "element": "Fogo", "color": "#ff0000"}
        catalog.append({
            "kind": "umf",
            "name": fid,
            "pack": "Pack Teste",
            "title": title,
            "preview": f"previews/umf/{fid}.png",
            "zip": f"umf/{fid}.zip",
            "bytes": 12345,
        })
    write_json(root, "cards.json", cards)
    write_json(root, "catalog.json", catalog)


class VoiceLines(unittest.TestCase):
    def test_build_reads_stories_and_words_with_labels_and_totals(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ["Hero"])
            write_story(root, "words", "Rival", story_text("Rival"))
            cards = read_json(os.path.join(root, "cards.json"))
            catalog = read_json(os.path.join(root, "catalog.json"))
            cards["Rival_UMF"] = {"series": "Outra", "element": None, "color": "#00ff00"}
            catalog.append({
                "kind": "umf", "name": "Rival_UMF", "pack": "Pack Dois", "title": "Rival",
                "preview": "previews/umf/Rival_UMF.png", "zip": "umf/Rival_UMF.zip", "bytes": 7,
            })
            write_json(root, "cards.json", cards)
            write_json(root, "catalog.json", catalog)
            data, errors = voice_lines.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["generated_by"], "tools/voice_lines.py")
        self.assertEqual(data["languages"], [
            {"id": "pt", "label": "Português"},
            {"id": "en", "label": "English"},
            {"id": "es", "label": "Español"},
        ])
        self.assertEqual([m["id"] for m in data["moments"]], ["intro", "taunt", "win", "low"])
        self.assertEqual(data["moments"][0], {"id": "intro", "label": "Abertura", "pairs": 2})
        self.assertEqual(data["totals"], {
            "fighters": 2, "pairs": 14, "lines": 42, "motives": 6,
            "omitted": {"fighters": 0, "pairs": 0, "lines": 0, "motives": 0},
        })
        hero = data["fighters"]["Hero"]
        self.assertEqual(hero["id"], "umf/Hero_UMF")
        self.assertEqual(hero["title"], "Caburé")
        self.assertEqual(hero["preview"], "previews/umf/Hero_UMF.png")
        self.assertEqual(hero["zip"], "umf/Hero_UMF.zip")
        self.assertEqual(hero["pack"], "Pack Teste")
        self.assertEqual(hero["bytes"], 12345)
        self.assertEqual(hero["series"], "Série Teste")
        self.assertEqual(hero["element"], "Fogo")
        self.assertEqual(hero["color"], "#ff0000")
        self.assertEqual(hero["motive"], {"en": "Hero motive en", "pt": "Hero motive pt", "es": "Hero motive es"})
        self.assertEqual(len(hero["lines"]), 7)
        self.assertEqual(hero["lines"][0], {
            "moment": "intro", "slot": 1, "en": "Hero intro 1 en",
            "pt": "Hero intro 1 pt", "es": "Hero intro 1 es",
        })
        self.assertEqual(hero["lines"][-1]["moment"], "low")
        self.assertEqual(hero["lines"][-1]["slot"], 1)
        self.assertEqual(data["fighters"]["Rival"]["element"], "")

    def test_withheld_is_omitted_and_never_serialized(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ["Hero"])
            secret = "HIDDEN-SECRET-TEXT"
            write_story(root, "stories", "Loki", story_text(secret))
            data, errors = voice_lines.build(root)
            text = voice_lines.render(data)
        self.assertEqual(errors, [])
        self.assertEqual(list(data["fighters"]), ["Hero"])
        self.assertNotIn(secret, text)
        self.assertEqual(data["totals"]["omitted"], {
            "fighters": 1, "pairs": 7, "lines": 21, "motives": 3,
        })

    def test_invalid_trios_are_reported(self):
        cases = []
        cases.append(("short", story_text("Hero", motive=["only en", "only pt"])))
        lines = lines_for("Hero")
        lines["intro"][0] = ["ok en", "   ", "ok es"]
        cases.append(("blank", story_text("Hero", lines=lines)))
        lines = lines_for("Hero")
        lines["intro"][0] = ["x" * 75, "ok pt", "ok es"]
        cases.append(("line-long", story_text("Hero", lines=lines)))
        cases.append(("motive-long", story_text("Hero", motive=["y" * 171, "pt", "es"])))
        for label, text in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as root:
                init_repo(root, ["Hero"])
                write_story(root, "stories", "Hero", text)
                data, errors = voice_lines.build(root)
                self.assertTrue(errors)
                self.assertEqual(data["fighters"], {})

    def test_missing_or_extra_moment_is_reported(self):
        for label, mutate in (
            ("missing", lambda lines: lines.pop("low")),
            ("extra", lambda lines: lines.__setitem__("bonus", [trio("bonus")])),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as root:
                init_repo(root, ["Hero"])
                lines = lines_for("Hero")
                mutate(lines)
                write_story(root, "stories", "Hero", story_text("Hero", lines=lines))
                data, errors = voice_lines.build(root)
                self.assertTrue(errors)
                self.assertEqual(data["fighters"], {})

    def test_missing_card_or_catalog_entry_is_reported(self):
        for label, filename in (("card", "cards.json"), ("catalog", "catalog.json")):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as root:
                init_repo(root, ["Hero"])
                path = os.path.join(root, filename)
                if filename == "cards.json":
                    write_json(root, filename, {})
                else:
                    path_data = read_json(path)
                    path_data = [item for item in path_data if item.get("kind") != "umf"]
                    write_json(root, filename, path_data)
                data, errors = voice_lines.build(root)
                self.assertTrue(errors)
                self.assertEqual(data["fighters"], {})

    def test_unsafe_catalog_tokens_are_reported(self):
        cases = (
            ("../", {"preview": "previews/umf/../Hero_UMF.png"}),
            ("../", {"zip": "../Hero_UMF.zip"}),
            ("javascript:", {"pack": "javascript:alert(1)"}),
        )
        for token, change in cases:
            with self.subTest(token=token, change=change), tempfile.TemporaryDirectory() as root:
                init_repo(root, ["Hero"])
                catalog = read_json(os.path.join(root, "catalog.json"))
                catalog[0].update(change)
                write_json(root, "catalog.json", catalog)
                data, errors = voice_lines.build(root)
                self.assertTrue(errors)
                self.assertTrue(any(token in error for error in errors))
                self.assertEqual(data["fighters"], {})

    def test_check_fails_without_overwrite_when_missing_or_stale(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ["Hero"])
            path = os.path.join(root, "voice-lines.json")
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date", out)
            self.assertFalse(os.path.exists(path))
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))
            before = voice_lines.read_text(path)
            write_story(root, "stories", "Hero", story_text("Changed"))
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 1)
            self.assertIn("out of date: voice-lines.json", out)
            self.assertEqual(voice_lines.read_text(path), before)
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertNotEqual(voice_lines.read_text(path), before)

    def test_main_writes_and_check_passes(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ["Hero", "Rival"])
            path = os.path.join(root, "voice-lines.json")
            code, out = run_main([], root)
            self.assertEqual(code, 0)
            self.assertIn("voice-lines: OK (2 fighters, 14 pairs, 42 lines, 6 motives)", out)
            self.assertTrue(os.path.exists(path))
            code, out = run_main(["--check"], root)
            self.assertEqual(code, 0)
            self.assertIn("voice-lines: OK (2 fighters, 14 pairs, 42 lines, 6 motives)", out)
            self.assertNotIn("out of date", out)

    def test_output_is_deterministic_utf8_lf_indent_and_sorted(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ["Hero"], title="Caburé")
            self.assertEqual(run_main([], root)[0], 0)
            path = os.path.join(root, "voice-lines.json")
            first = voice_lines.read_text(path)
            self.assertEqual(run_main([], root)[0], 0)
            second = voice_lines.read_text(path)
        self.assertEqual(first, second)
        self.assertIn("Caburé", first)
        self.assertNotIn("\\u00e9", first)
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("\n"))
        self.assertIn('\n "fighters": {\n', first)
        order = ['"fighters"', '"generated_by"', '"languages"', '"moments"', '"totals"']
        for left, right in zip(order, order[1:]):
            self.assertLess(first.index(left), first.index(right))

    def test_stories_take_precedence_over_words_without_duplicates(self):
        with tempfile.TemporaryDirectory() as root:
            init_repo(root, ["Hero"], folder="stories")
            write_story(root, "words", "Hero", story_text("Words"))
            data, errors = voice_lines.build(root)
        self.assertEqual(errors, [])
        self.assertEqual(data["totals"]["fighters"], 1)
        self.assertEqual(data["totals"]["pairs"], 7)
        self.assertEqual(data["totals"]["lines"], 21)
        self.assertEqual(data["totals"]["motives"], 3)
        hero = data["fighters"]["Hero"]
        self.assertEqual(len(hero["lines"]), 7)
        self.assertEqual(hero["motive"]["pt"], "Hero motive pt")
        for line in hero["lines"]:
            for lang in ("en", "pt", "es"):
                self.assertTrue(line[lang].startswith("Hero "), line[lang])


if __name__ == "__main__":
    unittest.main()
