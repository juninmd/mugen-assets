"""Generate manual.json from the versioned UMF data.

Usage: python tools/manual.py           # write manual.json
       python tools/manual.py --check   # CI: fail if manual.json is out of date
The mechanics manual covers numpad notation, move kinds, elements, passives,
archetypes, strength levels and the trilingual glossary for site/manual.html.
"""
import glob
import json
import os
import re
import sys
import tomllib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import balance_rules  # noqa: E402
import move_index  # noqa: E402

NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
DIRECTIONS = {
    "1": "DB", "2": "D", "3": "DF", "4": "B", "5": "Neutro",
    "6": "F", "7": "UB", "8": "U", "9": "UF",
}
SYMBOLS = {
    "~": "charge (segure e solte)",
    "$": "hold durante o comando",
    "+": "botões simultâneos",
    ",": "sequência",
}
KIND_META = {
    "normal": ("Golpe normal", "Ataques básicos do autor, sem custo de ki."),
    "special": ("Golpe especial", "Golpes com comando direcional ou de carga; alguns gastam ki (EX)."),
    "super": ("Super", "Golpes que gastam a barra de ki, com custo em pontos."),
    "movement": ("Movimento", "Corridas, esquivas e transições sem dano."),
}
ELEMENT_META = {
    "earth": ("Terra", "#c69c6d"),
    "fire": ("Fogo", "#ff6b4a"),
    "ice": ("Gelo", "#7fe3ff"),
    "lightning": ("Raio", "#ffd23d"),
    "neutral": ("Neutro", "#b9add6"),
    "water": ("Água", "#2fb4e8"),
    "wind": ("Vento", "#9be7a1"),
}
PASSIVE_TEXT = {
    "focus": {"en": "Focus", "pt": "Foco", "es": "Enfoque"},
    "regen": {"en": "Regeneration", "pt": "Regeneração", "es": "Regeneración"},
    "healing": {"en": "Healing", "pt": "Cura", "es": "Sanación"},
    "energy": {"en": "Energy", "pt": "Energia", "es": "Energía"},
    "rage": {"en": "Rage", "pt": "Raiva", "es": "Rabia"},
    "fury": {"en": "Fury", "pt": "Fúria", "es": "Furia"},
    "limitless": {"en": "Limitless", "pt": "Sem limites", "es": "Sin límites"},
    "wall": {"en": "Wall", "pt": "Muralha", "es": "Muro"},
    "haste": {"en": "Haste", "pt": "Pressa", "es": "Prisa"},
    "showtime": {"en": "Showtime", "pt": "Hora do show", "es": "Hora del espectáculo"},
}
ARCHETYPE_PT = {
    "allrounder": "Equilibrado",
    "rushdown": "Rushdown / pressão",
    "glass": "Glass cannon / frágil",
    "bruiser": "Bruiser / tanque",
    "zoner": "Zoner / controle de distância",
    "boss": "Chefe",
    "npc": "NPC / treino",
}
GLOSSARY_GROUPS = (("style", "Estilo"), ("team", "Time"), ("nation", "Nação"))


def _empty_data():
    return {
        "generated_by": "tools/manual.py",
        "version": 1,
        "totals": {
            "commands": 0, "moves": 0, "kinds": 0, "elements": 0,
            "passives": 0, "archetypes": 0, "levels": 0,
            "styles": 0, "teams": 0, "nations": 0, "glossaryTerms": 0,
        },
        "notation": {"directions": dict(DIRECTIONS), "symbols": dict(SYMBOLS), "commands": []},
        "kinds": [],
        "elements": [],
        "passives": [],
        "archetypes": [],
        "tiers": {},
        "levels": [],
        "glossary": [],
    }


def _pairs_no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate key {key!r}")
        out[key] = value
    return out


def _load_json(path, label, errors):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=_pairs_no_duplicates)
    except (OSError, ValueError) as error:
        errors.append(f"bad {label}: {error}")
        return None


def _load_toml(path, label, errors):
    try:
        with open(path, "rb") as fh:
            return tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError, ValueError) as error:
        errors.append(f"bad {label}: {error}")
        return None


