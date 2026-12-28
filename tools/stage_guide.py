"""Generate stage-guide.json from catalog.json, tools/packs.json and stages/*.zip.

Usage: python tools/stage_guide.py           # write stage-guide.json
       python tools/stage_guide.py --check   # CI: fail if stage-guide.json is out of date
"""
import json
import os
import posixpath
import re
import sys
import unicodedata
import zipfile
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from install_plan import slug  # noqa: E402
from mugen_def import stage_refs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNG_SIG = b"\x89PNG\r\n\x1a\n"
AUDIO_FORMATS = ("mp3", "ogg", "wav")
NAME_RE = re.compile(r"^[A-Za-z0-9_.+()-]+$")
ZIP_RE = re.compile(r"^stages/[A-Za-z0-9_.+()-]+\.zip$")
PREVIEW_RE = re.compile(r"^previews/stages/[A-Za-z0-9_.+()-]+\.png$")
SCRIPT_RE = re.compile(r"^install/[0-9]{2}-[a-z0-9-]+\.sh$")
MUSIC_RE = re.compile(r"^[A-Za-z0-9_.+() -]+(?:/[A-Za-z0-9_.+() -]+)*$")
ZIP_ERRORS = (zipfile.BadZipFile, OSError, RuntimeError, zlib.error)


def plain(text):
    """Lowercase ASCII search text: no accents, punctuation and _/- become spaces."""
    text = unicodedata.normalize("NFD", str(text or ""))
    text = "".join(c for c in text if not "\u0300" <= c <= "\u036f")
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def safe_path(value, pattern):
    if not isinstance(value, str) or not value:
        return False
    lower = value.lower()
    if ".." in value or "://" in value or "<" in value or lower.startswith("javascript:"):
        return False
    if value.startswith("/") or "\\" in value:
        return False
    return bool(pattern.fullmatch(value))


def inspect_zip(path, name):
    """Return (stage info, errors) read from the zip's stages/*.def files."""
    try:
        with zipfile.ZipFile(path) as zf:
            lower = {n.replace("\\", "/").lower(): n for n in zf.namelist()}
            declared = missing = ""
            for d in sorted(n for n in lower if n.startswith("stages/") and n.endswith(".def")):
                try:
                    text = zf.read(lower[d]).decode("latin-1")
                except ZIP_ERRORS as exc:
                    return None, [f"{name}: unreadable {d} ({exc})"]
                _, music, miss = stage_refs(lower, text)
                if music and not declared:
                    declared = music
                if miss and not missing:
                    missing = miss
            if missing:
                return {
                    "declared": declared or missing,
                    "music": "",
                    "status": "missing",
                    "format": "",
                    "track_bytes": 0,
                }, []
            if not declared:
                return {
                    "declared": "",
                    "music": "",
                    "status": "silent",
                    "format": "",
                    "track_bytes": 0,
                }, []
            key = declared.replace("\\", "/").lower()
            if key not in lower:
                key = posixpath.normpath(key)
            info = zf.getinfo(lower[key])
            fmt = posixpath.splitext(key)[1].lower().lstrip(".")
            size = info.file_size
            errors = []
            if fmt not in AUDIO_FORMATS:
                errors.append(f"{name}: unsupported audio format {fmt or '?'!r} for {declared!r}")
            if size <= 0:
                errors.append(f"{name}: empty audio file {declared!r}")
            return {
                "declared": declared,
                "music": declared,
                "status": "ok",
                "format": fmt,
                "track_bytes": size,
            }, errors
    except ZIP_ERRORS as exc:
        return None, [f"{name}: unreadable zip ({exc})"]


def _load(path, errors):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        errors.append(f"{os.path.basename(path)}: {exc}")
        return None


