"""The garage bay of the roadside theme: two-post lift, tire changer, floor jack, jack stands, engine hoist, compressor, tool cart,
creeper, oil drain, oil racks and battery charger. Tires and the tire rack are in road_tires.py.

Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (C). Parts of every model are listed in its function's docstring.
"""

from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector

import appliance_kit as kit
import engines
import fresh_lib as lib
import road_lib as road

CHROME, DARK, BLACK, RUBBER = "metal_galv", "metal_dark", "black", "rubber"
RED, BLUE, YELLOW, WHITE = "label_red", "truck_blue", "paint_yellow", "label_white"
GREY, CASTING = "office_grey", "office_dark"
CLOTH, MID_BLUE, COPPER = "cloth_red", "label_blue", "copper"


def _box(p, colour, lo, hi, r=0.008, axis="z"):
    """A chamfered block from corner lo to corner hi."""
    short = min(b - a for a, b in zip(lo, hi))
    kit.block(p, colour, lo, hi, r=min(r, short * 0.3), bev=min(r * 0.6, short * 0.25), axis=axis)


def _cyl(p, colour, axis, a, b, centre, radius, n=10):
    """A round bar along `axis` from a to b round `centre` (the other two coordinates)."""
    lib.lathe(p, colour, [(a, radius), (b, radius)], centre=centre, axis=axis, n=n)


def _wheel(p, x, y, r, width, hub=CHROME, n=8):
    """A small solid wheel with its axle across X and a hub cap on each side."""
    lib.lathe(p, RUBBER, [(x - width / 2, r * 0.8), (x - width / 4, r), (x + width / 4, r), (x + width / 2, r * 0.8)],
              centre=(y, r), axis="x", n=n)
    _cyl(p, hub, "x", x - width / 2 - 0.003, x + width / 2 + 0.003, (y, r), r * 0.35, n=6)


def _caster(p, x, y, r, top, colour=DARK):
    """A caster on the floor whose stem goes up to `top`: wheel, two fork cheeks, crown and stem."""
    width = r * 0.7
    _wheel(p, x, y, r, width)
    for s in (-1, 1):
        p.box(colour, (x + s * (width / 2 + 0.003), y, 1.575 * r), (0.008, r * 0.6, 1.15 * r))
    p.box(colour, (x, y, 2.2 * r), (width + 0.014, r * 0.8, 0.3 * r))
    _cyl(p, colour, "z", 2.3 * r, top, (x, y), r * 0.3, n=6)


# ===== Two-post lift ==============================================================================================================
LIFT_X, POST_W, POST_D = 1.5, 0.2, 0.26


def _lift_post(p, s):
    """One post on its bolted floor plate with a cap."""
    x = s * LIFT_X
    _box(p, DARK, (x - 0.19, -0.33, 0.0), (x + 0.19, 0.33, 0.025), r=0.015)
    for dx in (-0.13, 0.13):
        for dy in (-0.26, 0.26):
            _cyl(p, CHROME, "z", 0.02, 0.043, (x + dx, dy), 0.022, n=6)
    _box(p, BLUE, (x - POST_W / 2, -POST_D / 2, 0.02), (x + POST_W / 2, POST_D / 2, 3.45), r=0.03)
    _box(p, DARK, (x - 0.12, -0.15, 3.44), (x + 0.12, 0.15, 3.49))


def _carriage(p, s):
    """The sleeve round a post (open on the outer side) with its two swing arms and their pads."""
    x = s * LIFT_X
    hw, hd = POST_W / 2 - 0.0003, POST_D / 2 - 0.0003
    inner = x - s * (POST_W / 2 + 0.085)
    back = x + s * 0.02
    outline = [(back, -hd - 0.055), (inner, -hd - 0.055), (inner, hd + 0.055), (back, hd + 0.055), (back, hd), (x - s * hw, hd),
               (x - s * hw, -hd), (back, -hd)]
    lib.prism(p, MID_BLUE, outline, 0.06, 0.46, bevel=0.01)
    for way in (-1, 1):
        root = Vector((inner + s * 0.035, way * 0.15, 0.1))
        tip = Vector((s * 0.72, way * 0.62, 0.1))
        _cyl(p, DARK, "z", 0.04, 0.175, (root.x, root.y), 0.052, n=10)
        mid = root.lerp(tip, 0.55)
        _bar(p, YELLOW, root, mid, 0.085, 0.07)
        _bar(p, CHROME, root.lerp(tip, 0.45), tip, 0.062, 0.048)
        _cyl(p, CHROME, "z", 0.076, 0.16, (tip.x, tip.y), 0.032, n=8)
        lib.lathe(p, DARK, [(0.155, 0.055), (0.175, 0.08), (0.19, 0.08)], centre=(tip.x, tip.y), n=12)
        lib.lathe(p, RUBBER, [(0.188, 0.07), (0.215, 0.064)], centre=(tip.x, tip.y), n=12)


def _bar(p, colour, a, b, width, height):
    """A level box beam from point a to point b."""
    way = (b - a).normalized()
    side = Vector((-way.y, way.x, 0)) * width / 2
    outline = [((q + side * k).x, (q + side * k).y) for q, k in ((a, -1), (b, -1), (b, 1), (a, 1))]
    lib.prism(p, colour, outline, a.z - height / 2, a.z + height / 2, bevel=0.008)


def _power_unit(p):
    """The hydraulic unit on the outer face of the right post: motor, tank, valve block with a lever, and two hoses up the post."""
    face = LIFT_X + POST_W / 2
    _box(p, DARK, (face - 0.001, -0.09, 0.86), (face + 0.035, 0.09, 1.5))
    _box(p, YELLOW, (face + 0.033, -0.11, 0.86), (face + 0.2, 0.11, 1.13), r=0.025)
    _box(p, CASTING, (face + 0.05, -0.09, 1.128), (face + 0.17, 0.09, 1.2))
    lib.lathe(p, DARK, [(1.195, 0.075), (1.22, 0.085), (1.40, 0.085), (1.44, 0.05)], centre=(face + 0.11, 0.0), n=12)
    _cyl(p, CHROME, "y", -0.125, -0.085, (face + 0.11, 1.165), 0.024, n=8)
    lib.sweep(p, CHROME, [(face + 0.11, -0.12, 1.165), (face + 0.14, -0.2, 1.24), (face + 0.15, -0.25, 1.33)], 0.012, n=6)
    road.ball(p, RED, (face + 0.15, -0.255, 1.34), 0.03)
    for dy, reach, top in ((0.035, 0.13, 3.28), (-0.035, 0.17, 3.05)):
        road.hose(p, BLACK, [(face + 0.11, dy, 1.43), (face + reach, dy, 1.9), (face + reach, dy, top - 0.4),
                             (face - 0.004, dy, top)], 0.017, n=6, segments=12)
        _cyl(p, CHROME, "x", face - 0.001, face + 0.035, (dy, top), 0.028, n=6)


