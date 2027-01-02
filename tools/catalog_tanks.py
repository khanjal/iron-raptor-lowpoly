"""Small animals in a tank on a desk (art/scripts/desk_tanks.py, desk_tanks_more.py, desk_tanks_small.py; docs/assets/briefs/desk-tanks.md), as the browser describes them.

Plain data like catalog_reading.py; catalog.py merges BUILD_TANKS, ASSETS_TANKS and PAINTS_TANKS at its end.
"""

AQUARIUM, TERRARIUM = "decor/pet/aquarium", "decor/pet/terrarium"
ANIMAL = "indoor desk office home pet animal glass tank"

# (id, name, type, tags)
_ROWS = (
    ("GD_Aquarium_01", "Aquarium with tropical fish", AQUARIUM, "aquarium fish tropical neon tetra platy water"),
    ("GD_BettaTank_01", "Betta tank", AQUARIUM, "aquarium fish betta fighting-fish cube water"),
    ("GD_TurtleTank_01", "Water turtle tank", AQUARIUM, "aquarium turtle slider red-eared reptile water"),
    ("GD_BoxTurtleTank_01", "Box turtle terrarium", TERRARIUM, "terrarium turtle box-turtle tortoise reptile"),
    ("GD_GeckoTank_01", "Leopard gecko terrarium", TERRARIUM, "terrarium gecko lizard leopard reptile desert"),
    ("GD_DragonTank_01", "Bearded dragon terrarium", TERRARIUM, "terrarium bearded-dragon lizard reptile desert"),
    ("GD_SnakeTank_01", "Corn snake terrarium", TERRARIUM, "terrarium snake corn-snake reptile"),
    ("GD_TarantulaTank_01", "Tarantula terrarium", TERRARIUM, "terrarium spider tarantula red-knee arachnid"),
)
_MORE = (
    ("GD_AxolotlTank_01", "Axolotl tank", AQUARIUM, "aquarium axolotl salamander amphibian water"),
    ("GD_SeahorseTank_01", "Seahorse tank", AQUARIUM, "aquarium seahorse fish coral reef salt water"),
    ("GD_FrogTank_01", "Tree frog terrarium", TERRARIUM, "terrarium frog tree-frog red-eyed amphibian rainforest"),
    ("GD_ChameleonTank_01", "Chameleon cage", TERRARIUM, "terrarium chameleon veiled lizard reptile tall"),
    ("GD_IguanaTank_01", "Young iguana terrarium", TERRARIUM, "terrarium iguana lizard green reptile"),
    ("GD_PythonTank_01", "Ball python terrarium", TERRARIUM, "terrarium snake ball-python royal-python reptile"),
    ("GD_TortoiseTank_01", "Tortoise table", TERRARIUM, "terrarium tortoise hermann reptile"),
    ("GD_HermitCrabTank_01", "Hermit crab terrarium", TERRARIUM, "terrarium hermit-crab crab shell beach"),
)
CAGED = "decor/pet/cage"
_SMALL = (
    ("GD_ShrimpTank_01", "Cherry shrimp tank", AQUARIUM, "aquarium shrimp cherry-shrimp cube water"),
    ("GD_NewtTank_01", "Fire-bellied newt tank", AQUARIUM, "aquarium newt salamander amphibian water land"),
    ("GD_DartFrogTank_01", "Dart frog terrarium", TERRARIUM, "terrarium frog dart-frog blue amphibian rainforest"),
    ("GD_JumpingSpiderTank_01", "Jumping spider terrarium", TERRARIUM, "terrarium spider jumping-spider arachnid cube"),
    ("GD_SnailTank_01", "Giant snail terrarium", TERRARIUM, "terrarium snail shell mollusc"),
    ("GD_StickInsectTank_01", "Stick insect cage", TERRARIUM, "terrarium stick-insect insect bramble tall"),
    ("GD_AntFarm_01", "Ant farm", TERRARIUM, "ant-farm ants insect sand tunnels formicarium"),
    ("GD_GerbilTank_01", "Gerbil tank", CAGED, "gerbil rodent burrow bedding"),
    ("GD_MouseTank_01", "Mouse with a wheel", CAGED, "mouse rodent wheel"),
    ("GD_BudgieCage_01", "Budgie cage", CAGED, "budgie parakeet bird cage swing"),
)

