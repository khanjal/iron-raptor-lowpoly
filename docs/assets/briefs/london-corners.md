# London at its real corners

Fourteen models for five views of the city: the round crossing with the signs, the bridge below the Gothic palace, the river at the old fortress, the crossing of the banks, and high over the old middle. Scripts: `art/scripts/london_river.py`, `london_city.py`, `big_wheels.py`, with the walls of `facade_kit.py` and `landmark_kit.py` (`arc_lid` is new there). They are for someone who lives there and looks out of a window: the place, the kind and the size are the real ones'. Catalog: `tools/catalog_buildings.py` (`LONDON_RIVER, LONDON_CITY`). Checks: `tests/test_city_buildings.py`. The rules of `city-buildings.md` hold: no inside, a pane is one rectangle in `curtain_dark`, no window on a roof.

A building may resemble a real one, but the details it is known by are changed and nothing is an exact copy of a protected landmark (see `new-york-corners.md`, "What the owners protect"). No name, logo, sign text or statue.

## Which building, and which way it looks

Front is +Z in the GLB; "left" is the viewer's left when looking at the front.

| Id | Stands for | The front looks on | Width x depth x height (m) | Triangles |
|---|---|---|---|---|
| GB_GothicRiverWing_01 | Palace of Westminster, the river front | the river (east); the back is alike | 61.0 x 36.4 x 37.0 | 1,728 |
| GB_GothicSquareTower_01 | Victoria Tower | the street to the west; the back is alike | 24.8 x 24.8 x 98.0 | 2,040 |
| GB_WhiteKeep_01 | White Tower | the river (south) | 38.7 x 36.0 x 38.6 | 2,861 |
| GB_CastleWall_01 | the outer wall of the same fortress | the river (south); the back is alike | 40.0 x 4.0 x 9.1 | 466 |
| GB_CastleWallTower_01 | a tower of the same wall | the river (south) | 12.2 x 12.2 x 14.7 | 632 |
| GB_RiverOffices_01 | County Hall | the river (west) | 213.0 x 41.0 x 54.0 | 3,242 |
| GB_RiverWheel_01 | London Eye | the river (east) | 118.8 x 37.2 x 134.4 | 3,918 |
| GB_ColumnDomeCathedral_01 | St Paul's Cathedral | the street to the west | 93.2 x 164.3 x 111.0 | 4,976 |
| GB_EightColumnHall_01 | Royal Exchange | the crossing (west) | 54.9 x 95.7 x 46.0 | 1,831 |
| GB_BlindWallBank_01 | Bank of England | the crossing (south) | 110.8 x 103.5 x 27.0 | 3,251 |
| GB_QuadrantCorner_01 | County Fire Office and the curved street behind it | the crossing (south) | 46.4 x 18.5 x 28.2 | 1,637 |
| GB_ColumnTheater_01 | London Pavilion | the crossing (south-west) | 41.4 x 31.9 x 22.2 | 2,069 |
| GB_SignCorner_01 | the block with the lit signs on the same crossing | the crossing (south-east) | 45.5 x 34.4 x 27.2 | 870 |
| GB_TwelveSideTower_01 | 30 St Mary Axe, in its place only | all sides are alike; the door is on four of them | 54.2 x 54.2 x 180.0 | 2,974 |

The box is the built model with steps, buttresses, legs and eaves; the origin is in the middle of the walls' plan. `GB_GothicRiverWing_01` is exactly 60 m wide between its plain ends and repeats at 60 m; its front and back are alike. Each end has half a buttress, and the pinnacle over the joint (one at the front, one at the back) reaches half a metre into the next piece. `GB_CastleWall_01` repeats at 40 m; its foot slopes out to both sides. `GB_RiverWheel_01` has its own part `Wheel_Front`, which turns about the axle 75 m up like the one in Las Vegas. `GB_QuadrantCorner_01` and the middle of `GB_RiverOffices_01` are hollow to the front. The nine flat parts of `GB_SignCorner_01` carry three rows of blank panels in the swatch `black`, used for nothing else on it: from 5.9 to 9.4 m, 9.7 to 15.6 m and 15.9 to 21.5 m up, 0.56 m in front of the wall.

