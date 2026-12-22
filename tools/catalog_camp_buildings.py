"""The campground buildings (art/scripts/camp_ranger.py; docs/assets/briefs/campground-buildings.md): how they are built, described and painted.

Plain data like catalog_camp.py; catalog.py merges BUILD_CAMP_BUILDINGS, ASSETS_CAMP_BUILDINGS and PAINTS_CAMP_BUILDINGS at its end.
"""

CABIN = "GB_RangerCabin_01"
TOWER = "GB_LookoutTower_01"
BATHHOUSE = "GB_Bathhouse_01"
PAVILION = "GB_Pavilion_01"
BUILD_CAMP_BUILDINGS = {"camp_buildings": {"script": "camp_ranger.py", "ids": [CABIN]},
                        "camp_lookout": {"script": "camp_lookout.py", "ids": [TOWER]},
                        "camp_bathhouse": {"script": "camp_bathhouse.py", "ids": [BATHHOUSE]},
                        "camp_pavilion": {"script": "camp_pavilion.py", "ids": [PAVILION]}}
ASSETS_CAMP_BUILDINGS = {
    CABIN: {"name": "Ranger station", "type": "building/camp/ranger-station", "group": None,
            "tags": "camping campground park forest rural ranger station log cabin porch chimney fireplace one-story interior enterable walk-through new"},
    TOWER: {"name": "Fire lookout tower", "type": "building/camp/lookout", "group": None,
            "tags": "camping campground park forest rural fire lookout watchtower tower stairs catwalk cab enterable walk-through new"},
    BATHHOUSE: {"name": "Campground bathhouse", "type": "building/camp/bathhouse", "group": None,
                "tags": "camping campground park washhouse bathhouse restroom toilets showers stalls enterable walk-through new"},
    PAVILION: {"name": "Picnic pavilion", "type": "building/camp/pavilion", "group": None,
               "tags": "camping campground park picnic pavilion shelter shelterhouse fireplace grill tables timber trusses enterable walk-through new"},
}

LOGS, LOG_ENDS, ROOF = "Logs", "Log ends", "Roof"
_DARK, _GRAY = ("#5A3E28", "#9A7A50"), ("#8B8578", "#B9B3A6")
_BROWN, _RUST = "#5A4630", "#8A4A30"
TIMBER, BRACES = "Timber", "Braces and purlins"
_DARK_TIMBER, _GRAY_TIMBER = ("#6B4A2E", "#3F2C1C"), ("#8B8578", "#6E685E")
SIDING, INSIDE = "Siding", "Inside walls"
_DARK_SIDING, _GRAY_SIDING = ("#6B4A2E", "#5E4128"), ("#9EA3A6", "#94999C")


_GRAY_TOWER = {"Timber": "#8B8578", "Braces": "#6E685E", "Stair treads": "#A8A196", "Deck and floor": "#77716A"}


def _preset(logs, roof=None):
    colours = {LOGS: logs[0], LOG_ENDS: logs[1]} if logs else {}
    if roof:
        colours[ROOF] = roof
    return {"set": colours}


def _sided(pair, roof=None):
    """The washhouse's siding in a pair of close tones, the boards and the lines between them."""
    preset = _preset(None, roof)
    preset["set"][SIDING] = pair[0]
    return {**preset, "also": {"tan": pair[1]}}


def _timbered(pair, roof=None):
    """The pavilion's posts and beams in one colour and its braces in a darker one."""
    preset = _preset(None, roof)
    preset["set"].update(zip((TIMBER, BRACES), pair))
    return preset


PAINTS_CAMP_BUILDINGS = {
    CABIN: {
        "base": "Honey and green",
        "parts": {LOGS: "teddy", LOG_ENDS: "hair_blond", ROOF: "roof_green", "Log joints": "stucco", "Outer trim": "dark_brown",
                  "Front door": "pine", "Window frames": "label_white", INSIDE: ("wood_light", "tan"),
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
                  INSIDE: ("wood_light", "tan"), "Ceiling": ("tan_uniform", "khaki_dark")},
        "presets": {
            "Brown timber, brown roof": {"set": {ROOF: _BROWN}}, "Brown timber, rust roof": {"set": {ROOF: _RUST}},
            "Gray timber, green roof": {"set": _GRAY_TOWER}, "Gray timber, brown roof": {"set": {**_GRAY_TOWER, ROOF: _BROWN}},
            "Gray timber, rust roof": {"set": {**_GRAY_TOWER, ROOF: _RUST}},
        },
    },
    BATHHOUSE: {
        "base": "Honey siding, green roof",
        "parts": {SIDING: ("wood_light", "tan"), ROOF: "roof_green", "Concrete blocks": ("concrete", "fur_grey"),
                  "Trim": "dark_brown", "Stalls": "pine", "Doors": "fabric_green", INSIDE: "cream", "Ceiling": ("horn_cream", "tan_b"), "Curtains": "denim"},
        "presets": {
            "Honey siding, brown roof": {"set": {ROOF: _BROWN}}, "Honey siding, rust roof": {"set": {ROOF: _RUST}},
            "Dark siding, green roof": _sided(_DARK_SIDING), "Dark siding, rust roof": _sided(_DARK_SIDING, _RUST),
            "Gray siding, green roof": _sided(_GRAY_SIDING), "Gray siding, brown roof": _sided(_GRAY_SIDING, _BROWN),
        },
    },
    PAVILION: {
        "base": "Honey timber, green roof",
        "parts": {TIMBER: "teddy", BRACES: "wood_dark", ROOF: "roof_green", "Roof boards": "wood_light", "Trim": "dark_brown"},
        "presets": {
            "Honey timber, brown roof": _preset(None, _BROWN), "Honey timber, rust roof": _preset(None, _RUST),
            "Dark timber, green roof": _timbered(_DARK_TIMBER), "Dark timber, rust roof": _timbered(_DARK_TIMBER, _RUST),
            "Gray timber, green roof": _timbered(_GRAY_TIMBER), "Gray timber, brown roof": _timbered(_GRAY_TIMBER, _BROWN),
        },
    },
}