def _text(value):
    if isinstance(value, str):
        return value
    return "" if value is None else str(value)


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def _norm(*parts):
    return " ".join(move_index.plain(" ".join(_text(part) for part in parts)).split())


def _jsonable(value):
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return value


def _fit(words, she=False):
    """Pick the masculine or feminine side of ``masculine|feminine`` entries."""
    out = {}
    for lang, raw in zip(("en", "pt", "es"), words):
        parts = _text(raw).split("|")
        out[lang] = parts[-1 if she else 0]
    return out


def _readable(name):
    stem = name[:-4] if name.endswith("_UMF") else name
    return stem.replace("_", " ")


def _safe_name(name):
    return isinstance(name, str) and bool(NAME_RE.fullmatch(name)) and ".." not in name


def build(root=ROOT):
    """Return (manual object, errors)."""
    errors = []
    data = _empty_data()
    cards = _load_json(os.path.join(root, "cards.json"), "cards.json", errors)
    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json", errors)
    move_data = _load_json(os.path.join(root, "move-index.json"), "move-index.json", errors)
    roster = _load_json(os.path.join(root, "roster-ranking.json"), "roster-ranking.json", errors)
    lexicon = _load_toml(os.path.join(root, "tools", "native", "lexicon.toml"), "lexicon.toml", errors)
    levels_toml = _load_toml(os.path.join(root, "tools", "levels.toml"), "levels.toml", errors)

    missing = False
    for label, value, expected in (
        ("cards.json", cards, dict),
        ("catalog.json", catalog, list),
        ("move-index.json", move_data, dict),
        ("roster-ranking.json", roster, dict),
    ):
        if value is not None and not isinstance(value, expected):
            errors.append(f"bad {label}: expected a{'n' if expected is list else ''} {expected.__name__}")
            missing = True
        elif value is None:
            missing = True
    for label, value in (("lexicon.toml", lexicon), ("levels.toml", levels_toml)):
        if value is not None and not isinstance(value, dict):
            errors.append(f"bad {label}: expected a table")
            if label == "lexicon.toml":
                lexicon = {}
            else:
                levels_toml = {}
        elif value is None:
            if label == "lexicon.toml":
                lexicon = {}
            else:
                levels_toml = {}
    lexicon = lexicon or {}
    levels_toml = levels_toml or {}
    if missing:
        return data, errors

    # Catalog of hosted UMF fighters.
    catalog_umf = {}
    for item in catalog:
        if not isinstance(item, dict):
            errors.append("bad catalog item: expected an object")
            continue
        if item.get("kind") != "umf":
            continue
        name = item.get("name")
        if not _safe_name(name):
            errors.append(f"unsafe catalog name: {name!r}")
            continue
        if name in catalog_umf:
            errors.append(f"duplicate catalog fighter: {name}")
            continue
        preview, zip_path = item.get("preview"), item.get("zip")
        if preview != f"previews/umf/{name}.png" or zip_path != f"umf/{name}.zip":
            errors.append(f"unsafe preview/zip for {name}: {preview!r}, {zip_path!r}")
            continue
        catalog_umf[name] = item

    valid_cards = {}
    for name in sorted(cards):
        if not _safe_name(name):
            errors.append(f"unsafe fighter name: {name!r}")
            continue
        card = cards[name]
        if not isinstance(card, dict):
            errors.append(f"bad card for {name}: expected an object")
            continue
        entry = catalog_umf.get(name)
        if entry is None:
            errors.append(f"orphan card: {name} is not in catalog.json")
            continue
        valid_cards[name] = card
    for name in sorted(catalog_umf):
        if name not in cards:
            errors.append(f"orphan catalog fighter: {name} is not in cards.json")

    # Lexicon tables and spec metadata.
    passive_lex = lexicon.get("passive")
    style_lex = lexicon.get("style")
    team_lex = lexicon.get("team")
    nation_lex = lexicon.get("nation")
    sections = {}
    for label, value in (
        ("passive", passive_lex), ("style", style_lex), ("team", team_lex), ("nation", nation_lex)
    ):
        if value is None:
            value = {}
        if not isinstance(value, dict):
            errors.append(f"bad lexicon {label}: expected a table")
            value = {}
        sections[label] = value

    matched_specs = {}
    spec_folder = os.path.join(root, "tools", "native", "specs")
    for path in sorted(glob.glob(os.path.join(spec_folder, "*.toml"))):
        stem = os.path.splitext(os.path.basename(path))[0]
        spec = _load_toml(path, f"spec {stem}", errors)
        if spec is None:
            continue
        if not isinstance(spec, dict):
            errors.append(f"bad spec {stem}: expected a table")
            continue
        for field in ("passive", "style", "team", "nation"):
            if field not in spec:
                continue
            value = spec.get(field)
            if not isinstance(value, str) or value not in sections[field]:
                errors.append(f"unknown {field} {value!r} in spec {stem}")
        card_id = f"{stem}_UMF"
        if card_id in valid_cards:
            matched_specs[card_id] = spec

    # Validate and aggregate the global move index.
    raw_moves = move_data.get("moves")
    if not isinstance(raw_moves, list):
        errors.append("bad move-index.json: moves must be a list")
        raw_moves = []
    moves = []
    for raw in raw_moves:
        if not isinstance(raw, dict):
            errors.append("bad move: expected an object")
            continue
        fighter = raw.get("f")
        if not _safe_name(fighter) or fighter not in valid_cards or fighter not in catalog_umf:
            errors.append(f"orphan move for fighter: {fighter!r}")
            continue
        entry = catalog_umf[fighter]
        preview, zip_path = raw.get("preview"), raw.get("zip")
        if preview != entry.get("preview") or zip_path != entry.get("zip"):
            errors.append(f"bad preview/zip for move of {fighter}: {preview!r}, {zip_path!r}")
            continue
        kind = raw.get("k")
        if kind not in move_index.KINDS:
            errors.append(f"unknown kind for {fighter}: {kind!r}")
            continue
        original = _text(raw.get("i"))
        try:
            decoded = move_index.numpad(original)
        except ValueError as error:
            errors.append(f"bad input for {fighter}/{_text(raw.get('n'))}: {error}")
            continue
        p = raw.get("p")
        if not isinstance(p, str) or not move_index.NUMPAD_RE.fullmatch(p):
            errors.append(f"unsafe numpad command for {fighter}/{_text(raw.get('n'))}: {p!r}")
            continue
        if decoded != p:
            errors.append(f"numpad mismatch for {fighter}/{_text(raw.get('n'))}: {original!r} -> {decoded!r}, got {p!r}")
            continue
        damage = _number(raw.get("d", 0))
        cost = _number(raw.get("c", 0))
        moves.append({
            "f": fighter,
            "n": _text(raw.get("n")),
            "i": original,
            "p": p,
            "k": kind,
            "d": round(damage, 2) if damage is not None else 0,
            "c": round(cost, 2) if cost is not None else 0,
        })
    moves.sort(key=lambda move: (move["f"], move["i"], move["n"], move["k"]))

    commands_by_p = {}
    for move in moves:
        commands_by_p.setdefault(move["p"], []).append(move)
    commands = []
    for p, group in sorted(commands_by_p.items(), key=lambda item: (-len(item[1]), item[0])):
        example = group[0]
        commands.append({
            "p": p,
            "c": len(group),
            "example": {"n": example["n"], "f": example["f"], "i": example["i"], "k": example["k"]},
            "t": _norm(p, example["i"], example["n"], example["f"], example["k"]),
        })
    data["notation"]["commands"] = commands

    # Move kinds.
    kinds = []
    for kind in move_index.KINDS:
        group = [move for move in moves if move["k"] == kind]
        damages = [move["d"] for move in group]
        example = None
        if group:
            best = max(group, key=lambda move: (move["d"], move["f"], move["p"], move["n"]))
            example = {"n": best["n"], "p": best["p"], "f": best["f"]}
        pt, desc = KIND_META.get(kind, (kind, ""))
        kinds.append({
            "id": kind,
            "pt": pt,
            "desc": desc,
            "moves": len(group),
            "minDamage": round(min(damages), 2) if damages else 0,
            "maxDamage": round(max(damages), 2) if damages else 0,
            "withCost": sum(1 for move in group if move["c"] > 0),
            "example": example,
        })
    data["kinds"] = kinds

    # Roster ranking elements and references.
    roster_fighters = roster.get("fighters")
    if not isinstance(roster_fighters, list):
        errors.append("bad roster-ranking.json: fighters must be a list")
        roster_fighters = []
    element_ids = roster.get("elements")
    if not isinstance(element_ids, list) or not all(isinstance(item, str) and item for item in element_ids):
        errors.append("bad roster-ranking.json: elements must be a list of strings")
        element_ids = []
    roster_by_fighter = {}
    for raw in roster_fighters:
        if not isinstance(raw, dict):
            errors.append("bad roster fighter: expected an object")
            continue
        fighter = raw.get("f")
        if not _safe_name(fighter) or fighter not in valid_cards or fighter not in catalog_umf:
            errors.append(f"orphan roster fighter: {fighter!r}")
            continue
        entry = catalog_umf[fighter]
        if raw.get("preview") != entry.get("preview") or raw.get("zip") != entry.get("zip"):
            errors.append(f"bad preview/zip for roster fighter {fighter}")
            continue
        roster_by_fighter[fighter] = raw
    if not element_ids:
        element_ids = sorted({_text(item.get("e")) for item in roster_by_fighter.values() if item.get("e")})
    element_counter = Counter(_text(item.get("e")) for item in roster_by_fighter.values())
    elements = []
    for element in sorted(set(element_ids)):
        pt, color = ELEMENT_META.get(element, (element.replace("_", " ").title(), "#b9add6"))
        motif = balance_rules.MOTIFS.get(element, "Spirit")
        elements.append({
            "id": element,
            "pt": pt,
            "motif": motif,
            "color": color,
            "fighters": element_counter.get(element, 0),
            "t": _norm(element, pt, motif),
        })
    data["elements"] = elements

    # Passives: lexicon numbers and the fighters whose spec uses each one.
    passives = []
    for passive_id in sorted(sections["passive"]):
        entry = sections["passive"][passive_id]
        if not isinstance(entry, dict):
            errors.append(f"bad lexicon passive.{passive_id}: expected a table")
            entry = {}
        linked = sorted(
            card_id for card_id, spec in matched_specs.items() if spec.get("passive") == passive_id
        )
        words = PASSIVE_TEXT.get(passive_id, {"en": passive_id, "pt": passive_id, "es": passive_id})
        params = _jsonable(entry)
        param_text = " ".join(
            f"{key} {_text(value)}" for key, value in sorted(entry.items())
        )
        passives.append({
            "id": passive_id,
            "en": words["en"],
            "pt": words["pt"],
            "es": words["es"],
            "params": params,
            "fighters": len(linked),
            "sample": linked[:3],
            "t": _norm(passive_id, words["en"], words["pt"], words["es"], param_text),
        })
    data["passives"] = passives

    # Archetypes from balance_rules, counting every hosted fighter.
    spec_by_stem = {
        (card_id[:-4] if card_id.endswith("_UMF") else card_id): spec
        for card_id, spec in matched_specs.items()
    }
    archetype_members = {key: [] for key in balance_rules.ARCHETYPES}
    for card_id in sorted(valid_cards):
        stem = card_id[:-4] if card_id.endswith("_UMF") else card_id
        arch = balance_rules.classify(stem, spec_by_stem.get(stem, {}))
        archetype_members.setdefault(arch, []).append(card_id)
    archetypes = []
    for arch_id, budget in balance_rules.ARCHETYPES.items():
        linked = sorted(archetype_members.get(arch_id, []))
        archetypes.append({
            "id": arch_id,
            "pt": ARCHETYPE_PT.get(arch_id, arch_id),
            "budget": _jsonable(budget),
            "fighters": len(linked),
            "sample": linked[:3],
        })
    data["archetypes"] = archetypes
    data["tiers"] = {**{key: _jsonable(value) for key, value in balance_rules.TIERS.items()},
                     "powerMax": balance_rules.POWER_MAX}

    # Strength levels from levels.toml, joined with cards and catalog.
    levels = []
    for level_key in sorted(levels_toml):
        known = levels_toml[level_key]
        if not isinstance(known, dict):
            errors.append(f"bad level {level_key}: expected a table")
            continue
        level = _number(known.get("level"))
        gain = _number(known.get("gain"))
        if level is None or gain is None or level <= 0 or gain <= 0:
            errors.append(f"bad level/gain for {level_key}: {known.get('level')!r}, {known.get('gain')!r}")
            continue
        expected_attack = balance_rules.attack_constant({"level": level, "gain": gain})
        if expected_attack != round(level * gain):
            errors.append(f"bad dataAttack for {level_key}: {expected_attack}")
        card_id = f"{level_key}_UMF"
        card = valid_cards.get(card_id)
        if card is None:
            errors.append(f"level {level_key}: no card {card_id} in cards.json")
            continue
        entry = catalog_umf.get(card_id)
        if entry is None:
            errors.append(f"level {level_key}: no catalog entry {card_id}")
            continue
        stats = card.get("stats")
        stats = stats if isinstance(stats, dict) else {}
        attack = _number(stats.get("attack"))
        if attack != level:
            errors.append(f"level {level_key}: stats.attack {attack!r} != level {level!r}")
        script = _number(known.get("script"))
        super_value = _number(known.get("super"))
        budget = known.get("budget") if isinstance(known.get("budget"), str) else None
        series = _text(card.get("series"))
        name = _readable(card_id)
        levels.append({
            "id": card_id,
            "name": name,
            "level": level,
            "gain": gain,
            "dataAttack": expected_attack,
            "script": script,
            "super": super_value,
            "budget": budget,
            "series": series,
            "preview": entry["preview"],
            "t": _norm(card_id, name, series, level, gain, expected_attack),
        })
    levels.sort(key=lambda item: (-item["level"], item["id"]))
    data["levels"] = levels

    # Trilingual glossary: styles, teams and nations from the lexicon.
    glossary = []
    for group, _label in GLOSSARY_GROUPS:
        for term_id in sorted(sections[group]):
            raw = sections[group][term_id]
            words = None
            if group == "nation" and isinstance(raw, dict):
                words = raw.get("people") or raw.get("land")
            else:
                words = raw
            if not isinstance(words, list) or len(words) < 3:
                errors.append(f"bad lexicon {group}.{term_id}: expected three translations")
                continue
            en, pt, es = (_text(words[0]), _text(words[1]), _text(words[2]))
            linked = sorted(
                card_id for card_id, spec in matched_specs.items() if spec.get(group) == term_id
            )
            fitted = []
            for card_id in linked:
                fitted.extend(_fit(words, bool(matched_specs[card_id].get("feminine", False))).values())
            glossary.append({
                "group": group,
                "id": term_id,
                "en": en,
                "pt": pt,
                "es": es,
                "fighters": len(linked),
                "sample": linked[:3],
                "t": _norm(group, term_id, en, pt, es, " ".join(fitted)),
            })
    data["glossary"] = glossary

    data["totals"] = {
        "commands": len(commands),
        "moves": len(moves),
        "kinds": len(kinds),
        "elements": len(elements),
        "passives": len(passives),
        "archetypes": len(archetypes),
        "levels": len(levels),
        "styles": len(sections["style"]),
        "teams": len(sections["team"]),
        "nations": len(sections["nation"]),
        "glossaryTerms": len(glossary),
    }
    return data, errors


def render(data):
    """Return the canonical JSON text of the manual."""
    return json.dumps(data, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv, root=ROOT):
    data, errors = build(root)
    text = render(data)
    path = os.path.join(root, "manual.json")
    current = read_text(path) if os.path.exists(path) else None
    if current != text:
        if "--check" in argv:
            errors.append("out of date: manual.json (run python tools/manual.py)")
        elif not errors:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote manual.json")
    for error in errors:
        print(error)
    if errors:
        print(f"manual: FAIL ({len(errors)})")
        return 1
    totals = data["totals"]
    print(
        f"manual: OK ({totals['commands']} commands, {totals['moves']} moves, "
        f"{totals['passives']} passives, {totals['archetypes']} archetypes, "
        f"{totals['levels']} levels, {totals['glossaryTerms']} terms)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
