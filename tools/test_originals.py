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
HIT_ELEMENTS = {"fire", "ice", "lightning", "water", "earth", "wind", "neutral"}
SKILL_SOUND = re.compile(r"snd_210_|voice\.")
STORY_ORIGINALS = ("Akio", "Bruno", "Daichi", "Garan", "Haruki", "Jin", "Kaito", "Kaname", "Lian",
                   "Marlow", "Shion", "Sylene", "Valdric", "Volta")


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

    def test_a_removed_move_leaves_the_fighter_and_its_forms(self):
        doc = {
            "moves": [{"id": "awk"}, {"id": "jab"}],
            "abilities": {"forms": [{"id": "awake", "moves": [{"id": "awk"}, {"id": "ult"}]}]},
        }
        extend.drop(doc, ["awk"])
        self.assertEqual([m["id"] for m in doc["moves"]], ["jab"])
        self.assertEqual([m["id"] for m in doc["abilities"]["forms"][0]["moves"]], ["ult"])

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

    def test_every_story_original_has_its_own_awakening(self):
        special_anims, super_anims, looks, names = set(), set(), set(), set()
        for name in STORY_ORIGINALS:
            with self.subTest(name), pack(name) as z:
                doc = json.loads(z.read(next(n for n in z.namelist() if n.count("/") == 1 and n.endswith(".json"))))
                forms = {f["id"]: f for f in doc["abilities"]["forms"]}
                awakened = forms[f"{name.lower()}_awakened"]
                ascended = forms[f"{name.lower()}_ascended"]
                self.assertEqual(len(awakened["moves"]), 1)
                self.assertEqual(len(ascended["moves"]), 1)
                special = awakened["moves"][0]
                ultimate = ascended["moves"][0]
                self.assertEqual((special["input"], special["kind"], special["cost"]), ("~D, DF, F, a+b", "special", 300))
                self.assertEqual((ultimate["input"], ultimate["kind"], ultimate["cost"]), ("~D, DF, F, D, DF, F, a+b", "super", 1000))
                self.assertFalse([m["id"] for m in doc["moves"] if m["id"].startswith(("awk_", "asc_ult_"))])
                for move in (special, ultimate):
                    frames = doc["anims"][move["anim"]]["frames"]
                    self.assertTrue(frames)
                    for hit in move.get("hits") or []:
                        frame = frames[hit["at"] - 1]
                        self.assertTrue(frame.get("hit") and "box" in frame["hit"], f"{name}:{move['id']} at {hit['at']}")
                    projectiles = move.get("projectile") or []
                    if isinstance(projectiles, dict):
                        projectiles = [projectiles]
                    for projectile in projectiles:
                        self.assertIn(projectile["anim"], doc["anims"], f"{name}:{move['id']}")
                colors = ascended["palette"]["colors"]
                self.assertEqual(colors["aura"].lower(), colors["energy"].lower())
                self.assertNotEqual(colors["aura"].lower(), "#fff3b0")
                look = (colors["aura"].lower(), ascended["awakening"]["accent"].lower(), ascended["awakening"]["color"].lower())
                self.assertEqual(len(set(look)), 3, name)
                special_anims.add(special["anim"])
                super_anims.add(ultimate["anim"])
                looks.add(look)
                names.update((special["name"], ultimate["name"]))
        self.assertEqual(len(special_anims), len(STORY_ORIGINALS))
        self.assertEqual(len(super_anims), len(STORY_ORIGINALS))
        self.assertEqual(len(looks), len(STORY_ORIGINALS))
        self.assertEqual(len(names), 2 * len(STORY_ORIGINALS))

    def test_every_projectile_has_an_element_the_game_knows(self):
        for name in NAMES:
            with self.subTest(name), pack(name) as z:
                doc = json.loads(z.read(next(n for n in z.namelist() if n.count("/") == 1 and n.endswith(".json"))))
                moves = doc["moves"] + [m for f in doc.get("abilities", {}).get("forms", []) for m in f.get("moves", [])]
                shots = [p for m in moves for p in (m["projectile"] if isinstance(m.get("projectile"), list) else [m.get("projectile") or {}])]
                self.assertEqual({p["element"] for p in shots if "element" in p} - HIT_ELEMENTS, set())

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
