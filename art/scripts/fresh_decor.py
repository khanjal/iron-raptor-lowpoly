"""A from-scratch trial of twelve decor pieces, drawn without the current generators' shapes, to compare with them.

    ~/blender-venv/Scripts/python art/scripts/fresh_decor.py

Writes GLB files to out/fresh/ (same ids as the originals, so the two can be put side by side); site/ is not touched.
Each piece keeps the original's variant, size, origin, facing (-Y), markers and main colours. None has moving parts.

Recognisable at 256 px:
  teddy bear   a classic jointed bear: round head, two round ears, pale muzzle and paws, a red bow
  toy truck    a chunky dump truck: red cab with dark windows, flared open yellow bed, four fat wheels
  chandelier   a six-arm brass candle chandelier on a chain, S-curved arms, warm flames
  table lamp   a 1960s ceramic gourd base with a wide drum shade that is open underneath
  candle       a chamberstick: dished copper tray, finger loop, dripping candle, a teardrop flame
  television   a 1950s set on splayed legs: round-cornered screen, knob column, rabbit ears
  radio        a 1950s table radio: slatted speaker, round dial, two knobs, a carry handle, a whip aerial
  wall clock   a mid-century starburst: long and short rays round a white dial
  vase         a waisted glass vase with daisies, tulips and a pompom flower
  picture      a moulded wooden frame round two hills and a sun
  cushion      a scatter cushion: pointed corners, pulled-in sides, a buttoned puffed middle
  suitcase     a 1950s hard case: round corners, two straps, corner caps, latches and a top handle
"""

import os
import sys
from math import cos, pi, radians, sin

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import emitters  # noqa: E402
from props_lib import Prop, lathe  # noqa: E402

WOOD_DARK = "wood_dark"
WOOD_LIGHT = "wood_light"
BLACK = "black"
WHITE = "paint_white"
YELLOW = "paint_yellow"
RED = "cloth_red"
COPPER = "copper"
RUBBER = "rubber"
GALV = "metal_galv"
METAL = "metal_dark"
SHADE = "lamp_shade"
TRIM = "rust_dark"
STRAP = "dark_brown"
LEAF = "plant_green"
CREAM = "horn_cream"
FLAME = "glow_amber"
FLAME_TIP = "food_orange"
OUT = common.REPO / "out" / "fresh"


# ----- shape helpers -------------------------------------------------------------------------------------------------

def blob(p, colour, centre, radii, n=8, rings=3, rot=(0, 0, 0)):
    """A faceted ellipsoid with small flat poles; radii are half sizes (x, y, z)."""
    lim = 1.25
    turn = Euler([radians(a) for a in rot], "XYZ").to_matrix()
    c = Vector(centre)
    out = []
    for k in range(rings + 2):
        phi = -lim + 2 * lim * k / (rings + 1)
        z = radii[2] * sin(phi) / sin(lim)
        loop = common.ring_z(z, 0, 0, radii[0] * cos(phi), radii[1] * cos(phi), n=n)
        out.append([c + turn @ v for v in loop])
    p.loft_rings(colour, out)


def tube(p, colour, path, radii, n=5, cap=True):
    """A round bar along a path of points; radii is one number or one per point."""
    pts = [Vector(v) for v in path]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    loops = []
    for i, pt in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.orthogonal() if abs(d.y) > 0.99 else d.cross(Vector((0, 1, 0)))
        u = side.normalized()
        v = d.cross(u)
        loops.append([pt + (u * cos(2 * pi * k / n) + v * sin(2 * pi * k / n)) * radii[i] for k in range(n)])
    p.loft_rings(colour, loops, cap=cap)


def hoop(p, colour, centre, rx, rz, thick, turn=0.0, n=6):
    """A closed ring of bar in an upright plane, turned `turn` degrees about Z."""
    c = Vector(centre)
    spin = Euler((0, 0, radians(turn))).to_matrix()
    loops = []
    for i in range(n + 1):
        a = 2 * pi * (i % n) / n
        radial = spin @ Vector((cos(a), 0, sin(a)))
        normal = spin @ Vector((0, 1, 0))
        mid = c + spin @ Vector((rx * cos(a), 0, rz * sin(a)))
        loops.append([mid + radial * thick, mid + normal * thick, mid - radial * thick, mid - normal * thick])
    p.loft_rings(colour, loops, cap=False)


