"""The rabbit and the macaw (art/scripts/companion_pets.py; docs/assets/briefs/companion-pets.md), as the browser describes them.

Plain data like catalog_pet_things.py; catalog.py merges BUILD_COMPANIONS, ASSETS_COMPANIONS and PAINTS_COMPANIONS at its end.
"""

RABBIT, MACAW = "GN_Rabbit_01", "GN_Macaw_01"
BUILD_COMPANIONS = {"companions": {"kind": "companions", "companions": {"rabbit": RABBIT, "macaw": MACAW}, "ids": [RABBIT, MACAW]}}
ASSETS_COMPANIONS = {
    RABBIT: {"name": "Rabbit", "type": "animals/pet/rabbit", "tags": "pet rabbit bunny house hop ears animal quadruped new", "group": None},
    MACAW: {"name": "Scarlet macaw", "type": "animals/bird/macaw", "tags": "pet parrot macaw bird tropical fly wings animal new", "group": None},
}


def _coats(base, parts, **presets):
    return {"base": base, "parts": parts, "presets": {name.replace("_", " "): {"set": dict(zip(parts, swatches))} for name, swatches in presets.items()}}


CREAM, WHITE, BLACK, BLUE, DEEP_BLUE = "cream", "paint_white", "rubber", "truck_blue", "book_blue"
PAINTS_COMPANIONS = {
    RABBIT: _coats("Brown", {"Coat": "teddy", "Belly and paws": CREAM}, Gray=("grey_cat", WHITE), White=(WHITE, WHITE), Black=(BLACK, BLACK),
                   Sand=("tan", WHITE), Black_and_white=(BLACK, WHITE)),
    MACAW: _coats("Scarlet", {"Back, head and tail": ("cloth_red", "barn_red"), "Breast": "label_red", "Wing band": "paint_yellow", "Flight feathers and tail tip": BLUE, "Bill": CREAM},
                  Blue_and_gold=(BLUE, "paint_yellow", "tile_blue", "navy", BLACK), Green=("corn_green", "apple_green", "label_red", BLUE, "rubber_b"),
                  Hyacinth=(DEEP_BLUE, DEEP_BLUE, BLUE, "navy", BLACK)),
}
PAINTS_COMPANIONS[MACAW]["presets"]["Hyacinth"]["also"] = {"label_white": DEEP_BLUE}                # no bare white cheek
for _name in ("Black", "Black and white"):                                                               # the mouth and a shut eye's line show on black fur
    PAINTS_COMPANIONS[RABBIT]["presets"][_name]["also"] = {"rubber": "grey_cat"}
PAINTS_COMPANIONS[RABBIT]["presets"]["Black"]["also"]["label_white"] = BLACK
