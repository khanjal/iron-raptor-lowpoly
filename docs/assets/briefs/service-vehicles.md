# Service vehicles for three times

What passes an office now and then and makes a street feel lived in: a fire engine, a school bus, an ice cream truck. 15 vehicles, five each for the 1950s, today and a neon future, each with a far version. They follow the rules of `street-traffic.md` (own designs, solid panes in one swatch, wheels that turn, lamps) and are drawn by the same `traffic_kit.py`; what they carry on top is in `service_kit.py`.

The library already had fire trucks, ambulances, school buses and police cars of today, so today's five are what was missing. It also has a wrecker from the roadside set (`RS_TowTruck_01`, no far version, a modern truck); the two tow trucks here are one of the 1950s and a flatbed.

## Rules of their own

- At most 2,700 triangles near and 800 far: a street shows one of them at a time.
- Lamps on the roof are `label_red`, `glow_amber`, `glow_cyan` or `glow_violet`, never `glow_red` or `glow_warm`: those two mark the rear and front lamps for a game.
- A serving hatch is a flat dark or lit picture, never `glass` or `screen`: a game would draw a seat behind it. It is on the right, the side of the sidewalk; the freezer doors of the ice cream truck of the 1950s are on both sides.
- Markings (stripes, badges, ice pops, the burger) are color in the surface.
- No real town, maker or brand, no writing. The ambulance has a plain green plus: the red cross and the star of life are protected signs.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Open-cab pumper of 1951 | wheelbase 182 in, length 25 ft, pump controls and hose ports on the sides | automuseumonline.com |
| Pumpers on truck frames | 24 to 35 ft long, 98 to 100 in wide, 9 to 12 ft high | jdpower.com |
| Food truck | box 16 to 18 ft long, 7 to 7.5 ft wide, 10 to 11 ft high, vehicle 2 to 4 ft longer | eathealthy365.com |
| Truck mixer, 8 cubic meters | 9.5 x 3.0 x 3.9 m, chute 2.75 m | heidelbergmaterials.co.uk |
| Truck-mounted sweeper | 272 x 96 x 122 in, wheelbase 136 in, side brushes 44 in, main broom 34.5 x 58 in | buchermunicipal.com |
| Ice cream truck of the 1950s and 60s | pickup frame, freezer in place of the bed, a row of bells over the windscreen; no sizes given | ebay.com/motors/blog |

The mixer here is a small one with one rear axle, about 7.2 m; the side brushes are 33 in, so that they clear the wheels. All other sizes are by eye. Everything of the neon future is invented.

## Models

Width x height x length in meters over bumpers, mirrors, awnings and booms.

### The 1950s

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_FireEngine_Fifties_01` | Fire engine, 1950s | 2.45 x 2.31 x 7.86 | 2,626 / 718 | Body: red |
| `GV_SchoolBus_Fifties_01` | School bus, 1950s | 2.71 x 2.58 x 8.72 | 2,627 / 790 | Body: yellow |
| `GV_IceCreamTruck_Fifties_01` | Ice cream truck, 1950s | 2.11 x 2.66 x 4.84 | 2,454 / 702 | Stripe and scoop: pink |
| `GV_TowTruck_Fifties_01` | Tow truck, 1950s | 2.29 x 2.66 x 6.49 | 2,128 / 548 | Body: red |
| `GV_Police_Fifties_01` | Police car, 1950s | 2.23 x 1.90 x 5.47 | 2,254 / 530 | Body: black |

### Today

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_IceCreamVan_01` | Ice cream van | 2.87 x 3.52 x 5.91 | 2,040 / 604 | Lower body and awning: yellow |
| `GV_FoodTruck_01` | Food truck | 3.04 x 3.30 x 6.81 | 1,922 / 550 | Body: red |
| `GV_StreetSweeper_01` | Street sweeper | 2.80 x 2.74 x 6.08 | 1,768 / 590 | Hopper: yellow |
| `GV_CementMixer_01` | Cement mixer | 2.73 x 3.28 x 7.21 | 1,710 / 630 | Bands on the drum: blue |
| `GV_TowFlatbed_01` | Flatbed tow truck | 2.73 x 2.64 x 7.86 | 1,570 / 496 | Cab and rails: blue |

### Neon future

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_FireTruck_Neon_01` | Fire truck, neon future | 2.40 x 3.07 x 7.89 | 1,708 / 580 | Body: red |
| `GV_Ambulance_Neon_01` | Ambulance, neon future | 2.08 x 2.46 x 5.69 | 1,498 / 478 | Body: white |
| `GV_Police_Neon_01` | Police car, neon future | 1.98 x 1.56 x 4.97 | 1,402 / 484 | Body: black |
| `GV_NoodleTruck_Neon_01` | Noodle truck, neon future | 2.71 x 3.53 x 6.09 | 1,694 / 512 | Body: orange |
| `GV_Sweeper_Neon_01` | Street sweeper, neon future | 1.88 x 2.10 x 3.67 | 1,506 / 482 | Body: lime |

## Parts

- **Fire engine, 1950s**: truck cab and frame, body that comes down before and behind the wheels, pump panel with three gauges and two ports on each side, hose in an open bed between rims, a ladder on two brackets on each side, rear step on the frame with two grab rails, a lamp on the cab.
- **School bus, 1950s**: round hood, seven windows a side, two black lines, folding door with glass leaves on the right behind the front wheel, two rear windows, stop sign folded in on the left, four red lamps over the roof's edges, an emergency door in the back.
- **Ice cream truck, 1950s**: pickup cab and frame, freezer box with a hatch on each side, bells on a bar that stands on the cab, a cone on the box.
- **Tow truck, 1950s**: bed with side boxes, a boom of two long tubes on two struts, held by the bed, a cable from the winch over its head and a hook.
- **Cement mixer**: the drum is one closed shell about a leaning axis; the front stand, two posts and the funnel hold it, the chute hangs on a bar between the rear posts, so the drum is free to turn.
- **Street sweeper**: a disc brush on an arm each side, a roller on two arms in front of the rear wheels, a nozzle and a pipe to the hopper behind it, a hose for corners over the back.

## Not done

Nothing but the wheels moves: no drum, brush, ladder, boom, hatch or door, and no lamp flashes. Nobody sits in them. Looked at in three.js from five sides; not opened in another game engine or on a phone.
