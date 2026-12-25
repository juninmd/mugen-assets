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
from stamp import fingerprint  # noqa: E402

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
