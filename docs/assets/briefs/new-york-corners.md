# New York at its real corners

Eighteen buildings for real corners, so that someone who lives there can tell the corner from a window across the street. Fifteen each follow one real building in outline and size; three are our own designs for the place of a building whose owner protects its look. The owner asked for city layouts that people who live there recognise, with the right building at each spot. Scripts: `art/scripts/ny_squares.py`, `art/scripts/ny_park_midtown.py`, with the walls of `facade_kit.py` and the towers' parts of `landmark_kit.py`. Catalog: `tools/catalog_buildings.py` (`NEW_YORK_SQUARES`, `NEW_YORK_PARK`). Checks: `tests/test_city_buildings.py`. They keep the rules of `city-buildings.md`: no inside, one mesh, a pane is one rectangle in `curtain_dark`, no window on a roof, up to 3,500 triangles.

## Which building, and which way it looks

Front is +Z in the GLB; "left" is the viewer's left when looking at the front.

| Id | After | The front looks on | Width x depth x height (m) | Triangles |
|---|---|---|---|---|
| GB_SignTower_01 | One Times Square | 43rd Street (north), up the square | 18.6 x 44.5 x 127.0 | 1,058 |
| GB_GlobeTower_01 | 1501 Broadway (Paramount Building) | Broadway (east) | 62.0 x 67.0 x 139.0 | 2,529 |
| GB_AtriumHotel_01 | New York Marriott Marquis | Broadway (east) | 63.9 x 133.8 x 174.9 | 2,484 |
| GB_ProwTower_01 | 1540 Broadway | Broadway (west); the green part is on the left | 55.5 x 57.8 x 223.0 | 2,051 |
| GB_FlatironOffice_01 | own design, for the place of the Flatiron Building | 23rd Street (north), the point; Fifth Avenue is the right-hand side, Broadway the left | 28.8 x 54.8 x 86.8 | 2,520 |
| GB_MarbleClockTower_01 | Metropolitan Life tower, 1 Madison Avenue | Madison Avenue (west) | 25.5 x 28.5 x 213.0 | 2,420 |
| GB_SteppedBlock_01 | Metropolitan Life North Building, 11 Madison Avenue | Madison Avenue (west) | 60.6 x 130.6 x 141.0 | 2,022 |
| GB_WideAvenueBlock_01 | 200 Fifth Avenue | Fifth Avenue (east) | 63.6 x 63.6 x 69.7 | 2,670 |
| GB_TwinTowerFlats_01 | San Remo | Central Park West (east) | 63.0 x 48.8 x 122.0 | 3,438 |
| GB_GabledFlats_01 | The Dakota | 72nd Street (south) | 62.6 x 62.6 x 53.0 | 2,234 |
| GB_CurvedBalconyFlats_01 | 200 Central Park South | Central Park South (north); the curve, at Seventh Avenue, is on the left | 45.8 x 53.8 x 109.0 | 2,843 |
| GB_LimestoneNeedle_01 | 220 Central Park South | Central Park South (north) | 23.5 x 62.7 x 291.5 | 2,828 |
| GB_TwinGlassTowers_01 | Deutsche Bank Center, Columbus Circle | the circle (east) | 144.5 x 92.5 x 229.0 | 3,387 |
| GB_WhiteSteppedTower_01 | 120 Wall Street | South Street and the river (east) | 41.8 x 52.8 x 125.4 | 3,030 |
| GB_CountingHouses_01 | Schermerhorn Row | Fulton Street (north) | 41.6 x 15.8 x 20.6 | 1,524 |
| GB_ArtDecoGiant_01 | own design, for the place of the Empire State Building | 34th Street (north), the long side; Fifth Avenue is the left-hand end | 130.0 x 57.8 x 371.0 | 3,002 |
| GB_ArtDecoSpire_01 | own design, for the place of the Chrysler Building | Lexington Avenue (west) | 61.8 x 57.2 x 302.0 | 2,868 |
| GB_FacetedTower_01 | Bank of America Tower | 42nd Street (south) | 74.5 x 60.9 x 365.8 | 2,152 |

The box is the built model with ledges, doors and signs, so up to a metre or two more than the plan, and four with the marquee of `GB_GlobeTower_01`.

## What the real ones are like

Read in words only, mostly on each building's page on en.wikipedia.org; no picture, plan or model was saved or traced. Sizes that no page gives are marked as judged.

