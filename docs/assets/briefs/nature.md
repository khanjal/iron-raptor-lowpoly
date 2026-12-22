# Nature and terrain, first batch (issue 139)

Rocks, cave and ice pieces, dead wood, fungi and small wild plants. Trees, bushes, crops and garden flowers are not here (they belong to the outdoors group). Generators: `art/scripts/nature_lib.py` (shared shapes), `nature_rocks.py`, `nature_wood.py`, `nature_fungi.py`, `nature_plants.py`, `nature_desert.py`. Ids start with `NT_`.

United States reference. 1 unit = 1 m, front -Y, origin on the floor at the middle of the footprint; **what hangs (stalactites, icicles) has its origin at the middle of its mount and hangs below it**. No moving parts, lights or sounds. No collision with the shared palette: no new swatches.

## What makes low-poly nature read
No published models were browsed for this batch, so nothing is claimed about them; the direction is the library's own from-scratch style.
- A rock is **a few large planes cut from a solid**, not a ball with noise. Between 12 and 45 planes; one or two of them clearly bigger than the rest. The widest part is low, the foot is cut flat, never a point.
- Shapes of one kind differ in **outline** (round, split, layered), not in seed only.
- Weathered tops, moss, growth rings, bark scars, cap warts, gills and ribs are **colours of faces in the surface**. True relief (a cactus rib, a morel pit, a branch stub) is geometry of the body itself.
- Slightly thick stems and blades (up to 1.5 times real) so that they do not vanish in a 256 px thumbnail; heights and spreads stay real.

## Members
Sizes w x d x h in metres. Budget in triangles.

