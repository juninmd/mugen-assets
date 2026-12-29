# Overlays of the converted Goku SSJ4

CNS patches layered on the exact migration of a `chars/` fighter with `mugen2umf convert ... --extra tools/overlays/<name>_extra.json` (ultimate-mugen). An entry of `scripts.cns` in the extra file is read from this folder.

- `goku_ssj4_extra.json` rebuilds `umf/Goku_SSJ4_UMF` from `chars/Goku_SS4.zip`, which now lives in the git history: `python -c "import sys; sys.path.insert(0, 'tools/native'); from original import original; print(original('Goku_SS4'))"` prints the path of a copy.
- `goku_ssj4_vision_extra.json` and the `goku_ssj4_vision/` folder belong to `umf/Goku_SSJ4_Vision_UMF`: `python tools/overlays/layer.py goku_ssj4_vision`, then `python tools/pack_umf.py Goku_SSJ4_Vision_UMF`. No M.U.G.E.N zip is needed. See [Goku SSJ4 Vision](#goku-ssj4-vision).

The engine tests of ultimate-mugen play some of these files. Its `fighters.lock.json` pins them in `scripts`, so after changing one run `node scripts/fetch-fighters.mjs --pin <commit>` there.

Every ability has one input of its own and no two inputs share an ability. `tools/test_goku_kit.py` checks it.

| File | Changes |
|---|---|
| `goku_ssj4_instant_kamehameha.cns` | Instant Kamehameha (`a+b`, 1000 power): he vanishes, appears beside `NearestFoe` on any side, distance and height, and fires at once |
| `goku_ssj4_super_kamehameha.cns` | Super Kamehameha (hold `b+c`, 1000 power and 14 more per tick of charge): the longer it is held, the thicker and stronger the beam. It takes 200 ticks to fill, and a full one turns red and does about 8 times the damage of the instant one. He floats to the height of `NearestFoe` while he charges |
| `goku_ssj4_beam_kinds.cns`, `_beam_muzzle.cns`, `_beam_stream.cns` | the beam of both Kamehamehas: it grows from the hands to `StageFrontEdgeDist`, so it also crosses the widest Tournament of Power arena, and it has no blind spot at point-blank range |
| `goku_ssj4_ki_blast.cns` | ground and air ki blasts turn to `NearestFoe`, in front, behind, above or below, and chase it until contact. Nothing in the aim is random |
| `goku_ssj4_taiyoken.cns` | the light blinds the whole map (60 ticks far away, 100 ticks up close) |
| `goku_ssj4_ki_teleport.cns` | charged teleport: hold light and heavy punch (`x+y`) and drive a ghost of him with the direction. The ghost starts one step away, gathers speed while the direction is held and stops when it is let go, so the landing spot is always his choice: about 470 px in half a second and 1300 px in one second. The Tournament of Power camera follows the ghost. He goes on the tick of the release and is free again 7 ticks later. It spends no meter, but he stands still and open while he aims |
| `goku_ssj4_close_waves.cns` | an Explosive Wave that keeps growing |
| `goku_ssj4_routes.cns` | input of the teleport and of the Explosive Wave (down, forward, `a`), and AI entries for far foes |
| `goku_ssj4_retired.cns` | states of the original that repeated another move (Ki Liberation, the old Shunkan Ido strike, Kamehameha x10, Super Energy Blast and Ryu Ken). Only the AI code of the original still jumps to them, and each one leads to the move that took its place. Their commands are listed in `mugenRetired` |
| `goku_ssj4_afterimage.cns` | `AfterImage` trails on the skills |
| `goku_ssj4_size_and_power.cns` | effects follow the new body size, and every hit is 4 times stronger, times 1.15 for each transformation (Goku SSJ4 has his own numbers in `goku_ssj4_forms.cns`) |
| `goku_ssj4_genki_dama.cns`, `_genki_dama_sphere.cns`, `_genki_dama_burst.cns` | Genki Dama (`y+z`, 1000 power): the sphere is ready in 1 second. Keep holding and it goes on growing while he spends 12 power per tick, until it is wider than the whole map (2000 more power, about 4 seconds). The camera steps back with it. Let go to throw it: the energy condenses to a sphere 460 px wide, chases `NearestFoe` wherever it goes, grinds and bursts. Damage follows the growth: about 1500 for a quick one and 15000 with the full charge, with 9000 for the others in the burst. He can be hit while he gathers energy |
| `goku_ssj4_dragon_fist.cns`, `_dragon_fist_finish.cns` | Dragon Fist (`x+z`): a rush with the golden dragon that crosses any map, drills the foe and launches it. Costs 1000 power |
| `goku_ssj4_aimed_kick.cns` | Aimed Kick (`b` in the air, free): the kick of Goku SSJ4 Vision. He dives foot first at `NearestFoe` in any direction, bounces off on contact and can dive again |
| `goku_ssj4_giant_swing.cns` | Giant Swing (`y`, free), after the throw of Goku SSJ4 Vision: he lunges, grabs the foe even when it guards, whirls it round by the feet and hurls it to the side he holds. A boss does not lift, so it takes the blow instead |
| `goku_ssj4_flight.cns` | Free Flight (down and `y`, free), after the flight of Goku SSJ4 Vision: eight directions, every air move works from it and he goes back to flying after it. The same input or the floor ends it, and so does a blow |
| `goku_ssj4_silver_guardian.cns` | Silver Guardian (`a+c`, only as Super Saiyan 5, 1500 power): a giant silver spirit around him for 10 seconds. It repeats his normal blows with a longer reach, takes 65% of the damage and he does not flinch. The same input again ends it with a leap and a hammer blow at `NearestFoe` |
| `goku_ssj4_meteor_rush.cns` | Meteor Rush (`x`, 500 power): a dash through shots, a flurry, an uppercut, a teleport above the foe and a smash to the floor |
| `goku_ssj4_ki_barrage.cns` | Ki Barrage (hold `z`): shots for as long as the button is held, 40 power each, 200 to start. Every one chases `NearestFoe` at any side and height |
| `goku_ssj4_zanzoken_counter.cns` | Zanzoken Counter (down and `x`, free): for 28 ticks any blow or shot hits only an afterimage, and he answers from behind. If nothing comes he is open for 12 ticks |
| `goku_ssj4_forms.cns` | palette and strength of each transformation: Limit Breaker 221, Super Saiyan 5 290, the level of Ultra Instinct. Super Saiyan 5 also takes 40% less damage than Super Saiyan 4, which is his answer to the dodge |

## Goku SSJ4 Vision

`layer.py` reads the scripts, commands, animations, palettes and art borrowed from `Goku_SSJ4_UMF` in the extra file and writes them over the pack. Running it twice gives the same pack. A `cns` entry is a file of this folder, or `{"from", "states", "replace"}` to reuse states of an overlay above with other numbers.

| File | Changes |
|---|---|
| `speed.cns`, `chains.cns` | faster walk, run and blows; double tap runs, dashes back, dashes in the air and bursts in flight |
| `flight.cns` | flight that `x+a` or the floor ends |
| `routes.cns` | inputs, combo cancels and AI entries |
| `charge_ki.cns` | hold Start to charge ki |
| teleport of `goku_ssj4_ki_teleport.cns` | the same teleport as Goku SSJ4: hold `x+y` and aim, farther the longer it is held |
| `kamehameha.cns`, `flash.cns` | the only Kamehameha (hold `b+c`, 400 power and more while it charges): from blue to the red x10, to the end of the stage. `x+y` while it charges moves him to the other side of the foe |
| `dragon_fist.cns` | Dragon Fist (`x+z`, 1000 power): chases the foe at any distance and height until it lands |
| `genki_dama.cns` | Genki Dama (hold `y+z`, 1000 power): he rises 300 px, three times the old height, with a sphere three times as wide that homes on the foe |
| `echo_combos.cns` | teleport combos: Echo Dance (`a+b`), Echo Drop (down and `a+b`), Blow From Behind (back and `a+b`) and the Zanzoken counter (`y+b`) |
| `echo_legion.cns` | Echo Legion (`a+c`, only as Super Saiyan 5, 1500 power) |
| `taunts.cns` | three taunts that give ki: Start with forward, back or down |
| `forms.cns` | silver palette of Super Saiyan 5 and the strength of each form: 196, 225 and 290, the level of Ultra Instinct. Super Saiyan 5 also takes 40% less damage |

`cns_compat.rs` of ultimate-mugen rewrites an `AngleDraw` scale that holds `Sin(` at load, so the sphere of `genki_dama.cns` uses `Cos(`.

## The kit every Goku shares

`tools/native/kits/goku.toml` names what `Goku_SSJ4` lends to the other Gokus (`kit = "goku"` in their spec): the overlays above, a few states and pictures, and the list of commands. `tools/native/goku_kit.py` lays them over the author's fighter, mapping each borrowed pose to one of its own, and `levels.toml` gives each form its strength. Three overlays exist only there:

| File | What it does |
| --- | --- |
| `goku_kit_full_power.cns` | the power-up of the forms that have no fire aura of their own |
| `goku_after_ssj5.cns` | Blue and Ultra Instinct swap the defense of the Super Saiyan 5 they came from for the one of their own step |
| `goku_ui_instinct.cns` | Ultra Instinct dodges by itself while he stands with no direction held. After 6 dodges in a row (9 as True Ultra Instinct, who also strikes back) he needs 2 seconds of breath. Throws still catch him |