def car_lift():
    """A two-post lift.

    Parts: two posts on bolted floor plates; an equalizer beam from post top to post top; on each post a carriage
    wrapped round it with two two-stage swing arms ending in round rubber pads (ArmsLeft, ArmsRight slide up 1.7 m); on the outer
    face of the right post the hydraulic unit with motor, tank, lever and two hoses to fittings near the top.

    Paint sections (swatch -> name):
    truck_blue -> Posts
    label_blue -> Carriages
    paint_yellow -> Swing arms and tank
    metal_dark -> Beam and plates
    metal_galv -> Fittings
    black -> Hoses
    rubber -> Pads
    office_dark -> Valve block
    label_red -> Lever knob
    """
    p = kit.prop("RS_CarLift_01")
    for s, role in ((-1, "ArmsLeft"), (1, "ArmsRight")):
        _lift_post(p, s)
        with p.part(role, pivot=(s * LIFT_X, 0, 0.1), kind="slide", axis="z", limit=1.7):
            _carriage(p, s)
    _box(p, DARK, (-LIFT_X - 0.07, -0.08, 3.485), (LIFT_X + 0.07, 0.08, 3.6), r=0.02, axis="x")
    for y in (-0.082, 0.082):
        _box(p, CHROME, (-LIFT_X + 0.1, y - 0.004, 3.53), (LIFT_X - 0.1, y + 0.004, 3.555))
    _power_unit(p)
    return p


# ===== Tire changer ===============================================================================================================
def _changer_body(p):
    _box(p, DARK, (-0.36, -0.36, 0.0), (0.36, 0.42, 0.06), r=0.02)
    _box(p, RED, (-0.34, -0.33, 0.055), (0.34, 0.40, 0.66), r=0.06)
    _box(p, DARK, (-0.22, -0.336, 0.1), (0.22, -0.32, 0.26), r=0.005, axis="y")
    for i, x in enumerate((-0.13, 0.0, 0.13)):
        _cyl(p, CHROME, "x", x - 0.05, x + 0.05, (-0.345, 0.16), 0.014, n=6)
        _bar_y(p, CHROME, x, (-0.345, 0.16), (-0.47, 0.115 + 0.012 * i), 0.026, 0.024)
        _box(p, DARK, (x - 0.042, -0.54, 0.1 + 0.012 * i), (x + 0.042, -0.45, 0.13 + 0.012 * i), axis="x")