| Id | What it is, real size | Recognised by | Budget |
|---|---|---|---|
| `NT_Boulder_01` | glacial erratic, 1.5 x 1.2 x 1.0 | rounded, broad low belly, worn facets | 150 |
| `NT_Boulder_02` | frost-split block, 1.7 x 1.2 x 1.3 | angular, split in two leaning halves with a crack one can see into | 150 |
| `NT_Boulder_03` | bedded sandstone, 2.0 x 1.3 x 1.1 | four or five uneven beds, tilted 8 degrees, ledges stepping in and out | 250 |
| `NT_RockCluster_01` | field stones, 1.8 x 1.4 x 0.7 | one big, two middle and three small rounded rocks leaning on each other | 350 |
| `NT_RockCluster_02` | broken outcrop, 1.6 x 1.2 x 1.3 | upright angular shards from one root, fanning out | 300 |
| `NT_FlatStone_01` | stepping stone, 0.55 x 0.42 x 0.07 | irregular rounded outline, flat worn top | 60 |
| `NT_FlatStone_02` | three flagstones stacked, 0.6 x 0.5 x 0.2 | different outlines, each turned and set back | 150 |
| `NT_Pebbles_01` | river pebbles, patch 0.42 wide, stones 4-11 cm | nine smooth flattened ovals, four stone colours, one with a quartz band | 500 |
| `NT_Pebbles_02` | balanced cairn, 0.22 x 0.2 x 0.36 | five flattened stones, big to small, each resting on the one below | 350 |
| `NT_Stalagmite_01` | single, 0.45 wide, 1.1 high | slender, blunt drip-cup top, swelling rings, wide splash foot | 200 |
| `NT_Stalagmite_02` | group, 0.9 x 0.7 x 0.8 | one stout and three smaller, feet merged in one flowstone mound | 350 |
| `NT_Stalactite_01` | group, 0.86 x 0.5, 0.9 long | five carrot-shaped cones of different length from one ceiling plate | 300 |
| `NT_Stalactite_02` | curtain ("cave bacon"), 0.9 x 0.2 x 0.6 | a folded sheet under a 5 cm lip of rock, 4 cm thick at the top and thinning, rust bands of uneven width that follow the wavy lower edge and fade out sideways, six drips | 700 |
| `NT_IceBlock_01` | sawn 300 lb block, 1.02 x 0.51 x 0.25 | clean slab, chipped corners, see-through with a cloudy white core | 120 |
| `NT_IceBlock_02` | natural chunk, 0.7 x 0.5 x 0.45 | jagged, clear, snow lying on its top planes | 120 |
| `NT_Icicles_01` | row under an eave, 1.0 wide, up to 0.55 long | seven narrow cones of uneven length from an ice lip | 250 |
| `NT_Icicles_02` | frozen drip, 0.4 wide, 0.8 long | a thick ringed column grown from two icicles, with four side icicles hanging straight down from its upper part | 400 |
| `NT_Log_01` | fallen trunk, 2.4 long, 0.36 thick | bark with long ridges, sawn ends with rings, two branch stubs | 300 |
| `NT_Log_02` | rotting trunk, 1.7 long, 0.42 thick | splintered end, bent in the middle, moss along the top, broken stub | 300 |
| `NT_HollowLog_01` | hollow, 1.6 long, 0.55 thick, 0.38 opening | open right through, thin uneven rims, dark inside | 350 |
| `NT_HollowLog_02` | half-collapsed hollow, 1.3 long | the top broken away over a third of the length, a trough beyond | 350 |
| `NT_Stump_01` | felled stump, 0.6 wide at the cut, 0.42 high | flat sawn top with rings, five roots running out into the ground | 300 |
| `NT_Stump_02` | storm-snapped, 0.5 wide, 1.0 high | tall splinters on one side, pale torn wood, roots | 300 |
| `NT_Branch_01` | fallen limb, 1.5 long | crooked, forks twice, rests on three points | 250 |
| `NT_Branch_02` | forked limb with twigs, 1.0 long | Y fork, five twigs, broken pale butt | 250 |
| `NT_LogPile_01` | firewood rounds, 1.3 x 0.42 x 0.75 | pyramid 4-3-2 of 16 inch rounds, each a different thickness | 850 |
| `NT_LogPile_02` | split firewood, a loose heap 1.2 x 0.8 x 0.5 | 16 quarters, sixths and halves mostly end on with one across, rings on both ends, dark gaps, three more fallen round the foot | 950 |
| `NT_Driftwood_01` | bleached branch, 1.3 long | silver, tapered worn points, a long S curve, no bark | 200 |
| `NT_Driftwood_02` | root end, 0.9 x 0.7 x 0.65 | worn root wad, arms reaching up and out from a short trunk | 350 |
| `NT_FlyAgaric_01` | grown, cap 0.15, 0.17 high | flat red cap with white patches, white and grey gills below, skirt ring, bulb with rings | 400 |
| `NT_FlyAgaric_02` | young pair, caps 0.09 and 0.05 | one domed cap on a stem, one round button still closed | 500 |
| `NT_Morel_01` | yellow morel, 0.12 high, cap 0.045 wide | cone cap of deep pits between pale ridges, stout cream stem | 400 |
| `NT_Morel_02` | group of three, 0.07-0.11 | round, cone and leaning caps | 800 |
| `NT_BracketFungus_01` | artist's conk on a log, log 0.8 long, brackets 0.18-0.26 | three half-round shelves, level, brown with a white rim and white below | 400 |
| `NT_BracketFungus_02` | tiers on a standing dead trunk, 0.8 high | six thin shelves, 0.18-0.28 wide, in an overlapping staircase up one side, banded (turkey tail) | 400 |
| `NT_Puffball_01` | giant puffball, 0.32 x 0.32 x 0.26 | a white, squashed globe, a folded foot with soil on it | 300 |
| `NT_Puffball_02` | common puffballs, 0.04-0.06 high | four squat pear shapes, one ripe and brown with a torn hole on top | 400 |
| `NT_MushroomCluster_01` | honey fungus tuft, 0.2 wide, 0.14 high | nine honey caps on thin stems from one foot | 900 |
| `NT_MushroomCluster_02` | ink caps, 0.16 wide, 0.18 high | five tall bell caps, pale, dark lower edge | 600 |
| `NT_Fern_01` | ostrich fern, 1.1 wide, 0.9 high | a vase of eleven arching fronds, widest above the middle, toothed edge | 1500 |
| `NT_Fern_02` | young fern, 0.5 wide, 0.4 high | five open fronds and three fiddleheads curled in a spiral | 1100 |
| `NT_Reeds_01` | common reed, 2.3 high | nine thin stems, long blades off the stem to alternate sides, drooping purple-brown plumes | 1700 |
| `NT_Reeds_02` | bent, winter reeds, 1.5 high | straw coloured, two stems snapped over | 1450 |
| `NT_Cattail_01` | broadleaf cattail, 2.0 high | brown sausage spikes 0.17 long with the thin male spike straight on top, tall strap leaves | 1100 |
| `NT_Cattail_02` | small, going to seed, 1.4 high | three spikes, one burst into pale fluff | 900 |
| `NT_LilyPad_01` | three pads, 0.16-0.25 each | round with a narrow notch to the middle, pale veins, red-brown underside and edge | 320 |
| `NT_LilyPad_02` | one big pad with its rim curled, 0.3, and a rolled young leaf | rim turned up, notch, a spear of a new leaf | 260 |
| `NT_Cactus_Saguaro_01` | grown saguaro, 4.5 high, trunk 0.45 | 12 ribs, two arms that leave sideways and turn up at different heights | 1800 |
| `NT_Cactus_Saguaro_02` | young, 1.6 high | a single ribbed club, widest above the middle | 650 |
| `NT_Cactus_PricklyPear_01` | Engelmann type, 1.1 wide, 0.9 high, pads 0.25 | upright oval pads growing from the rims of others, spine dots, red fruit on the rims | 1400 |
| `NT_Cactus_PricklyPear_02` | low creeping one, 0.8 wide, 0.35 high | six pads leaning along the ground, no fruit | 850 |
| `NT_Tumbleweed_01` | round, 0.7 | a globe of forking dry stems one can see through | 2000 |
| `NT_Tumbleweed_02` | wind-blown, 0.82 x 0.76 x 0.62 | a ball tumbled over, flattened on the side it lies on, the snapped root out to one side | 1850 |

