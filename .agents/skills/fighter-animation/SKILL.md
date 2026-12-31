---
name: fighter-animation
description: >-
  Plan, review and fix the sprites and animations of the native fighters of
  mugen-assets: pose size and axis, frame timing, wind-up and recovery,
  breathing, walk cycles, palette and outline. Use when adding or changing
  drawings in tools/originals, writing a recipe, or judging whether a pose
  matches the rest of the fighter.
---

# Fighter animation (`mugen-assets`)

Use it to decide **what** is wrong with a drawing or an animation and how it should move. For stray pixels and holes in a PNG use [`wet-pixels-audit`](../wet-pixels-audit/SKILL.md).

## Limits of this repository

They win over anything in `references/`.

1. Art comes from finished PNG drawings. No sprite drawn by code. Bending, turning, recolouring or cutting a drawing the fighter already has is fine (`tools/originals/motion.py`, `derive.py`, `colour.py`).
2. No neural upscaler, smoothing or blurred resize on a sprite. It erases the face and the clusters.
3. The zips of the 22 originals are generated. Change `tools/originals/recipes/<Name>.toml`, never `umf/<Name>_UMF.zip`.
4. No tool that spends credits or needs an API key without the owner asking for that exact run.

## Steps

1. **Measure.** `python tools/pose_audit.py <Name> --sheet /tmp/<Name>.png` flags bodies that leave the axis and animations that are one still. It also draws the poses at fight size on the same floor line.
2. **Look at the sheet**, not only at the numbers. A flag can be right for the art: a hunched stance next to an upright walk needs new drawings, not a shift. Colour differences between poses only show here.
3. **Find the cause** in the table and read the reference it names.
4. **Fix the recipe**, run `tools/originals/rework.py <Name> --from <packs of 75ec742> --loose <folder>` and compare the sheet before and after.
5. **Check the fight did not change**: hits, reach and frame data of the blows are the same unless the task was about them.
6. Rebuild the zip, regenerate the JSON files listed in `AGENTS.md` and attach the before/after picture to the PR.

| What you see | Usual cause | Where to fix | Read |
| --- | --- | --- | --- |
| Fighter grows or shrinks in one pose | `refHeight` of another drawing | `[scale]`, `[trim]`, `scales/<Name>.json` | [critique_and_qa](references/critique_and_qa.md) |
| Body jumps when it walks or guards | drawing off the axis | `[shift]` | [sprite_pitfalls](references/sprite_pitfalls.md) |
| Clothes change colour between poses | drawings of two batches | `[[tint]]` with `zones` | [color_theory](references/color_theory.md) |
| Pose blinks or freezes | one or two stills | `[breathe]`, or a short way in and a loop | [animation_principles](references/animation_principles.md) |
| Blow has no weight | no wind-up or recovery | `windup`, `[limb]` | [animation_planning](references/animation_planning.md) |
| Feet slide in the walk | cycle and speed do not match | ticks of `walk`, `stats.walk` | [frame_timing](references/frame_timing.md) |

The game runs at 60 ticks per second and `pose*ticks` counts ticks: 4 ticks are 67 ms.

## Reading the references

They are copies of other people's skills, kept as they were ([SOURCES.md](SOURCES.md)). They speak of 16 to 64 pixel sprites, while these fighters are drawn on 400 pixels: take the principle, not the pixel counts. Scripts, manifests and pages they name (`quality_audit.py`, `sprite_clean.py`, `assemble_frames.py`, `mcp__aseprite__*`, `prompt-rules.md`...) belong to their projects and are not here.
