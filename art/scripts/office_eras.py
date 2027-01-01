"""Two looks for the office beside the plain one: the nineteen-fifties and a neon future. Computers, chairs, desks, partitions, ceiling lights and
pictures that take the place of the plain ones without moving anything: a seat, a desk top, a screen and a panel are where the plain models have them.

Run:  python art/scripts/office_eras.py
Front is -Y, metres. Origins: the middle of the footprint on the floor; for a wall piece the middle of its back; for a ceiling light the middle of
its plate, on the ceiling. Lit parts are parts of their own (kind "lamp") with a light marker in them.
Parts tables and what each follows: docs/assets/briefs/office-eras.md.
"""

from math import cos, dist, hypot, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import furniture_office
import holiday_lib as hol
import props_lib
from decor_shapes import oval, paint, prism, rrect, side_prism, slab, turned
from fresh_lib import Prop
from furniture_shapes import pad
from mathutils import Vector

PIECES, piece = lib.registry()

CREAM, TEAL, CHROME, BAKELITE, WALNUT = "enamel_cream", "trailer_teal", "metal_galv", "black_b", "wood_dark"
SHELL, TRIM, BLACK, CYAN, VIOLET, AMBER = "alien_dark", "metal_dark", "black", "glow_cyan", "glow_violet", "glow_amber"
SCREEN = "screen"
TUBES, LIGHT = "Tubes", "Light"
SCREEN_Z, SCREEN_W, SCREEN_H, GLASS = 0.345, 0.520, 0.296, 0.069    # the picture of GO_Workstation_01: its middle, its size, its front face
SEAT, ARM_X, ARM_TOP = 0.53, 0.30, 0.697                            # GO_Chair_Office_01: top of the seat, place and height of the arm pads
HUB = (0.0, -0.02)


def _glow(p, part, at, colour, reach, intensity=0.05):
    """A light marker: faint for signs and trim, 1.0 (as the library's other room lights) for what lights a room."""
    p.emit("light", part, pos=at, colour=colour, range=reach, intensity=intensity, flicker=False, when="on", shape="point", part=part, shine=hol.SHINE)
    p.trait("power", "blackout")


def _lamp(p, role=LIGHT):
    return p.part(role, pivot=(0, 0, 0), kind="lamp", limit=0)


def _bezel(p, colour, size, corner, y0, y1, bevel=0.006):
    """A frame round the picture; its opening is the picture's size."""
    outer = rrect(0, SCREEN_Z, *size, corner, 2)
    inner = rrect(0, SCREEN_Z, SCREEN_W, SCREEN_H, 0.006, 2)
    lib.frame(p, colour, outer, inner, y0, y1, bevel=bevel, plane="y")


# ===== The fifties ==============================================================================================

def _round_keys(p):
    """Four rows of round keys on chrome stems up a sloped bed, and a space bar."""
    def bed(y):
        return 0.030 + 0.30 * (y + 0.27)
    side_prism(p, TEAL, [(-0.285, 0.0), (-0.285, 0.024), (-0.110, 0.078), (-0.085, 0.078), (-0.085, 0.0)], 0.225, 0.010, cx=-0.02)
    for r in range(4):
        y = -0.232 + 0.032 * r
        for c in range(11 - r % 2):
            x = -0.190 + 0.034 * c + (r % 2) * 0.017
            lib.pin(p, CHROME, (x, y), 0.0035, bed(y) - 0.010, bed(y) + 0.008, n=4)
            lib.pin(p, BAKELITE, (x, y), 0.0125, bed(y) + 0.006, bed(y) + 0.013, n=8)
    p.box(BAKELITE, (-0.02, -0.262, bed(-0.262) + 0.005), (0.20, 0.018, 0.014), rot=(17, 0, 0))


