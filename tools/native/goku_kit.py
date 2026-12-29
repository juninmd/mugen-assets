"""One set of moves for every Goku of the same author: puts the layer of Goku_SSJ4 (kits/goku.toml) on a converted fighter."""
import copy
import json
import os
import re
import tomllib
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OVERLAYS = os.path.join(ROOT, "tools", "overlays")
BODY = 200
SOUND = re.compile(r"(?im)^\s*value\s*=\s*S(\d+)\s*,\s*(\d+)")
STATE = r"(?ims)^\[Statedef {number}\][^\n]*\n.*?(?=^\[Statedef |\Z)"
GLOW = re.compile(r"(?i)(^add\s*=\s*)200,0,0", re.M)
INSTINCT = "goku_ui_instinct.cns"
LEAN = {"4300": ((5010, 21, 5), (5000, 11, -1)), "4301": ((5000, 0, 5), (5000, 11, -1))}


def read(name):
    with open(os.path.join(HERE, "kits", f"{name}.toml"), "rb") as fh:
        return tomllib.load(fh)


def overlay(name):
    with open(os.path.join(OVERLAYS, name), encoding="utf-8") as fh:
        return fh.read()


def layer(kit):
    return json.loads(overlay(kit["layer"]))


def scripts(kit, own=()):
    """Scripts of the kit in the order of its source, then the ones only this fighter has."""
    names = [n for n in layer(kit)["scripts"]["cns"] if n not in kit["without"]]
    return [overlay(n) for n in [*kit["also"], *names, *own]]


def commands(kit):
    return [c for c in layer(kit)["scripts"]["commands"] if c["name"] not in kit["without_commands"]]


def body(constants, scale):
    """The author's sizes grown with the drawings, the way Goku_SSJ4 carries them."""
    out = {"size.xscale": scale, "size.yscale": scale}
    for name, axes in (("height", 1), ("ground.back", 1), ("ground.front", 1), ("air.back", 1), ("air.front", 1), ("head.pos", 2), ("mid.pos", 2)):
        numbers = constants[f"size.{name}"]
        for axis, number in zip(("",) if axes == 1 else (".x", ".y"), numbers):
            out[f"size.{name}{axis}"] = round(number * scale, 2)
    return out


def statedef(text, number):
    found = re.search(STATE.format(number=number), text.replace("\r\n", "\n"))
    return found and found.group(0)


def author_texts(mugen):
    return [mugen["cns"], *mugen["st"], mugen["cmd"]]


