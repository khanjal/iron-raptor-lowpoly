"""Terrain and water (art/scripts/nature_terrain.py, nature_water.py): how the models are built, how the browser describes them and
their paints.

Plain data like catalog.py, which merges BUILD_TERRAIN, ASSETS_TERRAIN and PAINTS_TERRAIN at its end.
"""


def _rows(kind, rows):
    """ASSETS rows of one type, nature/terrain/<kind>: (id, name, tags)."""
    return {aid: {"name": name, "type": f"nature/terrain/{kind}", "tags": f"nature terrain {tags}", "group": None}
            for aid, name, tags in rows}


ASSETS_TERRAIN = {
    **_rows("cliff", (("NT_Cliff_01", "Cliff face", "cliff rock wall modular"),
                      ("NT_Cliff_02", "Cliff face with overhang", "cliff rock wall overhang modular"),
                      ("NT_Cliff_Corner_01", "Cliff corner", "cliff rock corner modular"))),
    **_rows("arch", (("NT_RockArch_01", "Sandstone arch", "arch rock sandstone desert"),
                     ("NT_RockArch_02", "Sea stack arch", "arch rock stack coast"))),
    **_rows("cave", (("NT_CaveMouth_01", "Cave mouth", "cave rock entrance dark"),
                     ("NT_CaveMouth_02", "Rock shelter", "cave rock shelter overhang"))),
    **_rows("dune", (("NT_Dune_01", "Crescent dune", "dune sand desert crescent"),
                     ("NT_Dune_02", "Ridge dune", "dune sand desert ridge ripples"))),
    **_rows("snow", (("NT_SnowDrift_01", "Wind drift", "snow drift winter"),
                     ("NT_SnowDrift_02", "Shovelled snow heap", "snow heap winter shovelled"))),
    **_rows("crater", (("NT_Crater_01", "Impact crater", "crater meteor dirt"),
                       ("NT_Crater_02", "Blast crater", "crater explosion dirt scorched"))),
    **_rows("hill", (("NT_Hill_Mound_01", "Grassy knoll", "hill mound grass"),
                     ("NT_Hill_Slope_01", "Hill slope", "hill slope grass modular"),
                     ("NT_Hill_Corner_01", "Hill corner", "hill corner grass modular"))),
    **_rows("mud", (("NT_MudPatch_01", "Muddy puddle", "mud puddle boot prints wet"),
                    ("NT_MudPatch_02", "Rutted mud track", "mud ruts tyre track wet"))),
}

BUILD_TERRAIN = {"nature_terrain": {"script": "nature_terrain.py", "ids": list(ASSETS_TERRAIN)}}


def _templates(base, parts, presets):
    """One catalog.PAINTS entry. `parts` is {part name: swatch}; a preset is {name: {part name: swatch}}."""
    return {"base": base, "parts": parts, _PRESETS: {name: {"set": swap} for name, swap in presets.items()}}


def _pick(parts, *tables):
    """The presets of `tables` cut down to the parts a model has."""
    return {name: {part: swatch for part, swatch in row.items() if part in parts}
            for table in tables for name, row in table.items()}


# part names used in several places
_GREY_ROCK = "Grey rock"
_PALE_SAND = "Pale sand"
_RED_SAND_NAME = "Red sand"
_SHALLOW = "Shallow floor"
_BEDS = "Second beds"
_RED_BAND = "Red band"
_STONE, _SECOND, _TOP, _SHADE = "Stone", "Second stone", "Ledge tops", "Shaded stone"
_TURF, _TUFTS = "Grass", "Dark grass"
_SAND, _BAND = "Sand", "Shaded sand"
_SANDSTONE, _BASALT = "Sandstone", "Dark basalt"
_THIRD = "Third stone"
# swatches used in several templates
_LEATHER = "leather_brown"
_GREY_SUIT = "grey_suit"
_WHITE = "label_white"
_BLACK = "black"
_DARK_RUST = "rust_dark"
_PRESETS, _OCHRE, _RED_CLAY = "presets", "Ochre lichen", "Red clay"
_EARTH, _DARK_EARTH, _SCORCHED = "Earth", "Dark earth", "Scorched middle"

