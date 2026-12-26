Black Widow UMF

umf/2 fighter for ultimate-mugen, converted from the public M.U.G.E.N pack "Black Widow" (Arkady, NIco & Hyper) with
tools/mugen2umf (ultimate-mugen, Rust, exact mode). Original art and sounds belong to the pack's authors; personal,
non-commercial use.

Exact migration: the original CNS, ST, CMD and AIR travel unchanged inside the UMF json (`mugen` block) and every SFF
sprite, palette and sound is in sprites/. The engine loads it through the same code as the M.U.G.E.N pack, so every move
plays tick for tick like the original: parity.md shows 9/9 data sections and 43/43 moves IDENTICAL.
Only Eat Lead is retuned on purpose, by the layer below; parity.md compares the conversion before that layer.

UMF additions (tools/black_widow_extra.json), MCU-inspired, using only the pack's own sprites and sounds:
- Widow's Bite: Overload (F, D, DF, x+y, 1 bar): a fan of five electric bolts (native UMF move on action 1030).
- Widow's Line (B, F, c): grapple line, zips behind the opponent into a shocking roundhouse (native UMF move on action 250).
- Eat Lead (D, DF, F, x+y, 1 bar), retuned: the bullets pin the opponent on their feet instead of launching them, each one hits
  twice as hard, and she ends the burst with a grenade that knocks them away (states 3000, 3002-3004).
- S.H.I.E.L.D. Backup (D, DB, B, a+b, 1 bar): the Hyper4 the authors left commented out in the .cmd, unlocked.
- Live Wire (F, D, DF, a): rising electric strike, invulnerable on the way up, two hits, anti-air (states 90200-90206).
- Baton Storm (F, D, DF, b): three advancing baton strikes (states 90210-90212).
- Shock Cartwheel (F, D, DF, c): cartwheel kick that leaves an arc running along the floor (states 90220-90221).
- Venom Dive (air D, DB, B, a/b/c): electric dive kick, the button picks the angle (states 90230-90232).
- Red Room Reflex (B, D, DB, x/y/z): counter stance that catches strikes (states 90240-90241).
- Taser Mine (B, D, DB, a/b/c): thrown mine, the button picks the distance (states 90250-90252).
- Quinjet Strike (F, D, DF, a+b, 1 bar): the Quinjet crosses the screen dropping missiles, the last one homes in (states 3400,
  90400-90413).
- Red Ledger (D, DF, F, D, DF, F, x+y, 3 bars): teleporting strikes from both sides ending in a bracelet blast (states
  3500-3510).
- Normals cancel into specials on contact, specials cancel into hypers.
- Damage: normals and specials x1.2, original hypers x1.35; bracelet arcs, blue afterimage and screen shake on heavy moves.
- Opponents whose bounce animation never ends no longer hang in the air after the pack's ground bounce (state 5131).
- Two forms with a move of their own: Lethal Widow (Three Quiet Steps) and White Suit (Hourglass Circuit, 1 bar).
- Diplomatic Handshake, a command throw, and a three-hit combo on x+b that cancels into the new specials and supers.
- Lines for the opening, taunt, win, transformation and low life in en/pt/es, the reason she joined the tournament, and her history with
  Hawkeye, Captain America and Iron Man.
- Move names, profile (en/pt/es), intro, taunt and win quote.

parity.md "Added by UMF" shows each addition reached from its real input.

Rebuild: MUGEN2UMF=<path> python tools/native/hand.py BlackWidow (story in tools/native/stories/BlackWidow.toml)