@piece("WorkstationFifties")
def workstation_fifties():
    """A cream set like a television of the time round the picture, on a teal plinth with knobs, and a keyboard with typewriter keys."""
    p = Prop("GO_Workstation_Fifties_01")
    slab(p, CREAM, (0, SCREEN_Z), (0.660, 0.420), 0.070, 0.074, 0.176, 0.012, steps=3)
    slab(p, CREAM, (0, SCREEN_Z), (0.520, 0.330), 0.080, 0.160, 0.250, 0.030, steps=3)           # the back of the tube
    _bezel(p, CHROME, (0.584, 0.360), 0.040, 0.050, 0.078, 0.005)
    prism(p, SCREEN, turned(0, SCREEN_Z, SCREEN_W + 0.006, SCREEN_H + 0.006), GLASS, GLASS + 0.007)
    side_prism(p, TEAL, [(0.030, 0.0), (0.050, 0.145), (0.215, 0.145), (0.225, 0.0)], 0.290, 0.014)
    face = 0.030
    for x, r in ((0.215, 0.026), (0.140, 0.026)):                                                   # two dials
        lib.lathe(p, CHROME, [(face - 0.006, r), (face + 0.020, r + 0.003)], centre=(x, 0.070), axis="y", n=12)
        lib.lathe(p, BAKELITE, [(face - 0.028, r * 0.55), (face - 0.004, r * 0.72)], centre=(x, 0.070), axis="y", n=10)
    lib.lathe(p, AMBER, [(face - 0.006, 0.007), (face + 0.020, 0.009)], centre=(0.075, 0.070), axis="y", n=8)
    for k in range(6):                                                                              # the loudspeaker's slats, as the face leans
        p.box(BAKELITE, (-0.235 + 0.040 * k, 0.0445, 0.070), (0.016, 0.012, 0.070), rot=(-7.9, 0, 0))
    _round_keys(p)
    lib.sweep(p, BAKELITE, [(-0.02, -0.090, 0.018), (-0.03, -0.02, 0.008), (-0.01, 0.060, 0.016)], 0.007, n=5)
    return p


def _wheels(p, colour, arms, reach, first):
    """Arms from the hub out to casters."""
    for k in range(arms):
        a = radians(first + 360 / arms * k)
        out = Vector((cos(a), sin(a), 0))
        hub = Vector((*HUB, 0))
        tip = hub + out * reach
        lib.sweep(p, colour, [hub + Vector((0, 0, 0.135)), hub + out * reach * 0.55 + Vector((0, 0, 0.115)), tip + Vector((0, 0, 0.078))],
                  [0.036, 0.030, 0.020], n=4)
        side = Vector((-out.y, out.x, 0))
        lib.rod(p, colour, tip + Vector((0, 0, 0.034)), tip + Vector((0, 0, 0.082)), 0.012, n=6)
        axle = tip + out * 0.012 + Vector((0, 0, 0.030))
        lib.skin(p, "rubber", [[axle + side * s + out * 0.030 * cos(pi * i / 4) + Vector((0, 0, 0.030 * sin(pi * i / 4))) for i in range(8)]
                               for s in (-0.014, 0.014)])
    lib.pin(p, colour, HUB, 0.046, 0.095, 0.170, n=10)


@piece("ChairFifties")
def chair_fifties():
    """A steel office swivel chair: teal pads, a round-cornered back on a bent chrome strap, looped chrome arms and four feet on casters."""
    p = Prop("GO_Chair_Fifties_01")
    _wheels(p, CHROME, 4, 0.27, 45)
    lib.pin(p, TRIM, HUB, 0.024, 0.160, 0.425, n=10)
    pad(p, TRIM, (0, 0, 0.430), (0.28, 0.26, 0.040), c=0.05, e=0.008)
    pad(p, TEAL, (0, -0.015, 0.486), (0.50, 0.47, 0.088), c=0.10, e=0.028, crown=0.006)
    pad(p, CHROME, (0, -0.015, 0.462), (0.510, 0.480, 0.014), c=0.10, e=0.004)
    lib.sweep(p, CHROME, [(0, 0.08, 0.430), (0, 0.250, 0.440), (0, 0.292, 0.520), (0, 0.300, 0.800)], [0.026, 0.026, 0.024, 0.022], n=4)
    slab(p, TEAL, (0, 0.800), (0.440, 0.300), 0.090, 0.222, 0.285, 0.020, steps=3)
    slab(p, CHROME, (0, 0.800), (0.452, 0.312), 0.094, 0.270, 0.292, 0.004, steps=3)
    for s in (-1, 1):
        lib.sweep(p, CHROME, [(s * 0.13, -0.10, 0.436), (s * 0.275, -0.12, 0.446), (s * ARM_X, -0.14, 0.50), (s * ARM_X, -0.145, ARM_TOP - 0.045),
                              (s * ARM_X, -0.11, ARM_TOP - 0.022), (s * ARM_X, 0.10, ARM_TOP - 0.022), (s * ARM_X, 0.135, ARM_TOP - 0.045),
                              (s * ARM_X, 0.13, 0.50), (s * 0.275, 0.11, 0.446), (s * 0.13, 0.09, 0.436)], 0.012, n=6)
        pad(p, BAKELITE, (s * ARM_X, -0.005, ARM_TOP - 0.014), (0.062, 0.25, 0.028), c=0.022, e=0.009)
    return p


