"""README.txt of a converted fighter: who made the original and what the conversion added."""
import json
import os
import re

KINDS = {"special": "special", "super": "1 bar", "ult": "3 bars"}


def parity_line(folder):
    with open(os.path.join(folder, "parity.md"), encoding="utf-8") as fh:
        found = re.search(r"data sections identical (\S+) \| moves identical (\S+?)\*", fh.read())
    return found.groups() if found else ("?", "?")


def readme(name, spec, folder):
    with open(next(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".json") and f not in ("routes.json",)), encoding="utf-8") as fh:
        fighter = json.load(fh)
    data, moves = parity_line(folder)
    added = []
    for m in reversed(fighter["moves"]):
        bar = "3 bars" if m["id"].startswith("ult_") else "1 bar" if m["kind"] == "super" else "1 bar" if m.get("cost") else "special"
        added.append(f"- {m['name']} ({m['input'].replace('~', '')}): {bar}")
    lines = [f"{spec['name']} UMF", "", f"Original M.U.G.E.N character by {spec['credit']} ({spec.get('from', name)}).",
             *(["The colors of hair, eyes, auras and portraits were changed for this transformation (tools/native/repaint.py); the drawings are the author's."] if "paint" in spec else []),
             "Art, animations, sounds and original moves belong to their authors; personal, non-commercial use.", "",
             f"umf/2 fighter for ultimate-mugen, converted with tools/mugen2umf (exact mode): data sections identical {data}, original moves identical {moves}",
             "before the size change (parity.md). The sounds were re-encoded from WAV to Ogg Vorbis after that check.",
             "The texts the authors shipped are in author/. The untouched original is in the history of the repository.", "", f"Size on screen: x{spec['scale']:g} of the original, every distance and effect scaled together.", "",
             "New moves, made with the character's own frames and engine-drawn effects:", *added, "",
             f"Rebuild: python tools/native/build.py {name}   (spec: tools/native/specs/{name}.toml)", ""]
    return "\n".join(lines)
