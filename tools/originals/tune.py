"""Search the smallest changes that make every declared cancel a real combo.

A link drops when the rival recovers before the second move lands and whiffs when the second move does not
reach. Dropped links get more hit-stun on the first move, then a shorter wind-up on the second; links that
whiff get a step forward on the second move. Limits keep the numbers inside what 99 M.U.G.E.N fighters use.

python tools/originals/tune.py Akio --probe <combo_probe binary> --game <ultimate-mugen checkout> --from <untouched zips>
"""
import argparse
import copy
import json
import shutil
import subprocess
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

from rework import HERE, dump, finish, prepare, rebuild

STUN = {"light": 15, "medium": 19, "heavy": 24}
FASTEST = {"normal": 5, "special": 8, "super": 9}
LONGEST_STEP = 7.5


def links(probe, game, fighter):
    out = subprocess.run([probe, "assets/chars", fighter], cwd=game, capture_output=True, text=True, check=True).stdout
    head, _, bad = out.partition(" bad ")
    words = head.split()
    pairs = [(*x.rsplit(":", 1)[0].split(">"), x.rsplit(":", 1)[1]) for x in bad.split()]
    return int(words[4]), int(words[2]), pairs


def install(out, data, game):
    chars = game / "assets" / "chars"
    shutil.rmtree(chars / "sprites" / data.stem, ignore_errors=True)
    shutil.copytree(out / "sprites", chars / "sprites" / data.stem)
    return chars / data.name


def windup(kit, move):
    from kit import first_strike
    strike = first_strike([move], move["anim"])
    return sum(max(f["ticks"], 0) for f in kit.d["anims"][move["anim"]]["frames"][:strike - 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--probe", required=True)
    ap.add_argument("--game", type=Path, required=True)
    ap.add_argument("--from", dest="source", type=Path, required=True)
    ap.add_argument("--rounds", type=int, default=14)
    a = ap.parse_args()
    path = HERE / "tunes" / f"{a.name}.json"
    path.unlink(missing_ok=True)
    tune, best = {"hitstun": {}, "step": {}, "haste": {}}, None
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(a.source / f"{a.name}_UMF.zip") as z:
            z.extractall(Path(tmp) / "in")
        out, _ = rebuild(a.name, Path(tmp) / "in", Path(tmp) / "out")
        _, data, kit = prepare(a.name, Path(tmp) / "in")
        live, plain = install(out, data, a.game), kit.d
        for turn in range(a.rounds):
            path.write_text(json.dumps(tune, indent=1, sort_keys=True) + "\n")
            kit.d = copy.deepcopy(plain)
            finish(kit, a.name)
            dump(kit.d, live)
            good, total, bad = links(a.probe, a.game, live.stem)
            if best is None or good > best[0]:
                best = (good, path.read_text())
            print(f"{a.name} round {turn}: {good}/{total}", flush=True)
            moves = {m["id"]: m for m in kit.moves()}
            changed = False
            for first, second, why in bad:
                src, dst = moves[first], moves[second]
                if why == "whiffs":
                    now = max([v["vel"][0] or 0 for v in dst.get("moves", []) if v["at"] == 1] or [0])
                    if now < LONGEST_STEP and dst["anim"]:
                        tune["step"][second] = min(max(now, tune["step"].get(second, 0)) + 1.5, LONGEST_STEP)
                        changed = True
                elif why == "drops":
                    level = max((h.get("level", "medium") for h in src["hits"]), key=list(STUN).index)
                    stun = tune["hitstun"].get(first, max(h.get("hitstun", 0) for h in src["hits"]) or STUN[level] - 4)
                    if stun < STUN[level]:
                        tune["hitstun"][first] = min(stun + 2, STUN[level])
                        changed = True
                    elif windup(kit, dst) > FASTEST[dst["kind"]]:
                        tune["haste"][dst["anim"]] = tune["haste"].get(dst["anim"], 0) + 1
                        changed = True
            if not bad or not changed:
                break
    path.write_text(best[1])
    print(a.name, "best", best[0], "left", dict(Counter(w for *_, w in bad)), [f"{x}>{y}:{w}" for x, y, w in bad][:14])


if __name__ == "__main__":
    main()
