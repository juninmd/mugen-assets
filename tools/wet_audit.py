"""Audit fighter sprites for stray alpha islands and pinholes using wet-pixels (or Pillow/NumPy fallback)."""
import argparse
import json
import shutil
import subprocess
import tempfile
import zipfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
_NEIGHBORS_4 = ((-1, 0), (1, 0), (0, -1), (0, 1))
_NEIGHBORS_8 = _NEIGHBORS_4 + ((-1, -1), (-1, 1), (1, -1), (1, 1))


def _label_components(mask: np.ndarray, eight: bool = False):
    """Label connected True regions in a 2D bool array; returns (labels, count)."""
    h, w = mask.shape
    labels = np.zeros((h, w), dtype=np.int32)
    neighbors = _NEIGHBORS_8 if eight else _NEIGHBORS_4
    arr = mask.tolist()
    count = 0
    for y0 in range(h):
        row = arr[y0]
        for x0 in range(w):
            if not row[x0] or labels[y0, x0]:
                continue
            count += 1
            labels[y0, x0] = count
            q = deque([(y0, x0)])
            while q:
                y, x = q.popleft()
                for dy, dx in neighbors:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and arr[ny][nx] and not labels[ny, nx]:
                        labels[ny, nx] = count
                        q.append((ny, nx))
    return labels, count


def analyze_array(rgba: np.ndarray, largest: int = 10):
    """Return (islands, holes, small_holes, stray_islands) for an RGBA uint8 array."""
    fg = rgba[..., 3] > 0
    lab, n_isl = _label_components(fg, eight=True)
    stray = []
    if n_isl > 1:
        counts = np.bincount(lab.ravel())
        sizes = [(int(counts[i]), i) for i in range(1, n_isl + 1)]
        sizes.sort(reverse=True)
        for sz, idx in sizes[1:]:
            ys, xs = np.where(lab == idx)
            stray.append({"size": sz, "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]})

    bg = ~fg
    bg_lab, n_bg = _label_components(bg, eight=False)
    border = set(bg_lab[0, :].tolist()) | set(bg_lab[-1, :].tolist()) | set(bg_lab[:, 0].tolist()) | set(bg_lab[:, -1].tolist())
    border.discard(0)
    bg_counts = np.bincount(bg_lab.ravel())
    holes = 0
    small_holes = 0
    for i in range(1, n_bg + 1):
        if i in border:
            continue
        holes += 1
        sz = int(bg_counts[i])
        if sz <= largest:
            small_holes += 1
    return n_isl, holes, small_holes, stray


def fix_stray_islands(rgba: np.ndarray, max_speck: int = 48):
    """Erase disconnected foreground specks up to max_speck pixels (never touches the main body)."""
    fg = rgba[..., 3] > 0
    lab, n_isl = _label_components(fg, eight=True)
    if n_isl <= 1:
        return rgba, 0
    counts = np.bincount(lab.ravel())
    sizes = [(int(counts[i]), i) for i in range(1, n_isl + 1)]
    sizes.sort(reverse=True)
    out = rgba.copy()
    removed = 0
    for sz, idx in sizes[1:]:
        if sz <= max_speck:
            out[lab == idx] = 0
            removed += 1
    return out, removed


def wet_pixels_components(path: Path, largest: int = 10):
    """Call `pixel components` when wet-pixels is installed; return None otherwise."""
    if not shutil.which("pixel"):
        return None
    r = subprocess.run(["pixel", "components", str(path), "--largest", str(largest)], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    data = json.loads(r.stdout)
    frame = data["frames"][0]
    return int(frame["islands"]), int(frame["holes"]), len(frame["small"])


def audit_paths(paths, largest: int = 10, fix: bool = False, max_speck: int = 48, use_cli: bool = True):
    rows = []
    fixed_total = 0
    for path in sorted(paths):
        rgba = np.asarray(Image.open(path).convert("RGBA")).copy()
        n_isl, holes, small, stray = analyze_array(rgba, largest=largest)
        cli = wet_pixels_components(path, largest=largest) if use_cli else None
        if cli is not None:
            n_isl, holes, small = cli
        removed = 0
        if fix and any(s["size"] <= max_speck for s in stray):
            rgba, removed = fix_stray_islands(rgba, max_speck=max_speck)
            if removed:
                Image.fromarray(rgba, mode="RGBA").save(path, optimize=True)
                fixed_total += removed
                n_isl, holes, small, stray = analyze_array(rgba, largest=largest)
        rows.append({
            "sprite": path.name,
            "islands": n_isl,
            "holes": holes,
            "small": small,
            "stray": stray,
            "removed": removed,
        })
    return rows, fixed_total


def main():
    ap = argparse.ArgumentParser(description="Audit fighter PNG sprites using wet-pixels components.")
    ap.add_argument("target", help="Fighter name (checks tools/originals/extra/<Name>), folder, or umf/*.zip")
    ap.add_argument("--largest", type=int, default=10, help="Flag interior holes up to this many pixels")
    ap.add_argument("--fix-islands", action="store_true", help="Remove tiny stray islands from a folder/extra target")
    ap.add_argument("--max-speck", type=int, default=48, help="Max pixel count for a stray island to erase")
    ap.add_argument("--json", action="store_true", help="Output full JSON report")
    ap.add_argument("--no-cli", action="store_true", help="Skip calling wet-pixels CLI and use built-in check")
    args = ap.parse_args()

    target = Path(args.target)
    if not target.exists():
        candidate = ROOT / "tools" / "originals" / "extra" / args.target
        if candidate.exists():
            target = candidate
        else:
            z = ROOT / "umf" / f"{args.target}_UMF.zip"
            if z.exists():
                target = z
            else:
                raise SystemExit(f"not found: {args.target}")

    if target.is_file() and target.suffix == ".zip":
        if args.fix_islands:
            raise SystemExit("--fix-islands works on source PNG folders, not directly on zips")
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(target) as z:
                pngs = [n for n in z.namelist() if n.endswith(".png") and not n.endswith("portrait.png")]
                out = Path(tmp)
                extracted = []
                for n in sorted(pngs):
                    dst = out / Path(n).name
                    dst.write_bytes(z.read(n))
                    extracted.append(dst)
            rows, fixed = audit_paths(extracted, largest=args.largest, fix=False, use_cli=not args.no_cli)
    else:
        pngs = sorted(target.glob("*.png"))
        rows, fixed = audit_paths(pngs, largest=args.largest, fix=args.fix_islands, max_speck=args.max_speck, use_cli=not args.no_cli)

    if args.json:
        print(json.dumps({"target": str(target), "fixed": fixed, "sprites": rows}, indent=2))
        return

    flagged = [r for r in rows if r["islands"] > 1 or r["small"] > 0]
    print(f"Audited {len(rows)} sprites in {target} (flagged={len(flagged)}, fixed_islands={fixed})")
    for r in flagged:
        extra = f" stray={r['stray']}" if r["stray"] else ""
        rem = f" removed={r['removed']}" if r["removed"] else ""
        print(f"  {r['sprite']:20s}: islands={r['islands']} holes={r['holes']} small={r['small']}{extra}{rem}")


if __name__ == "__main__":
    main()
