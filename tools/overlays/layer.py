"""Lay a native kit over a converted fighter: python tools/overlays/layer.py goku_ssj4_vision

Reads <name>_extra.json next to this file and writes scripts, commands, animations, palettes and borrowed art into
umf/<pack>/. Running it twice gives the same pack. Unlike `mugen2umf convert --extra`, it needs no M.U.G.E.N zip.
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
UMF = HERE.parent.parent / "umf"
BODY_SCALE = "Helper(999999),Fvar(16)"
ACT_COLORS = 256


def split_states(text):
    parts = re.split(r"(?m)^(?=\[Statedef )", text)
    return {int(re.match(r"\[Statedef (-?\d+)", part)[1]): part for part in parts if part.startswith("[Statedef ")}


def script(entry, scale, folder=HERE):
    if isinstance(entry, str):
        return (folder / entry).read_text(encoding="utf-8")
    states = split_states((folder / entry["from"]).read_text(encoding="utf-8"))
    text = "\n".join(states[number].rstrip() + "\n" for number in entry["states"])
    for old, new in entry.get("replace", []):
        if old not in text:
            raise ValueError(f"{entry['from']}: nothing to replace: {old}")
        text = text.replace(old, new)
    return text.replace(BODY_SCALE, str(scale))


def recolored(act, colors):
    act = bytearray(act)
    for index, color in colors.items():
        at = 3 * (ACT_COLORS - 1 - int(index))
        act[at:at + 3] = bytes.fromhex(color.lstrip("#"))
    return bytes(act)


def frames(rows):
    out = []
    for group, image, ticks, *boxes in rows:
        frame = {"g": group, "i": image, "t": ticks}
        frame.update(boxes[0] if boxes else {})
        out.append(frame)
    return out


class Pack:
    def __init__(self, folder):
        self.sprites = folder / "sprites"
        self.document = next(folder.glob("*_umf.json"))
        self.json = json.loads(self.document.read_text(encoding="utf-8"))
        self.meta = json.loads((self.sprites / "meta.json").read_text(encoding="utf-8"))

    def save(self):
        text = json.dumps(self.json, indent=2, sort_keys=True, ensure_ascii=False)
        self.document.write_text(text, encoding="utf-8", newline="\n")
        text = json.dumps(self.meta, separators=(",", ":"))
        (self.sprites / "meta.json").write_text(text, encoding="utf-8", newline="\n")


def borrow_sprites(pack, donor, groups):
    art, source = pack.meta["sff"], donor.meta["sff"]
    own = {(s["g"], s["i"]): s for s in art["sprites"]}
    slots = {tuple(key): number for number, key in enumerate(art["palettes"])}
    added = []
    for sprite in source["sprites"]:
        images = groups.get(str(sprite["g"]))
        if images is None or (images and sprite["i"] not in images):
            continue
        key = tuple(source["palettes"][sprite["pal"]])
        if key not in slots:
            slots[key] = len(art["palettes"])
            art["palettes"].append(list(key))
        shutil.copyfile(donor.sprites / f"sffpal_{sprite['pal']}.png", pack.sprites / f"sffpal_{slots[key]}.png")
        shutil.copyfile(donor.sprites / sprite["file"], pack.sprites / sprite["file"])
        copy = {**sprite, "pal": slots[key]}
        place = own.get((sprite["g"], sprite["i"]))
        if place is None:
            art["sprites"].append(copy)
        else:
            place.update(copy)
        added.append([sprite["g"], sprite["i"]])
    return added


def borrow_sounds(pack, donor, sounds):
    for group, index in sounds:
        file = next(donor.sprites.glob(f"snd_{group}_{index}.*"))
        shutil.copyfile(file, pack.sprites / file.name)
        if [group, index] not in pack.meta["sounds"]:
            pack.meta["sounds"].append([group, index])


def borrowed_anims(donor, wanted):
    out = {}
    for number, change in wanted.items():
        change = change or {}
        anim = json.loads(json.dumps(donor.json["mugen"]["anims"][change.get("from", number)]))
        if "images" in change:
            anim["frames"] = [{**f, "t": change["ticks"]} for f in anim["frames"] if f["i"] in change["images"]]
        out[number] = anim
    return out


def apply(name, umf=UMF):
    spec = json.loads((HERE / f"{name}_extra.json").read_text(encoding="utf-8"))
    pack, donor = Pack(umf / spec["pack"]), Pack(umf / spec["donor"])
    mugen = pack.json["mugen"]
    pack.json["scripts"] = {
        "override": True,
        "commands": spec["commands"],
        "cns": [script(entry, spec["bodyScale"]) for entry in spec["cns"]],
    }
    for move in pack.json["moves"]:
        move["input"] = spec["moveInputs"].get(move["name"], move["input"])
    pack.json["description"] = spec["description"]
    if "charge" in spec:
        pack.json["abilities"]["charge"] = spec["charge"]
    mugen["retired"] = spec["retired"]
    mugen["constants"] = {**mugen.get("constants", {}), **spec["constants"]}
    for number, ticks in spec["ticks"].items():
        for frame, t in zip(mugen["anims"][number]["frames"], ticks, strict=True):
            frame["t"] = t
    new = borrowed_anims(donor, spec["borrow"]["anims"])
    for number, anim in spec["anims"].items():
        new[number] = {**anim, "frames": frames(anim["frames"])}
    mugen["anims"].update(new)
    sprites = borrow_sprites(pack, donor, spec["borrow"]["sprites"])
    borrow_sounds(pack, donor, spec["borrow"]["sounds"])
    for number, palette in spec["palettes"].items():
        act = (pack.sprites / f"pal{palette['from']}.act").read_bytes()
        (pack.sprites / f"pal{number}.act").write_bytes(recolored(act, palette["colors"]))
        if int(number) not in pack.meta["acts"]:
            pack.meta["acts"].append(int(number))
    mugen["added"] = {
        "anims": sorted(int(number) for number in new),
        "palettes": sorted(int(number) for number in spec["palettes"]),
        "sprites": sorted(sprites),
    }
    pack.save()
    return pack


if __name__ == "__main__":
    for fighter in sys.argv[1:]:
        print(apply(fighter).document)
