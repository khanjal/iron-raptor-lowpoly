"""Trains and trams for three times (art/scripts/rails_fifties.py, rails_today.py and rails_neon.py; docs/assets/briefs/trains.md).

Plain data like catalog.py, which merges BUILD_RAILS, ASSETS_RAILS and PAINTS_RAILS at its end.
"""

OLD_WORDS, NOW_WORDS, NEON_WORDS = "1950s fifties retro classic", "modern today", "future futuristic neon cyberpunk sci-fi"
CAR, LONG, TRAM = "vehicles/rail/train-car", "vehicles/rail/train", "vehicles/rail/tram"
RED, BLUE, GREEN, TEAL, NAVY, YELLOW, ORANGE, GREY = ("barn_red", "truck_blue", "roof_green", "trailer_teal", "navy", "paint_yellow", "basket_orange", "office_grey")
# id: (name, type, tags, what is painted, its own color by name, its swatch, other colors)
FIFTIES = {
    "GV_ElevatedCar_Fifties_01": ("Elevated train car, 1950s", CAR, "city el transit subway metro green cream", "Lower sides", "Green", "fabric_green", {"Red": RED, "Blue": BLUE}),
    "GV_Streetcar_Fifties_01": ("Streetcar, 1950s", TRAM, "trolley tram streamlined pole wire city", "Lower sides", "Red", RED, {"Green": GREEN, "Blue": BLUE}),
    "GV_Streamliner_Fifties_01": ("Diesel engine with round nose, 1950s", LONG, "locomotive streamliner portholes railroad", "Body", "Maroon", "book_red", {"Green": GREEN, "Navy": NAVY}),
    "GV_StreamlinerCoach_Fifties_01": ("Steel coach, 1950s", CAR, "streamliner stainless ribbed railroad passenger", "Band over the windows", "Maroon", "book_red", {"Green": GREEN, "Navy": NAVY}),
}
TODAY = {
    "GV_TrainEngine_01": ("Passenger engine", LONG, "locomotive diesel electric railroad", "Lower sides", "Teal", TEAL, {"Blue": BLUE, "Red": "cloth_red"}),
    "GV_TrainCoach_01": ("Train coach", CAR, "passenger railroad carriage smooth", "Lower sides and doors", "Teal", TEAL, {"Blue": BLUE, "Red": "cloth_red"}),
    "GV_Tram_01": ("Low-floor tram", TRAM, "streetcar light rail city pantograph", "Body", "Yellow", YELLOW, {"Green": GREEN, "Red": "cloth_red", "Gray": GREY}),
}
FUTURE = {
    "GV_ElevatedCar_Neon_01": ("Elevated train car, neon future", CAR, "city el transit subway metro", "Body", "Dark gray", "office_dark", {"Navy": NAVY, "Teal": TEAL}),
    "GV_Glider_Neon_01": ("Gliding train, first car, neon future", LONG, "maglev bullet hover fast nose", "Body", "White", "paint_white", {"Gray": GREY, "Orange": ORANGE}),
    "GV_Glider_Neon_02": ("Gliding train, middle car, neon future", CAR, "maglev bullet hover fast coach", "Body", "White", "paint_white", {"Gray": GREY, "Orange": ORANGE}),
    "GV_Tram_Neon_01": ("Street tram, neon future", TRAM, "streetcar light rail city glass", "Body", "Dark gray", "office_dark", {"Navy": NAVY, "Teal": TEAL}),
}
SETS = {"rails_fifties": (FIFTIES, OLD_WORDS), "rails_today": (TODAY, NOW_WORDS), "rails_neon": (FUTURE, NEON_WORDS)}


def _rows():
    assets, paints = {}, {}
    for models, words in SETS.values():
        for aid, (name, kind, tags, part, own, swatch, others) in models.items():
            group = "glider-neon" if aid.startswith("GV_Glider") else None
            assets[aid] = {"name": name, "type": kind, "tags": " ".join(dict.fromkeys(f"new train rail railway {words} {tags}".split())), "group": group}
            paints[aid] = {"base": own, "parts": {part: swatch}, "presets": {k: {"set": {part: v}} for k, v in others.items()}, "chip": "changed"}
    return assets, paints


ASSETS_RAILS, PAINTS_RAILS = _rows()
BUILD_RAILS = {group: {"script": f"{group}.py", "ids": list(models)} for group, (models, _) in SETS.items()}
