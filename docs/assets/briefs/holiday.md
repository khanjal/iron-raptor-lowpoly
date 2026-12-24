# Holiday set

Our own generic designs, no brands or characters from other works. Built by `art/scripts/holiday*.py`; type `decor/holiday/<kind>`; ids `GD_*`. Front is -Y.

| model | real size | what makes it read | origin |
|---|---|---|---|
| Sleigh with reindeer | reindeer 1.1 m at the shoulder; about 7 m long in all | curled runners, high back, driver in a tasseled cap, sack, two pairs galloping, reins | under the runners, middle |
| String lights: straight, corner, end with plug | 2 m, two 0.5 m legs, 1 m; bulbs 5 cm | sagging green cord, a socket and a hanging bulb every 20 cm, couplers that meet | the hanging line, middle (corner: the corner hook) |
| Wreath (fir with red bow; twig with gold bow) | 45 cm across | needle tufts or crossing twigs, berries, bow; flat back | middle of the back |
| Tree (decorated; snowy) | 1.56 m and 1.44 m high, about 1.2 m across; 2,986 and 2,874 triangles | nine overlapping tiers of drooping, needle-tufted branches around a bare trunk, baubles hung under the tips, lights, star; wooden cross stand; snow as uneven caps, some branches bare | floor, middle |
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