class Graft:
    """Moves actions, pictures and sounds from the pack of the donor to a converted fighter."""

    def __init__(self, kit, name, spec, folder, doc, donor):
        self.spec = spec
        self.kit, self.name, self.sprites, self.doc, self.zip = kit, name, os.path.join(folder, "sprites"), doc, donor
        self.root = f"{kit['donor']}_UMF/"
        self.donor = json.loads(donor.read(f"{self.root}{kit['donor'].lower()}_umf.json"))
        self.theirs = json.loads(donor.read(f"{self.root}sprites/meta.json"))
        with open(os.path.join(self.sprites, "meta.json"), encoding="utf-8") as fh:
            self.meta = json.load(fh)
        self.pictures = {(s["g"], s["i"]): s for s in self.meta["sff"]["sprites"]}
        self.offered = {(s["g"], s["i"]): s for s in self.theirs["sff"]["sprites"]}
        self.palettes = {}
        self.poses = next(p for p in kit["poses"] if name in p["fighters"])

    def copy(self, source, target):
        with open(os.path.join(self.sprites, target), "wb") as fh:
            fh.write(self.zip.read(f"{self.root}sprites/{source}"))

    def palette(self, number):
        if number not in self.palettes:
            entries = self.meta["sff"]["palettes"]
            self.palettes[number] = len(entries)
            self.copy(f"sffpal_{number}.png", f"sffpal_{len(entries)}.png")
            entries.append(self.theirs["sff"]["palettes"][number])
        return self.palettes[number]

    def picture(self, group, index):
        if (group, index) in self.pictures:
            return
        sprite = self.offered[group, index]
        if group == BODY or sprite["pal"] == self.offered[0, 0]["pal"]:
            raise ValueError(f"{self.name} has no drawing {group},{index}")
        self.copy(sprite["file"], sprite["file"])
        sprite = {**sprite, "pal": self.palette(sprite["pal"])}
        self.meta["sff"]["sprites"].append(sprite)
        self.pictures[group, index] = sprite
        self.added("sprites", [group, index])

    def added(self, kind, value):
        known = self.doc["mugen"].setdefault("added", {}).setdefault(kind, [])
        if value not in known:
            known.append(value)

    def frame(self, frame):
        group, index = frame["g"], frame["i"]
        group = self.kit["stand_in"].get(str(group), group)
        if group == BODY:
            index = self.poses["same"][str(index)]
        if group >= 0:
            self.picture(group, index)
        return {**frame, "g": group, "i": index}

    def actions(self):
        mine = self.doc["mugen"]["anims"]
        gone = set(self.kit["retired_groups"])
        for number in [n for n, a in mine.items() if any(f["g"] in gone for f in a["frames"])]:
            del mine[number]
        own = {str(n) for n in [*layer(self.kit)["mugenAnims"], *self.kit["anims"]]} - {str(n) for n in self.kit["without_anims"]}
        for number in sorted(own, key=int):
            action = copy.deepcopy(self.donor["mugen"]["anims"][number])
            raised = self.poses.get("arms_up", {}).get(number)
            if raised:
                action["frames"] = [{**action["frames"][0], "g": BODY, "i": i, "t": t} for i, t in raised]
            else:
                action["frames"] = [self.frame(f) for f in action["frames"]]
            mine[number] = action
            self.added("anims", int(number))

    def lean(self):
        """Ultra Instinct: the drawings of a body pushed back show a body that gets out of the way."""
        box = self.donor["mugen"]["anims"]["3500"]["frames"][0]
        for number, frames in LEAN.items():
            self.doc["mugen"]["anims"][number] = {"frames": [{**box, "g": g, "i": i, "t": t} for g, i, t in frames]}
            self.added("anims", int(number))

    def drop_retired(self):
        gone = set(self.kit["retired_groups"])
        kept = [s for s in self.meta["sff"]["sprites"] if s["g"] not in gone]
        files = {s.get("file") for s in kept}
        for sprite in self.meta["sff"]["sprites"]:
            if sprite["g"] in gone and sprite.get("file") and sprite["file"] not in files:
                files.add(sprite["file"])
                os.remove(os.path.join(self.sprites, sprite["file"]))
        self.meta["sff"]["sprites"] = kept

    def rules(self):
        """Commands, routes and decisions of the donor: the author wrote the same ones for every Goku, each with its own list of moves."""
        mugen, source = self.doc["mugen"], self.donor["mugen"]
        for key in ("cmd", "names", "retired"):
            mugen[key] = copy.deepcopy(source[key])
        theirs = "\n".join(t["text"].replace("\r\n", "\n") for t in author_texts(source))
        power = self.spec.get("power", {})
        mugen["names"][self.kit["power"]] = power.get("name", source["names"][self.kit["power"]])
        if "glow" in power:
            for text in author_texts(mugen):
                text["text"] = GLOW.sub(lambda m: m[1] + ",".join(map(str, power["glow"])), text["text"])
        thinking = statedef(theirs, self.kit["decisions"])
        for text in [t for t in author_texts(mugen) if statedef(t["text"], self.kit["decisions"])]:
            text["text"] = text["text"].replace("\r\n", "\n").replace(statedef(text["text"], self.kit["decisions"]), thinking)
        return [statedef(theirs, n) for n in self.kit["states"]]

    def voices(self, texts):
        have = {tuple(s) for s in self.meta["sounds"]}
        for group, index in sorted({(int(g), int(i)) for t in texts for g, i in SOUND.findall(t)} - have):
            if [group, index] in self.theirs["sounds"]:
                self.copy(f"snd_{group}_{index}.ogg", f"snd_{group}_{index}.ogg")
                self.meta["sounds"].append([group, index])
        self.meta["sounds"].sort()

    def write(self):
        with open(os.path.join(self.sprites, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(self.meta, fh, separators=(",", ":"))


def graft(name, spec, folder, path):
    kit = read(spec["kit"])
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    with zipfile.ZipFile(os.path.join(ROOT, "umf", f"{kit['donor']}_UMF.zip")) as donor:
        job = Graft(kit, name, spec, folder, doc, donor)
        job.actions()
        if INSTINCT in spec.get("overlays", ()):
            job.lean()
        job.drop_retired()
        texts = [*job.rules(), *scripts(kit, spec.get("overlays", ()))]
        job.voices(texts)
        job.write()
    doc["scripts"] = {"override": True, "cns": [*texts, *doc["scripts"]["cns"]], "commands": commands(kit)}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False)
