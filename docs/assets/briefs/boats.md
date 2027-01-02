# Boats for three times, and more that flies

What passes an office by a river or harbor, in the 1950s, today and a neon future: 13 boats. And four more vehicles for the sky of that future. Each has a far version. They are drawn with `traffic_kit.py`, `era_neon.py` and, for hulls, `boat_kit.py`.

The library already had three boats for far off (`GV_FerryFar_01`, `GV_TugFar_01`, `GV_SailboatFar_01`) and six flying vehicles (two coupes, a single-seater, a taxi, a van and a bus). These add what was missing beside them.

## Rules of their own

- The waterline is at the origin's height and nothing is under it. The front faces -Y.
- At most 2,400 triangles near and 680 far.
- The lamps every boat carries: green on its right (starboard), red on its left (port). `glow_warm` and `glow_red` are only for front and rear lamps of the neon vehicles, and for lit cabins.
- No lamp flashes. Police vehicles have a steady bar or panel.
- Windows are `glass` (1950s, today), or `screen` and the lit `glow_warm` of the junk (neon). Markings are color in the surface.
- No real line, town, maker or brand, no writing. The ambulance has a plain green plus: the red cross and the star of life are protected signs.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Steam tug of 1924, used into the 1950s | 90 ft x 19 ft 5 in | en.wikipedia.org (New York Central Tugboat 16) |
| River tour boat in Chicago | 98 ft, 299 people, closed lower deck, open upper deck, a low wheelhouse for the bridges | professionalmariner.com |
| Wooden runabout of 1948 | 17 ft x 7 ft, varnished mahogany, two rows of red benches | audrainautomuseum.org |
| River barges | hoppers 195 to 200 x 35 ft, deck barges from 120 x 30 ft | heartlandbarge.com |
| Police patrol boat | 61 x 16.5 ft, aluminium, wheelhouse | bairdmaritime.com |

The tug here is 80 ft and the tour boat 98 ft. The runabout is 21 ft, a larger one of its kind. The police boat is a small launch of 37 ft. The barges are 36 to 48 m. All other sizes are by eye, and everything of the neon future is invented.

## Models

Width x height x length in meters, height over the water.

### The 1950s

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_SteamTug_Fifties_01` | Steam tugboat, 1950s | 7.14 x 10.40 x 24.37 | 2,370 / 566 | Deckhouse: red |
| `GV_SteamFerry_Fifties_01` | Steam ferry, 1950s | 11.60 x 13.60 x 38.00 | 1,808 / 644 | Hull and roofs: green |
| `GV_Runabout_Fifties_01` | Wooden runabout, 1950s | 2.16 x 1.12 x 6.37 | 488 / 364 | Benches: red |
| `GV_SandBarge_Fifties_01` | Sand barge, 1950s | 10.00 x 5.20 x 36.00 | 524 / 352 | Hull: rust |

### Today

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_TourBoat_01` | River tour boat | 7.20 x 6.70 x 30.00 | 1,674 / 570 | Stripe and roof: teal |
| `GV_PoliceBoat_01` | Police boat | 4.08 x 5.30 x 11.48 | 950 / 531 | Stripe and roof: blue |
| `GV_WaterTaxi_01` | Water taxi | 4.18 x 2.95 x 12.40 | 940 / 464 | Hull: yellow |
| `GV_CabinCruiser_01` | Cabin cruiser | 3.64 x 4.49 x 11.90 | 776 / 476 | Stripe and keel: navy |
| `GV_ContainerBarge_01` | Container barge | 10.40 x 6.88 x 48.00 | 576 / 392 | Hull: navy |

### Neon future

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_FoilFerry_Neon_01` | Foil ferry, neon future | 5.70 x 5.53 x 21.51 | 572 / 328 | Body: white |
| `GV_Barge_Neon_01` | Crewless barge, neon future | 10.16 x 7.70 x 44.06 | 1,296 / 608 | Hull: gray |
| `GV_Junk_Neon_01` | Junk with lit sails, neon future | 6.15 x 13.12 x 21.06 | 1,404 / 600 | Sails and roof: red |
| `GV_WaterTaxi_Neon_01` | Water taxi, neon future | 3.70 x 2.32 x 7.65 | 432 / 296 | Body: yellow |

### In the air

| Id | What | Size | Triangles near / far | Paint |
|---|---|---|---|---|
| `GV_FlyingPolice_01` | Flying police car | 3.85 x 1.71 x 5.21 | 1,226 / 492 | Body: black |
| `GV_FlyingAmbulance_01` | Flying ambulance | 4.09 x 2.48 x 5.91 | 1,204 / 460 | Stripe: orange |
| `GV_FlyingLifter_01` | Flying cargo lifter | 5.29 x 3.27 x 8.89 | 1,728 / 524 | Cab: orange |
| `GV_DeliveryDrone_01` | Delivery drone | 2.91 x 1.28 x 2.71 | 884 / 256 | Shell: white |

## Parts

- **Hulls** (`boat_kit.hull`): bottom paint, sides that lean out, a deck, and a rail with an inside. The bow is at -Y.
- **Steam tug**: a long house on the deck, the wheelhouse on its front end, a funnel on a casing, a rope fender round the bow, three tires a side, two bitts with a bar behind for the tow.
- **Steam ferry**: the same at both ends: an open car lane under the cabin, a wheelhouse, a gallery. The rail runs round the whole gallery; the stairs up to it are inside the cabins. The dark wall in the middle of the lane hides that one cannot look through.
- **Runabout**: a deck in three parts round two cockpits, two benches, a split windscreen, a wheel.
- **Barges**: no engine in the 1950s and today: a tug has to go with them. The neon one has two engine pods and a mast of sensors.
- **Junk**: three sails, each a fan between lines of light, a cabin with lit windows, tables and lanterns on the deck: a restaurant.
- **Foil ferry**: two foils at the water, four legs, the body 1.5 m over it.
- **Flying vehicles**: as in `era-street.md`: pods that tip (`Pod_FL` and so on), skids. The lifter has no skids: it rests on the container it holds under a spine with four claws, and has six pods; the drone holds a parcel.

## Not done

Only the pods move: no wheel, crane, sail or propeller. Nobody is on board. No wake and no water: the game draws those. Looked at in three.js from four sides; not opened in another game engine or on a phone.