53 models of 26 kinds: every kind has two shapes, boulders three.

## Colour
| Kind | Swatches | Templates (paint presets) |
|---|---|---|
| Boulders, clusters, flat stones | `rock` sides, `hair_grey` weathered top | Granite (as built), Sandstone, Slate, Mossy (the top green) |
| Boulder 3 | `tan` and `tan_uniform` beds, one thin `terracotta` | Red rock, Grey limestone |
| Pebbles | `rock`, `stucco`, `shingle`, `fabric_brown`; band `label_white` | none |
| Cave | `stucco`, `cream`, `laminate`; `rust` bands on the curtain only | White calcite, Grey |
| Ice | `clear_water`; `label_white` for snow and cloud | none for the ice itself (a see-through swatch cannot be a paint part); the core and the snow |
| Logs, stumps, branches | `bark`, ridges `log`, cut `wood_light`, rings `teddy`, moss `grass` | Oak (as built), Birch, Pine |
| Driftwood | `wood_grey`, `dead_wood` | Bleached, Dark |
| Fly agaric | `label_red`, `label_white`, `linen`, gills `siding_grey` | Orange (var. guessowii is yellow: Yellow) |
| Other fungi | `tan`, `cream`, `brown_coat`, `linen`, `wood_light`, `golden`, `straw`, `dark_brown`, `fabric_brown` | per kind |
| Plants | `plant_green`, `leaf_dark`, `corn_leaf`, `straw`, `brown_coat`, `fabric_brown`, `tan`, `wood_light`, `cream`, `terracotta`, `dirt` | Autumn, Dry; winter reeds Grey, Brown |
| Tumbleweeds | `straw` twigs, `tan` branches, `wood_grey` old stems, `wood_light` broken root | Grey, Brown |
| Cacti | `fabric_green` ribs, `leaf_dark` grooves, `straw` spines, `berry_red` fruit, `fabric_brown` old wood, `brown_coat` fruit tops | Blue-green; saguaro Dry; yellow fruit |

