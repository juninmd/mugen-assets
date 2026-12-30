"""Balance the UMF roster and give every fighter two new native abilities.

Usage:
  python tools/balance.py --write [Name ...]   # rewrite packs, folders and source definitions
  python tools/balance.py --check [Name ...]   # verify packs already match the rules

Every fighter is assigned to one of the budgets in balance_rules.ARCHETYPES. The pass is
deterministic and idempotent, so the build pipelines can call apply_document() on every
freshly converted fighter and keep generated packs in sync with their sources.
"""
import copy
import glob
import json
import os
import re
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "native")]
import inputs  # noqa: E402
import balance_rules as R  # noqa: E402
from ladder import steps_after  # noqa: E402
from story import pack_id  # noqa: E402

SPECIALS_EXTRA = [("~B, DB, D, DF, F", "b+c"), ("~D, DF, F, D, DB, B", "x+z"),
                  ("~F, DF, D, DB, B", "y+c"), ("F, D, DF, D, DF, F", "a+c")]
SUPERS_EXTRA = [("~D, DF, F, D, DF, F", "a+c"), ("~B, DB, B, D, DB, B", "y+c"),
                ("~B, DB, D, DF, F", "x+z"), ("~F, D, DF", "a+c")]
BLOCK_HITSTUN = {"light": 16, "medium": 18, "heavy": 22}


def _round_half(v, digits=1):
    return round(float(v), digits)


def _clamp(v, bounds, step=None):
    lo, hi = bounds if isinstance(bounds, tuple) else (bounds, bounds)
    v = max(lo, min(hi, v))
    if step:
        v = round(v / step) * step
        v = max(lo, min(hi, v))
    return v


def _clamp_round(v, bounds, digits=1):
    lo, hi = bounds if isinstance(bounds, tuple) else (bounds, bounds)
    return round(max(lo, min(hi, float(v))), digits)


def _target_value(current, bounds, fallback):
    if current is None or (isinstance(current, (int, float)) and current <= 0):
        current = fallback
    return _clamp_round(current, bounds)


def _frame_count(anim):
    frames = anim.get("frames") or []
    return len(frames)


def _first_hit_index(anim):
    for idx, frame in enumerate(anim.get("frames") or []):
        if isinstance(frame, dict) and frame.get("clsn1"):
            return idx + 1
    return min(len(anim.get("frames") or []), 1) or 1


def _proj_total(pr):
    if not isinstance(pr, dict):
        return 0.0
    repeat = pr.get("repeat") if isinstance(pr.get("repeat"), dict) else {}
    return float(pr.get("damage", 0) or 0) * max(1, int(pr.get("hits", 1))) * max(1, int(repeat.get("count", 1)))


def move_damage(move):
    total = sum(float(h.get("damage", 0) or 0) for h in (move.get("hits") or []))
    pr = move.get("projectile") or []
    if isinstance(pr, dict):
        pr = [pr]
    total += sum(_proj_total(p) for p in pr)
    if isinstance(move.get("throw"), dict):
        total += float(move["throw"].get("damage", 0) or 0)
    return total


def _scale_piece(value, factor):
    if value is None:
        return None
    if float(value) <= 0:
        return value
    return max(1.0, _round_half(float(value) * factor, 1))


def _target_damage(move, arch, budget):
    """Damage written in the move: what it must take, over the strength the fight multiplies it by."""
    base = _class_damage(move, budget)
    if base is None or "level" not in budget:
        return base
    curve = R.SUPER_CURVE if move.get("kind") == "super" else 1
    return base * budget["level"] ** curve / budget["strength"]


