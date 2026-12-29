"""Every Goku of the author plays the same kit, each form hits harder than the one before it, and Super Saiyan 5 hits as hard as Ultra Instinct, who dodges standing still."""
import json
import re
import sys
import unittest
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "native")]
import balance_rules as rules  # noqa: E402
import goku_kit  # noqa: E402
from ladder import ladders  # noqa: E402

OVERLAYS = ROOT / "tools" / "overlays"
EXTRA = json.loads((OVERLAYS / "goku_ssj4_extra.json").read_text(encoding="utf-8"))
COMMANDS = EXTRA["scripts"]["commands"]
SCRIPTS = "\n".join((OVERLAYS / name).read_text(encoding="utf-8") for name in EXTRA["scripts"]["cns"])
OWN_FORMS = (OVERLAYS / "goku_ssj4_forms.cns").read_text(encoding="utf-8")
AFTER_SSJ5 = (OVERLAYS / "goku_after_ssj5.cns").read_text(encoding="utf-8")
SUMMIT = 290
LADDER = next(found for found in ladders() if found["step"][0]["fighter"] == "Goku_Base")
CLIMB = [step["fighter"] for step in LADDER["step"]]
KIT = goku_kit.read("goku")
SHARED = {"Genki Dama", "Kamehameha", "Shunkan Ido", "Golpe do Dragão", "Onda Explosiva", "Taiyoken", "Giro Gigante", "Voo Livre", "Voadora Teleguiada",
          "Arrancada Meteoro", "Rajada de Ki", "Contra-ataque Zanzoken"}


def repeated(values):
    return [value for value, times in Counter(values).items() if times > 1]


def pack(name):
    with zipfile.ZipFile(ROOT / "umf" / f"{name}_UMF.zip") as zf:
        return json.loads(zf.read(f"{name}_UMF/{name.lower()}_umf.json")), json.loads(zf.read(f"{name}_UMF/sprites/meta.json")), set(zf.namelist())


PACKS = {name: pack(name) for name in CLIMB}


def own_forms(doc):
    return [form for form in doc["abilities"]["forms"] if "character" not in form]


def strengths(name):
    """What a blow is multiplied by in each form of the fighter, the way the script of the kit adds them up."""
    found = [rules.LEVELS[name]["level"]]
    for form in own_forms(PACKS[name][0]):
        found.append(found[-1] * form["attack"])
    return found


class GokuKit(unittest.TestCase):
    def test_every_ability_has_one_input_and_every_input_one_ability(self):
        moves = [command for command in COMMANDS if "state" in command]
        self.assertEqual(repeated(command["name"] for command in COMMANDS), [])
        self.assertEqual(repeated(command["input"] for command in moves), [])
        self.assertEqual(repeated(command["state"] for command in moves), [])
        self.assertEqual(repeated(command["display"] for command in moves), [])

    def test_every_listed_state_exists_and_no_state_is_written_twice(self):
        states = [int(number) for number in re.findall(r"^\[Statedef (\d+)\]", SCRIPTS, re.M)]
        self.assertEqual(repeated(states), [])
        original = {1350, 1600}
        missing = {command["state"] for command in COMMANDS if "state" in command} - set(states) - original
        self.assertEqual(missing, set())

    def test_the_overlay_never_waits_for_a_retired_command(self):
        for name in EXTRA["mugenRetired"]:
            self.assertNotIn(f'"{name}"', SCRIPTS)

    def test_there_are_two_kamehamehas(self):
        names = [command["display"] for command in COMMANDS if "Kamehameha" in command.get("display", "")]
        self.assertEqual(names, ["Kamehameha Instantâneo", "Super Kamehameha (hold)"])


class SamePattern(unittest.TestCase):
    def test_every_goku_of_the_ladder_plays_the_kit_with_the_same_inputs(self):
        mine = {c["name"]: c for c in goku_kit.commands(KIT)}
        for name in set(CLIMB) - {KIT["donor"]}:
            doc, _meta, _files = PACKS[name]
            self.assertEqual({c["name"]: c for c in doc["scripts"]["commands"]}, mine, name)
            shown = [*(c.get("display", "") for c in doc["scripts"]["commands"]), *doc["mugen"]["names"].values()]
            self.assertEqual({skill for skill in SHARED if not any(skill in text for text in shown)}, set(), name)
            for script in goku_kit.scripts(KIT):
                self.assertIn(script, doc["scripts"]["cns"], f"{name}: run tools/native/build.py {name}")

    def test_no_goku_repeats_an_ability_on_another_input(self):
        for name, (doc, _meta, _files) in PACKS.items():
            moves = [*doc["moves"], *(m for form in own_forms(doc) for m in form.get("moves", []))]
            typed = [c["input"] for c in doc["scripts"]["commands"] if "state" in c] + [m["input"] for m in moves]
            self.assertEqual(repeated(typed), [], name)
            self.assertEqual(repeated(json.dumps({k: v for k, v in m.items() if k not in ("id", "name", "input", "simple", "cost")}, sort_keys=True) for m in moves), [], name)

    def test_every_action_and_picture_the_kit_plays_is_in_the_pack(self):
        for name in set(CLIMB) - {KIT["donor"]}:
            doc, meta, files = PACKS[name]
            anims = doc["mugen"]["anims"]
            pictures = {(s["g"], s["i"]): s for s in meta["sff"]["sprites"]}
            asked = {int(n) for text in goku_kit.scripts(KIT) for n in re.findall(r"(?m)^anim = (\d+)$", text)} - {0}
            self.assertEqual({n for n in asked if str(n) not in anims} - {735}, set(), name)
            for number in [*EXTRA["mugenAnims"], *KIT["anims"]]:
                for frame in anims.get(str(number), {"frames": []})["frames"]:
                    if frame["g"] >= 0:
                        self.assertIn(f"{name}_UMF/sprites/{pictures[frame['g'], frame['i']]['file']}", files, f"{name} action {number}")
            self.assertEqual({s["g"] for s in pictures.values()} & set(KIT["retired_groups"]), set(), name)

    def test_the_body_keeps_the_size_every_effect_of_the_kit_reads(self):
        for name in CLIMB:
            constants = PACKS[name][0]["mugen"]["constants"]
            self.assertNotIn("scale", PACKS[name][0]["mugen"], name)
            self.assertEqual(constants["size.xscale"], constants["size.yscale"], name)
            self.assertAlmostEqual(constants["size.height"], 40 * constants["size.yscale"], places=2, msg=name)