BUILD_TANKS = {"desk_tanks": {"script": "desk_tanks.py", "ids": [row[0] for row in _ROWS]},
               "desk_tanks_more": {"script": "desk_tanks_more.py", "ids": [row[0] for row in _MORE]},
               "desk_tanks_small": {"script": "desk_tanks_small.py", "ids": [row[0] for row in _SMALL]}}
ASSETS_TANKS = {aid: {"name": name, "type": kind, "tags": f"{ANIMAL} {tags} new", "group": None} for aid, name, kind, tags in _ROWS + _MORE + _SMALL}


def _coats(base, parts, **presets):
    return {"base": base, "parts": parts, "presets": {name.replace("_", " "): {"set": dict(zip(parts, swatches))} for name, swatches in presets.items()}}


FRAME, BED = "Frame", "Sand or soil"

PAINTS_TANKS = {
    "GD_Aquarium_01": _coats("Black", {FRAME: "black_b", BED: "enamel_cream"}, White=("enamel_white", "fur_grey"), Wood=("wood_dark", "fabric_blue")),
    "GD_BettaTank_01": _coats("Blue and red", {"Body": "wing_blue", "Back": "truck_blue", "Fins": "cloth_red", "Fin rays": "book_red", "Gravel": "book_blue"},
                              White=("enamel_white", "paint_white", "pink", "fabric_pink", "fur_grey"),
                              Green=("beetle_green", "book_green", "alien_violet", "grape_purple", "enamel_cream")),
    "GD_TurtleTank_01": _coats("Green", {"Shell": "tractor_green", "Darker plates": "leaf_dark"}, Olive=("mould", "bark")),
    "GD_BoxTurtleTank_01": _coats("Brown and gold", {"Shell": "bark", "Rays and stripes": "golden"}, Olive_and_yellow=("mould", "lemon"), Dark_and_orange=("hair_black", "food_orange")),
    "GD_GeckoTank_01": _coats("Spotted", {"Coat": "banana_yellow"}, Orange=("food_orange",), White=("enamel_cream",)),
    "GD_DragonTank_01": _coats("Sand", {"Coat": "orange_cat", "Bands and beard": "rust"}, Gray=("fur_grey", "dark_brown"), Yellow=("golden", "leather_brown"), Red=("flannel", "book_red")),
    "GD_SnakeTank_01": _coats("Orange and red", {"Coat": "orange_cat", "Saddles": "label_red"}, Gray=("fur_grey", "dark_brown"), Snow=("linen", "pink")),
    "GD_TarantulaTank_01": _coats("Red knees", {"Legs and body": "hair_black", "Knees": "basket_orange"}, Blue=("navy", "alien_violet"), Brown=("bark", "tan")),
    "GD_AxolotlTank_01": _coats("Pink", {"Coat": "pink", "Belly and toes": "skin_pale", "Gills": "label_red", "Tail fin": "fabric_pink"},
                                Wild=("mould", "tan", "grape_purple", "dark_brown"), Gold=("cheese_cut", "cream", "basket_orange", "straw"), Black=("rubber", "grey_suit", "grape_purple", "black_b")),
    "GD_SeahorseTank_01": _coats("Yellow and orange", {"Left one": "banana_yellow", "Its rings": "golden", "Right one": "orange_cat", "Its rings too": "basket_orange"},
                                 Red_and_cream=("cloth_red", "book_red", "paint_white", "tan")),
    "GD_FrogTank_01": _coats("Green with orange feet", {"Coat": "corn_leaf", "Feet": "food_orange", "Eyes": "label_red", "Sides": "truck_blue", "Bars on the sides": "paint_yellow"},
                             White=("tile_green", "enamel_cream", "golden", "egg_blue", "enamel_white"),
                             Brown=("crust", "cream", "dark_brown", "brown_coat", "dough")),
    "GD_ChameleonTank_01": _coats("Green and yellow", {"Coat": "corn_leaf", "Bars": "paint_yellow", "Back and eyes": "corn_green"}, Blue=("trailer_teal", "label_white", "label_blue"),
                                  Orange=("food_orange", "lemon", "terracotta")),
    "GD_IguanaTank_01": _coats("Green", {"Coat": "apple_green", "Stripes": "tractor_green", "Spines and chin": "corn_leaf", "Belly": "lettuce_heart"},
                                Blue=("trailer_teal", "label_blue", "tile_blue", "egg_blue"), Red=("terracotta", "rust_dark", "food_orange", "dough")),
    "GD_PythonTank_01": _coats("Brown and tan", {"Coat": "dark_brown", "Patches": "tan"}, Pastel=("teddy", "cheese_cut"), White_and_gold=("enamel_white", "banana_yellow")),
    "GD_TortoiseTank_01": _coats("Yellow and black", {"Shell": "hair_black", "Plates": "cheese_rind"}, Brown=("dark_brown", "tan_b"), Pale=("bark", "straw")),
    "GD_HermitCrabTank_01": _coats("Orange with a purple claw", {"Crab": "basket_orange", "Big claw": "alien_violet", "Shell bands": "rust"}, Red=("label_red", "book_red", "book_blue"),
                                   Brown=("teddy", "cloth_red", "tile_green")),
    "GD_ShrimpTank_01": _coats("Red", {"Shrimp": "label_red", "Bands": "cloth_red"}, Blue=("wing_blue", "truck_blue"), Yellow=("banana_yellow", "golden"), Orange=("food_orange", "basket_orange")),
    "GD_NewtTank_01": _coats("Black and orange", {"Coat": "hair_black", "Belly": "basket_orange"}, Black_and_red=("grey_suit", "label_red"), Brown_and_yellow=("brown_coat", "banana_yellow")),
    "GD_DartFrogTank_01": _coats("Blue", {"Coat": "wing_blue", "Legs and belly": "truck_blue"}, Yellow=("banana_yellow", "golden"), Green=("alien_green", "tractor_green"), Red_with_blue_legs=("cloth_red", "navy")),
    "GD_JumpingSpiderTank_01": _coats("Gray", {"Coat": "fur_grey", "Jaws": "beetle_green"}, Orange=("basket_orange", "alien_violet"), Cream=("dough", "beetle_green")),
    "GD_SnailTank_01": _coats("Brown stripes", {"Stripes": "brown_coat", "Shell": "dough", "Skin": "fabric_brown", "Foot": "tan"}, Gold=("crust", "cheese_cut", "enamel_cream", "linen"), Pink=("fabric_pink", "pink", "linen", "skin_pale")),
    "GD_StickInsectTank_01": _coats("Brown", {"Coat": "tan", "Joints": "dark_brown"}, Green=("corn_leaf", "tractor_green"), Gray=("fur_grey", "grey_suit")),
    "GD_AntFarm_01": _coats("Wood", {"Frame": "wood_light", "Ants": "hair_black"}, Green=("tile_green", "rust_dark"), Red=("label_red", "hair_black"), White=("enamel_white", "rust_dark")),
    "GD_GerbilTank_01": _coats("Sandy", {"Coat": "tan", "Belly": "cream", "Ears": "teddy"}, Gray=("fur_grey", "paint_white", "grey_suit"), Dark=("brown_coat", "crust", "dark_brown")),
    "GD_MouseTank_01": _coats("White", {"Coat": "enamel_white", "Belly": "paint_white", "Wheel": "paint_yellow"}, Brown=("teddy", "cream", "tile_green"), Gray=("fur_grey", "enamel_white", "label_red"),
                              Black=("hair_black", "grey_suit", "enamel_white")),
    "GD_BudgieCage_01": _coats("Green and yellow", {"Body": "alien_green", "Face and wings": "lemon", "Tail": "truck_blue", "Tray": "label_blue"}, Blue_and_white=("wing_blue", "paint_white", "navy", "label_red"),
                               Yellow=("banana_yellow", "cheese_cut", "linen", "tile_green"), Violet=("alien_violet", "paint_white", "navy", "enamel_white")),
}
