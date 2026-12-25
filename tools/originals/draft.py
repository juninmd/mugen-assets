"""First version of a recipe: finds the limb of every strike and the drawings that are missing. Review it by eye.

python tools/originals/draft.py Kaito --from <untouched zips>
"""
import argparse
import json
import tempfile
import zipfile
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as nd
from skimage.graph import route_through_array

from kit import loose, sprite
from motion import EIGHT
from sprites import read

HERE = Path(__file__).resolve().parent


def limb(a):
    """Shoulder or hip, tip and half width of the limb that is out, or None."""
    m = nd.binary_opening(a[..., 3] > 0, EIGHT, iterations=2)
    lab, n = nd.label(m, EIGHT)
    if not n:
        return None
    m = lab == int(np.argmax(nd.sum(m, lab, range(1, n + 1)))) + 1
    thick = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    ys, xs = np.where(m)
    height = ys.max() - ys.min()
    trunk = thick >= thick.max() * .8
    ty, tx = (int(v.mean()) for v in np.where(trunk))
    front = xs >= xs.max() - 26
    tip = np.array([xs[front].mean() + 6, ys[front].mean()])
    start = np.argmin(np.hypot(xs - tip[0], ys - tip[1]))
    mid = np.argmin(np.hypot(xs - tx, ys - ty))
    cost = np.where(m, 1 / (thick + .5) ** 1.5 + .002, 1e4)
    path = np.array(route_through_array(cost, (ys[start], xs[start]), (ys[mid], xs[mid]))[0])
    along = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
    widths = thick[path[:, 0], path[:, 1]]
    usual = np.median(widths[(along > 12) & (along < max(along[-1] * .5, 30))]) if len(path) > 20 else 0
    fat = np.where((widths > max(usual * 1.55, height * .055)) & (along > 45))[0]
    stop = fat[0] if fat.size else len(path) - 1
    root = np.array([path[stop][1], path[stop][0]], float)
    if np.hypot(*(tip - root)) < 40:
        return None
    return [int(v) for v in root], [int(v) for v in tip], int(min(usual * 1.6 + 14, 64))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--from", dest="source", type=Path, required=True)
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(a.source / f"{a.name}_UMF.zip") as z:
            z.extractall(tmp)
        root = Path(tmp) / f"{a.name}_UMF"
        d = json.loads(next(root.glob("*.json")).read_text(encoding="utf-8"))
        have = {p.stem for p in (root / "sprites").glob("*.png")}
        strikes = [sprite(f) for v in d["anims"].values() for f in map(loose, v["frames"]) if f.get("hit") and sprite(f)]
        out = [f"# {d['name']}: recipe read by rework.py. Coordinates are pixels of the 400x400 drawing.", "", "[limb]"]
        for p in dict.fromkeys(strikes):
            if p in have:
                found = limb(read(root / "sprites" / f"{p}.png"))
                out.append(f"{p} = {[*found[0], *found[1]]}" if found else f"# {p}")
        print("\n".join(out))


if __name__ == "__main__":
    main()