def _class_damage(move, budget):
    kind = move.get("kind")
    mid = str(move.get("id", ""))
    if kind == "normal":
        hits = move.get("hits") or []
        if any(h.get("launch") or h.get("level") == "heavy" for h in hits):
            level = "heavy"
        elif any(h.get("level") == "medium" for h in hits):
            level = "medium"
        else:
            level = "light"
        return R.TIERS[f"normal_{level}"] * budget["normal_mult"]
    if kind == "special":
        if mid.startswith("combo_"):
            hits = move.get("hits") or []
            if any(h.get("launch") or h.get("level") == "heavy" for h in hits):
                tier = "combo_heavy"
            elif move.get("rekka"):
                tier = "combo_medium"
            else:
                tier = "combo_light"
            return R.TIERS[tier] * budget["special_mult"]
        if mid == "escape_burst":
            return R.TIERS["escape"] * budget["special_mult"]
        cost = move.get("cost")
        tier = "special_ex" if isinstance(cost, (int, float)) and cost >= 250 else "special_free"
        return R.TIERS[tier] * budget["special_mult"]
    if kind == "super":
        is_ult = mid.startswith("ult_") or (isinstance(move.get("cost"), (int, float)) and move.get("cost") >= 3000)
        return R.TIERS["ult" if is_ult else "super"] * budget["super_mult"]
    return None


def balance_move(move, arch, budget, in_form=False):
    if not in_form:
        kind = move.get("kind")
        if kind == "special":
            cost = move.get("cost")
            if isinstance(cost, (int, float)):
                if cost <= 0:
                    move["cost"] = 0
                elif cost <= 250:
                    move["cost"] = 250
                elif cost <= 500:
                    move["cost"] = 500
                else:
                    move["cost"] = 500
        elif kind == "super":
            is_ult = str(move.get("id", "")).startswith("ult_") or (isinstance(move.get("cost"), (int, float)) and move.get("cost") >= 3000)
            move["cost"] = 3000 if is_ult else 1000

    target = _target_damage(move, arch, budget)
    total = move_damage(move)
    if target is not None and total > 0 and abs(total - target) > 0.35:
        factor = target / total
        pieces = []
        for h in move.get("hits") or []:
            if "damage" in h:
                h["damage"] = _scale_piece(h["damage"], factor)
                pieces.append(("hit", h))
        pr = move.get("projectile") or []
        if isinstance(pr, dict):
            pr = [pr]
        for p in pr:
            if not isinstance(p, dict):
                continue
            if "damage" in p:
                p["damage"] = _scale_piece(p["damage"], factor)
                pieces.append(("proj", p))
            repeat = p.get("repeat")
            if isinstance(repeat, dict) and "damageStep" in repeat and repeat["damageStep"]:
                repeat["damageStep"] = _round_half(repeat["damageStep"] * factor, 2)
            if isinstance(p.get("priority"), (int, float)):
                kind = move.get("kind")
                if kind == "super":
                    is_ult = str(move.get("id", "")).startswith("ult_") or move.get("cost", 0) >= 3000
                    p["priority"] = 6 if is_ult else 4
                elif kind == "special":
                    p["priority"] = 1
            if isinstance(p.get("removeTime"), (int, float)) and p["removeTime"] > 120:
                p["removeTime"] = 120
        if isinstance(move.get("throw"), dict) and "damage" in move["throw"]:
            move["throw"]["damage"] = _scale_piece(move["throw"]["damage"], factor)
            pieces.append(("throw", move["throw"]))
        if pieces:
            kind, last = pieces[-1]
            if kind == "proj":
                repeat = last.get("repeat") if isinstance(last.get("repeat"), dict) else {}
                mult = max(1, int(last.get("hits", 1))) * max(1, int(repeat.get("count", 1)))
                rest = move_damage(move) - float(last.get("damage", 0)) * mult
                fixed = max(1.0, (target - rest) / mult)
                last["damage"] = round(fixed, 2)
            else:
                others = move_damage(move) - float(last.get("damage", 0))
                last["damage"] = max(1.0, round(target - others, 2))

    hits = move.get("hits") or []
    for idx, h in enumerate(hits):
        level = h.get("level", "light")
        ceiling = 24 if h.get("launch") else BLOCK_HITSTUN.get(level, 18)
        if len(hits) > 1 and idx < len(hits) - 1:
            ceiling = min(ceiling, 20)
        value = h.get("hitstun")
        if value is None:
            h["hitstun"] = ceiling
        else:
            h["hitstun"] = max(12, min(int(value), ceiling))
    return move


