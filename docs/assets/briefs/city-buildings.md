# The buildings of a city street

A hundred and eighty-three buildings as shells, to stand in rows outside a window: ordinary city blocks, a small town's main street, and what makes a place read as New York, San Francisco, Las Vegas, Chicago, Tokyo, London or Paris. Scripts: `art/scripts/city_blocks.py`, `town_street.py`, `city_types.py`, `city_chicago.py`, `city_abroad.py`, `ny_squares.py`, `ny_park_midtown.py`, `chicago_river.py`, `chicago_loop.py`, `sf_corners.py`, `vegas_strip.py`, `vegas_downtown.py`, `big_wheels.py`, `paris_grand.py`, `paris_river.py`, `london_river.py`, `london_city.py`, `tokyo_crossings.py`, `tokyo_landmarks.py`, `neighbours_abroad.py`, `neighbours_usa.py`, `neighbours_more.py`, `brooklyn_river.py`, `marina_green.py`, with the walls made by `facade_kit.py` and `landmark_kit.py`. Chicago's elevated railway is in `elevated.md`. Catalog: `tools/catalog_buildings.py`. Checks: `tests/test_city_buildings.py`.

The library already has buildings to walk through (houses, a diner, a school, a hospital, a glass tower of 186,000 triangles). They are too heavy to stand by the dozen, so none of these has an inside. The four `Far` houses are new, lighter houses of the same kinds as the Cape Cod, colonial, foursquare and bungalow, not copies held to their outlines.

`asset-brief` keeps the library to American models. The owner asked for cities of other countries here; Tokyo, London and Paris were picked as three that look nothing like each other.

## Rules for the set

