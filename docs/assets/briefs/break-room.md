# The break room

What changes from day to day in an office break room: a game to play, and something sweet on the counter. First use: a walk-around office game, seen from half a metre (food) to ten metres (the table).

Already in the library and not repeated: air hockey, pinball, arcade cabinets, claw machine, dartboard, candy machines; donuts, croissants, fruit, pies, pizza boxes, a full donut box (`FD_DonutBox_01`), a tray with a meal on it (`RS_ServingTray_01`).

## Limits

At most 6,500 triangles for the table (22 players on eight rods) and 800 for anything you eat; origin on the floor or under the middle; front to -Y; palette only; no writing or maker's marks.

## Sizes

| Thing | Size | From |
|---|---|---|
| Foosball table | 56 to 58 in long (1.42 to 1.47 m) | shops list "56 in" and "58 in" tables (Lowe's, Best Buy, Dick's); width, height and field from memory |
| Rods | eight: goalie 1, defence 2, midfield 5, attack 3 for each team | from memory |
| Cupcake, muffin, cookie, bagel | about 75, 85, 80 and 107 mm across | typical values, from memory |
| Bakery box, tray | 440 x 290 mm | the project's choice: eight donuts in two rows |

No other artist's models were looked at.

## Parts, and what each is fixed to

| Model | Name | Parts |
|---|---|---|
| `GH_Foosball_01` | Foosball table | four legs under a wooden cabinet; field with its lines in the surface; a goal through each end wall with a pocket behind it; a bearing where each rod passes a wall; ten score beads on a wire at each end. Moving: `Rod1` to `Rod8` spin (players, handle and end cap on the rod; red plays from the front, blue from the back), and the `Ball` |
| `FD_Cupcake_01`, `_02`, `_03` | Cupcakes | pleated paper cup, cake, icing in turned tiers; a cherry, or sugar strands half sunk in the icing |
| `FD_Cookie_01` | Chocolate chip cookie | uneven round, eight chips sunk in it |
| `FD_Muffin_01` | Blueberry muffin | pleated cup, a dome over its edge, berries sunk in it |
| `FD_Bagel_01` | Bagel | a ring with a flat foot and a small hole, seeds on top |
| `FD_BakeryBox_01` | Bakery box, open | card tray with paper on its floor; `Lid` hinged at the back, exported open |
| `GH_ServingTray_01` | Serving tray | shallow dish with a rim and two grips |

The foosball table in detail (meters, x along the table, y across it, z up):

| Part | Size | Where | Fixed to |
|---|---|---|---|
| Legs, four | 0.082 square, 0.61 high | 3.5 cm in from the ends, 2.2 cm in from the sides | the cabinet's corners |
| Walls | 0.036 thick, z 0.620 to 0.875 | round a field of 1.26 x 0.68 | each other |
| Field | 1.26 x 0.68 | z 0.705 | the walls |
| Goals | 0.20 wide, 0.08 high | in each end wall | pocket 0.06 deep behind it |
| Rods, eight | radius 0.0075, 1.0 long | x from -0.525 to 0.525, every 0.15; z 0.790 | bearings in both long walls |
| Players, 22 | 0.11 high, foot 1.6 cm over the field | 1, 2, 3 or 5 on a rod | the rod |
| Score beads | radius 0.012 | on a wire 3 cm over each end | two posts |

## Choices and limits

- A real rod also slides. A part here has one movement, so the rods spin; a game can slide them up to 5 cm each way along their own axis before a grip comes near a bearing. The field is flat, so near the walls and in the corners there is ball no player reaches: a game has to put a dead ball back in play.
- A scored ball drops to the floor of the pocket behind the goal, 8 cm below the field; the gap at the back is where a hand takes it out.
- The bakery box shuts over what is at most 55 mm high: eight donuts or cookies, or six bagels. Cupcakes and muffins are taller and belong on the tray.
- The food has no rotten version.
- Checked by `tests/test_break_room.py` and by eye.
