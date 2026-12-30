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
import vegeta_kit  # noqa: E402

SPEC = tomllib.loads((ROOT / "tools" / "native" / "exact" / "Vegeta_SSJ4.toml").read_text(encoding="utf-8"))
REMIX = SPEC["remix"]
COMMANDS = REMIX["commands"]
SCRIPTS = "\n".join((ROOT / "tools" / "overlays" / name).read_text(encoding="utf-8") for name in REMIX["scripts"])
FACE = 9999
KIT = vegeta_kit.read("vegeta")
DONOR = "Vegeta_SSJ4"
KIT_FIGHTERS = ("Vegeta_HD", "Vegeta_HD3")


def repeated(values):
    return [value for value, times in Counter(values).items() if times > 1]


def pack(name):
    with zipfile.ZipFile(ROOT / "umf" / f"{name}_UMF.zip") as archive:
        return (json.loads(archive.read(f"{name}_UMF/{name.lower()}_umf.json")),
                json.loads(archive.read(f"{name}_UMF/sprites/meta.json")), set(archive.namelist()))


PACKS = {name: pack(name) for name in (DONOR, *KIT_FIGHTERS)}


def packed(name=DONOR):
    return PACKS[name][0]


def moves_of(doc):
    found = list(doc.get("moves", []))
    for form in doc.get("abilities", {}).get("forms", []):
        found += form.get("moves", [])
    return found


def kit_texts(name):
    doc = PACKS[name][0]
    return vegeta_kit.scripts(KIT, name, sorted({move["id"] for move in moves_of(doc) if move.get("id")}))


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


