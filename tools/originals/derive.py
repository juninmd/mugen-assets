"""New poses and props made from a fighter's own drawings: turn a limb, spin the body, let the hair sway, cut a prop out."""
import numpy as np
from scipy import ndimage as nd

import motion
from layers import EIGHT, OPAQUE, hsv, in_hue
from unify import by_value, materials, polygon

SIZE = 400
ROOM = 120


def turn(a, zone, at, by, move=0):
    """Turn what is inside a polygon around a joint; degrees go clockwise. `move` slides the drawing to make room."""
    a = np.pad(a, ((ROOM, ROOM), (ROOM, ROOM), (0, 0)))
    zone, at = np.add(zone, ROOM), np.add(at, ROOM)
    inside = polygon(a.shape[:2], [zone]) & (a[..., 3] > 0)
    limb, rest = a.copy(), a.copy()
    limb[~inside] = 0
    rest[inside] = 0
    limb = motion.rotate(limb, at, by)
    return motion.over(rest, limb)[ROOM:-ROOM, ROOM - move:ROOM - move + SIZE]


def spin(a, axis, by):
    """Turn the whole body and put it back in the middle of the canvas. Returns the drawing, its axis, where a point went and how much it had to shrink."""
    big = np.pad(a, ((ROOM, ROOM), (ROOM, ROOM), (0, 0)))
    centre = (axis[0] + ROOM, axis[1] + ROOM - SIZE * .45)
    big = motion.rotate(big, centre, by)
    k = max(np.ptp(np.where(big[..., 3] > 0)[i]) + 1 for i in (0, 1)) / SIZE
    if k > 1:
        ys, xs = motion.grid(big)
        big = motion.sample(big, centre[1] + (ys - centre[1]) * k, centre[0] + (xs - centre[0]) * k)
    k = max(k, 1)
    ys, xs = np.where(big[..., 3] > 0)
    x0, y0 = (int(xs.min() + xs.max()) - SIZE) // 2, int(ys.max()) + 1 - SIZE
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    y, x = max(y0, 0), max(x0, 0)
    part = big[y:y0 + SIZE, x:x0 + SIZE]
    out[y - y0:y - y0 + part.shape[0], x - x0:x - x0 + part.shape[1]] = part
    c, z = np.cos(np.deg2rad(by)), np.sin(np.deg2rad(by))

    def follow(x, y):
        x, y = (x + ROOM - centre[0]) / k, (y + ROOM - centre[1]) / k
        return [float(centre[0] - x0 + x * c - y * z), float(centre[1] - y0 + x * z + y * c)]

    return out, (centre[0] - x0, float(SIZE)), follow, k


def sway(a, strands, swing):
    """Push loose hair and cloth sideways: nothing at the root (x, y), `swing` times (dx, dy) at the tip."""
    ys, xs = motion.grid(a)
    move = np.zeros((2,) + a.shape[:2], np.float32)
    for (x0, y0, x1, y1, wide, dx, dy), k in zip(strands, swing):
        u = np.array([x1 - x0, y1 - y0], np.float32)
        t = np.clip(((xs - x0) * u[0] + (ys - y0) * u[1]) / (u @ u), 0, 1.2)
        off = np.hypot(xs - x0 - t * u[0], ys - y0 - t * u[1])
        w = k * t ** 1.5 * np.clip(2 - off / wide, 0, 1)
        move += np.stack([w * dx, w * dy])
    return motion.sample(a, ys - move[1], xs - move[0])


def wave(a, phase, amp=4.0, length=70.0):
    """Let a flame dance: rows slide sideways more the higher they are."""
    ys, xs = motion.grid(a)
    rows = np.where((a[..., 3] > 0).any(1))[0]
    up = (rows.max() - ys) / max(np.ptp(rows), 1)
    return motion.sample(a, ys, xs - amp * up * np.sin(2 * np.pi * (ys / length + phase)))


def cut(a, spec, zones):
    """A prop taken out of a drawing, alone on its own canvas with its middle (or its foot) as the axis."""
    x0, y0, x1, y1 = spec["box"]
    part = a[y0:y1, x0:x1].copy()
    if "spare" in spec:
        part[polygon(a.shape[:2], [zones[spec["spare"]]])[y0:y1, x0:x1]] = 0
    h, s, v = hsv(part[..., :3])
    part[in_hue(h, 285, 320) & (s > .75) & (v > .6)] = 0
    part[part[..., 3] < OPAQUE] = 0
    lab, n = nd.label(part[..., 3] > 0, EIGHT)
    size = nd.sum(part[..., 3] > 0, lab, range(1, n + 1))
    for i, k in enumerate(size, 1):
        if k < size.max() * spec.get("least", .01):
            part[lab == i] = 0
    if spec.get("mirror"):
        part = np.concatenate([part, part[::-1]])
    if spec.get("flip"):
        part = part[:, ::-1]
    return part


