"""Office eras (art/scripts/office_eras.py; docs/assets/briefs/office-eras.md): the nineteen-fifties and a neon future, as the browser describes them.

Plain data like catalog_holiday.py; catalog.py merges BUILD_ERAS, ASSETS_ERAS and PAINTS_ERAS at its end.
"""

COMPUTER, CHAIR, PANEL = "decor/electronics/computer", "furniture/office/chair", "furniture/cubicle/panel"
FRAME, LAMP, NEON = "decor/wall/frame-landscape", "decor/lighting/ceiling-lamp", "decor/lighting/neon-sign"
FIFTIES, FUTURE = "office fifties 1950s retro midcentury atomic", "office future cyberpunk neon dark glow sci-fi"
PANELS, PRINTS, SIGNS = "cubicle-panel-future", "gd-frame-atomic", "gd-neon-city"

# (id, name, type, tags all of its era share, its own tags, variant group or None)
_ROWS = (
    ("GO_Workstation_Fifties_01", "Computer, fifties", COMPUTER, FIFTIES, "computer monitor keyboard typewriter television dials cream teal", None),
    ("GO_Chair_Fifties_01", "Office chair, fifties", CHAIR, FIFTIES, "desk seat swivel casters chrome vinyl teal", None),
    ("GD_CeilingLamp_Saucer_01", "Saucer lamp", LAMP, FIFTIES, "lamp light ceiling hanging pendant saucer", None),
    ("GD_Frame_Atomic_01", "Framed print, planets", FRAME, FIFTIES, "frame print wall starburst planets", PRINTS),
    ("GD_Frame_Atomic_02", "Framed print, boomerangs", FRAME, FIFTIES, "frame print wall boomerang pattern", PRINTS),
    ("GO_Workstation_Future_01", "Computer, neon future", COMPUTER, FUTURE, "computer monitor keyboard mouse", None),
    ("GO_Chair_Future_01", "Office chair, neon future", CHAIR, FUTURE, "desk seat swivel headrest", None),
    ("GO_Desk_Future_01", "Desk, neon future", "furniture/office/desk", FUTURE, "desk table light", None),
    ("GO_Cubicle_Panel_High_Future_01", "Lit cubicle panel, high", PANEL, FUTURE, "cubicle partition modular light", PANELS),
    ("GO_Cubicle_Panel_Low_Future_01", "Lit cubicle panel, low", PANEL, FUTURE, "cubicle partition modular light", PANELS),
    ("GO_Cubicle_Panel_Glass_Future_01", "Lit cubicle panel, glass top", PANEL, FUTURE, "cubicle partition modular light glass", PANELS),
    ("GD_CeilingLamp_Bars_01", "Ceiling light, two bars", LAMP, FUTURE, "lamp light ceiling hanging bar tube", None),
    ("GD_NeonSign_Noodles_01", "Neon noodle bowl", NEON, FUTURE, "sign wall light noodles ramen food", SIGNS),
    ("GD_NeonSign_Skyline_01", "Neon skyline", NEON, FUTURE, "sign wall light city towers moon", SIGNS),
    ("GD_NeonSign_Fish_01", "Neon carp", NEON, FUTURE, "sign wall light fish koi", SIGNS),
)

BUILD_ERAS = {"office_eras": {"script": "office_eras.py", "ids": [row[0] for row in _ROWS]}}
ASSETS_ERAS = {aid: {"name": name, "type": kind, "tags": " ".join(dict.fromkeys(f"{era} {own} new".split())), "group": group}
               for aid, name, kind, era, own, group in _ROWS}

_WALNUT_FRAME = {"base": "Walnut", "parts": {"Frame": "wood_dark"},
                 "presets": {"Light oak": {"set": {"Frame": "wood_light"}}, "Black": {"set": {"Frame": "black"}}}}
PAINTS_ERAS = {"GD_Frame_Atomic_01": _WALNUT_FRAME, "GD_Frame_Atomic_02": _WALNUT_FRAME}
