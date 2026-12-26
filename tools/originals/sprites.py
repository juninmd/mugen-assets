"""Clean, resize and multiply the drawings of one original fighter, following its recipe."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

import boxes
import colour
import derive
import layers
import motion

RULES = {
    "cyan": (165, 215, .18, .45), "blue": (195, 250, .25, .45), "purple": (250, 310, .22, .40), "pink": (300, 350, .18, .60),
    "red": (345, 12, .45, .45), "fire": (8, 62, .30, .78), "gold": (38, 65, .25, .70), "green": (75, 165, .22, .45), "none": (0, 0, 2, 2),
}
AIR = ("air", "ajab", "akick", "flip", "fly", "jump", "hop", "hitAir", "12_", "13_", "dive", "fall", "overhead", "trip", "recover")
SUBTLE = .025
TRUST = 3.0
LEAST = 60


def read(path):
    return np.asarray(Image.open(path).convert("RGBA")).copy()


class Sheet:
    def __init__(self, folder, recipe, scales):
        self.folder, self.r = Path(folder), recipe
        self.meta = json.loads((self.folder / "meta.json").read_text())
        self.art, self.at, self.limbs, self.fx, self.worn, self.solid, self.log = {}, {}, {}, {}, {}, {}, []
        self.props = {}
        for p in sorted(self.folder.glob("*.png")):
            if not p.stem.startswith("portrait"):
                self.art[p.stem] = read(p)
                self.at[p.stem] = self.place(p.stem)
        self.resize(scales)

    def place(self, name):
        a, f = self.art[name], self.meta["frames"].get(name, {})
        return {**f, "axisX": f.get("axisX", a.shape[1] / 2), "axisY": f.get("axisY", float(a.shape[0])), "refHeight": f.get("refHeight", self.meta.get("refHeight", a.shape[0]))}

    def resize(self, scales):
        fixed = self.r.get("scale", {})
        for n in self.art:
            s, trust = scales.get(n, (1.0, 0))
            if n in fixed:
                s, trust = fixed[n], 99
            if n not in fixed:
                s, trust = (s * self.r["trim"][n], 99) if n in self.r.get("trim", {}) else (s, trust)
            if trust >= TRUST and abs(s - 1) > SUBTLE:
                self.at[n]["refHeight"] = round(self.at[n]["refHeight"] * s, 1)
                self.log.append((n, round(s, 2)))

    def clone(self):
        """Repeat a clean strip of the drawing over a place that an effect crosses: x0, y0, x1, y1 and how far to move it."""
        for n, strips in self.r.get("clone", {}).items():
            a = self.art[n]
            for x0, y0, x1, y1, dx in strips:
                a[y0:y1, x0 + dx:x1 + dx] = a[y0:y1, x0:x1].copy()

    def split(self):
        for g in self.r.get("split", []):
            book = layers.colour_book([self.art[n] for n in g["book"]]) if g.get("book") else None
            rules = [RULES[r] if isinstance(r, str) else tuple(r) for r in g["rules"]]
            for n in g["sprites"]:
                a = self.art[n]
                keep = np.zeros(a.shape[:2], bool)
                for x0, y0, x1, y1 in g.get("protect", {}).get(n, []) + g.get("protect", {}).get("*", []):
                    keep[y0:y1, x0:x1] = True
                body, fx = layers.split(a, rules, g.get("reach", 6), book=book, protect=keep, white_free=g.get("white", False))
                if g.get("threads"):
                    body = layers.unthread(body, [tuple(g["threads"])], g.get("threadWidth", 5))
                if g.get("boxesOnly"):
                    self.solid[n] = body
                    continue
                body = layers.fill_pinholes(body, a)
                if n in g.get("mend", []):
                    body = layers.mend(body, a, g.get("mendReach", 14), rules=rules)
                if g.get("peel", True):
                    body = layers.peel(body, [] if book is not None else rules, spread=g.get("pale", 70))
                if n in self.r.get("full", []) and n + "_full" not in self.art:
                    self.add(n + "_full", layers.without_specks(a, .002)[0], n)
                body = layers.shed(body, rules)
                if n in self.r.get("refill", {}):
                    body = layers.refill(body, a, self.r["refill"][n])
                    fx = layers.layer(fx, body[..., 3] == 0)
                self.art[n] = body
                if not g.get("drop", False):
                    if g.get("ramp"):
                        fx = layers.ramp(fx, g["ramp"])
                    self.fx[n] = layers.without_specks(fx, 0, g.get("dust", 10))[0]

        for n in self.r.get("full", []):
            if n + "_full" not in self.art:
                self.add(n + "_full", self.art[n].copy(), n)

    def cut(self):
        """Move whatever is inside these boxes from the body to its effect layer."""
        for n, zones in self.r.get("cut", {}).items():
            fx = self.fx.setdefault(n, np.zeros_like(self.art[n]))
            for x0, y0, x1, y1 in zones:
                part = self.art[n][y0:y1, x0:x1]
                fx[y0:y1, x0:x1] = np.where(part[..., 3:] > 0, part, fx[y0:y1, x0:x1])
                self.art[n][y0:y1, x0:x1] = 0

    def drift(self):
        """Sparks, petals and shards that float around the figure become its effect layer."""
        for n in self.r.get("float", []):
            body = layers.main_part(self.art[n])
            loose = layers.layer(self.art[n], (self.art[n][..., 3] > 0) & (body[..., 3] == 0))
            old = self.fx.get(n, np.zeros_like(loose))
            self.fx[n] = np.where(loose[..., 3:] > 0, loose, old)
            self.art[n] = body

    def graft(self):
        """Where an effect covers too much of the body, keep the effect and put a clean drawing of the same blow under it."""
        for n, source in self.r.get("graft", {}).items():
            self.worn[n] = dict(self.at[n])
            self.add(n, self.art[source].copy(), source)

    def tidy(self):
        for n, boxlist in self.r.get("erase", {}).items():
            for x0, y0, x1, y1 in boxlist:
                self.art[n][y0:y1, x0:x1] = 0
        for n, zones in self.r.get("star", {}).items():
            for x0, y0, x1, y1 in zones:
                part = self.art[n][y0:y1, x0:x1]
                part[layers.near_white(part[..., :3], 200, 45)] = 0
        for n in self.r.get("alone", []):
            self.art[n] = layers.main_part(self.art[n])
        for n, zones in self.r.get("rim", {}).items():
            for zone in zones:
                self.art[n] = layers.rim(self.art[n], zone)
        for n in self.r.get("speedLines", []):
            self.art[n] = layers.without_lines(self.art[n])
        specks = stains = 0
        for n, a in self.art.items():
            self.art[n], k = layers.without_specks(a, self.r.get("specks", .004))
            specks += k
            if self.r.get("dekey", True):
                self.art[n], k = layers.dekey(self.art[n])
                stains += k
        self.log += [("specks", specks), ("stains", stains)]

    def tint(self):
        for g in self.r.get("tint", []):
            for n in g["sprites"]:
                a = self.art[n]
                m = colour.material(a, g["material"])
                for x0, y0, x1, y1 in g.get("spare", {}).get(n, []):
                    m[y0:y1, x0:x1] = False
                if n in g.get("zones", {}):
                    here = np.zeros_like(m)
                    for x0, y0, x1, y1 in g["zones"][n]:
                        here[y0:y1, x0:x1] = True
                    m &= here
                if g.get("below"):
                    ys = np.where((a[..., 3] > 0).any(1))[0]
                    m[:int(ys.min() + (ys.max() - ys.min()) * g["below"])] = False
                self.art[n] = colour.tint(a, m, g.get("gain", [1, 1, 1]), g.get("grey", 0.0))

    def ground(self):
        """Feet on the floor line: grounded drawings end exactly at their axis."""
        for n, a in self.art.items():
            if n.startswith(AIR) or n in self.r.get("airborne", []) or n.endswith("_full"):
                continue
            ys = np.where((a[..., 3] > 0).sum(1) >= 3)[0]
            self.at[n]["axisY"] = float(ys.max() + 1)
            if n + "_full" in self.art:
                self.at[n + "_full"]["axisY"] = self.at[n]["axisY"]
        for n, dx in self.r.get("shift", {}).items():
            self.at[n]["axisX"] -= dx

    def add(self, name, a, like):
        self.art[name] = a
        self.at[name] = dict(self.at[like])

    def prune(self):
        self.fx = {n: a for n, a in self.fx.items() if (a[..., 3] > 0).sum() > LEAST}

    def floor(self, n):
        return self.at[n]["axisY"]

    def unit(self, n):
        return self.at[n]["refHeight"]

    def limb_of(self, n, spec):
        a = self.art[n]
        (ax, ay), (tx, ty) = spec["from"], spec["to"]
        u = np.array([tx - ax, ty - ay], np.float32)
        length = np.hypot(*u)
        u /= length
        ys, xs = motion.grid(a)
        t = (xs - ax) * u[0] + (ys - ay) * u[1]
        s = -(xs - ax) * u[1] + (ys - ay) * u[0]
        zone = (a[..., 3] > 0) & (t > 0) & (np.abs(s) <= spec.get("wide", 40))
        lab, k = nd.label(zone, motion.EIGHT)
        near = lab[zone & (t > length * .7)]
        return lab == np.bincount(near).argmax() if near.size else zone

    def breed(self):
        """Wind-up, reach, follow-through and recoil frames for every strike; breathing for the stances."""
        for n, spec in self.r.get("limb", {}).items():
            a, floor, unit = self.art[n], self.floor(n), self.unit(n)
            self.limbs[n] = self.limb_of(n, spec)
            pull = dict(hand=spec.get("hand", 46), width=spec.get("wide", 40))
            turn = np.deg2rad(spec.get("turn", 0))
            low = spec.get("lean", .025)
            if spec.get("stretch", True):
                reach = motion.telescope(a, spec["from"], spec["to"], spec.get("in", .55), turn, **pull)
                back = motion.telescope(a, spec["from"], spec["to"], spec.get("out", .72), turn * .5, **pull)
            else:
                reach, back = motion.rotate(a, spec["from"], spec.get("turn", 0) * .5), a
            self.add(n + "_in", motion.bend(reach, floor, lean=-low, unit=unit), n)
            self.add(n + "_out", motion.bend(back, floor, lean=-low * .4, unit=unit), n)
            self.add(n + "_hold", motion.bend(a, floor, lean=low, squash=.985, unit=unit), n)
        for n in self.r.get("windup", []):
            self.add(n + "_pre", motion.bend(self.art[n], self.floor(n), lean=-.03, squash=.965, unit=self.unit(n)), n)
        for new, (src, how) in self.r.get("breathe", {}).items():
            self.add(new, motion.bend(self.art[src], self.floor(src), unit=self.unit(src), **how), src)

    def frame(self, n, height):
        at = self.at[n]
        return boxes.Frame(self.solid.get(n, self.art[n]), (at["axisX"], at["axisY"]), at["refHeight"], height)

    def save(self, out, used):
        out = Path(out)
        frames = {}
        for n in sorted(used):
            a, at = (self.art[n], self.at[n]) if n in self.art else (self.fx[n[3:]], self.worn.get(n[3:], self.at[n[3:]]))
            if self.r.get("unify") and n not in self.props and n in self.art:
                at = {**at, "awakeningHair": derive.hair_box(a)}
            Image.fromarray(a).save(out / f"{n}.png", optimize=True)
            frames[n] = {k: v if isinstance(v, list) else round(float(v), 2) for k, v in at.items() if v is not None}
        return frames
