"""Containers and street furniture (art/scripts/fresh_drums.py, fresh_boxes.py, fresh_container.py,
fresh_roadside.py, fresh_signs.py, fresh_street.py, fresh_shelter.py, fresh_tanks.py, fresh_cartons.py, fresh_baskets.py,
fresh_bins.py, fresh_signs_more.py, fresh_lights.py,
fresh_barriers.py, fresh_fences.py, fresh_posts.py, fresh_roads.py, fresh_walks.py, fresh_rail.py): how they are built, described and painted.

Plain data like catalog_rooms.py and catalog.PAINTS; catalog.py merges BUILD_STREET, ASSETS_STREET and PAINTS_STREET at its end.
"""

DRUM_GROUP = "drum"
BOX_GROUP = "moving-box"
PALLET_GROUP = "pallet"
DRUM_TYPE = "containers/drums/steel"
CARTON_TYPE = "containers/boxes/cardboard"
BOX_TYPE = "containers/boxes/"
PALLET_TYPE = "containers/pallets/wood"
TAPED_TAGS = "new box cardboard carton moving storage taped"
OPEN_TAGS = "new box cardboard carton moving open flaps"

BODY = "Body"
CARD = "Card"
INSIDE = "Inside"
LIDS = "Lids"
TAPE = "Tape"
NEW_WOOD = "New wood"
WOOD, STRINGERS = "Wood", "Stringers"
DECK, PALLET_BOARDS, CRATE_SLATS, HAMPER_WOOD, RUST_PART = "Deck boards", "Pallet boards", "Slats", "Slats and lid", "Rust patches"
NEW_STRINGERS, OLD_WOOD, OLD_STRINGERS = "New stringers", "Weathered wood", "Weathered stringers"
NEW_BEAM, OLD_BEAM = "teddy", "dead_wood"
# preset names and the swatches they stand for
BLACK_NAME, BLUE_NAME, BROWN_NAME, GREEN_NAME, GREY_NAME, RED_NAME, WHITE_NAME = "Black", "Blue", "Brown", "Green", "Gray", "Red", "White"
ORANGE_NAME, YELLOW_NAME, ORANGE = "Orange", "Yellow", "basket_orange"
TAN_NAME = "Tan"
LIME_NAME, HI_VIS, GALVANIZED = "Lime", "hi_vis", "Galvanized"
STRIPES, SLATS, BOARDS, FRAME = "Stripes", "Slats", "Boards", "Frame"
BLACK, BLUE, RED, GREEN, WHITE, GREY = "black", "truck_blue", "cloth_red", "tractor_green", "paint_white", "fabric_grey"
BROWN, YELLOW, GALV, TAN, NEW, OLD, TOTE = "fabric_brown", "paint_yellow", "metal_galv", "tan", "wood_light", "wood_grey", "office_grey"


BARRIER_TYPE = "street/barriers/"
STONE_NAME, STONE, CASE_PART = "Concrete", "concrete", "Box"
SIGN_TYPE = "street/signs/"
LIGHT_TYPE = "street/lights/"
FURNITURE_TYPE = "street/furniture/"
SIGN_GROUP = "road-sign"
NOTICE_GROUP = "traffic-sign"
POST = "Post"
CAPS = "Caps"
BANDS = "Bands"
RED_LENS, AMBER_LENS, GREEN_LENS = "Top lens", "Middle lens", "Bottom lens"


KRAFT, CRUST, FUR, IRON, TANK, SHOULDER = "Kraft", "crust", "fur_grey", "metal_dark", "Tank", "Shoulder"
DARK_WOOD, LINEN, ROOF, SOFT_BLUE = "wood_dark", "linen", "roof_green", "fabric_blue"
DARK_GREY, WEATHERED, LINER, CRADLE, KNOBS, FLAME = "Dark grey", "Weathered", "Liner", "Cradle", "Knobs", "Flame"

LAMP_TYPE, SIGNAL_TYPE = LIGHT_TYPE + "lamp-post", LIGHT_TYPE + "traffic-light"
RED_ON, AMBER_OFF, GREEN_OFF, DARK_POLE, POST_GREY = "label_red", "copper", "book_green", "office_dark", "office_grey"
RED_LIT_NAME, POLE_PART, SILVER = "Red lit", "Pole", "Silver"


def _row(name, type_, tags, group=None):
    return {"name": name, "type": type_, "tags": tags, "group": group}


