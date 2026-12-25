"""Split a fighter sprite into the body and the effects painted around it."""
import cv2
import numpy as np
from scipy import ndimage as nd

OPAQUE = 40
EIGHT = np.ones((3, 3), bool)


def hsv(rgb):
    """Hue in degrees, saturation and value from 0 to 1."""
    h, s, v = cv2.split(cv2.cvtColor(np.ascontiguousarray(rgb).astype(np.float32) / 255, cv2.COLOR_RGB2HSV))
    return h, s, v


def in_hue(h, lo, hi):
    return (h >= lo) & (h <= hi) if lo <= hi else (h >= lo) | (h <= hi)


def effect_colour(rgb, rules):
    """Pixels whose colour belongs to one of the rules (hue range, minimum saturation, minimum value)."""
    h, s, v = hsv(rgb)
    out = np.zeros(h.shape, bool)
    for lo, hi, smin, vmin in rules:
        out |= in_hue(h, lo, hi) & (s >= smin) & (v >= vmin)
    return out


def near_white(rgb, floor=205, spread=40):
    mx, mn = rgb.max(-1).astype(int), rgb.min(-1).astype(int)
    return (mn >= floor) & (mx - mn <= spread)


def flood(seed, allowed):
    return nd.binary_propagation(seed & allowed, structure=EIGHT, mask=allowed)


def components(mask):
    lab, n = nd.label(mask, EIGHT)
    return lab, np.asarray(nd.sum(mask, lab, range(1, n + 1))).reshape(-1)


def colour_book(images, least=6):
    """Table of the colours that the clean poses of a fighter use, five bits per channel."""
    table = np.zeros((32, 32, 32), np.int32)
    for a in images:
        c = a[a[..., 3] >= OPAQUE][:, :3] >> 3
        np.add.at(table, (c[:, 0], c[:, 1], c[:, 2]), 1)
    return nd.binary_dilation(table >= least, np.ones((3, 3, 3), bool))


def in_book(rgb, book):
    c = rgb >> 3
    return book[c[..., 0], c[..., 1], c[..., 2]]


def split(a, rules, white_reach=6, keep_parts=0.03, book=None, protect=None, white_free=False, dark=95):
    """Return (body, effects), both RGBA, that add up to the sprite.

    The body is what a dark outline closes. Effects have no outline, so they are reached from the
    outside of the sprite by walking only over effect colours and the white next to them.
    """
    a = a.copy()
    solid = a[..., 3] >= OPAQUE
    a[~solid] = 0
    a[solid, 3] = 255
    rgb = a[..., :3]
    hue = effect_colour(rgb, rules) & solid
    if book is not None:
        hue &= ~in_book(rgb, book)
    white = near_white(rgb) & solid
    if not white_free:
        white &= nd.distance_transform_edt(~hue) <= white_reach if hue.any() else False
    fx = hue | white
    if protect is not None:
        fx &= ~protect
    outside = nd.binary_dilation(~solid, EIGHT)
    reached = flood(outside & fx, fx)
    if book is not None:
        reached = swallow(rgb, solid, reached, rules, protect, dark)
    body = solid & ~reached
    lab, size = components(body)
    if size.size:
        main = size.max()
        for i, s in enumerate(size, 1):
            if s < main * keep_parts:
                body[lab == i] = False
    return layer(a, body), layer(a, solid & ~body)


def swallow(rgb, solid, reached, rules, protect, dark):
    """Effect-like patches that share a colour with the body belong to whatever surrounds them."""
    bright = rgb.max(-1) > dark
    patch = solid & ~reached & bright & (effect_colour(rgb, rules) | near_white(rgb))
    if protect is not None:
        patch &= ~protect
    out = reached.copy()
    lab, size = components(patch)
    around = ~solid | reached
    for i, box in enumerate(nd.find_objects(lab), 1):
        y0, x0 = max(box[0].start - 1, 0), max(box[1].start - 1, 0)
        sl = (slice(y0, box[0].stop + 1), slice(x0, box[1].stop + 1))
        me = lab[sl] == i
        rim = nd.binary_dilation(me, EIGHT) & ~me
        if rim.any() and (rim & around[sl]).sum() / rim.sum() > .55:
            out[sl] |= me
    return out


