# Things to hold and read

What someone holds in a chair away from a computer: an open newspaper and an open magazine for a room of the nineteen-fifties, a tablet for today and a see-through tablet for a neon future. 4 models in `art/scripts/reading_things.py`, described in `tools/catalog_reading.py`. They go with the office eras (`office-eras.md`). Near neighbors that are here already: the folded newspaper `GD_Newspaper_01`, the open book `GD_OpenBook_01`, the phone `GD_MobilePhone_01`.

Our own designs: no brand, no real title, no copied picture. They lie face up with the reader at -Y in Blender (+Z in the GLB), meters, origin in the middle of the footprint, so that they can lie on a table or be turned up into a pair of hands.

| model | size (w x d x h) | real size it follows | what makes it read | triangles at most |
|---|---|---|---|---|
| `GD_Newspaper_Open_01` | 0.560 x 0.380 m, 4 mm | tabloid pages: 280 x 430 mm in the United States, 260 x 368 mm in Canada (papersizes.org). Two US pages wide and about as high as a Canadian one, so that a reader's face shows over it | big headlines, gray pictures, three columns of bars; the front page has the title | 4,000 |
| `GD_Magazine_Open_01` | 0.420 x 0.275 m, 5 mm | two pages a little smaller than US letter; by eye | one whole-page picture against a page of text; a teal cover with an armchair, an advert on the back | 2,500 |
| `GD_Tablet_01` | 0.270 x 0.176 x 0.007 m | a 12.4-inch tablet is 285 x 185 x 5.6 mm with a 16:10 picture (GSMArena's page of the Galaxy Tab S10+); this is a size down | thin gray body, black rim, a lit picture with two rows of apps and a dock | 1,000 |
| `GD_Tablet_Holo_01` | 0.340 x 0.204 x 0.017 m | none; sized to be held in two hands like a handheld game console | clear pane between two dark grips, edges of light, a drawing of light in the pane | 1,000 |

Published low-poly newspapers and magazines were looked for, but only names of paid models came up, so none was looked at.

## Parts

| model | part | size | where |
|---|---|---|---|
| papers | right half, two layers | half the width each, the upper one 2 to 2.5 mm smaller all round | on the ground, its inner edge at the fold |
| | `LeftHalf` (hinge, 20 degrees) | the same | mirrored; turns about the fold |
| | `Page` (hinge, 156 degrees) | one leaf, 0.6 mm | 0.4 mm over the right half; turns about the same line |
| `GD_Tablet_01` | body, glass, buttons | 0.270 x 0.175, 0.266 x 0.171, 14 and 30 mm | glass 0.8 mm over the body's rim; buttons sunk in the far long edge; the lens is color in the back |
| `GD_Tablet_Holo_01` | pane, two grips | 0.311 x 0.200 x 0.003; 0.024 x 0.128 x 0.016 | the pane at half the grips' height, its ends inside them |
| | `Light` | 3.6 mm bars | along the pane's two long edges and the inner side of each grip |
| | `Picture` | 1.2 mm thick | sunk half its thickness in the pane |

- **How far they turn:** the limits are for a browser that opens everything at once: the left half lifts as in a pair of hands and the leaf comes to rest just over it. A game may go further with one of them while the other is at rest: at 180 degrees the leaf lies flat on the left half, and the left half shuts the paper with the front page up. Not both at once, as the leaf would go through the half.
- **Bound as a real paper is:** the front page is behind the left half. Someone who faces the reader sees the title on their right.
- **The pages repeat on purpose:** what is under the loose leaf is what is on it, and its back is what it covers on the left. A game can turn the leaf over, put it back and turn it again, and the reader never runs out of pages.
- **Screens:** a game that shows its own picture lays it over the glass of the tablet, or hides `Picture` and lays it in the pane. `Light` and `Picture` are parts of kind "lamp" with a faint light marker in each.
- All print is color in the surface. For the covers `cube_lib.Picture` can now draw on a face seen from below.

`tests/test_reading_things.py` holds this, and that nothing floats, flickers or is inside out.
