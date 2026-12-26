"""A new look keeps every pixel of the author: only the colors of the hair, the eyes and the auras change."""
import json
import os
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "native"))
from repaint import along, repaint  # noqa: E402

SKIN, EYE, OUTLINE, SHEEN = 10, 11, 254, 253


def body():
    """A head: outlined skin with a mass of black hair on top, and an eye."""
    pixels = np.zeros((40, 40), np.uint8)
    pixels[14:36, 10:30] = OUTLINE
    pixels[15:35, 11:29] = SKIN
    pixels[4:16, 8:32] = OUTLINE
    pixels[8:10, 12:26] = SHEEN
    pixels[24, 16] = EYE
    return pixels


class RepaintTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = tmp.name
        colors = np.arange(256, dtype=np.uint8).repeat(3)
        picture = Image.fromarray(body(), "P")
        picture.putpalette(colors.tobytes())
        picture.save(self.at("body.png"), transparency=0)
        with open(self.at("pal1.act"), "wb") as fh:
            fh.write(colors.reshape(-1, 3)[::-1].tobytes())
        sprites = [{"g": 0, "i": 0, "file": "body.png", "pal": 0}]
        with open(self.at("meta.json"), "w", encoding="utf-8") as fh:
            json.dump({"acts": [1], "sff": {"sprites": sprites}}, fh)

    def at(self, name):
        return os.path.join(self.folder, name)

    def entry(self, act, k):
        with open(self.at(act), "rb") as fh:
            data = fh.read()
        return tuple(data[(255 - k) * 3:(255 - k) * 3 + 3])

    def test_black_hair_gets_colors_of_its_own_and_the_outline_stays_black(self):
        repaint(self.folder, {"hair": ["#100000", "#400000", "#800000", "#ff0000"]})
        after = np.array(Image.open(self.at("body.png")))
        hair = after != body()
        self.assertTrue(hair[5:13, 10:30].all())
        self.assertFalse(hair[20:].any(), "the line around the body is not hair")
        painted = np.array(Image.open(self.at("body.png")).convert("RGB"))
        self.assertEqual(tuple(painted[8, 16]), (255, 0, 0))
        self.assertEqual(tuple(painted[35, 20]), (OUTLINE,) * 3)

    def test_the_palette_file_and_the_picture_take_the_same_color(self):
        repaint(self.folder, {"dye": {str(EYE): "#3ac8ff"}})
        self.assertEqual(self.entry("pal1.act", EYE), (0x3a, 0xc8, 0xff))
        self.assertEqual(tuple(np.array(Image.open(self.at("body.png")).convert("RGB"))[24, 16]), (0x3a, 0xc8, 0xff))
        self.assertTrue((np.array(Image.open(self.at("body.png"))) == body()).all())

    def test_a_form_has_a_palette_of_its_own_that_the_scripts_can_pick(self):
        ramp = ["#100000", "#400000", "#800000", "#ff0000"]
        repaint(self.folder, {"hair": ramp, "look": [{"act": 7, "hair": ["#000010", "#000040", "#000080", "#0000ff"], "dye": {str(EYE): "#ffffff"}}]})
        with open(self.at("meta.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["acts"], [1, 7])
        lock = int(np.array(Image.open(self.at("body.png")))[8, 16])
        self.assertEqual((self.entry("pal1.act", lock), self.entry("pal7.act", lock)), ((255, 0, 0), (0, 0, 255)))
        self.assertEqual((self.entry("pal7.act", EYE), self.entry("pal7.act", SKIN)), ((255, 255, 255), (SKIN,) * 3))

    def test_a_ramp_keeps_the_light_and_the_shadow(self):
        made = along(["#000000", "#800000", "#ff8080"], np.array([[0, 0, 0], [128, 128, 128], [255, 255, 255]], float))
        self.assertEqual([tuple(c) for c in made.tolist()][::2], [(0, 0, 0), (255, 128, 128)])
        self.assertTrue((np.diff(made.max(axis=1).astype(int)) > 0).all())


if __name__ == "__main__":
    unittest.main()