@piece("CeilingLampSaucer")
def ceiling_lamp_saucer():
    """A spun metal saucer on a rod, a milk-glass bowl under it and a brass ring round its rim."""
    p = Prop("GD_CeilingLamp_Saucer_01")
    lib.lathe(p, CHROME, [(-0.030, 0.030), (-0.012, 0.065), (0.0, 0.065)], n=12)
    lib.pin(p, CHROME, (0, 0), 0.008, -0.270, -0.020, n=6)
    lib.lathe(p, TEAL, [(-0.366, 0.285), (-0.352, 0.290), (-0.325, 0.190), (-0.285, 0.085), (-0.245, 0.030)], n=18)
    lib.lathe(p, "gold", [(-0.374, 0.270), (-0.360, 0.297), (-0.352, 0.297), (-0.346, 0.280)], n=18)
    with _lamp(p):
        lib.lathe(p, "glow_warm", [(-0.440, 0.060), (-0.425, 0.140), (-0.390, 0.215), (-0.362, 0.245)], n=18)
    _glow(p, LIGHT, (0, 0, -0.400), "warm", 6.0, 1.0)
    return p


def _print(aid, ground, marks):
    """A framed print, 0.60 x 0.45 m: marks are painted into the sheet, later ones on top."""
    p = Prop(aid)
    lib.frame(p, WALNUT, turned(0, 0, 0.60, 0.45), turned(0, 0, 0.564, 0.414), -0.024, 0.0, bevel=0.002, plane="y")
    prism(p, ground, turned(0, 0, 0.568, 0.418), -0.015, -0.001)
    for level, (colour, shapes) in enumerate(marks, 1):
        paint(p, None, [(colour, shape) for shape in shapes], where=lambda c: abs(c.y + 0.015) < 0.0002, level=level)
    return p


def _rays(x, z, near, far, n, half, phase=0.0):
    """Thin diamonds round a middle, every other one shorter."""
    out = []
    for k in range(n):
        a = phase + 2 * pi * k / n
        reach = far if k % 2 == 0 else near + (far - near) * 0.6
        out.append([(x + r * cos(a) - s * sin(a), z + r * sin(a) + s * cos(a)) for r, s in ((near, 0), ((near + reach) / 2, -half), (reach, 0), ((near + reach) / 2, half))])
    return out


def _ring(x, z, planet, rx, rz, deg, n=28):
    """A planet's ring as flat pieces: its near half crosses the planet, its far half is hidden behind it."""
    a = radians(deg)

    def at(k, size):
        u, v = size * rx * cos(2 * pi * k / n), size * rz * sin(2 * pi * k / n)
        return (x + u * cos(a) - v * sin(a), z + u * sin(a) + v * cos(a))
    hidden = [0 < k + 0.5 < n / 2 and hypot(rx * cos(2 * pi * (k + 0.5) / n), rz * sin(2 * pi * (k + 0.5) / n)) < planet for k in range(n)]
    return [[at(k, 0.86), at(k, 1.0), at(k + 1, 1.0), at(k + 1, 0.86)] for k in range(n) if not hidden[k]]


def _boomerang(x, z, size, deg):
    """A rounded boomerang as two convex halves."""
    a = radians(deg)
    half = [(0.0, 0.0), (0.0, 0.42), (-0.35, 0.34), (-0.92, -0.18), (-1.0, -0.42), (-0.86, -0.50), (-0.60, -0.38)]
    return [[(x + size * (s * u * cos(a) - v * sin(a)), z + size * (s * u * sin(a) + v * cos(a))) for u, v in half] for s in (-1, 1)]


