"""Plants, toys and keepsakes for a desk, a shelf or an office corner (art/scripts/office_plants.py, desk_toys.py, desk_finds.py).

Plain data like catalog.py, which merges BUILD_DECOR, ASSETS_DECOR and PAINTS_DECOR at its end.
"""

WHITE, RED, GREEN, YELLOW, NAVY, TEAL = "enamel_white", "label_red", "apple_green", "paint_yellow", "book_blue", "trailer_teal"
CREAM, VIOLET = "horn_cream", "alien_violet"
SPOTS, BELLY, SAILS_A, SAILS_B = "Back spots", "Belly", "First sails", "Second sails"          # part names used more than once
TERRACOTTA, BLACK, PORCELAIN = "terracotta", "black", "porcelain"
LEAF, DEEP, SOIL, STEEL, WALNUT, ORANGE, SKY, BLUE = "plant_green", "pine", "dirt", "metal_galv", "wood_dark", "food_orange", "tile_blue", "truck_blue"


def _plant(kind, name, words):
    return {"name": name, "type": f"decor/plants/{kind}", "tags": f"new plant houseplant indoor office {words}", "group": None}


def _toy(kind, name, words):
    return {"name": name, "type": f"decor/toys/{kind}", "tags": f"new desk toy office {words}", "group": None}


def _keepsake(kind, name, words):
    return {"name": name, "type": f"decor/collectibles/{kind}", "tags": f"new desk shelf keepsake collectible {words}", "group": None}


PLANTS = {
    "GD_Succulent_01": _plant("succulent", "Succulent in a pot", "desk echeveria rosette small"),
    "GD_SucculentTray_01": _plant("succulent-tray", "Tray of succulents", "desk echeveria rosette cactus planter"),
    "GD_BarrelCactus_01": _plant("barrel-cactus", "Round cactus", "desk cactus spines small"),
    "GD_Aloe_01": _plant("aloe", "Aloe", "desk aloe vera succulent"),
    "GD_Bonsai_01": _plant("bonsai", "Bonsai tree", "desk bonsai tree japanese miniature"),
    "GD_LuckyBamboo_01": _plant("lucky-bamboo", "Lucky bamboo in a vase", "desk bamboo vase pebbles"),
    "GD_Orchid_01": _plant("orchid", "Orchid", "desk orchid flower moth phalaenopsis"),
    "GD_SpiderPlant_01": _plant("spider-plant", "Spider plant", "desk shelf striped leaves"),
    "GD_Pothos_01": _plant("pothos", "Trailing pothos", "desk shelf trailing vine ivy"),
    "GD_Terrarium_01": _plant("terrarium", "Glass terrarium", "desk glass fern moss miniature"),
    "GD_Monstera_01": _plant("monstera", "Monstera", "floor large leaves swiss cheese tropical"),
    "GD_FiddleLeafFig_01": _plant("fiddle-leaf-fig", "Fiddle-leaf fig", "floor tall tree large leaves ficus"),
}
TOYS = {
    "GD_TinRobot_01": _toy("tin-robot", "Tin robot", "robot retro wind-up figure"),
    "GD_PuzzleCube_01": _toy("puzzle-cube", "Twist puzzle cube", "puzzle cube twist colors"),
    "GD_Bobblehead_01": _toy("bobblehead", "Office worker bobblehead", "bobblehead figure nodding head coffee"),
    "GD_WaxLamp_01": _toy("wax-lamp", "Wax motion lamp", "lamp light glow retro wax blobs"),
    "GD_DrinkingBird_01": _toy("drinking-bird", "Drinking bird", "bird glass science dipping"),
    "GD_Hourglass_01": _toy("hourglass", "Hourglass", "sand timer clock wood"),
    "GD_SpringToy_01": _toy("spring-toy", "Walking spring", "spring coil rainbow plastic stairs"),
    "GD_ZenGarden_01": _toy("sand-garden", "Desk sand garden", "zen sand rake stones calm"),
    "GD_BurrPuzzle_01": _toy("burr-puzzle", "Wooden burr puzzle", "puzzle wood interlocking brain teaser"),
    "GD_Pinwheel_01": _toy("pinwheel", "Pinwheel", "pinwheel wind spinner paper"),
    "GD_PaperCrane_01": _toy("paper-crane", "Paper crane", "origami crane bird paper folded"),
    "GD_Dice_01": _toy("dice", "Dice cup and dice", "dice cup game board leather"),
}
KEEPSAKES = {
    "GD_SnowGlobe_01": _keepsake("snow-globe", "Snow globe", "snow globe cabin winter glass souvenir"),
    "GD_NestingDolls_01": _keepsake("nesting-dolls", "Nesting dolls", "dolls wood painted folk stacking"),
    "GD_ModelRocket_01": _keepsake("model-rocket", "Model rocket", "rocket space retro model"),
    "GD_ShipInBottle_01": _keepsake("ship-in-a-bottle", "Ship in a bottle", "ship bottle glass sailing model"),
    "GD_Geode_01": _keepsake("geode", "Amethyst geode", "crystal rock mineral stone purple"),
    "GD_DinoFigure_01": _keepsake("dinosaur-figure", "Toy dinosaur", "dinosaur figure long neck sauropod toy"),
}
ASSETS_DECOR = {**PLANTS, **TOYS, **KEEPSAKES}
BUILD_DECOR = {
    "office_plants": {"script": "office_plants.py", "ids": list(PLANTS)},
    "desk_toys": {"script": "desk_toys.py", "ids": list(TOYS)},
    "desk_finds": {"script": "desk_finds.py", "ids": list(KEEPSAKES)},
}

