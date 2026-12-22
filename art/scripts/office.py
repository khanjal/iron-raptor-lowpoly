"""Office furniture and equipment: desks, a chair, a modular cubicle kit (panels, worksurface, overhead bin, an assembled pod), a copier, a desktop printer,
a water cooler, a filing cabinet, a whiteboard, a shredder and the small things on a desk. Flat faceted models, real size.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/office.py", run_name="__main__")
Optional global OFFICE_LIST (names or group names: desks, seating, cubicle, equipment, storage, desktop). Exports Assets/Art/Global/Office/<Group>/GO_<Name>_01.fbx
and adds the moving parts to art/data/interactions.json.

Origin on the floor at the middle of the base, the front is -Y. The cubicle kit is on a 1.5 m module: a panel is 1.5 m long and 0.06 m thick, centred on its
origin and lying along X; turn it 90 degrees for a side wall. The overhead bin is the one wall piece: its origin is the middle of its back face (it hangs on
the face of a panel, its bottom 0.2 m below the origin). Drawers, trays and lids are separate parts that move (see interactive.py for the conventions).
"""

import importlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import furniture_office
import furniture_shapes
import props_lib
for _m in (common, props_lib, furniture_shapes, furniture_office):
    importlib.reload(_m)
Prop = props_lib.Prop
stack_fronts, front_rail = props_lib.stack_fronts, props_lib.front_rail
SINK = props_lib.SINK
rod, lathe, ball = props_lib.rod, props_lib.lathe, props_lib.ball

PIECES = {}


def piece(group, name):
    def deco(fn):
        PIECES[name] = (fn, group)
        return fn
    return deco


# ===== Helpers ==================================================================================================
def shell(p, col, cx, w, d, z0, h, yf, t=0.02, inner=None):
    """An open-fronted carcass whose front face is at y = yf and which runs back d metres: two sides, a back, a top and a bottom."""
    inner = inner or col
    for s in (-1, 1):
        p.box(col, (cx + s * (w - t) / 2, yf + d / 2, z0 + h / 2), (t, d, h))
    p.box(inner, (cx, yf + d - t / 2, z0 + h / 2), (w - 2 * t, t, h - 2 * t))         # the back, between the top and the bottom
    p.box(col, (cx, yf + d / 2, z0 + h - t / 2), (w, d, t))
    p.box(inner, (cx, yf + d / 2, z0 + t / 2), (w - 2 * t, d, t))


def drawer(p, role, col, inner, cx, zc, w, h, d, yf, travel, handle="metal_galv", thick=0.02):
    """A drawer flush with a body front at y = yf, running back d metres; slides out towards -Y by `travel`."""
    depth = d - 0.05
    with p.part(role, pivot=(cx, yf, zc), kind="slide", axis="y", limit=-travel, rest=0.0):
        p.box(col, (cx, yf - thick / 2, zc), (w, thick, h))
        tw, th = w - 0.06, h * 0.72
        zf = zc - h / 2 + 0.02
        p.box(inner, (cx, yf + depth / 2, zf), (tw, depth, 0.015))
        for s in (-1, 1):
            p.box(inner, (cx + s * (tw - 0.015) / 2, yf + depth / 2, zf + th / 2), (0.015, depth, th))
        p.box(inner, (cx, yf + depth - 0.0075, zf + th / 2), (tw, 0.015, th))
        if handle:
            p.box(handle, (cx, yf - thick - 0.012, zc + h * 0.18), (min(0.14, w * 0.3), 0.025, 0.02))


def hinged(p, role, side, col, x0, x1, z0, z1, yf, thick=0.02, limit=105, handle="metal_galv"):
    """A door in front of an opening x0..x1, z0..z1 on a body whose front is at y = yf: side right or left (turns about Z), top (a flap that lifts out)."""
    yc = yf - thick / 2
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if side == "right":
        pivot, axis, lim = (x1, yc, cz), "z", limit
    elif side == "left":
        pivot, axis, lim = (x0, yc, cz), "z", -limit
    else:
        pivot, axis, lim = (cx, yc, z1), "x", -limit
    with p.part(role, pivot=pivot, kind="hinge", axis=axis, limit=lim, rest=0.0):
        p.box(col, (cx, yc, cz), (x1 - x0, thick, z1 - z0))
        if handle:
            if side == "top":
                p.box(handle, (cx, yf - thick - 0.012, z0 + 0.04), (min(0.3, (x1 - x0) * 0.4), 0.025, 0.02))
            else:
                hx = (x0 + 0.05) if side == "right" else (x1 - 0.05)
                p.box(handle, (hx, yf - thick - 0.012, cz), (0.02, 0.025, min(0.2, (z1 - z0) * 0.4)))


