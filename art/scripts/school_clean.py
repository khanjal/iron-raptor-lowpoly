"""The janitor's things: cart, floor machines, mop and bucket, broom, pan, signs, slop sink, shelving and supplies.

Run:  blender --python art/scripts/school_clean.py
Sizes are in docs/assets/briefs/school.md. Front is -Y, floor at z = 0; the key cabinet is a wall piece (back at y = 0, origin
in the middle of the mount). Markings are cut into faces, never stood on them.

Parts, in the order they are built (each piece's docstring names what touches what): the cart's deck carries its wheels, end
walls, shelves, bag frame and clips; a floor machine's housing carries its motor, wheels and handle pivot; the bucket's rim
carries the wringer; the signs' two boards hang from one hinge rod.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as lib
from mathutils import Matrix, Vector

kit, cloth, fl = lib.kit, lib.cloth, lib.lib
block, prism, lathe, sweep = lib.block, fl.prism, fl.lathe, fl.sweep
PIECES, piece = lib.registry()

GRAY, STEEL, DARK, RUBBER = "office_grey", "metal_galv", "metal_dark", "rubber"
YELLOW, BLUE, GREEN, RED, TEAL, WHITE = "paint_yellow", "label_blue", "apple_green", "label_red", "trailer_teal", "label_white"
PAPER, CORE, WOOD, ORANGE, PALE, MURK = "paper", "tan", "wood_light", "food_orange", "water_blue", "wood_grey"
BRISTLE, BLACK, BRASS = "straw", "black", "gold"


# ---- small shared shapes ----------------------------------------------------------------------------------------------------------

def _rring(cx, cy, hx, hy, z, radius):
    return kit.ring("z", z, kit.rrect(cx - hx, cx + hx, cy - hy, cy + hy, radius, seg=2))


def _vessel(p, colour, center, outer, z0, z1, wall=0.008, radius=0.04, lining=None):
    """A hollow tub: outer = (bottom half x, bottom half y, top half x, top half y), open at the top."""
    cx, cy = center
    bx, by, tx, ty = outer
    rings = [_rring(cx, cy, bx - 0.008, by - 0.008, z0, radius), _rring(cx, cy, bx, by, z0 + 0.012, radius),
             _rring(cx, cy, tx, ty, z1 - 0.006, radius), _rring(cx, cy, tx - 0.004, ty - 0.004, z1, radius),
             _rring(cx, cy, tx - wall, ty - wall, z1, radius - wall / 2),
             _rring(cx, cy, bx - wall, by - wall, z0 + 0.02, radius - wall / 2)]
    inside = lining or colour
    kit.skin(p, rings, [colour] * 4 + [inside, colour, inside])


def _spray(p, at, colour, head=RED, scale=1.0):
    """A trigger bottle, about 0.27 m high, nozzle toward -Y."""
    x, y, z = at
    s = scale

    def oval(t, hu, hv):
        return (z + t * s, hu * s, hv * s, x, y)

    fl.tube(p, colour, "z", [oval(0.0, 0.040, 0.030), oval(0.012, 0.048, 0.036), oval(0.13, 0.048, 0.036),
                             oval(0.17, 0.034, 0.027), oval(0.215, 0.018, 0.018)], n=8)
    fl.tube(p, WHITE, "z", [oval(0.04, 0.0497, 0.0377), oval(0.11, 0.0497, 0.0377)], n=8)
    lathe(p, head, [(z + 0.205 * s, 0.022 * s), (z + 0.228 * s, 0.022 * s)], centre=(x, y), n=6)
    block(p, head, (x - 0.017 * s, y - 0.055 * s, z + 0.224 * s), (x + 0.017 * s, y + 0.035 * s, z + 0.268 * s))
    block(p, DARK, (x - 0.008 * s, y - 0.078 * s, z + 0.244 * s), (x + 0.008 * s, y - 0.052 * s, z + 0.262 * s))
    sweep(p, DARK, [(x, y - 0.035 * s, z + 0.228 * s), (x, y - 0.05 * s, z + 0.19 * s), (x, y - 0.044 * s, z + 0.158 * s)],
          0.0065 * s, n=4)


def _bottle(p, at, colour, radius=0.04, height=0.22, cap=WHITE):
    """A plain round cleaner bottle with a screw cap."""
    x, y, z = at
    lathe(p, colour, [(z, radius * 0.86), (z + 0.012, radius), (z + height * 0.68, radius), (z + height * 0.82, radius * 0.42),
                      (z + height * 0.9, radius * 0.42)], centre=(x, y), n=8)
    lathe(p, cap, [(z + height * 0.88, radius * 0.52), (z + height, radius * 0.52)], centre=(x, y), n=8)


def _jug(p, at, colour, cap="paint_white", scale=1.0, label=True):
    """A one-gallon cleaner jug: square shouldered body, a carrying handle with a hole and a screw cap."""
    x, y, z = at
    s = scale

    def ring(t, hu, hv):
        return kit.ring("z", z + t * s, kit.rrect(x - hu * s, x + hu * s, y - hv * s, y + hv * s, 0.022 * s, seg=1))

    kit.skin(p, [ring(0.0, 0.074, 0.050), ring(0.012, 0.085, 0.060), ring(0.205, 0.085, 0.060), ring(0.248, 0.052, 0.038)],
             colour)
    lathe(p, colour, [(z + 0.243 * s, 0.026 * s), (z + 0.272 * s, 0.026 * s)], centre=(x - 0.028 * s, y), n=10)
    lathe(p, cap, [(z + 0.268 * s, 0.031 * s), (z + 0.298 * s, 0.031 * s)], centre=(x - 0.028 * s, y), n=10)
    handle = [(x - 0.01 * s, y, z + 0.256 * s), (x + 0.02 * s, y, z + 0.287 * s), (x + 0.058 * s, y, z + 0.272 * s),
              (x + 0.062 * s, y, z + 0.22 * s)]
    sweep(p, colour, handle, 0.012 * s, n=6)
    if label:
        front = y - 0.0612 * s
        kit.painted(p, WHITE, kit.rrect(x - 0.062 * s, x + 0.062 * s, z + 0.045 * s, z + 0.17 * s, 0.01 * s, seg=1),
                    [(RED, kit.rrect(x - 0.045 * s, x + 0.045 * s, z + 0.12 * s, z + 0.152 * s, 0.006 * s, seg=1)),
                     (BLUE, lib.dot(x, z + 0.085 * s, 0.022 * s, n=8))],
                    lambda u, v: (u, front, v), (0, -1, 0), depth=(0, 0.004, 0))


def _roll(p, at, radius=0.055, height=0.10, core=0.022, n=8):
    """A paper roll standing on its end, with its cardboard tube."""
    x, y, z = at
    spots = ((core, z), (radius, z), (radius, z + height), (core + 0.006, z + height), (core, z + height))
    rings = [kit.ring("z", h, kit.oval(x, y, r, r, n=n)) for r, h in spots]
    kit.skin(p, rings, [PAPER, PAPER, PAPER, CORE, CORE], loop=True)


def _wheel(p, at, radius, width, axis="x"):
    """A plain wheel turning round an axle along `axis`."""
    kit.disc(p, RUBBER, at, radius, width, n=12, axis=axis)
    kit.disc(p, STEEL, at, radius * 0.45, width + 0.008, n=8, axis=axis)


# ---- the janitor's cart -----------------------------------------------------------------------------------------------------------

def _cart_base(p):
    fl.prism(p, GRAY, fl.chamfered(0, 0, 0.625, 0.235, 0.05), 0.17, 0.205, bevel=0.008)
    outline = fl.chamfered(-0.413, 0, 0.207, 0.228, 0.04)
    fl.frame(p, GRAY, outline, fl.inset(fl.counter_clockwise(outline), 0.022), 0.2, 0.245, bevel=0.005)
    for y in (-0.165, 0.165):
        lib.caster(p, -0.53, y, 0.175, radius=0.055, yaw=105 if y > 0 else 80)
    sweep(p, DARK, [(0.44, -0.248, 0.1), (0.44, 0.248, 0.1)], 0.011, n=6)
    for s in (-1, 1):
        _wheel(p, (0.44, s * 0.254, 0.1), 0.1, 0.032, axis="y")
        block(p, DARK, (0.415, s * 0.2 - 0.02, 0.09), (0.465, s * 0.2 + 0.02, 0.175))


def _cart_body(p):
    for x, top in ((-0.2, 0.93), (0.24, 0.975)):
        outer = kit.rrect(-0.232, 0.232, 0.195, top, 0.05, seg=1)
        hole = kit.rrect(-0.14, 0.14, 0.68, top - 0.14, 0.04, seg=1)
        kit.frame(p, GRAY, outer, hole, "x", x - 0.017, x + 0.017, bev=0.006)
    for z in (0.53, 0.86):
        block(p, GRAY, (-0.19, -0.225, z), (0.23, 0.225, z + 0.028), cut=0.01)
        lip = fl.chamfered(0.02, 0, 0.205, 0.226, 0.02)
        fl.frame(p, GRAY, lip, fl.inset(fl.counter_clockwise(lip), 0.014), z + 0.022, z + 0.06, bevel=0.004)
    handle = [(0.24, -0.19, 0.95), (0.31, -0.19, 1.0), (0.31, 0.19, 1.0), (0.24, 0.19, 0.95)]
    lib.bent_tube(p, DARK, handle, 0.014, bend=0.05, n=6)


def _cart_bag(p):
    for y in (-0.21, 0.21):
        lib.bent_tube(p, STEEL, [(0.605, y, 0.19), (0.605, y, 0.855)], 0.014)
    hoop = [(0.262, -0.21, 0.855), (0.605, -0.21, 0.855), (0.605, 0.21, 0.855), (0.262, 0.21, 0.855)]
    lib.bent_tube(p, STEEL, hoop, 0.013, bend=0.045, closed=True)

    def ring(z, x0, x1, hy):
        return _rring((x0 + x1) / 2, 0, (x1 - x0) / 2, hy, z, 0.06)

    kit.skin(p, [ring(0.235, 0.34, 0.53, 0.11), ring(0.27, 0.30, 0.575, 0.165), ring(0.52, 0.262, 0.622, 0.218),
                 ring(0.862, 0.268, 0.597, 0.203), ring(0.862, 0.278, 0.587, 0.193), ring(0.52, 0.274, 0.608, 0.205),
                 ring(0.30, 0.32, 0.555, 0.148)], YELLOW)


def _cart_supplies(p):
    _jug(p, (-0.085, -0.09, 0.205), BLUE)
    _jug(p, (0.11, 0.09, 0.205), GREEN, cap=DARK, label=False)
    _spray(p, (-0.11, -0.12, 0.555), PALE)
    _spray(p, (0.0, -0.14, 0.555), ORANGE, head=DARK)
    _bottle(p, (0.12, -0.12, 0.555), GREEN, height=0.24)
    _roll(p, (-0.07, 0.11, 0.555), radius=0.052)
    _roll(p, (-0.09, 0.0, 0.885), radius=0.062, height=0.19, core=0.024)
    _bottle(p, (0.07, -0.1, 0.885), RED, radius=0.032, height=0.17)
    _spray(p, (0.13, 0.08, 0.885), PALE, head=BLUE, scale=0.85)


def _cart_tools(p):
    """A short broom and a duster held by clips on the back of the end walls."""
    for x, wall in ((-0.2, 0.232), (0.24, 0.232)):
        for z in (0.42, 0.78):
            block(p, DARK, (x - 0.02, wall - 0.008, z), (x + 0.02, wall + 0.04, z + 0.035), cut=0.008)
    sweep(p, WOOD, [(-0.2, 0.255, 0.27), (-0.2, 0.255, 1.04)], 0.012, n=8)
    block(p, RED, (-0.29, 0.234, 0.255), (-0.11, 0.276, 0.3), cut=0.01)
    prism(p, YELLOW, [(-0.29, 0.175), (-0.11, 0.175), (-0.125, 0.262), (-0.275, 0.262)], 0.24, 0.27, plane="y")
    sweep(p, BLUE, [(0.24, 0.255, 0.3), (0.24, 0.255, 0.88)], 0.011, n=8)
    cloth.tube(p, DARK, [(0.24, 0.255, 0.28), (0.24, 0.255, 0.34)], 0.015, n=8)
    lathe(p, PALE, [(0.87, 0.016), (0.9, 0.04), (0.93, 0.025), (0.96, 0.043), (0.99, 0.024), (1.015, 0.034), (1.045, 0.006)],
          centre=(0.24, 0.255), n=9)


@piece("JanitorCart01")
def janitor_cart():
    p = lib.Prop("SL_JanitorCart_01")
    _cart_base(p)
    _cart_body(p)
    _cart_bag(p)
    _cart_supplies(p)
    _cart_tools(p)
    return p


# ---- floor polisher ---------------------------------------------------------------------------------------------------------------

LEAN = 21 * pi / 180
PIVOT = Vector((0.0, 0.14, 0.18))
UPWAY = Vector((0.0, sin(LEAN), cos(LEAN)))
BEHIND = Vector((0.0, cos(LEAN), -sin(LEAN)))


def _along(t, back=0.0, x=0.0):
    """A point `t` up the leaning handle, `back` behind its axis (toward +Y)."""
    return PIVOT + UPWAY * t + BEHIND * back + Vector((x, 0, 0))


def _polisher_base(p):
    lathe(p, BRISTLE, [(0.0, 0.2), (0.012, 0.21), (0.045, 0.21)], n=16)
    lathe(p, RUBBER, [(0.035, 0.232), (0.045, 0.238), (0.072, 0.238), (0.082, 0.228)], n=16)
    lathe(p, BLUE, [(0.06, 0.226), (0.11, 0.222), (0.135, 0.185), (0.148, 0.12)], n=16)
    lathe(p, STEEL, [(0.14, 0.115), (0.22, 0.115), (0.25, 0.095), (0.29, 0.085), (0.31, 0.05)], centre=(0, -0.02), n=14)
    lathe(p, DARK, [(0.165, 0.118), (0.19, 0.118)], centre=(0, -0.02), n=14)
    lathe(p, DARK, [(0.305, 0.03), (0.325, 0.03)], centre=(0, -0.02), n=8)
    sweep(p, ORANGE, [PIVOT + Vector((0, 0.004, 0.022)), (0.0, 0.1, 0.215), (0.0, 0.075, 0.205)], 0.0085, n=6)
    for s in (-1, 1):
        sweep(p, DARK, [(s * 0.12, 0.13, 0.13), (s * 0.155, 0.245, 0.058)], 0.016, n=6)
        _wheel(p, (s * 0.16, 0.25, 0.055), 0.055, 0.042)
        block(p, BLUE, (s * 0.082 - 0.012, 0.11, 0.12), (s * 0.082 + 0.012, 0.165, 0.2), cut=0.006)
    sweep(p, STEEL, [(-0.17, 0.25, 0.055), (0.17, 0.25, 0.055)], 0.008, n=6)


# each turn of the cord: how low it hangs up the handle, its half width, how far it sits off the middle and its lean (degrees)
CORD_LOOPS = ((0.50, 0.052, -0.008, 5), (0.465, 0.066, 0.01, -6), (0.44, 0.048, 0.004, 3), (0.485, 0.074, -0.006, -3))


def _loop(low, high, wide, shift, tilt, back, count=12):
    """One rounded turn of cord from `low` to `high` up the handle, leaning `tilt` degrees about its upper end."""
    half, lean = (high - low) / 2, tilt * pi / 180
    points = []
    for i in range(count):
        a = 2 * pi * i / count
        u, t = wide * cos(a), half * sin(a) - half
        points.append(_along(high + u * sin(lean) + t * cos(lean), back, shift + u * cos(lean) - t * sin(lean)))
    return points


def _cord_coil(p):
    """The cord wound in loops round two hooks on the back of the handle."""
    for t, turn in ((0.52, -1), (0.88, 1)):
        sweep(p, DARK, [_along(t, 0.012), _along(t, 0.078), _along(t + 0.05 * turn, 0.09)], 0.009, n=6)
    for k, (low, wide, shift, tilt) in enumerate(CORD_LOOPS):
        sweep(p, ORANGE, _loop(low, 0.899 + 0.002 * k, wide, shift, tilt, 0.044 + 0.011 * k), 0.0085, n=4, closed=True)
    sweep(p, ORANGE, [_along(0.455, 0.066), _along(0.34, 0.072), _along(0.16, 0.045), PIVOT + Vector((0, 0.004, 0.022))], 0.0085, n=6)


def _polisher_handle(p):
    kit.disc(p, DARK, PIVOT, 0.018, 0.19, n=8, axis="x")
    for s in (-1, 1):
        sweep(p, STEEL, [PIVOT + Vector((s * 0.052, 0, 0)), _along(0.07, x=s * 0.052), _along(0.18 + s * 0.012)], 0.016, n=6)
    sweep(p, STEEL, [_along(0.15), _along(0.99)], 0.02, n=8)
    sweep(p, DARK, [_along(0.96, x=-0.21), _along(1.0, x=-0.11), _along(1.0, x=0.11), _along(0.96, x=0.21)], 0.016, n=8)
    for s in (-1, 1):
        sweep(p, RUBBER, [_along(0.96, x=s * 0.208), _along(0.91, x=s * 0.262)], 0.023, n=8)
        sweep(p, DARK, [_along(0.985, -0.022, s * 0.05), _along(0.93, -0.052, s * 0.17)], 0.009, n=6)
    center = _along(0.93, -0.025)
    block(p, BLUE, (center.x - 0.06, center.y - 0.035, center.z - 0.045), (center.x + 0.06, center.y + 0.035, center.z + 0.045),
          cut=0.012)
    _cord_coil(p)


@piece("FloorPolisher01")
def floor_polisher():
    """A single-disc polisher: brush and skirt, motor dome, two transport wheels, a handle that tilts and carries the cord."""
    p = lib.Prop("SL_FloorPolisher_01")
    _polisher_base(p)
    with p.part("Handle", pivot=PIVOT, kind="hinge", axis="x", limit=-38):
        _polisher_handle(p)
    return p


# ---- walk-behind scrubber ---------------------------------------------------------------------------------------------------------

def _scrub_head(p):
    center = (0.0, -0.30)
    lathe(p, BRISTLE, [(0.0, 0.245), (0.012, 0.255), (0.05, 0.255)], centre=center, n=16)
    lathe(p, RUBBER, [(0.04, 0.29), (0.05, 0.298), (0.075, 0.298), (0.085, 0.285)], centre=center, n=16)
    lathe(p, DARK, [(0.065, 0.28), (0.12, 0.27), (0.15, 0.22)], centre=center, n=16)
    lathe(p, STEEL, [(0.14, 0.09), (0.18, 0.08)], centre=(0, -0.42), n=10)


def _scrub_body(p):
    block(p, DARK, (-0.2, -0.36, 0.11), (0.2, 0.36, 0.2), cut=0.03)
    prism(p, TEAL, [(-0.35, 0.19), (0.40, 0.19), (0.40, 0.56), (-0.22, 0.56), (-0.35, 0.44)], -0.235, 0.235, bevel=0.02,
          plane="x")
    for s in (-1, 1):
        _wheel(p, (s * 0.266, 0.27, 0.12), 0.12, 0.062)
    _vessel(p, GRAY, (0.0, 0.04), (0.215, 0.235, 0.225, 0.25), 0.55, 0.80, wall=0.015, radius=0.06, lining=DARK)
    block(p, MURK, (-0.205, -0.2, 0.565), (0.205, 0.27, 0.63))
    kit.disc(p, DARK, (-0.238, -0.1, 0.34), 0.05, 0.016, n=10, axis="x")


def _scrub_console(p):
    for s in (-1, 1):
        lib.bent_tube(p, DARK, [(s * 0.19, 0.36, 0.45), (s * 0.19, 0.44, 0.7), (s * 0.205, 0.52, 1.02)], 0.018, bend=0.1, n=8)
    sweep(p, RUBBER, [(-0.25, 0.52, 1.02), (0.25, 0.52, 1.02)], 0.024, n=8)
    block(p, TEAL, (-0.2, 0.39, 0.77), (0.2, 0.49, 0.9), cut=0.025)
    for x, colour in ((-0.11, RED), (0.0, GREEN), (0.11, YELLOW)):
        kit.disc(p, colour, (x, 0.44, 0.9), 0.024, 0.016, n=10, axis="z")
    block(p, TEAL, (-0.18, 0.36, 0.45), (0.18, 0.44, 0.5), cut=0.012)


def _scrub_squeegee(p):
    arc = [Vector((0.30 * k / 4, 0.57 - 0.07 * (k / 4) ** 2, 0.0)) for k in range(-4, 5)]
    sweep(p, RUBBER, [a + Vector((0, 0, 0.021)) for a in arc], 0.0295, n=4)
    sweep(p, STEEL, [a + Vector((0, 0, 0.055)) for a in arc], 0.022, n=4)
    for s in (-1, 1):
        sweep(p, DARK, [(s * 0.14, 0.34, 0.17), (s * 0.15, 0.56, 0.06)], 0.018, n=6)
    lib.bent_tube(p, RUBBER, [(0.0, 0.56, 0.06), (0.02, 0.57, 0.3), (0.12, 0.47, 0.5), (0.12, 0.27, 0.72)], 0.028,
                  bend=0.12, n=8, seg=4)


@piece("FloorScrubber01")
def floor_scrubber():
    """A walk-behind scrubber: scrub head, solution tank, open recovery tank under a hinged lid, console and squeegee."""
    p = lib.Prop("SL_FloorScrubber_01")
    _scrub_head(p)
    _scrub_body(p)
    _scrub_console(p)
    _scrub_squeegee(p)
    pivot = (0.0, 0.292, 0.813)
    for x in (-0.14, 0.14):
        block(p, DARK, (x - 0.03, 0.268, 0.775), (x + 0.03, 0.296, 0.806))
    with p.part("Lid", pivot=pivot, kind="hinge", axis="x", limit=-85):
        fl.prism(p, TEAL, fl.chamfered(0, 0.04, 0.228, 0.253, 0.055), 0.798, 0.835, bevel=0.01)
        block(p, DARK, (-0.07, -0.225, 0.81), (0.07, -0.19, 0.848), cut=0.008)
        kit.disc(p, DARK, pivot, 0.012, 0.36, n=8, axis="x")
    return p


# ---- mop bucket, mop, broom and pan -----------------------------------------------------------------------------------------------

def _bucket_tub(p):
    _vessel(p, YELLOW, (0, 0), (0.19, 0.13, 0.232, 0.165), 0.07, 0.40, wall=0.012, radius=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lib.caster(p, sx * 0.14, sy * 0.085, 0.077, radius=0.028, yaw=sx * sy * 30)
    water = kit.rrect(-0.201, 0.201, -0.139, 0.139, 0.045, seg=2)
    kit.painted(p, MURK, water, [("fur_grey", kit.oval(-0.09, -0.03, 0.07, 0.045, n=9)), (PAPER, lib.dot(-0.11, -0.02, 0.012)),
                                 (PAPER, lib.dot(-0.075, -0.045, 0.008)), ("fur_grey", kit.oval(0.02, 0.07, 0.05, 0.03, n=8))],
                lambda u, v: (u, v, 0.27), (0, 0, 1), depth=(0, 0, -0.02))


def _slotted(p, x0, x1, z0, z1, y):
    """A side wall of the wringer, with drain slots, its inner face at y."""
    outline = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    holes = [(None, kit.rrect(x0 + 0.02, x1 - 0.02, z0 + 0.03 + k * 0.045, z0 + 0.048 + k * 0.045, 0.006, seg=1))
             for k in range(3)]
    out = 1 if y > 0 else -1
    kit.painted(p, YELLOW, outline, holes, lambda u, v: (u, y + out * 0.014, v), (0, out, 0), depth=(0, -out * 0.014, 0))


def _wringer_cage(p):
    for s in (-1, 1):
        _slotted(p, 0.065, 0.232, 0.37, 0.545, s * 0.108)
        block(p, YELLOW, (0.17, s * 0.13 - 0.02, 0.388), (0.245, s * 0.13 + 0.02, 0.425), cut=0.008)
        block(p, DARK, (0.14, s * 0.115 - 0.009, 0.535), (0.19, s * 0.115 + 0.009, 0.6), cut=0.005)
    for k in range(5):
        block(p, YELLOW, (0.064, -0.11, 0.372 + k * 0.038), (0.08, 0.11, 0.396 + k * 0.038))
    block(p, YELLOW, (0.215, -0.11, 0.37), (0.232, 0.11, 0.545), cut=0.006)


@piece("MopBucket01")
def mop_bucket():
    """A yellow bucket on four casters with dirty water and a side-press wringer whose lever really moves."""
    p = lib.Prop("SL_MopBucket_01")
    _bucket_tub(p)
    _wringer_cage(p)
    pivot = (0.165, 0.0, 0.577)
    with p.part("Wringer", pivot=pivot, kind="hinge", axis="y", limit=38):
        kit.disc(p, STEEL, pivot, 0.013, 0.258, n=8, axis="y")
        sweep(p, STEEL, [pivot, (0.195, 0.0, 0.66), (0.265, 0.0, 0.89)], 0.015, n=8)
        sweep(p, RUBBER, [(0.248, 0.0, 0.834), (0.276, 0.0, 0.928)], 0.023, n=8)
        sweep(p, STEEL, [pivot, (0.19, 0.0, 0.495)], 0.014, n=6)
        block(p, DARK, (0.178, -0.092, 0.4), (0.196, 0.092, 0.52), cut=0.006)
    return p


def _strand(p, k, count):
    a = 2 * pi * k / count + (0.11 if k % 2 else 0.0)
    reach = 0.19 if k % 3 else 0.245
    out = Vector((cos(a), sin(a), 0))
    side = Vector((-out.y, out.x, 0)) * (0.022 if k % 2 else -0.018)
    path = [out * 0.026 + Vector((0, 0, 0.135)), out * 0.075 + side + Vector((0, 0, 0.08)),
            out * (reach * 0.66) - side + Vector((0, 0, 0.02)), out * reach + side * 0.4 + Vector((0, 0, 0.0145))]
    sweep(p, "linen" if k % 4 else "cream", path, [0.018, 0.0165, 0.0155, 0.014], n=4)


def _tip(p, degrees, pivot):
    """Turn everything built so far about the X axis through `pivot`, so that its top moves toward +Y (the wall)."""
    move = Matrix.Translation(pivot) @ Matrix.Rotation(radians(-degrees), 4, "X") @ Matrix.Translation([-c for c in pivot])
    for bm in p.parts.values():
        bm.transform(move)


def _to_wall(p):
    """Slide the whole piece along Y until its rearmost point, the handle's top, touches the wall plane y = 0."""
    back = max(v.co.y for bm in p.parts.values() for v in bm.verts)
    for bm in p.parts.values():
        bm.transform(Matrix.Translation((0, -back, 0)))


