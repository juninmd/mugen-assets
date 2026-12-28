"""Generate move-index.json from cards.json and catalog.json.

Usage: python tools/move_index.py           # write move-index.json
       python tools/move_index.py --check   # CI: fail if move-index.json is out of date
Every UMF move gets its original command, numpad command, kind, damage, cost,
fighter pack, preview, zip and normalized search text for site/moves.html.
"""
import json
import os
import re
import sys
import unicodedata
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ("normal", "special", "super", "movement")
DIRECTIONS = {"F": "6", "B": "4", "D": "2", "U": "8", "DF": "3", "DB": "1", "UF": "9", "UB": "7"}
BUTTONS = {"a", "b", "c", "x", "y", "z"}
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
NUMPAD_RE = re.compile(r"^[~$0-9a-z+, ]*$")


def plain(text):
    """Lowercase, strip accents and turn _/- into spaces, like site/index.html."""
    out = unicodedata.normalize("NFD", str(text or ""))
    out = "".join(ch for ch in out if unicodedata.category(ch) != "Mn").lower()
    return re.sub(r"[_-]+", " ", out)


def _map_part(part):
    if part in DIRECTIONS:
        return DIRECTIONS[part]
    if part in BUTTONS:
        return part
    raise ValueError(f"unknown input token: {part!r}")


def numpad(command):
    """Convert a MUGEN-style command (``~D, DF, F, x``) to numpad (``~236x``)."""
    text = str(command or "").strip()
    if not text:
        return ""
    tokens = [token.strip() for token in text.split(",")]
    if any(not token for token in tokens):
        raise ValueError(f"empty input token: {command!r}")

    out = ""
    break_next = False
    for index, token in enumerate(tokens):
        prefix = ""
        rest = token
        if rest.startswith("~"):
            if index:
                raise ValueError(f"misplaced ~ in: {command!r}")
            prefix += "~"
            rest = rest[1:].strip()
        charge = re.match(r"^(\d+)\$(.*)$", rest)
        if charge:
            prefix += charge.group(1) + "$"
            rest = charge.group(2).strip()
        if not rest:
            raise ValueError(f"missing input token in: {command!r}")
        parts = [part.strip() for part in rest.split("+")]
        if any(not part for part in parts):
            raise ValueError(f"empty button in: {command!r}")
        mapped = "+".join(_map_part(part) for part in parts)
        if out and (break_next or "$" in prefix):
            out += ", "
        out += prefix + mapped
        break_next = len(parts) > 1 or "$" in prefix
    return out


def _search_text(fighter, move, command, numpad_cmd, pack):
    raw = " ".join([fighter, move, command.replace(",", " "), numpad_cmd.replace(",", " "), pack])
    return " ".join(plain(raw).split())


def _empty_index():
    return {
        "version": 1,
        "totals": {
            "fighters": 0,
            "moves": 0,
            "numpadCommands": 0,
            "kinds": {kind: 0 for kind in sorted(KINDS)},
        },
        "commands": [],
        "moves": [],
    }


def _load_json(path, label, errors):
    try:
        return json.loads(read_text(path))
    except (OSError, ValueError) as error:
        errors.append(f"bad {label}: {error}")
        return None


def build(root=ROOT):
    """Return (move-index object, errors)."""
    errors = []
    cards = _load_json(os.path.join(root, "cards.json"), "cards.json", errors)
    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json", errors)
    if cards is None or catalog is None:
        return _empty_index(), errors
    if not isinstance(cards, dict):
        return _empty_index(), ["bad cards.json: expected an object"]
    if not isinstance(catalog, list):
        return _empty_index(), ["bad catalog.json: expected a list"]

    catalog_by_name = {}
    for item in catalog:
        if isinstance(item, dict) and item.get("kind") == "umf" and isinstance(item.get("name"), str):
            catalog_by_name[item["name"]] = item

    moves = []
    fighters = 0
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
        fighters += 1

        for move in card_moves:
            if not isinstance(move, dict):
                errors.append(f"bad move for {name}: expected an object")
                continue
            kind = move.get("k")
            if kind not in KINDS:
                errors.append(f"unknown kind for {name}: {kind!r}")
                continue
            move_name = move.get("n")
            move_name = move_name if isinstance(move_name, str) else ("" if move_name is None else str(move_name))
            raw_input = move.get("i")
            command = raw_input if isinstance(raw_input, str) else ("" if raw_input is None else str(raw_input))
            try:
                numpad_cmd = numpad(command)
            except ValueError as error:
                errors.append(f"bad input for {name}/{move_name}: {error}")
                continue
            if not NUMPAD_RE.fullmatch(numpad_cmd):
                errors.append(f"unsafe numpad command for {name}/{move_name}: {numpad_cmd!r}")
                continue
            moves.append({
                "f": name,
                "n": move_name,
                "i": command,
                "p": numpad_cmd,
                "k": kind,
                "d": move.get("d", 0),
                "c": move.get("c", 0),
                "pack": pack,
                "preview": preview,
                "zip": zip_path,
                "t": _search_text(name, move_name, command, numpad_cmd, pack),
            })

    moves.sort(key=lambda move: (move["f"], move["i"], move["n"], move["k"]))
    counts = Counter(move["p"] for move in moves)
    commands = [{"p": command, "n": count} for command, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]
    kinds = Counter(move["k"] for move in moves)
    index = {
        "version": 1,
        "totals": {
            "fighters": fighters,
            "moves": len(moves),
            "numpadCommands": len(commands),
            "kinds": {kind: kinds[kind] for kind in sorted(KINDS)},
        },
        "commands": commands,
        "moves": moves,
    }
    return index, errors


def render(root=ROOT):
    index, errors = build(root)
    text = json.dumps(index, sort_keys=True, indent=1, ensure_ascii=False) + "\n"
    return text, index, errors


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv, root=ROOT):
    text, index, errors = render(root)
    path = os.path.join(root, "move-index.json")
    current = read_text(path) if os.path.exists(path) else None
    if current != text:
        if "--check" in argv:
            errors.append("out of date: move-index.json (run python tools/move_index.py)")
        elif not errors:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote move-index.json")
    for error in errors:
        print(error)
    if errors:
        print(f"move-index: FAIL ({len(errors)})")
        return 1
    totals = index["totals"]
    print(
        f"move-index: OK ({totals['fighters']} fighters, {totals['moves']} moves, "
        f"{totals['numpadCommands']} commands)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
