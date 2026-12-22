"""The campground buildings (art/scripts/camp_ranger.py; docs/assets/briefs/campground-buildings.md): how they are built, described and painted.

Plain data like catalog_camp.py; catalog.py merges BUILD_CAMP_BUILDINGS, ASSETS_CAMP_BUILDINGS and PAINTS_CAMP_BUILDINGS at its end.
"""

CABIN = "GB_RangerCabin_01"
TOWER = "GB_LookoutTower_01"
BUILD_CAMP_BUILDINGS = {"camp_buildings": {"script": "camp_ranger.py", "ids": [CABIN]},
                        "camp_lookout": {"script": "camp_lookout.py", "ids": [TOWER]}}
ASSETS_CAMP_BUILDINGS = {
    CABIN: {"name": "Ranger station", "type": "building/camp/ranger-station", "group": None,
            "tags": "camping campground park forest rural ranger station log cabin porch chimney fireplace one-story interior enterable walk-through new"},
    TOWER: {"name": "Fire lookout tower", "type": "building/camp/lookout", "group": None,
            "tags": "camping campground park forest rural fire lookout watchtower tower stairs catwalk cab enterable walk-through new"},
}

LOGS, LOG_ENDS, ROOF = "Logs", "Log ends", "Roof"
_DARK, _GRAY = ("#5A3E28", "#9A7A50"), ("#8B8578", "#B9B3A6")
_BROWN, _RUST = "#5A4630", "#8A4A30"


_GRAY_TOWER = {"Timber": "#8B8578", "Braces": "#6E685E", "Stair treads": "#A8A196", "Deck and floor": "#77716A"}


def _preset(logs, roof=None):
    colours = {LOGS: logs[0], LOG_ENDS: logs[1]} if logs else {}
    if roof:
        colours[ROOF] = roof
    return {"set": colours}


PAINTS_CAMP_BUILDINGS = {
    CABIN: {
        "base": "Honey and green",
        "parts": {LOGS: "teddy", LOG_ENDS: "hair_blond", ROOF: "roof_green", "Log joints": "stucco", "Outer trim": "dark_brown",
                  "Front door": "pine", "Window frames": "label_white", "Inside walls": ("wood_light", "tan"),
                  "Room floors": ("wood_dark", "bark"), "Ceiling": ("tan_uniform", "khaki_dark")},
        "presets": {
            "Honey and brown": _preset(None, _BROWN), "Honey and rust": _preset(None, _RUST),
            "Dark and green": _preset(_DARK), "Dark and rust": _preset(_DARK, _RUST),
            "Gray and brown": _preset(_GRAY, _BROWN), "Gray and rust": _preset(_GRAY, _RUST),
        },
    },
    TOWER: {
        "base": "Brown timber, green roof",
        "parts": {"Timber": "teddy", "Braces": "wood_dark", "Stair treads": "tan_b", ROOF: "roof_green", "Cab walls": "cream",
                  "Trim": "dark_brown", "Shutters and door": "pine", "Deck and floor": ("hat_brown", "bark"),
                  "Inside walls": ("wood_light", "tan"), "Ceiling": ("tan_uniform", "khaki_dark")},
        "presets": {
            "Brown timber, brown roof": {"set": {ROOF: _BROWN}}, "Brown timber, rust roof": {"set": {ROOF: _RUST}},
            "Gray timber, green roof": {"set": _GRAY_TOWER}, "Gray timber, brown roof": {"set": {**_GRAY_TOWER, ROOF: _BROWN}},
            "Gray timber, rust roof": {"set": {**_GRAY_TOWER, ROOF: _RUST}},
        },
    },
}
