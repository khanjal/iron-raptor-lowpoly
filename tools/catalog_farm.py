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
_VEG = "nature crop vegetable garden kitchen farm field outdoor plant"
_COVER = "nature plant cover hide tall clump outdoor farm"

def _vegetable(kind, name, group, rows):
    """A crop's models: a single plant and its rows, as (id suffix, name after `name`, own tags)."""
    return _rows(f"nature/crops/{kind}", _VEG, group,
                 tuple((f"NT_{suffix}", f"{name}{more}", tags) for suffix, more, tags in rows))


_SINGLE, _ROW, _FIELD = "single", "row modular tile", "row modular tile"
_ROW_NAME, _FIELD_NAME = " row, kitchen garden", " row, field"

ASSETS_GARDEN = {
    **_vegetable("cabbage", "Cabbage", "nt-cabbage",
                 (("Cabbage_01", "", _SINGLE), ("CabbageRow_01", _ROW_NAME, _ROW), ("CabbageField_01", _FIELD_NAME, _FIELD))),
    **_vegetable("lettuce", "Lettuce", "nt-lettuce",
                 (("Lettuce_01", "", _SINGLE), ("LettuceRow_01", _ROW_NAME, _ROW), ("LettuceField_01", _FIELD_NAME, _FIELD))),
    **_vegetable("carrot", "Carrot", "nt-carrot",
                 (("CarrotTop_01", " in the ground", _SINGLE), ("CarrotRow_01", _ROW_NAME, _ROW),
                  ("CarrotField_01", _FIELD_NAME, _FIELD))),
    **_vegetable("pumpkin", "Pumpkin", "nt-pumpkin",
                 (("PumpkinVine_01", " vine", _SINGLE), ("PumpkinRow_01", _ROW_NAME, _ROW),
                  ("PumpkinPatch_01", " patch", "patch modular tile halloween"))),
    **_vegetable("tomato", "Tomato", "nt-tomato",
                 (("Tomato_01", " plant on a stake", "single stake cover"), ("TomatoRow_01", _ROW_NAME, "row modular tile stake cover"))),
    **_vegetable("beans", "Bean", "nt-beans",
                 (("Beans_01", "s on a pole", "single pole cover"), ("BeanRow_01", _ROW_NAME, "row modular tile pole cover"))),
    **_rows("nature/plants/cover", f"{_COVER} hay grass meadow", "nt-cover-grass",
            (("NT_CoverGrass_01", "Uncut hay clump", "straw"), ("NT_CoverGrass_02", "Meadow grass clump", "green"))),
    **_rows("nature/plants/cover", f"{_COVER} weeds overgrown corner", "nt-cover-weeds",
            (("NT_CoverWeeds_01", "Tall weeds", ""), ("NT_CoverWeeds_02", "Tall weeds, wide", ""))),
    **_rows("nature/plants/cover", f"{_COVER} bracken fern forest edge", "nt-cover-bracken",
            (("NT_CoverBracken_01", "Bracken clump", ""), ("NT_CoverBracken_02", "Bracken clump, wide", ""))),
    **_rows("nature/crops/hay", "nature crop hay stubble straw field farm outdoor", None,
            (("NT_HayStubble_01", "Hay stubble strip", "row modular tile cut"),)),
    **_rows("nature/plants/reeds", "reeds grass plume wetland pond marsh water outdoor", "nt-reeds",
            (("NT_ReedsLight_01", "Reed clump, light", "lod cheap"),)),
    **_rows("nature/plants/flowers", "nature flower bed border garden plant outdoor farm", None,
            (("NT_FlowerBed_01", "Flower bed strip", "row modular tile"),)),
    **_rows("containers/freight/shipping-container", "container cargo freight shipping industrial rust old weathered", None,
            (("GC_ShippingContainer_RustyLight_01", "Shipping container, 20 ft, rusty, light", "lod shut cheap"),)),
}

_HEDGE_TAGS = "nature plant hedge bush shrub cover hide leaves outdoor garden farm"
_BUSHES = (("Bush_01", "Leafy bush", "green"), ("Bush_02", "Wild bush", "wild"), ("Bush_03", "Flowering shrub", "lilac flowers"))
_HEDGES = (("Hedge_01", "Hedge, 1.25 m", "clipped row modular tile"), ("Hedge_02", "Hedge, 2 m", "clipped tall row modular tile"))
_LEAFY = tuple((aid.replace("_", suffix), name + more, f"{tags} {extra}".strip(), group)
               for rows, group in ((_BUSHES, "nt-bush"), (_HEDGES, "nt-hedge"))
               for aid, name, tags in rows
               for suffix, more, extra in (("_", "", ""), ("Far_", ", distant", "distant lod")))

