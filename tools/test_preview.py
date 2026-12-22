import io
import unittest
import zipfile

from PIL import Image

import preview


def pack_with(members):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in members.items():
            zf.writestr(name, text)
    return preview.Pack(buf)


class MissingSprite(unittest.TestCase):
    def test_char_without_sprite_file_names_the_file(self):
        pack = pack_with({"Foo/Foo.def": "[Files]\nsprite = Foo.sff\n"})
        with self.assertRaisesRegex(ValueError, "missing sprite file: Foo/Foo.sff"):
            preview.char_card(pack, "Foo.zip")

    def test_stage_without_sprite_file_names_the_file(self):
        pack = pack_with({"stages/Bar.def": "[BGdef]\nspr = bar.sff\n"})
        with self.assertRaisesRegex(ValueError, "missing stage sprite file: bar.sff"):
            preview.stage_card(pack, "Bar.zip")


class NativeUmf(unittest.TestCase):
    def test_frame_metadata_without_sff_falls_back_to_the_idle_pose(self):
        png = io.BytesIO()
        Image.new("RGBA", (400, 400), (255, 0, 0, 255)).save(png, "PNG")
        pack = pack_with({
            "Foo_UMF/foo.json": '{"name": "Foo"}',
            "Foo_UMF/sprites/meta.json": '{"frames": {}}',
            "Foo_UMF/sprites/01_idle.png": png.getvalue(),
        })
        card = preview.umf_card(pack, "Foo_UMF.zip")
        self.assertEqual(card.size, preview.CARD)
        self.assertEqual(card.getpixel((332, 120))[:3], (255, 0, 0))

    def test_3d_fighter_without_sprites_uses_its_model_portrait(self):
        png = io.BytesIO()
        Image.new("RGBA", (400, 400), (0, 0, 255, 255)).save(png, "PNG")
        pack = pack_with({
            "Bar_UMF/bar.json": '{"name": "Bar"}',
            "Bar_UMF/sprites/meta.json": "{}",
            "Bar_UMF/sprites/model_portrait.png": png.getvalue(),
        })
        card = preview.umf_card(pack, "Bar_UMF.zip")
        self.assertEqual(card.getpixel((332, 120))[:3], (0, 0, 255))


if __name__ == "__main__":
    unittest.main()
