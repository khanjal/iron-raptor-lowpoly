"""Buildings for the Farmstead and the towns (asset list FM-B1..B17, GK-): exterior shells in many materials and conditions.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/buildings.py", run_name="__main__")
Optional globals: BUILDING_LIST (building names), SKIN_LIST (only these skins) and CONDITIONS (default New and Damaged). Exports
Assets/Art/<Farm|Global>/Buildings/<Building>/<name>.fbx, for example FM_Farmhouse_Brick_01.fbx and FM_Farmhouse_White_Damaged_01.fbx.

Each building is written once with logical colours (@wall, @trim, @roof, @door, @floor, @base) and then built once per SKIN, which maps
those to palette colours: white, yellow, blue or green siding, brick, stone, log, concrete block, corrugated metal, weathered boards.
The Damaged condition runs a skin through a wreck remap (paint faded, metal rusted, glass dark) and removes some wall pieces so
there are holes in the walls and gaps along the trim.

Exteriors only (interiors come from the kit): walls with real door and window openings (doors 1.2 x 2.2 m, windows 1.0 x 1.2 m), glass,
closed doors, a gable roof, a foundation slab. Footprints follow docs/levels/farmstead.md: farmhouse 24 x 18 m, barn 26 x 30 m, workshop
12 x 10 m. Buildings face -Y (the front), origin at the centre of the footprint on the ground. Add a building with a function that
returns a Prop and an entry in BUILDINGS (skins and conditions per building).
"""

import importlib
import sys
from pathlib import Path



sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import shapes
for _m in (common, props_lib, shapes):
    importlib.reload(_m)
Prop = props_lib.Prop

import bldg_parts
import farm_buildings
import town_buildings
for _m in (bldg_parts, farm_buildings, town_buildings):
    importlib.reload(_m)
from bldg_parts import SLOT_BASE, SLOT_DOOR, SLOT_FLOOR, SLOT_ROOF, SLOT_TRIM, SLOT_WALL

