"""Snap AI-generated extra sprites to a fighter's crisp original pixel-art master palette."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def _hex_rgb(h: str):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


# Master 32-color palette sampled from Oboro's original clean sprites
# (03_attack2, 14_lie, 12_fall1, 13_fall2, str1, crouch, guard) + Oboro.toml steelRamp.
OBORO_PALETTE = np.array([
    # Ink & espresso haori/robe
    _hex_rgb("#1a1012"), _hex_rgb("#1e1518"), _hex_rgb("#21191d"),
    _hex_rgb("#392d29"), _hex_rgb("#3b2d2c"), _hex_rgb("#4f3242"),
    _hex_rgb("#592127"),
    # Royal plum-purple hair highlights
    _hex_rgb("#411a35"), _hex_rgb("#502354"), _hex_rgb("#5e2b60"),
    _hex_rgb("#6f3270"), _hex_rgb("#85478c"), _hex_rgb("#9a55a4"),
    # Pure crimson trim & sash
    _hex_rgb("#6e080c"), _hex_rgb("#770a0c"), _hex_rgb("#a51014"),
    _hex_rgb("#cc181b"), _hex_rgb("#d31915"), _hex_rgb("#e62920"),
    _hex_rgb("#ee2723"),
    # Warm ivory hakama & skin
    _hex_rgb("#96695b"), _hex_rgb("#b8826a"), _hex_rgb("#c9a083"),
    _hex_rgb("#e5b58a"), _hex_rgb("#f6cfa6"), _hex_rgb("#fcd9a7"),
    _hex_rgb("#fce2b2"), _hex_rgb("#fbe3b9"),
    # Crisp steel katana blade
    _hex_rgb("#5a5668"), _hex_rgb("#8a879c"), _hex_rgb("#c2c0d0"),
    _hex_rgb("#f8f4f6"),
], dtype=np.float32)

# Sprites that should be horizontally flipped to match the original pose orientation.
FLIP_X = {
    "Oboro": {"lie_a"},
}


def snap_oboro_rgba(rgba: np.ndarray, palette: np.ndarray = OBORO_PALETTE) -> np.ndarray:
    """Correct magenta hue drift and snap opaque pixels to the crisp master palette."""
    out = rgba.copy()
    fg = rgba[..., 3] > 128
    out[..., 3] = np.where(fg, 255, 0).astype(np.uint8)
    if not fg.any():
        out[..., :3] = 0
        return out

    rgb = rgba[fg, :3].astype(np.float32)
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    rgb2 = rgb.copy()

    # Dark/medium magenta hair highlights -> royal plum-purple
    is_hair_hi = (b > g + 10.0) & (r < 170.0) & (r > 55.0) & (g < 75.0) & (r > b * 0.7)
    rgb2[is_hair_hi, 0] = r[is_hair_hi] * 0.78
    rgb2[is_hair_hi, 1] = g[is_hair_hi] * 1.15 + 10.0
    rgb2[is_hair_hi, 2] = np.clip(b[is_hair_hi] * 1.45 + 18.0, 0, 255)

    # Bright magenta-crimson (trim, sash) -> pure crimson
    is_bright_mag = (b > g + 12.0) & (r >= 170.0) & (g < 120.0)
    rgb2[is_bright_mag, 2] = np.minimum(b[is_bright_mag], g[is_bright_mag] + 10.0)
    rgb2[is_bright_mag, 0] = np.clip(r[is_bright_mag] * 1.06, 0, 255)

    # Soft pinkish cream highlights -> warm ivory
    is_pink_cream = (b > g + 4.0) & (g >= 120.0) & (r >= 180.0)
    rgb2[is_pink_cream, 2] = np.minimum(b[is_pink_cream], g[is_pink_cream] * 0.90)

    # Redmean perceptual RGB distance to master palette
    idx = np.empty(len(rgb2), dtype=np.int32)
    step = 8192
    for i in range(0, len(rgb2), step):
        c = rgb2[i:i + step, None, :]
        p = palette[None, :, :]
        rm = 0.5 * (c[..., 0] + p[..., 0])
        dr = c[..., 0] - p[..., 0]
        dg = c[..., 1] - p[..., 1]
        db = c[..., 2] - p[..., 2]
        dist = (2.0 + rm / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rm) / 256.0) * db * db
        idx[i:i + step] = np.argmin(dist, axis=1)

    out[fg, :3] = palette[idx].astype(np.uint8)
    out[~fg, :3] = 0
    return out


def main():
    ap = argparse.ArgumentParser(description="Snap extra sprites to a fighter's original master palette.")
    ap.add_argument("fighter", choices=["Oboro"], help="Fighter name under tools/originals/extra/")
    args = ap.parse_args()

    folder = Path(__file__).resolve().parent / "extra" / args.fighter
    flips = FLIP_X.get(args.fighter, set())
    for p in sorted(folder.glob("*.png")):
        rgba = np.asarray(Image.open(p).convert("RGBA"))
        before_c = len(np.unique(rgba[rgba[..., 3] > 128, :3].reshape(-1, 3), axis=0))
        fixed = snap_oboro_rgba(rgba)
        if p.stem in flips:
            fixed = fixed[:, ::-1, :]
        after_c = len(np.unique(fixed[fixed[..., 3] > 128, :3].reshape(-1, 3), axis=0))
        Image.fromarray(fixed, mode="RGBA").save(p, optimize=True)
        flag = " [flipped]" if p.stem in flips else ""
        print(f"  {p.name:20s}: {before_c:5d} -> {after_c:2d} colors{flag}")


if __name__ == "__main__":
    main()
