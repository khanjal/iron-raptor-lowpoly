"""Parked and working vehicles by era (art/scripts/curb_fifties.py, curb_today.py and curb_neon.py; docs/assets/briefs/curb-vehicles.md), each with a
version for far off.

Plain data like catalog.py, which merges BUILD_CURB, ASSETS_CURB and PAINTS_CURB at its end.
"""

ROAD = "vehicles/road"
OLD_WORDS, NOW_WORDS, NEON_WORDS = "1950s fifties retro classic", "modern today", "future futuristic neon cyberpunk sci-fi"
RED, BLUE, GREEN, TEAL, NAVY, BLACK, GREY, ORANGE, YELLOW, WHITE = ("cloth_red", "truck_blue", "roof_green", "trailer_teal", "navy", "black", "office_grey",
                                                                       "basket_orange", "paint_yellow", "enamel_white")
# id without "_01": (name, type, tags, what is painted, its own color by name, its swatch, other colors)
FIFTIES = {
    "GV_HotDogCart_Fifties": ("Hot dog cart, 1950s", "vehicles/road/food", "pushcart vendor umbrella sausage lunch street", "Panels and umbrella", "Red", RED, {"Blue": BLUE, "Green": GREEN}),
    "GV_DeliveryTrike_Fifties": ("Delivery tricycle, 1950s", "vehicles/cycle/cargo-bike", "grocer cargo trike box pedal shop", "Box and frame", "Green", GREEN, {"Red": RED, "Blue": BLUE, "Navy": NAVY}),
    "GV_RoadRoller_Fifties": ("Road roller, 1950s", f"{ROAD}/construction", "steamroller asphalt tandem roll road works", "Body", "Yellow", YELLOW, {"Orange": ORANGE, "Green": GREEN, "Gray": GREY}),
    "GV_LineTruck_Fifties": ("Telephone line truck, 1950s", f"{ROAD}/truck", "utility ladder cable reel derrick lockers repair", "Body", "Green", GREEN, {"Navy": NAVY, "Gray": GREY, "Blue": BLUE}),
}
TODAY = {
    "GV_CargoBike": ("Cargo bike", "vehicles/cycle/cargo-bike", "electric box family courier", "Box", "Teal", TEAL, {"Red": RED, "Blue": BLUE, "Black": BLACK}),
    "GV_Moped": ("Delivery moped", f"{ROAD}/motor-scooter", "scooter courier food box two-wheeler", "Body", "Red", "label_red", {"Blue": BLUE, "Green": GREEN, "Black": BLACK}),
    "GV_BucketTruck": ("Bucket truck", f"{ROAD}/truck", "cherry picker aerial lift utility boom street lamp repair", "Boom's end and stripe", "Orange", ORANGE, {"Yellow": YELLOW, "Red": RED}),
    "GV_MiniExcavator": ("Small excavator", f"{ROAD}/construction", "digger tracks bucket road works", "Body", "Yellow", YELLOW, {"Orange": ORANGE, "Blue": BLUE, "Green": GREEN}),
    "GR_BikeDock": ("Dock for shared bikes", "street/furniture/bike-dock", "bike share station rack map solar", "Panels", "Teal", TEAL, {"Blue": BLUE, "Red": RED, "Green": GREEN}),
}
FUTURE = {
    "GV_Courier_Neon": ("Courier pod, neon future", f"{ROAD}/van", "delivery microcar parcel box", "Body", "Teal", TEAL, {"Orange": ORANGE, "Yellow": YELLOW, "Red": "label_red"}),
    "GV_HoverBike_Neon": ("Hover bike, neon future", "vehicles/air/hover-bike", "flying motorcycle lift rings skids parked", "Body", "Orange", ORANGE, {"Yellow": YELLOW, "Teal": TEAL, "Red": "label_red"}),
    "GV_RepairRig_Neon": ("Street repair rig, neon future", f"{ROAD}/construction", "robot arm cable drums hazard stripes truck works", "Body", "Yellow", YELLOW, {"Orange": ORANGE, "Teal": TEAL}),
    "GV_DeliveryRobot_Neon": ("Delivery robot, neon future", "vehicles/road/robot", "sidewalk courier six wheels lid", "Body", "Lime", "alien_green", {"Orange": ORANGE, "White": WHITE, "Teal": TEAL}),
}
SETS = {"curb_fifties": (FIFTIES, OLD_WORDS), "curb_today": (TODAY, NOW_WORDS), "curb_neon": (FUTURE, NEON_WORDS)}
NEAR = [f"{stem}_01" for models, _ in SETS.values() for stem in models]


def far_id(aid):
    return aid.removesuffix("_01") + "Far_01"


def _rows():
    assets, paints = {}, {}
    for models, words in SETS.values():
        for stem, (name, kind, tags, part, own, swatch, others) in models.items():
            row = {"name": name, "type": kind, "tags": " ".join(dict.fromkeys(f"new parked curb street {words} {tags}".split())), "group": stem.lower().replace("_", "-")}
            assets[f"{stem}_01"] = row
            assets[f"{stem}Far_01"] = {**row, "name": f"{name}, distant", "tags": f"{row['tags']} distant lod background"}
            for aid in (f"{stem}_01", f"{stem}Far_01"):
                paints[aid] = {"base": own, "parts": {part: swatch}, "presets": {k: {"set": {part: v}} for k, v in others.items()}, "chip": "changed"}
    return assets, paints


ASSETS_CURB, PAINTS_CURB = _rows()
BUILD_CURB = {group: {"script": f"{group}.py", "ids": [f"{stem}{end}" for end in ("_01", "Far_01") for stem in models]} for group, (models, _) in SETS.items()}