DRUM_ROWS = {
    "GC_Drum_01": _row("Steel drum, closed", DRUM_TYPE, "new drum barrel metal storage industrial farm", DRUM_GROUP),
    "GC_Drum_Open_01": _row("Steel drum, open head", DRUM_TYPE, "new drum barrel metal storage industrial lid", DRUM_GROUP),
    "GC_Drum_Dented_01": _row("Steel drum, dented and rusty", DRUM_TYPE, "damaged drum barrel metal rust abandoned industrial", DRUM_GROUP),
    "GC_PropaneTank_01": _row("Propane cylinder", "containers/tanks/propane", "new propane gas cylinder grill camping"),
    "GC_FuelCan_01": _row("Fuel can", "containers/tanks/fuel-can", "new fuel gas petrol jerry can spout garage"),
    "GC_RainBarrel_01": _row("Rain barrel", "containers/tanks/rain-barrel", "new rain water barrel garden tap"),
}
BOX_ROWS = {
    "GC_Tote_01": _row("Attached-lid tote", BOX_TYPE + "tote", "new tote bin moving storage plastic warehouse"),
    "GC_Box_Small_01": _row("Moving box, small", CARTON_TYPE, TAPED_TAGS, BOX_GROUP),
    "GC_Box_Medium_01": _row("Moving box, medium", CARTON_TYPE, TAPED_TAGS, BOX_GROUP),
    "GC_Box_Large_01": _row("Moving box, large", CARTON_TYPE, TAPED_TAGS, BOX_GROUP),
    "GC_Box_Small_Open_01": _row("Moving box, small open", CARTON_TYPE, OPEN_TAGS, BOX_GROUP),
    "GC_Box_Medium_Open_01": _row("Moving box, medium open", CARTON_TYPE, OPEN_TAGS, BOX_GROUP),
    "GC_Box_Large_Open_01": _row("Moving box, large open", CARTON_TYPE, OPEN_TAGS, BOX_GROUP),
    "GC_MilkCrate_01": _row("Milk crate", BOX_TYPE + "crate", "new crate milk plastic storage dairy"),
    "GC_Pallet_01": _row("Wooden pallet", PALLET_TYPE, "new pallet wood warehouse freight shipping", PALLET_GROUP),
    "GC_PalletStack_01": _row("Pallet stack", PALLET_TYPE, "weathered pallet wood warehouse freight stack", PALLET_GROUP),
    "GC_Footlocker_01": _row("Footlocker", "containers/cases/footlocker", "new trunk chest military army storage"),
    "GC_ToolChest_01": _row("Rolling tool chest", "containers/cases/tool-chest", "new tool chest drawers wheels garage workshop"),
    "GC_RecyclingBin_01": _row("Wheeled recycling cart", "containers/bins/recycling", "new recycling bin cart wheels curb waste"),
}
CONTAINER_ROWS = {
    "GC_ShippingContainer_01": _row("Shipping container, 20 ft", "containers/freight/shipping-container", "new container cargo freight shipping doors industrial"),
    "GC_ShippingContainer_Rusty_01": _row("Shipping container, 20 ft, rusty", "containers/freight/shipping-container",
                                          "damaged container cargo freight rust dented abandoned doors"),
}
TANK_ROWS = {
    "GC_Drum_Plastic_01": _row("Plastic drum", "containers/drums/plastic", "new drum barrel plastic water chemical"),
    "GC_DrumRack_01": _row("Drum rack with two drums", "containers/drums/rack", "new drum barrel rack cradle tap oil workshop"),
    "GC_OilTank_01": _row("Heating oil tank", "containers/tanks/heating-oil", "new oil fuel tank heating basement legs"),
    "GC_PropaneTank_Large_01": _row("Large propane tank", "containers/tanks/propane", "new propane gas tank farm heating dome"),
    "GC_GasCylinder_01": _row("Gas cylinder", "containers/tanks/gas-cylinder", "new gas cylinder welding oxygen workshop"),
    "GC_OilCan_01": _row("Oil can and funnel", "containers/tanks/oil-can", "new oil can oiler spout funnel garage"),
}
CARTON_ROWS = {
    "GC_AmmoCan_01": _row("Ammo can", "containers/cases/ammo-can", "new ammo ammunition can steel military box"),
    "GC_Box_Crushed_01": _row("Cardboard box, crushed", CARTON_TYPE, "damaged box cardboard carton crushed damp"),
    "GC_Parcel_01": _row("Parcel", CARTON_TYPE, "new parcel package box mail delivery tape"),
    "GC_BoxStack_01": _row("Stack of boxes", CARTON_TYPE, "new box cardboard stack pile moving storage"),
    "GC_PalletLoad_01": _row("Wrapped pallet load", "containers/pallets/load", "new pallet load boxes stretch wrap freight warehouse"),
    "GC_ProduceCrate_01": _row("Produce crate", BOX_TYPE + "crate", "new crate slatted fruit vegetable field market"),
    "GC_StorageBox_01": _row("Storage box with latches", BOX_TYPE + "storage", "new storage box tub plastic lid latch clear"),
}
ROADSIDE_ROWS = {
    "GR_TrafficCone_01": _row("Traffic cone", BARRIER_TYPE + "cone", "new cone traffic road works safety"),
    "GR_Barricade_01": _row("Folding barricade", BARRIER_TYPE + "barricade", "new barricade road works stripes lamp closed"),
    "GR_JerseyBarrier_01": _row("Concrete road barrier", BARRIER_TYPE + "jersey", "weathered barrier concrete jersey highway road"),
    "GR_Bollard_01": _row("Steel bollard", BARRIER_TYPE + "bollard", "new bollard post parking pipe"),
    "GR_FireHydrant_01": _row("Fire hydrant", "street/utilities/fire-hydrant", "new fire hydrant water firefighting chains"),
}
SIGN_ROWS = {
    "GR_Sign_Stop_01": _row("Stop sign", SIGN_TYPE + "stop", "new sign road traffic stop octagon", SIGN_GROUP),
    "GR_Sign_Yield_01": _row("Yield sign", SIGN_TYPE + "yield", "new sign road traffic yield give way triangle", SIGN_GROUP),
    "GR_Sign_Curve_01": _row("Curve warning sign", SIGN_TYPE + "warning", "new sign road traffic curve bend warning diamond", SIGN_GROUP),
    "GR_Sign_DoNotEnter_01": _row("Do not enter sign", SIGN_TYPE + "do-not-enter", "new sign road traffic do not enter wrong way", NOTICE_GROUP),
    "GR_Sign_SpeedLimit_01": _row("Speed limit sign", SIGN_TYPE + "speed-limit", "new sign road traffic speed limit 25", NOTICE_GROUP),
    "GR_Sign_OneWay_01": _row("One way sign", SIGN_TYPE + "one-way", "new sign road traffic one way arrow", NOTICE_GROUP),
    "GR_Sign_NoParking_01": _row("No parking sign", SIGN_TYPE + "no-parking", "new sign road traffic no parking kerb", NOTICE_GROUP),
    "GR_Sign_Crossing_01": _row("Pedestrian crossing sign", SIGN_TYPE + "warning", "new sign road traffic pedestrian crossing walking diamond", NOTICE_GROUP),
}
FURNITURE_ROWS = {
    "GR_StreetLamp_01": _row("Lantern street lamp", LAMP_TYPE, "new lamp post lantern street light victorian cast iron"),
    "GR_TrafficLight_01": _row("Traffic light", SIGNAL_TYPE, "new traffic light signal road crossing", "traffic-light"),
    "GR_ParkingMeter_01": _row("Parking meter", FURNITURE_TYPE + "parking-meter", "new parking meter coin kerb"),
    "GR_ParkBench_01": _row("Park bench", FURNITURE_TYPE + "bench", "new bench park seat slats cast iron"),
}
SHELTER_ROWS = {
    "GR_CollectionBox_01": _row("Mail collection box", FURNITURE_TYPE + "mail-box", "new mail post box letter collection"),
    "GR_BusShelter_01": _row("Bus stop shelter", FURNITURE_TYPE + "bus-shelter", "new bus stop shelter bench transit glass"),
}
BASKET_ROWS = {
    "GC_LaundryCart_01": _row("Laundry cart", "containers/baskets/laundry-cart", "new laundry cart canvas trolley castors hotel"),
    "GC_Hamper_01": _row("Laundry hamper with lid", "containers/baskets/hamper", "new hamper laundry slatted liner lid bathroom"),
    "GC_FirewoodBasket_01": _row("Firewood cradle", "containers/baskets/firewood", "new firewood logs hoop cradle iron hearth"),
    "GC_FlowerPots_01": _row("Terracotta flower pots", "containers/baskets/flower-pots", "new flower pots terracotta saucer garden planter"),
    "GC_CharcoalBag_01": _row("Bag of charcoal", "containers/bags/charcoal", "new charcoal bag paper sack grill barbecue"),
}
BIN_ROWS = {
    "GC_CompostBin_01": _row("Compost bin", "containers/bins/compost", "new compost bin slots lid hatch garden"),
    "GC_NewsBox_01": _row("Newspaper box", FURNITURE_TYPE + "news-box", "new newspaper box vending coin street"),
    "GC_RecyclingTub_01": _row("Curbside recycling tub", "containers/bins/recycling", "new recycling tub bottles cans curb waste"),
    "GR_LitterBin_01": _row("Street litter bin", FURNITURE_TYPE + "litter-bin", "new litter trash bin street slats dome park"),
}
SIGN_MORE_ROWS = {
    "GR_RailCrossing_01": _row("Railroad crossing signal", SIGN_TYPE + "rail-crossing", "new railroad railway rail crossing crossbuck lamps bell"),
    "GR_StreetSign_01": _row("Street name post", SIGN_TYPE + "street-name", "new street name sign post blades blank"),
    "GR_Sign_Yard_01": _row("No trespassing sign", SIGN_TYPE + "yard", "new sign yard no trespassing hand stake keep out"),
    "GR_Sign_Warning_01": _row("Radiation warning sign", SIGN_TYPE + "yard", "new sign radiation warning trefoil hazard stake"),
    "GR_FlagPole_01": _row("Flag pole with US flag", FURNITURE_TYPE + "flag-pole", "new flag pole us american stars stripes"),
}
LIGHT_ROWS = {
    "GR_StreetLamp_Arm_01": _row("Road lamp on an arm", LAMP_TYPE, "new lamp post street light road arm highway"),
    "GR_StreetLamp_Double_01": _row("Double globe lamp post", LAMP_TYPE, "new lamp post street light globe park two"),
    "GR_TrafficLight_Arm_01": _row("Traffic light on a mast arm", SIGNAL_TYPE, "new traffic light signal mast arm intersection"),
    "GR_TrafficLight_Hanging_01": _row("Hanging traffic light", SIGNAL_TYPE, "new traffic light signal hanging wire"),
    "GR_ParkingMeter_Double_01": _row("Double parking meter", FURNITURE_TYPE + "parking-meter", "new parking meter double coin kerb"),
}
FENCE_TYPE = "street/fences/"
BARRIER_ROWS = {
    "GR_TrafficDrum_01": _row("Traffic drum", BARRIER_TYPE + "drum", "new traffic drum barrel road works construction"),
    "GR_Barricade_Wide_01": _row("Wide road barricade", BARRIER_TYPE + "barricade", "new barricade road closed stripes sandbag works"),
    "GR_Barrier_Plastic_01": _row("Water-filled barrier", BARRIER_TYPE + "plastic", "new barrier plastic water filled road works"),
    "GR_Delineator_01": _row("Delineator post", BARRIER_TYPE + "delineator", "new delineator post lane marker road works"),
    "GR_CrowdBarrier_01": _row("Crowd control barrier", BARRIER_TYPE + "crowd", "new crowd control barrier event queue steel"),
    "GR_GuardRail_01": _row("Highway guard rail", BARRIER_TYPE + "guard-rail", "new guard rail highway road steel beam"),
}
FENCE_ROWS = {
    "GR_Fence_Picket_01": _row("Picket fence", FENCE_TYPE + "picket", "new fence picket yard garden wood panel"),
    "GR_Fence_Picket_Gate_01": _row("Picket gate", FENCE_TYPE + "picket", "new fence gate picket yard garden latch"),
    "GR_Fence_ChainLink_01": _row("Chain link fence", FENCE_TYPE + "chain-link", "new fence chain link wire mesh security panel"),
    "GR_Fence_ChainLink_Gate_01": _row("Chain link gate", FENCE_TYPE + "chain-link", "new fence gate chain link wire mesh latch"),
    "GR_Fence_Privacy_01": _row("Privacy fence", FENCE_TYPE + "privacy", "new fence privacy wood boards yard panel"),
}
POST_ROWS = {
    "GR_Bollard_Classic_01": _row("Classic iron bollard", BARRIER_TYPE + "bollard", "new bollard post cast iron ring victorian"),
    "GR_Bollards_Chain_01": _row("Bollards with chain", BARRIER_TYPE + "bollard", "new bollard post chain cast iron barrier"),
    "GR_Turnstile_01": _row("Tripod turnstile", FURNITURE_TYPE + "turnstile", "new turnstile gate entry tripod ticket station"),
    "GR_Bench_Backless_01": _row("Backless slat bench", FURNITURE_TYPE + "bench", "new bench seat slats steel park locker"),
    "GR_Bench_Concrete_01": _row("Concrete bench", FURNITURE_TYPE + "bench", "new bench seat concrete stone plaza"),
}
ROAD_TYPE, WALK_TYPE, RAIL_TYPE = "street/roads/road", "street/roads/sidewalk", "street/rail/"
GROUND_TYPE, BRIDGE_TYPE = "street/ground/", "street/bridges/"
ROAD_ROWS = {
    "GR_Road_Straight_01": _row("Road, straight", ROAD_TYPE, "new road street asphalt straight modular"),
    "GR_Road_Straight_Worn_01": _row("Road, straight, worn", ROAD_TYPE, "weathered road street asphalt cracks patches modular"),
    "GR_Road_Crosswalk_01": _row("Road with crosswalk", ROAD_TYPE, "new road street crosswalk zebra crossing stop-line modular"),
    "GR_Road_Corner_01": _row("Road, corner", ROAD_TYPE, "new road street corner curve bend modular"),
    "GR_Road_T_01": _row("Road, T junction", ROAD_TYPE, "new road street junction intersection sidewalk modular"),
    "GR_Road_Crossroads_01": _row("Road, crossroads", ROAD_TYPE, "new road street crossroads intersection sidewalk modular"),
    "GR_Road_Manhole_01": _row("Road with manhole", ROAD_TYPE, "new road street manhole sewer shaft cover modular"),
    "GR_Road_RailCrossing_01": _row("Road with railroad crossing", ROAD_TYPE, "new road rail railroad railway level crossing track modular"),
}
WALK_ROWS = {
    "GR_Sidewalk_01": _row("Sidewalk", WALK_TYPE, "new sidewalk pavement curb kerb modular"),
    "GR_Sidewalk_Ramp_01": _row("Sidewalk with curb ramp", WALK_TYPE, "new sidewalk curb ramp dropped wheelchair modular"),
    "GR_Sidewalk_Driveway_01": _row("Sidewalk with driveway apron", WALK_TYPE, "new sidewalk driveway apron curb modular"),
    "GR_Sidewalk_Inner_01": _row("Sidewalk, inner corner", WALK_TYPE, "new sidewalk corner curve curb modular"),
    "GR_Sidewalk_Outer_01": _row("Sidewalk, outer corner", WALK_TYPE, "new sidewalk corner curve curb modular"),
    "GR_Sidewalk_Drain_01": _row("Sidewalk with storm inlet", WALK_TYPE, "new sidewalk drain storm inlet sewer curb modular"),
    "GR_Sidewalk_RailCrossing_01": _row("Sidewalk with railroad crossing", WALK_TYPE, "new sidewalk rail railroad railway level crossing track modular"),
    "GR_Drive_Gravel_01": _row("Gravel drive", GROUND_TYPE + "drive", "weathered gravel drive driveway track rural modular"),
    "GR_SpeedBump_01": _row("Speed bump", GROUND_TYPE + "speed-bump", "new speed bump hump rubber parking road"),
    "GR_WheelStop_01": _row("Wheel stop", GROUND_TYPE + "wheel-stop", "new wheel stop parking concrete block"),
    "GR_ManholeCover_01": _row("Manhole cover", GROUND_TYPE + "manhole", "new manhole cover iron sewer utility"),
    "GR_StormGrate_01": _row("Storm drain grate", GROUND_TYPE + "drain", "new storm drain grate grating iron sewer"),
}
RAIL_ROWS = {
    "GR_RailTrack_01": _row("Railroad track", RAIL_TYPE + "track", "new rail railroad railway track ties sleepers ballast modular"),
    "GR_RailBuffer_01": _row("Track bumper", RAIL_TYPE + "buffer", "new rail railroad railway buffer bumper stop end track"),
    "GR_RailGate_01": _row("Railroad crossing gate", RAIL_TYPE + "gate", "new rail railroad railway level crossing gate barrier arm lamps"),
    "GR_Footbridge_01": _row("Timber footbridge", BRIDGE_TYPE + "footbridge", "new bridge footbridge timber wooden handrail park"),
    "GR_Culvert_01": _row("Pipe culvert", BRIDGE_TYPE + "culvert", "weathered culvert pipe drain headwall ditch"),
}
ASSETS_STREET = {**DRUM_ROWS, **TANK_ROWS, **BOX_ROWS, **CARTON_ROWS, **CONTAINER_ROWS, **ROADSIDE_ROWS, **SIGN_ROWS, **FURNITURE_ROWS, **SHELTER_ROWS, **BASKET_ROWS, **BIN_ROWS, **SIGN_MORE_ROWS, **LIGHT_ROWS,
                 **BARRIER_ROWS, **FENCE_ROWS, **POST_ROWS,
                 **ROAD_ROWS, **WALK_ROWS, **RAIL_ROWS}


