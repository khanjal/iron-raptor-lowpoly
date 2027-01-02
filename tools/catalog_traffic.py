"""More street traffic (art/scripts/traffic_fifties.py, traffic_today.py, traffic_neon.py; docs/assets/briefs/street-traffic.md): kinds of cars, vans,
trucks and a bus for the 1950s, today and a neon future, each with a version for far off.

Plain data like catalog.py, which merges BUILD_TRAFFIC, ASSETS_TRAFFIC and PAINTS_TRAFFIC at its end.
"""

RED, BLUE, GREEN, TEAL, YELLOW, WHITE, BLACK, GREY, CREAM = ("cloth_red", "truck_blue", "roof_green", "trailer_teal", "paint_yellow", "paint_white", "black", "office_grey",
                                                             "enamel_cream")
PINK, SKY, MINT, MAROON, ORANGE, VIOLET, SAND, SLATE, SILVER = ("pink", "siding_blue", "tile_green", "barn_red", "basket_orange", "alien_violet", "stucco", "fabric_blue",
                                                                "siding_grey")
OLD_WORDS, NOW_WORDS, NEON_WORDS = "1950s fifties retro classic", "modern today", "future futuristic neon cyberpunk sci-fi"
ROAD, AIR = "vehicles/road", "vehicles/air"
# the colors an era's cars come in, by name; a model's own color is left out of its presets
OLD = {"Pink": PINK, "Red": RED, "Green": GREEN, "Sky blue": SKY, "Maroon": MAROON, "Teal": TEAL, "Mint": MINT, "Black": BLACK}
NOW = {"Red": "label_red", "Yellow": "banana_yellow", "Slate blue": SLATE, "Black": BLACK, "Gray": GREY, "Sand": SAND, "Blue": BLUE, "White": WHITE, "Green": "tractor_green", "Silver": SILVER}
NEON = {"Lime": "alien_green", "Yellow": YELLOW, "Red": "label_red", "Sand": SAND, "Teal": TEAL, "Blue": "label_blue", "Gray": GREY, "Violet": VIOLET, "Orange": ORANGE, "Black": BLACK}

