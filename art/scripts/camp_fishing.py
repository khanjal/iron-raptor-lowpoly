"""Rods, tackle, nets, a creel, a paddle and a life jacket (docs/assets/briefs/camping.md, Fishing).

Run:  blender --python art/scripts/camp_fishing.py
Hand things lie along X, front is -Y, the ground is z = 0. Line and net cords are closed tubes 5 mm across.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camp_lib as camp
import fresh_lib as lib
import nature_lib as nat
from camp_lib import Cloth, hoop, tube
from fresh_lib import Prop, block, lathe, prism
from mathutils import Vector

CORK, METAL, DARK, BLACK, STEEL = "wood_light", "metal_galv", "metal_dark", "black", "office_grey"
LINE, LEATHER, RED, WHITE = camp.CORD, "leather_brown", "label_red", "label_white"
HINGE = "hinge"
LINE_R = 0.0025

PIECES, piece = lib.registry()


# ---- rods ----------------------------------------------------------------------------------------------------------------------------

def _rod_line(tip, reel, reel_z, tip_z):
    """The height of a rod that rests on its reel and its tip, at x."""
    def z(x):
        return reel_z + (tip_z - reel_z) * (x - reel) / (tip - reel)
    return z


def _blank(p, colour, z, stations):
    """The tapered blank through (x, radius) stations."""
    lib.sweep(p, colour, [(x, 0, z(x)) for x, _ in stations], [r for _, r in stations], n=6)


def _guides(p, z, guides, blank_radius):
    """Rings standing under the blank; returns the points the line rests on."""
    def guide(x, size):
        centre = z(x) - blank_radius(x) - size + 0.0015
        hoop(p, METAL, (x, 0, centre), size, 0.0025, (1, 0, 0), n=6)
        return Vector((x, 0, centre - size + 0.0035))
    return [guide(x, size) for x, size in guides]


def _spinning_reel(p, x, seat):
    """The reel under its seat: foot, stem, gear body, spool toward the tip, bail wire and crank."""
    mid = 0.05
    block(p, DARK, (x - 0.045, -0.006, seat - 0.022), (x + 0.045, 0.006, seat - 0.01))
    tube(p, DARK, [(x, 0, seat - 0.016), (x + 0.008, 0, mid + 0.02)], 0.008, n=6)
    prism(p, DARK, [(x - 0.03, mid - 0.022), (x + 0.012, mid - 0.028), (x + 0.028, mid), (x + 0.012, mid + 0.026),
                    (x - 0.02, mid + 0.02)], -0.017, 0.017, plane="y")
    lathe(p, METAL, [(x + 0.022, 0.016), (x + 0.03, 0.03), (x + 0.036, 0.022), (x + 0.064, 0.022), (x + 0.07, 0.03),
                     (x + 0.076, 0.012)], centre=(0.0, mid), axis="x", n=10)
    bail = [(x + 0.05, mid * cos(radians(a)) * -0.72, mid - (mid - LINE_R) * sin(radians(a))) for a in range(0, 181, 30)]
    tube(p, STEEL, [(x + 0.012, -0.015, mid)] + bail + [(x + 0.012, 0.015, mid)], LINE_R, n=4)
    tube(p, STEEL, [(x - 0.008, -0.012, mid), (x - 0.008, -0.045, mid)], 0.006, n=6)
    tube(p, STEEL, [(x - 0.008, -0.042, mid), (x - 0.04, -0.048, mid - 0.025)], 0.004, n=4)
    tube(p, BLACK, [(x - 0.04, -0.043, mid - 0.025), (x - 0.04, -0.072, mid - 0.025)], 0.009, n=6)


@piece("FishingRod01")
def spinning_rod():
    """A spinning rod: a cork grip, the reel hung under it, shrinking guides and the line run through them to a lure."""
    p = Prop("CP_FishingRod_01")
    reel, seat = -0.62, 0.135
    z = _rod_line(0.95, reel, seat, 0.02)
    _blank(p, "book_blue", z, ((-0.94, 0.009), (-0.3, 0.0075), (0.3, 0.0055), (0.95, 0.0032)))
    lib.sweep(p, CORK, [(x, 0, z(x)) for x in (-0.93, -0.72, -0.68)], [0.015, 0.014, 0.011], n=8)
    lib.sweep(p, BLACK, [(x, 0, z(x)) for x in (-0.95, -0.925)], 0.016, n=8)
    lib.sweep(p, DARK, [(x, 0, z(x)) for x in (-0.685, -0.555)], 0.012, n=8)
    lib.sweep(p, CORK, [(x, 0, z(x)) for x in (-0.56, -0.47)], [0.013, 0.01], n=8)
    _spinning_reel(p, reel, z(reel))
    rests = _guides(p, z, ((-0.22, 0.02), (0.12, 0.015), (0.42, 0.011), (0.68, 0.008), (0.945, 0.006)),
                    lambda x: 0.0072 - 0.004 * (x + 0.22) / 1.17)
    path = [Vector((reel + 0.052, 0, 0.0715))] + rests + [Vector((1.0, 0, 0.006))]
    tube(p, LINE, path, LINE_R, n=3)
    lathe(p, "gold", [(0.99, 0.002), (1.01, 0.012), (1.05, 0.01), (1.065, 0.002)], centre=(0.0, 0.012), axis="x", n=6)
    return p


def _fly_reel(p, x, seat):
    """A round open-framed reel under the butt, seen as a disc from the side."""
    mid = 0.047
    for y in (-0.018, 0.014):
        lathe(p, DARK, [(y, mid - 0.006), (y + 0.004, mid)], centre=(x, mid), axis="y", n=12)
    lathe(p, "cream", [(-0.016, 0.028), (0.016, 0.028)], centre=(x, mid), axis="y", n=10)
    lathe(p, STEEL, [(-0.024, 0.009), (-0.017, 0.009)], centre=(x, mid), axis="y", n=8)
    tube(p, BLACK, [(x + 0.022, -0.016, mid - 0.012), (x + 0.022, -0.034, mid - 0.012)], 0.006, n=6)
    for a in (210, 330):
        px, pz = x + 0.037 * cos(radians(a)), mid + 0.037 * sin(radians(a))
        tube(p, STEEL, [(px, -0.017, pz), (px, 0.017, pz)], 0.003, n=4)
    block(p, STEEL, (x - 0.008, -0.006, mid + 0.035), (x + 0.008, 0.006, seat - 0.008))
    block(p, STEEL, (x - 0.045, -0.0075, seat - 0.016), (x + 0.045, 0.0075, seat - 0.008))


@piece("FishingRod02")
def fly_rod():
    """A long fly rod: a short cork grip, the round reel at the very end and many small snake guides."""
    p = Prop("CP_FishingRod_02")
    reel, seat = -1.22, 0.112
    z = _rod_line(1.3, reel, seat, 0.018)
    _blank(p, "roof_green", z, ((-1.29, 0.0075), (-0.5, 0.006), (0.4, 0.0042), (1.3, 0.0028)))
    lib.sweep(p, CORK, [(x, 0, z(x)) for x in (-1.14, -1.1, -0.98, -0.9, -0.87)], [0.011, 0.015, 0.012, 0.014, 0.008], n=8)
    lib.sweep(p, "wood_dark", [(x, 0, z(x)) for x in (-1.3, -1.135)], 0.012, n=8)
    _fly_reel(p, reel, z(reel))
    rests = _guides(p, z, ((-0.55, 0.014), (-0.2, 0.009), (0.12, 0.0075), (0.42, 0.0068), (0.72, 0.006), (1.0, 0.0055),
                           (1.295, 0.005)), lambda x: 0.0061 - 0.0033 * (x + 0.55) / 1.85)
    path = [Vector((reel + 0.02, 0, 0.0755))] + rests + [Vector((1.33, 0, 0.004))]
    tube(p, "paint_yellow", path, LINE_R, n=3)
    return p


@piece("FishingRod03")
def cane_rod():
    """A cane pole: jointed bamboo, a line tied at its thin end and coiled on the ground to a bobber and hook."""
    p = Prop("CP_FishingRod_03")
    z = _rod_line(1.2, -1.2, 0.016, 0.0055)
    _blank(p, "straw", z, ((-1.2, 0.015), (0.0, 0.01), (1.2, 0.005)))
    for k in range(1, 8):
        x = -1.2 + 0.29 * k
        r = 0.015 - 0.01 * (x + 1.2) / 2.4
        lib.sweep(p, "wood_dark", [(x - 0.008, 0, z(x - 0.008)), (x + 0.008, 0, z(x + 0.008))], r + 0.0018, n=6)
    path = [(1.195, 0, 0.0075), (1.24, -0.04, LINE_R), (1.2, -0.13, LINE_R), (0.98, -0.17, LINE_R), (0.72, -0.12, LINE_R),
            (0.6, -0.17, LINE_R), (0.5, -0.19, 0.02), (0.36, -0.19, 0.02), (0.22, -0.17, LINE_R), (0.1, -0.15, LINE_R)]
    tube(p, LINE, path, LINE_R, n=3)
    lathe(p, WHITE, [(0.385, 0.006), (0.405, 0.022), (0.431, 0.0275)], centre=(-0.19, 0.028), axis="x", n=8)
    lathe(p, RED, [(0.428, 0.0285), (0.455, 0.022), (0.475, 0.006)], centre=(-0.19, 0.028), axis="x", n=8)
    tube(p, STEEL, [(0.105, -0.15, 0.003), (0.06, -0.145, 0.003), (0.045, -0.165, 0.003), (0.065, -0.175, 0.003)], 0.003, n=4)
    return p


# ---- tackle box ----------------------------------------------------------------------------------------------------------------------

def _ring(hx, hy, z, cy=0.0):
    return [Vector((-hx, cy - hy, z)), Vector((hx, cy - hy, z)), Vector((hx, cy + hy, z)), Vector((-hx, cy + hy, z))]


def _lure(p, at, colour, length=0.05):
    """A small plug: a spindle lying on z = at.z."""
    x, y, z = at
    r = length * 0.16
    lathe(p, colour, [(x - length / 2, r * 0.3), (x - length * 0.15, r), (x + length * 0.25, r * 0.7), (x + length / 2, r * 0.15)],
          centre=(y, z + r * 0.86), axis="x", n=6)


def _tray(p):
    """The tray that lifts out of the back half: a shallow hollow with dividers, on two short arms against the end walls."""
    with p.part("Tray", pivot=(0, 0.052, 0.098), kind="slide", axis="z", limit=0.06, rest=0.06, under=("Lid",)):
        lib.skin(p, "cream", [_ring(0.208, 0.054, 0.094, 0.052), _ring(0.208, 0.054, 0.124, 0.052), _ring(0.202, 0.048, 0.124, 0.052),
                              _ring(0.202, 0.048, 0.1, 0.052)])
        for x in (-0.07, 0.07):
            block(p, "cream", (x - 0.003, 0.002, 0.098), (x + 0.003, 0.102, 0.116))
        for s in (-1, 1):
            block(p, DARK, (min(s * 0.206, s * 0.2123), 0.03, 0.02), (max(s * 0.206, s * 0.2123), 0.05, 0.11))
        for x, colour in ((-0.135, RED), (0.0, "paint_yellow"), (0.14, "label_blue")):
            _lure(p, (x, 0.035, 0.099), colour)
            _lure(p, (x + 0.01, 0.072, 0.099), METAL, 0.04)


@piece("TackleBox01")
def tackle_box():
    """A tackle box standing open: the lid tipped back, the tray lifted, plugs and spools inside."""
    p = Prop("CP_TackleBox_01")
    lib.skin(p, "tractor_green", [_ring(0.21, 0.11, 0.0), _ring(0.22, 0.12, 0.02), _ring(0.22, 0.12, 0.14), _ring(0.212, 0.112, 0.14),
                                  _ring(0.212, 0.112, 0.012)])
    for x, colour in ((-0.14, "paper"), (-0.08, "paper")):
        lathe(p, colour, [(0.01, 0.026), (0.028, 0.026)], centre=(x, -0.06), n=8)
        lathe(p, BLACK, [(0.026, 0.01), (0.034, 0.01)], centre=(x, -0.06), n=6)
    _lure(p, (0.05, -0.065, 0.011), "basket_orange", 0.09)
    _lure(p, (0.15, -0.045, 0.011), RED, 0.07)
    block(p, STEEL, (-0.025, -0.127, 0.11), (0.025, -0.118, 0.138))
    _tray(p)
    with p.part("Lid", pivot=(0, 0.12, 0.14), kind=HINGE, axis="x", limit=-105, rest=-105):
        lib.skin(p, "tractor_green", [_ring(0.212, 0.112, 0.175), _ring(0.212, 0.112, 0.1415), _ring(0.22, 0.12, 0.1415),
                                      _ring(0.22, 0.12, 0.17), _ring(0.2, 0.1, 0.19)])
        tube(p, DARK, [(-0.07, 0, 0.188), (-0.055, 0, 0.215), (0.055, 0, 0.215), (0.07, 0, 0.188)], 0.008, n=6)
        block(p, STEEL, (-0.018, -0.128, 0.142), (0.018, -0.118, 0.168))
        for x in (-0.13, 0.13):
            tube(p, DARK, [(x - 0.035, 0.12, 0.1408), (x + 0.035, 0.12, 0.1408)], 0.005, n=6)
    return p


# ---- net, bucket, creel ----------------------------------------------------------------------------------------------------------------

def _oval(n, cx, rx, ry, z):
    return [Vector((cx + rx * cos(2 * pi * k / max(1, n) + pi), ry * sin(2 * pi * k / max(1, n) + pi), z)) for k in range(n)]


@piece("LandingNet01")
def landing_net():
    """A landing net set down on its bag and grip: an oval hoop, the bag hanging open from it in thin cords."""
    p = Prop("CP_LandingNet_01")
    top, n = 0.27, 12
    rings = [_oval(n, 0.26, 0.26, 0.2, top), _oval(n, 0.28, 0.23, 0.175, 0.17), _oval(n, 0.3, 0.18, 0.135, 0.08),
             _oval(n, 0.32, 0.1, 0.075, LINE_R)]
    tube(p, METAL, rings[0] + rings[0][:2], 0.009, n=6)
    for k in range(n):
        tube(p, "fabric_green", [ring[k] for ring in rings], LINE_R, n=3)
    for ring in rings[1:]:
        tube(p, "fabric_green", ring + ring[:2], LINE_R, n=3)
    for k, rise in ((1, 0.008), (4, 0.014)):
        middle = (rings[3][k] + rings[3][k + 6]) / 2 + Vector((0, 0, rise))
        tube(p, "fabric_green", [rings[3][k], middle, rings[3][k + 6]], LINE_R, n=3)
    tube(p, METAL, [(0.004, 0, top), (-0.5, 0, 0.082)], 0.012, n=6)
    tube(p, CORK, [(-0.49, 0, 0.086), (-0.72, 0, 0.019)], 0.019, n=8)
    hoop(p, LEATHER, (-0.732, 0, 0.022), 0.015, 0.004, (0, 1, 0))
    return p


@piece("BaitBucket01")
def bait_bucket():
    """A tin bait pail with soil and worms in it and its bail resting back."""
    p = Prop("CP_BaitBucket_01")
    lathe(p, METAL, [(0.0, 0.105), (0.015, 0.11), (0.22, 0.132), (0.23, 0.14), (0.245, 0.137), (0.24, 0.126), (0.02, 0.1)], n=12)
    lathe(p, "dirt", [(0.015, 0.1), (0.15, 0.117)], n=12)
    for x, y, turn in ((-0.04, -0.02, 0.4), (0.04, 0.03, 2.3), (0.02, -0.055, -0.7)):
        wave = ((-0.04, 0.0, 0.0), (-0.02, 0.014, 0.012), (0.0, 0.0, 0.016), (0.02, -0.014, 0.01), (0.04, 0.0, 0.0))
        tube(p, "pink", [(x + u * cos(turn) - v * sin(turn), y + u * sin(turn) + v * cos(turn), 0.152 + w) for u, v, w in wave],
             0.0065, n=5)
    for s in (-1, 1):
        block(p, DARK, (min(s * 0.127, s * 0.148), -0.016, 0.19), (max(s * 0.127, s * 0.148), 0.016, 0.228))
    arc = [(0.142 * cos(radians(a)), 0.1 * sin(radians(a)), 0.21 + 0.135 * sin(radians(a))) for a in range(0, 181, 30)]
    tube(p, DARK, arc, 0.005, n=5)
    tube(p, CORK, [(-0.035, 0.1, 0.345), (0.035, 0.1, 0.345)], 0.013, n=8)
    return p


def _creel_outline(k, z):
    """The basket's plan at scale k: a flat back against the hip and a bowed front."""
    shape = ((-0.17, 0.08), (-0.17, -0.02), (-0.13, -0.085), (-0.05, -0.115), (0.05, -0.115), (0.13, -0.085), (0.17, -0.02),
             (0.17, 0.08))
    return [Vector((x * k, y * k, z)) for x, y in shape]