def _bar_y(p, colour, x, a, b, width, height):
    """A flat bar in the plane across X from (y, z) a to b."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    up = Vector((-way.y, way.x)) * height / 2
    lib.prism(p, colour, [tuple(a - up), tuple(b - up), tuple(b + up), tuple(a + up)], x - width / 2, x + width / 2, plane="x")


def _turntable(p):
    """The table with its four clamping jaws (inside the Table part)."""
    lib.lathe(p, CHROME, [(0.718, 0.25), (0.73, 0.27), (0.762, 0.27), (0.772, 0.25)], centre=(0, -0.02), n=16)
    lib.lathe(p, DARK, [(0.77, 0.07), (0.8, 0.055)], centre=(0, -0.02), n=10)
    for k in range(4):
        a = tau * (k + 0.5) / 4
        way = Vector((cos(a), sin(a), 0))
        base = Vector((0, -0.02, 0.782))
        _bar(p, DARK, base + way * 0.08, base + way * 0.3, 0.06, 0.028)
        _bar(p, CHROME, base + way * 0.255 + Vector((0, 0, 0.04)), base + way * 0.305 + Vector((0, 0, 0.04)), 0.07, 0.056)


def _changer_arm(p):
    """The tilting column with its swinging arm, vertical slide and mounting head (inside the Arm part)."""
    pivot_y, pivot_z = 0.5, 0.78
    _cyl(p, DARK, "x", -0.0723, 0.0723, (pivot_y, pivot_z), 0.019, n=10)
    _box(p, RED, (-0.06, pivot_y - 0.055, pivot_z), (0.06, pivot_y + 0.055, 1.62), r=0.02)
    _box(p, RED, (-0.055, 0.0, 1.50), (0.055, pivot_y + 0.02, 1.60), r=0.018, axis="y")
    _box(p, RED, (-0.06, -0.14, 1.47), (0.2, 0.04, 1.63), r=0.03)
    _box(p, CHROME, (0.11, -0.085, 1.02), (0.155, -0.04, 1.77), r=0.008)
    road.ball(p, BLACK, (0.1325, -0.0625, 1.79), 0.035)
    lib.lathe(p, CHROME, [(0.93, 0.02), (0.955, 0.05), (1.0, 0.045), (1.035, 0.03)], centre=(0.1325, -0.0625), n=10)
    _box(p, DARK, (0.085, -0.125, 0.915), (0.18, -0.07, 0.96))
    lib.sweep(p, "shoe_black", [(0.19, -0.05, 1.6), (0.215, -0.05, 1.69), (0.215, -0.09, 1.72)], 0.014, n=6)


def _bead_breaker(p):
    """The shovel at the right side: an arm hinged behind, its curved blade near a rubber rest on the cabinet."""
    _box(p, DARK, (0.335, 0.27, 0.17), (0.405, 0.33, 0.25))
    _cyl(p, CHROME, "z", 0.15, 0.27, (0.425, 0.3), 0.02, n=8)
    _box(p, RUBBER, (0.335, -0.22, 0.16), (0.375, -0.02, 0.44), r=0.015, axis="x")
    lib.sweep(p, CHROME, [(0.425, 0.3, 0.21), (0.52, 0.12, 0.23), (0.55, -0.14, 0.24), (0.55, -0.34, 0.36)], 0.022, n=6)
    lib.sweep(p, "black_b", [(0.55, -0.33, 0.355), (0.55, -0.42, 0.42)], 0.03, n=8)
    blade = [(-0.245, 0.34), (-0.20, 0.30), (-0.18, 0.21), (-0.20, 0.12), (-0.245, 0.08), (-0.22, 0.15), (-0.215, 0.26)]
    lib.prism(p, DARK, blade, 0.44, 0.475, bevel=0.006, plane="x")
    lib.sweep(p, DARK, [(0.54, -0.13, 0.24), (0.465, -0.2, 0.22)], 0.018, n=6)


def tire_changer():
    """A tire changing machine.

    Parts: base plate and cabinet; a pedal slot with three pedals on their pins; a hub on the cabinet carrying the turntable with four
    jaws (Table, turns); a stub column at the back with a hinge pin carrying the tilting column, boom, vertical bar and mounting head
    (Arm, tilts back); the bead breaker arm hinged at the right side with its curved blade over a rubber rest.

    Paint sections (swatch -> name):
    label_red -> Cabinet and column
    metal_galv -> Table and bars
    metal_dark -> Jaws and base
    rubber -> Blade rest
    black -> Knob
    shoe_black -> Hose
    black_b -> Breaker grip
    """
    p = kit.prop("RS_TireChanger_01")
    _changer_body(p)
    lib.lathe(p, DARK, [(0.655, 0.13), (0.7183, 0.11)], centre=(0, -0.02), n=12)
    with p.part("Table", pivot=(0, -0.02, 0.72), kind="spin", axis="z", limit=360.0):
        _turntable(p)
    _box(p, DARK, (-0.085, 0.395, 0.45), (0.085, 0.56, 0.7), r=0.02)
    for x in (-0.08, 0.08):
        _box(p, DARK, (x - 0.008, 0.465, 0.68), (x + 0.008, 0.535, 0.80), axis="x")
    with p.part("Arm", pivot=(0, 0.5, 0.78), axis="x", limit=-24.0):
        _changer_arm(p)
    _bead_breaker(p)
    return p


# ===== Floor jack =================================================================================================================
def _jack_frame(p):
    side = [(-0.32, 0.05), (0.50, 0.05), (0.50, 0.11), (0.14, 0.135), (0.05, 0.19), (-0.16, 0.19), (-0.32, 0.13)]
    for x in (-0.115, 0.115):
        lib.prism(p, RED, side, x - 0.012, x + 0.012, bevel=0.004, plane="x")
    _box(p, RED, (-0.105, -0.3, 0.075), (0.105, -0.16, 0.13))
    _box(p, DARK, (-0.105, 0.3, 0.05), (0.105, 0.36, 0.075))
    for x in (-0.15, 0.15):
        _wheel(p, x, 0.45, 0.045, 0.04)
    _cyl(p, DARK, "x", -0.16, 0.16, (0.45, 0.045), 0.012, n=6)
    for x in (-0.135, 0.135):
        _caster(p, x, -0.29, 0.032, 0.085)
        _box(p, DARK, (x - 0.025, -0.315, 0.075), (x + 0.025, -0.265, 0.095))
    _cyl(p, CHROME, "x", -0.14, 0.14, (0.02, 0.15), 0.018, n=8)


def _jack_saddle(p):
    """The lifting arm: two plates from the cross shaft to the saddle (inside the Saddle part)."""
    arm = [(-0.02, 0.125), (0.30, 0.105), (0.41, 0.13), (0.41, 0.165), (0.30, 0.175), (0.02, 0.18), (-0.02, 0.17)]
    for x in (-0.055, 0.055):
        lib.prism(p, YELLOW, arm, x - 0.012, x + 0.012, bevel=0.004, plane="x")
    _box(p, YELLOW, (-0.046, 0.33, 0.12), (0.046, 0.40, 0.165))
    _cyl(p, CHROME, "z", 0.16, 0.185, (0, 0.37), 0.022, n=8)
    lib.lathe(p, DARK, [(0.182, 0.055), (0.195, 0.07), (0.215, 0.07), (0.215, 0.052), (0.2, 0.048)], centre=(0, 0.37), n=12)


def _jack_handle(p):
    """The handle: a tube out of its socket with a cross grip (inside the Handle part)."""
    foot, tip = Vector((0, -0.23, 0.2)), Vector((0, -0.69, 0.87))
    lib.rod(p, CHROME, foot, tip, 0.02, n=8)
    lib.rod(p, DARK, foot, foot.lerp(tip, 0.16), 0.028, n=8)
    lib.rod(p, BLACK, foot.lerp(tip, 0.82), foot.lerp(tip, 0.995), 0.027, n=8)
    _cyl(p, DARK, "x", -0.0633, 0.0633, (-0.23, 0.2), 0.02, n=8)


def floor_jack():
    """A trolley jack.

    Parts: two side plates joined by cross members, front rollers on an axle, two rear casters; a cross shaft carrying the lifting
    arm and round saddle (Saddle, rises); a socket on two lugs behind it holding the long handle (Handle, pumps down).

    Paint sections (swatch -> name):
    label_red -> Frame
    paint_yellow -> Lifting arm
    metal_galv -> Handle and shafts
    metal_dark -> Saddle and forks
    rubber -> Wheels
    black -> Grip
    """
    p = kit.prop("RS_FloorJack_01")
    _jack_frame(p)
    with p.part("Saddle", pivot=(0, 0.02, 0.15), axis="x", limit=38.0):
        _jack_saddle(p)
    for x in (-0.085, 0.085):
        _box(p, RED, (x - 0.022, -0.265, 0.12), (x + 0.022, -0.195, 0.225), axis="x")
    with p.part("Handle", pivot=(0, -0.23, 0.2), axis="x", limit=30.0):
        _jack_handle(p)
    return p


# ===== Jack stands ================================================================================================================
def _stand(p, x, role):
    _box(p, DARK, (x - 0.12, -0.12, 0.0), (x + 0.12, 0.12, 0.014), r=0.012)
    for dx in (-1, 1):
        for dy in (-1, 1):
            lib.sweep(p, RED, [(x + dx * 0.095, dy * 0.095, 0.008), (x + dx * 0.047, dy * 0.047, 0.215)], 0.016, n=4)
    outer = kit.rrect(x - 0.045, x + 0.045, -0.045, 0.045, 0.01, seg=1)
    hole = kit.rrect(x - 0.0277, x + 0.0277, -0.0227, 0.0234, 0.0002, seg=1)
    kit.frame(p, RED, outer, hole, "z", 0.29, 0.17, bev=0.004)
    _cyl(p, CHROME, "x", x + 0.04, x + 0.075, (0.0, 0.265), 0.012, n=6)
    lib.sweep(p, BLACK, [(x + 0.068, 0, 0.265), (x + 0.085, -0.05, 0.215), (x + 0.085, -0.09, 0.19)], 0.009, n=6)
    with p.part(role, pivot=(x, 0, 0.23), kind="slide", axis="z", limit=0.1):
        post = [(-0.023, 0.09), (0.023, 0.09), (0.023, 0.36), (-0.023, 0.36)]
        for i in range(4):                                                   # ratchet teeth down the back
            z = 0.33 - 0.045 * i
            post[2:2] = [(0.023, z - 0.04), (0.012, z - 0.012), (0.023, z - 0.012)]
        lib.prism(p, CHROME, post, x - 0.028, x + 0.028, plane="x")
        saddle = [(-0.075, 0.355), (0.075, 0.355), (0.075, 0.42), (0.05, 0.42), (0.04, 0.385), (-0.04, 0.385), (-0.05, 0.42),
                  (-0.075, 0.42)]
        lib.prism(p, DARK, [(x + u, v) for u, v in saddle], -0.03, 0.03, bevel=0.004, plane="y")


def jack_stands():
    """A pair of ratchet jack stands.

    Parts: each a base plate, four sloping legs, a square collar with a pawl pin and lever at its side, and a toothed post with a
    U saddle that rides up through the collar (Post_1, Post_2).

    Paint sections (swatch -> name):
    label_red -> Legs and collars
    metal_galv -> Posts
    metal_dark -> Saddles and plates
    black -> Pawl levers
    """
    p = kit.prop("RS_JackStands_01")
    for x, role in ((-0.155, "Post_1"), (0.155, "Post_2")):
        _stand(p, x, role)
    return p


# ===== Engine hoist ===============================================================================================================
BOOM_Y, BOOM_Z, RAM_Y, ROD = 0.6, 1.57, 0.25, 0.024


def _links(p, a, b, colour=DARK):
    """A chain from a to b: flat links, turned a quarter one after the other."""
    a, b = Vector(a), Vector(b)
    count = max(2, round((b - a).length / 0.085))
    way = (b - a).normalized()
    side = way.orthogonal().normalized()
    other = way.cross(side)
    step = (b - a).length / count
    for i in range(count):
        across = side if i % 2 else other
        mid = a + way * step * (i + 0.5)
        half = way * (step * 0.5 + 0.0028)
        wide = across * 0.018
        ring = [mid - half, mid + wide, mid + half, mid - wide]
        lib.sweep(p, colour, ring, 0.006, n=4, closed=True)


def _hoist_legs(p):
    _box(p, RED, (-0.34, 0.54, 0.11), (0.34, 0.66, 0.19))
    for s in (-1, 1):
        rear, front = Vector((s * 0.28, 0.6, 0.15)), Vector((s * 0.5, -0.74, 0.15))
        _bar(p, RED, rear, front, 0.075, 0.075)
        _cyl(p, CHROME, "z", 0.105, 0.205, (s * 0.28, 0.6), 0.022, n=8)
        _caster(p, s * 0.495, -0.71, 0.05, 0.12)
        _caster(p, s * 0.31, 0.68, 0.05, 0.12)
        _box(p, DARK, (s * 0.31 - 0.035, 0.64, 0.11), (s * 0.31 + 0.035, 0.715, 0.135))


def _hoist_mast(p):
    """Mast with two braces and the boom's cheeks and pin, and the upright ram's bracket, barrel and pump lever."""
    _box(p, RED, (-0.055, 0.545, 0.17), (0.055, 0.655, 1.48), r=0.012)
    for s in (-1, 1):
        lib.sweep(p, RED, [(s * 0.3, 0.6, 0.18), (s * 0.04, 0.6, 0.62)], 0.028, n=4)
        _box(p, DARK, (s * 0.048 - 0.01, 0.53, 1.44), (s * 0.048 + 0.01, 0.65, 1.62), axis="x")
    _cyl(p, CHROME, "x", -0.07, 0.07, (BOOM_Y, BOOM_Z), 0.019, n=8)
    _box(p, RED, (-0.04, RAM_Y - 0.06, 0.75), (0.04, 0.56, 0.81))
    lib.sweep(p, RED, [(0, 0.56, 0.5), (0, RAM_Y + 0.02, 0.775)], 0.028, n=4)
    lib.lathe(p, DARK, [(0.8, 0.058), (0.86, 0.058)], centre=(0, RAM_Y), n=10)
    barrel = [(0.84, 0.047), (1.34, 0.047), (1.36, 0.036), (1.36, ROD - 0.0003), (0.84, ROD - 0.0003)]
    lib.lathe(p, BLACK, barrel, centre=(0, RAM_Y), n=10, wrap=True)
    lib.sweep(p, CHROME, [(0.03, RAM_Y, 0.83), (0.13, RAM_Y + 0.02, 0.86), (0.2, RAM_Y + 0.03, 1.12)], 0.011, n=6)
    road.ball(p, BLACK, (0.2, RAM_Y + 0.03, 1.13), 0.027)


def _hoist_boom(p):
    """The boom with its sliding extension and the eye at its tip (inside the Boom part)."""
    _bar_y(p, RED, 0.0, (0.645, 1.559), (-0.1, 1.66), 0.076, 0.085)
    _bar_y(p, DARK, 0.0, (-0.06, 1.655), (-0.47, 1.71), 0.058, 0.062)
    _cyl(p, CHROME, "z", 1.63, 1.69, (0, -0.45), 0.014, n=6)


def _hoist_load(p):
    """Chain, hook, the two slings and the engine (inside the Load part, which stays upright as the boom turns)."""
    hook = Vector((0, -0.45, 1.3))
    _links(p, (0, -0.45, 1.645), (0, -0.45, 1.36), CASTING)
    lib.sweep(p, CHROME, [(0, -0.45, 1.37), (0, -0.45, 1.3), (0, -0.425, 1.27), (0, -0.405, 1.295), (0, -0.41, 1.32)], 0.014, n=6)
    base = 0.42
    engines.place(p, engines.INLINE_FOUR, (0, -0.45, base))
    for dy in (-0.2, 0.2):
        eye = Vector((0.11, -0.45 + dy, base + 0.4))
        _cyl(p, CHROME, "x", 0.085, 0.14, (eye.y, eye.z), 0.022, n=8)
        _links(p, hook + Vector((0, 0, -0.015)), eye, CASTING)


def engine_hoist():
    """A folding engine crane carrying an engine.

    Parts: rear cross member, two splayed legs on their pivot pins with four casters; mast with two braces; the boom on a pin between
    cheeks (Boom, lifts 25 degrees); an upright hydraulic ram on a bracket off the mast, its pump lever, and its rod with a roller under
    the boom (Ram, rises with it); chain, hook, slings and an inline four engine hanging from the boom tip (Load, rides on the boom and
    stays upright).

    Paint sections (swatch -> name):
    label_red -> Crane
    metal_dark -> Boom extension
    office_dark -> Chain
    metal_galv -> Pins and ram rod
    black -> Ram barrel
    rubber -> Caster wheels
    cloth_red -> Valve cover

    The rest of the engine keeps the colors engines.py gives it.
    """
    p = kit.prop("RS_EngineHoist_01")
    _hoist_legs(p)
    _hoist_mast(p)
    with p.part("Boom", pivot=(0, BOOM_Y, BOOM_Z), axis="x", limit=-25.0):
        _hoist_boom(p)
    with p.part("Load", pivot=(0, -0.45, 1.66), axis="x", limit=25.0, on="Boom"):
        _hoist_load(p)
    with p.part("Ram", pivot=(0, RAM_Y, 1.0), kind="slide", axis="z", limit=0.164, under=("Boom",)):
        _cyl(p, CHROME, "z", 1.0, 1.53, (0, RAM_Y), ROD, n=10)
        for s in (-1, 1):
            _box(p, DARK, (s * 0.028 - 0.007, RAM_Y - 0.02, 1.505), (s * 0.028 + 0.007, RAM_Y + 0.02, 1.56))
        _box(p, DARK, (-0.033, RAM_Y - 0.022, 1.495), (0.033, RAM_Y + 0.022, 1.517))
        _cyl(p, CHROME, "x", -0.03, 0.03, (RAM_Y, 1.5445), 0.025, n=16)
    return p


# ===== Air compressor =============================================================================================================
def _tank(p):
    lib.lathe(p, DARK, [(0.0, 0.23), (0.05, 0.23), (0.11, 0.2)], n=16)
    lib.lathe(p, RED, [(0.083, 0.09), (0.11, 0.195), (0.18, 0.25), (1.0, 0.25), (1.07, 0.2), (1.1, 0.08)], n=16)
    for z in (0.3, 0.88):
        lib.lathe(p, DARK, [(z, 0.249), (z, 0.256), (z + 0.035, 0.256), (z + 0.035, 0.249)], n=16, wrap=True)
    _box(p, DARK, (-0.28, -0.17, 1.085), (0.28, 0.17, 1.125), r=0.012)


def _motor_and_pump(p):
    for x in (-0.19, -0.09):
        _box(p, DARK, (x - 0.015, -0.07, 1.12), (x + 0.015, 0.07, 1.17))
    lib.lathe(p, MID_BLUE, [(-0.25, 0.06), (-0.23, 0.085), (-0.05, 0.085), (-0.03, 0.06)], centre=(0.0, 1.245), axis="x", n=12)
    _box(p, DARK, (0.05, -0.085, 1.12), (0.21, 0.085, 1.25), r=0.025)
    for i in range(4):
        z = 1.25 + 0.04 * i
        lib.lathe(p, CASTING, [(z - 0.001, 0.045), (z + 0.008, 0.078), (z + 0.026, 0.078), (z + 0.041, 0.045)], centre=(0.13, 0.0), n=10)
    _box(p, CHROME, (0.065, -0.06, 1.41), (0.195, 0.06, 1.48), r=0.015)
    for x, z, r in ((-0.14, 1.245, 0.052), (0.13, 1.19, 0.095)):
        _cyl(p, CHROME, "y", -0.135, -0.08, (x, z), r, n=14)


def _guard(p):
    """The belt guard in front of the pulleys: a stadium-shaped cover with dark slots in its face."""
    outline = []
    for cx, cz, r, start in ((0.13, 1.19, 0.118, -90), (-0.14, 1.245, 0.08, 90)):
        outline += [(cx + r * cos(radians(start + 30 * k)), cz + r * sin(radians(start + 30 * k))) for k in range(7)]
    lib.prism(p, YELLOW, outline, -0.174, -0.134, bevel=0.008, plane="y")
    for i, x in enumerate((-0.11, -0.05, 0.01, 0.07, 0.13)):
        _box(p, BLACK, (x - 0.011, -0.1775, 1.175), (x + 0.011, -0.172, 1.25 + 0.01 * i), axis="y")


def _hose_coil(p):
    """A hose coiled on a hook at the side of the tank, one end to the tank, one hanging to a brass nozzle."""
    lib.sweep(p, CHROME, [(0.24, 0.0, 0.84), (0.33, 0.0, 0.84), (0.33, 0.0, 0.885)], 0.014, n=6)
    for i, radius in enumerate((0.135, 0.12, 0.128)):
        loop = [(0.28 + 0.02 * i + 0.006 * sin(tau * k / 14 + i), radius * sin(tau * k / 14), 0.84 - radius + 0.008 + radius * cos(tau * k / 14))
                for k in range(14)]
        lib.sweep(p, BLACK, loop, 0.015, n=5, closed=True)
    road.hose(p, BLACK, [(0.282, -0.01, 0.855), (0.3, -0.18, 0.85), (0.27, -0.23, 0.58), (0.24, -0.23, 0.42)], 0.015, n=5, segments=10)
    _cyl(p, COPPER, "z", 0.35, 0.43, (0.24, -0.23), 0.022, n=8)


def air_compressor():
    """An upright air compressor.

    Parts: ring foot; domed tank with two weld bands; top plate; electric motor on two saddles and finned pump with its head, their
    pulleys behind a slotted belt guard; a copper pipe from pump head to tank; gauge on a stem and drain cock; hose coiled on a hook.

    Paint sections (swatch -> name):
    label_red -> Tank
    label_blue -> Motor
    paint_yellow -> Belt guard
    metal_dark -> Foot and bands
    office_dark -> Cylinder fins
    metal_galv -> Fittings
    copper -> Pipe and nozzle
    black -> Hose
    label_white -> Gauge face
    """
    p = kit.prop("RS_AirCompressor_01")
    _tank(p)
    _motor_and_pump(p)
    _guard(p)
    lib.sweep(p, COPPER, [(0.18, 0.0, 1.445), (0.29, 0.0, 1.445), (0.325, 0.0, 1.41), (0.325, 0.0, 1.0), (0.29, 0.0, 0.965), (0.23, 0.0, 0.965)],
              0.017, n=6)
    _cyl(p, CHROME, "x", 0.235, 0.276, (0.0, 0.965), 0.031, n=8)
    _cyl(p, CHROME, "y", -0.3, -0.24, (-0.08, 0.93), 0.02, n=6)
    _cyl(p, CHROME, "y", -0.33, -0.29, (-0.08, 0.95), 0.07, n=14)
    road.card(p, WHITE, road.circle(-0.08, 0.95, 0.056, 14), [(BLACK, [(-0.086, 0.944), (-0.078, 0.94), (-0.046, 0.98)])],
              road.face_front(-0.334), road.FRONT, (0, 0.008, 0))
    _cyl(p, CHROME, "y", -0.285, -0.23, (0.06, 0.22), 0.016, n=6)
    _hose_coil(p)
    return p


# ===== Tool cart ==================================================================================================================
def _wrench(p, x, y0, y1, z):
    """An open-ended wrench lying in a drawer, running front to back."""
    half = 0.008
    outline = [(x - half, y0 + 0.035), (x - 0.022, y0 + 0.02), (x - 0.018, y0), (x - 0.007, y0), (x - 0.007, y0 + 0.018),
               (x + 0.007, y0 + 0.018), (x + 0.007, y0), (x + 0.018, y0), (x + 0.022, y0 + 0.02), (x + half, y0 + 0.035),
               (x + half, y1 - 0.03), (x + 0.018, y1 - 0.015), (x + 0.012, y1), (x - 0.012, y1), (x - 0.018, y1 - 0.015),
               (x - half, y1 - 0.03)]
    lib.prism(p, CHROME, outline, z, z + 0.008)


def _drawer_tools(p, kind, z):
    """The tools lying on a drawer's floor at z."""
    z -= 0.0008
    if kind == 0:
        for i in range(3):
            _wrench(p, -0.2 + 0.07 * i, -0.14, 0.02 + 0.022 * i, z)
        for i in range(3):
            lib.lathe(p, DARK, [(z, 0.02 + 0.003 * i), (z + 0.035, 0.02 + 0.003 * i), (z + 0.035, 0.012), (z + 0.012, 0.01)],
                      centre=(0.16 + 0.055 * (i % 2), -0.11 + 0.07 * i), n=6)
    elif kind == 1:
        for i, colour in enumerate((RED, YELLOW, RED, YELLOW)):
            x = -0.19 + 0.1 * i
            _cyl(p, colour, "y", -0.15, -0.06, (x, z + 0.0142), 0.017, n=6)
            p.box(CHROME, (x, 0.0095, z + 0.0142), (0.011, 0.141, 0.011))
    elif kind == 2:
        _box(p, DARK, (-0.22, -0.1, z), (0.12, -0.06, z + 0.022))
        _cyl(p, CHROME, "z", z, z + 0.03, (0.14, -0.08), 0.04, n=10)
        _box(p, CHROME, (0.02, 0.01, z), (0.2, 0.05, z + 0.02))
        _box(p, BLACK, (-0.2, 0.01, z), (0.01, 0.052, z + 0.028))
    else:
        for i in range(6):
            _cyl(p, DARK if i % 2 else CHROME, "z", z, z + 0.045, (-0.2 + 0.08 * i, -0.08 + 0.02 * (i % 3)), 0.022, n=6)


