# Farm, dock and boat-ramp vehicles for three times

What works in a field, on a quay or stands at a lake in the 1950s, today and a neon future. Scripts: `art/scripts/work_fifties.py`, `work_today.py` and `work_neon.py`, all drawn with `work_kit.py`. Catalog: `tools/catalog_work.py`. Checks: `tests/test_work.py`. Today's tractor is the older `GV_Tractor_01`, the cranes of a harbor are in other briefs.

## What the real ones are like

Read in words only; no picture, plan or model was saved or traced.

| What | Size | From |
|---|---|---|
| Row-crop tractor around 1950 | 3.37 m long, 2.13 m wide, 1.98 m high, 2.24 m between the axles, front tires 6.00-16 close together, rear 11-38 | tractordata.com (Farmall M) |
| Harvester with an open platform | 7.4 m long, 3.95 m wide, a cut of 3.6 m, tires 13.00-26 in front and 6.00-16 behind | koneviesti.fi (Massey-Harris 27) |
| Harvester of today | 9.05 m long without its head, 4.4 m over the tires, 3.96 m high to the cab | ritchiespecs.com (New Holland CX8070) |
| Reach stacker | body 8.66 m, 6.5 m between the axles, 4.2 m wide, cab 3.72 m high, boom 4.7 m, tires 18.00-25, four in front and two behind | hyster.com (RS45 technical guide) |
| Boat of 17 ft on a trailer | trailer 19 ft 5 in long | directboats.com |
| Driverless container carrier | carries 20, 40 and 45 ft containers, 70 t | konecranes.com; its length of about 15 m is general knowledge |

Containers are 6.06 or 12.19 m long, 2.44 m wide and 2.59 m high (general knowledge). The forklift, the wagons and the bales are by eye from common sizes: round bales of 1.2 m, square ones of 1.2 x 0.8 x 0.42 m. The neon future is invented.

## Rules of their own

- Front -Y (glTF +Z), origin on the ground. Nothing of a model moves by itself; each wheel is one closed shape, the same on both sides, so that a game can find and turn it (Next Cube Over does, by shape); there are no wheel parts in the files.
- Tall tires have lugs in a V. The tall wheels are up to 1.92 m across: a game that looks for wheels by size must allow that.
- Only the cabs of today's harvester and reach stacker have `glass`. A boat's windshield is `clear_white`, so that a game that seats people behind `glass` leaves it alone.
- Front lamps `glow_warm`, rear lamps `glow_red`. What is pulled has no lamps in front; the wooden wagon has none. Nothing flashes, no sirens.
- No maker, number or writing.
- Trailers and wagons have their coupler at the front end, 0.42 to 0.62 m over the ground, and stand on a small wheel or foot there; only the hay wagon's drawbar, 0.46 m up, needs a tractor or something else to lie on. A game that hitches one to a car may leave that on the ground.

## Models

Width x height x length in meters.

| Id | What | Size | Triangles |
|---|---|---|---|
| `GV_Tractor_Fifties_01` | Tractor, 1950s | 2.04 x 2.02 x 3.38 | 2,986 |
| `GV_HayWagon_Fifties_01` | Hay wagon, 1950s | 2.55 x 3.15 x 6.77 | 2,160 |
| `GV_Combine_Fifties_01` | Harvester, 1950s | 3.76 x 3.51 x 8.23 | 4,096 |
| `GV_Forklift_Fifties_01` | Forklift, 1950s | 1.06 x 2.10 x 3.12 | 2,092 |
| `GV_BoatTrailer_Fifties_01` | Boat on a trailer, 1950s | 2.16 x 1.71 x 5.93 | 1,952 |
| `GV_BaleWagon_01` | Wagon of round bales | 2.48 x 3.13 x 7.81 | 4,324 |
| `GV_Combine_01` | Harvester | 7.80 x 3.92 x 11.16 | 4,668 |
| `GV_ReachStacker_01` | Container handler | 6.08 x 4.92 x 10.88 | 3,748 |
| `GV_BoatTrailer_01` | Boat on a trailer | 2.29 x 2.68 x 6.62 | 2,506 |
| `GV_FieldRobot_Neon_01` | Field robot, neon future | 3.80 x 1.98 x 4.84 | 3,140 |
| `GV_Harvester_Neon_01` | Harvester, neon future | 8.80 x 3.22 x 9.05 | 3,624 |
| `GV_ContainerCarrier_Neon_01` | Container carrier, neon future | 3.06 x 3.85 x 14.98 | 4,464 |
| `GV_BoatTrailer_Neon_01` | Boat on a hovering trailer, neon future | 3.04 x 1.64 x 5.98 | 1,974 |

## Parts

- **Tractor, 1950s**: long hood with a grille, four exhaust stubs a side, upright exhaust, air intake, two front wheels on one post, tall rear wheels under mudguards that stand on two rods each, pan seat with a back, steering wheel on a long column, a footrest a side, lever, drawbar, two lamps, one rear lamp.
- **Hay wagon**: eight planks on five beams, two long beams, four wheels, reach pole and drawbar, a rack at the back, 51 square bales in five layers, every second layer turned so that it bridges the joints below.
- **Harvester, 1950s**: tin body with three panels a side, belt wheels and belts on the left, platform with rail, seat, wheel, levers and umbrella, ladder on the left, grain tank with grain in it, motor under a cover on top, unloading pipe on the right, feeder, head with knife, auger and a reel of six wooden bats.
- **Forklift**: round-shouldered body, seat and wheel in the open, mast of two rails with a ram and two chains, forks in a pallet with three crates.
- **Boat, 1950s**: hull with a keel, white deck and fins, two benches, a windshield in two panes, outboard motor tilted up; trailer with one axle, padded beds, winch post and a small front wheel.
- **Wagon of round bales**: steel deck on two beams, two axles close together, a rail at both ends, eight bales below and six above.
- **Harvester**: body in two levels with one flap a side, cab over the head with a ladder on the left, two mirrors, four lamps and two amber ones on the roof, tank with grain, unloading pipe folded back along the left side, two rams under the feeder, head of 7.6 m with its reel, straw chopper.
- **Container handler**: frame with a counterweight, tower behind, boom over the cab with an inner part, two rams that raise it, frame with four locks on the container's upper corners, decks with rails, ladders, tank and battery boxes.
- **Boat of today**: wheel stand with a windshield under a roof on four poles, seat, rail round the bow, outboard; trailer with two axles.
- **Field robot**: four equal wheels, battery body, a drum that sees all round, a sowing machine for eight rows on three links.
- **Harvester, neon**: four tracks, no cab, two of those drums, tank, unloading pipe, head of 8.6 m with a line of light along its back wall.
- **Container carrier**: the same at both ends apart from the color of its lamps, eight wheels under the edge of its deck, four drums, four orange plates under the corners, a 40 ft container.
- **Boat, neon**: closed bow and stern decks, four seats, two water jets, a line of light; trailer with four lift pads and a foot at the front.

## Not done

Reels, forks and booms that move, people on them, containers and bales as separate loads, versions for far off: at 1,952 to 4,668 triangles they are meant one or a few at a time.
