# Playful things for a desk or a hand

Toys, jokes and small shows for an office that does not take itself too seriously. First use: an office game, seen from half a metre to five metres. What people wear with them is in `worn.md` ("Costumes and jokes").

Already in the library and not repeated: the puzzle cube, the spring toy, the tin robot, the dartboard, the snow globe, the gumball machine of a shop, the full-size basketball hoop and the plasma globe.

## Limits

As in `future-things.md`: at most 1,600 triangles, origin on the floor under the middle, front to -Y, palette materials only, no brands and no readable writing but the 1 on the foam finger. Sizes are estimates by eye from common objects.

## Parts, and what each is fixed to

| Model | Size, w x d x h in mm | Recognized by | Parts |
|---|---|---|---|
| `GD_RubberChicken_01` | 452 x 133 x 98 | a limp yellow bird with a long neck | body and neck in one skin, beak up, comb, wattle, eyes, two wings, two legs with three toes; flat on its back |
| `GD_RubberChicken_02` | 135 x 98 x 453 | the same one upright | to be held by the neck |
| `GD_FoamFinger_01` | 212 x 60 x 424 | one huge finger up and a 1 | hand in one piece with a thumb; the number and the folds in its surface; stands on its wrist |
| `GO_Boombox_01` | 420 x 125 x 336 | two speakers and a cassette door | case on two feet, speaker rings and cones, cassette, tuning scale with a red mark, two knobs, five buttons, handle on two posts, aerial |
| `GO_Megaphone_01` | 254 x 225 x 292 | a flared horn | hollow horn with a red lip, red drum, pistol grip with a trigger at the side, black end cap, a loop on the other side; stands on its bell |
| `FD_BubbleTea_01` | 92 x 90 x 232 | black pearls at the bottom | clear cup, tea, 20 pearls against the wall, band, domed lid, wide straw through it |
| `GD_Ukulele_01` | 172 x 198 x 546 | a small guitar with four strings | body, top with the hole in its surface, bridge, neck with six frets, head with four pegs, strings; a wire stand with two hooks under it |
| `GD_Ukulele_02` | 172 x 68 x 506 | the same one without the stand | to carry by the neck |
| `GD_GiantPencil_01` | 73 x 73 x 918 | a pencil nearly a metre long | eraser, ribbed ferrule, six-sided barrel, sharpened wood, lead; stands on its eraser |
| `GD_StarWand_01` | 133 x 34 x 448 | a gold star on a striped stick | stick, six pink bands, star thick in the middle, two ribbons |
| `GD_FeatherDuster_01` | 170 x 174 x 407 | a bush of feathers | turned handle, collar, three rings of feathers that bend outwards |
| `GD_MagicHat_01` | 385 x 299 x 306 | a rabbit in a top hat | hollow hat upside down with a red band and lining, rabbit's head, ears and two paws on the brim, a wand leaning on it |
| `GD_DiscoBall_01` | 199 x 164 x 256 | mirror squares | foot, bent arm; `Ball` (spins about Z): ball in squares of silver and colored light, cap, wire |
| `GD_ChessSet_01` | 340 x 340 x 107 | a game half played | board with 64 squares, ten men on each side |
| `GD_CrystalBall_01` | 154 x 162 x 190 | a glass ball on claws | gold foot, three claws, ball, three wisps of mist, a star |
| `GD_AnswerBall_01` | 112 x 106 x 116 | a triangle in a round window | ring, black ball, flat window with a white rim, blue triangle |
| `GD_MusicBox_01` | 178 x 119 x 168 | a dancer before a mirror | box on four feet, lid with a mirror, stage, key at the side; `Dancer` (spins about Z): one leg up, arms over her head |
| `GD_DeskHoop_01` | 248 x 129 x 321 | board, ring and net | foot, pole, board with its lines, ring on a bracket, net of crossed cords, ball with seams beside it |
| `GD_DominoLine_01` | 402 x 134 x 48 | a row set up in a bend | fourteen dominoes in five colors, a line and two dots on each side |
| `GD_FidgetSpinner_01` | 76 x 70 x 15 | three round arms | two caps; `Arms` (spin about Z): hub, three rings with bearings |
| `GD_AntFarm_01` | 280 x 90 x 222 | tunnels behind glass | frame on two feet, sand, four rooms and the tunnels to them, seven ants, bush and grass, two panes |
| `GD_MarbleRun_01` | 320 x 100 x 300 | three tracks that zigzag | tray with a rim, two posts, three sloping tracks with a stop at the high end, three marbles on them and three in the tray |
| `GD_DeskCatapult_01` | 179 x 209 x 126 | an arm with a spoon | frame on four wheels, two uprights with braces, roller; `Arm` (hinge about X, 54 degrees, to the bar between the uprights): arm, spoon, ball of paper; two more balls beside it |

## Where a hand goes

`CARRIED` in `tools/catalog_things.py` has the height for each: the chicken by its neck, the boombox by its handle, the megaphone round its drum, the ukulele by its neck, the rest near the foot.

## Choices and limits

- The answer ball has a triangle and no number or words, so that it is nobody's product.
- The chess position is a picture of a game, not a recorded one.
- The marbles do not roll and the dominoes do not fall.
- **Not checked:** FBX, another engine, the moving parts in an engine.
