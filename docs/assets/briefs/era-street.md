# The street of other times: the 1950s and a neon future

For an office game whose view outside follows the time its office is from: cars, a bus and street furniture of the 1950s, and flying and rolling traffic, a lamp and a food stand of a neon future. The offices of the same two times are in `office-eras.md`, the traffic of today in `city-view.md`.

## Rules

- Own designs: no real make or model, no badges, and nothing taken from a film or a game. Neon signs are pictures, so there is no writing.
- Near ones at most 2,700 triangles, whose wheels, pods and lights are parts of their own; far ones (`...Far_01`) at most 500, one mesh, in which nothing moves.
- Front -Y, origin on the ground in the middle; a lamp's or a traffic light's origin is the foot of its post.
- Windows are solid panes: nothing is behind them, so these are for the street, not for getting in.
- One paintable color each, with presets.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Full-size American cars of 1957 | wheelbase 115-118 in, length 200-203.5 in | en.wikipedia.org (1957 Ford), conceptcarz.com |
| Half-ton pickup, 1955-56 | wheelbase 114 in, length 185.7 in, width 76 in | itstillruns.com, tpautorepair.net |
| 35 ft city bus of the 1940s and 50s | 96 in wide, about 113 in high | en.wikipedia.org (GM "old-look" transit bus) |

The models keep these wheelbases, widths and heights; they are 0.2 to 0.3 m longer, as the later 1950s cars with bigger bumpers and fins were. The rest is by eye, checked against the library's own cars: heights of the cars and the truck, overhangs, the bus's wheelbase, both lamps. Everything of the neon future is invented; the ground car is as large as the library's sedan, a lane (3.3 m or more) takes the flying cars with their pods, and the flying bus with its six pods is 6 m wide.

## Models

Width x height x length in meters over bumpers, mirrors and pods; triangles near / far.

| Id | What | Size | Triangles | Parts that move |
|---|---|---|---|---|
| `GV_Sedan_Fifties_01` | Sedan: two colors, tail fins with round lamps, white walls | 2.09 x 1.57 x 5.46 | 2,322 / 452 | Wheel_FL/FR/RL/RR |
| `GV_Taxi_Fifties_01` | The same sedan as a cab: checks along the doors, lamp on the roof | 2.09 x 1.70 x 5.46 | 2,580 / 480 | Wheel_FL/FR/RL/RR |
| `GV_Wagon_Fifties_01` | Station wagon: wood sides, rack, gate | 2.09 x 1.63 x 5.46 | 2,322 / 476 | Wheel_FL/FR/RL/RR |
| `GV_Pickup_Fifties_01` | Half-ton pickup: round hood, narrow bed with a wood floor between two fenders | 2.07 x 1.88 x 4.93 | 1,996 / 468 | Wheel_FL/FR/RL/RR |
| `GV_CityBus_Fifties_01` | City bus: round roof, split screen, ten windows, two doors on the right | 2.62 x 2.86 x 11.06 | 2,320 / 492 | Wheel_FL/FR/RL/RR |
| `GR_StreetLamp_Fifties_01` | Steel post, bent arm, a drop of glass | 0.50 x 7.63 x 2.20 | 468 / 140 | `Light` (lamp) |
| `GV_FlyingCar_Coupe_01` | Low two-seater: canopy, two fins, four lift pods | 3.22 x 1.38 x 4.73 | 1,224 / 384 | Pod_FL/FR/RL/RR |
| `GV_FlyingCar_Cab_01` | Tall flying taxi: tanks along the sides, lit roof sign | 3.36 x 2.10 x 4.46 | 1,392 / 488 | Pod_FL/FR/RL/RR |
| `GV_FlyingBus_01` | Flying bus: lit windows, route board, door on the right, six pods | 6.00 x 2.88 x 10.46 | 2,194 / 492 | Pod_FL/FR/ML/MR/RL/RR |
| `GV_GroundCar_Neon_01` | Low wedge, rings of light in the wheels | 1.99 x 1.29 x 4.46 | 1,234 / 324 | Wheel_FL/FR/RL/RR |
| `GR_StreetLamp_Neon_01` | A bent blade with one strip of light | 0.52 x 6.94 x 2.57 | 144 / 84 | `Light` (lamp) |
| `GR_NoodleStand_01` | Lit kitchen, counter, four stools, awning, neon bowl, lanterns | 2.72 x 3.22 x 2.47 | 1,628 / 408 | none |

Far versions of two models that were there and suit the 1950s as they are: `RS_PhoneBoothFar_01` (108 triangles) and `GR_TrafficLightFar_01` (128).

## How they work

- **Wheels** turn about x, as the other cars' do.
- **Lift pods** lie flat to hover. Each tips forward about its axle to `limit` (70 degrees, the bus's 65): about 50 to 60 looks right at speed, back to 0 to stop and land. Their undersides are lit. The far ones have their pods flat.
- **What flies stands on skids** at the origin's height, so put it in the air by raising the model.
- **Lit parts**: windows of the flying bus, lines along the sides, lamps and signs are in the palette's `glow_` colors. Only the two street lamps carry a light marker (`Light`), which a game may switch.
- **The bus's doors** are painted in the surface and do not open. The flying bus loads on its right, too.

## Not done

No seats or slots: nobody gets in or stands at the stand. Nothing else opens. Not opened in a game engine.
