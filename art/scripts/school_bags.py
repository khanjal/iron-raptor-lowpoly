"""School bags: a day pack, a roll-top, a small child's pack with an animal face, a slumped open pack, a drawstring gym bag and a duffel.

Run:  blender --python art/scripts/school_bags.py
Sizes and parts are in docs/assets/briefs/school.md. Front is -Y, straps at the back (+Y), standing on z = 0. Zip lines, faces and
badges are colour in the surface. Two parts that can be painted apart use two swatches.
"""

from math import cos, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as ds
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, prism
from mathutils import Vector

EYE = "black"
BODY_BLUE = "label_blue"
NAVY = "navy"
STRAP = "black_c"
MUSTARD = "fabric_mustard"
TRIM = "dirt"
LEATHER = "leather_brown"
FUR = "teddy"
MUZZLE = "horn_cream"
PINE = "pine"
SAGE = "fabric_green"
SKY = "tile_blue"
WHITE = "paint_white"
GREY = "fabric_grey"
MOUTH = "hair_black"
BLACK, WEB, IRON, GALV, PAPER, LINING = "black", "black_b", "metal_dark", "metal_galv", "paper", "shadow"

PIECES, piece = lib.registry()


# ---- shared ------------------------------------------------------------------------------------------------------------------------

def outline(half, z0, z1, round_top, round_low=0.025):
    """A bag's silhouette seen from the front: sixteen (x, z) points, a flat bottom and an arched top."""
    low, top = round_low, round_top
    right = [(half - low, z0), (half - low * 0.3, z0 + low * 0.3), (half, z0 + low), (half, z0 + (z1 - z0) * 0.45), (half, z1 - top),
             (half - top * 0.13, z1 - top * 0.5), (half - top * 0.5, z1 - top * 0.13), (half - top, z1)]
    return right + [(-x, z) for x, z in right[::-1]]


def scaled(points, kx, kz, z0):
    return [(x * kx, z0 + (z - z0) * kz) for x, z in points]


def loaf(p, points, stations, paint, caps):
    """A soft body lofted from back to front: `stations` are (y, width scale, height scale, lift) from the back (large y) forward."""
    base = min(z for _, z in points)
    rings = [[(x, y, z + lift) for x, z in scaled(points, kx, kz, base)] for y, kx, kz, lift in stations]
    inlay.shell(p, rings, paint, caps=caps)


def band(p, colour, path, width, thick, across=(1.0, 0.0, 0.0)):
    """A flat strap along a path: `width` along `across`, `thick` square to both."""
    pts = [Vector(q) for q in path]
    side = Vector(across).normalized()
    rings = []
    for i, here in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out = d.cross(side).normalized() * thick / 2
        w = side * width / 2
        rings.append([here - w - out, here + w - out, here + w + out, here - w + out])
    lib.skin(p, colour, rings)


def shoulder_straps(p, colour, x, y_back, top, low, width=0.042):
    """Two padded straps sewn in at the top and at the bottom of the back, bowing out behind, each with a slider."""
    for s in (-1, 1):
        path = [(s * x * 0.72, y_back - 0.015, top), (s * x * 0.9, y_back + 0.022, top - 0.025), (s * x, y_back + 0.032, top - 0.11),
                (s * x * 1.12, y_back + 0.026, (top + low) / 2 - 0.02)]
        band(p, colour, path, width, 0.014)
        tail = [path[-1], (s * x * 1.2, y_back + 0.01, low + 0.04), (s * x * 1.16, y_back - 0.012, low + 0.018)]
        band(p, WEB, tail, width * 0.55, 0.007)
        a, b = Vector(tail[0]), Vector(tail[1])
        band(p, IRON, [a.lerp(b, 0.15), a.lerp(b, 0.32)], width * 0.75, 0.014)


