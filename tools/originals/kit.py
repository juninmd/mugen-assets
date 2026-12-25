"""Rewrite the animations and moves of an original fighter for its cleaned and extended drawings."""
import copy

import boxes

SKILLS = 210
SPEECH = 1000
BLAST = (-60, -112, 60, -4)
ENGINE = ("taunt", "df", "powerup")
SWING, BURST = (0, 2), (5, 4)


def sprite(f):
    return None if "effect" in f else f.get("sprite") or f.get("pose")


def loose(f):
    """A frame as a plain dict, without the joint angles left over from the old vector rig."""
    if isinstance(f, str):
        pose, ticks = f.rsplit("*", 1)
        return {"pose": pose, "ticks": int(ticks)}
    f = copy.deepcopy(f)
    if "effect" in f:
        return f
    f["pose"] = f.pop("sprite", None) or f["pose"]
    return f


class Kit:
    def __init__(self, doc, sheet, recipe):
        self.d, self.s, self.r = doc, sheet, recipe
        self.height = float(doc["stats"].get("height", 100))
        for v in doc["anims"].values():
            v["frames"] = [loose(f) for f in v["frames"]]
        for name, poses in recipe.get("inline", {}).items():
            named = iter(poses)
            for f in doc["anims"][name]["frames"]:
                if isinstance(f.get("pose"), dict):
                    f["pose"] = next(named)
        self.maps, self.bodies = {}, {}

    def moves(self):
        yield from self.d["moves"]
        for form in self.d.get("abilities", {}).get("forms", []):
            yield from form.get("moves", [])
        yield from self.d.get("helpers", {}).get("clones", {}).get("attacks", [])

    def rename(self):
        swap = self.r.get("swap", {})
        for name, v in self.d["anims"].items():
            for f in v["frames"]:
                p = sprite(f)
                if p in swap:
                    f["pose"] = swap[p]
        for name, frames in self.r.get("anims", {}).items():
            loop = self.d["anims"].get(name, {}).get("loop")
            self.d["anims"][name] = {"frames": [loose(f) for f in frames]}
            if loop is not None:
                self.d["anims"][name]["loop"] = loop

    def attacks(self):
        used = {m["anim"]: m for m in self.moves()}
        return {a: m for a, m in used.items() if a in self.d["anims"]}

    def grow(self):
        """Split the ticks of each strike into wind-up, reach, impact, follow-through and recoil. Totals stay the same."""
        limbs, windup = self.r.get("limb", {}), set(self.r.get("windup", []))
        for name, move in self.attacks().items():
            if name in self.r.get("frozen", []):
                continue
            frames = self.d["anims"][name]["frames"]
            fixed = set()
            if "throw" in move:
                at = move["throw"].get("at", 1)
                fixed = set(range(at - 1, at + 2))
            out, index = [], {}
            left = [f["ticks"] for f in frames]
            for i, f in enumerate(frames):
                p, before = sprite(f), []
                if p in limbs and f.get("hit") and i not in fixed and i and (i - 1) not in fixed and left[i - 1] > 1 and sprite(frames[i - 1]) != p and not frames[i - 1].get("hit"):
                    take = 2 if left[i - 1] >= 5 else 1
                    out[-1]["ticks"] -= take
                    before = [{"pose": p + "_in", "ticks": take}]
                out += before
                index[i + 1] = len(out) + 1
                same_next = i + 1 < len(frames) and sprite(frames[i + 1]) == p and not frames[i + 1].get("hit")
                if i in fixed or f["ticks"] < 0:
                    again = p in limbs and i and sprite(frames[i - 1]) == p and not f.get("hit")
                    out.append(dict(f, pose=p + "_out") if again else dict(f))
                    continue
                if i == 0 and p in windup and f["ticks"] >= 3 and not f.get("hit"):
                    first = min(2, f["ticks"] - 2)
                    out += [{"pose": p + "_pre", "ticks": first}, {"pose": p, "ticks": f["ticks"] - first}]
                    continue
                was_hit = i and frames[i - 1].get("hit") and sprite(frames[i - 1]) == p
                if p in limbs and not f.get("hit") and was_hit:
                    t = f["ticks"]
                    tail = max(t // 2, 1) if t > 1 else 0
                    out.append({"pose": p + "_hold", "ticks": t - tail})
                    if tail:
                        out.append({"pose": p + "_out", "ticks": tail})
                    continue
                out.append(dict(f))
                if p in limbs and f.get("hit") and not same_next and i + 1 < len(frames) and (i + 1) not in fixed and frames[i + 1]["ticks"] >= 3 and not frames[i + 1].get("hit"):
                    give = 2 if frames[i + 1]["ticks"] >= 5 else 1
                    frames[i + 1] = dict(frames[i + 1], ticks=frames[i + 1]["ticks"] - give)
                    out.append({"pose": p + "_out", "ticks": give})
            index[len(frames) + 1] = len(out) + 1
            self.d["anims"][name]["frames"] = out
            self.maps[name] = index

    def renumber(self):
        """Every `at` counts animation frames, so it follows the frame it pointed to."""
        for m in self.moves():
            index = self.maps.get(m["anim"])
            if index:
                self.shift(m, index)

    def shift(self, node, index):
        last = max(index)
        to = lambda n: index.get(n, index[last] + n - last if n > last else n)
        for k, v in list(node.items()):
            if k == "invuln":
                node[k] = [to(v[0]), to(v[1] + 1) - 1]
            elif k == "parry":
                node[k] = dict(v, window=[to(v["window"][0]), to(v["window"][1] + 1) - 1])
            elif k in ("velMul", "velAdd", "posFreeze"):
                node[k] = [dict(x, **{"from": to(x["from"]), "to": to(x["to"] + 1) - 1 if x.get("to") else x.get("to", 0)}) for x in v]
            elif k == "landAt":
                node[k] = to(v)
            elif k in ("rekka", "requires", "holdRelease", "cinematic", "followUp"):
                continue
            elif isinstance(v, dict):
                if "at" in v:
                    v["at"] = to(v["at"])
            elif isinstance(v, list):
                for x in v:
                    if isinstance(x, dict) and "at" in x:
                        x["at"] = to(x["at"])

    def low_kicks(self):
        """The game builds the two down-kicks from fixed frame numbers, so they get their own animations here."""
        a, limbs = self.d["anims"], self.r.get("limb", {})
        low, air = self.r.get("lowKick", "lowKick"), self.r.get("airLowKick", "airLowKick")
        if "clk" in a and "lowKick" not in a:
            a["lowKick"] = copy.deepcopy(a["clk"])
            for f in a["lowKick"]["frames"]:
                stem, _, part = sprite(f).partition("_")
                if stem == "clk":
                    name = low + ("_" + part if part else "")
                    f["pose"] = name if name in self.s.art else low
        if "akick" in a and "airLowKick" not in a:
            top = "jumpTop" if "jumpTop" in self.s.art else "jumpUp"
            reach, back = (air + "_in", air + "_out") if air in limbs else (top, air)
            hit = {"part": "footF", "radius": 12}
            a["airLowKick"] = {"frames": [{"pose": top, "ticks": 3}, {"pose": reach, "ticks": 2}, {"pose": air, "ticks": 4, "hit": hit}, {"pose": back, "ticks": 3}, {"pose": "jumpDown", "ticks": -1}]}

    def patch(self):
        """Hand-made corrections of single moves, written with the final frame numbers."""
        known = {m["id"]: m for m in self.moves()}
        for name, change in self.r.get("move", {}).items():
            known[name].update(copy.deepcopy(change))

    def tune(self, t):
        """Numbers found by tune.py: hit-stun of the first move, step-in and wind-up of the next one."""
        known = {m["id"]: m for m in self.moves()}
        for name, ticks in t.get("hitstun", {}).items():
            for h in known[name].get("hits", []):
                h["hitstun"] = max(h.get("hitstun", 0), ticks)
        for name, speed in t.get("step", {}).items():
            self.step(known[name], speed)
        for name, ticks in t.get("haste", {}).items():
            self.haste(name, first_strike(known.values(), name), ticks)

    @staticmethod
    def step(m, speed):
        strike = first_strike([m], m["anim"])
        old = m.setdefault("moves", [])
        first = next((v for v in old if v["at"] == 1), None)
        if first:
            first["vel"][0] = max(first["vel"][0] or 0, speed)
        else:
            old.insert(0, {"at": 1, "vel": [speed, None if m.get("when") == "air" else 0]})
        if not any(v["at"] >= strike for v in old):
            old.append({"at": strike, "vel": [round(speed * .25, 2), None if m.get("when") == "air" else 0]})
        old.sort(key=lambda v: v["at"])

    def haste(self, name, strike, ticks):
        frames = self.d["anims"][name]["frames"][:strike - 1]
        for _ in range(ticks):
            longest = max(frames, key=lambda f: f["ticks"], default=None)
            if longest is None or longest["ticks"] <= 1:
                return
            longest["ticks"] -= 1

    def collide(self):
        """Hurt boxes that follow the body and strike boxes that follow the limb, on every frame of every attack."""
        for name in [*self.attacks(), "lowKick", "airLowKick"]:
            struck = False
            for f in self.d["anims"].get(name, {}).get("frames", []):
                p = sprite(f)
                if p is None or p not in self.s.art:
                    continue
                clean = p.removesuffix("_full")
                frame = self.s.frame(clean, self.height)
                hit, limb = f.get("hit"), self.s.limbs.get(clean)
                if name == "burst" and clean + "_full" in self.s.art:
                    f["pose"] = clean + "_full"
                if hit and name == "burst":
                    f["hit"] = hit = {"part": "handB", "box": list(BLAST), "fixed": True}
                if hit and not hit.get("fixed") and self.r.get("ownReach"):
                    pass
                elif hit and not hit.get("fixed"):
                    part = limb if limb is not None else boxes.front_limb(frame.m)
                    if part.any():
                        f["hit"] = {"part": hit["part"], "box": boxes.strike(frame, part)}
                        if struck and clean in self.r.get("airborne", []):
                            f["hit"]["box"][3] = 0.0
                        struck = True
                        if clean + "_full" in self.s.art:
                            f["pose"] = clean + "_full"
                            f["hit"]["box"] = boxes.widen(f["hit"]["box"], self.s.frame(f["pose"], self.height), self.r.get("reach", {}).get(clean, 16))
                elif hit:
                    hit.pop("fixed")
                shown = f["pose"] if clean in self.s.worn and f["pose"].endswith("_full") else clean
                if shown not in self.bodies:
                    self.bodies[shown] = boxes.hurt(frame if shown == clean else self.s.frame(shown, self.height), limb if shown == clean else None)
                body = copy.deepcopy(self.bodies[shown])
                if len(body) >= 3:
                    f["hurt"] = body

    def paint(self):
        """Effects cut out of the drawings come back as their own layer, in step with the frame they belong to."""
        behind = set(self.r.get("behind", []))
        made = {}
        for m in self.moves():
            if m["anim"] not in self.d["anims"]:
                continue
            at = 1
            frames = self.d["anims"][m["anim"]]["frames"]
            while at <= len(frames):
                p = sprite(frames[at - 1])
                end = at
                while end < len(frames) and sprite(frames[end]) == p:
                    end += 1
                if p in self.s.fx:
                    ticks = sum(abs(f["ticks"]) if f["ticks"] > 0 else 12 for f in frames[at - 1:end])
                    made[p] = max(made.get(p, 0), ticks)
                    m.setdefault("vfx", []).append({"at": at, "anim": "layer_" + p, "offset": [0, 0], "time": ticks, "follow": True, "behind": p in behind})
                at = end + 1
        for p, ticks in made.items():
            self.d["anims"]["layer_" + p] = {"frames": [{"pose": "fx_" + p, "ticks": -1, "hurt": "none"}]}

    def settle(self):
        """The engine swaps the drawing of the slide's recovery unless the frame names its own."""
        for f in self.d["anims"].get("slide", {}).get("frames", []):
            f["sprite"] = f.get("sprite", f["pose"])

    def silence(self):
        """Drop the synthetic skill sounds. The game's own swing, burst and hit sounds take their place."""
        for m in self.moves():
            strikes = m.get("hits", []) + as_list(m.get("projectile"))
            for h in strikes:
                if h.pop("ownSound", None):
                    h.pop("hitSound", None)
            sounds = m.get("sounds", [])
            if any(s["snd"][0] == SKILLS for s in sounds):
                at = min([h["at"] for h in strikes] or [sounds[0]["at"]])
                snd = BURST if m.get("projectile") and m["kind"] != "normal" else SWING
                m["sounds"] = [{"at": at, "snd": list(snd), "fight": True}]
        if self.d.get("awakeningSound", [0])[0] in (SKILLS, SPEECH):
            del self.d["awakeningSound"]

    def used(self):
        names = {sprite(f) for v in self.d["anims"].values() for f in v["frames"]} - {None}
        if self.r.get("plain"):
            return names | set(self.s.art)
        if "idle0" in self.s.art:
            self.s.add("01_idle", self.s.art["idle0"], "idle0")
        return names | {"01_idle"} | {n for n in self.s.art if n.startswith(ENGINE) and n not in self.r.get("swap", {})}


def first_strike(moves, anim):
    at = [x["at"] for m in moves if m["anim"] == anim for x in m.get("hits", []) + as_list(m.get("projectile"))]
    return min(at, default=1)


def as_list(x):
    return [] if x is None else x if isinstance(x, list) else [x]
