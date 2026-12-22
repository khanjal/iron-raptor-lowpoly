"""School supplies: sharpeners, pencils, cases, crayons, rulers, scissors, glue, notebooks, books, desk tools and paper.

Run:  blender --python art/scripts/school_supply.py
Sizes and parts are in docs/assets/briefs/school.md. Front is -Y; everything lies or stands on z = 0 as it does on a desk. Ruled
lines, ticks, labels and drawings are colour in the surface; there is no text. Two parts that can be painted apart use two swatches.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as ds
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, prism
import bmesh
from mathutils import Vector

WOOD, WOOD_DARK, TAN = "wood_light", "wood_dark", "tan"
YELLOW, RED, BLUE, GREEN, PURPLE, ORANGE = "paint_yellow", "label_red", "label_blue", "apple_green", "grape_purple", "basket_orange"
BANANA, GRASS, NAVY, BROWN = "banana_yellow", "grass", "navy", "dark_brown"
STEEL, IRON, BLACK, BLACK_B, RUBBER = "metal_galv", "metal_dark", "black", "black_b", "rubber"
PAPER, WHITE, LINEN, PINK, CREAM = "paper", "paint_white", "linen", "pink", "horn_cream"
PENCIL_R = 0.0048
SHADOW = "shadow"
OFFICE = "office_dark"
BINDER = "book_green"
TEXT_BLUE = "book_blue"
AMBER = "clear_brown"
MAROON = "book_red"
HINGE = "hinge"
UP = Vector((0, 0, 1))

RULED = "water_blue"
PIECES, piece = lib.registry()


# ---- shared ------------------------------------------------------------------------------------------------------------------------

def axis_frame(start, end):
    """A placement (s along, u across, v up) for a long thing running from start towards end."""
    a = Vector(start)
    d = (Vector(end) - a).normalized()
    side = UP.cross(d)
    side = side.normalized() if side.length > 1e-6 else Vector((0, 1, 0))
    up = d.cross(side)
    return lambda s, u, v: a + d * s + side * u + up * v


def hex_ring(place, s, radius, scallop=0.0):
    """Twelve points round a six-sided section at s; the corners reach `scallop` further back than the flats."""
    pts = []
    for k in range(12):
        a = pi / 6 * k
        r = radius if k % 2 == 0 else radius * cos(pi / 6)
        back = scallop if k % 2 == 0 else 0.0
        pts.append(place(s + back, r * cos(a), r * sin(a)))
    return pts


def round_ring(place, s, radius, n=12):
    return [place(s, radius * cos(2 * pi * k / n), radius * sin(2 * pi * k / n)) for k in range(n)]


def pencil(p, start, end, paint, wood=WOOD, lead=IRON):
    """A sharpened six-sided pencil from its lead (start) to its blunt end: lead, scalloped wood cone and painted body."""
    place = axis_frame(start, end)
    long = (Vector(end) - Vector(start)).length
    neck = round_ring(place, 0.006, PENCIL_R * 0.3)
    mouth = hex_ring(place, 0.02, PENCIL_R, scallop=0.004)
    lib.skin(p, lead, [round_ring(place, 0.0, 0.0002), neck])
    lib.skin(p, wood, [neck, mouth])
    lib.skin(p, paint, [mouth, hex_ring(place, long, PENCIL_R)])
    return place, long


def eraser_end(p, place, s, n=12):
    """The crimped metal ferrule and the rubber on a pencil's end at s."""
    r = PENCIL_R
    profile = [(s - 0.001, r * 1.08), (s + 0.002, r * 1.18), (s + 0.004, r * 1.06), (s + 0.009, r * 1.06), (s + 0.011, r * 1.18),
               (s + 0.014, r * 1.1)]
    lib.skin(p, STEEL, [round_ring(place, t, q, n) for t, q in profile])
    lib.skin(p, PINK, [round_ring(place, t, q, n) for t, q in ((s + 0.0135, r), (s + 0.023, r), (s + 0.026, r * 0.72))])


def paint_up(p, base, marks, where=None):
    ds.paint(p, base, marks, view=(0, 0, 1), where=where)


def paint_front(p, base, marks, where=None):
    ds.paint(p, base, marks, view=(0, -1, 0), where=where)


def rect(cu, cv, w, h):
    return inlay.rect(cu - w / 2, cv - h / 2, cu + w / 2, cv + h / 2)


def turned_rect(cu, cv, w, h, deg):
    return ds.turned(cu, cv, w, h, deg)


def above(z):
    """Only the faces at height z or higher."""
    return lambda c: c.z > z


def open_box(p, colour, x, y, z0, z1, wall):
    """A tray with a floor: half sizes x and y, walls `wall` thick from z0 to z1."""
    outer = lib.chamfered(0, 0, x, y, wall * 2)
    inner = lib.chamfered(0, 0, x - wall, y - wall, wall)
    lib.frame(p, colour, outer, inner, z0 + wall, z1)
    prism(p, colour, outer, z0, z0 + wall)


def flat_slab(p, colour, outline, z0, z1, marks=(), holes=()):
    """A plate lying flat with markings in its top and real holes."""
    inlay.slab(p, colour, outline, inlay.plane((0, 0, z1), (1, 0, 0), (0, 1, 0)), z1 - z0, marks=marks, holes=holes)


# ---- sharpeners --------------------------------------------------------------------------------------------------------------------

@piece("PencilSharpener01")
def sharpener_crank():
    """Crank sharpener: base and foot, a clear shavings drum on it, end caps, a hole dial at the left and a crank at the right."""
    p = Prop("SL_PencilSharpener_01")
    zc, r = 0.068, 0.034
    block(p, BLACK, (-0.04, -0.045, 0.0), (0.035, 0.045, 0.014), cut=0.006)
    prism(p, RED, [(-0.03, 0.012), (0.026, 0.012), (0.014, zc - r + 0.008),
                   (-0.018, zc - r + 0.008)], -0.022, 0.022, bevel=0.002, plane="y")
    for x0, x1 in ((-0.036, -0.022), (0.022, 0.036)):
        lib.lathe(p, RED, [(x0, r - 0.003), (x0 + 0.003, r + 0.002), (x1 - 0.003, r + 0.002), (x1, r - 0.003)], centre=(0.0, zc),
                  axis="x", n=10)
    lib.lathe(p, "clear_white", [(-0.023, r), (0.023, r), (0.023, r - 0.002), (-0.023, r - 0.002)], centre=(0.0, zc), axis="x",
              n=10, wrap=True)
    rng = Random(3)
    for i in range(6):
        y, z = -0.02 + 0.008 * i, zc - r + 0.008 + 0.004 * rng.random()
        lib.tube(p, WOOD, "x", [(-0.016 + 0.01 * rng.random(), 0.005, 0.003, y, z),
                                   (0.012 + 0.008 * rng.random(), 0.006, 0.005, y * 0.8, z + 0.003)],
                 n=4)
    lib.lathe(p, IRON, [(-0.023, 0.009), (0.023, 0.009)], centre=(0.0, zc), axis="x", n=8)
    lib.lathe(p, STEEL, [(-0.042, 0.022), (-0.039, 0.026), (-0.035, 0.026)], centre=(0.0, zc), axis="x", n=12)
    for k, q in enumerate((0.0062, 0.0048, 0.0036, 0.0048)):
        a = pi / 2 * k + pi / 4
        lib.lathe(p, SHADOW, [(-0.043, q), (-0.041, q)], centre=(0.015 * cos(a), zc + 0.015 * sin(a)), axis="x", n=6)
    hub = (0.036, 0.0, zc)
    with p.part("Crank", pivot=hub, kind="spin", axis="x", limit=360):
        lib.lathe(p, IRON, [(0.035, 0.009), (0.044, 0.008)], centre=(0.0, zc), axis="x", n=8)
        lib.sweep(p, STEEL, [(0.041, 0.0, zc), (0.047, 0.0, zc), (0.047, 0.022, zc - 0.03), (0.053, 0.022, zc - 0.03)], 0.004, n=6)
        lib.lathe(p, WOOD_DARK, [(0.05, 0.006), (0.054, 0.0095), (0.068, 0.0095), (0.072, 0.006)], centre=(0.022, zc - 0.03), axis="x", n=8)
    return p