# id without "_01": (name, type, tags, name of its own color in the era's list, what is painted)
BODY = "Body"
FIFTIES = {
    "GV_Hardtop_Fifties": ("Hardtop, 1950s", f"{ROAD}/coupe", "car two-door chrome two-tone", "Pink", BODY),
    "GV_Convertible_Fifties": ("Convertible, 1950s", f"{ROAD}/convertible", "car two-door open top chrome", "Red", BODY),
    "GV_RoundSedan_Fifties": ("Round-backed sedan, 1940s", f"{ROAD}/sedan", "car four-door fastback", "Green", BODY),
    "GV_SmallCar_Fifties": ("Small car, 1950s", f"{ROAD}/city-car", "car compact import tiny", "Sky blue", BODY),
    "GV_PanelVan_Fifties": ("Panel van, 1950s", f"{ROAD}/van", "delivery van shop", "Maroon", BODY),
    "GV_MilkTruck_Fifties": ("Milk truck, 1950s", f"{ROAD}/van", "delivery dairy milkman crates bottle", "Teal", BODY),
    "GV_BoxTruck_Fifties": ("Moving truck, 1950s", f"{ROAD}/box-truck", "box truck cargo removal", "Green", "Cab and stripe"),
    "GV_StakeTruck_Fifties": ("Stake-bed truck, 1950s", f"{ROAD}/truck", "flatbed stakes crates farm cargo", "Red", "Cab"),
    "GV_MotorScooter_Fifties": ("Motor scooter, 1950s", f"{ROAD}/motor-scooter", "scooter two-wheeler moped saddle", "Mint", BODY),
}
TODAY = {
    "GV_Hatchback": ("Hatchback", f"{ROAD}/hatchback", "car compact five-door", "Red", BODY),
    "GV_CityCar": ("City car", f"{ROAD}/city-car", "car tiny compact three-door", "Yellow", BODY),
    "GV_StationWagon": ("Station wagon", f"{ROAD}/station-wagon", "car estate family roof rails", "Slate blue", BODY),
    "GV_Coupe": ("Coupe", f"{ROAD}/coupe", "car sports two-door fast", "Silver", BODY),
    "GV_SUV": ("SUV", f"{ROAD}/suv", "car family four-by-four roof rails", "Gray", BODY),
    "GV_Minivan": ("Minivan", f"{ROAD}/minivan", "car family people carrier sliding door", "Sand", BODY),
    "GV_CrewPickup": ("Crew cab pickup", f"{ROAD}/pickup", "truck work bed four-door", "Blue", BODY),
    "GV_ParcelVan": ("Parcel van", f"{ROAD}/van", "delivery walk-in step van courier", "Blue", "Lower body and stripe"),
    "GV_GarbageTruck": ("Garbage truck", f"{ROAD}/truck", "refuse waste rear loader service", "Green", "Body behind the cab"),
}
FUTURE = {
    "GV_Bubble_Neon": ("Bubble car, neon future", f"{ROAD}/city-car", "car tiny electric glass two-seater", "Lime", BODY),
    "GV_Taxi_Neon": ("Ground taxi, neon future", f"{ROAD}/taxi", "car cab checks lit sign", "Yellow", BODY),
    "GV_Racer_Neon": ("Racer, neon future", f"{ROAD}/coupe", "car sports low wing fast", "Red", BODY),
    "GV_Crawler_Neon": ("Off-roader, neon future", f"{ROAD}/suv", "car rugged lamps roof box", "Sand", BODY),
    "GV_Pickup_Neon": ("Pickup, neon future", f"{ROAD}/pickup", "truck work bed drums wedge", "Teal", BODY),
    "GV_Van_Neon": ("Delivery van, neon future", f"{ROAD}/van", "delivery cargo courier", "Blue", BODY),
    "GV_Bus_Neon": ("Ground bus, neon future", f"{ROAD}/city-bus", "bus transit public", "Gray", BODY),
    "GV_Truck_Neon": ("Hauler, neon future", f"{ROAD}/truck", "container truck cargo", "Violet", "Cab"),
    "GV_FlyingVan": ("Flying van", f"{AIR}/flying-car", "van flying hover delivery cargo", "Orange", BODY),
    "GV_FlyingCar_Solo": ("Flying car, single seat", f"{AIR}/flying-car", "car flying hover single-seater fin", "Violet", BODY),
}
SETS = {"traffic_fifties": (FIFTIES, OLD_WORDS, OLD), "traffic_today": (TODAY, NOW_WORDS, NOW), "traffic_neon": (FUTURE, NEON_WORDS, NEON)}
CLASH = {"GV_Taxi_Neon": ("Black",)}                 # its checks are black
NEAR = [f"{stem}_01" for models, *_ in SETS.values() for stem in models]


def far_id(aid):
    return aid.removesuffix("_01") + "Far_01"


def _assets():
    out = {}
    for models, words, _ in SETS.values():
        for stem, (name, kind, tags, *_) in models.items():
            row = {"name": name, "type": kind, "tags": f"new city street traffic {words} {tags}", "group": stem.lower().replace("_", "-")}
            out[f"{stem}_01"] = row
            out[f"{stem}Far_01"] = {**row, "name": f"{name}, distant", "tags": f"{row['tags']} distant lod background"}
    return out


def _paints():
    out = {}
    for models, _, colors in SETS.values():
        for stem, (*_, own, part) in models.items():
            presets = {name: {"set": {part: color}} for name, color in colors.items() if name != own and name not in CLASH.get(stem, ())}
            for aid in (f"{stem}_01", f"{stem}Far_01"):
                out[aid] = {"base": own, "parts": {part: colors[own]}, "presets": presets, "chip": "changed"}
    return out


ASSETS_TRAFFIC = _assets()
PAINTS_TRAFFIC = _paints()
BUILD_TRAFFIC = {group: {"script": f"{group}.py", "ids": [f"{stem}{end}" for end in ("_01", "Far_01") for stem in models]} for group, (models, *_) in SETS.items()}