class Strength(unittest.TestCase):
    def test_each_step_hits_harder_and_resists_more_than_the_one_before(self):
        levels = [rules.LEVELS[name]["level"] for name in CLIMB]
        self.assertEqual(levels, sorted(set(levels)))
        defense = [step["defense"] for step in LADDER["step"][1:]]
        self.assertEqual(defense, sorted(set(defense)))

    def test_no_two_transformations_have_the_same_strength(self):
        found = [round(value) for name in CLIMB for value in strengths(name)]
        self.assertEqual(repeated(found), [SUMMIT])

    def test_super_saiyan_5_and_ultra_instinct_share_the_summit(self):
        self.assertEqual([round(strengths("Goku_SSJ4")[-1]), round(strengths("Goku_UI")[0])], [SUMMIT, SUMMIT])
        others = [value for name in CLIMB if name not in ("Goku_SSJ4", "Goku_UI") for value in strengths(name)]
        self.assertGreater(SUMMIT, max(others + strengths("Goku_SSJ4")[:-1]))

    def test_the_script_and_the_menus_give_super_saiyan_4_the_same_strength(self):
        limit, last = [form["attack"] for form in own_forms(PACKS["Goku_SSJ4"][0])]
        ssj5, limit_breaker = re.search(r"ifelse\(Form >= 2, ([\d.]+), ([\d.]+)\)", OWN_FORMS).groups()
        self.assertAlmostEqual(float(limit_breaker), limit, places=3)
        self.assertAlmostEqual(float(ssj5), limit * last, places=3)

    def test_the_skin_of_super_saiyan_5_outlasts_the_blows_and_ends_with_the_form(self):
        self.assertRegex(OWN_FORMS, r"type = DefenceMulSet\ntrigger1 = !IsHelper && Form >= 2\nvalue = 3\.")
        for name in ("Goku_Blue", "Goku_UI"):
            self.assertIn(AFTER_SSJ5, PACKS[name][0]["scripts"]["cns"], name)

    def test_nobody_steps_down_when_he_turns_into_another_goku(self):
        for name in CLIMB:
            top = strengths(name)[-1]
            linked = [rules.LEVELS[next(n for n in CLIMB if f"{n.lower()}_umf" == form["character"])]["level"] * form["attack"]
                      for form in PACKS[name][0]["abilities"]["forms"] if "character" in form]
            if own_forms(PACKS[name][0]):
                self.assertGreater(max(linked, default=top + 1), top - 1, name)
                self.assertGreater(min(linked, default=top + 1), strengths(name)[-2], name)
            self.assertEqual(linked, sorted(set(linked)), name)

    def test_the_fight_multiplies_every_goku_by_his_level(self):
        for name in CLIMB:
            doc = PACKS[name][0]
            self.assertEqual(rules.LEVELS[name]["script"], 4.0, name)
            self.assertAlmostEqual(doc["mugen"]["constants"]["data.attack"] / rules.LEVELS[name]["level"], .59, delta=.004, msg=name)
            power = [text for text in doc["scripts"]["cns"] if "AttackMulSet" in text and "[Statedef -2]" in text and "(1.15 ** Form)" in text]
            self.assertEqual(len(power), 1, name)
            if name != "Goku_SSJ4":
                self.assertEqual({form["attack"] for form in own_forms(doc)} - {1.15}, set(), name)


class Instinct(unittest.TestCase):
    def test_only_ultra_instinct_dodges_by_standing_still(self):
        rule = (OVERLAYS / "goku_ui_instinct.cns").read_text(encoding="utf-8")
        self.assertEqual([name for name in CLIMB if rule in PACKS[name][0]["scripts"]["cns"]], ["Goku_UI"])
        for number in goku_kit.LEAN:
            self.assertIn(number, PACKS["Goku_UI"][0]["mugen"]["anims"])

    def test_a_grab_still_reaches_him(self):
        rule = (OVERLAYS / "goku_ui_instinct.cns").read_text(encoding="utf-8")
        read = re.search(r"(?m)^attr = (.+)$", rule)[1].split(",")
        self.assertEqual({kind for kind in read if kind.endswith("T")}, set())


if __name__ == "__main__":
    unittest.main()
