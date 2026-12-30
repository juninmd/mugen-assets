"""Turns one spec (specs/<Name>.toml) into the `--extra` file that mugen2umf layers on the exact conversion."""
import json
import os
import re
import sys
import tomllib

from effects import Effects
from goku_kit import body
from inputs import assign, chord
from kit import slug
from ladder import links, steps_after
from moves import Moves
from poses import Poses
from story import extras

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import balance_rules as R  # noqa: E402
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
        elif "=" in line and section in ("velocity", "movement", "data", "size"):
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


def cancels(kit_moves, forms=None):
    """Original normals and the signature combo cancel into the new moves."""
    links = [m["id"] for m in kit_moves if m["id"].startswith("combo_")]
    out = ["[Statedef -1]\n"]
    for m in kit_moves:
        if m["id"] in links:
            continue
        cost = {"special": m.get("cost", 0), "super": m.get("cost", 3000 if m["id"].startswith("ult_") else 1000)}[m["kind"]]
        gate = f"triggerall = Form >= {forms[m['id']]}\n" if forms and m["id"] in forms else ""
        chain = "".join(f"trigger{n} = MoveContact && StateNo = @move({link})\n" for n, link in enumerate(links, 2))
        out.append(f"[State -1, {m['id']} cancel]\ntype = ChangeState\nvalue = @move({m['id']})\ntriggerall = !IsHelper && command = \"m_{m['id']}\"\n"
                   f"triggerall = StateType != A && Power >= {cost}\n{gate}trigger1 = MoveContact && StateNo = [200, 499]\n{chain}")
    return "\n".join(out)