_ROCK = {_SANDSTONE: {_STONE: "tan", _SECOND: "tan_uniform", _TOP: "laminate", _SHADE: _LEATHER, _THIRD: "stucco"},
         _BASALT: {_STONE: "shingle", _SECOND: "office_dark", _TOP: "fabric_grey", _SHADE: "rubber", _THIRD: _GREY_SUIT}}
_GRASS = {"Autumn grass": {_TURF: "copper", _TUFTS: "rust"}, "Dry grass": {_TURF: "straw", _TUFTS: "golden"},
          "Frost": {_TURF: "siding_green", _TUFTS: "alien_grey", _STONE: "siding_grey", _SECOND: "concrete", _TOP: _WHITE}}


def _paint(base, parts, *tables):
    return _templates(base, parts, _pick(parts, *tables))


_CLIFF = _paint(_GREY_ROCK, {_STONE: "rock", _SECOND: "concrete", _TOP: "hair_grey", _TURF: "grass"}, _ROCK, _GRASS)
_CAVE = _paint(_GREY_ROCK, {_STONE: "rock", _TOP: "hair_grey", _SHADE: "shingle"}, _ROCK)
_CAVE_MOUTH = _paint(_GREY_ROCK, {_STONE: "rock", _TOP: "hair_grey", _SHADE: "shingle", "Inner wall": "rubber",
                                   "Deep dark": _BLACK}, _ROCK)
# craters by their ground: every colour that shows changes together
def _craters(*parts):
    ground = {_RED_CLAY: {_EARTH: "rust", _DARK_EARTH: _DARK_RUST, _SCORCHED: "dark_brown", _STONE: _LEATHER,
                           _TOP: "tan_uniform"},
              "Grey dust": {_EARTH: "fabric_grey", _DARK_EARTH: _GREY_SUIT, _SCORCHED: "rubber", _STONE: "office_grey",
                            _TOP: "hair_grey"},
              "Sand": {_EARTH: "tan", _DARK_EARTH: "tan_uniform", _SCORCHED: "dark_brown", _STONE: _LEATHER,
                       _TOP: "laminate"}}
    colours = {_EARTH: "dirt", _DARK_EARTH: "dark_brown", _SCORCHED: _BLACK, _STONE: "rock", _TOP: "hair_grey"}
    return _paint("Brown earth", {part: colours[part] for part in parts}, ground)


_HILL = _paint("Summer grass", {_TURF: "grass", "Earth": "dirt"}, _GRASS)
_SAND_SPEC = _paint(_PALE_SAND, {_SAND: "stucco", _BAND: "tan_uniform"}, {_RED_SAND_NAME: {_SAND: "terracotta", _BAND: "brick"}})

# snow and mud: every colour that shows changes together
_SNOW_SHADE, _BROWN_MUD, _PRINTS = "Snow shade", "Brown mud", "Prints and ruts"
_SNOW = _paint("Clean snow", {"Snow": _WHITE, _SNOW_SHADE: "siding_grey"},
               {"Dirty snow": {"Snow": "hair_grey", _SNOW_SHADE: "wood_grey"},
                "Blue shade": {"Snow": "clear_glass", _SNOW_SHADE: "siding_blue"}})
_MUD_PATCH = _paint(_BROWN_MUD, {"Mud": "dark_brown", "Rim": "dirt", "Water": "shingle", _PRINTS: _BLACK},
                    {_RED_CLAY: {"Mud": _DARK_RUST, "Rim": "rust", "Water": _LEATHER, _PRINTS: "dark_brown"},
                     "Grey mud": {"Mud": "office_dark", "Rim": "dead_wood", "Water": "fabric_grey", _PRINTS: "rubber"}})

