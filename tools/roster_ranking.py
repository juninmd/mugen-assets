"""Generate roster-ranking.json from cards.json and catalog.json.

Usage: python tools/roster_ranking.py           # write roster-ranking.json
       python tools/roster_ranking.py --check   # CI: fail if roster-ranking.json is out of date
Every UMF fighter gets its stats, move totals, best super and normalized search
text for the site roster ranking.
"""
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ("normal", "special", "super", "movement")
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
MAX_KEYS = ("life", "atk", "def", "walk", "run", "damage", "moves", "forms")


def plain(text):
    """Lowercase, strip accents and turn _/- into spaces, like site/index.html."""
    out = unicodedata.normalize("NFD", str(text or ""))
    out = "".join(ch for ch in out if unicodedata.category(ch) != "Mn").lower()
    return re.sub(r"[_-]+", " ", out)


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return round(value, 2)


def _first(values):
    if isinstance(values, list) and values:
        return _number(values[0])
    return None


def _text(value):
    if isinstance(value, str):
        return value
    return "" if value is None else str(value)


def _damage(move):
    value = _number(move.get("d", 0))
    return 0 if value is None else value


def _empty_roster():
    return {
        "version": 1,
        "totals": {
            "fighters": 0,
            "moves": 0,
            "series": 0,
            "elements": 0,
            "max": {key: 0 for key in MAX_KEYS},
        },
        "series": [],
        "elements": [],
        "fighters": [],
    }


def _load_json(path, label, errors):
    try:
        return json.loads(read_text(path))
    except (OSError, ValueError) as error:
        errors.append(f"bad {label}: {error}")
        return None


def build(root=ROOT):
    """Return (roster-ranking object, errors)."""
    errors = []
    cards = _load_json(os.path.join(root, "cards.json"), "cards.json", errors)
    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json", errors)
    if cards is None or catalog is None:
        return _empty_roster(), errors
    if not isinstance(cards, dict):
        return _empty_roster(), ["bad cards.json: expected an object"]
    if not isinstance(catalog, list):
        return _empty_roster(), ["bad catalog.json: expected a list"]

    catalog_by_name = {}
    for item in catalog:
        if isinstance(item, dict) and item.get("kind") == "umf" and isinstance(item.get("name"), str):
            catalog_by_name[item["name"]] = item

    fighters = []
    for name in sorted(cards):
        if not NAME_RE.fullmatch(name) or ".." in name:
            errors.append(f"unsafe fighter name: {name!r}")
            continue
        entry = catalog_by_name.get(name)
        if entry is None:
            continue
        if not NAME_RE.fullmatch(str(entry.get("name", ""))) or ".." in name:
            errors.append(f"unsafe catalog name: {name!r}")
            continue
        preview = entry.get("preview")
        zip_path = entry.get("zip")
        if preview != f"previews/umf/{name}.png" or zip_path != f"umf/{name}.zip":
            errors.append(f"unsafe preview/zip for {name}: {preview!r}, {zip_path!r}")
            continue
        pack = entry.get("pack")
        if not isinstance(pack, str):
            errors.append(f"bad pack for {name}")
            continue

        card = cards[name]
        if not isinstance(card, dict):
            errors.append(f"bad card for {name}: expected an object")
            continue
        card_moves = card.get("moves") or []
        if not isinstance(card_moves, list):
            errors.append(f"bad moves for {name}: expected a list")
            continue
        card_forms = card.get("forms") or []
        if not isinstance(card_forms, list):
            errors.append(f"bad forms for {name}: expected a list")
            continue

        kinds = {kind: 0 for kind in KINDS}
        moves_count = 0
        damage = 0
        max_hit = 0
        top_super = None
        for move in card_moves:
            if not isinstance(move, dict):
                errors.append(f"bad move for {name}: expected an object")
                continue
            kind = move.get("k")
            if kind not in KINDS:
                errors.append(f"unknown kind for {name}: {kind!r}")
                continue
            moves_count += 1
            kinds[kind] += 1
            hit = _damage(move)
            damage += hit
            if hit > max_hit:
                max_hit = hit
            if kind == "super" and (top_super is None or hit > top_super["d"]):
                top_super = {"i": _text(move.get("i")), "n": _text(move.get("n")), "d": hit}

        series = _text(card.get("series"))
        element = _text(card.get("element"))
        signature = _text(card.get("signature"))
        color = _text(card.get("color"))
        stats = card.get("stats")
        if not isinstance(stats, dict):
            stats = {}
        readable = name[:-4] if name.endswith("_UMF") else name
        readable = readable.replace("_", " ")
        raw = " ".join((name, readable, series, element, signature, pack))
        search = " ".join(plain(raw).split())
        fighter = {
            "f": name,
            "n": readable,
            "t": search,
            "s": series,
            "e": element,
            "sig": signature,
            "color": color,
            "preview": preview,
            "zip": zip_path,
            "pack": pack,
            "bytes": entry.get("bytes", 0),
            "life": _number(stats.get("life")),
            "atk": _number(stats.get("attack")),
            "def": _number(stats.get("defense")),
            "walk": _first(stats.get("walk")),
            "run": _first(stats.get("run")),
            "jump": _first(stats.get("jump")),
            "airJumps": _number(stats.get("airJumps")),
            "airDashes": _number(stats.get("airDashes")),
            "meterRegen": _number(stats.get("meterRegen")),
            "power": _number(stats.get("power")),
            "speed": _number(card.get("speed")),
            "forms": len(card_forms),
            "moves": moves_count,
            "kinds": kinds,
            "damage": round(damage, 2),
            "maxHit": round(max_hit, 2),
            "topSuper": top_super,
        }
        fighters.append(fighter)

    fighters.sort(key=lambda fighter: fighter["f"])
    series_values = sorted({fighter["s"] for fighter in fighters if fighter["s"]})
    element_values = sorted({fighter["e"] for fighter in fighters if fighter["e"]})
    max_values = {}
    for key in MAX_KEYS:
        values = [
            fighter[key]
            for fighter in fighters
            if isinstance(fighter[key], (int, float)) and not isinstance(fighter[key], bool)
        ]
        max_values[key] = round(max(values), 2) if values else 0
    roster = {
        "version": 1,
        "totals": {
            "fighters": len(fighters),
            "moves": sum(fighter["moves"] for fighter in fighters),
            "series": len(series_values),
            "elements": len(element_values),
            "max": max_values,
        },
        "series": series_values,
        "elements": element_values,
        "fighters": fighters,
    }
    return roster, errors


def render(root=ROOT):
    roster, errors = build(root)
    text = json.dumps(roster, sort_keys=True, indent=1, ensure_ascii=False) + "\n"
    return text, roster, errors


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv, root=ROOT):
    text, roster, errors = render(root)
    path = os.path.join(root, "roster-ranking.json")
    current = read_text(path) if os.path.exists(path) else None
    if current != text:
        if "--check" in argv:
            errors.append("out of date: roster-ranking.json (run python tools/roster_ranking.py)")
        elif not errors:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote roster-ranking.json")
    for error in errors:
        print(error)
    if errors:
        print(f"roster-ranking: FAIL ({len(errors)})")
        return 1
    totals = roster["totals"]
    print(
        f"roster-ranking: OK ({totals['fighters']} fighters, {totals['moves']} moves, "
        f"{totals['series']} series)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
