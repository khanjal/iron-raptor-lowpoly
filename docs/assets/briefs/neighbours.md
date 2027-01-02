# Ordinary neighbours for six cities

Eighteen plain buildings that stand between the known ones, so that the blocks outside the window repeat less. The thread that lays out the cities said where it repeats most: low buildings along the Strip in Las Vegas, narrow mixed buildings in Tokyo, offices in London, stone houses in Paris, and a corner shop in San Francisco; a body of 16 m deep or less fits its small blocks. Scripts: `art/scripts/neighbours_abroad.py`, `neighbours_usa.py`, with the walls of `facade_kit.py` and `landmark_kit.py` (`shop_floor` is new there). Catalog: `NEIGHBOURS_...` in `tools/catalog_buildings.py`. Parts, triangles and main walls: `city-buildings.md`, whose rules hold here. Checks: `tests/test_city_buildings.py`.

None stands for one real building. Each is a kind, designed here, with nothing written on its signs.

| Id | City | The kind | Width x depth x height (m) |
|---|---|---|---|
| GB_SetbackLoft_01 | New York | a workshop and showroom building of the 1920s; those of the Garment District have 14 to 27 floors | 24.1 x 16.5 x 68.8 |
| GB_TwoStoryShops_01 | New York | a "taxpayer": a low row of shops on a lot that waits for something taller | 24.1 x 15.4 x 10.2 |
| GB_CornerStoreFlats_01 | San Francisco | a small wooden building on a corner of a district of houses | 9.5 x 15.2 x 12.8 |
| GB_BrickHotelFlats_01 | San Francisco | the apartment hotels of the Tenderloin: three to seven floors, 1906 to 1941 | 15.1 x 17.7 x 27.6 |
| GB_ShopArcade_01 | Las Vegas | the shop fronts between the big hotels | 31.5 x 20.6 x 12.6 |
| GB_CasinoHall_01 | Las Vegas | the low gambling hall at the foot of a hotel, mostly seen from above | 60.4 x 40.2 x 14.3 |
| GB_StripSlabHotel_01 | Las Vegas | a plain room slab of the 1970s | 50.4 x 22.4 x 47.6 |
| GB_SignEdgeBuilding_01 | Tokyo | a narrow mixed building, 4 to 12 m wide | 8.1 x 16.6 x 31.7 |
| GB_GlassSliver_01 | Tokyo | a newer narrow office | 11.1 x 14.6 x 40.9 |
| GB_SetbackFlats_01 | Tokyo | small flats whose top floors step back under the slanting height limit from the road | 7.1 x 15.4 x 23.2 |
| GB_WoodenShopRow_01 | Tokyo | the low wooden shops near a temple | 19.6 x 10.9 x 8.1 |
| GB_BrickOffices_01 | London | a brick office house of the 1880s | 20.0 x 15.8 x 26.1 |
| GB_StoneCornerOffices_01 | London | an office house of about 1905 in pale stone | 20.7 x 16.9 x 28.5 |
| GB_SixtiesOffices_01 | London | a plain block of the 1960s | 24.1 x 17.2 x 31.4 |
| GB_BrickWharf_01 | London | a river warehouse; Wheat Wharf in Shad Thames has four storeys of stock brick, a slate roof, and a rank of hatches with a hoist | 22.0 x 18.4 x 22.0 |
| GB_BowStoneHouse_01 | Paris | a stone house of about 1905, when the city let bays stand out over the street again | 15.0 x 14.9 x 26.4 |
| GB_ShutterHouse_01 | Paris | a plain plastered house from before Haussmann | 12.0 x 13.6 x 23.1 |
| GB_OchreBrickFlats_01 | Paris | the cheap city flats built on the old ring wall between the two world wars | 21.1 x 14.2 x 30.8 |

The box is the built model with awnings, balconies, canopies and eaves; the front is +Z in the GLB. In a row, the blank side walls of the Paris houses, `GB_BrickOffices_01` and `GB_TwoStoryShops_01` stand against the neighbours, and `GB_StoneCornerOffices_01` has its blank wall on the viewer's left with the second street on the right, as has `GB_CornerStoreFlats_01`.

Blank signs: the large panels of `GB_CasinoHall_01` and `GB_StripSlabHotel_01` are in the swatch `black`, so that a game can put a moving picture there. The small boxes of `GB_SignEdgeBuilding_01` are plain colors.

Read in words only in January 2027: the listing text of Wheat Wharf (historicengland.org.uk), the Uptown Tenderloin Historic District (en.wikipedia.org), the New York landmarks commission's note on five garment buildings (nyc.gov), and the city workshop's summary of the ring of cheap flats (apur.org). Storey heights, lot widths and everything no page gives are judged.

Not done: Chicago, which got eleven ordinary ones with its first set; other colors than the paints in the catalog. Ten more are in `neighbours-more.md`.
