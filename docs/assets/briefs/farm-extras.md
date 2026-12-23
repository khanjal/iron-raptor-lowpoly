# Farm extras

Models for a farm map: a spruce for a forest, a bucket, corn, shed storage, a service pole and phone box, a plank bridge.
This brief grows with the set; each part is added here before it is built.

## Spruce (art/scripts/farm_conifer.py)

**Real thing.** A Norway spruce grown in a stand or at a field's edge: 9 to 11 m at this age, trunk 0.35 to 0.6 m at the foot, a
narrow cone of whorled boughs that hang and turn their tips, the lowest ones about 1.5 to 2 m up, a single pointed leader.

**Recognised by:** the pointed top; whorls with sky between their boughs; a jagged outline; a bare brown trunk at the foot.

**Use.** A forest of several hundred copies, so it comes in two: a near model (up to 400 triangles) and a distant one (up to 40),
with the same outline and average colour. The distant one is its own id, `NT_ConiferFar_01`, listed as the near one's variant: ids
end in `_01`, so a `_Far` suffix is not used. Origin on the ground at the trunk; the trunk runs 0.5 m below it for slopes. One
mesh, one material, no moving parts, no transparent cards.

**A distant version is held to three numbers** (`tests/farlod.py`, drawn from four sides at 30 m): mean colour and covered area
within 5 % of the near model's, outlines overlapping by more than 85 %.

**Colours:** `pine`, `plant_green` (the faces at the bough tips), `bark`.

**Low-poly direction.** Each whorl is one closed star of tented boughs with deep notches, not a cone; bough length, droop and
spacing vary.

| Model | Part | Size (m) | Where | Attaches to |
| --- | --- | --- | --- | --- |
| near | trunk, six sides | 0.54 across at -0.5, 0.50 at the ground, 0.10 at the top | z -0.5 to 8.9 | ground |
| near | seven whorls of 7, 7, 6, 6, 5, 5, 4 boughs | radius 2.08 to 0.74, tips hang 0.6 to 0.3 | 2.45 to 8.15 up | pierced by the trunk, each top inside the whorl above |
| near | leader, four-sided spire | 0.6 across, 1.25 high | 8.75 to 10.0 | over the trunk's top and the highest whorl |
| distant | trunk, three sides | 0.6 across at -0.5 | z -0.5 to 2.9 | ground |
| distant | five square pyramids, each turned against the one below | radius 2.15, 1.75, 1.47, 1.11, 0.63 | bases at 1.9, 3.0, 5.0, 6.0, 7.8; top at 10.0 | each base inside the pyramid below, the lowest on the trunk |

## Bucket (art/scripts/gt_bucket.py)

A galvanized farm pail: about 0.3 m, tapered, hollow, rolled rim, a pressed bead, two ear lugs, a wire bail with a turned wooden
grip. Presets: new, rusty, painted red, painted blue. The old GT-03 script, never shown in the browser, is redrawn.

| Part | Size (m) | Where | Attaches to |
| --- | --- | --- | --- |
| wall | 0.22 to 0.29 across, 0.30 high, 6 mm | z 0 to 0.30 | floor |
| bottom | 0.21 across | z 0.004 to 0.016 | inside the wall |
| rim and bead | 2 cm and 7 mm sections | top, z 0.20 | over the wall |
| two lugs | 4.5 x 2.4 x 2.4 cm | x = +-0.155, z 0.265 | through the wall |
| bail (hinge, x axis) | 0.34 across, grip 0.10 long | turns at z 0.265; rests forward, grip on the rim, and lifts 74 degrees to upright | ends in the lugs |

## Corn (art/scripts/farm_corn.py)

Field maize at about 2.3 m: one stalk, long leaves alternating left and right that arch and hang, an ear against the stalk, a
branched tassel. Young plants are about 1.1 m with no ear. A plant is under 60 triangles. Presets: green, ripe, dry.

| Model | Parts | Size (m) |
| --- | --- | --- |
| CornStalk_01 to _03 | 3-sided stalk; 4 or 5 leaves of 6 triangles from inside it; 1 or 2 ears; 3 tassel points | 2.2 to 2.5 high |
| CornStalk_Young_01 | stalk and 5 leaves | 1.15 high |
| CornRow_01 | ridge of soil 3.0 long, 10 plants 0.3 apart (first at -1.35) | 3 m strip |
| CornFlat_01 | trodden soil, 5 fallen stalks with their leaves flat, 2 stumps, a dropped ear | 1.5 x 1.2 |

