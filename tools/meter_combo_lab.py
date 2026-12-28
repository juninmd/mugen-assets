"""Generate meter-combo-lab.json from cards.json.

Usage: python tools/meter_combo_lab.py           # write meter-combo-lab.json
       python tools/meter_combo_lab.py --check   # CI: fail if out of date
Every UMF fighter gets its moves with stable ids, damage `d`, meter cost `c`,
kind `k` and its best cost-effective supers for site/meter-combo-lab.html.
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "meter-combo-lab.json"
METER_MAX = 3000


def _fighter_name(key):
    name = key[:-4] if key.endswith("_UMF") else key
    return name.replace("_", " ")


def _move(index, move):
    return {
        "id": index,
        "n": str(move.get("n", "")),
        "i": str(move.get("i", "")),
        "k": str(move.get("k", "")),
        "d": round(float(move.get("d", 0) or 0), 2),
        "c": int(move.get("c", 0) or 0),
    }


def _best_supers(moves):
    best = []
    for m in moves:
        if m["k"] != "super" or m["c"] <= 0 or m["d"] <= 0:
            continue
        best.append({
            "id": m["id"],
            "n": m["n"],
            "i": m["i"],
            "d": m["d"],
            "c": m["c"],
            "roi": round(m["d"] / (m["c"] / 1000), 2),
        })
    best.sort(key=lambda s: (-round(s["d"] / s["c"], 4), -s["d"], s["n"], s["id"]))
    return best[:3]


def build(root=None):
    root = root or ROOT
    with open(os.path.join(root, "cards.json"), encoding="utf-8") as f:
        cards = json.load(f)
    fighters = []
    all_moves = []
    for key in sorted(cards):
        card = cards[key] or {}
        if not isinstance(card, dict):
            continue
        moves = []
        for index, raw in enumerate(card.get("moves") or []):
            if not isinstance(raw, dict) or raw.get("k") == "movement":
                continue
            moves.append(_move(index, raw))
        all_moves.extend(moves)
        fighters.append({
            "f": key,
            "n": _fighter_name(key),
            "s": str(card.get("series") or ""),
            "color": str(card.get("color") or ""),
            "preview": "previews/umf/" + key + ".png",
            "moves": moves,
            "best_supers": _best_supers(moves),
        })
    costs = sorted({m["c"] for m in all_moves})
    totals = {
        "fighters": len(fighters),
        "moves": len(all_moves),
        "damaging": sum(1 for m in all_moves if m["d"] > 0),
        "costed": sum(1 for m in all_moves if m["c"] > 0),
        "supers": sum(1 for m in all_moves if m["k"] == "super"),
        "meter_max": METER_MAX,
        "costs": costs,
    }
    return {
        "generated_by": "tools/meter_combo_lab.py",
        "version": 1,
        "totals": totals,
        "fighters": fighters,
    }


def render(data):
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def main(argv=None, root=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if meter-combo-lab.json is out of date")
    args = parser.parse_args(argv)
    root = root or ROOT
    text = render(build(root))
    path = os.path.join(root, OUT)
    if args.check:
        try:
            with open(path, encoding="utf-8") as f:
                current = f.read()
        except OSError:
            current = None
        if current != text:
            print(f"{OUT} is out of date; run python tools/meter_combo_lab.py")
            return 1
        print(f"{OUT} is up to date")
        return 0
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
