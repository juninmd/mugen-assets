"""Generate bond-map.json from tools/native/bonds, catalog.json and cards.json.

Usage: python tools/bond_map.py           # write bond-map.json
       python tools/bond_map.py --check   # CI: fail if bond-map.json is out of date
Every hosted UMF bond gets both exchanges in English, Portuguese and Spanish;
links involving withheld characters are counted but never published.
"""
import glob
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "native"))
import story  # noqa: E402
from withheld import WITHHELD  # noqa: E402

KIND_ORDER = ("rival", "enemy", "friend", "teammate", "family", "mentor", "love")
KIND_META = {
    "rival": ("Rival", "#ff6b6b"),
    "enemy": ("Inimigo", "#ff9f43"),
    "friend": ("Amigo", "#c6ff3d"),
    "teammate": ("Companheiro de time", "#4dd0e1"),
    "family": ("Família", "#ffd166"),
    "mentor": ("Mestre", "#b388ff"),
    "love": ("Amor", "#ff8ad8"),
}
LANGS = (("en", 0), ("pt", 1), ("es", 2))


def _load_json(path, label, errors):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as error:
        errors.append(f"bad {label}: {error}")
        return None


def _empty_data():
    return {
        "generated_by": "tools/bond_map.py",
        "bonds": 0,
        "lines": 0,
        "omitted": {"bonds": 0, "fighters": 0},
        "kinds": [
            {"kind": kind, "label": KIND_META[kind][0], "color": KIND_META[kind][1], "count": 0}
            for kind in KIND_ORDER
        ],
        "fighters": {},
        "links": [],
    }


def _exchange(first, second):
    return {lang: [first[index], second[index]] for lang, index in LANGS}


def _bond_files(root):
    folder = os.path.join(root, "tools", "native", "bonds")
    return [(os.path.basename(path), path) for path in sorted(glob.glob(os.path.join(folder, "*.toml")))]


