"""Appliances and storage the player can open (asset list GH-, GT-): fridges, ovens, wardrobes, drawers, lockers, lids...

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/interactive.py", run_name="__main__")
Optional globals: INTERACTIVE_LIST (piece names or group names), STYLE_LIST (default Classic, Modern, Retro, Damaged).
Exports Assets/Art/Global/Interactive/<Style>/GI_<Name>[_<Style>]_01.fbx and writes art/data/interactions.json.

What "interactive" means in the model
  * Every door, drawer and lid is a separate child object whose ORIGIN IS ITS PIVOT, named for its role (Door, DoorL, Drawer1, Lid...).
    Unity opens it by rotating (hinge) or moving (slide) that transform about its own origin; nothing needs to be re-pivoted.
  * `art/data/interactions.json` lists each part's kind, axis and limit so a generic script can drive any prop: hinge limits are
    degrees to open (the sign is the direction), slide limits metres (negative is out towards the front).
  * Slot_<name> empties mark where loose items go (a shelf, a rail, a drawer bottom): the spawn position is the surface the item's
    base sits on, the size is the room above it. A slot with a `part` (Drawer1) rides on that part: parent the spawned items to it.
  * The shipped pose is shut, except Damaged, where parts hang ajar by different amounts (doors off true, a drawer left out).
    Styles are the colour themes of home_styles.py, except where a piece has a @variant here: a style with its own design (the Modern and Retro
    fridges). Everything faces -Y (the front); wall pieces have the origin at the centre.
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import furniture_shapes
import furniture_storage
import props_lib
import household
import decor
import home_styles
import appliance_kit
import appliance_kitchen
import appliance_service
import appliance_outdoor
import shapes
import yard_props
for _m in (common, props_lib, furniture_shapes, furniture_storage, household, decor, home_styles, shapes, yard_props,
           appliance_kit, appliance_kitchen, appliance_service, appliance_outdoor):
    importlib.reload(_m)
Prop = props_lib.Prop
stack_fronts, front_rail = props_lib.stack_fronts, props_lib.front_rail
lathe = props_lib.lathe

ITEMS = {}
VARIANTS = {}      # (piece, style) -> builder, for a style that is a different design and not just the classic one in other colours


def variant(name, style):
    def deco(fn):
        VARIANTS[(name, style)] = fn
        return fn
    return deco


def item(group, name):
    def deco(fn):
        ITEMS[name] = (fn, group)
        return fn
    return deco


# ===== Appliances (their shapes are in appliance_*.py) ===========================================================
for _name, _fn in (("Fridge", appliance_kitchen.fridge), ("FridgeDispenser", appliance_kitchen.fridge_dispenser), ("Stove", appliance_kitchen.stove),
                   ("Microwave", appliance_kitchen.microwave), ("Toaster", appliance_kitchen.toaster), ("Counter_Kitchen", appliance_kitchen.counter_kitchen),
                   ("BreadBox", appliance_kitchen.bread_box), ("Washer", appliance_kitchen.washer), ("Dryer", appliance_kitchen.dryer)):
    item("kitchen", _name)(_fn)
for _group, _name, _fn in (("utilities", "FuseBox", appliance_service.fuse_box), ("service", "VendingMachine", appliance_service.vending_machine),
                           ("service", "Cooler", appliance_service.cooler), ("outdoor", "Dumpster", appliance_outdoor.dumpster),
                           ("outdoor", "TrashCan", appliance_outdoor.trash_can)):
    item(_group, _name)(_fn)


@variant("Fridge", "Retro")
def fridge_retro(a=0.0):
    return appliance_kitchen.fridge_retro(a)


@variant("Fridge", "Modern")
def fridge_modern(a=0.0):
    return appliance_kitchen.fridge_modern(a)


# ===== Building blocks ==========================================================================================
def shell(p, col, w, d, h, t=0.03, z0=0.0, inner=None, top=True, bottom=True, front=False):
    """An open-fronted box: two sides, back, top and bottom, w x d x h with its base at z0. The front (-Y) is left open for doors.

    front=True closes it with a wall of thickness t (col outside, a thin skin of `inner` inside), up to the rim when the top is open.
    Use it for a lidded container with no front door; damage() then never drops any of its walls, so a Damaged container is still closed."""
    walls = [(col, (-(w - t) / 2, 0, z0 + h / 2), (t, d, h)), (col, ((w - t) / 2, 0, z0 + h / 2), (t, d, h))]
    if top:
        walls.append((col, (0, 0, z0 + h - t / 2), (w - 2 * t, d, t)))
    if bottom:
        walls.append((inner or col, (0, 0, z0 + t / 2), (w - 2 * t, d, t)))
    lo = t if bottom else 0.0
    hi = t if top else 0.0
    walls.append((inner or col, (0, d / 2 - t / 2, z0 + lo + (h - lo - hi) / 2), (w - 2 * t, t, h - lo - hi)))   # back wall, up to the rim when open
    for colour, centre, size in walls:
        p.box(colour, centre, size)
        if front:
            p.keep_solid(centre, size)                              # a closed container keeps all its walls when damaged
    if front:
        skin = min(0.006, t * 0.4)                                  # the inside face is the inner colour, the rest is the outer colour
        zc, fh = z0 + lo + (h - lo - hi) / 2, h - lo - hi
        for colour, y, th in ((col, -d / 2 + (t - skin) / 2, t - skin), (inner or col, -d / 2 + t - skin / 2, skin)):
            p.box(colour, (0, y, zc), (w - 2 * t, th, fh))
            p.keep_solid((0, y, zc), (w - 2 * t, th, fh), new=True)


def shelf(p, col, w, d, z, t=0.02, inset=0.03):
    p.box(col, (0, 0, z), (w - 2 * inset, d - 0.04, t))


def _door_hinge(side, x0, x1, z0, z1, yc, limit):
    """(pivot, axis, limit) of a door that hinges on `side`."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if side == "right":
        return (x1, yc, cz), "z", limit
    if side == "left":
        return (x0, yc, cz), "z", -limit
    if side == "bottom":
        return (cx, yc, z0), "x", limit
    return (cx, yc, z1), "x", -limit


