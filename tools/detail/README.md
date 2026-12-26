# More detail for a converted fighter

Redraws the body sprites of a UMF pack at 3 times the pixel density, starting only from the author's own pixels: smooth outlines, gradual shades inside each material and a sheen on the hair. No pose is invented and no drawing is replaced.

```bash
pip install -r tools/detail/requirements.txt
python tools/detail/refine.py Goku_SSJ4_UMF
python tools/pack_umf.py Goku_SSJ4_UMF && python tools/catalog.py
```

- The base sprites stay in the pack. Each detailed one is `d_<file>` and `sprites/meta.json` points to it with `"detail": {"file": "d_s0_0.png", "density": 3}`. An older engine ignores the key and draws the base sprite.
- Position, size, collision boxes and moves do not change: the engine divides the picture by its density.
- Sprites stay indexed, so every palette and transformation works. The extra shades live in palette entries the pack does not use (`free` in the recipe) and are mixed separately for each `pal*.act`.
- `<Name>.toml` is the recipe: palette of the body, groups left alone (`skip`), color ramps from light to dark.
- Run it again after `mugen2umf convert` rebuilds the pack, because the conversion writes a fresh `meta.json`.
- The enlarger is Real-ESRGAN anime 6B (xinntao, BSD-3), downloaded once and checked by SHA-256. The game does not use it.
