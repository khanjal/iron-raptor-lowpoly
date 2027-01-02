# A parade, a film crew, a festival, a race, fireworks

Far pieces for rare days outside an office window: something passes or is set up in the street or on the river, seen from 20 m and more. Script: `art/scripts/street_events.py`. Catalog: `tools/catalog_events.py`. Checks: `tests/test_street_events.py`.

## Rules of their own

- At most 700 triangles, one mesh each, no moving part. The front faces -Y; the origin is in the middle on the ground, for the barge at the waterline.
- Nobody is on or beside them. A game puts people where hands belong: the grips of the whale's lines hang at 1.1 m.
- No writing, logo, character or maker's colors. The whale and the sun are drawn for this project, not after a known balloon or float. Boards that carry names in real life (the race arch, the stage, the truck) are blank.
- Lights are `glow_warm` (bulbs, the film lamp), `glow_red`, `glow_amber`, `glow_cyan` (stage lamps, screens) and, on the barge, the lamps every boat carries: green on its right, red on its left, white on the mast.
- A bus (4.2 m) passes under the string of lights, runners under 3.6 m of the arch.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Parade float | at most 55 ft long with its tow, 16 ft high, props 12 ft wide | parade rules of Mission Viejo, California |
| Giant parade balloon | about 60 ft long and 30 ft wide, tied to two work carts, some 90 people on the lines | howstuffworks.com |
| Small mobile stage | deck 24 x 20 ft, 39 to 54 in high, 12 ft clear under the roof, roof 26 x 22 ft 9 in | 4wall.com |
| Race arch | 15 x 11 ft with a 36 in tube; slanted corners for wide ones | racedirectorshq.com |
| Film crew's truck | cloth frames of 12 x 12 ft, tent of 10 x 10 ft, tail lift for 3,300 lb | movingpicture.com |

The float is one without a tow: its truck is under the skirt. The whale is 15.5 m long, a smaller one. The arch is wider than the usual one, for a street. The barge is a deck barge like `GV_SandBarge_Fifties_01`, and its racks, like all sizes not in the table, are by eye.

## Models

Width x height x length in meters.

| id | size | triangles | parts |
|---|---|---|---|
| GV_ParadeFloatFar_01 | 3.29 x 4.27 x 9.36 | 652 | skirt with garlands, leaf-green deck, three steps with flowers, the driver's slot in the first, hedge, sun of nine rays, axles in the shadow under it |
| GR_ParadeWhaleFar_01 | 10.10 x 12.85 x 15.50 | 626 | whale with pale belly, two fins, flukes, eyes; eight lines with a red grip at hand height; two carts with a line each |
| GV_FilmTruckFar_01 | 2.48 x 3.38 x 9.06 | 640 | cab, box of five walls open at the back, cases stacked along both walls, lockers under the floor, tail lift on the road with a cart and a coil of cable |
| GR_FilmLightFar_01 | 1.79 x 4.97 x 1.98 | 268 | three legs with sandbags, mast in two steps, yoke, round lamp with a lit face, four flaps |
| GR_FilmScreenFar_01 | 5.83 x 4.74 x 1.82 | 228 | square frame with a white cloth, tipped; two stands with three legs and sandbags each |
| GR_CameraCraneFar_01 | 4.40 x 3.05 x 5.40 | 296 | two rails on five sleepers, cart on four wheels, post, double arm, weights, camera, operator's screen |
| GR_CrewTentFar_01 | 3.00 x 3.20 x 3.00 | 396 | four legs, blue canopy, table, two lit screens, three canvas chairs |
| GR_StreetStageFar_01 | 9.00 x 5.85 x 7.77 | 648 | deck, four masts, roof, back cloth, two hanging columns of four loudspeakers, six lamps in three colors, drum kit on a riser, two amplifiers, two monitors, microphone, steps at the back |
| GR_FestivalLightsFar_01 | 15.20 x 6.40 x 0.80 | 496 | two masts in concrete feet, two cords, 13 bulbs, 13 flags in four colors |
| GR_RaceArchFar_01 | 11.00 x 4.93 x 1.81 | 220 | blue tube with slanted corners, blank board front and back, four sandbags, two timing mats, blower with its hose |
| GV_FireworksBargeFar_01 | 10.00 x 6.64 x 36.00 | 674 | flat hull, 15 racks of tubes in five rows, three mortars in boxes of sand, hut with a door and two windows to the racks, mast lamp, side lamps, bollards, rails by the hut |

## Not done

Near versions; people; marching instruments; the burst of a firework, which a game draws with particles; a balloon that sways.
