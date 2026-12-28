"""Read a fighter's recipe and complete it with what all of them share."""
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent / "recipes"
KICKS = ("lk", "hk", "clk", "akick", "air", "sweep", "slide", "dive", "lowKick", "kangaroo")
NO_WINDUP = ("idle", "01_", "jump", "run", "sg_", "crouch", "fly", "flip")


def limb(name, spec):
    """`jab1 = [from x, from y, to x, to y, half width?, hand?, turn?]` or the same as a table."""
    if isinstance(spec, dict):
        return spec
    kick = name.startswith(KICKS)
    rest = list(spec[4:]) + [None] * 3
    pick = lambda v, usual: usual if v is None else v
    raised = spec[1] - spec[3] > abs(spec[2] - spec[0]) * 1.4
    return {"stretch": not raised, "from": spec[:2], "to": spec[2:4], "wide": pick(rest[0], 50 if kick else 40), "hand": pick(rest[1], 60 if kick else 46), "turn": pick(rest[2], 6 if kick else 0)}


def names(frames):
    return [f.rsplit("*", 1)[0] if isinstance(f, str) else f.get("sprite") or f.get("pose") for f in frames]


def openings(doc, have):
    """First drawing of each strike: it gets a short crouched frame before it."""
    out = set()
    for v in doc["anims"].values():
        frames = v["frames"]
        hits = [isinstance(f, dict) and bool(f.get("hit")) for f in frames]
        first = names(frames)[0]
        if any(hits) and not hits[0] and first in have and not first.startswith(NO_WINDUP):
            out.add(first)
    return out


def load(name, doc, have):
    """`plain` keeps every drawing as it is: only boxes, numbers and sounds change."""
    own = tomllib.loads((HERE / f"{name}.toml").read_text(encoding="utf-8"))
    base = tomllib.loads((HERE / "base.toml").read_text(encoding="utf-8"))
    r = dict(own)
    r["limb"] = {k: limb(k, v) for k, v in own.get("limb", {}).items()}
    for k in own.get("blades", []):
        r["limb"][k] |= {"stretch": False, "turn": -10}
    if own.get("plain"):
        r["speedLines"] = []
        r.setdefault("windup", [])
        return r
    drawn = set(own.get("pose", {}))
    windup = set(own.get("windup", [])) | openings(doc, have)
    r["windup"] = sorted((windup & have) - set(r["limb"]) - set(own.get("still", [])))
    r["breathe"] = {k: v for k, v in base["breathe"].items() if v[0] in have and k not in have | drawn} | own.get("breathe", {})
    born = have | drawn | set(r["breathe"]) | {n + "_pre" for n in r["windup"]}
    r["swap"] = {k: v for k, v in base["swap"].items() if k not in born and v in born} | own.get("swap", {})
    shared = {}
    added = set(base.get("add", []))
    for k, frames in base["anims"].items():
        kept = [f for f, n in zip(frames, names(frames)) if n in born]
        if (k in doc["anims"] or k in added) and k not in own.get("keep", []) and len(kept) > 1:
            shared[k] = kept
    if "run0" not in have or "run" in own.get("streaks", []):
        shared["run"] = [f"sg_run_run{i}_fx*4" for i in range(4) if f"sg_run_run{i}_fx" in have] or shared.get("run", [])
    r["anims"] = {k: v for k, v in shared.items() if v} | own.get("anims", {})
    r["speedLines"] = own.get("speedLines", sorted(n for n in have if n.startswith("sg_run") and n.endswith("fx")))
    return r
