"""Sound files of a converted fighter: Vorbis instead of WAV, plus the bank that dresses the new moves."""
import json
import os
import re
import subprocess
import zipfile

from kit import BANK

QUALITY = "3"


def compress(folder):
    """Re-encodes every snd_*.wav as .ogg (about a tenth of the size); a file ffmpeg refuses stays as it is."""
    for f in sorted(os.listdir(folder)):
        if not re.fullmatch(r"snd_\d+_\d+\.wav", f):
            continue
        wav, ogg = os.path.join(folder, f), os.path.join(folder, f[:-4] + ".ogg")
        done = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                               "-c:a", "libvorbis", "-q:a", QUALITY, ogg], capture_output=True)
        if done.returncode == 0 and os.path.getsize(ogg) and os.path.getsize(ogg) < os.path.getsize(wav):
            os.remove(wav)
        elif os.path.exists(ogg):
            os.remove(ogg)


def add_bank(folder, source, group=210):
    """Copies the bank sounds of another fighter into this one, as group BANK (group 210 in an original fighter, BANK in a converted one)."""
    added = []
    with zipfile.ZipFile(source) as zf:
        for entry in zf.namelist():
            m = re.search(rf"/snd_{group}_(\d+)\.ogg$", entry)
            if m:
                with open(os.path.join(folder, f"snd_{BANK}_{m.group(1)}.ogg"), "wb") as fh:
                    fh.write(zf.read(entry))
                added.append([BANK, int(m.group(1))])
    if len(added) != 15:
        raise ValueError(f"{source}: {len(added)} of the 15 bank sounds")
    path = os.path.join(folder, "meta.json")
    with open(path) as fh:
        meta = json.load(fh)
    meta["sounds"] = sorted(meta.get("sounds", []) + added)
    with open(path, "w") as fh:
        json.dump(meta, fh, separators=(",", ":"))