# What each paintable swatch of a model colors, as the browser shows it. The models without colour variants have theirs in art/data/part_names.json.
PARTS = {
    "GD_Succulent_01": {"Leaves": "tile_green", "Pot": PORCELAIN, "Soil": SOIL, "Leaf tips": "fabric_pink"},
    "GD_SucculentTray_01": {"Trough": TERRACOTTA, "Gravel": CREAM, "Rosette": "corn_leaf", "Cactus": LEAF},
    "GD_BarrelCactus_01": {"Pot": NAVY, "Stem": LEAF, "Soil": SOIL, "Spines": YELLOW},
    "GD_Aloe_01": {"Leaves": "fabric_green", "Pot": TERRACOTTA, "Soil": SOIL},
    "GD_Bonsai_01": {"Dish": NAVY, "Moss": "grass", "Inner foliage": DEEP, "Needles": LEAF, "Top needles": "corn_leaf"},
    "GD_Orchid_01": {"Pot": "office_grey", "Leaves": LEAF, "Petals": PORCELAIN, "Potting bark": "bark"},
    "GD_SpiderPlant_01": {"Pot": TEAL, "Leaves": LEAF, "Soil": SOIL, "Leaf stripes": "cream"},
    "GD_Pothos_01": {"Leaves": LEAF, "Pot": PORCELAIN, "Stand": "wood_light", "Soil": SOIL, "Pale leaves": "corn_leaf"},
    "GD_Monstera_01": {"Leaves": LEAF, "Dark leaves": DEEP, "Pot": PORCELAIN, "Stems": GREEN, "Soil": SOIL},
    "GD_FiddleLeafFig_01": {"Leaves": LEAF, "Dark leaves": DEEP, "Planter": "office_grey", "Stand": "wood_light", "Trunk": "bark"},
    "GD_TinRobot_01": {"Body": TEAL, "Feet and hands": RED, "Arms and legs": STEEL},
    "GD_WaxLamp_01": {"Base and cap": STEEL, "Wax": "glow_red"},
    "GD_DrinkingBird_01": {"Stand": TEAL, "Head and liquid": RED, "Hat": BLACK},
    "GD_ModelRocket_01": {"Stand": WALNUT, "Nose and fins": RED, "Body": WHITE, "Nozzle": STEEL},
    "GD_SnowGlobe_01": {"Foot": WALNUT, "Snow": WHITE, "Foot bands": "gold", "Cabin": RED, "Trees": DEEP},
    "GD_DinoFigure_01": {"Body": GREEN, BELLY: "lettuce_heart", SPOTS: "grass"},
    "GD_PaperCrane_01": {"Folded paper": "fabric_pink"},
    "GD_Pinwheel_01": {SAILS_A: RED, SAILS_B: SKY, "Base": WALNUT, "Stick": "wood_light"},
}
_POTS = (("White", PORCELAIN), ("Terracotta", TERRACOTTA), ("Navy", NAVY), ("Teal", TEAL), ("Yellow", YELLOW), ("Black", BLACK))


