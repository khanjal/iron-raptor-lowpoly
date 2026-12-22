# Terrain pieces, ground cover and the water's edge (issue 139, second part)

Continues `nature.md` (same style, colour rules, checks and `NT_` ids). Generators: `art/scripts/nature_terrain.py` (group 5) and `nature_ground.py` (group 6). Everything is a solid that stands at z = 0, front -Y, origin at the middle of the footprint. None of these has an official size: sizes are the project's choice, picked to fit a person of 1.8 m and the building kit's 3 m grid, and small plants are at real size from general knowledge (not looked up).

## Rules for terrain pieces
- **A piece that butts against another has flat ends exactly on the grid** (x = -1.5 and 1.5), and both end outlines are the same points, so any two pieces of the set join without a step or a gap. The test compares the two outlines.
- **A piece that lies on open ground tapers to a thin edge** (at most 2 cm high at its rim) so that no wall shows round it. Its outline is irregular, never a circle or a rectangle.
- What one walks through (arch, cave mouth) is really open: at least 2.0 m high and 1.2 m wide, with floor-level ground clear in it.
- Large planes. A cliff is broken by ledges and vertical cracks, not by even noise.

## Group 5: terrain
| Id | What it is, size w x d x h (m) | Recognised by | Budget |
|---|---|---|---|
| `NT_Cliff_01` | cliff face, straight, 3.0 x 1.2 x 3.0 | upright joints, two ledges, darker foot, turf lip on top; butts both ends | 350 |
| `NT_Cliff_02` | straight, second face, 3.0 x 1.2 x 3.0 | overhang above a broken-out block, same end outline as 01 | 350 |
| `NT_Cliff_Corner_01` | outer corner, 1.2 x 1.2 x 3.0 | turns the face through 90 degrees; both ends fit the straight pieces | 250 |
| `NT_RockArch_01` | sandstone arch, 5.0 x 1.6 x 3.6 | thick unequal legs, thin span, layered bands, opening 2.4 wide | 450 |
| `NT_RockArch_02` | sea stack arch, 3.6 x 1.8 x 4.2 | tall tower with a buttress leaning into it, narrow pointed opening | 450 |
| `NT_CaveMouth_01` | rock mound with an entrance, 4.4 x 3.0 x 3.0 | dark opening 1.8 wide and 2.1 high, a lintel slab, passage 2 m deep, closed at the back | 500 |
| `NT_CaveMouth_02` | low overhang shelter, 4.0 x 2.2 x 2.2 | wide low mouth under a thick roof slab, fallen blocks | 450 |
| `NT_Dune_01` | crescent dune, 6.0 x 4.5 x 1.1 | gentle windward slope, sharp crest line, steep slip face inside the horns | 250 |
| `NT_Dune_02` | long ridge, 6.0 x 2.6 x 0.8 | wavering crest, one steep side, ripples as colour bands | 250 |
| `NT_SnowDrift_01` | drift, 3.0 x 1.8 x 0.6 | smooth asymmetric swell with a curled crest | 180 |
| `NT_SnowDrift_02` | shovelled heap, 1.8 x 1.4 x 0.9 | lumpy pile of blocks and clods | 300 |
| `NT_Crater_01` | impact crater, 5.0 x 5.0 x 0.5 | raised uneven rim, bowl down to near z = 0, thrown rays and stones | 400 |
| `NT_Crater_02` | small blast hole, 2.2 x 2.0 x 0.3 | scorched dark middle, clods round the rim | 300 |
| `NT_Hill_Slope_01` | modular grass slope, 3.0 x 3.0 x 1.0 | rises from 0 at the front to 1.0 at the back; ends butt | 80 |
| `NT_Hill_Corner_01` | outer corner of the slope, 3.0 x 3.0 x 1.0 | falls to 0 on two sides | 80 |
| `NT_Hill_Mound_01` | free grass knoll, 4.5 x 3.6 x 1.0 | irregular soft mound, a stone breaking through | 200 |
| `NT_MudPatch_01` | mud with a puddle, 2.0 x 1.5 x 0.05 | dark wet middle, two boot-sized dents, raised soft rim | 200 |

