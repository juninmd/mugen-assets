"""What every move template shares: hits, shots, effects, sounds and strength of one fighter."""
import re
import unicodedata

from poses import ticks

BANK = 7210
CHARGE, CAST, CAST_EX, IMPACT, SWING, SWING_B, STRIKE, RISE, DASH, BURST, SUPER_CHARGE, SUPER_RELEASE, FINISHER, ULTIMATE, KICK = range(15)
GRAVITY = 0.44
HIT_ELEMENTS = {"fire", "ice", "lightning", "water", "earth", "wind"}
TIERS = {
    "link": {"damage": 26, "size": 1.0, "hits": 1.0, "hold": 0},
    "special": {"damage": 74, "size": 1.0, "hits": 1.0, "hold": 0},
    "super": {"damage": 220, "size": 1.5, "hits": 2.0, "hold": 24},
    "ult": {"damage": 270, "size": 2.1, "hits": 2.6, "hold": 34},
}


def slug(name):
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", plain).strip("_")


class Kit:
    """Everything a template needs: poses, effects, body size and strength."""

    def __init__(self, poses, effects, scale, attack, fall):
        self.poses, self.fx = poses, effects
        self.scale, self.attack, self.fall = scale, attack, fall
        self.script = []

    def speed(self, *world):
        """World speeds turned into the fighter's own units, whatever its size."""
        return [round(v / self.scale, 2) for v in world]

    def size(self, value):
        return round(value * self.fx.size)

    def harm(self, value):
        return max(1, round(value / self.attack))

    def build(self, spec, tier):
        spec = dict(spec)
        self.tier, self.rank = ("special" if tier == "link" else tier), TIERS[tier]
        self.tint = {k: spec[k] for k in ("element", "color") if k in spec}
        self.total = spec.get("damage", self.rank["damage"])
        ident = ("ult_" if tier == "ult" else "") + slug(spec["name"])
        self.move = {"id": ident, "name": spec["name"], "input": "", "kind": "special" if self.tier == "special" else "super"}
        self.vfx, self.sounds, self.ref = [], [], ident
        getattr(self, "do_" + spec["do"])(spec)
        self.finish(spec)
        return self.move

    def hit_element(self):
        element = self.tint.get("element", self.fx.element)
        return {"element": element} if element in HIT_ELEMENTS else {}

    def show(self, at, name, offset, follow=False, behind=False, time=None):
        effect = {"at": at, "anim": self.fx.show(name, **self.tint), "offset": offset}
        effect.update({k: v for k, v in (("time", time), ("follow", follow), ("behind", behind)) if v})
        self.vfx.append(effect)

    def sound(self, at, index):
        if not any(s["at"] == at for s in self.sounds):
            self.sounds.append({"at": at, "snd": [BANK, index]})

    def play(self, frames):
        self.move["anim"] = self.poses.keep(frames)

    def hit(self, at, damage, last=True, level=None, up=False, **more):
        push = (-4.5, -7.0 if up else 0) if last else (-0.7, 0)
        air = (-3.2, -6.0 if up else -4.0) if last else (-0.7, -2.5)
        spec = {"at": at, "damage": self.harm(damage), "level": level or ("heavy" if last else "light"),
                "knockback": self.speed(*push), "airKnockback": self.speed(*air), **self.hit_element()}
        if up:
            spec["launch"] = True
        if not last:
            spec["hitstun"] = 20
        spec.update(hitSound=[BANK, FINISHER if last and self.tier != "special" else STRIKE], ownSound=True, **more)
        self.move.setdefault("hits", []).append(spec)

    def shoot(self, at, anim, offset, speed, damage, hits=1, time=90, up=None, **more):
        up = hits < 4 if up is None else up
        push, air = ((-3.5, -6.0), (-3.0, -5.5)) if up else ((-0.8, 0), (-0.8, -2.0))
        shot = {"at": at, "anim": anim, "hitAnim": self.fx.show("hit" if self.tier == "special" else "blast", **self.tint),
                "speed": self.speed(*speed), "offset": offset, "damage": self.harm(damage), "hits": hits, "removeTime": time,
                "priority": {"special": 1, "super": 4, "ult": 6}[self.tier], "level": "heavy" if up else "medium",
                "knockback": self.speed(*push), "airKnockback": self.speed(*air), "launch": up,
                "hitSound": [BANK, IMPACT], "ownSound": True, **self.hit_element(), **more}
        self.move.setdefault("projectile", []).append(shot)

    def release(self, spec, repeat=1, every=5, hold=10):
        """Casting pose; returns the frame that fires and where the hand is."""
        before, fire, after = self.poses.cast(spec["pose"], wind=spec.get("wind", 12 if self.tier == "special" else 16), hold=hold)
        frames = before + ([dict(fire[0], t=every)] * (repeat - 1)) + fire + after
        at, hand = len(before) + 1, self.poses.tip(fire[0])
        hand[0] = min(hand[0], round(0.5 * self.poses.height))
        self.play(frames)
        if self.tier == "special":
            self.show(1, "charge", hand, follow=True, time=ticks(before))
            self.sound(1, CHARGE)
            self.sound(at, CAST)
        else:
            self.show(1, "gather", [0, round(-0.5 * self.poses.height)], follow=True, behind=True, time=ticks(before) + 55)
            self.sound(at, SUPER_RELEASE)
            self.show(at, "wide", hand)
        return at, hand

    def strikes(self, names, wind, recover):
        """Several original attacks in a row; returns frames and the frame number of each hit."""
        frames, hits = [], []
        for n, name in enumerate(names):
            before, hit, after = self.poses.strike(name, wind=9 if n == 0 else wind, hold=3, recover=recover if n == len(names) - 1 else 0)
            frames += before + hit
            hits.append(len(frames) - len(hit) + 1)
            if n == len(names) - 1:
                frames += after
        return frames, hits

    def blows(self, frames, hits, rise=False):
        last = hits[-1]
        weak = self.total * 0.6 / max(1, len(hits) - 1)
        for n, at in enumerate(hits):
            final = at == last
            self.hit(at, (self.total * 0.4 if len(hits) > 1 else self.total) if final else weak, last=final, up=final)
            self.show(at, ("cleave" if self.fx.blade else "blast") if final and self.tier != "special" else "slash" if self.fx.blade else "hit",
                      self.poses.tip(frames[at - 1]), follow=True) if len(self.vfx) < 8 or final else None
            self.sound(at, SUPER_RELEASE if final and self.tier != "special" else SWING + n % 2)
        if self.tier != "special":
            self.move["vfx_burst"] = last

    def add_life(self, amount, when):
        self.boost("LifeAdd", amount, when)

    def boost(self, controller, amount, when):
        own = f"@move({self.ref})"
        self.script.append(f"[State -2, {self.ref}]\ntype = {controller}\ntriggerall = StateNo = {own} || StateNo = {own} + 20000\ntrigger1 = {when}\nvalue = {amount}\n")

    def finish(self, spec):
        burst = self.move.pop("vfx_burst", None)
        if burst:
            self.vfx.append({"at": burst, "anim": self.fx.burst(), "offset": [self.size(40), 0]})
            self.move["quake"] = [{"at": burst, "time": 18, "amp": 7}]
        if spec.get("drain") and "throw" not in self.move:
            self.add_life(spec["drain"], "MoveHit = 1")
        if self.tier != "special":
            self.sounds.insert(0, {"at": 1, "snd": [BANK, ULTIMATE if self.tier == "ult" else SUPER_CHARGE]})
        if self.tier == "ult":
            self.move["afterimage"] = {"at": 1, "time": 60, "length": 9, "framegap": 2, "trans": "add"}
        self.move.update(vfx=self.vfx[:10], sounds=self.sounds)