def rrect(cx, cz, w, h, r, steps=2):
    """The corner points of a rounded rectangle in the XZ plane."""
    pts = []
    for sx, sz, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oz = cx + sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for k in range(steps + 1):
            a = radians(start + 90 * k / steps)
            pts.append((ox + r * cos(a), oz + r * sin(a)))
    return pts


def slab(p, colour, centre_xz, size_wh, r, y0, y1, bevel=0.008):
    """A round-cornered box running along Y with bevelled front and back edges."""
    cx, cz = centre_xz
    w, h = size_wh
    loops = []
    for y, inset in ((y0, bevel), (y0 + bevel, 0.0), (y1 - bevel, 0.0), (y1, bevel)):
        pts = rrect(cx, cz, w - 2 * inset, h - 2 * inset, max(r - inset, 0.001))
        loops.append([Vector((x, y, z)) for x, z in pts])
    p.loft_rings(colour, loops)


def prism(p, colour, xz, y0, y1):
    """A flat shape drawn in the XZ plane, given thickness along Y."""
    p.loft_rings(colour, [[Vector((x, y, z)) for x, z in xz] for y in (y0, y1)])


def side_prism(p, colour, yz, half, bevel):
    """A side profile drawn in the YZ plane, `half` wide each way, its side edges bevelled."""
    cy = sum(v[0] for v in yz) / len(yz)
    cz = sum(v[1] for v in yz) / len(yz)

    def loop(x, k):
        return [Vector((x, cy + (y - cy) * k, cz + (z - cz) * k)) for y, z in yz]

    p.loft_rings(colour, [loop(-half, 0.92), loop(-half + bevel, 1.0), loop(half - bevel, 1.0), loop(half, 0.92)])


def rect_loop(x0, x1, y0, y1, z):
    return [Vector((x0, y0, z)), Vector((x1, y0, z)), Vector((x1, y1, z)), Vector((x0, y1, z))]


def post(p, colour, bottom, top, r0, r1, n=6):
    """A leg or stem between two points with level end faces."""
    loops = [common.ring_z(pt[2], pt[0], pt[1], r, r, n=n) for pt, r in ((bottom, r0), (top, r1))]
    p.loft_rings(colour, loops)


def star(cx, cz, outer, inner, n, phase=0.0):
    pts = []
    for k in range(2 * n):
        r = inner if k % 2 else outer
        a = phase + pi * k / n
        pts.append((cx + r * cos(a), cz + r * sin(a)))
    return pts


def flame(p, base, radius, height, n=6):
    """A teardrop of fire: an amber body with an orange tongue."""
    x, y, z = base
    lathe(p, FLAME, [(0, radius * 0.45), (height * 0.28, radius), (height * 0.62, radius * 0.6)], n=n, cx=x, cy=y, z0=z)
    lathe(p, FLAME_TIP, [(height * 0.55, radius * 0.68), (height * 0.75, radius * 0.36), (height, 0.0005)], n=n, cx=x, cy=y, z0=z)


def markers(p, key, places):
    """The markers emitters.py gives this kind of prop, put where this drawing has the matching part."""
    specs, traits = emitters.SPECS[key]
    for kind, name, _, info in specs:
        p.emit(kind, name, pos=places[name], **info)
    p.trait(*traits)


# ----- the twelve ----------------------------------------------------------------------------------------------------

def teddy_bear():
    p = Prop("GD_TeddyBear_01")
    fur, pale = "teddy", CREAM
    blob(p, fur, (0, 0.005, 0.145), (0.076, 0.055, 0.085))
    blob(p, pale, (0, -0.040, 0.135), (0.046, 0.016, 0.055), rings=2)
    blob(p, fur, (0, 0, 0.272), (0.075, 0.060, 0.070))
    blob(p, pale, (0, -0.051, 0.253), (0.034, 0.021, 0.027), rings=2)
    blob(p, BLACK, (0, -0.071, 0.264), (0.014, 0.008, 0.009), n=6, rings=1)
    for s in (-1, 1):
        blob(p, BLACK, (s * 0.028, -0.052, 0.291), (0.009, 0.007, 0.010), n=6, rings=1)
        blob(p, fur, (s * 0.058, 0.002, 0.337), (0.033, 0.019, 0.033), rings=2)
        blob(p, pale, (s * 0.058, -0.015, 0.337), (0.018, 0.006, 0.018), n=6, rings=1)
        blob(p, fur, (s * 0.084, -0.008, 0.155), (0.029, 0.031, 0.072), n=6, rot=(0, -s * 24, 0))
        blob(p, fur, (s * 0.050, 0.004, 0.066), (0.040, 0.043, 0.058), n=6, rings=2)
        blob(p, fur, (s * 0.056, -0.022, 0.033), (0.040, 0.047, 0.033), n=7, rings=2)
        blob(p, pale, (s * 0.056, -0.062, 0.034), (0.025, 0.006, 0.023), n=7, rings=1)
        wing = [(0, 0.212), (s * 0.038, 0.232), (s * 0.038, 0.194)]
        prism(p, RED, wing, -0.066, -0.050)
    blob(p, RED, (0, -0.062, 0.212), (0.012, 0.010, 0.012), n=6, rings=1)
    return p


