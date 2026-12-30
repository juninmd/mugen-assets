"""Rebuilds a fighter from its pictures alone: movement, timing, boxes, moves and sounds are all ours.

Usage: python tools/native/remake.py --out <folder> [Name ...]  (unpacked, on your own machine; no name rebuilds every file of remakes/)
Needs MUGEN2UMF like build.py, and the zip of the author in chars/ (see PERSONAGENS-NAO-HOSPEDADOS.md). The authors of these pictures ask
for permission before anyone hosts them, so without --out it refuses to write into umf/ while the name is in withheld.py.
"""
import argparse
import copy
import json
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from build import ROOT, author_notes, convert, pack  # noqa: E402
from bundle import LEXICON, profile, read_toml, speech, three  # noqa: E402
import balance_rules as R  # noqa: E402
from effects import Effects  # noqa: E402
from kit import BANK, KICK, STRIKE, SWING, slug  # noqa: E402
from moves import Moves  # noqa: E402
from pictures import squeeze  # noqa: E402
from poses import Poses  # noqa: E402
from sounds import add_bank  # noqa: E402
from story import bonds, load, rivals  # noqa: E402

REMAKES = os.path.join(HERE, "remakes")
PACE = 4
GRAB = 24
SMALLEST = 22  # side of the hit box of something thrown, however small it is drawn
BUST = 0.56  # side of the portrait: this share of the standing drawing, from the top of the head
DECLARED = 0.96  # the engine draws a declared height of 100 as 96 units
# name of the native animation: standard action, stand-ins when the action is missing, ticks for the whole of it, what the last picture does
CORE = {
    "idle": ("0", (), 64, "loop"), "turn": ("5", ("0",), 6, "loop"), "crouchTurn": ("6", ("11",), 6, "loop"), "crouchStart": ("10", ("11",), 6, "loop"),
    "crouch": ("11", (), 40, "loop"), "crouchEnd": ("12", ("10",), 6, "loop"), "walk": ("20", (), 44, "loop"), "walkBack": ("21", ("20",), 44, "loop"),
    "jumpStart": ("40", ("10",), 4, "loop"), "jumpUp": ("41", (), 24, "hold"), "jumpFwd": ("42", ("41",), 30, "hold"), "jumpBack": ("43", ("41",), 26, "hold"),
    "jumpDown": ("44", ("47", "41"), 12, "hold"), "land": ("47", ("10",), 6, "loop"), "run": ("100", ("20",), 14, "loop"), "hop": ("105", ("43",), 14, "hold"),
    "guardStart": ("120", ("130",), 3, "loop"), "crouchGuardStart": ("121", ("131",), 3, "loop"), "airGuardStart": ("122", ("132",), 3, "loop"),
    "guard": ("130", (), 8, "hold"), "crouchGuard": ("131", (), 8, "hold"), "airGuard": ("132", (), 8, "hold"), "guardEnd": ("140", ("130",), 4, "loop"),
    "guardHit": ("150", ("130",), 6, "hold"), "crouchGuardHit": ("151", ("131",), 6, "hold"), "airGuardHit": ("152", ("132",), 6, "hold"),
    "hitLight": ("5000", (), 10, "loop"), "hitMedium": ("5001", ("5000",), 13, "loop"), "hitHeavy": ("5002", ("5001", "5000"), 17, "loop"),
    "hitLowLight": ("5010", ("5000",), 10, "loop"), "hitLowMedium": ("5011", ("5010",), 13, "loop"), "hitLowHeavy": ("5012", ("5011",), 17, "loop"),
    "hitCrouch": ("5020", (), 13, "loop"), "hitAir": ("5030", (), 8, "hold"), "fall": ("5050", ("5030",), 18, "hold"), "bounce": ("5100", ("5110",), 6, "hold"),
    "bounceAir": ("5101", ("5100",), 6, "hold"), "lieDown": ("5110", (), 6, "hold"), "getUp": ("5120", (), 30, "loop"), "dead": ("5150", ("5110",), 6, "hold"),
    "trip": ("5070", ("5050",), 12, "hold"), "airRecover": ("5210", ("5200", "42"), 14, "hold"),
}
SCENES = {"intro": 70, "win": 60, "taunt": 40, "lose": 30, "draw": 30, "powerUp": 18}
STRENGTH = {"light": (3, 3, 8, 28, 13), "medium": (5, 4, 11, 45, 17), "heavy": (7, 5, 15, 64, 21)}
BUTTONS = {"x": ("light", "Punch"), "y": ("medium", "Punch"), "z": ("heavy", "Punch"), "a": ("light", "Kick"), "b": ("medium", "Kick"), "c": ("heavy", "Kick")}
HEIGHTS = {"stand": "", "crouch": "Crouching ", "air": "Jumping "}
SPECIAL_INPUTS = ("~D, DF, F, x", "F, D, DF, y", "~D, DB, B, a", "~D, DB, B, x", "~D, DF, F, b", "D, D, y", "~B, DB, D, DF, F, y", "D, D, b")
SUPER_INPUTS = ("~D, DF, F, D, DF, F, x", "~D, DB, B, D, DB, B, y")
FORM_INPUTS = ("~F, DF, D, DB, B, x", "~F, DF, D, DB, B, b", "~F, DF, D, DB, B, y")
ULTIMATE_INPUT = "~D, DF, F, D, DF, F, x+y"
EX_COST, EX_DAMAGE = 500, 1.3
OWN_KEYS = {"input", "ex"}


