"""Generate scale-ruler.json from tools/native/specs, tools/levels.toml and roster-ranking.json.

Usage: python tools/scale_ruler.py           # write scale-ruler.json
       python tools/scale_ruler.py --check   # CI: fail if scale-ruler.json is out of date
       python tools/scale_ruler.py --out P   # write to another path
Every native UMF spec gets its height, visual scale, ratio against the
reference fighter (113 units) and the bucket it falls into for site/scale-ruler.html.
The game draws every fighter as tall as the reference; only the `stature` of levels.toml changes it.
"""
import argparse
import glob
import json
import os
import re
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENCE = 113
SAFE_NAME = re.compile(r"^[A-Za-z0-9_.-]+$")
BUCKETS = ("<100", "100\u2013112", "113\u2013129", "130+")


def _text(value):
    if value is None:
        return ""
    return str(value).strip()


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def _bucket(height):
    if height < 100:
        return "<100"
    if height < 113:
        return "100\u2013112"
    if height < 130:
        return "113\u2013129"
    return "130+"


def _load_ranking(path, errors):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        errors.append(f"bad roster-ranking.json: {exc}")
        return {}
    fighters = data.get("fighters") if isinstance(data, dict) else None
    if not isinstance(fighters, list):
        errors.append("bad roster-ranking.json: missing fighters list")
        return {}
    by_name = {}
    for entry in fighters:
        if isinstance(entry, dict) and isinstance(entry.get("f"), str):
            by_name[entry["f"]] = entry
    return by_name


def _safe_preview(value, fighter):
    if isinstance(value, str) and re.fullmatch(r"previews/umf/[A-Za-z0-9_.-]+\.png", value) and ".." not in value:
        return value
    return f"previews/umf/{fighter}.png"


def _statures(path):
    if not os.path.exists(path):
        return {}
    with open(path, "rb") as f:
        return {name: known.get("stature", 1) for name, known in tomllib.load(f).items()}


def build(specs_dir, ranking_path, levels_path=os.path.join(ROOT, "tools", "levels.toml")):
    """Return (scale-ruler object, errors)."""
    errors = []
    ranking = _load_ranking(ranking_path, errors)
    statures = _statures(levels_path)
    paths = sorted(glob.glob(os.path.join(specs_dir, "*.toml")))
    if not paths:
        errors.append(f"no specs found in {specs_dir}")

    fighters = []
    for path in paths:
        stem = os.path.basename(path)[:-5]
        if not SAFE_NAME.fullmatch(stem) or ".." in stem:
            errors.append(f"unsafe spec name: {stem!r}")
            continue
        try:
            with open(path, "rb") as f:
                spec = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"{stem}.toml: {exc}")
            continue
        height = _number(spec.get("height"))
        scale = _number(spec.get("scale"))
        if height is None or height <= 0:
            errors.append(f"{stem}.toml: invalid height {spec.get('height')!r}")
            continue
        if scale is None or scale <= 0:
            errors.append(f"{stem}.toml: invalid scale {spec.get('scale')!r}")
            continue
        height = round(REFERENCE * statures.get(stem, 1))
        fighter = f"{stem}_UMF"
        rank = ranking.get(fighter, {})
        title = spec.get("title")
        if isinstance(title, list) and len(title) > 1:
            title_pt = _text(title[1])
        elif isinstance(title, list) and title:
            title_pt = _text(title[0])
        else:
            title_pt = _text(title)
        fighters.append({
            "f": fighter,
            "n": _text(rank.get("n")) or _text(spec.get("name")) or stem,
            "height": height,
            "scale": scale,
            "ratio": round(height / REFERENCE, 3),
            "element": _text(spec.get("element")) or _text(rank.get("e")),
            "series": _text(rank.get("s")) or _text(spec.get("series")),
            "align": _text(spec.get("align")),
            "title_pt": title_pt,
            "preview": _safe_preview(rank.get("preview"), fighter),
            "color": _text(rank.get("color")) or _text(spec.get("color")),
        })

    fighters.sort(key=lambda item: item["f"])
    buckets = {name: 0 for name in BUCKETS}
    for item in fighters:
        buckets[_bucket(item["height"])] += 1
    heights = [item["height"] for item in fighters]
    scales = [item["scale"] for item in fighters]
    data = {
        "version": 1,
        "reference": REFERENCE,
        "totals": {
            "fighters": len(fighters),
            "minHeight": min(heights) if heights else 0,
            "maxHeight": max(heights) if heights else 0,
            "minScale": min(scales) if scales else 0,
            "maxScale": max(scales) if scales else 0,
        },
        "fighters": fighters,
        "buckets": buckets,
    }
    return data, errors


def render(data):
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description="Generate scale-ruler.json from native specs and roster-ranking.json.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="write the artifact (default)")
    mode.add_argument("--check", action="store_true", help="fail if the artifact is out of date")
    parser.add_argument("--out", default=os.path.join(root, "scale-ruler.json"), help="output path")
    args = parser.parse_args(argv)

    specs_dir = os.path.join(root, "tools", "native", "specs")
    ranking_path = os.path.join(root, "roster-ranking.json")
    data, errors = build(specs_dir, ranking_path, os.path.join(root, "tools", "levels.toml"))
    expected = render(data)
    target = args.out
    try:
        with open(target, encoding="utf-8", newline="") as f:
            current = f.read()
    except OSError:
        current = None

    totals = data["totals"]
    summary = (
        f"({totals['fighters']} fighters, {totals['minHeight']}-{totals['maxHeight']} height, "
        f"scale {totals['minScale']}-{totals['maxScale']})"
    )
    if args.check:
        if current != expected:
            errors.append(f"out of date: {os.path.basename(target)} (run python tools/scale_ruler.py)")
    elif not errors and current != expected:
        with open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write(expected)
        print(f"wrote {os.path.basename(target)} {summary}")
    for error in errors:
        print(error)
    if errors:
        print(f"scale-ruler: FAIL ({len(errors)})")
        return 1
    if not args.check:
        if current == expected:
            print(f"scale-ruler: OK {summary}")
    else:
        print(f"scale-ruler: OK {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
