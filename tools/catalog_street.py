"""Containers and street furniture (art/scripts/fresh_drums.py, fresh_boxes.py, fresh_container.py): how they are built, described and painted.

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
BLACK, BLUE, RED, GREEN, WHITE, GREY = "black", "truck_blue", "cloth_red", "tractor_green", "paint_white", "fabric_grey"
BROWN, YELLOW, GALV, TAN, NEW, OLD, TOTE = "fabric_brown", "paint_yellow", "metal_galv", "tan", "wood_light", "wood_grey", "office_grey"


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
ASSETS_STREET = {**DRUM_ROWS, **BOX_ROWS, **CONTAINER_ROWS}


def _group(script, rows):
    return {"script": script, "ids": list(rows)}


BUILD_STREET = {
    "street_drums": _group("fresh_drums.py", DRUM_ROWS),
    "street_boxes": _group("fresh_boxes.py", BOX_ROWS),
    "street_container": _group("fresh_container.py", CONTAINER_ROWS),
}


def _paint(base, parts, presets):
    """A PAINTS entry; presets = {name: {part: swatch}}."""
    return {"base": base, "parts": parts, "presets": {name: {"set": swatches} for name, swatches in presets.items()}}


def _bodies(*choices, part=BODY):
    """Presets that repaint one part: (preset name, swatch) pairs."""
    return {name: {part: swatch} for name, swatch in choices}


_DRUM_COLOURS = ((BLACK_NAME, BLACK), (RED_NAME, RED), (GREEN_NAME, GREEN), (WHITE_NAME, WHITE), (GREY_NAME, GREY))
_CRATE_COLOURS = ((BLUE_NAME, BLUE), (BLACK_NAME, BLACK), (GREEN_NAME, GREEN), (GREY_NAME, GREY), ("Orange", "basket_orange"))
_TAPED = _paint("Kraft", {CARD: TAN, TAPE: "crust"}, {WHITE_NAME: {CARD: WHITE, TAPE: "fur_grey"}, "Dark": {CARD: BROWN, TAPE: TAN}})
_OPEN = _paint("Kraft", {CARD: TAN, INSIDE: "wallpaper"}, {WHITE_NAME: {CARD: WHITE, INSIDE: "linen"},
                                                               "Dark": {CARD: BROWN, INSIDE: TAN}})

PAINTS_STREET = {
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
                              _bodies((BLUE_NAME, BLUE), (BLACK_NAME, BLACK), ("Yellow", YELLOW), (GREY_NAME, GREY))),
    "GC_RecyclingBin_01": _paint(BLUE_NAME, {BODY: BLUE, "Lid": "label_blue"},
                                 {GREEN_NAME: {BODY: GREEN, "Lid": GREEN}, "Black with yellow lid": {BODY: BLACK, "Lid": YELLOW},
                                  BROWN_NAME: {BODY: BROWN, "Lid": BROWN}}),
    "GC_ShippingContainer_01": _paint("Rust red", {BODY: "barn_red", "Floor": "wood_dark", "Locking bars": GALV},
                                      _bodies((BLUE_NAME, BLUE), (GREEN_NAME, GREEN), (GREY_NAME, GREY),
                                              ("Orange", "basket_orange"), (WHITE_NAME, WHITE))),
}
