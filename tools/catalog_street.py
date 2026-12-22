"""Containers and street furniture (art/scripts/fresh_drums.py, fresh_boxes.py, fresh_container.py,
fresh_roadside.py, fresh_signs.py, fresh_street.py, fresh_shelter.py): how they are built, described and painted.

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
NEW_STRINGERS, OLD_WOOD, OLD_STRINGERS = "New stringers", "Weathered wood", "Weathered stringers"
NEW_BEAM, OLD_BEAM = "teddy", "dead_wood"
# preset names and the swatches they stand for
BLACK_NAME, BLUE_NAME, BROWN_NAME, GREEN_NAME, GREY_NAME, RED_NAME, WHITE_NAME = "Black", "Blue", "Brown", "Green", "Grey", "Red", "White"
ORANGE_NAME, YELLOW_NAME, ORANGE = "Orange", "Yellow", "basket_orange"
BLACK, BLUE, RED, GREEN, WHITE, GREY = "black", "truck_blue", "cloth_red", "tractor_green", "paint_white", "fabric_grey"
BROWN, YELLOW, GALV, TAN, NEW, OLD, TOTE = "fabric_brown", "paint_yellow", "metal_galv", "tan", "wood_light", "wood_grey", "office_grey"


BARRIER_TYPE = "street/barriers/"
SIGN_TYPE = "street/signs/"
LIGHT_TYPE = "street/lights/"
FURNITURE_TYPE = "street/furniture/"
SIGN_GROUP = "road-sign"
POST = "Post"
CAPS = "Caps"
BANDS = "Bands"
RED_LENS, AMBER_LENS, GREEN_LENS = "Red lens", "Amber lens", "Green lens"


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
}
FURNITURE_ROWS = {
    "GR_StreetLamp_01": _row("Lantern street lamp", LIGHT_TYPE + "lamp-post", "new lamp post lantern street light victorian cast iron"),
    "GR_TrafficLight_01": _row("Traffic light", LIGHT_TYPE + "traffic-light", "new traffic light signal road crossing"),
    "GR_ParkingMeter_01": _row("Parking meter", FURNITURE_TYPE + "parking-meter", "new parking meter coin kerb"),
    "GR_ParkBench_01": _row("Park bench", FURNITURE_TYPE + "bench", "new bench park seat slats cast iron"),
}
SHELTER_ROWS = {
    "GR_CollectionBox_01": _row("Mail collection box", FURNITURE_TYPE + "mail-box", "new mail post box letter collection"),
    "GR_BusShelter_01": _row("Bus stop shelter", FURNITURE_TYPE + "bus-shelter", "new bus stop shelter bench transit glass"),
}
ASSETS_STREET = {**DRUM_ROWS, **BOX_ROWS, **CONTAINER_ROWS, **ROADSIDE_ROWS, **SIGN_ROWS, **FURNITURE_ROWS, **SHELTER_ROWS}


def _group(script, rows):
    return {"script": script, "ids": list(rows)}


BUILD_STREET = {
    "street_drums": _group("fresh_drums.py", DRUM_ROWS),
    "street_boxes": _group("fresh_boxes.py", BOX_ROWS),
    "street_container": _group("fresh_container.py", CONTAINER_ROWS),
    "street_roadside": _group("fresh_roadside.py", ROADSIDE_ROWS),
    "street_signs": _group("fresh_signs.py", SIGN_ROWS),
    "street_furniture": _group("fresh_street.py", FURNITURE_ROWS),
    "street_shelter": _group("fresh_shelter.py", SHELTER_ROWS),
}


def _paint(base, parts, presets):
    """A PAINTS entry; presets = {name: {part: swatch}}."""
    return {"base": base, "parts": parts, "presets": {name: {"set": swatches} for name, swatches in presets.items()}}


def _bodies(*choices, part=BODY):
    """Presets that repaint one part: (preset name, swatch) pairs."""
    return {name: {part: swatch} for name, swatch in choices}


_DRUM_COLOURS = ((BLACK_NAME, BLACK), (RED_NAME, RED), (GREEN_NAME, GREEN), (WHITE_NAME, WHITE), (GREY_NAME, GREY))
_CRATE_COLOURS = ((BLUE_NAME, BLUE), (BLACK_NAME, BLACK), (GREEN_NAME, GREEN), (GREY_NAME, GREY), (ORANGE_NAME, ORANGE))
_TAPED = _paint("Kraft", {CARD: TAN, TAPE: "crust"}, {WHITE_NAME: {CARD: WHITE, TAPE: "fur_grey"}, "Dark": {CARD: BROWN, TAPE: TAN}})
_OPEN = _paint("Kraft", {CARD: TAN, INSIDE: "wallpaper"}, {WHITE_NAME: {CARD: WHITE, INSIDE: "linen"},
                                                               "Dark": {CARD: BROWN, INSIDE: TAN}})

_SIGN = _paint("Metal post", {POST: "office_grey"}, {"Green post": {POST: GREEN}})
_STREET_COLOURS = ((RED_NAME, RED), (GREEN_NAME, GREEN), (GREY_NAME, GREY))

PAINTS_STREET = {
    "GR_TrafficCone_01": _paint(ORANGE_NAME, {BODY: ORANGE}, _bodies(("Lime", "hi_vis"), (YELLOW_NAME, YELLOW))),
    "GR_Barricade_01": _paint(ORANGE_NAME, {"Stripes": ORANGE}, _bodies((RED_NAME, RED), (YELLOW_NAME, YELLOW), part="Stripes")),
    "GR_JerseyBarrier_01": _paint("Concrete", {BODY: "concrete"},
                                  _bodies((WHITE_NAME, WHITE), (ORANGE_NAME, ORANGE), (YELLOW_NAME, YELLOW))),
    "GR_Bollard_01": _paint(YELLOW_NAME, {BODY: YELLOW, BANDS: BLACK},
                            {WHITE_NAME: {BODY: WHITE, BANDS: RED}, BLACK_NAME: {BODY: BLACK, BANDS: YELLOW},
                             RED_NAME: {BODY: RED, BANDS: WHITE}, GREY_NAME: {BODY: GREY, BANDS: BLACK}}),
    "GR_FireHydrant_01": _paint(RED_NAME, {BODY: RED, CAPS: "fabric_red"},
                                {YELLOW_NAME: {BODY: YELLOW, CAPS: YELLOW}, "Silver": {BODY: GALV, CAPS: GALV},
                                 "White with blue caps": {BODY: WHITE, CAPS: BLUE}, GREEN_NAME: {BODY: GREEN, CAPS: GREEN}}),
    "GR_Sign_Stop_01": _SIGN, "GR_Sign_Yield_01": _SIGN, "GR_Sign_Curve_01": _SIGN,
    "GR_StreetLamp_01": _paint(BLACK_NAME, {BODY: BLACK}, _bodies((GREEN_NAME, GREEN), (GREY_NAME, GREY), (BROWN_NAME, BROWN))),
    "GR_TrafficLight_01": _paint("Red lit", {BODY: YELLOW, RED_LENS: "label_red", AMBER_LENS: "copper", GREEN_LENS: "book_green",
                                             POST: "office_dark"},
                                 {"Amber lit": {RED_LENS: "book_red", AMBER_LENS: "glow_amber"},
                                  "Green lit": {RED_LENS: "book_red", GREEN_LENS: "glow_green"},
                                  "Black head": {BODY: BLACK}, "Green head": {BODY: GREEN}}),
    "GR_ParkingMeter_01": _paint("Dark grey", {BODY: "metal_dark"}, _bodies((GREY_NAME, GREY), (GREEN_NAME, GREEN), (BLUE_NAME, BLUE),
                                                                          (RED_NAME, RED))),
    "GR_ParkBench_01": _paint("Wood", {"Slats": NEW}, _bodies(*_STREET_COLOURS, part="Slats")),
    "GR_CollectionBox_01": _paint(BLUE_NAME, {BODY: BLUE}, _bodies(*_STREET_COLOURS)),
    "GR_BusShelter_01": _paint("Dark grey", {BODY: "metal_dark"}, _bodies((GREEN_NAME, GREEN), (BLUE_NAME, BLUE), (WHITE_NAME, WHITE),
                                                                        (GREY_NAME, GREY))),
    "GC_Drum_01": _paint(BLUE_NAME, {BODY: BLUE}, _bodies(*_DRUM_COLOURS)),
    "GC_Drum_Open_01": _paint(BLACK_NAME, {BODY: BLACK, "Ring": GALV},
                              _bodies((BLUE_NAME, BLUE), (RED_NAME, RED), (GREEN_NAME, GREEN), (GREY_NAME, GREY))),
    "GC_Drum_Dented_01": _paint(BLUE_NAME, {BODY: BLUE, "Rust": "rust"}, _bodies(*_DRUM_COLOURS)),
    "GC_PropaneTank_01": _paint(WHITE_NAME, {BODY: WHITE}, _bodies((GREY_NAME, GREY), (GREEN_NAME, GREEN))),
    "GC_FuelCan_01": _paint("Petrol", {BODY: RED, "Spout cap": YELLOW},
                            {"Diesel": {BODY: YELLOW, "Spout cap": BLACK}, "Kerosene": {BODY: BLUE}}),
    "GC_RainBarrel_01": _paint(GREEN_NAME, {BODY: "roof_green"}, _bodies((BROWN_NAME, BROWN), (BLACK_NAME, BLACK), ("Terracotta", "terracotta"),
                                                                     (GREY_NAME, GREY))),
    "GC_Tote_01": _paint("Grey and blue", {BODY: TOTE, LIDS: BLUE},
                         {GREEN_NAME: {BODY: TOTE, LIDS: GREEN}, RED_NAME: {BODY: TOTE, LIDS: RED},
                          BLACK_NAME: {BODY: BLACK, LIDS: BLACK}}),
    "GC_Box_Small_01": _TAPED, "GC_Box_Medium_01": _TAPED, "GC_Box_Large_01": _TAPED,
    "GC_Box_Small_Open_01": _OPEN, "GC_Box_Medium_Open_01": _OPEN, "GC_Box_Large_Open_01": _OPEN,
    "GC_MilkCrate_01": _paint(RED_NAME, {BODY: RED}, _bodies(*_CRATE_COLOURS)),
    "GC_Pallet_01": _paint("New wood", {WOOD: NEW, STRINGERS: NEW_BEAM},
                           {"Weathered": {WOOD: OLD, STRINGERS: OLD_BEAM}, BLUE_NAME: {WOOD: BLUE, STRINGERS: BLUE}}),
    "GC_PalletStack_01": _paint("Mixed", {NEW_WOOD: NEW, OLD_WOOD: OLD, NEW_STRINGERS: NEW_BEAM, OLD_STRINGERS: OLD_BEAM},
                                {"All new": {OLD_WOOD: NEW, OLD_STRINGERS: NEW_BEAM}, "All weathered": {NEW_WOOD: OLD, NEW_STRINGERS: OLD_BEAM}}),
    "GC_Footlocker_01": _paint("Army green", {BODY: "fabric_green", "Metal trim": GALV},
                               _bodies((BLACK_NAME, BLACK), (BLUE_NAME, BLUE), (BROWN_NAME, BROWN))),
    "GC_ToolChest_01": _paint(RED_NAME, {BODY: RED, "Handles": GALV},
                              _bodies((BLUE_NAME, BLUE), (BLACK_NAME, BLACK), (YELLOW_NAME, YELLOW), (GREY_NAME, GREY))),
    "GC_RecyclingBin_01": _paint(BLUE_NAME, {BODY: BLUE, "Lid": "label_blue"},
                                 {GREEN_NAME: {BODY: GREEN, "Lid": GREEN}, "Black with yellow lid": {BODY: BLACK, "Lid": YELLOW},
                                  BROWN_NAME: {BODY: BROWN, "Lid": BROWN}}),
    "GC_ShippingContainer_01": _paint("Rust red", {BODY: "barn_red", "Floor": "wood_dark", "Locking bars": GALV},
                                      _bodies((BLUE_NAME, BLUE), (GREEN_NAME, GREEN), (GREY_NAME, GREY),
                                              (ORANGE_NAME, ORANGE), (WHITE_NAME, WHITE))),
}