def mend(body, original, reach=14, box=None, rules=None):
    """Repaint the body where an effect crossed in front of it, mirroring the nearest pixels above or below."""
    mask = body[..., 3] > 0
    pad = np.pad(mask, reach + 2)
    disc = nd.generate_binary_structure(2, 1)
    if rules:
        stain = effect_colour(original[..., :3], rules) & mask
        lost = (original[..., 3] >= OPAQUE) & ~mask
        mask = mask & ~(stain & nd.binary_dilation(lost, EIGHT, iterations=6))
        pad = np.pad(mask, reach + 2)
    gap = nd.binary_closing(pad, disc, iterations=reach)[reach + 2:-reach - 2, reach + 2:-reach - 2] & ~mask & (original[..., 3] >= OPAQUE)
    if box is not None:
        keep = np.zeros_like(gap)
        keep[box[1]:box[3], box[0]:box[2]] = True
        gap &= keep
    out = body.copy()
    for x in np.where(gap.any(0))[0]:
        rows = np.where(gap[:, x])[0]
        for run in np.split(rows, np.where(np.diff(rows) > 1)[0] + 1):
            top, end = run[0] - 1, run[-1] + 1
            up = top >= 0 and mask[top, x]
            down = end < mask.shape[0] and mask[end, x]
            if not (up and down):
                continue
            for y in run:
                near_up = y - top <= end - y
                src = top - (y - top - 1) if near_up else end + (end - y - 1)
                src = int(np.clip(src, 0, mask.shape[0] - 1))
                if not mask[src, x]:
                    src = top if near_up else end
                out[y, x] = body[src, x]
    return out


def layer(a, mask):
    out = a.copy()
    out[~mask] = 0
    return out


def fill_pinholes(body, original, largest=60):
    """Give back pixels that the split punched out of the inside of the body."""
    mask = body[..., 3] > 0
    holes = nd.binary_fill_holes(mask) & ~mask & (original[..., 3] >= OPAQUE)
    lab, size = components(holes)
    for i, s in enumerate(size, 1):
        if s <= largest:
            mask |= lab == i
    return layer(np.where(original[..., 3:] >= OPAQUE, original, 0), mask)


def ramp(a, stops):
    """Recolour a layer by brightness along a list of colours, dark to bright."""
    out = a.copy()
    m = a[..., 3] > 0
    lum = a[..., :3].astype(np.float32) @ np.array([.3, .59, .11], np.float32) / 255
    if not m.any():
        return out
    lo, hi = np.percentile(lum[m], [3, 97])
    t = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)
    k = np.minimum((t * len(stops)).astype(int), len(stops) - 1)
    out[m, :3] = np.array(stops, np.uint8)[k[m]]
    return out


def shed(body, rules):
    """Drop effect-coloured scraps that hang from the body by a thread."""
    m = body[..., 3] > 0
    solid = nd.binary_opening(m, EIGHT)
    lab, size = components(solid)
    if not size.size:
        return body
    core = lab == int(np.argmax(size)) + 1
    loose = m & ~nd.binary_dilation(core, EIGHT, iterations=2)
    like = effect_colour(body[..., :3], rules) | near_white(body[..., :3])
    lab, size = components(loose)
    out = m.copy()
    for i in range(1, len(size) + 1):
        me = lab == i
        if like[me].mean() > .6:
            out &= ~me
    return layer(body, out)


def without_lines(a, longest_gap=2, shortest=7):
    """Remove one or two pixel high horizontal speed lines."""
    m = a[..., 3] >= OPAQUE
    thick = nd.binary_opening(m, np.ones((longest_gap + 2, 1), bool)) & nd.binary_opening(m, np.ones((1, 3), bool))
    thin = m & ~nd.binary_dilation(thick, EIGHT)
    lab, _ = components(thin)
    out = m.copy()
    for i, box in enumerate(nd.find_objects(lab), 1):
        if box[0].stop - box[0].start <= longest_gap and box[1].stop - box[1].start >= shortest:
            out[box] &= lab[box] != i
    lab, size = components(out)
    main = size.max()
    for i, box in enumerate(nd.find_objects(lab), 1):
        if size[i - 1] < main * .02 and box[0].stop - box[0].start <= 3:
            out[box] &= lab[box] != i
    return layer(a, out)