@piece("PencilSharpener02")
def sharpener_electric():
    """Electric sharpener: a motor housing over a slide-out shavings drawer, a collar with its hole in front, a button and a cord."""
    p = Prop("SL_PencilSharpener_02")
    block(p, TAN, (-0.046, -0.048, 0.044), (0.046, 0.048, 0.125), cut=0.014)
    block(p, BLACK, (-0.046, -0.048, 0.0), (0.046, 0.048, 0.007), cut=0.014)
    for s in (-1, 1):
        block(p, TAN, (s * 0.046 - (0.008 if s > 0 else 0), -0.042, 0.006), (s * 0.046 + (0.008 if s < 0 else 0), 0.046, 0.046))
    block(p, TAN, (-0.039, 0.038, 0.006), (0.039, 0.047, 0.046))
    paint_front(p, TAN, [(BROWN, rect(0.0, 0.056, 0.07, 0.005))])
    lib.lathe(p, STEEL, [(-0.056, 0.014), (-0.054, 0.019), (-0.046, 0.02)], centre=(0.0, 0.09), axis="y", n=12)
    lib.lathe(p, SHADOW, [(-0.0575, 0.006), (-0.055, 0.0065)], centre=(0.0, 0.09), axis="y", n=8)
    block(p, RED, (0.012, -0.016, 0.123), (0.034, 0.016, 0.131), cut=0.004)
    lib.sweep(p, RUBBER, [(0.0, 0.044, 0.02), (0.0, 0.062, 0.016), (0.006, 0.072, 0.004), (0.03, 0.08, 0.0035), (0.055, 0.068, 0.0035)],
              0.0035, n=6)
    with p.part("Drawer", pivot=(0.0, -0.048, 0.025), kind="slide", axis="y", limit=-0.055):
        block(p, BROWN, (-0.038, -0.05, 0.0085), (0.038, -0.044, 0.044))
        block(p, AMBER, (-0.036, -0.045, 0.009), (0.036, 0.034, 0.012))
        for s in (-1, 1):
            block(p, AMBER, (s * 0.036 - 0.0015, -0.045, 0.01), (s * 0.036 + 0.0015, 0.034, 0.036))
        block(p, AMBER, (-0.035, 0.031, 0.01), (0.035, 0.0345, 0.036))
        block(p, STEEL, (-0.012, -0.056, 0.022), (0.012, -0.049, 0.03), cut=0.002)
        rng = Random(5)
        for _ in range(8):
            x, y = rng.uniform(-0.024, 0.024), rng.uniform(-0.035, 0.022)
            lib.tube(p, WOOD, "x", [(x - 0.008, 0.004, 0.002, y, 0.0135), (x + 0.008, 0.006, 0.004, y + 0.004, 0.015)], n=5)
    return p


# ---- pencils and the cup ------------------------------------------------------------------------------------------------------------

@piece("Pencil01")
def pencil_new():
    """A sharpened pencil: lead, wood cone, six-sided body, ferrule and eraser."""
    p = Prop("SL_Pencil_01")
    z = PENCIL_R * 1.18
    place, long = pencil(p, (-0.095, 0.0, z), (0.069, 0.0, z), YELLOW)
    eraser_end(p, place, long)
    return p


@piece("Pencil02")
def pencil_chewed():
    """A short chewed pencil: blunt lead, the body dented with teeth marks down to the wood, the rubber worn to a slanted stub."""
    p = Prop("SL_Pencil_02")
    r, z = PENCIL_R, PENCIL_R * 1.22
    place = axis_frame((-0.047, 0.0, z), (0.05, 0.0, z))
    neck = round_ring(place, 0.004, r * 0.42)
    mouth = hex_ring(place, 0.016, r, scallop=0.0035)
    lib.skin(p, IRON, [round_ring(place, 0.0, r * 0.2), neck])
    lib.skin(p, WOOD, [neck, mouth])
    bites = {(2, 2), (2, 3), (3, 8), (4, 3), (4, 4), (5, 9), (6, 2), (5, 1), (3, 1)}
    rings = [mouth]
    for i, s in enumerate((0.04, 0.047, 0.052, 0.058, 0.063, 0.069, 0.075)):
        ring = hex_ring(place, s, r)
        centre = place(s, 0.0, 0.0)
        rings.append([centre + (q - centre) * (0.68 if (i + 1, k) in bites else 1.0) for k, q in enumerate(ring)])
    inlay.shell(p, rings, lambda i, k: WOOD if (i, k) in bites else BLUE, caps=(BLUE, BLUE))
    lib.skin(p, STEEL, [round_ring(place, s, q) for s, q in ((0.074, r * 1.1), (0.079, r * 1.2), (0.084, r * 1.0), (0.087, r * 1.15))])
    lib.skin(p, PINK, [round_ring(place, 0.0865, r * 0.95), [place(0.092 + 0.0015 * sin(pi / 6 * k), r * 0.75 * cos(pi / 6 * k),
                                                                   r * 0.75 * sin(pi / 6 * k)) for k in range(12)]])
    return p


@piece("Pencil03")
def pencil_colors():
    """Five coloured pencils lying loose, fanned a little, their wood cones pointing in two directions."""
    p = Prop("SL_Pencil_03")
    z = PENCIL_R * cos(pi / 6) * 1.01
    rows = ((RED, -0.028, 4, False), (ORANGE, -0.014, -2, False), (GREEN, 0.0, 1, True), (BLUE, 0.015, -3, False), (PURPLE, 0.031, 3, True))
    for colour, y, deg, flip in rows:
        d = Vector((cos(radians(deg)), sin(radians(deg)), 0)) * 0.085
        mid = Vector((0.004 if flip else -0.004, y, z))
        a, b = (mid + d, mid - d) if flip else (mid - d, mid + d)
        pencil(p, a, b, colour, lead=colour)
    return p


@piece("PencilCup01")
def pencil_cup():
    """A hollow cup holding three pencils, a pen and a little ruler, all standing on its floor and leaning on its rim."""
    p = Prop("SL_PencilCup_01")
    wall = ((0.0, 0.034), (0.004, 0.038), (0.05, 0.04), (0.062, 0.0405), (0.102, 0.042), (0.106, 0.04), (0.102, 0.036), (0.01, 0.033),
            (0.01, 0.0005))
    inlay.shell(p, [inlay.ring(14, q, z) for z, q in wall], lambda i, k: LINEN if i == 2 else BLUE, caps=(BLUE, BLUE))
    for colour, a, b in ((YELLOW, (0.012, -0.016), (-0.033, 0.022)), (RED, (-0.016, -0.01), (0.031, 0.019)),
                         (GREEN, (0.004, 0.018), (0.008, -0.033))):
        place, long = pencil(p, *_stand(a, b, 0.17), colour)
        eraser_end(p, place, long, 8)
    x, y = _stand((-0.012, 0.012), (0.03, -0.012), 0.145)
    place = axis_frame(x, y)
    lib.skin(p, BLACK, [round_ring(place, s, q, 8) for s, q in ((0.0, 0.0045), (0.1, 0.0048))])
    lib.skin(p, STEEL, [round_ring(place, s, q, 8) for s, q in ((0.099, 0.0055), (0.14, 0.0055), (0.145, 0.003))])
    place = axis_frame((-0.018, 0.014, 0.0115), (-0.032, -0.016, 0.17))
    lib.skin(p, TAN, [[place(s, u, v) for u, v in ((-0.011, -0.0016), (0.011, -0.0016), (0.011, 0.0016), (-0.011, 0.0016))]
                            for s in (0.0, 0.165)])
    return p


