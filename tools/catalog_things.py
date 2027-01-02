"""Things for a desk, a wall or a hand in the style of one time or mood (art/scripts/desk_fifties.py; docs/assets/briefs/fifties-things.md).

Plain data like catalog.py, which merges BUILD_THINGS, ASSETS_THINGS and PAINTS_THINGS at its end. CARRIED says which of them a person can carry and how high
above its foot the hand closes round each, in metres (None: both hands hold it, or an arm).
"""

WHITE, CREAM, BLACK, RED, NAVY, TEAL, GREEN, PINK = "enamel_white", "enamel_cream", "black", "cloth_red", "navy", "trailer_teal", "fabric_green", "fabric_pink"
STEEL, BRASS, WALNUT, LEATHER, MUSTARD, BLUE, GREY = "metal_galv", "gold", "wood_dark", "leather_brown", "fabric_mustard", "label_blue", "office_grey"
DARK, PAPER, OAK, KEYS, CASE = "metal_dark", "paper", "wood_light", "Keys", "Case"
WARM, LIME, HOT, PURPLE, ORANGE = "glow_warm", "glow_green", "glow_red", "alien_violet", "food_orange"
YELLOW, APPLE, BERRY, PALE, IVORY = "paint_yellow", "apple_green", "berry_red", "paint_white", "cream"
CYAN, VIOLET, AMBER, SLATE = "glow_cyan", "glow_violet", "glow_amber", "alien_dark"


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


def _future(name, type_, tags):
    return _row(name, type_, f"future futuristic neon cyberpunk glow {tags}")


FUTURE = {
    "GO_HoloGlobe_01": _future("Holographic globe", "decor/electronics/hologram", "desk hologram globe world map earth projector"),
    "GD_HoloKoi_01": _future("Holographic koi", "decor/electronics/hologram", "desk hologram fish koi pond projector calm"),
    "GO_HoloKeys_01": _future("Projected keyboard", "decor/electronics/keyboard", "desk hologram keyboard keys projector typing"),
    "GO_ClearScreen_01": _future("See-through side screen", "decor/electronics/monitor", "desk screen glass display charts data"),
    "GO_TubeClock_01": _future("Glow tube clock", "decor/desk/clock", "desk clock tubes digits time walnut retro"),
    "GD_PlasmaGlobe_01": _future("Plasma globe", "decor/electronics/plasma-globe", "desk lightning ball glass violet toy science"),
    "GO_DataCrystals_01": _future("Data crystals in a rack", "decor/electronics/data-crystals", "desk crystals memory storage data"),
    "GD_HelperBot_01": _future("Desk helper robot", "decor/electronics/robot", "desk robot helper assistant toy pencil face"),
    "GD_HoverBonsai_01": _future("Hovering bonsai", "decor/plants/bonsai", "desk plant tree bonsai floating magnet levitating"),
    "GD_TinyCity_01": _future("Neon city in a box", "decor/desk/diorama", "desk city towers night skyline diorama glass box"),
    "GD_SpacePorthole_01": _future("Porthole to space", "decor/wall/screen", "wall window screen planet ring stars ship"),
    "FD_NoodleBowl_01": _future("Bowl of noodles", "food/meals/noodles", "carry food noodles ramen soup egg chopsticks street"),
    "FD_GlowDrink_01": _future("Glowing drink", "food/drinks/cocktail", "carry drink glass ice lemon straw party"),
    "GD_Umbrella_Clear_01": _future("Clear umbrella, lit, open", "decor/clutter/umbrella", "carry hand umbrella rain clear dome light"),
    "GD_Umbrella_Clear_02": _future("Clear umbrella, lit, furled", "decor/clutter/umbrella", "carry hand umbrella rain clear closed light"),
}


def _playful(name, type_, tags):
    return _row(name, type_, f"playful fun toy joke {tags}")


