"""Generate zip-inventory.json from catalog.json and the zip files.

Usage: python tools/zip_inventory.py           # write zip-inventory.json
       python tools/zip_inventory.py --check   # CI: fail if zip-inventory.json is out of date
       python tools/zip_inventory.py --out P   # write to another path
Every zip gets its file/extension/category counts, uncompressed bytes and
compression ratio, the five largest files, a short README/.def excerpt and
3D/voice/light/heavy flags for site/inventory.html.
"""
import argparse
import json
import os
import re
import sys
import unicodedata
import zipfile
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP_RE = re.compile(r"^(chars|stages|umf)/[A-Za-z0-9_.+()-]+\.zip$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
CATS = {
    "sprites": {".png"},
    "audio": {".ogg", ".mp3", ".wav"},
    "data": {".json", ".txt", ".md", ".act"},
    "defs": {".def", ".sff"},
    "model3d": {".glb"},
}
MAX_EXCERPT = 240
EXCERPT_LINES = 8


def _category(ext):
    for name, exts in CATS.items():
        if ext in exts:
            return name
    return "other"


def _safe_entry(name):
    if not isinstance(name, str) or not name:
        return False
    if name.startswith(("/", "\\")) or "\\" in name:
        return False
    if re.match(r"^[A-Za-z]:", name):
        return False
    return ".." not in name.split("/")


def _excerpt(pack):
    """First 8 non-empty lines of README.txt/README.md/.def, <=240 chars."""
    chosen = None
    for name in pack.namelist():
        if name.endswith("/"):
            continue
        base = name.rsplit("/", 1)[-1].lower()
        if base in ("readme.txt", "readme.md") or base.endswith(".def"):
            chosen = name
            break
    if chosen is None:
        return ""
    try:
        raw = pack.read(chosen)
    except (KeyError, OSError, zipfile.BadZipFile):
        return ""
    text = raw.decode("utf-8", errors="replace")
    lines = []
    for line in text.splitlines():
        clean = "".join(ch for ch in line if unicodedata.category(ch) != "Cc").strip()
        if clean:
            lines.append(clean)
        if len(lines) == EXCERPT_LINES:
            break
    return "\n".join(lines)[:MAX_EXCERPT]


def _inventory(root, entry, index, errors):
    where = f"catalog.json[{index}]"
    if not isinstance(entry, dict):
        errors.append(f"{where}: expected an object")
        return None
    name = entry.get("name")
    kind = entry.get("kind")
    pack = entry.get("pack")
    rel = entry.get("zip")
    preview = entry.get("preview")
    size = entry.get("bytes")
    sha = entry.get("sha256")
    bad = False
    if not isinstance(name, str) or not name:
        errors.append(f"{where}: invalid name {name!r}")
        bad = True
    if kind not in ("chars", "stages", "umf"):
        errors.append(f"{where}: invalid kind {kind!r}")
        bad = True
    if not isinstance(pack, str):
        errors.append(f"{where}: invalid pack {pack!r}")
        bad = True
    if not isinstance(preview, str):
        errors.append(f"{where}: invalid preview {preview!r}")
        bad = True
    if not isinstance(rel, str) or not ZIP_RE.fullmatch(rel):
        errors.append(f"{where}: bad zip path {rel!r}")
        bad = True
    if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
        errors.append(f"{where}: bad sha256 {sha!r}")
        bad = True
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        errors.append(f"{where}: invalid bytes {size!r}")
        bad = True
    if bad:
        return None

    path = os.path.join(root, rel)
    if not os.path.isfile(path) or not zipfile.is_zipfile(path):
        errors.append(f"{rel}: missing or corrupt zip")
        return None
    try:
        with zipfile.ZipFile(path) as pack_zip:
            entries = [info for info in pack_zip.infolist() if not info.filename.endswith("/")]
            for info in entries:
                if not _safe_entry(info.filename):
                    errors.append(f"{rel}: unsafe entry {info.filename!r}")
                    return None
                if info.file_size < 0 or info.compress_size < 0:
                    errors.append(f"{rel}: negative size for {info.filename!r}")
                    return None
            ext = Counter()
            cats = Counter({name_: 0 for name_ in (*CATS, "other")})
            raw_bytes = 0
            largest = []
            voice = False
            for info in entries:
                base = info.filename.rsplit("/", 1)[-1].lower()
                suffix = os.path.splitext(base)[1]
                key = suffix.lstrip(".") or "none"
                ext[key] += 1
                cats[_category(suffix)] += 1
                raw_bytes += info.file_size
                if os.path.splitext(base)[0] == "voice":
                    voice = True
                largest.append((info.file_size, info.filename, key))
            excerpt = _excerpt(pack_zip)
    except (OSError, zipfile.BadZipFile) as exc:
        errors.append(f"{rel}: {exc}")
        return None

    largest.sort(key=lambda item: (-item[0], item[1]))
    top = [{"path": path_, "bytes": b, "ext": e} for b, path_, e in largest[:5]]
    ratio = round(raw_bytes / size, 2)
    return {
        "name": name,
        "kind": kind,
        "pack": pack,
        "zip": rel,
        "preview": preview,
        "bytes": size,
        "rawBytes": raw_bytes,
        "ratio": ratio,
        "files": len(entries),
        "ext": dict(sorted(ext.items())),
        "cats": dict(sorted(cats.items())),
        "largest": top,
        "excerpt": excerpt,
        "flags": {
            "3d": cats["model3d"] > 0,
            "voice": voice,
            "light": size < 1_000_000,
            "heavy": size > 10_000_000,
        },
    }


def _empty():
    return {
        "generated_by": "tools/zip_inventory.py",
        "totals": {
            "zips": 0,
            "bytes": 0,
            "rawBytes": 0,
            "files": 0,
            "ext": {},
            "cats": {name: 0 for name in (*CATS, "other")},
            "threeD": 0,
            "heavy": 0,
            "light": 0,
            "maxRatio": 0,
        },
        "zips": [],
    }


def build(root=ROOT):
    """Return (inventory, errors)."""
    errors = []
    try:
        with open(os.path.join(root, "catalog.json"), encoding="utf-8") as f:
            catalog = json.load(f)
    except (OSError, ValueError) as exc:
        return _empty(), [f"bad catalog.json: {exc}"]
    if not isinstance(catalog, list):
        return _empty(), ["bad catalog.json: expected a list"]
    if not catalog:
        return _empty(), ["bad catalog.json: empty catalog"]

    out = []
    for index, entry in enumerate(catalog):
        item = _inventory(root, entry, index, errors)
        if item is not None:
            out.append(item)

    totals = _empty()["totals"]
    ext = Counter()
    cats = Counter()
    ratios = []
    for item in out:
        totals["zips"] += 1
        totals["bytes"] += item["bytes"]
        totals["rawBytes"] += item["rawBytes"]
        totals["files"] += item["files"]
        ext.update(item["ext"])
        cats.update(item["cats"])
        ratios.append(item["ratio"])
        totals["threeD"] += int(item["flags"]["3d"])
        totals["heavy"] += int(item["flags"]["heavy"])
        totals["light"] += int(item["flags"]["light"])
    totals["ext"] = dict(sorted(ext.items()))
    totals["cats"] = {name: cats[name] for name in sorted(cats)}
    totals["maxRatio"] = max(ratios) if ratios else 0
    return {
        "generated_by": "tools/zip_inventory.py",
        "totals": totals,
        "zips": out,
    }, errors


def render(inventory):
    return json.dumps(inventory, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def main(argv, root=ROOT):
    parser = argparse.ArgumentParser(description="Generate zip-inventory.json from catalog.json and the zips.")
    parser.add_argument("--check", action="store_true", help="fail if the artifact is out of date")
    parser.add_argument("--out", default=os.path.join(root, "zip-inventory.json"), help="output path")
    args = parser.parse_args(argv)
    inventory, errors = build(root)
    if errors:
        for error in errors:
            print(error)
        print(f"zip-inventory: FAIL ({len(errors)})")
        return 1
    expected = render(inventory)
    path = args.out
    try:
        with open(path, encoding="utf-8", newline="") as f:
            current = f.read()
    except OSError:
        current = None
    totals = inventory["totals"]
    summary = (
        f"({totals['zips']} zips, {totals['files']} files, "
        f"{totals['rawBytes'] / 1e6:.1f} MB uncompressed)"
    )
    if args.check:
        if current != expected:
            print("out of date: zip-inventory.json (run python tools/zip_inventory.py)")
            print("zip-inventory: FAIL (1)")
            return 1
        print(f"zip-inventory: OK {summary}")
        return 0
    if current != expected:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(expected)
        print(f"wrote zip-inventory.json {summary}")
    else:
        print(f"zip-inventory: OK {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
