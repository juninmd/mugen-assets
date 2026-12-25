import json
import os
import pathlib
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "native"))
from look import dress  # noqa: E402


def act(red, green, blue):
    return bytes([red, green, blue] * 255 + [0, 0, 0])


class LookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        for name, data in (("pal1.act", act(255, 128, 0)), ("pal2.act", act(200, 0, 0))):
            with open(os.path.join(self.dir, name), "wb") as fh:
                fh.write(data)
        sprites = []
        for group, index, size, fill in ((9000, 0, (25, 25), 1), (9000, 1, (120, 140), 1), (3002, 0, (160, 240), 7)):
            picture = Image.new("P", size, fill)
            picture.putpalette([0, 0, 255] * 256)
            picture.putpixel((0, 0), 0)
            name = f"s{group}_{index}.png"
            picture.save(os.path.join(self.dir, name))
            sprites.append({"g": group, "i": index, "axis": [3, 3], "size": list(size), "file": name})
        with open(os.path.join(self.dir, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump({"sff": {"sprites": sprites}}, fh)

    def picture(self, name):
        return Image.open(os.path.join(self.dir, name)).convert("RGBA")

    def test_the_pictures_come_from_his_own_drawing_in_the_chosen_color(self):
        dress(self.dir, {"palette": 2, "portrait": {"sprite": [3002, 0], "bust": [0, 0, 120, 140], "face": [0, 0, 25, 25]}})
        bust = self.picture("s9000_1.png")
        self.assertEqual((bust.size, bust.getpixel((60, 70)), bust.getpixel((0, 0))[3]), ((120, 140), (200, 0, 0, 255), 0))
        self.assertEqual(self.picture("s9000_0.png").size, (25, 25))
        with open(os.path.join(self.dir, "meta.json"), encoding="utf-8") as fh:
            entries = json.load(fh)["sff"]["sprites"]
        self.assertEqual([(s["axis"], s.get("rgba")) for s in entries], [([0, 0], True), ([0, 0], True), ([3, 3], None)])

    def test_a_fighter_with_his_own_pictures_is_left_alone(self):
        before = {p.name: p.read_bytes() for p in pathlib.Path(self.dir).iterdir()}
        dress(self.dir, {})
        self.assertEqual({p.name: p.read_bytes() for p in pathlib.Path(self.dir).iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
