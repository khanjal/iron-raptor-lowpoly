# Terrain pieces, ground cover and the water's edge (issue 139, second part)

Continues `nature.md` (same style, colour rules, checks and `NT_` ids). Generators: `art/scripts/nature_terrain.py` (group 9) and `nature_water.py` (group 10); rules in `tests/test_terrain.py`. Everything is a solid that stands at z = 0, front -Y, origin at the middle of the footprint. None of these has an official size: sizes are the project's choice, picked to fit a person of 1.8 m and the building kit's 3 m grid, and small plants are at real size from general knowledge (not looked up).

## Rules for terrain pieces
- **A piece that butts against another has flat ends exactly on the grid** (x = -1.5 and 1.5), and both end outlines are the same points, so any two pieces of the set join without a step or a gap. The test compares the two outlines.
- **A piece that lies on open ground tapers to a thin edge** (at most 2 cm high at its rim) so that no wall shows round it. Its outline is irregular, never a circle or a rectangle.
- What one walks through (arch, cave mouth) is really open: at least 2.0 m high and 1.2 m wide, with floor-level ground clear in it.
- Large planes. A cliff is broken by ledges and vertical cracks, not by even noise.

## Group 9: terrain
| Id | What it is, size w x d x h (m) | Recognised by | Budget | Built (triangles: w x d x h) |
|---|---|---|---|---|
| `NT_Cliff_01` | cliff face, straight, 3.0 x 1.2 x 3.0 | upright joints, two ledges, darker foot, turf lip on top; butts both ends | 350 | 334: 3 x 1.2 x 3 |
| `NT_Cliff_02` | straight, second face, 3.0 x 1.2 x 3.0 | overhang above a broken-out block, same end outline as 01 | 350 | 272: 3 x 1.2 x 3 |
| `NT_Cliff_Corner_01` | outer corner, 1.2 x 1.2 x 3.0 | turns the face through 90 degrees; both ends fit the straight pieces | 250 | 236: 1.2 x 1.2 x 3 |
| `NT_RockArch_01` | sandstone arch, 5.0 x 1.6 x 3.6 | thick unequal legs, thin span, layered bands, opening 2.4 wide | 450 | 312: 5 x 1.6 x 3.6 |
| `NT_RockArch_02` | sea stack arch, 3.6 x 1.8 x 4.2 | tall tower with a buttress leaning into it, narrow pointed opening | 450 | 280: 3.6 x 1.8 x 4.2 |
| `NT_CaveMouth_01` | rock mound with an entrance, 4.4 x 3.0 x 3.3 | dark opening 1.8 wide and 2.1 high, a lintel slab, passage 2 m deep, closed at the back | 500 | 162: 4.4 x 3 x 3.3 |
| `NT_CaveMouth_02` | low overhang shelter, 4.0 x 2.2 x 2.2 | wide low mouth under a thick roof slab, fallen blocks | 450 | 214: 4 x 2.2 x 2.2 |
| `NT_Dune_01` | crescent dune, 6.0 x 4.5 x 1.1 | gentle windward slope, sharp crest line, steep slip face inside the horns | 250 | 168: 6 x 4.463 x 1.1 |
| `NT_Dune_02` | long ridge, 6.0 x 2.6 x 0.8 | wavering crest, one steep side, ripples as colour bands | 250 | 240: 6 x 2.6 x 0.8 |
| `NT_SnowDrift_01` | drift, 3.0 x 1.8 x 0.6 | smooth asymmetric swell with a curled crest | 180 | 120: 3 x 1.8 x 0.6 |
| `NT_SnowDrift_02` | shovelled heap, 1.8 x 1.4 x 0.9 | lumpy pile of blocks and clods | 300 | 278: 1.8 x 1.4 x 0.9 |
| `NT_Crater_01` | impact crater, 5.0 x 5.0 x 0.5 | raised uneven rim, bowl down to near z = 0, thrown rays and stones | 450 | 416: 5 x 5 x 0.506 |
| `NT_Crater_02` | small blast hole, 2.2 x 2.0 x 0.3 | scorched dark middle, clods round the rim | 300 | 296: 2.2 x 2 x 0.286 |
| `NT_Hill_Slope_01` | modular grass slope, 3.0 x 3.0 x 1.0 | rises from 0 at the front to 1.0 at the back; ends butt | 80 | 44: 3 x 3 x 1 |
| `NT_Hill_Corner_01` | outer corner of the slope, 3.0 x 3.0 x 1.0 | falls to 0 on two sides | 80 | 56: 3 x 3 x 1 |
| `NT_Hill_Mound_01` | free grass knoll, 4.5 x 3.6 x 1.0 | irregular soft mound, a stone breaking through | 200 | 192: 4.5 x 3.6 x 1 |
| `NT_MudPatch_01` | mud with a puddle, 2.0 x 1.5 x 0.05 | dark wet middle, two boot-sized dents, raised soft rim | 250 | 240: 2 x 1.5 x 0.05 |
| `NT_MudPatch_02` | rutted track, 2.4 x 1.0 x 0.07 (added) | two tyre ruts holding water, tread marks | 250 | 242: 2.4 x 1 x 0.07 |

