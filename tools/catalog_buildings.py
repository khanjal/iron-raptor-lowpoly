"""The buildings of a city street and a main street, as shells (art/scripts/city_blocks.py, town_street.py, city_types.py, city_chicago.py,
city_abroad.py, ny_squares.py, ny_park_midtown.py;
docs/assets/briefs/city-buildings.md, new-york-corners.md).

Plain data like catalog.py, which merges BUILD_BUILDINGS, ASSETS_BUILDINGS and PAINTS_BUILDINGS at its end. A row is: id, name, the last step of its
type, search words, its main wall's swatch (WALLS: the one to change when copies of a building stand in a row) and the other paints it comes in.
"""

GLASS = "curtain_dark"                                                 # every window pane, and nothing else, on all of them
BRICKS = ("Brown", "Tan", "Gray")
BOARDS = ("White", "Blue", "Green", "Yellow", "Pink")
STONES = ("White", "Gray", "Tan")
TINTS = {"Red": "brick", "Brown": "fabric_brown", "Tan": "tan_uniform", "Gray": "office_grey", "White": "enamel_white", "Blue": "siding_blue",
         "Green": "siding_green", "Yellow": "siding_yellow", "Pink": "pink", "Cream": "cream", "Dark": "office_dark", "Bronze": "dark_brown"}