def toy_truck():
    p = Prop("GD_ToyTruck_01")
    p.box(RUBBER, (0, 0.010, 0.036), (0.062, 0.224, 0.018))
    cab = [(-0.104, 0.040), (-0.104, 0.084), (-0.072, 0.092), (-0.056, 0.147), (-0.012, 0.147), (-0.012, 0.040)]
    side_prism(p, RED, cab, 0.050, 0.006)
    screen = [(-0.0712, 0.100), (-0.0605, 0.137), (-0.0570, 0.137), (-0.0677, 0.100)]
    side_prism(p, RUBBER, screen, 0.038, 0.002)
    for s in (-1, 1):
        side_prism_at = [Vector((s * 0.0505, y, z)) for y, z in ((-0.058, 0.102), (-0.048, 0.134), (-0.022, 0.134), (-0.022, 0.102))]
        p.loft_rings(RUBBER, [side_prism_at, [v - Vector((s * 0.004, 0, 0)) for v in side_prism_at]])
        p.cyl(YELLOW, (s * 0.031, -0.106, 0.068), 0.009, 0.008, n=8, axis="y")
        for y in (-0.064, 0.078):
            p.cyl(RUBBER, (s * 0.050, y, 0.030), 0.030, 0.026, n=10, axis="x")
            p.cyl(YELLOW, (s * 0.064, y, 0.030), 0.013, 0.006, n=8, axis="x")
    p.box(YELLOW, (0, -0.105, 0.044), (0.104, 0.012, 0.014))
    p.box(RUBBER, (0, 0.058, 0.0525), (0.050, 0.096, 0.020))
    tray = [
        rect_loop(-0.044, 0.044, 0.004, 0.108, 0.062),
        rect_loop(-0.064, 0.064, -0.006, 0.130, 0.130),
        rect_loop(-0.055, 0.055, 0.003, 0.121, 0.130),
        rect_loop(-0.040, 0.040, 0.012, 0.102, 0.076),
    ]
    p.loft_rings(YELLOW, tray)
    return p


def _chandelier_arm(p, angle):
    ux, uy = cos(angle), sin(angle)

    def at(r, z):
        return (ux * r, uy * r, z)

    path = [at(0.025, -0.440), at(0.095, -0.515), at(0.210, -0.515), at(0.290, -0.425)]
    tube(p, COPPER, path, 0.009, n=4)
    x, y, _ = at(0.290, 0)
    lathe(p, COPPER, [(-0.432, 0.010), (-0.404, 0.027)], n=6, cx=x, cy=y)
    lathe(p, WHITE, [(-0.406, 0.012), (-0.322, 0.012)], n=5, cx=x, cy=y)
    flame(p, (x, y, -0.325), 0.016, 0.060, n=4)


def chandelier():
    p = Prop("GD_Chandelier_01")
    lathe(p, COPPER, [(-0.040, 0.022), (-0.022, 0.060), (0.0, 0.068)], n=8)
    for k, z in enumerate((-0.069, -0.124, -0.179)):
        hoop(p, BLACK, (0, 0, z), 0.019, 0.036, 0.005, turn=20 + 90 * (k % 2), n=5)
    body = [(-0.548, 0.012), (-0.505, 0.050), (-0.462, 0.040), (-0.425, 0.048), (-0.385, 0.018),
            (-0.305, 0.015), (-0.262, 0.038), (-0.232, 0.020), (-0.206, 0.012)]
    lathe(p, COPPER, body, n=8)
    lathe(p, COPPER, [(-0.600, 0.0005), (-0.575, 0.022), (-0.545, 0.008)], n=8)
    for k in range(6):
        _chandelier_arm(p, k * pi / 3)
    markers(p, "Chandelier", {"Bulbs": (0, 0, -0.36)})
    return p


