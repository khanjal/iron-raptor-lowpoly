"""More street traffic (art/scripts/traffic_fifties.py, traffic_today.py, traffic_neon.py; docs/assets/briefs/street-traffic.md): kinds of cars, vans,
trucks and a bus for the 1950s, today and a neon future, and service vehicles (art/scripts/service_fifties.py, service_today.py, service_neon.py;
service-vehicles.md), and what tells the streets of London, Paris, Tokyo and Las Vegas apart (art/scripts/cities_fifties.py, cities_today.py, cities_neon.py;
city-traffic.md), each with a version for far off.

Plain data like catalog.py, which merges BUILD_TRAFFIC, ASSETS_TRAFFIC and PAINTS_TRAFFIC at its end.
"""

RED, BLUE, GREEN, TEAL, YELLOW, WHITE, BLACK, GREY, CREAM = ("cloth_red", "truck_blue", "roof_green", "trailer_teal", "paint_yellow", "paint_white", "black", "office_grey",
                                                             "enamel_cream")
PINK, SKY, MINT, MAROON, ORANGE, VIOLET, SAND, SLATE, SILVER = ("pink", "siding_blue", "tile_green", "barn_red", "basket_orange", "alien_violet", "stucco", "fabric_blue",
                                                                "siding_grey")
SKY_BLUE = "Sky blue"                 # the name of a color in the lists below
OLD_WORDS, NOW_WORDS, NEON_WORDS = "1950s fifties retro classic", "modern today", "future futuristic neon cyberpunk sci-fi"
ROAD, AIR = "vehicles/road", "vehicles/air"
# the colors an era's cars come in, by name; a model's own color is left out of its presets
OLD = {"Pink": PINK, "Red": RED, "Green": GREEN, SKY_BLUE: SKY, "Maroon": MAROON, "Teal": TEAL, "Mint": MINT, "Black": BLACK}
NOW = {"Red": "label_red", "Yellow": "banana_yellow", "Slate blue": SLATE, "Black": BLACK, "Gray": GREY, "Sand": SAND, "Blue": BLUE, "White": WHITE, "Green": "tractor_green", "Silver": SILVER}
NEON = {"Lime": "alien_green", "Yellow": YELLOW, "Red": "label_red", "Sand": SAND, "Teal": TEAL, "Blue": "label_blue", "Gray": GREY, "Violet": VIOLET, "Orange": ORANGE, "Black": BLACK}