def haul_loop(p, colour, y, z, half=0.038, rise=0.032):
    path = [(-half, y, z - 0.012), (-half * 0.85, y, z + rise * 0.7), (-half * 0.4, y, z + rise), (half * 0.4, y, z + rise),
            (half * 0.85, y, z + rise * 0.7), (half, y, z - 0.012)]
    lib.sweep(p, colour, path, 0.0075, n=6)


def pocket_d(cx, side, half_y, out):
    """A half-round outline for a side pocket: flat against the body at x = cx, bulging towards `side`."""
    pts = [(cx, -half_y), (cx + side * out * 0.62, -half_y * 0.9), (cx + side * out * 0.93, -half_y * 0.55),
           (cx + side * out, -half_y * 0.15),
           (cx + side * out, half_y * 0.15), (cx + side * out * 0.93, half_y * 0.55), (cx + side * out * 0.62, half_y * 0.9), (cx, half_y)]
    return lib.counter_clockwise(pts)


def side_pocket(p, colour, side, x, top, out=0.05):
    """An open-topped stretch pocket low on one side, with a binding round its mouth."""
    cx = side * x
    outer = pocket_d(cx, side, 0.065, out)
    inner = pocket_d(cx + side * 0.006, side, 0.058, out - 0.012)
    lib.frame(p, colour, outer, inner, 0.03, top)
    prism(p, colour, pocket_d(cx + side * 0.0015, side, 0.0632, out - 0.0032), 0.018, 0.031, bevel=0.004)
    lib.frame(p, WEB, pocket_d(cx - side * 0.0015, side, 0.067, out + 0.0035), pocket_d(cx + side * 0.008, side, 0.0562, out - 0.0145),
              top - 0.006, top + 0.004)


def bottle(p, centre, z0):
    """A drinking bottle: a body with a grip band, a shoulder, a cap and a loop."""
    x, y = centre
    lib.lathe(p, "trailer_teal", [(z0, 0.026), (z0 + 0.008, 0.032), (z0 + 0.16, 0.032), (z0 + 0.19, 0.018), (z0 + 0.2, 0.018)],
              centre=centre, n=12)
    lib.lathe(p, "linen", [(z0 + 0.105, 0.0338), (z0 + 0.135, 0.0338)], centre=centre, n=12)
    lib.lathe(p, "cap_red", [(z0 + 0.198, 0.021), (z0 + 0.225, 0.021), (z0 + 0.23, 0.012)], centre=centre, n=12)
    lib.sweep(p, "cap_red", [(x, y - 0.011, z0 + 0.226), (x, y - 0.008, z0 + 0.246),
                           (x, y + 0.008, z0 + 0.246), (x, y + 0.011, z0 + 0.226)],
              0.004, n=4)


def zip_pull(p, at, drop=0.035):
    x, y, z = at
    block(p, GALV, (x - 0.008, y - 0.006, z - 0.008), (x + 0.008, y + 0.004, z + 0.004), cut=0.002)
    band(p, WEB, [(x, y - 0.004, z - 0.006), (x, y - 0.008, z - drop)], 0.009, 0.004)


# ---- day pack ------------------------------------------------------------------------------------------------------------------------