def _paint(aid, base, part, choices):
    """Colour variants of one part of a model: a preset per (name, swatch), next to the colour it is built in."""
    return {"base": base, "parts": PARTS[aid], "presets": {name: {"set": {part: swatch}} for name, swatch in choices}, "chip": "changed"}


def _pot(aid, base, part="Pot"):
    """The same plant in the other pots."""
    return _paint(aid, f"{base} {part.lower()}", part, [(f"{name} {part.lower()}", swatch) for name, swatch in _POTS if name != base and swatch not in PARTS[aid].values()])


PAINTS_DECOR = {aid: _pot(aid, base, *part) for aid, base, *part in (
    ("GD_Succulent_01", "White"), ("GD_SucculentTray_01", "Terracotta", "Trough"), ("GD_BarrelCactus_01", "Navy"), ("GD_Aloe_01", "Terracotta"),
    ("GD_Bonsai_01", "Navy", "Dish"), ("GD_Orchid_01", "Gray"), ("GD_SpiderPlant_01", "Teal"), ("GD_Pothos_01", "White"),
    ("GD_Monstera_01", "White"), ("GD_FiddleLeafFig_01", "Gray", "Planter"))}
PAINTS_DECOR.update({aid: _paint(aid, base, part, choices) for aid, base, part, choices in (
    ("GD_TinRobot_01", "Teal", "Body", (("Red", "cap_red"), ("Blue", BLUE), ("Silver", "concrete"), ("Green", GREEN))),
    ("GD_WaxLamp_01", "Red wax", "Wax", (("Green wax", "#7DFF6A"), ("Blue wax", "#5AB4FF"), ("Orange wax", "#FFA63A"))),
    ("GD_DrinkingBird_01", "Red", "Head and liquid", (("Blue", BLUE), ("Green", GREEN), ("Orange", ORANGE))),
    ("GD_PaperCrane_01", "Pink", "Folded paper", (("White", WHITE), ("Red", RED), ("Blue", SKY), ("Yellow", YELLOW))),
    ("GD_ModelRocket_01", "Red", "Nose and fins", (("Blue", BLUE), ("Green", GREEN), ("Orange", ORANGE))),
    ("GD_SnowGlobe_01", "Red cabin", "Cabin", (("Blue cabin", BLUE), ("Green cabin", GREEN), ("Purple cabin", VIOLET))))})
PAINTS_DECOR["GD_DinoFigure_01"] = {"base": "Green", "parts": PARTS["GD_DinoFigure_01"], "presets": {
    "Blue": {"set": {"Body": "wing_blue", SPOTS: BLUE, BELLY: CREAM}},
    "Orange": {"set": {"Body": ORANGE, SPOTS: "rust", BELLY: CREAM}},
    "Purple": {"set": {"Body": VIOLET, SPOTS: "grape_purple", BELLY: CREAM}}}}
PAINTS_DECOR["GD_Pinwheel_01"] = {"base": "Red and blue", "parts": PARTS["GD_Pinwheel_01"], "presets": {
    "Yellow and teal": {"set": {SAILS_A: YELLOW, SAILS_B: TEAL}},
    "Green and white": {"set": {SAILS_A: GREEN, SAILS_B: WHITE}}}}
