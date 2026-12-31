"""The poses that came from outside the old packs, and the animations around them, must look like the same fighter."""
import io
import json
import tomllib
import unittest

import numpy as np
from PIL import Image

from test_originals import RECIPES, ROOT, pack, poses

EXTRAS = sorted(p.name for p in (ROOT / "tools" / "originals" / "extra").iterdir() if p.name != "Oboro")
RED = (345, 12)


def document(z):
    return json.loads(z.read(next(n for n in z.namelist() if n.count("/") == 1 and n.endswith(".json"))))


def red_pixels(z, name, box):
    im = Image.open(io.BytesIO(z.read(f"Marlow_UMF/sprites/{name}.png"))).convert("RGBA").crop(box)
    a, (h, s, v) = np.asarray(im)[..., 3], np.moveaxis(np.asarray(im.convert("RGB").convert("HSV")).astype(float), 2, 0)
    hue = h * 360 / 255
    return int(((a > 0) & ((hue >= RED[0]) | (hue <= RED[1])) & (s > .55 * 255) & (v > .35 * 255)).sum())


class FluidTest(unittest.TestCase):
    def test_a_dizzy_or_taunting_fighter_keeps_the_size_of_the_stance(self):
        for name in EXTRAS:
            with self.subTest(name), pack(name) as z:
                frames = json.loads(z.read(f"{name}_UMF/sprites/meta.json"))["frames"]
                sizes = tomllib.loads((RECIPES / f"{name}.toml").read_text(encoding="utf-8")).get("extraScale", {})
                for pose in ("dizzy0", "tauntPose"):
                    wanted = frames["idle0"]["refHeight"] * sizes.get(pose, 1.0)
                    self.assertAlmostEqual(frames[pose]["refHeight"], wanted, delta=.1, msg=pose)

    def test_the_last_pose_of_a_round_breathes_instead_of_blinking_or_freezing(self):
        for name in EXTRAS:
            with self.subTest(name), pack(name) as z:
                anims = document(z)["anims"]
                for anim in ("win", "lose"):
                    held = anims[anim]["frames"][anims[anim].get("loop", 0):]
                    drawn = set(poses({"anims": {anim: {"frames": held}}}))
                    self.assertGreater(len(drawn), 1, anim)
                    self.assertLessEqual(len({d.split("_")[0] for d in drawn}), 1 if "loop" in anims[anim] else 9, anim)

    def test_marlow_wears_boots_of_one_colour(self):
        with pack("Marlow") as z:
            for pose, box in {"idle0": (50, 300, 260, 400), "dizzy0": (120, 300, 290, 400), "lose": (222, 300, 300, 400), "walk0": (0, 320, 400, 400)}.items():
                self.assertLess(red_pixels(z, pose, box), 60, pose)


if __name__ == "__main__":
    unittest.main()
