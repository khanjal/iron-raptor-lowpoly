"""Aircraft of the 1950s, today and a neon future (art/scripts/aircraft_fifties.py, aircraft_today.py and aircraft_neon.py;
docs/assets/briefs/aircraft.md), each with a version for far off.

Plain data like catalog.py, which merges BUILD_AIRCRAFT, ASSETS_AIRCRAFT and PAINTS_AIRCRAFT at its end.
"""

AIR = "vehicles/air"
OLD_WORDS, NOW_WORDS, NEON_WORDS = "1950s fifties retro classic", "modern today", "future futuristic neon cyberpunk sci-fi"
RED, BLUE, GREEN, TEAL, NAVY, BLACK, WHITE, GREY, ORANGE, YELLOW = ("barn_red", "truck_blue", "roof_green", "trailer_teal", "navy", "black", "enamel_white", "office_grey",
                                                                   "basket_orange", "paint_yellow")
CLOTH = {"Green": GREEN, "Orange": ORANGE, "Navy": NAVY}
# id without "_01": (name, type, tags, what is painted, its own color by name, its swatch, other colors)
FIFTIES = {
    "GV_PropLiner_Fifties": ("Propeller airliner, 1950s", f"{AIR}/airliner", "plane four engines passengers", "Line and tail", "Red", "label_red", {"Blue": BLUE, "Green": GREEN, "Navy": NAVY}),
    "GV_Biplane_Fifties": ("Biplane, 1950s", f"{AIR}/small-plane", "open cockpit trainer wood fabric", "Body", "Blue", BLUE, {"Green": GREEN, "Orange": ORANGE, "Red": RED}),
    "GV_BannerPlane_Fifties": ("Biplane towing a banner, 1950s", f"{AIR}/small-plane", "aerial advertising plain cloth", "Banner's edges", "Red", "label_red", CLOTH),
    "GV_Blimp_Fifties": ("Blimp, 1950s", f"{AIR}/airship", "lighter than air gondola balloon", "Belt and fins", "Red", "label_red", {"Blue": BLUE, "Green": GREEN, "Navy": NAVY}),
}
TODAY = {
    "GV_BusinessJet": ("Business jet", f"{AIR}/jet", "private plane winglets t-tail", "Belly, line and fin", "Blue", BLUE, {"Red": RED, "Black": BLACK, "Green": GREEN}),
    "GV_Helicopter": ("Light helicopter", f"{AIR}/helicopter", "rotor chopper skids", "Body", "Red", RED, {"Blue": BLUE, "Green": GREEN, "Black": BLACK}),
    "GV_SmallPlane": ("Small high-wing plane", f"{AIR}/small-plane", "propeller trainer four seats", "Stripe and fin", "Orange", ORANGE, {"Blue": BLUE, "Red": RED, "Green": GREEN}),
}
FUTURE = {
    "GV_Airship_Neon": ("Airship with lit panels, neon future", f"{AIR}/airship", "cruise deck fans glowing", "Hull and fins", "Dark", "alien_dark", {"Navy": NAVY, "Gray": GREY}),
    "GV_Tiltrotor_Neon": ("Tiltrotor, neon future", f"{AIR}/helicopter", "rotor pods passengers", "Wing and fin", "Orange", ORANGE, {"Yellow": YELLOW, "Teal": TEAL, "Red": RED}),
    "GV_Shuttle_Neon": ("Orbital shuttle, neon future", f"{AIR}/shuttle", "space plane engines orbit", "Fins", "Orange", ORANGE, {"Yellow": YELLOW, "Teal": TEAL, "Red": RED}),
}
SETS = {"aircraft_fifties": (FIFTIES, OLD_WORDS), "aircraft_today": (TODAY, NOW_WORDS), "aircraft_neon": (FUTURE, NEON_WORDS)}
NEAR = [f"{stem}_01" for models, _ in SETS.values() for stem in models]


def far_id(aid):
    return aid.removesuffix("_01") + "Far_01"


def _rows():
    assets, paints = {}, {}
    for models, words in SETS.values():
        for stem, (name, kind, tags, part, own, swatch, others) in models.items():
            row = {"name": name, "type": kind, "tags": f"new aircraft flying sky {words} {tags}", "group": stem.lower().replace("_", "-")}
            assets[f"{stem}_01"] = row
            assets[f"{stem}Far_01"] = {**row, "name": f"{name}, distant", "tags": f"{row['tags']} distant lod background"}
            for aid in (f"{stem}_01", f"{stem}Far_01"):
                paints[aid] = {"base": own, "parts": {part: swatch}, "presets": {k: {"set": {part: v}} for k, v in others.items()}, "chip": "changed"}
    return assets, paints


ASSETS_AIRCRAFT, PAINTS_AIRCRAFT = _rows()
BUILD_AIRCRAFT = {group: {"script": f"{group}.py", "ids": [f"{stem}{end}" for end in ("_01", "Far_01") for stem in models]} for group, (models, _) in SETS.items()}