# ===== Desks ====================================================================================================
# ===== Seating ==================================================================================================
# ===== Cubicle kit (1.5 m module) ================================================================================
# ===== Equipment ================================================================================================
@piece("equipment", "Copier")
def copier():
    """A floor-standing office copier: three paper trays that slide out, a lid over the glass that lifts, a control panel and a side output tray."""
    p = Prop("GO_Copier_01")
    w, d = 0.65, 0.7
    yf = -d / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.cyl("rubber", (sx * 0.27, sy * 0.3, 0.02), 0.03, 0.04, n=6)
    t, z0, ch = 0.02, 0.04, 0.68
    shell(p, "enamel_white", 0, w, d, z0, ch, yf, t=t, inner="office_grey")
    shelves = (0.255, 0.475)
    for z in shelves:
        p.box("enamel_white", (0, yf + d / 2 - 0.02, z), (w - 2 * t, d, t))                  # flush with the tray fronts (no groove), back to the back wall
    edges = [z0 + t] + [e for z in shelves for e in (z - t / 2, z + t / 2)] + [z0 + ch - t]
    for k in range(3):
        lo, hi = edges[2 * k], edges[2 * k + 1]
        drawer(p, f"Tray{k + 1}", "office_grey", "office_dark", 0, (lo + hi) / 2, w - 2 * t, hi - lo, d, yf, 0.35, handle="black")
    p.box("office_grey", (0, 0, 0.82), (w, d, 0.2))
    p.box("office_dark", (0, yf - 0.002, 0.74), (w, 0.004, 0.025))
    p.box("glass", (0, 0.0, 0.9205), (0.6, 0.5, 0.004))
    y_back, z_top = d / 2, 0.92
    with p.part("Lid", pivot=(0, y_back, z_top), kind="hinge", axis="x", limit=-80, rest=0.0):
        p.box("enamel_white", (0, y_back - 0.31, z_top + 0.03), (w, 0.62, 0.06))
        p.box("office_dark", (0, y_back - 0.31, z_top + 0.062), (w - 0.1, 0.5, 0.004))
    panel, tilt, panel_h = (0.16, -0.32, 0.95), 15, 0.04
    p.box("office_dark", panel, (0.3, 0.1, panel_h), rot=(tilt, 0, 0))

    def on_panel(x, ly, lz):
        """A point x across, ly along and lz above the middle of the tilted control panel."""
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        return (x, panel[1] + ly * c - lz * s, panel[2] + ly * s + lz * c)
    screen_z = panel_h / 2 + 0.002 - SINK / 4                                                  # the screen's middle: it sinks 0.5 mm into the panel
    p.box("screen", on_panel(0.1, 0.001, screen_z), (0.14, 0.06, 0.004), rot=(tilt, 0, 0))
    p.box("glow_cyan", on_panel(0.1, 0.002, screen_z + 0.002 + 0.001 - SINK / 4), (0.11, 0.04, 0.002), rot=(tilt, 0, 0))
    p.box("glow_green", (0.22, -0.31, 0.973), (0.03, 0.025, 0.006), rot=(15, 0, 0))
    p.box("cloth_red", (0.255, -0.31, 0.973), (0.03, 0.025, 0.006), rot=(15, 0, 0))
    p.box("office_grey", (-0.43, 0.0, 0.76), (0.22, 0.36, 0.012))
    p.box("office_grey", (-0.535, 0.0, 0.775), (0.012, 0.36, 0.03))
    p.box("paper", (-0.43, 0.0, 0.7685), (0.2, 0.28, 0.003))
    return p


