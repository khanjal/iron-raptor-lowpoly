"""Things that go inside things (asset list GH-, GT-, GN-82): food, drinks, groceries, clothes and pet treats. Flat faceted models.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/contents.py", run_name="__main__")
Optional global CONTENT_LIST (item or group names); EXPORT = False builds them in the scene without writing files (for audit.py). Exports Assets/Art/Global/<Food|Clothes>/<Group>/FD_<Name>_01.fbx, and for the fresh
food groups a Rotten version (FD_<Name>_Rotten_01.fbx) for abandoned houses and the trailer park.

All real size (an apple is 8 cm, a milk carton 0.2 m tall, a shirt on a hanger 0.7 m), origin on the base so an item sits on whatever
surface its slot is on. The slots in the interactive appliances (interactive.py) say where items can sit; game code decides which kind goes where and spawns the prefabs there.
Groups: produce (apples in three colours, a banana bunch, lemon, pear, grapes, strawberry...), bakery, dairy, drinks, canned, boxed, prepared, pet, clothes.
"""

import importlib
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import food_kit
import food_meals
import food_produce
import food_packaged
import food_new
import food_fries
for _m in (common, props_lib, food_kit, food_meals, food_produce, food_packaged, food_new, food_fries):
    importlib.reload(_m)
Prop = props_lib.Prop

ITEMS = {}


def item(group, name):
    def deco(fn):
        ITEMS[name] = (fn, group)
        return fn
    return deco


