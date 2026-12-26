Goku SSJ4 UMF

Exact migration of the M.U.G.E.N pack Goku_SS4 (chars/Goku_SS4.zip) made with ultimate-mugen tools/mugen2umf: original states, commands and animations load through the same engine path as the M.U.G.E.N original. Art and sounds belong to the pack's authors; personal, non-commercial use.

UMF layer on top (ultimate-mugen tools/mugen2umf/overlays, goku_ssj4_extra.json):
- Every ability has one input of its own. Moves of the original that repeated another one lost their command: Kamehameha x10, Super Energy Blast, Ryu Ken, Ki Liberation and the old Shunkan Ido strike.
- Instant Kamehameha: a+b (1000 power). He appears beside the nearest foe, wherever it is, and fires at once.
- Super Kamehameha: hold b+c (1000 power, and more while it charges). The longer the charge, the thicker and stronger the beam. A full one is red and does about 8 times the damage of the instant one.
- Silver Guardian: a+c as Super Saiyan 5 (1500 power). A giant silver spirit, made of his own frames, repeats his blows for 10 seconds, takes 65% of the damage and keeps him from flinching. The same input again ends it with a hammer blow at the nearest foe.
- Free Flight: down and y (free). Eight directions, with every air move. The same input lands.
- Giant Swing: y (free). He grabs the foe even when it guards, whirls it round and hurls it.
- Ki Blast chases the nearest foe across the map, in front, behind, above or below.
- Explosive Wave: down, forward, a (1500 power). It reaches further. Taiyoken stuns the whole map.
- Charged Shunkan Ido: hold x+y to concentrate, aim with the direction and let go. A ghost shows the landing spot: it starts one step away, gathers speed while the direction is held and stops when it is let go. It spends no meter.
- Body 1.8 times larger (mugenConstants), as tall as the other fighters. Every hit is 4 times stronger.
- Genki Dama: hold y+z to make the sphere grow, let go to throw it. It homes in on the nearest foe. Costs 1000 power. Keep holding after the first second and it goes on growing for 12 power per tick, until it is wider than the whole map. Once thrown it condenses and chases that foe. Damage grows with it: about 1500 for a quick one, 15000 with the full charge.
- Aimed Kick: b in the air (free), the kick of Goku SSJ4 Vision. He dives foot first at the nearest foe in any direction, bounces off and can dive again.
- Meteor Rush: x (500 power). Dash, flurry, uppercut, teleport above the foe and a smash to the floor.
- Ki Barrage: hold z (40 power per shot, 200 to start). Homing shots while the button is held.
- Zanzoken Counter: down and x (free). A blow or a shot hits only an afterimage and he answers from behind.
- Ki charge: hold Start. The original route asked for power < 0, so it never opened. Ultimate MUGEN now opens it when the fighter loads.
- Dragon Fist: x+z, a rush with the golden dragon that crosses the map. Costs 1000 power.
- Transform button: Limit Breaker, then Super Saiyan 5 with silver hair and fur. Both are palettes (pal8.act, pal7.act) of the pack's own sprites. Each one makes every hit 1.3 times stronger.
- An AI that uses the long-range moves.
- Skill afterimage trails through Statedef -2.
- The beam pieces (mugenCrops) are crops of the pack's own sprites, and the new skills (mugenAnims) reuse its frames. No new art was drawn.

parity.md: the exact base is IDENTICAL to the original (20 of 20 moves). Everything above lives in the overlay scripts.
Rebuild: mugen2umf convert chars/Goku_SS4.zip umf/Goku_SSJ4_UMF --id goku_ssj4_umf --name "Goku SSJ4" --extra tools/mugen2umf/overlays/goku_ssj4_extra.json, then python tools/pack_umf.py Goku_SSJ4_UMF
