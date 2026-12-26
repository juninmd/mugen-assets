Goku SSJ4 UMF

Exact migration of the M.U.G.E.N pack Goku_SS4 (chars/Goku_SS4.zip) made with ultimate-mugen tools/mugen2umf: original states, commands and animations load through the same engine path as the M.U.G.E.N original. Art and sounds belong to the pack's authors; personal, non-commercial use.

UMF layer on top (ultimate-mugen tools/mugen2umf/overlays, goku_ssj4_extra.json):
- Kamehameha x10, its air version and the Super Kamehameha are drawn from the hands to the edge of the map and hit everyone in the way.
- Ki Blast and Energy Blast chase the nearest foe across the map, in front, behind, above or below.
- Ryu Ken dragon homes in on the nearest living foe in 2D at any distance, turns around when the foe is behind and slows on contact. Needs the engine NearestFoe redirection.
- Explosive Wave and Ki Liberation reach further, Taiyoken stuns the whole map and Shunkan Ido appears beside the foe at any distance.
- Charged Shunkan Ido: hold x+y to concentrate, aim with the direction and let go. A ghost shows the landing spot: it starts one step away, gathers speed while the direction is held and stops when it is let go. It spends no meter. The original ~D,DB,B,b version still appears beside the foe.
- Body 1.8 times larger (mugenConstants), as tall as the other fighters. Every hit is 4 times stronger.
- Genki Dama: hold y+z to make the sphere grow, let go to throw it. It homes in on the nearest foe. Costs 1000 power. Keep holding after the first second and it goes on growing for 12 power per tick, until it is wider than the whole map. Once thrown it condenses and chases that foe. Damage grows with it: about 1500 for a quick one, 15000 with the full charge.
- Aimed Kick: b in the air (free), the kick of Goku SSJ4 Vision. He dives foot first at the nearest foe in any direction, bounces off and can dive again.
- Meteor Kicks: y (300 power). He leaps above the foe and dives feet first up to 5 times, one more per transformation. Every dive aims again at the nearest foe.
- Meteor Rush: x (500 power). Dash, flurry, uppercut, teleport above the foe and a smash to the floor.
- Ki Barrage: hold z, or down and y (40 power per shot, 200 to start). Homing shots while the button is held.
- Zanzoken Counter: down and x (free). A blow or a shot hits only an afterimage and he answers from behind.
- Ki charge: hold Start. The original route asked for power < 0, so it never opened. Ultimate MUGEN now opens it when the fighter loads.
- Dragon Fist: x+z, a rush with the golden dragon that crosses the map. Costs 1000 power.
- Body sprites redrawn at 3 times the pixel density from the author's own pixels (tools/detail). Sizes, boxes and moves are the same; the original sprites stay in the pack.
- Transform button: Limit Breaker, then Super Saiyan 5 with silver hair and fur. Both are palettes (pal8.act, pal7.act) of the pack's own sprites. Each one makes every hit 1.3 times stronger.
- New routes: Kamehameha x10, Energy Blast and Ki Blast in the air, cancels after a hit, and an AI that uses the long-range moves.
- Skill afterimage trails through Statedef -2.
- The beam pieces (mugenCrops) are crops of the pack's own sprites, and the new skills (mugenAnims) reuse its frames. No new art was drawn.

parity.md: the exact base is IDENTICAL to the original (20 of 20 moves). Everything above lives in the overlay scripts.
Rebuild: mugen2umf convert chars/Goku_SS4.zip umf/Goku_SSJ4_UMF --id goku_ssj4_umf --name "Goku SSJ4" --extra tools/mugen2umf/overlays/goku_ssj4_extra.json, then python tools/pack_umf.py Goku_SSJ4_UMF
