# The view from a high window

What a city needs to look alive from the twelfth floor: traffic, boats, an airliner, clouds, birds, and what stands on the roofs. 23 models (`art/scripts/city_far.py`, `city_sky.py`) and a rigged pigeon (`biped_bird.py`, clips in `clips_hen.py`) for the window ledge.

Already in the library and not repeated: the full-size sedan, taxi, van and pickup (5,000 to 6,000 triangles, with cabins and engines), the skyscraper (186,000, a building to walk through), the oak and the spruces.

## Rules for the set

- Many are on screen at once, in a program that runs all day beside other work: a vehicle, boat or bird has at most 650 triangles, a cloud 400, a roof piece 1,000, the crane 1,500, the standing pigeon 800.
- Names ending in `Far` are for 30 m and more. One that has a near model keeps its outline and mean color (`tests/farlod.py`: 5% and 85% overlap) and is listed as its variant.
- Windows of the far vehicles are solid: nothing is behind them.
- Front -Y, origin in the middle on the ground. A boat is cut off at the waterline, which is at the origin's height. A flying bird, a cloud and the airliner start at their lowest point or near it; whoever places them gives the height.
- No firm's name, colors or emblem on the bus, truck, ferry or airliner.
- Lamps are the glowing swatches (`glow_warm`, `glow_red`, `glow_amber`), so an engine can light them after dark.

## Sizes

Common sizes of the real thing, written from general knowledge; no source was looked up and no picture or model was opened or saved.

| Id | What | Width x height x length (m) | Parts and what they attach to | Moves |
|---|---|---|---|---|
| GV_SedanFar_01 | the sedan far off | 1.93 x 1.50 x 4.96 | lower body, upper body, cabin on the belt line, bumpers, lamps, sills, wheels in the sides | |
| GV_TaxiFar_01 | the taxi far off | 1.93 x 1.72 x 4.96 | the same, with the roof sign and checks | |
| GV_VanFar_01 | the delivery van far off | 2.04 x 2.26 x 5.74 | cargo body, nose, cab between them, bumpers, lamps, wheels | |
| GV_PickupFar_01 | the pickup far off | 2.06 x 1.82 x 5.70 | nose and cab, open bed of a floor and three walls | |
| GV_CityBusFar_01 | 12 m low-floor bus, doors on the right | 2.63 x 3.16 x 12.02 | lower and upper body, panes, lit destination board, roof unit | |
| GV_BoxTruckFar_01 | delivery truck with a box body | 2.50 x 3.38 x 7.62 | cab, chassis, box with a stripe | |
| GV_FerryFar_01 | double-ended harbor ferry | 9.0 x 9.6 x 32.0 | hull, two decks of cabins, a wheelhouse at each end, funnel | |
| GV_TugFar_01 | harbor tug | 7.2 x 8.75 x 20.1 | hull, bow fender, deck house, wheelhouse, funnel, winch | |
| GV_SailboatFar_01 | 10 m sloop | 3.2 x 12.75 x 9.8 | hull, cabin top, mast, boom, two sails | |
| GV_AirlinerFar_01 | narrow-body jet, wheels up | 34.8 x 11.2 x 38.0 | eight-sided fuselage, swept wings with tips, engines under them, tail | |
| NT_Cloud_01, 02, 03 | fair-weather clouds: small, long, towering | 30, 60, 48 wide | flat-bottomed puffs run into each other, the lowest row in shade | |
| GN_GullFlying_01 | herring gull gliding | 1.35 x 0.13 x 0.64 | body, tail, wings from the shoulders | Wing_L, Wing_R, hinge 40° |
| GN_PigeonFlying_01 | street pigeon flying | 0.66 x 0.09 x 0.37 | the same | Wing_L, Wing_R, hinge 40° |
| GN_HawkFlying_01 | red-tailed hawk soaring | 1.24 x 0.16 x 0.57 | the same, five open fingers at each wing's end | Wing_L, Wing_R, hinge 30° |
| GN_Pigeon_01 | street pigeon standing | 0.13 x 0.24 x 0.32 | the shared bird rig: breast, neck with a sheen, folded wings with two bars, flat tail | Idle, Walk, Peck |
| GB_RoofWaterTower_01 | wooden tank on a stand | 3.9 x 8.2 x 3.9 | feet, braced legs, deck, hooped tank, cap, pipe, ladder on brackets | |
| GB_RoofUnit_01 | packaged air conditioner | 2.3 x 2.1 x 5.1 | curb, casing, louvres, two guarded fans, duct | |
| GB_RoofMast_01 | antenna mast | 1.8 x 12.0 x 1.8 | footing, stepped mast, three stays, three dishes, four panels, red lamp | |
| GB_TowerCrane_01 | hammerhead tower crane | 5.0 x 49.5 x 55.6 | footing, braced mast, slewing ring; cab, apex, jib, trolley and hook, counter-jib and weights | Jib, spins |
| NT_StreetTreeFar_01 | plane tree far off | 6.2 x 9.0 x 6.3 | trunk, two limbs, five lumps of leaves | |
| NT_PalmFar_01 | tall fan palm far off | 3.6 x 12.0 x 3.5 | trunk, skirt of dead leaves, sixteen fans in three rounds | |
| NT_PalmFar_02 | date palm far off | 5.7 x 7.0 x 5.7 | stout trunk, leaf bases, eighteen arching leaves in three rounds | |

The palms line avenues of desert cities such as Las Vegas. The Mexican fan palm is 15 to 24 m tall when old, with a crown of 2.4 to 3 m and a trunk of 25 to 36 cm; the date palm 15 to 25 m, with a crown of 5 to 7.6 m, leaves of 3 to 5 m and a trunk of 40 to 60 cm (dimensions.com). Ours are young ones, as planted along a street, and the fan palm's crown is a little wide so that it reads from far away. At most 150 triangles each. A leaf is a closed sliver, so it shows from below too.
