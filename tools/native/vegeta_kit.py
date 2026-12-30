"""One set of moves for every Vegeta of OverMind: puts the layer of Vegeta_SSJ4 (kits/vegeta.toml) on a converted fighter."""
import copy
import json
import os
import re
import tomllib
import zipfile
from collections import Counter

from goku_kit import Graft as BaseGraft

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXACT = os.path.join(HERE, "exact")
OVERLAYS = os.path.join(ROOT, "tools", "overlays")


def read(name):
    with open(os.path.join(HERE, "kits", f"{name}.toml"), "rb") as fh:
        return tomllib.load(fh)


def overlay(name):
    with open(os.path.join(OVERLAYS, name), encoding="utf-8") as fh:
        return fh.read()


def look(kit, name):
    return next(entry for entry in kit["looks"] if name in entry["fighters"])


def source_spec(kit):
    with open(os.path.join(EXACT, f"{kit['source']}.toml"), "rb") as fh:
        return tomllib.load(fh)


def layer(kit):
    remix = source_spec(kit)["remix"]
    return {"scripts": list(remix["scripts"]), "commands": copy.deepcopy(remix["commands"]), "names": dict(remix["names"]),
            "retired": list(remix["retired"]), "anims": dict(remix["anims"]), "crops": list(remix["crops"])}


def commands(kit, name=None):
    found = layer(kit)["commands"]
    if name is not None:
        shown = look(kit, name).get("final_display")
        for command in found:
            if command["name"] == "final_explosion" and shown:
                command["display"] = shown
    return found


def cmd_names(text):
    out = set()
    for block in re.split(r"(?im)^\s*\[Command\]\s*$", text)[1:]:
        found = re.search(r'(?im)^\s*name\s*=\s*"?([^"\r\n]+?)"?\s*$', block)
        if found:
            out.add(found.group(1).strip().lower())
    return out


def adapt_routes(text, ids):
    """The author's normal attacks of either look cancel into the kit, and the moves of this fighter are never stolen."""
    text = re.sub(r' && command != "m_vegeta_ssj4_[a-z0-9_]+"', "", text)
    text = text.replace("StateNo = [10200,10430]", "StateNo = [200,240] || StateNo = [10200,10430]")
    text = text.replace("StateNo = [10600,10630]", "StateNo = [600,630] || StateNo = [10600,10630]")
    guard = "".join(f' && command != "m_{move}"' for move in ids)
    if guard:
        text = re.sub(r'(?m)^triggerall = !IsHelper && command = "[a-z0-9_]+"[^\r\n]*$', lambda m: m.group(0).rstrip() + guard, text)
    return text


def old_ways_text(old):
    lines = ["; The scripts of the author's own CPU jump to these states without a command: each one leads to the ability that took its place."]
    for start in sorted(old, key=lambda value: int(value)):
        end = int(old[start])
        lines.append(f"[Statedef {start}]\ntype = S\nanim = {end}\n\n[State {start}, Old Way]\ntype = ChangeState\ntrigger1 = 1\nvalue = {end}\n")
    return "\n".join(lines)


def scripts(kit, name, ids=()):
    """Scripts of the kit in the order of its source, minus the ones this fighter does not play."""
    chosen = look(kit, name)
    out = []
    for script in layer(kit)["scripts"]:
        if script in chosen.get("without_scripts", ()):
            continue
        text = overlay(script)
        if script == "vegeta_ssj4_old_ways.cns" and "old" in chosen:
            text = old_ways_text(chosen["old"])
        elif script == "vegeta_ssj4_routes.cns":
            text = adapt_routes(text, ids)
        out.append(text)
    return out


def twin_cns(swaps):
    """Super Saiyan 4 look: the same action with the pictures the author drew for that form."""
    lines = ["[Statedef -2]"]
    for base, twin in swaps:
        lines.append(f"[State -2, kit look {base}]\ntype = ChangeAnim\ntriggerall = !IsHelper && Var(9) = 1\ntrigger1 = Anim = {base}\n"
                     f"value = {twin}\nelem = AnimElemNo(0)\nignorehitpause = 1\n")
    return "\n".join(lines)


