# The gym and the game room of an office

Machines, weights and three game tables for the shared rooms of an office. 10 models in `art/scripts/commons_room.py`, described in `tools/catalog_commons.py`. They go with the gym pieces of the school (`SL_GymMat_*`, `SL_StallBars_*`, `SL_BallRack_01`), with `GS_Dumbbell_01` and with the games of the break room (`GH_Foosball_01`, `GH_AirHockey_01`).

Our own designs: no brand, no logo. Whoever uses a machine or the bench comes from -Y in Blender (+Z in the GLB) and looks the other way, as at the desks. The tables are played along X. Meters.

| model | size (w x d x h) | what makes it read | triangles at most |
|---|---|---|---|
| `GS_DeskBike_01` | 0.66 x 1.15 x 1.29 | a flywheel between two plates, pedals, a saddle on a post, a board over the handlebar | 1,900 |
| `GS_DeskTreadmill_01` | 0.75 x 1.73 x 1.31 | a dark belt between two rails, a cover in front, two posts with a board and hand rails | 1,400 |
| `GS_DumbbellRack_01` | 1.38 x 0.54 x 0.84 | two shelves of hex dumbbells that get bigger to the right | 2,800 |
| `GS_WeightBench_01` | 1.92 x 1.27 x 1.16 | a flat pad, two posts with hooks, a barbell with two plates at each end | 2,200 |
| `GS_Kettlebells_01` | 0.74 x 0.23 x 0.33 | three balls with thick handles and a band of color | 900 |
| `GH_PingPong_01` | 2.74 x 1.83 x 0.92 | blue top with white lines, net with a white tape, casters near the middle | 3,600 |
| `GH_PoolTable_01` | 2.51 x 1.39 x 0.84 | green cloth, walnut rails with diamonds, six pockets, balls in a triangle | 5,800 |
| `GH_CueRack_01` | 0.68 x 0.10 x 1.54, hangs on a wall | four cues and the triangle | 1,300 |
| `GH_ChessTable_01` | 0.76 x 0.76 x 0.85 | a board in the top of a square table, 32 men set up for a game | 4,600 |
| `GH_PhotoBooth_01` | 2.03 x 1.20 x 2.10 | a doorway with a curtain, strips of portraits on the front, a sign, a bench and a camera inside | 2,400 |

## Real ones

- **Table tennis:** 2.74 x 1.525 m, 76 cm high; net 15.25 cm high with posts 15.25 cm outside the side line; lines 2 cm at the edges and 3 mm in the middle (Government of Western Australia, sports dimensions guide). Ours draws the middle line 8 mm wide, so that it is seen from a distance. The ball is 40 mm.
- **Treadmill:** 5 to 7 feet long, 2 to 3 feet wide, a running belt of about 55 x 18 to 20 inches, the deck 6 to 10 inches off the floor (garagegymreviews.com). Ours has a belt of 1.35 x 0.55 m, 15 cm high.
- **Upright bike:** 1.05 x 0.62 x 1.38 m (Life Fitness, Aspire upright). Ours is 10 cm longer and 9 cm lower.
- **Pool:** an 8-foot table has a field of 88 x 44 inches (2.24 x 1.12 m) between the cushions and balls of 2 1/4 inches (57 mm). Field and balls are those; the rails and the height of the cloth (0.765 m) are by eye.
- **Chess:** the board has 5.5 cm squares and the king is 10 cm high on a foot of 3.8 cm, the usual proportions of a tournament set. White stands at the front, each queen on her own color, a light square at the right hand of both. The table and the shapes of the men are by eye: 16 cm of wood on each side for what is taken.
- **Photo booth:** by eye, after the usual ones: about 2 m long and high, a bench at one end, the camera behind a pane at the other, three curtains under one rail that close the doorway and leave the legs in sight. The screen inside is 0.54 x 0.33 m, its middle 1.30 m high, in the plane x = -0.56, and looks to +X.
- The weights, the bench and the cues (1.45 m) are by eye.

## Parts

| model | part | what it does |
|---|---|---|
| bike | `Crank` (spin) | arms of 165 mm, 0.33 m above the floor; carries `PedalL` and `PedalR`. Turns the way one rides |
| | `PedalL`, `PedalR` (spin) | turn the other way by the same angle, so that they stay level |
| | `Flywheel` (spin) | three dark notches show that it turns |
| treadmill | `Belt` (slide, 0.20 m) | seven marks 0.20 m apart. They slide towards the back by one distance and start again: the belt runs on forever. The next one comes out from under the cover |
| table tennis | `PaddleL`, `PaddleR`, `Ball` (slide) | free things on the table, for a game to move |
| pool | `Ball0` to `Ball15`, `Cue` (slide) | `Ball0` is the white one, 9 to 15 are the striped ones, 8 is black. The white one rolls, the others lift out of the triangle. The pockets are real holes, 10 cm deep |
| chess | `WhiteKing`, `WhiteQueen`, `WhiteRook1`, `WhiteRook2`, `WhitePawn1` to `WhitePawn8`, the knights and bishops the same way, and `Black...` (slide) | 32 men, each with its pivot at the middle of its foot. 1 is on the left of white |
| photo booth | `Curtain1`, `Curtain2` (slide) | slide 0.40 and 0.80 m to the left; with the one that stays they close the doorway |

- **The boards of both machines** are 1.18 m high: elbow height on the saddle (0.91 m) and on the belt.
- **Not made:** a rowing machine, folding halves of the table tennis table, numbers on the balls.