# id without "_01": (name, type, tags, name of its own color in the era's list, what is painted)
BODY = "Body"
FIFTIES = {
    "GV_Hardtop_Fifties": ("Hardtop, 1950s", f"{ROAD}/coupe", "car two-door chrome two-tone", "Pink", BODY),
    "GV_Convertible_Fifties": ("Convertible, 1950s", f"{ROAD}/convertible", "car two-door open top chrome", "Red", BODY),
    "GV_RoundSedan_Fifties": ("Round-backed sedan, 1940s", f"{ROAD}/sedan", "car four-door fastback", "Green", BODY),
    "GV_SmallCar_Fifties": ("Small car, 1950s", f"{ROAD}/city-car", "car compact import tiny", SKY_BLUE, BODY),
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
SERVICE_OLD = {
    "GV_FireEngine_Fifties": ("Fire engine, 1950s", f"{ROAD}/fire", "pumper hose ladder firefighter emergency", "Red", BODY),
    "GV_SchoolBus_Fifties": ("School bus, 1950s", f"{ROAD}/school-bus", "bus children stop sign", "Yellow", BODY),
    "GV_IceCreamTruck_Fifties": ("Ice cream truck, 1950s", f"{ROAD}/food", "ice pop cone freezer bells vendor", "Pink", "Stripe and scoop"),
    "GV_TowTruck_Fifties": ("Tow truck, 1950s", f"{ROAD}/truck", "wrecker boom hook breakdown recovery", "Red", BODY),
    "GV_Police_Fifties": ("Police car, 1950s", f"{ROAD}/police", "patrol cruiser badge emergency", "Black", BODY),
}
SERVICE_NOW = {
    "GV_IceCreamVan": ("Ice cream van", f"{ROAD}/food", "cone awning hatch vendor", "Yellow", "Lower body and awning"),
    "GV_FoodTruck": ("Food truck", f"{ROAD}/food", "kitchen hatch counter menu lunch vendor", "Red", BODY),
    "GV_StreetSweeper": ("Street sweeper", f"{ROAD}/truck", "brush broom cleaning works", "Yellow", "Hopper"),
    "GV_CementMixer": ("Cement mixer", f"{ROAD}/truck", "concrete drum chute construction", "Blue", "Bands on the drum"),
    "GV_TowFlatbed": ("Flatbed tow truck", f"{ROAD}/truck", "car carrier recovery breakdown winch", "Blue", "Cab and rails"),
}
SERVICE_NEON = {
    "GV_FireTruck_Neon": ("Fire truck, neon future", f"{ROAD}/fire", "water cannon ladder emergency", "Red", BODY),
    "GV_Ambulance_Neon": ("Ambulance, neon future", f"{ROAD}/ambulance", "medic rescue emergency", "White", BODY),
    "GV_Police_Neon": ("Police car, neon future", f"{ROAD}/police", "patrol cruiser badge emergency", "Black", BODY),
    "GV_NoodleTruck_Neon": ("Noodle truck, neon future", f"{ROAD}/food", "food bowl chopsticks lanterns hatch vendor", "Orange", BODY),
    "GV_Sweeper_Neon": ("Street sweeper, neon future", f"{ROAD}/truck", "brush broom cleaning tank", "Lime", BODY),
}
CITY_OLD = {
    "GV_BlackCab_Fifties": ("Black cab, 1950s", f"{ROAD}/taxi", "car taxi london luggage platform", "Black", BODY),
    "GV_DoubleDecker_Fifties": ("Double-decker bus, 1950s", f"{ROAD}/double-decker", "bus london half cab open platform pole stairs", "Red", BODY),
    "GV_WoodWagon_Fifties": ("Wooden wagon, 1950s", f"{ROAD}/station-wagon", "car estate woodie timber frame london", "Green", "Front and roof"),
    "GV_TaxiParis_Fifties": ("Paris taxi, 1950s", f"{ROAD}/taxi", "car sedan long hood wings running board", "Maroon", BODY),
    "GV_ClothTop_Fifties": ("Cloth-roofed small car, 1950s", f"{ROAD}/city-car", "car canvas roof paris wings cheap", "Gray", BODY),
    "GV_RibbedVan_Fifties": ("Corrugated van, 1950s", f"{ROAD}/van", "delivery ribbed sheet metal paris", "Gray", BODY),
    "GV_PlatformBus_Fifties": ("Open-platform bus, 1950s", f"{ROAD}/city-bus", "bus paris hood platform chain", "Green", "Lower body"),
    "GV_TaxiTokyo_Fifties": ("Tokyo taxi, 1950s", f"{ROAD}/taxi", "car small sedan fender mirrors", SKY_BLUE, BODY),
    "GV_ThreeWheelTruck_Fifties": ("Three-wheeled truck, 1950s", f"{ROAD}/truck", "trike cargo crates tokyo bed", "Teal", "Cab and rails"),
    "GV_BonnetBus_Fifties": ("Bonnet bus, 1950s", f"{ROAD}/city-bus", "bus tokyo hood country", "Blue", "Lower body"),
    "GV_Limousine_Fifties": ("Limousine, 1950s", f"{ROAD}/limousine", "car long chauffeur fins chrome", "Black", BODY),
}
CITY_NOW = {"GV_Limousine": ("Stretch limousine", f"{ROAD}/limousine", "car long party las vegas", "White", BODY)}
CITY_NEON = {
    "GV_BlackCab_Neon": ("Black cab, neon future", f"{ROAD}/taxi", "car taxi london round lamps", "Black", BODY),
    "GV_DoubleDecker_Neon": ("Double-decker bus, neon future", f"{ROAD}/double-decker", "bus london glass solar panels", "Red", BODY),
    "GV_GardenBus_Neon": ("Garden bus, neon future", f"{ROAD}/city-bus", "bus paris glass plants green roof", "Mint", BODY),
    "GV_TaxiTokyo_Neon": ("Tokyo taxi, neon future", f"{ROAD}/taxi", "car tiny glass lantern", "Navy", BODY),
    "GV_KeiVan_Neon": ("Tiny van, neon future", f"{ROAD}/van", "delivery kei microvan parcels tokyo", "White", BODY),
}
SETS = {"traffic_fifties": (FIFTIES, OLD_WORDS, OLD), "traffic_today": (TODAY, NOW_WORDS, NOW), "traffic_neon": (FUTURE, NEON_WORDS, NEON),
        "service_fifties": (SERVICE_OLD, OLD_WORDS, {**OLD, "Yellow": YELLOW}), "service_today": (SERVICE_NOW, NOW_WORDS, NOW),
        "service_neon": (SERVICE_NEON, NEON_WORDS, {**NEON, "White": "enamel_white"}),
        "cities_fifties": (CITY_OLD, OLD_WORDS, {**OLD, "Gray": SILVER, "Blue": BLUE}), "cities_today": (CITY_NOW, NOW_WORDS, NOW),
        "cities_neon": (CITY_NEON, NEON_WORDS, {**NEON, "White": "enamel_white", "Mint": MINT, "Navy": "navy"})}
# colors that hide a marking of the model
CLASH = {"GV_Taxi_Neon": ("Black",), "GV_SchoolBus_Fifties": ("Black",), "GV_FireEngine_Fifties": ("Yellow",), "GV_IceCreamVan": ("White",),
         "GV_StreetSweeper": ("Black",), "GV_CementMixer": ("White",), "GV_FireTruck_Neon": ("White",), "GV_Police_Neon": ("White", "Violet", "Lime"), "GV_Ambulance_Neon": ("Orange", "Lime"),
         "GV_NoodleTruck_Neon": ("Red", "Gray"), "GV_GardenBus_Neon": ("Lime",), "GV_BlackCab_Neon": ("Yellow", "Orange"), "GV_TaxiTokyo_Neon": ("Violet", "White"), "GV_KeiVan_Neon": ("Violet", "Orange"),
         "GV_DoubleDecker_Neon": ("Teal", "Navy"), "GV_RibbedVan_Fifties": ("Black",), "GV_ClothTop_Fifties": ("Black",), "GV_WoodWagon_Fifties": ("Mint",)}
NEAR = [f"{stem}_01" for models, *_ in SETS.values() for stem in models]
SERVICE = [f"{stem}_01" for models in (SERVICE_OLD, SERVICE_NOW, SERVICE_NEON) for stem in models]           # one at a time on a street
CITIES = [f"{stem}_01" for models in (CITY_OLD, CITY_NOW, CITY_NEON) for stem in models]                     # what tells the streets of one city apart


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