class Graft(BaseGraft):
    """Moves, drawings, palettes and rules of the donor on an exact-converted Vegeta."""

    def __init__(self, kit, name, spec, folder, doc, donor):
        self.spec = spec
        self.kit, self.name, self.sprites, self.doc, self.zip = kit, name, os.path.join(folder, "sprites"), doc, donor
        self.look = look(kit, name)
        self.root = f"{kit['donor']}_UMF/"
        self.donor = json.loads(donor.read(f"{self.root}{kit['donor'].lower()}_umf.json"))
        self.theirs = json.loads(donor.read(f"{self.root}sprites/meta.json"))
        with open(os.path.join(self.sprites, "meta.json"), encoding="utf-8") as fh:
            self.meta = json.load(fh)
        self.pictures = {(s["g"], s["i"]): s for s in self.meta["sff"]["sprites"]}
        self.offered = {(s["g"], s["i"]): s for s in self.theirs["sff"]["sprites"]}
        self.used_files = {s["file"] for s in self.meta["sff"]["sprites"] if s.get("file")}
        self.target_pal = Counter(s["pal"] for s in self.meta["sff"]["sprites"]).most_common(1)[0][0]
        self.blank = set(kit.get("blank_groups", ()))
        self.copy_groups = set(kit.get("copy_groups", ()))
        self.stand_in = {tuple(int(x) for x in key.split(",")): tuple(value) for key, value in kit.get("stand_in", {}).items()}
        self.layer = layer(kit)
        self.swaps = []

    def copy_palettes(self):
        """The golden charge and the green full beam of the donor, on the palettes the kit scripts ask for."""
        for number in (9, 10):
            with open(os.path.join(self.sprites, f"pal{number}.act"), "wb") as fh:
                fh.write(self.zip.read(f"{self.root}sprites/pal{number}.act"))

    def ensure_picture(self, group, index):
        if (group, index) in self.pictures or group in self.blank:
            return
        if (group, index) not in self.offered:
            raise ValueError(f"{self.name}: the kit needs drawing {group},{index} and the donor has none")
        sprite = dict(self.offered[group, index])
        name = sprite["file"]
        if name in self.used_files:
            stem, ext = os.path.splitext(name)
            name = f"k{group}_{index}{ext}"
            while name in self.used_files:
                name = "_" + name
        with open(os.path.join(self.sprites, name), "wb") as fh:
            fh.write(self.zip.read(f"{self.root}sprites/{sprite['file']}"))
        sprite["file"] = name
        sprite["pal"] = self.target_pal
        self.used_files.add(name)
        self.meta["sff"]["sprites"].append(sprite)
        self.pictures[group, index] = sprite
        self.added("sprites", [group, index])

    def base_frame(self, frame):
        """The same pose in the drawings of the fighter's own look."""
        group, index = frame["g"], frame["i"]
        if group in self.blank:
            return copy.deepcopy(frame)
        if group in self.copy_groups:
            self.ensure_picture(group, index)
            return copy.deepcopy(frame)
        if group >= 10000:
            base = group - 10000
            if (base, index) in self.pictures:
                return {**copy.deepcopy(frame), "g": base, "i": index}
            found = self.stand_in.get((group, index))
            if not found:
                raise ValueError(f"{self.name}: no drawing of its own look for kit frame {group},{index}")
            if found not in self.pictures:
                raise ValueError(f"{self.name}: stand-in drawing {found} does not exist")
            return {**copy.deepcopy(frame), "g": found[0], "i": found[1]}
        self.ensure_picture(group, index)
        return copy.deepcopy(frame)

    def twin_frame(self, frame):
        group, index = frame["g"], frame["i"]
        if group not in self.blank:
            self.ensure_picture(group, index)
        return copy.deepcopy(frame)

    def needed_anims(self, texts):
        text = "\n".join(texts)
        found = {int(number) for number in re.findall(r"(?im)^\s*(?:anim|projanim)\s*=\s*(\d+)\s*$", text)}
        found |= {int(match.group(1)) for match in re.finditer(r"(?ims)^\s*type\s*=\s*ChangeAnim\b(?:(?!\[State).)*?^\s*value\s*=\s*(\d+)", text)}
        return sorted(number for number in found if number > 0)

    def actions(self, texts):
        mine = self.doc["mugen"]["anims"]
        donor_anims = self.donor["mugen"]["anims"]
        ids = [int(key) for key in self.layer["anims"]] + [int(crop["anim"]) for crop in self.layer["crops"]]
        offset = self.look.get("twin")
        for number in sorted(set(ids)):
            source = donor_anims[str(number)]
            own = copy.deepcopy(source)
            own["frames"] = [self.base_frame(frame) for frame in source["frames"]]
            mine[str(number)] = own
            self.added("anims", number)
            if offset:
                other = copy.deepcopy(source)
                other["frames"] = [self.twin_frame(frame) for frame in source["frames"]]
                if other["frames"] != own["frames"]:
                    twin = number + int(offset)
                    if str(twin) in mine:
                        raise ValueError(f"{self.name}: twin animation {twin} is already taken")
                    mine[str(twin)] = other
                    self.added("anims", twin)
                    self.swaps.append((number, twin))
        for number in self.needed_anims(texts):
            if str(number) in mine:
                continue
            if str(number) not in donor_anims:
                raise ValueError(f"{self.name}: the kit plays animation {number} and the donor has none")
            own = copy.deepcopy(donor_anims[str(number)])
            frames = [frame for frame in own["frames"] if frame["g"] in self.blank or (frame["g"], frame["i"]) in self.offered]
            own["frames"] = [self.base_frame(frame) for frame in frames]
            mine[str(number)] = own
            self.added("anims", number)

    def move_ids(self):
        found = [move["id"] for move in self.doc.get("moves", []) if move.get("id")]
        for form in self.doc.get("abilities", {}).get("forms", []):
            found += [move["id"] for move in form.get("moves", []) if move.get("id")]
        return sorted(set(found))

    def rules(self):
        mugen = self.doc["mugen"]
        present = cmd_names(mugen["cmd"]["text"])
        names = {key: value for key, value in self.layer["names"].items() if key.lower() in present}
        if names:
            mugen["names"] = {**mugen.get("names", {}), **names}
        retired = [name for name in self.layer["retired"] if name.lower() in present]
        if retired:
            mugen["retired"] = retired


def graft(name, spec, folder, path):
    kit = read(spec["kit"])
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    with zipfile.ZipFile(os.path.join(ROOT, "umf", f"{kit['donor']}_UMF.zip")) as donor:
        job = Graft(kit, name, spec, folder, doc, donor)
        job.copy_palettes()
        texts = scripts(kit, name, job.move_ids())
        job.actions(texts)
        if job.swaps:
            texts = [*texts, twin_cns(job.swaps)]
        job.rules()
        job.voices(texts)
        job.write()
    previous = doc.get("scripts") or {}
    doc["scripts"] = {"override": True, "cns": [*texts, *previous.get("cns", [])], "commands": commands(kit, name)}
    if previous.get("zss"):
        doc["scripts"]["zss"] = previous["zss"]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False)