ASSETS_BUSHES = {key: row for aid, name, tags, group in _LEAFY
                 for key, row in _rows("nature/plants/hedge", _HEDGE_TAGS, group, ((f"NT_{aid}", name, tags),)).items()}

_YARD = "garden farm yard outdoor new"

ASSETS_YARD = {
    **_rows("nature/plants/flowers", "nature flower shrub bush garden plant outdoor", None,
            (("NT_Rose_01", "Rose bush", "rose red"), ("NT_Hydrangea_01", "Hydrangea", "blue mophead"))),
    **_rows("nature/crops/sunflower", "nature crop flower sunflower tall garden farm field outdoor plant", "nt-sunflower",
            (("NT_Sunflower_01", "Sunflower", "single"), ("NT_SunflowerClump_01", "Sunflower clump", "clump cover hide"))),
    **_rows("farm/garden/raised-bed", f"{_YARD} bed wood timber vegetable", "gt-raised-bed",
            (("GT_RaisedBed_01", "Raised bed", "empty soil"), ("GT_RaisedBedPlanted_01", "Raised bed, planted", "planted"))),
    **_rows("farm/garden/soil", f"{_YARD} soil tilled earth furrow", None,
            (("GT_SoilStrip_01", "Tilled soil strip", "row modular tile"),)),
    **_rows("farm/garden/trellis", f"{_YARD} trellis climber flower lattice", "gt-trellis",
            (("GT_TrellisClematis_01", "Trellis with clematis", "purple"), ("GT_TrellisRose_01", "Trellis with climbing roses", "pink"))),
    **_rows("farm/garden/bird-bath", f"{_YARD} bird bath stone water ornament", None, (("GT_BirdBath_01", "Bird bath", "pedestal"),)),
    **_rows("farm/garden/bird-house", f"{_YARD} bird house box post", None, (("GT_BirdHouse_01", "Bird house on a post", "nest"),)),
    **_rows("farm/garden/arch", f"{_YARD} arch gate walkway wedding", None, (("GT_GardenArch_01", "Garden arch", "white"),)),
    **_rows("farm/garden/cold-frame", f"{_YARD} cold frame glass seedlings lid greenhouse", None,
            (("GT_ColdFrame_01", "Cold frame", "opens hinge"),)),
    **_rows("farm/garden/gnome", f"{_YARD} gnome ornament statue lawn", None, (("GT_Gnome_01", "Garden gnome", "carrot figure"),)),
}

