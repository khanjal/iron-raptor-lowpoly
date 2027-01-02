# Street traffic: more kinds of vehicles for three times

The street outside an office game repeated four to six kinds of vehicles in each time, and it showed. 28 more: nine for the 1950s, nine for today, ten for a neon future, each with a far version. The older ones are in `city-view.md`, `era-street.md` and `road-vehicles.md`.

## Rules

- Own designs: no real make or model, no badges, no writing. What tells them apart is the outline, seen from the side and from above: length, where the roof starts and ends, what is on or behind it.
- Near ones at most 2,200 triangles, with wheels (or lift pods) as parts that turn; far ones (`...Far_01`) at most 640, one mesh.
- Front -Y, origin on the ground in the middle.
- **Windows are solid panes in one swatch that nothing else on the model has** (`glass`, in the future `screen`), from the belt line up, so a game can draw a room with people behind them. The panel van's small rear windows are black for that reason: there is cargo behind them. Front lamps are `glow_warm`, rear lamps `glow_red`.
- One paintable color each, with presets.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Compact hatchback | 4.43 x 1.86 x 1.485 m, wheelbase 2.82 | carsized.com |
| Minivan | 5.17 x 1.99 x 1.74 m, wheelbase 3.06 | carsized.com |
| Full-size pickup, crew cab, short bed | 231.9 x 81.2 x 75.5 in, wheelbase 147.4 | iseecars.com |
| Garbage truck body, rear loader | 96 in wide, 94 in above the frame, 189 to 269 in long | heil.com, brochure |
| American sedan of 1949 | wheelbase 111-119 in, length 185-194 in, height 64-66 in | en.wikipedia.org (1949 Plymouth) |
| Motor scooter of 1955 | 1.70 x 0.70 x 1.05 m, wheelbase 1.18, tires 3.5 x 10 in | motorcyclespecs.co.za |

All other sizes are by eye, next to these and to the cars the library had. Everything of the neon future is invented.

## Models

Width x height x length in meters over bumpers, mirrors and pods.

### The 1950s

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_Hardtop_Fifties_01` | Hardtop, 1950s | 2.23 x 1.50 x 5.47 | 1,898 / 396 | Body: `pink` |
| `GV_Convertible_Fifties_01` | Convertible, 1950s | 2.00 x 1.42 x 5.47 | 2,048 / 480 | Body: `cloth_red` |
| `GV_RoundSedan_Fifties_01` | Round-backed sedan, 1940s | 2.11 x 1.64 x 5.17 | 1,914 / 440 | Body: `roof_green` |
| `GV_SmallCar_Fifties_01` | Small car, 1950s | 1.73 x 1.36 x 3.46 | 1,756 / 384 | Body: `siding_blue` |
| `GV_PanelVan_Fifties_01` | Panel van, 1950s | 2.21 x 1.96 x 5.24 | 1,888 / 424 | Body: `barn_red` |
| `GV_MilkTruck_Fifties_01` | Milk truck, 1950s | 2.21 x 2.47 x 5.05 | 2,024 / 556 | Body: `trailer_teal` |
| `GV_BoxTruck_Fifties_01` | Moving truck, 1950s | 2.29 x 3.02 x 7.54 | 1,706 / 424 | Cab and stripe: `roof_green` |
| `GV_StakeTruck_Fifties_01` | Stake-bed truck, 1950s | 2.29 x 2.15 x 6.80 | 1,910 / 620 | Cab: `cloth_red` |
| `GV_MotorScooter_Fifties_01` | Motor scooter, 1950s | 0.71 x 1.02 x 1.75 | 1,244 / 432 | Body: `tile_green` |

### Today

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_Hatchback_01` | Hatchback | 2.11 x 1.48 x 4.51 | 1,484 / 420 | Body: `label_red` |
| `GV_CityCar_01` | City car | 1.93 x 1.51 x 3.71 | 1,424 / 420 | Body: `banana_yellow` |
| `GV_StationWagon_01` | Station wagon | 2.13 x 1.49 x 4.95 | 1,546 / 448 | Body: `fabric_blue` |
| `GV_Coupe_01` | Coupe | 2.15 x 1.32 x 4.65 | 1,448 / 424 | Body: `siding_grey` |
| `GV_SUV_01` | SUV | 2.25 x 1.80 x 5.11 | 1,588 / 432 | Body: `office_grey` |
| `GV_Minivan_01` | Minivan | 2.25 x 1.74 x 5.25 | 1,520 / 416 | Body: `stucco` |
| `GV_CrewPickup_01` | Crew cab pickup | 2.33 x 1.92 x 6.23 | 1,702 / 440 | Body: `truck_blue` |
| `GV_ParcelVan_01` | Parcel van | 2.63 x 2.91 x 7.31 | 1,484 / 412 | Lower body and stripe: `truck_blue` |
| `GV_GarbageTruck_01` | Garbage truck | 2.81 x 3.30 x 8.71 | 1,660 / 436 | Body behind the cab: `tractor_green` |

