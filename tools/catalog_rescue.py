"""The US ambulances and fire engines (rescue_vehicles.py, rescue_pumper.py): how they are built and how the browser describes them.

Plain data like catalog.py, which merges BUILD_RESCUE, ASSETS_RESCUE and PAINTS_RESCUE at its end. Every one carries the tag "us": another
country's set would be models of its own.
"""


def _rescue(aid, name, service, tags):
    return {aid: {"name": name, "type": f"vehicles/road/{service}", "group": None, "tags": f"emergency us new modern {tags}"}}


ASSETS_RESCUE = {
    **_rescue("GV_Ambulance_TypeI_01", "Ambulance, Type I", "ambulance", "urban rural red white medical truck box"),
    **_rescue("GV_Ambulance_TypeII_01", "Ambulance, Type II", "ambulance", "urban red white medical van"),
    **_rescue("GV_Ambulance_TypeIII_01", "Ambulance, Type III", "ambulance", "urban suburban red white medical box"),
    **_rescue("GV_Fire_Pumper_01", "Fire engine, pumper", "fire", "urban red white fire engine truck firefighter"),
    **_rescue("GV_Fire_Ladder_01", "Fire engine, ladder truck", "fire", "urban red white aerial truck firefighter"),
    **_rescue("GV_Fire_Tanker_01", "Fire engine, water tanker", "fire", "rural red tender truck firefighter"),
    **_rescue("GV_Fire_Brush_01", "Fire brush truck", "fire", "rural red wildland pickup firefighter"),
    **_rescue("GV_Fire_Chief_01", "Fire chief's SUV", "fire", "urban red white suv command"),
    "GV_Ambulance_Classic_01": {"name": "Ambulance, 1970s", "type": "vehicles/road/ambulance", "group": None,
                                "tags": "emergency us old new seventies white red medical wagon"},
    "GV_Fire_Classic_01": {"name": "Fire engine, 1950s pumper", "type": "vehicles/road/fire", "group": None,
                           "tags": "emergency us old new fifties red fire engine truck"},
}

BUILD_RESCUE = {
    "rescue_vehicles": {"script": "rescue_vehicles.py", "ids": [i for i in ASSETS_RESCUE if i.startswith(("GV_Ambulance_Type", "GV_Fire_Pumper"))]},
}
BUILD_RESCUE["rescue_fire2"] = {"script": "rescue_fire2.py", "ids": [i for i in ASSETS_RESCUE if i not in BUILD_RESCUE["rescue_vehicles"]["ids"]]}


# the colors a person can change, and the liveries offered. Lamp lenses have swatches of their own, so no paint recolors a warning light.
WHITE, RED_PAINT, BODY, STRIPE, LETTERS, BOTH = "#E9E7DF", "label_red", "Body", "Stripe", "Lettering", "Stripe and lettering"
BLUE_PAINT, ORANGE_PAINT = "book_blue", "food_orange"
ON_RED, ON_BLUE, ON_ORANGE = "Red stripe", "Blue stripe", "Orange stripe"          # the liveries' names


def _red_body(*parts):
    return {"set": {BODY: RED_PAINT, **dict.fromkeys(parts, WHITE)}}


def _ambulance():
    """A white ambulance with red stripes and word; blue and orange as liveries."""
    presets = {name: {"set": {BOTH: color}} for name, color in ((ON_BLUE, BLUE_PAINT), (ON_ORANGE, ORANGE_PAINT))}
    return {"base": ON_RED, "parts": {BODY: "paint_white", BOTH: RED_PAINT}, "presets": {**presets, "Red body": _red_body(BOTH)}}


def _engine(extra=None, lettered=True):
    """A red engine: the body, its white stripe (or roof) and the gold word."""
    parts = {BODY: RED_PAINT, **(extra or {STRIPE: "paint_white"}), **({LETTERS: "gold"} if lettered else {})}
    second = next(iter(extra or {STRIPE: None}))
    presets = {"Dark red": {BODY: "#6E1B1A"}, "Black trim": {second: "#232326"},
               "White": {BODY: WHITE, second: RED_PAINT, LETTERS: RED_PAINT}, "Lime yellow": {BODY: "#C9D43A", LETTERS: "#232326"}}
    return {"base": "Red", "parts": parts,
            "presets": {name: {"set": {part: color for part, color in colors.items() if part in parts}} for name, colors in presets.items()}}


PAINTS_RESCUE = {
    **{aid: _ambulance() for aid in ASSETS_RESCUE if "Ambulance" in aid},
    "GV_Fire_Pumper_01": _engine(),
    "GV_Fire_Ladder_01": _engine(),
    "GV_Fire_Tanker_01": _engine(),
    "GV_Fire_Brush_01": _engine({"Stripe and water tank": "paint_white"}, lettered=False),
    "GV_Fire_Chief_01": _engine({"Roof": "paint_white"}),
    "GV_Fire_Classic_01": {"base": "Red", "parts": {BODY: RED_PAINT, LETTERS: "gold"},
                           "presets": {"Dark red": {"set": {BODY: "#6E1B1A"}}, "White": {"set": {BODY: WHITE, LETTERS: RED_PAINT}}}},
}
