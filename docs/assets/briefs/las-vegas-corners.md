# Las Vegas at its real corners

Twelve buildings for four views of the city: the Strip over the fountain lake, the Strip between its four themed hotels, the old street downtown, and high above it all. Scripts: `art/scripts/vegas_strip.py`, `vegas_downtown.py` and `big_wheels.py`, with the walls of `facade_kit.py` and `landmark_kit.py`. They are for someone who lives there and looks out of a window: the place, the kind and the size are the real ones'. Catalog: `tools/catalog_buildings.py` (`VEGAS_STRIP, VEGAS_DOWNTOWN`). Checks: `tests/test_city_buildings.py`. The rules of `city-buildings.md` hold: no inside, a pane is one rectangle in `curtain_dark`, no window on a roof.

A building may resemble a real one, but the details it is known by are changed and nothing is an exact copy of a protected landmark (see `new-york-corners.md`, "What the owners protect"). No name, logo, sign text or statue.

## Which building, and which way it looks

Front is +Z in the GLB; "left" is the viewer's left when looking at the front.

| Id | Stands for | The front looks on | Width x depth x height (m) | Triangles |
|---|---|---|---|---|
| GB_LakeHotel_01 | Bellagio | the lake and the Strip (east) | 246.8 x 64.6 x 150.0 | 4,566 |
| GB_RomanHotel_01 | Caesars Palace, one tower | the Strip (east) | 61.0 x 47.9 x 90.4 | 2,756 |
| GB_CastleHotel_01 | Excalibur | the corner of the Strip and Tropicana Avenue (north-east) | 113.0 x 79.2 x 80.0 | 4,742 |
| GB_SkylineHotel_01 | New York-New York | the Strip (east) | 110.5 x 58.8 x 158.0 | 4,926 |
| GB_EmeraldHotel_01 | MGM Grand | the Strip (west) | 148.5 x 91.3 x 92.3 | 2,400 |
| GB_BlackPyramid_01 | Luxor | the Strip (east) | 181.0 x 188.1 x 94.4 | 342 |
| GB_PodTower_01 | The Strat | any side; the door is on the front | 44.9 x 42.9 x 350.0 | 924 |
| GB_DesertWheel_01 | High Roller | the Strip (west); works from both sides | 158.5 x 39.8 x 166.2 | 4,366 |
| GB_GoldRushCasino_01 | an old casino of the street, no particular one | Fremont Street | 30.1 x 25.0 x 15.6 | 1,262 |
| GB_RedTubeCasino_01 | an old casino of the street, no particular one | Fremont Street | 30.1 x 25.0 x 20.0 | 918 |
| GB_SunburstCasino_01 | an old casino of the street, no particular one | Fremont Street | 30.1 x 25.0 x 17.6 | 850 |
| GB_DowntownHotel_01 | a downtown casino hotel of the 1970s, no particular one | Fremont Street | 41.0 x 21.7 x 83.0 | 2,230 |

The box is the built model with steps, canopies and columns; the origin is in the middle of the walls' plan. `GB_LakeHotel_01` has its wings coming forward: the hollow side is the front. `GB_DesertWheel_01` has one moving part, `Wheel_Front`, which turns about the axle from front to back at 87 m (`art/data/interactions.json`); its cabins are round drums that look the same any way up, so nothing has to keep them level. The real wheel takes half an hour for a turn.

## The real ones, and what was changed

Read in words only, on the buildings' pages on en.wikipedia.org in January 2027; no picture, plan or model was saved or traced. The heights in metres of most hotels and all plans are judged from the number of floors and the city's list.

| Id | The real one | What is different here |
|---|---|---|
| GB_LakeHotel_01 | 1998, 36 floors, cream, three wings in a bend, a small domed top, a lake in front | red tile roof, three pavilions with copper domes, one long arcade instead of separate villas |
| GB_RomanHotel_01 | 1966 and later, six towers of 14 to 26 floors, columns and pediments on the tops | one tower with one wide pediment on a full row of columns on both faces, a temple porch of eight columns at its own door |
| GB_CastleHotel_01 | 1990, 28 floors, four blocks of rooms round a court, many slim towers with coloured roofs | three blocks, a sand-coloured gate wall, roofs in blue, slate and pale green on eight-sided towers, no bridge and no figures |
| GB_SkylineHotel_01 | 1997, 161 m, 47 floors, small copies of known New York towers pushed together | nine made-up towers, none after a known one, no statue, no roller coaster |
| GB_EmeraldHotel_01 | 1993, 30 floors, green glass, a plan like a cross | white corners and edges without gold, a canopy with lamps; no lion |
| GB_BlackPyramid_01 | 1993, 109 m, 30 floors, one smooth pyramid of black glass with a light beam from its tip | three steps with gold seams between them, a flat top without a light, lit edges, a plain hall instead of a sphinx |
| GB_PodTower_01 | 1996, 350 m, three legs that meet at 80 m, a pod of 12 floors with a wider top, a needle | a straight glass drum between two saucers, rings on the shaft, a striped needle |
| GB_DesertWheel_01 | 2014, 168 m, 158.5 m across, 28 round cabins, cables to a hub | round drums as cabins, two thin rims, four straight legs with ties, a violet line of light |
| GB_GoldRushCasino_01 | low halls with curved canopies full of bulbs | made up |
| GB_RedTubeCasino_01 | fronts of neon tubes with an upright sign | made up |
| GB_SunburstCasino_01 | fronts with fans and suns of light | made up |
| GB_DowntownHotel_01 | narrow towers with small windows over a casino | made up |

Rights: hotels of this city are on the picture agency's list named in `new-york-corners.md`, and their names and signs are marks of their owners; there are none here. A pyramid hotel, a castle hotel and a skyline hotel are ideas; what is built here differs in the parts named above. The skyline hotel was sued over by the stock exchange for its front, so there is no such front here, and none of its towers copies a known one. A lawyer's look is still open.

Faked: on the hotels a pane stands for one or two floors and for two or three rooms. The words CASINO, SLOTS and HOTEL are plain letters. The pyramid's rows of glass are a plain swatch and do not light, since they lie on a slope.

## Not done

The fountains, the light roof over the old street, the bridges over the Strip and the half-size iron tower's feet, which the game makes itself; the newest glass resorts.