## Parts, and what each touches
Positions are derived from the neighbour, never typed twice; every joint is sunk by at least the thinner part's radius or 5 mm.
- **Cut rock**: one convex solid made by cutting an ellipsoid's box with planes; foot cut flat at z = 0. Faces that look up (normal z > 0.6) take the top colour.
- **Split boulder**: two cut solids from one block, 3-10 cm apart at the top, meeting below z = 0.2 so there is no daylight under them.
- **Layered boulder**: beds stacked along a tilted axis, each sunk 1 cm in the bed below; foot cut at z = 0.
- **Clusters**: every stone stands on the floor (its own flat foot) and overlaps a neighbour by 2 cm or more.
- **Cairn and flagstones**: each stone's lowest plane rests on the top plane of the one below, sunk 2 mm.
- **Curtain**: a lip of rock flat on top at z = 0; the sheet's top edge is inside it.
- **Heap of split firewood**: each piece is a convex wedge of a round; the resting places were settled once by simulation and are kept as a table.
- **Stalagmite**: a lathe with an uneven radius; foot at z = 0. **Stalactite, icicle**: cones whose wide end is sunk 2 cm in the ceiling plate or lip, whose top is at z = 0.
- **Ice block**: outer clear solid, inner white solid at least 3 cm inside it on every side.
- **Log**: tube of 10-12 sides along X resting on the floor; the end face is split in rings in the same plane; stubs start at the trunk's axis.
- **Hollow log**: one closed shell, outside, rim and inside, so there are no single-sided walls.
- **Stump**: one solid, the roots are lobes of its own outline that run out and down to z = 0 and below nothing.
- **Pile**: each round touches the ones below (2 mm sunk), a triangle packing worked out from the radii.
- **Mushroom**: stem from z = 0 into the cap; cap a closed lathe, top one colour, underside (gills) another; warts are cap faces split and coloured; the ring is a thin skirt round the stem.
- **Morel**: cap a closed lathe whose cell middles are pushed in; ridges pale, pits dark.
- **Bracket**: half-round shelf with its flat side sunk 2 cm inside the trunk.
- **Fern frond**: a folded strip, two sided with 4 mm thickness, along an arching rib; every frond starts within 2 cm of the crown.
- **Reed, cattail**: stem from z = 0; blades start on the stem or the ground; the spike's axis is the stem's.
- **Lily pad**: 6 mm disc at z = 0 with a wedge cut out, veins as coloured faces.
- **Saguaro**: fluted tube with a domed end; an arm starts on the trunk's axis, runs level, then turns up.
- **Prickly pear**: each pad's narrow foot is sunk 2 cm in the rim of its parent; spine clusters are small coloured faces in the pad's surface.
- **Tumbleweed**: stems fork from one root; every twig starts at a fork.

## Kept, faked, dropped
Kept: everything in "Recognised by". Faked with colour: rings, moss, warts, gills, veins, spines, bands. Dropped: lichen, single fern leaflets, thorns as geometry, reed leaf veins.

## Sources of the sizes
Looked up in December 2026: Wikipedia, the Beaty Biodiversity Museum and the UK peatland programme for the fly agaric (cap 8-20 cm, stem 8-20 cm); NEON, the USGS and the Forest Service for cattails (1.5-3 m; female spike 10-18 cm by 1.5-3 cm, the male spike directly above it); the National Park Service and Wikipedia for the saguaro (3-16 m, up to 0.75 m thick, 12-30 ribs, arms only after 70 years or more); regional floras for water lilies (pads 12-25 cm, narrow notch); the Missouri Department of Conservation for morels (cap 6-15 cm high, 4-8 cm wide: ours is at the small end, as *Morchella americana*, 3-10 cm); Wikipedia and the Wildlife Trusts for the giant puffball (10-80 cm); Mykoweb and Landcare Research for the artist's conk (5-60 cm wide); a maker's listing for the 300 lb block (40 x 20 x 10 inches). **Not looked up, from general knowledge**: ostrich fern, common reed, prickly pear, tumbleweed, honey fungus, ink caps, cave pieces and the wood sizes (firewood is cut to 16 inches). Rocks have no standard size; theirs are the project's choice.

## Not in this batch
The rest of issue 139 (terrain pieces, ground cover, the water's edge) is in `nature-terrain.md`. Shells are left to the sea-life group.
