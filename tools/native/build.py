"""Rebuilds the native fighters: chars/<Name>.zip + specs/<Name>.toml -> umf/<Name>_UMF.zip.

Usage: python tools/native/build.py [Name ...]   (no name rebuilds every spec)
Needs MUGEN2UMF pointing at the `mugen2umf` binary of ultimate-mugen (cargo build --release -p mugen2umf) and ffmpeg.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from bundle import LEXICON, native_layer, read_toml  # noqa: E402
from pack_umf import STAMP  # noqa: E402
from readme import readme  # noqa: E402
from sounds import add_bank, compress  # noqa: E402
from story import bonds, load, rivals  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
SPECS = os.path.join(HERE, "specs")
TOOL = os.environ.get("MUGEN2UMF", "mugen2umf")
# The readme of these six asks not to be hosted without the author's permission: they have a spec and build by name on
# your own machine, but no converted copy of them is published in umf/ until the author agrees.
AWAITING_AUTHOR = {"Lobo", "MartianManhunter", "Rikard_Megumi", "Thor_Odinson", "Wonder_Woman_New52", "superman"}
DROPPED = {"report.md", "routes.json", "extra.json"}
EMAIL = re.compile(rb"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
IN_JSON = re.compile(rb"((?:\\[nrt])*)" + EMAIL.pattern)


def convert(name, out, title, layer=None, fighter=None):
    cmd = [TOOL, "convert", "--src", os.path.join(ROOT, "chars", f"{name}.zip"), "--out", out, "--id", fighter or f"{name.lower()}_umf", "--name", title]
    done = subprocess.run(cmd + (["--extra", layer] if layer else []), capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"{name}: {(done.stderr or done.stdout).strip()[-600:]}")


def author(name):
    with open(os.path.join(ROOT, "catalog.json"), encoding="utf-8") as fh:
        return next(e["author"] for e in json.load(fh) if e["kind"] == "chars" and e["name"] == name)


def author_notes(name, out):
    """The texts the authors shipped travel with the fighter, byte for byte except for e-mail addresses."""
    with zipfile.ZipFile(os.path.join(ROOT, "chars", f"{name}.zip")) as zf:
        for entry in sorted(e for e in zf.namelist() if e.lower().endswith(".txt")):
            os.makedirs(os.path.join(out, "author"), exist_ok=True)
            label = re.sub(r"[^\w. -]+", "_", os.path.basename(entry))
            with open(os.path.join(out, "author", label), "wb") as fh:
                fh.write(EMAIL.sub(f"(address in chars/{name}.zip)".encode(), zf.read(entry)))


def without_addresses(text):
    """Script comments of the authors, inside the JSON: a line break is written as an escape and must survive."""
    return IN_JSON.sub(lambda m: m[1] + b"(address removed)", text)


def build(name, out, plain=None):
    """Writes the finished bundle into `out`; `plain` is a folder with the exact conversion, when there is one already."""
    spec = read_toml(os.path.join(SPECS, f"{name}.toml"))
    spec["credit"] = spec.get("credit") or author(name)
    with tempfile.TemporaryDirectory() as tmp:
        folder = plain or os.path.join(tmp, "plain")
        if not plain:
            convert(name, folder, spec["name"])
        path = next(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".json") and f != "routes.json")
        with open(path, encoding="utf-8") as fh:
            base = json.load(fh)
        layer = os.path.join(tmp, "extra.json")
        with open(layer, "w", encoding="utf-8") as fh:
            json.dump(native_layer(spec, folder, base, load(name), rivals(name, bonds())), fh, ensure_ascii=False)
        convert(name, out, spec["name"], layer)
    fighter = os.path.join(out, f"{name.lower()}_umf.json")
    with open(fighter, "rb") as fh:
        clean = without_addresses(fh.read())
    json.loads(clean)
    with open(fighter, "wb") as fh:
        fh.write(clean)
    kind = spec.get("fx", spec["element"]) + ("_blade" if spec.get("blade") else "")
    compress(os.path.join(out, "sprites"))
    add_bank(os.path.join(out, "sprites"), os.path.join(ROOT, "umf", LEXICON["bank"][kind] + ".zip"))
    with open(os.path.join(out, "README.txt"), "w", encoding="utf-8") as fh:
        fh.write(readme(name, spec, out))
    author_notes(name, out)
    return out


def pack(name, folder):
    target = os.path.join(ROOT, "umf", f"{name}_UMF.zip")
    with zipfile.ZipFile(target + ".tmp", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for base, dirs, files in os.walk(folder):
            dirs.sort()
            for f in sorted(files):
                if f in DROPPED:
                    continue
                full = os.path.join(base, f)
                info = zipfile.ZipInfo(f"{name}_UMF/" + os.path.relpath(full, folder).replace(os.sep, "/"), STAMP)
                info.compress_type = zipfile.ZIP_STORED if f.endswith((".png", ".ogg")) else zipfile.ZIP_DEFLATED
                with open(full, "rb") as fh:
                    zf.writestr(info, fh.read())
    os.replace(target + ".tmp", target)
    return target


def make(name):
    with tempfile.TemporaryDirectory() as tmp:
        return pack(name, build(name, os.path.join(tmp, "out")))


def main(names):
    names = names or sorted({f[:-5] for f in os.listdir(SPECS) if f.endswith(".toml")} - AWAITING_AUTHOR)
    failed = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for name, job in [(n, pool.submit(make, n)) for n in names]:
            try:
                print("ok", job.result())
            except Exception as e:  # report and continue with the next fighter
                print(f"FAIL {name}: {e}")
                failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
