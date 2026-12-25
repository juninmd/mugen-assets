"""Measure hurt and strike boxes on the drawing itself, in fighter units (100 = standing height)."""
import cv2
import numpy as np
from scipy import ndimage as nd

from motion import EIGHT, spans

CHEST = -26.0
BANDS = (0.0, .24, .46, .72, 1.0)


class Frame:
    """A drawing with its axis: converts pixels to fighter units, y up is negative."""

    def __init__(self, a, axis, ref, height=100.0):
        self.m, self.axis, self.k = a[..., 3] > 0, axis, height / ref

    def units(self, x0, y0, x1, y1):
        ax, ay = self.axis
        return [round(float(v), 1) for v in ((x0 - ax) * self.k, (y0 - ay) * self.k, (x1 - ax) * self.k, min((y1 - ay) * self.k, 0.0))]

    def rows(self, y_units):
        return int(np.clip(y_units / self.k + self.axis[1], 0, self.m.shape[0]))

    def cols(self, x_units):
        return int(np.clip(x_units / self.k + self.axis[0], 0, self.m.shape[1]))


def core(m):
    """The body without thin limbs, hair tips and blades."""
    r = max(int(m.any(1).sum() * .035), 3)
    disc = (np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r).astype(np.uint8)
    c = cv2.morphologyEx(np.pad(m, r).astype(np.uint8), cv2.MORPH_OPEN, disc)[r:-r, r:-r] > 0
    return c if c.any() else m


def tight(m, x0, y0, x1, y1):
    s = m[y0:y1, x0:x1]
    if not s.any():
        return None
    ys, xs = np.where(s)
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1


def hurt(f, limb=None):
    """Head, chest, hips and legs, each as wide as the body is there, plus most of a limb that is out."""
    c = core(f.m)
    ys = np.where(c.any(1))[0]
    top, bottom = ys.min(), ys.max() + 1
    out = []
    for a, b in zip(BANDS, BANDS[1:]):
        y0, y1 = int(top + (bottom - top) * a), int(top + (bottom - top) * b)
        band = c[y0:y1]
        if not band.any():
            continue
        cols = np.where(band.sum(0) >= max((y1 - y0) * .3, 1))[0]
        if not cols.size:
            cols = np.where(band.any(0))[0]
        box = tight(f.m, cols.min(), y0, cols.max() + 1, y1)
        if box:
            out.append(f.units(*box))
    if limb is not None and limb.any():
        yy, xx = np.where(limb)
        x0, x1 = xx.min(), xx.max() + 1
        x1 = x0 + int((x1 - x0) * .7)
        box = tight(limb, x0, yy.min(), max(x1, x0 + 2), yy.max() + 1)
        if box:
            out.append(f.units(*box))
    return out


def strike(f, limb, tall=34.0, start=10.0):
    """From the front of the body to the tip of the limb, tall enough to be playable."""
    ys, xs = np.where(limb)
    x0, y0, x1, y1 = f.units(xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    if y1 - y0 < tall:
        y1 = min(y0 + tall, 0.0)
        y0 = y1 - tall
    if y1 < CHEST:
        y1 = CHEST
    if (x0 + x1) / 2 > 0:
        x0 = min(x0, start)
    return [round(v, 1) for v in (x0, max(y0, -130.0), x1, y1)]


def front_limb(m, share=.0):
    """The part that sticks out of the body the furthest, for drawings with no wind-up to compare with."""
    out = m & ~nd.binary_dilation(core(m), EIGHT, iterations=2)
    lab, n = nd.label(out, EIGHT)
    if not n:
        return out
    front = [np.where(lab == i)[1].max() + .02 * (lab == i).sum() for i in range(1, n + 1)]
    return lab == int(np.argmax(front)) + 1


def widen(box, painted, most=16.0):
    """An effect that is part of the blow may reach a little further than the fist."""
    xs = np.where(painted.m.any(0))[0]
    right = painted.units(0, 0, xs.max() + 1, 1)[2]
    return [box[0], box[1], round(min(max(right, box[2]), box[2] + most), 1), box[3]]
