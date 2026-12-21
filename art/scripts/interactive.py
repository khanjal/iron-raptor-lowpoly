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
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import household
import decor
import home_styles
import appliance_kit
import appliance_kitchen
for _m in (common, props_lib, household, decor, home_styles, appliance_kit, appliance_kitchen):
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
variant("Fridge", "Retro")(appliance_kitchen.fridge_retro)
variant("Fridge", "Modern")(appliance_kitchen.fridge_modern)


# ===== Building blocks ==========================================================================================
def _ajar(role):
    """How far open a part hangs in the Damaged pose, as a fraction of its limit: different for every part, the same every run."""
    return 0.35 + 0.15 * (sum(ord(c) for c in role) % 4)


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
    with p.part(role, pivot=pivot, kind="hinge", axis=axis, limit=lim, rest=lim * _ajar(role) * a):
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
    with p.part(role, pivot=(cx, yf, zc), kind="slide", axis="y", limit=-travel, rest=-travel * _ajar(role) * a):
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
    with p.part(role, pivot=(cx, y_back, z_top), kind="hinge", axis="x", limit=limit, rest=limit * _ajar(role) * a):
        p.box(col, (cx, y_back - d / 2, z_top + thick / 2), (w, d, thick), taper=taper)
        if extra is not None:
            extra()


# ===== Kitchen ==================================================================================================
# ===== Bedroom and storage ======================================================================================
@item("storage", "Wardrobe")
def wardrobe(a=0.0):
    p = Prop("GI_Wardrobe_01")
    w, d, h = 1.0, 0.55, 1.9
    yf = -d / 2
    shell(p, "wood_dark", w, d, h, inner="wood_light")
    shelf(p, "wood_light", w, d, 0.5)
    p.cyl("metal_galv", (0, 0.0, 1.72), 0.015, w - 2 * 0.03 + 2 * SINK, n=5, axis="x")      # the hanging rail, side wall to side wall
    door(p, "DoorL", "left", "wood_light", -0.5, 0.0, 0.03, 1.88, yf, a, thick=0.025, limit=110)
    door(p, "DoorR", "right", "wood_light", 0.0, 0.5, 0.03, 1.88, yf, a, thick=0.025, limit=110)
    p.slot("Rail", (0, 0, 0.98), (0.9, 0.4, 0.74))                      # hung clothes: base 0.74 m below the rail
    p.slot("Shelf", (0, 0, 0.51), (0.9, 0.45, 0.45))
    p.slot("Floor", (0, 0, 0.06), (0.9, 0.45, 0.42))
    return p


@item("storage", "Dresser")
def dresser(a=0.0):
    p = Prop("GI_Dresser_01")
    w, d, h = 1.2, 0.5, 0.88
    yf = -d / 2
    t, div = 0.03, 0.02
    shell(p, "wood_dark", w, d, h, t=t, inner="wood_light", top=False)
    dividers = (0.31, 0.59)
    for z in dividers:
        p.box("wood_dark", (0, -t / 2, z), (w - 2 * t, d - t, div))                        # front to the back wall: the rails between the drawers
    p.box("wood_light", (0, 0, h + 0.02), (w + 0.04, d + 0.04, 0.04))
    edges = [t] + [e for z in dividers for e in (z - div / 2, z + div / 2)] + [h]
    for k in range(3):
        lo, hi = edges[2 * k], edges[2 * k + 1]
        drawer(p, f"Drawer{k + 1}", "wood_light", "wood_dark", 0, (lo + hi) / 2, w - 2 * t, hi - lo, d, yf, a, travel=0.38, pull="knob")
    p.slot("Top", (0, 0, 0.92), (1.1, 0.4, 0.4))
    return p


@item("storage", "Nightstand")
def nightstand(a=0.0):
    p = Prop("GI_Nightstand_01")
    w, d, h = 0.45, 0.4, 0.56
    yf = -d / 2
    t, top_t, div_z, div = 0.03, 0.03, 0.3, 0.02
    shell(p, "wood_light", w, d, h, t=t, inner="wood_dark", top=False)
    p.box("wood_light", (0, 0, h + top_t / 2), (w + 0.03, d + 0.03, top_t))             # the top, on the carcass
    p.box("wood_light", (0, -t / 2, div_z), (w - 2 * t, d - t, div))                       # the divider, front to the back wall
    lo, hi = div_z + div / 2, h
    front_w = 0.42                                                                       # the drawer and the door both lie over the sides' front edges
    drawer(p, "Drawer1", "wood_dark", "wood_light", 0, (lo + hi) / 2, front_w, hi - lo, d, yf, a, travel=0.3, pull="knob")
    door(p, "Door", "right", "wood_dark", -front_w / 2, front_w / 2, t, div_z - div / 2, yf, a, thick=0.02, limit=100)
    p.slot("Shelf", (0, 0, 0.04), (0.36, 0.3, 0.25))
    p.slot("Top", (0, 0, h + top_t), (0.4, 0.35, 0.3))
    return p


