"""Rules of the native fighters: every spec is complete and credited, and no new command steals an original one."""
import glob
import json
import os
import re
import sys
import tempfile
import unittest
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "native"))
from build import EMAIL, pack, without_addresses  # noqa: E402
from bundle import LEXICON, paced, read_toml  # noqa: E402
from inputs import assign, chord, parse, steals  # noqa: E402
from kit import BANK, slug  # noqa: E402
from ladder import climbs  # noqa: E402
from moves import Moves  # noqa: E402
from poses import Poses  # noqa: E402
from remake import CORE, EX_COST, NOTE, Pictures, fighter  # noqa: E402
import exact  # noqa: E402
import goku_kit  # noqa: E402
import words  # noqa: E402
from story import bond_problems, bonds, load, own_moves, pack_id, problems, rivals  # noqa: E402
from withheld import WITHHELD  # noqa: E402

ROOT = os.path.dirname(HERE)
SPECS = {os.path.basename(p)[:-5]: read_toml(p) for p in glob.glob(os.path.join(HERE, "native", "specs", "*.toml"))}
REMADE = {os.path.basename(p)[:-5]: read_toml(p) for p in glob.glob(os.path.join(HERE, "native", "remakes", "*.toml"))}
EVERY = {**SPECS, **REMADE}
HAND = os.path.join(HERE, "native", "hand")
ALREADY_NATIVE = {"BlackWidow", "Goku_SS4", "Goku_SSJ4_Vision"}
EXACT = {name: exact.spec_of(name) for name in exact.names()}