def table_lamp():
    p = Prop("GD_TableLamp_Retro_01")
    green = "tractor_green"
    lathe(p, TRIM, [(0, 0.088), (0.016, 0.092), (0.026, 0.078)], n=12)
    gourd = [(0.022, 0.060), (0.050, 0.100), (0.092, 0.104), (0.140, 0.062), (0.178, 0.030), (0.212, 0.026), (0.232, 0.036)]
    lathe(p, green, gourd, n=10)
    lathe(p, TRIM, [(0.228, 0.018), (0.300, 0.012), (0.415, 0.008)], n=8)

    def band(colour, rings, thick):
        p.quads(colour, [common.ring_z(z, 0, 0, r, r, n=12) for z, r in rings], thick=thick, wrap=True, away_from=(0, 0, 0.34))

    band(YELLOW, [(0.250, 0.166), (0.440, 0.114)], 0.005)
    band(TRIM, [(0.248, 0.170), (0.266, 0.1652)], 0.012)
    band(TRIM, [(0.424, 0.1218), (0.442, 0.117)], 0.012)
    blob(p, SHADE, (0, 0, 0.350), (0.034, 0.034, 0.042))
    for k in range(3):
        a = radians(90 + 120 * k)
        tube(p, TRIM, [(0, 0, 0.408), (0.114 * cos(a), 0.114 * sin(a), 0.433)], 0.003, n=4)
    lathe(p, TRIM, [(0.412, 0.006), (0.437, 0.012), (0.450, 0.003)], n=6)
    markers(p, "TableLamp", {"Bulb": (0, 0, 0.35), "Switch": (0.028, 0, 0.27)})
    return p


def candle():
    p = Prop("GD_Candle_01")
    dish = [(0, 0.030), (0.008, 0.041), (0.020, 0.043), (0.020, 0.037), (0.009, 0.031)]
    lathe(p, COPPER, dish, n=10)
    lathe(p, COPPER, [(0.006, 0.015), (0.018, 0.021), (0.036, 0.022), (0.036, 0.017)], n=8)
    lathe(p, WHITE, [(0.028, 0.0155), (0.162, 0.0150), (0.172, 0.0125)], n=8)
    for a, z, length in ((250, 0.150, 0.022), (170, 0.158, 0.013), (330, 0.156, 0.017)):
        ang = radians(a)
        blob(p, WHITE, (0.0148 * cos(ang), 0.0148 * sin(ang), z), (0.0045, 0.0045, length), n=5, rings=2)
    post(p, BLACK, (0, 0, 0.170), (0.001, 0, 0.183), 0.0022, 0.0018, n=4)
    flame(p, (0, 0, 0.178), 0.0125, 0.042)
    hoop(p, COPPER, (0.047, 0, 0.018), 0.010, 0.012, 0.0035, n=8)
    markers(p, "Candle", {"Flame": (0, 0, 0.205)})
    return p


def television():
    p = Prop("GD_TV_CRT_01")
    for sx in (-1, 1):
        for y0, y1 in ((-0.200, -0.160), (0.180, 0.130)):
            post(p, WOOD_DARK, (sx * 0.285, y0, 0.0), (sx * 0.230, y1, 0.325), 0.014, 0.026)
    slab(p, WOOD_DARK, (0, 0.515), (0.60, 0.43), 0.045, -0.232, 0.200, 0.016)
    slab(p, "fabric_grey", (0, 0.515), (0.548, 0.378), 0.030, -0.240, -0.220, 0.005)
    slab(p, METAL, (-0.070, 0.515), (0.376, 0.326), 0.085, -0.245, -0.228, 0.004)
    slab(p, "screen", (-0.070, 0.515), (0.344, 0.294), 0.075, -0.250, -0.236, 0.008)
    for z in (0.645, 0.565):
        p.cyl(METAL, (0.196, -0.246, z), 0.030, 0.016, n=10, axis="y")
        p.box(WHITE, (0.196, -0.2545, z + 0.015), (0.006, 0.003, 0.022))
    for k in range(4):
        p.box(METAL, (0.196, -0.240, 0.385 + 0.030 * k), (0.092, 0.008, 0.013))
    p.cyl(METAL, (0, 0.2875, 0.515), 0.165, 0.185, n=8, axis="y", top_radius=0.085)
    lathe(p, METAL, [(0.726, 0.055), (0.752, 0.030)], n=8, cy=-0.02)
    for s in (-1, 1):
        tube(p, GALV, [(s * 0.012, -0.02, 0.744), (s * 0.170, -0.02, 0.835)], 0.0045, n=4)
        blob(p, GALV, (s * 0.170, -0.02, 0.835), (0.008, 0.008, 0.008), n=5, rings=1)
    markers(p, "TV_CRT", {"Screen": (-0.07, -0.25, 0.515), "Audio": (0.196, -0.245, 0.43), "Power": (0.196, -0.254, 0.645)})
    return p