def _stand(foot, lean, long):
    """End points of a pencil standing with its point at `foot` on the cup's floor, leaning towards `lean`."""
    a = Vector((foot[0], foot[1], 0.0105))
    run = Vector((lean[0] - foot[0], lean[1] - foot[1], 0.11)).normalized()
    return a, a + run * long


# ---- pencil cases -------------------------------------------------------------------------------------------------------------------

def _pouch_ring(x, half_d, height):
    """One cross-section of the soft pouch at x: flat underneath, round on top (twelve points)."""
    pts = [(-0.7, 0.0), (0.7, 0.0), (0.97, 0.18), (1.0, 0.45), (0.9, 0.74), (0.6, 0.93), (0.12, 1.0), (-0.12, 1.0), (-0.6, 0.93),
           (-0.9, 0.74), (-1.0, 0.45), (-0.97, 0.18)]
    return [(x, u * half_d, v * height) for u, v in pts]


@piece("PencilCase01")
def pencil_case_soft():
    """A zipped pouch: a soft body with the zip inlaid along its top, two end tabs and a zip pull."""
    p = Prop("SL_PencilCase_01")
    stations = ((-0.105, 0.012, 0.03), (-0.098, 0.03, 0.045), (-0.075, 0.042, 0.058), (-0.02, 0.043, 0.062), (0.04, 0.041, 0.06),
                (0.08, 0.042, 0.057), (0.099, 0.03, 0.045), (0.105, 0.012, 0.03))
    rings = [_pouch_ring(x, d, h) for x, d, h in stations]

    def colour(i, k):
        if k == 6 and 0 < i < 6:
            return IRON
        return NAVY if i in (0, 6) else BLUE
    inlay.shell(p, rings, colour, caps=(NAVY, NAVY))
    stripe = [(YELLOW, rect(0.0, 0.026, 0.3, 0.008))]
    for side in ((0, -1, 0), (0, 1, 0)):
        ds.paint(p, BLUE, stripe, view=side)
    for s in (-1, 1):
        prism(p, NAVY, rect(s * 0.108, 0.0, 0.012, 0.018), 0.012, 0.017, bevel=0.001)
    block(p, STEEL, (0.062, -0.006, 0.055), (0.076, 0.006, 0.063), cut=0.002)
    lib.sweep(p, STEEL, [(0.07, 0.0, 0.061), (0.085, -0.004, 0.064), (0.092, -0.016, 0.0575)], 0.002, n=4)
    return p


@piece("PencilCase02")
def pencil_case_tin():
    """A tin: a hollow tray holding two pencils, a rubber and a block sharpener, under a lid hinged along its back edge."""
    p = Prop("SL_PencilCase_02")
    open_box(p, RED, 0.105, 0.043, 0.0, 0.024, 0.003)
    pencil(p, (-0.092, -0.026, 0.0075), (0.08, -0.026, 0.0075), YELLOW)
    pencil(p, (0.09, -0.01, 0.0075), (-0.07, -0.01, 0.0075), GREEN)
    prism(p, PINK, turned_rect(-0.055, 0.018, 0.045, 0.022, 4), 0.0028, 0.014, bevel=0.002)
    block(p, STEEL, (0.025, 0.008, 0.0028), (0.055, 0.03, 0.015), cut=0.003)
    paint_up(p, STEEL, [(SHADOW, lib.circle(8, 0.004, 0.047, 0.019))], above(0.012))
    for x in (-0.07, 0.07):
        lib.lathe(p, IRON, [(x - 0.015, 0.0028), (x + 0.015, 0.0028)], centre=(0.0445, 0.024), axis="x", n=8)
    with p.part("Lid", pivot=(0.0, 0.0445, 0.0255), kind=HINGE, axis="x", limit=-115):
        outer = lib.chamfered(0, 0, 0.1055, 0.0435, 0.006)
        lib.frame(p, RED, outer, lib.chamfered(0, 0, 0.1025, 0.0405, 0.003), 0.0242, 0.0285)
        prism(p, RED, outer, 0.0285, 0.0315)
        paint_up(p, RED, [(CREAM, rect(0.0, 0.0, 0.17, 0.055))], above(0.03))
        paint_up(p, CREAM, [(BLUE, lib.circle(10, 0.018, -0.045, 0.0)), (YELLOW, [(0.015, -0.018), (0.065, -0.018), (0.04, 0.018)])],
                 above(0.03))
    return p


# ---- crayons ------------------------------------------------------------------------------------------------------------------------

CRAYON_HUES = (RED, ORANGE, BANANA, GRASS, BLUE, PURPLE)


@piece("Crayons01")
def crayon_box():
    """A crayon box standing: a hollow carton with a scoop in its front, two rows of six crayons and a flip lid hinged at the back."""
    p = Prop("SL_Crayons_01")
    w, d, t = 0.038, 0.015, 0.0015
    block(p, YELLOW, (-w, -d, 0.0), (w, d, 0.004))
    block(p, YELLOW, (-w, d - t, 0.003), (w, d, 0.11))
    for s in (-1, 1):
        block(p, YELLOW, (min(s * w, s * (w - t)), -d + 0.0005, 0.003), (max(s * w, s * (w - t)), d - 0.0005, 0.109))
    scoop = [(-w + 0.0005, 0.0039), (w - 0.0005, 0.0039), (w - 0.0005, 0.108), (0.024, 0.108), (0.014, 0.088), (-0.014, 0.088),
             (-0.024, 0.108), (-w + 0.0005, 0.108)]
    inlay.slab(p, YELLOW, scoop, inlay.plane((0, -d, 0), (1, 0, 0), (0, 0, 1)), t,
               marks=[(GREEN, [(-0.037, 0.02), (0.037, 0.04), (0.037, 0.068), (-0.037, 0.048)]),
                      (WHITE, lib.circle(10, 0.011, 0.0, 0.044))])
    for i, colour in enumerate(CRAYON_HUES * 2):
        row, col = divmod(i, 6)
        x, y = -0.03 + 0.012 * col, -0.0065 + 0.0125 * row
        top = 0.096 + 0.003 * row
        lib.lathe(p, colour, [(0.0035, 0.0056), (top, 0.0056), (top + 0.001, 0.0044), (top + 0.01, 0.0012)], centre=(x, y), n=6)
    ds.paint(p, YELLOW, [(GREEN, rect(0.0, 0.046, 0.08, 0.02))], view=(0, 1, 0), where=lambda c: c.y > d - 0.0001)
    with p.part("Lid", pivot=(0.0, d, 0.11), kind=HINGE, axis="x", limit=-125):
        block(p, YELLOW, (-w - 0.0005, -d - 0.001, 0.1102), (w + 0.0005, d, 0.1125))
        paint_up(p, YELLOW, [(GREEN, rect(0.0, 0.0, 0.07, 0.01))], above(0.111))
    return p


def _loose_crayon(p, start, end, colour):
    place = axis_frame(start, end)
    long = (Vector(end) - Vector(start)).length
    r = 0.0055
    stations = ((0.0, r * 0.25), (0.012, r * 0.82), (0.0121, r), (0.02, r), (0.024, r), (long - 0.014, r), (long - 0.01, r), (long, r))
    bands = {3: BLACK_B, 5: BLACK_B}
    inlay.shell(p, [round_ring(place, s, q, 6) for s, q in stations], lambda i, k: bands.get(i, colour), caps=(colour, colour))


@piece("Crayons02")
def crayons_loose():
    """Six crayons lying loose, one of them snapped in two."""
    p = Prop("SL_Crayons_02")
    z = 0.0055
    for colour, a, b in ((RED, (-0.075, -0.045), (0.01, -0.03)), (BANANA, (0.05, -0.052), (0.028, 0.032)),
                         (GRASS, (-0.012, -0.012), (-0.082, 0.04)), (BLUE, (-0.052, 0.05), (0.035, 0.047)),
                         (PURPLE, (0.052, 0.015), (0.1, -0.008))):
        _loose_crayon(p, (*a, z), (*b, z), colour)
    place = axis_frame((-0.012, 0.012, z), (0.012, 0.022, z))
    inlay.shell(p, [round_ring(place, s, q, 8) for s, q in ((0.0, 0.0014), (0.012, 0.0045), (0.0121, 0.0055), (0.026, 0.0055))],
                lambda i, k: ORANGE, caps=(ORANGE, ORANGE))
    lib.rod(p, ORANGE, (0.016, 0.0, z), (-0.008, -0.016, z), 0.0055, n=8)
    return p