def _rebalance_forms(doc, name):
    steps = {pack_id(step["fighter"]): step for step in steps_after(name)}
    forms = (doc.get("abilities") or {}).get("forms") or []
    for form in forms:
        if "character" in form:
            step = steps.get(form["character"], form)
            form["attack"], form["defense"] = step["attack"], step["defense"]
    if name.startswith("Goku_"):
        return
    own = [form for form in forms if "character" not in form]
    level = (R.LEVELS.get(name) or {}).get("level")
    for form, (attack, defense) in zip(own, R.form_curve(level, len(own))):
        form["attack"], form["defense"] = attack, defense


def _level_fighter(doc, name):
    """The strength of the universe, in the numbers the fight reads of a converted fighter."""
    known, mugen = R.LEVELS.get(name), doc.get("mugen")
    if not known or not mugen:
        return
    constants = mugen.setdefault("constants", {})
    constants["data.attack"] = float(R.attack_constant(known))
    constants["data.life"] = float(doc["stats"]["life"])
    walk = re.search(r"(?im)^\s*walk\.fwd\s*=\s*([\d.]+)", (mugen.get("cns") or {}).get("text") or "")
    if walk:
        constants.setdefault("velocity.walk.fwd.x", float(walk[1]))
    if "super" in known:
        doc["stats"]["superDamage"] = known["super"]
    if stature := R.drawn_stature(known):
        mugen["stature"] = stature
    else:
        mugen.pop("stature", None)


def _balance_stats(doc, arch, budget, name=None):
    stats = doc.setdefault("stats", {})
    stats["life"] = int(_clamp(
        stats.get("life") if isinstance(stats.get("life"), (int, float)) and stats.get("life") > 0 else 1000,
        budget["life"], 10))
    stats["attack"] = int(round(_clamp(
        stats.get("attack") if isinstance(stats.get("attack"), (int, float)) else 100, budget["attack"])))
    stats["defense"] = int(round(_clamp(
        stats.get("defense") if isinstance(stats.get("defense"), (int, float)) else 100, budget["defense"])))

    walk = list(stats.get("walk") or [0, 0])
    while len(walk) < 2:
        walk.append(0)
    fwd = walk[0] if isinstance(walk[0], (int, float)) and walk[0] > 0 else (budget["walk_fwd"][0] + budget["walk_fwd"][1]) / 2
    back = walk[1] if isinstance(walk[1], (int, float)) and walk[1] > 0 else fwd * 0.85
    fwd = _clamp_round(fwd, budget["walk_fwd"], 2)
    back = _clamp_round(min(back, fwd), budget["walk_back"], 2)
    stats["walk"] = [fwd, back]

    run = list(stats.get("run") or [0, 0])
    while len(run) < 2:
        run.append(0)
    lo, hi = budget["run_fwd"]
    base = run[0] if isinstance(run[0], (int, float)) and run[0] > 0.5 else lo + (hi - lo) * 0.4
    rback = run[1] if isinstance(run[1], (int, float)) and run[1] > 0.5 else base * 0.82
    base = _clamp_round(base, budget["run_fwd"], 2)
    rback = _clamp_round(min(rback, base), budget["run_back"], 2)
    stats["run"] = [base, rback]

    jump = list(stats.get("jump") or [0, 0, 0, 0])
    while len(jump) < 4:
        jump.append(0)
    j0 = jump[0] if isinstance(jump[0], (int, float)) and jump[0] < -1 else sum(budget["jump_y"]) / 2
    j0 = _clamp_round(j0, budget["jump_y"], 2)
    j1 = jump[1] if isinstance(jump[1], (int, float)) and jump[1] < 0 else j0 * 0.42
    j1 = _clamp_round(j1, (j0, -0.5), 2)
    j2 = jump[2] if isinstance(jump[2], (int, float)) else 0
    j3 = jump[3] if isinstance(jump[3], (int, float)) and jump[3] > 0 else abs(j0) * 0.35
    stats["jump"] = [j0, j1, j2, round(j3, 2)]

    for key, budget_key in (("airJumps", "air_jumps"), ("airDashes", "air_dashes")):
        b = budget[budget_key]
        if isinstance(b, tuple):
            stats[key] = int(round(_clamp(stats.get(key, 0) or 0, b)))
        else:
            stats[key] = int(b)
    stats["power"] = R.POWER_MAX
    if "speed" in doc and isinstance(doc.get("speed"), (int, float)):
        doc["speed"] = _clamp_round(doc["speed"], budget["speed"], 3)
    passives = doc.setdefault("passives", {})
    passives["meterRegen"] = budget["meter_regen"]
    signature = R.signature_of(name, (R.LEVELS.get(name) or {}).get("level"))
    if signature:
        passives["signature"] = signature