@piece("PrintAtomic")
def print_atomic():
    """Starbursts and planets with rings of the atomic age."""
    return _print("GD_Frame_Atomic_01", "cream", (
        (TEAL, [oval(-0.13, 0.02, 0.085, 0.085, 16), turned(0.20, -0.09, 0.006, 0.20)]),
        ("terracotta", [oval(0.10, -0.10, 0.055, 0.055, 14), *_ring(-0.13, 0.02, 0.085, 0.145, 0.040, 20)]),
        ("fabric_mustard", _rays(0.15, 0.10, 0.012, 0.085, 12, 0.005) + [oval(0.20, -0.17, 0.016, 0.016, 8)]),
        (BLACK, _rays(-0.22, -0.13, 0.004, 0.050, 8, 0.004, 0.2))))


@piece("PrintBoomerang")
def print_boomerang():
    """Boomerangs over a field of thin upright lines."""
    lines = [turned(-0.24 + 0.08 * k, 0, 0.003, 0.412) for k in range(7)]
    return _print("GD_Frame_Atomic_02", "siding_green", (
        ("paint_white", lines),
        ("terracotta", _boomerang(-0.12, 0.06, 0.125, 25)), ("fabric_mustard", _boomerang(0.13, 0.02, 0.115, 200)),
        (BLACK, _boomerang(0.0, -0.11, 0.085, -15)), ("paint_white", [oval(-0.12, 0.085, 0.018, 0.018, 10), oval(0.13, -0.005, 0.016, 0.016, 10)])))


# ===== The neon future ==========================================================================================

def _blocky_keys(p):
    """A thick keyboard with a raised rear edge, low square keys, a few of them lit."""
    def bed(y):
        return 0.026 + 0.11 * (y + 0.27)
    side_prism(p, SHELL, [(-0.290, 0.0), (-0.290, 0.020), (-0.276, 0.026), (-0.118, 0.044), (-0.108, 0.060), (-0.086, 0.060), (-0.080, 0.0)], 0.235, 0.008, cx=-0.04)
    lit = {(3, 0): CYAN, (3, 11): VIOLET, (0, 11): AMBER, (1, 0): CYAN}
    for r in range(4):
        y = -0.257 + 0.035 * r
        for c in range(12):
            p.box(lit.get((r, c), TRIM), (-0.240 + 0.0364 * c, y, bed(y) + 0.003), (0.029, 0.027, 0.012), rot=(6.3, 0, 0))
    p.box(CYAN, (-0.04, -0.097, 0.0605), (0.40, 0.006, 0.004))


@piece("WorkstationFuture")
def workstation_future():
    """A slab of a monitor in a chipped-corner housing with a strip of light down each side, on a wedge with a grille, and a thick keyboard."""
    p = Prop("GO_Workstation_Future_01")
    half_w, half_h, cut = 0.315, 0.195, 0.045
    outline = [(-half_w + cut, SCREEN_Z - half_h), (half_w, SCREEN_Z - half_h), (half_w, SCREEN_Z + half_h - cut), (half_w - cut, SCREEN_Z + half_h),
               (-half_w, SCREEN_Z + half_h), (-half_w, SCREEN_Z - half_h + cut)]
    lib.prism(p, SHELL, outline, 0.071, 0.120, bevel=0.006, plane="y")
    lib.prism(p, TRIM, turned(0, SCREEN_Z, 0.40, 0.24), 0.112, 0.165, bevel=0.012, plane="y")
    for k in range(4):                                                                              # fins that cool it
        p.box(BLACK, (0, 0.167, SCREEN_Z - 0.075 + 0.05 * k), (0.32, 0.016, 0.014))
    _bezel(p, BLACK, (0.546, 0.322), 0.008, 0.058, 0.074, 0.003)
    prism(p, SCREEN, turned(0, SCREEN_Z, SCREEN_W + 0.006, SCREEN_H + 0.006), GLASS, GLASS + 0.004)
    for s, colour in ((-1, CYAN), (1, VIOLET)):
        p.box(colour, (s * 0.293, 0.0715, SCREEN_Z), (0.010, 0.009, 0.230))
    side_prism(p, TRIM, [(0.000, 0.0), (0.020, 0.030), (0.085, 0.060), (0.095, 0.200), (0.150, 0.200), (0.185, 0.0)], 0.095, 0.010)
    side_prism(p, SHELL, [(-0.030, 0.0), (-0.030, 0.014), (0.000, 0.026), (0.190, 0.026), (0.200, 0.0)], 0.170, 0.006)
    p.box(AMBER, (0.120, -0.0125, 0.0215), (0.030, 0.012, 0.006), rot=(21.8, 0, 0))
    _blocky_keys(p)
    for x, colour in ((-0.060, BLACK), (-0.035, "cloth_red")):                                      # two leads to the keyboard
        lib.sweep(p, colour, [(x, -0.088, 0.018), (x - 0.01, -0.055, 0.007), (x + 0.01, -0.022, 0.009)], 0.005, n=5)
    lib.prism(p, SHELL, [(0.245, -0.235), (0.300, -0.245), (0.312, -0.160), (0.290, -0.130), (0.250, -0.140)], 0.0, 0.032, bevel=0.008)
    p.box(CYAN, (0.276, -0.190, 0.0325), (0.006, 0.050, 0.004))
    return p


