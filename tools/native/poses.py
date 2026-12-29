"""Builds the animation of a new move out of the fighter's own original frames."""
import os

from PIL import Image

ENDLESS = 6
NOBODY = {"g": -1, "i": -1, "t": ENDLESS}
AIR_FALL = ("44", "43", "42", "41")


class Poses:
    zoom = 1

    def __init__(self, folder, anims, sprites, height, zoom=1):
        """`height` is in the units of the moves; `zoom` is how many of them one pixel of the drawings takes."""
        self.folder, self.height, self.zoom = folder, height, zoom
        self.anims = anims
        self.sprites = {(s["g"], s["i"]): s for s in sprites}
        self.made, self.extents = {}, {}
        taken = {int(k) for k in anims}
        self.next = next(b for b in range(60000, 900000, 1000) if not any(b <= t < b + 1000 for t in taken))

    def frames(self, pose):
        """Frames of an original action; "200:2-5" keeps a slice (1 is the first)."""
        if pose == "none":
            return [dict(NOBODY)]
        name, _, cut = str(pose).partition(":")
        anim = self.anims.get(name)
        if not anim:
            raise ValueError(f"no action {name}")
        real = [f for f in anim["frames"] if self.sprites.get((f["g"], f["i"]), {}).get("file")]
        if cut:
            first, _, last = cut.partition("-")
            real = real[int(first) - 1:int(last or first)]
        if not real:
            raise ValueError(f"action {pose} has no picture")
        return [dict(f, t=f["t"] if f["t"] > 0 else ENDLESS) for f in real]

    def pictured(self, name):
        """Frames of an action that have a picture, or none."""
        return [f for f in self.anims[name]["frames"] if self.sprites.get((f["g"], f["i"]), {}).get("file")]

    def measure(self, frame):
        """(outline, foremost point) of a picture, measured from its axis."""
        key = (frame["g"], frame["i"], frame.get("flip", ""))
        if frame["g"] < 0:
            return (0, 0, 0, 0), (0, -0.5 * self.height / self.zoom)
        if key not in self.extents:
            s = self.sprites[key[:2]]
            img = Image.open(os.path.join(self.folder, s["file"]))
            mask = img.point([0] + [255] * 255, "L") if img.mode == "P" else img.convert("RGBA").getchannel("A")
            if "H" in key[2].upper():
                mask = mask.transpose(Image.FLIP_LEFT_RIGHT)
            box = mask.getbbox() or (0, 0, 1, 1)
            edge = mask.crop((max(box[0], box[2] - 4), box[1], box[2], box[3])).getbbox() or (0, 0, 1, 1)
            axis = s["axis"][0] if "H" not in key[2].upper() else mask.width - s["axis"][0]
            down = s["axis"][1]
            self.extents[key] = ((box[0] - axis, box[1] - down, box[2] - axis, box[3] - down), (box[2] - axis, box[1] + (edge[1] + edge[3]) / 2 - down))
        return self.extents[key]

    def outline(self, frame):
        return self.measure(frame)[0]

    def tip(self, frame):
        """Where a hand, foot or weapon points, kept within reach of the body."""
        x, y = self.measure(frame)[1]
        x, y = (x + frame.get("x", 0)) * self.zoom, (y + frame.get("y", 0)) * self.zoom
        return [round(min(max(x, 0.2 * self.height), 0.7 * self.height)), round(min(max(y, -0.85 * self.height), -0.3 * self.height))]

    def active(self, frames):
        """First run of frames with an attack box."""
        hits = [i for i, f in enumerate(frames) if f.get("clsn1")]
        if not hits:
            reach = [self.tip(f)[0] for f in frames]
            hits = [reach.index(max(reach))]
        end = hits[0]
        while end + 1 in hits:
            end += 1
        return hits[0], end

    def strike_box(self, frame):
        """Attack boxes of the author (or one at the tip), plus one at chest height so that a raised fist still connects up close."""
        tall = self.height / self.zoom
        x, y = (v / self.zoom for v in self.tip(frame))
        reach = max(x, 0.45 * tall)
        author = frame.get("clsn1") or [[0.0, float(y - 0.16 * tall), float(round(reach)), float(y + 0.16 * tall)]]
        chest = [0.0, float(round(-0.75 * tall)), float(round(0.42 * tall)), float(round(-0.3 * tall))]
        return dict(frame, clsn1=[*author, chest])

    def thing(self, pose):
        """A looping original picture that flies on its own: an arrow, a clay bird, a hammer."""
        frames = []
        for f in self.frames(pose):
            left, top, right, bottom = self.outline(f)
            frames.append(dict(f, t=min(4, f["t"]), clsn1=[*f.get("clsn1", []), [float(left), float(top), float(right), float(bottom)]]))
        return self.keep(frames, loop=0)

    def strike(self, pose, wind=9, hold=4, recover=12):
        """(wind-up, active, recovery) frames of an original attack."""
        frames = self.frames(pose)
        first, last = self.active(frames)
        before = self.paced(frames[max(0, first - 3):first], wind)
        hit = [dict(self.strike_box(f), t=min(hold, max(2, f["t"]))) for f in frames[first:last + 1]][:3]
        after = self.paced([self.bare(f) for f in frames[last + 1:last + 5]] or [self.bare(hit[-1])], recover)
        return [self.bare(f) for f in before], hit, after

    def cast(self, pose, wind=12, hold=10, recover=12):
        """(wind-up, release, recovery) frames of a throwing or casting pose."""
        frames = [self.bare(f) for f in self.frames(pose)]
        first, _ = self.active(self.frames(pose))
        before = self.paced(frames[max(0, first - 4):first] or frames[first:first + 1], wind)
        after = self.paced(frames[first + 1:first + 5] or before[:1], recover)
        return before, [dict(frames[first], t=hold)], after

    @staticmethod
    def bare(frame):
        return {k: v for k, v in frame.items() if k != "clsn1"}

    @staticmethod
    def paced(frames, total):
        """Same pictures squeezed into `total` ticks."""
        if not frames:
            return []
        spent = sum(f["t"] for f in frames)
        if spent <= total:
            return frames
        return [dict(f, t=max(2, round(f["t"] * total / spent))) for f in frames]

    def falling(self):
        for name in AIR_FALL:
            if name in self.anims:
                return dict(self.bare(self.frames(name)[-1]), t=ENDLESS)
        return None

    def keep(self, frames, loop=None):
        """Registers a new animation and returns its number."""
        number = str(self.next)
        self.next += 1
        self.made[number] = {"frames": frames, **({"loop": loop} if loop is not None else {})}
        return number


def ticks(frames):
    return sum(f["t"] for f in frames)