@piece("Mop01")
def mop():
    """A string mop, strands spread on the floor; lean it on a wall: the handle's top touches y = 0."""
    p = lib.Prop("SL_Mop_01")
    lathe(p, "linen", [(0.075, 0.02), (0.1, 0.05), (0.145, 0.036)], n=10)
    lathe(p, BLUE, [(0.128, 0.045), (0.14, 0.052), (0.175, 0.052), (0.215, 0.022), (0.25, 0.019)], n=10)
    sweep(p, WOOD, [(0, 0, 0.23), (0, 0, 1.44)], 0.0165, n=8)
    lathe(p, BLUE, [(1.39, 0.0185), (1.47, 0.0185), (1.49, 0.01)], n=8)
    _tip(p, 13.0, (0.0, 0.0, 0.135))
    count = 22
    for k in range(count):
        _strand(p, k, count)
    _to_wall(p)
    return p


@piece("PushBroom01")
def push_broom():
    """A wide push broom on its bristles, two braces on the handle; lean it on a wall: the handle's top touches y = 0."""
    p = lib.Prop("SL_PushBroom_01")
    for k in range(14):
        x = -0.291 + k * 0.0448
        d = 0.038 if k % 2 else 0.033
        prism(p, BRISTLE, [(x - 0.024, 0.0), (x + 0.024, 0.0), (x + 0.0226, 0.062), (x - 0.0226, 0.062)], -d, d, plane="y")
    block(p, GREEN, (-0.318, -0.04, 0.055), (0.318, 0.04, 0.105), cut=0.014)
    base = Vector((0, 0.0, 0.09))
    top = base + Vector((0, sin(radians(20)), cos(radians(20)))) * 1.35
    way = (top - base).normalized()
    cloth.tube(p, DARK, [base, base + way * 0.13], 0.026, n=8)
    cloth.tube(p, WOOD, [base + way * 0.08, top], 0.017, n=8)
    cloth.tube(p, GREEN, [top - way * 0.1, top + way * 0.012], 0.02, n=8)
    joint = base + way * 0.36
    for s in (-1, 1):
        sweep(p, STEEL, [(s * 0.16, 0.012, 0.098), joint], 0.0075, n=6)
    cloth.tube(p, DARK, [joint - way * 0.022, joint + way * 0.022], 0.024, n=8)
    _to_wall(p)
    return p


