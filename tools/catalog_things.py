"""Things for a desk, a wall or a hand in the style of one time or mood (art/scripts/desk_fifties.py; docs/assets/briefs/fifties-things.md).

Plain data like catalog.py, which merges BUILD_THINGS, ASSETS_THINGS and PAINTS_THINGS at its end. CARRIED says which of them a person can carry and how high
above its foot the hand closes round each, in metres (None: both hands hold it, or an arm).
"""

WHITE, CREAM, BLACK, RED, NAVY, TEAL, GREEN, PINK = "enamel_white", "enamel_cream", "black", "cloth_red", "navy", "trailer_teal", "fabric_green", "fabric_pink"
STEEL, BRASS, WALNUT, LEATHER, MUSTARD, BLUE, GREY = "metal_galv", "gold", "wood_dark", "leather_brown", "fabric_mustard", "label_blue", "office_grey"
DARK, PAPER, OAK, KEYS, CASE = "metal_dark", "paper", "wood_light", "Keys", "Case"


def _row(name, type_, tags):
    return {"name": name, "type": type_, "tags": f"new {tags}", "group": None}


def _fifties(name, type_, tags):
    return _row(name, type_, f"1950s fifties vintage retro {tags}")


FIFTIES = {
    "GO_Typewriter_01": _fifties("Typewriter", "decor/desk/typewriter", "desk office writing keys paper novel"),
    "GO_CardWheel_01": _fifties("Rotary card file", "decor/desk/card-file", "desk office addresses cards index contacts"),
    "GO_AddingMachine_01": _fifties("Adding machine", "decor/desk/adding-machine", "desk office accounting calculator crank numbers"),
    "GO_InkSet_01": _fifties("Fountain pen and ink", "decor/desk/pen-stand", "desk office writing pen ink bottle"),
    "GO_Blotter_01": _fifties("Desk blotter with a letter", "decor/electronics/desk-mat", "desk office pad leather letter writing"),
    "GD_AlarmClock_01": _fifties("Twin bell alarm clock", "decor/desk/clock", "desk clock alarm bells time"),
    "GD_TapeRecorder_01": _fifties("Reel tape recorder", "decor/electronics/tape-recorder", "desk music audio reels tape"),
    "GH_CoffeePot_01": _fifties("Stovetop coffee pot", "decor/kitchenware/coffee-pot", "coffee percolator kitchen drink"),
    "GD_PressCamera_01": _fifties("Press camera with flash", "decor/electronics/camera", "desk carry camera photo news bellows flash"),
    "GD_Handbag_01": _fifties("Handbag", "decor/clutter/handbag", "carry hand bag purse clasp"),
    "GD_HatBox_01": _fifties("Striped hatbox", "decor/clutter/hat-box", "carry hand box hat round stripes shopping"),
    "GD_Record_01": _fifties("Record in its sleeve", "decor/electronics/record", "desk carry music record album vinyl"),
    "FD_Milkshake_01": _fifties("Strawberry milkshake", "food/drinks/milkshake", "carry drink diner dessert ice cream cherry straw"),
    "GD_SunburstClock_01": _fifties("Sunburst wall clock", "decor/wall/clock", "wall clock time atomic rays brass"),
}
ASSETS_THINGS = {**FIFTIES}
BUILD_THINGS = {"desk_fifties": {"script": "desk_fifties.py", "ids": list(FIFTIES)}}
CARRIED = {"GD_PressCamera_01": .08, "GD_Handbag_01": .268, "GD_HatBox_01": .315, "GD_Record_01": None, "FD_Milkshake_01": .09}


def _paint(base, parts, **presets):
    """A model's color parts and its presets; a preset gives one swatch per part, in order (None: as built). Underscores in names are spaces."""
    return {"base": base, "parts": parts, "presets": {
        name.replace("_", " "): {"set": {part: swatch for part, swatch in zip(parts, swatches) if swatch}} for name, swatches in presets.items()}}


PAINTS_THINGS = {
    "GO_Typewriter_01": _paint("Teal", {CASE: TEAL, KEYS: CREAM}, Black=(BLACK, WHITE), Red=(RED, CREAM), Green=(GREEN, CREAM)),
    "GO_CardWheel_01": _paint("Steel", {"Frame": STEEL, "Knobs": BLACK}, Brass=(BRASS, LEATHER), Black=(DARK, RED)),
    "GO_AddingMachine_01": _paint("Green", {CASE: GREEN, KEYS: CREAM, "Middle keys": MUSTARD, "Side keys": RED}, Grey=(GREY, WHITE, DARK, RED), Brown=("fabric_brown", CREAM, "tan", "tractor_green")),
    "GO_InkSet_01": _paint("Blue ink", {"Pen and ink": NAVY, "Tray": WALNUT, "Nib and bands": BRASS}, Red_ink=("book_red", OAK), Green_ink=("pine", WALNUT, STEEL)),
    "GO_Blotter_01": _paint("Green", {"Pad": GREEN, "Side strips": LEATHER, "Ink": NAVY}, Red=("book_red", BLACK), Blue=("fabric_blue", "dark_brown")),
    "GD_AlarmClock_01": _paint("Red", {CASE: RED, "Bells": BRASS}, Teal=(TEAL, BRASS), Black=(BLACK, "copper"), Cream=(CREAM, BRASS)),
    "GD_TapeRecorder_01": _paint("Teal", {CASE: TEAL, "Top": CREAM, "Tape and handle": LEATHER}, Red=(RED, WHITE, "dark_brown"), Grey=("grey_suit", GREY, "dark_brown")),
    "GH_CoffeePot_01": _paint("Steel", {"Pot": STEEL, "Stripe": RED, "Handle": BLACK}, Blue_enamel=("fabric_blue", WHITE), Copper=("copper", "dark_brown")),
    "GD_PressCamera_01": _paint("Black", {"Body": BLACK, "Bellows": "fabric_red"}, Brown=(LEATHER, BLACK), Green=("pine", "dark_brown")),
    "GD_Handbag_01": _paint("Red", {"Bag": RED, "Frame and clasp": BRASS}, Black=(BLACK, BRASS), Navy=(NAVY, STEEL), Cream=(CREAM, BRASS)),
    "GD_HatBox_01": _paint("Pink and white", {"Stripes": PINK, "Box": WHITE, "Cord and lid": BLACK}, Blue=("tile_blue", WHITE, NAVY), Yellow=("lemon", WHITE, "dark_brown")),
    "GD_Record_01": _paint("Teal sleeve", {"Sleeve": TEAL, "Sun": MUSTARD, "Sun ring": RED}, Red_sleeve=("book_red", "paint_yellow", "food_orange"), Blue_sleeve=(BLUE, PINK, "alien_violet")),
    "FD_Milkshake_01": _paint("Strawberry", {"Shake": PINK, "Straw": RED}, Chocolate=("teddy", RED), Vanilla=("cream", BLUE), Mint=("tile_green", RED)),
    "GD_SunburstClock_01": _paint("Walnut and brass", {"Rays": WALNUT, "Rim and balls": BRASS, "Face": CREAM}, Teal=(TEAL, BRASS, WHITE), Black=(BLACK, BRASS, WHITE)),
}
