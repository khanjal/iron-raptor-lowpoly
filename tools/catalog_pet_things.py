"""Things for a cat or a dog (art/scripts/pet_things.py; docs/assets/briefs/pet-things.md), as the browser describes them.

Plain data like catalog_tanks.py; catalog.py merges BUILD_PET, ASSETS_PET and PAINTS_PET at its end.
"""

BED, CARE = "decor/pet/bed", "decor/pet/supplies"
PET = "indoor home office pet cat dog floor"
BLUE, CREAM, LINEN = "fabric_blue", "cream", "linen"
RED, GREY, GREEN, CUSHION = "label_red", "fur_grey", "fabric_green", "Cushion"

# (id, name, type, tags)
_ROWS = (
    ("GD_PetBedRound_01", "Round pet bed", BED, "bed plush donut round"),
    ("GD_PetBedLarge_01", "Large dog bed", BED, "bed bolster large mattress"),
    ("GD_PetBasket_01", "Pet basket", BED, "bed basket wicker cushion"),
    ("GD_PetCushion_01", "Pet cushion", BED, "bed cushion paw"),
    ("GD_ScratchingPost_01", "Scratching post", CARE, "scratching-post rope sisal ball"),
    ("GD_PetBowls_01", "Pet bowls", CARE, "bowl food water kibble mat"),
    ("GD_PetToys_01", "Pet toys", CARE, "toy ball bone rope mouse"),
)

BUILD_PET = {"pet_things": {"script": "pet_things.py", "ids": [row[0] for row in _ROWS]}}
ASSETS_PET = {aid: {"name": name, "type": kind, "tags": f"{PET} {tags} new", "group": None} for aid, name, kind, tags in _ROWS}


def _colours(base, parts, **presets):
    return {"base": base, "parts": parts, "presets": {name.replace("_", " "): {"set": dict(zip(parts, swatches))} for name, swatches in presets.items()}}


PAINTS_PET = {
    "GD_PetBedRound_01": _colours("Gray", {"Ring": GREY, CUSHION: CREAM}, Pink=("fabric_pink", LINEN), Brown=("teddy", CREAM), Navy=("navy", GREY)),
    "GD_PetBedLarge_01": _colours("Blue", {"Bolsters": BLUE, "Mattress": "tan"}, Gray=("grey_suit", LINEN), Green=(GREEN, CREAM), Red=("cloth_red", "tan")),
    "GD_PetBasket_01": _colours("Red cushion", {CUSHION: RED}, Blue_cushion=(BLUE,), Cream_cushion=(CREAM,), Green_cushion=(GREEN,)),
    "GD_PetCushion_01": _colours("Green", {CUSHION: GREEN, "Paw and piping": CREAM}, Blue=(BLUE, CREAM), Red=("cloth_red", CREAM), Gray=(GREY, "label_white")),
    "GD_ScratchingPost_01": _colours("Brown", {"Foot and top": "teddy", "Ball": RED}, Gray=(GREY, "tile_blue"), Cream=(LINEN, RED)),
    "GD_PetBowls_01": _colours("Blue", {"Bowls": "tile_blue", "Mat": "grey_suit"}, Red=(RED, LINEN), White=("enamel_white", BLUE)),
    "GD_PetToys_01": _colours("Red bone", {"Bone and tail": RED, "Knots": "book_blue"}, Blue_bone=("truck_blue", RED), Green_bone=("apple_green", "food_orange")),
}
