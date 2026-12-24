Goku SSJ4 UMF

Exact migration of the M.U.G.E.N pack Goku_SS4 (chars/Goku_SS4.zip) made with ultimate-mugen tools/mugen2umf: original states, commands and animations load through the same engine path as the M.U.G.E.N original. Art and sounds belong to the pack's authors; personal, non-commercial use.

UMF layer on top (ultimate-mugen tools/mugen2umf/overlays, goku_ssj4_extra.json):
- Kamehameha x10, its air version and the Super Kamehameha are drawn from the hands to the edge of the map and hit everyone in the way.
- Ki Blast and Energy Blast fly across the map and climb to a foe on a platform. The Energy Blast homes in.
- Ryu Ken dragon homes in on the nearest living foe in 2D at any distance, turns around when the foe is behind and slows on contact. Needs the engine NearestFoe redirection.
- Explosive Wave and Ki Liberation reach further, Taiyoken stuns the whole map and Shunkan Ido appears beside the foe at any distance.
- Charged Shunkan Ido: hold x+y to concentrate, aim with the direction and let go. A longer hold goes farther, up to the whole map. It spends no meter. The original ~D,DB,B,b version still appears beside the foe.
- New routes: Kamehameha x10, Energy Blast and Ki Blast in the air, cancels after a hit, and an AI that uses the long-range moves.
- Skill afterimage trails through Statedef -2.
- The beam pieces (mugenCrops) are crops of the pack's own sprites. No new art was drawn.

parity.md: the exact base is IDENTICAL to the original (20 of 20 moves). Everything above lives in the overlay scripts.
Rebuild: mugen2umf convert chars/Goku_SS4.zip umf/Goku_SSJ4_UMF --id goku_ssj4_umf --name "Goku SSJ4" --extra tools/mugen2umf/overlays/goku_ssj4_extra.json, then python tools/pack_umf.py Goku_SSJ4_UMF
