"""Generate evolution-tree.json from ladders, cards.json and catalog.json.

Usage: python tools/evolution_tree.py           # write evolution-tree.json
       python tools/evolution_tree.py --check   # CI: fail if evolution-tree.json is out of date
Every transformation ladder becomes a chain with step costs, cumulative meter,
required zips, trilingual lines and the full form catalogue for site/evolution.html.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "native"))
from ladder import ladder_problems, ladders, steps_after  # noqa: E402
from story import AURAS, EMBLEMS, LINE, three_problem  # noqa: E402
from withheld import WITHHELD  # noqa: E402

NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
LANGUAGES = [{"id": "pt", "label": "Português"}, {"id": "en", "label": "English"}, {"id": "es", "label": "Español"}]
TOTAL_KEYS = ("chains", "chain_zips", "chain_bytes", "steps", "lines", "dependent_zips", "forms", "fighters", "cost_overrides")


def _empty():
    return {"generated_by": "tools/evolution_tree.py", "totals": {key: 0 for key in TOTAL_KEYS},
            "languages": LANGUAGES, "chains": [], "dependencies": {}, "forms": []}


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _load_json(path, label, errors):
    try:
        return json.loads(read_text(path))
    except (OSError, ValueError) as error:
        errors.append(f"bad {label}: {error}")
        return None


def _number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _safe_pack(pack):
    return isinstance(pack, str) and bool(pack.strip()) and ".." not in pack and not pack.startswith(("/", "\\")) and "\\" not in pack


def _entry(name, catalog_by_name, errors):
    """Read-only catalog entry for <name>_UMF with safe preview/zip/pack paths."""
    key = f"{name}_UMF"
    if not NAME_RE.fullmatch(name) or ".." in name:
        errors.append(f"unsafe fighter name: {name!r}")
        return None
    entry = catalog_by_name.get(key)
    if entry is None:
        errors.append(f"missing catalog entry for {key}")
        return None
    if entry.get("kind") != "umf":
        errors.append(f"{key}: catalog kind is {entry.get('kind')!r}, not 'umf'")
        return None
    preview, zip_path, pack = entry.get("preview"), entry.get("zip"), entry.get("pack")
    if preview != f"previews/umf/{key}.png" or zip_path != f"umf/{key}.zip":
        errors.append(f"unsafe preview/zip for {key}: {preview!r}, {zip_path!r}")
        return None
    if not _safe_pack(pack):
        errors.append(f"unsafe pack for {key}: {pack!r}")
        return None
    if _number(entry.get("bytes")) is None:
        errors.append(f"bad bytes for {key}: {entry.get('bytes')!r}")
        return None
    return entry


def _step_line(step):
    line = step.get("line")
    return {"en": line[0], "pt": line[1], "es": line[2]} if isinstance(line, list) and len(line) == 3 else None


def build(root=ROOT, found=None):
    """Return (evolution-tree object, errors)."""
    errors = []
    cards = _load_json(os.path.join(root, "cards.json"), "cards.json", errors)
    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json", errors)
    if cards is None or catalog is None:
        return _empty(), errors
    if not isinstance(cards, dict):
        return _empty(), ["bad cards.json: expected an object"]
    if not isinstance(catalog, list):
        return _empty(), ["bad catalog.json: expected a list"]
    catalog_by_name = {item["name"]: item for item in catalog if isinstance(item, dict) and isinstance(item.get("name"), str)}
    cards_keys = {name[:-4] for name in cards if isinstance(name, str) and name.endswith("_UMF")}
    found = ladders() if found is None else found
    errors.extend(ladder_problems(found, cards_keys))

    chains, dependencies, form_chain, override_count = [], {}, {}, 0
    for ladder in found:
        steps = ladder.get("step") if isinstance(ladder, dict) else None
        if not isinstance(steps, list) or not steps:
            errors.append("ladder has no steps")
            continue
        base_name = steps[0].get("fighter") if isinstance(steps[0], dict) else None
        if not isinstance(base_name, str) or not base_name:
            errors.append("ladder base has no fighter")
            continue
        if any(isinstance(step, dict) and step.get("fighter") in WITHHELD for step in steps) or base_name in WITHHELD:
            errors.append(f"withheld fighter in ladder: {base_name}")
            continue
        for n, step in enumerate(steps):
            if not isinstance(step, dict):
                errors.append(f"bad step in {base_name}")
                continue
            if "line" in step and (problem := three_problem(step["line"], LINE)):
                errors.append(f"{step.get('fighter')}: line {problem}")
            if n and (not isinstance(step.get("name"), str) or _number(step.get("cost")) is None):
                errors.append(f"{step.get('fighter')}: step needs name and cost")
            if n and (step.get("element") not in AURAS or step.get("emblem") not in EMBLEMS):
                errors.append(f"{step.get('fighter')}: unknown element or emblem")

        base_id = f"{base_name}_UMF"
        if not isinstance(cards.get(base_id), dict):
            errors.append(f"missing card for {base_id}")
            continue
        power = _number((cards[base_id].get("stats") or {}).get("power"))
        if power is None or power <= 0:
            errors.append(f"{base_id}: missing stats.power")
            continue
        total_cost = sum(_number(s.get("cost")) or 0 for s in steps_after(base_name, [ladder]))
        if total_cost > power:
            errors.append(f"{base_name}: chain costs {total_cost} > full bar {power}")

        chain_steps, chain_ids, chain_bytes, cumulative, bad = [], [], 0, 0, False
        overrides = ladder.get("cost") if isinstance(ladder.get("cost"), dict) else {}
        override_count += len(overrides)
        for n, step in enumerate(steps):
            fighter = step.get("fighter") if isinstance(step, dict) else None
            if not isinstance(fighter, str) or not fighter:
                errors.append(f"{base_name}: step without fighter")
                bad = True
                continue
            entry = _entry(fighter, catalog_by_name, errors)
            if entry is None:
                bad = True
                continue
            step_id = f"umf/{fighter}_UMF"
            chain_ids.append(step_id)
            chain_bytes += entry["bytes"]
            core = {"fighter": fighter, "id": step_id, "title": entry.get("title") or fighter,
                    "preview": entry["preview"], "zip": entry["zip"], "pack": entry["pack"],
                    "bytes": entry["bytes"], "sha256": entry.get("sha256"), "form": step.get("form"),
                    "series": (cards.get(step_id) or {}).get("series") or ""}
            if n == 0:
                color = (cards.get(base_id) or {}).get("color")
                chain_steps.append({**core, "cost_to_here": 0, "cost_to_end": total_cost, "cumulative": 0,
                                    "remaining": total_cost, "pct": 0, "line": None, "element": None,
                                    "emblem": None, "color": color, "accent": color, "required": False})
                continue
            prev = steps[n - 1].get("fighter") if isinstance(steps[n - 1], dict) else None
            priced = next((s for s in steps_after(prev, [ladder]) if s.get("fighter") == fighter), step)
            effective = _number(priced.get("cost"))
            raw = _number(step.get("cost")) or 0
            cumulative += raw
            remaining = sum(_number(s.get("cost")) or 0 for s in steps_after(fighter, [ladder]))
            prev_card = cards.get(f"{prev}_UMF") if isinstance(prev, str) else None
            forms = prev_card.get("forms") if isinstance(prev_card, dict) else None
            match = None
            if isinstance(forms, list) and isinstance(step.get("name"), str):
                match = next((form for form in forms if isinstance(form, dict) and form.get("n") == step.get("name")
                              and form.get("m") == 0 and form.get("c") in {raw, effective}), None)
            if match is None:
                errors.append(f"{prev} -> {fighter}: form {step.get('name')!r} cost {effective!r} with m=0 missing in {prev}_UMF")
            if effective is None:
                errors.append(f"{fighter}: no effective cost")
                effective = raw
            block = overrides.get(fighter) if isinstance(overrides.get(fighter), dict) else {}
            override_list = [{"fighter": target, "cost": cost,
                              "name": next((s.get("name") for s in steps if isinstance(s, dict) and s.get("fighter") == target), target)}
                             for target, cost in sorted(block.items())]
            chain_steps.append({**core, "cost": raw, "effective_cost": effective, "cumulative": cumulative,
                                "remaining": remaining, "pct": round(cumulative / power * 100),
                                "cost_to_here": cumulative, "cost_to_end": remaining,
                                "attack": step.get("attack"), "defense": step.get("defense"),
                                "element": step.get("element"), "emblem": step.get("emblem"),
                                "color": step.get("color"), "accent": step.get("accent"),
                                "line": _step_line(step), "required": True, "overrides": override_list,
                                "override_total": sum(_number(o["cost"]) or 0 for o in override_list)})
        if bad:
            continue
        for n, item in enumerate(chain_steps):
            if n:
                dependencies[item["id"]] = [s["id"] for s in chain_steps[:n]]
            card_name = item["id"].rsplit("/", 1)[1]
            priced_list = steps_after(item["fighter"], [ladder])
            for nxt in steps[n + 1:]:
                target = nxt.get("fighter") if isinstance(nxt, dict) else None
                priced = next((s for s in priced_list if s.get("fighter") == target), None)
                if priced and isinstance(nxt.get("name"), str):
                    form_chain[(card_name, nxt["name"])] = (base_name, {nxt.get("cost"), priced.get("cost")})
        chains.append({"id": base_name, "name": f"Cadeia do {base_name.split('_')[0]}", "power": power,
                       "total_cost": total_cost, "zips": chain_ids, "bytes": chain_bytes, "steps": chain_steps})

    forms, fighters = [], 0
    for card_name in sorted(cards):
        if not isinstance(card_name, str) or not card_name.endswith("_UMF"):
            continue
        fighter = card_name[:-4]
        if fighter in WITHHELD:
            errors.append(f"withheld fighter in cards.json: {fighter}")
            continue
        card = cards[card_name]
        if not isinstance(card, dict):
            errors.append(f"bad card for {card_name}")
            continue
        entry = _entry(fighter, catalog_by_name, errors)
        if entry is None:
            continue
        card_forms = card.get("forms") or []
        if not isinstance(card_forms, list):
            errors.append(f"bad forms for {card_name}")
            continue
        fighters += 1
        for form in card_forms:
            if not isinstance(form, dict):
                errors.append(f"bad form for {card_name}")
                continue
            name = form.get("n") if isinstance(form.get("n"), str) else str(form.get("n") or "")
            moves = form.get("m") if isinstance(form.get("m"), int) and not isinstance(form.get("m"), bool) else 0
            cost = form.get("c") if _number(form.get("c")) is not None else 0
            link = form_chain.get((card_name, name))
            chain_id = link[0] if moves == 0 and link and cost in link[1] else None
            forms.append({"id": f"umf/{card_name}", "fighter": fighter.replace("_", " "),
                          "title": entry.get("title") or fighter, "preview": entry["preview"],
                          "series": card.get("series") or "", "element": card.get("element"),
                          "pack": entry["pack"], "name": name, "cost": cost, "moves": moves, "chain": chain_id})

    data = _empty()
    data["chains"], data["dependencies"], data["forms"] = chains, dependencies, forms
    data["totals"] = {"chains": len(chains), "chain_zips": sum(len(c["steps"]) for c in chains),
                      "chain_bytes": sum(c["bytes"] for c in chains),
                      "steps": sum(1 for c in chains for s in c["steps"] if s.get("required")),
                      "lines": sum(3 for c in chains for s in c["steps"] if s.get("line")),
                      "dependent_zips": len(dependencies), "forms": len(forms), "fighters": fighters,
                      "cost_overrides": override_count}
    return data, list(dict.fromkeys(errors))


def render(data):
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def main(argv, root=ROOT):
    data, errors = build(root)
    if errors:
        for error in errors:
            print(error)
        print(f"evolution-tree: FAIL ({len(errors)})")
        return 1
    text = render(data)
    path = os.path.join(root, "evolution-tree.json")
    current = read_text(path) if os.path.exists(path) else None
    if "--check" in argv:
        if current != text:
            print("out of date: evolution-tree.json (run python tools/evolution_tree.py)")
            print("evolution-tree: FAIL (1)")
            return 1
    elif current != text:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote evolution-tree.json")
    totals = data["totals"]
    print(f"evolution-tree: OK ({totals['chains']} chains, {totals['chain_zips']} zips, "
          f"{totals['steps']} steps, {totals['lines']} lines, {totals['forms']} forms)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
