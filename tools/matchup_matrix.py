"""Generate matchup-matrix.json from tools/native/specs and roster-ranking.json.

Usage: python tools/matchup_matrix.py           # write matchup-matrix.json
       python tools/matchup_matrix.py --check   # CI: fail if matchup-matrix.json is out of date
       python tools/matchup_matrix.py --out P   # write to P instead of the repo file
Every native UMF fighter gets its element, weakness, passive, archetype, style,
tags and the counter relationships derived from element x weak.
"""
import argparse
import glob
import json
import os
import re
import sys
import tomllib
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ELEMENTS = ("fire", "lightning", "light", "dark", "earth", "wind", "water", "ice")
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{3,8}$")


def _text(value):
    if isinstance(value, str):
        return value
    return "" if value is None else str(value)


def _title_pt(title, fallback):
    if isinstance(title, list) and len(title) > 1 and _text(title[1]).strip():
        return _text(title[1]).strip()
    if isinstance(title, list) and title:
        return _text(title[0]).strip() or fallback
    if isinstance(title, str) and title.strip():
        return title.strip()
    return fallback


def _safe_preview(value, fighter):
    expected = f"previews/umf/{fighter}.png"
    if isinstance(value, str) and value == expected and NAME_RE.fullmatch(fighter) and ".." not in fighter:
        return value
    return expected


def _load_ranking(path, errors):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as error:
        errors.append(f"bad roster-ranking.json: {error}")
        return {}
    if not isinstance(data, dict) or not isinstance(data.get("fighters"), list):
        errors.append("bad roster-ranking.json: expected an object with fighters")
        return {}
    by_name = {}
    for item in data["fighters"]:
        if isinstance(item, dict) and isinstance(item.get("f"), str):
            by_name[item["f"]] = item
    return by_name


def _empty_data():
    return {
        "version": 1,
        "generated_by": "tools/matchup_matrix.py",
        "totals": {"fighters": 0, "elements": len(ELEMENTS), "cells": len(ELEMENTS) ** 2},
        "elements": list(ELEMENTS),
        "matrix": {atk: {defe: 0 for defe in ELEMENTS} for atk in ELEMENTS},
        "fighters": [],
    }


def build(specs_dir, ranking_path):
    """Return (matchup-matrix object, errors) from specs/*.toml and roster-ranking.json."""
    errors = []
    ranking = _load_ranking(ranking_path, errors)
    paths = sorted(glob.glob(os.path.join(specs_dir, "*.toml")))
    if not paths:
        errors.append(f"no specs in {specs_dir}")
        return _empty_data(), errors

    fighters = []
    for path in paths:
        label = os.path.basename(path)
        stem = label[:-5]
        fighter = f"{stem}_UMF"
        if not NAME_RE.fullmatch(fighter) or ".." in fighter:
            errors.append(f"unsafe fighter name: {stem!r}")
            continue
        try:
            with open(path, "rb") as fh:
                spec = tomllib.load(fh)
        except (OSError, ValueError) as error:
            errors.append(f"bad spec {label}: {error}")
            continue
        if not isinstance(spec, dict):
            errors.append(f"bad spec {label}: expected a table")
            continue
        element = _text(spec.get("element")).strip().lower()
        weak = _text(spec.get("weak")).strip().lower()
        if element not in ELEMENTS:
            errors.append(f"{label}: unknown element {element!r}")
            continue
        if weak not in ELEMENTS:
            errors.append(f"{label}: unknown weak {weak!r}")
            continue
        balance = spec.get("balance") if isinstance(spec.get("balance"), dict) else {}
        entry = ranking.get(fighter, {})
        name = _text(entry.get("n")).strip() or _text(spec.get("name")).strip() or stem.replace("_", " ")
        tags = spec.get("tags") if isinstance(spec.get("tags"), list) else []
        color = _text(entry.get("color")).strip()
        if not COLOR_RE.fullmatch(color):
            color = _text(spec.get("color")).strip()
        if not COLOR_RE.fullmatch(color):
            color = "#c6ff3d"
        fighters.append({
            "f": fighter,
            "n": name,
            "element": element,
            "weak": weak,
            "passive": _text(spec.get("passive")).strip(),
            "archetype": _text(balance.get("archetype")).strip(),
            "style": _text(spec.get("style")).strip(),
            "tags": [_text(tag) for tag in tags if _text(tag).strip()],
            "align": _text(spec.get("align")).strip(),
            "title_pt": _title_pt(spec.get("title"), name),
            "preview": _safe_preview(entry.get("preview"), fighter),
            "color": color,
        })

    fighters.sort(key=lambda item: item["f"])
    by_element = defaultdict(list)
    by_weak = defaultdict(list)
    matrix = {atk: {defe: 0 for defe in ELEMENTS} for atk in ELEMENTS}
    for item in fighters:
        by_element[item["element"]].append(item["f"])
        by_weak[item["weak"]].append(item["f"])
        # row = element that attacks (the fighter's weakness), column = defender element
        matrix[item["weak"]][item["element"]] += 1
    for item in fighters:
        countered_by = sorted(name for name in by_element[item["weak"]] if name != item["f"])
        counters = sorted(name for name in by_weak[item["element"]] if name != item["f"])
        item["counteredBy"] = countered_by
        item["counters"] = counters
        item["threatCount"] = len(countered_by)
        item["targetCount"] = len(counters)

    data = {
        "version": 1,
        "generated_by": "tools/matchup_matrix.py",
        "totals": {
            "fighters": len(fighters),
            "elements": len(ELEMENTS),
            "cells": len(ELEMENTS) ** 2,
        },
        "elements": list(ELEMENTS),
        "matrix": matrix,
        "fighters": fighters,
    }
    return data, errors


def render(specs_dir, ranking_path):
    data, errors = build(specs_dir, ranking_path)
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n", data, errors


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description="Generate matchup-matrix.json from native specs.")
    parser.add_argument("--check", action="store_true", help="fail when matchup-matrix.json is out of date")
    parser.add_argument("--write", action="store_true", help="write matchup-matrix.json (default)")
    parser.add_argument("--out", help="write the JSON to this path instead of the repo file")
    args = parser.parse_args(argv)

    specs_dir = os.path.join(root, "tools", "native", "specs")
    ranking_path = os.path.join(root, "roster-ranking.json")
    text, data, errors = render(specs_dir, ranking_path)
    target = args.out or os.path.join(root, "matchup-matrix.json")
    if args.check:
        current = read_text(target) if os.path.exists(target) else None
        if current != text:
            errors.append(f"out of date: {os.path.basename(target)} (run python tools/matchup_matrix.py)")
    elif not errors:
        parent = os.path.dirname(os.path.abspath(target))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print(f"wrote {os.path.relpath(target, root) if target.startswith(root) else target}")

    for error in errors:
        print(error)
    if errors:
        print(f"matchup-matrix: FAIL ({len(errors)})")
        return 1
    totals = data["totals"]
    print(f"matchup-matrix: OK ({totals['fighters']} fighters, {totals['elements']} elements, {totals['cells']} cells)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
