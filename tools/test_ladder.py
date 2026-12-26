"""Transformations that turn a fighter into another one: every step leads to a pack that is here and fits in the wheel."""
import json
import os
import sys
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "native"))
from ladder import SLOTS, climbs, ladder_problems, ladders, links, steps_after  # noqa: E402
from story import pack_id  # noqa: E402

UMF = os.path.join(os.path.dirname(HERE), "umf")
LINE = ["One.", "Um.", "Uno."]


def step(fighter, **more):
    return {"fighter": fighter, "name": fighter, "cost": 100, "attack": 1.5, "defense": 1.1, "element": "fire", "emblem": "ape", "color": "#ffffff", "accent": "#000000", "line": LINE, **more}


def forms(name):
    with zipfile.ZipFile(os.path.join(UMF, f"{name}_UMF.zip")) as zf:
        return json.loads(zf.read(f"{name}_UMF/{pack_id(name)}.json"))["abilities"]["forms"]


class LadderTest(unittest.TestCase):
    def test_every_ladder_is_complete_and_leads_to_fighters_that_exist(self):
        here = {f[:-8] for f in os.listdir(UMF) if f.endswith("_UMF.zip")}
        self.assertEqual(ladder_problems(ladders(), here), [])

    def test_a_ladder_with_a_missing_fighter_or_too_many_steps_is_refused(self):
        found = ladder_problems([{"step": [step(f"f{n}") for n in range(SLOTS + 1)]}], {f"f{n}" for n in range(SLOTS)})
        self.assertEqual(found, [f"f{SLOTS} is not a fighter", f"the wheel holds {SLOTS} slots"])

    def test_a_fighter_climbs_only_to_the_steps_after_it(self):
        ladder = [{"step": [step("a"), step("b"), step("c")], "cost": {"b": {"c": 40}}}]
        self.assertEqual([climbs(n, ladder) for n in ("a", "b", "c", "other")], [["b", "c"], ["c"], [], None])
        self.assertEqual([s["cost"] for s in steps_after("a", ladder)], [100, 100])
        self.assertEqual([s["cost"] for s in steps_after("b", ladder)], [40])

    def test_a_step_can_open_a_form_that_the_other_fighter_has(self):
        self.assertNotIn("characterForm", links("a", {}, [{"step": [step("a"), step("b")]}])[0])
        self.assertEqual(links("a", {}, [{"step": [step("a"), step("b", form=2)]}])[0]["characterForm"], 2)
        for one in (s for ladder in ladders() for s in ladder["step"] if "form" in s):
            own = [f for f in forms(one["fighter"]) if "character" not in f]
            self.assertIn(one["form"], range(1, len(own) + 1), one["fighter"])

    def test_each_pack_carries_the_links_of_its_ladder(self):
        for ladder in ladders():
            for one in ladder["step"]:
                name = one["fighter"]
                made = forms(name)
                self.assertLess(len(made), SLOTS, f"{name}: the wheel also shows the fighter itself")
                keys = ("character", "characterForm", "cost", "attack", "defense")
                self.assertEqual([[f.get(k) for k in keys] for f in made if "character" in f], [[f.get(k) for k in keys] for f in links(name, {})], f"{name}: run tools/native/build.py or words.py")
                self.assertLessEqual(sum(f["cost"] for f in made), 3000, f"{name}: a full bar does not reach the last form")


if __name__ == "__main__":
    unittest.main()
