# A building site and road works

Ten far pieces (`art/scripts/building_site.py`, `tools/catalog_roofs.py`, `tests/test_roofs_sites.py`); a tower crane to go with them is `GB_TowerCrane_01`, a cement mixer
`GV_CementMixerFar_01`, a small excavator `GV_MiniExcavatorFar_01`.

- The front faces -Y. The origin is in the middle on the ground; the scaffold's building is behind it, at +0.75 m. One mesh each; nothing moves; nobody is part of them. No maker's name or livery.
- The dug-up street lies on the road: its pit is dark paint in the surface, not a hole.

## Real sizes

| Thing | Size | Source |
|---|---|---|
| Excavator of 20 t | boom 5.68 m, dipper 2.9 m, tracks 4.455 m long, 2.38 m apart, 2.98 m over 600 mm shoes, cab 2.95 m high, tail swing 2.0 m | a maker's sheet for a compact-tail model, [manualsdir](https://www.manualsdir.com/manuals/268482/milton-cat-320d-lrr.html?page=16); ours has a longer tail |
| Scaffolding | tubes 48.3 mm, bays of 2.0 to 2.5 m, floors 2.0 m apart | [a dealer's guide](https://www.themetalstore.co.uk/content-hub/blog/standard-scaffolding-sizes-explained) |
| Site office | a 20 ft container, 6.058 x 2.438 x 2.591 m | [container sizes](https://scf.com.au/news-articles/shipping-container-sizes-dimensions/) |
| Fence of boards | 2.4 m high | common size, not looked up |
| Dump truck, skip, toilets | by eye, against a person of 1.8 m | |

## The models

| Model | Width x height x depth, m | Triangles | Parts |
|---|---|---|---|
| GB_SiteFrameFar_01 | 22.32 x 22.20 x 15.00 | 1,638 | six floors, 12 columns with bars, shaft with doors, railings, ten props, hoist with its cage, heap of sand |
| GB_ScaffoldFar_01 | 14.70 x 11.10 x 1.50 | 1,156 | 14 uprights on feet, five floors of planks, rails, crosses at the ends, five ladders with a hatch each, three nets |
| GR_SiteFenceFar_01 | 12.40 x 2.64 x 2.65 | 520 | two runs of boards with posts, struts and blocks, two open wire leaves on hinges, two lamps |
| GR_SiteOfficesFar_01 | 6.24 x 5.33 x 3.65 | 504 | two cabins on sleepers with corner posts, two doors, four windows, landing, 12 treads between two stringers, rail |
| GV_ExcavatorFar_01 | 3.06 x 4.50 x 8.95 | 624 | two tracks with rollers, frame, turntable, house, counterweight, cab, tank, exhaust, boom, dipper, bucket with mouth and four teeth, rams |
| GV_DumpTruckFar_01 | 2.90 x 2.92 x 8.23 | 740 | frame, three axles with wheels, cab with panes, lamps and mirrors, bed with ribs and shield, load of earth, rear beam |
| GR_MaterialsFar_01 | 7.40 x 1.54 x 3.50 | 702 | bricks and cement bags on pallets, nine pipes, stack of boards, sand with a shovel, five steel bars |
| GR_SkipFar_01 | 3.60 x 1.90 x 1.98 | 244 | two sides, two ends, load, three heaps of rubble, two boards, four pins |
| GR_SiteToiletsFar_01 | 2.46 x 2.60 x 1.24 | 160 | two cabins with base, door, handle, roof and pipe |
| GR_RoadDigFar_01 | 8.80 x 1.25 x 4.06 | 734 | ground with the pit in its surface, pipe, two planks, heap, compressor with a hose, two barriers of four posts with boards, four lamps |