def _drawer(p, role, z0, z1, kind):
    """A drawer on two runners: floor, sides and back, a front with a bar handle, and its tools."""
    with p.part(role, pivot=(0, -0.19, z0), kind="slide", axis="y", limit=-0.27):
        _box(p, RED, (-0.313, -0.219, z0 + 0.0022), (0.313, -0.196, z1 - 0.0022), r=0.006, axis="y")
        p.box(CHROME, (0, -0.236, z1 - 0.027), (0.4, 0.014, 0.014))
        for x in (-0.18, 0.18):
            p.box(CHROME, (x, -0.225, z1 - 0.027), (0.016, 0.014, 0.012))
        p.box(GREY, (0, -0.014, z0 + 0.015), (0.5744, 0.366, 0.008))
        for x in (-0.282, 0.282):
            p.box(GREY, (x, -0.014, z0 + 0.0365), (0.008, 0.364, 0.049))
        p.box(GREY, (0, 0.165, z0 + 0.037), (0.558, 0.008, 0.048))
        _drawer_tools(p, kind, z0 + 0.019)
    for x in (-0.297, 0.297):
        p.box(DARK, (x * 1.004, 0, z0 + 0.033), (0.0251, 0.38, 0.014))


def _cart_case(p):
    """The cabinet: floor, sides, back and top deck, open to the front."""
    _box(p, DARK, (-0.34, -0.2, 0.135), (0.34, 0.215, 0.175))
    for x in (-0.325, 0.325):
        _box(p, RED, (x - 0.016, -0.195, 0.17), (x + 0.016, 0.2, 0.805), r=0.008, axis="y")
    _box(p, RED, (-0.311, 0.182, 0.17), (0.311, 0.2, 0.805), axis="y")
    _box(p, RED, (-0.34, -0.21, 0.8), (0.34, 0.215, 0.835))
    for x in (-0.29, 0.29):
        for y in (-0.15, 0.16):
            _caster(p, x, y, 0.055, 0.14)