# ===== Food ====================================================================================================
# Each food is drawn in food_meals.py, food_produce.py, food_packaged.py, food_new.py or food_fries.py on a food_kit.Food and sized here to its real size
# (x, y, z in metres; None: as drawn). The keys of FOODS are the groups: CONTENT_LIST names and export folders.
FOODS = {
    "produce": (
        ("Apple", food_produce.apple, (0.082, 0.082, 0.09)),
        ("Apple_Green", food_produce.apple_green, (0.082, 0.082, 0.09)),
        ("Apple_Yellow", food_produce.apple_yellow, (0.082, 0.082, 0.09)),
        ("Orange", food_produce.orange, (0.077, 0.078, 0.078)),
        ("Banana", food_produce.banana, (0.202, 0.034, 0.052)),
        ("BananaBunch", food_produce.banana_bunch, (0.202, 0.158, 0.093)),
        ("Carrot", food_produce.carrot, None),
        ("Tomato", food_produce.tomato, (0.077, 0.076, 0.062)),
        ("Lemon", food_produce.lemon, (0.075, 0.057, 0.058)),
        ("Pear", food_produce.pear, (0.074, 0.074, 0.123)),
        ("Grapes_Purple", food_produce.grapes_purple, (0.168, 0.076, 0.076)),
        ("Grapes_Green", food_produce.grapes, (0.168, 0.076, 0.076)),
        ("Strawberry", food_produce.strawberry, (0.048, 0.049, 0.066)),
        ("Potato", food_produce.potato, (0.093, 0.064, 0.05)),
        ("Onion", food_produce.onion, (0.08, 0.08, 0.097)),
        ("Corn", food_produce.corn, None),
        ("Lettuce", food_produce.lettuce, (0.180, 0.180, 0.135)),
        ("Cabbage", food_produce.cabbage, (0.181, 0.176, 0.145)),
        ("Pumpkin", food_produce.pumpkin, (0.298, 0.268, 0.237)),
        ("Watermelon_Cut", food_produce.watermelon_cut, None),
        ("Watermelon", food_produce.watermelon, (0.36, 0.26, 0.25)),
        ("Apple_Cut", food_new.apple_cut, None),
        ("Orange_Cut", food_new.orange_cut, None),
        ("Lemon_Cut", food_new.lemon_cut, None),
        ("WatermelonSlice", food_new.watermelon_slice, None),
        ("BellPepper", food_new.bell_pepper, None),
        ("ChiliPepper", food_new.chili_pepper, None),
    ),
    "bakery": (
        ("BreadSlices", food_meals.bread_slices, None),
        ("BreadLoaf", food_meals.bread_loaf, (0.25, 0.1, 0.082)),
        ("Baguette", food_meals.baguette, (0.064, 0.7, 0.059)),
        ("Pie", food_meals.pie, (0.24, 0.228, 0.065)),
        ("Cake", food_meals.cake, (0.32, 0.304, 0.25)),
        ("Donut", food_meals.donut, (0.09, 0.09, 0.045)),
        ("CookieJar", food_meals.cookie_jar, (0.18, 0.18, 0.23)),
        ("Donut_Filled", food_new.donut_filled, None),
        ("LongJohn", food_new.long_john, None),
        ("Twist", food_new.twist, None),
        ("Cruller", food_new.cruller, None),
        ("DonutHoles", food_new.donut_holes, None),
        ("DonutBox", food_new.donut_box, None),
        ("Croissant", food_new.croissant, None),
        ("ChocolateCroissant", food_new.chocolate_croissant, None),
    ),
    "dairy": (
        ("MilkCarton", food_packaged.milk_carton, (0.07, 0.073, 0.25)),
        ("MilkBottle", food_packaged.milk_bottle, (0.08, 0.08, 0.23)),
        ("EggCarton", food_packaged.egg_carton, None),
        ("CheeseWedge", food_meals.cheese, (0.095, 0.09, 0.052)),
        ("Butter", food_meals.butter, (0.1, 0.05, 0.058)),
        ("JuiceBox", food_packaged.juice_box, (0.06, 0.042, 0.13)),
    ),
    "drinks": (
        ("SodaCan_Red", food_packaged.soda_can("label_red"), (0.068, 0.068, 0.124)),
        ("SodaCan_Blue", food_packaged.soda_can("label_blue"), (0.068, 0.068, 0.124)),
        ("SodaCan_Green", food_packaged.soda_can("plant_green"), (0.068, 0.068, 0.124)),
        ("BeerCan", food_packaged.beer_can, (0.068, 0.068, 0.154)),
        ("BeerBottle", food_packaged.beer_bottle, (0.067, 0.067, 0.257)),
        ("WaterBottle", food_packaged.water_bottle, (0.071, 0.071, 0.232)),
        ("WineBottle", food_packaged.wine_bottle, (0.0718, 0.0718, 0.300)),
        ("WhiskeyBottle", food_packaged.whiskey_bottle, (0.093, 0.093, 0.27)),
        ("CoffeeCan", food_packaged.coffee_can, (0.153, 0.146, 0.211)),
    ),
    "canned": (
        ("Can_Soup", food_packaged.can_soup, (0.082, 0.082, 0.104)),
        ("Can_Beans", food_packaged.can_beans, (0.082, 0.082, 0.114)),
        ("Jar_Pickles", food_packaged.jar_pickles, (0.102, 0.097, 0.191)),
        ("Jar_Jam", food_packaged.jar_jam, (0.084, 0.084, 0.125)),
        ("Ketchup", food_packaged.ketchup, (0.07, 0.07, 0.205)),
        ("Mustard", food_packaged.mustard, (0.06, 0.06, 0.175)),
        ("PeanutButter", food_packaged.peanut_butter, (0.094, 0.094, 0.155)),
    ),
    "boxed": (
        ("CerealBox", food_packaged.cereal_box, (0.2, 0.075, 0.3)),
        ("PastaBox", food_packaged.pasta_box, (0.1, 0.044, 0.24)),
        ("CrackerBox", food_packaged.cracker_box, (0.16, 0.053, 0.2)),
        ("FlourSack", food_packaged.flour_sack, (0.24, 0.121, 0.324)),
        ("SugarBag", food_packaged.sugar_bag, (0.12, 0.061, 0.264)),
        ("ChipsBag", food_packaged.chips_bag, (0.2, 0.072, 0.267)),
        ("CandyBar", food_packaged.candy_bar, (0.14, 0.04, 0.024)),
        ("CerealBowl", food_new.cereal_bowl, None),
        ("CerealPieces", food_new.cereal_pieces, None),
        ("CerealBag", food_new.cereal_bag, None),
    ),
    "prepared": (
        ("Steak", food_meals.steak, (0.18, 0.12, 0.04)),
        ("Sausages", food_meals.sausages, (0.2, 0.1, 0.035)),
        ("Drumstick", food_meals.drumstick, (0.196, 0.072, 0.072)),
        ("TurkeyRoast", food_meals.turkey_roast, (0.44, 0.418, 0.198)),
        ("Fish", food_meals.fish, (0.36, 0.140, 0.038)),
        ("Hamburger", food_meals.hamburger, (0.108, 0.108, 0.08)),
        ("HotDog", food_meals.hot_dog, (0.17, 0.04, 0.048)),
        ("PizzaBox", food_meals.pizza_box, (0.36, 0.363, 0.04)),
        ("Sandwich", food_meals.sandwich, (0.12, 0.1, 0.063)),
        ("TVDinner", food_meals.tv_dinner, (0.2, 0.16, 0.037)),
        ("Fries", food_new.fries, None),
        ("Fries_Tray", food_fries.fries_tray, None),
        ("Fries_Plate", food_fries.fries_plate, None),
        ("Fries_Clamshell", food_fries.fries_clamshell, None),
    ),
    "pet": (
        ("DogBone", food_packaged.dog_bone, (0.173, 0.062, 0.032)),
        ("CatFoodTin", food_packaged.cat_food_tin, (0.082, 0.082, 0.039)),
        ("HayFlake", food_packaged.hay_flake, (0.4, 0.21, 0.124)),
        ("SeedBag", food_packaged.seed_bag, (0.16, 0.073, 0.2)),
    ),
}


