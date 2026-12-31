"""Find poses of a native fighter that jump off the axis or never move, and draw them side by side at fight size.

python tools/pose_audit.py Shion [Jin ...]        report, exit 1 when something is flagged
python tools/pose_audit.py Shion --sheet out.png  also draw the poses over the stance, on the same floor line
"""
import argparse
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
STILL = ("dizzy", "taunt", "win", "lose")
GROUNDED = ("walk", "guard", "crouchGuard", "dizzy", "taunt", "win")
DRIFT = 8.0
COARSE = 4
BLADE = 5
FLOOR_GAP = 14


def poses(anim):
    """Names of the drawings of an animation, in order and without repeats."""
    names = [f.rsplit("*", 1)[0].lstrip("!") if isinstance(f, str) else f.get("sprite") or f.get("pose") for f in anim.get("frames", [])]
    return list(dict.fromkeys(n for n in names if n))


class Pack:
    def __init__(self, source):
        self.zip = zipfile.ZipFile(source)
        names = self.zip.namelist()
        self.root = names[0].split("/")[0]
        self.doc = json.loads(self.zip.read(next(n for n in names if n.count("/") == 1 and n.endswith(".json"))))
        meta = json.loads(self.zip.read(f"{self.root}/sprites/meta.json"))
        self.frames, self.usual = meta["frames"], meta.get("refHeight")

    def picture(self, name):
        return Image.open(io.BytesIO(self.zip.read(f"{self.root}/sprites/{name}.png"))).convert("RGBA")

    def place(self, name, picture):
        f = self.frames.get(name, {})
        return f.get("axisX", picture.width / 2), f.get("axisY", picture.height), f.get("refHeight", self.usual or picture.height)


def torso(pack, name):
    """Distance from the axis to the middle of the trunk, in units (100 = refHeight). Thin parts such as blades do not count."""
    picture = pack.picture(name)
    axis, _, height = pack.place(name, picture)
    solid = picture.getchannel("A").point(lambda a: 255 if a else 0)
    rows = np.where((np.asarray(solid) > 0).sum(1) >= 3)[0]
    if not rows.size:
        return None
    top, tall = rows.min(), rows.max() + 1 - rows.min()
    part = solid.crop((0, top + int(tall * .2), picture.width, top + int(tall * .65))).reduce(COARSE).point(lambda a: 255 if a > 127 else 0)
    xs = np.nonzero(np.asarray(part.filter(ImageFilter.MinFilter(BLADE)).filter(ImageFilter.MaxFilter(BLADE))))[1]
    return ((xs.mean() + .5) * COARSE - axis) * 100 / height if xs.size else None


def audit(pack):
    """List of (animation, problem) for one fighter."""
    anims, found = pack.doc["anims"], []
    for name in STILL:
        if name in anims and len(poses(anims[name])) < 2:
            found.append((name, "is a single still drawing"))
        elif name in anims and name != "lose" and len(anims[name]["frames"]) == 2 and "loop" not in anims[name]:
            found.append((name, "blinks between two drawings"))
    stance = [t for t in (torso(pack, n) for n in poses(anims["idle"])) if t is not None]
    if not stance:
        return found
    home = float(np.mean(stance))
    for name in GROUNDED:
        spots = [t for t in (torso(pack, n) for n in poses(anims.get(name, {}))) if t is not None]
        if spots and abs(np.mean(spots) - home) > DRIFT:
            found.append((name, f"stands {np.mean(spots) - home:+.0f} units off the stance"))
    return found


def sheet(pack, zoom=1.6, width=120, height=140):
    """Every audited pose at the size it has in the fight; the pink line is the height of 100 units."""
    names = list(dict.fromkeys(n for a in ("idle", *GROUNDED, "lose") for n in poses(pack.doc["anims"].get(a, {}))))
    w, h, floor = int(width * zoom), int(height * zoom), int((height - FLOOR_GAP) * zoom)
    out = Image.new("RGB", (w * min(8, len(names)), h * -(-len(names) // 8)), (70, 78, 96))
    draw = ImageDraw.Draw(out)
    for i, name in enumerate(names):
        picture = pack.picture(name)
        ax, ay, tall = pack.place(name, picture)
        k = zoom * 100 / tall
        cell = Image.new("RGB", (w, h), (70, 78, 96))
        lines = ImageDraw.Draw(cell)
        lines.line((0, floor, w, floor), fill=(150, 160, 180))
        lines.line((0, floor - 100 * zoom, w, floor - 100 * zoom), fill=(150, 100, 110))
        small = picture.resize((max(1, round(picture.width * k)), max(1, round(picture.height * k))), Image.LANCZOS)
        cell.paste(small, (round(w / 2 - ax * k), round(floor - ay * k)), small)
        x, y = i % 8 * w, i // 8 * h
        out.paste(cell, (x, y))
        draw.text((x + 4, y + h - 12), name, fill=(235, 238, 245))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("names", nargs="+", help="fighter name, or a path to a .zip pack")
    ap.add_argument("--sheet", type=Path, help="write the poses side by side (one fighter only)")
    a = ap.parse_args(argv)
    if a.sheet and len(a.names) > 1:
        ap.error("--sheet draws one fighter at a time")
    flagged = 0
    for name in a.names:
        source = Path(name) if name.endswith(".zip") else ROOT / "umf" / f"{name}_UMF.zip"
        if not source.exists():
            ap.error(f"no pack at {source}")
        pack = Pack(source)
        found = audit(pack)
        flagged += len(found)
        print(f"{name}: " + ("ok" if not found else "; ".join(f"{anim} {problem}" for anim, problem in found)))
        if a.sheet:
            sheet(pack).save(a.sheet)
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
