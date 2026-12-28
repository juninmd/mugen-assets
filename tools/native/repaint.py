"""Another look for a fighter out of the author's own pictures: the hair, the eyes and the auras take new colors, every pixel stays where it is.

`dye`   gives new colors to palette entries that only paint one thing (golden hair, eyes).
`hair`  finds black hair, which shares its color with the outlines, and gives it entries of its own.
`tint`  moves the color of whole effects (auras, beams) to another ramp and keeps their light and shadow.
`photo` does the same to the hair of the portraits.
`look`  writes one more palette, for a form of the fighter that a script picks with RemapPal.
"""
import json
import os

import numpy as np
from PIL import Image

INK = (252, 253, 254, 255)
SHEEN = 253
FREE = range(188, 222)
STEPS = ((0, 1), (0, -1), (1, 0), (-1, 0))


def rgb(code):
    return tuple(int(code[k:k + 2], 16) for k in (1, 3, 5))


def shift(mask, dy, dx, off=False):
    """The mask moved by one cell; what comes in from outside the picture is `off`."""
    out = np.full_like(mask, off)
    h, w = mask.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = mask[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def shrink(mask):
    return np.logical_and.reduce([mask, *(shift(mask, *s) for s in STEPS)])


def grow(mask, inside, times):
    for _ in range(times):
        mask = np.logical_or.reduce([mask, *(shift(mask, *s) for s in STEPS)]) & inside
    return mask


def hair_of(pixels):
    """Black hair of a small body: the only place where the ink is a mass instead of a line."""
    ink = np.isin(pixels, INK)
    dark = np.isin(pixels, (SHEEN, 254, 255))
    mass = shrink(dark)
    seeds = grow(mass, dark, 1) & (pixels == SHEEN)
    core = grow(seeds, grow(mass, dark, 1), pixels.size)
    hair = grow(core, dark, 3) & ink
    return hair | tips(hair, dark, pixels)


def tips(hair, dark, pixels):
    """Ends of a lock that only touch the rest by a corner: dark cells with nothing of the body around."""
    painted = (pixels != 0) & ~dark
    lonely = dark & ~hair & ~np.logical_or.reduce([shift(painted, *s) for s in STEPS])
    near = hair
    for _ in range(3):
        wide = np.logical_or.reduce([near, *(shift(near, y, x) for y in (-1, 0, 1) for x in (-1, 0, 1))])
        near = near | (wide & lonely)
    return near & ~hair


def shades(hair, pixels):
    """0 is the rim, then darker to lighter toward the middle; the author's sheen is the brightest."""
    first = shrink(hair)
    second = shrink(first)
    tone = np.zeros(hair.shape, np.uint8)
    tone[first] = 1
    tone[second] = 2
    lit = hair & (pixels == SHEEN)
    tone[lit] = 3
    tone[shift(lit, 1, 0) & hair & ~lit & first] = 2
    return tone


class Paint:
    def __init__(self, folder, plan):
        self.folder, self.plan = folder, plan
        with open(os.path.join(folder, "meta.json"), encoding="utf-8") as fh:
            self.sprites = [s for s in json.load(fh)["sff"]["sprites"] if s.get("file")]
        self.files = {s["file"]: s for s in self.sprites}
        self.locks, self.acts = [], []
        self.body = next(s["pal"] for s in self.sprites if (s["g"], s["i"]) == (0, 0))

    def path(self, name):
        return os.path.join(self.folder, name)

    def bodies(self):
        return [f for f, s in self.files.items() if s["pal"] == self.body and s["g"] != 9000]

    def set_entries(self, colors):
        """New colors for entries of the body palette, in every .act and in every picture that carries it."""
        for act in sorted(f for f in os.listdir(self.folder) if f.endswith(".act")):
            with open(self.path(act), "rb") as fh:
                data = bytearray(fh.read())
            for entry, color in colors.items():
                at = (255 - entry) * 3
                data[at:at + 3] = bytes(color)
            with open(self.path(act), "wb") as fh:
                fh.write(data)
        self.recolor_palette(self.body, lambda entries: {**entries, **colors})
        for file in self.bodies():
            picture = Image.open(self.path(file))
            entries = np.array(picture.getpalette()).reshape(-1, 3)
            for entry, color in colors.items():
                if entry < len(entries):
                    entries[entry] = color
            self.write(file, picture, np.array(picture), entries)

    def write(self, file, picture, pixels, entries):
        out = Image.fromarray(pixels.astype(np.uint8), "P")
        out.putpalette(entries.astype(np.uint8).tobytes())
        clear = picture.info.get("transparency")
        out.save(self.path(file), **({} if clear is None else {"transparency": clear}))

    def recolor_palette(self, number, change):
        path = self.path(f"sffpal_{number}.png")
        if not os.path.exists(path):
            return
        swatch = Image.open(path)
        mode, size = swatch.mode, swatch.size
        colors = np.array(swatch.convert("RGBA")).reshape(-1, 4)
        after = change({k: tuple(int(v) for v in c[:3]) for k, c in enumerate(colors)})
        for k, color in after.items():
            colors[k, :3] = color
        Image.fromarray(colors.reshape(size[1], size[0], 4), "RGBA").convert(mode).save(path)

    def dye(self, colors):
        self.set_entries({int(k): rgb(c) for k, c in colors.items()})

    def hair(self, ramp):
        taken = set()
        pictures = {f: np.array(Image.open(self.path(f))) for f in self.bodies()}
        for pixels in pictures.values():
            taken |= set(np.unique(pixels).tolist())
        spare = [k for k in FREE if k not in taken][:len(ramp)]
        for file, pixels in pictures.items():
            if self.files[file]["g"] in self.plan.get("bald", ()):
                continue
            hair = hair_of(pixels)
            if hair.any():
                picture = Image.open(self.path(file))
                tone = np.array(spare, np.uint8)[shades(hair, pixels)]
                self.write(file, picture, np.where(hair, tone, pixels), np.array(picture.getpalette()).reshape(-1, 3))
        self.set_entries(dict(zip(spare, map(rgb, ramp))))
        self.locks = spare

    def look(self, act, hair=(), dye=None, wash=None):
        """One more .act for a form of the fighter: the first colors with other hair, other entries or a layer of one color over all."""
        with open(self.path("pal1.act"), "rb") as fh:
            data = np.frombuffer(fh.read()[:768], np.uint8).reshape(-1, 3)[::-1].astype(float)
        if wash:
            data = data * (1 - wash[1]) + np.array(rgb(wash[0])) * data.max(axis=1, keepdims=True) / 255 * wash[1]
        for entry, color in {**dict(zip(self.locks, hair)), **(dye or {})}.items():
            data[int(entry)] = rgb(color)
        with open(self.path(f"pal{act}.act"), "wb") as fh:
            fh.write(np.rint(data).astype(np.uint8)[::-1].tobytes())
        self.acts.append(act)

    def tint(self, groups, ramp):
        numbers = {s["pal"] for s in self.sprites if s["g"] in groups} - {self.body}
        for number in numbers:
            self.recolor_palette(number, lambda e: dict(zip(e, map(tuple, along(ramp, np.array(list(e.values()), float)).tolist()))))
        for file, sprite in self.files.items():
            if sprite["pal"] in numbers:
                picture = Image.open(self.path(file))
                self.write(file, picture, np.array(picture), along(ramp, np.array(picture.getpalette(), float).reshape(-1, 3)))

    def photo(self, sprite, kind, ramp, box=None, keep=()):
        """Hair of a drawing: `gold` by its hue, `ink` by being the big dark mass; `box` is where to look and `keep` where not to."""
        entry = next(s for s in self.sprites if [s["g"], s["i"]] == list(sprite))
        colors = np.array(Image.open(self.path(entry["file"])).convert("RGBA"))
        area = np.zeros(colors.shape[:2], bool)
        left, top, right, bottom = box or (0, 0, area.shape[1], area.shape[0])
        area[top:bottom, left:right] = True
        for left, top, right, bottom in keep:
            area[top:bottom, left:right] = False
        area &= colors[..., 3] > 0
        plain = colors[..., :3].astype(float)
        hue = HUES[kind](plain)
        chosen = area & (hue if kind != "ink" else mass_of(hue & area))
        if kind == "ink":
            plain[chosen] = np.maximum(plain[chosen], np.where(shrink(shrink(chosen))[chosen], 88, 40)[:, None])
        colors[chosen, :3] = along(ramp, plain[chosen])
        Image.fromarray(colors, "RGBA").save(self.path(entry["file"]), optimize=True)
        entry["rgba"] = True

    def finish(self):
        path = self.path("meta.json")
        with open(path, encoding="utf-8") as fh:
            meta = json.load(fh)
        meta["acts"] = sorted({*meta["acts"], *self.acts})
        redrawn = {s["file"] for s in self.sprites if s.get("rgba")}
        for sprite in meta["sff"]["sprites"]:
            if sprite.get("file") in redrawn:
                sprite["rgba"] = True
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(meta, fh, separators=(",", ":"))


def along(ramp, colors):
    """Colors moved to a ramp from dark to light, each at the place its own light had."""
    stops = np.array([rgb(c) for c in ramp], float)
    at = (colors.max(axis=1) * 0.65 + colors.mean(axis=1) * 0.35) / 255 * (len(stops) - 1)
    low = np.clip(at.astype(int), 0, len(stops) - 2)
    part = (at - low)[:, None]
    return np.rint(stops[low] * (1 - part) + stops[low + 1] * part).astype(np.uint8)


def gold(c):
    red, green, blue = c[..., 0], c[..., 1], c[..., 2]
    return (red > 70) & (red >= green * 0.98) & (red - blue > 14) & (green - blue > (red - blue) * 0.52)


def ink(c):
    return (c.max(axis=-1) < 185) & (c.max(axis=-1) - c.min(axis=-1) < 26)


def flame(c):
    return c[..., 2] > c[..., 0] + 24


HUES = {"gold": gold, "ink": ink, "flame": flame}


def mass_of(dark):
    """The big dark pieces with their thin ends, without the lines of the drawing."""
    core = shrink(shrink(dark))
    whole, left = np.zeros_like(dark), core.copy()
    while left.any():
        seed = np.zeros_like(dark)
        seed[np.unravel_index(left.argmax(), left.shape)] = True
        size = 0
        while seed.sum() != size:
            size = seed.sum()
            seed = grow(seed, core, 8)
        left &= ~seed
        if size > core.sum() * 0.008:
            whole |= seed
    return grow(whole, dark, 5)


def repaint(folder, plan):
    """`plan` is the [paint] table of a spec."""
    paint = Paint(folder, plan)
    if "dye" in plan:
        paint.dye(plan["dye"])
    if "hair" in plan:
        paint.hair(plan["hair"])
    for tint in plan.get("tint", ()):
        paint.tint(set(tint["groups"]), tint["ramp"])
    for photo in plan.get("photo", ()):
        paint.photo(**photo)
    for look in plan.get("look", ()):
        paint.look(**look)
    paint.finish()