@item("storage", "Cabinet")
def cabinet(a=0.0):
    p = Prop("GI_Cabinet_01")
    w, d, h = 0.8, 0.38, 1.2
    yf = -d / 2
    shell(p, "wood_light", w, d, h, inner="paint_white")
    split = 0.6                                                          # the shelf: the upper and lower doors meet in front of it
    shelf(p, "wood_light", w, d, split)
    door(p, "DoorUL", "left", "wood_light", -0.4, 0.0, split, 1.17, yf, a, thick=0.025, limit=105, window="glass")
    door(p, "DoorUR", "right", "wood_light", 0.0, 0.4, split, 1.17, yf, a, thick=0.025, limit=105, window="glass")
    door(p, "DoorLL", "left", "wood_dark", -0.4, 0.0, 0.03, split, yf, a, thick=0.025, limit=105)
    door(p, "DoorLR", "right", "wood_dark", 0.0, 0.4, 0.03, split, yf, a, thick=0.025, limit=105)
    p.slot("ShelfUpper", (0, 0, 0.61), (0.7, 0.3, 0.5))
    p.slot("ShelfLower", (0, 0, 0.03), (0.7, 0.3, 0.55))
    p.slot("Top", (0, 0, 1.2), (0.7, 0.3, 0.3))
    return p


@item("storage", "Locker")
def locker(a=0.0):
    p = Prop("GI_Locker_01")
    w, d, h = 0.4, 0.5, 1.8
    yf = -d / 2
    shell(p, "tractor_green", w, d, h, inner="metal_dark")
    shelf(p, "metal_galv", w, d, 1.4)
    p.cyl("metal_galv", (0, 0, 1.3), 0.012, w - 0.06, n=5, axis="x")
    door(p, "Door", "right", "tractor_green", -w / 2 + 0.01, w / 2, 0.02, 1.78, yf, a, thick=0.025, limit=110,
         extra=lambda: [p.box("metal_dark", (0, yf - 0.03, z), (0.3, 0.012, 0.16)) for z in (1.45, 0.4)])
    p.slot("Shelf", (0, 0, 1.41), (0.32, 0.4, 0.35))
    p.slot("Floor", (0, 0, 0.03), (0.32, 0.4, 1.25))
    return p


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


@item("storage", "Safe")
def safe(a=0.0):
    p = Prop("GI_Safe_01")
    w, d, h = 0.5, 0.5, 0.6
    yf = -d / 2
    shell(p, "metal_dark", w, d, h, t=0.06, inner="fabric_grey")
    door(p, "Door", "right", "metal_galv", -0.22, 0.25, 0.04, h - 0.04, yf, a, thick=0.05, limit=110, handle=None,
         extra=lambda: (p.cyl("black", (0.0, yf - 0.065, 0.3), 0.08, 0.03, n=8, axis="y"),
                        p.box("metal_dark", (-0.14, yf - 0.05 - 0.015 + SINK, 0.3), (0.03, 0.03, 0.2))))   # the handle bar, on the door's face
    p.slot("Inside", (0, 0, 0.065), (0.34, 0.34, 0.35))
    return p


@item("storage", "Chest")
def chest(a=0.0):
    p = Prop("GI_Chest_01")
    w, d, h = 0.9, 0.5, 0.44
    shell(p, "wood_dark", w, d, h, t=0.04, top=False, inner="wood_light", front=True)
    for x in (-0.3, 0.3):
        for sy in (-1, 1):
            p.box("metal_dark", (x, sy * (d / 2 + 0.005), 0.22), (0.06, 0.012, h))              # straps on the outside only
    p.box("metal_galv", (0, -d / 2 - 0.005, h - 0.1), (0.08, 0.02, 0.1))                          # the latch stays on the body
    lid_back(p, "Lid", "wood_light", 0, d / 2, h, w, d, 0.12, a, limit=-110, taper=0.85,
             extra=lambda: (p.box("metal_dark", (-0.3, -d / 2, 0.06 + h), (0.06, 0.02, 0.13)),
                            p.box("metal_dark", (0.3, -d / 2, 0.06 + h), (0.06, 0.02, 0.13))))
    p.slot("Inside", (0, 0, 0.04), (0.8, 0.4, 0.38))
    return p


