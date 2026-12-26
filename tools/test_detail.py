import json
import pathlib
import sys
import tomllib
import unittest

import numpy as np
from PIL import Image

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS / "detail"))
from palette import Shades, read_act  # noqa: E402

RECIPES = sorted((TOOLS / "detail").glob("*.toml"))


class DetailTest(unittest.TestCase):
    def packs(self):
        for file in RECIPES:
            sprites = TOOLS.parent / "umf" / file.stem / "sprites"
            yield tomllib.loads(file.read_text()), sprites, json.loads((sprites / "meta.json").read_text())["sff"]["sprites"]

    def test_the_detailed_sprite_covers_the_same_box_as_the_base_one(self):
        for recipe, folder, sprites in self.packs():
            detailed = [s for s in sprites if "detail" in s]
            self.assertTrue(detailed)
            for s in detailed:
                density = s["detail"]["density"]
                with self.subTest(file=s["detail"]["file"]), Image.open(folder / s["detail"]["file"]) as picture:
                    self.assertEqual(picture.size, tuple(side * density for side in s["size"]))
                    self.assertEqual(picture.mode, "P", "a transformation recolors the body by palette entry")

    def test_new_shades_never_touch_a_color_the_original_uses(self):
        for recipe, folder, _ in self.packs():
            shades, colors = Shades(recipe), read_act(folder / "pal1.act")
            first, last = recipe["free"]
            grown = shades.grow(colors)
            changed = {int(entry) for entry in np.flatnonzero((grown != colors).any(1))}
            self.assertTrue(all(first <= entry <= last for entry in changed))
            np.testing.assert_array_equal(grown, colors, "the shipped palettes already hold the shades")

    def test_every_form_has_its_own_shades(self):
        for recipe, folder, _ in self.packs():
            shades = Shades(recipe)
            for act in folder.glob("pal*.act"):
                colors = read_act(act)
                np.testing.assert_array_equal(shades.grow(colors), colors, act.name)


if __name__ == "__main__":
    unittest.main()