def radio():
    p = Prop("GD_Radio_Retro_01")
    for sx in (-1, 1):
        for y in (-0.045, 0.060):
            post(p, BLACK, (sx * 0.150, y, 0.0), (sx * 0.150, y, 0.022), 0.012, 0.017)
    slab(p, WOOD_LIGHT, (0, 0.142), (0.400, 0.256), 0.055, -0.078, 0.085, 0.016)
    slab(p, SHADE, (-0.076, 0.142), (0.196, 0.190), 0.030, -0.086, -0.070, 0.004)
    for k in range(5):
        p.box(WOOD_DARK, (-0.076, -0.0875, 0.082 + 0.030 * k), (0.166, 0.006, 0.012))
    p.cyl(COPPER, (0.100, -0.082, 0.180), 0.066, 0.012, n=14, axis="y")
    p.cyl(SHADE, (0.100, -0.088, 0.180), 0.054, 0.006, n=14, axis="y")
    p.box(RED, (0.114, -0.0920, 0.196), (0.007, 0.004, 0.052), rot=(0, 40, 0))
    p.cyl(BLACK, (0.100, -0.092, 0.180), 0.009, 0.008, n=6, axis="y")
    for x in (0.064, 0.140):
        p.cyl(BLACK, (x, -0.087, 0.078), 0.022, 0.022, n=8, axis="y", top_radius=0.022)
    handle = [(-0.110, 0, 0.262), (-0.092, 0, 0.305), (-0.050, 0, 0.320), (0.050, 0, 0.320), (0.092, 0, 0.305), (0.110, 0, 0.262)]
    tube(p, BLACK, handle, 0.010, n=6)
    post(p, GALV, (0.150, 0.050, 0.262), (0.150, 0.050, 0.285), 0.013, 0.010)
    tube(p, GALV, [(0.150, 0.050, 0.278), (0.190, 0.050, 0.512)], [0.0050, 0.0035], n=5)
    blob(p, GALV, (0.1902, 0.050, 0.512), (0.007, 0.007, 0.007), n=5, rings=1)
    markers(p, "Radio_Retro", {"Audio": (-0.076, -0.088, 0.142), "Knob": (0.14, -0.098, 0.078)})
    return p


def wall_clock():
    p = Prop("GD_Clock_Wall_Retro_01")
    for k in range(16):
        a = radians(22.5 * k)
        reach, wide = ((0.280, 0.019), (0.215, 0.010))[k % 2]
        d = Vector((cos(a), sin(a)))
        side = Vector((-d.y, d.x))
        pts = [d * 0.100 + side * 0.006, d * 0.100 - side * 0.006, d * (reach - 0.055) - side * wide,
               d * reach, d * (reach - 0.055) + side * wide]
        prism(p, YELLOW, [(v.x, v.y) for v in pts], -0.008, 0.008)
        if k % 2:
            p.cyl(COPPER, (d.x * reach, -0.002, d.y * reach), 0.016, 0.018, n=8, axis="y")

    def disc(colour, rings):
        p.loft_rings(colour, [common.ring_y(y, 0, 0, r, r, n=16, p=2.0) for y, r in rings])

    disc(COPPER, [(0.015, 0.118), (-0.012, 0.124), (-0.021, 0.108)])
    disc(WHITE, [(-0.010, 0.100), (-0.024, 0.096)])
    for k in range(12):
        a = radians(30 * k)
        long = 0.022 if k % 3 == 0 else 0.011
        r = 0.086 - long / 2
        p.box(BLACK, (r * cos(a), -0.0243, r * sin(a)), (long, 0.0026, 0.007), rot=(0, -30 * k, 0))
    for colour, deg, length, width, y in ((BLACK, 150, 0.052, 0.013, -0.0250), (BLACK, 60, 0.074, 0.008, -0.0265)):
        a = radians(deg)
        mid = length / 2 - 0.006
        p.box(colour, (mid * cos(a), y, mid * sin(a)), (length, 0.003, width), rot=(0, -deg, 0))
    p.cyl(COPPER, (0, -0.0270, 0), 0.012, 0.006, n=8, axis="y")
    return p


