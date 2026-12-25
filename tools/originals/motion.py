"""Make in-between frames out of a finished drawing: every pixel comes from that drawing, nothing is painted."""
import numpy as np
from scipy import ndimage as nd

EIGHT = np.ones((3, 3), bool)


def sample(a, ys, xs):
    h, w = a.shape[:2]
    yi, xi = np.rint(ys).astype(int), np.rint(xs).astype(int)
    ok = (yi >= 0) & (yi < h) & (xi >= 0) & (xi < w)
    out = np.zeros_like(a)
    out[ok] = a[yi[ok], xi[ok]]
    return out


def grid(a):
    return np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)


def bend(a, floor, lean=0.0, squash=1.0, breathe=0.0, unit=320.0):
    """Lean the body from the feet up, press it towards the floor or let the chest rise.

    lean: how far the head moves, as a share of the body height. breathe: chest rise in pixels.
    """
    ys, xs = grid(a)
    up = np.clip((floor - ys) / unit, 0, 1.3)
    src_y = floor - (floor - ys) / squash
    if breathe:
        chest = 1 / (1 + np.exp(-(up - .52) / .05))
        src_y = src_y + breathe * chest
    src_x = xs - lean * unit * up ** 1.4
    return sample(a, src_y, src_x)


def spans(mask):
    """Longest filled run of each row, which skips thin limbs in front of or behind the body."""
    left, right = np.full(mask.shape[0], -1), np.full(mask.shape[0], -1)
    for y in np.where(mask.any(1))[0]:
        row = np.concatenate([[0], mask[y].astype(int), [0]])
        d = np.diff(row)
        s, e = np.where(d == 1)[0], np.where(d == -1)[0]
        k = np.argmax(e - s)
        left[y], right[y] = s[k], e[k]
    return left, right


def limb(a, windup, reach=6):
    """The striking limb: what the impact drawing shows and the wind-up does not, grown to a whole part."""
    m = a[..., 3] > 0
    new = m & ~nd.binary_dilation(windup[..., 3] > 0, EIGHT, iterations=reach)
    lab, n = nd.label(new, EIGHT)
    if not n:
        return None
    size = nd.sum(new, lab, range(1, n + 1))
    front = [np.where(lab == i)[1].max() for i in range(1, n + 1)]
    score = np.asarray(size) * (1 + np.asarray(front) / m.shape[1])
    return lab == int(np.argmax(score)) + 1


def axis_of(part, anchor):
    ys, xs = np.where(part)
    d = np.stack([xs - anchor[0], ys - anchor[1]], 1).astype(np.float32)
    dist = np.hypot(d[:, 0], d[:, 1])
    far = d[dist >= np.percentile(dist, 92)].mean(0)
    length = float(np.percentile(dist, 99.5))
    return far / max(np.hypot(*far), 1e-3), length


def telescope(a, anchor, tip, keep=1.0, turn=0.0, hand=44, width=46):
    """Shorten the limb that goes from anchor to tip to `keep` of its length without squeezing the hand or foot."""
    anchor, tip = np.array(anchor, np.float32), np.array(tip, np.float32)
    u = tip - anchor
    length = float(np.hypot(*u))
    u /= length
    v = np.array([-u[1], u[0]], np.float32)
    ys, xs = grid(a)
    m = a[..., 3] > 0
    t = (xs - anchor[0]) * u[0] + (ys - anchor[1]) * u[1]
    s = (xs - anchor[0]) * v[0] + (ys - anchor[1]) * v[1]
    zone = m & (t > 0) & (np.abs(s) <= width)
    lab, n = nd.label(zone, EIGHT)
    if n:
        hit = lab[zone & (t > length * .6)]
        if hit.size:
            zone = lab == np.bincount(hit).argmax()
    rest = a.copy()
    rest[zone] = 0
    arm = a.copy()
    arm[~zone] = 0
    c, z = np.cos(turn), np.sin(turn)
    dx, dy = xs - anchor[0], ys - anchor[1]
    rx, ry = dx * c + dy * z, -dx * z + dy * c
    tt, ss = rx * u[0] + ry * u[1], rx * v[0] + ry * v[1]
    new = length * keep
    hand = min(hand, new * .6)
    src = np.where(tt <= new - hand, tt * (length - hand) / max(new - hand, 1), tt + length - new)
    src = np.where(tt <= 0, -1e6, src)
    moved = sample(arm, anchor[1] + src * u[1] + ss * v[1], anchor[0] + src * u[0] + ss * v[0])
    out = rest
    on = moved[..., 3] > 0
    out[on] = moved[on]
    return out


def over(base, top):
    out = base.copy()
    on = top[..., 3] > 0
    out[on] = top[on]
    return out


def rotate(a, centre, degrees):
    t = np.deg2rad(degrees)
    ys, xs = grid(a)
    dx, dy = xs - centre[0], ys - centre[1]
    return sample(a, centre[1] - dx * np.sin(t) + dy * np.cos(t), centre[0] + dx * np.cos(t) + dy * np.sin(t))
