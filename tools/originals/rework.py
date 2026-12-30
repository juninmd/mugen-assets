"""Rebuild an original fighter from its packed zip and its recipe.

python tools/originals/rework.py Akio --from <folder with the untouched zips> [--loose <folder>] [--layout <umf2-migrate.mjs of ultimate-mugen>]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import derive
import recipe as recipes
import unify
from extend import extend, lift
from kit import Kit
from stamp import fingerprint
from sprites import Sheet

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import balance  # noqa: E402
UMF = HERE.parents[1] / "umf"
STAMP = (2026, 1, 1, 0, 0, 0)


def swap_forms(doc, name):
    """Replace the forms named in forms/<name>.json before anything else reads the fighter."""
    path = HERE / "forms" / f"{name}.json"
    if path.exists():
        swaps = json.loads(path.read_text(encoding="utf-8"))
        forms = doc["abilities"]["forms"]
        missing = swaps.keys() - {f["id"] for f in forms}
        if missing:
            raise SystemExit(f"{path.name}: no form {', '.join(sorted(missing))}")
        doc["abilities"]["forms"] = [swaps.get(f["id"], f) for f in forms]


def swap_kit(doc, name):
    """Apply kits/<name>.json: moves by id (null deletes a field), animations, form moves and helpers."""
    path = HERE / "kits" / f"{name}.json"
    if not path.exists():
        return
    kit = json.loads(path.read_text(encoding="utf-8"))
    known = {m["id"]: m for m in doc["moves"]}
    missing = set(kit["drop"]) - known.keys() | kit["forms"].keys() - {f["id"] for f in doc["abilities"]["forms"]}
    if missing:
        raise SystemExit(f"{path.name}: unknown {', '.join(sorted(missing))}")
    for change in kit["moves"]:
        move = known.setdefault(change["id"], {})
        move.update(change)
        for field in [k for k, v in move.items() if v is None]:
            del move[field]
    doc["moves"] = [m for m in known.values() if m["id"] not in kit["drop"]]
    for form in doc["abilities"]["forms"]:
        form["moves"] = kit["forms"].get(form["id"], form["moves"])
    for anim in kit["unused"]:
        doc["anims"].pop(anim, None)
    for anim, frames in kit["anims"].items():
        doc["anims"][anim] = {**{k: v for k, v in doc["anims"].get(anim, {}).items() if k != "frames"}, **frames}
    for helper, change in kit["helpers"].items():
        doc["helpers"][helper].update(change)


def add_extras(name, doc, sheet):
    """Load extra/<name>/*.png after tidy() so clean art stays intact. An extra never replaces a drawing of the old pack."""
    extra = HERE / "extra" / name
    if not extra.exists():
        return
    import numpy as np
    from sprites import read
    for path in sorted(extra.glob("*.png")):
        arr = read(path)
        stem = path.stem
        if stem in sheet.art:
            raise SystemExit(f"{name}: extra/{path.name} would replace a drawing other moves use, give it another name")
        sheet.art[stem] = arr
        base_at = dict(sheet.at["01_idle"])
        ys = np.where((arr[..., 3] > 0).sum(1) >= 3)[0]
        if ys.size:
            base_at["axisY"] = float(ys.max() + 1)
        sheet.at[stem] = base_at
    if "tauntPose" in sheet.art and "taunt" not in doc["anims"]:
        doc["anims"]["taunt"] = {"frames": ["tauntPose*24", "idle0*4"]}


def wire_dizzy(doc, sheet):
    """When a fighter has a custom dizzy0 sprite, sway dizzyL/dizzyR from it instead of hitLightRecoil."""
    if "dizzy0" not in sheet.art:
        return
    import motion
    from kit import loose
    src = sheet.art["dizzy0"]
    floor, unit = sheet.floor("dizzy0"), sheet.unit("dizzy0")
    sheet.add("dizzyL", motion.bend(src, floor, lean=-0.04, breathe=1.5, unit=unit), "dizzy0")
    sheet.add("dizzyR", motion.bend(src, floor, lean=0.04, breathe=1.5, unit=unit), "dizzy0")
    doc["anims"]["dizzy"] = {"frames": [loose(f) for f in ("dizzyL*10", "dizzy0*8", "dizzyR*10", "dizzy0*8")]}


def wire_oboro_fluid(doc, sheet):
    """Upgrade Oboro's reused combat and core cycles with hand-drawn extra sprites and motion in-betweens."""
    import motion
    from kit import loose, sprite
    anims = doc["anims"]

    def make(new, src, **kw):
        if src in sheet.art and new not in sheet.art:
            sheet.add(new, motion.bend(sheet.art[src], sheet.floor(src), unit=sheet.unit(src), **kw), src)

    def make_variants(stem):
        if stem not in sheet.art:
            return
        src = sheet.art[stem]
        floor, unit = sheet.floor(stem), sheet.unit(stem)
        for suffix, kw in (("_pre", {"lean": -0.035, "squash": 0.96}), ("_hold", {"lean": 0.02, "squash": 0.985}), ("_out", {"lean": -0.015, "squash": 0.99})):
            if stem + suffix not in sheet.art:
                sheet.add(stem + suffix, motion.bend(src, floor, unit=unit, **kw), stem)

    # Core fluid cycles (uses drawn extras when present, falls back to motion.bend)
    if "jumpDown0" in sheet.art and "jumpDown1" in sheet.art:
        anims["jumpDown"] = {"frames": [loose(f) for f in ("jumpDown0*4", "jumpDown1*4", "jumpDown*-1")]}
    if "taunt_in" in sheet.art and "taunt_out" in sheet.art and "tauntPose" in sheet.art:
        anims["taunt"] = {"frames": [loose(f) for f in ("taunt_in*6", "tauntPose*18", "taunt_out*8", "idle0*4")]}
    if "draw0" in sheet.art and "draw" in anims:
        anims["draw"] = {"frames": [loose("draw0*-1")]}
    if "win0" in sheet.art and "win1" in sheet.art and "win" in anims:
        make("win0_b", "win0", breathe=2.2, lean=0.008)
        make("win1_b", "win1", breathe=2.6, lean=0.006)
        anims["win"] = {"frames": [loose(f) for f in ("win0*10", "win0_b*10", "win1*12", "win1_b*12")]}
    if "lose" in sheet.art and "lose" in anims:
        make("lose_a", "lose", lean=-0.035, squash=0.98)
        make("lose_b", "lose", lean=0.025, squash=0.96)
        make("lose_c", "lose", lean=0.015, squash=0.94)
        anims["lose"] = {"frames": [loose(f) for f in ("lose_a*8", "lose_b*8", "lose*10", "lose_c*10", "lose*-1")]}
    if "intro0" in sheet.art and "intro1" in sheet.art and "intro" in anims:
        make("intro0_b", "intro0", breathe=2.5, lean=0.005)
        make("intro1_a", "intro1", lean=-0.025, squash=0.97)
        anims["intro"] = {"frames": [loose(f) for f in ("intro0*10", "intro0_b*10", "intro0*10", "intro1_a*6", "intro1*8", "idle1*5", "idle0*6")]}
    if "12_fall1" in sheet.art and "13_fall2" in sheet.art and "trip" in anims:
        make("trip_a", "12_fall1", lean=-0.06, squash=0.96)
        anims["trip"] = {"frames": [loose(f) for f in ("trip_a*3", "12_fall1*4", "13_fall2*-1")]}
    if "14_lie" in sheet.art and "lieDown" in anims:
        make("lie_a", "14_lie", squash=0.90, lean=0.015)
        make("lie_b", "14_lie", squash=0.96, lean=-0.01)
        anims["lieDown"] = {"frames": [loose(f) for f in ("lie_a*4", "lie_b*4", "14_lie*-1")]}
    if "13_fall2" in sheet.art and "bounce" in anims:
        make("bounce_s", "13_fall2", squash=0.88, lean=0.02)
        anims["bounce"] = {"frames": [loose(f) for f in ("bounce_s*3", "13_fall2*-1")]}

    # Replace reused combat poses while keeping exact frame counts and `at` indices
    remaps = [
        ("corvos", "corvos0", {"win0": "corvos0", "jab0": "corvos0_out"}),
        ("corvosEx", "corvos0", {"win0": "corvos0", "jab0": "corvos0_out"}),
        ("kageCounter", "counter0", {"guard_pre": "counter0_pre", "guard": "counter0", "crouchGuard": "counter0"}),
        ("espelhoStrike", "espelho0", {"guard_pre": "espelho0_pre", "guard": "espelho0"}),
        ("amaterasu", "amaterasu0", {"jab0_pre": "amaterasu0_pre", "jab0": "amaterasu0"}),
        ("amaterasuEx", "amaterasu0", {"jab0_pre": "amaterasu0_pre", "jab0": "amaterasu0"}),
        ("seize", "seize0", {"04_special": "seize0", "05_projectile": "seize0_hold"}),
        ("tsukuyomi", "tsukuyomi0", {"15_power0_pre": "tsukuyomi0_pre", "15_power0": "tsukuyomi0", "win0": "tsukuyomi0", "win1": "tsukuyomi0_out"}),
        ("super", "susanoo0", {"16_power1_pre": "susanoo0_pre", "16_power1": "susanoo0"}),
        ("kyoka", "kyoka0", {"16_power1_pre": "kyoka0_pre", "16_power1": "kyoka0"}),
        ("kyoka", "tsukuyomi0", {"guard": "tsukuyomi0"}),
    ]
    made = set()
    for aname, stem, mapping in remaps:
        if stem not in sheet.art or aname not in anims:
            continue
        if stem not in made:
            make_variants(stem)
            made.add(stem)
        for f in anims[aname]["frames"]:
            p = sprite(f)
            if p in mapping:
                f["pose"] = mapping[p]


def prepare(name, source):
    """Everything up to the final frame list; the drawings are ready and only numbers are missing."""
    scales = json.loads((HERE / "scales" / f"{name}.json").read_text())
    root = source / f"{name}_UMF"
    data = next(root.glob("*.json"))
    doc = json.loads(data.read_text(encoding="utf-8"))
    swap_forms(doc, name)
    swap_kit(doc, name)
    recipe = recipes.load(name, doc, {p.stem for p in (root / "sprites").glob("*.png")})
    sheet = Sheet(root / "sprites", recipe, scales)
    same = unify.twins(sheet.art)
    unify.share(recipe, same)
    derive.props(sheet, recipe, raw=True)
    sheet.clone()
    sheet.split()
    sheet.cut()
    sheet.drift()
    sheet.graft()
    sheet.prune()
    unify.clean(sheet, recipe)
    sheet.tidy()
    add_extras(name, doc, sheet)
    unify.apply(sheet, recipe)
    sheet.tint()
    derive.poses(sheet, recipe)
    sheet.ground()
    derive.props(sheet, recipe, raw=False)
    kit = Kit(doc, sheet, recipe)
    kit.rename()
    sheet.breed()
    wire_dizzy(doc, sheet)
    kit.grow()
    kit.renumber()
    kit.low_kicks()
    kit.patch()
    extend(doc, name)
    if name == "Oboro":
        wire_oboro_fluid(doc, sheet)
    return root, data, kit


def finish(kit, name):
    tunes = HERE / "tunes" / f"{name}.json"
    kit.tune(json.loads(tunes.read_text()) if tunes.exists() else {})
    kit.collide()
    lift(kit.d, name)
    kit.paint()
    kit.silence()
    kit.settle()
    balance.apply_document(kit.d, name)


def dump(doc, path):
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rebuild(name, source, target):
    root, data, kit = prepare(name, source)
    finish(kit, name)
    sheet, doc = kit.s, kit.d
    out = target / f"{name}_UMF"
    shutil.rmtree(out, ignore_errors=True)
    (out / "sprites").mkdir(parents=True)
    used = kit.used()
    frames = sheet.save(out / "sprites", used)
    shutil.copy(root / "sprites" / "portrait.png", out / "sprites")
    voices = {tuple(s["snd"]) for m in kit.moves() for s in m.get("sounds", []) if not s.get("fight")}
    kept = [p for p in sorted((root / "sprites").glob("snd_*")) if tuple(map(int, p.stem.split("_")[1:])) in voices]
    for p in kept:
        shutil.copy(p, out / "sprites")
    meta = {k: v for k, v in sheet.meta.items() if k not in ("frames", "sounds")}
    meta["frames"] = frames
    meta["sounds"] = [list(map(int, p.stem.split("_")[1:])) for p in kept]
    (out / "sprites" / "meta.json").write_text(json.dumps(meta, separators=(",", ":")))
    dump(doc, out / data.name)
    readme = (root / "README.txt").read_text(encoding="utf-8")
    readme = re.sub(r"\d+ moves, \d+ PNG poses", f"{len(doc['moves'])} moves, {len(frames)} PNG poses", readme)
    (out / "README.txt").write_text(readme, encoding="utf-8")
    return out, sheet


def pack(folder, zip_path):
    with zipfile.ZipFile(zip_path, "w") as z:
        for p in sorted(folder.rglob("*")):
            if p.is_file():
                info = zipfile.ZipInfo(str(p.relative_to(folder.parent)), STAMP)
                info.compress_type = zipfile.ZIP_STORED if p.suffix in (".png", ".ogg") else zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, p.read_bytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--from", dest="source", type=Path, required=True)
    ap.add_argument("--loose", type=Path)
    ap.add_argument("--layout", type=Path)
    a = ap.parse_args()
    for name in a.names:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "in"
            with zipfile.ZipFile(a.source / f"{name}_UMF.zip") as z:
                z.extractall(source)
            out, sheet = rebuild(name, source, a.loose or Path(tmp) / "out")
            if a.layout:
                subprocess.run(["node", a.layout, out], check=True)
            if not a.loose:
                pack(out, UMF / f"{name}_UMF.zip")
                (HERE / "packed").mkdir(exist_ok=True)
                (HERE / "packed" / f"{name}.txt").write_text(fingerprint(name) + "\n")
            print(name, "resized", sum(isinstance(v, float) for _, v in sheet.log), "dust", dict(sheet.log).get("specks"), "stains", dict(sheet.log).get("stains"), "poses", len(list((out / "sprites").glob("*.png"))))


if __name__ == "__main__":
    main()