@piece("equipment", "Printer_Desktop")
def printer_desktop():
    """A desktop laser printer: a paper tray that slides out of the bottom, a top cover that lifts, an output ramp with a sheet, a small display."""
    p = Prop("GO_Printer_Desktop_01")
    w, d = 0.42, 0.38
    yf = -d / 2
    shell(p, "office_dark", 0, w, d, 0.0, 0.22, yf, t=0.015, inner="black")
    drawer(p, "Tray", "office_grey", "office_grey", 0, 0.045, w - 0.03, 0.07, d, yf, 0.14, handle=None)
    p.box("office_dark", (0, yf - 0.002, 0.15), (w, 0.004, 0.14))                        # the front panel, from the tray up to the cover: no open strip
    p.box("black", (0, yf - 0.004, 0.19), (0.3, 0.005, 0.01))
    y_back, z_top = d / 2, 0.22
    with p.part("Cover", pivot=(0, y_back, z_top), kind="hinge", axis="x", limit=-70, rest=0.0):
        p.box("office_grey", (0, y_back - 0.17, z_top + 0.015), (w, 0.34, 0.03))
    p.box("black", (0.0, 0.06, 0.252), (0.3, 0.22, 0.004))                                # the output ramp, on top of the cover
    p.box("paper", (0.0, 0.04, 0.2715), (0.21, 0.28, 0.004), rot=(8, 0, 0))               # a sheet on the output ramp, its low end on the cover, its far end short of the back
    p.box("screen", (0.12, yf - 0.006, 0.16), (0.1, 0.006, 0.05))
    p.box("glow_cyan", (0.12, yf - 0.0095, 0.16), (0.08, 0.002, 0.03))
    p.box("glow_green", (0.17, yf - 0.006, 0.2), (0.012, 0.006, 0.012))
    return p


@piece("equipment", "WaterCooler")
def water_cooler():
    """A bottled-water cooler: cabinet with a hinged door, hot and cold taps over a drip tray, and a clear jug of water on top."""
    p = Prop("GO_WaterCooler_01")
    w, d, h = 0.32, 0.34, 0.95
    yf = -d / 2
    shell(p, "enamel_white", 0, w, d, 0.02, h - 0.02, yf, inner="office_grey")
    p.box("office_dark", (0, 0, 0.01), (w - 0.02, d - 0.02, 0.02))
    p.box("office_dark", (0, yf + d / 2, h + 0.01), (w + 0.01, d + 0.01, 0.02))
    t, z0, door_top = 0.02, 0.02, 0.58
    hinged(p, "Door", "right", "office_grey", -w / 2 + t, w / 2 - t, z0 + t, door_top, yf, thick=0.02, limit=105, handle="metal_galv")
    panel_lo, panel_hi = door_top, h - t                                                 # the front from the door up to the top
    p.box("office_dark", (0, yf - 0.006, (panel_lo + panel_hi) / 2), (w, 0.012, panel_hi - panel_lo))
    p.box("cloth_red", (-0.06, yf - 0.03, 0.83), (0.04, 0.05, 0.04))
    p.box("label_blue", (0.06, yf - 0.03, 0.83), (0.04, 0.05, 0.04))
    tray_y = yf - 0.012 - 0.044 + SINK                                                   # the drip tray, its back end in the front panel
    p.box("metal_galv", (0, tray_y, 0.7), (0.24, 0.088, 0.02))
    p.box("black", (0, tray_y, 0.712), (0.2, 0.07, 0.004))
    p.box("glow_cyan", (0.1, yf - 0.012, 0.88), (0.012, 0.004, 0.012))
    p.box("glow_red", (-0.1, yf - 0.012, 0.88), (0.012, 0.004, 0.012))
    lathe(p, "clear_glass", [(0.0, 0.04), (0.04, 0.04), (0.12, 0.12), (0.22, 0.15), (0.5, 0.15), (0.52, 0.1)], n=10, z0=h + 0.02)   # the jug
    lathe(p, "clear_water", [(0.0, 0.03), (0.04, 0.03), (0.12, 0.108), (0.22, 0.138), (0.34, 0.138)], n=10, z0=h + 0.02)             # the water in it, filled to 0.34
    lathe(p, "label_white", [(0.25, 0.151), (0.41, 0.151)], n=10, z0=h + 0.02, cap=False)
    return p


