import json
import re
import sys
import tomllib
import unittest
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools" / "native")]
import remix  # noqa: E402

SPEC = tomllib.loads((ROOT / "tools" / "native" / "exact" / "Vegeta_SSJ4.toml").read_text(encoding="utf-8"))
REMIX = SPEC["remix"]
COMMANDS = REMIX["commands"]
SCRIPTS = "\n".join((ROOT / "tools" / "overlays" / name).read_text(encoding="utf-8") for name in REMIX["scripts"])
FACE = 9999


def repeated(values):
    return [value for value, times in Counter(values).items() if times > 1]


def packed():
    with zipfile.ZipFile(ROOT / "umf" / "Vegeta_SSJ4_UMF.zip") as pack:
        return json.loads(pack.read("Vegeta_SSJ4_UMF/vegeta_ssj4_umf.json"))


class VegetaKit(unittest.TestCase):
    def test_every_ability_has_one_name_and_one_state(self):
        moves = [command for command in COMMANDS if "state" in command]
        for key in ("name", "state", "display"):
            self.assertEqual(repeated(command[key] for command in moves), [])
        # The same key is a rush on the ground and a kick in the air.
        self.assertEqual(repeated(command["input"] for command in moves), ["c"])
        self.assertEqual(repeated(REMIX["names"].values()), [])

    def test_every_listed_state_exists_and_no_state_is_written_twice(self):
        states = [int(number) for number in re.findall(r"^\[Statedef (\d+)\]", SCRIPTS, re.M)]
        self.assertEqual(repeated(states), [])
        self.assertEqual({command["state"] for command in COMMANDS if "state" in command} - set(states), set())

    def test_the_scripts_never_wait_for_a_retired_command(self):
        for name in REMIX["retired"]:
            self.assertNotIn(f'"{name}"', SCRIPTS)

    def test_he_charges_the_beam_with_the_feet_on_the_floor_when_the_foe_is_on_it(self):
        charge = SCRIPTS.split("[Statedef 42200]")[1].split("[Statedef")[0]
        self.assertRegex(charge, r"type = PosSet\ntrigger1 = Pos Y > 0\ntrigger2 = Pos Y > -2 && P2Dist Y >= 0\ny = 0")

    def test_a_vanished_vegeta_does_not_show_the_face_the_author_keeps_at_9999(self):
        self.assertEqual(re.findall(rf"^(?:anim|value) = {FACE}$", SCRIPTS, re.M), [])

    def test_a_held_button_does_not_swallow_the_motions_that_end_in_it(self):
        for move in packed()["moves"]:
            self.assertIn(f'command != "m_{move["id"]}"', SCRIPTS)

    def test_the_pack_stands_walks_and_wins_in_super_saiyan_4(self):
        anims = packed()["mugen"]["anims"]
        for number in (0, 20, 21, 40, 200):
            self.assertEqual(anims[str(number)]["frames"], anims[str(number + 10000)]["frames"])

    def test_the_pack_keeps_the_credit_of_the_author(self):
        self.assertIn("OverMind", json.dumps(packed(), ensure_ascii=False))


class Remix(unittest.TestCase):
    def test_a_frame_says_its_picture_its_time_and_its_marks(self):
        blow, light = remix.frames("10,2:3* 11,0:-1+", [0, -5, 9, 0])
        self.assertEqual((blow["g"], blow["i"], blow["t"], blow["clsn1"]), (10, 2, 3, [[0, -5, 9, 0]]))
        self.assertEqual((light["t"], light["blend"]), (-1, "A"))
        self.assertNotIn("clsn2", light)

    def test_a_bad_frame_is_refused(self):
        with self.assertRaises(ValueError):
            remix.frames("10-2:3", None)

    def test_a_look_only_takes_the_numbers_it_has(self):
        anims = {"0": "base", "10000": "ssj4", "20": "walk"}
        remix.promote(anims, [[0, 20, 10000]])
        self.assertEqual(anims, {"0": "ssj4", "10000": "ssj4", "20": "walk"})

    def test_soft_light_keeps_the_stage_behind_it(self):
        anims = {"7": {"frames": [{"g": 7, "i": 0, "t": 1, "blend": "A1"}]}}
        remix.soften(anims, {"7": 120})
        self.assertEqual((anims["7"]["frames"][0]["blend"], anims["7"]["frames"][0]["alpha"]), ("A", [120, 256]))

    def test_an_act_counts_its_colors_from_the_end(self):
        act = remix.recolor(bytes(768), {"1": "#0a0b0c"})
        self.assertEqual((act[762:765], len(act)), (b"\x0a\x0b\x0c", 768))


if __name__ == "__main__":
    unittest.main()