@piece("Creel01")
def creel():
    """A wicker creel with a slot in its lid, a catch inside and a leather strap lying behind it."""
    p = Prop("CP_Creel_01")
    rings = [_creel_outline(k, z) for k, z in ((0.78, 0.0), (0.93, 0.05), (1.0, 0.1), (0.97, 0.15), (0.92, 0.2), (0.84, 0.2),
                                               (0.72, 0.015))]
    nat.Shell().loft(rings, lambda s, k: "tan_uniform" if (s + k) % 2 and s < 4 else "tan", caps=("wood_dark", "wood_dark")).commit(p)
    lathe(p, STEEL, [(-0.1, 0.004), (-0.05, 0.026), (0.03, 0.022), (0.075, 0.006), (0.095, 0.02), (0.1, 0.008)],
          centre=(-0.01, 0.036), axis="x", n=8)
    for s in (-1, 1):
        path = [(s * 0.14, 0.072, 0.17), (s * 0.15, 0.1, 0.16), (s * 0.13, 0.16, 0.008), (0.0, 0.21, 0.008)]
        tube(p, LEATHER, path, 0.008, n=4)
    with p.part("Lid", pivot=(0, 0.076, 0.2), kind=HINGE, axis="x", limit=-105):
        lid = nat.Shell().loft([_creel_outline(k, z) for k, z in ((0.95, 0.2), (0.95, 0.215), (0.84, 0.228))], CORK,
                               caps=("wood_dark", "tan"))
        top = len(lid.faces) - 1
        lid.split_face(top, 0.3, BLACK)
        lid.commit(p)
        block(p, LEATHER, (-0.016, -0.122, 0.185), (0.016, -0.1085, 0.212))
    return p