# ===== Storage ==================================================================================================
@piece("storage", "Shredder")
def shredder():
    """A paper shredder: a head with a feed slot on a bin whose front drawer slides out."""
    p = Prop("GO_Shredder_01")
    w, d = 0.38, 0.26
    yf = -d / 2
    shell(p, "black", 0, w, d, 0.0, 0.5, yf, inner="office_dark")
    drawer(p, "Bin", "black", "office_dark", 0, 0.25, w - 0.04, 0.46, d, yf, 0.2, handle="office_grey")
    p.box("office_dark", (0, 0, 0.55), (0.4, 0.28, 0.1))
    p.box("black", (0, 0.0, 0.6015), (0.3, 0.02, 0.004))
    p.box("paper", (0.0, 0.0, 0.64), (0.21, 0.004, 0.14), rot=(0, 0, 0))                                          # a sheet going into the feed slot
    p.box("glass", (0, -0.141, 0.54), (0.2, 0.004, 0.03))
    p.box("glow_green", (0.14, -0.141, 0.58), (0.016, 0.004, 0.016))
    return p


# ===== Desktop ==================================================================================================
@piece("desktop", "Workstation")
def workstation():
    """A flat monitor on a stand, a keyboard and a mouse."""
    p = Prop("GO_Workstation_01")
    p.cyl("office_dark", (0, 0.1, 0.01), 0.1, 0.02, n=8)
    p.box("office_dark", (0, 0.1, 0.12), (0.05, 0.03, 0.2))
    p.box("black", (0, 0.1, 0.34), (0.56, 0.04, 0.34))
    p.box("screen", (0, 0.078, 0.34), (0.52, 0.004, 0.3))
    p.box("glow_cyan", (-0.17, 0.0755, 0.38), (0.12, 0.002, 0.02))
    p.box("office_grey", (0, -0.2, 0.012), (0.44, 0.14, 0.024), taper=0.97)
    for k in range(3):
        p.box("office_dark", (0, -0.2 + (k - 1) * 0.04, 0.0245), (0.4, 0.028, 0.002))
    p.box("office_grey", (0.32, -0.2, 0.014), (0.06, 0.1, 0.028), taper=0.9)
    return p


@piece("desktop", "Phone")
def phone():
    """A desk telephone with its handset on the cradle and a keypad."""
    p = Prop("GO_Phone_01")
    p.box("office_dark", (0, 0, 0.025), (0.2, 0.22, 0.05), taper=0.92)
    p.box("black", (0, -0.05, 0.052), (0.12, 0.1, 0.004), rot=(-12, 0, 0))
    for r in range(3):
        p.box("office_grey", (0, -0.075 + r * 0.03, 0.056), (0.1, 0.014, 0.004), rot=(-12, 0, 0))
    for s in (-1, 1):
        p.box("office_dark", (s * 0.075, 0.07, 0.075), (0.03, 0.05, 0.05))             # the cradle's two posts
        p.box("black", (s * 0.095, 0.07, 0.125), (0.05, 0.075, 0.05))                   # earpiece and mouthpiece
    p.box("black", (0, 0.07, 0.145), (0.2, 0.05, 0.03))                                 # the handset
    p.box("glow_green", (0.075, -0.09, 0.052), (0.01, 0.01, 0.004))
    return p


# the office furniture is drawn in furniture_office.py; the equipment stays here
for _group, _name, _id, _fn in furniture_office.OFFICE_PIECES:
    PIECES[_name] = (furniture_shapes.maker(_id, _fn), _group)


def run():
    names = globals().get("OFFICE_LIST")
    chosen = [k for k, (fn, g) in PIECES.items() if not names or k in names or g in names]
    x, row, y = 0.0, None, 0.0
    for key in chosen:
        fn, group = PIECES[key]
        if group != row:
            row, x, y = group, 0.0, y + 4.0 if row is not None else 0.0
        prop = fn()
        obj, coll = prop.finish()
        common.export_fbx(coll, f"Assets/Art/Global/Office/{group.title()}/{prop.name}.fbx")
        obj.location = (x, y, 0)
        x += max(0.4, obj.dimensions.x + 0.4)
    props_lib.write_interactions()
    print("office done", len(chosen))


if __name__ == "__main__":
    run()