def _occupied_commands(doc):
    raw = []
    for move in doc.get("moves") or []:
        if move.get("input"):
            raw.append(move["input"])
    for form in (doc.get("abilities") or {}).get("forms") or []:
        for move in form.get("moves") or []:
            if move.get("input"):
                raw.append(move["input"])
    for value in (doc.get("abilities") or {}).values():
        if isinstance(value, dict) and isinstance(value.get("input"), str):
            raw.append(value["input"])
    for command in (doc.get("scripts") or {}).get("commands") or []:
        if isinstance(command, dict) and isinstance(command.get("input"), str):
            raw.append(command["input"])
        elif isinstance(command, str):
            raw.append(command)
    text = ((doc.get("mugen") or {}).get("cmd") or {}).get("text") or ""
    raw += re.findall(r"(?im)^\s*command\s*=\s*([^\r\n]+)", text)
    return [p for p in (inputs.parse(r) for r in raw) if p[0] and p[1]]


def _pick_input(doc, kind, already):
    taken = _occupied_commands(doc) + list(already)
    if kind == "special":
        pool = list(inputs.SPECIALS) + SPECIALS_EXTRA
    else:
        pool = list(inputs.SUPERS) + list(inputs.ULTIMATES) + SUPERS_EXTRA
    for motion, buttons in pool:
        for button in (buttons if isinstance(buttons, tuple) else (buttons,)):
            cmd = f"{motion}, {button}"
            ours = inputs.parse(cmd)
            if not ours[0] or not ours[1]:
                continue
            if any(ours == t or inputs.steals(ours, t) for t in taken):
                continue
            return cmd, ours
    raise ValueError(f"{doc.get('name')}: no free {kind} input left")


def _source_move(doc, kind, arch):
    candidates = []
    for move in doc.get("moves") or []:
        if move.get("kind") != kind:
            continue
        if kind == "special" and (str(move.get("id", "")).startswith("combo_") or move.get("id") == "escape_burst"):
            continue
        if move_damage(move) <= 0:
            continue
        score = 0
        if kind == "special":
            if arch == "zoner":
                score += 100 if move.get("projectile") else 0
            elif arch in ("bruiser", "boss"):
                score += 60 if move.get("throw") else 30 if move.get("armor") else 0
                score += 20 if any(h.get("launch") for h in move.get("hits") or []) else 0
            elif arch in ("rushdown", "glass"):
                score += 50 if move.get("hits") else 0
                score += 30 if move.get("moves") else 0
            else:
                score += 40 if move.get("hits") else 0
                score += 20 if move.get("parry") or move.get("invuln") else 0
            score += min(move_damage(move), 200) * 0.01
        else:
            is_ult = str(move.get("id", "")).startswith("ult_") or move.get("cost", 0) >= 3000
            score += 100 if not is_ult else 20
            score += min(move_damage(move), 1000) * 0.01
        candidates.append((score, move))
    if not candidates:
        return None
    candidates.sort(key=lambda item: (-item[0], str(item[1].get("id"))))
    return candidates[0][1]


