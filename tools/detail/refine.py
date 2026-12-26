"""Redraw the body sprites of a UMF pack at a higher pixel density, from its own pixels.

    pip install -r tools/detail/requirements.txt
    python tools/detail/refine.py Goku_SSJ4_UMF && python tools/pack_umf.py Goku_SSJ4_UMF
"""
import json
import pathlib
import sys
import tomllib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from palette import LUMA, Shades, read_act, write_act  # noqa: E402

MARGIN = 6
PREFIX = "d_"


def double(a):
    p = np.pad(a, 1, mode="edge")
    up, left, mid, right, low = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 1:-1], p[1:-1, 2:], p[2:, 1:-1]
    corner = (up != low) & (left != right)
    out = np.empty((a.shape[0] * 2, a.shape[1] * 2), a.dtype)
    out[::2, ::2] = np.where(corner & (left == up), left, mid)
    out[::2, 1::2] = np.where(corner & (up == right), right, mid)
    out[1::2, ::2] = np.where(corner & (left == low), left, mid)
    out[1::2, 1::2] = np.where(corner & (low == right), right, mid)
    return out


def shrink(planes, height, width):
    return np.stack([np.array(Image.fromarray(planes[..., k].astype(np.float32)).resize((width, height), Image.BOX)) for k in range(planes.shape[2])], -1)


def tone(rgb):
    return np.stack([rgb @ LUMA * 1.4, (rgb[..., 0] - rgb[..., 1]) * 0.8, (rgb[..., 2] - rgb[..., 1]) * 0.6], -1)


def without_specks(drawn, light, kept):
    p = np.pad(drawn, 1, mode="edge")
    near = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
    lone = (np.abs(light[near] - light[drawn][None]) > 28).all(0) & ~np.isin(drawn, kept)
    return np.where(lone, np.take_along_axis(near, np.argsort(light[near], 0)[1:2], 0)[0], drawn)


def refine(sprite, colors, shades, recipe, enlarge):
    density = recipe["density"]
    source = np.pad(sprite, MARGIN)
    height, width = source.shape
    size = (height * density, width * density)
    row, col = distance_transform_edt(source == 0, return_distances=False, return_indices=True)
    smooth = colors[double(double(source[row, col]))].astype(np.float32)
    drawn = shrink(enlarge(smooth[::2, ::2]), *size)
    drift = shrink(smooth, *size) - drawn
    drawn = np.clip(drawn + np.stack([gaussian_filter(drift[..., k], density * 0.7) for k in range(3)], -1), 0, 255)
    solid = np.kron(double(double(source)) != 0, np.ones((2, 2))).astype(np.float32)
    body = shrink(gaussian_filter(solid, 2.2)[..., None], *size)[..., 0] > 0.5
    grown = shades.grow(colors, sheen=False).astype(np.float32)
    wanted, known = tone(drawn), tone(grown)
    out = np.zeros(size, np.uint8)
    for y in range(MARGIN - 1, height - MARGIN + 1):
        for x in range(MARGIN - 1, width - MARGIN + 1):
            near = set(source[y - 1:y + 2, x - 1:x + 2].ravel().tolist()) - {0}
            if near:
                allowed = shades.allowed(near)
                cell = slice(y * density, (y + 1) * density), slice(x * density, (x + 1) * density)
                gap = ((wanted[cell][:, :, None] - known[allowed]) ** 2).sum(-1)
                out[cell] = allowed[gap.argmin(-1)]
    out = without_specks(out, grown @ LUMA, recipe["keep"])
    for entry, alias in shades.alias.items():
        out[out == entry] = alias
    out[~body] = 0
    edge = MARGIN * density
    return out[edge:-edge, edge:-edge]


def draw_all(job):
    import torch
    from upscale import Upscaler

    torch.set_num_threads(1)
    folder, names, recipe = job
    shades, colors, upscaler = Shades(recipe), read_act(folder / "pal1.act"), Upscaler()
    looks = shades.grow(colors).ravel().tolist()
    for name in names:
        picture = Image.fromarray(refine(np.array(Image.open(folder / name)), colors, shades, recipe, upscaler.enlarge))
        picture.putpalette(looks)
        picture.save(folder / (PREFIX + name), optimize=True, transparency=0)


def main(name, workers=4):
    recipe = tomllib.loads((HERE / f"{name}.toml").read_text())
    folder = HERE.parents[1] / "umf" / name / "sprites"
    meta_file = folder / "meta.json"
    meta = json.loads(meta_file.read_text())
    body = [s for s in meta["sff"]["sprites"] if s.get("file") and s["pal"] == recipe["palette"] and s["g"] not in recipe["skip"]]
    names = sorted({s["file"] for s in body})
    taken = {int(entry) for n in names for entry in np.unique(np.array(Image.open(folder / n)))}
    first, last = recipe["free"]
    clash = [entry for entry in taken if first <= entry <= last]
    if clash:
        raise SystemExit(f"palette entries {clash} are already used by the pack")
    from upscale import weights

    weights()
    with ProcessPoolExecutor(workers) as pool:
        list(pool.map(draw_all, [(folder, names[k::workers], recipe) for k in range(workers)]))
    shades = Shades(recipe)
    for act in folder.glob("pal*.act"):
        write_act(act, shades.grow(read_act(act)))
    for sprite in body:
        sprite["detail"] = {"file": PREFIX + sprite["file"], "density": recipe["density"]}
    meta_file.write_text(json.dumps(meta, separators=(",", ":"), ensure_ascii=False))
    print(f"{name}: {len(names)} sprites at {recipe['density']}x")


if __name__ == "__main__":
    for pack in sys.argv[1:]:
        main(pack)
