# Original fighters: rework

Rebuilds the 22 original Ultimate MUGEN fighters from the packs that came before this tool. One command, one recipe per fighter, no hand edits in the zip.

```bash
pip install -r tools/originals/requirements.txt
git worktree add /tmp/before 75ec742            # last commit with the untouched packs
python tools/originals/rework.py Akio Shion --from /tmp/before/umf --layout <ultimate-mugen>/scripts/umf2-migrate.mjs
```

`--from` must hold the untouched packs: running it on a pack that was already rebuilt cuts it twice. `--loose <folder>` writes the fighter as loose files, to look at it before packing.

## What it does

1. **Drawings** (`sprites.py`, `layers.py`, `colour.py`): splits the painted effect from the body into its own `fx_<pose>` layer, gives back what the split took by mistake (blades, pale hair), removes impact stars, key-color stains and specks, and puts every pose at the same scale with the feet on the floor line.
2. **Animation** (`motion.py`): breathing, wind-up, hold and return frames, made by bending the fighter's own drawings. No new art.
3. **Moves** (`kit.py`, `boxes.py`): hurt boxes follow the body of each frame and never the effect, hit boxes follow the limb or blade that hits, missing chains are added, and skills use the game's own hit and swing sounds.
4. **Combos** (`tune.py`): finds the smallest change in stun, step and startup that makes each declared cancel connect, and stores it in `tunes/<Name>.json`.

| File | Holds |
| --- | --- |
| `recipes/<Name>.toml` | what is particular to one fighter: effect colors, places to clean, where each blow hits |
| `recipes/base.toml` | poses and animations shared by all |
| `scales/<Name>.json` | size of each pose compared with the idle one |
| `tunes/<Name>.json` | numbers found by `tune.py`, do not edit by hand |
| `forms/<Name>.json` | forms written from scratch, by the id of the old form they replace |
| `kits/<Name>.json` | a move list rebuilt by hand: `moves` by id (`null` deletes a field), `drop`, `anims`, `unused`, form moves and `helpers` |
| `packed/<Name>.txt` | fingerprint of the recipe, scales, tunes, forms and kit that built the committed zip; a test fails when one changed and the zip did not |
| `draft.py` | writes a first recipe for a new fighter |

`full = [...]` keeps a drawing with its painted aura, used only in the charge and burst frames. It never counts for the body boxes.