class VegetaHDAndHD3(unittest.TestCase):
    def test_both_play_the_same_kit_as_vegeta_ssj4(self):
        donor = {command["name"]: command for command in packed(DONOR)["scripts"]["commands"]}
        for name in KIT_FIGHTERS:
            commands = packed(name)["scripts"]["commands"]
            mine = {command["name"]: command for command in commands}
            self.assertEqual(set(mine), set(donor), name)
            for key, command in donor.items():
                self.assertEqual({k: v for k, v in mine[key].items() if k != "display"},
                                 {k: v for k, v in command.items() if k != "display"}, (name, key))
            self.assertEqual(mine["final_explosion"]["display"], "Explosão Final (última forma)")

    def test_every_ability_has_one_name_state_and_input(self):
        for name in KIT_FIGHTERS:
            commands = packed(name)["scripts"]["commands"]
            moves = [command for command in commands if "state" in command]
            for key in ("name", "state", "display"):
                self.assertEqual(repeated(command[key] for command in moves), [], name)
            # The same key is a rush on the ground and a kick in the air.
            self.assertEqual(repeated(command["input"] for command in moves), ["c"], name)

    def test_the_kit_states_exist_once_and_the_scripts_are_in_the_pack(self):
        self.assertTrue(KIT["stand_in"])
        for name in KIT_FIGHTERS:
            doc = PACKS[name][0]
            texts = kit_texts(name)
            states = [int(number) for text in texts for number in re.findall(r"^\[Statedef (\d+)\]", text, re.M)]
            self.assertEqual(repeated(states), [], name)
            listed = {command["state"] for command in doc["scripts"]["commands"] if "state" in command}
            self.assertEqual(listed - set(states), set(), name)
            for text in texts:
                if text.lstrip().startswith("[Statedef 42100]"):
                    self.assertIn(text, doc["scripts"]["cns"], name)
            self.assertIn("[Statedef -1]", "\n".join(texts))

    def test_the_kit_never_waits_for_a_retired_command(self):
        for name in KIT_FIGHTERS:
            doc = PACKS[name][0]
            texts = "\n".join(kit_texts(name))
            for retired in doc["mugen"]["retired"]:
                self.assertNotIn(f'"{retired}"', texts, (name, retired))
            cmd = doc["mugen"]["cmd"]["text"]
            known = {found.lower() for found in re.findall(r'(?im)^\s*name\s*=\s*"?([^"\r\n]+?)"?\s*$', cmd)}
            self.assertEqual(set(doc["mugen"]["retired"]) - known, set(), name)
        self.assertEqual(packed("Vegeta_HD")["mugen"]["retired"], ["zanzoken", "fflash", "bigbang"])
        self.assertEqual(packed("Vegeta_HD3")["mugen"]["retired"], ["ssj4", "zanzoken", "fflash", "bigbang"])

    def test_author_moves_keep_their_inputs_before_the_kit(self):
        for name in KIT_FIGHTERS:
            doc, _meta, files = PACKS[name]
            texts = "\n".join(kit_texts(name))
            for move in moves_of(doc):
                self.assertIn(f'command != "m_{move["id"]}"', texts, (name, move["id"]))
            self.assertTrue({"Vegeta_HD": {"Regent's Wrath", "Sovereign Dusk"}, "Vegeta_HD3": {"Super Saiyan 4", "Eclipse Crown"}}[name]
                            <= {form["name"] for form in doc["abilities"]["forms"]})
            self.assertIn(f"{name}_UMF/README.txt", files)
            with zipfile.ZipFile(ROOT / "umf" / f"{name}_UMF.zip") as archive:
                self.assertIn("OverMind", archive.read(f"{name}_UMF/README.txt").decode("utf-8"))
            self.assertIn("OverMind", json.dumps(doc, ensure_ascii=False))

    def test_every_action_and_picture_the_kit_plays_is_in_the_pack(self):
        kit = KIT
        ids = [int(key) for key in REMIX["anims"]] + [int(crop["anim"]) for crop in REMIX["crops"]]
        donor_pictures = {(s["g"], s["i"]) for s in PACKS[DONOR][1]["sff"]["sprites"]}
        for name in KIT_FIGHTERS:
            doc, meta, files = PACKS[name]
            anims = doc["mugen"]["anims"]
            pictures = {(s["g"], s["i"]): s for s in meta["sff"]["sprites"]}
            for number in ids + [9050, 10047]:
                if str(number) not in anims:
                    continue
                for frame in anims[str(number)]["frames"]:
                    if frame["g"] in kit["blank_groups"] or (frame["g"], frame["i"]) not in donor_pictures:
                        continue
                    self.assertIn((frame["g"], frame["i"]), pictures, (name, number, frame))
                    self.assertIn(f"{name}_UMF/sprites/{pictures[frame['g'], frame['i']]['file']}", files, (name, number))
            for number in ids:
                self.assertIn(str(number), anims, (name, number))
                for frame in anims[str(number)]["frames"]:
                    if frame["g"] in kit["blank_groups"]:
                        continue
                    if frame["g"] >= 10000:
                        self.assertIn(frame["g"], kit["copy_groups"], (name, number, frame))

    def test_super_saiyan_4_look_has_its_own_twin_animations(self):
        doc, meta, files = PACKS["Vegeta_HD3"]
        texts = "\n".join(doc["scripts"]["cns"])
        pictures = {(s["g"], s["i"]): s for s in meta["sff"]["sprites"]}
        self.assertIn("Var(9) = 1", texts)
        for base, twin in ((42100, 62100), (42200, 62200), (42501, 62501), (42803, 62803), (42900, 62900)):
            self.assertIn(str(twin), doc["mugen"]["anims"])
            self.assertIn(f"value = {twin}", texts)
            self.assertNotEqual(doc["mugen"]["anims"][str(base)]["frames"], doc["mugen"]["anims"][str(twin)]["frames"])
            self.assertTrue(any(frame["g"] >= 10000 for frame in doc["mugen"]["anims"][str(twin)]["frames"]))
            for frame in doc["mugen"]["anims"][str(twin)]["frames"]:
                if frame["g"] not in KIT["blank_groups"]:
                    self.assertIn((frame["g"], frame["i"]), pictures, (twin, frame))
                    self.assertIn(f"Vegeta_HD3_UMF/sprites/{pictures[frame['g'], frame['i']]['file']}", files)
        hd = PACKS["Vegeta_HD"][0]
        self.assertNotIn("62100", hd["mugen"]["anims"])
        self.assertNotIn("kit look", "\n".join(hd["scripts"]["cns"]))

    def test_the_kit_brings_the_gold_and_green_palettes_of_the_donor(self):
        with zipfile.ZipFile(ROOT / "umf" / "Vegeta_SSJ4_UMF.zip") as archive:
            palettes = {number: archive.read(f"Vegeta_SSJ4_UMF/sprites/pal{number}.act") for number in (9, 10)}
        for name in KIT_FIGHTERS:
            with zipfile.ZipFile(ROOT / "umf" / f"{name}_UMF.zip") as archive:
                for number, data in palettes.items():
                    self.assertEqual(archive.read(f"{name}_UMF/sprites/pal{number}.act"), data, (name, number))

    def test_the_old_author_states_lead_to_the_new_abilities(self):
        hd = "\n".join(kit_texts("Vegeta_HD"))
        for old, new in ((2000, 42200), (5500, 42700), (7000, 42700), (4000, 42400), (4200, 42400)):
            self.assertRegex(hd, rf"\[Statedef {old}\]\ntype = S\nanim = {new}\n")
        hd3 = "\n".join(kit_texts("Vegeta_HD3"))
        for old, new in ((13000, 42700), (14000, 42400), (15500, 42200)):
            self.assertRegex(hd3, rf"\[Statedef {old}\]\ntype = S\nanim = {new}\n")


class KitRules(unittest.TestCase):
    def test_look_and_power_belongs_to_vegeta_ssj4_alone(self):
        self.assertIn("vegeta_ssj4_look_and_power.cns", vegeta_kit.layer(KIT)["scripts"])
        for name in KIT_FIGHTERS:
            self.assertIn("vegeta_ssj4_look_and_power.cns", vegeta_kit.look(KIT, name)["without_scripts"])
            self.assertNotIn("[State -2, Always The Fourth Level]", "\n".join(kit_texts(name)))

    def test_routes_take_over_only_without_the_moves_of_this_fighter(self):
        text = vegeta_kit.adapt_routes(vegeta_kit.overlay("vegeta_ssj4_routes.cns"), ["a_move"])
        self.assertIn('command != "m_a_move"', text)
        self.assertNotIn("m_vegeta_ssj4_ember_art", text)
        self.assertIn("StateNo = [200,240]", text)
        self.assertIn("StateNo = [10200,10430]", text)
        self.assertIn("StateNo = [600,630]", text)

    def test_old_ways_are_written_from_the_table(self):
        text = vegeta_kit.old_ways_text({"2000": 42200})
        self.assertEqual(text.count("[Statedef 2000]"), 1)
        self.assertIn("value = 42200", text)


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