def without_specks(a, share, least=0):
    """Make edges fully opaque or fully clear and drop loose dust. Returns the drawing and the pixels removed."""
    m = a[..., 3] >= 128
    lab, size = components(m)
    if not size.size:
        return a, 0
    gone = np.isin(lab, np.where(size < max(size.max() * share, least))[0] + 1)
    out = layer(a, m & ~gone)
    out[..., 3] = np.where(m & ~gone, 255, 0)
    return out, int(gone.sum())


def peel(a, rules, depth=6, floor=185, spread=70):
    """Eat the pale or glowing rim that an effect leaves on the outline of the body."""
    m = a[..., 3] > 0
    rim = (near_white(a[..., :3], floor, spread) | effect_colour(a[..., :3], rules)) & m
    full = m.copy()
    for _ in range(depth):
        edge = m & nd.binary_dilation(~m, nd.generate_binary_structure(2, 1)) & rim
        if not edge.any():
            break
        m &= ~edge
    lab, _ = components(full & ~m)
    for i, box in enumerate(nd.find_objects(lab), 1):
        me = lab[box] == i
        if me.sum() > 6 * max(me.shape):
            m[box] |= me
    return layer(a, m)


def dekey(a):
    """Chroma key left over from the background: magenta pixels take the colour of the nearest clean one."""
    m = a[..., 3] >= OPAQUE
    bad = m & effect_colour(a[..., :3], [(285, 325, .45, .35)])
    if not bad.any() or bad.sum() > m.sum() * .02:
        return a, 0
    edge = bad & nd.binary_dilation(~m, EIGHT)
    out = a.copy()
    idx = nd.distance_transform_edt(~(m & ~bad), return_distances=False, return_indices=True)
    out[bad] = a[idx[0][bad], idx[1][bad]]
    out[edge] = 0
    return out, int(bad.sum())


def rim(a, zone, depth=5, dark=120):
    """Take the bright fringe that a flame left around a fist, down to the dark outline."""
    a = a.copy()
    x0, y0, x1, y1 = zone
    here = np.zeros(a.shape[:2], bool)
    here[y0:y1, x0:x1] = True
    for _ in range(depth):
        solid = a[..., 3] > 0
        edge = solid & here & nd.binary_dilation(~solid, EIGHT) & (a[..., :3].max(-1) > dark)
        if not edge.any():
            break
        a[edge] = 0
    return a


def main_part(a, joined=1):
    """Only the figure itself, without anything that floats around it."""
    solid = a[..., 3] > 0
    lab, n = nd.label(nd.binary_opening(solid, iterations=joined), EIGHT)
    if not n:
        return a
    size = nd.sum(solid, lab, range(1, n + 1))
    body = nd.binary_dilation(lab == int(np.argmax(size)) + 1, EIGHT, iterations=joined + 1) & solid
    return layer(a, body)


def unthread(a, rules, width=5):
    """Drop the thin coloured threads that outline an effect after its bright part is gone."""
    solid = a[..., 3] > 0
    wide = nd.binary_dilation(nd.binary_opening(solid, np.ones((width, width), bool)), EIGHT)
    return layer(a, solid & (wide | ~effect_colour(a[..., :3], rules)))


def refill(body, art, zones, least=40):
    """A blade or a white strand that went with the effect leaves an empty outline: give back what was inside it."""
    now = np.pad(body[..., 3] > 128, 4)
    inside = nd.binary_fill_holes(nd.binary_closing(now, iterations=2)) & ~now & np.pad(art[..., 3] > 128, 4)
    label, n = nd.label(inside)
    if n:
        big = np.flatnonzero(np.bincount(label.ravel())[1:] > least) + 1
        inside = np.isin(label, big)[4:-4, 4:-4]
        here = np.zeros_like(inside)
        for x0, y0, x1, y1 in zones:
            here[y0:y1, x0:x1] = True
        inside &= here
        body = np.where(inside[..., None], art, body)
    return body