# ---- bank stick, lures, paddle, life jacket ---------------------------------------------------------------------------------------------

@piece("RodHolder01")
def rod_holder():
    """A bank stick pushed into the ground with a forked rest for the rod."""
    p = Prop("CP_RodHolder_01")
    lib.sweep(p, METAL, [(0, 0, 0.0), (0, 0, 0.12), (0, 0, 0.36)], [0.002, 0.012, 0.012], n=6)
    lib.sweep(p, DARK, [(0, 0, 0.34), (0, 0, 0.385)], 0.018, n=8)
    lib.sweep(p, STEEL, [(0, 0, 0.37), (0, 0, 0.56)], 0.009, n=6)
    block(p, DARK, (-0.026, -0.016, 0.545), (0.026, 0.016, 0.572))
    for s in (-1, 1):
        tube(p, BLACK, [(s * 0.012, 0, 0.562), (s * 0.04, 0, 0.59), (s * 0.046, 0, 0.625)], 0.008, n=6)
    tube(p, DARK, [(-0.06, 0, 0.14), (0.0, 0, 0.14)], 0.007, n=5)
    return p


@piece("Lures01")
def lures():
    """A set of lures laid out on a board: a spoon, a spinner, a jointed plug, a soft worm, a float and a row of hooks."""
    p = Prop("CP_Lures_01")
    block(p, "wood_dark", (-0.17, -0.11, 0.0), (0.17, 0.11, 0.016), cut=0.008)
    top = 0.0155
    lathe(p, "gold", [(-0.14, 0.003), (-0.115, 0.018), (-0.085, 0.022), (-0.06, 0.004)], centre=(0.06, top + 0.005), axis="x", n=8)
    tube(p, STEEL, [(-0.02, 0.06, top + 0.003), (0.13, 0.06, top + 0.003)], 0.003, n=4)
    prism(p, METAL, [(0.01, 0.06), (0.04, 0.042), (0.07, 0.06), (0.04, 0.07)], top, top + 0.006)
    for x, colour in ((0.085, RED), (0.1, "paint_yellow")):
        lathe(p, colour, [(x, 0.004), (x + 0.007, 0.009), (x + 0.014, 0.004)], centre=(0.06, top + 0.008), axis="x", n=6)
    _lure(p, (-0.085, -0.005, top), "label_blue", 0.11)
    lib.sweep(p, "mould", [(x, y, top + 0.006) for x, y in ((0.01, -0.01), (0.05, 0.008), (0.09, -0.012), (0.14, 0.004))],
              [0.007, 0.007, 0.006, 0.003], n=6)
    lathe(p, RED, [(top, 0.012), (top + 0.018, 0.026), (top + 0.034, 0.012)], centre=(-0.1, -0.065), n=8)
    lathe(p, WHITE, [(top + 0.033, 0.012), (top + 0.05, 0.004)], centre=(-0.1, -0.065), n=8)
    for k in range(4):
        x = -0.02 + 0.045 * k
        tube(p, STEEL, [(x, -0.04, top + 0.0025), (x, -0.08, top + 0.0025), (x + 0.012, -0.088, top + 0.0025),
                        (x + 0.022, -0.072, top + 0.0025)], 0.003, n=4)
    return p


