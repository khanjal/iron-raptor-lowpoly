# Chicago at its real corners

Eleven buildings for five corners of the city: on the river by the Michigan Avenue bridge, State and Lake by the elevated, Michigan and Randolph over the park, the LaSalle Street canyon, and high above the river. They are for someone who lives there and looks out of a window: the place, the kind and the size are the real ones'. Scripts: `art/scripts/chicago_river.py`, `art/scripts/chicago_loop.py`, with the walls of `facade_kit.py` and `landmark_kit.py`. Catalog: `tools/catalog_buildings.py` (`CHICAGO_RIVER`, `CHICAGO_LOOP`). Checks: `tests/test_city_buildings.py`. The rules of `city-buildings.md` hold: no inside, one mesh, a pane is one rectangle in `curtain_dark`, no window on a roof (the dark bands on the slanting roof of `GB_SlantTower_01` are a plain swatch and do not light).

The owner's rule for these from the start: a building may resemble a real one, but the details it is known by are changed and nothing is an exact copy of a protected landmark (see `new-york-corners.md`, "What the owners protect"). No name, logo, sign text or statue.

## Which building, and which way it looks

Front is +Z in the GLB; "left" is the viewer's left when looking at the front.

| Id | Stands for | The front looks on | Width x depth x height (m) | Triangles |
|---|---|---|---|---|
| GB_BoardTower_01 | Chicago Board of Trade | Jackson Boulevard (north), closing LaSalle Street | 53.5 x 60.7 x 184.0 | 2,712 |
| GB_WhiteOfficeWing_01 | Wrigley Building, the north half | the south half (south); the bridges come out of the front | 47.2 x 54.3 x 85.1 | 3,434 |
| GB_ButtressTower_01 | Tribune Tower | Michigan Avenue (west) | 31.1 x 42.3 x 140.2 | 1,974 |
| GB_TurretTower_01 | 35 East Wacker | Wacker Drive and the river (north) | 43.4 x 51.4 x 159.0 | 3,440 |
| GB_GreenGoldTower_01 | Carbide and Carbon Building | Michigan Avenue (east) | 35.7 x 30.9 x 153.3 | 1,932 |
| GB_RedCourtBlock_01 | Rookery Building | LaSalle Street (west) | 54.5 x 52.6 x 55.8 | 4,970 |
| GB_ColumnBank_01 | banks of the street in general, such as the Continental Illinois and the Federal Reserve | LaSalle Street; used on both sides | 53.0 x 52.9 x 78.0 | 2,346 |
| GB_GrandStore_01 | Marshall Field's (now Macy's) on State Street, half of its block | State Street (west); the clock hangs over the left-hand corner, at Randolph Street | 55.4 x 57.4 x 52.2 | 3,034 |
| GB_SlantTower_01 | 150 North Michigan (Crain Communications Building) | Michigan Avenue and the park (east) | 42.8 x 42.9 x 176.8 | 1,383 |
| GB_ChevronTower_01 | Two Prudential Plaza | the park (south) | 42.4 x 42.8 x 303.0 | 926 |
| GB_WhiteShaft_01 | Aon Center | Randolph Street (south) | 59.5 x 59.8 x 338.5 | 1,078 |

The box is the built model with ledges, columns, steps and clock. The origin is in the middle of the walls' plan: `GB_WhiteOfficeWing_01` is 45 x 35 m and its two bridges reach 18 m further in front, and are meant to end at a neighbour (on their own they end in the air); `GB_GrandStore_01` is 50 x 52 m and its clock hangs 3.7 m out to the front and the left. `GB_ClockTowerOffice_01` can stand 18 m in front of the wing as its taller half: each bridge then covers one window in the middle of its back.

## The real ones, and what was changed

Read in words only, on each building's page on en.wikipedia.org in January 2027; no picture, plan or model was saved or traced. Plans that no page gives (35 East Wacker, Carbide and Carbon, the Tribune Tower, the park's towers), the store and the banks are judged.

| Id | The real one | What is different here |
|---|---|---|
| GB_BoardTower_01 | 53 m wide on a lot 73 m deep, 184 m, limestone, copper pyramid, a clock of 4 m, a trading room six floors high, a statue on top | the clock stands on a stone of its own over the notch, the roof is cut off under a small lantern, three arched windows, no statue, bulls or figures |
| GB_WhiteOfficeWing_01 | 21 floors, white tiles; walkways to the south half at the ground, the third floor and the fourteenth | an oblong plan, a pavilion on the roof, two plain closed bridges |
| GB_ButtressTower_01 | 36 floors, 141 m to the roof, a top after a Gothic tower in France, buttresses round it | a closed lantern with one big window a side under a low slate roof, where the real crown is open and flat; no carving, no stones in the walls |
| GB_TurretTower_01 | 40 floors, 159 m, a body of 23 floors, open turrets on its four corners, a tower of 18 more that turns round and ends in a dome | pointed copper caps on the turrets, a ring of columns under a copper dome, a tower with cut corners |
| GB_GreenGoldTower_01 | 37 floors, 153 m, black granite, dark green tiles with gold, a gilded cap | even steps on all four sides and a cap of three square steps, where the real one is narrow with a tall pointed top |
| GB_RedCourtBlock_01 | 12 floors, 55 m, two floors of rough granite with red granite columns, brick above, an open court with a glass roof low down | turrets with pointed caps, two rows of arches right round, plain brick instead of carving, no birds |
| GB_ColumnBank_01 | stone blocks of about 75 m with a few tall columns at the door | not one real bank: six round columns on steps, three bronze doors |
| GB_GrandStore_01 | 12 floors, granite, wide windows, columns at the door and round the top, a green clock of several tons on the corner | a dark clock under a gilded roof instead of the green one, eight floors and a colonnade, half the block |
| GB_SlantTower_01 | 39 floors, 177 m, a slanting cut top, two halves with a slit between them | one body with a prow to the park instead of two halves with a slit, so that the cut comes out as a diamond; no lit words |
| GB_ChevronTower_01 | 64 floors, 303 m, stacked chevrons on the north and south sides, a pyramid turned by 45 degrees, a spire of 24 m | one gable a step instead of stacked chevrons, an eight-sided spire instead of the turned pyramid |
| GB_WhiteShaft_01 | 346 m, a plain white shaft with narrow upright stripes | cut corners, a dark band under the roof, 334 m to the roof |

Rights: the picture agency's list named in `new-york-corners.md` has the Board of Trade and the Wrigley Building of these. The Tribune's sign is claimed by the newspaper; there is none here. The store's corner clock may be a mark of its owner; that was not looked up. Nothing was found for the others, which is not proof that there is nothing. A lawyer's look is still open.

Faked: on the towers a pane stands for one to eight floors. Dropped: carving, names, lit words, everything behind the glass.

## Not done

The newest glass towers of the city, whose designs are protected by copyright (in the United States for buildings designed after 1 December 1990); the bridge houses and river walls, which the game makes itself.