def _daisy(p, x, y, z, r):
    prism(p, WHITE, star(x, z, r, r * 0.56, 8), y - 0.004, y + 0.005)
    p.cyl(YELLOW, (x, y - 0.007, z), r * 0.38, 0.009, n=8, axis="y", top_radius=r * 0.38)


def _tulip(p, x, y, z):
    lathe(p, RED, [(0, 0.008), (0.014, 0.024), (0.030, 0.023)], n=6, cx=x, cy=y, z0=z)
    for k in range(3):
        a = radians(30 + 120 * k)
        lathe(p, RED, [(0.022 + 0.002 * k, 0.011), (0.052 - 0.002 * k, 0.0008)], n=4, cx=x + 0.011 * cos(a), cy=y + 0.011 * sin(a), z0=z)


def vase_flowers():
    p = Prop("GD_VaseFlowers_01")
    glass = "clear_glass"
    body = [(0.008, 0.050), (0.045, 0.069), (0.095, 0.064), (0.170, 0.034), (0.215, 0.032), (0.245, 0.047)]
    lathe(p, glass, body, n=10, cap=False)
    lathe(p, glass, [(0, 0.043), (0.009, 0.051)], n=10)
    heads = {
        "daisy_high": (0.000, 0.000, 0.424),
        "daisy_low": (-0.036, -0.030, 0.345),
        "tulip_left": (-0.040, 0.030, 0.370),
        "tulip_right": (0.038, -0.012, 0.362),
        "pompom": (0.022, 0.050, 0.392),
    }
    for k, (x, y, z) in enumerate(heads.values()):
        a = radians(72 * k + 20)
        foot = (0.022 * cos(a), 0.022 * sin(a), 0.006)
        neck = (x * 0.18, y * 0.18, 0.215)
        tube(p, LEAF, [foot, neck, (x, y + 0.006, z + 0.004)], 0.0038, n=4)
    _daisy(p, *heads["daisy_high"], 0.036)
    _daisy(p, *heads["daisy_low"], 0.030)
    _tulip(p, *heads["tulip_left"])
    _tulip(p, *heads["tulip_right"])
    blob(p, "fabric_pink", heads["pompom"], (0.027, 0.027, 0.027), n=7)
    for tip, mid in (((-0.068, -0.012, 0.300), (-0.030, -0.014, 0.278)), ((0.066, 0.016, 0.292), (0.030, 0.008, 0.268))):
        tube(p, LEAF, [(0, 0, 0.222), mid, tip], [0.003, 0.013, 0.001], n=4)
    return p


def picture():
    p = Prop("GD_Frame_Landscape_01")
    w, h = 0.60, 0.45

    def loop(inset, y):
        x, z = w / 2 - inset, h / 2 - inset
        return [Vector((-x, y, -z)), Vector((x, y, -z)), Vector((x, y, z)), Vector((-x, y, z))]

    moulding = [(0.0, 0.015), (0.0, -0.012), (0.014, -0.021), (0.030, -0.018), (0.046, -0.008), (0.046, 0.015), (0.0, 0.015)]
    p.loft_rings(WOOD_DARK, [loop(i, y) for i, y in moulding], cap=False)
    prism(p, "tile_blue", [(v.x, v.z) for v in loop(0.040, 0)], 0.0, 0.010)
    far = [(-0.259, -0.184), (0.259, -0.184), (0.259, 0.006), (0.150, 0.066), (0.020, -0.016), (-0.120, -0.052), (-0.259, -0.030)]
    near = [(-0.257, -0.182), (0.257, -0.182), (0.257, -0.096), (0.060, -0.062), (-0.110, 0.022), (-0.257, -0.058)]
    prism(p, "grass", far, -0.0022, 0.002)
    prism(p, "pine", near, -0.0042, 0.003)
    prism(p, YELLOW, star(-0.100, 0.100, 0.040, 0.0394, 6), -0.0030, 0.0025)
    return p


