"""Bring drawings of an odd batch closer to the colours of the good batch of the same fighter."""
import numpy as np

from layers import OPAQUE, hsv, in_hue


def material(a, rule):
    h, s, v = hsv(a[..., :3])
    lo, hi, smin, smax, vmin = (*rule, 0.0)[:5]
    return (a[..., 3] >= OPAQUE) & in_hue(h, lo, hi) & (s >= smin) & (s <= smax) & (v >= vmin)


def tint(a, mask, gain, grey=0.0):
    """Multiply the colour of one material and, for cloth that should be white, take its hue away."""
    out = a.copy()
    c = a[mask][:, :3].astype(np.float32)
    c += (c.max(1, keepdims=True) - c) * grey
    out[mask, :3] = np.clip(c * np.array(gain, np.float32), 0, 255).astype(np.uint8)
    return out
