import json
import re
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools" / "overlays"), str(ROOT / "tools")]
import balance_rules as rules  # noqa: E402
import layer  # noqa: E402

NAME = "goku_ssj4_vision"
SPEC = json.loads((ROOT / "tools" / "overlays" / f"{NAME}_extra.json").read_text(encoding="utf-8"))
FOLDER = ROOT / "umf" / SPEC["pack"]
PACK = json.loads((FOLDER / f"{NAME}_umf.json").read_text(encoding="utf-8"))
SCRIPTS = "\n".join(PACK["scripts"]["cns"])
MOVES = [command for command in SPEC["commands"] if "state" in command]


def repeated(values):
    return [value for value, times in Counter(values).items() if times > 1]


def contents(folder):
    return {path.relative_to(folder): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


class GokuVisionKit(unittest.TestCase):
    def test_every_ability_has_one_input_and_every_input_one_ability(self):
        named = [command for command in MOVES if "display" in command]
        self.assertEqual(repeated(command["input"] for command in MOVES), [])
        self.assertEqual(repeated(command["state"] for command in named), [])
        self.assertEqual(repeated(command["display"] for command in named), [])

    def test_no_state_is_written_twice(self):
        self.assertEqual(repeated(re.findall(r"^\[Statedef (\d+)", SCRIPTS, re.M)), [])

    def test_there_is_one_kamehameha(self):
        names = [command["display"] for command in MOVES if "Kamehameha" in command.get("display", "")]
        self.assertEqual(names, ["Kamehameha to x10 (hold)"])

    def test_the_kit_never_waits_for_a_retired_command(self):
        for name in SPEC["retired"]:
            self.assertNotIn(f'"{name}"', SCRIPTS)

    def test_no_move_hides_behind_the_held_teleport(self):
        self.assertEqual([move["name"] for move in PACK["moves"] if move["input"].endswith("x+y")], [])

    def test_the_last_form_is_super_saiyan_5_in_its_silver_palette(self):
        self.assertEqual(PACK["abilities"]["forms"][-1]["id"], "ssj5")
        self.assertIn("7", SPEC["palettes"])

    def test_his_forms_climb_up_to_the_strength_of_ultra_instinct(self):
        levels = rules.LEVELS
        climb = [levels["Goku_SSJ4_Vision"]["level"]]
        for form in PACK["abilities"]["forms"]:
            climb.append(climb[-1] * form["attack"])
        self.assertEqual(climb, sorted(set(climb)))
        self.assertEqual(round(climb[-1]), levels["Goku_UI"]["level"])

    def test_the_fight_gives_each_form_the_strength_of_the_menus(self):
        ssj5, step = re.search(r"value = ifelse\(Form >= 3, ([\d.]+), ([\d.]+) \*\* Form\)", SCRIPTS).groups()
        first, second, last = [form["attack"] for form in PACK["abilities"]["forms"]]
        self.assertEqual([first, second], [float(step)] * 2)
        self.assertAlmostEqual(float(ssj5), first * second * last, places=3)
        self.assertRegex(SCRIPTS, r"type = DefenceMulSet\ntrigger1 = !IsHelper && Form >= 3\nvalue = 4\.")

    def test_the_genki_sphere_escapes_the_rewrite_of_the_engine(self):
        self.assertNotRegex(SCRIPTS, r"(?m)^scale *=.*Sin\(")

    def test_start_charges_with_his_own_flames_and_not_the_pose_of_the_engine(self):
        state = PACK["abilities"]["charge"]["state"]
        charge = SCRIPTS.split(f"[Statedef {state}]")[1].split("[Statedef ")[0]
        self.assertRegex(charge, r"type = ChangeAnim\n[^\[]*value = 735")

    def test_a_and_b_give_the_meteor_combo_even_without_power(self):
        meteor = next(command for command in MOVES if command["input"] == "/a+b")
        self.assertEqual((meteor["display"], meteor.get("cost", 0)), ("Meteor Combo", 0))
        self.assertIn("charge", SPEC["retired"])

    def test_kaioken_never_lifts_super_saiyan_5_over_ultra_instinct(self):
        self.assertRegex(SCRIPTS, r"\*\* Form\) \* ifelse\(var\(35\) > 0 && Form < 3, 1\.25, 1\)")

    def test_the_hosted_pack_is_what_the_layer_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            for name in (SPEC["pack"], SPEC["donor"]):
                shutil.copytree(ROOT / "umf" / name, Path(temp) / name)
            layer.apply(NAME, Path(temp))
            self.assertEqual(contents(Path(temp) / SPEC["pack"]), contents(FOLDER))


if __name__ == "__main__":
    unittest.main()