- One mesh, origin on the ground in the middle of the footprint, front -Y, real metres. No inside, ground or trees.
- **Every window pane is its own flat rectangle of two triangles, joined to nothing, in `curtain_dark`, which these models use for nothing else.** An engine finds the panes by that swatch and lights them after dark. Shop windows and the glass of doors are panes too. No curtains or lights are painted on.
- **No windows on roofs**, and no pane lies over another. On `GB_LondonGlassTower_01` the front leans back by about 6 degrees, so its panes do too, and those at its slanting edges are not quite rectangles. `GB_BracedTower_01` narrows on all sides by under 3 degrees.
- The main wall is one swatch (the table's "Main wall"; `WALLS` in the catalog), so copies in a row can be given other colors. The browser's paints do the same.
- All sides are finished. A house that stands in a row has blank side walls where its neighbours join.
- Triangles: up to 3,500 for a building seen from a distance; up to 5,000 for those a player stands across the street from (the main streets, the town, Las Vegas, the Paris corner with the café and the red court block of Chicago), and for three of Chicago's towers (round, bundled, clock) and New York's loft with a clock, of which a skyline has one each. On the bundled and the braced tower a pane stands for two floors or more. Nothing round is under 10 cm apart from rails and wires.
- Each is a *kind* of building, designed here, with no real hotel, shop, company or sign. In Chicago the owner also wanted ones that can be recognised: `GB_RoundTower_01`, `GB_BundledTower_01` and `GB_BracedTower_01` stand for Marina City, the Willis Tower and the former John Hancock Center: the same kind of tower at about the same size, with another outline and other details, because their owners claim rights in the look of the real ones (`new-york-corners.md`, "What the owners protect"); `GB_TerracottaOffice_01`, `GB_ClockTowerOffice_01` and `GB_GrandTheater_01` freely follow the Reliance and Wrigley buildings and the Chicago Theatre. Of the eighteen New York buildings at real corners, fifteen follow one real building each in outline and size and three are our own designs for a protected one's place (`new-york-corners.md`). The eleven Chicago buildings at real corners stand for real ones with details of their own (`chicago-corners.md`). None carries a real name. The only words are STAGE, HOTEL, CASINO, SLOTS, MOTEL, CINEMA, a parking P and the H of a landing pad; the Tokyo signs are bars and squares.
- Lamps, tubes and lit signs are the glowing swatches.

## What the real ones are like

Read for this set, in words only; no picture, plan or model was saved or traced. Where nothing is named the size is general knowledge, and so are all lot widths in San Francisco and London.

- **New York rowhouses**: the city's Landmarks Preservation Commission describes Italianate brownstones of two to four storeys on a basement, a high stoop, a door hood on brackets, projecting lintels and sills, and a heavy bracketed cornice. **Tenements**: lots of 25 by 100 feet, six storeys, fire escapes. **Cast-iron lofts**: a front divided by columns into repeated bays. **Stepped towers**: the 1916 zoning law let a tower of any height stand on a quarter of the lot, with the rest stepping back.
- **Main streets**: bulkhead, display window, transom, recessed door, sign board, upper windows, cornice. **White churches**: a square tower, belfry, eight-sided lantern and spire; one in Vermont is 59 feet wide and 135 feet high, ours is smaller.
- **San Francisco**: the city's planning department tells its wooden houses apart by their bays and tops. Italianate has slanted bays and a heavy bracketed cornice, Stick has square bays and flat boards, Queen Anne has a front gable, shingles and an uneven front.
- **Las Vegas**: resort towers mostly of 45 to 55 floors and 155 to 224 m. Ours are 28 and 34 floors, so that they fit a skyline beside the others.
- **Chicago**: Marina City's towers are 179 m from the river to the top of the drum, with 19 floors at the foot of which 17 are a parking ramp (marinacity.org); the 16 rounded bays are general knowledge, and ours has 8 level floors of parking, eight square bays and 40 floors of flats. The sizes of the other towers are general knowledge: nine tubes of 22.9 m that stop at floors 50, 66, 90 and 108, 442 m high; 80.8 x 50.3 m at the foot and 48.8 x 30.5 m at 344 m; ours keep the nine tubes of that width and have other heights and proportions on purpose. Greystones stand on lots of 25 by 125 feet, with limestone in front and brick at the sides, a bow of windows beside wide steps, a first floor half a level up, and a stair at the back (moss-design.com).
- **Tokyo**: a pencil building is 4 to 12 m wide and over five floors, often about ten, on less than 200 square metres.
- **London**: the Building Act of 1774 sorted houses into four rates by ground area, set window frames back behind the brick and carried party walls up past the roof. Stock brick gave way to white stucco in the 1830s to 1850s.
- **Paris**: the apartment houses of Haussmann's time are 12 to 20 m high, of five or six floors in cream stone, with shops on the ground, long balconies on the second and fifth floors and a 45 degree zinc roof with small rooms in it.

Kept: outline, rhythm of the windows, what stands on the roof, the one or two parts each kind is known by. Faked with color: glazing bars, brick courses (only the stone bands show), signs. Dropped: pipes, wires, carving, door furniture, everything behind the glass.

Low-poly references: none was looked at. The style follows the library's own buildings.

## The buildings

Sizes and triangles are those of the built model, with stoops, balconies and signs.

### Any American city

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_Brownstone_01 | Brownstone rowhouse | 6.1 x 14.2 x 14.7 | 828 | fabric_brown | high stoop to the parlor floor, hooded windows, bracketed cornice, iron rails, blank party walls, roof hut and chimney |
| GB_Tenement_01 | Tenement with fire escape | 8.1 x 20.6 x 20.1 | 1,588 | brick | two shops under five floors, stone lintels, iron fire escape down the front, pressed-metal cornice |
| GB_CastIronLoft_01 | Cast-iron loft | 15.1 x 25.1 x 29.7 | 1,830 | cream | five bays between iron columns on every floor, ledges, bracketed cornice, roof tank |
| GB_PrewarApartments_01 | Prewar apartment house | 22.2 x 24.5 x 53.8 | 3,338 | fabric_brown | stone base, brick shaft, stone top, roof tank on its hut, entrance canopy |
| GB_SteppedTower_01 | Stepped tower | 30.7 x 30.7 x 110.0 | 3,494 | wallpaper | upright piers, four setbacks, stone crown and spire |
| GB_WhiteBrickFlats_01 | White-brick apartment house | 25.1 x 19.9 x 58.8 | 2,348 | porcelain | glazed white brick, rows of balconies with panel fronts, ground-floor lobby and canopy |
| GB_GlassSlab_01 | Glass office slab | 30.5 x 25.5 x 121.0 | 3,092 | office_dark | open ground floor on columns round a glass lobby, mullions to the top, louvred plant floor |
| GB_GlassFlats_01 | Glass apartment tower | 21.7 x 23.4 x 91.2 | 2,958 | paint_white | slab edge at every floor, balconies at the front corners, open frame round the roof |
| GB_CornerBank_01 | Stone corner bank | 20.2 x 21.3 x 16.2 | 1,814 | stucco | giant columns on two streets, entablature, parapet, steps to bronze doors |
| GB_ParkingGarage_01 | Parking garage | 30.5 x 21.5 x 15.6 | 892 | horn_cream | four open decks behind concrete rails, brick stair tower, height bar, bays painted on the roof |

### Main street of a small town

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_Bakery_01 | Bakery | 7.1 x 14.4 x 10.8 | 1,350 | cream | shopfront with recessed door, striped awning, loaves on the board and the hanging sign, flower boxes |
| GB_HardwareStore_01 | Hardware store | 9.1 x 15.3 x 9.6 | 828 | brick | two shop windows and awnings, stepped parapet, hammer and wrench |
| GB_Bookshop_01 | Bookshop | 6.1 x 13.8 x 12.2 | 844 | flannel | blue wooden shopfront, two-storey bay, open book on an arm |
| GB_CornerPharmacy_01 | Corner pharmacy | 11.2 x 14.2 x 9.3 | 1,453 | horn_cream | door in the cut corner under a lit green cross, shopfronts on two streets |
| GB_Cinema_01 | Small-town cinema | 10.1 x 20.0 x 12.6 | 1,466 | siding_yellow | stepped front with fins, blade sign, marquee with lamps, ticket booth, poster cases |
| GB_TownBank_01 | Brick town bank | 10.0 x 15.1 x 9.2 | 1,060 | rust | one tall storey, stone corners, doorway with columns and pediment, clock on an arm |
| GB_PostOffice_01 | Post office | 11.0 x 13.9 x 11.6 | 1,126 | brick | hipped roof with cupola, white doorway, flagpole, letter box |
| GB_WhiteChurch_01 | White church with steeple | 11.5 x 20.7 x 26.2 | 1,410 | enamel_white | gabled body, tower in steps with louvred belfry, lantern and spire |

### Houses for the streets behind, light versions

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_HouseCapeFar_01 | Cape Cod house, distant | 11.8 x 9.6 x 9.0 | 892 | siding_grey | one storey, steep roof, two dormers, middle chimney |
| GB_HouseColonialFar_01 | Colonial house, distant | 12.4 x 10.1 x 10.3 | 1,306 | siding_yellow | two storeys, five windows across, pedimented door, two chimneys |
| GB_HouseFoursquareFar_01 | Foursquare house, distant | 10.4 x 13.0 x 9.9 | 1,314 | siding_green | hipped cube, dormer, porch across the front |
| GB_HouseBungalowFar_01 | Bungalow, distant | 9.8 x 15.9 x 6.0 | 824 | siding_blue | low front gable, deep porch on brick piers, outside chimney |

### New York

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_WedgeBlock_01 | Wedge-shaped office block | 24.7 x 32.8 x 47.6 | 2,416 | brick | three-cornered plan with a blunt nose, paired windows, deep cornice, roof tank |
| GB_NeedleTower_01 | Needle apartment tower | 22.1 x 20.1 x 215.4 | 3,432 | siding_grey | cut-cornered shaft that steps in twice, copper fins, open lantern, aerial |
| GB_MidtownHotel_01 | Brick hotel with roof sign | 27.8 x 24.2 x 57.4 | 2,800 | log | two wings round a light court, stone base, lit canopy, word HOTEL on a roof frame |
| GB_SetbackLoft_01 | Loft building with setbacks | 24.1 x 16.5 x 68.8 | 1,692 | tan_uniform | stone foot of two floors with a door and shops, brick piers over nine floors, two steps back, parapets, roof tank and hut |
| GB_TwoStoryShops_01 | Low row of shops | 24.1 x 15.4 x 10.2 | 664 | fabric_brown | four shops with doors, blank boards and two awnings, showroom windows above, stepped parapet, back doors, air units |
| GB_RibbonOffice_01 | Office building with bands of windows | 32.1 x 22.0 x 58.0 | 1,930 | porcelain | lobby with canopy, ten floors of window bands, two steps back of two floors each, louvred plant room, two air units |
| GB_NarrowHotel_01 | Narrow new hotel | 12.1 x 23.4 x 81.8 | 1,412 | fabric_grey | glass foot with canopy and a lit slot, 24 floors of windows in five columns, two fins, sides with one column of windows, plant room |
| GB_CoffeeWarehouse_01 | Brick coffee warehouse, for a row | 20.1 x 32.4 x 24.0 | 3,364 | rust | twelve wide arches on the ground, 48 arched windows with iron shutters (some shut), iron stars, brick cornice, hoist beam, roof garden with beds, deck and glass room, blank party walls |
| GB_ClockLoft_01 | Concrete loft with clock tower | 59.6 x 61.6 x 75.1 | 4,132 | linen | shop windows and doors on three streets, eleven floors of three-part windows, court open at the back with five steel gates, clock tower with four clocks, green roof and lantern, two tanks, two huts, four air units |

### New York, at real corners

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_SignTower_01 | Thin tower of lit screens | 18.6 x 44.5 x 127.0 | 1,058 | office_dark | thin slab on a narrow lot, screens one over the other on its narrow front, glass long sides, higher part at the back, pole with a ball |
| GB_GlobeTower_01 | Stepped tower with clock and globe | 62.0 x 67.0 x 139.0 | 2,529 | laminate | five steps on each side, a clock on all four faces, glass globe on top, theater wing behind, marquee |
| GB_AtriumHotel_01 | Concrete hotel with bridge-like top | 63.9 x 133.8 x 174.9 | 2,484 | concrete | two thin wings tied by deep beams, glass court between them, round room on the roof, one broad screen, low block behind |
| GB_ProwTower_01 | Blue glass tower with spire | 55.5 x 57.8 x 223.0 | 2,051 | fabric_blue | pointed glass prow, green glass wing, screens on the base, spire on three legs |
| GB_FlatironOffice_01 | Three-cornered office building | 28.8 x 54.8 x 86.8 | 2,520 | stucco | wedge with a rounded prow, stone base, plain shaft of paired windows, tall top storey, low parapet, small round temple with a copper cap at the point |
| GB_MarbleClockTower_01 | Marble clock tower | 25.5 x 28.5 x 213.0 | 2,420 | porcelain | slim marble shaft, windows in threes, clock on each face, arcade, steep pyramid with small dormers, gold lantern |
| GB_SteppedBlock_01 | Massive stepped stone block | 60.6 x 130.6 x 141.0 | 2,022 | linen | broad block with cut corners and four steps, high vaulted doorway in each corner |
| GB_WideAvenueBlock_01 | Wide avenue office block | 63.6 x 63.6 x 69.7 | 2,670 | laminate | stone base with two-storey windows, plain shaft, arched top floor, deep cornice, light court open to the back |
| GB_TwinTowerFlats_01 | Twin-towered apartment house | 63.0 x 48.8 x 122.0 | 3,438 | wallpaper | stone foot, court open to the back, three terraces, two towers with round temples and copper lanterns, roof tank |
| GB_GabledFlats_01 | Gabled apartment house round a court | 62.6 x 62.6 x 53.0 | 2,234 | tan_uniform | closed court, archway for carriages, stone bands, twelve gables, sixteen dormers, steep slate roof, chimneys |
| GB_CurvedBalconyFlats_01 | White flats with curved balconies | 45.8 x 53.8 x 109.0 | 2,843 | porcelain | corner as one wide curve with a balcony at every floor, plain tower set back on top |
| GB_LimestoneNeedle_01 | Slim limestone apartment tower | 23.5 x 62.7 x 291.5 | 2,828 | linen | slim shaft that narrows twice, two-stage crown, lower stepped house in front on the park |
| GB_TwinGlassTowers_01 | Twin glass towers on one base | 144.5 x 92.5 x 229.0 | 3,387 | office_dark | base with a hollow curved front, two towers with slanted plans in two stages, lit glass lanterns |
| GB_WhiteSteppedTower_01 | White stepped office tower | 41.8 x 52.8 x 125.4 | 3,030 | porcelain | stone foot with a red band, white shaft, seven even steps on three sides, back almost straight |
| GB_CountingHouses_01 | Row of brick counting houses | 41.6 x 15.8 x 20.6 | 1,524 | brick | six houses in a row, iron shopfronts with a door each, three floors of sash windows, one steep roof with chimneys and dormers |
| GB_ArtDecoGiant_01 | Giant stone tower with copper roof | 130.0 x 57.8 x 371.0 | 3,002 | linen | five-storey base, two shoulders, shaft of unbroken piers, two more steps, stone pinnacles on the corners, lit top storey, steep copper roof with two piers and a mast |
| GB_ArtDecoSpire_01 | Steel-crowned tower with needle | 61.8 x 57.2 x 302.0 | 2,868 | enamel_white | dark stone foot, three steps, plain broad corners, crown of four square steps of steel with upright strips of light, short needle |
| GB_FacetedTower_01 | Faceted glass tower with spire | 74.5 x 60.9 x 365.8 | 2,152 | siding_blue | glass base, two joined towers whose corners are sliced by long slanting planes, roof at two heights, spire |

### San Francisco

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_PaintedItalianate_01 | Painted house with slanted bay | 7.8 x 15.3 x 12.4 | 1,040 | siding_blue | slanted bay of two storeys, columned porch, big bracketed cornice |
| GB_PaintedQueenAnne_01 | Painted house with gable | 8.1 x 15.5 x 13.2 | 889 | siding_yellow | front gable with shingles and sunburst over a bay, porch arch |
| GB_StickHouse_01 | Painted house with square bay | 7.8 x 16.1 x 12.2 | 962 | siding_green | square bay with flat boards and false gable, garage cut in below |
| GB_BayFlats_01 | Corner flats with bay windows | 15.2 x 17.2 x 15.7 | 2,629 | stucco | corner store, three storeys of bays on two streets and the corner |
| GB_StuccoRowHouse_01 | Stucco row house over a garage | 7.9 x 13.4 x 8.6 | 796 | pink | garage and tunnel entrance, wide window with balcony, strip of tile |
| GB_FoldedTower_01 | Folded-front office tower | 27.0 x 27.0 x 139.2 | 3,412 | laminate | walls folded into square-fronted bays, one step in, dark ground floor |
| GB_CornerStoreFlats_01 | Corner store with flats above | 9.5 x 15.2 x 12.8 | 1,668 | siding_green | shop with two fronts and a striped awning, house door, square bays to both streets, bracketed cornice, roof hut |
| GB_BrickHotelFlats_01 | Brick apartment hotel | 15.1 x 17.7 x 27.6 | 3,132 | brick | ground floor with entrance canopy, two stacks of slanted bays, double windows behind a fire escape, blank sign on a steel frame on the roof, cornice, roof hut |
| GB_BrickWorkshop_01 | Brick workshop with skylights | 27.5 x 24.7 x 16.4 | 2,098 | brick | piers and wide windows on three floors, truck gate, doors, raised parapet, two roof lights with upright glass, hut, air unit |
| GB_CorniceOffice_01 | Tiled office building with deep cornice | 20.1 x 25.7 x 41.0 | 1,554 | cream | shop floor, tall second floor, seven floors of windows in threes, bracketed cornice; brick sides and back, hut, roof tank |
| GB_GarageFlats_01 | Stucco flats over garages | 16.2 x 21.2 x 14.5 | 1,586 | siding_blue | four garage gates and a door, three floors of sliding windows, six balconies with iron rails, hut, two vents |
| GB_LagoonHall_01 | Open domed hall with curved colonnades | 165.5 x 67.1 x 49.0 | 3,492 | wallpaper | six steps, eight arches between piers with 16 columns, beam, cornice, attic with raised fields, dome with lantern; on each side 18 columns in two curved rows under a beam with four plain boxes |
| GB_ArchedStore_01 | Food store under an arched roof | 56.0 x 43.1 x 11.0 | 580 | cream | arched roof, glass front in 13 fields, two doors with hoods, two stone walls, two delivery gates with docks, back door, three cooling units on legs, pylon with a blank sign |

### Las Vegas

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_CasinoCrescent_01 | Curved casino resort | 74.5 x 52.4 x 123.4 | 4,628 | label_white | curved tower in bands over a low casino, drive-up canopy with lamps |
| GB_CasinoTriTower_01 | Three-winged casino hotel | 63.9 x 58.4 x 102.1 | 4,629 | wallpaper | three wings round a core, colonnade, gold crown with HOTEL |
| GB_NeonCasino_01 | Downtown neon casino | 22.4 x 29.4 x 27.3 | 1,946 | flannel | neon tubes and rows of bulbs, bulb canopy, upright sign with a star |
| GB_DesertMotel_01 | Desert motel with sign | 33.8 x 17.5 x 12.6 | 1,364 | tile_blue | open galleries of doors, slanting office roof, roadside sign with an arrow |
| GB_WeddingChapel_01 | Roadside wedding chapel | 9.1 x 13.4 x 11.8 | 980 | label_white | steep roof, belfry with bell, heart and neon edge, picket fence |
| GB_StripSign_01 | Casino pylon sign | 10.2 x 4.2 x 33.2 | 852 | gold | frame round a screen, reader board, wings and star on top |
| GB_ShopArcade_01 | Two-story shopping arcade | 31.5 x 20.6 x 12.6 | 850 | wallpaper | two floors, six square piers and a terrace before them, two towers with tiled caps, back doors, air units |
| GB_CasinoHall_01 | Flat casino hall | 60.4 x 40.2 x 14.3 | 2,082 | stucco | front with gold fins, glass entrance, canopy for cars on four piers, blank sign, pale roof with twelve air units, walkways and four cooling towers behind a screen, loading doors |
| GB_StripSlabHotel_01 | Plain hotel slab | 50.4 x 22.4 x 47.6 | 2,162 | label_white | glass lobby, canopy for cars, twelve floors of sixteen rooms between fins, colored stripe on the ends, blank sign on the roof |
| GB_RoadsideShops_01 | Low row of roadside shops | 48.1 x 18.2 x 8.8 | 1,046 | wallpaper | six shops with doors, covered walk on 13 posts, three raised parts, five blank signs, six air units |
| GB_StairFlats_01 | Two floors of flats with outside stairs | 35.0 x 18.5 x 8.0 | 1,680 | tan_uniform | 16 flats on open walks, two outside stairs, rails, tiled hipped roof, four air units |
| GB_HotelGarage_01 | Parking deck of a hotel | 66.0 x 39.1 x 23.5 | 2,120 | stucco | five open floors and a roof deck behind rails, ramp from floor to floor along the back, two stair towers with doors and windows, lamps over the way in, cars on top, three lamp posts |

### Chicago

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_ChicagoOffice_01 | Early office block with wide windows | 33.4 x 27.4 x 66.3 | 3,476 | fabric_brown | two-storey stone base, wide three-part windows, attic of small windows, deep cornice, roof tank |
| GB_TerracottaOffice_01 | White-tiled office tower with bays | 19.3 x 28.3 x 63.5 | 3,470 | enamel_white | slanted bays from the third floor up on two streets, plain sides, thin flat cornice |
| GB_RoundTower_01 | Round river tower over parking | 37.9 x 37.9 x 153.8 | 1,246 | concrete | round foot of open parking decks, flats in eight square bays a floor with deep slots between them, square house on top |
| GB_BundledTower_01 | Black tower of nine tubes | 69.2 x 69.2 x 484.2 | 3,414 | office_dark | nine tubes that climb round the middle one like a stair, black plant floors, one white aerial |
| GB_BracedTower_01 | Black tower with pointed bracing | 71.3 x 51.3 x 360.7 | 2,314 | metal_dark | narrows a little to the top, five pointed braces a side with a bar under each, stepped roof house, one aerial |
| GB_ClockTowerOffice_01 | White office building with clock tower | 36.2 x 28.2 x 128.7 | 4,804 | enamel_white | broad block, tower with a clock on each side, two small stages and a lantern |
| GB_GreystoneFlats_01 | Greystone of three flats | 7.2 x 21.6 x 13.4 | 2,330 | stucco | stone bow of windows, stoop, porch with balcony, wooden back porches with stairs |
| GB_TurretFlats_01 | Corner flats with turret and shop | 9.4 x 22.6 x 17.8 | 2,521 | brick | shop with awning and cut corner, round turret with pointed roof, wooden back porches |
| GB_BrickBungalow_01 | Brick bungalow | 8.3 x 20.7 x 7.9 | 732 | rust | bow of windows, stone bands, side steps with urns, hipped roof with dormer |
| GB_CourtyardFlats_01 | Courtyard apartment building | 32.2 x 34.2 x 12.5 | 2,590 | log | three wings round a court, stone doorways in it, stepped gables, lamps at the mouth |
| GB_GrandTheater_01 | Movie palace with tall sign | 20.1 x 37.5 x 29.2 | 1,904 | cream | great arched window, marquee with reader boards, tall sign, stage house |

### Las Vegas, at real corners

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_LakeHotel_01 | Resort hotel bent round a lake | 246.8 x 64.6 x 150.0 | 4,566 | cream | five-sided bend of rooms between piers, two ledges, tile roof, three pavilions with domes, arcade with tile roof |
| GB_RomanHotel_01 | White hotel with temple fronts | 61.0 x 47.9 x 90.4 | 2,756 | enamel_white | hall with doors, porch with three steps, tower between piers, top colonnade, pediment |
| GB_CastleHotel_01 | Castle hotel with coloured roofs | 113.0 x 79.2 x 80.0 | 4,742 | enamel_white | two side blocks, a back block, toothed wall, gate, sixteen round towers with pointed roofs |
| GB_SkylineHotel_01 | Hotel of small skyscrapers | 110.5 x 58.8 x 158.0 | 4,926 | stucco | row of street fronts, nine towers with six kinds of top, doors under a gold frame |
| GB_EmeraldHotel_01 | Green glass hotel | 148.5 x 91.3 x 92.3 | 2,400 | beetle_green | casino with a canopy, cross-shaped tower with rows of windows, top band, coolers |
| GB_BlackPyramid_01 | Black stepped pyramid hotel | 181.0 x 188.1 x 94.4 | 342 | screen | three leaning steps, seams, lit edges, flat top, entrance hall |
| GB_PodTower_01 | Lookout tower on three legs | 44.9 x 42.9 x 350.0 | 924 | enamel_white | three bent legs, shaft, four rings, lower saucer, glass drum with ribs, upper saucer and cone, needle, round lobby with its door between two legs |
| GB_DesertWheel_01 | Large observation wheel | 158.5 x 39.8 x 166.2 | 4,366 | enamel_white | turning wheel (two rims, 28 struts, 28 cables, hub, 28 cabins), axle, four legs on feet, boarding house with its platform on the roof and two stair heads |
| GB_GoldRushCasino_01 | Gold casino front with bulbs | 30.1 x 25.0 x 15.6 | 1,262 | rust_dark | hall, glass doors, bowed canopy with bulbs and lit ceiling, gold ribs, word CASINO |
| GB_RedTubeCasino_01 | Red casino front with light tubes | 30.1 x 25.0 x 20.0 | 918 | fabric_red | hall, glass doors, bowed canopy, nine tubes, upright sign with the word SLOTS |
| GB_SunburstCasino_01 | Teal casino front with lit sun | 30.1 x 25.0 x 17.6 | 850 | trailer_teal | hall, glass doors, bowed canopy, half sun of fifteen rays, upright tubes, two rows of bulbs |
| GB_DowntownHotel_01 | Downtown hotel with gold piers | 41.0 x 21.7 x 83.0 | 2,230 | stucco | casino front with canopy, slab of eighteen rows between gold piers, lit band with the word HOTEL, roof hut |

### Tokyo, at real corners

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_RoundFashionTower_01 | Fashion store with round tower | 36.9 x 31.6 x 45.0 | 1,100 | porcelain | round tower with three doors and a canopy, wedge behind it with two panels and shop windows, back door, roof hut |
| GB_ScreenBlock_01 | Glass block with blank screen | 32.4 x 26.5 x 42.0 | 702 | porcelain | block with a round corner, shop front with doors and canopy, panel 20 by 15 m, roof hut |
| GB_StationStore_01 | Station with department store | 81.2 x 44.8 x 45.0 | 1,410 | paint_white | low hall with five sets of doors and a canopy on posts, store above with a panel, roof hut |
| GB_ClockTurretStore_01 | Stone store with clock turret | 32.0 x 32.0 x 40.0 | 1,908 | linen | corner block, round corner with doors, three ledges, cornice, turret with four dials |
| GB_PierStore_01 | Department store with white piers | 48.0 x 43.0 x 50.0 | 2,056 | paint_white | block, shop front with canopy, piers, round corner with a door, roof house with a panel |
| GB_LitFloorBlock_01 | Glass block with lit floors | 25.6 x 25.6 x 56.0 | 944 | office_grey | block, two glass sides, two plain sides, stair tower |
| GB_BrickStationMiddle_01 | Brick station, middle | 55.0 x 24.9 x 28.4 | 1,072 | brick | body, middle with three arched doors and a gable, four small towers, two at the front and two at the back |
| GB_BrickStationWing_01 | Brick station, wing, repeats | 50.0 x 19.7 x 21.6 | 846 | brick | body with a door, bands, piers, slate roof with five dormers |
| GB_BrickStationDome_01 | Brick station, domed end | 40.7 x 24.7 x 37.0 | 1,270 | brick | two short wings, eight-sided hall with an arched door and window, dome, lantern |
| GB_StationOffices_01 | Office tower on stone base | 52.4 x 52.4 x 180.0 | 2,554 | paint_white | stone base with doors, tower set back, roof house |
| GB_LanternGate_01 | Red temple gate with lantern | 12.2 x 7.2 x 12.4 | 1,728 | label_red | eight posts on stone feet, two lattice screens, beams, lantern, two-part tiled roof |
| GB_FiveStoryPagoda_01 | Five-story pagoda | 10.0 x 12.4 x 48.0 | 3,218 | enamel_white | stone platform, five storeys with four balconies, five roofs, spire |
| GB_TempleHall_01 | Large temple hall | 34.4 x 33.3 x 28.8 | 1,222 | label_red | platform with steps, hall with three doors, posts all round, two-part roof |
| GB_PaleLatticeTower_01 | Very tall white lattice tower | 65.7 x 73.9 x 634.0 | 4,288 | label_white | six posts on feet, rings and crosses, core, entrance house, three glass rings, mast in three steps |

### London, at real corners

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_GothicRiverWing_01 | Gothic palace wing, repeats | 61.0 x 36.4 x 37.0 | 1,728 | wallpaper | long body with a pitched slate roof, buttresses with pinnacles, higher middle with a door, four eight-sided turrets |
| GB_GothicSquareTower_01 | Tall square Gothic tower | 24.8 x 24.8 x 98.0 | 2,040 | wallpaper | shaft, two tiers of three windows, arch with doors, blind arches on the sides, four turrets, small pinnacles, low slate roof |
| GB_WhiteKeep_01 | Castle keep with four turrets | 38.7 x 36.0 x 38.6 | 2,861 | paint_white | body with flat buttresses, teeth, three square turrets and a round one, wooden landing and stair with a rail |
| GB_CastleWall_01 | Castle wall, straight | 40.0 x 4.0 x 9.1 | 466 | paint_white | wall, slits, sloping foot, walk between two rows of teeth |
| GB_CastleWallTower_01 | Round castle wall tower | 12.2 x 12.2 x 14.7 | 632 | paint_white | round shaft, sloping foot, band, teeth, door at the back |
| GB_RiverOffices_01 | Riverside offices with curved middle | 213.0 x 41.0 x 54.0 | 3,242 | linen | two wings with dormers and chimneys, hollow middle with columns on a foot of arches, roof, spire |
| GB_RiverWheel_01 | White river wheel | 118.8 x 37.2 x 134.4 | 3,918 | enamel_white | wheel with rim, cables, hub and cabins; axle, four legs on feet, boarding house with two roof huts |
| GB_ColumnDomeCathedral_01 | Cathedral with dome on columns | 93.2 x 164.3 x 111.0 | 4,976 | linen | body in two storeys, arms with round porches up four steps, round east end, front with two rows of six columns and steps, two towers, drum with twenty columns, dome, lantern |
| GB_EightColumnHall_01 | Stone hall with eight columns | 54.9 x 95.7 x 46.0 | 1,831 | linen | hall, steps, eight columns, gable, arches along the sides, clock tower |
| GB_BlindWallBank_01 | Bank behind a blind wall | 110.8 x 103.5 x 27.0 | 3,251 | linen | outer wall with niches and columns, gate with three doors, inner block with a porch of eight columns and a gable |
| GB_QuadrantCorner_01 | Curved shops with columns | 46.4 x 18.5 x 28.2 | 1,637 | linen | hollow front with nine arches, eight columns, two ledges, cornice, slate roof with dormers, two chimneys |
| GB_ColumnTheater_01 | Corner theater with columns | 41.4 x 31.9 x 22.2 | 2,069 | linen | body, columns round three sides, middle bay with arch and gable, canopy over three doors, twelve urns |
| GB_SignCorner_01 | Round corner with blank signs | 45.5 x 34.4 x 27.2 | 870 | linen | round front with shops, canopy and sign panels, two sides and a back with windows, roof hut |
| GB_TwelveSideTower_01 | Rounded twelve-sided tower | 54.2 x 54.2 x 180.0 | 2,974 | fabric_blue | foot with four doors, three leaning stages, two drums, flat roofs |

### Paris, at real corners

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_OperaPalace_01 | Opera house with copper domes | 72.4 x 156.1 x 55.9 | 3,398 | linen | front of seven arches and windows between columns, two end blocks with small domes, hall with a drum and dome, gabled stage house, offices with a back door |
| GB_TriumphArch_01 | Large stone triumphal arch | 48.4 x 25.8 x 49.5 | 796 | linen | four piers, two low arches, one high arch, panels, key stones, frieze, two cornices, flat top |
| GB_TwinTowerCathedral_01 | Cathedral with two towers | 50.2 x 128.5 x 96.0 | 2,501 | linen | two towers, front with three doors and a round window, nave, crossing with two round windows, aisles between buttresses, struts, round choir, spire |
| GB_GoldRibChurch_01 | Church with gold-ribbed dome | 54.6 x 58.1 x 107.0 | 2,084 | linen | square body, porch with two rows of four columns and a pediment, drum in two steps, ribbed dome, gold lantern |
| GB_HillBasilica_01 | White church with pointed domes | 37.8 x 87.3 x 84.0 | 2,567 | enamel_white | body, porch of three arches up nine steps, gable, large dome with lantern, four small domes, round choir, bell tower |
| GB_IslandPalace_01 | Riverside palace with round towers | 118.5 x 39.8 x 43.0 | 1,477 | linen | long body, steep roof with dormers, gate, three round towers, square clock tower |
| GB_SpireChapel_01 | Slim Gothic chapel | 16.8 x 34.0 x 75.0 | 787 | linen | tall body, buttresses with pinnacles, large windows, round window, two front pinnacles, round end with windows, spire |
| GB_PalaceWing_01 | Long palace wing | 182.2 x 21.2 x 32.0 | 2,210 | paint_white | two wings with dormers, two end pavilions, middle pavilion |
| GB_GlassStore_01 | Department store with glass domes | 64.5 x 54.5 x 34.8 | 3,380 | book_green | ground floor with canopy, four floors of glass between posts, four round corners with domes, roof storey |
| GB_CurvedWing_01 | Curved museum wing | 95.7 x 30.3 x 25.9 | 1,462 | linen | curved body with tall windows, base and cornice, two end blocks with doors |

### Chicago, at real corners

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_BoardTower_01 | Stone exchange with copper roof | 53.5 x 60.7 x 184.0 | 2,712 | stucco | foot with three arched windows and a door under each, two wings with a notch between them, clock stone, tower in two steps, copper roof cut off under a lantern |
| GB_WhiteOfficeWing_01 | White office building, half of a pair | 47.2 x 54.3 x 85.1 | 3,434 | enamel_white | tall base, eighteen floors of even windows, bracketed cornice, roof pavilion, two closed footbridges 18 m long |
| GB_ButtressTower_01 | Stone tower with buttressed crown | 31.1 x 42.3 x 140.2 | 1,974 | linen | arched door, slim piers with ribs, corner pinnacles, eight-sided lantern with eight piers and two struts to each, low slate roof |
| GB_TurretTower_01 | Cream tower with turrets and dome | 43.4 x 51.4 x 159.0 | 3,440 | cream | stone foot with tall windows, tiled body, four open turrets with pointed caps, tower, round temple, copper dome |
| GB_GreenGoldTower_01 | Dark green tower with gold top | 35.7 x 30.9 x 153.3 | 1,932 | roof_green | black foot with a gold door, green shaft in three steps with gold bands, three gold steps, steel point |
| GB_RedCourtBlock_01 | Red office block round a court | 54.5 x 52.6 x 55.8 | 4,970 | rust | two stone floors behind round columns, wide arched door, brick floors in groups that end in arches, slim piers, six turrets, court with pale walls and a glass roof |
| GB_ColumnBank_01 | Gray bank with six columns | 53.0 x 52.9 x 78.0 | 2,346 | concrete | six columns under a plain entablature, steps, three doors, eleven plain floors, low top storey, deep cornice, roof hut |
| GB_GrandStore_01 | Department store with corner clock | 55.4 x 57.4 x 52.2 | 3,034 | siding_grey | show windows, four columns at the door, five floors of wide windows, colonnade round the top, cornice, roof tank, dark clock with a gilded roof on a bracket |
| GB_SlantTower_01 | White banded tower with slanting roof | 42.8 x 42.9 x 176.8 | 1,383 | paint_white | glass lobby with two doors, white and glass bands, prow, slanting roof with bands |
| GB_ChevronTower_01 | Gray tower with gables and spire | 42.4 x 42.8 x 303.0 | 926 | siding_grey | square shaft, two narrower steps, a gable on the front and back of each, eight-sided spire, mast |
| GB_WhiteShaft_01 | Plain white tower | 59.5 x 59.8 x 338.5 | 1,078 | enamel_white | tall lobby windows, upright windows in nine lengths, cut corners, dark band, roof house |

### San Francisco, at real corners

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_FerryHall_01 | Ferry hall with clock tower | 201.8 x 28.9 x 75.0 | 1,792 | linen | two wings with arches, windows and a low hipped roof, taller middle with three doors, clock tower, belfry, temple, copper cap |
| GB_CopperWedge_01 | Narrow corner office with copper bays | 20.3 x 31.6 x 33.8 | 798 | enamel_white | shop floor, two long sides with four bays, plain back, copper cornice, round turret over the door, roof hut |
| GB_TaperTower_01 | White tower in four stages | 53.5 x 53.8 x 260.0 | 1,526 | enamel_white | lobby, four stages, four joints, steel mast |
| GB_GraniteBays_01 | Dark red tower with pointed bays | 73.7 x 43.7 x 240.0 | 3,076 | rust_dark | dark lobby, folded body with ribs, two narrower folded steps, roof house |
| GB_HillTower_01 | White fluted lookout tower | 24.5 x 22.7 x 64.0 | 552 | enamel_white | base with doors and slit windows, fluted shaft, ring of openings, cap |
| GB_TwinSpireChurch_01 | White church with two spires | 29.3 x 55.3 x 58.0 | 825 | enamel_white | nave, two aisles, flat front with three doors and a round window, two towers, two spires, round choir |
| GB_DomeHall_01 | City hall with copper dome | 122.0 x 94.7 x 94.0 | 2,056 | siding_grey | stone block of three floors, two temple fronts with doors, drum with a ring of columns, copper dome, gold lantern |
| GB_SlabCluster_01 | Concrete tower of five slabs | 45.5 x 25.7 x 150.9 | 1,340 | linen | low shop base, five slabs with windows to the front, the back and the two outer flanks, glass joints between them |
| GB_RoundTaper_01 | Round glass tower with dark top | 50.8 x 49.6 x 326.0 | 2,098 | siding_grey | lobby, shaft with ribs, three leaning steps, dark top, steel rim |
| GB_IslandPrison_01 | Rock island with old prison | 300.0 x 121.0 x 50.5 | 706 | cream | rocks in three bands, flat top, cell house with a roof light, lighthouse, water tower on four legs, barracks, landing |

### Tokyo

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_PencilBuilding_01 | Pencil building with blade signs | 5.7 x 14.2 x 33.1 | 1,310 | office_grey | one room a floor, a lit sign a floor edge-on to the street, billboard, outside stair |
| GB_TokyoArcade_01 | Station-front building of shops and restaurants | 14.1 x 17.8 x 35.3 | 1,632 | porcelain | panel signs, screen, glass stair hall, blade signs, outside stair, round tank |
| GB_MansionFlats_01 | Tiled apartment block with long balconies | 19.1 x 14.8 x 35.4 | 1,376 | egg_brown | balcony at every floor with dividing walls, gallery and stair tower at the back |
| GB_CornerKonbini_01 | Convenience store with flats above | 11.6 x 12.6 x 13.2 | 850 | siding_grey | lit striped fascia, balconies over it, pole sign, two vending machines |
| GB_WoodenShophouse_01 | Wooden shophouse with tiled roof | 8.9 x 11.6 x 8.8 | 902 | fabric_brown | lattice fronts, cloth over the door, two tiled roofs, paper lantern |
| GB_TokyoOffice_01 | Office tower with helipad | 28.1 x 22.6 x 99.2 | 2,214 | linen | bands of glass, dark lift strip, louvred plant floor, helipad with lamps |
| GB_SignEdgeBuilding_01 | Narrow building with sign boxes | 8.1 x 16.6 x 31.7 | 1,150 | paint_white | shop and stair door, seven floors of band windows, seven blank sign boxes on arms, outside stair at the back, roof hut and air units |
| GB_GlassSliver_01 | Narrow glass office building | 11.1 x 14.6 x 40.9 | 940 | porcelain | lobby, glass front in a dark frame between two fins, plain sides, set-back top floor with a terrace |
| GB_SetbackFlats_01 | Narrow tiled flats that step back | 7.1 x 15.4 x 23.2 | 878 | wallpaper | parking space with a shutter, house door, four balconies, two terraces, outside stair at the back, water tank |
| GB_WoodenShopRow_01 | Row of three old wooden shops | 19.6 x 10.9 x 8.1 | 1,212 | fabric_brown | three fronts of sliding glass doors with cloths, three plain lanterns, tiled lean-to, lattice windows, ribbed tiled roof |

### London

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_GeorgianTerrace_01 | Georgian terrace house | 6.5 x 12.7 x 16.8 | 882 | tan_uniform | white ground floor, tall first-floor windows with a balcony, parapet, party-wall chimney |
| GB_StuccoTerrace_01 | White stucco terrace house | 7.5 x 15.8 x 20.1 | 1,438 | label_white | porch on two columns, balcony, framed windows, deep cornice, attic |
| GB_VictorianTerrace_01 | Victorian terrace house | 5.4 x 11.6 x 11.2 | 524 | brick | stone-trimmed bay, slate roof between party walls, garden wall |
| GB_CornerPub_01 | Corner pub | 11.7 x 12.6 x 16.1 | 2,261 | fabric_red | glazed green ground floor with pillars, hanging sign, flower baskets, corner turret |
| GB_LondonMansionBlock_01 | Red-brick mansion block | 20.4 x 15.4 x 23.9 | 2,534 | flannel | two bays with gables, stone bands, balconies over the doorway, tiled roof |
| GB_LondonGlassTower_01 | Leaning glass office tower | 30.7 x 26.5 x 142.0 | 2,442 | paint_white | front that leans back, steel crosses on the sides, plant top |
| GB_BrickOffices_01 | Victorian brick offices with gables | 20.0 x 15.8 x 26.1 | 1,384 | brick | stone ground floor with shops, five bays of paired windows with stone bands, two gables with a window each, slate roof, two chimneys |
| GB_StoneCornerOffices_01 | Pale stone offices on a corner | 20.7 x 16.9 x 28.5 | 1,557 | linen | ground floor with a corner door, flat piers, cornice, slate roof with dormers, lead dome on the cut corner, chimney |
| GB_SixtiesOffices_01 | Plain concrete office block | 24.1 x 17.2 x 31.4 | 1,342 | concrete | shops under a flat canopy, seven floors of windows over blue panels between ribs, one window a floor at each end, plant room |
| GB_BrickWharf_01 | Old river warehouse | 22.0 x 18.4 x 22.0 | 1,910 | tan_uniform | two fronts of six small windows a floor round a column of loading doors with platforms and a hoist, two slate roofs between brick gables |

### Paris

| Id | What | Width x depth x height (m) | Triangles | Main wall | Parts |
|---|---|---|---|---|---|
| GB_HaussmannBlock_01 | Stone apartment house with zinc roof | 16.0 x 14.8 x 25.6 | 2,760 | stucco | shops and entresol, balconies on the second and fifth floors, slate and zinc roof with dormers, party walls with pots |
| GB_HaussmannCorner_01 | Corner apartment house with dome and café | 19.5 x 19.5 x 29.7 | 4,755 | stucco | the same on two streets round a cut corner with a dome, café awning and tables |
| GB_OldParisHouse_01 | Old plaster house with shutters | 6.2 x 11.2 x 21.6 | 822 | egg_white | wooden café front, shutters, tiled roof with one dormer, lamp on a bracket |
| GB_ParisModernFlats_01 | Round-cornered white flats | 16.5 x 13.8 x 24.8 | 3,400 | porcelain | rounded corners, ribbon windows, long balconies, set-back top floor |
| GB_BowStoneHouse_01 | Stone house with bow windows and shops | 15.0 x 14.9 x 26.4 | 2,840 | stucco | green shop fronts with two awnings, two stacks of bow windows, four balconies between them, steep roof with dormers, party walls with chimneys |
| GB_ShutterHouse_01 | Plaster house with gray shutters | 12.0 x 13.6 x 23.1 | 2,480 | egg_white | two shops with a striped awning, five floors of five windows with shutters and small rails, low steep roof with dormers, party walls with chimneys |
| GB_OchreBrickFlats_01 | Ocher brick flats with bays | 21.1 x 14.2 x 30.8 | 3,496 | egg_brown | shops, three stacks of bays over six floors, two set-back floors, parapets, chimney |

## How a wall is made

`Side.grid` in `facade_kit.py`. A wall with openings is upright strips between the windows and level bands over and under them, overlapping in one plane and one color, with the panes set back behind. A strip costs six triangles and a pane two, whatever the height; a wall cut round each window would cost about three times that.

## Not done

Other countries, damaged versions, and near versions to walk into. The far houses are not checked against the walk-in ones.