@item("storage", "Suitcase")
def suitcase(a=0.0):
    p = Prop("GI_Suitcase_01")
    w, d, h = 0.6, 0.4, 0.14
    shell(p, "fabric_brown", w, d, h, t=0.02, top=False, inner="fabric_mustard", front=True)
    lid_back(p, "Lid", "fabric_brown", 0, d / 2, h, w, d, 0.08, a, limit=-115,
             extra=lambda: [p.box("metal_galv", (x, -d / 2 - 0.005, h + 0.03), (0.04, 0.015, 0.05)) for x in (-0.2, 0.2)])
    p.box("black", (0, -d / 2 - 0.01, h - 0.02), (0.14, 0.03, 0.03))
    p.slot("Inside", (0, 0, 0.02), (0.52, 0.32, 0.12))
    return p


@item("storage", "Toolbox")
def toolbox(a=0.0):
    p = Prop("GI_Toolbox_01")
    shell(p, "cloth_red", 0.5, 0.22, 0.14, t=0.015, top=False, inner="metal_dark", front=True)
    p.box("metal_dark", (0, 0.0, 0.1), (0.015, 0.2, 0.08))
    lid_top = 0.14 + 0.05

    def handle():
        for x in (-0.1, 0.1):
            p.box("metal_dark", (x, 0.0, lid_top + 0.0125 - SINK), (0.02, 0.02, 0.025))        # the posts, on the lid
        p.box("metal_dark", (0, 0.0, lid_top + 0.025 + 0.015 - 2 * SINK), (0.24, 0.03, 0.03))  # the grip, on the posts
    lid_back(p, "Lid", "cloth_red", 0, 0.11, 0.14, 0.5, 0.22, 0.05, a, limit=-110, extra=handle)
    p.slot("Inside", (0, 0, 0.02), (0.44, 0.18, 0.1))
    return p


@item("storage", "MedicineCabinet")
def medicine_cabinet(a=0.0):
    p = Prop("GI_MedicineCabinet_01")
    w, d, h = 0.4, 0.14, 0.55
    shell(p, "paint_white", w, d, h, t=0.015, z0=-h / 2, inner="fabric_grey")
    shelf(p, "clear_glass", w, d, -0.07, t=0.01, inset=0.015)
    shelf(p, "clear_glass", w, d, 0.1, t=0.01, inset=0.015)
    door(p, "Door", "left", "paint_white", -0.2, 0.2, -h / 2 + 0.015, h / 2 - 0.015, -d / 2, a, thick=0.02, limit=110, handle="metal_galv",
         extra=lambda: p.box("clear_glass", (0, -d / 2 - 0.021, 0), (0.34, 0.006, 0.46)))
    p.slot("ShelfLow", (0, 0, -0.06), (0.34, 0.1, 0.15))
    p.slot("ShelfHigh", (0, 0, 0.11), (0.34, 0.1, 0.15))
    return p