@piece("LobbyPan01")
def lobby_pan():
    """An upright lobby dustpan: an open box with a low front lip, a hood over its back and a long handle."""
    p = lib.Prop("SL_LobbyPan_01")
    prism(p, RUBBER, [(-0.185, 0.0), (-0.125, 0.0), (-0.125, 0.016), (-0.185, 0.004)], -0.15, 0.15, plane="x")
    block(p, RED, (-0.149, -0.128, 0.0), (0.149, 0.127, 0.016))
    for s in (-1, 1):
        prism(p, RED, [(-0.133, 0.006), (0.133, 0.006), (0.133, 0.266), (0.01, 0.266), (-0.133, 0.055)], s * 0.136, s * 0.152,
              bevel=0.004, plane="x")
        _wheel(p, (s * 0.162, 0.1, 0.032), 0.032, 0.02)
    block(p, RED, (-0.146, 0.114, 0.009), (0.146, 0.13, 0.263))
    block(p, RED, (-0.144, 0.01, 0.245), (0.144, 0.122, 0.261))
    block(p, DARK, (-0.04, 0.085, 0.256), (0.04, 0.135, 0.29), cut=0.008)
    cloth.tube(p, STEEL, [(0, 0.11, 0.28), (0, 0.11, 0.9)], 0.0145, n=8)
    cloth.tube(p, RUBBER, [(0, 0.11, 0.86), (0, 0.11, 0.99)], 0.022, n=8)
    lib.lib.sweep(p, DARK, [(0, 0.11, 0.98), (0, 0.11, 1.0)], 0.013, n=8)
    return p