def cushion():
    p = Prop("GH_Cushion_01")
    cover = "fabric_mustard"
    n = 6
    half, mid = 0.196, 0.062

    def point(i, j, side):
        u, v = sin(pi / 2 * (2 * i / n - 1)), sin(pi / 2 * (2 * j / n - 1))     # closer rows at the edges: a round shoulder
        x = half * u * (1 - 0.065 * (1 - v * v))
        y = half * v * (1 - 0.065 * (1 - u * u))
        puff = max((1 - u * u) * (1 - v * v), 0.0) ** 0.34
        if side < 0:
            return (x, y, mid - mid * puff)
        dent = 0.018 if (i, j) == (n // 2, n // 2) else 0.0
        return (x, y, mid + 0.086 * puff - dent)

    for side in (1, -1):
        grid = [[point(i, j, side) for i in range(n + 1)] for j in range(n + 1)]
        p.quads(cover, grid, facing=(0, 0, side))
    edge = [point(i, 0, 1) for i in range(n)] + [point(n, j, 1) for j in range(n)]
    edge += [point(n - i, n, 1) for i in range(n)] + [point(0, n - j, 1) for j in range(n + 1)]
    tube(p, cover, edge, 0.0045, n=4, cap=False)
    blob(p, cover, (0, 0, 0.131), (0.022, 0.022, 0.008), n=8, rings=1)
    return p


def suitcase():
    p = Prop("GD_Suitcase_01")
    case = "fabric_brown"
    z0, z1, w, r = 0.008, 0.500, 0.592, 0.060
    zc, h = (z0 + z1) / 2, z1 - z0
    slab(p, case, (0, zc), (w, h), r, -0.108, 0.108, 0.018)
    slab(p, STRAP, (0, zc), (w + 0.005, h + 0.005), r, -0.007, 0.007, 0.001)
    for sx in (-1, 1):
        slab(p, STRAP, (sx * 0.150, zc), (0.048, h + 0.012), 0.004, -0.115, 0.115, 0.003)
        p.box(GALV, (sx * 0.150, -0.1175, 0.385), (0.060, 0.008, 0.040))
        p.box(STRAP, (sx * 0.150, -0.1215, 0.385), (0.026, 0.004, 0.018))
        for sz in (-1, 1):
            ox, oz = sx * (w / 2 - r), zc + sz * (h / 2 - r)
            arc = [(ox + sx * (r + 0.004) * cos(radians(a)), oz + sz * (r + 0.004) * sin(radians(a))) for a in (0, 30, 60, 90)]
            prism(p, STRAP, arc + [(ox, oz + sz * r * 0.35), (ox + sx * r * 0.35, oz)], -0.112, 0.112)
        p.box(GALV, (sx * 0.072, 0, z1 + 0.008), (0.030, 0.044, 0.018))
    handle = [(-0.070, 0, 0.510), (-0.058, 0, 0.545), (-0.034, 0, 0.555), (0.034, 0, 0.555), (0.058, 0, 0.545), (0.070, 0, 0.510)]
    tube(p, BLACK, handle, 0.011, n=6)
    prism(p, "label_red", star(0.040, 0.175, 0.052, 0.048, 8), -0.1110, -0.105)
    prism(p, SHADE, star(0.040, 0.175, 0.028, 0.014, 5, pi / 2), -0.1125, -0.108)
    return p


BUILDERS = (teddy_bear, toy_truck, chandelier, table_lamp, candle, television, radio, wall_clock, vase_flowers, picture,
            cushion, suitcase)


def build_all():
    """Build every piece, write its GLB, and return the objects by id."""
    common.configure(out=OUT / "build", glb=OUT, formats="glb")
    built = {}
    for builder in BUILDERS:
        prop = builder()
        obj, coll = prop.finish()
        common.export_fbx(coll, f"{prop.name}.fbx")
        built[prop.name] = obj
        print(common.stats(obj))
    return built


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build_all()
