"""Boats of the 1950s, today and a neon future, and more that flies in that future (art/scripts/boats_fifties.py, boats_today.py, boats_neon.py and
fliers_neon.py; docs/assets/briefs/boats.md), each with a version for far off.

Plain data like catalog.py, which merges BUILD_BOATS, ASSETS_BOATS and PAINTS_BOATS at its end.
"""

WATER, AIR = "vehicles/water", "vehicles/air"
OLD_WORDS, NOW_WORDS, NEON_WORDS = "1950s fifties retro classic", "modern today", "future futuristic neon cyberpunk sci-fi"
RED, BLUE, GREEN, TEAL, NAVY, BLACK, WHITE, GREY, ORANGE, YELLOW, VIOLET = ("barn_red", "truck_blue", "roof_green", "trailer_teal", "navy", "black", "enamel_white", "office_grey",
                                                                           "basket_orange", "paint_yellow", "alien_violet")
# id without "_01": (name, type, tags, what is painted, its own color by name, its swatch, other colors)
FIFTIES = {
    "GV_SteamTug_Fifties": ("Steam tugboat, 1950s", f"{WATER}/tugboat", "funnel tires harbor work", "Deckhouse", "Red", RED, {"Green": GREEN, "Navy": NAVY, "Gray": GREY}),
    "GV_SteamFerry_Fifties": ("Steam ferry, 1950s", f"{WATER}/ferry", "double-ended funnel passengers harbor", "Hull and roofs", "Green", GREEN, {"Red": RED, "Navy": NAVY, "Black": BLACK}),
    "GV_Runabout_Fifties": ("Wooden runabout, 1950s", f"{WATER}/motorboat", "mahogany varnish speedboat bench", "Benches", "Red", "fabric_red", {"Blue": BLUE, "Green": GREEN, "White": WHITE}),
    "GV_SandBarge_Fifties": ("Sand barge, 1950s", f"{WATER}/barge", "hopper scow sand gravel cargo", "Hull", "Rust", "rust_dark", {"Green": GREEN, "Navy": NAVY, "Gray": GREY}),
}
TODAY = {
    "GV_TourBoat": ("River tour boat", f"{WATER}/tour-boat", "sightseeing passengers open deck", "Stripe and roof", "Teal", TEAL, {"Red": RED, "Blue": BLUE, "Orange": ORANGE}),
    "GV_PoliceBoat": ("Police boat", f"{WATER}/patrol-boat", "launch harbor patrol emergency outboard", "Stripe and roof", "Blue", BLUE, {"Green": GREEN, "Red": RED}),
    "GV_WaterTaxi": ("Water taxi", f"{WATER}/water-taxi", "passengers checks canopy cab", "Hull", "Yellow", "banana_yellow", {"White": WHITE, "Orange": ORANGE, "Teal": TEAL}),
    "GV_CabinCruiser": ("Cabin cruiser", f"{WATER}/motorboat", "motor yacht flybridge pleasure", "Stripe and keel", "Navy", NAVY, {"Red": RED, "Green": GREEN, "Black": BLACK}),
    "GV_ContainerBarge": ("Container barge", f"{WATER}/barge", "cargo freight containers", "Hull", "Navy", NAVY, {"Black": BLACK, "Green": GREEN, "Gray": GREY}),
}
FUTURE = {
    "GV_FoilFerry_Neon": ("Foil ferry, neon future", f"{WATER}/ferry", "hydrofoil passengers fast", "Body", "White", WHITE, {"Orange": ORANGE, "Teal": TEAL, "Gray": GREY}),
    "GV_Barge_Neon": ("Crewless barge, neon future", f"{WATER}/barge", "cargo freight containers autonomous", "Hull", "Gray", GREY, {"Orange": ORANGE, "White": WHITE, "Navy": NAVY}),
    "GV_Junk_Neon": ("Junk with lit sails, neon future", f"{WATER}/sailboat", "battened sails lanterns restaurant", "Sails and roof", "Red", "cloth_red", {"Teal": TEAL, "Violet": VIOLET, "Yellow": YELLOW}),
    "GV_WaterTaxi_Neon": ("Water taxi, neon future", f"{WATER}/water-taxi", "canopy floats cab", "Body", "Yellow", YELLOW, {"White": WHITE, "Orange": ORANGE, "Teal": TEAL}),
}
FLIERS = {
    "GV_FlyingPolice": ("Flying police car", f"{AIR}/flying-car", "patrol cruiser badge emergency", "Body", "Black", BLACK, {"Navy": NAVY, "Green": GREEN}),
    "GV_FlyingAmbulance": ("Flying ambulance", f"{AIR}/flying-car", "medic rescue emergency", "Stripe", "Orange", ORANGE, {"Red": RED, "Blue": BLUE}),
    "GV_FlyingLifter": ("Flying cargo lifter", f"{AIR}/flying-truck", "crane container freight claws", "Cab", "Orange", ORANGE, {"Yellow": YELLOW, "White": WHITE, "Red": RED}),
    "GV_DeliveryDrone": ("Delivery drone", f"{AIR}/drone", "parcel quadcopter package", "Shell", "White", WHITE, {"Orange": ORANGE, "Yellow": YELLOW, "Teal": TEAL}),
}
SETS = {"boats_fifties": (FIFTIES, OLD_WORDS), "boats_today": (TODAY, NOW_WORDS), "boats_neon": (FUTURE, NEON_WORDS), "fliers_neon": (FLIERS, NEON_WORDS)}
BOATS = [f"{stem}_01" for group in ("boats_fifties", "boats_today", "boats_neon") for stem in SETS[group][0]]
FLYING = [f"{stem}_01" for stem in FLIERS]
NEAR = BOATS + FLYING


def far_id(aid):
    return aid.removesuffix("_01") + "Far_01"


def _rows():
    assets, paints = {}, {}
    for models, words in SETS.values():
        for stem, (name, kind, tags, part, own, swatch, others) in models.items():
            place = "city sky" if kind.startswith(AIR) else "city river boat ship water"
            row = {"name": name, "type": kind, "tags": f"new {place} {words} {tags}", "group": stem.lower().replace("_", "-")}
            assets[f"{stem}_01"] = row
            assets[f"{stem}Far_01"] = {**row, "name": f"{name}, distant", "tags": f"{row['tags']} distant lod background"}
            for aid in (f"{stem}_01", f"{stem}Far_01"):
                paints[aid] = {"base": own, "parts": {part: swatch}, "presets": {k: {"set": {part: v}} for k, v in others.items()}, "chip": "changed"}
    return assets, paints


ASSETS_BOATS, PAINTS_BOATS = _rows()
BUILD_BOATS = {group: {"script": f"{group}.py", "ids": [f"{stem}{end}" for end in ("_01", "Far_01") for stem in models]} for group, (models, _) in SETS.items()}