class Pictures(Poses):
    """Poses of a fighter we only have drawings of: the blow is the picture that reaches farthest, and every time is ours."""

    def __init__(self, folder, anims, sprites, height):
        super().__init__(folder, anims, sprites, 1)
        idle = self.frames("0")[0]
        self.pixels = -Poses.measure(self, idle)[0][1]
        self.unit, self.height = height / self.pixels, height
        self.extents, self.used = {}, {}

    def frames(self, pose):
        """Pictures of one action. "200:2-5" keeps a slice and "200@3" says which of them lands the blow."""
        if isinstance(pose, list):
            return [f for p in pose for f in self.frames(p)]
        name, _, blow = str(pose).partition("@")
        out = []
        for n, f in enumerate(super().frames(name), 1):
            bare = {"g": f["g"], "i": f["i"], "t": PACE, "x": f.get("x", 0), "y": f.get("y", 0), "flip": f.get("flip", "")}
            if not out or any(out[-1][k] != bare[k] for k in ("g", "i", "x", "y", "flip")):
                out.append(bare)
            if blow and n == int(blow):
                out[-1]["blow"] = True
        return out

    def measure(self, frame):
        known = (frame["g"], frame["i"], frame.get("flip", "")) in self.extents
        found = super().measure(frame)
        if known or frame["g"] < 0:
            return found
        scaled = tuple(tuple(v * self.unit for v in part) for part in found)
        self.extents[(frame["g"], frame["i"], frame.get("flip", ""))] = scaled
        return scaled

    def active(self, frames):
        marked = [i for i, f in enumerate(frames) if f.get("blow")]
        if marked:
            return marked[0], marked[0]
        reach = [self.outline(f)[2] - 0.35 * self.outline(f)[1] for f in frames]
        best = reach.index(max(reach))
        return best, best

    def strike_box(self, frame):
        return dict(frame, clsn1=True)

    def thing(self, pose):
        frames = []
        for f in self.frames(pose):
            left, top, right, bottom = self.outline(f)
            wide, tall = max(0, SMALLEST - right + left) / 2, max(0, SMALLEST - bottom + top) / 2
            frames.append(dict(f, clsn1=[round(v, 1) for v in (left - wide, top - tall, right + wide, bottom + tall)]))
        return self.keep(frames, loop=0)

    def falling(self):
        return dict(self.frames("44" if "44" in self.anims else "41")[-1])

    def picture(self, frame, group):
        """Name of the PNG of one frame; the engine reads the kind of body box from the start of the name."""
        key = (frame["g"], frame["i"], "H" in frame.get("flip", "").upper(), "V" in frame.get("flip", "").upper())
        name = f"{group}_{key[0]}_{key[1]}" + ("h" if key[2] else "") + ("v" if key[3] else "")
        self.used[name] = key
        return name

    def native(self, anim, group="body"):
        frames = []
        for f in anim["frames"]:
            if f["g"] < 0:
                frames.append({"effect": {"type": "pixel", "shape": "dust", "size": 1, "phase": 0.9, "nohit": True}, "ticks": f["t"]})
                continue
            out = {"pose": self.picture(f, group), "ticks": f["t"]}
            if f.get("x") or f.get("y"):
                out["offset"] = [round(f["x"] * self.unit, 2), round(f["y"] * self.unit, 2)]
            hit = f.get("clsn1")
            if hit:
                out["hit"] = {"part": "handF", "radius": GRAB if hit == "grab" else 12}
                if isinstance(hit, list):
                    out["hit"]["box"], out["hurt"] = hit, "none"
            frames.append(out)
        return {"frames": frames, **({"loop": anim["loop"]} if "loop" in anim else {})}

    def write(self, folder):
        """Only the pictures some animation shows, cropped to the drawing."""
        os.makedirs(folder, exist_ok=True)
        frames = {}
        for name, (g, i, flipped, turned) in sorted(self.used.items()):
            source = self.sprites[(g, i)]
            with Image.open(os.path.join(self.folder, source["file"])) as img:
                img = img.convert("RGBA")
            x, y = source["axis"]
            if flipped:
                img, x = img.transpose(Image.FLIP_LEFT_RIGHT), img.width - x
            if turned:
                img, y = img.transpose(Image.FLIP_TOP_BOTTOM), img.height - y
            box = img.getchannel("A").getbbox() or (0, 0, 1, 1)
            box = (min(box[0], x), min(box[1], y), max(box[2], x + 1), max(box[3], y + 1))
            img.crop(box).save(os.path.join(folder, name + ".png"), optimize=True)
            frames[name] = {"axisX": x - box[0], "axisY": y - box[1]}
        first = self.picture(self.frames("0")[0], "body")
        with Image.open(os.path.join(folder, first + ".png")) as img:
            img.save(os.path.join(folder, "01_idle.png"), optimize=True)
            side, middle, top = round(self.pixels * BUST), img.getchannel("A").crop((0, 0, img.width, round(self.pixels * 0.2))).getbbox(), img.getchannel("A").getbbox()[1]
            left = round((middle[0] + middle[2]) / 2 - side / 2)
            img.crop((left, top - 2, left + side, top - 2 + side)).resize((side * 4, side * 4), Image.NEAREST).save(os.path.join(folder, "portrait.png"), optimize=True)
        frames["01_idle"] = frames[first]
        with open(os.path.join(folder, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump({"frames": frames, "refHeight": self.pixels}, fh, separators=(",", ":"))


def spread(frames, total, end):
    """Shares the time among the pictures; `hold` keeps the last one until the engine moves on."""
    each = min(12, max(2, round(total / len(frames))))
    out = [dict(f, t=each) for f in frames]
    if end == "hold":
        out[-1]["t"] = -1
    return out


def group_of(name):
    if name in ("lieDown", "dead", "bounce", "bounceAir", "defeat1"):
        return "dfLie"
    return "crouch" if name.startswith("crouch") or name == "hitCrouch" else "body"


def movement(poses, plan):
    """Everything a fighter does without attacking."""
    out = {}
    for name, (action, others, total, end) in CORE.items():
        pose = plan.get("core", {}).get(name) or next((a for a in (action, *others) if a in poses.anims and poses.pictured(a)), "0")
        out[name] = poses.native({"frames": spread(poses.frames(pose), total, end)}, group_of(name))
    for name, total in SCENES.items():
        out[name] = poses.native({"frames": spread(poses.frames(plan["scenes"][name]), total, "loop" if name in ("taunt", "powerUp") else "hold")})
    rise, down = poses.frames("5120"), poses.frames("5110")
    for n, share in (("1", 0), ("2", 0.34), ("3", 0.5), ("4", 0.25)):
        kneel = rise[:round(len(rise) * share)]
        body = [poses.native({"frames": [dict(down[-1], t=50 if kneel else -1)]}, "dfLie")] + ([poses.native({"frames": spread(kneel, 24, "hold")})] if kneel else [])
        out[f"defeat{n}"] = {"frames": [f for part in body for f in part["frames"]]}
    return out


class Remake(Moves):
    """The move templates of the roster, plus the ordinary blows, which a converted fighter would take from its author."""

    def blow(self, when, button, pose, name=None):
        level, limb = BUTTONS[button]
        wind, hold, rest, damage, stun = STRENGTH[level]
        before, hit, after = self.poses.strike(pose, wind=wind, hold=hold, recover=rest)
        frames = before + [dict(f, t=hold) for f in hit] + (after if when != "air" else after[:1] + [dict(self.poses.falling(), t=-1)])
        if not before:
            frames, before = [dict(self.poses.bare(hit[0]), t=wind)] + frames, [None]
        at, low, sweep, launcher = len(before) + 1, when == "crouch" and limb == "Kick", when == "crouch" and button == "c", when == "crouch" and button == "z"
        ident = f"{when}_{button}"
        spec = {"at": at, "damage": self.harm(damage), "level": level, "hitstun": stun, "knockback": [-0.8 if level == "light" else -2.4, 0], "hitSound": [BANK, STRIKE], "ownSound": True}
        if launcher or sweep:
            spec.update(launch=True, knockback=[-1, -6.5] if launcher else [-2.2, -3])
        if low or when == "air":
            spec["guard"] = "low" if low else "high"
        move = {"id": ident, "name": name or f"{HEIGHTS[when]}{level.title()} {limb}", "input": button, "kind": "normal", "anim": ident, "hits": [spec],
                "sounds": [{"at": max(1, at - 1), "snd": [BANK, KICK if limb == "Kick" and level != "light" else SWING]}]}
        if when != "stand":
            move["when"] = when
        if level == "heavy" and when == "stand":
            move["moves"] = [{"at": 1, "vel": [2.6, 0]}, {"at": at + 1, "vel": [0, 0]}]
        return ident, frames, move

    def follow_up(self, number, button, pose, name):
        """Tapping the same button again: the second and third blow of a string."""
        ident, frames, move = self.blow("stand", button, pose, name)
        ident = f"{ident}_{number}"
        before = f"stand_{button}" + (f"_{number - 1}" if number > 2 else "")
        move.update(id=ident, anim=ident, rekka={"after": [before], "window": [1, 20], "contact": True})
        move["hits"][0].update(level="heavy" if number == 3 else "medium", **({"launch": True, "knockback": [-3.5, -5]} if number == 3 else {}))
        move["moves"] = [{"at": 1, "vel": [3, 0]}]
        return ident, frames, move

    def grapple(self, spec):
        spec = {"do": "throw", "damage": 96, **spec}
        move = self.build(spec, "special")
        move.update(id="throw", input="x+a", kind="normal", when="stand")
        return move

    def release(self, spec, **more):
        at, hand = super().release(spec, **more)
        hand[0] = min(hand[0], round(0.36 * self.poses.height))
        return at, hand

    def do_throw(self, spec):
        super().do_throw(spec)
        for frame in self.poses.made[self.move["anim"]]["frames"]:
            if frame.get("clsn1"):
                frame["clsn1"] = "grab"
                break

    def do_explosion(self, spec):
        """Combo breaker: the fighter pushes everything away while being hit."""
        self.do_nova(spec)
        self.move.update(burst=True, invuln=[1, 6], cost=500)


def ex_version(move):
    """Same command with both buttons, half a bar: harder hits, and shots that hit twice."""
    out = copy.deepcopy(move)
    path, button = move["input"].rsplit(", ", 1)
    out.update(id=f"ex_{move['id']}", name=f"{move['name']} EX", input=f"{path}, {'x+y' if button in 'xyz' else 'a+b'}", cost=EX_COST, fx="aura")
    for part in out.get("hits", []) + out.get("projectile", []):
        part["damage"] = round(part["damage"] * EX_DAMAGE)
    if "throw" in out:
        out["throw"]["damage"] = round(out["throw"]["damage"] * EX_DAMAGE)
    return out


def fights(move):
    return bool(move.get("hits") or move.get("projectile")) and "parry" not in move


def link(ordinary, specials, supers, ultimate):
    """What may interrupt what: light into medium into heavy, anything into a special, specials into supers."""
    order = {"light": 0, "medium": 1, "heavy": 2}
    finishers = [m["id"] for m in specials if fights(m) and not m["id"].startswith("ex_")]
    exes = [m["id"] for m in specials if fights(m) and m["id"].startswith("ex_")]
    tops = [m["id"] for m in supers]
    for m in ordinary:
        if "throw" in m or "rekka" in m and m["id"].endswith("_3") or m.get("when") == "air":
            continue
        rank = order[BUTTONS[m["input"]][0]]
        m["cancels"] = [o["id"] for o in ordinary if "rekka" not in o and "throw" not in o and o.get("when") != "air" and order[BUTTONS[o["input"]][0]] > rank] + finishers + exes + tops
    for m in specials:
        if fights(m):
            m["cancels"] = [*tops, ultimate["id"]]
    for m in supers:
        m["cancels"] = [ultimate["id"]]


def transformations(kit, story, name=None):
    out = []
    curve = R.form_curve((R.LEVELS.get(name) or {}).get("level"), len(story["forms"]))
    for n, (form, command) in enumerate(zip(story["forms"], FORM_INPUTS), 1):
        move = kit.build(form["move"], "super" if n == len(story["forms"]) else "special")
        move["input"] = command
        attack, defense = curve[n - 1]
        out.append({"id": slug(form["name"]), "name": form["name"], "cost": 1000, "attack": attack, "defense": defense,
                    "awakening": {"element": LEXICON["aura"].get(form["element"], form["element"]), "emblem": form["emblem"], "color": form["color"], "accent": form["accent"]},
                    "moves": [move]})
    return out


def fighter(name, spec, story, poses, bond_lines):
    fx = Effects(spec.get("fx", spec["element"]), spec["color"], spec["height"] / 113, spec.get("blade", False))
    kit = Remake(poses, fx, 1.0, 1.0, 1.0)
    anims, ordinary = movement(poses, spec), []

    def add(ident, frames, move):
        anims[ident] = poses.native({"frames": frames}, "crouch" if move.get("when") == "crouch" else "body")
        ordinary.append(move)

    for when in ("stand", "crouch", "air"):
        for button, pose in spec[when].items():
            add(*kit.blow(when, button, pose, spec.get("names", {}).get(f"{when}_{button}")))
    for row in spec["strings"]:
        for n, pose in enumerate(row["poses"], 2):
            add(*kit.follow_up(n, row["button"], pose, row["names"][n - 2]))
    ordinary.append(kit.grapple(spec["throw"]))
    recipes = [*spec["specials"], story["extra"]]
    specials = []
    for recipe, command in zip(recipes, SPECIAL_INPUTS, strict=False):
        move = kit.build({k: v for k, v in recipe.items() if k not in OWN_KEYS}, "special")
        move["input"] = recipe.get("input", command)
        specials.append(move)
    # The first command is the one everybody tries first, so the shot takes it.
    shot = next((m for m in specials if "projectile" in m), specials[0])
    shot["input"], specials[0]["input"] = specials[0]["input"], shot["input"]
    specials.sort(key=lambda m: m is not shot)
    for key, move in zip(("sp1", "sp2", "sp3"), specials):
        move["simple"] = key
    taken, exes = set(), []
    for move in specials:
        if not fights(move) and "throw" not in move:
            continue
        ex = ex_version({k: v for k, v in move.items() if k != "simple"})
        if ex["input"] not in taken:
            taken.add(ex["input"])
            exes.append(ex)
    burst = kit.build({"do": "explosion", "name": "Escape Burst", "pose": spec["scenes"]["powerUp"], "damage": 30}, "special")
    burst.update(id="escape_burst", input="x+a+b", when="stand")
    supers = [kit.build(m, "super") for m in spec["supers"]]
    for move, command in zip(supers, SUPER_INPUTS):
        move["input"], move["cost"] = command, 1000
    supers[0]["simple"] = "super"
    ultimate = kit.build(spec["ultimate"], "ult")
    ultimate.update(input=ULTIMATE_INPUT, cost=3000)
    link(ordinary, [*specials, *exes], supers, ultimate)
    forms = transformations(kit, story, name)
    anims.update({key: poses.native(anim) for key, anim in poses.made.items()})
    anims.update(fx.anims)
    lines = story["lines"]
    element = {"element": spec["element"]} if spec["element"] in LEXICON["hud_elements"] else {}
    return {"format": "umf/2", "id": f"{name.lower()}_umf", "name": spec["name"], "series": spec["series"], "color": spec["color"], "description": spec["bio"][0],
            "author": f"Ultimate MUGEN (sprites: {spec['credit']})", "intro": lines["intro"][0][0], "taunt": lines["taunt"][0][0], "winQuote": lines["win"][0][0],
            "profile": {**profile(spec), "motive": three(story["motive"])}, **element, "form": spec["form"],
            "awakening": {"element": LEXICON["aura"].get(spec["element"], spec["element"]), "emblem": spec["emblem"], "color": spec["color"], "accent": spec["accent"]},
            "stats": {"power": 3000, "height": round(spec["height"] / DECLARED), **spec["stats"]}, "passives": LEXICON["passive"][spec["passive"]],
            "art": {"type": "sprites", "style": {}, "poses": {}}, "anims": anims, "moves": [*ordinary, *specials, *exes, burst, *supers, ultimate],
            "abilities": {"forms": forms}, "speech": speech(story), **({"scripts": {"cns": ["[Statedef -2]\n\n" + "\n".join(kit.script)]}} if kit.script else {}),
            **({"rivals": bond_lines} if bond_lines else {})}


NOTE = """{title} UMF

Drawings by {credit}, from the M.U.G.E.N character {name}. All credit for the art is theirs; their own texts are in author/.

A native umf/2 fighter made from zero for ultimate-mugen: movement, timing, hit boxes, moves, effects, sounds, story and lines are ours.
No code, command, sound or number of the original character is used.

The author asks for permission before anyone hosts or reuses the drawings. This pack is for personal use on your own machine:
do not publish it, and do not put it in the public game, before the author agrees.

Rebuild: python tools/native/remake.py {name}
"""


def build(name, out, plain=None):
    spec = read_toml(os.path.join(REMAKES, f"{name}.toml"))
    with tempfile.TemporaryDirectory() as tmp:
        folder = plain or os.path.join(tmp, "pictures")
        if not plain:
            convert(name, folder, spec["name"])
        path = next(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".json") and f != "routes.json")
        with open(path, encoding="utf-8") as fh:
            anims = json.load(fh)["mugen"]["anims"]
        with open(os.path.join(folder, "sprites", "meta.json"), encoding="utf-8") as fh:
            sprites = json.load(fh)["sff"]["sprites"]
        poses = Pictures(os.path.join(folder, "sprites"), anims, sprites, spec["height"])
        made = fighter(name, spec, load(name), poses, rivals(name, bonds()))
        pictures = os.path.join(out, "sprites")
        poses.write(pictures)
    kind = spec.get("fx", spec["element"]) + ("_blade" if spec.get("blade") else "")
    add_bank(pictures, os.path.join(ROOT, "umf", LEXICON["bank"][kind] + ".zip"))
    with open(os.path.join(out, f"{made['id']}.json"), "w", encoding="utf-8") as fh:
        json.dump(made, fh, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out, "README.txt"), "w", encoding="utf-8") as fh:
        fh.write(NOTE.format(title=spec["name"], credit=spec["credit"], name=name))
    author_notes(name, out)
    squeeze(pictures)
    return out


def make(name, target=None):
    if target:
        return build(name, os.path.join(target, f"{name}_UMF"))
    with tempfile.TemporaryDirectory() as tmp:
        return pack(name, build(name, os.path.join(tmp, "out")))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--out", help="folder for unpacked fighters; without it the zips go to umf/, which withheld.py refuses until the author agrees")
    args = ap.parse_args()
    names = args.names or sorted(f[:-5] for f in os.listdir(REMAKES) if f.endswith(".toml"))
    failed = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for name, job in [(n, pool.submit(make, n, args.out and os.path.abspath(args.out))) for n in names]:
            try:
                print("ok", job.result())
            except Exception as e:  # report and continue with the next fighter
                print(f"FAIL {name}: {type(e).__name__}: {e}")
                failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main())
