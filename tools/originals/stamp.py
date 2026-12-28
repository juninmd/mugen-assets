"""Fingerprint of the recipe that shapes one pack, stored when it is packed, so a test can tell a stale zip."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fingerprint(name):
    files = [HERE / "recipes" / "base.toml", HERE / "recipes" / f"{name}.toml"]
    files += [HERE / kind / f"{name}.json" for kind in ("scales", "tunes", "forms", "kits", "moves")]
    extra = HERE / "extra" / name
    if extra.exists():
        files += sorted(extra.glob("*.png"))
    total = hashlib.sha256()
    for path in files:
        if path.exists():
            total.update(path.name.encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n"))
    return total.hexdigest()
