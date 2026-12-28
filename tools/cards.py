"""Generate cards.json from the UMF fighter JSONs inside umf/*.zip.

Usage: python tools/cards.py           # write cards.json
       python tools/cards.py --check   # CI: fail if cards.json is out of date
Each card keeps the stats, passives, signature, command sheet and forms the
gallery shows in the fighter detail dialog.
"""
import json
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog import zips  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAT_KEYS = ("life", "attack", "defense", "walk", "run", "jump", "airJumps", "airDashes", "power")


def load_card(path):
    """Read the single <Name>/<id>.json fighter from a umf/<Name>.zip."""
    name = os.path.splitext(os.path.basename(path))[0]
    with zipfile.ZipFile(path) as zf:
        lower = {n.replace("\\", "/").lower(): n for n in zf.namelist()}
        jsons = sorted(k for k in lower if k.count("/") == 1 and k.startswith(name.lower() + "/") and k.endswith(".json"))
        if len(jsons) != 1:
            raise ValueError(f"expected one {name}/<id>.json, found {len(jsons)}")
        fighter = json.loads(zf.read(lower[jsons[0]]))
    if not isinstance(fighter, dict):
        raise ValueError(f"{jsons[0]} is not a fighter object")
    return fighter


def card(fighter):
    """Compact card of one UMF fighter for site/index.html."""
    source = fighter.get("stats") or {}
    stats = {key: source[key] for key in STAT_KEYS if key in source}
    passives = fighter.get("passives") or {}
    if passives.get("meterRegen") is not None:
        stats["meterRegen"] = passives["meterRegen"]

    moves = []
    for move in fighter.get("moves") or []:
        hits = move.get("hits") or []
        entry = {
            "n": move.get("name", ""),
            "i": move.get("input", ""),
            "k": move.get("kind", ""),
            "d": round(sum(hit.get("damage", 0) for hit in hits), 2),
        }
        if move.get("cost"):
            entry["c"] = move["cost"]
        moves.append(entry)

    forms = []
    for form in (fighter.get("abilities") or {}).get("forms") or []:
        forms.append({
            "n": form.get("name", ""),
            "c": form.get("cost"),
            "i": form.get("input", ""),
            "m": len(form.get("moves") or []),
        })

    out = {
        "stats": stats,
        "element": fighter.get("element"),
        "color": fighter.get("color"),
        "series": fighter.get("series"),
        "speed": fighter.get("speed"),
        "moves": moves,
        "forms": forms,
    }
    signature = passives.get("signature")
    if isinstance(signature, dict) and signature.get("name"):
        out["signature"] = signature["name"]
    return out


def build(root=ROOT):
    """Return ({zip name: card}, errors)."""
    cards, errors = {}, []
    for name in zips(root, "umf"):
        path = os.path.join(root, "umf", name + ".zip")
        try:
            cards[name] = card(load_card(path))
        except (OSError, zipfile.BadZipFile, ValueError) as e:
            errors.append(f"bad fighter zip: umf/{name}.zip ({e})")
    return cards, errors


def render(root=ROOT):
    cards, errors = build(root)
    text = json.dumps(cards, sort_keys=True, indent=1, ensure_ascii=False) + "\n"
    return text, cards, errors


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv, root=ROOT):
    text, cards, errors = render(root)
    path = os.path.join(root, "cards.json")
    current = read_text(path) if os.path.exists(path) else None
    if current != text:
        if "--check" in argv:
            errors.append("out of date: cards.json (run python tools/cards.py)")
        elif not errors:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote cards.json")
    for e in errors:
        print(e)
    if errors:
        print(f"cards: FAIL ({len(errors)})")
        return 1
    moves = sum(len(c["moves"]) for c in cards.values())
    forms = sum(len(c["forms"]) for c in cards.values())
    print(f"cards: OK ({len(cards)} fighters, {moves} moves, {forms} forms)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