def _group(script, rows):
    return {"script": script, "ids": list(rows)}


BUILD_STREET = {
    "street_drums": _group("fresh_drums.py", DRUM_ROWS),
    "street_boxes": _group("fresh_boxes.py", BOX_ROWS),
    "street_tanks": _group("fresh_tanks.py", TANK_ROWS),
    "street_cartons": _group("fresh_cartons.py", CARTON_ROWS),
    "street_container": _group("fresh_container.py", CONTAINER_ROWS),
    "street_roadside": _group("fresh_roadside.py", ROADSIDE_ROWS),
    "street_signs": _group("fresh_signs.py", SIGN_ROWS),
    "street_furniture": _group("fresh_street.py", FURNITURE_ROWS),
    "street_shelter": _group("fresh_shelter.py", SHELTER_ROWS),
    "street_baskets": _group("fresh_baskets.py", BASKET_ROWS),
    "street_bins": _group("fresh_bins.py", BIN_ROWS),
    "street_signs_more": _group("fresh_signs_more.py", SIGN_MORE_ROWS),
    "street_lights": _group("fresh_lights.py", LIGHT_ROWS),
    "street_barriers": _group("fresh_barriers.py", BARRIER_ROWS),
    "street_fences": _group("fresh_fences.py", FENCE_ROWS),
    "street_posts": _group("fresh_posts.py", POST_ROWS),
    "street_roads": _group("fresh_roads.py", ROAD_ROWS),
    "street_walks": _group("fresh_walks.py", WALK_ROWS),
    "street_rail": _group("fresh_rail.py", RAIL_ROWS),
}


