"""Generate pack-atlas.json from catalog.json and tools/packs.json.

Usage: python tools/pack_atlas.py           # write pack-atlas.json
       python tools/pack_atlas.py --check   # CI: fail if pack-atlas.json is out of date
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ("chars", "stages", "umf")
COVER_ORDER = ("stages", "umf", "chars")
PREVIEW_RE = re.compile(r"^previews/(chars|stages|umf)/[A-Za-z0-9_.+()-]+\.png$")
URL_RE = re.compile(r'^(?:https://[^\s"\'<>]+)?$')


def _load(path, errors):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        errors.append(f"{os.path.basename(path)}: {exc}")
        return None


def covers(items):
    """Up to six previews, round-robin across stages, umf and chars."""
    by_kind = {}
    for kind in KINDS:
        group = [it for it in items if it["kind"] == kind]
        group.sort(key=lambda it: (it["name"].lower(), it["name"]))
        by_kind[kind] = group
    indexes = {kind: 0 for kind in KINDS}
    out, seen = [], set()
    while len(out) < 6:
        advanced = False
        for kind in COVER_ORDER:
            group = by_kind[kind]
            while indexes[kind] < len(group):
                it = group[indexes[kind]]
                indexes[kind] += 1
                advanced = True
                rel = it["preview"][len("previews/"):]
                if rel not in seen:
                    seen.add(rel)
                    out.append(rel)
                    break
            if len(out) == 6:
                break
        if not advanced:
            break
    return out


def build(root=ROOT):
    """Return (atlas, errors)."""
    errors = []
    packs = _load(os.path.join(root, "tools", "packs.json"), errors)
    if packs is None:
        return {"generated_by": "tools/pack_atlas.py", "zips": 0, "bytes": 0, "packs": []}, errors
    if not isinstance(packs, list):
        errors.append("tools/packs.json: expected a list")
        packs = []

    known = {}
    for i, p in enumerate(packs):
        if not isinstance(p, dict) or not isinstance(p.get("name"), str) or not p["name"]:
            errors.append(f"tools/packs.json[{i}]: missing pack name")
            continue
        name = p["name"]
        short = p.get("short") if isinstance(p.get("short"), str) and p["short"] else name
        url = p.get("url", "")
        if not isinstance(url, str) or not URL_RE.match(url):
            errors.append(f"invalid url for pack '{name}': {url!r}")
            url = ""
        known[name] = (short, url)

    catalog = _load(os.path.join(root, "catalog.json"), errors)
    if catalog is None:
        catalog = []
    if not isinstance(catalog, list):
        errors.append("catalog.json: expected a list")
        catalog = []

    entries = []
    for i, it in enumerate(catalog):
        where = f"catalog.json[{i}]"
        if not isinstance(it, dict):
            errors.append(f"{where}: expected an object")
            continue
        bad = False
        pack = it.get("pack")
        if not isinstance(pack, str) or pack not in known:
            errors.append(f"{where}: unknown pack {pack!r}")
            bad = True
        kind = it.get("kind")
        if kind not in KINDS:
            errors.append(f"{where}: invalid kind {kind!r}")
            bad = True
        name = it.get("name")
        if not isinstance(name, str) or not name:
            errors.append(f"{where}: invalid name {name!r}")
            bad = True
        b = it.get("bytes")
        if not isinstance(b, int) or isinstance(b, bool) or b <= 0:
            errors.append(f"{where}: invalid bytes {b!r}")
            bad = True
        author = it.get("author")
        if not isinstance(author, str):
            errors.append(f"{where}: invalid author {author!r}")
            bad = True
        preview = it.get("preview")
        if not isinstance(preview, str) or not PREVIEW_RE.match(preview):
            errors.append(f"{where}: invalid preview {preview!r}")
            bad = True
        music = it.get("music", "")
        if not isinstance(music, str):
            errors.append(f"{where}: invalid music {music!r}")
            bad = True
        if not bad:
            entries.append(it)

    out = []
    for p in packs:
        if not isinstance(p, dict) or p.get("name") not in known:
            continue
        name = p["name"]
        mine = [it for it in entries if it["pack"] == name]
        if not mine:
            continue
        short, url = known[name]
        kinds = {}
        for kind in KINDS:
            group = [it for it in mine if it["kind"] == kind]
            if group:
                kinds[kind] = {"zips": len(group), "bytes": sum(it["bytes"] for it in group)}
        out.append({
            "name": name,
            "short": short,
            "url": url,
            "zips": len(mine),
            "bytes": sum(it["bytes"] for it in mine),
            "kinds": kinds,
            "music": sum(1 for it in mine if it.get("music")),
            "authors": sorted({it["author"] for it in mine if it["author"].strip()}),
            "covers": covers(mine),
        })

    atlas = {
        "generated_by": "tools/pack_atlas.py",
        "zips": sum(p["zips"] for p in out),
        "bytes": sum(p["bytes"] for p in out),
        "packs": out,
    }
    return atlas, errors


def render(atlas):
    return json.dumps(atlas, indent=1, ensure_ascii=False) + "\n"


def main(argv, root=ROOT):
    atlas, errors = build(root)
    if errors:
        for err in errors:
            print(f"error: {err}")
        print(f"pack-atlas: FAIL ({len(errors)})")
        return 1
    expected = render(atlas)
    path = os.path.join(root, "pack-atlas.json")
    summary = f"({len(atlas['packs'])} packs, {atlas['zips']} zips)"
    if "--check" in argv:
        try:
            with open(path, encoding="utf-8", newline="") as f:
                current = f.read()
        except OSError:
            current = None
        if current != expected:
            print("pack-atlas: FAIL (1)")
            return 1
        print(f"pack-atlas: OK {summary}")
        return 0
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(expected)
    print(f"wrote pack-atlas.json {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