def build(root=ROOT):
    """Return (bond-map object, errors)."""
    errors = []
    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json", errors)
    cards = _load_json(os.path.join(root, "cards.json"), "cards.json", errors)
    if catalog is None or cards is None:
        return _empty_data(), errors
    if not isinstance(catalog, list):
        return _empty_data(), [*errors, "bad catalog.json: expected a list"]
    if not isinstance(cards, dict):
        return _empty_data(), [*errors, "bad cards.json: expected an object"]

    umf_by_actor = {}
    for item in catalog:
        if not isinstance(item, dict) or item.get("kind") != "umf":
            continue
        name = item.get("name")
        if isinstance(name, str) and name:
            umf_by_actor[name.removesuffix("_UMF")] = item

    files = _bond_files(root)
    if not files:
        errors.append("no bond files in tools/native/bonds")

    links = []
    omitted_bonds = 0
    omitted_names = set()
    seen = set()

    for source, path in files:
        try:
            document = story.read(path)
        except (OSError, ValueError) as error:
            errors.append(f"{source}: {error}")
            continue
        found = document.get("bond") if isinstance(document, dict) else None
        if not isinstance(found, list):
            errors.append(f"{source}: expected a bond list")
            continue
        for index, bond in enumerate(found):
            where = f"{source}[{index}]"
            before = len(errors)
            if not isinstance(bond, dict):
                errors.append(f"{where}: expected an object")
                continue
            a, b = bond.get("a"), bond.get("b")
            kind = bond.get("kind")
            if not isinstance(a, str) or not a.strip():
                errors.append(f"{where}: invalid a {a!r}")
            if not isinstance(b, str) or not b.strip():
                errors.append(f"{where}: invalid b {b!r}")
            if isinstance(a, str) and isinstance(b, str) and a == b:
                errors.append(f"{where}: a and b are the same fighter")
            if kind not in story.KINDS:
                errors.append(f"{where}: unknown kind {kind!r}")
            if isinstance(a, str) and a.strip() and isinstance(b, str) and b.strip() and kind in story.KINDS:
                key = (*sorted((a, b)), kind)
                if key in seen:
                    errors.append(f"{where}: duplicate bond {a} x {b} ({kind})")
                seen.add(key)
            for turn in story.TURNS:
                lines = bond.get(turn)
                if not isinstance(lines, list):
                    errors.append(f"{where}.{turn}: needs English, Portuguese and Spanish")
                    continue
                problem = story.three_problem(lines, story.LINE)
                if problem:
                    errors.append(f"{where}.{turn}: {problem}")
            for actor in (a, b):
                if not isinstance(actor, str) or not actor.strip() or actor in WITHHELD:
                    continue
                item = umf_by_actor.get(actor)
                if item is None:
                    errors.append(f"{where}: {actor} is not in catalog.json")
                    continue
                if item.get("name") not in cards:
                    errors.append(f"{where}: {actor} is not in cards.json")
                elif not isinstance(cards[item["name"]], dict):
                    errors.append(f"{where}: bad card for {actor}")
            if isinstance(a, str) and isinstance(b, str):
                withheld = {actor for actor in (a, b) if actor in WITHHELD}
                if withheld:
                    omitted_bonds += 1
                    omitted_names.update(withheld)
            if len(errors) != before:
                continue
            if a in WITHHELD or b in WITHHELD:
                continue
            links.append({
                "a": a,
                "b": b,
                "kind": kind,
                "source": source,
                "exchanges": [
                    _exchange(bond["a_opens"], bond["b_answers"]),
                    _exchange(bond["b_opens"], bond["a_answers"]),
                ],
            })

    links.sort(key=lambda link: (link["a"], link["b"], link["kind"]))
    degree = Counter()
    kind_counts = {}
    for link in links:
        for actor in (link["a"], link["b"]):
            degree[actor] += 1
            kind_counts.setdefault(actor, Counter())[link["kind"]] += 1

    fighters = {}
    for actor in sorted(degree):
        item = umf_by_actor[actor]
        card = cards[item["name"]]
        fighters[actor] = {
            "id": f"umf/{actor}_UMF",
            "title": item.get("title") or actor.replace("_", " "),
            "pack": item.get("pack") if isinstance(item.get("pack"), str) else "",
            "preview": item.get("preview") if isinstance(item.get("preview"), str) else "",
            "color": card.get("color") if isinstance(card.get("color"), str) else "",
            "element": card.get("element") if isinstance(card.get("element"), str) else None,
            "series": card.get("series") if isinstance(card.get("series"), str) else "",
            "degree": degree[actor],
            "kinds": dict(sorted(kind_counts[actor].items())),
        }

    link_kinds = Counter(link["kind"] for link in links)
    data = {
        "generated_by": "tools/bond_map.py",
        "bonds": len(links),
        "lines": len(links) * len(story.TURNS) * len(LANGS),
        "omitted": {"bonds": omitted_bonds, "fighters": len(omitted_names)},
        "kinds": [
            {"kind": kind, "label": KIND_META[kind][0], "color": KIND_META[kind][1], "count": link_kinds[kind]}
            for kind in KIND_ORDER
        ],
        "fighters": fighters,
        "links": links,
    }
    return data, errors


def render(root=ROOT):
    """Return the deterministic UTF-8 JSON text for bond-map.json."""
    data, _errors = build(root)
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv, root=ROOT):
    data, errors = build(root)
    text = json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"
    path = os.path.join(root, "bond-map.json")
    current = read_text(path) if os.path.exists(path) else None
    if current != text:
        if "--check" in argv:
            errors.append("out of date: bond-map.json (run python tools/bond_map.py)")
        elif not errors:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote bond-map.json")
    for error in errors:
        print(error)
    if errors:
        print(f"bond-map: FAIL ({len(errors)})")
        return 1
    print(f"bond-map: OK ({data['bonds']} bonds, {len(data['fighters'])} fighters, {data['lines']} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
