"""Far pieces for street music, squares and river banks (art/scripts/street_music.py, city_squares.py; docs/assets/briefs/street-music.md, city-squares.md).

Plain data like catalog.py, which merges BUILD_SQUARES, ASSETS_SQUARES and PAINTS_SQUARES at its end.
"""

RED, BLUE, GREEN, WHITE, BLACK, TEAL = "cloth_red", "truck_blue", "tractor_green", "enamel_white", "black", "trailer_teal"
GREY, DARK, PINE, STONE, WARM = "office_grey", "office_dark", "pine", "stucco", "food_orange"
MUSIC, PALE, DARK_STONE, SHELLS, ON_GREEN = "street/music", "Light stone", "Dark stone", "Drums", "Green"
STONES = {"Gray stone": GREY, DARK_STONE: DARK}
BUSK = "street music busker instrument band"
NIGHT = "Dark blue"

# id: (name, type, tags, name of its own color, {part: swatch}, {preset: swatch of the first part, or {part: swatch}})
PLAYED = {
    "GR_BuskerDrumKitFar_01": ("Small drum kit", f"{MUSIC}/drums", f"{BUSK} drums cymbal stool", "Red", {SHELLS: RED}, {"Blue": BLUE, "White": "cream", ON_GREEN: GREEN}),
    "GR_BuskerStandUpDrumsFar_01": ("Stand-up drums", f"{MUSIC}/drums", f"{BUSK} drums cymbal cowbell standing", "Blue", {SHELLS: BLUE}, {"Red": RED, "Orange": WARM}),
    "GR_BuskerKeyboardFar_01": ("Keyboard on a stand", f"{MUSIC}/keyboard", f"{BUSK} electric piano keys", "Black", {"Case": "shoe_black"}, {"Red": RED, NIGHT: "navy"}),
    "GR_BuskerDoubleBassFar_01": ("Double bass", f"{MUSIC}/strings", f"{BUSK} upright bass jazz strings", "Amber", {"Front": WARM, "Body and neck": "leather_brown"},
                                  {"Dark brown": {"Front": "fabric_brown", "Body and neck": "dark_brown"}}),
    "GR_BuskerMicrophoneFar_01": ("Microphone on a stand", f"{MUSIC}/sound", f"{BUSK} microphone singer", "Steel", {"Pole and grille": "metal_galv"}, {"Gold": "gold"}),
    "GR_BuskerAmplifierFar_01": ("Small amplifier", f"{MUSIC}/sound", f"{BUSK} amplifier speaker guitar", "Blue cloth", {"Cloth": "denim"}, {"Brown cloth": "tan", "Gray cloth": "fabric_grey"}),
    "GR_BuskerGuitarCaseFar_01": ("Open guitar case with coins", f"{MUSIC}/case", f"{BUSK} guitar case coins tips money", "Red lining", {"Lining": RED}, {"Blue lining": BLUE, "Green lining": GREEN}),
}
SET = {
    "GR_StoneBenchFar_01": ("Long stone bench with plants", "street/square/bench", "city square plaza seat planter", PALE, {"Block": STONE}, STONES),
    "GR_TaxiStandFar_01": ("Taxi stand", "street/square/taxi-stand", "city square station taxi rank shelter roof", "White roof", {"Roof": WHITE}, {"Dark roof": DARK, "Teal roof": TEAL}),
    "GR_SquareClockFar_01": ("Clock on a post", "street/square/clock", "city square clock four faces iron", ON_GREEN, {"Ironwork": PINE}, {"Black": BLACK, NIGHT: "navy"}),
    "GR_FlowerRoundFar_01": ("Round flower bed", "street/square/flower-bed", "city square flowers roundabout garden", PALE, {"Edge": STONE}, STONES),
    "GR_JetFountainFar_01": ("Fountain in the pavement", "street/square/fountain", "city square fountain jets water play", PALE, {"Edge": STONE}, {"Gray stone": GREY, "Red stone": "terracotta"}),
    "GR_BowlFountainFar_01": ("Bowl fountain", "street/square/fountain", "city square fountain basin bowl water", PALE, {"Basin and bowl": STONE}, STONES),
    "GR_RiderStatueFar_01": ("Statue of a rider", "street/square/statue", "city square monument horse rider bronze pedestal", "Brown bronze", {"Bronze": "fabric_brown", "Pedestal": STONE},
                             {"Green bronze": "tile_green", "Dark bronze, gray stone": {"Bronze": "metal_dark", "Pedestal": GREY}}),
    **{f"GR_WaterBusPierFar_0{k}": (f"Water bus pier, quay {high} m", "street/river/pier", "river bank ferry pontoon ticket hut shelter walkway", "Blue", {"Roofs and sign": BLUE}, {ON_GREEN: GREEN, "Red": RED, "Gray": GREY})
       for k, high in ((1, "6"), (2, "7"), (3, "4.5"))},
    "GR_BookStallFar_01": ("Book stall on the river wall", "street/river/stall", "river bank books prints second-hand box", "Dark green", {"Box": PINE}, {"Brown": "dark_brown", "Blue": "navy"}),
    "GV_HouseboatFar_01": ("Houseboat", "vehicles/water/houseboat", "river canal barge home boat", NIGHT, {"Hull and frames": "navy"}, {ON_GREEN: PINE, "Red": RED, "Black": BLACK}),
}
ROWS = {**PLAYED, **SET}
ASSETS_SQUARES = {aid: {"name": f"{name}, distant", "type": kind, "tags": f"new distant lod background {tags}", "group": None} for aid, (name, kind, tags, *_) in ROWS.items()}
PAINTS_SQUARES = {aid: {"base": own, "parts": parts, "presets": {k: {"set": v if isinstance(v, dict) else {next(iter(parts)): v}} for k, v in others.items()}, "chip": "changed"}
                  for aid, (_, _, _, own, parts, others) in ROWS.items()}
BUILD_SQUARES = {
    "street_music": {"script": "street_music.py", "ids": list(PLAYED)},
    "city_squares": {"script": "city_squares.py", "ids": list(SET)},
}