def _synth_move(doc, spec, arch):
    anims = doc.get("anims") or {}
    mugen = (doc.get("mugen") or {}).get("anims") or {}
    pool = []
    for source, items in (("native", anims), ("mugen", mugen)):
        for aid, anim in items.items():
            frames = anim.get("frames") or []
            if not frames:
                continue
            hit = any(isinstance(f, dict) and f.get("clsn1") for f in frames)
            pool.append((hit, len(frames), source, str(aid), anim))
    if not pool:
        return None
    pool.sort(key=lambda item: (item[0], item[1] if spec["kind"] == "super" else -abs(item[1] - 20), item[3]))
    _, _, _, aid, anim = pool[-1] if spec["kind"] == "super" else pool[0]
    # Prefer an animation that actually has a hitbox.
    with_hit = [p for p in pool if p[0]]
    if with_hit:
        if spec["kind"] == "special":
            decent = [p for p in with_hit if 6 <= p[1] <= 24] or with_hit
            decent.sort(key=lambda item: (item[1], item[3]))
            _, _, _, aid, anim = decent[0]
        else:
            with_hit.sort(key=lambda item: (-item[1], item[3]))
            _, _, _, aid, anim = with_hit[0]
    first = _first_hit_index(anim)
    frames = _frame_count(anim) or first
    if spec["kind"] == "special":
        hits = [{"at": first, "damage": 10, "level": "medium", "knockback": [-2.5, 0.0],
                 "airKnockback": [-2.0, -4.0], "hitstun": 18}]
    else:
        points = sorted({min(frames, first), min(frames, first + 2), min(frames, first + 4)})
        while len(points) < 3:
            points.append(points[-1])
        hits = []
        for idx, at in enumerate(points):
            last = idx == len(points) - 1
            hits.append({"at": at, "damage": 10, "level": "heavy" if last else "light",
                         "hitstun": 24 if last else 16,
                         "knockback": [-3.0, -6.0] if last else [-0.7, 0.0],
                         "airKnockback": [-2.5, -5.0] if last else [-0.7, -2.0],
                         **({"launch": True} if last else {})})
    move = {"id": spec["id"], "name": spec["name"], "input": spec["input"], "kind": spec["kind"],
            "anim": aid, "cost": spec["cost"], "hits": hits}
    if spec["kind"] == "super":
        move["afterimage"] = {"at": 1, "time": 28, "length": 8, "framegap": 2, "trans": "add"}
    return move


def _add_abilities(doc, name, arch, budget):
    expected = R.new_moves(name, doc)
    existing = {m.get("id") for m in doc.get("moves") or []}
    missing = [spec for spec in expected if spec["id"] not in existing]
    if not missing:
        return []
    chosen = []
    for spec in missing:
        inp, parsed = _pick_input(doc, spec["kind"], chosen)
        chosen.append(parsed)
        spec = {**spec, "input": inp}
        base = _source_move(doc, spec["kind"], arch)
        if base is not None:
            move = copy.deepcopy(base)
            for key in ("simple", "rekka", "requires", "when"):
                move.pop(key, None)
            move["id"], move["name"], move["input"], move["kind"] = spec["id"], spec["name"], spec["input"], spec["kind"]
            move["cost"] = spec["cost"]
            existing_ids = {m.get("id") for m in doc.get("moves") or []}
            if "cancels" in move:
                cancels = [cid for cid in move["cancels"] if cid in existing_ids and cid != move["id"]]
                if cancels:
                    move["cancels"] = cancels
                else:
                    move.pop("cancels")
            if spec["kind"] == "special":
                if arch in ("rushdown", "glass", "allrounder") and "invuln" not in move:
                    move["invuln"] = [1, 2]
                if arch in ("bruiser", "boss") and "armor" not in move and "throw" not in move:
                    move["armor"] = {"hits": 1, "threshold": 80}
                if arch in ("rushdown", "glass") and isinstance(move.get("moves"), list):
                    factor = 1.12 if arch == "rushdown" else 1.18
                    for step in move["moves"]:
                        if isinstance(step, dict) and isinstance(step.get("vel"), list) and step["vel"]:
                            step["vel"][0] = _round_half(step["vel"][0] * factor, 2)
                if arch == "zoner" and move.get("projectile"):
                    pr = move["projectile"] if isinstance(move["projectile"], list) else [move["projectile"]]
                    for p in pr:
                        if isinstance(p, dict) and isinstance(p.get("speed"), list) and p["speed"]:
                            p["speed"][0] = _round_half(p["speed"][0] * 1.08, 2)
                        if isinstance(p, dict) and "removeTime" not in p:
                            p["removeTime"] = 80
            else:
                if "invuln" not in move:
                    move["invuln"] = [1, 3]
                if "superPause" not in move:
                    move["superPause"] = {"at": 1, "time": 18, "darken": True}
                if "afterimage" not in move:
                    move["afterimage"] = {"at": 1, "time": 28, "length": 8, "framegap": 2, "trans": "add"}
            balance_move(move, arch, budget)
        else:
            spec = {**spec, "input": inp}
            move = _synth_move(doc, spec, arch)
            if move is None:
                continue
            balance_move(move, arch, budget)
        doc.setdefault("moves", []).append(move)
    return [m for m in doc.get("moves", []) if m.get("id") in {s["id"] for s in expected}]


