# Trains and trams for three times

What runs on rails outside a window in the 1950s, today and a neon future: a car for the elevated railway in each time, a long-distance train in each time, and a tram in each time. Scripts: `art/scripts/rails_fifties.py`, `rails_today.py` and `rails_neon.py`, all drawn with `rail_kit.py`. Catalog: `tools/catalog_rails.py`. Checks: `tests/test_rails.py`. Today's elevated car and the tracks are in `elevated.md`, the cable car in `cable-car.md`.

## What the real ones are like

Read in words only; no picture, plan or model was saved or traced.

| What | Size | From |
|---|---|---|
| Elevated car of 1950 | 48 ft long, 8 ft 8 in wide at the floor and 9 ft 4 in at the windows, 11 ft 10 in high, trucks 33 ft 8 in apart, 26 in wheels; folding doors at the quarter points, two lamps under the front windows, green with cream and a line of orange | chicago-l.org (6000 series) |
| Streetcar after the war | 46 ft 5 in long, 8 ft 4 in wide; a front door and a side door, small windows for people who stand over the large ones, 26 or 28 in wheels | wikipedia.org (PCC streetcar) |
| Diesel engine with a round nose | 50 ft 8 in long, 10 ft 7 in wide, 15 ft high, 40 in wheels; four groups of louvers between portholes | wikipedia.org (EMD F7) |
| Passenger engine of today | 71.5 ft long, 10 ft wide, 14.4 ft high, trucks 40.8 ft apart with 9.8 ft between their axles | wikipedia.org (Siemens Charger) |
| Low-floor tram | 20.13 m long, 2.46 m wide, 3.44 m high, floor at 0.35 m in the middle; three parts, three doors a side | wikipedia.org (Skoda 10 T) |
| Magnetic train | about 3.7 m wide, the magnets reach round the guideway | wikipedia.org (Transrapid) |

Coaches are 85 ft long, which is general knowledge; where doors, trucks and boxes under the floor sit is by eye. The neon future is invented: the gliding train is narrower than the real magnetic one, because it runs over the same tracks as the others.

## Rules of their own

- Front -Y (glTF +Z). The origin is on top of the rail, a tram's is on the street. Nothing of a model moves.
- The two city cars keep the sizes agreed in `elevated.md`: 15.0 m from one to the next, turning points 5.13 m from the middle, clear of the platform's edge and of the other track on the corner. Each has a cab only in front, so a train of two has them back to back.
- Cars of a train, from the middle of one to the middle of the next: 1950s engine to coach 20.9 m, coach to coach 25.9 m; today 24.1 m and 25.9 m; gliding cars 24.3 m.
- A wire over a tram's street hangs at 5.5 m. The neon tram needs none.
- Windows are flat rectangles in `curtain_dark`, as on buildings, so that a game can light them. Windshields in a sloping nose, air openings and the portholes of the engine room are black.
- Front lamps `glow_warm`, rear lamps `glow_red`. Today's engine and the gliding train's first car have both in front, because they also push: a gliding train ends with its first car turned round. Coaches have red lamps at both ends, because either end can be the last. Nothing flashes.
- No railroad, no maker, no number and no writing: lit signs are a plain bar.
- The gliding train hangs 5 cm over the rail.

## Models

Width x height x length in meters.

| Id | What | Size | Triangles |
|---|---|---|---|
| `GV_ElevatedCar_Fifties_01` | Elevated train car, 1950s | 2.92 x 3.68 x 15.00 | 1,956 |
| `GV_Streetcar_Fifties_01` | Streetcar, 1950s | 2.61 x 5.50 x 14.34 | 1,524 |
| `GV_Streamliner_Fifties_01` | Diesel engine with round nose, 1950s | 3.21 x 4.46 x 15.72 | 2,444 |
| `GV_StreamlinerCoach_Fifties_01` | Steel coach, 1950s | 3.08 x 3.98 x 25.90 | 1,536 |
| `GV_TrainEngine_01` | Passenger engine | 3.12 x 4.30 x 22.20 | 2,024 |
| `GV_TrainCoach_01` | Train coach | 3.08 x 4.08 x 25.90 | 1,744 |
| `GV_Tram_01` | Low-floor tram | 2.54 x 5.50 x 20.16 | 1,728 |
| `GV_ElevatedCar_Neon_01` | Elevated train car, neon future | 2.92 x 3.72 x 15.00 | 1,628 |
| `GV_Glider_Neon_01` | Gliding train, first car, neon future | 3.38 x 3.45 x 24.16 | 692 |
| `GV_Glider_Neon_02` | Gliding train, middle car, neon future | 3.38 x 3.45 x 24.28 | 724 |
| `GV_Tram_Neon_01` | Street tram, neon future | 2.58 x 3.14 x 13.01 | 1,548 |

## Parts

- **Elevated car, 1950s**: body bent out to the windows, rounded ends with a door between two windows, lit sign, two pairs of folding doors a side, sash windows, six ventilators, gear under the floor, two trucks, couplers.
- **Streetcar**: round ends, divided windshield, one large lamp and two small ones, two doors on the right only, 13 windows on the left with small ones over them, bumpers, two trucks under the skirts, a pole on a swivel.
- **Diesel engine**: round nose with a lamp, windshield in four panes, cab windows and doors with steps and rails, three portholes and four louvers a side, a bright grille along the top, rear door and steps, fuel tank, two exhausts, four fans, two horns, a plate in front that clears the track.
- **Steel coach**: five ribs along the lower sides, 11 wide windows a side, a door with steps at one end, boxes under the floor, folds around the way to the next car.
- **Passenger engine**: one sloping windshield, lamps white and red, cab window, a door with steps between the two front wheels, four louvered panels a side, rear door, three fans, boxes on the roof.
- **Train coach**: windows in one dark band, a wide door with steps near each end, two cooling units.
- **Low-floor tram**: three bodies with dark folds between them, a cab at each end with its own door on the right, two wide doors a side in the middle part, boxes on the roof, an arm with one elbow to the wire.
- **Elevated car, neon**: a visor in front, two pairs of doors a side with a line of light around each, two cooling units, trucks half hidden.
- **Gliding train**: a long nose with the windshield in it, small windows in a dark band, magnets in two rails under the floor; the middle car has a door near each end.
- **Neon tram**: one body with glass from hip to roof, a visor at both ends, two doors a side, no arm.

## Not done

A car without a cab for the two elevated trains, a curve in the tram, the insides, doors that open, versions for far off: at 700 to 2,444 triangles one version serves near and far.
