"""Story of a fighter whose moves were made elsewhere (words/<Name>.toml): profile, lines, relations and transformations, with no change to a move.

Usage: python tools/native/words.py [Name ...]   (no game binary needed; also refreshes the relations inside the packs it knows)
"""
import json
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from bundle import profile, speech  # noqa: E402
from pack_umf import build as zip_folder  # noqa: E402
from story import AURAS, COUNTS, EMBLEMS, LINE, MOTIVE, bonds, links, load, pack_id, read, rivals, three_problem  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
WORDS = os.path.join(HERE, "words")
BIO = 260
FORM = {"cost": 1000, "attack": 1.3, "defense": 1.2}


def names():
    return sorted(f[:-5] for f in os.listdir(WORDS) if f.endswith(".toml"))


def problems(name):
    told = read(os.path.join(WORDS, f"{name}.toml"))
    out = [three_problem(told[key], limit) for key, limit in (("title", LINE), ("bio", BIO), ("motive", MOTIVE))]
    out.append(None if 2 <= len(told["forms"]) <= 3 else "needs two or three forms")
    for form in told["forms"]:
        out.append(three_problem(form["line"], LINE))
        if "name" in form:
            out.append(None if form["element"] in AURAS and form["emblem"] in EMBLEMS else f"look of {form['name']}")
    for kind, count in COUNTS.items():
        lines = told["lines"][kind]
        out.append(None if len(lines) == count else f"{kind} needs {count} lines")
        out += [three_problem(line, LINE) for line in lines]
    return [f"{name}: {p}" for p in out if p]


def forms(name, told, layer):
    """The transformations the pack has, in its order; one written with a name in the words file is new."""
    have = {f["id"]: f for f in layer.get("abilities", {}).get("forms", [])}
    if stray := [i for i in have if i not in [f["id"] for f in told["forms"]]]:
        raise ValueError(f"{name} has no line for the form {stray[0]}")
    return [{**FORM, "id": f["id"], "name": f["name"], "awakening": {k: f[k] for k in ("accent", "color", "element", "emblem")}} if "name" in f
            else have[f["id"]] for f in told["forms"]]


def tell(name, layer, found):
    told = read(os.path.join(WORDS, f"{name}.toml"))
    first = {key: told["lines"][at][0][0] for key, at in (("intro", "intro"), ("taunt", "taunt"), ("winQuote", "win"))}
    return {**layer, **first, "profile": {**profile(told), "motive": dict(zip(("en", "pt", "es"), told["motive"]))}, "speech": speech(told),
            "rivals": rivals(name, found), "abilities": {**layer.get("abilities", {}), "forms": forms(name, told, layer)}}


def write_folder(name, found):
    pack = f"{name}_UMF"
    path = os.path.join(ROOT, "umf", pack, f"{pack_id(name)}.json")
    with open(path, encoding="utf-8") as fh:
        layer = json.load(fh)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(tell(name, layer, found), indent=2, ensure_ascii=False, sort_keys=True))
    return zip_folder(pack)


def linked(name, layer):
    """The layer with the transformations into other fighters its story has today."""
    story = load(name) or {}
    forms = [f for f in layer.get("abilities", {}).get("forms", []) if "character" not in f]
    if not story.get("links") and forms == layer.get("abilities", {}).get("forms", []):
        return layer
    return {**layer, "abilities": {**layer["abilities"], "forms": [*forms, *links(story)]}, "speech": speech(story)}


def refresh_relations(name, found):
    """Puts the relations and links of today in a pack that is only a zip; every other byte of its files stays."""
    path = os.path.join(ROOT, "umf", f"{name}_UMF.zip")
    entry = f"{name}_UMF/{pack_id(name)}.json"
    with zipfile.ZipFile(path) as old:
        text = old.read(entry).decode()
        layer = json.loads(text)
        fresh = {**linked(name, layer), "rivals": rivals(name, found)}
        if layer == fresh:
            return False
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp.zip")
        os.close(fd)
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as new:
            for info in old.infolist():
                data = json.dumps(fresh, **style(text)).encode() if info.filename == entry else old.read(info)
                new.writestr(info, data)
    os.replace(tmp, path)
    return True


def style(text):
    layer = json.loads(text)
    for how in ({"indent": 2}, {"indent": 1}, {"separators": (",", ":")}, {}):
        for order in (True, False):
            if json.dumps(layer, ensure_ascii=False, sort_keys=order, **how) == text:
                return {"ensure_ascii": False, "sort_keys": order, **how}
    raise ValueError("unknown JSON style")


if __name__ == "__main__":
    chosen, found = sys.argv[1:] or names(), bonds()
    if wrong := [p for n in chosen for p in problems(n)]:
        sys.exit("\n".join(wrong))
    for fighter in chosen:
        print("ok", write_folder(fighter, found))
    for other in sorted({n for b in found for n in (b["a"], b["b"]) if {b["a"], b["b"]} & set(chosen)} - set(names())):
        print("relations", other, "updated" if refresh_relations(other, found) else "same")
