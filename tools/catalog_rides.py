"""What people on a street ride or push (art/scripts/rides.py, rides_far.py; docs/assets/briefs/rides.md): a bike, two scooters, a wheelchair,
a rolling walker, a stroller and a dog's leash, each with a version for far off; and a bike of the 1950s and a scooter of a neon future
(era_rides.py) that take the place of the first two in those times.

Plain data like catalog.py, which merges BUILD_RIDES, ASSETS_RIDES and PAINTS_RIDES at its end.
"""

TEAL, ORANGE, RED, BLUE, GREEN, NAVY = "trailer_teal", "basket_orange", "cloth_red", "truck_blue", "tractor_green", "navy"
WHITE, BLACK, YELLOW, PINK, VIOLET = "paint_white", "black", "paint_yellow", "fabric_pink", "alien_violet"


def _row(name, kind, words):
    return {"name": name, "type": kind, "tags": f"new city street people {words}", "group": kind.rsplit("/", 1)[1]}


NEAR = {
    "GV_CityBike_01": _row("City bike", "vehicles/cycle/bicycle", "bicycle bike cycle basket pedal commuter two-wheeler"),
    "GV_EScooter_01": _row("Electric kick scooter", "vehicles/cycle/e-scooter", "electric scooter stand-up kick battery commuter two-wheeler"),
    "GV_MobilityScooter_01": _row("Mobility scooter", "vehicles/mobility/mobility-scooter", "electric scooter seat senior elderly accessibility three-wheeler"),
    "GV_Wheelchair_01": _row("Wheelchair", "vehicles/mobility/wheelchair", "chair wheels folding medical accessibility"),
    "GV_Rollator_01": _row("Rolling walker", "vehicles/mobility/rollator", "walker rollator seat brakes senior elderly medical accessibility"),
    "GV_Stroller_01": _row("Baby stroller", "vehicles/mobility/stroller", "baby child stroller pushchair buggy family parent"),
    "GD_DogLeash_01": _row("Dog leash, held", "decor/pet/dog-leash", "dog leash lead walk pet webbing"),
}

ERA = {
    "GV_CruiserBike_01": _row("Cruiser bike, 1950s", "vehicles/cycle/bicycle", "1950s fifties retro classic bicycle bike cycle balloon tires tank chrome cruiser two-wheeler")
    | {"group": "bicycle-1950s"},
    "GV_HoverScooter_01": _row("Hover scooter, neon future", "vehicles/cycle/e-scooter", "future futuristic neon cyberpunk sci-fi hover scooter stand-up board")
    | {"group": "e-scooter-future"},
}


def far_id(aid):
    return aid.replace("_01", "Far_01")


FAR = {far_id(aid): {**row, "name": f"{row['name']}, distant", "tags": f"{row['tags']} distant lod background"} for aid, row in NEAR.items()}
ASSETS_RIDES = {**NEAR, **ERA, **FAR}
BUILD_RIDES = {
    "rides": {"script": "rides.py", "ids": list(NEAR)},
    "rides_far": {"script": "rides_far.py", "ids": list(FAR)},
    "era_rides": {"script": "era_rides.py", "ids": list(ERA)},
}


def _paint(part, base, swatch, **colors):
    """One paintable color, as the cars have: `part` is built in `swatch`, called `base`."""
    return {"base": base, "parts": {part: swatch}, "presets": {name: {"set": {part: color}} for name, color in colors.items()}, "chip": "changed"}


_NEAR_PAINTS = {
    "GV_CityBike_01": _paint("Frame", "Teal", TEAL, Red=RED, Blue=BLUE, Black=BLACK, White=WHITE, Yellow=YELLOW),
    "GV_EScooter_01": _paint("Deck and stem", "Orange", ORANGE, Green=GREEN, Teal=TEAL, White=WHITE, Black=BLACK, Yellow=YELLOW),
    "GV_MobilityScooter_01": _paint("Body", "Red", RED, Blue=BLUE, Green=GREEN, White=WHITE, Black=BLACK),
    "GV_Wheelchair_01": _paint("Frame", "Blue", BLUE, Red=RED, Black=BLACK, Green=GREEN, White=WHITE),
    "GV_Rollator_01": _paint("Frame", "Green", GREEN, Red=RED, Blue=BLUE, Black=BLACK, White=WHITE),
    "GV_Stroller_01": _paint("Canopy and sides", "Navy", NAVY, Red=RED, Teal=TEAL, Pink=PINK, Black=BLACK, Yellow=YELLOW),
    "GD_DogLeash_01": _paint("Webbing", "Red", RED, Blue=BLUE, Black=BLACK, Green=GREEN, Teal=TEAL),
}
_ERA_PAINTS = {
    "GV_CruiserBike_01": _paint("Frame, tank and chain guard", "Red", RED, Green=GREEN, Blue=BLUE, Black=BLACK, Teal=TEAL),
    "GV_HoverScooter_01": _paint("Board and stem", "Violet", VIOLET, Orange=ORANGE, Teal=TEAL, White=WHITE, Black=BLACK),
}
PAINTS_RIDES = {**_NEAR_PAINTS, **_ERA_PAINTS, **{far_id(aid): paint for aid, paint in _NEAR_PAINTS.items()}}
