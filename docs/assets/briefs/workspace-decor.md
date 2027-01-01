# Workspace decor

What people put round their desk: chairs, rugs, small furniture, posters, lights and the decorations of the year. Our own designs, no brands, characters or copied artwork. 56 models in seven scripts, `art/scripts/cube_*.py` (shared shapes in `cube_lib.py`), described in `tools/catalog_cube.py`. Front is -Y in Blender (+Z in the GLB), meters.

They are sized to go into a cubicle of 1.5 m panels, and into any other room.

| where | origin | fits in | triangles at most |
|---|---|---|---|
| on the floor | middle of the footprint | 0.8 x 0.8 m, 1.63 m high | 1,500 |
| rugs and the chair mat | middle of the footprint | 1.3 x 1.3 m | 1,000 |
| on a desk | middle of the footprint | 0.35 x 0.30 m, 0.5 m high | 1,000 |
| flat on a wall | middle of the back, which is at y = 0 | 1.4 m wide, 0.2 m deep, 0.75 m high | 1,000 |
| on a line between two hooks | middle of the line, on the wall | 1.4 m wide, 0.7 m high | 1,000 |
| from a ceiling or a hook | top of the loop | | 1,000 |

`tests/test_workspace_decor.py` holds all of this, and that nothing floats, flickers or is inside out.

## Chairs

Seat top 0.53 m, arm pads' top 0.697 m at 0.30 m to each side: the places of `GO_Chair_Office_01`, so whoever sits in that one sits in these. One piece each, for a game to turn whole.