CITY = (
    ("GB_Brownstone_01", "Brownstone rowhouse", "rowhouse", "brown stone stoop townhouse house home", "fabric_brown", ("Red", "Gray", "Cream")),
    ("GB_Tenement_01", "Tenement with fire escape", "apartments", "walk-up flats brick shops home", "brick", ("Brown", "Tan", "Cream")),
    ("GB_CastIronLoft_01", "Cast-iron loft", "loft", "warehouse columns water-tower", "cream", STONES),
    ("GB_PrewarApartments_01", "Prewar apartment house", "apartments", "1920s flats brick water-tower home", "fabric_brown", ("Red", "Tan", "Gray")),
    ("GB_SteppedTower_01", "Stepped tower", "tower", "1920s art-deco setback office skyscraper spire", "wallpaper", ("Gray", "Tan", "Brown")),
    ("GB_WhiteBrickFlats_01", "White-brick apartment house", "apartments", "1960s flats balconies home", "porcelain", ("Tan", "Red", "Gray")),
    ("GB_GlassSlab_01", "Glass office slab", "tower", "1950s modern office skyscraper curtain-wall", "office_dark", ("Bronze", "Gray", "White")),
    ("GB_GlassFlats_01", "Glass apartment tower", "apartments", "modern condo flats balconies skyscraper home", "paint_white", ("Gray", "Dark")),
    ("GB_CornerBank_01", "Stone corner bank", "bank", "columns classical money", "stucco", ("White", "Gray")),
    ("GB_ParkingGarage_01", "Parking garage", "parking-garage", "cars deck ramp concrete", "horn_cream", ("Gray", "White")),
)
STREET = (
    ("GB_Bakery_01", "Bakery", "bakery", "shop bread loaf awning", "cream", ("White", "Red", "Yellow")),
    ("GB_HardwareStore_01", "Hardware store", "hardware-store", "shop tools hammer brick", "brick", BRICKS),
    ("GB_Bookshop_01", "Bookshop", "bookshop", "shop books bay-window narrow", "flannel", BRICKS),
    ("GB_CornerPharmacy_01", "Corner pharmacy", "pharmacy", "shop drugstore green-cross awning", "horn_cream", ("White", "Red", "Yellow")),
    ("GB_Cinema_01", "Small-town cinema", "cinema", "movie theater marquee neon 1930s art-deco", "siding_yellow", ("White", "Green", "Pink")),
    ("GB_TownBank_01", "Brick town bank", "bank", "columns clock money", "rust", BRICKS),
    ("GB_PostOffice_01", "Post office", "post-office", "mail flag cupola civic", "brick", ("Tan", "White")),
    ("GB_WhiteChurch_01", "White church with steeple", "church", "chapel spire belfry wood new-england", "enamel_white", ("Gray", "Yellow")),
)
HOUSES = (
    ("GB_HouseCapeFar_01", "Cape Cod house, distant", "house", "cape-cod suburban home dormer", "siding_grey", BOARDS),
    ("GB_HouseColonialFar_01", "Colonial house, distant", "house", "colonial suburban home two-story", "siding_yellow", ("White", "Blue", "Green")),
    ("GB_HouseFoursquareFar_01", "Foursquare house, distant", "house", "foursquare suburban home porch two-story", "siding_green", ("White", "Blue", "Yellow")),
    ("GB_HouseBungalowFar_01", "Bungalow, distant", "house", "bungalow craftsman suburban home porch", "siding_blue", ("White", "Green", "Yellow")),
)
NEW_YORK = (
    ("GB_WedgeBlock_01", "Wedge-shaped office block", "office", "triangle corner brick water-tower 1900s", "brick", ("Tan", "Cream", "Gray")),
    ("GB_NeedleTower_01", "Needle apartment tower", "tower", "modern thin skyscraper condo home", "siding_grey", ("White", "Dark", "Tan")),
    ("GB_MidtownHotel_01", "Brick hotel with roof sign", "hotel", "1920s neon canopy water-tower", "log", ("Red", "Tan", "Gray")),
)
NEW_YORK_SQUARES = (                                                   # after real ones: docs/assets/briefs/new-york-corners.md
    ("GB_SignTower_01", "Thin tower of lit screens", "tower", "times-square billboard screens new-year ball skyscraper", "office_dark", ("Gray", "White")),
    ("GB_GlobeTower_01", "Stepped tower with clock and globe", "office", "times-square 1920s setback clock globe theater skyscraper", "laminate", ("Brown", "Cream", "Gray")),
    ("GB_AtriumHotel_01", "Concrete hotel with bridge-like top", "hotel", "times-square 1980s atrium skyscraper screen", "concrete", ("White", "Tan")),
    ("GB_ProwTower_01", "Blue glass tower with spire", "tower", "times-square 1990s office skyscraper bow", "fabric_blue", ("Gray", "Dark")),
    ("GB_FlatironOffice_01", "Three-cornered office building", "office", "triangle wedge 1900s madison-square", "stucco", ("White", "Gray", "Tan")),
    ("GB_MarbleClockTower_01", "Marble clock tower", "office", "1900s campanile clock skyscraper madison-square lantern", "porcelain", ("Cream", "Gray")),
    ("GB_SteppedBlock_01", "Massive stepped stone block", "office", "1930s art-deco setback madison-square limestone", "linen", ("White", "Gray", "Tan")),
    ("GB_WideAvenueBlock_01", "Wide avenue office block", "office", "1900s madison-square cornice arches water-tower", "laminate", ("White", "Tan", "Gray")),
)
NEW_YORK_PARK = (                                                      # the same: along Central Park, at the East River, in Midtown
    ("GB_TwinTowerFlats_01", "Twin-towered apartment house", "apartments", "central-park 1930s temples home skyscraper", "wallpaper", ("White", "Gray", "Tan")),
    ("GB_GabledFlats_01", "Gabled apartment house round a court", "apartments", "central-park 1880s chateau dormers slate home", "tan_uniform", ("Red", "Cream", "Gray")),
    ("GB_CurvedBalconyFlats_01", "White flats with curved balconies", "apartments", "central-park 1960s modern corner home", "porcelain", ("Cream", "Tan", "Gray")),
    ("GB_LimestoneNeedle_01", "Slim limestone apartment tower", "apartments", "central-park 2010s thin skyscraper condo home", "linen", ("White", "Gray", "Tan")),
    ("GB_TwinGlassTowers_01", "Twin glass towers on one base", "tower", "columbus-circle 2000s office skyscraper curved", "office_dark", ("Gray", "White")),
    ("GB_WhiteSteppedTower_01", "White stepped office tower", "office", "east-river wall-street 1930s setback wedding-cake skyscraper", "porcelain", ("Cream", "Gray", "Tan")),
    ("GB_CountingHouses_01", "Row of brick counting houses", "office", "seaport 1810s merchants shops row", "brick", ("Brown", "Tan", "Gray")),
    ("GB_ArtDecoGiant_01", "Giant stone tower with copper roof", "tower", "midtown 1930s art-deco skyscraper tallest", "linen", ("White", "Gray", "Tan")),
    ("GB_ArtDecoSpire_01", "Steel-crowned tower with needle", "tower", "midtown 1930s art-deco skyscraper chrome steps", "enamel_white", ("Cream", "Gray", "Tan")),
    ("GB_FacetedTower_01", "Faceted glass tower with spire", "tower", "midtown 2000s office skyscraper crystal", "siding_blue", ("Gray", "White", "Dark")),
)
SAN_FRANCISCO = (
    ("GB_PaintedItalianate_01", "Painted house with slanted bay", "house", "victorian italianate painted-lady home steps", "siding_blue", ("White", "Green", "Yellow", "Pink")),
    ("GB_PaintedQueenAnne_01", "Painted house with gable", "house", "victorian queen-anne painted-lady home steps", "siding_yellow", ("White", "Blue", "Green", "Pink")),
    ("GB_StickHouse_01", "Painted house with square bay", "house", "victorian stick painted-lady home garage", "siding_green", ("White", "Blue", "Yellow", "Pink")),
    ("GB_BayFlats_01", "Corner flats with bay windows", "apartments", "flats store edwardian home", "stucco", ("White", "Blue", "Yellow")),
    ("GB_StuccoRowHouse_01", "Stucco row house over a garage", "house", "1930s tile home balcony", "pink", ("White", "Blue", "Green", "Yellow")),
    ("GB_FoldedTower_01", "Folded-front office tower", "tower", "1960s office skyscraper bay-window", "laminate", STONES),
)
SF_CORNERS = (                                                         # for real corners: docs/assets/briefs/san-francisco-corners.md
    ("GB_FerryHall_01", "Ferry hall with clock tower", "station", "1890s ferry terminal clock arches waterfront", "linen", ("White", "Gray", "Tan")),
    ("GB_CopperWedge_01", "Narrow corner office with copper bays", "office", "1900s triangle turret copper bay-window", "enamel_white", ("Cream", "Gray")),
    ("GB_TaperTower_01", "White tower in four stages", "tower", "1970s office skyscraper setback", "enamel_white", ("Gray", "Cream")),
    ("GB_GraniteBays_01", "Dark red tower with pointed bays", "tower", "1960s office skyscraper granite bay-window", "rust_dark", ("Brown", "Dark", "Gray")),
    ("GB_HillTower_01", "White fluted lookout tower", "tower", "1930s lookout hill concrete observation", "enamel_white", ("Gray", "Cream")),
    ("GB_TwinSpireChurch_01", "White church with two spires", "church", "1920s twin spires gothic", "enamel_white", ("Gray", "Cream")),
    ("GB_DomeHall_01", "City hall with copper dome", "city-hall", "1910s civic dome columns gold lantern", "siding_grey", ("White", "Cream", "Tan")),
    ("GB_SlabCluster_01", "Concrete tower of five slabs", "tower", "1970s office skyscraper waterfront", "linen", ("White", "Gray")),
    ("GB_RoundTaper_01", "Round glass tower with dark top", "tower", "2010s office skyscraper tallest", "siding_grey", ("White", "Dark")),
    ("GB_IslandPrison_01", "Rock island with old prison", "prison", "1910s island bay lighthouse water-tower rock", "cream", ("White", "Gray")),
)
VEGAS_STRIP = (                                                        # for real corners: docs/assets/briefs/las-vegas-corners.md
    ("GB_LakeHotel_01", "Resort hotel bent round a lake", "casino", "1990s hotel resort copper dome arches", "cream", ("White", "Tan")),
    ("GB_RomanHotel_01", "White hotel with temple fronts", "casino", "hotel resort roman columns pediment", "enamel_white", ("Cream", "Gray")),
    ("GB_CastleHotel_01", "Castle hotel with coloured roofs", "casino", "1990s hotel resort castle turrets gate", "enamel_white", ("Cream", "Pink", "Blue")),
    ("GB_SkylineHotel_01", "Hotel of small skyscrapers", "casino", "1990s hotel resort skyline towers", "stucco", ("Brown", "Red", "Gray")),
    ("GB_EmeraldHotel_01", "Green glass hotel", "casino", "1990s hotel resort glass cross-plan", "beetle_green", ("White", "Blue")),
    ("GB_BlackPyramid_01", "Black stepped pyramid hotel", "casino", "1990s hotel resort pyramid glass", "screen", ("Gray", "Bronze")),
    ("GB_PodTower_01", "Lookout tower on three legs", "tower", "1990s observation needle legs", "enamel_white", ("Cream", "Gray")),
    ("GB_DesertWheel_01", "Large observation wheel", "attraction", "ferris wheel cabins turning lights", "enamel_white", ("Red", "Blue")),
)
VEGAS_DOWNTOWN = (
    ("GB_GoldRushCasino_01", "Gold casino front with bulbs", "casino", "gambling lights old bulbs canopy", "rust_dark", ("Cream", "Pink")),
    ("GB_RedTubeCasino_01", "Red casino front with light tubes", "casino", "gambling lights old neon sign", "fabric_red", ("Dark", "Tan")),
    ("GB_SunburstCasino_01", "Teal casino front with lit sun", "casino", "gambling lights old bulbs sun", "trailer_teal", ("Cream", "Pink")),
    ("GB_DowntownHotel_01", "Downtown hotel with gold piers", "casino", "1970s hotel gambling bulbs", "stucco", ("Cream", "Pink")),
)
PARIS_GRAND = (                                                        # for real corners: docs/assets/briefs/paris-corners.md
    ("GB_OperaPalace_01", "Opera house with copper domes", "theater", "1870s opera palace columns gold", "linen", ("White", "Cream", "Gray")),
    ("GB_TriumphArch_01", "Large stone triumphal arch", "monument", "1830s arch square avenue", "linen", ("White", "Gray")),
    ("GB_TwinTowerCathedral_01", "Cathedral with two towers", "church", "gothic medieval cathedral spire rose-window island", "linen", ("White", "Gray")),
    ("GB_GoldRibChurch_01", "Church with gold-ribbed dome", "church", "1700s baroque dome columns gold", "linen", ("White", "Cream")),
    ("GB_HillBasilica_01", "White church with pointed domes", "church", "1900s basilica domes hill bell-tower", "enamel_white", ("Cream", "Gray")),
)
PARIS_RIVER = (
    ("GB_IslandPalace_01", "Riverside palace with round towers", "palace", "medieval towers clock slate river island", "linen", ("White", "Gray")),
    ("GB_SpireChapel_01", "Slim Gothic chapel", "church", "gothic medieval chapel spire", "linen", ("White", "Gray")),
    ("GB_PalaceWing_01", "Long palace wing", "palace", "1600s palace museum slate river", "paint_white", ("White", "Tan")),
    ("GB_GlassStore_01", "Department store with glass domes", "store", "1900s department-store iron glass art-nouveau", "book_green", ("Dark", "White")),
    ("GB_CurvedWing_01", "Curved museum wing", "museum", "1930s museum garden terrace", "linen", ("White", "Gray")),
)
LONDON_RIVER = (                                                       # for real corners: docs/assets/briefs/london-corners.md
    ("GB_GothicRiverWing_01", "Gothic palace wing, repeats", "palace", "parliament gothic pinnacles river", "wallpaper", ("White", "Gray", "Tan")),
    ("GB_GothicSquareTower_01", "Tall square Gothic tower", "palace", "parliament gothic turrets river", "wallpaper", ("White", "Gray", "Tan")),
    ("GB_WhiteKeep_01", "Castle keep with four turrets", "castle", "fortress medieval norman tower river", "paint_white", ("Tan", "Gray")),
    ("GB_CastleWall_01", "Castle wall, straight", "castle", "fortress medieval battlements repeats", "paint_white", ("Tan", "Gray")),
    ("GB_CastleWallTower_01", "Round castle wall tower", "castle", "fortress medieval battlements", "paint_white", ("Tan", "Gray")),
    ("GB_RiverOffices_01", "Riverside offices with curved middle", "government", "1920s offices columns river", "linen", ("White", "Gray")),
    ("GB_RiverWheel_01", "White river wheel", "attraction", "ride ferris observation wheel cabins river lights", "enamel_white", ("Gray", "Dark")),
)
LONDON_CITY = (
    ("GB_ColumnDomeCathedral_01", "Cathedral with dome on columns", "church", "1700s baroque dome towers", "linen", ("White", "Gray")),
    ("GB_EightColumnHall_01", "Stone hall with eight columns", "bank", "1840s exchange portico clock", "linen", ("White", "Gray")),
    ("GB_BlindWallBank_01", "Bank behind a blind wall", "bank", "1930s stone columns windowless", "linen", ("White", "Gray")),
    ("GB_QuadrantCorner_01", "Curved shops with columns", "offices", "1920s arches shops slate crossing", "linen", ("White", "Cream", "Gray")),
    ("GB_ColumnTheater_01", "Corner theater with columns", "theater", "1880s playhouse arch urns crossing", "linen", ("White", "Cream", "Gray")),
    ("GB_SignCorner_01", "Round corner with blank signs", "offices", "advertising screens panels shops crossing", "linen", ("White", "Gray")),
    ("GB_TwelveSideTower_01", "Rounded twelve-sided tower", "tower", "office skyscraper modern twelve-sided", "fabric_blue", ("Gray", "Dark", "Green")),
)
TOKYO_CROSSINGS = (                                                    # for real corners: docs/assets/briefs/tokyo-corners.md
    ("GB_RoundFashionTower_01", "Fashion store with round tower", "store", "shopping fork crossing signs panels", "porcelain", ("Gray", "Dark", "Pink")),
    ("GB_ScreenBlock_01", "Glass block with blank screen", "store", "shopping crossing sign panel video", "porcelain", ("Gray", "Dark")),
    ("GB_StationStore_01", "Station with department store", "station", "railway shopping crossing", "paint_white", ("Gray", "Tan")),
    ("GB_ClockTurretStore_01", "Stone store with clock turret", "store", "1930s department-store corner clock", "linen", ("White", "Gray")),
    ("GB_PierStore_01", "Department store with white piers", "store", "department-store corner round glass", "paint_white", ("Gray", "Tan")),
    ("GB_LitFloorBlock_01", "Glass block with lit floors", "store", "modern shopping lights stair", "office_grey", ("White", "Dark")),
)
TOKYO_LANDMARKS = (
    ("GB_BrickStationMiddle_01", "Brick station, middle", "station", "railway 1910s red brick slate", "brick", ("Brown", "Tan")),
    ("GB_BrickStationWing_01", "Brick station, wing, repeats", "station", "railway 1910s red brick slate", "brick", ("Brown", "Tan")),
    ("GB_BrickStationDome_01", "Brick station, domed end", "station", "railway 1910s red brick slate dome", "brick", ("Brown", "Tan")),
    ("GB_StationOffices_01", "Office tower on stone base", "tower", "modern office skyscraper", "paint_white", ("Gray", "Dark", "Tan")),
    ("GB_LanternGate_01", "Red temple gate with lantern", "temple", "shrine paper-lantern tiles posts", "label_red", ("Brown", "Dark")),
    ("GB_FiveStoryPagoda_01", "Five-story pagoda", "temple", "shrine pagoda tiles spire", "enamel_white", ("Cream", "Gray")),
    ("GB_TempleHall_01", "Large temple hall", "temple", "shrine tiles posts steps", "label_red", ("Brown", "Dark")),
    ("GB_PaleLatticeTower_01", "Very tall white lattice tower", "attraction-tower", "broadcast steel decks skyline", "label_white", ("Gray", "Blue")),
)
LAS_VEGAS = (
    ("GB_CasinoCrescent_01", "Curved casino resort", "casino", "hotel resort strip gambling skyscraper", "label_white", ("Tan", "Gray", "Pink")),
    ("GB_CasinoTriTower_01", "Three-winged casino hotel", "casino", "1990s hotel resort strip gambling skyscraper", "wallpaper", ("White", "Pink", "Tan")),
    ("GB_NeonCasino_01", "Downtown neon casino", "casino", "gambling lights old neon sign", "flannel", ("Dark", "Tan")),
    ("GB_DesertMotel_01", "Desert motel with sign", "motel", "1950s roadside googie neon hotel", "tile_blue", ("White", "Pink", "Yellow")),
    ("GB_WeddingChapel_01", "Roadside wedding chapel", "chapel", "church heart neon belfry", "label_white", ("Pink", "Blue")),
    ("GB_StripSign_01", "Casino pylon sign", "sign", "strip neon screen billboard", "gold", ("White", "Dark")),
)
CHICAGO = (
    ("GB_ChicagoOffice_01", "Early office block with wide windows", "office", "1890s chicago-school skyscraper cornice water-tower", "fabric_brown", ("Red", "Tan", "Gray")),
    ("GB_TerracottaOffice_01", "White-tiled office tower with bays", "office", "1890s chicago-school skyscraper terracotta bay-window", "enamel_white", ("Cream", "Gray")),
    ("GB_RoundTower_01", "Round river tower over parking", "apartments", "1960s round bays parking flats skyscraper home", "concrete", ("White", "Tan")),
    ("GB_BundledTower_01", "Black tower of nine tubes", "tower", "1970s tallest office skyscraper antenna setback", "office_dark", ("Gray", "Bronze")),
    ("GB_BracedTower_01", "Black tower with pointed bracing", "tower", "1960s tapered office skyscraper antenna bracing", "metal_dark", ("Gray", "Bronze")),
    ("GB_ClockTowerOffice_01", "White office building with clock tower", "office", "1920s terracotta clock river skyscraper", "enamel_white", ("Cream", "Gray")),
    ("GB_GreystoneFlats_01", "Greystone of three flats", "apartments", "three-flat stoop bay-window back-porch home", "stucco", ("Gray", "Cream")),
    ("GB_TurretFlats_01", "Corner flats with turret and shop", "apartments", "store turret back-porch brick home", "brick", ("Brown", "Tan", "Gray")),
    ("GB_BrickBungalow_01", "Brick bungalow", "house", "1920s bungalow brick dormer home", "rust", ("Red", "Brown", "Tan")),
    ("GB_CourtyardFlats_01", "Courtyard apartment building", "apartments", "1920s flats garden court brick home", "log", ("Red", "Tan", "Brown")),
    ("GB_GrandTheater_01", "Movie palace with tall sign", "theater", "1920s cinema movie marquee neon sign lights", "cream", ("White", "Tan", "Pink")),
)
CHICAGO_RIVER = (                                                      # for real corners: docs/assets/briefs/chicago-corners.md
    ("GB_WhiteOfficeWing_01", "White office building, half of a pair", "office", "1920s terracotta river skyscraper bridge", "enamel_white", ("Cream", "Gray")),
    ("GB_ButtressTower_01", "Stone tower with buttressed crown", "tower", "1920s gothic buttress crown skyscraper limestone", "linen", ("White", "Gray", "Tan")),
    ("GB_TurretTower_01", "Cream tower with turrets and dome", "tower", "1920s terracotta turret dome river skyscraper", "cream", ("White", "Tan", "Gray")),
    ("GB_GreenGoldTower_01", "Dark green tower with gold top", "tower", "1920s art-deco gold green skyscraper", "roof_green", ("Dark", "Gray", "Brown")),
)
CHICAGO_LOOP = (
    ("GB_BoardTower_01", "Stone exchange with copper roof", "tower", "1930s art-deco exchange clock skyscraper limestone", "stucco", ("White", "Gray", "Tan")),
    ("GB_RedCourtBlock_01", "Red office block round a court", "office", "1880s brick arches turret court", "rust", ("Red", "Brown", "Tan", "Gray")),
    ("GB_ColumnBank_01", "Gray bank with six columns", "bank", "1920s columns classical money", "concrete", ("White", "Cream", "Tan")),
    ("GB_GrandStore_01", "Department store with corner clock", "department-store", "1900s shop granite clock columns", "siding_grey", ("White", "Tan", "Brown")),
    ("GB_SlantTower_01", "White banded tower with slanting roof", "tower", "1980s office skyscraper diamond slant park", "paint_white", ("Gray", "Dark")),
    ("GB_ChevronTower_01", "Gray tower with gables and spire", "tower", "1990s office skyscraper chevron spire park", "siding_grey", ("White", "Dark", "Tan")),
    ("GB_WhiteShaft_01", "Plain white tower", "tower", "1970s office skyscraper tall stripes park", "enamel_white", ("Gray", "Cream")),
)
TOKYO = (
    ("GB_PencilBuilding_01", "Pencil building with blade signs", "office", "narrow signs bars neon", "office_grey", ("White", "Tan", "Dark")),
    ("GB_TokyoArcade_01", "Station-front building of shops and restaurants", "arcade", "signs screen neon shops restaurants", "porcelain", ("Gray", "Dark")),
    ("GB_MansionFlats_01", "Tiled apartment block with long balconies", "apartments", "flats mansion home balcony", "egg_brown", ("White", "Gray", "Tan")),
    ("GB_CornerKonbini_01", "Convenience store with flats above", "convenience-store", "konbini shop vending-machine apartments home", "siding_grey", ("White", "Tan", "Brown")),
    ("GB_WoodenShophouse_01", "Wooden shophouse with tiled roof", "shophouse", "traditional machiya lattice noren lantern shop", "fabric_brown", ("Dark", "Tan")),
    ("GB_TokyoOffice_01", "Office tower with helipad", "tower", "modern office skyscraper", "linen", ("Gray", "Dark", "Tan")),
)
LONDON = (
    ("GB_GeorgianTerrace_01", "Georgian terrace house", "terrace", "townhouse 1790s brick home railings", "tan_uniform", ("Brown", "Red", "Gray")),
    ("GB_StuccoTerrace_01", "White stucco terrace house", "terrace", "townhouse 1850s porch columns home railings", "label_white", ("Cream", "Pink", "Blue")),
    ("GB_VictorianTerrace_01", "Victorian terrace house", "terrace", "1880s bay-window brick home", "brick", ("Brown", "Tan")),
    ("GB_CornerPub_01", "Corner pub", "pub", "bar tavern victorian flowers sign", "fabric_red", ("Brown", "Tan", "White")),
    ("GB_LondonMansionBlock_01", "Red-brick mansion block", "apartments", "1900s flats gables home", "flannel", ("Brown", "Tan")),
    ("GB_LondonGlassTower_01", "Leaning glass office tower", "tower", "modern office skyscraper bracing", "paint_white", ("Gray", "Dark")),
)
PARIS = (
    ("GB_HaussmannBlock_01", "Stone apartment house with zinc roof", "apartments", "haussmann 1860s flats shops balcony mansard home", "stucco", ("White", "Cream", "Gray")),
    ("GB_HaussmannCorner_01", "Corner apartment house with dome and café", "apartments", "haussmann 1860s cafe flats balcony mansard home", "stucco", ("White", "Cream", "Gray")),
    ("GB_OldParisHouse_01", "Old plaster house with shutters", "house", "1700s narrow shop home chimneys", "egg_white", ("Cream", "Pink", "Yellow")),
    ("GB_ParisModernFlats_01", "Round-cornered white flats", "apartments", "1930s art-deco streamline balcony home", "porcelain", ("Cream", "Tan", "Gray")),
)
NEIGHBOURS_TOKYO = (
    ("GB_SignEdgeBuilding_01", "Narrow building with sign boxes", "office", "restaurants signs mixed-use", "paint_white", ("Gray", "Tan", "Dark")),
    ("GB_GlassSliver_01", "Narrow glass office building", "office", "modern terrace", "porcelain", ("Gray", "Dark", "Tan")),
    ("GB_SetbackFlats_01", "Narrow tiled flats that step back", "apartments", "flats balcony parking home", "wallpaper", ("White", "Gray", "Brown")),
    ("GB_WoodenShopRow_01", "Row of three old wooden shops", "shophouse", "traditional tiled-roof lattice lantern shop row", "fabric_brown", ("Dark", "Tan")),
)
NEIGHBOURS_LONDON = (
    ("GB_BrickOffices_01", "Victorian brick offices with gables", "office", "1880s victorian shops chimneys", "brick", ("Brown", "Tan")),
    ("GB_StoneCornerOffices_01", "Pale stone offices on a corner", "office", "1900s edwardian shops dome corner", "linen", ("Tan", "Gray")),
    ("GB_SixtiesOffices_01", "Plain concrete office block", "office", "1960s modernist shops", "concrete", ("White", "Tan")),
    ("GB_BrickWharf_01", "Old river warehouse", "warehouse", "1870s wharf brick hoist gables", "tan_uniform", ("Gray", "Brown")),
)
NEIGHBOURS_PARIS = (
    ("GB_BowStoneHouse_01", "Stone house with bow windows and shops", "apartments", "1900s shops awning flats balcony home", "stucco", ("White", "Cream")),
    ("GB_ShutterHouse_01", "Plaster house with gray shutters", "apartments", "1830s shops awning flats shutters home", "egg_white", ("Cream", "Yellow", "Pink")),
    ("GB_OchreBrickFlats_01", "Ocher brick flats with bays", "apartments", "1930s social-housing shops flats home", "egg_brown", ("Red", "Tan")),
)
NEIGHBOURS_LAS_VEGAS = (
    ("GB_ShopArcade_01", "Two-story shopping arcade", "store", "strip shops arcade terrace tiled-roof towers", "wallpaper", ("White", "Pink", "Cream")),
    ("GB_CasinoHall_01", "Flat casino hall", "casino", "strip gambling canopy sign roof", "stucco", ("White", "Tan", "Pink")),
    ("GB_StripSlabHotel_01", "Plain hotel slab", "hotel", "1970s strip rooms canopy sign", "label_white", ("Tan", "Pink", "Cream")),
)
NEIGHBOURS_SAN_FRANCISCO = (
    ("GB_CornerStoreFlats_01", "Corner store with flats above", "apartments", "shop grocery painted wood bay-window home", "siding_green", ("White", "Blue", "Yellow", "Pink")),
    ("GB_BrickHotelFlats_01", "Brick apartment hotel", "apartments", "1910s hotel bay-window fire-escape sign home", "brick", ("Brown", "Tan", "Gray")),
)
NEIGHBOURS_NEW_YORK = (
    ("GB_SetbackLoft_01", "Loft building with setbacks", "office", "1920s garment workshops setback water-tower", "tan_uniform", ("Red", "Brown", "Gray")),
    ("GB_TwoStoryShops_01", "Low row of shops", "store", "two-story shops taxpayer row", "fabric_brown", ("Red", "Tan", "Gray")),
)
BROOKLYN = (
    ("GB_CoffeeWarehouse_01", "Brick coffee warehouse, for a row", "warehouse", "1880s brooklyn brick arches shutters roof-garden river", "rust", ("Red", "Brown", "Tan")),
    ("GB_ClockLoft_01", "Concrete loft with clock tower", "loft", "1910s brooklyn factory clock copper river home", "linen", ("White", "Gray", "Tan")),
)
MORE_NEW_YORK = (
    ("GB_RibbonOffice_01", "Office building with bands of windows", "office", "1950s midtown brick setback", "porcelain", ("Tan", "Gray", "Cream")),
    ("GB_NarrowHotel_01", "Narrow new hotel", "hotel", "modern midtown panels rooms", "fabric_grey", ("White", "Tan", "Dark")),
)
MORE_SAN_FRANCISCO = (
    ("GB_BrickWorkshop_01", "Brick workshop with skylights", "loft", "1910s warehouse offices piers", "brick", ("Brown", "Tan", "White")),
    ("GB_CorniceOffice_01", "Tiled office building with deep cornice", "office", "1910s downtown shops water-tank", "cream", ("White", "Gray", "Tan")),
    ("GB_GarageFlats_01", "Stucco flats over garages", "apartments", "1960s balcony home hill", "siding_blue", ("White", "Yellow", "Pink", "Cream")),
)
MARINA = (
    ("GB_LagoonHall_01", "Open domed hall with curved colonnades", "monument", "1910s exhibition rotunda dome columns lagoon landmark", "wallpaper", ("Tan", "Cream", "Pink")),
    ("GB_ArchedStore_01", "Food store under an arched roof", "store", "1950s supermarket grocery glass sign pylon", "cream", ("White", "Tan", "Gray")),
)
MORE_LAS_VEGAS = (
    ("GB_RoadsideShops_01", "Low row of roadside shops", "store", "strip-mall shops signs walk", "wallpaper", ("White", "Pink", "Cream")),
    ("GB_StairFlats_01", "Two floors of flats with outside stairs", "apartments", "1980s stucco tiled-roof home", "tan_uniform", ("White", "Pink", "Cream")),
    ("GB_HotelGarage_01", "Parking deck of a hotel", "parking-garage", "strip cars ramp concrete", "stucco", ("White", "Tan", "Pink")),
)
PLACES = (("city", "city usa", CITY), ("main-street", "town main-street usa", STREET), ("town", "town lod background usa", HOUSES),
          ("new-york", "city new-york usa", NEW_YORK + NEIGHBOURS_NEW_YORK + MORE_NEW_YORK + BROOKLYN), ("new-york", "city new-york usa landmark", NEW_YORK_SQUARES + NEW_YORK_PARK),
          ("san-francisco", "city san-francisco usa", SAN_FRANCISCO + NEIGHBOURS_SAN_FRANCISCO + MORE_SAN_FRANCISCO + MARINA), ("san-francisco", "city san-francisco usa landmark", SF_CORNERS),
          ("las-vegas", "city las-vegas usa desert", LAS_VEGAS + NEIGHBOURS_LAS_VEGAS + MORE_LAS_VEGAS), ("las-vegas", "city las-vegas usa desert landmark", VEGAS_STRIP + VEGAS_DOWNTOWN),
          ("chicago", "city chicago usa", CHICAGO), ("chicago", "city chicago usa landmark", CHICAGO_RIVER + CHICAGO_LOOP),
          ("tokyo", "city tokyo japan asia", TOKYO + NEIGHBOURS_TOKYO), ("london", "city london england europe", LONDON + NEIGHBOURS_LONDON), ("paris", "city paris france europe", PARIS + NEIGHBOURS_PARIS),
          ("paris", "city paris france europe landmark", PARIS_GRAND + PARIS_RIVER),
          ("london", "city london england europe landmark", LONDON_RIVER + LONDON_CITY),
          ("tokyo", "city tokyo japan asia landmark", TOKYO_CROSSINGS + TOKYO_LANDMARKS))