SKINS = {   # logical colour -> palette colour
    "White": {SLOT_WALL: "paint_white", SLOT_TRIM: "paint_white", SLOT_ROOF: "metal_dark", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
    "Yellow": {SLOT_WALL: "siding_yellow", SLOT_TRIM: "paint_white", SLOT_ROOF: "roof_red", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
    "Blue": {SLOT_WALL: "siding_blue", SLOT_TRIM: "paint_white", SLOT_ROOF: "shingle", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
    "Green": {SLOT_WALL: "siding_green", SLOT_TRIM: "paint_white", SLOT_ROOF: "roof_green", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
    "Grey": {SLOT_WALL: "siding_grey", SLOT_TRIM: "paint_white", SLOT_ROOF: "shingle", SLOT_DOOR: "tractor_green", SLOT_FLOOR: "wood_grey", SLOT_BASE: "concrete"},
    "Brick": {SLOT_WALL: "brick", SLOT_TRIM: "paint_white", SLOT_ROOF: "shingle", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
    "Stone": {SLOT_WALL: "rock", SLOT_TRIM: "wood_dark", SLOT_ROOF: "roof_red", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_dark", SLOT_BASE: "rock"},
    "Log": {SLOT_WALL: "log", SLOT_TRIM: "wood_dark", SLOT_ROOF: "roof_green", SLOT_DOOR: "wood_light", SLOT_FLOOR: "wood_dark", SLOT_BASE: "rock"},
    "Block": {SLOT_WALL: "concrete", SLOT_TRIM: "metal_dark", SLOT_ROOF: "metal_galv", SLOT_DOOR: "metal_dark", SLOT_FLOOR: "concrete", SLOT_BASE: "concrete"},
    "Metal": {SLOT_WALL: "metal_galv", SLOT_TRIM: "metal_dark", SLOT_ROOF: "metal_galv", SLOT_DOOR: "metal_dark", SLOT_FLOOR: "concrete", SLOT_BASE: "concrete"},
    "Weathered": {SLOT_WALL: "wood_grey", SLOT_TRIM: "dead_wood", SLOT_ROOF: "rust", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_grey", SLOT_BASE: "concrete"},
    "Red": {SLOT_WALL: "barn_red", SLOT_TRIM: "paint_white", SLOT_ROOF: "metal_galv", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_grey", SLOT_BASE: "concrete"},
    "Beige": {SLOT_WALL: "wallpaper", SLOT_TRIM: "paint_white", SLOT_ROOF: "metal_galv", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
    "Teal": {SLOT_WALL: "trailer_teal", SLOT_TRIM: "paint_white", SLOT_ROOF: "paint_white", SLOT_DOOR: "paint_white", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
    "Cream": {SLOT_WALL: "stucco", SLOT_TRIM: "tractor_green", SLOT_ROOF: "roof_red", SLOT_DOOR: "wood_dark", SLOT_FLOOR: "wood_light", SLOT_BASE: "concrete"},
}

WRECK = {   # applied after the skin for the Damaged condition: paint faded, metal rusted, glass dark
    "paint_white": "concrete", "siding_yellow": "wood_grey", "siding_blue": "siding_grey", "siding_green": "dead_wood", "siding_grey": "dead_wood",
    "brick": "rust_dark", "stucco": "wood_grey", "trailer_teal": "dead_wood", "wallpaper": "wood_grey", "barn_red": "rust_dark",
    "wood_dark": "rust_dark", "wood_light": "wood_grey", "metal_galv": "rust", "metal_dark": "rust_dark", "roof_red": "rust_dark",
    "roof_green": "dead_wood", "shingle": "rust_dark", "glass": "screen", "clear_glass": "screen", "tractor_green": "dead_wood", "log": "wood_dark", "rock": "dead_wood",
}


# building: (function, folder, skins for New, skins for Damaged)
BUILDINGS = {
    "farmhouse": (farm_buildings.farmhouse, "Farm", ["White", "Yellow", "Blue", "Green", "Brick", "Stone", "Log", "Weathered"], ["White", "Weathered", "Brick"]),
    "barn": (farm_buildings.barn, "Farm", ["Red", "White", "Weathered", "Yellow"], ["Red", "Weathered"]),
    "workshop": (farm_buildings.workshop, "Farm", ["Weathered", "Metal", "Block", "Red"], ["Metal", "Weathered"]),
    "shed": (farm_buildings.shed, "Farm", ["Weathered", "Red", "Metal", "White"], ["Weathered", "Metal"]),
    "coop": (farm_buildings.coop, "Farm", ["Red", "Weathered", "White"], ["Weathered"]),
    "outhouse": (farm_buildings.outhouse, "Farm", ["Weathered", "White", "Log"], ["Weathered"]),
    "well": (farm_buildings.well, "Farm", ["Weathered", "Stone"], ["Weathered"]),
    "silo": (farm_buildings.silo, "Farm", ["Block", "Metal", "Weathered"], ["Weathered"]),
    "windmill": (farm_buildings.windmill, "Farm", ["Weathered", "White", "Metal"], ["Weathered"]),
    "trailer": (town_buildings.trailer, "Global", ["Beige", "White", "Teal", "Yellow", "Green"], ["Beige", "White", "Teal", "Yellow", "Green"]),
    "garage": (town_buildings.garage, "Global", ["White", "Grey", "Brick", "Weathered"], ["Weathered", "White"]),
    "town_house": (town_buildings.town_house, "Global", ["White", "Yellow", "Blue", "Brick", "Grey", "Cream"], ["White", "Grey", "Brick"]),
    "diner": (town_buildings.diner, "Global", ["Cream", "White", "Teal"], ["Cream"]),
}


def _build_skin(key, fn, folder, cond, skin):
    """Build one building in one skin and condition, export it as FBX and return its object."""
    theme = dict(SKINS[skin])
    if cond == "Damaged":
        theme = {**WRECK, **{k: WRECK.get(v, v) for k, v in theme.items()}}          # literal colours (glass, trim...) rot too
    props_lib.THEME = theme
    try:
        prop = fn()
    finally:
        props_lib.THEME = {}
    prop.name = f"{prop.name}_{skin}" + ("" if cond == "New" else "_Damaged") + "_01"
    if cond == "Damaged":
        prop.damage(seed=sum(ord(c) for c in prop.name) % 1000, drop=0.10, tilt=0.0, grime=8, max_part=0.6, grime_scale=4.0, prune=True)
    obj, coll = prop.finish()
    common.export_fbx(coll, f"Assets/Art/{folder}/Buildings/{key.title().replace('_', '')}/{prop.name}.fbx")
    return obj


def _skins(new_skins, dmg_skins, cond, skin_only):
    """The skins to build for a condition: those of its list that SKIN_LIST names (all of them without it)."""
    return [skin for skin in (new_skins if cond == "New" else dmg_skins) if not skin_only or skin in skin_only]


def run():
    names = globals().get("BUILDING_LIST") or list(BUILDINGS)
    conds = globals().get("CONDITIONS") or ["New", "Damaged"]
    skin_only = globals().get("SKIN_LIST")
    y, count = 0.0, 0
    for key in names:
        fn, folder, new_skins, dmg_skins = BUILDINGS[key]
        x = 0.0
        for cond in conds:
            for skin in _skins(new_skins, dmg_skins, cond, skin_only):
                obj = _build_skin(key, fn, folder, cond, skin)
                obj.location = (x, y, 0)
                x += obj.dimensions.x + 6
                count += 1
        y += 45.0
    props_lib.write_interactions()                                                          # the outhouse door is a moving part
    print("buildings done", count)


if __name__ == "__main__":
    run()