# ---- rulers, scissors, glue, rubber, chalk -------------------------------------------------------------------------------------------

def _ruler_ticks():
    marks = []
    for k in range(1, 30):
        x = -0.15 + 0.01 * k
        long = 0.012 if k % 5 == 0 else 0.007
        marks.append((BLACK, inlay.rect(x - 0.0007, -0.06 + 0.0295 - long, x + 0.0007, -0.06 + 0.0295)))
    return marks


@piece("Ruler01")
def ruler_set():
    """A ruler with a hanging hole, a see-through set square with its triangle cut out, and a protractor with its window cut out."""
    p = Prop("SL_Ruler_01")
    flat_slab(p, WOOD, rect(0.0, -0.045, 0.305, 0.032), 0.0, 0.004, marks=_ruler_ticks(), holes=[lib.circle(8, 0.004, 0.138, -0.052)])
    square = [(-0.15, -0.012), (-0.01, -0.012), (-0.15, 0.128)]
    ticks = [(BLACK_B, inlay.rect(-0.14 + 0.012 * k, -0.0115, -0.1388 + 0.012 * k, -0.004 if k % 3 == 0 else -0.007)) for k in range(10)]
    flat_slab(p, "clear_cyan", square, 0.0, 0.003, marks=ticks, holes=[[(-0.125, 0.012), (-0.07, 0.012), (-0.125, 0.067)]])
    cx, cy, r = 0.08, -0.004, 0.072
    half = [(cx + r * cos(pi * k / 16), cy + r * sin(pi * k / 16)) for k in range(17)]
    window = [(cx + 0.042 * cos(pi * k / 10), cy + 0.013 + 0.042 * sin(pi * k / 10)) for k in range(11)]
    degrees = []
    for k in range(1, 12):
        a = pi * k / 12
        d, n = Vector((cos(a), sin(a))), Vector((-sin(a), cos(a))) * 0.0007
        near, far = d * (0.06 if k % 3 == 0 else 0.064), d * 0.0695
        degrees.append((IRON, [(cx + q.x, cy + q.y) for q in (near - n, far - n, far + n, near + n)]))
    flat_slab(p, "clear_violet", half, 0.0, 0.003, marks=degrees, holes=[window])
    return p


def _scissor_half(p, side, z0):
    """One half: a finger loop on `side` (+1 back, -1 front), its shank to the screw and a pointed blade."""
    loop = (-0.058, side * 0.024)
    lib.frame(p, BLUE, _oval(loop, 0.026, 0.019), _oval(loop, 0.018, 0.012), 0.0, 0.009 + 0.0004 * side, bevel=0.0015)
    shank = [(-0.04, side * 0.009), (-0.006, -side * 0.0072), (0.007, side * 0.002), (-0.036, side * 0.023)]
    prism(p, BLUE, shank, z0 + 0.0002, z0 + 0.0046)
    blade = [(-0.004, -side * 0.0085), (0.05, -side * 0.007), (0.096, side * 0.0004), (-0.002, side * 0.0045)]
    prism(p, STEEL, blade, z0 + 0.001, z0 + 0.0034, bevel=0.0008)


def _oval(centre, hu, hv, n=12):
    return [(centre[0] + u, centre[1] + v) for u, v in lib.oval(n, hu, hv)]


@piece("Scissors01")
def scissors():
    """Scissors lying shut: two halves with real finger holes, one of which swings on the screw."""
    p = Prop("SL_Scissors_01")
    _scissor_half(p, 1, 0.0008)
    lib.pin(p, IRON, (0.0, 0.0), 0.0042, 0.0, 0.011, n=8)
    with p.part("Blade", pivot=(0.0, 0.0, 0.006), kind=HINGE, axis="z", limit=35):
        _scissor_half(p, -1, 0.0048)
    return p


def _oval_rings(stations, n=12):
    return [[(u, v, z) for u, v in lib.oval(n, hu, hv)] for z, hu, hv in stations]


@piece("GlueBottle01")
def glue_bottle():
    """A squeeze bottle of white glue: a flat-oval body with a label, shoulders, a neck and a pointed twist cap."""
    p = Prop("SL_GlueBottle_01")
    stations = ((0.0, 0.029, 0.017), (0.006, 0.033, 0.021), (0.035, 0.033, 0.021), (0.092, 0.033, 0.021), (0.108, 0.03, 0.019),
                (0.122, 0.014, 0.012), (0.134, 0.011, 0.011))
    inlay.shell(p, _oval_rings(stations), lambda i, k: BLUE if i == 2 else WHITE, caps=(WHITE, WHITE))
    paint_front(p, BLUE, [("porcelain", lib.circle(10, 0.018, 0.0, 0.064))])
    paint_front(p, "porcelain", [(GREEN, [(-0.008, 0.056), (0.009, 0.056), (0.0, 0.077)])])
    lib.lathe(p, ORANGE, [(0.132, 0.0145), (0.146, 0.0135), (0.147, 0.009), (0.168, 0.003), (0.17, 0.0028)], n=12)
    return p


@piece("GlueStick01")
def glue_stick():
    """A glue stick standing: a turn knob, a tube with a label and a ridged cap."""
    p = Prop("SL_GlueStick_01")
    lib.lathe(p, IRON, [(0.0, 0.0155), (0.012, 0.0155)], n=14)
    bands = {1: WHITE, 2: GREEN, 3: WHITE}
    inlay.shell(p, [inlay.ring(14, 0.018, z) for z in (0.011, 0.026, 0.041, 0.053, 0.068, 0.083)], lambda i, k: bands.get(i, ORANGE),
                caps=(ORANGE, ORANGE))
    lib.tube(p, PURPLE, "z", [(0.082, 0.0185, 0.0185, 0.0, 0.0), (0.108, 0.018, 0.018, 0.0, 0.0), (0.113, 0.014, 0.014, 0.0, 0.0)],
             n=20, flute=0.94)
    return p


@piece("Eraser01")
def eraser():
    """A slanted rubber with its paper sleeve round the middle."""
    p = Prop("SL_Eraser_01")
    side = [(-0.036, 0.0005), (0.028, 0.0005), (0.036, 0.0155), (-0.028, 0.0155)]
    prism(p, PINK, side, -0.013, 0.013, bevel=0.002, plane="y")
    sleeve = [(-0.014, 0.0), (0.016, 0.0), (0.016, 0.0165), (-0.014, 0.0165)]
    prism(p, BLUE, sleeve, -0.0137, 0.0137, bevel=0.001, plane="y")
    paint_up(p, BLUE, [(WHITE, rect(0.001, 0.0, 0.022, 0.008))], above(0.015))
    return p


