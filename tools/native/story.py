"""Story of a converted fighter: forms, one more special, what it says and who it knows (stories/ and bonds/)."""
import glob
import os
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
STORIES, BONDS = os.path.join(HERE, "stories"), os.path.join(HERE, "bonds")
CAST = {"shot", "wave", "beam", "pillar", "bolt", "rain", "nova", "clones", "heal", "power"}
STRIKE = {"rush", "rise", "blink", "counter", "throw"}
KINDS = {"rival", "enemy", "family", "friend", "mentor", "teammate", "love"}
AURAS = {"fire", "ice", "lightning", "water", "earth", "wind", "dark", "light"}
EMBLEMS = {"star", "ropes", "thousand_blades", "wolf", "oni", "seal", "crescents", "pinwheel", "cyclone", "ice_blades", "dragon", "helm", "eclipse",
           "moon", "lotus", "snowflake", "crown", "reactor", "hourglass", "ape", "ki_blaze"}
TURNS = ("a_opens", "b_answers", "b_opens", "a_answers")
COUNTS = {"intro": 2, "taunt": 2, "win": 2, "low": 1}
LINE, MOTIVE = 74, 170
OWN_IDS = {"BlackWidow": "black_widow"}


def read(path):
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def load(name):
    path = os.path.join(STORIES, f"{name}.toml")
    return read(path) if os.path.exists(path) else None


def bonds():
    return [b for path in sorted(glob.glob(os.path.join(BONDS, "*.toml"))) for b in read(path)["bond"]]


def links(story):
    """Transformations into another fighter (exact/<Name>.toml): no move of their own, they come after the forms of the story."""
    return [{"id": f["id"], "name": f["name"], "character": f["character"], "characterForm": f["characterForm"], "cost": 1500, "attack": 1.3, "defense": 1.2,
             "awakening": {k: f[k] for k in ("element", "emblem", "color", "accent")}} for f in story.get("links", [])]


def three_problem(words, limit):
    if len(words) != 3 or not all(isinstance(w, str) and w.strip() for w in words):
        return "needs English, Portuguese and Spanish"
    long = [w for w in words if len(w) > limit]
    return f"longer than {limit}: {long[0]!r}" if long else None


def own_moves(spec):
    """Specials, supers (a fighter remade from zero has two) and the ultimate."""
    return [*spec["specials"], *(spec.get("supers") or [spec["super"]]), spec["ultimate"]]


def known_poses(spec):
    """Poses the spec already uses, split into the ones that cast and the ones that strike."""
    cast, strike = set(), set()
    for move in own_moves(spec):
        used = move["pose"] if isinstance(move["pose"], list) else [move["pose"]]
        (cast if move["do"] in CAST else strike).update(str(p) for p in used)
    return cast, strike


def move_problem(move, spec):
    if move.get("do") not in CAST | STRIKE:
        return f"unknown template {move.get('do')}"
    if "pose" not in move or "name" not in move:
        return "a move needs a name and a pose"
    cast, strike = known_poses(spec)
    used = {str(p) for p in (move["pose"] if isinstance(move["pose"], list) else [move["pose"]])}
    if not used <= cast | strike and not move.get("seen"):
        return f"pose {sorted(used - cast - strike)} is not in the spec; look at the picture and add seen = true"
    if move["name"] in {m["name"] for m in own_moves(spec)}:
        return f"repeats {move['name']}"
    return None


def problems(name, spec, story):
    out = [three_problem(story["motive"], MOTIVE)]
    forms = story["forms"]
    out.append(None if 2 <= len(forms) <= 3 else "needs two or three forms")
    out.append(None if spec["form"] in [f["name"] for f in forms] else f"the form {spec['form']!r} of the spec is missing")
    for form in forms:
        out += [three_problem(form["line"], LINE), move_problem(form["move"], spec),
                None if form["element"] in AURAS else f"aura {form['element']}", None if form["emblem"] in EMBLEMS else f"emblem {form['emblem']}"]
    for form in story.get("links", []):
        out += [three_problem(form["line"], LINE), None if form["element"] in AURAS and form["emblem"] in EMBLEMS else f"look of {form['name']}"]
    out.append(move_problem(story["extra"], spec))
    names = [story["extra"]["name"], *(f["move"]["name"] for f in forms)]
    out.append(None if len(set(names)) == len(names) else "repeats a move name")
    for kind, count in COUNTS.items():
        lines = story["lines"][kind]
        out.append(None if len(lines) == count else f"{kind} needs {count} lines")
        out += [three_problem(line, LINE) for line in lines]
    return [f"{name}: {p}" for p in out if p]


def bond_problems(found, names):
    out, seen = [], set()
    for bond in found:
        pair = tuple(sorted((bond["a"], bond["b"])))
        label = " x ".join(pair)
        out += [f"{label}: {n} is not a fighter" for n in pair if n not in names]
        out += [f"{label}: declared twice"] if pair in seen else []
        out += [] if bond["kind"] in KINDS else [f"{label}: kind {bond['kind']}"]
        out += [f"{label}.{turn}: {p}" for turn in TURNS if (p := three_problem(bond[turn], LINE))]
        seen.add(pair)
    return out


def pack_id(name):
    return OWN_IDS.get(name, f"{name.lower()}_umf")


def rivals(name, found):
    """What `name` says to each fighter it knows, keyed the way the game looks them up."""
    out = {}
    for bond in found:
        for me, other, opens, answers in (("a", "b", "a_opens", "a_answers"), ("b", "a", "b_opens", "b_answers")):
            if bond[me] != name:
                continue
            intro, taunt = bond[opens], bond[answers]
            out[pack_id(bond[other])] = {
                "kind": bond["kind"], "intro": intro[0], "taunt": taunt[0],
                "translations": {lang: {"intro": intro[n], "taunt": taunt[n]} for n, lang in ((1, "pt"), (2, "es"))}}
    return out


if __name__ == "__main__":
    specs = {os.path.basename(p)[:-5]: read(p) for folder in ("specs", "remakes") for p in glob.glob(os.path.join(HERE, folder, "*.toml"))}
    found = [p for name, spec in sorted(specs.items()) if (story := load(name)) for p in problems(name, spec, story)] + bond_problems(bonds(), set(specs) | {"BlackWidow", "Goku_SSJ4", "Goku_SSJ4_Vision"})
    import words
    found += [p for name in words.names() for p in words.problems(name)]
    print("\n".join(found) or "ok")
    print(f"{sum(load(n) is not None for n in specs)} stories of {len(specs)}, {len(words.names())} more in words/, {len(bonds())} bonds")