def _cart_top(p):
    outer = kit.rrect(-0.34, 0.34, -0.21, 0.215, 0.02, seg=1)
    hole = kit.rrect(-0.322, 0.322, -0.192, 0.197, 0.012, seg=1)
    kit.frame(p, RED, outer, hole, "z", 0.905, 0.833, bev=0.004)
    for i in range(3):
        _wrench(p, -0.23 + 0.075 * i, -0.15, 0.06 + 0.03 * i, 0.8342)
    _cyl(p, CHROME, "x", 0.02, 0.24, (-0.03, 0.848), 0.014, n=6)
    lib.lathe(p, DARK, [(0.834, 0.038), (0.868, 0.038)], centre=(0.25, -0.03), n=10)
    _box(p, BLACK, (-0.01, -0.047, 0.834), (0.07, -0.013, 0.864), axis="x")
    for x in (-0.22, 0.22):
        _box(p, CHROME, (x - 0.03, 0.214, 0.885), (x + 0.03, 0.2265, 0.911), axis="x")
    with p.part("Lid", pivot=(0, 0.228, 0.912), axis="x", limit=-105.0):
        kit.barrel(p, CHROME, "x", (0, 0.228, 0.912), -0.29, 0.29, 0.007)
        p.box(CHROME, (0, 0.222, 0.912), (0.5, 0.014, 0.006))
        _box(p, CLOTH, (-0.34, -0.21, 0.9052), (0.34, 0.224, 0.95), r=0.012)
        _box(p, CHROME, (-0.1, -0.228, 0.918), (0.1, -0.208, 0.934), axis="x")