PAINTS_TERRAIN = {
    "NT_SnowDrift_01": _SNOW,
    "NT_SnowDrift_02": _templates("Clean snow", {"Snow": _WHITE},
                                  {"Dirty snow": {"Snow": "hair_grey"}, "Blue shade": {"Snow": "clear_glass"}}),
    "NT_MudPatch_01": _MUD_PATCH, "NT_MudPatch_02": _MUD_PATCH,
    "NT_Cliff_01": _CLIFF, "NT_Cliff_02": _CLIFF, "NT_Cliff_Corner_01": _CLIFF,
    "NT_CaveMouth_01": _CAVE_MOUTH, "NT_CaveMouth_02": _CAVE_MOUTH, "NT_RockArch_02": _CAVE,
    "NT_RockArch_01": _templates(_SANDSTONE, {"Beds": "tan", _BEDS: "tan_uniform", _RED_BAND: "terracotta"},
                                 {_GREY_ROCK: {"Beds": "rock", _BEDS: "concrete", _RED_BAND: "shingle"},
                                  _BASALT: {"Beds": "shingle", _BEDS: "office_dark", _RED_BAND: "rubber"}}),
    "NT_Dune_01": _SAND_SPEC,
    "NT_Dune_02": _paint(_PALE_SAND, {_SAND: "stucco", _BAND: "laminate"}, {_RED_SAND_NAME: {_SAND: "terracotta", _BAND: "copper"}}),
    "NT_Crater_01": _craters(_EARTH, _DARK_EARTH, _STONE, _TOP),
    "NT_Crater_02": _craters(_DARK_EARTH, _EARTH, _SCORCHED),
    "NT_Hill_Mound_01": _paint("Summer grass", {_TURF: "grass", _TUFTS: "leaf_dark", _STONE: "rock", _TOP: "hair_grey"}, _GRASS),
    "NT_Hill_Slope_01": _HILL, "NT_Hill_Corner_01": _HILL,
}

# ---- water (art/scripts/nature_water.py) -----------------------------------------------------------------------------------------


def _water_rows(rows):
    """ASSETS rows of the ground cover and the water's edge: (id, name, type after nature/, tags)."""
    return {aid: {"name": name, "type": f"nature/{kind}", "tags": f"nature {tags}", "group": None}
            for aid, name, kind, tags in rows}


_WATER = _water_rows((
    ("NT_Lichen_01", "Lichen on a flat rock", "ground/lichen", "lichen rock stone ground forest mountain"),
    ("NT_Lichen_02", "Lichen on a boulder", "ground/lichen", "lichen rock boulder ground forest mountain"),
    ("NT_Sapling_01", "Young sapling", "plants/sapling", "sapling tree young plant leaves forest"),
    ("NT_Sapling_02", "Tree seedling", "plants/sapling", "seedling sapling tree sprout plant forest"),
    ("NT_SteppingStones_01", "Stepping stone path", "ground/stepping-stones", "stepping stones path garden rock"),
    ("NT_SteppingStones_02", "Stepping stones across water", "ground/stepping-stones", "stepping stones stream crossing rock water"),
    ("NT_RockPool_01", "Tide pool", "water/rock-pool", "rock pool tide water coast beach anemone weed"),
    ("NT_RockPool_02", "Rock basin pool", "water/rock-pool", "rock pool water coast limpet anemone"),
    ("NT_Shore_Straight_01", "Shoreline", "water/shore", "shore beach sand water foam coast modular"),
    ("NT_Shore_Corner_01", "Shoreline corner", "water/shore", "shore beach sand water foam coast corner modular"),
    ("NT_BeaverDam_01", "Beaver dam", "water/beaver-dam", "beaver dam sticks mud river pond water modular"),
    ("NT_BeaverDam_02", "Broken beaver dam end", "water/beaver-dam", "beaver dam broken end driftwood sticks mud river"),
))
ASSETS_TERRAIN.update(_WATER)
BUILD_TERRAIN["nature_water"] = {"script": "nature_water.py", "ids": list(_WATER)}