PLAYFUL = {
    "GD_RubberChicken_01": _playful("Rubber chicken", "decor/desk/toy", "desk chicken yellow gag prank"),
    "GD_RubberChicken_02": _playful("Rubber chicken, held up", "decor/desk/toy", "carry hand chicken yellow gag prank"),
    "GD_FoamFinger_01": _playful("Foam finger", "decor/desk/toy", "carry hand fan sport number one cheer"),
    "GO_Boombox_01": _playful("Boombox", "decor/electronics/radio", "desk carry music stereo cassette radio 1980s"),
    "GO_Megaphone_01": _playful("Megaphone", "decor/electronics/megaphone", "desk carry loud speaker coach"),
    "FD_BubbleTea_01": _playful("Bubble tea", "food/drinks/tea", "carry drink milk tea pearls straw cup"),
    "GD_Ukulele_01": _playful("Ukulele on a stand", "decor/music/ukulele", "desk music instrument strings"),
    "GD_Ukulele_02": _playful("Ukulele", "decor/music/ukulele", "carry hand music instrument strings"),
    "GD_GiantPencil_01": _playful("Giant pencil", "decor/clutter/giant-pencil", "carry hand big huge yellow eraser"),
    "GD_StarWand_01": _playful("Star wand", "decor/clutter/wand", "carry hand magic fairy star ribbon"),
    "GD_FeatherDuster_01": _playful("Feather duster", "decor/clutter/duster", "carry hand cleaning feathers pink"),
    "GD_MagicHat_01": _playful("Rabbit in a top hat", "decor/desk/toy", "desk magic magician rabbit hat wand show"),
    "GD_DiscoBall_01": _playful("Disco ball on a stand", "decor/desk/disco-ball", "desk party mirror ball dance lights"),
    "GD_ChessSet_01": _playful("Chess game", "decor/desk/board-game", "desk chess board game pieces"),
    "GD_CrystalBall_01": _playful("Crystal ball", "decor/desk/crystal-ball", "desk fortune teller magic glass future"),
    "GD_AnswerBall_01": _playful("Answer ball", "decor/desk/toy", "desk fortune question answer ball black"),
    "GD_MusicBox_01": _playful("Music box with a dancer", "decor/desk/music-box", "desk music ballerina dancer mirror pink"),
    "GD_DeskHoop_01": _playful("Desk basketball hoop", "decor/desk/toy", "desk basketball hoop net sport ball"),
    "GD_DominoLine_01": _playful("Line of dominoes", "decor/desk/toy", "desk dominoes game row colorful"),
    "GD_FidgetSpinner_01": _playful("Fidget spinner", "decor/desk/toy", "desk spin spinner fidget blue"),
    "GD_AntFarm_01": _playful("Ant farm", "decor/desk/ant-farm", "desk ants insects tunnels sand science"),
    "GD_MarbleRun_01": _playful("Marble run", "decor/desk/toy", "desk marbles track wooden balls"),
    "GD_DeskCatapult_01": _playful("Desk catapult", "decor/desk/toy", "desk catapult wooden paper ball throw"),
}
ASSETS_THINGS = {**FIFTIES, **FUTURE, **PLAYFUL}
BUILD_THINGS = {"desk_fifties": {"script": "desk_fifties.py", "ids": list(FIFTIES)}, "desk_future": {"script": "desk_future.py", "ids": list(FUTURE)},
                "desk_playful": {"script": "desk_playful.py", "ids": list(PLAYFUL)}}
