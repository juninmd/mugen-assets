"""Fail if any chars/stages zip lacks a PNG preview in previews/, or a preview has no zip.

Also checks that each zip is readable, follows the layout documented in the README
(chars: <Name>/<Name>.def; stages: stages/*.def), packs every file its .def references,
stays under the size limit and has no absolute or ".." paths. A stage whose music is
missing only warns: it still loads, silent.
"""
import json
import os
import sys
import zipfile
import zlib

from mugen_def import char_missing, stage_refs

PNG_SIG = b"\x89PNG\r\n\x1a\n"
# GitHub warns above 50 MB and rejects pushes above 100 MB.
MAX_ZIP_BYTES = 50 * 1024 * 1024
ZIP_ERRORS = (zipfile.BadZipFile, OSError, RuntimeError, zlib.error)


def zip_problems(path, kind, name, warnings=None):
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            out = def_problems(zf, names, kind, name, warnings if warnings is not None else [])
    except ZIP_ERRORS as e:
        return [f"unreadable zip: {kind}/{name}.zip ({e})"]
    size = os.path.getsize(path)
    if size > MAX_ZIP_BYTES:
        out.append(f"too big: {kind}/{name}.zip is {size / 2**20:.1f} MB (limit {MAX_ZIP_BYTES // 2**20} MB)")
    for n in names:
        if n.startswith(("/", "\\")) or ".." in n.replace("\\", "/").split("/"):
            out.append(f"unsafe path in {kind}/{name}.zip: {n}")
    if kind == "chars" and f"{name}/{name}.def" not in names:
        out.append(f"layout: {kind}/{name}.zip has no {name}/{name}.def")
    if kind == "umf":
        out.extend(umf_problems(path, name, names))
    if kind == "stages" and not any(n.startswith("stages/") and n.lower().endswith(".def") for n in names):
        out.append(f"layout: {kind}/{name}.zip has no stages/*.def")
    return out


def def_problems(zf, names, kind, name, warnings):
    """Files referenced by the char or stage .def that the zip does not carry."""
    lower = {n.replace("\\", "/").lower(): n for n in names}
    if kind == "chars" and f"{name}/{name}.def".lower() in lower:
        text = zf.read(lower[f"{name}/{name}.def".lower()]).decode("latin-1")
        return [f"missing file: {kind}/{name}.zip lacks {ref} from {name}.def" for ref in char_missing(lower, name, text)]
    out = []
    if kind == "stages":
        for d in sorted(n for n in lower if n.startswith("stages/") and n.endswith(".def")):
            spr, _, music = stage_refs(lower, zf.read(lower[d]).decode("latin-1"))
            if spr:
                out.append(f"missing file: {kind}/{name}.zip lacks spr={spr} from {d}")
            if music:
                warnings.append(f"warning: {kind}/{name}.zip lacks bgmusic={music} from {d} (stage is silent)")
    return out


def umf_ids(folder):
    """Ids of the fighters of umf/: the name of the one JSON beside the sprites of each zip."""
    out = set()
    for f in os.listdir(folder):
        if f.lower().endswith(".zip"):
            try:
                with zipfile.ZipFile(os.path.join(folder, f)) as zf:
                    out.update(n.split("/")[1][:-5] for n in zf.namelist() if n.count("/") == 1 and n.endswith(".json"))
            except ZIP_ERRORS:
                continue
    return out


def umf_problems(path, name, names):
    out = []
    folder = os.path.join(os.path.dirname(path), name)
    try:
        with zipfile.ZipFile(path) as zf:
            packed = {n: zf.read(n) for n in names if not n.endswith("/")}
    except ZIP_ERRORS as e:
        return [f"unreadable zip: umf/{name}.zip ({e})"]
    lower = {n.replace("\\", "/").lower(): n for n in packed}
    jsons = [k for k in lower if k.count("/") == 1 and k.startswith(name.lower() + "/") and k.endswith(".json")]
    if len(jsons) != 1:
        out.append(f"layout: umf/{name}.zip needs exactly one {name}/<id>.json")
    else:
        arc = lower[jsons[0]]
        try:
            fighter = json.loads(packed[arc])
        except ValueError as e:
            return out + [f"invalid json: {arc} ({e})"]
        if not isinstance(fighter, dict):
            return out + [f"invalid json: {arc} (expected an object)"]
        if not str(fighter.get("format", "")).startswith("umf/"):
            out.append(f"layout: {arc} is not a umf fighter")
        out.extend(
            f"borrowed fighter: {arc} takes {key}={fighter[key]}, so it breaks without that fighter (put everything in this zip)"
            for key in ("extends", "spriteSet")
            if fighter.get(key, fighter.get("id")) != fighter.get("id")
        )
        others = {form["character"]: form.get("id") for form in (fighter.get("abilities") or {}).get("forms") or [] if form.get("character", fighter.get("id")) != fighter.get("id")}
        hosted = umf_ids(os.path.dirname(path)) if others else set()
        out.extend(
            f"unknown fighter: {arc} turns into {other} with form {form}, and no zip of umf/ has that id"
            for other, form in others.items()
            if other not in hosted
        )
    if f"{name}/sprites/01_idle.png".lower() not in lower and f"{name}/sprites/meta.json".lower() not in lower:
        out.append(f"layout: umf/{name}.zip has no {name}/sprites/01_idle.png (or sprites/meta.json for an exact M.U.G.E.N pack)")
    if not os.path.isdir(folder):
        return out
    for base, _, files in os.walk(folder):
        for f in files:
            arc = os.path.relpath(os.path.join(base, f), os.path.dirname(folder)).replace(os.sep, "/")
            with open(os.path.join(base, f), "rb") as fh:
                if packed.get(arc) != fh.read():
                    out.append(f"stale zip: umf/{name}.zip differs from umf/{name}/ at {arc} (run tools/pack_umf.py {name})")
    return out


def problems(root, warnings=None):
    out = []
    for kind in ("chars", "stages", "umf"):
        if not os.path.isdir(os.path.join(root, kind)):
            continue
        zips = {f[:-4] for f in os.listdir(os.path.join(root, kind)) if f.lower().endswith(".zip")}
        pdir = os.path.join(root, "previews", kind)
        pngs = {f[:-4] for f in os.listdir(pdir) if f.endswith(".png")} if os.path.isdir(pdir) else set()
        for name in sorted(zips):
            out.extend(zip_problems(os.path.join(root, kind, name + ".zip"), kind, name, warnings))
        for name in sorted(zips - pngs):
            out.append(f"missing preview: previews/{kind}/{name}.png (for {kind}/{name}.zip)")
        for name in sorted(pngs - zips):
            out.append(f"orphan preview: previews/{kind}/{name}.png")
        for name in sorted(zips & pngs):
            with open(os.path.join(pdir, name + ".png"), "rb") as f:
                if f.read(8) != PNG_SIG:
                    out.append(f"invalid PNG: previews/{kind}/{name}.png")
    return out


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    warns = []
    errs = problems(root, warns)
    for e in warns + errs:
        print(e)
    print("previews: %s" % ("FAIL (%d)" % len(errs) if errs else "OK"))
    sys.exit(1 if errs else 0)
