"""Add hand-written moves, animations and colours (moves/<name>.json) to a fighter whose drawings are ready."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frame(text):
    """`pose*ticks`, with `!` for the frame that hits (`!footF` names the limb) and `@y` to lift the drawing."""
    if not isinstance(text, str):
        return copy.deepcopy(text)
    text, struck, limb = text.partition("!")
    text, _, lift = text.partition("@")
    pose, ticks = text.rsplit("*", 1)
    out = {"pose": pose, "ticks": int(ticks)}
    if struck:
        out["hit"] = {"part": limb or "weapon"}
    if lift:
        out["offset"] = [0, -float(lift)]
    return out


def merge(old, new):
    """Dictionaries merge key by key, a null takes the key out and anything else is replaced."""
    for k, v in new.items():
        if v is None:
            old.pop(k, None)
        elif isinstance(v, dict) and isinstance(old.get(k), dict):
            merge(old[k], v)
        else:
            old[k] = copy.deepcopy(v)
    return old


def moves(mine, wanted):
    known = {m["id"]: m for m in mine}
    for m in wanted:
        if m["id"] in known:
            known[m["id"]] |= {k: copy.deepcopy(v) for k, v in m.items() if v is not None}
            for k in [k for k, v in m.items() if v is None]:
                known[m["id"]].pop(k, None)
        else:
            mine.append(copy.deepcopy(m))


def drop(doc, ids):
    """Remove moves by id from the fighter and its forms before adding the new ones."""
    gone = set(ids)
    if not gone:
        return
    doc["moves"] = [m for m in doc.get("moves", []) if m.get("id") not in gone]
    for form in doc.get("abilities", {}).get("forms", []):
        form["moves"] = [m for m in form.get("moves", []) if m.get("id") not in gone]


def extend(doc, name):
    path = HERE / "moves" / f"{name}.json"
    if not path.exists():
        return
    kit = json.loads(path.read_text(encoding="utf-8"))
    drop(doc, kit.get("remove", []))
    for a, spec in kit.get("anims", {}).items():
        spec = spec if isinstance(spec, dict) else {"frames": spec}
        doc["anims"][a] = {**spec, "frames": [frame(f) for f in spec["frames"]]}
    moves(doc["moves"], kit.get("moves", []))
    forms = {f["id"]: f for f in doc["abilities"].get("forms", [])}
    for key, change in kit.get("forms", {}).items():
        change = dict(change)
        moves(forms[key].setdefault("moves", []), change.pop("moves", []))
        merge(forms[key], change)
    merge(doc, kit.get("top", {}))


def lift(doc, name):
    """The engine moves the drawing of a lifted frame and not its boxes, so the boxes are moved here."""
    path = HERE / "moves" / f"{name}.json"
    if not path.exists():
        return
    for a in json.loads(path.read_text(encoding="utf-8")).get("anims", {}):
        for f in doc["anims"][a]["frames"]:
            up = f.get("offset", [0, 0])[1]
            if up and isinstance(f.get("hurt"), list):
                f["hurt"] = [[x0, round(y0 + up, 1), x1, round(y1 + up, 1)] for x0, y0, x1, y1 in f["hurt"]]
            if up and f.get("hit"):
                x0, y0, x1, y1 = f["hit"]["box"]
                f["hit"]["box"] = [x0, round(y0 + up, 1), x1, round(y1 + up, 1)]