- **One Times Square**: a lot of 42 m whose ends are 6.1 and 18 m wide, 111 m to the roof, 127 m with the pole; the sides are covered with screens, few floors are let. The screens here are plain panels of light.
- **1501 Broadway**: 61 x 63 m, 33 floors, roof at 113 m and pinnacle at 139 m, setbacks on both sides, a clock on all four faces, a globe of 5.8 m, a theater behind.
- **New York Marriott Marquis**: 63.5 x 132 m, 175 m high, two slabs 11 m deep with beams across, a round room on the roof, a screen of 100 x 24 m along Broadway. The model's screen is on its front only.
- **1540 Broadway**: 55 x 57 m, a base of 18 m, roof at 176 to 188 m, spire at 223 m, a glass prow and a green part beside it.
- **Flatiron Building**: a triangle with sides of 53 and 58 m and a back of 26.5 m, a rounded tip about 2 m wide, 22 floors, 87 m, three shallow bays on each long side, a one-storey shop at the point.
- **Metropolitan Life tower**: 22.9 x 25.9 m, 213 m; clocks of 8.1 m on floors 25 to 27, arcades on floors 31 to 33, a steep roof, a gilt cupola.
- **Metropolitan Life North Building**: the block of 130 x 60 m, 30 floors, 137 m, many shallow steps, vaulted entrances three floors high in the corners.
- **200 Fifth Avenue**: 1909, 16 floors, a court open to the back; the frontage of 60 m and the depth are judged.
- **San Remo**: 62.3 m along the park, a base of 17 floors with setbacks at the top, two towers of ten floors with round temples and copper lanterns, 122 m; stone for three floors, pale brick above.
- **The Dakota**: about 61 m square round a court, seven floors and a steep roof, 56 m to the top (53 here), an arch of 4.9 x 6.1 m, gables two floors high at the corners and over the entrance, buff brick with brown stone.
- **200 Central Park South**: 34 floors, a base of 21 with one curved corner ringed with balconies and a plain tower set back on it. Plan judged.
- **220 Central Park South**: a tower of 16.2 x 39 m and 290 m behind a house of 18 floors with a front of 23 m, both in limestone.
- **Columbus Circle's twin towers**: 229 m each, on a base whose front follows the circle, lit glass tops of 18 m. The base is about 145 x 92 m here; the real lot is deeper.
- **120 Wall Street**: 34 floors, 122 m, a block of 16 floors and then even steps on three sides, a stone foot of five floors with red granite. Plan judged from the lot of 2,100 m2.
- **Schermerhorn Row**: brick counting houses of 1810 to 1812, four floors, steep roofs with the ridge along the street, chimneys between the houses, iron shopfronts of later years. Six houses of 6.9 m here; the real row is longer.
- **Empire State Building**: a base of 129 x 57 m, setbacks at floors 6, 21, 25, 30, 72, 81 and 85, roof at 381 m, tip at 443 m, limestone with unbroken upright strips of window.
- **Chrysler Building**: a lot of about 61 x 56 m, setbacks at floors 16, 18, 23, 28 and 31, seven arches of steel with triangular windows on each side, eagles at floor 61, 319 m.
- **Bank of America Tower**: a glass tower with slanting cuts, roofs at 288 and 258 m, spire at 366 m. The model is the tower and the eastern 74 m of its base; the rest of the block is a low part that other buildings can stand for.

Kept in the fifteen that follow a real building: outline, steps, what stands on the roof, rhythm of the windows, the one or two parts each is known by. Drawn simpler: on towers a pane stands for two to four floors. Dropped: carving, names, logos, sign text.

## What the owners protect

Found in January 2027; not legal advice. In the United States the copyright in a building does not reach pictures of one that can be seen from a public place (17 U.S.C. 120), and the older ones have none. Trademarks are another matter. What was found about them is in the table.

The owner of the game these were asked for set the rule: a building may resemble a real one, but the details it is known by are changed and nothing is an exact copy of a protected landmark. So, in January 2027, these were redrawn, in New York and among the Chicago towers of `city-buildings.md`:

| Real building | What was found | Ours, and what is different |
|---|---|---|
| Empire State Building | its owner is said to hold 42 registered trademarks, 17 for design and silhouette, and opposes others' use (gerbenlaw.com) | `GB_ArtDecoGiant_01`: 371 m instead of 443, five steps of other sizes with pinnacles, a lit top storey under a broad copper roof instead of the winged mast and aerial |
| Chrysler Building | the spire is a registered trademark, No. 1126888 (an article in the Washington University Journal of Law and Policy); left out of a large game in 2020 after talks with its owners failed (goodmans.ca) | `GB_ArtDecoSpire_01`: four square steps with upright strips of light instead of seven arches with triangular windows, no eagles, no striped corners, a short needle, 302 m |
| Flatiron Building | two companies tried to register its image in 1999 (en.wikipedia.org); a picture agency restricts it (Shutterstock's list of known restrictions) | `GB_FlatironOffice_01`: the lot gives the wedge; two floors fewer, no bays, a low parapet instead of the deep cornice, a round temple on the roof at the point, no shop in front of it |
| Willis Tower | on the same list | `GB_BundledTower_01`: nine tubes that climb round the middle one like a stair, one aerial, lower |
| former John Hancock Center | on the same list | `GB_BracedTower_01`: pointed braces instead of crosses, less taper, stockier and lower, one aerial, stepped roof house |
| Marina City | its owners' association claims rights in the image (marinacity.org) | `GB_RoundTower_01`: eight square bays with slots between them instead of sixteen round ones, eight level parking decks instead of a tall ramp, a square house instead of the drum |

Left as they are: `GB_ClockTowerOffice_01` follows the Wrigley Building, which is on that list, only freely (a plain oblong plan, other steps and floors, a lantern of our own). For the other fifteen nothing was found, which is not proof that there is nothing. Before any of this is sold, a lawyer should look at the whole list.

Nobody's lighting scheme is copied: the lit parts are plain swatches.
