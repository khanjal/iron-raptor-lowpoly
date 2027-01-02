# Aircraft for three times

What crosses the sky over an office in the 1950s, today and a neon future: 10 aircraft, each with a far version. They are drawn with `aircraft_kit.py`. The library had one airliner, and only for far off (`GV_AirlinerFar_01`); it stays as the airliner of today.

## Rules of their own

- They are as they fly: wheels that fold are up. The belly, the skids or the fixed wheels are at the origin's height; rotors may reach lower. The front faces -Y.
- At most 3,200 triangles near and 1,250 far. Every propeller and rotor is a part that spins (`Prop...`, `Rotor...`), in the far versions too, so that a game can turn it. The tiltrotor's pods turn up 90 degrees (`Pod_L`, `Pod_R`), and its rotors ride on them. The airship's fans tip like those of the flying cars. Pods and fans of the far versions stand still.
- The lamps of way: green on the right, red on the left, at the tips of the wings; on the tiltrotor's pods, the blimp's cabin, the helicopter's tail wings, the shuttle's fins and the airship's flat fins. No lamp flashes.
- Windows are `glass`, or `screen` and `glow_warm` in the future. Markings are color in the surface.
- No real airline, maker or brand, and no writing: the banner is plain cloth, the airship's panels are plain light. No hot air balloon: the game has its own.
- Nobody sits in them, also not in the biplane's open cockpits.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Four-engined airliner of 1953 | 34.2 m long, 38.9 m across, 9.7 m high, up to 105 seats | flugzeuginfo.net (DC-7) |
| Two-seat biplane | 24 ft 9 in long, 32 ft 1 in across, 9 ft 8 in high | planeandpilotmag.com (Stearman) |
| Towed banner | cloth about three to four times as long as high (ours is longer), on a line from a hook at the tail, a pole in front | en.wikipedia.org (Aerial advertising) |
| Early advertising blimp | 105 ft 6 in long, 31 ft 6 in thick | en.wikipedia.org (Goodyear Type AD) |
| Business jet | 17.7 m long, 14.6 m across, 4.3 m high | skybrary.aero (Learjet 45) |
| Light helicopter | 9.0 m long, rotor 10.1 m, 3.3 m high | skybrary.aero (R44) |
| Four-seat plane | 27 ft 2 in long, 36 ft 1 in across, 8 ft 11 in high | en.wikipedia.org (Cessna 172) |

These are sizes only: the shapes are our own. The blimp here is a larger one of 46 m, by eye. Everything of the neon future is invented.

## Models

Width x height x length in meters.

### The 1950s

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_PropLiner_Fifties_01` | Propeller airliner, 1950s | 36.66 x 9.70 x 33.20 | 3,127 / 1,157 | Line and tail: red |
| `GV_Biplane_Fifties_01` | Biplane, 1950s | 9.93 x 2.85 x 7.96 | 1,432 / 604 | Body: blue |
| `GV_BannerPlane_Fifties_01` | Biplane towing a banner, 1950s | 9.93 x 2.87 x 23.31 | 1,672 / 764 | Banner's edges: red |
| `GV_Blimp_Fifties_01` | Blimp, 1950s | 11.80 x 14.98 x 46.35 | 1,534 / 1,218 | Belt and fins: red |

### Today

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_BusinessJet_01` | Business jet | 14.70 x 4.02 x 17.20 | 1,819 / 926 | Belly, line and fin: blue |
| `GV_Helicopter_01` | Light helicopter | 4.97 x 3.18 x 10.64 | 1,625 / 678 | Body: red |
| `GV_SmallPlane_01` | Small high-wing plane | 11.02 x 2.77 x 8.19 | 1,420 / 670 | Stripe and fin: orange |

### Neon future

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_Airship_Neon_01` | Airship with lit panels, neon future | 24.84 x 18.30 x 62.12 | 2,434 / 836 | Hull, fins and fan tops: dark |
| `GV_Tiltrotor_Neon_01` | Tiltrotor, neon future | 15.90 x 5.24 x 14.06 | 1,520 / 666 | Wing and fin: orange |
| `GV_Shuttle_Neon_01` | Orbital shuttle, neon future | 17.09 x 4.22 x 22.86 | 1,286 / 660 | Fins: orange |

## Parts

- **Propeller airliner**: round body, bare metal below and white above, a red line with 17 square windows a side, the flight deck's windows, low wings with two engine pods each, four propellers of four blades with yellow tips, tail wings on the body, a fin, exhausts, an aerial wire.
- **Biplane**: body, engine with seven cylinders in the open, two cockpits with a padded rim and a screen, two wings with struts and crossed wires, tail, two wheels on a strut each with an axle, a tail wheel. **With the banner**: a line from the tail hook that splits in two, a pole with a weight, the cloth in three strips.
- **Blimp**: bag with a belt of color and battens at the nose, four fins, a cabin with a door, a motor pod on two struts on each side with a propeller behind, one wheel.
- **Business jet**: body, low swept wings with tips turned up, two engines on stubs at the rear, a fin with the tail wings on top, a door behind the flight deck.
- **Helicopter**: body with a glass front and doors, engine housing and mast, two-blade rotor, tail boom with fin, tail wings and a small rotor on the left, skids on bent legs with a step.
- **Small plane**: body, wing on top with a strut on each side, tail, propeller, nose wheel and two main wheels under covers.
- **Airship**: wide hull, three lit panels and a line of light a side, two raised fins and two flat ones, a deck of two rows of lit windows with a door, four fans on arms.
- **Tiltrotor**: body, wing in a housing on the roof, a pod with a three-blade rotor at each of its ends, fin with the tail wings on top.
- **Shuttle**: body dark below and light above in one skin, a flight deck, nine windows a side, swept wings with a fin at each tip, doors of the cargo bay on top, three lit engines.
