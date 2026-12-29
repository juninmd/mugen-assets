"""A fighter of his own made from a look that another pack keeps as a mode: the [remix] table of exact/<Name>.toml.

scripts   files of tools/overlays that go over the author's scripts
commands  inputs those scripts read; one with `display` shows up in the move list
names     what the move list calls the commands of the author
retired   commands of the author that another ability replaced
anims     new animations of the author's pictures: "group,index:ticks", with `*` where the blow lands and `+` where it glows
crops     pieces of a picture, as `mugenCrops` of mugen2umf reads them
first     [from, to, step] ranges: animation N becomes animation N + step, so the look is on before any script runs
glow      animation = strength (0 to 256) of light the author drew as a solid white
palettes  slot = { index = color }: the first palette with some colors changed, over a slot whose colors the pack repeats
"""
import json
import os
import re

OVERLAYS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "overlays")
BODY = [[-15, -58, 15, 0]]
FRAME = re.compile(r"(\d+),(\d+):(-?\d+)([*+]*)")
ACT = 768


def frames(text, hit):
    out = []
    for piece in text.split():
        found = FRAME.fullmatch(piece)
        if not found:
            raise ValueError(f"bad frame {piece}")
        group, index, ticks, marks = found.groups()
        glow = "+" in marks
        out.append({"g": int(group), "i": int(index), "t": int(ticks), **({"blend": "A"} if glow else {"clsn2": BODY}), **({"clsn1": [hit]} if "*" in marks else {})})
    return out


def animation(made):
    return {"loop": made.get("loop", 0), "frames": frames(made["frames"], made.get("hit"))}


def overlay(spec):
    """What the converter itself can add."""
    remix = spec["remix"]
    texts = []
    for name in remix["scripts"]:
        with open(os.path.join(OVERLAYS, name), encoding="utf-8") as fh:
            texts.append(fh.read())
    return {"moves": [{"id": command, "name": name} for command, name in remix["names"].items()], "scripts": {"override": True, "cns": texts, "commands": remix["commands"]}, "mugenRetired": remix["retired"], "mugenCrops": remix["crops"],
            "mugenAnims": {number: animation(made) for number, made in remix["anims"].items()}}


def promote(anims, ranges):
    """The animations of the mode take the numbers the engine asks for first."""
    for low, high, step in ranges:
        for number in range(low, high + 1):
            if str(number) in anims and str(number + step) in anims:
                anims[str(number)] = anims[str(number + step)]


def soften(anims, glow):
    """Light over the stage instead of a white cutout."""
    for number, strength in glow.items():
        for frame in anims[number]["frames"]:
            frame["blend"], frame["alpha"] = "A", [strength, 256]


def recolor(act, colors):
    """An .act lists its 256 colors from the last to the first."""
    act = bytearray(act)
    for index, color in colors.items():
        at = ACT - 3 * (int(index) + 1)
        act[at:at + 3] = bytes.fromhex(color.lstrip("#"))
    return bytes(act)


def settle(fighter, sprites, spec):
    """The changes over what the pack already has, which the converter refuses to touch."""
    remix = spec["remix"]
    with open(fighter, encoding="utf-8") as fh:
        doc = json.load(fh)
    promote(doc["mugen"]["anims"], remix["first"])
    soften(doc["mugen"]["anims"], remix["glow"])
    with open(fighter, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(sprites, "pal1.act"), "rb") as fh:
        first = fh.read()
    for slot, colors in remix["palettes"].items():
        with open(os.path.join(sprites, f"pal{slot}.act"), "wb") as fh:
            fh.write(recolor(first, colors))
