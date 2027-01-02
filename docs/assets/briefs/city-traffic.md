# City traffic: what tells London, Paris, Tokyo and Las Vegas apart in the 1950s and later

A game that looks out on these cities had their own cabs and buses for today only (`streets-abroad.md`); in the 1950s and in a neon future all of them drove the American ones. Seventeen vehicles, each near and far. Scripts: `art/scripts/cities_fifties.py`, `cities_today.py`, `cities_neon.py` with `cities_kit.py`, on top of `traffic_kit.py`. Catalog: `tools/catalog_traffic.py`. Checks: `tests/test_traffic.py`.

## What the real ones are like

Read in words only; no picture, plan or model was saved or traced.

| What | Size | From |
|---|---|---|
| London cab of 1948 to 1958 | 4.40 x 1.71 m, wheelbase 2.81; three doors, an open floor for luggage where the seat beside the driver would be | en.wikipedia.org (Austin FX3) |
| London double-decker, 1939 to 1979 | 7.92 x 2.29 x 4.40 m; half cabin, open platform at the back | en.wikipedia.org (RT-type bus) |
| Small wagon with a wooden frame | 3.79 x 1.55 x 1.54 m, wheelbase 2.18 | ultimatespecs.com (Morris Minor Traveller) |
| Paris bus | 9.5 m, 50 passengers, hood, open platform at the back | en.wikipedia.org (Renault TN), transbus.org |
| Cheap French car | 3.86 x 1.48 x 1.60 m, wheelbase 2.40; cloth roof, four doors | en.wikipedia.org (Citroën 2CV) |
| Corrugated van | 4.26 x 2.00 x 2.34 m, wheelbase 2.50; front doors hinged at the back, a flap over two half doors at the tail | en.wikipedia.org (Citroën H) |
| Small Japanese sedan, 1958 | 3.86 x 1.47 x 1.54 m, wheelbase 2.22 | nissan-global.com (Datsun 1000) |
| Three-wheeled truck | 4.33 x 1.69 x 1.92 m | kia.com (T-1500, a Japanese design) |
| Japanese bus with a hood | 7.84 to 7.92 x 2.45 x 2.84 m, wheelbase 4.30 | mikipress.com (Isuzu BX91) |

The Paris taxi (about 4.4 m, low, front-wheel drive proportions), the 1950s limousine (about 6 m) and the stretched one of today (about 8.5 m) are by eye from general knowledge. The neon future is invented.

## Rules of their own

- The rules of `street-traffic.md` hold: front -Y, one swatch for windows with people behind them (`glass`, in the future `screen`; the small rear windows of the two vans are `black`, there is cargo behind them), `glow_warm` in front, `glow_red` behind, wheels as parts, one paintable color.
- **Doors are on the side the city gets on from**: the left (+X) in London and Tokyo, the right in Paris. The double-decker's platform is open on the left and at the left half of the back; the Paris bus is entered at the middle of its back. The drivers in London sit on the right.
- Own designs: no maker, no operator's or city's emblem, no writing. Route boards, signs and plates are blank.
- At most 2,700 triangles near and 900 far.

## Models

Width x height x length in meters.

| Id | What | Size | Triangles near / far |
|---|---|---|---|
| `GV_BlackCab_Fifties_01` | Black cab, 1950s | 1.71 x 1.88 x 4.36 | 2,115 / 821 |
| `GV_DoubleDecker_Fifties_01` | Double-decker bus, 1950s | 2.29 x 4.38 x 7.88 | 2,187 / 894 |
| `GV_WoodWagon_Fifties_01` | Wooden wagon, 1950s | 1.88 x 1.48 x 4.00 | 2,148 / 634 |
| `GV_TaxiParis_Fifties_01` | Paris taxi, 1950s | 1.70 x 1.62 x 4.47 | 2,076 / 704 |
| `GV_ClothTop_Fifties_01` | Cloth-roofed small car, 1950s | 1.48 x 1.58 x 3.87 | 2,065 / 712 |
| `GV_RibbedVan_Fifties_01` | Corrugated van, 1950s | 2.35 x 2.32 x 4.33 | 2,152 / 784 |
| `GV_PlatformBus_Fifties_01` | Open-platform bus, 1950s | 2.35 x 2.86 x 9.60 | 2,061 / 692 |
| `GV_TaxiTokyo_Fifties_01` | Tokyo taxi, 1950s | 1.50 x 1.61 x 4.08 | 2,096 / 484 |
| `GV_ThreeWheelTruck_Fifties_01` | Three-wheeled truck, 1950s | 1.95 x 1.88 x 4.29 | 1,642 / 628 |
| `GV_BonnetBus_Fifties_01` | Bonnet bus, 1950s | 2.48 x 2.82 x 8.04 | 1,936 / 683 |
| `GV_Limousine_Fifties_01` | Limousine, 1950s | 2.29 x 1.59 x 6.18 | 2,054 / 456 |
| `GV_Limousine_01` | Stretch limousine | 2.27 x 1.49 x 8.74 | 1,810 / 444 |
| `GV_BlackCab_Neon_01` | Black cab, neon future | 1.92 x 1.97 x 4.72 | 1,484 / 404 |
| `GV_DoubleDecker_Neon_01` | Double-decker bus, neon future | 2.48 x 4.18 x 10.28 | 1,614 / 746 |
| `GV_GardenBus_Neon_01` | Garden bus, neon future | 2.50 x 3.39 x 9.97 | 1,968 / 856 |
| `GV_TaxiTokyo_Neon_01` | Tokyo taxi, neon future | 1.60 x 2.04 x 3.77 | 1,332 / 420 |
| `GV_KeiVan_Neon_01` | Tiny van, neon future | 1.48 x 2.17 x 3.43 | 1,502 / 454 |

## Parts

- **Old cars** (cab, Paris taxi, cloth-roofed car): a narrow hood with an upright radiator, lamps that stand free beside it on a bracket, mudguards in one sweep from the front bumper over both wheels with a running board between, on both sides.
- **Black cab, 1950s**: closed on the driver's side; on the left the floor is open from the screen to the partition, with two suitcases on it, the roof over it.
- **Double-decker, 1950s**: driver's cabin on the right over its wheel, hood and mudguard beside it on the left, lower saloon, platform with pole, stairs behind the right half of the back wall, a dark doorway into the saloon, upper deck from end to end.
- **Wooden wagon**: a frame of planks with cream panels painted into the sides; two wooden doors with windows at the back.
- **Corrugated van**: nine ribs a side, front mudguards, a flap over two doors.
- **Open-platform bus**: platform with a low wall, slim posts that carry the roof, a chain across the way in and a step.
- **Three-wheeled truck**: wheel on a fork under an arch in the nose, wooden bed with boards, baskets and crates.
- **Bonnet bus**: hood, folding door in the middle of the left side.
- **Limousines**: three windows a side in the 1950s, six today.
- **Neon**: the cab keeps its round lamps and high roof, the double-decker carries solar panels, the garden bus shrubs in a bed on its roof, the Tokyo taxi a lantern, the tiny van parcels on a rack.

## Not done

Drivers, passengers and conductors (a game draws them), doors that open, the near versions' interiors: windows are solid, as on all street vehicles here.
