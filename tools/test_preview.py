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

    def test_a_fighter_of_the_old_sprite_format_is_drawn_in_its_first_palette(self):
        # The palette stored in the picture is black here; players see the colors of pal1.act.
        idle = Image.new("P", (400, 400), 1)
        idle.putpalette([0] * 768)
        png = io.BytesIO()
        idle.save(png, "PNG")
        act = bytearray(768)
        act[(255 - 1) * 3 + 1] = 255
        pack = pack_with({
            "Old_UMF/old.json": '{"name": "Old"}',
            "Old_UMF/sprites/meta.json": '{"sff": {"version": 1, "sprites": [{"g": 0, "i": 0, "file": "s0_0.png"}]}}',
            "Old_UMF/sprites/s0_0.png": png.getvalue(),
            "Old_UMF/sprites/pal1.act": bytes(act),
        })
        card = preview.umf_card(pack, "Old_UMF.zip")
        self.assertEqual(card.getpixel((332, 120))[:3], (0, 255, 0))

    def test_the_card_shows_the_standing_animation_and_not_sprite_zero(self):
        # Magneto keeps leftover art in sprite 0,0; his standing animation uses group 1.
        def png(color):
            out = io.BytesIO()
            Image.new("RGBA", (400, 400), color).save(out, "PNG")
            return out.getvalue()
        pack = pack_with({
            "Mag_UMF/mag.json": '{"name": "Mag", "mugen": {"anims": {"0": {"frames": [{"g": 1, "i": 0}]}}}}',
            "Mag_UMF/sprites/meta.json": '{"sff": {"version": 2, "sprites": [{"g": 0, "i": 0, "file": "a.png"}, {"g": 1, "i": 0, "file": "b.png"}]}}',
            "Mag_UMF/sprites/a.png": png((255, 0, 0, 255)),
            "Mag_UMF/sprites/b.png": png((0, 0, 255, 255)),
        })
        self.assertEqual(preview.umf_card(pack, "Mag_UMF.zip").getpixel((332, 120))[:3], (0, 0, 255))


if __name__ == "__main__":
    unittest.main()
