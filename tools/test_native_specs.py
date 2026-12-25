"""Rules of the native fighters: every spec is complete and credited, and no new command steals an original one."""
import glob
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "native"))
from build import AWAITING_AUTHOR, EMAIL, author, without_addresses  # noqa: E402
from bundle import LEXICON, paced, read_toml  # noqa: E402
from inputs import assign, chord, parse, steals  # noqa: E402
from kit import slug  # noqa: E402
from moves import Moves  # noqa: E402
from story import bond_problems, bonds, load, pack_id, problems, rivals  # noqa: E402

ROOT = os.path.dirname(HERE)
SPECS = {os.path.basename(p)[:-5]: read_toml(p) for p in glob.glob(os.path.join(HERE, "native", "specs", "*.toml"))}
HAND = os.path.join(HERE, "native", "hand")
ALREADY_NATIVE = {"BlackWidow", "Goku_SS4", "Goku_SSJ4_Vision"}


class SpecsTest(unittest.TestCase):
    def test_every_original_fighter_has_a_spec(self):
        chars = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, "chars", "*.zip"))}
        self.assertEqual(chars - ALREADY_NATIVE, set(SPECS))

    def test_a_pack_whose_author_was_not_asked_is_not_published(self):
        self.assertEqual([n for n in AWAITING_AUTHOR if os.path.exists(os.path.join(ROOT, "umf", f"{n}_UMF.zip"))], [])

    def test_every_spec_has_a_complete_story(self):
        self.assertEqual([p for name, spec in SPECS.items() for p in (problems(name, spec, load(name)) if load(name) else [f"{name} has no story"])], [])

    def test_a_fighter_with_a_hand_made_layer_tells_a_story_too(self):
        for path in glob.glob(os.path.join(HAND, "*.toml")):
            name, spec = os.path.basename(path)[:-5], read_toml(path)
            self.assertEqual((problems(name, spec, load(name)), spec["id"]), ([], pack_id(name)))
            self.assertGreaterEqual(len(rivals(name, bonds())), 2, name)

    def test_every_fighter_knows_at_least_two_others_and_each_pair_is_written_once(self):
        found = bonds()
        self.assertEqual(bond_problems(found, set(SPECS) | ALREADY_NATIVE | {"Goku_SSJ4"}), [])
        self.assertEqual([n for n in SPECS if len(rivals(n, found)) < 2], [])

    def test_both_sides_of_a_bond_can_speak_first(self):
        one = {"a": "Itachi", "b": "Pain", "kind": "teammate", "a_opens": ["1", "2", "3"], "b_answers": ["4", "5", "6"], "b_opens": ["7", "8", "9"], "a_answers": ["10", "11", "12"]}
        mine, theirs = rivals("Itachi", [one])["pain_umf"], rivals("Pain", [one])["itachi_umf"]
        self.assertEqual((mine["intro"], theirs["taunt"], theirs["intro"], mine["taunt"]), ("1", "4", "7", "10"))
        self.assertEqual(mine["translations"]["pt"], {"intro": "2", "taunt": "11"})

    def test_the_original_author_is_always_named(self):
        for name, spec in SPECS.items():
            self.assertTrue((spec.get("credit") or author(name)).strip(), f"{name} has no author to credit")

    def test_each_fighter_brings_three_specials_a_super_and_an_ultimate_of_its_own(self):
        for name, spec in SPECS.items():
            moves = [*spec["specials"], spec["super"], spec["ultimate"]]
            self.assertGreaterEqual(len(spec["specials"]), 3, name)
            self.assertEqual(len({slug(m["name"]) for m in moves}), len(moves), f"{name} repeats a move name")
            for m in moves:
                self.assertTrue(hasattr(Moves, "do_" + m["do"]), f"{name}: no template {m['do']}")

    def test_the_story_reads_in_three_languages(self):
        for name, spec in SPECS.items():
            self.assertEqual((len(spec["bio"]), len(spec["title"]), len(spec["quotes"])), (3, 3, 3), name)
            self.assertTrue(all(spec["bio"]) and all(spec["title"]), name)

    def test_words_of_a_spec_exist_in_the_lexicon(self):
        for name, spec in SPECS.items():
            for table, key in (("nation", "nation"), ("team", "team"), ("style", "style"), ("passive", "passive")):
                self.assertIn(spec[key], LEXICON[table], f"{name}.{key}")

    def test_sizes_stay_in_the_range_the_engine_accepts(self):
        for name, spec in SPECS.items():
            self.assertTrue(0.25 <= spec["scale"] <= 4 and 60 <= spec["height"] <= 170, f"{name}: {spec['scale']} {spec['height']}")