def tool_cart():
    """A roller tool cabinet.

    Parts: four casters under a floor plate; sides, back and top deck of an open case; five drawers on runners with wrenches and
    sockets, screwdrivers, a ratchet set and deep sockets (Drawer_1 top to Drawer_5); a tray on the deck under a lid hinged at the
    back (Lid); a push handle on the right side.

    Paint sections (swatch -> name):
    label_red -> Cabinet and drawers
    cloth_red -> Lid
    metal_galv -> Handles and tools
    office_grey -> Drawer trays
    metal_dark -> Runners and base
    paint_yellow -> Screwdriver grips
    black -> Grips
    rubber -> Caster wheels
    """
    p = kit.prop("RS_ToolCart_01")
    _cart_case(p)
    edges = (0.8, 0.705, 0.61, 0.485, 0.345, 0.175)
    for z in edges[1:-1]:
        p.box(DARK, (0, -0.19, z), (0.624, 0.01, 0.009))
    for i, kind in enumerate((0, 1, 2, 3, 2)):
        _drawer(p, f"Drawer_{i + 1}", edges[i + 1], edges[i], kind)
    _cart_top(p)
    lib.sweep(p, CHROME, [(0.338, -0.13, 0.76), (0.4, -0.13, 0.78), (0.4, 0.13, 0.78), (0.338, 0.13, 0.76)], 0.016, n=6)
    lib.sweep(p, BLACK, [(0.4, -0.08, 0.78), (0.4, 0.08, 0.78)], 0.022, n=8)
    return p


# ===== Creeper ====================================================================================================================
def creeper():
    """A mechanic's creeper.

    Parts: two side rails and three cross bars; a padded board in channels on them; a raised headrest at the far end; six casters
    under the rails.

    Paint sections (swatch -> name):
    label_red -> Frame
    black -> Board pad
    cloth_red -> Headrest
    metal_dark -> Caster forks
    rubber -> Caster wheels
    """
    p = kit.prop("RS_Creeper_01")
    for x in (-0.205, 0.205):
        lib.sweep(p, RED, [(x * 0.8, -0.5, 0.07), (x, -0.42, 0.07), (x, 0.42, 0.07), (x * 0.8, 0.5, 0.07)], 0.018, n=8)
        for y in (-0.41, 0.0, 0.41):
            _caster(p, x, y, 0.024, 0.068)
    for y in (-0.45, 0.0, 0.45):
        _box(p, RED, (-0.195, y - 0.014, 0.06), (0.195, y + 0.014, 0.078), axis="x")
    for i in range(3):
        y0 = -0.47 + 0.235 * i
        road.rounded_slab(p, BLACK, kit.rrect(-0.2, 0.2, y0, y0 + 0.232, 0.03), "z", 0.072, 0.105, 0.01)
    road.rounded_slab(p, CLOTH, kit.rrect(-0.14, 0.14, 0.225, 0.47, 0.06), "z", 0.0755, 0.14, 0.02)
    return p


# ===== Oil drain ==================================================================================================================
def _funnel(p):
    """The wide funnel on its sliding pipe, a strainer with drain holes in it (inside the Funnel part)."""
    _cyl(p, CHROME, "z", 0.87, 1.34, (0, 0), 0.0225, n=8)
    lib.lathe(p, BLACK, [(1.33, 0.035), (1.40, 0.09), (1.46, 0.215), (1.50, 0.22), (1.50, 0.198), (1.47, 0.19), (1.41, 0.075), (1.37, 0.03)],
              n=14)
    holes = [(BLACK, road.circle(0.0, 0.0, 0.026, 10))]
    holes += [(BLACK, road.circle(0.062 * cos(tau * k / 6), 0.062 * sin(tau * k / 6), 0.014, 6)) for k in range(6)]
    road.card(p, DARK, road.circle(0.0, 0.0, 0.103, 14), holes, lambda u, v: (u, v, 1.428), (0, 0, 1), (0, 0, -0.008))


def oil_drain():
    """A rolling oil drain.

    Parts: four casters on a cross-shaped base; a tank with rolled rims and a level window; a push handle; a drain tap; a sleeve on
    the tank top with a clamp knob; the pipe and wide funnel that slide down into it (Funnel).

    Paint sections (swatch -> name):
    label_red -> Tank
    metal_dark -> Base and sleeve
    metal_galv -> Pipe and fittings
    black -> Funnel and grip
    rubber -> Caster wheels
    label_white -> Level window
    """
    p = kit.prop("RS_OilDrain_01")
    for dx in (-0.16, 0.16):
        for dy in (-0.16, 0.16):
            _caster(p, dx, dy, 0.045, 0.13)
    for way in (-1, 1):
        lib.sweep(p, DARK, [(-0.18, -0.18 * way, 0.125 + 0.001 * way), (0.18, 0.18 * way, 0.125 + 0.001 * way)], 0.022, n=4)
    lib.lathe(p, RED, [(0.12, 0.15), (0.15, 0.19), (0.5, 0.19), (0.54, 0.14), (0.565, 0.05)], n=16)
    for z in (0.19, 0.46):
        lib.lathe(p, DARK, [(z, 0.189), (z, 0.198), (z + 0.022, 0.198), (z + 0.022, 0.189)], n=16, wrap=True)
    _box(p, WHITE, (-0.018, -0.1925, 0.24), (0.018, -0.18, 0.43), axis="y")
    lib.sweep(p, CHROME, [(0, 0.17, 0.44), (0, 0.27, 0.5), (0, 0.29, 0.66)], 0.016, n=6)
    lib.sweep(p, BLACK, [(-0.09, 0.29, 0.66), (0.09, 0.29, 0.66)], 0.022, n=8)
    _cyl(p, CHROME, "x", 0.17, 0.235, (0.0, 0.18), 0.024, n=8)
    _box(p, BLACK, (0.21, -0.008, 0.19), (0.228, 0.008, 0.235))
    hollow = [(0.56, 0.05), (0.94, 0.04), (0.97, 0.047), (0.97, 0.0222), (0.56, 0.0222)]
    lib.lathe(p, DARK, hollow, n=8, wrap=True)
    _cyl(p, CHROME, "x", 0.0224, 0.075, (0.0, 0.91), 0.01, n=6)
    road.ball(p, BLACK, (0.085, 0, 0.91), 0.025)
    with p.part("Funnel", pivot=(0, 0, 0.95), kind="slide", axis="z", limit=-0.3):
        _funnel(p)
    return p


