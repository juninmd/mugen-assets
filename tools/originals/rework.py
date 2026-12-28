"""Rebuild an original fighter from its packed zip and its recipe.

python tools/originals/rework.py Akio --from <folder with the untouched zips> [--loose <folder>] [--layout <umf2-migrate.mjs of ultimate-mugen>]
"""
import argparse
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import recipe as recipes
from kit import Kit
from stamp import fingerprint
from sprites import Sheet

HERE = Path(__file__).resolve().parent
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


def add_extras(name, doc, sheet):
    """Load extra sprites from tools/originals/extra/<name>/*.png after tidy() so clean art stays intact."""
    extra = HERE / "extra" / name
    if not extra.exists():
        return
    import numpy as np
    from sprites import read
    for path in sorted(extra.glob("*.png")):
        arr = read(path)
        stem = path.stem
        sheet.art[stem] = arr
        base_at = dict(sheet.at["01_idle"])
        ys = np.where((arr[..., 3] > 0).sum(1) >= 3)[0]
        if ys.size:
            base_at["axisY"] = float(ys.max() + 1)
        sheet.at[stem] = base_at
    if "taunt0" in sheet.art and "taunt" not in doc["anims"]:
        doc["anims"]["taunt"] = {"frames": ["taunt0*24", "idle0*4"]}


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


def wire_move_extras(doc, sheet):
    """Give moves that reuse another move's animation their own animation when dedicated sprites exist."""
    import copy
    import motion
    from kit import sprite
    by_id = {m["id"]: m for m in doc["moves"]}
    anims = doc["anims"]

    def make_variants(stem):
        src = sheet.art[stem]
        floor, unit = sheet.floor(stem), sheet.unit(stem)
        sheet.add(stem + "_pre", motion.bend(src, floor, lean=-0.035, squash=0.96, unit=unit), stem)
        sheet.add(stem + "_hold", motion.bend(src, floor, lean=0.02, squash=0.985, unit=unit), stem)
        sheet.add(stem + "_out", motion.bend(src, floor, lean=-0.015, squash=0.99, unit=unit), stem)

    swaps = [
        ("slide", "slide0", "footF"),
        ("overhead", "overhead0", "handF"),
        ("launcher", "launch0", "handF"),
        ("divekick", "dive0", "footF"),
    ]
    for mid, stem, part in swaps:
        if stem not in sheet.art or mid not in by_id:
            continue
        move = by_id[mid]
        src_anim = move["anim"]
        if src_anim == mid or src_anim not in anims:
            continue
        make_variants(stem)
        frames = copy.deepcopy(anims[src_anim]["frames"])
        hit_idx = [i for i, f in enumerate(frames) if f.get("hit")]
        first_hit = hit_idx[0] if hit_idx else len(frames) // 2
        last_hit = hit_idx[-1] if hit_idx else first_hit
        for i, f in enumerate(frames):
            if "effect" in f:
                continue
            if i < first_hit:
                f["pose"] = stem + "_pre"
            elif i <= last_hit:
                f["pose"] = stem
                if f.get("hit"):
                    f["hit"] = {k: v for k, v in f["hit"].items() if k != "box"}
                    f["hit"]["part"] = part
            elif i == last_hit + 1:
                f["pose"] = stem + "_hold"
            elif i < len(frames) - 1:
                f["pose"] = stem + "_out"
        anims[mid] = {"frames": frames}
        move["anim"] = mid

    if "ult0" in sheet.art:
        ult = next((m for m in doc["moves"] if m["id"].startswith("ult_")), None)
        if ult and ult["anim"] != ult["id"] and ult["anim"] in anims:
            make_variants("ult0")
            frames = copy.deepcopy(anims[ult["anim"]]["frames"])
            remap = {
                "16_power1_pre": "ult0_pre",
                "16_power1": "ult0",
                "04_special_in": "ult0_pre",
                "04_special_full": "ult0",
                "04_special_out": "ult0_hold",
            }
            for f in frames:
                p = sprite(f)
                if p in remap:
                    f["pose"] = remap[p]
                    if f.get("hit"):
                        f["hit"] = {k: v for k, v in f["hit"].items() if k != "box"}
                        f["hit"]["part"] = "handF"
            anims[ult["id"]] = {"frames": frames}
            ult["anim"] = ult["id"]

    if "draw0" in sheet.art and "draw" in anims:
        anims["draw"] = {"frames": [{"pose": "draw0", "ticks": -1}]}

    anim_remaps = [
        ("corvos", "corvos0", {"06_victory_pre": "corvos0_pre", "06_victory": "corvos0", "win0": "corvos0_out"}),
        ("corvosEx", "corvos0", {"06_victory_pre": "corvos0_pre", "06_victory": "corvos0", "win0": "corvos0_out"}),
        ("kageCounter", "counter0", {"guard_pre": "counter0_pre", "guard": "counter0", "crouchGuard": "counter0"}),
        ("espelhoStrike", "counter0", {"airGuard_pre": "counter0_pre", "airGuard": "counter0"}),
        ("espelhoStrike", "espelho0", {"counter0_pre": "espelho0_pre", "counter0": "espelho0"}),
        ("amaterasu", "amaterasu0", {"jab0_pre": "amaterasu0_pre", "jab0": "amaterasu0"}),
        ("amaterasuEx", "amaterasu0", {"jab0_pre": "amaterasu0_pre", "jab0": "amaterasu0"}),
        ("seize", "seize0", {"jab1": "seize0", "str1": "seize0_hold", "str1_out": "seize0_out"}),
        ("tsukuyomi", "tsukuyomi0", {"15_power0_pre": "tsukuyomi0_pre", "15_power0": "tsukuyomi0"}),
        ("super", "susanoo0", {"16_power1_pre": "susanoo0_pre", "16_power1": "susanoo0"}),
        ("kyoka", "kyoka0", {"16_power1_pre": "kyoka0_pre", "16_power1": "kyoka0"}),
        ("kyoka", "tsukuyomi0", {"airGuard": "tsukuyomi0"}),
        ("ult_eclipse", "tsukuyomi0", {"airGuard": "tsukuyomi0"}),
    ]
    made = set()
    for aname, stem, mapping in anim_remaps:
        if stem not in sheet.art or aname not in anims:
            continue
        if stem not in made:
            make_variants(stem)
            made.add(stem)
        for f in anims[aname]["frames"]:
            p = sprite(f)
            if p in mapping:
                f["pose"] = mapping[p]


