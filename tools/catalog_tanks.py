"""Small animals in a tank on a desk (art/scripts/desk_tanks.py; docs/assets/briefs/desk-tanks.md), as the browser describes them.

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

BUILD_TANKS = {"desk_tanks": {"script": "desk_tanks.py", "ids": [row[0] for row in _ROWS]}}
ASSETS_TANKS = {aid: {"name": name, "type": kind, "tags": f"{ANIMAL} {tags} new", "group": None} for aid, name, kind, tags in _ROWS}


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
}