@piece("Backpack01")
def day_pack():
    """A soft rounded day pack: main body with a zip inlaid over its top, a bulging front pocket with its own zip, side pockets with a
    bottle in one, two padded straps, a haul loop and a reflective tab."""
    p = Prop("SL_Backpack_01")
    body = outline(0.14, 0.0, 0.45, 0.11, round_low=0.035)
    stations = ((0.085, 0.86, 0.95, 0.004), (0.068, 0.97, 0.99, 0.0), (0.03, 1.02, 1.01, 0.0), (0.0, 1.02, 1.01, 0.0),
                (-0.011, 1.02, 1.01, 0.0), (-0.05, 0.98, 0.98, 0.0), (-0.072, 0.89, 0.92, 0.004), (-0.082, 0.76, 0.84, 0.012))

    def paint(i, k):
        if i == 3 and 2 <= k <= 12:
            return WEB
        if k == 15:
            return "rubber"
        return NAVY if i == 0 else BODY_BLUE
    loaf(p, body, stations, paint, (NAVY, BODY_BLUE))
    pocket = outline(0.108, 0.026, 0.215, 0.07)
    loaf(p, pocket, ((-0.07, 0.96, 0.98, 0.0), (-0.098, 1.0, 1.0, 0.0), (-0.106, 1.0, 1.0, 0.0), (-0.122, 0.84, 0.86, 0.01)),
         lambda i, k: WEB if i == 1 and 3 <= k <= 11 else NAVY, (NAVY, NAVY))
    ds.paint(p, BODY_BLUE, [("basket_orange", inlay.rect(-0.03, 0.3, 0.03, 0.325))], where=lambda c: c.y < -0.07)
    ds.paint(p, NAVY, [("white_b", inlay.rect(-0.04, 0.08, 0.04, 0.092))], where=lambda c: c.y < -0.11)
    zip_pull(p, (0.104, -0.105, 0.155))
    zip_pull(p, (-0.139, -0.008, 0.33))
    for s in (-1, 1):
        side_pocket(p, NAVY, s, 0.138, 0.13 if s < 0 else 0.14, out=0.084 if s < 0 else 0.048)
    bottle(p, (-0.18, 0.0), 0.03)
    haul_loop(p, WEB, 0.035, 0.452)
    shoulder_straps(p, STRAP, 0.075, 0.085, 0.42, 0.02)
    return p


# ---- roll-top ------------------------------------------------------------------------------------------------------------------------

@piece("Backpack02")
def roll_top():
    """A tall roll-top: a straight-sided body, the closure rolled along the top with its end clips, a centre strap over it down to a
    buckle, a flat front pocket, straps and a haul loop."""
    p = Prop("SL_Backpack_02")
    body = outline(0.145, 0.0, 0.44, 0.035, round_low=0.03)
    stations = ((0.08, 0.9, 0.97, 0.003), (0.062, 0.99, 1.0, 0.0), (-0.05, 1.0, 1.0, 0.0), (-0.07, 0.95, 0.98, 0.002),
                (-0.078, 0.86, 0.95, 0.006))

    def paint(_, k):
        return TRIM if k in (15, 0, 14) else MUSTARD
    loaf(p, body, stations, paint, (MUSTARD, MUSTARD))
    ds.paint(p, MUSTARD, [(TRIM, inlay.rect(-0.2, 0.0, 0.2, 0.085))], where=lambda c: c.y < -0.05)
    lib.tube(p, MUSTARD, "x", [(-0.136, 0.03, 0.026, 0.008, 0.447), (-0.12, 0.052, 0.042, 0.005, 0.455),
                                        (0.12, 0.052, 0.042, 0.005, 0.455), (0.136, 0.03, 0.026, 0.008, 0.447)], n=10)
    for x in (-0.085, 0.085):
        lib.tube(p, TRIM, "x", [(x - 0.007, 0.0538, 0.0436, 0.005, 0.455), (x + 0.007, 0.0538, 0.0436, 0.005, 0.455)], n=10)
    for s in (-1, 1):
        lib.tube(p, IRON, "x", [(s * 0.135 - 0.009, 0.017, 0.022, 0.006, 0.447), (s * 0.135 + 0.009, 0.017, 0.022, 0.006, 0.447)], n=6)
    front = outline(0.098, 0.03, 0.2, 0.025)
    loaf(p, front, ((-0.07, 0.98, 0.99, 0.0), (-0.093, 1.0, 1.0, 0.0), (-0.104, 0.9, 0.9, 0.008)), lambda i, k: TRIM,
         (TRIM, TRIM))
    ds.paint(p, TRIM, [(WEB, inlay.rect(-0.078, 0.162, 0.078, 0.172))], where=lambda c: c.y < -0.095)
    band(p, WEB, [(0.0, 0.035, 0.493), (0.0, -0.012, 0.497), (0.0, -0.047, 0.475), (0.0, -0.058, 0.44), (0.0, -0.081, 0.405),
                  (0.0, -0.085, 0.3)], 0.03, 0.007)
    block(p, IRON, (-0.026, -0.096, 0.27), (0.026, -0.078, 0.318), cut=0.005)
    ds.paint(p, IRON, [(GALV, inlay.rect(-0.013, 0.281, 0.013, 0.305))], where=lambda c: c.y < -0.09)
    band(p, WEB, [(0.0, -0.085, 0.275), (0.0, -0.082, 0.235)], 0.03, 0.006)
    haul_loop(p, LEATHER, 0.06, 0.442, half=0.035, rise=0.045)
    shoulder_straps(p, LEATHER, 0.078, 0.08, 0.41, 0.02)
    return p


