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

from mugen_def import char_missing, stage_refs

PNG_SIG = b"\x89PNG\r\n\x1a\n"
# GitHub warns above 50 MB and rejects pushes above 100 MB.
MAX_ZIP_BYTES = 50 * 1024 * 1024


def zip_problems(path, kind, name, warnings=None):
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            out = def_problems(zf, names, kind, name, warnings if warnings is not None else [])
    except (zipfile.BadZipFile, OSError) as e:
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


def umf_problems(path, name, names):
    out = []
    folder = os.path.join(os.path.dirname(path), name)
    with zipfile.ZipFile(path) as zf:
        packed = {n: zf.read(n) for n in names if not n.endswith("/")}
    jsons = [n for n in packed if n.count("/") == 1 and n.startswith(name + "/") and n.endswith(".json")]
    if len(jsons) != 1:
        out.append(f"layout: umf/{name}.zip needs exactly one {name}/<id>.json")
    else:
        try:
            fighter = json.loads(packed[jsons[0]])
        except ValueError as e:
            return out + [f"invalid json: {jsons[0]} ({e})"]
        if not str(fighter.get("format", "")).startswith("umf/"):
            out.append(f"layout: {jsons[0]} is not a umf fighter")
    if f"{name}/sprites/01_idle.png" not in packed and f"{name}/sprites/meta.json" not in packed:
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
