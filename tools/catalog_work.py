"""Farm, dock and boat-ramp vehicles for three times (art/scripts/work_fifties.py, work_today.py and work_neon.py; docs/assets/briefs/work-vehicles.md).

Plain data like catalog.py, which merges BUILD_WORK, ASSETS_WORK and PAINTS_WORK at its end.
"""

OLD_WORDS, NOW_WORDS, NEON_WORDS = "1950s fifties retro classic", "modern today", "future futuristic neon sci-fi"
TRACTOR, WAGON, HARVESTER = "vehicles/farm/tractor", "vehicles/farm/wagon", "vehicles/farm/harvester"
LIFTER, BOAT = "vehicles/road/container-handler", "vehicles/road/boat-trailer"
RED, BLUE, GREEN, TEAL, NAVY, YELLOW, ORANGE, GREY, WHITE = ("barn_red", "truck_blue", "tractor_green", "trailer_teal", "navy", "paint_yellow", "basket_orange", "office_grey", "paint_white")
HAY_WORDS, GRAIN_WORDS, BOAT_WORDS = "farm hay straw bales harvest", "farm combine grain wheat harvest reel", "boat motorboat trailer lake ramp"
# id: (name, type, tags, what is painted, its own color by name, its swatch, other colors)
FIFTIES = {
    "GV_Tractor_Fifties_01": ("Tractor, 1950s", TRACTOR, "farm row crop open seat", "Body", "Teal", TEAL, {"Red": RED, "Orange": ORANGE, "Green": GREEN}),
    "GV_HayWagon_Fifties_01": ("Hay wagon, 1950s", WAGON, f"wooden {HAY_WORDS}", "Wheels", "Red", RED, {"Green": GREEN, "Yellow": YELLOW}),
    "GV_Combine_Fifties_01": ("Harvester, 1950s", HARVESTER, f"umbrella open platform {GRAIN_WORDS}", "Machine parts", "Orange", ORANGE, {"Red": RED, "Green": GREEN}),
    "GV_Forklift_Fifties_01": ("Forklift, 1950s", "vehicles/road/forklift", "dock warehouse crates pallet", "Body", "Yellow", YELLOW, {"Orange": ORANGE, "Green": GREEN}),
    "GV_BoatTrailer_Fifties_01": ("Boat on a trailer, 1950s", BOAT, f"runabout fins {BOAT_WORDS}", "Boat", "Teal", TEAL, {"Blue": BLUE, "Green": GREEN}),
}
TODAY = {
    "GV_BaleWagon_01": ("Wagon of round bales", WAGON, HAY_WORDS, "Wagon", "Green", GREEN, {"Red": RED, "Blue": BLUE}),
    "GV_Combine_01": ("Harvester", HARVESTER, f"cab tank {GRAIN_WORDS}", "Body", "Green", GREEN, {"Red": RED, "Blue": BLUE}),
    "GV_ReachStacker_01": ("Container handler", LIFTER, "reach stacker port harbor dock boom lift", "Machine", "Yellow", YELLOW, {"Orange": ORANGE, "Red": RED}),
    "GV_BoatTrailer_01": ("Boat on a trailer", BOAT, f"fishing roof {BOAT_WORDS}", "Boat", "Blue", BLUE, {"Green": GREEN, "Red": RED}),
}
FUTURE = {
    "GV_FieldRobot_Neon_01": ("Field robot, neon future", TRACTOR, "farm driverless robot sowing seeder", "Body", "Orange", ORANGE, {"Green": GREEN, "Teal": TEAL}),
    "GV_Harvester_Neon_01": ("Harvester, neon future", HARVESTER, f"tracks {GRAIN_WORDS}", "Side panels", "Teal", TEAL, {"Orange": ORANGE, "Green": GREEN}),
    "GV_ContainerCarrier_Neon_01": ("Container carrier, neon future", LIFTER, "driverless robot port harbor dock flat", "Container", "Teal", TEAL, {"Red": RED, "Blue": BLUE, "White": WHITE}),
    "GV_BoatTrailer_Neon_01": ("Boat on a hovering trailer, neon future", BOAT, f"hover lift {BOAT_WORDS}", "Boat", "Navy", NAVY, {"Red": RED, "Gray": GREY}),
}
SETS = {"work_fifties": (FIFTIES, OLD_WORDS), "work_today": (TODAY, NOW_WORDS), "work_neon": (FUTURE, NEON_WORDS)}


def _rows():
    assets, paints = {}, {}
    for models, words in SETS.values():
        for aid, (name, kind, tags, part, own, swatch, others) in models.items():
            assets[aid] = {"name": name, "type": kind, "tags": " ".join(dict.fromkeys(f"new {words} {tags}".split())), "group": None}
            paints[aid] = {"base": own, "parts": {part: swatch}, "presets": {k: {"set": {part: v}} for k, v in others.items()}, "chip": "changed"}
    return assets, paints


ASSETS_WORK, PAINTS_WORK = _rows()
BUILD_WORK = {group: {"script": f"{group}.py", "ids": list(models)} for group, (models, _) in SETS.items()}
