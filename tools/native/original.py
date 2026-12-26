"""The M.U.G.E.N characters the native fighters are built from.

Once a fighter is converted its original leaves chars/, so it comes from the history of this repository.
"""
import os
import subprocess
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(tempfile.gettempdir(), "mugen-assets-originals")
BANKS = "75ec742"
SHARED = {"Carnage": ("Venom", "carnage.def")}


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True)


def from_history(name):
    path = f"chars/{name}.zip"
    removed = git("rev-list", "-1", "HEAD", "--", path).stdout.decode().strip()
    blob = git("cat-file", "blob", f"{removed}^:{path}")
    if not removed or blob.returncode:
        raise FileNotFoundError(f"{name}: no original in chars/ nor in the history; in a shallow clone run: git fetch --unshallow")
    return blob.stdout


def bank(name, cache=CACHE):
    """Zip of an original fighter as it was when its sounds still dressed the converted ones (group 210)."""
    copy = os.path.join(cache, f"{BANKS}-{name}.zip")
    if not os.path.exists(copy):
        blob = git("cat-file", "blob", f"{BANKS}:umf/{name}.zip")
        if blob.returncode:
            raise FileNotFoundError(f"{name}: not in {BANKS}; in a shallow clone run: git fetch --unshallow")
        keep(copy, save(blob.stdout))
    return copy


def keep(target, write):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    handle, draft = tempfile.mkstemp(dir=os.path.dirname(target))
    os.close(handle)
    write(draft)
    os.replace(draft, target)


def save(data):
    def write(path):
        with open(path, "wb") as fh:
            fh.write(data)
    return write


def only(source, definition):
    """The same files with a single .def, for a character who travels in the zip of another."""
    def write(path):
        with zipfile.ZipFile(source) as old, zipfile.ZipFile(path, "w") as new:
            for entry in old.namelist():
                if not entry.lower().endswith(".def") or os.path.basename(entry) == definition:
                    new.writestr(entry, old.read(entry))
    return write


def original(name, cache=CACHE):
    """Path of the author's zip: the one in chars/ when it is still there, else a copy taken from the history."""
    here = os.path.join(ROOT, "chars", f"{name}.zip")
    if os.path.exists(here):
        return here
    copy = os.path.join(cache, f"{name}.zip")
    if not os.path.exists(copy):
        host, definition = SHARED.get(name, (None, None))
        keep(copy, only(original(host, cache), definition) if host else save(from_history(name)))
    return copy