## Group 6: ground cover and the water's edge
| Id | What it is, size (m) | Recognised by | Budget |
|---|---|---|---|
| `NT_Moss_01` | moss cushion patch, 0.5 x 0.4 x 0.06 | several merged domes, two greens | 250 |
| `NT_Moss_02` | moss over a stone, 0.4 x 0.3 x 0.22 | green cap that follows the stone and stops at a ragged line (colour) | 200 |
| `NT_Lichen_01` | lichen on a flat rock, 0.4 x 0.35 x 0.12 | grey-green and orange rosettes as colour in the stone's top | 200 |
| `NT_Clover_01` | clover patch, 0.35 wide, 0.12 high | three-part leaves with a pale chevron | 800 |
| `NT_Clover_02` | with white flower heads and one four-leaf, 0.3 wide | globes on thin stems | 900 |
| `NT_GrassTuft_01` | short tuft, 0.3 wide, 0.28 high | fan of folded tapering blades | 250 |
| `NT_GrassTuft_02` | tall seeding tuft, 0.4 wide, 0.7 high | arching blades, thin seed heads | 450 |
| `NT_GrassTuft_03` | dry clump, 0.35 wide, 0.4 high | straw coloured, some blades bent over | 250 |
| `NT_Thistle_01` | spear thistle, 0.4 wide, 1.0 high | purple brush on a spiny green cup, jagged leaves | 600 |
| `NT_Thistle_02` | first-year rosette, 0.5 wide, 0.12 high | flat star of jagged leaves | 350 |
| `NT_Sapling_01` | young broadleaf, 1.6 high | thin stem, few alternate branches, single large leaves | 500 |
| `NT_Sapling_02` | seedling, 0.25 high | two seed leaves and a pair of true leaves | 120 |
| `NT_SteppingStones_01` | path, five stones, 0.5 x 2.4 x 0.06 | uneven flat stones at a walking pace of 0.45-0.5 m, zigzag | 300 |
| `NT_SteppingStones_02` | across water, three high stones, 0.6 x 1.8 x 0.3 | tall flat-topped rocks with a dark wet foot | 250 |
| `NT_RockPool_01` | tide pool, 1.6 x 1.3 x 0.35 | ring of rocks round clear water, sandy floor one sees through it, weed | 600 |
| `NT_RockPool_02` | small pool in one slab, 0.9 x 0.7 x 0.2 | a basin in the stone, limpets and an anemone | 450 |
| `NT_Shore_Straight_01` | shoreline, modular, 3.0 x 3.0 x 0.3 | sand to wet sand to shallow water with a foam line; ends butt | 200 |
| `NT_Shore_Corner_01` | its outer corner | same cross-section turned 90 degrees | 200 |
| `NT_BeaverDam_01` | dam piece, 3.0 x 1.4 x 0.9 | criss-cross peeled sticks with pointed gnawed ends, mud packed low; ends butt | 1000 |

36 models of 18 kinds. Shapes that a kind has only one of (mud patch, lichen, beaver dam) get a second one when their group is judged.

## Colours
Cliffs, arches, caves: `rock` / `hair_grey` / `shingle` foot, `grass` turf; sandstone `tan`, `tan_uniform`, `terracotta`. Sand: `stucco`, `wallpaper`, wet `laminate`. Snow: `label_white`, `siding_grey` shadow side only as a second colour of the block faces. Mud `dark_brown`, `dirt`. Greens `grass`, `leaf_dark`, `corn_leaf`, `plant_green`. Water `clear_water` over an opaque floor, foam `label_white`. Thistle `alien_violet`. Templates: Granite, Sandstone, Slate; Red desert sand; Dry grass.

## Parts, and what each touches
- **Cliff**: one closed solid from a height field of the face (columns between cracks, each its own depth), a flat back and a flat foot; the end columns are the shared outline.
- **Arch, cave**: one closed shell each (outside, opening, underside), never two solids whose faces cross in view; fallen blocks stand on the floor.
- **Dune, drift, mound, crater, mud**: one height field over an irregular outline, closed below at z = 0.
- **Pool, shore**: opaque basin first, then a separate see-through water solid that sinks 5 mm into its walls; the floor lies at least 3 cm under the water's surface.
- **Leaves and blades**: folded solids at least 2 mm thick that start inside their stem or the ground crown.
- **Dam**: every stick lies in the mud core or on two other sticks.

## Not here
Shells (left to the sea-life group) and trees, bushes and garden flowers (outdoors group).