| model | real size it follows | what makes it read |
|---|---|---|
| `GO_Chair_Gaming_01` | seat 44 to 60 cm high, back 85 to 95 cm by 50 to 56 cm (Corsair's chair size page) | winged back with two cut-outs and a head cushion, raised seat sides, colored side panels |
| `GO_Chair_Mesh_01` | 136 cm high, 72 cm wide, seat 45 to 54 cm high, 51 x 47 cm (Office Depot's WorkPro Momentum page) | open back of level bands in a bent frame, spine, lumbar bar, head rest |
| `GO_Chair_Executive_01` | as the mesh chair, lower back | five plump rolls one over the other, bent wooden arms |
| `GO_Chair_Banker_01` | proportions by eye | one bent rail for arms and back on turned spindles, crest, hollowed thick seat, four wooden feet, screw |
| `GO_Chair_Ball_01` | 56 x 79 x 56 cm with a 52 cm ball (Gaiam's product page) | the ball low in a ring on casters, a small back pad on two bars |

## Floor and furniture

| model | size (w x d x h) | what makes it read | moving parts |
|---|---|---|---|
| `GH_Rug_05` to `_09` | 1.3 x 0.90; 0.69 x 0.92; 1.3 x 0.65; 1.23 x 1.02; 1.27 x 1.23 m | checkers with a fringe; an uneven fleece; half-round arches; a fried egg with a raised yolk; seven honeycomb tiles | |
| `GO_ChairMat_01` | 1.2 x 1.0 m, 6 mm | clear, with the tongue that goes under a desk (towards the front) | |
| `GH_BeanBag_01`, `GH_Pouf_01` | 0.77 m wide and 0.79 high; 0.54 and 0.335 | a slumped teardrop with a loop; stitched leather panels, a star on top | |
| `GI_Fridge_Mini_01` | 0.48 x 0.49 x 0.83 m, and 8 cm more for handle and lead | rounded retro case, bar handle, lined inside, wire shelves, cans, door racks, lead | `Door` opens 110 degrees to the left |
| `GH_Shelf_Cube_01` | 0.77 x 0.39 x 0.77 m | two by two cubes, two fabric bins, books | `BinLeft`, `BinRight` slide out 27 cm |
| `GH_Table_Record_01` | 0.56 x 0.40 x 0.67 m | splayed legs, records on edge, a player with platter, arm, counterweight and lead | `Platter` spins |
| `GO_Cart_01` | 0.48 x 0.33 x 0.77 m; a real one is 45 x 36 x 77 cm (Sterilite's three-tier cart) | three deep trays, bent handles, casters | |
| `GH_Shelf_Ladder_01` | 0.60 x 0.40 x 1.60 m | two leaning rails, four boards that get deeper downwards; its back leans on the wall | |
| `GH_Shelf_Hex_01` | 0.72 x 0.12 x 0.38 m | three open hexagons side to side on the wall, flat side down so that things stand in them | |
| `GH_SpaceHeater_01` | 0.41 x 0.34 x 0.62 m | seven oil-filled fins, a control box with a dial and a lamp, casters, lead | `Lamp` lights |

The fridge, both shelves, the cabinet and the cart have `slots`, clear of what is modeled in them, for what a game puts in them.

## On the wall

Posters are 18 x 24 inches (0.457 x 0.610 m, a common print size), paper with a border, pinned or taped at the corners; the framed prints are 30 x 40 cm in a narrow frame with a mat. The pictures are color cut into the sheet's face (`cube_lib.Picture`), from as few triangles as their outlines allow: nothing lies on top, so nothing flickers.

| model | picture or features |
|---|---|
| `GD_Poster_02` to `_09` | mountain lake; ringed planet and rocket; cat hanging from a branch; a split leaf; COFFEE with a cup; sun over a grid with palms; midcentury shapes; FOCUS with a rower |
| `GD_Frame_Abstract_01` to `_03`, `GD_Frame_Certificate_01` | arches; balanced stones; hills; AWARD with a seal, and no name |
| `GD_NeonSign_02`, `_03` | a bolt and a double heart of bent tube on a clear board, standoffs, clips, lead (`Tubes` lights) |
| `GD_HexLights_01` | seven light panels 20 cm across, linked (`Panels` lights) |
| `GD_Dartboard_01` | 45.3 cm across; 20 fields, double and triple rings, bull, three darts; no numbers, which would be too small to read at this triangle count |
| `GD_WallPlanter_01` | a half-round pot on a board, a crown of leaves, three trailing stems |
| `GD_WallHanging_01` | woven bands and diamonds, pointed foot, fringe, dowel, cord |
| `GD_PhotoString_01` | six instant photos pegged to a cord |
| `GD_LetterBoard_01` | grooved felt, BACK IN 5 MIN |
| `GD_WallFlag_01` | six rainbow stripes, 0.9 x 0.55 m, with the sag and folds of cloth on two pins |

## Lights and days of the year

Each line hangs from two hooks 1.4 m apart over all. Bulbs are a part of their own (`Bulbs`) with a `light` marker; a battery box hangs at the right end.

| model | features |
|---|---|
| `GD_StringLights_04` to `_07` | 7 globe bulbs; 9 fat stars; a curtain of 10 strands; 5 paper lanterns, lit from below |
| `GD_TinselGarland_01` | two swags of frilled tinsel over three hooks |
| `GD_Stocking_01` | 39 cm; open cuff; heel, toe and stripes in the knit |
| `GD_Snowflakes_01` | five cut paper flakes of two patterns, six arms each, on threads |
| `GD_ChristmasTree_03` | 44.5 cm in a pot, five ragged tiers, baubles, star |
| `GD_Menorah_01` | a Hanukkah menorah: eight candles at one height and the ninth above them in the middle, all lit (`Flames` lights) |
| `GD_PaperLantern_01` | a red New Year lantern with gold caps, knot and tassel |
| `GD_LeafGarland_01`, `GD_ShamrockGarland_01`, `GD_FlowerGarland_01` | 11 folded maple and oak leaves; 9 three-leaved shamrocks; 7 daisies and leaves between them |
| `GD_BirthdayBanner_01` | HAPPY over BIRTHDAY, a letter to a card |
| `GD_Balloons_01` | five balloons on ribbons tied to a weight, 1.62 m high |

Light spacing, light panel sizes, and the sizes of the furniture that name no source above are by eye from common products, not from a measured source.

## Colors

Existing palette names only. Soft ones (cream, terracotta, mustard, sage, navy) for the rugs and prints, one strong color for each chair and appliance. 39 models have color sets (`PAINTS_CUBE`); the others can be painted part by part.