## The real ones, and what was changed

Read in words only, on the buildings' pages on en.wikipedia.org in January 2027; no picture, plan or model was saved or traced. What no page gives is judged, such as the sizes of the bank, the round crossing's buildings and the county offices, which follow the city's list.

| Id | The real one | What is different here |
|---|---|---|
| GB_GothicRiverWing_01 | 1840 to 1870, Perpendicular Gothic in honey-coloured limestone, rows of pinnacles between the bays | one even piece that repeats, plain panels for the carving, a higher middle with four pointed turrets every 60 m |
| GB_GothicSquareTower_01 | 1858, 98.5 m, a square tower with a very high arch, turrets with open crowns, a flagpole | pointed slate caps on the turrets instead of crowns, no flagpole, a lower arch, plain panels for the statues |
| GB_WhiteKeep_01 | about 1100, 36 by 32 m, 27 m high, square turrets, one of them round, onion-shaped lead caps with vanes, a wooden stair to a door above the ground | pointed caps of plain lead with teeth round them, no vanes, no round chapel end |
| GB_CastleWall_01 | medieval wall with a walk on top | all plain: cross-shaped slits, sloping foot |
| GB_CastleWallTower_01 | round and half-round towers of the 1200s | round all the way, three even storeys |
| GB_RiverOffices_01 | 1922, six storeys of pale stone in a grand Edwardian manner, a middle that bends back behind columns, steep roofs | brown tile roofs in two plain blocks, thirteen single columns, a lead spire in the middle, a door in the middle of each wing |
| GB_RiverWheel_01 | 2000, 135 m high, 120 m across, 32 egg-shaped cabins, held from one side only by two legs | 24 round cabins, four legs, a thin line of cyan light, a boarding house of three floors |
| GB_ColumnDomeCathedral_01 | 1711, 158 m long, 111 m to the cross, a smooth lead dome over a ring of columns, two towers with bell-shaped tops and gilded pineapples | an egg-shaped dome with ten stone ribs, small round domes on the towers, single columns in place of pairs, gold points and no cross |
| GB_EightColumnHall_01 | 1844, a plan that widens to the back, eight columns and a gable full of figures, a clock tower at the back with a gilded grasshopper | a plain gable, a low round temple with a small dome on the clock tower, a gold point and no grasshopper |
| GB_BlindWallBank_01 | a wall without windows from about 1800 round a block rebuilt from 1925 to 1939, seven storeys high, round corner with a temple | plain square corners without the temple, pairs of single columns between blank niches, a slate roof, no figures |
| GB_QuadrantCorner_01 | 1924, pale stone, arches below, columns above, slate roof with a figure and a small dome | no figure and no dome, one even row of nine bays, one row of dormers |
| GB_ColumnTheater_01 | 1885, a front of columns with a gable and a row of figures on the roof | stone urns in place of the figures, one wide arch with glass over the doors |
| GB_SignCorner_01 | old houses with one large curved screen | a round stone corner with a plain grid of blank panels |
| GB_TwelveSideTower_01 | 2003, 180 m, a round tower that swells and ends in a glass point, dark spirals in its glass | a twelve-sided tower, widest at the street, straight ribs, no diamonds or spirals, two smaller drums and a flat roof on top |

Rights: these stand in a country where buildings may be drawn and modelled freely, and most are old. The picture agency's list named in `new-york-corners.md` restricts the big wheel and the bulging tower of 2003 as designs of living architects, so those two are own designs: a wheel on four legs with few round cabins, and a tower that narrows upwards in steps. A lawyer's look is still open.

Faked: each pane is a whole window; the Gothic palace is a repeating piece and not the real front with its differences. Dropped: every statue, coat of arms, inscription, weathervane and advertisement.

## Not done

The palace's clock tower, the bridge with two towers, terraces and the pub are there already; the other towers of the City, whose designs are protected; the fountain with the winged figure on the round crossing.
