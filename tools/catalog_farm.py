"""The farm extras (art/scripts/farm_*.py, gt_bucket.py): how the models are built, how the browser describes them and their paints.

Plain data like catalog.py, which merges BUILD_FARM, ASSETS_FARM and PAINTS_FARM at its end.
"""


def _rows(type_path, common, group, rows):
    """ASSETS rows of one type: (id, name, own tags). `common` tags go on every one, `group` makes them each other's variants."""
    return {aid: {"name": name, "type": type_path, "tags": f"{common} {tags}".strip(), "group": group} for aid, name, tags in rows}


_CORN = "nature crop corn maize farm field outdoor plant"
_EARS = "tall ear"
_STORE = "storage empty shed farm workshop new"
_SHELVES = f"{_STORE} shelf"

ASSETS_FARM = {
    **_rows("nature/trees/spruce", "nature tree spruce conifer evergreen forest outdoor", "nt-conifer",
            (("NT_Conifer_01", "Spruce", ""), ("NT_ConiferFar_01", "Spruce, distant", "distant lod"))),
    **_rows("farm/props/bucket", "bucket pail metal farm water rural", None, (("GT_Bucket_01", "Bucket", "galvanized new"),)),
    **_rows("nature/crops/corn", _CORN, "nt-corn",
            (("NT_CornStalk_01", "Corn stalk", _EARS), ("NT_CornStalk_02", "Corn stalk, two ears", _EARS),
             ("NT_CornStalk_03", "Corn stalk, tall", _EARS), ("NT_CornStalk_Young_01", "Young corn", "young"),
             ("NT_CornRow_01", "Corn row strip", "row modular tile"), ("NT_CornFlat_01", "Trampled corn", "flat trampled patch"))),
    **_rows("containers/shelving/pegboard", _STORE, None, (("GC_Pegboard_01", "Pegboard", "wall hooks tools"),)),
    **_rows("containers/shelving/tool-rail", _STORE, None, (("GC_ToolRack_01", "Tool rail", "wall long-handled tools"),)),
    **_rows("containers/shelving/shop-shelf", _SHELVES, None, (("GC_ShopShelf_01", "Shop shelving", "metal freestanding"),)),
    **_rows("containers/shelving/plank-shelf", _SHELVES, None, (("GC_WoodShelf_01", "Plank shelving", "wood rough"),)),
    **_rows("containers/shelving/milk-stand", _SHELVES, None, (("GC_MilkCanStand_01", "Milk can stand", "milk dairy platform"),)),
    **_rows("containers/bins/feed-bin", _STORE, None, (("GC_FeedBin_01", "Feed bin", "bin lid grain animals"),)),
    **_rows("containers/shelving/saddle-rack", _STORE, None, (("GC_SaddleRack_01", "Saddle rack", "tack horse stable"),)),
    **_rows("fixtures/utilities/service-pole", "utility power line rural outdoor new", None,
            (("GL_ServicePole_01", "Service pole", "pole insulators drop wire"),)),
    **_rows("fixtures/utilities/phone-box", "utility telephone rural house wall new", None,
            (("GL_PhoneBox_01", "Phone junction box", "terminals door"),)),
    **_rows("street/bridges/plank-bridge", "bridge wood planks farm pond rural outdoor new", None,
            (("GR_PlankBridge_01", "Plank bridge", "crossing"),)),
    **_rows("vehicles/road/van", "modern urban black new government agents emergency", None,
            (("GV_Van_Fbi_01", "Agents' van", "fbi lettering lightbar"),)),
}


def _build(script, *ids):
    return {"script": script, "ids": list(ids)}


BUILD_FARM = {
    "farm_trees": _build("farm_conifer.py", "NT_Conifer_01", "NT_ConiferFar_01"),
    "farm_bucket": _build("gt_bucket.py", "GT_Bucket_01"),
    "farm_corn": _build("farm_corn.py", *(aid for aid in ASSETS_FARM if aid.startswith("NT_Corn"))),
    "farm_storage": _build("farm_storage.py", *(aid for aid in ASSETS_FARM if aid.startswith("GC_"))),
    "farm_utility": _build("farm_utility.py", "GL_ServicePole_01", "GL_PhoneBox_01", "GR_PlankBridge_01"),
    "farm_van": _build("farm_van.py", "GV_Van_Fbi_01"),
}


def _paint(base, parts, **presets):
    """One catalog.PAINTS entry: parts {name: swatch}, a preset {name: {part name: swatch}} ("_" in its name stands for a space)."""
    return {"base": base, "parts": parts,
            "presets": {name.replace("_", " "): {"set": swap} for name, swap in presets.items()}}


_LEAVES, _NEEDLES, _TIPS = "Leaves", "Needles", "Needle tips"
_CONIFER = _paint("Green", {_NEEDLES: "pine", _TIPS: "plant_green", "Trunk": "bark"},
                  Blue_spruce={_NEEDLES: "fabric_green", _TIPS: "tile_green"},
                  Dry={_NEEDLES: "fabric_brown", _TIPS: "tan_uniform"})


def _corn(parts):
    """Corn by season. `parts` leaves out what a model does not have."""
    table = {"Stalks": ("corn_green", "tan", "tan_uniform"), _LEAVES: ("corn_leaf", "straw", "wood_light"),
             "Ears": ("lettuce_heart", "corn_cob", "tan"), "Tassels": ("hay", "tan", "wood_grey"),
             "Soil": ("dirt", "dirt", "dirt")}
    return _paint("Green", {part: table[part][0] for part in parts},
                  Ripe={part: table[part][1] for part in parts}, Dry={part: table[part][2] for part in parts})


_PLANT = ("Stalks", _LEAVES, "Ears", "Tassels")
_WOOD = "Boards"

PAINTS_FARM = {
    "NT_Conifer_01": _CONIFER, "NT_ConiferFar_01": _CONIFER,
    "GT_Bucket_01": _paint("New", {"Pail": "metal_galv", "Handle wire": "metal_dark", "Grip": "wood_light"},
                           Rusty={"Pail": "rust", "Handle wire": "rust_dark", "Grip": "wood_grey"},
                           Painted_red={"Pail": "cloth_red"}, Painted_blue={"Pail": "truck_blue"}),
    "NT_CornStalk_01": _corn(_PLANT), "NT_CornStalk_02": _corn(_PLANT), "NT_CornStalk_03": _corn(_PLANT),
    "NT_CornStalk_Young_01": _corn(("Stalks", _LEAVES)),
    "NT_CornRow_01": _corn((*_PLANT, "Soil")), "NT_CornFlat_01": _corn((*_PLANT[:3], "Soil")),
}