@piece("ChalkBox01")
def chalk_box():
    """An open carton of chalk sticks, one stick lying loose and a felt eraser beside it."""
    p = Prop("SL_ChalkBox_01")
    bx = -0.045
    lib.frame(p, GREEN, rect(bx, 0.0, 0.104, 0.092), rect(bx, 0.0, 0.098, 0.086), 0.004, 0.032)
    prism(p, GREEN, rect(bx, 0.0, 0.104, 0.092), 0.0, 0.004)
    paint_front(p, GREEN, [(CREAM, rect(bx, 0.018, 0.07, 0.016))])
    colours = (WHITE, BANANA, WHITE, PINK, WHITE, "egg_blue", WHITE)
    for k, colour in enumerate(colours):
        x = bx - 0.039 + 0.013 * k
        lib.tube(p, colour, "y", [(-0.04, 0.006, 0.006, x, 0.0098), (0.038 - 0.004 * (k % 3), 0.0055, 0.0055, x, 0.0098)], n=8)
    for k, colour in enumerate(colours[1:6]):
        x = bx - 0.03 + 0.015 * k
        lib.tube(p, colour, "y", [(-0.039, 0.006, 0.006, x, 0.0205), (0.036, 0.0055, 0.0055, x, 0.0205)], n=8)
    lib.rod(p, WHITE, (-0.04, -0.078, 0.0056), (0.032, -0.064, 0.0056), 0.006, n=8)
    block(p, SHADOW, (0.035, -0.028, 0.0), (0.155, 0.028, 0.006), cut=0.006)
    block(p, "fabric_grey", (0.036, -0.027, 0.005), (0.154, 0.027, 0.018), cut=0.007)
    prism(p, WOOD_DARK, [(0.041, 0.017), (0.149, 0.017), (0.149, 0.03), (0.138, 0.042), (0.052, 0.042), (0.041, 0.03)], -0.024, 0.024,
          bevel=0.003, plane="y")
    return p


# ---- notebooks, binder and textbooks ------------------------------------------------------------------------------------------------

def _ruled(cx, cy, w, count, step, colour):
    return [(colour, rect(cx, cy - step * k, w, 0.0016)) for k in range(count)]


@piece("Notebook01")
def notebook_spiral():
    """A spiral notebook: two card covers, the paper between them and twelve wire loops through the holes down the left edge."""
    p = Prop("SL_Notebook_01")
    w, d = 0.105, 0.135
    block(p, OFFICE, (-w, -d, 0.0022), (w, d, 0.0042))
    block(p, PAPER, (-w + 0.001, -d + 0.003, 0.0042), (w - 0.003, d - 0.003, 0.0122))
    block(p, RED, (-w, -d, 0.0122), (w, d, 0.0145))
    paint_up(p, RED, [(LINEN, rect(0.012, 0.055, 0.12, 0.05))], above(0.013))
    paint_up(p, LINEN, _ruled(0.012, 0.066, 0.1, 3, 0.011, IRON), above(0.013))
    holes = [(BLACK_B, rect(-w + 0.009, -d + 0.016 + 0.0216 * k, 0.006, 0.007)) for k in range(12)]
    paint_up(p, RED, holes, above(0.013))
    for k in range(12):
        y = -d + 0.016 + 0.0216 * k
        ring = [(-w + 0.0095 * cos(a) - 0.0005, y + 0.002 * sin(a), 0.009 + 0.0078 * sin(a)) for a in (pi / 4 * i for i in range(8))]
        lib.sweep(p, STEEL, ring, 0.0012, n=3, closed=True)
    return p


def _blotches(seed, x0, y0, x1, y1, step):
    """Irregular four-cornered flecks on a jittered grid, none touching another."""
    rng = Random(seed)
    marks = []
    y, row = y0 + step / 2, 0
    while y < y1 - step / 3:
        x = x0 + step / 2 + (step / 2 if row % 2 else 0.0)
        while x < x1 - step / 3:
            a, b = step * rng.uniform(0.16, 0.4), step * rng.uniform(0.12, 0.3)
            u, v = x + step * rng.uniform(-0.1, 0.1), y + step * rng.uniform(-0.1, 0.1)
            marks.append((WHITE, [(u - a, v), (u, v - b), (u + a * rng.uniform(0.5, 1), v + b * 0.3), (u - a * 0.2, v + b)]))
            x += step
        y += step * 0.75
        row += 1
    return marks


@piece("Notebook02")
def notebook_marbled():
    """A marbled composition book: flecked covers, a cloth spine tape and a white label with ruled lines."""
    p = Prop("SL_Notebook_02")
    w, d = 0.105, 0.135
    block(p, BLACK, (-w, -d, 0.0), (w, d, 0.0025))
    block(p, PAPER, (-w + 0.004, -d + 0.003, 0.0025), (w - 0.004, d - 0.003, 0.012))
    label = rect(0.012, 0.05, 0.11, 0.055)
    keep_off = rect(0.012, 0.05, 0.135, 0.08)
    flecks = [m for m in _blotches(11, -w + 0.02, -d, w, d, 0.033) if not any(inlay.inside(q, keep_off) for q in m[1])]
    flat_slab(p, BLACK, rect(0.0, 0.0, 2 * w, 2 * d), 0.012, 0.0148, marks=flecks + [(LINEN, label)])
    paint_up(p, LINEN, _ruled(0.012, 0.062, 0.09, 3, 0.012, IRON), above(0.0135))
    prism(p, "shoe_black", [(-w - 0.002, 0.0), (-w + 0.016, 0.0), (-w + 0.016, 0.0155), (-w - 0.002, 0.0155)], -d - 0.0005,
          d + 0.0005, bevel=0.0015, plane="y")
    paint_up(p, "shoe_black", [("fabric_red", rect(-w + 0.008, 0.0, 0.006, 2 * d))], above(0.012))
    return p


def _drawing():
    """A child's picture on the right-hand page: sun, house, grass."""
    sun = lib.circle(10, 0.018, 0.075, 0.075)
    marks = [(BANANA, sun), (GRASS, rect(0.052, -0.075, 0.085, 0.012)), (ORANGE, rect(0.04, -0.045, 0.042, 0.048)),
             (RED, [(0.012, -0.021), (0.068, -0.021), (0.04, 0.012)]), (BROWN, rect(0.04, -0.057, 0.012, 0.024)),
             (GREEN, lib.circle(8, 0.018, 0.08, -0.03)), (BROWN, rect(0.08, -0.058, 0.006, 0.022)), (BLUE, rect(0.035, 0.07, 0.035, 0.006))]
    return marks


@piece("Notebook03")
def notebook_open():
    """A notebook lying open: the card cover, two stacks of pages meeting in the gutter, ruled lines left and a crayon picture right."""
    p = Prop("SL_Notebook_03")
    block(p, "cloth_red", (-0.215, -0.138, 0.0), (0.215, 0.138, 0.003))
    for s in (-1, 1):
        edge = [(s * 0.0006, 0.0028), (s * 0.209, 0.0028), (s * 0.209, 0.0085), (s * 0.014, 0.0085), (s * 0.0006, 0.004)]
        prism(p, PAPER, edge, -0.134, 0.134, plane="y")
    left = _ruled(-0.11, 0.1, 0.17, 13, 0.017, RULED)
    left.append((PINK, rect(-0.19, 0.0, 0.0014, 0.25)))
    flat_slab(p, PAPER, rect(-0.1115, 0.0, 0.191, 0.265), 0.0085, 0.0095, marks=left)
    flat_slab(p, PAPER, rect(0.1115, 0.0, 0.191, 0.265), 0.0085, 0.0095, marks=[(c, [(u + 0.055, v) for u, v in q]) for c, q in _drawing()])
    lib.sweep(p, IRON, [(0.0, -0.11, 0.0052), (0.0, 0.11, 0.0052)], 0.0012, n=4)
    return p


@piece("Binder01")
def binder():
    """A ring binder: back board, spine, a ring mechanism on it with three rings through the paper, and the front cover on its hinge."""
    p = Prop("SL_Binder_01")
    x0, x1, d, h = -0.13, 0.13, 0.155, 0.046
    block(p, BINDER, (x0, -d, 0.0), (x1, d, 0.005))
    block(p, BINDER, (x0, -d + 0.0005, 0.004), (x0 + 0.006, d - 0.0005, h - 0.001))
    block(p, STEEL, (x0 + 0.014, -0.135, 0.0045), (x0 + 0.042, 0.135, 0.009), cut=0.004)
    for y in (-0.095, 0.0, 0.095):
        ring = [(x0 + 0.03 + 0.016 * cos(a), y, 0.023 + 0.016 * sin(a)) for a in (pi / 5 * i for i in range(10))]
        lib.sweep(p, STEEL, ring, 0.0022, n=4, closed=True)
    flat_slab(p, PAPER, rect(0.0225, 0.0, 0.205, 0.29), 0.0048, 0.02,
              marks=_ruled(0.022, 0.11, 0.16, 10, 0.024, RULED))
    with p.part("Cover", pivot=(x0, 0.0, h), kind=HINGE, axis="y", limit=-135):
        block(p, BINDER, (x0 + 0.0002, -d, h - 0.0015), (x1, d, h + 0.0035))
        paint_up(p, BINDER, [(LINEN, rect(0.02, 0.07, 0.12, 0.05)), (NAVY, rect(x0 + 0.02, 0.0, 0.004, 0.31))], above(h + 0.002))
        paint_up(p, LINEN, _ruled(0.02, 0.08, 0.09, 2, 0.016, IRON), above(h + 0.002))
    return p


