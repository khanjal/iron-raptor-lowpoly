"""The US ambulances and fire engines (rescue_vehicles.py, rescue_pumper.py): how they are built and how the browser describes them.

Plain data like catalog.py, which merges BUILD_RESCUE, ASSETS_RESCUE and PAINTS_RESCUE at its end. Every one carries the tag "us": another
country's set would be models of its own.
"""


def _rescue(aid, name, service, tags):
    return {aid: {"name": name, "type": f"vehicles/road/{service}", "group": None, "tags": f"emergency us new modern {tags}"}}


ASSETS_RESCUE = {
    **_rescue("GV_Ambulance_TypeI_01", "Ambulance, Type I", "ambulance", "urban rural orange white medical truck box"),
    **_rescue("GV_Ambulance_TypeII_01", "Ambulance, Type II", "ambulance", "urban red white medical van"),
    **_rescue("GV_Ambulance_TypeIII_01", "Ambulance, Type III", "ambulance", "urban suburban blue white medical box"),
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
BLUE_PAINT, ORANGE_PAINT, GREEN_PAINT = "book_blue", "food_orange", "#2F6B45"
ON_RED, ON_BLUE, ON_ORANGE = "Red stripe", "Blue stripe", "Orange stripe"          # the liveries' names


def _red_body(*parts):
    return {"set": {BODY: RED_PAINT, **dict.fromkeys(parts, WHITE)}}


def _ambulance(base, stripe, others):
    """A white box with one color for the stripe and the word."""
    presets = {name: {"set": {BOTH: color}} for name, color in others.items()}
    return {"base": base, "parts": {BODY: "paint_white", BOTH: stripe}, "presets": {**presets, "Red body": _red_body(BOTH)}}


def _engine(extra=None):
    """A red engine: the body, its white stripe (or roof) and the gold word."""
    parts = {BODY: RED_PAINT, **(extra or {STRIPE: "paint_white"}), LETTERS: "gold"}
    second = next(iter(extra or {STRIPE: None}))
    return {"base": "Red", "parts": parts,
            "presets": {"Dark red": {"set": {BODY: "#6E1B1A"}}, "Black trim": {"set": {second: "#232326"}},
                        "White": {"set": {BODY: WHITE, second: RED_PAINT, LETTERS: RED_PAINT}},
                        "Lime yellow": {"set": {BODY: "#C9D43A", LETTERS: "#232326"}}}}


PAINTS_RESCUE = {
    "GV_Ambulance_TypeI_01": {"base": ON_ORANGE, "parts": {BODY: "paint_white", STRIPE: ORANGE_PAINT, LETTERS: BLUE_PAINT},
                              "presets": {ON_RED: {"set": {STRIPE: RED_PAINT, LETTERS: RED_PAINT}}, ON_BLUE: {"set": {STRIPE: BLUE_PAINT}},
                                          "Green stripe": {"set": {STRIPE: GREEN_PAINT, LETTERS: GREEN_PAINT}},
                                          "Red body": _red_body(STRIPE, LETTERS)}},
    "GV_Ambulance_TypeII_01": _ambulance(ON_RED, RED_PAINT, {ON_BLUE: BLUE_PAINT, ON_ORANGE: ORANGE_PAINT}),
    "GV_Ambulance_TypeIII_01": _ambulance(ON_BLUE, BLUE_PAINT, {ON_RED: RED_PAINT, ON_ORANGE: ORANGE_PAINT}),
    "GV_Ambulance_Classic_01": _ambulance(ON_RED, RED_PAINT, {ON_BLUE: BLUE_PAINT, "Green stripe": GREEN_PAINT}),
    "GV_Fire_Pumper_01": _engine(),
    "GV_Fire_Ladder_01": _engine(),
    "GV_Fire_Tanker_01": _engine(),
    "GV_Fire_Brush_01": _engine({"Stripe and water tank": "paint_white"}),
    "GV_Fire_Chief_01": _engine({"Roof": "paint_white"}),
    "GV_Fire_Classic_01": {"base": "Red", "parts": {BODY: RED_PAINT, LETTERS: "gold"},
                           "presets": {"Dark red": {"set": {BODY: "#6E1B1A"}}, "White": {"set": {BODY: WHITE, LETTERS: RED_PAINT}}}},
}
