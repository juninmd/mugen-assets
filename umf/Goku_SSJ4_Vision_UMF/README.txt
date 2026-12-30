Goku SSJ4 Vision UMF

Migration of the M.U.G.E.N pack Goku_SSJ4_Vision (by _Vision) made with ultimate-mugen tools/mugen2umf. Art and sounds belong to the pack's author; personal, non-commercial use. A few effects come from Goku_SSJ4_UMF, credited in its own pack.

Native kit on top (tools/overlays/goku_ssj4_vision_extra.json and tools/overlays/goku_ssj4_vision/):
- Double tap: run, back dash, air dash and flight burst.
- Hold x+y and aim: teleport, farther the longer it is held.
- Hold b+c: the only Kamehameha, from blue to the red x10. x+y while it charges moves him to the other side of the foe.
- x+z: Dragon Fist, chases the foe until it lands. Hold y+z: Genki Dama.
- a+b: Meteor Combo, free; with 300 power it ends in a blast.
- z+b: Kaioken for 8 seconds, faster and stronger, paid with life. Again to stop. In Super Saiyan 5 it only gives speed.
- x+b: Leigun, stronger the longer it is held.
- y+c, down a+b, back a+b, y+b, z+c, down z in the air: echo combos, counter, ki barrage and homing dive.
- x+a or up, up: fly. Start with a direction: taunts. Hold Start: charge ki, also in the air.
- Forms: Lua Dourada, Eco Carmesim and Super Saiyajin 5 (a+c: Echo Legion).

parity.md and report.md describe the exact base, before the kit.
Rebuild: python tools/overlays/layer.py goku_ssj4_vision && python tools/pack_umf.py Goku_SSJ4_Vision_UMF