class SpecsTest(unittest.TestCase):
    def test_a_converted_character_leaves_chars(self):
        chars = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, "chars", "*.zip"))}
        self.assertEqual(chars & set(EVERY), set())

    def test_every_spec_has_its_pack_unless_its_author_must_agree_first(self):
        without = {name for name in EVERY if not os.path.exists(os.path.join(ROOT, "umf", f"{name}_UMF.zip"))}
        self.assertEqual(without, WITHHELD & set(EVERY))

    def test_nothing_of_a_withheld_character_is_hosted(self):
        kept = [f"{kind}/{name}" for kind in ("chars", "umf", "previews/chars", "previews/umf") for name in WITHHELD
                if glob.glob(os.path.join(ROOT, kind, f"{name}.*")) + glob.glob(os.path.join(ROOT, kind, f"{name}_UMF*"))]
        self.assertEqual(kept, [])

    def test_a_withheld_character_cannot_be_packed_into_the_repository(self):
        for name in WITHHELD:
            with self.assertRaises(ValueError):
                pack(name, "never read")

    def test_every_withheld_character_has_a_link_for_whoever_wants_it(self):
        with open(os.path.join(ROOT, "PERSONAGENS-NAO-HOSPEDADOS.md"), encoding="utf-8") as fh:
            rows = [line for line in fh if line.startswith("|")]
        self.assertEqual([name for name in WITHHELD if not any(f"`{name}`" in row and "](http" in row for row in rows)], [])

    def test_a_fighter_is_either_converted_or_remade(self):
        self.assertEqual(set(SPECS) & set(REMADE), set())

    def test_a_remade_fighter_names_the_artist_and_asks_not_to_be_published(self):
        for name, spec in REMADE.items():
            note = NOTE.format(title=spec["name"], credit=spec["credit"], name=name)
            self.assertIn(spec["credit"], note, name)
            self.assertIn("do not put it in the public game", note, name)

    def test_the_horde_only_hurts_through_creatures_that_can_be_struck(self):
        with zipfile.ZipFile(os.path.join(ROOT, "umf", "Choujin_Biohazard_UMF.zip")) as pack_file:
            horde = json.loads(pack_file.read("Choujin_Biohazard_UMF/choujin_biohazard_umf.json"))
        self.assertTrue(horde["moves"])
        self.assertEqual([m["id"] for m in horde["moves"] if {"hit", "hits", "projectile", "damage", "throw"} & set(m)], [])

    def test_every_spec_has_a_complete_story(self):
        self.assertEqual([p for name, spec in EVERY.items() for p in (problems(name, spec, load(name), climbs(name)) if load(name) else [f"{name} has no story"])], [])

    def test_a_fighter_with_a_hand_made_layer_tells_a_story_too(self):
        for path in glob.glob(os.path.join(HAND, "*.toml")):
            name, spec = os.path.basename(path)[:-5], read_toml(path)
            self.assertEqual((problems(name, spec, load(name)), spec["id"]), ([], pack_id(name)))
            self.assertGreaterEqual(len(rivals(name, bonds())), 2, name)

    def test_a_fighter_whose_moves_were_made_elsewhere_tells_a_story_too(self):
        self.assertEqual(words.names(), ["Goku_SSJ4", "Goku_SSJ4_Vision"])
        for name in words.names():
            self.assertEqual(words.problems(name), [])
            pack = f"{name}_UMF"
            with open(os.path.join(ROOT, "umf", pack, f"{pack_id(name)}.json"), encoding="utf-8") as fh:
                layer = json.load(fh)
            self.assertEqual(words.tell(name, layer, bonds()), layer, f"{name}: run tools/native/words.py")

    def test_a_form_without_a_line_is_refused(self):
        with self.assertRaises(ValueError):
            words.forms("x", {"forms": []}, {"abilities": {"forms": [{"id": "ssj5"}]}})

    def test_every_fighter_knows_at_least_two_others_and_each_pair_is_written_once(self):
        found = bonds()
        self.assertEqual(bond_problems(found, set(EVERY) | set(EXACT) | ALREADY_NATIVE | {"Goku_SSJ4"}), [])
        self.assertEqual([n for n in [*EVERY, *EXACT] if len(rivals(n, found)) < 2], [])

    def test_a_fighter_with_only_the_moves_of_its_author_is_complete_and_credited(self):
        for name, spec in EXACT.items():
            self.assertEqual(exact.problems(name), [])
            self.assertTrue(spec["credit"].strip(), name)
            self.assertTrue(os.path.exists(os.path.join(ROOT, "umf", f"{name}_UMF.zip")), name)
            self.assertFalse(os.path.exists(os.path.join(ROOT, "chars", f"{name}.zip")), name)

    def test_the_extra_moves_of_an_exact_fighter_are_in_its_pack_and_steal_no_command(self):
        for name, spec in EXACT.items():
            with zipfile.ZipFile(os.path.join(ROOT, "umf", f"{name}_UMF.zip")) as zf:
                layer = json.loads(zf.read(f"{name}_UMF/{pack_id(name)}.json"))
            built = [*layer["moves"], *(m for f in layer["abilities"]["forms"] for m in f.get("moves", []))]
            wanted = [*spec["moves"], *(f["move"] for f in spec["forms"] if "move" in f)]
            self.assertEqual({m["id"] for m in built}, {slug(m["name"]) for m in wanted}, name)
            self.assertEqual(len({m["input"] for m in built}), len(built), name)
            theirs = [parse(c) for c in exact.commands(layer["mugen"]["cmd"]["text"])]
            self.assertEqual([m["id"] for m in built for t in theirs if t[0] and steals(parse(m["input"]), t)], [], name)

    def test_a_second_look_keeps_the_timing_and_the_boxes_of_the_first(self):
        poses = Poses.__new__(Poses)
        poses.next, poses.sprites = 60001, {(10200, 0): {}, (10200, 1): {}}
        poses.made = {"60000": {"frames": [{"g": 200, "i": i, "t": 3 + i, "clsn1": [[0, 0, 1, 1]]} for i in range(3)]}}
        other = poses.made[exact.twin(poses, "60000", {"200": 10200})]["frames"]
        self.assertEqual([(f["g"], f["i"], f["t"]) for f in other], [(10200, 0, 3), (10200, 1, 4), (10200, 1, 5)])
        self.assertTrue(all(f["clsn1"] for f in other))
        with self.assertRaises(ValueError):
            exact.twin(poses, "60000", {})

    def test_both_sides_of_a_bond_can_speak_first(self):
        one = {"a": "Itachi", "b": "Pain", "kind": "teammate", "a_opens": ["1", "2", "3"], "b_answers": ["4", "5", "6"], "b_opens": ["7", "8", "9"], "a_answers": ["10", "11", "12"]}
        mine, theirs = rivals("Itachi", [one])["pain_umf"], rivals("Pain", [one])["itachi_umf"]
        self.assertEqual((mine["intro"], theirs["taunt"], theirs["intro"], mine["taunt"]), ("1", "4", "7", "10"))
        self.assertEqual(mine["translations"]["pt"], {"intro": "2", "taunt": "11"})

    def test_the_original_author_is_always_named(self):
        for name, spec in EVERY.items():
            self.assertTrue(spec.get("credit", "").strip(), f"{name} has no author to credit")

    def test_each_fighter_brings_three_specials_a_super_and_an_ultimate_of_its_own(self):
        for name, spec in EVERY.items():
            moves = own_moves(spec)
            self.assertGreaterEqual(len(spec["specials"]) + (len(goku_kit.commands(goku_kit.read(spec["kit"]))) if "kit" in spec else 0), 3, name)
            self.assertNotEqual("ultimate" in spec, "kit" in spec, f"{name}: the ultimate comes from the spec or from the kit")
            self.assertEqual(len({slug(m["name"]) for m in moves}), len(moves), f"{name} repeats a move name")
            for m in moves:
                self.assertTrue(hasattr(Moves, "do_" + m["do"]), f"{name}: no template {m['do']}")

    def test_the_story_reads_in_three_languages(self):
        for name, spec in EVERY.items():
            self.assertEqual((len(spec["bio"]), len(spec["title"])), (3, 3), name)
            self.assertEqual(len(spec.get("quotes", "123")), 3, name)
            self.assertTrue(all(spec["bio"]) and all(spec["title"]), name)

    def test_words_of_a_spec_exist_in_the_lexicon(self):
        for name, spec in EVERY.items():
            for table, key in (("nation", "nation"), ("team", "team"), ("style", "style"), ("passive", "passive")):
                self.assertIn(spec[key], LEXICON[table], f"{name}.{key}")

    def test_sizes_stay_in_the_range_the_engine_accepts(self):
        for name, spec in EVERY.items():
            self.assertTrue(0.25 <= spec.get("scale", 1) <= 4 and 60 <= spec["height"] <= 170, name)