PANELESS = {"GB_LagoonHall_01", "GB_StripSign_01", "GB_TriumphArch_01", "GB_CastleWall_01", "GB_LanternGate_01", "GB_FiveStoryPagoda_01"}
ASSETS_BUILDINGS = {aid: {"name": name, "type": f"building/{place}/{kind}", "tags": f"new building exterior shell {where} {words}", "group": None}
                    for place, where, rows in PLACES for aid, name, kind, words, _, _ in rows}
WALLS = {aid: wall for _, _, rows in PLACES for aid, _, _, _, wall, _ in rows}
PAINTS_BUILDINGS = {aid: {"base": "As built", "parts": {"Walls": wall, **({"Windows": GLASS} if aid not in PANELESS else {})},
                          "presets": {tint: {"set": {"Walls": TINTS[tint]}} for tint in tints if TINTS[tint] != wall}}
                    for _, _, rows in PLACES for aid, _, _, _, wall, tints in rows}
WHEELS = tuple(row for row in VEGAS_STRIP + LONDON_RIVER if row[2] == "attraction")
SCRIPTS = (("city_blocks", (CITY,)), ("town_street", (STREET, HOUSES)), ("city_types", (NEW_YORK, SAN_FRANCISCO, LAS_VEGAS)),
           ("city_chicago", (CHICAGO,)), ("city_abroad", (TOKYO, LONDON, PARIS)), ("ny_squares", (NEW_YORK_SQUARES,)), ("ny_park_midtown", (NEW_YORK_PARK,)),
           ("chicago_river", (CHICAGO_RIVER,)), ("chicago_loop", (CHICAGO_LOOP,)), ("sf_corners", (SF_CORNERS,)),
           ("vegas_strip", (tuple(row for row in VEGAS_STRIP if row not in WHEELS),)), ("vegas_downtown", (VEGAS_DOWNTOWN,)), ("big_wheels", (WHEELS,)),
           ("paris_grand", (PARIS_GRAND,)), ("paris_river", (PARIS_RIVER,)),
           ("london_river", (tuple(row for row in LONDON_RIVER if row not in WHEELS),)), ("london_city", (LONDON_CITY,)),
           ("tokyo_crossings", (TOKYO_CROSSINGS,)), ("tokyo_landmarks", (TOKYO_LANDMARKS,)),
           ("neighbours_abroad", (NEIGHBOURS_TOKYO, NEIGHBOURS_LONDON, NEIGHBOURS_PARIS)),
           ("neighbours_usa", (NEIGHBOURS_LAS_VEGAS, NEIGHBOURS_SAN_FRANCISCO, NEIGHBOURS_NEW_YORK)),
           ("brooklyn_river", (BROOKLYN,)), ("marina_green", (MARINA,)), ("neighbours_more", (MORE_NEW_YORK, MORE_SAN_FRANCISCO, MORE_LAS_VEGAS)))
BUILD_BUILDINGS = {script: {"script": f"{script}.py", "ids": [row[0] for rows in groups for row in rows]} for script, groups in SCRIPTS}