def _paint(base, parts, presets):
    """A PAINTS entry; presets = {name: {part: swatch}}."""
    return {"base": base, "parts": parts, "presets": {name: {"set": swatches} for name, swatches in presets.items()}}


def _bodies(*choices, part=BODY):
    """Presets that repaint one part: (preset name, swatch) pairs."""
    return {name: {part: swatch} for name, swatch in choices}


_DRUM_COLOURS = ((BLACK_NAME, BLACK), (RED_NAME, RED), (GREEN_NAME, GREEN), (WHITE_NAME, WHITE), (GREY_NAME, GREY))
_CRATE_COLOURS = ((BLUE_NAME, BLUE), (BLACK_NAME, BLACK), (GREEN_NAME, GREEN), (GREY_NAME, GREY), (ORANGE_NAME, ORANGE))
_TAPED = _paint(KRAFT, {CARD: TAN, TAPE: CRUST}, {WHITE_NAME: {CARD: WHITE, TAPE: FUR}, "Dark": {CARD: BROWN, TAPE: TAN}})
_OPEN = _paint(KRAFT, {CARD: TAN, INSIDE: "wallpaper"}, {WHITE_NAME: {CARD: WHITE, INSIDE: LINEN},
                                                               "Dark": {CARD: BROWN, INSIDE: TAN}})