def place(part, foot=False):
    ys, xs = np.where(part[..., 3] > 0)
    part = part[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = part.shape[:2]
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    x, y = (SIZE - w) // 2, SIZE - h if foot else (SIZE - h) // 2
    out[y:y + h, x:x + w] = part
    return out, (SIZE / 2, float(SIZE) if foot else SIZE / 2)


def glaze(a, stops, alpha):
    """One colour family by brightness and see-through: how a guardian made of light looks."""
    out = a.copy()
    body = a[..., 3] > 0
    if stops:
        by_value(out, body, stops)
    out[body, 3] = alpha
    return out


def hair_box(a):
    """Where the hair is, so that a transformation recolours it and leaves the cloth alone."""
    m = nd.binary_closing(materials(a)["hair"], EIGHT, iterations=2)
    lab, n = nd.label(m, EIGHT)
    if not n:
        return None
    size = nd.sum(m, lab, range(1, n + 1))
    ys, xs = np.where(np.isin(lab, np.where(size >= .02 * size.max())[0] + 1))
    return [int(max(xs.min() - 3, 0)), int(max(ys.min() - 3, 0)), int(xs.max() + 4), int(ys.max() + 4)]


def poses(sheet, recipe):
    """[pose]: a new body drawing from another one. Steps run in this order: limb, turn, spin, bend, sway."""
    zones = recipe.get("zones", {})
    for name, spec in recipe.get("pose", {}).items():
        src = spec["from"]
        a, was = sheet.art[src], sheet.at[src]
        axis, k = (was["axisX"], was["axisY"]), 1
        if "limb" in spec:
            x0, y0, x1, y1, wide = spec["limb"]
            a = motion.telescope(a, (x0, y0), (x1, y1), 1.0, np.deg2rad(spec["by"]), width=wide)
        if "turn" in spec:
            a = turn(a, zones[spec["turn"]], spec["at"], spec["by"], spec.get("move", 0))
        limb = dict(recipe["limb"].get(src, {}))
        if limb and ("limb" in spec or "turn" in spec):
            at = spec.get("at", limb["from"])
            c, z = np.cos(np.deg2rad(spec["by"])), np.sin(np.deg2rad(spec["by"]))
            x, y = limb["to"][0] - at[0], limb["to"][1] - at[1]
            limb["to"] = [float(at[0] + x * c - y * z), float(at[1] + x * z + y * c)]
        if "move" in spec:
            axis = axis[0] + spec["move"], axis[1]
            limb |= {end: [limb[end][0] + spec["move"], limb[end][1]] for end in ("from", "to") if end in limb}
        if "spin" in spec:
            a, axis, follow, k = spin(a, axis, spec["spin"])
            limb |= {end: follow(*limb[end]) for end in ("from", "to") if end in limb}
        if spec.get("flip"):
            a, axis = a[:, ::-1].copy(), (a.shape[1] - axis[0], axis[1])
        if "bend" in spec:
            a = motion.bend(a, axis[1], unit=was["refHeight"], **spec["bend"])
        if "sway" in spec:
            a = sway(a, recipe["strands"][spec.get("hair", src)], spec["sway"])
        if limb and not spec.get("flip"):
            recipe["limb"].setdefault(name, limb)
        sheet.add(name, a, src)
        sheet.at[name] |= {"axisX": axis[0], "axisY": axis[1], "refHeight": was["refHeight"] / k}


def props(sheet, recipe, raw):
    """[prop]: crows, flames and a moon leave the untouched drawing (`box`); a guardian is a clean pose turned into light."""
    for name, spec in recipe.get("prop", {}).items():
        if ("box" in spec) != raw:
            continue
        a = cut(sheet.art[spec["from"]], spec, recipe.get("zones", {})) if raw else sheet.art[spec["from"]]
        if "spin" in spec:
            a = np.pad(a, ((ROOM, ROOM), (ROOM, ROOM), (0, 0)))
            a = motion.rotate(a, (a.shape[1] / 2, a.shape[0] / 2), spec["spin"])
        if "wave" in spec:
            a = wave(np.pad(a, ((0, 0), (12, 12), (0, 0))), spec["wave"], spec.get("amp", 4.0))
        if "glaze" in spec or "alpha" in spec:
            a = glaze(a, spec.get("glaze"), spec.get("alpha", 255))
        a, axis = place(a, spec.get("foot", not raw))
        sheet.props[name] = a, {"axisX": axis[0], "axisY": axis[1], "refHeight": float(spec["tall"])}
    if not raw:
        for name, (a, at) in sheet.props.items():
            sheet.art[name], sheet.at[name] = a, at