def _book(p, colour, at, size, deg, z0):
    """A hardback lying flat, spine to the left: two boards, a rounded spine and the pages set back from the edges."""
    w, d, t = size
    c, s = cos(radians(deg)), sin(radians(deg))

    def turn(pts):
        return [(at[0] + u * c - v * s, at[1] + u * s + v * c) for u, v in pts]

    board = 0.0045
    cover = lib.chamfered(0.003, 0.0, w / 2 - 0.003, d / 2, 0.007)
    prism(p, colour, turn(cover), z0, z0 + board)
    prism(p, colour, turn(cover), z0 + t - board, z0 + t)
    spine = [(-w / 2 + 0.014, -d / 2 + 0.0005), (-w / 2 + 0.014, d / 2 - 0.0005), (-w / 2 + 0.004, d / 2 - 0.0005),
             (-w / 2, d / 2 - 0.006), (-w / 2, -d / 2 + 0.006), (-w / 2 + 0.004, -d / 2 + 0.0005)]
    prism(p, colour, turn(spine), z0 + 0.001, z0 + t - 0.001)
    pages = rect(0.004, 0.0, w - 0.02, d - 0.012)
    prism(p, PAPER, turn(pages), z0 + board - 0.0005, z0 + t - board + 0.0005)
    return turn


@piece("Textbook01")
def textbook():
    """A hardback textbook with a globe and bands on its cover."""
    p = Prop("SL_Textbook_01")
    _book(p, TEXT_BLUE, (0.0, 0.0), (0.22, 0.28, 0.042), 0, 0.0)
    top = above(0.04)
    paint_up(p, TEXT_BLUE, [(CREAM, rect(0.008, 0.095, 0.17, 0.045)), (CREAM, rect(0.008, -0.11, 0.17, 0.012)),
                              ("tile_blue", lib.circle(14, 0.06, 0.008, -0.01))], top)
    paint_up(p, "tile_blue", [(GRASS, [(-0.035, 0.012), (-0.01, 0.038), (0.012, 0.022), (-0.006, -0.012), (-0.028, -0.008)]),
                              (GRASS, [(0.016, -0.018), (0.04, -0.006), (0.03, -0.046), (0.012, -0.04)])], top)
    paint_up(p, CREAM, _ruled(0.008, 0.103, 0.12, 2, 0.016, TEXT_BLUE), top)
    return p


@piece("Textbook02")
def textbook_stack():
    """Five of the same textbook stacked askew, their corners rubbed through to the board."""
    p = Prop("SL_Textbook_02")
    z = 0.0
    for k, (deg, dx, dy) in enumerate(((2, 0.0, 0.0), (-6, 0.008, 0.006), (4, -0.006, -0.004), (-2, 0.004, 0.008), (9, -0.004, 0.0))):
        turn = _book(p, MAROON, (dx, dy), (0.22, 0.28, 0.036), deg, z)
        z += 0.036
        scuffs = [(TAN, turn([(0.11, 0.14 - 0.03), (0.11, 0.14), (0.11 - 0.03, 0.14)])),
                  (TAN, turn([(0.11 - 0.022, -0.14), (0.11, -0.14), (0.11, -0.14 + 0.022)]))]
        level = z
        paint_up(p, MAROON, scuffs, lambda c, level=level: abs(c.z - level) < 0.001)
        if k == 4:
            paint_up(p, MAROON, [(CREAM, turn(rect(0.008, 0.06, 0.15, 0.06))), (YELLOW, turn(lib.circle(10, 0.04, 0.008, -0.055)))],
                     above(level - 0.001))
    return p


# ---- desk tools ---------------------------------------------------------------------------------------------------------------------

@piece("Stapler01")
def stapler():
    """A stapler: base with anvil and foot, a hinge tower, the staple channel with its staples, and the arm hinged at the back."""
    p = Prop("SL_Stapler_01")
    block(p, RUBBER, (-0.082, -0.022, 0.0), (0.082, 0.022, 0.005), cut=0.008)
    prism(p, RED, lib.chamfered(0.0, 0.0, 0.08, 0.02, 0.01), 0.004, 0.015, bevel=0.003)
    block(p, STEEL, (-0.07, -0.009, 0.014), (-0.046, 0.009, 0.017), cut=0.002)
    for s in (-1, 1):
        prism(p, RED, [(0.048, 0.013), (0.079, 0.013), (0.079, 0.042), (0.07, 0.048), (0.056, 0.042)], s * 0.0122, s * 0.0172, plane="y")
    lib.lathe(p, IRON, [(-0.0195, 0.0045), (0.0195, 0.0045)], centre=(0.067, 0.04), axis="y", n=8)
    block(p, STEEL, (-0.07, -0.0092, 0.028), (0.072, 0.0092, 0.031))
    for s in (-1, 1):
        block(p, STEEL, (-0.068, s * 0.0087 - 0.002, 0.0305), (0.07, s * 0.0087 + 0.002, 0.039))
    block(p, STEEL, (0.058, -0.0121, 0.029), (0.0728, 0.0121, 0.042))
    for k in range(12):
        x = -0.064 + 0.0092 * k
        block(p, "office_grey", (x, -0.0066, 0.0308), (x + 0.0072, 0.0066, 0.0355))
    with p.part("Arm", pivot=(0.067, 0.0, 0.04), kind=HINGE, axis="y", limit=75):
        roof = [(-0.082, 0.041), (-0.074, 0.056), (-0.02, 0.059), (0.05, 0.056), (0.078, 0.047), (0.072, 0.0425), (-0.078, 0.0405)]
        prism(p, RED, roof, -0.0148, 0.0148, bevel=0.002, plane="y")
        for s in (-1, 1):
            prism(p, RED, [(-0.08, 0.031), (-0.03, 0.031), (0.02, 0.043), (-0.076, 0.045)], s * 0.0118, s * 0.015, plane="y")
    return p


def _ribbon(p, colour, path, half, thick):
    """A flat strip along a path of (x, z) points, `half` wide to each side in y."""
    lib.skin(p, colour, [[(x, -half, z), (x, half, z), (x, half, z + thick), (x, -half, z + thick)] for x, z in path])


def _disc(cx, cz, r, n=14):
    return lib.circle(n, r, cx, cz, phase=pi / n)


