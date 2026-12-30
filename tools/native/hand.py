"""Gives a fighter whose layer was written by hand (hand/<Name>.toml) the same story as the others: forms, combo, one more special, lines and relations.

Usage: python tools/native/hand.py [Name ...]   (needs MUGEN2UMF, ffmpeg and oxipng, like build.py)
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import balance  # noqa: E402
import build  # noqa: E402
from bundle import awakened_forms, cancels, commands, constants, read_toml, signature_combo, speech, three  # noqa: E402
from effects import Effects  # noqa: E402
from inputs import assign  # noqa: E402
from moves import Moves  # noqa: E402
from pack_umf import build as zip_folder  # noqa: E402
from pictures import squeeze  # noqa: E402
from poses import Poses  # noqa: E402
from sounds import add_bank, compress  # noqa: E402
from story import bonds, load, rivals  # noqa: E402

HAND = os.path.join(HERE, "hand")


def kit_for(spec, folder, mugen):
    with open(os.path.join(folder, "sprites", "meta.json")) as fh:
        sprites = json.load(fh)["sff"]["sprites"]
    poses = Poses(os.path.join(folder, "sprites"), mugen["anims"], sprites, spec["height"] / spec["scale"])
    fall = max(0.6, constants(mugen["cns"]["text"]).get("movement.yaccel", [0.44])[0] / 0.44)
    return Moves(poses, Effects(spec["element"], spec["color"], 1, False), spec["scale"], spec["attack"], fall)


def told(name, spec, layer, folder, mugen):
    """The hand-written layer, untouched, with the story added after it."""
    story = load(name)
    kit = kit_for(spec, folder, mugen)
    original = [*commands(mugen["cmd"]["text"]), *(c["input"] for c in layer["scripts"]["commands"]),
                *(m["input"] for m in [*layer["moves"], *layer.get("mugenRoutes", [])] if "input" in m)]
    extra = kit.build(story["extra"], "special")
    extra["input"] = assign([extra["id"]], [], [], original)[extra["id"]]
    forms, since, unlocked = awakened_forms(kit, story, original, [extra["input"]], name)
    built = [extra, *signature_combo(kit, kit.poses, spec, original)]
    script = [layer["scripts"]["cns"]] if isinstance(layer["scripts"]["cns"], str) else layer["scripts"]["cns"]
    script = [*script, cancels([*built, *unlocked], since)] + (["[Statedef -2]\n\n" + "\n".join(kit.script)] if kit.script else [])
    lines = {key: story["lines"][at][0][0] for key, at in (("intro", "intro"), ("taunt", "taunt"), ("winQuote", "win"))}
    return {**layer, **lines, "form": spec["form"], "profile": {**layer["profile"], "motive": three(story["motive"])}, "mugenAnims": kit.poses.made,
            "anims": {**layer.get("anims", {}), **kit.fx.anims}, "moves": [*layer["moves"], *built], "scripts": {**layer["scripts"], "cns": script},
            "abilities": {"forms": forms}, "speech": speech(story), "rivals": rivals(name, bonds())}


def make(name, out):
    spec = read_toml(os.path.join(HAND, f"{name}.toml"))
    with open(os.path.join(build.ROOT, spec["layer"]), encoding="utf-8") as fh:
        layer = json.load(fh)
    with tempfile.TemporaryDirectory() as tmp:
        plain = os.path.join(tmp, "plain")
        build.convert(name, plain, spec["name"], fighter=spec["id"])
        with open(os.path.join(plain, f"{spec['id']}.json"), encoding="utf-8") as fh:
            mugen = json.load(fh)["mugen"]
        merged = os.path.join(tmp, "extra.json")
        with open(merged, "w", encoding="utf-8") as fh:
            json.dump(told(name, spec, layer, plain, mugen), fh, ensure_ascii=False)
        build.convert(name, out, spec["name"], merged, fighter=spec["id"])
    balance.apply_folder(out, name)
    compress(os.path.join(out, "sprites"))
    add_bank(os.path.join(out, "sprites"), os.path.join(build.ROOT, "umf", build.LEXICON["bank"][spec["element"]] + ".zip"))
    squeeze(os.path.join(out, "sprites"))
    for dropped in build.DROPPED:
        if os.path.exists(os.path.join(out, dropped)):
            os.remove(os.path.join(out, dropped))
    return out


if __name__ == "__main__":
    for fighter in sys.argv[1:] or sorted(f[:-5] for f in os.listdir(HAND)):
        make(fighter, os.path.join(build.ROOT, "umf", f"{fighter}_UMF"))
        print("ok", zip_folder(f"{fighter}_UMF"))