# ---- child's pack ----------------------------------------------------------------------------------------------------------------------

@piece("Backpack03")
def child_pack():
    """A small child's pack with an animal face: a round body with a flat face, two ears, eyes, muzzle, nose and cheeks in colour, a zip
    round the top, straps and a loop."""
    p = Prop("SL_Backpack_03")
    body = outline(0.12, 0.0, 0.27, 0.095, round_low=0.05)
    stations = ((0.058, 0.82, 0.93, 0.006), (0.04, 0.98, 0.99, 0.0), (0.008, 1.02, 1.01, 0.0), (-0.002, 1.02, 1.01, 0.0),
                (-0.034, 0.98, 0.98, 0.0), (-0.052, 0.9, 0.93, 0.006))
    loaf(p, body, stations, lambda i, k: "dark_brown" if i == 2 and 3 <= k <= 11 else FUR, (FUR, FUR))
    for s in (-1, 1):
        lib.tube(p, FUR, "y", [(-0.03, 0.033, 0.033, s * 0.078, 0.262), (-0.018, 0.045, 0.045, s * 0.078, 0.262),
                                   (0.012, 0.045, 0.045, s * 0.078, 0.262), (0.022, 0.034, 0.034, s * 0.078, 0.262)], n=12)
        ds.paint(p, FUR, [("pink", lib.circle(10, 0.024, s * 0.082, 0.275))], where=lambda c: c.y < -0.029 and c.z > 0.24)

    def face(c):
        return c.y < -0.045
    ds.paint(p, FUR, [(MUZZLE, ds.oval(0.0, 0.098, 0.062, 0.046, n=14))], where=face)
    for s in (-1, 1):
        ds.paint(p, FUR, [(EYE, ds.oval(s * 0.043, 0.162, 0.014, 0.017, n=10))], where=face)
        ds.paint(p, EYE, [(WHITE, ds.oval(s * 0.043 + 0.004, 0.168, 0.0045, 0.005, n=6))], where=face, level=2)
        ds.paint(p, FUR, [("fabric_pink", ds.oval(s * 0.078, 0.128, 0.016, 0.011, n=10))], where=face)
    ds.paint(p, MUZZLE, [(MOUTH, [(-0.02, 0.12), (0.02, 0.12), (0.006, 0.101), (-0.006, 0.101)])], where=face, level=2)
    ds.paint(p, MUZZLE, [(MOUTH, inlay.rect(-0.003, 0.08, 0.003, 0.101)),
                               (MOUTH, [(-0.024, 0.086), (0.0, 0.075), (0.024, 0.086), (0.024, 0.079), (0.0, 0.068),
                                               (-0.024, 0.079)])], where=face, level=2)
    haul_loop(p, "label_red", 0.015, 0.272, half=0.03, rise=0.028)
    shoulder_straps(p, "label_red", 0.062, 0.06, 0.24, 0.02, width=0.032)
    zip_pull(p, (0.121, -0.002, 0.16), drop=0.028)
    return p


# ---- slumped open pack ---------------------------------------------------------------------------------------------------------------