def apply_document(doc, name):
    """Balances one fighter document in place and returns the new abilities it carries."""
    arch = R.classify(name, doc)
    budget = R.budget_of(name, doc)
    _balance_stats(doc, arch, budget, name)
    _level_fighter(doc, name)
    _rebalance_forms(doc, name)
    for move in doc.get("moves") or []:
        balance_move(move, arch, budget)
    for form in (doc.get("abilities") or {}).get("forms") or []:
        for move in form.get("moves") or []:
            balance_move(move, arch, budget, in_form=True)
    return _add_abilities(doc, name, arch, budget)


def style_of(text):
    doc = json.loads(text)
    for how in ({"indent": 2}, {"indent": 1}, {"indent": 4}, {"separators": (",", ":")}, {}):
        for order in (True, False):
            if json.dumps(doc, ensure_ascii=False, sort_keys=order, **how) == text:
                return {"ensure_ascii": False, "sort_keys": order, **how}
    return {"ensure_ascii": False, "sort_keys": True, "indent": 2}


def _entry_name(names, name):
    jsons = [n for n in names if n.count("/") == 1 and n.startswith(name + "/") and n.endswith(".json")]
    if len(jsons) != 1:
        raise ValueError(f"{name}: expected one fighter JSON, found {len(jsons)}")
    return jsons[0]


def apply_folder(folder, name):
    files = glob.glob(os.path.join(folder, "*.json"))
    files = [f for f in files if os.path.basename(f) not in ("meta.json", "routes.json")]
    if len(files) != 1:
        raise ValueError(f"{folder}: expected one fighter JSON")
    path = files[0]
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    doc = json.loads(text)
    new = apply_document(doc, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, **style_of(text)) + ("\n" if text.endswith("\n") else ""))
    return new


def apply_zip(path, name):
    pack = os.path.basename(path)[:-4]
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        entry = _entry_name(names, pack)
        text = zf.read(entry).decode("utf-8")
        doc = json.loads(text)
        new = apply_document(doc, name)
        payload = (json.dumps(doc, **style_of(text)) + ("\n" if text.endswith("\n") else "")).encode("utf-8")
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=pack + ".", suffix=".tmp.zip")
        os.close(fd)
        try:
            with zipfile.ZipFile(tmp, "w") as out:
                for info in zf.infolist():
                    data = payload if info.filename == entry else zf.read(info.filename)
                    if info.compress_type == zipfile.ZIP_STORED or info.filename == entry:
                        new_info = copy.copy(info)
                        out.writestr(new_info, data)
                    else:
                        out.writestr(copy.copy(info), data)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
    os.replace(tmp, path)
    return new


def pack_names(root=ROOT):
    return sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(root, "umf", "*_UMF.zip")))


def fighter_name(pack):
    return pack[:-4] if pack.endswith("_UMF") else pack


def pack_stem(name):
    if os.path.exists(os.path.join(ROOT, "umf", name + ".zip")):
        return name
    if os.path.exists(os.path.join(ROOT, "umf", name + "_UMF.zip")):
        return name + "_UMF"
    return name