# ---- wet floor signs --------------------------------------------------------------------------------------------------------------

def _figure(cu, cv, s=1.0, ink=BLACK, base=YELLOW):
    """A warning triangle with a person slipping in it, as marks for appliance_kit.painted."""
    def at(u, v):
        return (cu + u * s, cv + v * s)

    def bar(a, b, width=0.02):
        return (ink, lib.line(at(*a), at(*b), width * s))

    tri_out = [at(-0.128, -0.115), at(0.128, -0.115), at(0.0, 0.147)]
    tri_in = [at(-0.108, -0.102), at(0.108, -0.102), at(0.0, 0.12)]
    marks = [(ink, tri_out), (base, tri_in), (ink, lib.dot(*at(0.026, 0.038), 0.015 * s, n=8))]
    marks += [bar((0.012, 0.016), (-0.014, -0.032), 0.022), bar((0.01, 0.008), (0.047, -0.01), 0.012),
              bar((0.006, 0.008), (-0.036, 0.022), 0.012), bar((-0.014, -0.032), (0.02, -0.05), 0.015),
              bar((0.02, -0.05), (0.05, -0.036), 0.015), bar((-0.014, -0.032), (-0.038, -0.058), 0.015),
              bar((-0.038, -0.058), (-0.024, -0.082), 0.015), bar((-0.062, -0.091), (0.06, -0.091), 0.008)]
    return marks


