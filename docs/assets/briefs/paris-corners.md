# Paris at its real corners

Ten buildings for five views of the city: the square before the opera, the round square with the arch, the left bank by the old bridge looking to the island, the terrace across the river from the iron tower, and high over the left bank. Scripts: `art/scripts/paris_grand.py`, `paris_river.py`, with the walls of `facade_kit.py` and `landmark_kit.py` (`drum`, `dome`, `dome_ribs`, `mansard` and `arch_wall` are new there). They are for someone who lives there and looks out of a window: the place, the kind and the size are the real ones'. Catalog: `tools/catalog_buildings.py` (`PARIS_GRAND, PARIS_RIVER`). Checks: `tests/test_city_buildings.py`. The rules of `city-buildings.md` hold: no inside, a pane is one rectangle in `curtain_dark`, no window on a roof.

A building may resemble a real one, but the details it is known by are changed and nothing is an exact copy of a protected landmark (see `new-york-corners.md`, "What the owners protect"). No name, logo, sign text or statue.

## Which building, and which way it looks

Front is +Z in the GLB; "left" is the viewer's left when looking at the front.

| Id | Stands for | The front looks on | Width x depth x height (m) | Triangles |
|---|---|---|---|---|
| GB_OperaPalace_01 | Palais Garnier | Place de l'Opéra (south) | 72.4 x 156.1 x 55.9 | 3,398 |
| GB_TriumphArch_01 | Arc de Triomphe | the Champs-Élysées (east); the back is alike | 48.4 x 25.8 x 49.5 | 796 |
| GB_TwinTowerCathedral_01 | Notre-Dame | the square before it (west) | 50.2 x 128.5 x 96.0 | 2,501 |
| GB_GoldRibChurch_01 | the dome church of Les Invalides | the avenue to the south | 54.6 x 58.1 x 107.0 | 2,084 |
| GB_HillBasilica_01 | Sacré-Cœur | the stairs and the city (south) | 37.8 x 87.3 x 84.0 | 2,567 |
| GB_IslandPalace_01 | Conciergerie | the quay and the river (north) | 118.5 x 39.8 x 43.0 | 1,477 |
| GB_SpireChapel_01 | Sainte-Chapelle | the court (west) | 16.8 x 34.0 x 75.0 | 787 |
| GB_PalaceWing_01 | the river wing of the Louvre, a quarter of it | the quay and the river (south); the back is alike | 182.2 x 21.2 x 32.0 | 2,210 |
| GB_GlassStore_01 | La Samaritaine and the department stores behind the opera | the street; all four sides are alike | 64.5 x 54.5 x 34.8 | 3,380 |
| GB_CurvedWing_01 | Palais de Chaillot, one wing | the gardens and the river (south-east) | 95.7 x 30.3 x 25.9 | 1,462 |

The box is the built model with steps, buttresses and eaves; the origin is in the middle of the walls' plan. The openings of `GB_TriumphArch_01` go through to front and back (the large one) and from side to side (the two low ones), so cars or walkers can pass. `GB_CurvedWing_01` is hollow to the front. Stained glass is the swatch `book_blue` and does not light.

## The real ones, and what was changed

Read in words only, on the buildings' pages on en.wikipedia.org in January 2027; no picture, plan or model was saved or traced. What no page gives is judged, such as the sizes of the island's palace and chapel, the palace wing, the store and the curved wing, which follow the city's list.

| Id | The real one | What is different here |
|---|---|---|
| GB_OperaPalace_01 | 1875, 155 m long, 70 m wide, 56 m to the top of the stage house, a loggia of columns in pairs, gilded figures on both ends, a wide copper dome | single white columns, small copper domes with gold tips on both ends instead of figures, gold plates in the attic, gold ribs on the dome |
| GB_TriumphArch_01 | 1836, 50 m high, 45 m wide, 22 m deep, an arch of 29 m, large reliefs on the four piers, names of battles | plain sunk panels in place of the reliefs, a row of small blind arches in place of the frieze, no names |
| GB_TwinTowerCathedral_01 | 1163 to 1345, 128 m long, 48 m wide, towers of 69 m with flat tops, round window of 9.6 m, struts round the choir | low slate roofs and four pinnacles on the towers, a wheel of twelve spokes in the round window, a plain needle of a spire, no gallery of kings |
| GB_GoldRibChurch_01 | 1706, a square plan, 107 m, two rows of columns, a dome with gilded trophies all over it | a dark slate dome with eight plain gold ribs, no trophies, a square lantern replaced by a round one |
| GB_HillBasilica_01 | 1914, 85 m long, 35 m wide, 83 m, white travertine, one egg-shaped dome and four small ones, a bell tower of 84 m, riders of bronze over the porch | ribs on the large dome, straight drums with slits under all five, a bell tower with a pointed cap, no riders |
| GB_IslandPalace_01 | round towers with slate cones in a row, a square tower with a large gilded clock on a blue ground, steep slate roofs | a plain lit clock with no blue or gold round it, three round towers, a small spire on the clock tower |
| GB_SpireChapel_01 | 1248, a tall chapel that is almost all coloured glass, a 75 m spire | eight-sided pinnacles on the front, plain blue glass, a smooth slate spire without angels |
| GB_PalaceWing_01 | a palace front of several hundred metres with taller pavilions under high slate roofs | a middle pavilion with a gable and a door, gold edges on three flat-topped roofs, flat piers instead of carved ones |
| GB_GlassStore_01 | from 1870 and 1905 on, iron and glass fronts with tile panels in yellow, white and green, glass domes on the corners | green posts with plain yellow bands, four equal round corners with ribbed domes, no lettering |
| GB_CurvedWing_01 | 1937, two wings in a wide arc, tall windows between flat piers, gilded figures on the terrace and words on the walls | one wing with a plain block at each end, no words, no figures |

Rights: most of these are centuries old. The picture agency's list named in `new-york-corners.md` restricts the Louvre and the white basilica, and the architects of the curved wing died less than seventy years ago, so its design may still be protected in France, where there is no general freedom to show buildings; what is built here is a plain wing of that kind. A lawyer's look is still open.

Faked: each pane is a whole window, not its leaves; the palace wing is a quarter as long as the real front. Dropped: every statue, relief, inscription and coat of arms.

## Not done

The iron tower, apartment blocks and metro entrance are there already; the bridges, the river walls and the gardens, which the game makes itself; the glass pyramid and the other modern buildings of the city, whose designs are protected.