class AnyAction(dict):
    """A character that has every action, twelve pictures each, so that the builder can be tested without the real drawings."""

    def __contains__(self, name):
        return True

    def __getitem__(self, name):
        return {"frames": [{"g": int(name), "i": i, "t": 5, "clsn1": [[0, 0, 9, 9]]} for i in range(12)]}

    def get(self, name, other=None):
        return self[name]


class AnyPicture(dict):
    def get(self, key, other=None):
        return self[key]

    def __missing__(self, key):
        return {"g": key[0], "i": key[1], "axis": [20, 60], "file": "body.png"}


class RemakeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        Image.new("RGBA", (50, 61), (200, 60, 60, 255)).save(os.path.join(cls.tmp.name, "body.png"))
        cls.made, cls.poses = {}, {}
        for name, spec in REMADE.items():
            poses = Pictures.__new__(Pictures)
            poses.next, poses.made, poses.folder = 60000, {}, cls.tmp.name
            poses.anims, poses.sprites, poses.extents, poses.used, poses.unit = AnyAction(), AnyPicture(), {}, {}, 1.0
            poses.height, poses.pixels = spec["height"], 60
            cls.made[name] = fighter(name, {"credit": "Someone", **spec}, load(name), poses, {})
            cls.poses[name] = poses

    def test_nothing_of_the_original_engine_data_reaches_a_remade_fighter(self):
        for name, made in self.made.items():
            self.assertEqual([k for k in made if k.startswith("mugen")], [], name)
            self.assertTrue(all("clsn1" not in f for a in made["anims"].values() for f in a["frames"]), name)
            self.assertEqual({s["snd"][0] for m in made["moves"] for s in m["sounds"]}, {BANK}, name)

    def test_it_moves_blocks_falls_and_gets_up(self):
        for name, made in self.made.items():
            self.assertLessEqual({*CORE, "intro", "win", "lose", "taunt", "powerUp"}, set(made["anims"]), name)

    def test_it_has_every_button_in_the_three_heights_and_a_full_kit(self):
        for name, made in self.made.items():
            ids = [m["id"] for m in made["moves"]]
            self.assertLessEqual({f"{when}_{b}" for when in ("stand", "crouch", "air") for b in "xyzabc"}, set(ids), name)
            self.assertGreaterEqual(sum(m["kind"] == "special" and not m["id"].startswith("ex_") for m in made["moves"]), 6, name)
            self.assertEqual(sum(m["kind"] == "super" for m in made["moves"]), 3, name)
            self.assertTrue(all(m["cost"] == EX_COST for m in made["moves"] if m["id"].startswith("ex_")), name)
            self.assertIn("projectile", next(m for m in made["moves"] if m["input"] == "~D, DF, F, x"), name)

    def test_no_two_moves_share_an_id_or_a_command(self):
        for name, made in self.made.items():
            moves = [*made["moves"], *(m for f in made["abilities"]["forms"] for m in f["moves"])]
            self.assertEqual(len({m["id"] for m in moves}), len(moves), name)
            typed = [(m["input"], m.get("when", "stand")) for m in moves if "rekka" not in m]
            self.assertEqual(sorted({t for t in typed if typed.count(t) > 1}), [], name)

    def test_a_cancel_leads_to_a_move_that_exists(self):
        for name, made in self.made.items():
            ids = {m["id"] for m in made["moves"]}
            self.assertEqual([c for m in made["moves"] for c in m.get("cancels", []) if c not in ids], [], name)

    def test_a_grab_and_a_thrown_object_have_a_hit_box_that_can_touch(self):
        for name, made in self.made.items():
            for m in made["moves"]:
                if "throw" in m:
                    self.assertGreaterEqual(made["anims"][m["anim"]]["frames"][m["throw"]["at"] - 1]["hit"]["radius"], 20, f"{name} {m['id']}")
                for shot in m.get("projectile", []):
                    frame = made["anims"][shot["anim"]]["frames"][0]
                    self.assertTrue("effect" in frame or "box" in frame["hit"] or "hit" in frame, f"{name} {m['id']}")


class ZoomTest(unittest.TestCase):
    def test_a_point_of_the_drawing_grows_with_the_body_and_its_hit_box_does_not(self):
        with tempfile.TemporaryDirectory() as folder:
            Image.new("RGBA", (50, 60), (200, 60, 60, 255)).save(os.path.join(folder, "body.png"))
            sprites = [{"g": 200, "i": 0, "axis": [20, 60], "file": "body.png"}]
            anims = {"200": {"frames": [{"g": 200, "i": 0, "t": 5}]}}
            small, big = Poses(folder, anims, sprites, 60), Poses(folder, anims, sprites, 120, zoom=2)
            frame = small.frames("200")[0]
            self.assertEqual([v * 2 for v in small.tip(frame)], big.tip(frame))
            self.assertEqual(small.strike_box(frame), big.strike_box(frame))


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
