import json
import os
import sys
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "native"))
from painted import PAINTED, quiet
from words import pack_id


class Painted(unittest.TestCase):
    def test_no_hosted_pack_shows_the_painted_dialogue(self):
        for name in PAINTED:
            with zipfile.ZipFile(os.path.join(HERE, "..", "umf", f"{name}_UMF.zip")) as pack:
                layer = json.loads(pack.read(f"{name}_UMF/{pack_id(name)}.json"))
            self.assertEqual(layer, quiet(name, layer), f"{name}: run python tools/native/words.py --packs")

    def test_an_emptied_animation_keeps_its_length(self):
        name = next(iter(PAINTED))
        frames = [{"g": 191, "i": 0, "t": 60, "x": 4.0}, {"g": 191, "i": 1, "t": -1}]
        layer = {"mugen": {"anims": {n: {"frames": frames, "loop": 1} for n in PAINTED[name]}}}
        done = quiet(name, layer)["mugen"]["anims"][PAINTED[name][0]]
        self.assertEqual([f["t"] for f in done["frames"]], [60, -1])
        self.assertEqual({f["g"] for f in done["frames"]}, {-1})
        self.assertEqual(done["loop"], 1)


if __name__ == "__main__":
    unittest.main()
