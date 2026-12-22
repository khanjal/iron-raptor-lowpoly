"""The farm extras (art/scripts/farm_*.py): how the models are built, how the browser describes them and their paints.

Plain data like catalog.py, which merges BUILD_FARM, ASSETS_FARM and PAINTS_FARM at its end.
"""

_CONIFER_TAGS = "nature tree spruce conifer evergreen forest outdoor"

ASSETS_FARM = {
    "NT_Conifer_01": {"name": "Spruce", "type": "nature/trees/spruce", "tags": _CONIFER_TAGS, "group": "nt-conifer"},
    "NT_ConiferFar_01": {"name": "Spruce, distant", "type": "nature/trees/spruce", "tags": f"{_CONIFER_TAGS} distant lod",
                         "group": "nt-conifer"},
}

BUILD_FARM = {"farm_trees": {"script": "farm_conifer.py", "ids": ["NT_Conifer_01", "NT_ConiferFar_01"]}}

_CONIFER = {"base": "Green", "parts": {"Needles": "pine", "Needle tips": "plant_green", "Trunk": "bark"},
            "presets": {"Blue spruce": {"set": {"Needles": "fabric_green", "Needle tips": "tile_green"}},
                        "Dry": {"set": {"Needles": "fabric_brown", "Needle tips": "tan_uniform"}}}}

PAINTS_FARM = {"NT_Conifer_01": _CONIFER, "NT_ConiferFar_01": _CONIFER}
