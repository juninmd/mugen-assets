"""Fighters who keep only the moves of their author: exact conversion + exact/<Name>.toml (size, words, transformations).

Usage: python tools/native/exact.py [Name ...]   (needs MUGEN2UMF, ffmpeg and oxipng, like build.py)
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import build  # noqa: E402
from bundle import LEXICON, constants, paced, profile, read_toml, speech, three  # noqa: E402
from pictures import squeeze  # noqa: E402
from readme import parity_line  # noqa: E402
from sounds import compress  # noqa: E402
from story import AURAS, COUNTS, EMBLEMS, LINE, MOTIVE, bonds, rivals, three_problem  # noqa: E402

EXACT = os.path.join(HERE, "exact")
BIO = 260
FORM = {"cost": 1000, "attack": 1.3, "defense": 1.2}
LINKS = ("character", "characterForm")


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


def forms(spec):
    return [{**FORM, "id": f["id"], "name": f["name"], "awakening": look(f), **{k: f[k] for k in LINKS if k in f}} for f in spec.get("forms", [])]


def layer(spec, base, rivalries):
    first = {key: spec["lines"][at][0][0] for key, at in (("intro", "intro"), ("taunt", "taunt"), ("winQuote", "win"))}
    script = spec.get("script", {}).get("text")
    return {"name": spec["name"], "series": spec["series"], "color": spec["color"], "description": spec["bio"][0], **first,
            "author": f"{spec['credit']} (M.U.G.E.N); UMF conversion", "profile": {**profile(spec), "motive": three(spec["motive"])},
            "element": spec["element"], "awakening": look(spec), "passives": LEXICON["passive"][spec["passive"]],
            "mugenScale": spec["scale"], "mugenConstants": paced(constants(base["mugen"]["cns"]["text"]), spec["scale"]),
            "speech": speech({"forms": [], **spec}), "rivals": rivalries,
            **({"form": spec["form"], "abilities": {"forms": forms(spec)}} if "forms" in spec else {}),
            **({"scripts": {"cns": ["[Statedef -2]\n" + script]}} if script else {})}


def readme(name, spec, folder):
    data, moves = parity_line(folder)
    return "\n".join([
        f"{spec['name']} UMF", "", f"Original M.U.G.E.N character by {spec['credit']} ({name}).",
        "Art, animations, sounds and moves belong to their authors; personal, non-commercial use.", "",
        f"umf/2 fighter for ultimate-mugen, converted with tools/mugen2umf (exact mode): data sections identical {data}, original moves identical {moves}",
        "before the size change (parity.md). The sounds were re-encoded from WAV to Ogg Vorbis after that check.",
        "The texts the authors shipped are in author/. No move was added.", "",
        f"Size on screen: x{spec['scale']:g} of the original, every distance and effect scaled together.", "",
        f"Rebuild: python tools/native/exact.py {name}   (spec: tools/native/exact/{name}.toml)", ""])


def make(name, out):
    spec = spec_of(name)
    with tempfile.TemporaryDirectory() as tmp:
        plain = os.path.join(tmp, "plain")
        build.convert(name, plain, spec["name"])
        with open(os.path.join(plain, f"{name.lower()}_umf.json"), encoding="utf-8") as fh:
            base = json.load(fh)
        extra = os.path.join(tmp, "extra.json")
        with open(extra, "w", encoding="utf-8") as fh:
            json.dump(layer(spec, base, rivals(name, bonds())), fh, ensure_ascii=False)
        build.convert(name, out, spec["name"], extra)
    path = os.path.join(out, f"{name.lower()}_umf.json")
    with open(path, "rb") as fh:
        clean = build.without_addresses(fh.read())
    json.loads(clean)
    with open(path, "wb") as fh:
        fh.write(clean)
    compress(os.path.join(out, "sprites"))
    with open(os.path.join(out, "README.txt"), "w", encoding="utf-8") as fh:
        fh.write(readme(name, spec, out))
    build.author_notes(name, out)
    squeeze(os.path.join(out, "sprites"))
    return out


if __name__ == "__main__":
    chosen = sys.argv[1:] or names()
    if wrong := [p for n in chosen for p in problems(n)]:
        sys.exit("\n".join(wrong))
    for fighter in chosen:
        with tempfile.TemporaryDirectory() as work:
            print("ok", build.pack(fighter, make(fighter, os.path.join(work, "out"))))