class CommandsTest(unittest.TestCase):
    def test_a_new_move_never_answers_to_an_original_command(self):
        original = ["~D, DF, F, x", "~D, DF, F, y", "~D, DB, B, a", "~30$B, F, x", "F, F", "~D, DF, F, D, DF, F, x+y"]
        ours = assign(["one", "two", "three"], ["super"], ["ult"], original)
        self.assertEqual(len(set(ours.values())), 5)
        for command in ours.values():
            for theirs in original:
                if parse(theirs)[1]:
                    self.assertFalse(steals(parse(command), parse(theirs)), f"{command} fires on {theirs}")

    def test_the_combo_takes_two_buttons_the_author_left_free(self):
        self.assertEqual(chord(["x", "~D, DF, F, x+a", "a+x", "y+b"]), "z+c")

    def test_the_combo_never_fires_at_the_end_of_an_original_motion(self):
        self.assertEqual(chord(["~D, DF, F, x+a", "~D, DB, B, y+b+z"]), "z+c")

    def test_a_bond_points_to_the_id_the_pack_really_has(self):
        bond = {"a": "Hawkeye", "b": "BlackWidow", "kind": "friend", **{turn: ["1", "2", "3"] for turn in ("a_opens", "b_answers", "b_opens", "a_answers")}}
        self.assertEqual(list(rivals("Hawkeye", [bond])), ["black_widow"])

    def test_an_ultimate_never_doubles_a_direction_at_the_end_so_it_does_not_dash(self):
        ultimate = assign([], [], ["ult"], [])["ult"]
        path, _ = parse(ultimate)
        self.assertEqual((path.count("F"), path.count("B")), (1, 1), ultimate)

    def test_a_character_with_every_command_taken_is_reported(self):
        every = [f"{m}, {b}" for m in ("~D, DF, F", "~D, DB, B") for b in ("a", "b", "c", "x", "y", "z")]
        self.assertTrue(assign(["one"], [], [], every)["one"])


class BundleTest(unittest.TestCase):
    def test_a_bigger_fighter_walks_at_the_pace_of_the_original(self):
        found = {"velocity.walk.fwd": [2.4], "velocity.jump.neu": [0.0, -8.4], "movement.yaccel": [0.44]}
        self.assertEqual(paced(found, 2), {"velocity.walk.fwd.x": 1.2, "velocity.jump.y": -4.2, "movement.yaccel": 0.22})

    def test_author_notes_travel_without_e_mail_addresses(self):
        note = b"By Someone\r\nmail: some.one-2@mail.example.com\r\nCredits: @friend"
        self.assertEqual(re.findall(EMAIL, note), [b"some.one-2@mail.example.com"])

    def test_script_comments_lose_the_address_and_keep_the_line_break(self):
        script = {"text": "; by Someone\r\nsome.one@mail.example.com\r\n[State 0]\ntype = Null"}
        clean = json.loads(without_addresses(json.dumps(script).encode()))
        self.assertEqual(clean["text"], "; by Someone\r\n(address removed)\r\n[State 0]\ntype = Null")


if __name__ == "__main__":
    unittest.main()
