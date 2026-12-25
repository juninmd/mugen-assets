# Parity report: Goku SSJ4

**Goku SSJ4: IDENTICAL | data sections identical 9/9 | moves identical 20/20**

Every move is played from its real input on the original M.U.G.E.N fighter and on the UMF bundle, 150 ticks each, and every tick of both fighters (state, animation, frame, position, velocity, control, life, power, helpers, sounds) is compared.

## Data

| section | compared | different | examples |
|---|---|---|---|
| anims | 130 | 0 |  |
| commands | 78 | 0 |  |
| constants | 82 | 0 |  |
| frame | 1 | 0 |  |
| indexed | 761 | 0 |  |
| palettes | 251 | 0 |  |
| sounds | 104 | 0 |  |
| sprites | 761 | 0 |  |
| states | 113 | 0 |  |

## Moves

| command | input | when | state | reached | states visited | damage | sounds | result |
|---|---|---|---|---|---|---|---|---|
| FF | `F, F` | stand | 60 | yes | [20, 0, 60, 12, 0] | 0 | 1 | identical |
| BB | `B, B` | stand | 70 | yes | [20, 0, 70, 12, 0] | 0 | 1 | identical |
| Super Jump | `~D,U` | stand | 80 | no | [10, 11, 12, 0] | 0 | 0 | identical |
| SUPER1 | `~D,DF,F,D,DF,F,a+b` | stand | 3000 | yes | [10, 11, 12, 3000] | 168 | 58 | identical |
| SPECIAL 8 | `~F,DF,D,DB,B,a` | stand | 1600 | yes | [20, 10, 1600] | 176 | 35 | identical |
| SPECIAL 1 | `~D,DF,F,a` | stand | 1000 | yes | [10, 1000, 0] | 0 | 5 | identical |
| SPECIAL 2 | `~D,DB,B,a` | stand | 1100 | yes | [10, 1100, 0] | 0 | 5 | identical |
| SPECIAL 3 | `~D,DF,F,b` | stand | 1200 | yes | [10, 1200] | 0 | 6 | identical |
| SPECIAL 4 | `~D,DB,B,b` | stand | 1300 | yes | [10, 1300, 0] | 0 | 4 | identical |
| SPECIAL 12 | `~F,DF,D,DB,B,c` | stand | 1700 | yes | [20, 10, 1700] | 174 | 90 | identical |
| SPECIAL 11 | `~B,DB,D,DF,F,c` | stand | 1800 | yes | [20, 10, 1800] | 0 | 13 | identical |
| SPECIAL 5 | `~D,DF,F,c` | stand | 1400 | yes | [10, 1400, 0] | 0 | 6 | identical |
| SPECIAL 6 | `~D,DB,B,c` | stand | 1500 | yes | [10, 1500] | 144 | 56 | identical |
| a | `a` | stand | 200 | yes | [200, 0] | 0 | 2 | identical |
| b | `b` | stand | 300 | yes | [300, 0] | 16 | 14 | identical |
| c | `c` | stand | 400 | yes | [400, 0] | 32 | 5 | identical |
| s | `s` | stand | 500 | no | [0] | 0 | 0 | identical |
| a | `a` | air | 600 | yes | [40, 50, 600, 50, 52, 0] | 0 | 4 | identical |
| b | `b` | air | 610 | yes | [40, 50, 610, 52, 0] | 20 | 7 | identical |
| c | `c` | air | 620 | yes | [40, 50, 620, 52, 0] | 0 | 5 | identical |

## Added by UMF

Moves that exist only in the bundle (native `moves`, `scripts`, `mugenRoutes`), played from their real input on the bundle for 300 ticks.

| command | input | when | state | reached | states visited | damage | sounds |
|---|---|---|---|---|---|---|---|
| ki_teleport | `/x+y` | stand | 1350 | yes | [1350, 1351, 0] | 0 | 2 |
| genki_dama | `/y+z` | air | 3100 | yes | [40, 50, 3100, 3101, 50, 52, 0] | 1328 | 27 |
| dragon_fist | `/x+z` | stand | 3200 | yes | [3200, 3201, 3202, 0] | 1616 | 18 |
| meteor_kicks | `y` | air | 3300 | yes | [40, 50, 3300, 3301, 3302, 3301, 3302, 3301, 3302, 3301, 3302, 3301, 3302, 50, 52, 0] | 592 | 20 |
| meteor_rush | `x` | stand | 3600 | yes | [3600, 3601, 3602, 3603, 50, 52, 0] | 576 | 27 |
| ki_barrage | `z` | stand | 3400 | yes | [3400, 0] | 0 | 5 |
| zanzoken_counter | `/$D,x` | stand | 3500 | yes | [10, 3500, 0] | 0 | 1 |