def build(root=ROOT):
    """Return (guide document, errors)."""
    errors = []
    packs = _load(os.path.join(root, "tools", "packs.json"), errors)
    if packs is None:
        packs = []
    if not isinstance(packs, list):
        errors.append("tools/packs.json: expected a list")
        packs = []

    pack_index = {}
    for i, p in enumerate(packs):
        if not isinstance(p, dict) or not isinstance(p.get("name"), str) or not p["name"]:
            errors.append(f"tools/packs.json[{i}]: missing pack name")
            continue
        pack_index[p["name"]] = i

    catalog = _load(os.path.join(root, "catalog.json"), errors)
    if catalog is None:
        catalog = []
    if not isinstance(catalog, list):
        errors.append("catalog.json: expected a list")
        catalog = []

    items = []
    for i, it in enumerate(catalog):
        where = f"catalog.json[{i}]"
        if not isinstance(it, dict):
            errors.append(f"{where}: expected an object")
            continue
        if it.get("kind") != "stages":
            continue
        bad = False
        pack = it.get("pack")
        if not isinstance(pack, str) or pack not in pack_index:
            errors.append(f"{where}: unknown pack {pack!r}")
            bad = True
        name = it.get("name")
        if not isinstance(name, str) or not safe_path(name, NAME_RE):
            errors.append(f"{where}: invalid name {name!r}")
            bad = True
            name = ""
        zip_path = it.get("zip")
        if not safe_path(zip_path, ZIP_RE):
            errors.append(f"{where}: invalid zip {zip_path!r}")
            bad = True
        elif not os.path.isfile(os.path.join(root, zip_path)):
            errors.append(f"{where}: missing zip {zip_path!r}")
            bad = True
        preview = it.get("preview")
        if not safe_path(preview, PREVIEW_RE):
            errors.append(f"{where}: invalid preview {preview!r}")
            bad = True
        else:
            preview_file = os.path.join(root, preview)
            if not os.path.isfile(preview_file):
                errors.append(f"{where}: missing preview {preview!r}")
                bad = True
            else:
                try:
                    with open(preview_file, "rb") as f:
                        if f.read(8) != PNG_SIG:
                            errors.append(f"{where}: invalid PNG {preview!r}")
                            bad = True
                except OSError as exc:
                    errors.append(f"{where}: unreadable preview {preview!r} ({exc})")
                    bad = True
        author = it.get("author")
        if not isinstance(author, str):
            errors.append(f"{where}: invalid author {author!r}")
            bad = True
        title = it.get("title")
        if not isinstance(title, str):
            errors.append(f"{where}: invalid title {title!r}")
            bad = True
        size = it.get("bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            errors.append(f"{where}: invalid bytes {size!r}")
            bad = True
        script = ""
        if isinstance(pack, str) and pack in pack_index:
            script = "install/" + slug(pack, pack_index[pack]) + ".sh"
            if not safe_path(script, SCRIPT_RE):
                errors.append(f"{where}: unsafe script {script!r}")
                bad = True
            elif not os.path.isfile(os.path.join(root, script)):
                errors.append(f"{where}: missing script {script!r}")
                bad = True
        if bad:
            continue
        info, zerrs = inspect_zip(os.path.join(root, zip_path), name)
        errors.extend(zerrs)
        if info is None or zerrs:
            continue
        declared = info["declared"]
        music = info["music"]
        if declared and not safe_path(declared, MUSIC_RE):
            errors.append(f"{where}: invalid music {declared!r}")
            continue
        if music and not safe_path(music, MUSIC_RE):
            errors.append(f"{where}: invalid music {music!r}")
            continue
        expected_music = declared if info["status"] == "ok" else ""
        if it.get("music", "") != expected_music:
            errors.append(
                f"{where}: music drift: catalog.json has {it.get('music', '')!r}, "
                f"zip declares {declared!r} (status {info['status']})"
            )
            continue
        item = {
            "author": author,
            "bytes": size,
            "declared": declared,
            "format": info["format"],
            "music": music,
            "name": name,
            "pack": pack,
            "preview": preview,
            "script": script,
            "status": info["status"],
            "t": plain(" ".join([name, title, author, pack, declared, info["format"], info["status"]])),
            "title": title,
            "track_bytes": info["track_bytes"],
            "zip": zip_path,
        }
        items.append(item)

    items.sort(key=lambda it: (pack_index.get(it["pack"], len(packs)), it["name"]))
    statuses = {"missing": 0, "ok": 0, "silent": 0}
    formats = {}
    for item in items:
        statuses[item["status"]] += 1
        if item["status"] == "ok":
            formats[item["format"]] = formats.get(item["format"], 0) + 1
    doc = {
        "formats": formats,
        "generated_by": "tools/stage_guide.py",
        "items": items,
        "stages": len(items),
        "statuses": statuses,
        "track_bytes": sum(it["track_bytes"] for it in items if it["status"] == "ok"),
        "tracks": statuses["ok"],
        "bytes": sum(it["bytes"] for it in items),
    }
    return doc, errors


def render(doc):
    return json.dumps(doc, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def main(argv, root=ROOT):
    doc, errors = build(root)
    if errors:
        for err in errors:
            print(f"error: {err}")
        print(f"stage-guide: FAIL ({len(errors)})")
        return 1
    expected = render(doc)
    path = os.path.join(root, "stage-guide.json")
    summary = f"({doc['stages']} stages, {doc['tracks']} tracks, {doc['statuses']['missing']} missing)"
    if "--check" in argv:
        try:
            with open(path, encoding="utf-8", newline="") as f:
                current = f.read()
        except OSError:
            current = None
        if current != expected:
            print("stage-guide: FAIL (1)")
            return 1
        print(f"stage-guide: OK {summary}")
        return 0
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(expected)
    print(f"wrote stage-guide.json {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
