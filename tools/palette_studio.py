"""Generate palette-studio.json from the UMF fighter JSONs, cards.json and catalog.json.

Usage: python tools/palette_studio.py           # write palette-studio.json
       python tools/palette_studio.py --check   # CI: fail if palette-studio.json is out of date
Each fighter keeps its named colorway palettes (slot -> #rrggbb), base color,
series, preview and awakening accent for site/palettes.html.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog import zips  # noqa: E402
from cards import load_card  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
SLOTS = (
    "hair", "top", "top2", "pants", "glove", "boot", "belt", "cloth",
    "trim", "aura", "energy", "accent", "eye", "skin", "undershirt",
    "wrap", "hilt", "metal", "legs", "mask", "visor", "hat", "horn",
    "weapon",
)


def _hex(value):
    if isinstance(value, str) and HEX_RE.match(value):
        return value.lower()
    return None


def _readable(name):
    readable = name[:-4] if name.endswith("_UMF") else name
    return readable.replace("_", " ")


def _palette(raw):
    """Keep valid hex slots, ordered canonically then by remaining key."""
    if not isinstance(raw, dict):
        return {}
    keys = [slot for slot in SLOTS if slot in raw]
    keys += sorted(str(k) for k in raw if k not in SLOTS)
    out = {}
    for slot in keys:
        color = _hex(raw.get(slot))
        if color:
            out[slot] = color
    return out


def _awakening_accent(fighter):
    awakening = fighter.get("awakening")
    if not isinstance(awakening, dict):
        return None
    return _hex(awakening.get("accent")) or _hex(awakening.get("color"))


def _load_json(path, label):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        raise ValueError(f"bad {label}: {exc}") from exc


def build(root=None):
    """Return the palette-studio object for root (defaults to the repository)."""
    root = root or ROOT
    cards = _load_json(os.path.join(root, "cards.json"), "cards.json")
    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json")
    if not isinstance(cards, dict):
        raise ValueError("bad cards.json: expected an object")
    if not isinstance(catalog, list):
        raise ValueError("bad catalog.json: expected a list")
    catalog_by_name = {}
    for entry in catalog:
        if isinstance(entry, dict) and entry.get("kind") == "umf" and isinstance(entry.get("name"), str):
            catalog_by_name[entry["name"]] = entry

    fighters = []
    slot_names = set()
    series_names = set()
    palette_count = 0
    for name in zips(root, "umf"):
        path = os.path.join(root, "umf", name + ".zip")
        fighter = load_card(path)
        raw_palettes = fighter.get("palettes")
        if not isinstance(raw_palettes, list):
            continue
        palettes = []
        for raw in raw_palettes:
            palette = _palette(raw)
            if palette:
                palettes.append(palette)
                palette_count += 1
                slot_names.update(palette)
        if not palettes:
            continue
        card = cards.get(name) if isinstance(cards.get(name), dict) else {}
        entry = catalog_by_name.get(name, {})
        series = card.get("series") if isinstance(card.get("series"), str) else ""
        if series:
            series_names.add(series)
        fighters.append({
            "f": name,
            "n": _readable(name),
            "s": series,
            "color": _hex(card.get("color")) or "",
            "preview": entry.get("preview") if isinstance(entry.get("preview"), str) else "",
            "awakening_accent": _awakening_accent(fighter),
            "palettes": palettes,
        })

    return {
        "generated_by": "tools/palette_studio.py",
        "version": 1,
        "totals": {
            "fighters": len(fighters),
            "palettes": palette_count,
            "slots": len(slot_names),
            "series": len(series_names),
        },
        "fighters": fighters,
    }


def render(data):
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def main(argv=None, root=None):
    argv = list(argv or [])
    root = root or ROOT
    check = "--check" in argv
    try:
        data = build(root)
    except (OSError, ValueError, FileNotFoundError) as exc:
        print(f"palette-studio.json: FAIL ({exc})")
        return 1
    text = render(data)
    path = os.path.join(root, "palette-studio.json")
    try:
        with open(path, encoding="utf-8", newline="") as f:
            current = f.read()
    except OSError:
        current = None
    if check:
        if current == text:
            print("palette-studio.json is up to date")
            return 0
        print("palette-studio.json is out of date; run python tools/palette_studio.py")
        return 1
    if current != text:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote palette-studio.json")
    else:
        print("palette-studio.json is up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
