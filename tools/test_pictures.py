import os
import shutil
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "native"))
from pictures import squeeze  # noqa: E402


@unittest.skipUnless(shutil.which("oxipng"), "oxipng is only on machines that build fighters")
class PicturesTest(unittest.TestCase):
    def test_the_game_reads_the_same_indices_and_palette(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "s1.png")
            picture = Image.new("P", (90, 60), 0)
            picture.putpalette([c for i in range(256) for c in (i, 255 - i, 40)])
            picture.paste(200, (10, 10, 50, 40))
            picture.save(path, compress_level=0)
            before, pixels, palette = os.path.getsize(path), picture.tobytes(), picture.getpalette()
            squeeze(folder)
            with Image.open(path) as after:
                self.assertEqual((after.mode, after.size, after.tobytes(), after.getpalette()), ("P", (90, 60), pixels, palette))
            self.assertLess(os.path.getsize(path), before)

    def test_a_folder_without_pictures_is_fine(self):
        with tempfile.TemporaryDirectory() as folder:
            squeeze(folder)


if __name__ == "__main__":
    unittest.main()