# ===== Oil racks ==================================================================================================================
def _flat_bottle(p, x, y, z, colour, cap):
    """A square-shouldered oil bottle with a grip hole, a blank label, a neck to one side and a cap."""
    outer = [(x - 0.07, z), (x + 0.07, z), (x + 0.07, z + 0.19), (x + 0.045, z + 0.235), (x - 0.07, z + 0.235)]
    lib.prism(p, colour, outer, y - 0.045, y + 0.045, bevel=0.01, plane="y")
    lib.sweep(p, colour, [(x - 0.055, y, z + 0.228), (x - 0.04, y, z + 0.268), (x + 0.015, y, z + 0.268), (x + 0.025, y, z + 0.228)],
              0.014, n=4)
    _cyl(p, colour, "z", z + 0.205, z + 0.27, (x + 0.045, y), 0.019, n=8)
    _cyl(p, cap, "z", z + 0.265, z + 0.29, (x + 0.045, y), 0.025, n=8)
    road.card(p, WHITE, road.rect(x - 0.05, z + 0.04, x + 0.05, z + 0.15), [("fur_grey", road.rect(x - 0.035, z + 0.11, x + 0.035, z + 0.13))],
              road.face_front(y - 0.047), road.FRONT, (0, 0.006, 0))


def _round_bottle(p, x, y, z, colour, cap):
    """A round bottle whose label is a band of its own wall."""
    rings = [kit.ring("z", z + at, kit.oval(x, y, r, r, n=8)) for at, r in
             ((0.0, 0.048), (0.012, 0.058), (0.05, 0.058), (0.14, 0.058), (0.17, 0.058), (0.215, 0.022), (0.245, 0.022))]
    kit.skin(p, rings, [colour, colour, WHITE, colour, colour, colour, colour, colour])
    _cyl(p, cap, "z", z + 0.24, z + 0.27, (x, y), 0.028, n=8)


def _can(p, x, y, z, colour):
    """A tin can with a rim top and bottom and a white band."""
    rings = [kit.ring("z", z + at, kit.oval(x, y, r, r, n=8)) for at, r in
             ((0.0, 0.055), (0.012, 0.055), (0.012, 0.05), (0.045, 0.05), (0.095, 0.05), (0.128, 0.05), (0.128, 0.055), (0.14, 0.055))]
    kit.skin(p, rings, [CHROME, CHROME, colour, WHITE, colour, CHROME, CHROME, CHROME, CHROME])


def oil_rack():
    """A shelf stand of oil.

    Parts: four posts; three shelves with a front lip and a back rail; a sloping sign board on top; on the shelves flat handled
    bottles, round bottles and cans in two or three colors.

    Paint sections (swatch -> name):
    metal_dark -> Posts
    office_grey -> Shelves
    metal_galv -> Can rims
    paint_yellow -> Yellow goods
    label_red -> Red goods
    cloth_red -> Sign
    truck_blue -> Blue goods
    black -> Dark caps
    label_white -> Labels
    fur_grey -> Label print
    """
    p = kit.prop("RS_OilRack_01")
    for x in (-0.435, 0.435):
        for y in (-0.18, 0.18):
            _box(p, DARK, (x - 0.018, y - 0.018, 0.0), (x + 0.018, y + 0.018, 1.32), r=0.006)
    levels = (0.16, 0.56, 0.96)
    for z in levels:
        _box(p, GREY, (-0.44, -0.19, z - 0.022), (0.44, 0.19, z), r=0.004)
        _box(p, GREY, (-0.42, -0.198, z - 0.022), (0.42, -0.182, z + 0.03), r=0.004, axis="x")
        _box(p, DARK, (-0.43, 0.17, z + 0.1), (0.43, 0.186, z + 0.125), axis="x")
    for i, colour in enumerate((YELLOW, YELLOW, RED, RED, BLUE)):
        _flat_bottle(p, -0.33 + 0.165 * i, -0.06, levels[1], colour, RED if colour == YELLOW else BLACK)
    for i, colour in enumerate((RED, BLUE, BLUE, YELLOW, YELLOW, RED)):
        _round_bottle(p, -0.34 + 0.136 * i, -0.08 + 0.02 * (i % 2), levels[2], colour, BLACK)
    for i, colour in enumerate((BLUE, BLUE, RED, RED, YELLOW)):
        _can(p, -0.3 + 0.15 * i, -0.09, levels[0], colour)
    for i in range(3):
        _can(p, -0.225 + 0.3 * i, -0.09, levels[0] + 0.1388, (BLUE, RED, YELLOW)[i])
    _box(p, CLOTH, (-0.45, -0.2, 1.3), (0.45, -0.16, 1.4), r=0.012, axis="y")
    for x in (-0.435, 0.435):
        _box(p, DARK, (x - 0.012, -0.18, 1.29), (x + 0.012, 0.18, 1.31), axis="y")
    return p


def _glass_bottle(p, x, y):
    """A 1950s glass oil bottle: amber oil seen through brown glass below, clear glass above, a steel cap and tipped spout."""
    z = 0.016
    levels = ((0.0, 0.036), (0.008, 0.042), (0.135, 0.042), (0.165, 0.042), (0.215, 0.019), (0.248, 0.019))
    rings = [kit.ring("z", z + at, kit.oval(x, y, r, r, n=8)) for at, r in levels]
    kit.skin(p, rings, ["clear_brown", "clear_brown", "clear_glass", "clear_glass", "clear_glass", "clear_glass", "clear_glass"])
    oil = [kit.ring("z", z + at, kit.oval(x, y, r - 0.0007, r - 0.0007, n=8)) for at, r in levels[:3]]
    oil[0] = [q + Vector((0, 0, 0.0008)) for q in oil[0]]
    kit.skin(p, oil, "cheese_rind")
    lib.lathe(p, CHROME, [(z + 0.244, 0.023), (z + 0.266, 0.023), (z + 0.296, 0.009)], centre=(x, y), n=8)
    lib.sweep(p, CHROME, [(x, y, z + 0.285), (x, y - 0.012, z + 0.325), (x, y - 0.045, z + 0.365)], [0.009, 0.007, 0.005], n=4)