def _slump_ring(half_x, half_y, z_back, z_front, lean):
    """One cross-section of the sagging bag: twelve points round, higher at the back than at the front."""
    pts = []
    for k in range(12):
        a = 2 * pi * (k + 0.5) / 12
        x, y = cos(a), sin(a)
        x = abs(x) ** 0.6 * (1 if x >= 0 else -1) * half_x
        v = abs(y) ** 0.6 * (1 if y >= 0 else -1)
        pts.append((x, v * half_y + lean, z_front + (z_back - z_front) * (v + 1) / 2))
    return pts


def _tilted_book(p, colour, foot, head, width, thick):
    """A book standing tilted from foot to head: covers and spine in one colour round a page block."""
    a, b = Vector(foot), Vector(head)
    d = (b - a).normalized()
    side = Vector((1, 0, 0))
    out = d.cross(side).normalized()
    long = (b - a).length

    def slab(name, w0, w1, t0, t1, s0, s1):
        corners = ((w0, t0), (w1, t0), (w1, t1), (w0, t1))
        lib.skin(p, name, [[a + d * s + side * w + out * t for w, t in corners] for s in (s0, s1)])

    half, board = width / 2, 0.006
    slab(colour, -half, half, -thick / 2, -thick / 2 + board, 0.0, long)
    slab(colour, -half, half, thick / 2 - board, thick / 2, 0.0, long)
    slab(colour, -half + 0.0015, -half + 0.0085, -thick / 2 + board - 0.001, thick / 2 - board + 0.001, 0.001, long - 0.001)
    slab(PAPER, -half + 0.007, half - 0.006, -thick / 2 + board - 0.0005, thick / 2 - board + 0.0005, 0.004, long - 0.006)


@piece("Backpack04")
def slumped_pack():
    """A pack slumped on the floor and left open: a sagging hollow body, dark lining inside, the zip round its mouth, two books and a
    folder sticking out, the lid flap flopped back and the straps trailing."""
    p = Prop("SL_Backpack_04")
    outer = [_slump_ring(0.135, 0.09, 0.0, 0.0, -0.005), _slump_ring(0.162, 0.118, 0.035, 0.035, -0.012),
             _slump_ring(0.158, 0.112, 0.13, 0.09, -0.008), _slump_ring(0.14, 0.092, 0.235, 0.15, 0.004)]
    rim = _slump_ring(0.143, 0.095, 0.246, 0.161, 0.004)
    lip = _slump_ring(0.128, 0.081, 0.244, 0.159, 0.004)
    inner = [_slump_ring(0.142, 0.096, 0.13, 0.085, -0.008), _slump_ring(0.135, 0.094, 0.035, 0.035, -0.01),
             _slump_ring(0.11, 0.072, 0.016, 0.016, -0.006)]
    rings = outer + [rim, lip] + inner
    colours = (PINE, SAGE, SAGE, WEB, WEB, LINING, LINING, LINING)
    inlay.shell(p, rings, lambda i, k: colours[i], caps=(PINE, LINING))
    flap = [(0.092, 0.241), (0.128, 0.256), (0.165, 0.23), (0.178, 0.17)]
    path = [(0.0, y, z) for y, z in flap]
    band(p, SAGE, path, 0.24, 0.016)
    band(p, WEB, [(0.0, 0.176, 0.19), (0.0, 0.181, 0.162)], 0.246, 0.019)
    _tilted_book(p, "book_red", (-0.04, 0.02, 0.019), (-0.055, 0.035, 0.305), 0.16, 0.04)
    _tilted_book(p, "book_blue", (0.04, -0.028, 0.019), (0.072, -0.07, 0.27), 0.14, 0.032)
    band(p, "paint_yellow", [(0.01, 0.055, 0.018), (0.02, 0.07, 0.29)], 0.19, 0.006)
    loaf(p, outline(0.1, 0.022, 0.11, 0.035), ((-0.1, 0.96, 0.98, 0.0), (-0.135, 0.98, 0.97, 0.0), (-0.15, 0.82, 0.85, 0.006)),
         lambda i, k: WEB if i == 0 and 3 <= k <= 11 else PINE, (PINE, PINE))
    zip_pull(p, (0.07, -0.137, 0.105), drop=0.03)
    haul_loop(p, WEB, 0.105, 0.236, half=0.035, rise=0.035)
    for s in (-1, 1):
        path = [(s * 0.07, 0.09, 0.14), (s * 0.085, 0.13, 0.085), (s * 0.11, 0.162, 0.012), (s * 0.15, 0.21, 0.008),
                (s * 0.12, 0.25, 0.008)]
        band(p, STRAP, path, 0.04, 0.012)
        band(p, WEB, [path[-1], (s * 0.085, 0.245, 0.006), (s * 0.06, 0.19, 0.006), (s * 0.055, 0.095, 0.022)], 0.02, 0.007)
    return p