## Shed storage (art/scripts/farm_storage.py)

All empty. A slot's z size is the clear height above a shelf, or below a hook.

| Model | Real thing and size (m) | Parts | Slots |
| --- | --- | --- | --- |
| GC_Pegboard_01 | 1.2 x 0.9 board with holes, on battens | board, 2 battens, 8 hooks | Hook1-8 |
| GC_ToolRack_01 | wall rail 1.2 long | board, 5 pairs of prongs, screws | Tool1-5, 1.25 below |
| GC_ShopShelf_01 | metal shelving 1.0 x 0.45 x 1.8 | 4 posts, 4 shelves with lips, cross brace | Shelf1-4 |
| GC_WoodShelf_01 | rough boards 1.15 x 0.4 x 1.5 | plank sides, 3 shelves of 2 boards, brace | Shelf1-3 |
| GC_MilkCanStand_01 | platform 1.3 x 0.5 x 0.4 | 4 legs, 2 bearers, 4 planks, brace | Can1-3, 0.41 square (GT_MilkCan_01 fits) |
| GC_FeedBin_01 | plank bin 1.24 x 0.64, 0.80 front to 0.98 back | walls, floor, divider, hinged sloping lid | BinLeft, BinRight (GT_FeedSack_01 fits) |
| GC_SaddleRack_01 | saddle stand, 1.0 high | rounded tree, 4 splayed legs, shelf | Saddle, Under |

## Service pole, phone box, bridge (art/scripts/farm_utility.py)

- **GL_ServicePole_01**: 5.5 m wooden pole, a small crossarm with two porcelain insulators and braces, a drop wire bracket with a
  spool insulator, matching the porcelain and iron of GL_ServiceEntry_01.
- **GL_PhoneBox_01**: 0.30 x 0.11 x 0.40 m gray wall box, hinged cover, six pairs of terminals with wires, conduit below that
  turns into the wall. Origin at the mount, back on the wall.
- **GR_PlankBridge_01**: 3.0 x 1.1 m, deck at 0.32, 18 planks on two beams that rest on a sill at each bank; no railings.

## Agents' van (art/scripts/farm_van.py)

GV_Van_01's generator, black, "FBI" 0.46 m high cut into both sides as faces of the panel (the sliding door on the right), read
from outside on each, and a roof light bar 0.92 m wide. No seal or badge.

## Garden set (art/scripts/farm_vegetables.py, farm_staked.py, farm_cover.py, farm_container_light.py)

For the farm map's gardens and fields. Everything is one mesh with the palette material, closed solids, nothing moves. Sizes are
real ones; a leafy plant is built of single folded leaves and blades (never ball-shaped clumps), darker below (shapes
shared in `farm_garden_kit.py`). Repeating strips run along x, end flat at half their length on both sides, and plants start inside the soil.

| Model | Parts | Size (m) | Triangles at most |
| --- | --- | --- | --- |
| Cabbage_01, CabbageRow_01, CabbageField_01 | round closed head (six-sided in the field row), pale-edged leaves wrapping over it, cupped outer leaves; soil mound or ridge | plant 0.45 wide; rows 2 and 4 long | 600, 600, 500 |
| Lettuce_01, LettuceRow_01, LettuceField_01 | frilled outer ring, upright inner ring, pale heart (field: outer ring and heart) | 0.4 wide | 600, 600, 500 |
| CarrotTop_01, CarrotRow_01, CarrotField_01 | orange shoulder, feathery fronds with leaflets (field: fronds only) | 0.36 high | 600, 600, 500 |
| PumpkinVine_01, PumpkinRow_01, PumpkinPatch_01 | ribbed pumpkins with stalks, trailing stem, broad leaves; patch on a 4 x 2 m bed | pumpkins 0.2 to 0.45 | 600 |
| Tomato_01, TomatoRow_01 | stake, single folded leaves from the ground up, trusses of 3 to 5 red, orange and green fruit at several heights all round | 1.66 high, row 2 | 600 |
| Beans_01, BeanRow_01 | pole, leaves, bunches of pale hanging pods; row with a top rail | 1.8 high, row 2 | 600 |
| CoverGrass_01, _02 | uncut hay; meadow grass: blades each from its own spot, a ragged skirt of short ones, seed heads | 1.25 high, 1.3 wide | 200 |
| CoverWeeds_01, _02 | broad upright leaves and docks, seed stems | 1.25 high, 1.1 to 1.3 wide | 200 |
| CoverBracken_01, _02 | stems with notched triangular fronds, leaves at the foot | 1.2 to 1.25 high | 200 |
| FlowerBed_01 | soil ridge, 14 plants: two broad leaves, an upright leaf, a four-petal bloom; three color mixes | 2.0 x 0.5, 0.4 to 0.6 high | 300 |
| HayStubble_01 | straw-littered strip with three drill rows of cut stalks | 4.0 x 1.0, 0.18 high | 200 |
| ReedsLight_01 | 14 stems, leaves, plumes | 2.0 high | 400 |
| GC_ShippingContainer_RustyLight_01 | the rusty 20 ft container, coarser folds, doors shut and fixed | 2.44 x 6.06 x 2.59 | 2000 |

