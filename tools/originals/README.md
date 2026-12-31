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
2. **Animation** (`motion.py`): breathing, wind-up, hold and return frames, made by bending the fighter's own drawings. No new art. `fluid.py` does the same for dizziness, taunt, victory, defeat and falls, so none of them is a still.
3. **Moves** (`kit.py`, `boxes.py`): hurt boxes follow the body of each frame and never the effect, hit boxes follow the limb or blade that hits, missing chains are added, and skills use the game's own hit and swing sounds.
4. **New poses and moves** (`unify.py`, `derive.py`, `extend.py`): only for a recipe that asks for them. One palette for drawings that came with different colors, new poses made by turning a limb or the whole body of an existing drawing, props cut out of the drawings (crows, flames, moon), and the moves and forms written in `moves/<Name>.json`.
5. **Combos** (`tune.py`): finds the smallest change in stun, step and startup that makes each declared cancel connect, and stores it in `tunes/<Name>.json`.

| File | Holds |
| --- | --- |
| `recipes/<Name>.toml` | what is particular to one fighter: effect colors, places to clean, where each blow hits |
| `recipes/base.toml` | poses and animations shared by all |
| `scales/<Name>.json` | size of each pose compared with the idle one |
| `tunes/<Name>.json` | numbers found by `tune.py`, do not edit by hand |
| `forms/<Name>.json` | forms written from scratch, by the id of the old form they replace |
| `kits/<Name>.json` | a move list rebuilt by hand: `moves` by id (`null` deletes a field), `drop`, `anims`, `unused`, form moves and `helpers` |
| `moves/<Name>.json` | hand-written moves, animations, forms and colors added once the new poses exist, in short form (`remove` drops old moves first). A frame is `pose*ticks`, `!` marks the one that hits (`!footF` names the limb) and `@8` lifts it 8 units |
| `extra/<Name>/*.png` | finished drawings added on top of the old pack (`tauntPose`, `dizzy0`); a name the old pack already has stops the build. They take the size and axis of the stance shown in the fight; `[extraScale]` in the recipe corrects a drawing made bigger or smaller, `[shift]` one drawn off the axis (pixels, positive moves it forward) |
| `packed/<Name>.txt` | fingerprint of the recipe, scales, tunes, forms, kit, moves and extra drawings that built the committed zip; a test fails when one changed and the zip did not |
| `draft.py` | writes a first recipe for a new fighter |

`full = [...]` keeps a drawing with its painted aura, used only in the charge and burst frames. It never counts for the body boxes.

A recipe can also hold `[unify]` (colors of each material), `[pose]` (a new pose made `from` another one), `[strands]` and `[zones]` (hair, arms and legs those poses move) and `[prop]` (a piece of a drawing kept as its own picture). `recipes/Oboro.toml` uses all of them.

For the hair to change in a transformation, `art.style.colors` has to hold the real colors of the drawings, and the frame needs an `awakeningHair` box, which `[unify]` recipes get by themselves.
