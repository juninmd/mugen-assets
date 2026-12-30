"""Story of a fighter whose moves were made elsewhere (words/<Name>.toml): profile, lines, relations and transformations, with no change to a move.

Usage: python tools/native/words.py [Name ...]   (no game binary needed; also refreshes the lines and relations inside the packs it knows)
       python tools/native/words.py --packs      (after editing stories/, exact/, ladders/ or bonds/: refreshes every hosted zip)
"""
import glob
import json
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from balance import apply_document  # noqa: E402
import balance_rules as R  # noqa: E402
from bundle import LEXICON, profile, speech  # noqa: E402
from ladder import links  # noqa: E402
from pack_umf import build as zip_folder  # noqa: E402
from painted import quiet  # noqa: E402
from story import AURAS, COUNTS, EMBLEMS, LINE, MOTIVE, bonds, pack_id, read, rivals, three_problem  # noqa: E402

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
    have = {f["id"]: f for f in layer.get("abilities", {}).get("forms", []) if "character" not in f}
    if stray := [i for i in have if i not in [f["id"] for f in told["forms"]]]:
        raise ValueError(f"{name} has no line for the form {stray[0]}")
    goku = name.startswith("Goku_")
    curve = None if goku else R.form_curve((R.LEVELS.get(name) or {}).get("level"), len(told["forms"]))
    out = []
    for index, f in enumerate(told["forms"]):
        if "name" in f:
            attack, defense = (f.get("attack", FORM["attack"]), f.get("defense", FORM["defense"])) if goku else curve[index]
            out.append({**FORM, "attack": attack, "defense": defense, "id": f["id"], "name": f["name"],
                        "awakening": {k: f[k] for k in ("accent", "color", "element", "emblem")}})
        else:
            out.append(have[f["id"]])
    return out + links(name, LEXICON["aura"])


def tell(name, layer, found):
    told = read(os.path.join(WORDS, f"{name}.toml"))
    first = {key: told["lines"][at][0][0] for key, at in (("intro", "intro"), ("taunt", "taunt"), ("winQuote", "win"))}
    return {**layer, **first, "profile": {**profile(told), "motive": dict(zip(("en", "pt", "es"), told["motive"]))}, "speech": speech(told, name),
            "rivals": rivals(name, found), "abilities": {**layer.get("abilities", {}), "forms": forms(name, told, layer)}}


def write_folder(name, found):
    pack = f"{name}_UMF"
    path = os.path.join(ROOT, "umf", pack, f"{pack_id(name)}.json")
    with open(path, encoding="utf-8") as fh:
        layer = json.load(fh)
    doc = quiet(name, tell(name, layer, found))
    apply_document(doc, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, indent=2, ensure_ascii=False, sort_keys=True))
    return zip_folder(pack)


def said(name, found):
    """What a pack says: relations always, its own lines when its story lives in stories/ or exact/."""
    out = {"rivals": rivals(name, found)}
    path = next((p for folder in ("stories", "exact") if os.path.exists(p := os.path.join(HERE, folder, f"{name}.toml"))), None)
    if path:
        told = {"forms": [], **read(path)}
        first = {key: told["lines"][at][0][0] for key, at in (("intro", "intro"), ("taunt", "taunt"), ("winQuote", "win"))}
        out |= {**first, "speech": speech(told, name)}
    return out if out["rivals"] else {key: value for key, value in out.items() if key != "rivals"}


def refreshed(name, layer, found):
    return quiet(name, {**layer, **said(name, found)})


def refresh_folder(name, found):
    path = os.path.join(ROOT, "umf", f"{name}_UMF", f"{pack_id(name)}.json")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    layer = json.loads(text)
    today = refreshed(name, layer, found)
    if today == layer:
        return False
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(today, **style(text)))
    zip_folder(f"{name}_UMF")
    return True


def refresh_pack(name, found):
    """Puts the lines and relations of today in a pack; every other byte of its files stays."""
    if os.path.isdir(os.path.join(ROOT, "umf", f"{name}_UMF")):
        return refresh_folder(name, found)
    path = os.path.join(ROOT, "umf", f"{name}_UMF.zip")
    entry = f"{name}_UMF/{pack_id(name)}.json"
    with zipfile.ZipFile(path) as old:
        text = old.read(entry).decode()
        layer = json.loads(text)
        today = refreshed(name, layer, found)
        if today == layer:
            return False
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp.zip")
        os.close(fd)
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as new:
            for info in old.infolist():
                data = json.dumps(today, **style(text)).encode() if info.filename == entry else old.read(info)
                new.writestr(info, data)
    os.replace(tmp, path)
    return True


def told_packs():
    """Hosted packs whose words live in stories/ or exact/."""
    names_told = (os.path.basename(p)[:-5] for folder in ("stories", "exact") for p in glob.glob(os.path.join(HERE, folder, "*.toml")))
    return sorted(n for n in names_told if os.path.exists(os.path.join(ROOT, "umf", f"{n}_UMF.zip")))


def style(text):
    layer = json.loads(text)
    for how in ({"indent": 2}, {"indent": 1}, {"separators": (",", ":")}, {}):
        for order in (True, False):
            if json.dumps(layer, ensure_ascii=False, sort_keys=order, **how) == text:
                return {"ensure_ascii": False, "sort_keys": order, **how}
    raise ValueError("unknown JSON style")


if __name__ == "__main__":
    asked, found = sys.argv[1:], bonds()
    chosen = names() if asked in ([], ["--packs"]) else [n for n in asked if n in names()]
    if wrong := [p for n in chosen for p in problems(n)]:
        sys.exit("\n".join(wrong))
    for fighter in chosen:
        print("ok", write_folder(fighter, found))
    known = {n for b in found for n in (b["a"], b["b"]) if {b["a"], b["b"]} & set(chosen)} - set(names())
    for other in told_packs() if asked == ["--packs"] else sorted(known | set(asked) - set(names())):
        print("lines", other, "updated" if refresh_pack(other, found) else "same")