## Group 10: ground cover and the water's edge
| Id | What it is, size (m) | Recognised by | Budget | Built (triangles: w x d x h) |
|---|---|---|---|---|
| `NT_Lichen_01` | lichen on a flat rock, 0.4 x 0.35 x 0.12 | grey-green, ochre and orange lichen crusts as colour in the stone's top | 350 | 334: 0.4 x 0.35 x 0.12 |
| `NT_Lichen_02` | lichen on a small boulder, 0.55 x 0.45 x 0.5 (added) | crusts on the top and the front face | 350 | 330: 0.55 x 0.45 x 0.5 |
| `NT_Sapling_01` | young broadleaf, 1.6 high | thin stem, few alternate branches, single large leaves | 500 | 436: 1.033 x 1.043 x 1.6 |
| `NT_Sapling_02` | seedling, 0.25 high | two smooth seed leaves, two crosswise pairs of pointed true leaves and a shoot of two leaflets | 120 | 120: 0.108 x 0.105 x 0.25 |
| `NT_SteppingStones_01` | path, five stones, 0.5 x 2.4 x 0.06 | uneven flat stones at a walking pace of 0.45-0.5 m, zigzag | 300 | 220: 0.5 x 2.4 x 0.06 |
| `NT_SteppingStones_02` | across water, three high stones, 0.6 x 1.8 x 0.3 | tall flat-topped rocks with a dark wet foot | 250 | 204: 0.6 x 1.8 x 0.3 |
| `NT_RockPool_01` | tide pool, 1.6 x 1.3 x 0.35 | ring of rocks round clear water, sandy floor one sees through it, weed | 600 | 598: 1.458 x 1.244 x 0.35 |
| `NT_RockPool_02` | small pool in one slab, 0.9 x 0.7 x 0.2 | a basin in the stone, limpets and an anemone | 450 | 352: 0.899 x 0.699 x 0.2 |
| `NT_Shore_Straight_01` | shoreline, modular, 3.0 x 3.0 x 0.3 | sand to wet sand to shallow water with a foam line; ends butt | 200 | 180: 3 x 3 x 0.3 |
| `NT_Shore_Corner_01` | its outer corner | same cross-section turned 90 degrees | 200 | 176: 3 x 3 x 0.3 |
| `NT_BeaverDam_01` | dam piece, 3.0 x 1.4 x 0.9 | criss-cross peeled sticks with pointed gnawed ends, mud packed low; ends butt, the mud the same from both sides there | 1200 | 1112: 3 x 1.385 x 0.897 |
| `NT_BeaverDam_02` | broken end of the dam, 1.8 x 1.4 (added) | weathered grey sticks, one end butts either end of the dam (turned round), the other falls away | 900 | 608: 1.8 x 1.409 x 0.727 |

30 models of 14 kinds. Grass, thistles, clover and moss are in `nature-ground.md`, which is built first. The mud patch, the lichen and the beaver dam got a second shape when their groups were judged.

## Colours
Cliffs, arches, caves: `rock` / `hair_grey` / `shingle` foot, `grass` turf; sandstone `tan`, `tan_uniform`, `terracotta`. Sand: `stucco`, `wallpaper`, wet `laminate`. Snow: `label_white`, `siding_grey` shadow side only as a second colour of the block faces. Mud `dark_brown`, `dirt`. Greens `grass`, `leaf_dark`, `corn_leaf`, `plant_green`. Water `clear_water` over an opaque floor, foam `label_white`. Templates as built: Grey rock, Sandstone and Dark basalt; grass, sand, snow, earth and mud tones; seasons for the saplings (`tools/catalog_terrain.py`).

## Parts, and what each touches
- **Cliff**: one closed solid from a height field of the face (columns between cracks, each its own depth), a flat back and a flat foot; the end columns are the shared outline.
- **Arch, cave**: one closed shell each (outside, opening, underside), never two solids whose faces cross in view; fallen blocks stand on the floor.
- **Dune, drift, mound, crater, mud**: one height field over an irregular outline, closed below at z = 0.
- **Pool, shore**: opaque basin first, then a separate see-through water solid that sinks 5 mm into its walls; the floor lies at least 3 cm under the water's surface. The shore's water is a 6 mm sheet with a 6 mm skirt along the sea side, its joining ends open.
- **Leaves and blades**: folded solids at least 2 mm thick that start inside their stem or the ground crown.
- **Dam**: every stick lies in the mud core or on two other sticks.

## Not here
Shells (left to the sea-life group) and trees, bushes and garden flowers (outdoors group).