CARRIED = {"GD_PressCamera_01": .08, "GD_Handbag_01": .268, "GD_HatBox_01": .315, "GD_Record_01": None, "FD_Milkshake_01": .09,
           "FD_NoodleBowl_01": None, "FD_GlowDrink_01": .06, "GD_Umbrella_Clear_01": .06, "GD_Umbrella_Clear_02": .85,
           "GD_RubberChicken_02": .35, "GD_FoamFinger_01": .03, "GO_Boombox_01": .265, "GO_Megaphone_01": .232, "FD_BubbleTea_01": .075, "GD_Ukulele_02": .36,
           "GD_GiantPencil_01": .20, "GD_StarWand_01": .06, "GD_FeatherDuster_01": .08}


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
    "GD_Record_01": _paint("Teal sleeve", {"Sleeve": TEAL, "Sun": MUSTARD, "Sun ring": RED}, Red_sleeve=("book_red", "paint_yellow", ORANGE), Blue_sleeve=(BLUE, PINK, PURPLE)),
    "FD_Milkshake_01": _paint("Strawberry", {"Shake": PINK, "Straw": RED}, Chocolate=("teddy", RED), Vanilla=("cream", BLUE), Mint=("tile_green", RED)),
    "GD_SunburstClock_01": _paint("Walnut and brass", {"Rays": WALNUT, "Rim and balls": BRASS, "Face": CREAM}, Teal=(TEAL, BRASS, WHITE), Black=(BLACK, BRASS, WHITE)),
    "GO_HoloGlobe_01": _paint("Cyan and green", {"Lines": CYAN, "Land": LIME, "Foot": SLATE}, Amber=(AMBER, WARM), Violet=(VIOLET, CYAN)),
    "GD_HoloKoi_01": _paint("Amber koi", {"Koi": AMBER, "Ripples": CYAN, "Dish": SLATE}, Violet_koi=(VIOLET,), White_dish=(None, None, WHITE)),
    "GO_HoloKeys_01": _paint("Cyan", {"Keys": CYAN, "Side keys": VIOLET, "Projector": SLATE}, Amber=(AMBER, HOT), Green=(LIME, WARM)),
    "GO_ClearScreen_01": _paint("Cyan", {"Charts": CYAN, "Accents": VIOLET, "Line": LIME, "Frame": SLATE}, Amber=(AMBER, HOT, WARM), White_frame=(None, None, None, WHITE)),
    "GO_TubeClock_01": _paint("Walnut", {"Base": WALNUT, "Digits": AMBER, "Rings": BRASS}, Black_and_cyan=(BLACK, CYAN, STEEL), Oak=(OAK, AMBER, "copper")),
    "GD_PlasmaGlobe_01": _paint("Violet", {"Lightning": VIOLET, "Base": SLATE}, Cyan=(CYAN,), Red=(HOT, BLACK)),
    "GO_DataCrystals_01": _paint("Dark rack", {"Rack": SLATE, "Left core": CYAN, "Middle core": VIOLET, "Right core": AMBER}, White_rack=(WHITE,), Green_cores=(None, LIME, LIME, LIME)),
    "GD_HelperBot_01": _paint("White and blue", {"Shell": WHITE, "Trim": BLUE, "Face": CYAN}, Yellow=("paint_yellow", DARK), Pink=(PINK, PURPLE, "glow_white"), Black=(BLACK, "book_red", AMBER)),
    "GD_HoverBonsai_01": _paint("Dark bowl", {"Bowl": SLATE, "Leaves": "leaf_dark", "Foot": WALNUT}, Cherry_blossom=(None, "pink"), White_bowl=(WHITE, None, OAK), Autumn=(None, ORANGE)),
    "GD_TinyCity_01": _paint("Dark base", {"Base": SLATE, "First lights": CYAN, "Second lights": VIOLET}, Walnut_base=(WALNUT,), Warm_lights=(None, AMBER, WARM)),
    "GD_SpacePorthole_01": _paint("Orange planet", {"Rim": STEEL, "Planet": "terracotta", "Clouds": ORANGE, "Ring": WARM}, Blue_planet=(DARK, "fabric_blue", "tile_blue", CYAN),
                                  Violet_planet=(BRASS, PURPLE, "grape_purple", VIOLET)),
    "FD_NoodleBowl_01": _paint("Red bowl", {"Bowl": "berry_red", "Broth": "golden", "Chopsticks": WALNUT}, Blue_bowl=("book_blue",), Spicy=(BLACK, "rust", OAK)),
    "FD_GlowDrink_01": _paint("Violet and cyan", {"Bottom": VIOLET, "Middle": PURPLE, "Top": CYAN}, Sunset=(HOT, ORANGE, WARM), Green=(LIME, "plant_green", "glow_white")),
    "GD_Umbrella_Clear_01": _paint("Cyan light", {"Light": CYAN, "Grip": SLATE}, Violet_light=(VIOLET,), Amber_light=(AMBER, WALNUT)),
    "GD_Umbrella_Clear_02": _paint("Cyan light", {"Light": CYAN, "Grip": SLATE}, Violet_light=(VIOLET,), Amber_light=(AMBER, WALNUT)),
    "GD_RubberChicken_01": _paint("Yellow", {"Skin": YELLOW, "Legs and beak": ORANGE, "Comb": BERRY}, White=(WHITE, ORANGE, BERRY), Brown=("teddy", YELLOW, BERRY)),
    "GD_RubberChicken_02": _paint("Yellow", {"Skin": YELLOW, "Legs and beak": ORANGE, "Comb": BERRY}, White=(WHITE, ORANGE, BERRY), Brown=("teddy", YELLOW, BERRY)),
    "GD_FoamFinger_01": _paint("Blue", {"Hand": BLUE, "Number": PALE}, Red=(BERRY, YELLOW), Green=("pine", BRASS), Black=(BLACK, ORANGE)),
    "GO_Boombox_01": _paint("Dark", {CASE: DARK, "Dial": IVORY, "Speakers": BLACK}, Red=("book_red", PALE, BLACK), Pink=("fabric_pink", IVORY, PURPLE), Blue=(BLUE, PALE, NAVY)),
    "GO_Megaphone_01": _paint("White and red", {"Horn": PALE, "Ends": BERRY, "Grip": BLACK}, Yellow_and_black=(YELLOW, BLACK, DARK), Blue_and_white=(BLUE, PALE, NAVY)),
    "FD_BubbleTea_01": _paint("Milk tea", {"Tea": "tan", "Straw and band": "pink"}, Strawberry=("fabric_pink", PALE), Green_tea=("grape_green", "plant_green"), Taro=("grape_purple", YELLOW)),
    "GD_Ukulele_01": _paint("Light top", {"Top": OAK, "Back and sides": "teddy", "Neck": WALNUT}, Blue=("tile_blue", BLUE), Red=(BERRY, "book_red"), Green=(APPLE, "plant_green")),
    "GD_Ukulele_02": _paint("Light top", {"Top": OAK, "Back and sides": "teddy", "Neck": WALNUT}, Blue=("tile_blue", BLUE), Red=(BERRY, "book_red"), Green=(APPLE, "plant_green")),
    "GD_GiantPencil_01": _paint("Yellow", {"Barrel": YELLOW, "Lead": DARK}, Red=(BERRY, BERRY), Blue=(BLUE, BLUE), Green=("plant_green", "plant_green")),
    "GD_StarWand_01": _paint("Gold star", {"Star": BRASS, "Star edges": "golden", "First ribbon": "pink", "Second ribbon": PURPLE}, Pink_star=("pink", "fabric_pink", PALE, BLUE), Glowing_star=(CYAN, "glow_white", CYAN, VIOLET)),
    "GD_FeatherDuster_01": _paint("Pink and violet", {"Outer feathers": "pink", "Middle feathers": PURPLE, "Handle": WALNUT}, Rainbow=("tile_blue", YELLOW, BERRY), Grey=("fur_grey", PALE, BLACK)),
    "GD_MagicHat_01": _paint("Black hat", {"Hat": BLACK, "Lining and band": BERRY, "Rabbit": PALE}, Violet_hat=(PURPLE, BRASS, PALE), Brown_rabbit=(None, "navy", "teddy")),
    "GD_DiscoBall_01": _paint("Cyan and violet", {"First lights": CYAN, "Second lights": VIOLET, "Foot": BLACK}, Gold=(AMBER, BRASS, WALNUT), Red_and_green=(HOT, LIME, DARK)),
    "GD_ChessSet_01": _paint("Brown and cream", {"Board edge": WALNUT, "Dark squares": LEATHER, "Dark men": BLACK}, Green=("pine", "fabric_green", "dark_brown"), Red_men=(WALNUT, "teddy", "book_red")),
    "GD_CrystalBall_01": _paint("Violet mist", {"Mist": VIOLET, "Globe": "clear_violet", "Star": "glow_white", "Foot": BRASS}, Cyan_mist=(CYAN, "clear_cyan", None, STEEL), Amber_mist=(AMBER, "clear_glass", None, WALNUT), Green_mist=(LIME, "clear_green", None, BLACK)),
    "GD_AnswerBall_01": _paint("Black", {"Ball": BLACK, "Triangle": CYAN, "Foot": BRASS}, Red=("book_red", AMBER, STEEL), Violet=(PURPLE, "glow_white", STEEL)),
    "GD_MusicBox_01": _paint("Pink", {"Box": "fabric_pink", "Edges": BRASS, "Dress": "pink"}, Blue=("fabric_blue", STEEL, PALE), Cream=(CREAM, BRASS, BERRY), Walnut=(WALNUT, BRASS, PURPLE)),
    "GD_DeskHoop_01": _paint("White and red", {"Board": PALE, "Lines": BERRY, "Foot": BLACK}, Blue=(BLUE, PALE, DARK), Black_and_gold=(BLACK, BRASS, WALNUT)),
    "GD_DominoLine_01": _paint("Five colors", {"First": BERRY, "Second": PALE, "Third": BLUE, "Fourth": YELLOW, "Fifth": APPLE}, Black_and_white=(BLACK, PALE, BLACK, PALE, BLACK), Dark=("book_red", PALE, NAVY, "golden", "pine")),
    "GD_FidgetSpinner_01": _paint("Blue", {"Arms": BLUE, "Bearings": STEEL}, Red=(BERRY, BLACK), Black=(BLACK, BRASS), Glowing=(CYAN, DARK)),
    "GD_AntFarm_01": _paint("Green", {"Frame": APPLE, "Ground": "straw", "Tunnels": "teddy"}, Blue=(BLUE, PALE, "tile_blue"), Walnut=(WALNUT, "dough", "dead_wood")),
    "GD_MarbleRun_01": _paint("Bright", {"Top track": BERRY, "Middle track": YELLOW, "Bottom track": BLUE, "Posts": OAK}, Plain=("dough", "dough", "dough", WALNUT), Dark=(PURPLE, BLUE, "tile_blue", BLACK)),
    "GD_DeskCatapult_01": _paint("Oak", {"Frame": OAK, "Arm and wheels": WALNUT}, Walnut=(WALNUT, OAK), Red=(BERRY, BLACK)),
}
