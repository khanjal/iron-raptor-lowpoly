"""The view from a high window (art/scripts/city_far.py, city_sky.py and the pigeon of biped_bird.py; docs/assets/briefs/city-view.md).

Plain data like catalog.py, which merges BUILD_CITY, ASSETS_CITY and PAINTS_CITY at its end.
"""

BLUE, BODY, WHITE, RED, BLACK, GREEN = "truck_blue", "Body", "enamel_white", "cloth_red", "black", "tractor_green"
STRIPE, CAB, CARGO, HULL = "Stripe", "Cab", "Cargo box", "Hull"
CLOUD, LOWER, TAIL = "nature/sky/cloud", "Lower body", "Tail and engines"


def _far(name, kind, words, group=None):
    return {"name": name, "type": f"vehicles/{kind}", "tags": f"new distant lod background city {words}", "group": group}


def _sky(name, kind, words):
    return {"name": name, "type": kind, "tags": f"new city sky {words}", "group": None}


def _roof(name, kind, words):
    return {"name": name, "type": f"building/roof/{kind}", "tags": f"new city skyline rooftop {words}", "group": None}


FAR = {
    "GV_SedanFar_01": _far("Sedan, distant", "road/sedan", "modern urban car blue civilian", "sedan"),
    "GV_TaxiFar_01": _far("Taxi, distant", "road/taxi", "modern urban car yellow cab", "taxi"),
    "GV_VanFar_01": _far("Delivery van, distant", "road/van", "modern urban brown delivery", "delivery-van"),
    "GV_PickupFar_01": _far("Pickup, distant", "farm/pickup", "truck blue", "pickup"),
    "GV_CityBusFar_01": _far("City bus, distant", "road/city-bus", "modern urban bus transit public"),
    "GV_BoxTruckFar_01": _far("Box truck, distant", "road/box-truck", "modern urban truck delivery moving"),
    "GV_FerryFar_01": _far("Harbor ferry, distant", "water/ferry", "boat ship river harbor water"),
    "GV_TugFar_01": _far("Tugboat, distant", "water/tugboat", "boat ship river harbor water work"),
    "GV_SailboatFar_01": _far("Sailboat, distant", "water/sailboat", "boat yacht sail river water"),
    "GV_AirlinerFar_01": _far("Airliner, distant", "air/airliner", "plane aircraft jet flying sky"),
}
SKY = {
    "NT_Cloud_01": _sky("Small cloud", CLOUD, "cloud weather white"),
    "NT_Cloud_02": _sky("Long cloud", CLOUD, "cloud weather white"),
    "NT_Cloud_03": _sky("Towering cloud", CLOUD, "cloud weather white tall"),
    "GN_GullFlying_01": _sky("Gull, flying", "animals/bird/gull", "bird seagull flying wings animal"),
    "GN_PigeonFlying_01": _sky("Pigeon, flying", "animals/bird/pigeon", "bird dove flying wings animal"),
    "GN_HawkFlying_01": _sky("Red-tailed hawk, soaring", "animals/bird/hawk", "bird raptor flying soaring wings animal"),
    "GB_RoofWaterTower_01": _roof("Rooftop water tower", "water-tower", "tank wood"),
    "GB_RoofUnit_01": _roof("Rooftop air-conditioning unit", "air-conditioning", "hvac fans machine"),
    "GB_RoofMast_01": _roof("Rooftop antenna mast", "mast", "antenna dish radio aerial"),
    "GB_TowerCrane_01": {"name": "Tower crane", "type": "building/site/tower-crane", "tags": "new city skyline construction crane yellow lifting", "group": None},
    "NT_StreetTreeFar_01": {"name": "Street tree, distant", "type": "nature/trees/street-tree", "tags": "new distant lod city park tree green plane", "group": None},
    "NT_PalmFar_01": {"name": "Fan palm, distant", "type": "nature/trees/palm", "tags": "new distant lod city street desert tree green tropical", "group": "palm-far"},
    "NT_PalmFar_02": {"name": "Date palm, distant", "type": "nature/trees/palm", "tags": "new distant lod city street desert tree green tropical", "group": "palm-far"},
}
PIGEON = {"GN_Pigeon_01": {"name": "Pigeon", "type": "animals/bird/pigeon", "tags": "city street bird dove gray animal", "group": None}}
ASSETS_CITY = {**FAR, **SKY, **PIGEON}
BUILD_CITY = {                                                        # the pigeon is in catalog.BUILD["birds"]
    "city_far": {"script": "city_far.py", "ids": list(FAR)},
    "city_sky": {"script": "city_sky.py", "ids": list(SKY)},
}


def _paint(base, parts, presets):
    return {"base": base, "parts": parts, "presets": {name: {"set": swaps} for name, swaps in presets.items()}, "chip": "changed"}


_CARS = {"Red": {BODY: RED}, "White": {BODY: "paint_white"}, "Gray": {BODY: "fabric_grey"}, "Green": {BODY: GREEN}}
PAINTS_CITY = {
    "GV_SedanFar_01": _paint("Blue", {BODY: BLUE}, {**_CARS, "Tan": {BODY: "tan"}}),
    "GV_PickupFar_01": _paint("Blue", {BODY: BLUE}, _CARS),
    "GV_VanFar_01": _paint("Brown", {BODY: "fabric_brown"}, {"White": {BODY: "paint_white"}, "Blue": {BODY: BLUE}, "Yellow": {BODY: "paint_yellow"}}),
    "GV_CityBusFar_01": _paint("Teal", {LOWER: "trailer_teal", "Upper body": WHITE},
                               {"Red": {LOWER: RED}, "Blue": {LOWER: BLUE}, "Green": {LOWER: GREEN}}),
    "GV_BoxTruckFar_01": _paint("Red", {CAB: RED, CARGO: WHITE, STRIPE: BLUE},
                                {"White": {CAB: "paint_white"}, "Green": {CAB: GREEN, STRIPE: "roof_green"}, "Yellow": {CAB: "paint_yellow", STRIPE: "food_orange"}}),
    "GV_AirlinerFar_01": _paint("Blue tail", {TAIL: BLUE, "Fuselage": WHITE},
                                {"Red tail": {TAIL: RED}, "Green tail": {TAIL: GREEN}}),
    "GV_SailboatFar_01": _paint("White sails", {"Sails": "paper", HULL: WHITE}, {"Red sails": {"Sails": "fabric_red"}, "Blue sails": {"Sails": "fabric_blue"}}),
}