@piece("Paddle01")
def paddle():
    """A canoe paddle lying flat: a T grip, a round shaft and a broad blade with a darker tip."""
    p = Prop("CP_Paddle_01")
    tube(p, CORK, [(-0.72, 0, 0.016), (0.17, 0, 0.016)], 0.016, n=8)
    tube(p, "wood_dark", [(-0.725, -0.055, 0.017), (-0.725, 0.055, 0.017)], 0.017, n=8)
    blade = [(0.12, -0.016), (0.26, -0.05), (0.38, -0.092), (0.62, -0.095), (0.62, 0.095), (0.38, 0.092), (0.26, 0.05), (0.12, 0.016)]
    prism(p, CORK, blade, 0.006, 0.024)
    tip = [(0.61, -0.096), (0.69, -0.075), (0.725, -0.03), (0.725, 0.03), (0.69, 0.075), (0.61, 0.096)]
    prism(p, RED, tip, 0.0055, 0.0245)
    return p


def _vest_point(a, z, inset=0.0):
    """A point of the vest's outside at angle `a` (degrees, -90 is the front) and height z, `inset` metres in."""
    wide = (0.215 if z < 0.3 else 0.195) - inset
    deep = (0.125 if z < 0.3 else 0.11) - inset
    return Vector((wide * cos(radians(a)), deep * sin(radians(a)), z))