def combo_poses(poses, spec):
    """Light, medium and heavy: the quickest, the middle and the slowest original attack that shows the fighter hitting."""
    if spec.get("combo"):
        return spec["combo"]
    found = []
    for name in sorted((n for n in poses.anims if 200 <= int(n) < 480), key=int):
        frames = poses.pictured(name)
        if not frames or not any(f.get("clsn1") for f in frames):
            continue
        first, last = poses.active(frames)
        found.append((sum(f["t"] for f in frames[:first]) + len(frames), name))
    standing = [f for f in found if int(f[1]) < 400]
    found = sorted(standing if len(standing) >= 3 else found)
    if len(found) < 2:
        return []
    return [found[0][1], found[len(found) // 2][1], found[-1][1]]


def signature_combo(kit, poses, spec, original):
    """Three blows on the same two buttons, each one only after the last has landed."""
    names, button = combo_poses(poses, spec), chord(original)
    if not names or not button:
        print(f"{spec['name']}: no combo, {'the author shows no body hitting' if button else 'every pair of buttons is taken'}")
        return []
    out = []
    for n, pose in enumerate(names, 1):
        link = kit.build({"do": "link", "name": f"{spec['name']} Combo {n}", "pose": pose, "step": n, "of": len(names)}, "link")
        link.update(id=f"combo_{n}", input=button)
        if n > 1:
            link["rekka"] = {"after": [f"combo_{n - 1}"], "window": [2, 60], "contact": True}
        out.append(link)
    return out


def awakened_forms(kit, story, original, typed, name=None):
    """The transformations of the story, each one with a move of its own; also says from which form each move works."""
    built = [(f, kit.build(f["move"], "super" if n == len(story["forms"]) else "special")) for n, f in enumerate(story["forms"], 1)]
    supers = [m["id"] for _, m in built if m["kind"] == "super"]
    inputs = assign([m["id"] for _, m in built if m["kind"] != "super"], supers, [], [*original, *typed])
    goku = (name or "").startswith("Goku_")
    curve = None if goku else R.form_curve((R.LEVELS.get(name) or {}).get("level"), len(built))
    forms, since = [], {}
    for n, (f, m) in enumerate(built, 1):
        m["input"] = f["move"].get("input") or inputs[m["id"]]
        since[m["id"]] = n
        attack, defense = curve[n - 1] if curve else (f.get("attack", 1.15), f.get("defense", 1.12))
        forms.append({"id": slug(f["name"]), "name": f["name"], "cost": 1000, "attack": attack, "defense": defense,
                      "awakening": {"element": LEXICON["aura"].get(f["element"], f["element"]), "emblem": f["emblem"], "color": f["color"], "accent": f["accent"]}, "moves": [m]})
    return forms, since, [m for _, m in built]


def speech(story, name=None):
    lines = story["lines"]
    out = {key: [three(line) for line in lines[mine]] for key, mine in (("intro", "intro"), ("taunt", "taunt"), ("win", "win"), ("lowLife", "low"))}
    return {**out, "transform": [three(f["line"]) for f in [*story["forms"], *steps_after(name)]]}


def native_layer(spec, folder, base, story=None, rivalries=None, name=None):
    mugen = base["mugen"]
    with open(os.path.join(folder, "sprites", "meta.json")) as fh:
        meta = json.load(fh)
    kitted = "kit" in spec
    scale = 1 if kitted else spec["scale"]
    poses = Poses(os.path.join(folder, "sprites"), mugen["anims"], meta["sff"]["sprites"], spec["height"] / scale, spec["scale"] / scale)
    found = constants(mugen["cns"]["text"])
    fall = max(0.6, found.get("movement.yaccel", [0.44])[0] / 0.44)
    size = max(spec["height"] / scale / 113, 1 / scale)
    fx = Effects(spec.get("fx", spec["element"]), spec["color"], size, spec.get("blade", False))
    power = found.get("data.attack", [100])[0] / 100 * spec.get("attack", 1.0)
    kit = Moves(poses, fx, scale, power * spec.get("boost", 1.0), fall)
    supreme = [spec["ultimate"]] if "ultimate" in spec else []
    top = len(supreme)
    built = [kit.build(m, "ult") for m in supreme] + [kit.build(m, "super") for m in [spec["super"]]] + [kit.build(m, "special") for m in spec["specials"]]
    ids = [m["id"] for m in built]
    wanted = dict(zip(ids, (m.get("input") for m in (*supreme, spec["super"], *spec["specials"]))))
    typed = assign(ids[top + 1:], ids[top:top + 1], ids[:top], commands(mugen["cmd"]["text"]))
    for n, m in enumerate(built):
        m["input"] = wanted[m["id"]] or typed[m["id"]]
        if kitted and m["kind"] == "special":
            m.setdefault("cost", 0)
        if n >= top:
            m["simple"] = "super" if n == top else SPECIAL_KEYS[n - top - 1]
    for m in built[top + 4:]:
        m.pop("simple")
    original = commands(mugen["cmd"]["text"])
    forms, since, unlocked = [], {}, []
    if story:
        for told in extras(story):
            extra = kit.build(told, "special")
            extra["input"] = assign([extra["id"]], [], [], [*original, *(m["input"] for m in built)])[extra["id"]]
            built.append(extra)
        forms, since, unlocked = awakened_forms(kit, story, original, [m["input"] for m in built], name)
        forms += links(name, LEXICON["aura"])
        built += [] if kitted else signature_combo(kit, poses, spec, original)
    numbers = body(found, spec["scale"]) if kitted else paced(found, spec["scale"]) if scale != 1 else {}
    if spec.get("attack"):
        numbers["data.attack"] = round(100 * power)
    life = spec.get("life")
    if life:
        numbers["data.life"] = life
    minus2 = "\n".join([*kit.script, *([spec["script"]] if "script" in spec else [])])
    cns = [cancels([*built, *unlocked], since)] + (["[Statedef -2]\n\n" + minus2] if minus2 else [])
    quotes = [story["lines"][k][0][0] for k in ("intro", "taunt", "win")] if story else spec["quotes"]
    return {"name": spec["name"], "series": spec["series"], "color": spec["color"], "description": spec["bio"][0],
            "author": f"{spec['credit']} (M.U.G.E.N); UMF conversion", "intro": quotes[0], "taunt": quotes[1], "winQuote": quotes[2],
            "profile": {**profile(spec), **({"motive": three(story["motive"])} if story else {})}, **({"element": spec["element"]} if spec["element"] in LEXICON["hud_elements"] else {}),
            "form": spec["form"], "awakening": {"element": LEXICON["aura"].get(spec["element"], spec["element"]), "emblem": spec["emblem"], "color": spec["color"], "accent": spec["accent"]},
            "passives": LEXICON["passive"][spec["passive"]], **({"mugenScale": scale} if scale != 1 else {}),
            **({"mugenConstants": numbers} if numbers else {}), "mugenAnims": poses.made, "anims": fx.anims, "moves": built, "scripts": {"cns": cns},
            **({"abilities": {"forms": forms}, "speech": speech(story, name)} if story else {}), **({"rivals": rivalries} if rivalries else {})}