def oil_rack_glass():
    """Eight glass oil bottles in a wire carrier.

    Parts: a tray of wires on the table; a rim wire round the bottles at mid height on four corner wires; dividers between them; two
    end uprights carrying the handle over the middle; eight glass bottles with oil, steel caps and spouts.

    Paint sections (swatch -> name):
    metal_dark -> Wire carrier
    clear_brown -> Lower glass
    clear_glass -> Upper glass
    cheese_rind -> Oil
    metal_galv -> Spouts
    wood_dark -> Handle grip
    """
    p = kit.prop("RS_OilRack_02")
    xs, ys = (-0.1425, -0.0475, 0.0475, 0.1425), (-0.052, 0.052)
    for x in xs:
        for y in ys:
            _glass_bottle(p, x, y)
    for z, r in ((0.0042, 0.006), (0.12, 0.005)):
        loop = [(u, v, z) for u, v in kit.rrect(-0.193, 0.193, -0.102, 0.102, 0.025, seg=1)]
        lib.sweep(p, DARK, loop, r, n=4, closed=True)
    for x in xs:
        p.box(DARK, (x, 0, 0.0121), (0.008, 0.204, 0.0082))
    for y in ys:
        p.box(DARK, (0, y, 0.0121), (0.38, 0.008, 0.0074))
    for x in (-0.188, -0.095, 0.0, 0.095, 0.188):
        lib.sweep(p, DARK, [(x, -0.101, 0.12), (x, 0.101, 0.12)], 0.0042, n=4)
    for x in (-0.19, 0.19):
        for y in (-0.085, 0.085):
            lib.sweep(p, DARK, [(x, y, 0.004), (x, y, 0.122)], 0.005, n=4)
        lib.sweep(p, DARK, [(x, -0.06, 0.12), (x, 0.0, 0.30), (x, 0.0, 0.43)], 0.0065, n=4)
        lib.sweep(p, DARK, [(x, 0.06, 0.12), (x, 0.0, 0.30)], 0.0065, n=4)
    lib.sweep(p, DARK, [(-0.19, 0.0, 0.43), (0.19, 0.0, 0.43)], 0.007, n=6)
    _cyl(p, "wood_dark", "x", -0.06, 0.06, (0.0, 0.43), 0.018, n=8)
    return p


# ===== Battery charger ============================================================================================================
def _dial(p, x, z, r, y, way):
    """A round meter set in the face at y with a needle pointing at `way` degrees."""
    _cyl(p, CHROME, "y", y - 0.012, y + 0.01, (x, z), r + 0.01, n=14)
    a = radians(way)
    tip = (x + cos(a) * r * 0.85, z - 0.012 + sin(a) * r * 0.85)
    needle = [(x - 0.006, z - 0.014), (x + 0.006, z - 0.014), tip]
    road.card(p, WHITE, road.circle(x, z, r, 14), [(BLACK, needle)], road.face_front(y - 0.0135), road.FRONT, (0, 0.006, 0))


def _clamp(p, x, z, colour):
    """A spring clamp hanging jaws down from a hook at (x, z): two crossed levers, toothed jaws and colored grips."""
    for s in (-1, 1):
        jaw = [(x + s * 0.002, z - 0.15), (x + s * 0.02, z - 0.145), (x + s * 0.026, z - 0.09), (x + s * 0.004, z - 0.07)]
        lib.prism(p, CHROME, jaw, -0.024, 0.0, bevel=0.003, plane="y")
        lib.sweep(p, colour, [(x + s * 0.008, -0.012, z - 0.078), (x - s * 0.02, -0.012, z - 0.012), (x - s * 0.016, -0.012, z + 0.012)],
                  0.011, n=6)
    _cyl(p, DARK, "y", -0.028, 0.004, (x, z - 0.062), 0.009, n=6)


def battery_charger():
    """A wheeled battery charger.

    Parts: two wheels on an axle at the back and two front feet; a steel frame up both sides into a top handle; the charger case with
    a sloped hood, two meters, a selector dial, a lamp and vent slots; a hook on each side holding a clamp; two leads from the case
    front to the clamps.

    Paint sections (swatch -> name):
    label_red -> Case
    metal_dark -> Frame and hooks
    metal_galv -> Meter rims and jaws
    label_white -> Meter faces
    black -> Leads and knob
    cloth_red -> Positive grips
    black_b -> Negative grips
    glow_amber -> Lamp
    rubber -> Wheels
    """
    p = kit.prop("RS_BatteryCharger_01")
    for x in (-0.16, 0.16):
        _wheel(p, x, 0.1, 0.075, 0.035)
        _box(p, DARK, (x * 0.7 - 0.02, -0.12, 0.0), (x * 0.7 + 0.02, -0.08, 0.3))
    _cyl(p, DARK, "x", -0.165, 0.165, (0.1, 0.075), 0.012, n=6)
    for x in (-0.122, 0.122):
        lib.sweep(p, DARK, [(x, 0.1, 0.075), (x, 0.11, 0.62), (x, 0.11, 0.93), (x * 0.75, 0.11, 0.99)], 0.014, n=6)
    lib.sweep(p, BLACK, [(-0.093, 0.11, 0.99), (0.093, 0.11, 0.99)], 0.018, n=8)
    _box(p, DARK, (-0.13, -0.11, 0.29), (0.13, 0.12, 0.33))
    side = [(-0.13, 0.32), (0.1, 0.32), (0.1, 0.82), (-0.06, 0.82), (-0.13, 0.72)]
    lib.prism(p, RED, side, -0.135, 0.135, bevel=0.012, plane="x")
    for x in (-0.064, 0.064):
        _dial(p, x, 0.645, 0.048, -0.13, 120 if x < 0 else 55)
    _cyl(p, BLACK, "y", -0.155, -0.125, (-0.03, 0.51), 0.038, n=10)
    _box(p, WHITE, (-0.034, -0.158, 0.515), (-0.026, -0.152, 0.545), axis="y")
    _cyl(p, "glow_amber", "y", -0.14, -0.125, (0.07, 0.51), 0.016, n=8)
    for i in range(3):
        _box(p, BLACK, (-0.085, -0.1325, 0.375 + 0.028 * i), (0.085, -0.127, 0.387 + 0.028 * i), axis="y")
    for s, colour, grip in ((-1, CLOTH, CLOTH), (1, BLACK, "black_b")):
        lib.sweep(p, DARK, [(s * 0.13, -0.012, 0.75), (s * 0.19, -0.012, 0.75), (s * 0.19, -0.012, 0.775)], 0.009, n=6)
        _clamp(p, s * 0.185, 0.748, grip)
        road.hose(p, colour, [(s * 0.1, -0.125, 0.45), (s * 0.19, -0.25, 0.25), (s * 0.25, -0.02, 0.5), (s * 0.2, -0.012, 0.7)],
                  0.009, n=5, segments=14)
    return p


COUPLED = {"RS_EngineHoist_01": (("Boom", "Load"),)}           # the load rides on the boom

MODELS = {"RS_CarLift_01": car_lift, "RS_TireChanger_01": tire_changer, "RS_FloorJack_01": floor_jack, "RS_JackStands_01": jack_stands,
          "RS_EngineHoist_01": engine_hoist, "RS_AirCompressor_01": air_compressor, "RS_ToolCart_01": tool_cart,
          "RS_Creeper_01": creeper, "RS_OilDrain_01": oil_drain, "RS_OilRack_01": oil_rack, "RS_OilRack_02": oil_rack_glass,
          "RS_BatteryCharger_01": battery_charger}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
