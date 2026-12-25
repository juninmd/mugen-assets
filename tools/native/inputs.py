"""Finds free commands, so that a new move never steals the input of an original one."""
import re

PUNCH, KICK = ("x", "y", "z"), ("a", "b", "c")
QCF, QCB, DP, RDP = "~D, DF, F", "~D, DB, B", "~F, D, DF", "~B, D, DB"
BF, DD, FF, BB = "~B, F", "~D, D", "F, F", "B, B"
HCF, HCB, BDF = "~B, DB, D, DF, F", "~F, DF, D, DB, B", "~B, D, F"
SPECIALS = [(m, b) for b in (PUNCH, KICK, ("a+b", "b+c", "x+y", "y+z")) for m in (QCF, QCB, DP, RDP, BF, DD, HCF, HCB, BDF)]
SUPERS = [(m, b) for m in (QCF, QCB, HCF, HCB, BF, DD, RDP, DP) for b in ("x+y", "a+b", "y+z", "b+c")]
# "F ... F" would also start the dash of every fighter that runs on F, F, so each direction ends only one half.
ULTIMATES = [(m, b) for m in ("~D, DB, B, D, DF, F", "~D, DF, F, D, DB, B") for b in ("x+y", "y+z", "a+b", "b+c")]
CHORDS = ("x+a", "y+b", "z+c", "x+b", "y+a", "x+c", "z+a", "y+c", "z+b", "x+y", "a+b", "y+z", "b+c", "x+z", "a+c")
RING = ["U", "UF", "F", "DF", "D", "DB", "B", "UB"]


def parse(command):
    """(directions, buttons): "~D, DF, F, x+y" gives (["D", "DF", "F"], {"x", "y"})."""
    path, buttons = [], set()
    for step in re.sub(r"[~$/>\d\s]", "", command.split(";")[0]).split(","):
        parts = step.split("+")
        if parts[0].upper() in RING and parts[0] not in "abcxyz":
            path.append(parts[0].upper())
            parts = parts[1:]
        buttons |= {p for p in parts if p in "abcxyz" and p}
    return path, buttons


def rolled(path):
    """Adds the diagonals a real stick passes through between two directions."""
    out = path[:1]
    for step in path[1:]:
        a, b = RING.index(out[-1]), RING.index(step)
        turn = (b - a) % 8
        way = 1 if turn < 4 else -1
        while turn != 4 and RING[(a + way) % 8] != step and a != b:
            a = (a + way) % 8
            out.append(RING[a])
        out.append(step)
    return out


def inside(short, long):
    steps = iter(long)
    return all(s in steps for s in short)


def steals(ours, theirs):
    """True when whoever types `theirs` also completes `ours`."""
    path, buttons = ours
    return bool(path) and buttons <= theirs[1] and inside(path, rolled(theirs[0]))


def free(pool, taken):
    for motion, buttons in pool:
        for button in buttons if isinstance(buttons, tuple) else (buttons,):
            ours = parse(f"{motion}, {button}")
            if not any(steals(ours, t) or ours == (t[0], t[1]) for t in taken):
                return f"{motion}, {button}", ours
    raise ValueError("no free command left")


def assign(specials, supers, ultimates, original):
    taken = [t for t in (parse(c) for c in original) if t[0] and t[1]]
    out = {}
    for group, pool in ((ultimates, ULTIMATES), (supers, SUPERS), (specials, SPECIALS)):
        for name in group:
            out[name], ours = free(pool, taken)
            taken.append(ours)
    return out


def held(command):
    """Every pair of attack buttons that one step of the command asks for together."""
    steps = re.sub(r"[~$/>\d\s]", "", command.split(";")[0]).split(",")
    return [frozenset(p for p in step.split("+") if p in PUNCH + KICK) for step in steps]


def chord(original):
    """Two attack buttons at once that no original command uses, not even at the end of a motion."""
    taken = [buttons for command in original for buttons in held(command) if len(buttons) > 1]
    return next((c for c in CHORDS if not any(frozenset(c.split("+")) <= t for t in taken)), None)
