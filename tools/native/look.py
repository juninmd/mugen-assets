"""First color and select-screen pictures of a fighter who travels with those of another."""
import json
import os

from PIL import Image

PICTURES = {1: ("bust", (120, 140)), 0: ("face", (25, 25))}


def act_colors(path):
    """An .act lists its 256 colors from the last to the first."""
    with open(path, "rb") as fh:
        data = fh.read()[:768]
    return b"".join(data[k:k + 3] for k in range(765, -1, -3))


def drawn(path, colors):
    picture = Image.open(path)
    solid = Image.frombytes("L", picture.size, bytes(255 if index else 0 for index in picture.tobytes()))
    picture.putpalette(colors)
    full = picture.convert("RGBA")
    full.putalpha(solid)
    return full


def dress(sprites, spec):
    if spec.get("palette", 1) != 1:
        first, chosen = (os.path.join(sprites, f"pal{n}.act") for n in (1, spec["palette"]))
        os.rename(first, first + ".tmp")
        os.rename(chosen, first)
        os.rename(first + ".tmp", chosen)
    if "portrait" not in spec:
        return
    path = os.path.join(sprites, "meta.json")
    with open(path, encoding="utf-8") as fh:
        meta = json.load(fh)
    group, index = spec["portrait"]["sprite"]
    source = next(s for s in meta["sff"]["sprites"] if (s["g"], s["i"]) == (group, index) and s.get("file"))
    full = drawn(os.path.join(sprites, source["file"]), act_colors(os.path.join(sprites, "pal1.act")))
    for number, (part, size) in PICTURES.items():
        entry = next(s for s in meta["sff"]["sprites"] if (s["g"], s["i"]) == (9000, number) and s.get("file"))
        full.crop(spec["portrait"][part]).resize(size, Image.Resampling.BOX).save(os.path.join(sprites, entry["file"]), optimize=True)
        entry.update(size=list(size), axis=[0, 0], rgba=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, separators=(",", ":"))