# ---- drawstring gym bag ------------------------------------------------------------------------------------------------------------------

def _sack_ring(z, half_x, half_y, pleat=0.0):
    """A sack's section: sixteen points round a squarish oval, every other one pulled in by `pleat` to gather the cloth."""
    pts = []
    for k in range(16):
        a = 2 * pi * k / 16
        x, y = cos(a), sin(a)
        r = 1.0 - (pleat if k % 2 else 0.0)
        pts.append((abs(x) ** 0.75 * (1 if x >= 0 else -1) * half_x * r, abs(y) ** 0.75 * (1 if y >= 0 else -1) * half_y * r, z))
    return pts


@piece("Backpack05")
def drawstring_bag():
    """A drawstring gym bag: a soft sack gathered at its neck with a ruffled mouth, a colour band below, a ball badge, and the two cords
    running from the neck down to eyelets in the bottom corners."""
    p = Prop("SL_Backpack_05")
    stations = ((0.0, 0.14, 0.05, 0.0), (0.02, 0.168, 0.068, 0.0), (0.09, 0.17, 0.076, 0.02), (0.19, 0.152, 0.068, 0.02),
                (0.29, 0.13, 0.05, 0.04), (0.35, 0.082, 0.032, 0.18), (0.372, 0.074, 0.028, 0.24), (0.4, 0.105, 0.04, 0.3))
    rings = [_sack_ring(*s) for s in stations]
    mouth = [_sack_ring(0.398, 0.09, 0.03, 0.3), _sack_ring(0.365, 0.062, 0.02, 0.2)]
    colours = (NAVY, NAVY, SKY, SKY, SKY, SKY, SKY, LINING, LINING)
    inlay.shell(p, rings + mouth, lambda i, k: colours[i], caps=(NAVY, LINING))
    ds.paint(p, SKY, [("cream", lib.circle(14, 0.052, 0.0, 0.16))], where=lambda c: c.y < -0.04)
    ds.paint(p, "cream", [("basket_orange", lib.circle(10, 0.034, 0.0, 0.16))], where=lambda c: c.y < -0.04, level=2)
    loop = [(x * 1.07, y * 1.14, 0.358) for x, y, _ in _sack_ring(0.358, 0.082, 0.03)]
    lib.sweep(p, WHITE, loop, 0.006, n=5, closed=True)
    for s in (-1, 1):
        cord = [(s * 0.082, 0.012, 0.358), (s * 0.15, 0.04, 0.32), (s * 0.186, 0.052, 0.21), (s * 0.183, 0.048, 0.09),
                (s * 0.157, 0.034, 0.03)]
        lib.sweep(p, WHITE, cord, 0.006, n=5)
        lib.tube(p, GALV, "y", [(0.024, 0.016, 0.016, s * 0.147, 0.03), (0.05, 0.015, 0.015, s * 0.147, 0.03)], n=8)
        tail = [(s * 0.02, -0.031, 0.36), (s * 0.045, -0.055, 0.31), (s * 0.048, -0.072, 0.255)]
        lib.sweep(p, WHITE, tail, 0.0045, n=5)
        lib.rod(p, IRON, tail[-1], (s * 0.049, -0.075, 0.235), 0.008, n=6)
    return p