The cover and the tomato and bean rows hide at least 90 % of someone crouching (1.05 m high, 0.6 m wide) behind
their middle, seen from eight sides (`tests/test_garden.py`).

## Bushes and hedges of single leaves

Built by `art/scripts/farm_bushes.py` with `art/scripts/leaf_lib.py`. The leaves have no back (the model wears the double-sided
`GlobalPaletteLeaf`). A bush is one uneven dark form of ten sides, drawn in at the foot and wider a third of the way up, with tufts of small
one-triangle leaves lying over it. A hedge is soft lobes, each a dark core with rosettes of folded leaves on three-sided stems, a thin dark
sheet in the middle and leaves reaching the ground along both faces. Nothing shows through below 1 m. Each has a distant version: one closed
outline.

| id | parts | size (m) | triangles near / far |
|---|---|---|---|
| Bush_01, BushFar_01 | bulging form, leaves, three shoots | about 1.5 x 1.5; 1.25 high, shoots to 1.45 | 800 / 80 |
| Bush_02, BushFar_02 | bulging form, leaves, four shoots | about 1.4 x 1.4; 1.35 high, shoots to 1.6 | 800 / 80 |
| Bush_03, BushFar_03 | bulging form, leaves, three shoots, 29 blossoms in groups of three and four | about 1.5 x 1.5; 1.5 high, shoots to 1.7 | 800 / 80 |
| Hedge_01, HedgeFar_01 | four columns, flat top, ends cut square to repeat | 2.0 long, 1.25 high | 900 / 100 |
| Hedge_02, HedgeFar_02 | the same, taller | 2.0 long, 2.0 high | 900 / 100 |

The game must draw both sides of `GlobalPaletteLeaf`: the FBX carries no double-sided flag.

## Garden yard

`art/scripts/farm_blooms.py` (flowering shrubs and sunflowers) and `art/scripts/farm_yard.py` (the rest). One mesh each; only the cold frame
moves. The gnome is our own design.

| id | parts | size (m) | triangles |
|---|---|---|---|
| NT_Rose_01 | arching canes, leaves, blooms at the tips and below, open at the foot | 1.0 across, 1.35 high | 760 |
| NT_Hydrangea_01 | arching canes, broad leaves, 10 domed heads, open at the foot | 1.5 across, 1.05 high | 840 |
| NT_Sunflower_01 | soil heap, thick stalk, heart-shaped leaves in turn, head tipped forward | 2.0 high | 184 |
| NT_SunflowerClump_01 | the same, seven stalks | 1.2 across, 2.0 high | 1120 |
| GT_RaisedBed_01 / Planted | posts, two courses of boards, soil, plants | 2.0 x 1.0, 0.42 high | 156 / 436 |
| GT_SoilStrip_01 | bed and three furrow ridges, repeats along x | 2.0 x 0.8 | 48 |
| GT_TrellisClematis_01 / Rose | posts, lattice, stems, leaves, flowers | 1.2 wide, 1.9 high | 1204 / 920 |
| GT_BirdBath_01 | pedestal, bowl, water | 0.64 across, 0.75 high | 280 |
| GT_BirdHouse_01 | post, house, roof, hole, perch | 1.82 high | 110 |
| GT_GardenArch_01 | two bent frames, rungs, braces | 1.44 x 0.48, 2.27 high | 396 |
| GT_ColdFrame_01 | box, soil, seedlings; Lid (hinge at the back, glass) | 1.2 x 0.8, 0.46 high | 304 |
| GT_Gnome_01 | base, figure, hat, carrot | 0.68 high | 612 |