VEST_A = (-84, -62, -40, -18, 18, 40, 62, 90, 118, 140, 162, 198, 220, 242, 264)
VEST_Z = (0.0, 0.11, 0.22, 0.31, 0.37, 0.43)


def _band(path, i):
    """The cross-section of a shoulder strap at point `i` of its path: flat, wide across x."""
    q, wide = path[i], Vector((0.026, 0, 0))
    over = Vector((1, 0, 0)).cross(lib._heading(path, i, False)).normalized() * 0.009
    return [q - wide - over, q + wide - over, q + wide + over, q - wide + over]


def _vest(p):
    """One foam shell, open in front, with deep arm holes and a low neck, and a padded strap over each shoulder."""
    cloth = Cloth()
    rows = [[_vest_point(a, z) for a in VEST_A] for z in VEST_Z]
    arms = {(i, j) for i in (2, 3, 4) for j in (2, 3, 4, 9, 10, 11)}
    neck = {(i, j) for i in (3, 4) for j in (0, 13)} | {(4, j) for j in (6, 7)}

    def paint(i, _):
        return "hi_vis" if i == 2 else "basket_orange"
    cloth.grid(rows, paint, skip=arms | neck)
    cloth.commit(p, 0.03, inside=(0, 0, 0.2))
    top = VEST_Z[-1]
    for side in (-51, 231):
        back = 51 if side == -51 else 129
        start = _vest_point(side, top, 0.016)
        end = _vest_point(back, top, 0.016)
        path = [start - Vector((0, 0, 0.02)), start + Vector((0, 0.025, 0.045)), Vector((start.x * 0.9, 0, top + 0.065)),
                end + Vector((0, -0.025, 0.045)), end - Vector((0, 0, 0.02))]
        lib.skin(p, "basket_orange", [_band(path, i) for i in range(len(path))])


@piece("LifeJacket01")
def life_jacket():
    """A foam buoyancy vest standing open-topped: arm holes, shoulder straps and three buckled belts across the front."""
    p = Prop("CP_LifeJacket_01")
    _vest(p)
    edge = _vest_point(VEST_A[0], 0.2)
    for z in (0.045, 0.115, 0.185):
        y = edge.y - 0.004
        block(p, BLACK, (-0.075, y - 0.008, z - 0.018), (0.075, y + 0.006, z + 0.018))
        block(p, STEEL, (-0.028, y - 0.018, z - 0.024), (0.028, y - 0.006, z + 0.024), cut=0.004)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
