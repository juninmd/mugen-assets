"""Generate voice-lines.json from the native stories, words, cards and catalog.

Usage: python tools/voice_lines.py           # write voice-lines.json
       python tools/voice_lines.py --check   # CI: fail if voice-lines.json is out of date
Every hosted UMF fighter gets its motive and opening, taunt, win and defeat lines
in Portuguese, English and Spanish. Withheld characters never enter the artifact.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "native"))
import story  # noqa: E402
from withheld import WITHHELD  # noqa: E402

NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
LANGUAGES = [
    {"id": "pt", "label": "Português"}, {"id": "en", "label": "English"},
    {"id": "es", "label": "Español"},
]
MOMENTS = [("intro", "Abertura"), ("taunt", "Provocação"), ("win", "Vitória"), ("low", "Derrota")]
LANG_KEYS = ("en", "pt", "es")


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _text(value):
    return value if isinstance(value, str) else ("" if value is None else str(value))


def _safe(value):
    if not isinstance(value, str) or ".." in value or "javascript:" in value.lower():
        return False
    return not any(ord(ch) < 32 or ord(ch) == 127 for ch in value)


def _load_json(path, label, errors):
    try:
        return json.loads(read_text(path))
    except (OSError, ValueError) as error:
        errors.append(f"bad {label}: {error}")
        return None


def _trio_error(value, limit, label):
    if not isinstance(value, list):
        return f"{label}: needs English, Portuguese and Spanish"
    problem = story.three_problem(value, limit)
    return f"{label}: {problem}" if problem else None


def _empty_data():
    return {
        "generated_by": "tools/voice_lines.py", "languages": list(LANGUAGES), "moments": [],
        "totals": {"fighters": 0, "pairs": 0, "lines": 0, "motives": 0,
                   "omitted": {"fighters": 0, "pairs": 0, "lines": 0, "motives": 0}},
        "fighters": {},
    }


def _source_files(root):
    native = os.path.join(root, "tools", "native")
    stories = sorted(glob.glob(os.path.join(native, "stories", "*.toml")))
    words = sorted(glob.glob(os.path.join(native, "words", "*.toml")))
    return stories + words


def _fighter_record(name, story_data, card, entry):
    fid = f"{name}_UMF"
    preview, zip_path = entry.get("preview"), entry.get("zip")
    if preview != f"previews/umf/{fid}.png" or zip_path != f"umf/{fid}.zip":
        return None, f"unsafe preview/zip for {name}: {preview!r}, {zip_path!r}"
    fields = {
        "title": entry.get("title"), "pack": entry.get("pack"),
        "preview": preview, "zip": zip_path,
        "series": _text(card.get("series")), "element": _text(card.get("element")),
        "color": _text(card.get("color")),
    }
    required = {"title", "pack", "preview", "zip"}
    for key, value in fields.items():
        if not _safe(value) or (key in required and not value):
            return None, f"unsafe {key} for {name}: {value!r}"

    local = []
    motive = story_data.get("motive")
    problem = _trio_error(motive, story.MOTIVE, f"{name}: motive")
    if problem:
        local.append(problem)

    lines = story_data.get("lines")
    built = []
    if not isinstance(lines, dict):
        local.append(f"{name}: missing lines")
    else:
        if set(lines) != set(story.COUNTS):
            local.append(f"{name}: lines must have exactly {sorted(story.COUNTS)}")
        for kind, count in story.COUNTS.items():
            pairs = lines.get(kind)
            if not isinstance(pairs, list) or len(pairs) != count:
                local.append(f"{name}: {kind} needs {count} lines")
                continue
            for slot, pair in enumerate(pairs, 1):
                problem = _trio_error(pair, story.LINE, f"{name}: {kind}[{slot}]")
                if problem:
                    local.append(problem)
                    continue
                built.append({
                    "moment": kind,
                    "slot": slot,
                    "en": pair[0],
                    "pt": pair[1],
                    "es": pair[2],
                })
    if local:
        return None, local

    record = {
        "id": f"umf/{fid}",
        "title": fields["title"],
        "preview": fields["preview"],
        "zip": fields["zip"],
        "pack": fields["pack"],
        "bytes": entry.get("bytes", 0),
        "series": fields["series"],
        "element": fields["element"],
        "color": fields["color"],
        "motive": {key: motive[index] for index, key in enumerate(LANG_KEYS)},
        "lines": built,
    }
    return record, None


def build(root=ROOT):
    """Return (voice-lines object, errors)."""
    errors = []
    cards = _load_json(os.path.join(root, "cards.json"), "cards.json", errors)
    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json", errors)
    data = _empty_data()
    pairs_per_fighter = sum(story.COUNTS.values())
    if cards is None or catalog is None:
        return data, errors
    if not isinstance(cards, dict):
        return data, ["bad cards.json: expected an object"]
    if not isinstance(catalog, list):
        return data, ["bad catalog.json: expected a list"]

    catalog_by_name = {}
    for item in catalog:
        if (
            isinstance(item, dict)
            and item.get("kind") == "umf"
            and isinstance(item.get("name"), str)
        ):
            catalog_by_name[item["name"]] = item

    fighters = {}
    seen = set()
    omitted = 0
    for path in _source_files(root):
        name = os.path.basename(path)[:-5]
        if name in seen:
            continue
        seen.add(name)
        if name in WITHHELD:
            omitted += 1
            continue
        if not NAME_RE.fullmatch(name) or ".." in name:
            errors.append(f"unsafe fighter name: {name!r}")
            continue
        fid = f"{name}_UMF"
        if fid not in cards:
            errors.append(f"missing card for {name}: {fid}")
            continue
        if fid not in catalog_by_name:
            errors.append(f"missing catalog entry for {name}: {fid}")
            continue
        card = cards[fid]
        if not isinstance(card, dict):
            errors.append(f"bad card for {name}: expected an object")
            continue
        try:
            story_data = story.read(path)
        except (OSError, ValueError) as error:
            errors.append(f"bad story for {name}: {error}")
            continue
        record, problem = _fighter_record(name, story_data, card, catalog_by_name[fid])
        if problem:
            if isinstance(problem, list):
                errors.extend(problem)
            else:
                errors.append(problem)
            continue
        fighters[name] = record

    fighters = dict(sorted(fighters.items()))
    pairs = sum(len(record["lines"]) for record in fighters.values())
    omitted_pairs = omitted * pairs_per_fighter
    data["moments"] = [
        {"id": key, "label": label, "pairs": story.COUNTS.get(key, 0)}
        for key, label in MOMENTS
    ]
    data["totals"] = {
        "fighters": len(fighters),
        "pairs": pairs,
        "lines": pairs * len(LANG_KEYS),
        "motives": len(fighters) * len(LANG_KEYS),
        "omitted": {
            "fighters": omitted,
            "pairs": omitted_pairs,
            "lines": omitted_pairs * len(LANG_KEYS),
            "motives": omitted * len(LANG_KEYS),
        },
    }
    data["fighters"] = fighters
    return data, errors


def render(data):
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def main(argv, root=ROOT):
    data, errors = build(root)
    text = render(data)
    path = os.path.join(root, "voice-lines.json")
    current = read_text(path) if os.path.exists(path) else None
    if current != text:
        if "--check" in argv:
            errors.append("out of date: voice-lines.json (run python tools/voice_lines.py)")
        elif not errors:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
    for error in errors:
        print(error)
    if errors:
        print(f"voice-lines: FAIL ({len(errors)})")
        return 1
    totals = data["totals"]
    print(
        f"voice-lines: OK ({totals['fighters']} fighters, {totals['pairs']} pairs, "
        f"{totals['lines']} lines, {totals['motives']} motives)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
