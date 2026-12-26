"""Eat Lead holds the opponent under fire and only the grenade at the end knocks down."""
import json
import os
import re
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def value(controller, key):
    return re.search(rf"(?m)^{re.escape(key)}\s*=\s*(.+?)\s*$", controller).group(1)


class EatLeadTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "tools", "black_widow_extra.json"), encoding="utf-8") as fh:
            cls.layer = json.load(fh)["scripts"]
        with zipfile.ZipFile(os.path.join(ROOT, "umf", "BlackWidow_UMF.zip")) as zf:
            cls.packed = json.loads(zf.read("BlackWidow_UMF/black_widow.json"))["scripts"]

    def test_the_pack_carries_the_layer_as_written(self):
        self.assertEqual([c for c in self.layer["cns"] if c not in self.packed["cns"]], [])

    def test_the_layer_replaces_the_original_burst(self):
        self.assertTrue(self.packed["override"])
        self.assertTrue(any(c.startswith("[Statedef 3000]") for c in self.packed["cns"]))

    def test_no_bullet_knocks_down_and_the_grenade_does(self):
        bullets = next(c for c in self.packed["cns"] if c.startswith("[State 3000, bullets]"))
        grenade = next(c for c in self.packed["cns"] if c.startswith("[State 3004, hit]"))
        self.assertEqual({value(bullets, k) for k in ("fall", "air.fall")}, {"0"})
        self.assertEqual({value(grenade, k) for k in ("fall", "air.fall")}, {"1"})


if __name__ == "__main__":
    unittest.main()