@piece("ChairFuture")
def chair_future():
    """A dark split shell with a head piece, thin padding and two lines of light up its back, on five blade feet."""
    p = Prop("GO_Chair_Future_01")
    _wheels(p, TRIM, 5, 0.29, -90)
    lib.pin(p, BLACK, HUB, 0.028, 0.160, 0.425, n=8)
    pad(p, TRIM, (0, 0, 0.432), (0.30, 0.28, 0.044), c=0.06, e=0.010)
    pad(p, SHELL, (0, -0.005, 0.470), (0.52, 0.49, 0.048), c=0.08, e=0.012)
    pad(p, "fabric_grey", (0, -0.020, 0.506), (0.44, 0.42, 0.050), c=0.07, e=0.016)
    def y(z):
        return 0.222 + 0.13 * (z - 0.50)
    for s in (-1, 1):                                                                               # the two halves of the shell
        rows = []
        for z, near, far in ((0.470, 0.030, 0.150), (0.620, 0.022, 0.215), (0.840, 0.022, 0.235), (1.000, 0.022, 0.180), (1.050, 0.030, 0.120)):
            rows.append([Vector((s * u, y(z) + v, z)) for u, v in ((near, 0.0), (far, -0.035), (far, -0.005), (near, 0.040))])
        lib.skin(p, SHELL, rows)
        soft = []
        for z, near, far in ((0.560, 0.045, 0.165), (0.640, 0.040, 0.190), (0.830, 0.040, 0.205), (0.960, 0.045, 0.160)):
            soft.append([Vector((s * u, y(z) + v, z)) for u, v in ((near, -0.024), (far, -0.052), (far, -0.018), (near, 0.012))])
        lib.skin(p, "fabric_grey", soft)
        lib.sweep(p, CYAN if s < 0 else VIOLET, [(s * 0.060, y(0.58) + 0.034, 0.58), (s * 0.060, y(0.96) + 0.034, 0.96)], 0.007, n=4)
        lib.sweep(p, TRIM, [(s * 0.14, 0.05, 0.436), (s * 0.275, 0.05, 0.446), (s * ARM_X, 0.05, 0.49), (s * ARM_X, 0.035, ARM_TOP - 0.02)],
                  [0.022, 0.022, 0.024, 0.020], n=4)
        pad(p, SHELL, (s * ARM_X, -0.015, ARM_TOP - 0.016), (0.080, 0.27, 0.032), c=0.020, e=0.008)
        p.box(CYAN if s < 0 else VIOLET, (s * (ARM_X + 0.0395), -0.015, ARM_TOP - 0.016), (0.005, 0.17, 0.007))
    lib.sweep(p, TRIM, [(0, 0.10, 0.432), (0, 0.262, 0.440), (0, y(0.60) + 0.022, 0.600), (0, y(1.10) + 0.022, 1.100)], [0.032, 0.034, 0.030, 0.024], n=4)
    pad(p, SHELL, (0, y(1.14), 1.140), (0.25, 0.060, 0.110), c=0.020, e=0.018)
    return p