def _register(group, name, build, fit):
    """The item `name` (model FD_<name>_01) of a group."""
    ITEMS[name] = (lambda: food_kit.draw(f"FD_{name}_01", build, fit), group)


for _group, _rows in FOODS.items():
    for _row in _rows:
        _register(_group, *_row)


# ===== Clothes (for wardrobes and laundry) =====================================================================
def _hanger(p, z):
    """A wooden hanger whose two arms slope down from the hook to rest on the shoulders of a garment whose top is at z."""
    for s in (-1, 1):
        p.box("wood_light", (s * 0.1, 0, z + 0.0135), (0.21, 0.012, 0.012), rot=(0, s * 15, 0))
    p.cyl("metal_galv", (0, 0, z + 0.058), 0.004, 0.04, n=4)


@item("clothes", "Shirt_Hanger")
def shirt_hanger():
    p = Prop("FD_Shirt_Hanger_01"); _hanger(p, 0.6)
    p.box("denim", (0, 0, 0.3), (0.44, 0.04, 0.6), taper=0.85)
    for s in (-1, 1):
        p.box("denim", (s * 0.27, 0, 0.45), (0.1, 0.04, 0.3), rot=(0, -s * 12, 0))      # the sleeves hang down and a little out
    return p


@item("clothes", "Jacket_Hanger")
def jacket_hanger():
    p = Prop("FD_Jacket_Hanger_01"); _hanger(p, 0.7)
    p.box("fabric_brown", (0, 0, 0.35), (0.5, 0.07, 0.7), taper=0.9)
    for s in (-1, 1):
        p.box("fabric_brown", (s * 0.31, 0, 0.45), (0.12, 0.07, 0.5), rot=(0, -s * 6, 0))
    p.box("black", (0, -0.0345, 0.35), (0.012, 0.006, 0.5))                           # the zip, on the front
    return p


@item("clothes", "Dress_Hanger")
def dress_hanger():
    p = Prop("FD_Dress_Hanger_01"); _hanger(p, 1.0)
    p.box("cloth_red", (0, 0, 0.85), (0.32, 0.04, 0.3), taper=1.1)                     # the bodice, from the waist (0.7) to the shoulders
    p.box("cloth_red", (0, 0, 0.35), (0.5, 0.05, 0.7), taper=0.6)                       # the skirt: narrow at the waist, wide at the hem
    return p


@item("clothes", "Pants_Folded")
def pants_folded():
    p = Prop("FD_Pants_Folded_01")
    for k, c in enumerate(("denim", "rust_dark", "grey_suit")):
        p.box(c, (0, 0, 0.0275 + k * 0.054), (0.34, 0.26, 0.055))                        # three pairs stacked, each resting on the one below
    return p


@item("clothes", "Towel_Folded")
def towel_folded():
    p = Prop("FD_Towel_Folded_01")
    for k, c in enumerate(("linen", "fabric_blue", "paint_white")):
        p.box(c, (0, 0, 0.035 + k * 0.069), (0.36, 0.24, 0.07))
    return p


