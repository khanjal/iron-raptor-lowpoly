# Standing desks

Desks that go up so that you can work on your feet, for the office set. 3 models in `art/scripts/standing_desks.py`, described in `tools/catalog_standing.py`. They go with the desks that are here (`furniture.md`): each top has the size, outline and height of an existing one, so a desk set up on that one fits this one, and a game can put one in the place of the other.

Our own designs: no brand. A reader or worker sits at -Y in Blender (+Z in the GLB), meters.

| model | size (w x d x h) | its top is that of | what makes it read | triangles at most |
|---|---|---|---|---|
| `GO_Desk_Lift_01` | 1.60 x 0.76 x 0.741 m | `GO_Desk_Wood_01` | two columns on long flat feet, a T from the side | 600 |
| `GO_Desk_Lift_Corner_01` | 1.50 x 1.56 x 0.751 m | `GO_Cubicle_Worksurface_01` | three columns, one in the corner; the dark edge band of the cubicle's top | 800 |
| `GO_Desk_Lift_L_01` | 1.60 x 1.30 x 0.738 m | `GO_Desk_L_01` | white top and board, three columns | 800 |

Real ones: Herman Miller's Renew tables go from 27 to 46 inches (0.69 to 1.17 m) with the standard electric base and from 22 to 48 (0.56 to 1.22 m) with the extended one, 36 to 84 inches wide and 24 to 36 deep, on C- or T-shaped legs (hermanmiller.com, Renew specifications). Ours start at 0.74 m and go up 0.45 m, to about 1.19 m. Column and foot sizes are by eye.

## Parts

| part | size | where |
|---|---|---|
| foot | 0.104 wide, 28 mm thick, 0.66 long (0.54 on the corner desks) | on two pads 10 mm high |
| thick column | 0.09 x 0.09, up to 0.60 m | on the middle of the foot, a black collar on top |
| `Lift` (slide, 0.45 m up) | the top, the thin columns, the frame, the switch, on the white desk the board too | the thin column is 0.068 x 0.068 and starts at 0.10 m, so at full height 5 cm of it are still inside the thick one |

- **The switch** is under the front edge at the right, with a light gray button for down and a white one for up.
- **Knee room:** on the corner desks the middle column stands in the corner, left of someone who sits at the long side.
- **Not made:** a crank, a table with one column, a top that tilts.