@piece("DeskFuture")
def desk_future():
    """A dark slab on two leaning legs of plate, a line of light under its front edge. Its top is as large and as high as the wooden desk's."""
    p = Prop("GO_Desk_Future_01")
    lib.block(p, SHELL, (-0.80, -0.375, 0.706), (0.80, 0.375, 0.741), cut=0.012)
    lib.block(p, TRIM, (-0.74, -0.330, 0.672), (0.74, 0.330, 0.708))
    for s in (-1, 1):
        side_prism(p, TRIM, [(-0.330, 0.0), (-0.250, 0.680), (0.330, 0.680), (0.330, 0.0)], 0.026, 0.006, cx=s * 0.70)
        side_prism(p, SHELL, [(-0.200, 0.10), (-0.155, 0.58), (0.240, 0.58), (0.240, 0.10)], 0.032, 0.004, cx=s * 0.70)
    lib.block(p, TRIM, (-0.680, 0.290, 0.300), (0.680, 0.314, 0.680))
    with _lamp(p):
        p.box(CYAN, (0, -0.333, 0.690), (1.44, 0.010, 0.012))
    _glow(p, LIGHT, (0, -0.335, 0.690), "cool", 1.2)
    return p


def _lit_panel(name, build, height, colour):
    """A partition of the cubicle kit in dark colours with a strip of light along its top rail, on both sides."""
    @piece("Panel" + name)
    def make():
        p = Prop(f"GO_Cubicle_Panel_{name}_Future_01")
        props_lib.THEME = {"office_grey": SHELL, "office_dark": BLACK, "clear_glass": "clear_cyan"}
        try:
            build(p)
        finally:
            props_lib.THEME = {}
        with _lamp(p):
            p.box(colour, (0, 0, height - 0.030), (1.380, 0.076, 0.012))
        _glow(p, LIGHT, (0, 0, height - 0.030), "cool", 1.2)
        return p
    return make


_lit_panel("High", furniture_office.panel_high, 1.6, CYAN)
_lit_panel("Low", furniture_office.panel_low, 1.2, VIOLET)
_lit_panel("Glass", furniture_office.panel_glass, 1.6, CYAN)


@piece("CeilingLampBars")
def ceiling_lamp_bars():
    """Two bars of light in dark troughs, one long and one short, hung level under a plate."""
    p = Prop("GD_CeilingLamp_Bars_01")
    lib.block(p, TRIM, (-0.10, -0.06, -0.022), (0.10, 0.06, 0.0), cut=0.008)
    for x in (-0.07, 0.07):
        lib.rod(p, BLACK, (x, 0, -0.010), (x * 3, 0, -0.160), 0.004, n=4)
    for y, half, shift, colour in ((-0.055, 0.60, 0.0, "glow_white"), (0.055, 0.38, 0.16, CYAN)):
        lib.block(p, SHELL, (shift - half, y - 0.030, -0.200), (shift + half, y + 0.030, -0.158), cut=0.006)
        with _lamp(p):
            lib.block(p, colour, (shift - half + 0.02, y - 0.017, -0.207), (shift + half - 0.02, y + 0.017, -0.196))
    for x in (-0.195, 0.21):
        p.box(TRIM, (x, 0, -0.166), (0.030, 0.140, 0.012))
    _glow(p, LIGHT, (0, 0, -0.205), "cool", 6.0, 1.0)
    return p


def _bent(path, closed, reach=0.010):
    """A path with its sharp corners cut off, as glass tube bends and never folds."""
    out = []
    for i, b in enumerate(path):
        a, c = path[i - 1], path[(i + 1) % len(path)]
        ab, bc = dist(a, b), dist(b, c)
        turn = ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / (ab * bc)
        if turn > 0.6 or min(ab, bc) < 2 * reach or (not closed and i in (0, len(path) - 1)):
            out.append(b)
        else:
            near, far = min(reach, ab * 0.4) / ab, min(reach, bc * 0.4) / bc
            out += [tuple(q + (p - q) * near for p, q in zip(a, b)), tuple(q + (p - q) * far for p, q in zip(c, b))]
    return out


def _neon(aid, size, tubes, light):
    """Bent tubes on a dark plate that stands off the wall. tubes: (colour, path of (x, z), closed)."""
    p = Prop(aid)
    w, h = size
    tubes = [(colour, _bent(path, closed), closed) for colour, path, closed in tubes]
    face = -0.036
    lib.prism(p, BLACK, lib.chamfered(0, 0, w / 2, h / 2, 0.035), face, face + 0.014, bevel=0.003, plane="y")
    for x in (-w / 2 + 0.06, w / 2 - 0.06):
        for z in (-h / 2 + 0.05, h / 2 - 0.05):
            lib.lathe(p, TRIM, [(face + 0.012, 0.010), (0.0, 0.014)], centre=(x, z), axis="y", n=6)
    tube = face - 0.014
    for _, path, _ in tubes:                                                                        # clips that hold the tube to the plate
        for x, z in path[::4]:
            lib.lathe(p, TRIM, [(tube, 0.005), (face + 0.003, 0.005)], centre=(x, z), axis="y", n=5)
    with _lamp(p, TUBES):
        for colour, path, closed in tubes:
            lib.sweep(p, colour, [(x, tube, z) for x, z in path], 0.0085, n=5, closed=closed)
    _glow(p, TUBES, (0, tube, 0), light, 1.8)
    return p