@piece("TapeDispenser01")
def tape_dispenser():
    """A weighted tape dispenser: a wedge body with two cheeks, a roll on its hollow core and spool, the tape drawn to a toothed blade."""
    p = Prop("SL_TapeDispenser_01")
    cx, cz = 0.028, 0.058
    body = [(-0.078, 0.0), (0.075, 0.0), (0.077, 0.018), (0.06, 0.022), (-0.03, 0.022), (-0.052, 0.046), (-0.068, 0.046)]
    prism(p, OFFICE, body, -0.031, 0.031, bevel=0.004, plane="y")
    cheek = [(-0.026, 0.02), (0.068, 0.02), (0.06, 0.05), (0.036, 0.064), (0.02, 0.064), (-0.006, 0.048)]
    for s in (-1, 1):
        prism(p, OFFICE, cheek, s * 0.017, s * 0.0275, bevel=0.002, plane="y")
        lib.lathe(p, BLACK, sorted([(s * 0.026, 0.008), (s * 0.03, 0.007)]), centre=(cx, cz), axis="y", n=8)
    lib.frame(p, AMBER, _disc(cx, cz, 0.036), _disc(cx, cz, 0.0215), -0.0115, 0.0115, plane="y")
    lib.frame(p, TAN, _disc(cx, cz, 0.0218), _disc(cx, cz, 0.015), -0.0135, 0.0135, plane="y")
    lib.lathe(p, BLACK, [(-0.018, 0.0154), (0.018, 0.0154)], centre=(cx, cz), axis="y", n=14, phase=pi / 14)
    _ribbon(p, AMBER, [(cx - 0.0153, cz + 0.0318), (-0.0548, 0.0543), (-0.0625, 0.0541), (-0.0715, 0.0505)], 0.0115, 0.0011)
    teeth = [(-0.07, 0.044), (-0.055, 0.044), (-0.055, 0.05), (-0.058, 0.0535), (-0.061, 0.05), (-0.064, 0.0535), (-0.067, 0.05),
             (-0.07, 0.0535)]
    prism(p, STEEL, teeth, -0.015, 0.015, plane="y")
    return p


SEGMENTS = {"a": (0.0, 1.0, True), "b": (0.5, 0.5, False), "c": (0.5, -0.5, False), "d": (0.0, -1.0, True), "e": (-0.5, -0.5, False),
            "f": (-0.5, 0.5, False), "g": (0.0, 0.0, True)}


def _digit(x, y, lit):
    """A seven-bar figure as marks, centred on (x, y)."""
    marks = []
    for key in lit:
        u, v, flat = SEGMENTS[key]
        size = (0.0052, 0.0013) if flat else (0.0013, 0.0052)
        marks.append((BLACK_B, rect(x + u * 0.0072, y + v * 0.0068, *size)))
    return marks


@piece("Calculator01")
def calculator():
    """A pocket calculator: a slim case, a screen with bar figures, a solar strip and twenty keys."""
    p = Prop("SL_Calculator_01")
    prism(p, NAVY, lib.chamfered(0.0, 0.0, 0.042, 0.074, 0.008), 0.0, 0.013, bevel=0.003)
    paint_up(p, NAVY, [("alien_grey", rect(0.0, 0.038, 0.066, 0.026)), (SHADOW, rect(0.012, 0.062, 0.036, 0.01))], above(0.012))
    bars = _digit(0.0, 0.038, "abged") + _digit(0.012, 0.038, "abgcd") + _digit(0.024, 0.038, "abc")
    paint_up(p, "alien_grey", bars, above(0.012))
    for row in range(5):
        for col in range(4):
            colour = ORANGE if col == 3 else LINEN
            colour = RED if row == 0 and col < 2 else colour
            x, y = -0.0255 + 0.017 * col, 0.012 - 0.0185 * row
            block(p, colour, (x - 0.0065, y - 0.0062, 0.0125), (x + 0.0065, y + 0.0062, 0.0165))
    return p


@piece("Abacus01")
def abacus():
    """A counting frame on two feet: a wooden frame, five wires and five beads on each, a colour to a row."""
    p = Prop("SL_Abacus_01")
    for s in (-1, 1):
        block(p, WOOD_DARK, (s * 0.137 - 0.016, -0.038, 0.0), (s * 0.137 + 0.016, 0.038, 0.018), cut=0.006)
        block(p, WOOD, (s * 0.137 - 0.009, -0.011, 0.016), (s * 0.137 + 0.009, 0.011, 0.228))
    for z in (0.028, 0.212):
        block(p, WOOD, (-0.13, -0.009, z - 0.008), (0.13, 0.009, z + 0.008))
    rows = (RED, ORANGE, BANANA, GRASS, BLUE)
    for i, colour in enumerate(rows):
        z = 0.058 + 0.031 * i
        lib.rod(p, STEEL, (-0.133, 0.0, z), (0.133, 0.0, z), 0.0022, n=6)
        left = 1 + (i * 2 + 1) % 4
        for k in range(5):
            x = -0.115 + 0.022 * k if k < left else 0.115 - 0.022 * (4 - k)
            lib.lathe(p, colour, [(x - 0.01, 0.0045), (x, 0.0135), (x + 0.01, 0.0045)], centre=(0.0, z), axis="x", n=6)
    return p


@piece("Clipboard01")
def clipboard():
    """A clipboard: a rounded board, two sheets with ruled lines and boxes, and a sprung metal clip holding them."""
    p = Prop("SL_Clipboard_01")
    prism(p, "crust", lib.chamfered(0.0, 0.0, 0.115, 0.16, 0.016), 0.0, 0.006, bevel=0.0015)
    block(p, WHITE, (-0.103, -0.15, 0.0058), (0.103, 0.134, 0.0072))
    lines = _ruled(0.012, 0.09, 0.15, 11, 0.022, IRON)
    boxes = [(BLACK_B, rect(-0.082, 0.09 - 0.022 * k, 0.008, 0.008)) for k in range(11)]
    flat_slab(p, PAPER, turned_rect(0.001, -0.009, 0.2, 0.285, 1.2), 0.007, 0.0082, marks=lines + boxes)
    block(p, STEEL, (-0.055, 0.122, 0.0055), (0.055, 0.155, 0.011), cut=0.004)
    jaw = [(0.108, 0.0084), (0.116, 0.0082), (0.14, 0.019), (0.147, 0.017), (0.147, 0.0105), (0.134, 0.0105)]
    lib.prism(p, IRON, jaw, -0.048, 0.048, bevel=0.001, plane="x")
    lib.lathe(p, STEEL, [(-0.052, 0.0045), (0.052, 0.0045)], centre=(0.142, 0.015), axis="x", n=8)
    return p


@piece("HallPass01")
def hall_pass():
    """A wooden paddle with a hole in its grip and a cord looped through it, marked with a red disc and a door shape."""
    p = Prop("SL_HallPass_01")
    head = [(0.07 + 0.062 * cos(a), 0.062 * sin(a)) for a in (radians(-150 + 300 * k / 14) for k in range(15))]
    outline = head + [(-0.11, 0.022), (-0.128, 0.012), (-0.128, -0.012), (-0.11, -0.022)]
    door = [(WHITE, rect(0.07, 0.0, 0.03, 0.052)), (BROWN, lib.circle(6, 0.004, 0.078, 0.0))]
    flat_slab(p, WOOD, outline, 0.0, 0.016, holes=[lib.circle(10, 0.009, -0.109, 0.0)])
    flat_slab(p, RED, lib.circle(16, 0.048, 0.07, 0.0), 0.0158, 0.017, marks=door)
    loop = [(-0.109, 0.0, 0.014), (-0.12, 0.004, 0.022), (-0.132, 0.01, 0.014), (-0.144, 0.022, 0.0032), (-0.165, 0.035, 0.0032),
            (-0.19, 0.036, 0.0032), (-0.207, 0.024, 0.0032), (-0.213, 0.004, 0.0032), (-0.205, -0.018, 0.0032), (-0.186, -0.03, 0.0032),
            (-0.162, -0.03, 0.0032), (-0.14, -0.022, 0.0032), (-0.124, -0.01, 0.0032), (-0.112, -0.003, 0.0032), (-0.109, 0.0, 0.004)]
    lib.sweep(p, "cloth_red", loop, 0.0032, n=5, closed=True)
    return p


# ---- paper --------------------------------------------------------------------------------------------------------------------------