ASSETS_FARM = {
    **ASSETS_GARDEN,
    **ASSETS_YARD,
    **ASSETS_BUSHES,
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


def _garden(prefixes):
    return [aid for aid in ASSETS_GARDEN if aid.startswith(prefixes)]


BUILD_FARM = {
    "farm_vegetables": _build("farm_vegetables.py", *_garden(("NT_Cabbage", "NT_Lettuce", "NT_Carrot", "NT_Pumpkin"))),
    "farm_staked": _build("farm_staked.py", *_garden(("NT_Tomato", "NT_Bean"))),
    "farm_cover": _build("farm_cover.py", *_garden(("NT_Cover", "NT_HayStubble", "NT_ReedsLight"))),
    "farm_bushes": _build("farm_bushes.py", *ASSETS_BUSHES),
    "farm_blooms": _build("farm_blooms.py", *(aid for aid in ASSETS_YARD if aid.startswith("NT_"))),
    "farm_yard": _build("farm_yard.py", *(aid for aid in ASSETS_YARD if aid.startswith("GT_"))),
    "farm_flowerbed": _build("farm_flowerbed.py", "NT_FlowerBed_01"),
    "farm_container": _build("farm_container_light.py", "GC_ShippingContainer_RustyLight_01"),
    "farm_trees": _build("farm_conifer.py", "NT_Conifer_01", "NT_ConiferFar_01"),
    "farm_bucket": _build("gt_bucket.py", "GT_Bucket_01"),
    "farm_corn": _build("farm_corn.py", *(aid for aid in ASSETS_FARM if aid.startswith("NT_Corn"))),
    "farm_storage": _build("farm_storage.py", *(aid for aid in ASSETS_FARM if aid.startswith("GC_") and aid not in {**ASSETS_GARDEN, **ASSETS_YARD})),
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

def _swatched(table, **presets):
    """A paint from rows of (part, base swatch, one swatch per preset, in order)."""
    return _paint("Green", {row[0]: row[1] for row in table},
                  **{name: {row[0]: row[2 + k] for row in table} for k, name in enumerate(presets)})


def _without(table, *parts):
    return tuple(row for row in table if row[0] not in parts)


_SOIL_PART, _STAKES = "Soil", "Stakes"
_BED = (_SOIL_PART, "dirt", "dirt", "dirt")
# the vegetables: (part, as built, the other two presets)
_CABBAGE = (("Outer leaves", "fabric_green", "grape_purple", "corn_green"), ("Head", "grape_green", "alien_violet", "apple_green"),
            ("Heart", "lettuce_heart", "fabric_pink", "lettuce_heart"), _BED)
_LETTUCE = (("Frilled leaves", "apple_green", "book_red", "corn_green"), ("Inner leaves", "grape_green", "rust", "leaf_dark"),
            ("Heart", "lettuce_heart", "lettuce_heart", "grape_green"), _BED)
_CARROT = (("Fronds", "plant_green", "corn_leaf", "leaf_dark"), ("Leaflets", "corn_leaf", "corn_green", "plant_green"), ("Carrots", "food_orange", "paint_yellow", "grape_purple"), _BED)
_PUMPKIN = (("Pumpkins", "food_orange", "egg_white", "banana_green"), ("Leaves", "plant_green", "corn_leaf", "golden"),
            ("Vine and shaded leaves", "leaf_dark", "plant_green", "tan_uniform"), _BED)
_STAKED = ((_STAKES, "wood_light", "wood_light", "wood_light"), ("Shaded leaves", "leaf_dark", "leaf_dark", "leaf_dark"),
           ("Leaves", "corn_green", "corn_green", "corn_green"), _BED)
_TOMATOES = (("Tomatoes", "berry_red", "apple_green", "paint_yellow"), *_STAKED)
_BEAN_PODS = (("Pods", "lettuce_heart", "banana_yellow", "grape_purple"), *_STAKED)


def _crop(table, base, *names):
    """_swatched with the base preset's name first."""
    return {**_swatched(table, **dict.fromkeys(names)), "base": base}


_GARDEN_PAINTS = {
    **dict.fromkeys(("NT_Cabbage_01", "NT_CabbageRow_01", "NT_CabbageField_01"), _crop(_CABBAGE, "Green", "Red", "Savoy")),
    **dict.fromkeys(("NT_Lettuce_01", "NT_LettuceRow_01"), _crop(_LETTUCE, "Green", "Red", "Romaine")),
    "NT_LettuceField_01": _crop(_without(_LETTUCE, "Inner leaves"), "Green", "Red", "Romaine"),
    **dict.fromkeys(("NT_CarrotTop_01", "NT_CarrotRow_01"), _crop(_CARROT, "Orange", "Yellow", "Purple")),
    "NT_CarrotField_01": _crop(_without(_CARROT, "Carrots", "Leaflets"), "Green", "Young", "Dark"),
    **dict.fromkeys(("NT_PumpkinVine_01", "NT_PumpkinRow_01", "NT_PumpkinPatch_01"), _crop(_PUMPKIN, "Orange", "White", "Unripe")),
    **dict.fromkeys(("NT_Tomato_01", "NT_TomatoRow_01"), _crop(_TOMATOES, "Ripe", "Unripe", "Yellow")),
    **dict.fromkeys(("NT_Beans_01", "NT_BeanRow_01"), _crop(_BEAN_PODS, "Green", "Yellow", "Purple")),
    "NT_CoverGrass_01": _paint("Hay", {"Blades": "hay", "Pale blades": "straw", "Seed heads": "tan"},
                               Green={"Blades": "grass", "Pale blades": "corn_leaf"},
                               Dry={"Blades": "tan", "Pale blades": "wood_light", "Seed heads": "dead_wood"}),
    "NT_CoverGrass_02": _paint("Green", {"Blades": "grass", "Pale blades": "corn_leaf", "Seed heads": "tan"},
                               Summer={"Blades": "hay", "Pale blades": "straw"},
                               Dry={"Blades": "tan", "Pale blades": "wood_light", "Seed heads": "dead_wood"}),
    **dict.fromkeys(("NT_CoverWeeds_01", "NT_CoverWeeds_02"),
                    _paint("Green", {"Leaves": "corn_green", "Shaded leaves": "leaf_dark", "Seed heads": "straw"},
                           Autumn={"Leaves": "golden", "Shaded leaves": "rust"},
                           Dry={"Leaves": "tan", "Shaded leaves": "tan_uniform", "Seed heads": "dead_wood"})),
    **dict.fromkeys(("NT_CoverBracken_01", "NT_CoverBracken_02"),
                    _paint("Green", {"Fronds": "corn_green", "Shaded fronds": "leaf_dark", "Stems": "fabric_brown"},
                           Autumn={"Fronds": "rust", "Shaded fronds": "rust_dark"},
                           Dry={"Fronds": "tan", "Shaded fronds": "tan_uniform", "Stems": "dark_brown"})),
    "NT_HayStubble_01": _paint("Straw", {"Stubble": "straw", "Ground": "tan_uniform"},
                               Green={"Stubble": "corn_leaf", "Ground": "dirt"}, Old={"Stubble": "wood_grey", "Ground": "fabric_brown"}),
    "NT_ReedsLight_01": _paint("Green", {"Leaves": "corn_green", "Stems": "straw", "Plumes": "fabric_brown"},
                               Autumn={"Leaves": "golden", "Stems": "tan"}, Dry={"Leaves": "tan", "Stems": "wood_light"}),
    "NT_FlowerBed_01": _paint(
        "Summer", {"First blooms": "berry_red", "Second blooms": "paint_yellow", "Third blooms": "egg_white",
                   "Leaves": "plant_green", _SOIL_PART: "dirt"},
        Pink={"First blooms": "fabric_pink", "Second blooms": "grape_purple", "Leaves": "leaf_dark"},
        Gold={"First blooms": "food_orange", "Third blooms": "berry_red", "Leaves": "corn_green"}),
    "GC_ShippingContainer_RustyLight_01": _paint(
        "Faded blue", {"Body": "fabric_blue", "Floor": "wood_dark", "Locking bars": "metal_galv", "Rust patches": "rust"},
        Rust_red={"Body": "barn_red"}, Green={"Body": "book_green"}, Gray={"Body": "office_grey"},
        Orange={"Body": "food_orange"}, White={"Body": "paint_white"}),
}

_DARK, _MID, _LIGHT, _NEW, _WOOD = "Dark leaves", "Leaves", "Light leaves", "New leaves", "Stems"
_SEASONS = {_DARK: ("pine", "rust_dark", "tan_uniform"), _MID: ("plant_green", "rust", "tan"),
            _LIGHT: ("corn_green", "golden", "straw"), _NEW: ("corn_leaf", "food_orange", "wood_light"), _WOOD: ("bark", "bark", "dark_brown")}
_BLOOM, _BLOOM_TIPS = "Blossom", "Blossom tips"


def _foliage(*names, flowers=()):
    """The season presets of a leafy plant with the parts `names`; `flowers` are (part, swatch, autumn, dry, white) rows."""
    rows = [(n, *_SEASONS[n]) for n in names] + [row[:4] for row in flowers]
    extra = {"White blossom": {row[0]: row[4] for row in flowers}} if flowers else {}
    paint = _swatched(rows, Autumn=None, Dry=None)
    paint["presets"].update({k: {"set": v} for k, v in extra.items()})
    return paint


_LILAC = ((_BLOOM, "alien_violet", "fabric_brown", "dead_wood", "egg_white"), (_BLOOM_TIPS, "fabric_pink", "tan", "tan_uniform", "white_b"))
_FULL = _foliage(_DARK, _MID, _LIGHT, _NEW, _WOOD)
_PAINTS_BUSHES = {
    **{f"NT_Hedge_0{n}": _FULL for n in (1, 2)},
    **{f"NT_Bush_0{n}": _foliage(_DARK, _MID, _LIGHT, _NEW) for n in (1, 2)},
    "NT_Bush_03": _foliage(_DARK, _MID, _LIGHT, flowers=_LILAC),
    **{f"NT_HedgeFar_0{n}": _foliage(_DARK, _MID) for n in (1, 2)},
    **{f"NT_BushFar_0{n}": _foliage(_DARK, _MID, _LIGHT) for n in (1, 2)},
    "NT_BushFar_03": _foliage(_MID, flowers=_LILAC[:1]),
}

def _shrub(flowers, **blooms):
    """A flowering shrub's paint: three greens that turn with the season and its flower parts; `blooms` are presets of those."""
    greens = {_DARK: "pine", _MID: "plant_green", _LIGHT: "corn_green"}
    return _paint("Summer", {**greens, **flowers},
                  Autumn={_DARK: "rust_dark", _MID: "rust", _LIGHT: "golden"},
                  Dry={_DARK: "tan_uniform", _MID: "tan", _LIGHT: "straw"},
                  **{name: dict(zip(flowers, swatches)) for name, swatches in blooms.items()})


_SUNFLOWER = _paint(
    "Yellow", {"Petals": "paint_yellow", "Seed heads": "dark_brown", "Stalks and leaves": "corn_green", "Shaded leaves": "leaf_dark",
               _SOIL_PART: "dirt"},
    Orange_petals={"Petals": "food_orange"}, Red_petals={"Petals": "barn_red"},
    Autumn={"Stalks and leaves": "golden", "Shaded leaves": "rust"}, Dry={"Stalks and leaves": "tan", "Shaded leaves": "tan_uniform"})
_TRELLIS = {"Uprights and rails": "wood_light", "Posts": "wood_dark", "Leaves": "corn_green", "Shaded leaves": "leaf_dark"}
_PAINTS_YARD = {
    "NT_Rose_01": _shrub({"Blooms": "berry_red", "Bloom hearts": "cloth_red"}, Pink_blooms=("fabric_pink", "berry_red"),
                         White_blooms=("egg_white", "paint_yellow"), Yellow_blooms=("paint_yellow", "food_orange")),
    "NT_Hydrangea_01": _shrub({"Flower heads": "tile_blue", "Shaded petals": "fabric_blue"}, Pink_flower_heads=("fabric_pink", "alien_violet"),
                              Violet_flower_heads=("alien_violet", "grape_purple"), White_flower_heads=("egg_white", "white_b")),
    "NT_Sunflower_01": _SUNFLOWER, "NT_SunflowerClump_01": _SUNFLOWER,
    "GT_TrellisClematis_01": _paint("Purple", {"Flowers": "grape_purple", **_TRELLIS},
                                    Blue_flowers={"Flowers": "tile_blue"}, White_flowers={"Flowers": "egg_white"},
                                    Autumn_leaves={"Leaves": "golden", "Shaded leaves": "rust"}),
    "GT_TrellisRose_01": _paint("Pink", {"Flowers": "fabric_pink", **_TRELLIS},
                                Red_flowers={"Flowers": "berry_red"}, Yellow_flowers={"Flowers": "paint_yellow"},
                                Autumn_leaves={"Leaves": "golden", "Shaded leaves": "rust"}),
    "GT_Gnome_01": _paint("Teal hat", {"Hat": "tile_green", "Smock": "golden", "Pants": "navy", "Beard": "paint_white"},
                          Red_hat={"Hat": "cloth_red", "Smock": "fabric_blue"}, Green_smock={"Smock": "book_green", "Hat": "barn_red"}),
    "GT_BirdHouse_01": _paint("Blue", {"House": "tile_blue", "Roof": "barn_red", "Post": "wood_dark"},
                              Yellow_house={"House": "paint_yellow", "Roof": "book_green"}, White_house={"House": "paint_white"}),
}


PAINTS_FARM = {
    **_PAINTS_BUSHES,
    **_PAINTS_YARD,
    **_GARDEN_PAINTS,
    "NT_Conifer_01": _CONIFER, "NT_ConiferFar_01": _CONIFER,
    "GT_Bucket_01": _paint("New", {"Pail": "metal_galv", "Handle wire": "metal_dark", "Grip": "wood_light"},
                           Rusty={"Pail": "rust", "Handle wire": "rust_dark", "Grip": "wood_grey"},
                           Painted_red={"Pail": "cloth_red"}, Painted_blue={"Pail": "truck_blue"}),
    "NT_CornStalk_01": _corn(_PLANT), "NT_CornStalk_02": _corn(_PLANT), "NT_CornStalk_03": _corn(_PLANT),
    "NT_CornStalk_Young_01": _corn(("Stalks", _LEAVES)),
    "NT_CornRow_01": _corn((*_PLANT, "Soil")), "NT_CornFlat_01": _corn((*_PLANT[:3], "Soil")),
}
