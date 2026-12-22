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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import furniture_office
import furniture_shapes
import props_lib
import appliance_kit
import appliance_service
for _m in (common, props_lib, furniture_shapes, furniture_office, appliance_kit, appliance_service):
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
for _group, _name, _fn in (("equipment", "Copier", appliance_service.copier), ("equipment", "Printer_Desktop", appliance_service.printer_desktop),
                           ("equipment", "WaterCooler", appliance_service.water_cooler), ("storage", "Shredder", appliance_service.shredder)):
    piece(_group, _name)(_fn)

# ===== Storage ==================================================================================================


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
