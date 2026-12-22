"""The campground forest trees (art/scripts/forest_*.py, docs/assets/briefs/campground-trees.md): how they are built, described and painted.

Plain data like catalog_school.py; catalog.py merges BUILD_FOREST, ASSETS_FOREST and PAINTS_FOREST at its end.
"""

_COMMON = "nature tree conifer evergreen forest outdoor campground"

# number, type, name, own tags, group
_TREES = (("02", "fir", "Balsam fir, young", "balsam fir young", "nt-fir"),
          ("03", "douglas-fir", "Douglas fir", "douglas fir ponderosa tall", "nt-douglas-fir"),
          ("04", "white-pine", "White pine", "white pine tall", "nt-white-pine"),
          ("05", "cedar", "Cedar", "cedar", "nt-cedar"),
          ("06", "black-spruce", "Black spruce", "black spruce slim", "nt-black-spruce"))

ASSETS_FOREST = {
    f"NT_Conifer{far}_{number}": {"name": name + (", distant" if far else ""), "type": f"nature/trees/{kind}",
                                  "tags": f"{_COMMON} {tags}" + (" distant lod" if far else ""), "group": group}
    for number, kind, name, tags, group in _TREES for far in ("", "Far")
}

BUILD_FOREST = {
    "forest_conifers": {"script": "forest_conifers.py", "ids": [f"NT_Conifer_{t[0]}" for t in _TREES]},
    "forest_far": {"script": "forest_far.py", "ids": [f"NT_ConiferFar_{t[0]}" for t in _TREES]},
}

_NEEDLES, _TIPS, _TRUNK = "Needles", "Needle tips", "Trunk"


def _paint(needles, tips, extra=(), **presets):
    """A catalog.PAINTS entry: the two needle swatches and the trunk (plus `extra` (part, swatch) pairs); a preset gives the two needle
    swatches anew."""
    parts = {_NEEDLES: needles, _TIPS: tips, _TRUNK: "bark", **dict(extra)}
    return {"base": "Green", "parts": parts,
            "presets": {name.replace("_", " "): {"set": {_NEEDLES: new[0], _TIPS: new[1]}} for name, new in presets.items()}}


_BLUE = ("fabric_green", "tile_green")
_DOUGLAS = (("Bark plates", "log"), ("Stub ends", "dead_wood"))

_NEAR = {
    "02": _paint("pine", "plant_green", Blue=_BLUE),
    "03": _paint("pine", "leaf_dark", _DOUGLAS, Blue=_BLUE),
    "04": _paint("pine", "plant_green", Blue=_BLUE),
    "05": _paint("leaf_dark", "plant_green", Yellow_green=("corn_green", "corn_leaf")),
    "06": _paint("pine", "roof_green", (("Dead twigs", "dead_wood"),), Blue=("tile_green", "fabric_green")),
}
# the far models have no bark plates, stubs or twigs
_FAR = {number: {**spec, "parts": {part: swatch for part, swatch in spec["parts"].items() if part in (_NEEDLES, _TIPS, _TRUNK)}}
        for number, spec in _NEAR.items()}

PAINTS_FOREST = {**{f"NT_Conifer_{n}": s for n, s in _NEAR.items()}, **{f"NT_ConiferFar_{n}": s for n, s in _FAR.items()}}