# ===== Utilities and service ====================================================================================
@item("utilities", "FuseBox")
def fuse_box(a=0.0):
    p = Prop("GI_FuseBox_01")
    w, d, h = 0.4, 0.1, 0.5
    shell(p, "metal_dark", w, d, h, t=0.015, z0=-h / 2, inner="fabric_grey")
    back = d / 2 - 0.015                                                                # the back wall's inner face
    for k in range(6):
        p.box("black", (-0.1 + (k % 2) * 0.2, back - 0.03 + SINK, 0.14 - (k // 2) * 0.1), (0.07, 0.06, 0.05))   # breakers, 6 cm out from the back
    door(p, "Door", "left", "metal_dark", -0.2, 0.2, -h / 2, h / 2, -d / 2, a, thick=0.015, limit=110, handle="metal_galv",
         extra=lambda: p.box("cloth_red", (0.1, -d / 2 - 0.015 - 0.004 + SINK / 2, -0.18), (0.08, 0.008, 0.05)))   # the label, on the door's face
    p.slot("Inside", (0, 0.0, -0.23), (0.3, 0.06, 0.1))
    return p


@item("service", "VendingMachine")
def vending_machine(a=0.0):
    p = Prop("GI_VendingMachine_01")
    w, d, h = 0.85, 0.8, 1.9
    yf = -d / 2
    shell(p, "cloth_red", w, d, h, inner="metal_dark")
    rows = (0.55, 0.85, 1.15, 1.45)
    for z in rows:
        shelf(p, "metal_galv", w, d, z, t=0.015)
    p.box("cloth_red", (0.3, yf - 0.01, 1.1), (0.25, 0.02, 1.2))
    p.box("black", (0.3, yf - 0.025, 1.3), (0.16, 0.012, 0.3))
    p.box("cloth_red", (0, yf - 0.01, 0.41), (w - 0.06, 0.02, 0.18))             # lower front, open where the flap is (x -0.3..0.1)
    p.box("cloth_red", (-0.35, yf - 0.01, 0.175), (0.1, 0.02, 0.29))
    p.box("cloth_red", (0.25, yf - 0.01, 0.175), (0.3, 0.02, 0.29))
    p.box("cloth_red", (0, yf - 0.01, 1.785), (w - 0.06, 0.02, 0.17))             # the header over the door, up to the top
    p.box("glow_cyan", (0, yf - 0.02 - 0.006 + SINK / 2, 1.8), (0.5, 0.012, 0.1))  # the lit sign, on the header
    door(p, "Door", "left", "cloth_red", -w / 2, 0.175, 0.5, 1.7, yf, a, thick=0.03, limit=100, handle="metal_galv",
         extra=lambda: (p.box("glass", (-0.105, yf - 0.032, 1.1), (0.5, 0.008, 1.1)),))
    door(p, "Flap", "top", "black", -0.3, 0.1, 0.03, 0.32, yf - 0.02, a, thick=0.02, limit=60, handle=None)   # the lower panels' height
    for k, z in enumerate(rows):
        p.slot(f"Row{k + 1}", (-0.1, 0, z + 0.0075), (0.5, 0.55, 0.27))
    p.slot("Tray", (-0.1, yf + 0.15, 0.04), (0.3, 0.2, 0.2))
    return p


@item("service", "Cooler")
def cooler(a=0.0):
    p = Prop("GI_Cooler_01")
    w, d, h = 0.7, 0.4, 0.4
    shell(p, "truck_blue", w, d, h, t=0.04, top=False, inner="paint_white", front=True)
    for sx in (-1, 1):
        p.box("metal_dark", (sx * 0.37, 0, 0.3), (0.04, 0.14, 0.04))
    lid_back(p, "Lid", "paint_white", 0, d / 2, h, w + 0.02, d + 0.02, 0.06, a, limit=-110)
    p.slot("Inside", (0, 0, 0.04), (0.6, 0.3, 0.34))
    return p


@item("outdoor", "Dumpster")
def dumpster(a=0.0):
    p = Prop("GI_Dumpster_01")
    w, d, h = 1.8, 0.9, 0.9
    z0 = 0.14
    shell(p, "tractor_green", w, d, h, t=0.05, z0=z0, top=False, inner="metal_dark", front=True)
    p.box("metal_dark", (0, -d / 2 - 0.005, z0 + h - 0.05), (w, 0.03, 0.06))
    p.box("metal_dark", (0, d / 2 + 0.005, z0 + h - 0.05), (w, 0.03, 0.06))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.cyl("rubber", (sx * (w / 2 - 0.12), sy * (d / 2 - 0.12), 0.07), 0.07, 0.05, n=8, axis="x")
    top = z0 + h
    lid_back(p, "LidL", "black", -w / 4, d / 2 + 0.02, top, w / 2, d + 0.04, 0.04, a, limit=-115)          # the two lids meet in the middle
    lid_back(p, "LidR", "black", w / 4, d / 2 + 0.02, top, w / 2, d + 0.04, 0.04, a, limit=-115)
    p.slot("Inside", (0, 0, z0 + 0.05), (1.6, 0.8, 0.7))
    return p


@item("outdoor", "TrashCan")
def trash_can(a=0.0):
    p = Prop("GI_TrashCan_01")
    lathe(p, "metal_galv", [(0.0, 0.0001), (0.0, 0.22), (0.58, 0.26), (0.58, 0.24), (0.03, 0.2), (0.03, 0.0001)], n=8)
    p.cyl("metal_dark", (0, 0, 0.45), 0.262, 0.03, n=8)
    with p.part("Lid", pivot=(0, 0.26, 0.6), kind="hinge", axis="x", limit=-100, rest=-100 * _ajar("Lid") * a):
        p.cyl("metal_dark", (0, 0.0, 0.615), 0.27, 0.03, n=8)
        p.box("black", (0, -0.2, 0.64), (0.1, 0.03, 0.03))
    p.slot("Inside", (0, 0, 0.04), (0.38, 0.38, 0.5))
    return p


@item("outdoor", "Mailbox")
def mailbox(a=0.0):
    p = Prop("GI_Mailbox_01")
    p.box("wood_dark", (0, 0.0, 0.525), (0.08, 0.08, 1.05))
    shell(p, "metal_dark", 0.2, 0.4, 0.2, t=0.012, z0=1.05, inner="fabric_grey")
    door(p, "Flap", "bottom", "metal_dark", -0.1, 0.1, 1.05, 1.25, -0.2, a, thick=0.012, limit=90, handle=None)
    with p.part("Flag", pivot=(0.1, 0.0, 1.2), kind="hinge", axis="y", limit=90, rest=0.0):           # on the box's side: raised, it still touches it
        p.box("cloth_red", (0.1 + 0.006 - SINK / 2, 0.0, 1.27), (0.012, 0.03, 0.14))     # on the box's side
    p.slot("Inside", (0, 0, 1.062), (0.16, 0.34, 0.15))
    return p


# ===== Build all, in every style ===============================================================================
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
