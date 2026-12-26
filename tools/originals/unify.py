"""Bring drawings made in different batches to one set of colours. Only colours change: no pixel moves or appears."""
import cv2
import numpy as np
from scipy import ndimage as nd

from layers import OPAQUE, hsv, in_hue

KNOTS = np.linspace(0, 1, 65)
LEVELS = (50, 92, 97, 99.5)
HEIGHT = {"red": (0, 1.1), "hair": (0, 1.12), "cloth": (1, 1.35)}
RED = (345, 10, .60, .22)
VIOLET = (268, 322, .30, .17)
STAIN = (296, 345, .55, .28)
CLOTH = (.60, .36)


def polygon(shape, points):
    m = np.zeros(shape, np.uint8)
    for p in points:
        cv2.fillPoly(m, [np.array(p, np.int32)], 1)
    return m > 0


def materials(a, spare=None):
    """Red trim, violet hair and dark cloth. Skin, linen and steel stay out, except for the magenta stains on them."""
    h, s, v = hsv(a[..., :3])
    solid = a[..., 3] >= OPAQUE
    if spare is not None:
        solid &= ~spare
    pick = lambda r: solid & in_hue(h, r[0], r[1]) & (s >= r[2]) & (v >= r[3])
    red = pick(RED) | pick((330, 345, .60, .22)) & (v < .4)
    stain = pick(STAIN) & ~red
    violet = pick(VIOLET) & ~red
    dark = solid & ~red & ~violet & (v < CLOTH[1]) & (s < CLOTH[0])
    linen = stain & ~violet & ~red & (h >= 312)
    return {"red": red, "hair": violet, "cloth": dark, "linen": linen}


def ramp(images, name):
    """Mean colour of one material at each brightness, taken from the drawings with the right colours."""
    cs = np.concatenate([a[materials(a)[name]][:, :3] for a in images]).astype(np.float32)
    v = cs.max(1) / 255
    out = np.stack([np.interp(KNOTS, *curve(v, cs[:, i])) for i in range(3)], 1)
    return out, np.percentile(v, LEVELS)


def curve(v, c, bins=24):
    edges = np.linspace(v.min(), v.max() + 1e-6, bins + 1)
    k = np.digitize(v, edges) - 1
    keep = [i for i in range(bins) if (k == i).sum() >= 12]
    return [v[k == i].mean() for i in keep], [np.median(c[k == i]) for i in keep]


def paint(out, mask, ramps, name, level=None, most=1.0):
    """`level` is the percentile that has to be as bright as in the book, `most` the limit that keeps grain from growing."""
    if mask.sum() < 8:
        return
    table, goal = ramps[name]
    v = out[mask][:, :3].max(1) / 255
    if level is not None:
        v = v * np.clip(goal[level] / max(np.percentile(v, LEVELS[level]), .02), .7, most)
    v = np.minimum(v, goal[3])
    out[mask, :3] = np.stack([np.interp(v, KNOTS, table[:, i]) for i in range(3)], 1).round().astype(np.uint8)


def by_value(out, mask, stops):
    """Recolour by brightness along (value, colour) stops."""
    if mask.any():
        at = [float(v) for v, _ in stops]
        c = np.array([[int(x[i:i + 2], 16) for i in (1, 3, 5)] for _, x in stops], np.float32)
        v = out[mask][:, :3].max(1) / 255
        out[mask, :3] = np.stack([np.interp(v, at, c[:, i]) for i in range(3)], 1).round().astype(np.uint8)


def pluck(a, zones, guard=2):
    """Take out the dark flames that lick a foot or a blade, up to the outline of what they touch."""
    h, s, v = hsv(a[..., :3])
    solid = a[..., 3] >= OPAQUE
    flame = solid & polygon(solid.shape, zones) & (in_hue(h, 262, 330) & (s > .25) | (v < .3))
    hard = solid & ~flame & ~in_hue(h, 262, 330) & (v > .4)
    flame &= nd.distance_transform_edt(~hard) > guard
    out = a.copy()
    out[flame] = 0
    return out


class Unifier:
    def __init__(self, spec, images):
        self.spec = spec
        self.ramps = {n: ramp(images, n) for n in ("red", "hair", "cloth")}

    def __call__(self, name, a):
        zone = lambda kind: polygon(a.shape[:2], self.spec.get(kind, {}).get(name, []))
        ink, tie, steel, faded, cloth, claw = (zone(k) for k in ("ink", "tie", "steel", "faded", "cloth", "claw"))
        out = a.copy()
        h, s, v = hsv(a[..., :3])
        solid = a[..., 3] >= OPAQUE
        claw &= in_hue(h, 285, 345) & (s > .35) & (v > .42)
        m = materials(a, spare=ink | tie | steel | claw)
        legs = m["hair"] & cloth
        m["hair"] &= ~legs
        m["cloth"] |= legs
        for kind in ("red", "hair", "cloth"):
            paint(out, m[kind], self.ramps, kind, *HEIGHT[kind])
        if name in self.spec["soiled"]:
            by_value(out, m["linen"], self.spec["linenRamp"])
        else:
            paint(out, m["linen"], self.ramps, "red")
        red = in_hue(h, 338, 10) & (s >= .55) & (v >= .22)
        paint(out, solid & ink & red, self.ramps, "red")
        by_value(out, solid & ink & ~red & ((v < .36) | in_hue(h, 285, 338) & (s > .4)), self.spec["inkRamp"])
        by_value(out, solid & claw, self.spec["inkRamp"])
        paint(out, solid & tie & (v > .22), self.ramps, "red")
        by_value(out, solid & steel, self.spec["steelRamp"])
        by_value(out, solid & faded & in_hue(h, 12, 55) & (s > .2), self.spec["fadedRamp"])
        return out


def twins(art):
    """Drawings that are the same picture under another name share what the recipe says about one of them."""
    first, out = {}, {}
    for n, a in art.items():
        out.setdefault(first.setdefault(a.tobytes(), n), []).append(n)
    return {n: names for names in out.values() for n in names}


def spread(table, same):
    """Give each entry to every twin of the drawing it names."""
    return {t: v for n, v in table.items() for t in same.get(n, [n])}


def share(recipe, same):
    """What a recipe says about one drawing holds for its twins, in the fighters that ask for one set of colours."""
    if "unify" not in recipe:
        return
    for k in ("erase", "star", "pluck"):
        recipe[k] = spread(recipe.get(k, {}), same)
    recipe["alone"] = sorted({t for n in recipe.get("alone", []) for t in same.get(n, [n])})
    spec = recipe["unify"]
    spec["soiled"] = [t for n in spec["soiled"] for t in same.get(n, [n])]
    recipe["unify"] = {k: spread(v, same) if isinstance(v, dict) else v for k, v in spec.items()}


def clean(sheet, recipe):
    for n, zones in recipe.get("pluck", {}).items():
        sheet.art[n] = pluck(sheet.art[n], zones)


def apply(sheet, recipe):
    spec = recipe.get("unify")
    if spec:
        colour = Unifier(spec, [sheet.art[n] for n in spec["book"]])
        for n, a in sheet.art.items():
            sheet.art[n] = colour(n.removesuffix("_full"), a)
