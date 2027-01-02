# On the roofs of a city

From an office high up, most of what one sees of a city is its roofs. Seventeen far pieces to set down on flat ones (`art/scripts/roof_small.py`, `roof_things.py`,
`tools/catalog_roofs.py`, `tests/test_roofs_sites.py`). `GB_RoofUnit_01`, `GB_RoofWaterTower_01` and `GB_RoofMast_01` (`city-view.md`) are the finer ones for the roofs next door.

- The front faces -Y. The origin is in the middle on the roof. One mesh each; nothing moves; nobody is part of them.
- The small ones have at most 170 triangles, for hundreds of them in one view.
- The billboard is blank: a game puts its own picture on it, 14.6 x 4.27 m. No names, no writing.

## Real sizes

| Thing | Size | Source |
|---|---|---|
| Billboard | 14 x 48 ft, 4.27 x 14.63 m | the trade association's formats, [OAAA](https://aws.oaaa.org/AboutOOH/OOHBasics/OOHMediaFormats/Bulletins.aspx) |
| Helicopter deck | final approach area 25 m, touchdown area 14 m across, a net at least 1.5 m wide that does not stick up over the deck, green lamps round the edge | a health service's guideline for hospitals, [GL2020_014](https://www1.health.nsw.gov.au/pds/ActivePDSDocuments/GL2020_014.pdf) |
| Solar panels | 1.1 x 1.7 m each, tipped about 10 degrees | common sizes, not looked up |
| The rest | by eye, against a person of 1.8 m | |

The deck is 18 m across, for a small helicopter: room for the touchdown area, less than the 25 m a hospital would want. Its H is the plain one, not a hospital's red one on a cross.

## The small ones

| Model | Width x height x depth, m | Triangles | Parts |
|---|---|---|---|
| GB_RoofUnitsFar_01 | 5.10 x 1.82 x 3.00 | 156 | two cases on two sleepers each, a fan on each, louvers on both long sides, duct |
| GB_RoofHutFar_01 | 3.50 x 3.35 x 5.45 | 92 | walls, roof, door, step, lamp, two pipes |
| GB_RoofTankFar_01 | 3.36 x 6.50 x 3.36 | 112 | four legs, platform, tank, pointed roof, pipe |
| GB_RoofVentsFar_01 | 3.88 x 1.50 x 2.41 | 128 | two pipes with hoods, bent duct, two thin pipes, hatch |
| GB_RoofSkylightsFar_01 | 6.80 x 1.10 x 2.00 | 168 | three curbs with a glass pyramid and four bars each |
| GB_RoofSolarFar_01 | 9.00 x 0.55 x 8.70 | 168 | four rows of two fields on a steel wedge, two long blocks |
| GB_RoofChimneysFar_01 | 2.60 x 2.64 x 0.90 | 136 | stack, ledge, four pots with dark mouths |
| GB_RoofAerialsFar_01 | 1.60 x 6.20 x 2.30 | 144 | foot, mast, three antennas on two arms each, box, cable, red lamp |

## The larger ones

| Model | Width x height x depth, m | Triangles | Parts |
|---|---|---|---|
| GB_RoofGardenFar_01 | 9.20 x 2.90 x 7.20 | 1,060 | floor, three planters with 15 bushes, pergola with a climber, table, two benches, two garden beds, sunshade |
| GB_RoofPoolFar_01 | 16.08 x 3.62 x 11.24 | 604 | deck with the pool in its surface, four steps, glass railing, six garden beds, two sunshades, bar with a roof, ladder |
| GB_RoofLaundryFar_01 | 6.80 x 2.12 x 2.83 | 308 | two frames with feet, three lines, 12 pieces of laundry, basket |
| GB_PigeonLoftFar_01 | 4.65 x 2.89 x 3.05 | 276 | hut on four legs, slanted roof, two wire fronts with perches, landing board on two struts, door with a step |
| GB_RoofBillboardFar_01 | 14.84 x 6.59 x 4.95 | 508 | blank board with a frame, five posts with braces on blocks, two rails, walkway, five lamps on arms |
| GB_RoofGreenhouseFar_01 | 9.20 x 4.16 x 12.21 | 766 | curb, glass, seven ribs, rails, two open flaps, door, two beds with plants |
| GB_RoofHelipadFar_01 | 19.81 x 4.66 x 21.71 | 772 | deck with ring and H in its surface on eight legs, net on seven sides, eight green lamps, stair with two rails, wind sock on its pole |
| GB_CoolingTowersFar_01 | 7.10 x 4.90 x 4.22 | 1,016 | six feet, two beams, two cases with louvers on both long sides, fan hoods with fans, two pipes from below, ladder |
| GB_RoofDishesFar_01 | 7.79 x 3.42 x 4.27 | 644 | four dishes with receivers on posts and blocks, cabinet, four cables |