HANDLE_DEPTH = 0.035   # m: how far a door handle stands out
SINK = props_lib.SINK


def _door_handle(p, handle, side, x0, x1, z0, z1, front):
    """The handle of a door whose front face is at y = front: a vertical one by the free edge of a side-hinged door, a horizontal bar on a flap."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    w, h = x1 - x0, z1 - z0
    hy = front - HANDLE_DEPTH / 2 + SINK
    if side in ("right", "left"):
        hx = (x0 + 0.06) if side == "right" else (x1 - 0.06)
        p.box(handle, (hx, hy, cz), (0.025, HANDLE_DEPTH, min(0.3, h * 0.4)))
    else:
        hz = z1 - 0.05 if side == "bottom" else z0 + 0.05
        p.box(handle, (cx, hy, hz), (w * 0.7, HANDLE_DEPTH, 0.025))


# a door is placed by its opening and body (15 arguments, all but the first 10 with defaults); a parameter object would change every caller
def door(p, role, side, col, x0, x1, z0, z1, yf, a, thick=0.03, limit=105, handle="metal_galv", window=None, extra=None):  # NOSONAR
    """A hinged door in front of an opening spanning x0..x1, z0..z1 on a body whose front face is at y = yf.

    side: right/left (hinged on that vertical edge, turns about Z), bottom (drops down like an oven door), top (flap that lifts out)."""
    yc = yf - thick / 2
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    w, h = x1 - x0, z1 - z0
    pivot, axis, lim = _door_hinge(side, x0, x1, z0, z1, yc, limit)
    with p.part(role, pivot=pivot, kind="hinge", axis=axis, limit=lim, rest=lim * furniture_shapes.ajar(role) * a):
        p.box(col, (cx, yc, cz), (w, thick, h))
        fy = yf - thick - 0.01
        if window is not None:
            p.box("black" if window == "oven" else "metal_dark", (cx, yf - thick - 0.004, cz), (w * 0.8, 0.008, h * 0.66))
            p.box("glass", (cx, fy + 0.004, cz), (w * 0.72, 0.01, h * 0.56))
        if handle:
            _door_handle(p, handle, side, x0, x1, z0, z1, yf - thick)
        if extra is not None:
            extra()


# the options of a drawer, all but the first 11 with defaults and passed by keyword; a parameter object would change every caller
def drawer(p, role, col, inner, cx, zc, w, h, d, yf, a, travel=0.35, thick=0.025, handle="metal_galv", pull="bar"):  # NOSONAR
    """A drawer whose front sits flush with a body front at y = yf and runs back d metres; slides out towards -Y by `travel`."""
    depth = d - 0.06
    with p.part(role, pivot=(cx, yf, zc), kind="slide", axis="y", limit=-travel, rest=-travel * furniture_shapes.ajar(role) * a):
        p.box(col, (cx, yf - thick / 2, zc), (w, thick, h))
        tw, th = w - 0.08, h * 0.72
        z_floor = zc - h / 2 + 0.03
        p.box(inner, (cx, yf + depth / 2, z_floor), (tw, depth, 0.02))
        for s in (-1, 1):
            p.box(inner, (cx + s * (tw - 0.02) / 2, yf + depth / 2, z_floor + th / 2), (0.02, depth, th))
        p.box(inner, (cx, yf + depth - 0.01, z_floor + th / 2), (tw, 0.02, th))
        if handle:
            if pull == "bar":
                p.box(handle, (cx, yf - thick - 0.012, zc), (min(0.16, w * 0.3), 0.025, 0.02))
            else:
                for s in (-1, 1):
                    p.box(handle, (cx + s * w * 0.28, yf - thick - 0.012, zc), (0.03, 0.025, 0.03))
    p.slot(role, (cx, yf + depth / 2, z_floor + 0.01), (tw - 0.04, depth - 0.04, th), part=role)


def lid_back(p, role, col, cx, y_back, z_top, w, d, thick, a, limit=-110, extra=None, taper=1.0):
    """A lid hinged along the back top edge, y = y_back, resting on a body whose rim is at z_top; opens up and back."""
    with p.part(role, pivot=(cx, y_back, z_top), kind="hinge", axis="x", limit=limit, rest=limit * furniture_shapes.ajar(role) * a):
        p.box(col, (cx, y_back - d / 2, z_top + thick / 2), (w, d, thick), taper=taper)
        if extra is not None:
            extra()


# ===== Kitchen ==================================================================================================
# ===== Bedroom and storage ======================================================================================
@item("storage", "FilingCabinet")
def filing_cabinet(a=0.0):
    p = Prop("GI_FilingCabinet_01")
    w, d, h = 0.45, 0.6, 1.3
    yf = -d / 2
    shell(p, "metal_dark", w, d, h, inner="fabric_grey", top=False)
    p.box("metal_dark", (0, 0, 1.32), (w + 0.02, d + 0.02, 0.03))
    for z in (0.43, 0.86):
        p.box("metal_dark", (0, 0, z), (w - 0.06, d, 0.02))
    for k, zc in enumerate((0.22, 0.65, 1.08)):
        drawer(p, f"Drawer{k + 1}", "metal_galv", "fabric_grey", 0, zc, w - 0.06, 0.4, d, yf, a, travel=0.5, handle="black")
    p.slot("Top", (0, 0, 1.335), (0.4, 0.5, 0.3))
    return p


# ===== Utilities and service ====================================================================================
@item("outdoor", "Mailbox")
def mailbox(a=0.0):
    return yard_props.mailbox(72.0 * a)


# ===== Build all, in every style ===============================================================================
# the furniture that opens is drawn in furniture_storage.py; the ruined wardrobe has its own wreck of a shape
for _name, _id, _fn in furniture_storage.INTERACTIVE:
    ITEMS[_name] = (furniture_shapes.maker(_id, _fn), "storage")
VARIANTS[("Wardrobe", "Damaged")] = furniture_shapes.maker("GI_Wardrobe_01", furniture_storage.wardrobe_damaged)

STYLES = ("Classic", "Modern", "Retro", "Damaged")


def _name(prop, style):
    if style != "Classic" and prop.name.endswith("_01") and f"_{style}_" not in prop.name:
        prop.name = prop.name[:-3] + f"_{style}_01"
    return prop


def _build_style(key, fn, style):
    """Build one prop in one style (Damaged gets its wear), export it as FBX and return its object."""
    props_lib.THEME = {} if style == "Classic" else home_styles.THEMES[style]
    try:
        prop = VARIANTS.get((key, style), fn)(a=1.0 if style == "Damaged" else 0.0)
    finally:
        props_lib.THEME = {}
    prop = _name(prop, style)
    if style == "Damaged":
        seed = sum(ord(c) * (i + 1) for i, c in enumerate(key)) % 1000
        prop.damage(seed=seed, drop=0.25, tilt=0.0, grime=2)
        prop.post = None                      # parts are parented after the body, so the body must not move
    obj, coll = prop.finish()
    common.export_fbx(coll, f"Assets/Art/Global/Interactive/{style}/{prop.name}.fbx")
    return obj


def run():
    names = globals().get("INTERACTIVE_LIST")
    styles = globals().get("STYLE_LIST") or STYLES
    count, y = 0, 0.0
    props_lib.INTERACTIONS.clear()
    for key, (fn, group) in ITEMS.items():
        if names and key not in names and group not in names:
            continue
        x = 0.0
        for style in styles:
            obj = _build_style(key, fn, style)
            obj.location = (x, y, 0)
            x += max(1.4, obj.dimensions.x + 0.5)
            count += 1
        y += 2.6
    out = props_lib.write_interactions()
    print("interactive done", count, "props written to", out.name)


if __name__ == "__main__":
    run()