@piece("PaperTray01")
def paper_tray():
    """Three stacking letter trays on corner posts, each with its pile of paper; a folder lies in the middle one."""
    p = Prop("SL_PaperTray_01")
    w, d = 0.13, 0.17
    for level in range(3):
        z = 0.072 * level
        block(p, OFFICE, (-w, -d, z), (w, d, z + 0.005))
        for s in (-1, 1):
            prism(p, OFFICE, [(-d, z + 0.004), (d, z + 0.004), (d, z + 0.036), (-d + 0.08, z + 0.036), (-d + 0.02, z + 0.014),
                                     (-d, z + 0.014)], s * (w - 0.006), s * (w + 0.0006), plane="x")
        block(p, OFFICE, (-w + 0.005, d - 0.006, z + 0.004), (w - 0.005, d - 0.0002, z + 0.035))
        if level < 2:
            for s in (-1, 1):
                for y in (-0.06, d - 0.012):
                    lib.pin(p, STEEL, (s * (w - 0.003), y), 0.0045, z + 0.03, z + 0.074, n=6)
        top = z + 0.012 + 0.004 * level
        block(p, PAPER, (-0.108, -0.14, z + 0.0048), (0.108, 0.14, top))
        paint_up(p, PAPER, _ruled(0.0, 0.1, 0.16, 9, 0.026, IRON), lambda c, top=top: abs(c.z - top) < 0.001)
    prism(p, YELLOW, turned_rect(0.004, -0.012, 0.21, 0.27, -5), 0.0878, 0.093)
    return p


@piece("PaperPlane01")
def paper_plane():
    """A folded paper dart standing on its keel: two keel leaves, two wings with a crayon stripe on each."""
    p = Prop("SL_PaperPlane_01")
    nose = (-0.14, 0.0, 0.028)
    for s in (-1, 1):
        fold = (0.14, s * 0.006, 0.046)
        keel = (0.14, s * 0.001, 0.0)
        tip = (0.14, s * 0.085, 0.056)
        away = (0.0, s, 0.0)
        p.quads(PAPER, [[nose, (-0.139, 0.0, 0.0285)], [keel, fold]], thick=0.0012, facing=away)
        inner = (0.14, s * 0.035, 0.05)
        outer = (0.14, s * 0.055, 0.052)
        p.quads(PAPER, [[nose, nose[:]], [fold, inner]], thick=0.0012, facing=(0.0, 0.0, 1.0))
        p.quads(RED, [[nose, nose[:]], [inner, outer]], thick=0.0012, facing=(0.0, 0.0, 1.0))
        p.quads(PAPER, [[nose, nose[:]], [outer, tip]], thick=0.0012, facing=(0.0, 0.0, 1.0))
    return p


def _ball_point(lat, lon, r):
    """A point r from the ball's middle at a latitude and longitude in degrees."""
    a, b = radians(lat), radians(lon)
    return Vector((r * cos(a) * cos(b), r * cos(a) * sin(b), 0.031 + r * sin(a)))


def _ridge(p, path):
    """A folded edge of the sheet standing proud of the ball: a thin wedge along (lat, lon, height) points, sunk into it."""
    rings = []
    for lat, lon, proud in path:
        rings.append([_ball_point(lat - 9, lon - 5, 0.029), _ball_point(lat, lon, proud), _ball_point(lat + 9, lon + 5, 0.029)])
    lib.skin(p, PAPER, rings)


def _faint_rule(p, toward):
    """One short ruled line cut into the facet of the ball that looks most along `toward`."""
    paper = p._bm(PAPER)
    bmesh.ops.triangulate(paper, faces=paper.faces[:])
    paper.normal_update()
    face = max(paper.faces, key=lambda f: f.normal.dot(toward.normalized()))
    middle = face.calc_center_median()
    across = face.normal.orthogonal().normalized()
    if abs(across.z) < abs(face.normal.cross(across).z):
        across = face.normal.cross(across)
    pieces = [face]
    for side in (-0.0008, 0.0008):
        geom = pieces + list({e for f in pieces for e in f.edges}) + list({v for f in pieces for v in f.verts})
        bmesh.ops.bisect_plane(paper, geom=geom, plane_co=middle + across * side, plane_no=across)
        paper.normal_update()
        pieces = [f for f in paper.faces if (f.calc_center_median() - middle).length < 0.04 and f.normal.dot(face.normal) > 0.9999]
    strip = [f for f in pieces if abs((f.calc_center_median() - middle).dot(across)) < 0.0008]
    ink = p._bm(RULED)
    for f in strip:
        ink.faces.new([ink.verts.new(v.co) for v in f.verts])
    bmesh.ops.delete(paper, geom=strip, context="FACES_ONLY")


@piece("PaperBall01")
def paper_ball():
    """A crumpled sheet: an uneven faceted ball, long folded ridges over it, one short corner and a few faint ruled strokes."""
    p = Prop("SL_PaperBall_01")
    rng = Random(9)
    rings = []
    for i, lat in enumerate((-58, -34, -10, 16, 42, 66)):
        ring = []
        for k in range(9):
            lon = 40 * (k + 0.5 * (i % 2) + rng.uniform(-0.2, 0.2))
            ring.append(_ball_point(lat + rng.uniform(-9, 9), lon, 0.033 * rng.uniform(0.8, 1.12)))
        rings.append(ring)
    low = min(q.z for q in rings[0])
    for q in rings[0]:
        q.z = low
    lib.skin(p, PAPER, rings)
    _ridge(p, ((-30, 200, 0.033), (0, 235, 0.044), (25, 250, 0.04), (55, 285, 0.046), (68, 345, 0.035)))
    _ridge(p, ((-35, 300, 0.034), (-10, 320, 0.043), (8, 355, 0.038), (30, 20, 0.045), (20, 60, 0.033)))
    _ridge(p, ((45, 70, 0.034), (50, 130, 0.045), (20, 160, 0.039), (-12, 140, 0.043), (-35, 110, 0.033)))
    for lat, lon in ((28, 250), (2, 275), (50, 300)):
        _faint_rule(p, _ball_point(lat, lon, 1.0) - Vector((0, 0, 0.031)))
    corner = [_ball_point(12, 176, 0.028), _ball_point(44, 196, 0.028), _ball_point(14, 214, 0.028)]
    point = _ball_point(27, 190, 0.047)
    lib.skin(p, PAPER, [corner, [point.lerp(q, 0.18) for q in corner]])
    zmin = min(q.co.z for bm in p.parts.values() for q in bm.verts)
    for bm in p.parts.values():
        for q in bm.verts:
            q.co.z -= zmin
    return p


def _bag_ring(z, hu, hv, pinch=0.0, jog=0.0):
    """A paper bag's section: a rectangle with creased short sides (ten points)."""
    pts = [(-hu, -hv), (-hu * 0.3, -hv - jog), (hu * 0.45, -hv + jog), (hu, -hv), (hu - pinch, 0.0), (hu, hv), (hu * 0.2, hv + jog),
           (-hu * 0.5, hv - jog), (-hu, hv), (-hu + pinch, 0.0)]
    return [(x, y, z) for x, y in pts]


@piece("LunchBag01")
def lunch_bag():
    """A brown paper lunch bag: creased sides, the top folded over to the front, a heart drawn on it."""
    p = Prop("SL_LunchBag_01")
    stations = ((0.0, 0.062, 0.038, 0.0, 0.0), (0.012, 0.066, 0.042, 0.004, 0.0), (0.09, 0.064, 0.041, 0.009, 0.003),
                (0.17, 0.066, 0.037, 0.016, -0.002), (0.215, 0.065, 0.02, 0.012, 0.001), (0.245, 0.066, 0.007, 0.002, 0.0))
    inlay.shell(p, [_bag_ring(z, u, v, pinch, jog) for z, u, v, pinch, jog in stations], lambda i, k: TAN, caps=(TAN, TAN))
    flap = [(0.004, 0.243), (-0.01, 0.243), (-0.036, 0.2), (-0.047, 0.203), (-0.016, 0.256), (0.004, 0.256)]
    prism(p, TAN, flap, -0.067, 0.067, plane="x")
    paint_front(p, TAN, [(RED, q) for q in ds.fan(0.0, 0.095, [(0.0, 0.07), (0.028, 0.1), (0.02, 0.115), (0.008, 0.114), (0.0, 0.104),
                                                                 (-0.008, 0.114), (-0.02, 0.115), (-0.028, 0.1)])])
    return p


if __name__ == "__main__":
    lib.run(PIECES, "School")
