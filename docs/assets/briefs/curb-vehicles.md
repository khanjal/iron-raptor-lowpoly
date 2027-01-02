# Parked and working vehicles for three times

What stands at the curb of a street in the 1950s, today and a neon future while the traffic passes: carts, trikes, road works, line crews, couriers and a dock for shared bikes. 13 models, each with a far version, drawn with `curb_kit.py`; the trucks come from `traffic_kit.py`.

## Rules of their own

- They stand still: on their wheels, on a stand, on skids, or with the bucket on the ground. The front faces -Y and the ground is at the origin's height.
- At most 3,300 triangles near; far 600, and 1,150 for the three trucks. Wheels and rolls of the near versions spin (`Wheel...`, `Roll_Front`, `Roll_Rear`); in the far versions they are part of the body; only the roller's rolls stay parts.
- Front lamps `glow_warm`, rear lamps `glow_red`. Beacons are amber. Nothing flashes.
- No maker, no company and no writing: panels and boxes are plain color. The hot dog cart's picture is a sausage in a bun.
- Nobody sits on them, and nobody stands in the bucket.
- The 1950s get no stand-up electric scooter, and no electric bike.
- The dock for shared bikes holds no bikes. Put `GV_CityBikeFar_01` in it: the docks are 0.75 m apart. Their locks face +Y: bikes roll in from behind, nose toward -Y.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Hot dog cart | 48 x 22.5 in, 103 in high with its umbrella, 20 in wheels and an 8 in caster | webstaurantstore.com (Eagle HDC48) |
| Grocer's tricycle of 1950 | 26 in wheels, a metal box between the front two | onlinebicyclemuseum.co.uk (Pashley CT2) |
| Tandem road roller | 178 x 68 in, 86 in high without a roof, rolls 124 in apart, 40 and 50 in across and 50 in wide | constructionrollers.tpub.com (T5G) |
| Cargo bike | 2.49 m long, wheels 1.87 m apart, 20 and 26 in; box 70 x 60 cm | r-m.de (Packster2 70) |
| Motor scooter | wheels 46.5 in apart, seat at 28.3 in, tires 80/100-10 | powersports.honda.com (Metropolitan) |
| Bucket truck, arm folded | 10 ft 3 in high, wheels 145 in apart | boomandbucket.com (Altec AT40G) |
| Small excavator | 4.75 x 1.70 x 2.47 m, tracks 300 mm wide | lectura-specs.com (Kubota U35-4) |
| Dock for shared bikes | a plate of 3.0 m with four docks, 1.8 m deep with bikes, a board 2.0 m high | bikesharetoronto.com |
| Delivery robot | 67.8 x 56.9 x 55.4 cm, 124.8 cm with its mast | dimensions.com |

These are sizes only: the shapes are our own. The telephone line truck follows the trucks with a derrick of the 1950s (worktruckonline.com), its sizes by eye. The neon future is invented.

## Models

Width x height x length in meters.

### The 1950s

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_HotDogCart_Fifties_01` | Hot dog cart, 1950s | 1.81 x 2.59 x 1.99 | 1,664 / 572 | Panels and umbrella: red |
| `GV_DeliveryTrike_Fifties_01` | Delivery tricycle, 1950s | 0.86 x 1.02 x 2.19 | 1,420 / 494 | Box and frame: green |
| `GV_RoadRoller_Fifties_01` | Road roller, 1950s | 1.80 x 2.92 x 4.43 | 1,908 / 516 | Body: yellow |
| `GV_LineTruck_Fifties_01` | Telephone line truck, 1950s | 2.29 x 2.68 x 6.95 | 2,940 / 894 | Body: green |

### Today

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_CargoBike_01` | Cargo bike | 0.67 x 1.10 x 2.52 | 1,380 / 560 | Box: teal |
| `GV_Moped_01` | Delivery moped | 0.70 x 1.26 x 1.83 | 1,292 / 444 | Body: red |
| `GV_BucketTruck_01` | Bucket truck | 2.39 x 2.84 x 7.12 | 2,652 / 942 | Boom's end and stripe: orange |
| `GV_MiniExcavator_01` | Small excavator | 1.73 x 2.43 x 4.44 | 1,804 / 592 | Body: yellow |
| `GR_BikeDock_01` | Dock for shared bikes | 3.34 x 2.76 x 0.68 | 684 / 482 | Panels: teal |

### Neon future

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_Courier_Neon_01` | Courier pod, neon future | 1.24 x 1.76 x 3.02 | 1,336 / 420 | Body: teal |
| `GV_HoverBike_Neon_01` | Hover bike, neon future | 0.80 x 1.07 x 2.42 | 964 / 584 | Body: orange |
| `GV_RepairRig_Neon_01` | Street repair rig, neon future | 2.16 x 3.09 x 6.00 | 1,988 / 952 | Body: yellow |
| `GV_DeliveryRobot_Neon_01` | Delivery robot, neon future | 0.57 x 1.26 x 0.73 | 1,312 / 406 | Body: lime |

## Parts

- **Hot dog cart**: box with a painted panel on each side, two round steam lids, a shelf on two brackets with sauce bottles and napkins, a box of buns, a handle at the back, two spoked wheels on an axle, a caster in a fork, an umbrella in two colors on a pole.
- **Delivery tricycle**: tin box with a hinged lid, two front wheels on an axle hung from it, a steering bar on its back, one bent frame tube, saddle, pedals, chain, rear wheel with a mudguard on stays.
- **Road roller**: two rolls on axles, the front one in a yoke that turns under a gooseneck, a motor under a hood with slats and an exhaust, a side plate along each side, a platform with seat, steering wheel, levers and a roof on four posts, a ladder of three steps on each side.
- **Line truck**: cab and frame, lockers with doors along both sides, a cable reel between them on an axle, a derrick of two legs that rests over the cab, a ladder on a rack on the right, coils of wire on the left locker, a step behind, an amber beacon.
- **Cargo bike**: open box with a bench, long tube under it, small front wheel in a fork, motor at the crank, saddle, handlebar on a post with a steering rod under the box to the fork, carrier with the battery, chain, mudguards, two-legged stand.
- **Delivery moped**: front shield with the lamp, floor, body with the seat, motor and exhaust, two small wheels, mirrors, a square box on the carrier, stand.
- **Bucket truck**: cab and frame, lockers, a turning post, an arm in two lengths folded back over itself with an insulated orange end, a bucket behind, feet folded up, cones on the bumper, an amber beacon.
- **Small excavator**: two tracks with wheels, a blade in front, a turning house with seat, levers and a roof on four posts, a swing post, a bent boom, stick and bucket with a ram each, two pairs of links that turn the bucket, teeth on the bucket's lip.
- **Dock for shared bikes**: a plate with docks and a board with a map, a small solar panel on top.
- **Neon courier**: a small closed van on four wheels. **Hover bike**: a lift ring before and behind, body, saddle, bar and screen, two skids. **Repair rig**: cab, bed with striped walls, a folded arm with a lamp and a claw, two drums of cable on an axle. **Delivery robot**: box on six wheels, a mast with a lamp.
