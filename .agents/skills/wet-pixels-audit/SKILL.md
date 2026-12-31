---
name: wet-pixels-audit
description: >-
  Audit, clean, and preview 2D pixel-art fighter sprites in mugen-assets using
  DeadInternetStudios/wet-pixels (Python + Pillow, no Godot required) and
  tools/wet_audit.py. Use when checking stray alpha islands, pinholes, palette
  drift, flickering frames, sliding feet, or generating animated GIF/WebP
  previews and cloth/sash wind cels.
---

# Wet Pixels Audit (`mugen-assets`)

Lightweight local quality gate for native and extra fighter sprites using
[`DeadInternetStudios/wet-pixels`](https://github.com/DeadInternetStudios/wet-pixels)
(MIT, Python 3.10+ + Pillow 10+, no Godot required).

## Install (once per machine)

```bash
python3 -m pip install git+https://github.com/DeadInternetStudios/wet-pixels.git
pixel doctor
```

Expected: `Core ready` and `Bundled runtime complete`. The optional Godot 4.8
check can be ignored for `mugen-assets` 2D PNG packs.

## Quick Sprite Audit & Stray-Island Cleanup

Use [`tools/wet_audit.py`](../../../tools/wet_audit.py) (uses `pixel components`
when installed, with a built-in Pillow/NumPy/SciPy fallback):

```bash
# Audit all extra sprites of a fighter (e.g. tools/originals/extra/Oboro)
python3 tools/wet_audit.py Oboro

# Remove tiny disconnected chroma-key specks (<= 48 px) from extra/<Name>
python3 tools/wet_audit.py Oboro --fix-islands

# Audit every PNG inside a packed zip (read-only)
python3 tools/wet_audit.py umf/Oboro_UMF.zip --json > /tmp/oboro_audit.json
```

When `--fix-islands` edits any PNG in `tools/originals/extra/<Name>/`, rebuild
the pack from commit `75ec742` and refresh generated indexes:

```bash
python3 tools/originals/rework.py <Name> --from /tmp/before/umf
python3 tools/catalog.py && python3 tools/check_previews.py
python3 -m unittest discover -s tools -p "test_*.py"
```

## Useful `wet-pixels` Commands (No Godot)

```bash
# Locate isolated marks and interior alpha pinholes in one PNG
pixel components tools/originals/extra/Oboro/overhead0.png --largest 10

# Extract the exact palette strip of a fighter's canonical idle
pixel palette /tmp/oboro/01_idle.png -o /tmp/oboro_palette.png

# Inspect a pose crop for flickering / jitter across frames
pixel steady /tmp/oboro_drawing --region 120 60 160 330 --shape

# Render a colour + silhouette proof plate or animated GIF/WebP preview
pixel proof /tmp/oboro_drawing --scale 2 -o /tmp/oboro_proof.png
pixel preview /tmp/oboro_drawing -o /tmp/oboro_loop.gif

# Generate an offline HTML frame-stepping reviewer
pixel reel /tmp/oboro_drawing -o /tmp/oboro_reel.html

# Generate editable wind/flutter cels for a sash, scarf, or coat tail strip
pixel wind /tmp/sash.png -o /tmp/breeze
```

## Rules for `mugen-assets`

- Never commit raw `wet-pixels` build folders, temporary GIFs, or Godot scenes.
- Only commit cleaned PNG sources in `tools/originals/extra/<Name>/`, updated
  recipes/tools, rebuilt `umf/<Name>_UMF.zip`, and regenerated CI files.
- Always inspect interior pinholes visually before filling them: gaps between
  fingers, hair strands, or cape folds are intentional.
- `wet-pixels` does not replace `generate_image` for drawing brand-new full-body
  fighting poses; use 2×2 multi-pose chroma-key sprite sheets for new cycles,
  then run `wet_audit.py` after slicing and cleaning.