@item("clothes", "Shoes_Pair")
def shoes_pair():
    p = Prop("FD_Shoes_Pair_01")
    for s in (-1, 1):
        p.box("black", (s * 0.06, 0.0, 0.04), (0.09, 0.26, 0.08), taper=0.9); p.box("rubber", (s * 0.06, 0, 0.01), (0.095, 0.27, 0.02)); p.box("paint_white", (s * 0.06, 0.04, 0.082), (0.06, 0.1, 0.006))
    return p


@item("clothes", "Scarf")
def scarf():
    p = Prop("FD_Scarf_01"); p.box("cloth_red", (0, 0, 0.01), (0.7, 0.14, 0.02)); p.box("paint_yellow", (0.12, 0, 0.0205), (0.04, 0.138, 0.002)); p.box("paint_yellow", (-0.12, 0, 0.0205), (0.04, 0.138, 0.002)); return p


ROTTEN = {"banana_yellow": "fabric_brown", "corn_green": "mould", "lettuce_heart": "dead_wood", "grass": "mould",
          "egg_white": "wood_grey", "egg_brown": "fabric_brown", "egg_blue": "dead_wood", "cheese_cut": "mould", "cheese_rind": "dead_wood", "cheese_hole": "fabric_brown",
          "cloth_red": "mould", "rust": "mould", "paint_yellow": "fabric_brown", "plant_green": "mould", "food_orange": "mould", "corn_leaf": "dead_wood", "corn_cob": "fabric_brown",
          "crust": "dead_wood", "dough": "fabric_brown", "meat_red": "mould", "paint_white": "dead_wood", "label_white": "wood_grey", "tan": "dead_wood",
          "golden": "dead_wood", "siding_green": "mould", "fabric_pink": "dead_wood", "leaf_dark": "mould", "hay": "dead_wood", "fabric_grey": "mould",
          "apple_green": "mould", "apple_yellow": "fabric_brown", "banana_green": "mould", "lemon": "fabric_brown", "pear_green": "mould",
          "grape_purple": "dark_brown", "grape_green": "mould", "berry_red": "mould"}
FRESH_GROUPS = ("produce", "bakery", "dairy", "prepared")


def _make_item(fn, group, folder, rotten):
    """Build one item (the rotten version through the ROTTEN colours), export it as FBX unless EXPORT is off, and return its object."""
    props_lib.THEME = ROTTEN if rotten else {}
    try:
        prop = fn()
    finally:
        props_lib.THEME = {}
    if rotten:
        prop.name = prop.name[:-3] + "_Rotten_01"
    obj, coll = prop.finish()
    food_kit.finish_options(prop, coll)
    sub = "" if group == "clothes" else f"{group.title()}/"
    if globals().get("EXPORT", True):
        common.export_fbx(coll, f"Assets/Art/Global/{folder}/{sub}{prop.name}.fbx")
    return obj


def _versions(group):
    """Whether to build the plain item, and the rotten one too for a fresh-food group."""
    return [False, True] if group in FRESH_GROUPS else [False]


def _wanted(key, group, names):
    """Whether CONTENT_LIST (None for all) names the item or its group."""
    return not names or key in names or group in names


def _folder(group):
    return "Clothes" if group == "clothes" else "Food"


def _row_start_y(row, y):
    """The y of the next row of items: the first row is at 0, the others 1.2 m past the last."""
    return y + 1.2 if row is not None else 0.0


def _rotten_lift(rotten):
    """The rotten copy of an item stands 0.6 m beside the plain one."""
    return 0.6 if rotten else 0.0


def _stand(obj, at):
    """Move a made item, and the option meshes that stand with its body, to `at`."""
    for o in obj.users_collection[0].objects:
        if o.parent is None:
            o.location = at


def run():
    props_lib.INTERACTIONS.clear()
    names = globals().get("CONTENT_LIST")
    count, x, y, row = 0, 0.0, 0.0, None
    for key, (fn, group) in ITEMS.items():
        if not _wanted(key, group, names):
            continue
        folder = _folder(group)
        if group != row:
            row, x, y = group, 0.0, _row_start_y(row, y)
        for rotten in _versions(group):
            obj = _make_item(fn, group, folder, rotten)
            _stand(obj, (x, y + _rotten_lift(rotten), 0))
            count += 1
        x += max(0.3, obj.dimensions.x + 0.1)
    if props_lib.INTERACTIONS and globals().get("EXPORT", True):
        props_lib.write_interactions()                       # the egg carton's lid
    print("contents done", count)


if __name__ == "__main__":
    run()
