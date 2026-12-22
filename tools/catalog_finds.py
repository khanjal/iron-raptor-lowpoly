"""The small finds (art/scripts/small_finds.py): gnomes, warning signs, cones, cow bells and paint tins.

Plain data like catalog.py, which merges BUILD_FINDS, ASSETS_FINDS and PAINTS_FINDS at its end.
"""

from catalog_street import PAINTS_STREET, SIGN_TYPE

GNOME, BELL, TIN = "decor/garden/gnome", "farm/tools/cowbell", "tools/workshop/paint-can"
CAP, RED, GREEN, BLACK = "cap_red", "cloth_red", "fabric_green", "black"


def _row(name, type_, tags, group=None):
    return {"name": name, "type": type_, "tags": tags, "group": group}


def _sign(name, words):
    return _row(name, SIGN_TYPE + "warning", f"new sign road traffic warning diamond {words}", "warning-sign")


ASSETS_FINDS = {
    "GD_Gnome_Lantern_01": _row("Garden gnome with a lantern", GNOME, "new garden gnome yard lawn ornament lantern", "garden-gnome"),
    "GD_Gnome_Shovel_01": _row("Garden gnome with a shovel", GNOME, "new garden gnome yard lawn ornament shovel", "garden-gnome"),
    "GD_Gnome_Fishing_01": _row("Garden gnome fishing", GNOME, "new garden gnome yard lawn ornament fishing toadstool", "garden-gnome"),
    "GR_Sign_StopAhead_01": _sign("Stop ahead sign", "stop ahead"),
    "GR_Sign_SignalAhead_01": _sign("Signal ahead sign", "light signal ahead"),
    "GR_Sign_TwoWay_01": _sign("Two-way traffic sign", "two way arrows"),
    "GR_Sign_Merge_01": _sign("Merging traffic sign", "merge lane highway"),
    "GR_Sign_RoadWork_01": _sign("Road work sign", "works construction worker orange"),
    "GR_TrafficCone_02": _row("Traffic cone, 28 inch", "street/barriers/cone", "new cone traffic road works safety", "traffic-cone"),
    "GR_TrafficCone_03": _row("Traffic cone, 18 inch", "street/barriers/cone", "new cone traffic road works safety small", "traffic-cone"),
    "FM_CowBell_01": _row("Steel cow bell", BELL, "new cow bell cattle farm ranch steel clapper", "cow-bell"),
    "FM_CowBell_02": _row("Brass cow bell on a strap", BELL, "new cow bell cattle farm brass leather clapper", "cow-bell"),
    "GT_PaintCan_02": _row("Paint tin, quart", TIN, "new paint can quart metal garage shed", "paint-tin"),
    "GT_PaintCan_03": _row("Paint pail, five gallon", TIN, "new paint pail bucket five gallon garage", "paint-tin"),
    "GT_PaintCan_04": _row("Open paint tin with brush", TIN, "new paint can open brush lid garage shed", "paint-tin"),
}
BUILD_FINDS = {"small_finds": {"script": "small_finds.py", "ids": list(ASSETS_FINDS)}}


def _paint(base, parts, presets):
    return {"base": base, "parts": parts, "presets": {name: {"set": swatches} for name, swatches in presets.items()}}


def _gnome(coat_name, coat, hat):
    others = {"Blue coat, red hat": ("fabric_blue", CAP), "Green coat, red hat": (GREEN, CAP), "Red coat, green hat": (RED, GREEN),
              "Brown coat, blue hat": ("fabric_brown", "truck_blue")}
    presets = {name: {"Coat": c, "Hat": h} for name, (c, h) in others.items() if (c, h) != (coat, hat)}
    return _paint(f"{coat_name} coat", {"Coat": coat, "Hat": hat}, presets)


def _bodied(base, part, swatch, choices):
    return _paint(base, {part: swatch}, {name: {part: colour} for name, colour in choices})


_CONE = PAINTS_STREET["GR_TrafficCone_01"]
_TIN = _bodied("Blue", "Label stripes", "truck_blue", (("Red", RED), ("Green", "tractor_green"), ("Yellow", "paint_yellow"),
                                               ("Black", BLACK)))

PAINTS_FINDS = {
    "GD_Gnome_Lantern_01": _gnome("Blue", "fabric_blue", CAP),
    "GD_Gnome_Shovel_01": _gnome("Green", GREEN, CAP),
    "GD_Gnome_Fishing_01": _gnome("Red", RED, "fabric_mustard"),
    **{aid: PAINTS_STREET["GR_Sign_Curve_01"] for aid in ASSETS_FINDS if aid.startswith("GR_Sign_")},
    "GR_TrafficCone_02": _CONE,
    "GR_TrafficCone_03": _CONE,
    "FM_CowBell_01": _bodied("Rusty", "Bell", "rust_dark", (("Black", BLACK), ("Galvanized", "metal_galv"), ("Red", "barn_red"))),
    "FM_CowBell_02": _bodied("Brown strap", "Strap", "leather_brown", (("Black strap", BLACK), ("Red strap", RED))),
    "GT_PaintCan_02": _TIN,
    "GT_PaintCan_03": _TIN,
    "GT_PaintCan_04": _TIN,
}
