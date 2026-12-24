"""Turns one spec (specs/<Name>.toml) into the `--extra` file that mugen2umf layers on the exact conversion."""
import json
import os
import re
import tomllib

from effects import Effects
from inputs import assign
from moves import Moves
from poses import Poses

HERE = os.path.dirname(os.path.abspath(__file__))
SPEEDS = ("velocity.walk.fwd.x", "velocity.walk.back.x", "velocity.run.fwd.x", "velocity.run.back.x", "velocity.run.back.y", "velocity.run.fwd.y",
          "velocity.jump.neu.x", "velocity.jump.y", "velocity.jump.back.x", "velocity.jump.fwd.x", "velocity.runjump.y", "velocity.runjump.fwd.x",
          "velocity.runjump.back.x", "velocity.airjump.y", "velocity.airjump.neu.x", "velocity.airjump.back.x", "velocity.airjump.fwd.x", "movement.yaccel")
SPECIAL_KEYS = ("sp1", "sp2", "sp3", "sp3", "sp3")


def read_toml(path):
    with open(path, "rb") as fh:
        return tomllib.load(fh)


LEXICON = read_toml(os.path.join(HERE, "lexicon.toml"))


def three(words):
    return dict(zip(("en", "pt", "es"), words))


def profile(spec):
    she = spec.get("feminine", False)

    def fit(words):
        return three([w.split("|")[-1 if she else 0] for w in words])

    nation = LEXICON["nation"][spec["nation"]]
    out = {"country": nation.get("flag", spec["nation"].replace("_", "")[:12]), "nationality": fit(nation["people"]), "origin": three(spec.get("origin", nation["land"])),
           "bio": three(spec["bio"]), "title": three(spec["title"]), "fightingStyle": three(LEXICON["style"][spec["style"]]),
           "affiliation": fit(LEXICON["team"][spec["team"]]), "alignment": spec["align"], "tags": spec["tags"], "weakness": spec["weak"]}
    if spec["element"] in LEXICON["hud_elements"]:
        out["element"] = spec["element"]
    return out


def constants(text):
    """The numbers of [Velocity] and [Movement], named as the engine names them."""
    found, section = {}, ""
    for line in text.splitlines():
        line = line.split(";")[0].strip()
        if line.startswith("["):
            section = line.strip("[] ").lower()
        elif "=" in line and section in ("velocity", "movement", "data"):
            key, value = (p.strip().lower() for p in line.split("=", 1))
            numbers = [float(v) if re.fullmatch(r"[-+]?\d*\.?\d+", v.strip()) else 0.0 for v in value.split(",")]
            found[f"{section}.{key}"] = numbers
    return found


def paced(found, scale):
    """Walk, run and jump keep the author's speed on screen whatever the new size."""
    out = {}
    for name in SPEEDS:
        base, _, axis = name.rpartition(".")
        numbers = found.get(name) or (found.get(base) if axis in "xy" else None)
        if base == "velocity.jump" and axis == "y":
            numbers = found.get("velocity.jump.neu")
        if base in ("velocity.runjump", "velocity.airjump") and axis == "y":
            numbers = found.get(f"{base}.neu") or found.get(f"{base}.fwd")
        if not numbers:
            continue
        index = 1 if axis == "y" else 0
        if index < len(numbers) and numbers[index]:
            out[name] = round(numbers[index] / scale, 4)
    return out


def commands(text):
    return [m.group(1) for m in re.finditer(r"(?im)^\s*command\s*=\s*([^\r\n]+)", text)]


def cancels(kit_moves):
    """Original normals that connect cancel into the new moves."""
    out = ["[Statedef -1]\n"]
    for m in kit_moves:
        cost = {"special": m.get("cost", 0), "super": m.get("cost", 3000 if m["id"].startswith("ult_") else 1000)}[m["kind"]]
        out.append(f"[State -1, {m['id']} cancel]\ntype = ChangeState\nvalue = @move({m['id']})\ntriggerall = !IsHelper && command = \"m_{m['id']}\"\n"
                   f"triggerall = StateType != A && Power >= {cost}\ntrigger1 = MoveContact && StateNo = [200, 499]\n")
    return "\n".join(out)


def native_layer(spec, folder, base):
    mugen = base["mugen"]
    with open(os.path.join(folder, "sprites", "meta.json")) as fh:
        meta = json.load(fh)
    poses = Poses(os.path.join(folder, "sprites"), mugen["anims"], meta["sff"]["sprites"], spec["height"] / spec["scale"])
    found = constants(mugen["cns"]["text"])
    fall = max(0.6, found.get("movement.yaccel", [0.44])[0] / 0.44)
    size = max(spec["height"] / spec["scale"] / 113, 1 / spec["scale"])
    fx = Effects(spec.get("fx", spec["element"]), spec["color"], size, spec.get("blade", False))
    power = found.get("data.attack", [100])[0] / 100 * spec.get("attack", 1.0)
    kit = Moves(poses, fx, spec["scale"], power, fall)
    built = [kit.build(m, "ult") for m in [spec["ultimate"]]] + [kit.build(m, "super") for m in [spec["super"]]] + [kit.build(m, "special") for m in spec["specials"]]
    ids = [m["id"] for m in built]
    wanted = dict(zip(ids, (m.get("input") for m in (spec["ultimate"], spec["super"], *spec["specials"]))))
    typed = assign(ids[2:], ids[1:2], ids[:1], commands(mugen["cmd"]["text"]))
    for n, m in enumerate(built):
        m["input"] = wanted[m["id"]] or typed[m["id"]]
        if n:
            m["simple"] = "super" if n == 1 else SPECIAL_KEYS[n - 2]
    if len(built) > 5:
        for m in built[5:]:
            m.pop("simple")
    numbers = {k: v for k, v in paced(found, spec["scale"]).items()} if spec["scale"] != 1 else {}
    if spec.get("attack"):
        numbers["data.attack"] = round(100 * power)
    life = spec.get("life")
    if life:
        numbers["data.life"] = life
    minus2 = "\n".join([*kit.script, *([spec["script"]] if "script" in spec else [])])
    cns = [cancels(built)] + (["[Statedef -2]\n\n" + minus2] if minus2 else [])
    return {"name": spec["name"], "series": spec["series"], "color": spec["color"], "description": spec["bio"][0],
            "author": f"{spec['credit']} (M.U.G.E.N); UMF conversion", "intro": spec["quotes"][0], "taunt": spec["quotes"][1], "winQuote": spec["quotes"][2],
            "profile": profile(spec), **({"element": spec["element"]} if spec["element"] in LEXICON["hud_elements"] else {}),
            "form": spec["form"], "awakening": {"element": LEXICON["aura"].get(spec["element"], spec["element"]), "emblem": spec["emblem"], "color": spec["color"], "accent": spec["accent"]},
            "passives": LEXICON["passive"][spec["passive"]], **({"mugenScale": spec["scale"]} if spec["scale"] != 1 else {}),
            **({"mugenConstants": numbers} if numbers else {}), "mugenAnims": poses.made, "anims": fx.anims, "moves": built, "scripts": {"cns": cns}}
