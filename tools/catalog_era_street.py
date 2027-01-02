"""The street of other times (art/scripts/era_fifties.py, era_neon.py; docs/assets/briefs/era-street.md): cars, buses and street furniture of the
1950s and of a neon future, each with a version for far off.

Plain data like catalog.py, which merges BUILD_ERA_STREET, ASSETS_ERA_STREET and PAINTS_ERA_STREET at its end.
"""

TEAL, RED, YELLOW, GREEN, BLUE, CREAM = "trailer_teal", "cloth_red", "paint_yellow", "tractor_green", "siding_blue", "enamel_cream"
DEEP_BLUE, ORANGE, GREY, BLACK, WHITE, PINK, VIOLET = "label_blue", "basket_orange", "office_grey", "black", "paint_white", "pink", "alien_violet"
IRON, SHELL, POST = "metal_dark", "alien_dark", "roof_green"
BODY = "Body"
GREEN_NAME = "Green"


def _row(name, kind, words, era, group=None):
    """The first word of `era` makes the group, so that a model and its far version are each other's variants, and not today's cars'."""
    return {"name": name, "type": kind, "tags": f"new city street {era} {words}", "group": group if group is not None else f"{kind.rsplit('/', 1)[1]}-{era.split()[0]}"}


def _fifties(name, kind, words):
    return _row(f"{name}, 1950s", kind, words, "1950s fifties retro classic")


def _neon(name, kind, words):
    return _row(name, kind, words, "future futuristic neon cyberpunk sci-fi")


FIFTIES = {
    "GV_Sedan_Fifties_01": _fifties("Sedan", "vehicles/road/sedan", "car civilian tail fins chrome"),
    "GV_Taxi_Fifties_01": _fifties("Taxi", "vehicles/road/taxi", "car cab yellow checks tail fins chrome"),
    "GV_Wagon_Fifties_01": _fifties("Station wagon", "vehicles/road/station-wagon", "car family wood roof rack"),
    "GV_Pickup_Fifties_01": _fifties("Pickup", "vehicles/road/pickup", "truck work bed step side"),
    "GV_CityBus_Fifties_01": _fifties("City bus", "vehicles/road/city-bus", "bus transit public"),
    "GR_StreetLamp_Fifties_01": _fifties("Street lamp", "street/lights/lamp-post", "lamp light post pole night"),
}
NEON = {
    "GV_FlyingCar_Coupe_01": _neon("Flying car, coupe", "vehicles/air/flying-car", "car flying hover two-seater"),
    "GV_FlyingCar_Cab_01": _neon("Flying car, taxi", "vehicles/air/flying-car", "car flying hover cab taxi"),
    "GV_FlyingBus_01": _neon("Flying bus", "vehicles/air/flying-bus", "bus flying hover transit public"),
    "GV_GroundCar_Neon_01": _neon("Ground car, neon future", "vehicles/road/coupe", "car wedge electric two-door"),
    "GR_StreetLamp_Neon_01": _neon("Street lamp, strip of light", "street/lights/lamp-post", "lamp light post pole night"),
    "GR_NoodleStand_01": _neon("Noodle stand", "street/furniture/food-stand", "food noodles ramen stall counter stools kiosk night market"),
}
NEAR = {**FIFTIES, **NEON}
# far versions of models that were there: the near one, its name, its type, its tags, its group
OLD = {"RS_PhoneBooth_01": ("Phone booth, aluminum", "roadside/phones/booth", "phone booth telephone", "rs-phone-booth"),
       "GR_TrafficLight_01": ("Traffic light", "street/lights/traffic-light", "traffic light signal junction", "")}


def far_id(aid):
    return aid.removesuffix("_01") + "Far_01"


def _far(row):
    return {**row, "name": f"{row['name']}, distant", "tags": f"{row['tags']} distant lod background"}


FAR = {far_id(aid): _far(row) for aid, row in NEAR.items()}
FAR_OLD = {far_id(aid): _far(_row(name, kind, words, "1950s fifties modern", group)) for aid, (name, kind, words, group) in OLD.items()}
ASSETS_ERA_STREET = {**NEAR, **FAR, **FAR_OLD}
BUILD_ERA_STREET = {
    "era_fifties": {"script": "era_fifties.py", "ids": [*FIFTIES, *map(far_id, FIFTIES), *FAR_OLD]},
    "era_neon": {"script": "era_neon.py", "ids": [*NEON, *map(far_id, NEON)]},
}


def _paint(part, base, swatch, **colors):
    """One paintable color, as the cars have: `part` is built in `swatch`, called `base`."""
    return {"base": base, "parts": {part: swatch}, "presets": {name.replace("_", " "): {"set": {part: color}} for name, color in colors.items()}, "chip": "changed"}


_PAINTS = {
    "GV_Sedan_Fifties_01": _paint(BODY, "Teal", TEAL, Red=RED, Pink=PINK, Blue=BLUE, Black=BLACK, Cream=CREAM),
    "GV_Taxi_Fifties_01": _paint(BODY, "Yellow", YELLOW, Green=GREEN, Red=RED, Cream=CREAM),
    "GV_Wagon_Fifties_01": _paint(BODY, GREEN_NAME, GREEN, Red=RED, Blue=BLUE, Teal=TEAL, Black=BLACK),
    "GV_Pickup_Fifties_01": _paint(BODY, "Red", RED, Green=GREEN, Blue=BLUE, Teal=TEAL, Black=BLACK, White=WHITE),
    "GV_CityBus_Fifties_01": _paint("Lower body and ends", GREEN_NAME, POST, Red=RED, Blue=DEEP_BLUE, Yellow=YELLOW),
    "GR_StreetLamp_Fifties_01": _paint("Post", GREEN_NAME, POST, Black=BLACK, Gray=GREY),
    "GV_FlyingCar_Coupe_01": _paint(BODY, "Blue", DEEP_BLUE, Red=RED, Gray=GREY, Black=BLACK, Violet=VIOLET, Yellow=YELLOW),
    "GV_FlyingCar_Cab_01": _paint(BODY, "Orange", ORANGE, Yellow=YELLOW, Gray=GREY, Teal=TEAL, Black=BLACK),
    "GV_FlyingBus_01": _paint(BODY, "Gray", GREY, Teal=TEAL, Red=RED, Blue=DEEP_BLUE, Yellow=YELLOW),
    "GV_GroundCar_Neon_01": _paint(BODY, "Red", RED, Gray=GREY, Blue=DEEP_BLUE, Black=BLACK, White=WHITE),
    "GR_StreetLamp_Neon_01": _paint("Post", "Dark", SHELL, Gray=GREY, Black=BLACK),
    "GR_NoodleStand_01": _paint("Front and awning", "Red", RED, Blue=DEEP_BLUE, Green=GREEN, Violet=VIOLET),
}
_OLD_PAINTS = {
    "RS_PhoneBoothFar_01": _paint("Lower panels", "Blue", "truck_blue", Red=RED, Green=GREEN, Black=BLACK),
    "GR_TrafficLightFar_01": _paint(BODY, "Yellow", YELLOW, Black=BLACK, Green=GREEN),
}
PAINTS_ERA_STREET = {**_PAINTS, **{far_id(aid): paint for aid, paint in _PAINTS.items()}, **_OLD_PAINTS}