# ---- the water templates: seasons for the saplings, stone and sand tones for the rest --------------------------------------------
_STEM, _LEAF, _LIGHT_LEAF, _PALE_LEAF, _SHOOT = "Stem", "Leaves", "Light leaves", "Pale leaf sides", "Green shoots"
_SEASONS = {"Spring": {_LEAF: "corn_leaf", _LIGHT_LEAF: "lettuce_heart", _PALE_LEAF: "lettuce_heart",
                       _SHOOT: "corn_leaf"},
            "Autumn": {_LEAF: "copper", _LIGHT_LEAF: "golden", _PALE_LEAF: "straw", _SHOOT: "tan"},
            "Dry summer": {_LEAF: "tan_uniform", _LIGHT_LEAF: "straw", _PALE_LEAF: "hay", _SHOOT: "hay"}}
_SAPLING = _paint("Summer", {_STEM: "bark", _LEAF: "plant_green", _LIGHT_LEAF: "grass", _PALE_LEAF: "corn_leaf",
                             _SHOOT: "corn_green"}, _SEASONS)
_SEEDLING = _paint("Summer", {_LEAF: "plant_green", _LIGHT_LEAF: "grass", _PALE_LEAF: "corn_leaf", _SHOOT: "corn_green"}, _SEASONS)

_LICHEN = _paint(_GREY_ROCK, {_STONE: "rock", _SHADE: "shingle", "Grey-green lichen": "alien_grey", _OCHRE: "tan_uniform"}, _ROCK)
_PATH = _paint(_GREY_ROCK, {_STONE: "rock", _SECOND: "concrete", _TOP: "hair_grey", _THIRD: "fur_grey"}, _ROCK)
# the ochre crusts are as pale as sandstone: there they turn a dark grey-green, both their tones
_LICHEN[_PRESETS][_SANDSTONE]["set"][_OCHRE] = "mould"
_LICHEN[_PRESETS][_SANDSTONE]["also"] = {"hay": "fabric_green"}
_CROSSING = _paint(_GREY_ROCK, {_STONE: "rock", _SECOND: "concrete", _TOP: "hair_grey", _SHADE: "shingle"}, _ROCK)
_RED_SAND = {_RED_SAND_NAME: {_SAND: "terracotta", _BAND: "brick", _SHALLOW: "copper"}}
_SHORE = _paint(_PALE_SAND, {_SAND: "stucco", _BAND: "tan_uniform", _SHALLOW: "wallpaper", "Deep floor": "tile_green"},
                _RED_SAND,
                {"Grey sand": {_SAND: "fabric_grey", _BAND: _GREY_SUIT, _SHALLOW: "concrete"}})
_MUD, _EARTH, _PEELED, _BARK = "Mud", "Earth", "Peeled wood", "Bark"
_MUDS = {"Grey silt": {_MUD: "office_dark", _EARTH: "dead_wood"}, _RED_CLAY: {_MUD: _DARK_RUST, _EARTH: "rust"}}

PAINTS_TERRAIN.update({
    "NT_Lichen_01": _LICHEN, "NT_Lichen_02": _LICHEN, "NT_Sapling_01": _SAPLING, "NT_Sapling_02": _SEEDLING,
    "NT_SteppingStones_01": _PATH, "NT_SteppingStones_02": _CROSSING,
    "NT_RockPool_01": _paint(_GREY_ROCK, {_STONE: "rock", _SECOND: "fur_grey", _SHADE: "shingle", _SAND: "stucco"}, _ROCK, _RED_SAND),
    "NT_RockPool_02": _paint(_GREY_ROCK, {_STONE: "rock", _SECOND: "fur_grey", _SHADE: "shingle", _SAND: "laminate"}, _ROCK, _RED_SAND),
    "NT_Shore_Straight_01": _SHORE, "NT_Shore_Corner_01": _SHORE,
    "NT_BeaverDam_01": _paint(_BROWN_MUD, {_MUD: "dark_brown", _EARTH: "dirt", _PEELED: "laminate", _BARK: "bark",
                              "Dark wood": "wood_dark"}, _MUDS),
    "NT_BeaverDam_02": _paint(_BROWN_MUD, {_MUD: "dark_brown", _EARTH: "dirt", "Worn wood": "wood_grey", "Dead wood": "dead_wood",
                              _BARK: "bark"}, _MUDS),
})