def sync_sources(root=ROOT):
    """Keep direct source definitions in sync with the balanced packs."""
    import tomllib
    # 3D kits hold the whole fighter source document.
    for path in sorted(glob.glob(os.path.join(root, "tools", "kits3d", "*.json"))):
        with open(path, encoding="utf-8") as fh:
            kit = json.load(fh)
        name = kit.get("id", "")
        match = next((n for n in pack_names(root) if fighter_name(n).lower() == name or fighter_name(n).lower().startswith(name + "_")), None)
        if not match:
            continue
        with zipfile.ZipFile(os.path.join(root, "umf", match + ".zip")) as zf:
            entry = _entry_name(zf.namelist(), match)
            doc = json.loads(zf.read(entry))
        for key in ("stats", "passives", "abilities", "moves"):
            if key in doc:
                kit[key] = doc[key]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(kit, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    # Exact conversion specs list every extra move, so their new moves belong there too.
    for path in sorted(glob.glob(os.path.join(root, "tools", "native", "exact", "*.toml"))):
        name = os.path.basename(path)[:-5]
        stem = name + "_UMF"
        if not os.path.exists(os.path.join(root, "umf", stem + ".zip")):
            continue
        with zipfile.ZipFile(os.path.join(root, "umf", stem + ".zip")) as zf:
            entry = _entry_name(zf.namelist(), stem)
            doc = json.loads(zf.read(entry))
        text = open(path, encoding="utf-8").read()
        parsed = tomllib.loads(text)
        poses = [m.get("pose") for m in parsed.get("moves", []) if isinstance(m.get("pose"), int)]
        poses += [m.get("pose") for f in parsed.get("forms", []) if isinstance(f.get("move", {}).get("pose"), int) for m in [f["move"]]]
        expected = R.new_moves(name, doc)
        additions = []
        for index, spec in enumerate(expected):
            if f'name = "{spec["name"]}"' in text:
                continue
            do = "rush" if spec["kind"] == "special" else "nova"
            pose = poses[min(index, len(poses) - 1)] if poses else 200
            super_line = "\nsuper = true" if spec["kind"] == "super" else ""
            additions.append(f'\n[[moves]]\ndo = "{do}"\nname = "{spec["name"]}"\npose = {pose}{super_line}\n')
        if additions:
            text = text.rstrip() + "\n" + "".join(additions)
            tomllib.loads(text)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
    # Native specs document the balance budget and the two extra moves in a [balance] table.
    for path in sorted(glob.glob(os.path.join(root, "tools", "native", "specs", "*.toml"))):
        name = os.path.basename(path)[:-5]
        stem = name + "_UMF"
        if not os.path.exists(os.path.join(root, "umf", stem + ".zip")):
            continue
        with zipfile.ZipFile(os.path.join(root, "umf", stem + ".zip")) as zf:
            entry = _entry_name(zf.namelist(), stem)
            doc = json.loads(zf.read(entry))
        arch = R.classify(name, doc)
        spec = R.new_moves(name, doc)
        block = ("\n[balance]\narchetype = \"%s\"\nlife = %d\nattack = %d\ndefense = %d\n"
                 "meterRegen = %.2f\nnewSpecial = \"%s\"\nnewSuper = \"%s\"\n" % (
                     arch, doc["stats"]["life"], doc["stats"]["attack"], doc["stats"]["defense"],
                     doc["passives"]["meterRegen"], spec[0]["name"], spec[1]["name"]))
        text = open(path, encoding="utf-8").read()
        text = re.sub(r"\n\[balance\]\n.*\Z", "", text, flags=re.S).rstrip() + "\n" + block
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        tomllib.loads(text)


def write_pack(pack, root=ROOT):
    name = fighter_name(pack)
    folder = os.path.join(root, "umf", pack)
    zpath = os.path.join(root, "umf", pack + ".zip")
    if os.path.isdir(folder):
        new = apply_folder(folder, name)
        import pack_umf
        pack_umf.build(pack, root=root)
    else:
        new = apply_zip(zpath, name)
    return new


def main(argv):
    write = "--write" in argv
    check = "--check" in argv
    chosen = [a for a in argv if not a.startswith("-")] or pack_names()
    packs = [pack_stem(a) for a in chosen]
    changed = []
    for pack in packs:
        name = fighter_name(pack)
        if write:
            write_pack(pack)
        else:
            zpath = os.path.join(ROOT, "umf", pack + ".zip")
            with zipfile.ZipFile(zpath) as zf:
                entry = _entry_name(zf.namelist(), pack)
                original = json.loads(zf.read(entry))
            expected = copy.deepcopy(original)
            apply_document(expected, name)
            if json.dumps(original, sort_keys=True) != json.dumps(expected, sort_keys=True):
                changed.append(name)
    if write:
        sync_sources()
        print(f"balance: wrote {len(packs)} packs")
        return 0
    if changed:
        print("out of balance: " + ", ".join(changed))
        return 1
    print(f"balance: OK ({len(packs)} packs)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