BOARD_H, BOARD_W, SPLAY = 0.62, 0.30, 16 * pi / 180
APEX = BOARD_H * cos(SPLAY) + 0.004


def _sign_board(p, side):
    """One board of the A: `side` -1 is the front one. It hangs from the hinge at the top and carries the picture and a hand slot."""
    outline = kit.rrect(-BOARD_W / 2, BOARD_W / 2, -BOARD_H, 0.0, 0.028, seg=2)
    slot = (None, kit.rrect(-0.055, 0.055, -0.09, -0.056, 0.015, seg=2))
    marks = [slot, *_figure(0.0, -0.3), (BLACK, kit.rrect(-0.11, 0.11, -0.5, -0.475, 0.006, seg=1))]
    facing = Vector((0, side * cos(SPLAY), sin(SPLAY)))

    def place(u, v):
        return (-side * u, side * (0.013 - v * sin(SPLAY)), APEX + v * cos(SPLAY))

    kit.painted(p, YELLOW, outline, marks, place, facing, depth=tuple(-facing * 0.013))


def _hinge_rod(p):
    kit.disc(p, DARK, (0, 0, APEX + 0.004), 0.015, BOARD_W * 0.94, n=8, axis="x")


@piece("WetFloorSign01")
def a_frame_sign():
    """A folding A-frame: the back board swings on the hinge at the top until it lies against the front one."""
    p = lib.Prop("SL_WetFloorSign_01")
    _sign_board(p, -1)
    _hinge_rod(p)
    with p.part("Leg", pivot=(0, 0.007, APEX + 0.004), kind="hinge", axis="x", limit=-31.5):
        _sign_board(p, 1)
    return p


