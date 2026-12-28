import json
import re
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECIPES = ROOT / "tools" / "originals" / "recipes"
NAMES = sorted(p.stem for p in RECIPES.glob("*.toml") if p.stem != "base")
sys.path.insert(0, str(ROOT / "tools" / "originals"))
import extend  # noqa: E402
from stamp import fingerprint  # noqa: E402

KIT = json.loads((ROOT / "tools" / "originals" / "moves" / "Oboro.json").read_text(encoding="utf-8"))
SKILL_SOUND = re.compile(r"snd_210_|voice\.")


def pack(name):
    path = ROOT / "umf" / f"{name}_UMF.zip"
    if not path.exists():
        raise unittest.SkipTest("zips are not in this clone")
    return zipfile.ZipFile(path)


def poses(doc):
    for anim in doc["anims"].values():
        for frame in anim["frames"]:
            if isinstance(frame, str):
                yield frame.rsplit("*", 1)[0]
            elif "effect" not in frame:
                yield frame.get("sprite") or frame["pose"]


class OriginalsTest(unittest.TestCase):
    def test_all_original_fighters_have_a_recipe(self):
        packs = json.loads((ROOT / "tools" / "packs.json").read_text(encoding="utf-8"))
        self.assertEqual(len(NAMES), 22)
        self.assertIn("Lutadores originais do Ultimate MUGEN", json.dumps(packs, ensure_ascii=False))
        for name in NAMES:
            self.assertTrue((ROOT / "tools" / "originals" / "scales" / f"{name}.json").exists(), name)

    def test_packs_were_built_from_the_current_recipes(self):
        for name in NAMES:
            stamp = ROOT / "tools" / "originals" / "packed" / f"{name}.txt"
            self.assertEqual(stamp.read_text().strip(), fingerprint(name), f"{name}: run rework.py again and commit the zip")

    def test_packs_carry_every_drawing_they_ask_for(self):
        for name in NAMES:
            with self.subTest(name), pack(name) as z:
                files = {Path(n).stem for n in z.namelist() if n.endswith(".png")}
                doc = json.loads(z.read(next(n for n in z.namelist() if n.count("/") == 1 and n.endswith(".json"))))
                self.assertEqual(set(poses(doc)) - files, set())

    def test_the_taunt_drawing_stays_out_of_the_stance_and_the_blows(self):
        for name in sorted(p.name for p in (ROOT / "tools" / "originals" / "extra").iterdir()):
            with self.subTest(name), pack(name) as z:
                doc = json.loads(z.read(next(n for n in z.namelist() if n.count("/") == 1 and n.endswith(".json"))))
                self.assertEqual([a for a, v in doc["anims"].items() if "tauntPose" in poses({"anims": {a: v}})], ["taunt"])
                self.assertNotEqual(z.read(f"{name}_UMF/sprites/01_idle.png"), z.read(f"{name}_UMF/sprites/tauntPose.png"))

    def test_a_kit_changes_a_move_and_keeps_the_rest_of_it(self):
        mine = [{"id": "jab", "input": "x", "teleport": 2}]
        extend.moves(mine, [{"id": "jab", "teleport": None, "cancels": ["strong"]}, {"id": "lunge", "input": "F+y"}])
        self.assertEqual(mine, [{"id": "jab", "input": "x", "cancels": ["strong"]}, {"id": "lunge", "input": "F+y"}])

    def test_a_lifted_kit_frame_lifts_its_boxes(self):
        lifted = next(a for a, f in KIT["anims"].items() if isinstance(f, list) and any(isinstance(x, str) and "@" in x for x in f))
        frame = {"pose": "a", "offset": [0, -10.0], "hurt": [[0, -20, 5, 0]], "hit": {"box": [0, -20, 9, -5]}}
        doc = {"anims": {a: {"frames": []} for a in KIT["anims"]}}
        doc["anims"][lifted]["frames"] = [frame]
        extend.lift(doc, "Oboro")
        self.assertEqual((frame["hurt"], frame["hit"]["box"]), ([[0, -30.0, 5, -10.0]], [0, -30.0, 9, -15.0]))

    def test_every_command_of_a_kit_is_its_own(self):
        with pack("Oboro") as z:
            doc = json.loads(z.read("Oboro_UMF/oboro.json"))
        asked = [(m["input"], m.get("when"), str(m.get("rekka", {}).get("after"))) for m in doc["moves"]]
        self.assertEqual(len(asked), len(set(asked)))

    def test_no_synthetic_voice_or_skill_sound_comes_back(self):
        for name in NAMES:
            with self.subTest(name), pack(name) as z:
                self.assertEqual([n for n in z.namelist() if SKILL_SOUND.search(Path(n).name)], [])
                doc = json.loads(z.read(next(n for n in z.namelist() if n.count("/") == 1 and n.endswith(".json"))))
                asked = [s["snd"] for m in doc["moves"] for s in m.get("sounds", []) if not s.get("fight")]
                self.assertEqual([s for s in asked if s[0] == 210], [])
                shout = [doc["awakeningSound"]] if "awakeningSound" in doc else []
                self.assertEqual([s for s in asked + shout if not any(n.rsplit("/", 1)[-1].startswith("snd_%d_%d." % tuple(s)) for n in z.namelist())], [])


if __name__ == "__main__":
    unittest.main()
