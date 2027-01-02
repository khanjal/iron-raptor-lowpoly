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
from decor_shapes import blob, block, paint, post, prism, side_prism, slab, tube, turned  # noqa: E402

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
    """A flat monitor showing a window with a title bar, a keyboard with rows of keys and a mouse."""
    p = Prop("GO_Workstation_01")
    block(p, "black", (0, 0.090), (0.240, 0.190), 0.060, 0.0, 0.018)
    side_prism(p, "black", [(0.110, 0.014), (0.095, 0.200), (0.130, 0.200), (0.152, 0.014)], 0.032, 0.006)
    slab(p, "black", (0, 0.340), (0.560, 0.340), 0.016, 0.074, 0.112, 0.006, steps=1)
    slab(p, "black", (0, 0.335), (0.300, 0.200), 0.040, 0.106, 0.140, 0.012, steps=1)
    prism(p, "screen", turned(0, 0.345, 0.520, 0.296), 0.069, 0.078)
    lines = [turned(-0.070, 0.420, 0.280, 0.026)] + [turned(-0.150 + wide / 2, 0.370 - 0.040 * k, wide, 0.012) for k, wide in enumerate((0.200, 0.240, 0.160))]
    paint(p, "screen", [("office_grey", line) for line in lines], where=lambda c: abs(c.y - 0.069) < 0.0002)      # the window on the screen
    paint(p, "black", [("glow_green", turned(0.250, 0.182, 0.016, 0.008))], where=lambda c: abs(c.y - 0.074) < 0.0002)     # the power light
    side_prism(p, "office_grey", [(-0.270, 0.0), (-0.270, 0.012), (-0.130, 0.022), (-0.130, 0.0)], 0.220, 0.006, cx=-0.050)
    for r in range(4):
        for c in range(11):
            y = -0.250 + 0.031 * r
            p.box("metal_dark", (-0.238 + 0.0376 * c, y, 0.0162 + 0.071 * (y + 0.250)), (0.029, 0.023, 0.006), rot=(4.1, 0, 0))
    blob(p, "office_grey", (0.315, -0.190, 0.019), (0.035, 0.056, 0.019), n=10, rings=2)
    p.box("black", (0.315, -0.155, 0.0325), (0.008, 0.028, 0.006))      # the wheel is at the far end, away from the user (-Y)
    return p


@piece("desktop", "Phone")
def phone():
    """An office telephone: handset down the left, a tilted screen, a keypad and a column of lit line keys."""
    p = Prop("GO_Phone_01")
    side_prism(p, "office_dark", [(-0.110, 0.0), (-0.110, 0.028), (0.104, 0.082), (0.110, 0.0)], 0.118, 0.010)
    for r in range(4):
        for c in range(3):
            y = -0.080 + 0.028 * r
            p.box("office_grey", (-0.012 + 0.030 * c, y, 0.0375 + 0.252 * (y + 0.080)), (0.021, 0.019, 0.007), rot=(14, 0, 0))
    side_prism(p, "office_grey", [(0.030, 0.050), (0.052, 0.148), (0.066, 0.146), (0.052, 0.050)], 0.062, 0.004, cx=0.034)
    side_prism(p, "screen", [(0.0385, 0.094), (0.0475, 0.136), (0.0520, 0.135), (0.0430, 0.093)], 0.050, 0.001, cx=0.034)
    for k in range(3):
        y = -0.070 + 0.032 * k
        p.box("glow_green", (0.096, y, 0.0395 + 0.252 * (y + 0.080)), (0.018, 0.012, 0.007), rot=(14, 0, 0))
    for y in (-0.072, 0.070):
        p.box("office_dark", (-0.076, y, 0.066), (0.048, 0.036, 0.030))
    post(p, "black", (-0.076, -0.076, 0.078), (-0.076, -0.076, 0.108), 0.029, 0.023, n=10)
    post(p, "black", (-0.076, 0.072, 0.078), (-0.076, 0.072, 0.108), 0.029, 0.023, n=10)
    tube(p, "black", [(-0.076, -0.076, 0.102), (-0.076, -0.040, 0.122), (-0.076, 0.036, 0.122), (-0.076, 0.072, 0.102)], 0.013, n=6)
    way = ((-0.082, -0.099, 0.096), (-0.132, -0.088, 0.052), (-0.115, -0.050, 0.018))     # the coiled cord: handset, clear of the edge, side of the base
    coil = [way[0]]
    for a, b in zip(way, way[1:]):
        coil += [tuple(x + (y - x) * k / 6 + (0.005 if i == 2 and k % 2 else 0.0) for i, (x, y) in enumerate(zip(a, b))) for k in range(1, 7)]
    tube(p, "black", coil, 0.004, n=4)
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
