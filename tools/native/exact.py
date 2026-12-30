"""Fighters whose own moves stay as the author made them: exact conversion + exact/<Name>.toml (size, words, transformations, extra moves).

An extra move uses the author's own pictures. `twins` swaps them for the pictures of the second look while the fighter wears it.
`source` builds the fighter from the original of another one, and `remix` (remix.py) turns a look of that original into a fighter of its own.

Usage: python tools/native/exact.py [Name ...]   (needs MUGEN2UMF, ffmpeg and oxipng, like build.py)
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import balance  # noqa: E402
import balance_rules as R  # noqa: E402
import build  # noqa: E402
from bundle import LEXICON, awakened_forms, cancels, commands, constants, paced, profile, read_toml, speech, three  # noqa: E402
from effects import Effects  # noqa: E402
from inputs import assign  # noqa: E402
from kit import BANK  # noqa: E402
from ladder import links  # noqa: E402
from look import dress  # noqa: E402
from moves import Moves  # noqa: E402
from pictures import squeeze  # noqa: E402
from poses import Poses  # noqa: E402
from readme import parity_line  # noqa: E402
import remix  # noqa: E402
from sounds import add_bank, compress  # noqa: E402
from story import AURAS, COUNTS, EMBLEMS, LINE, MOTIVE, bonds, rivals, three_problem  # noqa: E402
from vegeta_kit import graft as vegeta_graft  # noqa: E402

EXACT = os.path.join(HERE, "exact")
BIO = 260
FORM = {"cost": 1000}


def names():
    return sorted(f[:-5] for f in os.listdir(EXACT) if f.endswith(".toml"))


def spec_of(name):
    return read_toml(os.path.join(EXACT, f"{name}.toml"))


def problems(name):
    spec = spec_of(name)
    out = [three_problem(spec[key], limit) for key, limit in (("title", LINE), ("bio", BIO), ("motive", MOTIVE))]
    out.append(None if len(spec.get("forms", [])) <= 3 else "has more than three forms")
    for form in spec.get("forms", []):
        out += [three_problem(form["line"], LINE), None if form["element"] in AURAS and form["emblem"] in EMBLEMS else f"look of {form['name']}"]
    for kind, count in COUNTS.items():
        lines = spec["lines"][kind]
        out += [None if len(lines) == count else f"{kind} needs {count} lines", *(three_problem(line, LINE) for line in lines)]
    return [f"{name}: {p}" for p in out if p]


def look(spec):
    return {"element": LEXICON["aura"].get(spec["element"], spec["element"]), **{k: spec[k] for k in ("emblem", "color", "accent")}}


def forms(spec, own=(), name=None):
    """The transformations in order; `own` are the ones that bring a move, as the kit built them."""
    built = {f["name"]: f for f in own}
    curve = R.form_curve((R.LEVELS.get(name) or {}).get("level"), len(spec.get("forms", [])))
    out = []
    for index, f in enumerate(spec.get("forms", [])):
        attack, defense = curve[index]
        out.append({**FORM, **built.get(f["name"], {}), "attack": attack, "defense": defense,
                    "id": f["id"], "name": f["name"], "awakening": look(f)})
    return out


def kit_for(spec, folder, mugen):
    with open(os.path.join(folder, "sprites", "meta.json"), encoding="utf-8") as fh:
        sprites = json.load(fh)["sff"]["sprites"]
    height = spec["height"] / spec["scale"]
    found = constants(mugen["cns"]["text"])
    poses = Poses(os.path.join(folder, "sprites"), mugen["anims"], sprites, height)
    fall = max(0.6, found.get("movement.yaccel", [0.44])[0] / 0.44)
    return Moves(poses, Effects(spec["element"], spec["color"], max(height / 113, 1 / spec["scale"]), False), spec["scale"], found.get("data.attack", [100])[0] / 100, fall)


def twin(poses, anim, pairs):
    """The same animation with the pictures of the second look; a frame it lacks holds the one before."""
    frames = []
    for frame in poses.made[anim]["frames"]:
        group = pairs.get(str(frame["g"]))
        near = [i for i in range(frame["i"] + 1) if (group, i) in poses.sprites]
        if not near:
            raise ValueError(f"picture {frame['g']},{frame['i']} has no pair")
        frames.append({**frame, "g": group, "i": near[-1]})
    return poses.keep(frames, poses.made[anim].get("loop"))


def swaps(poses, moves, spec):
    """Script that shows each extra move with the pictures of the second look while it is on."""
    if "twins" not in spec:
        return []
    out = []
    for move in moves:
        other = twin(poses, move["anim"], spec["twins"]["groups"])
        out.append(f"[State -2, {move['id']} second look]\ntype = ChangeAnim\ntriggerall = !IsHelper && {spec['twins']['when']}\n"
                   f"trigger1 = StateNo = @move({move['id']}) && Anim = {move['anim']}\nvalue = {other}\nelem = AnimElemNo(0)\nignorehitpause = 1\n")
    return out


def added(spec, folder, mugen, name=None):
    """Extra moves of the base look and of each transformation, with the free commands the author left."""
    if "moves" not in spec:
        return {}, [], []
    kit = kit_for(spec, folder, mugen)
    original = commands(mugen["cmd"]["text"])
    built = [{"cost": 0, **kit.build(m, "super" if m.get("super") else "special")} for m in spec["moves"]]
    supers = [m["id"] for m in built if m["kind"] == "super"]
    typed = assign([m["id"] for m in built if m["id"] not in supers], supers, [], original)
    for move in built:
        move["input"] = typed[move["id"]]
    script = swaps(kit.poses, built, spec)
    own, since, unlocked = awakened_forms(kit, {"forms": [f for f in spec.get("forms", []) if "move" in f]}, original, list(typed.values()), name)
    layered = {"mugenAnims": kit.poses.made, "anims": kit.fx.anims, "moves": built}
    return layered, own, [cancels([*built, *unlocked], since), "[Statedef -2]\n\n" + "\n".join([*kit.script, *script])]


def layer(spec, folder, base, rivalries, name=None):
    first = {key: spec["lines"][at][0][0] for key, at in (("intro", "intro"), ("taunt", "taunt"), ("winQuote", "win"))}
    more, own, cns = added(spec, folder, base["mugen"], name)
    if "script" in spec:
        cns = [*cns, "[Statedef -2]\n" + spec["script"]["text"]]
    return {"name": spec["name"], "series": spec["series"], "color": spec["color"], "description": spec["bio"][0], **first,
            "author": f"{spec['credit']} (M.U.G.E.N); UMF conversion", "profile": {**profile(spec), "motive": three(spec["motive"])},
            "element": spec["element"], "awakening": look(spec), "passives": LEXICON["passive"][spec["passive"]],
            "mugenScale": spec["scale"], "mugenConstants": paced(constants(base["mugen"]["cns"]["text"]), spec["scale"]), **more,
            "speech": speech({"forms": [], **spec}, name), "rivals": rivalries,
            **({"form": spec["form"], "abilities": {"forms": [*forms(spec, own, name), *links(name, LEXICON["aura"])]}} if "forms" in spec else {}),
            **({"scripts": {"cns": cns}} if cns else {})}


def remixed(made, spec):
    """The layer of the fighter with the one of its `remix` table, whose scripts come after the ones of the extra moves."""
    own = remix.overlay(spec)
    scripts = {**own["scripts"], "cns": [*made.get("scripts", {}).get("cns", []), *own["scripts"]["cns"]]}
    return {**made, **own, "scripts": scripts, "moves": [*own["moves"], *made.get("moves", [])], "mugenAnims": {**made.get("mugenAnims", {}), **own["mugenAnims"]}}


def readme(name, spec, folder):
    data, moves = parity_line(folder)
    extra = [m["name"] for m in [*spec.get("moves", []), *(f["move"] for f in spec.get("forms", []) if "move" in f)]]
    return "\n".join([
        f"{spec['name']} UMF", "", f"Original M.U.G.E.N character by {spec['credit']} ({spec.get('source', name)}).",
        "Art, animations, sounds and moves belong to their authors; personal, non-commercial use.", "",
        f"umf/2 fighter for ultimate-mugen, converted with tools/mugen2umf (exact mode): data sections identical {data}, original moves identical {moves}",
        "before the size change (parity.md). The sounds were re-encoded from WAV to Ogg Vorbis after that check.",
        "The texts the authors shipped are in author/.",
        f"Moves added with the author's own pictures and engine-drawn effects: {', '.join(extra)}." if extra else "No move was added.", "",
        f"Size on screen: x{spec['scale']:g} of the original, every distance and effect scaled together.", "",
        f"Rebuild: python tools/native/exact.py {name}   (spec: tools/native/exact/{name}.toml)", ""])


def make(name, out):
    spec = spec_of(name)
    source = spec.get("source", name)
    with tempfile.TemporaryDirectory() as tmp:
        plain = os.path.join(tmp, "plain")
        build.convert(name, plain, spec["name"], source=source)
        with open(os.path.join(plain, f"{name.lower()}_umf.json"), encoding="utf-8") as fh:
            base = json.load(fh)
        extra = os.path.join(tmp, "extra.json")
        made = layer(spec, plain, base, rivals(name, bonds()), name)
        with open(extra, "w", encoding="utf-8") as fh:
            json.dump(remixed(made, spec) if "remix" in spec else made, fh, ensure_ascii=False)
        build.convert(name, out, spec["name"], extra, source=source)
    path = os.path.join(out, f"{name.lower()}_umf.json")
    if "remix" in spec:
        remix.settle(path, os.path.join(out, "sprites"), spec)
    with open(path, "rb") as fh:
        clean = build.without_addresses(fh.read())
    json.loads(clean)
    with open(path, "wb") as fh:
        fh.write(clean)
    if spec.get("kit") == "vegeta":
        vegeta_graft(name, spec, out, path)
    elif spec.get("kit"):
        raise ValueError(f"{name}: unknown kit {spec['kit']}")
    balance.apply_folder(out, name)
    compress(os.path.join(out, "sprites"))
    if "moves" in spec:
        add_bank(os.path.join(out, "sprites"), os.path.join(build.ROOT, "umf", spec["bank"] + ".zip"), BANK)
    with open(os.path.join(out, "README.txt"), "w", encoding="utf-8") as fh:
        fh.write(readme(name, spec, out))
    build.author_notes(source, out)
    dress(os.path.join(out, "sprites"), spec)
    squeeze(os.path.join(out, "sprites"))
    return out


if __name__ == "__main__":
    chosen = sys.argv[1:] or names()
    if wrong := [p for n in chosen for p in problems(n)]:
        sys.exit("\n".join(wrong))
    for fighter in chosen:
        with tempfile.TemporaryDirectory() as work:
            print("ok", build.pack(fighter, make(fighter, os.path.join(work, "out"))))