_CONTAINER = _paint("Rust red", {BODY: "barn_red", "Floor": DARK_WOOD, "Locking bars": GALV},
                    _bodies((BLUE_NAME, BLUE), (GREEN_NAME, GREEN), (GREY_NAME, GREY), (ORANGE_NAME, ORANGE), (WHITE_NAME, WHITE)))

_SIGN = _paint("Metal post", {POST: POST_GREY}, {"Green post": {POST: GREEN}})
_NEW_SIGN = _paint("Metal post", {POST: POST_GREY}, _bodies((GREEN_NAME, GREEN), (BLACK_NAME, BLACK), (BROWN_NAME, BROWN), part=POST))
_STAKE = _paint("Pine stake", {"Stake": NEW}, _bodies((WEATHERED, OLD), ("Dark stain", DARK_WOOD), (WHITE_NAME, WHITE), part="Stake"))
_POLE_COLOURS = ((BLACK_NAME, BLACK), (GREEN_NAME, GREEN), (GREY_NAME, GREY), (BROWN_NAME, BROWN))
_SIGNAL_PRESETS = {"Amber lit": {RED_LENS: "book_red", AMBER_LENS: "glow_amber"},
                   "Green lit": {RED_LENS: "book_red", GREEN_LENS: "glow_green"},
                   "Black head": {BODY: BLACK}, "Green head": {BODY: GREEN}}
_STREET_COLOURS = ((RED_NAME, RED), (GREEN_NAME, GREEN), (GREY_NAME, GREY))
_PICKET = _paint(WHITE_NAME, {BODY: WHITE}, _bodies((BROWN_NAME, BROWN), (GREEN_NAME, GREEN), (GREY_NAME, GREY)))
_WIRE = _paint(GALVANIZED, {BODY: GALV}, _bodies((BLACK_NAME, BLACK), (GREEN_NAME, GREEN)))
_BOLLARD = _paint(BLACK_NAME, {BODY: BLACK}, _bodies((GREEN_NAME, GREEN), (GREY_NAME, GREY), (RED_NAME, RED)))