# ---- duffel ------------------------------------------------------------------------------------------------------------------------------

def _barrel_ring(x, k, z_mid=0.14):
    """A duffel's section at x: sixteen points, round with a flat bottom, shrunk by `k` about its middle."""
    pts = []
    for i in range(16):
        a = 2 * pi * (i + 0.5) / 16
        y, z = 0.14 * cos(a), 0.142 * sin(a)
        pts.append((x, y * k, z_mid + max(z, -0.128) * k))
    return pts


@piece("GymBag01")
def duffel():
    """A duffel: a barrel body with a zip along the top, two end panels with their pockets, two carry handles looping up from front and
    back and joined by a grip wrap, a shoulder strap clipped to the ends and lying behind, and feet."""
    p = Prop("SL_GymBag_01")
    stations = ((-0.275, 0.82), (-0.26, 0.95), (-0.235, 1.0), (-0.205, 1.0), (0.205, 1.0), (0.235, 1.0), (0.26, 0.95), (0.275, 0.82))
    rings = [_barrel_ring(x, k) for x, k in stations]

    def paint(i, k):
        if i == 3 and k == 3:
            return WEB
        if i in (2, 4):
            return "rubber_b"
        return GREY if i in (0, 1, 5, 6) else "fabric_red"
    inlay.shell(p, rings, paint, caps=(GREY, GREY))
    for s in (-1, 1):
        lib.tube(p, STRAP, "x", [(s * 0.268, 0.072, 0.066, 0.0, 0.125), (s * 0.29, 0.06, 0.054, 0.0, 0.125)][::s], n=12)
        lib.tube(p, GALV, "x", [(s * 0.2895, 0.05, 0.005, 0.0, 0.15), (s * 0.293, 0.046, 0.004, 0.0, 0.15)][::s], n=6)
    ds.paint(p, "fabric_red", [(WHITE, inlay.rect(-0.09, 0.105, 0.09, 0.135))], where=lambda c: c.y < -0.12)
    for s in (-1, 1):
        path = [(-0.095, s * 0.139, 0.09), (-0.095, s * 0.144, 0.17), (-0.095, s * 0.115, 0.265), (-0.075, s * 0.05, 0.335),
                (-0.045, s * 0.012, 0.352), (0.045, s * 0.012, 0.352), (0.075, s * 0.05, 0.335), (0.095, s * 0.115, 0.265),
                (0.095, s * 0.144, 0.17), (0.095, s * 0.139, 0.09)]
        lib.sweep(p, "black_b", path, 0.011, n=6)
    lib.tube(p, LEATHER, "x", [(-0.047, 0.027, 0.018, 0.0, 0.353), (0.047, 0.027, 0.018, 0.0, 0.353)], n=10)
    strap = [(-0.24, 0.07, 0.262), (-0.255, 0.15, 0.2), (-0.23, 0.19, 0.03), (-0.17, 0.215, 0.007), (0.0, 0.24, 0.007),
             (0.17, 0.215, 0.007), (0.23, 0.19, 0.03), (0.255, 0.15, 0.2), (0.24, 0.07, 0.262)]
    band(p, WEB, strap, 0.035, 0.008, across=(0.0, 1.0, 0.0))
    band(p, LEATHER, strap[3:6], 0.052, 0.013, across=(0.0, 1.0, 0.0))
    for s in (-1, 1):
        block(p, GALV, (s * 0.235 - 0.012, 0.052, 0.248), (s * 0.235 + 0.012, 0.08, 0.272), cut=0.004)
        for y in (-0.055, 0.055):
            lib.pin(p, BLACK, (s * 0.17, y), 0.014, 0.0, 0.016, n=8)
    zip_pull(p, (0.19, -0.03, 0.285), drop=0.02)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "School")
