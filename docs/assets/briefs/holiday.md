# Holiday set

Our own generic designs, no brands or characters from other works. Built by `art/scripts/holiday*.py`; type `decor/holiday/<kind>`; ids `GD_*`. Front is -Y.

| model | real size | what makes it read | origin |
|---|---|---|---|
| Sleigh with reindeer | reindeer 1.1 m at the shoulder; about 7 m long in all | curled runners, high back, driver in a tasseled cap, sack, two pairs galloping, reins | under the runners, middle |
| String lights: straight, corner, end with plug | 2 m, two 0.5 m legs, 1 m; bulbs 5 cm | sagging green cord, a socket and a hanging bulb every 20 cm, couplers that meet | the hanging line, middle (corner: the corner hook) |
| Wreath (fir with red bow; twig with gold bow) | 45 cm across | needle tufts or crossing twigs, berries, bow; flat back | middle of the back |
| Tree (decorated; snowy) | 1.56 m and 1.44 m high, about 1.2 m across; 3,178 and 3,066 triangles | nine overlapping tiers of drooping, needle-tufted branches around a bare trunk, baubles hung under the tips, lights, star; wooden cross stand; snow as uneven caps, some branches bare | floor, middle |
| Snowman; child's snowman | 1.5 m, about 1.05 m | three uneven balls, arms raised, top hat; the small one two balls, head to one side, arms hanging, knit cap; both coal in the surface, carrot, scarf | floor, middle |
| Presents (two) | 30 x 30 x 28 cm and 42 x 28 x 17 cm (bow on top) | ribbon in the paper, bow | floor, middle |

Colours are palette names. Bulbs and tree lights use `glow_*` swatches and carry a `light` marker; the string bulbs are their own `lamp` part. String lights have paint presets (warm white, cool white) over the multicolor base. `glow_warm` is new, appended to the palette.

Reindeer: a short, deep body, a thick neck carried forward, a blunt muzzle, both sexes antlered (a long beam curving back then forward, a brow tine over the face), pale neck and rump.

## Halloween, Easter, party

Same rules; kinds under `decor/holiday/`. Scripts: `holiday_halloween.py`, `holiday_pumpkin.py`, `holiday_eggs.py`, `holiday_party.py`.

| model | real size | what makes it read | origin |
|---|---|---|---|
| Witch on a broom (under 800 triangles, one mesh) | 1.96 m long, 1.39 m high | seen far off and from the side: bent pointed hat, hooked nose and chin, hair and torn cloak streaming back, curled boot, broom with a spread of bristles | on the broom under her |
| Carved pumpkins (friendly, scary, crooked), uncarved | 30 cm across, 23 cm without the lid's stem (the eight ribs of `FD_Pumpkin_01`, drawn a little taller) | wall 18 mm thick with the face cut through, amber inside, candle with a flickering light, lid and stem lifting straight up (`Lid`, slides 20 cm) | floor, middle |
| Pumpkin head; scarecrow wearing it | 43 cm across | open below, dark behind the face, stem hidden in the hat | middle of its bottom opening |
| Paper bats: one (30 cm span), five on a string (86 cm), seven on a wall | paper 1.5 mm | scalloped wings creased forward, two ears | the back of the middle; the string's loop |
| Cobweb corner | 56 cm | six spokes, five sagging rings | the corner |
| Painted eggs (6) and basket | 57 x 43 mm; basket 22 cm across | stripes, zigzag, dots, bands, waves, diamonds, all colour in the shell; straw, arched handle | floor, middle |
| Bunting | 2 m, flags 19 x 22 cm | the string lights' line, sag and couplers | the hanging line, middle |
| Paper hearts: one, a 1.2 m garland, on a stick | 15, 12 and 13 cm | creased paper, red | top of the loop; the hanging line; the stick's foot |
| Party hats (stripes, dots, zigzag), paper crown | cone 12 cm across and 17 cm high; crown 18 cm | pompom, elastic; five points, painted jewels | middle of the rim |

The pumpkin head goes on `FM_Scarecrow_01` at (0, 0, 1.57) in its own space (the scarecrow's `PumpkinHead` slot). `FM_Scarecrow_02` is that, ready made. Colours are existing palette names; nothing was added to the palette. No paper ghost.

## Around the world

Ten models so that the set is not only Christmas, Halloween and Easter (`art/scripts/holiday_world.py`, `tools/catalog_holiday_world.py`). Type `decor/holiday/<kind>`, the sweets `food/bakery/<kind>` and `food/boxed/candy-cane`.

| model | real size | what makes it read | origin |
|---|---|---|---|
| `GD_Kinara_01` Kinara (Kwanzaa) | 34 cm wide, 19 cm high without flames; candles 2 cm | three red candles on the viewer's left, a black one in the middle, three green on the right; the middle one highest, on a stepped wooden stand | floor, middle |
| `GD_Diya_01` Diya (Diwali) | 8 cm across, 10 cm with the spout, 3 cm high | a clay bowl drawn out to a spout, oil, a wick with its flame at the spout, a painted band | floor, middle of the bowl |
| `GD_Fanous_01` Ramadan lantern | 35 cm high, 17 cm across | six sides that widen upward, panes of four colors, a dome, a crescent | floor, middle |
| `GD_Dreidel_01` Dreidel (Hanukkah) | body 4.5 cm, 10 cm long | a cube with a point and a handle, lying on a side as it does when it has stopped; nun, gimel, hei and shin with their heads to the handle | floor, under the body |
| `GD_SugarSkull_01` Sugar skull (Day of the Dead) | 10 cm | round white skull, petals round the eyes, a flower on the brow, a stitched row of teeth | floor, middle |
| `GD_TangerineTree_01` Tangerine tree (Lunar New Year) | 71 cm high, 35 cm across | a round crown full of fruit, red envelopes, a red pot with gold bands | floor, middle |
| `GD_Sabzeh_01` Sprouted wheat (Nowruz) | 20 cm across, 17 cm high | dense thin blades in a bowl, a red ribbon with a bow | floor, middle |
| `FD_Mooncake_01` Mooncake (Mid-Autumn) | 7 cm across, 3 cm high | twelve round lobes, a raised rim, a pressed flower | floor, middle |
| `FD_Gingerbread_01` Gingerbread person | 11 x 8.5 cm, 9 mm thick | the cut-out outline, icing at wrists and ankles, a smile, buttons | floor; lies flat, its head to +Y |
| `FD_CandyCane_01` Candy cane | 13 cm, 11 mm thick | a hook, a broad and a thin stripe that wind round | floor; lies flat, its hook to +Y |

**Where the facts come from.** Wikipedia, "Kinara": the colors, their places and the order of lighting (the black one first, then from left to right). Wikipedia, "Mooncake": about 10 cm across and 3 to 4 cm thick with a stamped top; this one is the smaller size, and carries a flower instead of writing. All other sizes are typical ones from memory, not looked up. Other low-poly models of these things were not looked at.

**Budget and parts.** Under 1,600 triangles each; the tree 3,500 and the sprouts 2,800, which are all leaves. The flames of the kinara and the diya are their own `Flames` part (`lamp`), one mesh with one light; the seven of the kinara stand evenly in x, so a game that wants fewer can show a part of the mesh; the lantern's panes are `Glass` (`lamp`). Each of the three has a warm, flickering `light`. Everything else has no moving part.

**Left out on purpose:** writing on the envelopes, the mooncake and the lantern; brands; figures of gods or people.
