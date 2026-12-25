"""The M.U.G.E.N characters the native fighters are built from.

Once a fighter is converted its original leaves chars/, so it comes from the history of this repository.
"""
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAST_WITH_ORIGINALS = "75ec7429ee7378ee5880ab2885830e88eec19cfd"


def git(*args, **options):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, **options)


def original(name, cache=os.path.join(tempfile.gettempdir(), "mugen-assets-originals")):
    """Path of the author's zip: the one in chars/ when it is still there, else a copy taken from the history."""
    here = os.path.join(ROOT, "chars", f"{name}.zip")
    if os.path.exists(here):
        return here
    copy = os.path.join(cache, f"{name}.zip")
    if not os.path.exists(copy):
        blob = git("cat-file", "blob", f"{LAST_WITH_ORIGINALS}:chars/{name}.zip")
        if blob.returncode:
            raise FileNotFoundError(f"{name}: no original in chars/ nor in {LAST_WITH_ORIGINALS}; in a shallow clone run: git fetch origin {LAST_WITH_ORIGINALS}")
        os.makedirs(cache, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as fh:
            fh.write(blob.stdout)
        os.replace(fh.name, copy)
    return copy
