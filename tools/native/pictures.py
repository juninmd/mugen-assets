"""Picture files of a finished fighter: the same pixels in fewer bytes."""
import os
import subprocess

BATCH = 500


def squeeze(folder):
    """Packs every PNG of a folder tighter. The game reads palette indices, so color type, depth and palette stay as they are."""
    files = sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".png"))
    for at in range(0, len(files), BATCH):
        subprocess.run(["oxipng", "-o", "4", "--nx", "-i", "0", "-t", "1", "-q", *files[at:at + BATCH]], check=True)