def _pyramid(half, z):
    return [Vector((-half, -half, z)), Vector((half, -half, z)), Vector((half, half, z)), Vector((-half, half, z))]


def _cone_face(p, out, shape):
    """The picture and band on the cone face that looks along `out`; `shape` is (low half, high half, bottom z, top z)."""
    low, high, z0, z1 = shape
    slope = (low - high) / (z1 - z0)
    rise = Vector((slope, 1)).normalized()
    across = Vector((-out.y, out.x, 0))

    def half(v):
        return low - (v - z0) * slope - 0.006

    def place(u, v):
        return out * (half(v) + 0.0075) + across * u + Vector((0, 0, v))

    outline = [(-half(0.07), 0.07), (half(0.07), 0.07), (half(0.66), 0.66), (-half(0.66), 0.66)]
    band = [(-half(0.55), 0.55), (half(0.55), 0.55), (half(0.6), 0.6), (-half(0.6), 0.6)]
    marks = [*_figure(0.0, 0.3, s=0.72), (RED, band)]
    kit.painted(p, YELLOW, outline, marks, place, out * rise.y + Vector((0, 0, rise.x)), depth=tuple(-out * 0.004))


@piece("WetFloorSign02")
def cone_sign():
    """A square warning cone: a heavy foot, a tapered body with the picture on all four faces and a grip knob."""
    p = lib.Prop("SL_WetFloorSign_02")
    low, high, z0, z1 = 0.135, 0.034, 0.035, 0.72
    fl.prism(p, "black_b", fl.chamfered(0, 0, 0.17, 0.17, 0.04), 0.0, 0.04, bevel=0.01)
    fl.skin(p, YELLOW, [_pyramid(low, z0), _pyramid(high, z1)])
    fl.skin(p, DARK, [_pyramid(high + 0.006, z1 - 0.01), _pyramid(high + 0.006, z1 + 0.012), _pyramid(0.015, z1 + 0.03)])
    for out in (Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0))):
        _cone_face(p, out, (low, high, z0, z1))
    return p


@piece("WetFloorSign03")
def fallen_sign():
    """The A-frame knocked over: lying on its back board, the front one and its picture facing up."""
    p = lib.Prop("SL_WetFloorSign_03")
    _sign_board(p, -1)
    _sign_board(p, 1)
    _hinge_rod(p)
    turn = -(pi / 2 + SPLAY)
    spin = 204 * pi / 180                   # the hinge end toward the thumbnail camera (front right), so the upper picture faces it
    verts = [v for bm in p.parts.values() for v in bm.verts]
    for v in verts:
        x, y, z = v.co
        y, z = y * cos(turn) - z * sin(turn), y * sin(turn) + z * cos(turn)
        v.co = Vector((x * cos(spin) - y * sin(spin), x * sin(spin) + y * cos(spin), z))
    lows = [min(v.co[i] for v in verts) for i in range(3)]
    highs = [max(v.co[i] for v in verts) for i in range(2)]
    shift = Vector((-(lows[0] + highs[0]) / 2, -(lows[1] + highs[1]) / 2, -lows[2]))
    for v in verts:
        v.co += shift
    return p


# ---- slop sink --------------------------------------------------------------------------------------------------------------------

def _sink_tap(p):
    """The wall-type faucet on the splash sheet: two handles, a spout and a hose that hangs into the basin."""
    y = 0.286
    for x in (-0.09, 0.09):
        kit.disc(p, STEEL, (x, y - 0.01, 0.78), 0.028, 0.03, n=10)
        cloth.tube(p, STEEL, [(x, y - 0.02, 0.78), (x, y - 0.075, 0.78)], 0.012, n=8)
        for a, b in (((-0.038, 0, 0), (0.038, 0, 0)), ((0, 0, -0.038), (0, 0, 0.038))):
            mid = Vector((x, y - 0.072, 0.78))
            sweep(p, RED if x < 0 else BLUE, [mid + Vector(a), mid + Vector(b)], 0.0085 if a[0] else 0.0072, n=6)
    sweep(p, STEEL, [(-0.09, y - 0.035, 0.78), (0.09, y - 0.035, 0.78)], 0.015, n=8)
    spout = [(0.0, y - 0.035, 0.78), (0.0, y - 0.15, 0.8), (0.0, y - 0.22, 0.75), (0.0, y - 0.225, 0.70)]
    sweep(p, STEEL, spout, 0.017, n=8)
    hose = [(0.0, y - 0.225, 0.715), (0.0, y - 0.23, 0.5), (0.02, y - 0.28, 0.27), (0.11, y - 0.38, 0.12),
            (0.04, y - 0.47, 0.095), (-0.1, y - 0.42, 0.095), (-0.12, y - 0.3, 0.092)]
    lib.bent_tube(p, TEAL, hose, 0.0165, bend=0.09, n=8, seg=3)
    cloth.tube(p, DARK, [(0.0, y - 0.225, 0.721), (0.0, y - 0.226, 0.66)], 0.022, n=8)