### Neon future

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_Bubble_Neon_01` | Bubble car, neon future | 1.62 x 1.62 x 2.83 | 1,112 / 336 | Body: `alien_green` |
| `GV_Taxi_Neon_01` | Ground taxi, neon future | 1.90 x 1.86 x 4.49 | 1,570 / 502 | Body: `paint_yellow` |
| `GV_Racer_Neon_01` | Racer, neon future | 2.00 x 1.20 x 4.66 | 1,208 / 376 | Body: `label_red` |
| `GV_Crawler_Neon_01` | Off-roader, neon future | 2.10 x 2.10 x 5.00 | 1,316 / 404 | Body: `stucco` |
| `GV_Pickup_Neon_01` | Pickup, neon future | 2.00 x 1.78 x 5.33 | 1,294 / 412 | Body: `trailer_teal` |
| `GV_Van_Neon_01` | Delivery van, neon future | 2.00 x 2.30 x 5.35 | 1,192 / 344 | Body: `label_blue` |
| `GV_Bus_Neon_01` | Ground bus, neon future | 2.50 x 3.08 x 11.69 | 1,505 / 479 | Body: `office_grey` |
| `GV_Truck_Neon_01` | Hauler, neon future | 2.37 x 3.00 x 7.64 | 1,276 / 388 | Cab: `alien_violet` |
| `GV_FlyingVan_01` | Flying van | 3.81 x 2.16 x 5.31 | 1,092 / 348 | Body: `basket_orange` |
| `GV_FlyingCar_Solo_01` | Flying car, single seat | 3.09 x 1.56 x 3.98 | 1,116 / 328 | Body: `alien_violet` |

## How they are made

`traffic_kit.py` draws a vehicle from a `Plan`: rows of the body from front to back, the roof line, wheels, lamps and trim. A new kind is one plan of about ten lines and what only it has. The parts come from `era_shapes.py`.

- **Parts**: the cabin stands in the body, lamps, grille and bumpers are sunk into its ends, wheels turn on an axle through a dark box that closes the arches. Trucks have a frame under the load that the cab and the rear axle hang on.
- **The convertible** is open: two benches, a dash, a wheel, the folded top. Its slots `Seat_1` (driver, on the left) to `Seat_4` are where hips go.
- **The motor scooter** has the slots `Seat_1`, `Hand_L/R` and `Foot_L/R` of a rider. Its front wheel does not steer.
- **Lift pods** of the two flying ones tip forward by up to 70 degrees, as in `era-street.md`.

## Not done

No doors, hoods or tailgates open. Nobody gets in, apart from the open car's seats. Not opened in a game engine.

The convertible's screen is a thin slab of glass in the open air with real benches behind it: a game that draws a room behind each pane has to treat it as plain clear glass and seat people on the benches.
