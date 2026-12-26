# Overlays of the converted Goku SSJ4

CNS patches layered on the exact migration of a `chars/` fighter with `mugen2umf convert ... --extra tools/overlays/<name>_extra.json` (ultimate-mugen). An entry of `scripts.cns` in the extra file is read from this folder.

- `goku_ssj4_extra.json` rebuilds `umf/Goku_SSJ4_UMF` from `chars/Goku_SS4.zip`, which now lives in the git history: `python -c "import sys; sys.path.insert(0, 'tools/native'); from original import original; print(original('Goku_SS4'))"` prints the path of a copy.
- `goku_ssj4_vision_extra.json` and the `goku_ssj4_vision_*.cns` files belong to `umf/Goku_SSJ4_Vision_UMF`.

The engine tests of ultimate-mugen play some of these files. Its `fighters.lock.json` pins them in `scripts`, so after changing one run `node scripts/fetch-fighters.mjs --pin <commit>` there.

| File | Changes |
|---|---|
| `goku_ssj4_beam_kinds.cns`, `_beam_muzzle.cns`, `_beam_stream.cns` | Kamehameha x10, Instant and Super Kamehameha: the beam grows from the hands to `StageFrontEdgeDist`, so it also crosses the widest Tournament of Power arena, and it has no blind spot at point-blank range |
| `goku_ssj4_ki_blast.cns` | ground and air ki blasts turn to `NearestFoe`, in front, behind, above or below, and chase it until contact. Nothing in the aim is random |
| `goku_ssj4_energy_blast.cns` | Super Energy Blast fans out in a fixed order, then every blast homes in on `NearestFoe` and never flies past it |
| `goku_ssj4_ryuken.cns` | the Ryu Ken dragon homes in at any distance and height, turns with `Turn`, tilts with `AngleDraw` and slows on contact |
| `goku_ssj4_taiyoken.cns` | the light blinds the whole map (60 ticks far away, 100 ticks up close) |
| `goku_ssj4_shunkan_ido.cns` | teleports next to `NearestFoe` on any platform and never past the edge of the arena |
| `goku_ssj4_ki_teleport.cns` | charged teleport: hold light and heavy punch (`x+y`) and drive a ghost of him with the direction. The ghost starts one step away, gathers speed while the direction is held and stops when it is let go, so the landing spot is always his choice: about 470 px in half a second and 1300 px in one second. The Tournament of Power camera follows the ghost. He goes on the tick of the release and is free again 7 ticks later. It spends no meter, but he stands still and open while he aims |
| `goku_ssj4_close_waves.cns` | wider Ki Liberation and an Explosive Wave that keeps growing |
| `goku_ssj4_routes.cns` | the beams and the Super Energy Blast in the air, cancels from normals on contact, and AI entries for far foes |
| `goku_ssj4_afterimage.cns` | `AfterImage` trails on the skills |
| `goku_ssj4_size_and_power.cns` | effects follow the new body size, and every hit is 4 times stronger, times 1.3 for each transformation |
| `goku_ssj4_genki_dama.cns`, `_genki_dama_sphere.cns`, `_genki_dama_burst.cns` | Genki Dama (`y+z`, 1000 power): the sphere is ready in 1 second. Keep holding and it goes on growing while he spends 12 power per tick, until it is wider than the whole map (2000 more power, about 4 seconds). The camera steps back with it. Let go to throw it: the energy condenses to a sphere 460 px wide, chases `NearestFoe` wherever it goes, grinds and bursts. Damage follows the growth: about 1500 for a quick one and 15000 with the full charge, with 9000 for the others in the burst. He can be hit while he gathers energy |
| `goku_ssj4_dragon_fist.cns`, `_dragon_fist_finish.cns` | Dragon Fist (`x+z`): a rush with the golden dragon that crosses any map, drills the foe and launches it. Costs 1000 power |
| `goku_ssj4_aimed_kick.cns` | Aimed Kick (`b` in the air, free): the kick of Goku SSJ4 Vision. He dives foot first at `NearestFoe` in any direction, bounces off on contact and can dive again |
| `goku_ssj4_meteor_kicks.cns` | Meteor Kicks (`y`, 300 power): he leaps above the foe and dives feet first up to 5 times, one more per transformation. Every dive aims again at `NearestFoe`, on any side and height |
| `goku_ssj4_meteor_rush.cns` | Meteor Rush (`x`, 500 power): a dash through shots, a flurry, an uppercut, a teleport above the foe and a smash to the floor |
| `goku_ssj4_ki_barrage.cns` | Ki Barrage (hold `z`, or hold down and `y`): shots for as long as the button is held, 40 power each, 200 to start. Every one chases `NearestFoe` at any side and height |
| `goku_ssj4_zanzoken_counter.cns` | Zanzoken Counter (down and `x`, free): for 28 ticks any blow or shot hits only an afterimage, and he answers from behind. If nothing comes he is open for 12 ticks |
| `goku_ssj4_forms.cns` | palette of each transformation: Limit Breaker and Super Saiyan 5 |