@piece("SlopSink01")
def slop_sink():
    """A low floor basin with a splash sheet on its back rim, a faucet, a hose and a mop hanger."""
    p = lib.Prop("SL_SlopSink_01")
    _vessel(p, "concrete", (0, 0), (0.31, 0.31, 0.32, 0.32), 0.0, 0.27, wall=0.05, radius=0.07)
    fl.frame(p, STEEL, fl.chamfered(0, 0, 0.323, 0.323, 0.045), fl.chamfered(0, 0, 0.27, 0.27, 0.03), 0.268, 0.284, bevel=0.004)
    kit.disc(p, STEEL, (0.02, -0.02, 0.022), 0.05, 0.012, n=12, axis="z")
    for x in (-0.018, 0.018):
        block(p, DARK, (0.02 + x - 0.006, -0.055, 0.024), (0.02 + x + 0.006, 0.015, 0.03))
    block(p, STEEL, (-0.32, 0.284, 0.22), (0.32, 0.316, 1.3), cut=0.01)
    _sink_tap(p)
    block(p, DARK, (-0.26, 0.262, 1.14), (0.26, 0.29, 1.19), cut=0.008)
    for x in (-0.18, 0.0, 0.18):
        for s in (-1, 1):
            block(p, RUBBER, (x + s * 0.029 - 0.01, 0.215, 1.145), (x + s * 0.029 + 0.01, 0.268, 1.185), cut=0.006)
    return p


# ---- shelves and supplies ---------------------------------------------------------------------------------------------------------

