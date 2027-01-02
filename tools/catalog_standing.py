"""Desks that go up and down (art/scripts/standing_desks.py; docs/assets/briefs/standing-desks.md), as the browser describes it.

Plain data like catalog_reading.py; catalog.py merges BUILD_STANDING, ASSETS_STANDING and PAINTS_STANDING at its end.
"""

_TAGS = "indoor office standing sit-stand electric height adjustable raise lift modern"

# (id, name, type, tags)
_ROWS = (
    ("GO_Desk_Lift_01", "Standing desk", "furniture/office/desk", f"{_TAGS} laminate straight"),
    ("GO_Desk_Lift_Corner_01", "Standing desk, cubicle corner", "furniture/office/corner-desk", f"{_TAGS} cubicle laminate corner"),
    ("GO_Desk_Lift_L_01", "Standing desk, white corner", "furniture/office/corner-desk", f"{_TAGS} white corner"),
)

BUILD_STANDING = {"standing_desks": {"script": "standing_desks.py", "ids": [row[0] for row in _ROWS]}}
ASSETS_STANDING = {aid: {"name": name, "type": kind, "tags": f"{tags} new", "group": None} for aid, name, kind, tags in _ROWS}
_LEGS = {"Legs": "metal_dark", "Columns": "metal_galv"}
_COLORS = {"Dark wood": {"set": {"Top": "wood_dark"}}, "White": {"set": {"Top": "paint_white"}}}


def _wood(**more):
    return {"base": "Light wood", "parts": {"Top": "laminate", **_LEGS, **more}, "presets": _COLORS}


PAINTS_STANDING = {"GO_Desk_Lift_01": _wood(), "GO_Desk_Lift_Corner_01": _wood(Edge="wood_dark")}