def _arc(cx, cz, rx, rz, a0, a1, n):
    return [(cx + rx * cos(radians(a0 + (a1 - a0) * k / n)), cz + rz * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


@piece("NeonNoodles")
def neon_noodles():
    """A bowl of noodles with two chopsticks and steam."""
    bowl = _arc(0, 0.0, 0.17, 0.15, 180, 360, 12)
    foot = [(-0.06, -0.165), (0.06, -0.165)]
    noodles = [(-0.125 + 0.025 * k, 0.046 if k % 2 else 0.026) for k in range(11)]
    sticks = [[(0.02, 0.055), (0.17, 0.175)], [(0.055, 0.050), (0.195, 0.150)]]
    steam = [[(x + 0.016 * sin(k * 1.25), 0.075 + 0.019 * k) for k in range(7)] for x in (-0.10, -0.035)]
    return _neon("GD_NeonSign_Noodles_01", (0.50, 0.46), (
        ("glow_red", bowl, True), ("glow_red", foot, False), (AMBER, noodles, False), *((CYAN, s, False) for s in sticks),
        *(("glow_white", s, False) for s in steam)), "pink")


@piece("NeonSkyline")
def neon_skyline():
    """Towers in one line under a moon, and the water below them."""
    sky = [(-0.27, -0.09), (-0.27, 0.02), (-0.21, 0.02), (-0.21, 0.09), (-0.15, 0.09), (-0.15, -0.01), (-0.10, -0.01), (-0.10, 0.13), (-0.065, 0.17), (-0.03, 0.13),
           (-0.03, 0.03), (0.03, 0.03), (0.03, 0.08), (0.09, 0.08), (0.09, -0.02), (0.15, -0.02), (0.15, 0.05), (0.21, 0.02), (0.21, -0.05), (0.27, -0.05), (0.27, -0.09)]
    water = [[(-0.24 + 0.04 * k, z + 0.007 * sin(k * pi / 2)) for k in range(first, last)] for first, last, z in ((0, 13, -0.125), (2, 11, -0.161))]
    return _neon("GD_NeonSign_Skyline_01", (0.66, 0.44), (
        (CYAN, sky, False), ("glow_red", _arc(0.155, 0.125, 0.045, 0.045, 0, 330, 11), True), *((VIOLET, w, False) for w in water)), "cool")


@piece("NeonFish")
def neon_fish():
    """A carp bent in a leap, with fins and a rising line of bubbles."""
    back = [(-0.19, -0.03), (-0.13, 0.045), (-0.05, 0.085), (0.04, 0.080), (0.12, 0.030), (0.165, -0.045), (0.235, -0.035), (0.215, -0.095), (0.225, -0.155), (0.155, -0.115),
            (0.085, -0.065), (0.01, -0.030), (-0.07, -0.030), (-0.14, -0.055)]
    fin = [(-0.045, 0.106), (0.00, 0.155), (0.078, 0.140), (0.068, 0.088)]
    gill = _arc(-0.13, 0.006, 0.035, 0.048, -35, 35, 4)
    bubbles = [_arc(x, z, r, r, 0, 315, 7) for x, z, r in ((-0.205, 0.065, 0.017), (-0.175, 0.125, 0.022), (-0.225, 0.172, 0.016))]
    return _neon("GD_NeonSign_Fish_01", (0.56, 0.42), (
        ("glow_red", back, True), (AMBER, fin, False), (AMBER, gill, False), ("glow_white", _arc(-0.135, -0.010, 0.013, 0.013, 0, 300, 5), True),
        *((CYAN, b, True) for b in bubbles)), "pink")


if __name__ == "__main__":
    lib.run(PIECES, "Office/Eras")
