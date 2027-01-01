"""Things to carry (art/scripts/carried.py): umbrellas, a takeaway coffee, a briefcase, a tote bag, a bunch of flowers and a box of desk things.

Plain data like catalog.py, which merges BUILD_CARRIED, ASSETS_CARRIED and PAINTS_CARRIED at its end.
"""

NAVY, RED, BLACK, GREEN, MUSTARD, TEAL = "navy", "cloth_red", "black", "fabric_green", "fabric_mustard", "trailer_teal"
WHITE, KRAFT, LEATHER, STRAP, CANVAS, PINK, VIOLET = "paint_white", "tan", "leather_brown", "dark_brown", "linen", "fabric_pink", "alien_violet"
BLUE = "label_blue"


def _row(name, type_, tags, group=None):
    return {"name": name, "type": type_, "tags": f"new carry hand {tags}", "group": group}


ASSETS_CARRIED = {
    "GD_Umbrella_01": _row("Umbrella, open", "decor/clutter/umbrella", "umbrella rain weather hook", "umbrella"),
    "GD_Umbrella_02": _row("Umbrella, furled", "decor/clutter/umbrella", "umbrella rain weather hook rolled", "umbrella"),
    "FD_TakeawayCup_01": _row("Takeaway coffee", "food/drinks/coffee", "coffee cup paper lid sleeve office drink"),
    "GD_Briefcase_01": _row("Leather briefcase", "decor/clutter/briefcase", "bag briefcase leather office work"),
    "GD_ToteBag_01": _row("Canvas tote bag", "decor/clutter/tote-bag", "bag tote canvas shopping cloth"),
    "GD_FlowerBunch_01": _row("Bunch of flowers", "decor/plants/bouquet", "flowers bouquet gift paper ribbon"),
    "GC_DeskBox_01": _row("Box of desk things", "containers/boxes/desk-box", "box cardboard office moving plant books picture"),
}
BUILD_CARRIED = {"carried": {"script": "carried.py", "ids": list(ASSETS_CARRIED)}}


def _paint(base, parts, **presets):
    """A model's color parts and its presets; a preset gives one swatch per part, in order (None: as built). Underscores in names are spaces."""
    return {"base": base, "parts": parts, "presets": {
        name.replace("_", " "): {"set": {part: swatch for part, swatch in zip(parts, swatches) if swatch}} for name, swatches in presets.items()}}


_UMBRELLA = _paint("Navy", {"Cloth": NAVY}, Red=(RED,), Black=(BLACK,), Green=(GREEN,), Mustard=(MUSTARD,), Teal=(TEAL,))

PAINTS_CARRIED = {
    "GD_Umbrella_01": _UMBRELLA,
    "GD_Umbrella_02": _UMBRELLA,
    "FD_TakeawayCup_01": _paint("White cup", {"Cup": WHITE, "Sleeve": KRAFT, "Lid": "rubber"}, Red_cup=(RED,), Green_cup=(GREEN, None, WHITE), Teal_sleeve=(None, TEAL)),
    "GD_Briefcase_01": _paint("Brown leather", {"Case and flap": LEATHER, "Straps and handle": STRAP}, Black_leather=(BLACK, "rubber"), Tan_leather=("tan_uniform", LEATHER)),
    "GD_ToteBag_01": _paint("Natural canvas", {"Canvas": CANVAS, "Handles and print": GREEN}, Navy_handles=(None, NAVY), Red_handles=(None, RED), Black_bag=(BLACK, CANVAS)),
    "GD_FlowerBunch_01": _paint("Pink, white and violet", {"Middle flowers": PINK, "Side flowers": WHITE, "Accent flowers": VIOLET, "Ribbon": RED, "Paper": KRAFT},
                               Warm=("basket_orange", "banana_yellow", RED, NAVY), Blue=("fabric_blue", None, BLUE, BLUE)),
    "GC_DeskBox_01": _paint("Cardboard", {"Box": KRAFT, "Plant pot": "terracotta"}, Blue_pot=(None, BLUE), White_pot=(None, WHITE)),
}
