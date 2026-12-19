import struct
import unittest

from sff import SFF


def raw_v2_sff(pixels):
    """Minimal SFF v2 with one palette and one raw (fmt 0) sprite."""
    width, height = len(pixels), 1
    hdr = bytearray(512)
    hdr[0:11] = b"ElecbyteSpr"
    hdr[15] = 2
    spr_off = 512
    pal_off = spr_off + 28
    ld_off = pal_off + 16
    palette = bytes([255, 0, 0, 255, 0, 255, 0, 255])
    sprite = struct.pack("<4H2hHBBIIHH", 0, 0, width, height, 0, 0, 0, 0, 0, len(palette), 4 + len(pixels), 0, 0)
    pal = struct.pack("<4HII", 0, 0, 2, 0, 0, len(palette))
    data = struct.pack("<I", len(pixels)) + pixels
    struct.pack_into("<7I", hdr, 36, spr_off, 1, pal_off, 1, ld_off, 0, ld_off)
    return bytes(hdr) + sprite + pal + palette + data


class SffV2Raw(unittest.TestCase):
    def test_raw_sprite_skips_the_four_byte_data_header(self):
        sff = SFF(raw_v2_sff(bytes([0, 1])))
        img = sff.rgba(sff.sprites[0])
        self.assertEqual(img[0, 0].tolist(), [255, 0, 0, 0])
        self.assertEqual(img[0, 1].tolist(), [0, 255, 0, 255])


if __name__ == "__main__":
    unittest.main()