def wire_fluid_cycles(doc, sheet):
    """Expand short/static core cycles using sliced 2x2 sheet frames and motion.bend() in-betweens."""
    import motion
    from kit import loose
    anims = doc["anims"]

    def make(new, src, **kw):
        if src in sheet.art and new not in sheet.art:
            sheet.add(new, motion.bend(sheet.art[src], sheet.floor(src), unit=sheet.unit(src), **kw), src)

    if "jumpDown0" in sheet.art and "jumpDown1" in sheet.art:
        anims["jumpDown"] = {"frames": [loose(f) for f in ("jumpDown0*4", "jumpDown1*4", "jumpDown*-1")]}
    if "taunt_in" in sheet.art and "taunt_out" in sheet.art and "taunt0" in sheet.art:
        anims["taunt"] = {"frames": [loose(f) for f in ("taunt_in*6", "taunt0*18", "taunt_out*8", "idle0*4")]}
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


def prepare(name, source):
    """Everything up to the final frame list; the drawings are ready and only numbers are missing."""
    scales = json.loads((HERE / "scales" / f"{name}.json").read_text())
    root = source / f"{name}_UMF"
    data = next(root.glob("*.json"))
    doc = json.loads(data.read_text(encoding="utf-8"))
    swap_forms(doc, name)
    recipe = recipes.load(name, doc, {p.stem for p in (root / "sprites").glob("*.png")})
    sheet = Sheet(root / "sprites", recipe, scales)
    sheet.clone()
    sheet.split()
    sheet.cut()
    sheet.drift()
    sheet.graft()
    sheet.prune()
    sheet.tidy()
    sheet.tint()
    sheet.ground()
    add_extras(name, doc, sheet)
    kit = Kit(doc, sheet, recipe)
    kit.rename()
    sheet.breed()
    wire_dizzy(doc, sheet)
    kit.grow()
    kit.renumber()
    kit.low_kicks()
    kit.patch()
    wire_move_extras(doc, sheet)
    if name == "Oboro":
        wire_fluid_cycles(doc, sheet)
    return root, data, kit


def finish(kit, name):
    tunes = HERE / "tunes" / f"{name}.json"
    kit.tune(json.loads(tunes.read_text()) if tunes.exists() else {})
    kit.collide()
    kit.paint()
    kit.silence()
    kit.settle()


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
