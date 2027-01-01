"""The worn accessories (art/scripts/worn_hats.py, worn_head.py, worn_body.py; docs/assets/briefs/worn.md): how the models are built, described and painted.

Plain data like catalog_holiday.py; catalog.py merges BUILD_WORN, ASSETS_WORN and PAINTS_WORN at its end. The first paint part of every item is its main
colour: a swatch that nothing else on the item uses, which a game can recolour. WEAR says at which point of art/data/wear_points.json each is worn.
"""

BUILD_WORN = {name: {"script": f"{name}.py", "ids": []} for name in ("worn_hats", "worn_head", "worn_body")}
ASSETS_WORN, PAINTS_WORN, WEAR = {}, {}, {}
# wear point -> (build group, type path, tags)
POINTS = {
    "hat": ("worn_hats", "clothing/headwear/", "wearable clothing accessory hat headwear head new"),
    "ears": ("worn_head", "clothing/headwear/", "wearable accessory headwear head ears new"),
    "face": ("worn_head", "clothing/eyewear/", "wearable accessory face new"),
    "neck": ("worn_body", "clothing/neckwear/", "wearable clothing accessory neck new"),
    "hang": ("worn_body", "clothing/neckwear/", "wearable accessory neck chest hanging new"),
    "chest": ("worn_body", "clothing/pins/", "wearable accessory chest pin new"),
    "back": ("worn_body", "clothing/back/", "wearable accessory back straps new"),
    "wrist": ("worn_body", "clothing/wrist/", "wearable accessory wrist new"),
}


def _worn(point, aid, label, kind, extra, base, parts, presets):
    """One item: where it is worn, its words, and its paint areas (the main colour first) with a set of swatches for each preset."""
    group, path, tags = POINTS[point]
    BUILD_WORN[group]["ids"].append(aid)
    ASSETS_WORN[aid] = {"name": label, "type": path + kind, "tags": " ".join(dict.fromkeys(f"{tags} {extra}".split())), "group": None}
    PAINTS_WORN[aid] = {"base": base, "parts": parts, "presets": {name: {"set": dict(zip(parts, swatches))} for name, swatches in presets}}
    WEAR[aid] = point


_worn("hat", "GW_BaseballCap_01", "Baseball cap", "cap", "cap trucker peak sport casual blue white", "Blue and white",
      {"Crown": "label_blue", "Front": "paint_white", "Peak and button": "navy"},
      (("Red", ("cloth_red", "paint_white", "book_red")), ("All black", ("black", "rubber", "black_b"))))
_worn("ears", "GW_Headphones_01", "Headphones", "headphones", "headphones music audio office teal", "Teal",
      {"Band and shells": "trailer_teal", "Pads": "rubber", "Discs": "paint_white"},
      (("Red", ("cloth_red", "rubber", "paint_white")), ("White", ("enamel_white", "fabric_grey", "metal_galv"))))
_worn("face", "GW_GlassesRound_01", "Round glasses", "glasses", "glasses spectacles round wire gold", "Gold", {"Frame": "gold"},
      (("Black", ("black",)), ("Silver", ("metal_galv",))))
_worn("neck", "GW_BowTie_01", "Bow tie", "bow-tie", "bow tie formal party red", "Red", {"Bow": "berry_red", "Knot": "book_red"},
      (("Black", ("black", "rubber")), ("Blue", ("label_blue", "navy"))))
_worn("hang", "GW_Lanyard_01", "ID lanyard", "lanyard", "lanyard badge id card office work blue", "Blue",
      {"Strap": "truck_blue", "Card stripe": "berry_red", "Card": "label_white"},
      (("Green", ("tractor_green", "food_orange", "label_white")), ("Black", ("black", "label_blue", "label_white"))))
_worn("chest", "GW_NameTag_01", "Name tag", "name-tag", "name tag hello sticker office meeting red white", "Red", {"Tag": "cloth_red", "Field": "label_white"},
      (("Blue", ("label_blue", "label_white")), ("Green", ("tractor_green", "label_white"))))
_worn("back", "GW_Backpack_01", "Backpack, worn", "backpack", "backpack bag rucksack commute orange navy", "Orange",
      {"Pack": "food_orange", "Pocket": "basket_orange", "Straps and trim": "navy"},
      (("Green", ("fabric_green", "book_green", "dark_brown")), ("Grey", ("fabric_grey", "office_dark", "black"))))
_worn("wrist", "GW_Smartwatch_01", "Smartwatch", "watch", "watch smartwatch screen fitness pink", "Pink", {"Band": "fabric_pink", "Case": "metal_dark"},
      (("Black", ("black", "metal_galv")), ("Blue", ("label_blue", "metal_dark"))))
