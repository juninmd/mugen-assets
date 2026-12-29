"""Transformations that turn a fighter into another one (ladders/<name>.toml): each step leads to every step after it."""
import glob
import os

from story import AURAS, EMBLEMS, LINE, pack_id, read, three_problem

LADDERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ladders")
LOOK = ("accent", "color", "emblem")
SLOTS = 8


def ladders():
    return [read(path) for path in sorted(glob.glob(os.path.join(LADDERS, "*.toml")))]


def steps_after(name, found=None):
    """The steps a fighter can still climb, in order, each with the cost and the strength it has for him."""
    for ladder in ladders() if found is None else found:
        steps = ladder["step"]
        at = next((n for n, step in enumerate(steps) if step["fighter"] == name), None)
        if at is not None:
            own = {key: ladder.get(key, {}).get(name, {}) for key in ("cost", "attack")}
            return [{**step, **{key: own[key].get(step["fighter"], step[key]) for key in own}} for step in steps[at + 1:]]
    return []


def climbs(name, found=None):
    """Names of the steps ahead, or None for a fighter on no ladder."""
    found = ladders() if found is None else found
    on = any(step["fighter"] == name for ladder in found for step in ladder["step"])
    return [step["name"] for step in steps_after(name, found)] if on else None


def links(name, aura, found=None):
    """Forms of the pack: `character` is the fighter it becomes, whose own moves, scripts and art take over; `form` opens one of his own."""
    return [{"id": pack_id(step["fighter"]), "name": step["name"], "character": pack_id(step["fighter"]), **({"characterForm": step["form"]} if "form" in step else {}), "cost": step["cost"], "attack": step["attack"], "defense": step["defense"],
             "awakening": {"element": aura.get(step["element"], step["element"]), **{key: step[key] for key in LOOK}}} for step in steps_after(name, found)]


def ladder_problems(found, names):
    out, seen = [], set()
    for ladder in found:
        for n, step in enumerate(ladder["step"]):
            who = step["fighter"]
            out.append(None if who in names else f"{who} is not a fighter")
            out.append(f"{who} stands on two steps" if who in seen else None)
            seen.add(who)
            if n:
                out += [three_problem(step["line"], LINE), None if step["element"] in AURAS and step["emblem"] in EMBLEMS else f"look of {step['name']}"]
        out.append(None if len(ladder["step"]) <= SLOTS else f"the wheel holds {SLOTS} slots")
    return [p for p in out if p]
