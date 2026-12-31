import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pose_audit  # noqa: E402


def body(left, blade=0):
    im = Image.new("RGBA", (400, 400))
    draw = ImageDraw.Draw(im)
    draw.rectangle((left, 100, left + 60, 399), fill=(200, 40, 40, 255))
    if blade:
        draw.rectangle((left + 60, 200, left + 60 + blade, 205), fill=(230, 230, 230, 255))
    return im


def pack(folder, anims, pictures):
    path = Path(folder) / "Test_UMF.zip"
    frames = {n: {"axisX": 200, "axisY": 400, "refHeight": 400} for n in pictures}
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("Test_UMF/test.json", json.dumps({"anims": {k: {"frames": v} for k, v in anims.items()}}))
        z.writestr("Test_UMF/sprites/meta.json", json.dumps({"frames": frames}))
        for name, im in pictures.items():
            data = io.BytesIO()
            im.save(data, "PNG")
            z.writestr(f"Test_UMF/sprites/{name}.png", data.getvalue())
    return path


class PoseAuditTest(unittest.TestCase):
    def run_audit(self, anims, pictures):
        with tempfile.TemporaryDirectory() as tmp:
            p = pose_audit.Pack(pack(tmp, anims, pictures))
            try:
                return dict(pose_audit.audit(p))
            finally:
                p.zip.close()

    def test_a_walk_drawn_behind_the_axis_is_found(self):
        found = self.run_audit({"idle": ["a*8"], "walk": ["b*4"]}, {"a": body(170), "b": body(100)})
        self.assertIn("off the stance", found["walk"])

    def test_a_long_blade_does_not_count_as_a_moved_body(self):
        self.assertEqual(self.run_audit({"idle": ["a*8"], "walk": ["b*4"]}, {"a": body(170), "b": body(170, blade=160)}), {})

    def test_a_frozen_defeat_and_a_blinking_victory_are_found_and_a_cycle_is_not(self):
        art = {n: body(170) for n in "abc"}
        frozen = {"idle": ["a*8"], "lose": ["a*-1"], "win": ["a*12", "b*14"]}
        self.assertEqual(set(self.run_audit(frozen, art)), {"lose", "win"})
        moving = {"idle": ["a*8"], "lose": ["a*4", "b*8", "c*8"], "win": ["a*12", {"pose": "b", "ticks": 4}, "c*9"]}
        self.assertEqual(self.run_audit(moving, art), {})

    def test_an_empty_drawing_and_a_missing_animation_do_not_stop_the_report(self):
        self.assertEqual(self.run_audit({"idle": ["a*8"], "walk": ["e*4"]}, {"a": body(170), "e": Image.new("RGBA", (400, 400))}), {})

    def test_the_sheet_holds_every_audited_pose_and_the_exit_code_tells_the_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = pack(tmp, {"idle": ["a*8"], "walk": ["b*4"]}, {"a": body(170), "b": body(100)})
            out = Path(tmp) / "sheet.png"
            self.assertEqual(pose_audit.main([str(source), "--sheet", str(out)]), 1)
            with Image.open(out) as im:
                self.assertEqual(im.width, 2 * int(120 * 1.6))


if __name__ == "__main__":
    unittest.main()
