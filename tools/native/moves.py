"""Move templates: a line of a fighter's spec becomes a complete native move."""
from kit import BURST, CHARGE, DASH, FINISHER, GRAVITY, RISE, SWING, Kit
from poses import ticks

CEILING = 230  # a projectile born higher than 240 is removed on the spot


class Moves(Kit):
    """One method per value of `do` in a spec."""

    @staticmethod
    def source(spec):
        """`from = "back"`: born at the edge of the screen instead of at the fighter."""
        return {"postype": spec["from"]} if "from" in spec else {}

    def drawn(self):
        """A thrown drawing follows the size of the fighter only when the whole fighter is scaled."""
        return {"scale": self.poses.zoom} if self.poses.zoom != 1 else {}

    def volley(self, at, count, anim, offset, speed, damage, step=(0, 0), fan=0, up=True, **more):
        """One shot per frame of the casting pose; only the last one sends the foe flying, so the others can land."""
        for n in range(count):
            self.shoot(at + n, anim, [offset[0] + step[0] * n, offset[1] + step[1] * n], [speed[0], speed[1] + fan * n], damage, up=up and n == count - 1, **more)

    def do_shot(self, spec):
        count = spec.get("n", max(1, round(self.rank["hits"])))
        at, hand = self.release(spec, repeat=count, every=5)
        shape, size = spec.get("shape", "orb"), round(spec.get("size", 13) * (self.rank["size"] if count == 1 else 1))
        hits = spec.get("hits", 1)
        fan, drop = spec.get("fan", 0), spec.get("drop", 0)
        speed = [spec.get("speed", 5.5), spec.get("rise", 0) - fan * (count - 1) / 2]
        more = {"accel": self.speed(0, drop)} if drop else {}
        anim = self.poses.thing(spec["body"]) if "body" in spec else self.fx.flying(shape, size, **self.tint)
        self.volley(at, count, anim, hand, speed, self.total / count / hits, step=(0, self.size(0 if fan else -7)), fan=fan, hits=hits, **self.source(spec), **more)

    def do_wave(self, spec):
        count = spec.get("n", 1)
        at, _ = self.release(spec, repeat=count, every=8)
        size = round(spec.get("size", 40) * min(self.rank["size"], 1.6))
        self.volley(at, count, self.fx.flying("wave", size, **self.tint), [self.size(30), 0], [spec.get("speed", 5), 0], self.total / count)
        self.show(at, "dust", [self.size(26), 0])

    def do_beam(self, spec):
        hits = round(spec.get("hits", 5) * self.rank["hits"])
        length = 30 + self.rank["hold"]
        at, hand = self.release(spec, hold=length)
        size = round(spec.get("size", 14) * self.rank["size"])
        self.shoot(at, self.fx.beam(size, 250, **self.tint), hand, [0, 0], self.total / hits, hits=hits, time=length - 2, missTime=max(2, length // hits - 1))

    def at_enemy(self, spec, anim, count, gap, damage, time):
        at, _ = self.release(spec, repeat=count, every=5)
        self.volley(at, count, anim, [self.size(-gap * (count - 1) / 2), 0], [0, 0], damage, step=(self.size(gap), 0), time=time, postype="p2")
        self.move["quake"] = [{"at": at, "time": 10 if self.tier == "special" else 22, "amp": 4 if self.tier == "special" else 7}]

    def do_pillar(self, spec):
        count = spec.get("n", 1 if self.tier == "special" else 4)
        size = round(spec.get("size", 24) * min(self.rank["size"], 1.7))
        self.at_enemy(spec, self.fx.pillar(size, spec.get("length", 150), **self.tint), count, 26, self.total / count, 40)

    def do_bolt(self, spec):
        count = spec.get("n", 1 if self.tier == "special" else 5)
        size = round(spec.get("size", 18) * min(self.rank["size"], 1.7))
        self.at_enemy(spec, self.fx.bolt(size, 230, **self.tint), count, 26, self.total / count, 18)

    def do_rain(self, spec):
        count = spec.get("n", 4 if self.tier == "special" else 10)
        at, _ = self.release(spec, repeat=count, every=4)
        anim = self.poses.thing(spec["body"]) if "body" in spec else self.fx.flying(spec.get("shape", "orb"), spec.get("size", 14 if self.tier == "special" else 20), **self.tint)
        width = 44
        spread = self.size(width / count)
        splash = self.fx.show("drop", **self.tint)
        for drop in range(count):
            column = (drop * 5 + 2) % count if count % 5 else (drop * 3 + 1) % count
            self.shoot(at + drop, anim, [spread * column - self.size(width / 2), -min(self.size(210), CEILING)], [0.8, 6.5], self.total / count,
                       hits=1, time=70, up=False, postype="p2", hitAnim=splash)

    def do_nova(self, spec):
        hits = max(2, round(spec.get("hits", 2) * self.rank["hits"]))
        at, _ = self.release(spec, hold=22)
        size = round(spec.get("size", 58) * min(self.rank["size"] * 1.25, 2.0))
        middle = [0, round(-0.5 * self.poses.height)]
        self.shoot(at, self.fx.nova(size, **self.tint), middle, [0, 0], self.total / hits, hits=hits, time=24, missTime=4, up=True)
        self.show(at, "blast", middle)
        self.move["quake"] = [{"at": at, "time": 16, "amp": 6}]

    def do_clones(self, spec):
        """Copies of the fighter himself charging in, drawn with his own frames."""
        count = spec.get("n", 3)
        run = [dict(self.poses.strike_box(f), t=min(4, f["t"])) for f in self.poses.frames(spec["body"])]
        body = self.poses.keep(run, loop=0)
        at, _ = self.release(spec, repeat=count, every=9)
        self.volley(at, count, body, [round(0.3 * self.poses.height), 0], [spec.get("speed", 6), 0], self.total / count, time=spec.get("time", 60), **self.source(spec), **self.drawn())

    def do_rush(self, spec):
        poses = spec["pose"] if isinstance(spec["pose"], list) else [spec["pose"]]
        poses = poses * spec.get("times", 1)
        frames, hits = self.strikes(poses, wind=4, recover=16)
        self.play(frames)
        speed = spec.get("speed", 4.5)
        self.move["moves"] = [{"at": 1, "vel": self.speed(speed, 0)}]
        self.move["moves"] += [{"at": at, "vel": self.speed(speed * (0.75 if at != hits[-1] else 0.9), 0)} for at in hits if at > 1]
        if spec.get("behind"):
            self.move["blink"] = {"at": 1, "to": "behind", "gap": round(0.4 * self.poses.height)}
        if self.tier != "special":
            self.show(1, "gather", [0, round(-0.5 * self.poses.height)], follow=True, behind=True, time=70)
            self.move["invuln"] = [1, max(1, hits[0] - 1)]
        self.show(1, "dust", [self.size(-14), 0])
        self.sound(1, DASH)
        self.blows(frames, hits)

    def do_link(self, spec):
        """One blow of the signature combo; only the last one sends the foe flying."""
        before, hit, after = self.poses.strike(spec["pose"], wind=5 if spec["step"] == 1 else 4, hold=3, recover=16)
        frames, at = before + hit + after, len(before) + 1
        self.play(frames)
        self.move["moves"] = [{"at": 1, "vel": self.speed(4.2 if spec["step"] == 1 else 3.4, 0)}, {"at": at + len(hit), "vel": [0, 0]}]
        final = spec["step"] == spec["of"]
        self.hit(at, self.total * (1.6 if final else 1), last=final, up=final)
        self.show(at, "slash" if self.fx.blade else "hit", self.poses.tip(hit[0]), follow=True)
        self.sound(1, SWING + spec["step"] % 2)

    def do_rise(self, spec):
        before, hit, after = self.poses.strike(spec["pose"], wind=5, hold=5, recover=14)
        speed = spec.get("speed", 8.5)
        air = 2 * speed / GRAVITY / self.fall
        drop = self.poses.falling()
        rest = air - ticks(hit) - ticks(after)
        frames = before + hit + after + ([dict(drop, t=round(rest))] if drop and rest > 3 else [])
        at = len(before) + 1
        self.play(frames)
        self.move.update(moves=[{"at": 1, "vel": self.speed(4.5, 0)}, {"at": at, "vel": self.speed(spec.get("forward", 2), -speed)}], invuln=[1, at + len(hit) - 1])
        self.show(at, "dust", [0, 0])
        self.sound(at, RISE)
        self.blows(frames, [at])
        self.show(at, "ring", self.poses.tip(hit[0]), follow=True)

    def do_blink(self, spec):
        """Vanishes and strikes from the other side."""
        before, hit, after = self.poses.strike(spec["pose"], wind=8, recover=14)
        hit = [dict(f, t=max(4, f["t"])) for f in hit]
        stand = dict(self.poses.bare(self.poses.frames(spec.get("stance", 0))[0]), t=6)
        frames = [stand] + (before or [stand]) + hit + after
        at = len(frames) - len(hit) - len(after) + 1
        self.play(frames)
        self.move.update(blink={"at": 2, "to": spec.get("to", "behind"), "gap": round(0.38 * self.poses.height)}, invuln=[1, 2])
        self.move["moves"] = [{"at": at - 1, "vel": self.speed(3.5, 0)}, {"at": at + len(hit), "vel": [0, 0]}]
        self.move["afterimage"] = {"at": 1, "time": 14, "length": 8, "framegap": 2, "trans": "add"}
        self.show(1, "ring", [0, round(-0.5 * self.poses.height)])
        self.sound(1, DASH)
        self.blows(frames, [at])

    def do_counter(self, spec):
        stance = [dict(self.poses.bare(f), t=11) for f in self.poses.frames(spec["stance"])[:2]]
        before, hit, after = self.poses.strike(spec["pose"], wind=5, recover=18)
        hit = [dict(f, t=max(4, f["t"])) for f in hit]
        frames = stance + before + hit + after
        self.play(frames)
        self.move["parry"] = {"window": [1, len(stance)], "spark": 40}
        self.show(1, "ring", [0, round(-0.5 * self.poses.height)], follow=True)
        self.sound(1, CHARGE)
        at = len(stance) + len(before) + 1
        self.move["moves"] = [{"at": len(stance) + 1, "vel": self.speed(spec.get("speed", 5.5), 0)}, {"at": at + len(hit), "vel": [0, 0]}]
        self.blows(frames, [at])

    def do_throw(self, spec):
        before, grab, _ = self.poses.strike(spec["pose"], wind=6, hold=5)
        lift, toss, after = self.poses.strike(spec["toss"], wind=16, hold=6, recover=16)
        frames = before + grab[:1] + (lift or [self.poses.bare(grab[0])]) + toss + after
        at, off = len(before) + 1, len(frames) - len(toss) - len(after) + 1
        self.play(frames)
        self.move["throw"] = {"damage": self.harm(self.total), "at": at, "releaseAt": off, "bind": [round(0.38 * self.poses.height), 0], "launch": self.speed(-4.5, -7.5)}
        self.show(off, "blast", self.poses.tip(toss[0]))
        self.move["moves"] = [{"at": 1, "vel": self.speed(spec.get("speed", 3), 0)}, {"at": at + 1, "vel": [0, 0]}]
        self.sound(1, DASH)
        self.sound(off, FINISHER)
        if spec.get("drain"):
            self.add_life(spec["drain"], f"AnimElem = {off} && NumTarget")

    def do_summon(self, spec):
        """Creatures of the author himself, each one with a body that can be seen and struck: `who` lists [id, state, name]."""
        who, room = spec["who"], spec.get("room", 7)
        if self.tier == "special":
            self.move["cost"] = 0
        at, _ = self.release(spec, repeat=len(who), every=9)
        state = f"@move({self.ref})"
        for n, (ident, first, name) in enumerate(who):
            height = "enemy, Const(size.head.pos.y)" if spec.get("fly") and name in spec["fly"] else "0"
            self.script.append("\n".join([
                f"[State -2, {self.ref} {n + 1}]", "type = Helper", f"triggerall = !IsHelper && NumHelper <= {room}",
                *([f"triggerall = NumHelper({ident}) = 0"] if spec.get("only") else []),
                f"trigger1 = (StateNo = {state} || StateNo = {state} + 20000) && AnimElem = {at + n}",
                f"id = {ident}", f'name = "{name}"', f"stateno = {first}", f"pos = {-20 * (n // 2)}, {height}",
                "postype = " + ("p1" if spec.get("only") else ("back", "front")[n % 2]),
                "helpertype = normal", "keyctrl = 0", "ownpal = 1", "size.xscale = .83", ""]))

    def do_heal(self, spec):
        self.self_boost(spec, "LifeAdd", spec.get("amount", 120), 1000)

    def do_power(self, spec):
        self.self_boost(spec, "PowerAdd", spec.get("amount", 700), 0)

    def self_boost(self, spec, controller, amount, cost):
        before, hold, after = self.poses.cast(spec["pose"], wind=14, hold=30)
        self.play(before + hold + after)
        at = len(before) + 1
        middle = [0, round(-0.5 * self.poses.height)]
        self.show(1, "gather", middle, follow=True, behind=True, time=ticks(before) + 30)
        self.show(at, "ring", middle)
        self.show(at, "column", [0, 0], behind=True)
        self.sound(1, CHARGE)
        self.sound(at, BURST)
        if cost:
            self.move["cost"] = cost
        self.boost(controller, amount, f"AnimElem = {len(before) + 2}")