def _shelf_frame(p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            block(p, DARK, (sx * 0.45 - 0.018, sy * 0.19 - 0.018, 0.0), (sx * 0.45 + 0.018, sy * 0.19 + 0.018, 1.8), cut=0.006)
    for z in (0.12, 0.64, 1.14, 1.64):
        block(p, STEEL, (-0.445, -0.185, z), (0.445, 0.185, z + 0.012))
        rim = [(-0.455, -0.2), (0.455, -0.2), (0.455, 0.2), (-0.455, 0.2)]
        fl.frame(p, STEEL, rim, fl.inset(rim, 0.014), z - 0.022, z + 0.018, bevel=0.003)
    for side in (-1, 1):
        y = 0.19 + side * 0.007
        sweep(p, DARK, [(side * 0.44, y, 0.2), (-side * 0.44, y, 1.6)], 0.006, n=4)


def _shelf_stock(p):
    _vessel(p, BLUE, (-0.25, 0.0), (0.11, 0.11, 0.14, 0.135), 0.132, 0.40, wall=0.008, radius=0.06)
    sweep(p, STEEL, [(-0.385, 0.0, 0.37), (-0.34, -0.11, 0.43), (-0.16, -0.11, 0.43), (-0.115, 0.0, 0.37)], 0.006, n=5)
    for x, colour in ((0.06, GREEN), (0.28, ORANGE)):
        _jug(p, (x, -0.02, 0.132), colour, scale=1.15, label=x < 0.1)
    for k, colour in enumerate((PALE, ORANGE, PALE)):
        _spray(p, (-0.33 + k * 0.125, -0.06, 0.652), colour, head=(RED, DARK, BLUE)[k])
    for k, colour in enumerate((RED, BLUE, GREEN)):
        _bottle(p, (0.09 + k * 0.095, -0.08 + 0.06 * (k % 2), 0.652), colour, height=0.24 + 0.02 * (k % 3))
    for x in (-0.33, -0.215, -0.1):
        _roll(p, (x, -0.05, 1.152))
    for x in (-0.272, -0.157):
        _roll(p, (x, -0.05, 1.251))
    for x in (0.1, 0.25):
        _roll(p, (x, 0.0, 1.152), radius=0.068, height=0.24, core=0.024)
    block(p, CORE, (-0.38, -0.13, 1.652), (-0.06, 0.15, 1.86), cut=0.006)
    block(p, "dark_brown", (-0.245, -0.132, 1.655), (-0.195, 0.152, 1.862))
    block(p, "horn_cream", (0.02, -0.12, 1.652), (0.3, 0.14, 1.78), cut=0.006)
    _jug(p, (0.37, 0.0, 1.652), WHITE, cap=RED, scale=0.8, label=False)


@piece("JanitorShelf01")
def janitor_shelf():
    p = lib.Prop("SL_JanitorShelf_01")
    _shelf_frame(p)
    _shelf_stock(p)
    return p


@piece("SprayBottle01")
def spray_bottle():
    p = lib.Prop("SL_SprayBottle_01")
    _spray(p, (0, 0, 0), PALE)
    return p


@piece("Jug01")
def cleaner_jug():
    p = lib.Prop("SL_Jug_01")
    _jug(p, (0, 0, 0), ORANGE)
    return p


@piece("PaperRolls01")
def paper_rolls():
    """A pyramid of toilet rolls beside two paper towel rolls."""
    p = lib.Prop("SL_PaperRolls_01")
    for row, xs in enumerate(((-0.17, -0.057, 0.056), (-0.113, 0.0), (-0.057,))):
        for x in xs:
            _roll(p, (x, -0.02 + 0.004 * row, row * 0.099))
    for x, y in ((0.183, 0.03), (0.155, -0.11)):
        _roll(p, (x, y, 0.0), radius=0.066, height=0.25, core=0.022)
    return p


# ---- keys -------------------------------------------------------------------------------------------------------------------------

def _key(p, angle, colour, length, ring_radius, lift):
    """A flat key hanging outward from the split ring lying on the floor, `lift` above it so that neighbors overlap."""
    way = Vector((cos(angle), sin(angle), 0))
    side = Vector((-way.y, way.x, 0))
    start = way * (ring_radius - 0.014)

    def at(t, s):
        q = start + way * t + side * s
        return (q.x, q.y)

    head = [at(0.0, -0.012), at(0.014, -0.02), at(0.038, -0.018), at(0.048, 0.0), at(0.038, 0.018), at(0.014, 0.02)]
    hole = [at(0.007, -0.005), at(0.013, -0.009), at(0.019, -0.008), at(0.023, 0.0), at(0.019, 0.008), at(0.013, 0.009)]
    fl.frame(p, colour, head, hole, lift, lift + 0.0065)
    fl.prism(p, colour, [at(0.044, -0.0055), at(length, -0.0055), at(length + 0.01, 0.0), at(length, 0.0055),
                         at(0.044, 0.0055)], lift + 0.0005, lift + 0.006)
    for t, deep in ((0.64, 0.015), (0.84, 0.012)):
        a = length * t
        fl.prism(p, colour, [at(a, 0.004), at(a + 0.01, 0.004), at(a + 0.008, deep), at(a + 0.001, deep)], lift + 0.001,
                 lift + 0.0055)


@piece("KeyRing01")
def key_ring():
    p = lib.Prop("SL_KeyRing_01")
    radius = 0.046
    loop = [(radius * cos(2 * pi * k / 12), radius * sin(2 * pi * k / 12), 0.0085) for k in range(12)]
    sweep(p, STEEL, loop, 0.0048, n=5, closed=True)
    keys = ((-0.1, BRASS, 0.105), (0.7, STEEL, 0.09), (1.6, BRASS, 0.115), (2.5, DARK, 0.1), (3.4, STEEL, 0.095))
    for i, (angle, colour, length) in enumerate(keys):
        _key(p, angle, colour, length, radius, 0.0022 * (i % 2))
    way = Vector((cos(4.55), sin(4.55), 0))
    cloth.tube(p, STEEL, [way * 0.042 + Vector((0, 0, 0.007)), way * 0.074 + Vector((0, 0, 0.006))], 0.004, n=6)
    mid = way * 0.102
    kit.painted(p, RED, kit.rrect(mid.x - 0.028, mid.x + 0.028, mid.y - 0.034, mid.y + 0.036, 0.014, seg=2),
                [(PAPER, kit.rrect(mid.x - 0.017, mid.x + 0.017, mid.y - 0.022, mid.y + 0.006, 0.004, seg=1))],
                lambda u, v: (u, v, 0.008), (0, 0, 1), depth=(0, 0, -0.008))
    return p


def _hung_key(p, x, z, tag):
    """A key on a hook: its ring round the peg, the blade down and a colored tag."""
    y = -0.033
    cloth.hoop(p, STEEL, (x, y, z - 0.009), 0.01, 0.0025, (0, 1, 0), n=6)
    block(p, BRASS if tag in (RED, GREEN) else STEEL, (x - 0.004, y - 0.003, z - 0.065), (x + 0.004, y + 0.001, z - 0.016))
    block(p, tag, (x - 0.015, y - 0.007, z - 0.05), (x + 0.015, y - 0.002, z - 0.018))


@piece("KeyCabinet01")
def key_cabinet():
    """A shallow steel wall cabinet of hooks and tagged keys behind a door with a lock."""
    p = lib.Prop("SL_KeyCabinet_01")
    lib.carcass(p, GRAY, "horn_cream", (-0.18, -0.072, -0.23), (0.18, 0.0, 0.23), wall=0.012)
    tags = (RED, BLUE, YELLOW, GREEN, ORANGE)
    for row, z in enumerate((0.13, 0.01, -0.11)):
        block(p, DARK, (-0.165, -0.017, z - 0.006), (0.165, -0.008, z + 0.006))
        for i in range(4):
            x = -0.105 + i * 0.07
            cloth.tube(p, DARK, [(x, -0.012, z), (x, -0.04, z - 0.001)], 0.0032, n=4)
            if (i * 3 + row * 2) % 7 not in (2, 5):
                _hung_key(p, x, z, tags[(i + row * 2) % 5])
    hx, hy = -0.1793, -0.091
    for z in (-0.15, 0.15):
        lib.hinge_fixed(p, DARK, hx, hy, z, reach=0.03)
    with p.part("Door", pivot=(hx, hy, 0), kind="hinge", axis="z", limit=-115):
        kit.painted(p, GRAY, kit.rrect(-0.178, 0.18, -0.228, 0.228, 0.008, seg=1),
                    [(STEEL, kit.rrect(-0.135, 0.135, -0.18, 0.18, 0.012, seg=1)),
                     (GRAY, kit.rrect(-0.123, 0.123, -0.168, 0.168, 0.008, seg=1))],
                    lambda u, v: (u, hy + 0.007, v), (0, -1, 0), depth=(0, 0.014, 0))
        for z in (-0.15, 0.15):
            lib.hinge_leaf(p, DARK, hx, hy, z)
        kit.disc(p, STEEL, (0.15, -0.086, 0.0), 0.016, 0.012, n=10)
        block(p, BLACK, (0.147, -0.0935, -0.009), (0.153, -0.089, 0.009))
    return p


# ---- vacuum -----------------------------------------------------------------------------------------------------------------------

def _vac_tank(p):
    lathe(p, RED, [(0.085, 0.16), (0.11, 0.19), (0.43, 0.19), (0.45, 0.18)], n=16)
    lathe(p, DARK, [(0.081, 0.196), (0.13, 0.196)], n=16)
    lathe(p, DARK, [(0.435, 0.197), (0.47, 0.197)], n=16)
    lathe(p, GRAY, [(0.465, 0.183), (0.55, 0.17), (0.6, 0.12), (0.615, 0.05)], n=16)
    lib.bent_tube(p, DARK, [(-0.09, 0, 0.58), (-0.09, 0, 0.67), (0.09, 0, 0.67), (0.09, 0, 0.58)], 0.016, bend=0.04, n=8)
    for s in (-1, 1):
        block(p, STEEL, (s * 0.198 - 0.012, -0.03, 0.41), (s * 0.198 + 0.012, 0.03, 0.49), cut=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lib.caster(p, sx * 0.12, sy * 0.12, 0.092, radius=0.034, yaw=45 * sx * sy)


def _vac_hose(p):
    cloth.tube(p, DARK, [(0.0, -0.17, 0.27), (0.0, -0.225, 0.27)], 0.042, n=10)
    path = [(0.0, -0.21, 0.27), (0.0, -0.33, 0.25), (0.13, -0.4, 0.1), (0.3, -0.31, 0.07), (0.36, -0.1, 0.22),
            (0.34, 0.02, 0.58), (0.27, 0.02, 0.73), (0.243, 0.02, 0.69)]
    lib.bent_tube(p, RUBBER, path, 0.027, bend=0.09, n=8, seg=3)
    sweep(p, STEEL, [(0.243, 0.02, 0.7), (0.243, 0.02, 0.04)], 0.017, n=8)
    cloth.tube(p, DARK, [(0.243, 0.02, 0.71), (0.243, 0.02, 0.62)], 0.031, n=8)
    block(p, DARK, (0.175, -0.04, 0.34), (0.262, 0.07, 0.39), cut=0.012)
    cloth.tube(p, DARK, [(0.243, 0.02, 0.09), (0.243, 0.02, 0.03)], 0.025, n=8)
    prism(p, DARK, [(-0.04, 0.0), (0.08, 0.0), (0.08, 0.022), (0.03, 0.045), (-0.01, 0.045), (-0.04, 0.022)], 0.14, 0.346,
          bevel=0.008, plane="x")


@piece("Vacuum01")
def vacuum():
    """A canister vacuum on four casters with its hose and a wand parked in a clip on the side."""
    p = lib.Prop("SL_Vacuum_01")
    _vac_tank(p)
    _vac_hose(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "School")