PAINTS_STREET = {
    "GR_TrafficCone_01": _paint(ORANGE_NAME, {BODY: ORANGE}, _bodies((LIME_NAME, HI_VIS), (YELLOW_NAME, YELLOW))),
    "GR_Barricade_01": _paint(ORANGE_NAME, {STRIPES: ORANGE}, _bodies((RED_NAME, RED), (YELLOW_NAME, YELLOW), part=STRIPES)),
    "GR_JerseyBarrier_01": _paint(STONE_NAME, {BODY: STONE},
                                  _bodies((WHITE_NAME, WHITE), (ORANGE_NAME, ORANGE), (YELLOW_NAME, YELLOW))),
    "GR_Bollard_01": _paint(YELLOW_NAME, {BODY: YELLOW, BANDS: BLACK},
                            {WHITE_NAME: {BODY: WHITE, BANDS: RED}, BLACK_NAME: {BODY: BLACK, BANDS: YELLOW},
                             RED_NAME: {BODY: RED, BANDS: WHITE}, GREY_NAME: {BODY: GREY, BANDS: BLACK}}),
    "GR_FireHydrant_01": _paint(RED_NAME, {BODY: RED, CAPS: "fabric_red"},
                                {YELLOW_NAME: {BODY: YELLOW, CAPS: YELLOW}, SILVER: {BODY: GALV, CAPS: GALV},
                                 "White with blue caps": {BODY: WHITE, CAPS: BLUE}, GREEN_NAME: {BODY: GREEN, CAPS: GREEN}}),
    "GR_Sign_Stop_01": _SIGN, "GR_Sign_Yield_01": _SIGN, "GR_Sign_Curve_01": _SIGN,
    "GR_StreetLamp_01": _paint(BLACK_NAME, {BODY: BLACK}, _bodies((GREEN_NAME, GREEN), (GREY_NAME, GREY), (BROWN_NAME, BROWN))),
    "GR_TrafficLight_01": _paint(RED_LIT_NAME, {BODY: YELLOW, RED_LENS: RED_ON, AMBER_LENS: AMBER_OFF, GREEN_LENS: GREEN_OFF,
                                             POST: DARK_POLE},
                                 _SIGNAL_PRESETS),
    "GR_ParkingMeter_01": _paint(DARK_GREY, {BODY: IRON}, _bodies((GREY_NAME, GREY), (GREEN_NAME, GREEN), (BLUE_NAME, BLUE),
                                                                          (RED_NAME, RED))),
    "GR_ParkBench_01": _paint(WOOD, {SLATS: NEW}, _bodies(*_STREET_COLOURS, part=SLATS)),
    "GR_CollectionBox_01": _paint(BLUE_NAME, {BODY: BLUE}, _bodies(*_STREET_COLOURS)),
    "GR_BusShelter_01": _paint(DARK_GREY, {BODY: IRON}, _bodies((GREEN_NAME, GREEN), (BLUE_NAME, BLUE), (WHITE_NAME, WHITE),
                                                                        (GREY_NAME, GREY))),
    "GC_Drum_01": _paint(BLUE_NAME, {BODY: BLUE}, _bodies(*_DRUM_COLOURS)),
    "GC_Drum_Open_01": _paint(BLACK_NAME, {BODY: BLACK, "Ring": GALV},
                              _bodies((BLUE_NAME, BLUE), (RED_NAME, RED), (GREEN_NAME, GREEN), (GREY_NAME, GREY))),
    "GC_Drum_Dented_01": _paint(BLUE_NAME, {BODY: BLUE, RUST_PART: "rust"}, _bodies(*_DRUM_COLOURS)),
    "GC_PropaneTank_01": _paint(WHITE_NAME, {BODY: WHITE}, _bodies((GREY_NAME, GREY), (GREEN_NAME, GREEN))),
    "GC_FuelCan_01": _paint("Gasoline", {BODY: RED, "Spout cap": YELLOW},
                            {"Diesel": {BODY: YELLOW, "Spout cap": BLACK}, "Kerosene": {BODY: BLUE}}),
    "GC_RainBarrel_01": _paint(GREEN_NAME, {BODY: ROOF}, _bodies((BROWN_NAME, BROWN), (BLACK_NAME, BLACK), ("Terracotta", "terracotta"),
                                                                     (GREY_NAME, GREY))),
    "GC_Tote_01": _paint("Gray and blue", {BODY: TOTE, LIDS: BLUE},
                         {GREEN_NAME: {BODY: TOTE, LIDS: GREEN}, RED_NAME: {BODY: TOTE, LIDS: RED},
                          BLACK_NAME: {BODY: BLACK, LIDS: BLACK}}),
    "GC_Box_Small_01": _TAPED, "GC_Box_Medium_01": _TAPED, "GC_Box_Large_01": _TAPED,
    "GC_Box_Small_Open_01": _OPEN, "GC_Box_Medium_Open_01": _OPEN, "GC_Box_Large_Open_01": _OPEN,
    "GC_MilkCrate_01": _paint(RED_NAME, {BODY: RED}, _bodies(*_CRATE_COLOURS)),
    "GC_Pallet_01": _paint(NEW_WOOD, {DECK: NEW, STRINGERS: NEW_BEAM},
                           {WEATHERED: {DECK: OLD, STRINGERS: OLD_BEAM}, BLUE_NAME: {DECK: BLUE, STRINGERS: BLUE}}),
    "GC_PalletStack_01": _paint("Mixed", {NEW_WOOD: NEW, OLD_WOOD: OLD, NEW_STRINGERS: NEW_BEAM, OLD_STRINGERS: OLD_BEAM},
                                {"All new": {OLD_WOOD: NEW, OLD_STRINGERS: NEW_BEAM}, "All weathered": {NEW_WOOD: OLD, NEW_STRINGERS: OLD_BEAM}}),
    "GC_Footlocker_01": _paint("Army green", {BODY: "fabric_green", "Metal trim": GALV},
                               _bodies((BLACK_NAME, BLACK), (BLUE_NAME, BLUE), (BROWN_NAME, BROWN))),
    "GC_ToolChest_01": _paint(RED_NAME, {BODY: RED, "Handles": GALV},
                              _bodies((BLUE_NAME, BLUE), (BLACK_NAME, BLACK), (YELLOW_NAME, YELLOW), (GREY_NAME, GREY))),
    "GC_RecyclingBin_01": _paint(BLUE_NAME, {BODY: BLUE, "Lid": "label_blue"},
                                 {GREEN_NAME: {BODY: GREEN, "Lid": GREEN}, "Black with yellow lid": {BODY: BLACK, "Lid": YELLOW},
                                  BROWN_NAME: {BODY: BROWN, "Lid": BROWN}}),
    "GC_ShippingContainer_01": _CONTAINER,
    "GC_ShippingContainer_Rusty_01": _paint("Faded blue", {BODY: SOFT_BLUE, "Floor": DARK_WOOD, "Locking bars": GALV, RUST_PART: "rust"},
                                            _bodies(("Rust red", "barn_red"), (GREEN_NAME, GREEN), (GREY_NAME, GREY),
                                                    (ORANGE_NAME, ORANGE), (WHITE_NAME, WHITE))),
    "GC_Drum_Plastic_01": _paint(BLUE_NAME, {BODY: BLUE, "Bungs": WHITE},
                                 {WHITE_NAME: {BODY: WHITE, "Bungs": BLACK}, BLACK_NAME: {BODY: BLACK}, RED_NAME: {BODY: RED},
                                  GREEN_NAME: {BODY: GREEN}}),
    "GC_DrumRack_01": _paint(BLUE_NAME, {"Drums": BLUE, "Rack": IRON, "Faucet levers": RED},
                             _bodies((BLACK_NAME, BLACK), (GREEN_NAME, GREEN), (GREY_NAME, GREY), ("Orange", ORANGE), part="Drums")),
    "GC_OilTank_01": _paint(GREY_NAME, {TANK: GREY, "Legs and pipes": IRON},
                            _bodies((BLACK_NAME, BLACK), (GREEN_NAME, GREEN), (RED_NAME, RED), (WHITE_NAME, WHITE), part=TANK)),
    "GC_PropaneTank_Large_01": _paint(WHITE_NAME, {TANK: WHITE, "Saddles": IRON},
                                      _bodies((GREY_NAME, GREY), (GREEN_NAME, GREEN), (SILVER, GALV), part=TANK)),
    "GC_GasCylinder_01": _paint("Green and white", {BODY: GREEN, SHOULDER: WHITE},
                                {"Black and white": {BODY: BLACK}, RED_NAME: {BODY: RED, SHOULDER: RED},
                                 "Black and brown": {BODY: BLACK, SHOULDER: BROWN}, GREY_NAME: {BODY: GREY, SHOULDER: GREY}}),
    "GC_OilCan_01": _paint(RED_NAME, {"Can": RED, "Funnel": GALV},
                           _bodies((GREEN_NAME, GREEN), (BLUE_NAME, BLUE), (BLACK_NAME, BLACK), (YELLOW_NAME, YELLOW), part="Can")),
    "GC_AmmoCan_01": _paint("Army green", {BODY: ROOF, "Fittings": IRON},
                            _bodies((GREY_NAME, GREY), (TAN_NAME, TAN), (BLACK_NAME, BLACK), (BROWN_NAME, BROWN))),
    "GC_Box_Crushed_01": _paint(KRAFT, {CARD: TAN, TAPE: CRUST},
                                {WHITE_NAME: {CARD: WHITE, TAPE: FUR}, "Pale": {CARD: LINEN, TAPE: TAN}}),
    "GC_Parcel_01": _TAPED, "GC_BoxStack_01": _TAPED,
    "GC_PalletLoad_01": _paint(KRAFT, {CARD: TAN, TAPE: CRUST, PALLET_BOARDS: NEW, STRINGERS: NEW_BEAM},
                               {"White boxes": {CARD: WHITE, TAPE: FUR}, "Old pallet": {PALLET_BOARDS: OLD, STRINGERS: OLD_BEAM},
                                "Blue pallet": {PALLET_BOARDS: BLUE, STRINGERS: BLUE}}),
    "GC_ProduceCrate_01": _paint(NEW_WOOD, {CRATE_SLATS: NEW},
                                 _bodies((WEATHERED, OLD), (GREEN_NAME, GREEN), (RED_NAME, RED), (BLUE_NAME, BLUE), part=CRATE_SLATS)),
    "GC_StorageBox_01": _paint(BLUE_NAME, {"Lid": BLUE},
                               _bodies((RED_NAME, RED), (GREEN_NAME, GREEN), (BLACK_NAME, BLACK), (GREY_NAME, GREY), part="Lid")),
    "GC_LaundryCart_01": _paint("Natural canvas", {"Canvas": LINEN, FRAME: GALV},
                                _bodies((BLUE_NAME, SOFT_BLUE), (GREEN_NAME, "fabric_green"), (RED_NAME, RED), (GREY_NAME, GREY), part="Canvas")),
    "GC_Hamper_01": _paint("Natural wood", {HAMPER_WOOD: NEW, LINER: "paper"},
                           {"Dark stain": {HAMPER_WOOD: DARK_WOOD}, WHITE_NAME: {HAMPER_WOOD: WHITE, LINER: SOFT_BLUE},
                            WEATHERED: {HAMPER_WOOD: OLD, LINER: LINEN}}),
    "GC_FirewoodBasket_01": _paint("Black iron", {CRADLE: IRON, KNOBS: "golden"},
                                   {BLACK_NAME: {CRADLE: BLACK}, "Copper": {KNOBS: AMBER_OFF}, GREY_NAME: {CRADLE: GREY, KNOBS: GREY}}),
    "GC_FlowerPots_01": _paint("Terracotta", {"Pots": "terracotta"},
                               _bodies((WHITE_NAME, WHITE), (GREY_NAME, GREY), (BLUE_NAME, BLUE), (BROWN_NAME, BROWN), part="Pots")),
    "GC_CharcoalBag_01": _paint("Kraft paper", {"Bag": "teddy", FLAME: RED_ON},
                                {BLACK_NAME: {"Bag": BLACK, FLAME: ORANGE}, WHITE_NAME: {"Bag": WHITE},
                                 BLUE_NAME: {"Bag": BLUE, FLAME: YELLOW}}),
    "GC_CompostBin_01": _paint(GREEN_NAME, {BODY: ROOF, "Lid and hatch": BLACK},
                               {BLACK_NAME: {BODY: BLACK, "Lid and hatch": GREY}, BROWN_NAME: {BODY: BROWN},
                                GREY_NAME: {BODY: GREY}}),
    "GC_NewsBox_01": _paint(BLUE_NAME, {BODY: "label_blue"},
                            _bodies((RED_NAME, RED), (GREEN_NAME, GREEN), (YELLOW_NAME, YELLOW), (BLACK_NAME, BLACK))),
    "GC_RecyclingTub_01": _paint(BLUE_NAME, {BODY: BLUE},
                                 _bodies((GREEN_NAME, GREEN), (BLACK_NAME, BLACK), (GREY_NAME, GREY), (RED_NAME, RED))),
    "GR_LitterBin_01": _paint(GREEN_NAME, {BODY: GREEN},
                              _bodies((DARK_GREY, IRON), (BLUE_NAME, BLUE), (BROWN_NAME, BROWN), (RED_NAME, RED))),
    "GR_Sign_DoNotEnter_01": _NEW_SIGN, "GR_Sign_SpeedLimit_01": _NEW_SIGN, "GR_Sign_OneWay_01": _NEW_SIGN,
    "GR_Sign_NoParking_01": _NEW_SIGN, "GR_Sign_Crossing_01": _NEW_SIGN, "GR_StreetSign_01": _paint(SILVER + " post", {POST: GALV}, _bodies((GREEN_NAME, GREEN), (BLACK_NAME, BLACK), (BROWN_NAME, BROWN), part=POST)),
    "GR_Sign_Yard_01": _STAKE, "GR_Sign_Warning_01": _STAKE,
    "GR_RailCrossing_01": _paint(SILVER + " post", {POST: GALV}, _bodies((WHITE_NAME, WHITE), (BLACK_NAME, BLACK), (GREY_NAME, GREY), part=POST)),
    "GR_FlagPole_01": _paint(SILVER + " pole", {POLE_PART: GALV, "Ball": "golden"},
                             {WHITE_NAME: {POLE_PART: WHITE}, BLACK_NAME: {POLE_PART: BLACK}, "Bronze": {POLE_PART: AMBER_OFF},
                              SILVER + " ball": {"Ball": GALV}}),
    "GR_StreetLamp_Arm_01": _paint(DARK_GREY, {POST: DARK_POLE}, _bodies((SILVER, GALV), *_POLE_COLOURS, part=POST)),
    "GR_StreetLamp_Double_01": _paint(DARK_GREY, {POST: DARK_POLE}, _bodies(*_POLE_COLOURS, part=POST)),
    "GR_TrafficLight_Arm_01": _paint(RED_LIT_NAME, {BODY: YELLOW, RED_LENS: RED_ON, AMBER_LENS: AMBER_OFF, GREEN_LENS: GREEN_OFF,
                                                 POST: DARK_POLE}, _SIGNAL_PRESETS),
    "GR_TrafficLight_Hanging_01": _paint(RED_LIT_NAME, {BODY: YELLOW, RED_LENS: RED_ON, AMBER_LENS: AMBER_OFF,
                                                     GREEN_LENS: GREEN_OFF}, _SIGNAL_PRESETS),
    "GR_ParkingMeter_Double_01": _paint(DARK_GREY, {BODY: IRON}, _bodies((GREY_NAME, GREY), (GREEN_NAME, GREEN), (BLUE_NAME, BLUE))),
    "GR_TrafficDrum_01": _paint(ORANGE_NAME, {BODY: ORANGE, BANDS: WHITE}, _bodies((LIME_NAME, HI_VIS), (YELLOW_NAME, YELLOW))),
    "GR_Barricade_Wide_01": _paint(ORANGE_NAME, {STRIPES: ORANGE}, _bodies((RED_NAME, RED), (YELLOW_NAME, YELLOW), part=STRIPES)),
    "GR_Barrier_Plastic_01": _paint(ORANGE_NAME, {BODY: ORANGE}, _bodies((WHITE_NAME, WHITE), (RED_NAME, RED), (YELLOW_NAME, YELLOW))),
    "GR_Delineator_01": _paint(ORANGE_NAME, {BODY: ORANGE, BANDS: WHITE}, _bodies((LIME_NAME, HI_VIS), (YELLOW_NAME, YELLOW))),
    "GR_CrowdBarrier_01": _paint(GALVANIZED, {BODY: GALV}, _bodies((BLACK_NAME, BLACK), (YELLOW_NAME, YELLOW), (RED_NAME, RED))),
    "GR_GuardRail_01": _paint(GALVANIZED, {BODY: GALV, "Blocks": OLD}, {"Rusty": {BODY: "rust"}, "Wood blocks": {"Blocks": NEW}}),
    "GR_Fence_Picket_01": _PICKET, "GR_Fence_Picket_Gate_01": _PICKET,
    "GR_Fence_ChainLink_01": _WIRE, "GR_Fence_ChainLink_Gate_01": _WIRE,
    "GR_Fence_Privacy_01": _paint("Pine and dark posts", {BOARDS: NEW, FRAME: DARK_WOOD},
                                  {WEATHERED: {BOARDS: OLD, FRAME: OLD_BEAM}, "Painted white": {BOARDS: WHITE, FRAME: WHITE}}),
    "GR_Bollard_Classic_01": _BOLLARD, "GR_Bollards_Chain_01": _BOLLARD,
    "GR_Turnstile_01": _paint("Steel", {BODY: TOTE, "Arms": GALV}, _bodies((DARK_GREY, IRON), (BLUE_NAME, BLUE), (BLACK_NAME, BLACK))),
    "GR_Bench_Backless_01": _paint(WOOD, {SLATS: NEW}, _bodies(*_STREET_COLOURS, part=SLATS)),
    "GR_Bench_Concrete_01": _paint(STONE_NAME, {BODY: STONE}, _bodies((WHITE_NAME, WHITE), (TAN_NAME, TAN))),
    "GR_WheelStop_01": _paint(STONE_NAME, {BODY: STONE}, _bodies((YELLOW_NAME, YELLOW), (WHITE_NAME, WHITE), (BLUE_NAME, BLUE))),
    "GR_Footbridge_01": _paint("Pine and dark beams", {BOARDS: NEW, FRAME: DARK_WOOD},
                               {WEATHERED: {BOARDS: OLD, FRAME: OLD_BEAM}, "Painted white": {BOARDS: WHITE, FRAME: WHITE}}),
    "GR_RailGate_01": _paint(GREY_NAME, {CASE_PART: TOTE, POST: GALV}, {GREEN_NAME: {CASE_PART: GREEN}, BLACK_NAME: {CASE_PART: BLACK, POST: IRON}}),
}
