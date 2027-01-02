# More neighbours, a riverside in Brooklyn and a green on San Francisco's north shore

Eight ordinary buildings for New York, San Francisco and Las Vegas, whose blocks repeat the most in the views of the game Next Cube Over (`art/scripts/neighbours_more.py`), two for an old factory
district under the large bridges in Brooklyn (`brooklyn_river.py`), and two for the green by the bay in San Francisco (`marina_green.py`). They follow `neighbours.md` and the rules of `city-buildings.md`, where their parts, triangles and main walls are. Checks:
`tests/test_city_buildings.py`. The glass hall with a carousel that belongs to the riverside is `GR_CarouselHallFar_01` in `park.md`.

| Id | City | The kind | Width x depth x height (m) |
|---|---|---|---|
| GB_RibbonOffice_01 | New York | an office block of the 1950s in Midtown: bands of windows, top floors set back under the law of 1916 | 32.1 x 22.0 x 58.0 |
| GB_NarrowHotel_01 | New York | a new hotel on the lot of an old town house, as many went up in Midtown after 2005 | 12.1 x 23.4 x 81.8 |
| GB_CoffeeWarehouse_01 | New York, Brooklyn | one of a row of coffee warehouses on the river: 1870s with four floors, 1880s with five | 20.1 x 32.4 x 24.0 |
| GB_ClockLoft_01 | New York, Brooklyn | a concrete factory loft of 1914 with a clock tower | 59.6 x 61.6 x 75.1 |
| GB_BrickWorkshop_01 | San Francisco | a brick workshop south of Market Street, now offices | 27.5 x 24.7 x 16.4 |
| GB_CorniceOffice_01 | San Francisco | an office building put up in the years after the fire of 1906 | 20.1 x 25.7 x 41.0 |
| GB_GarageFlats_01 | San Francisco | a plain apartment house of the 1960s over its garages | 16.2 x 21.2 x 14.5 |
| GB_LagoonHall_01 | San Francisco, north shore | the open hall of the exhibition of 1915 on its lagoon, rebuilt in the 1960s, 49 m high | 165.5 x 67.1 x 49.0 |
| GB_ArchedStore_01 | San Francisco, north shore | a food store of 1959: an arch over a glass front, a type built all over the West after it | 56.0 x 43.1 x 11.0 |
| GB_RoadsideShops_01 | Las Vegas | a strip of shops on a wide road off the Strip | 48.1 x 18.2 x 8.8 |
| GB_StairFlats_01 | Las Vegas | two-floor apartments of the 1980s | 35.0 x 18.5 x 8.0 |
| GB_HotelGarage_01 | Las Vegas | the parking deck behind a resort | 66.0 x 39.1 x 23.5 |

- **`GB_CoffeeWarehouse_01` stands in a row**: 20 m apart, blank walls side by side. The river side and the street side are alike. Known from the real row: brick, arched openings, iron shutters, star-shaped ends of the
  rods that hold the floors, four or five floors. Our own: round heads instead of flat arches, the cornice, and a garden with a glass room on every roof.
- **`GB_ClockLoft_01`** keeps the kind (pale concrete, wide factory windows in three parts, a square clock tower on the roof, streets on three sides). Our own: the steep green roof with a lantern, the court that opens to
  the back, the windows under the clocks and the clocks' faces, which are lit.
- **The carousel hall** keeps a square of clear glass round a carousel of the 1920s, with two sides that fold open. Our own: the thin dark posts, the glass in the roof, through which one sees the carousel from above, and the carousel, which is the park's.
- **`GB_LagoonHall_01`** keeps the place, the height, eight arches, a dome, and columns in curved rows that come forward around the lagoon; one model, its front to the water. Our own: the green copper dome with a lantern, the
  plain attic, boxes without figures, rows of about 70 m each where the real ones are far longer.
- **`GB_ArchedStore_01`** keeps the arch over glass. Our own: stone walls that stand forward, the hoods, the pylon.
- No other one stands for a certain building. Blank signs are in the swatch `black`, so that a game can put a picture there.

Read in words only in January 2027: two pages of brownstoner.com on the Brooklyn warehouses and the concrete loft, the New York landmarks commission's report on the district (LP-2279, nyc.gov), which describes its
"daylight factories" with metal windows, architecturalrecord.com on the glass hall, en.wikipedia.org and the National Register's form (npgallery.nps.gov) on the exhibition hall, and groceteria.com on the stores. Widths of lots, storey heights and everything no page gives are judged.
