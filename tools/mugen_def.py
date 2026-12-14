"""Read M.U.G.E.N .def files inside a zip and check that what they reference is packed.

Standard library only: check_previews.py runs before the preview dependencies are installed.
"""
import posixpath
import re

# Files the engine ships in data/ and loads when the character does not pack its own copy.
ENGINE_FILES = {"common1.cns", "common.snd", "fight.def", "fightfx.sff", "fightfx.air", "common.air"}
CHAR_FILE_KEY = re.compile(r"^(cmd|cns|st\d*|stcommon|sprite|anim|sound|ai|pal\d+)$")


def parse_def(text):
    """Return list of (section, {key: value}) preserving order."""
    out, cur = [], None
    for line in text.splitlines():
        line = line.split(";")[0].strip()
        m = re.match(r"\[(.+?)\]", line)
        if m:
            cur = {}
            out.append((m.group(1).strip().lower(), cur))
        elif cur is not None and "=" in line:
            k, v = line.split("=", 1)
            cur[k.strip().lower()] = v.strip().strip('"')
    return out


def norm(path):
    return posixpath.normpath(path.replace("\\", "/")).lower()


def section(secs, name):
    return next((kv for s, kv in secs if s == name), {})


def char_missing(names, name, text):
    """Files in [Files] of <name>/<name>.def that are not in the zip (names: lowercased paths)."""
    out = []
    for key, value in section(parse_def(text), "files").items():
        if not value or not CHAR_FILE_KEY.match(key):
            continue
        if norm(f"{name}/{value}") in names or posixpath.basename(norm(value)) in ENGINE_FILES:
            continue
        out.append(f"{key}={value}")
    return out


def stage_refs(names, text):
    """Return (missing sprite file, declared music, missing music) for a stage .def; '' when none."""
    secs = parse_def(text)
    spr = section(secs, "bgdef").get("spr", "")
    spr_missing = ""
    if spr and not any(norm(c) in names for c in (spr, "stages/" + spr, "stages/" + posixpath.basename(norm(spr)))):
        spr_missing = spr
    music = section(secs, "music").get("bgmusic", "")
    return spr_missing, music, (music if music and norm(music) not in names else "")


def info(text):
    """[Info] of a .def: author and display name."""
    kv = section(parse_def(text), "info")
    return kv.get("author", ""), kv.get("displayname") or kv.get("name", "")
