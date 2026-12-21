"""Ten tools drawn again from scratch (a trial beside the current models, not wired into the site).

Run:  python art/scripts/fresh_tools.py        (bpy from a venv, or inside Blender). Writes GLBs to out/fresh/.

Each keeps its id's size, origin, orientation and main colours. What makes each one read at 256 px:
  hammer      a curved, forked claw sweeping back, a round bright-ended face, a flared black grip
  wrench      two real C-shaped jaws, tilted, on a narrow shank with a dark panel
  screwdriver a fluted yellow barrel with a black butt, a thin round shaft and a flat chisel tip
  pliers      two crossed halves round a pivot, black sleeves, toothed jaws that meet at the tips
  hand saw    a tapering blade with large teeth and a wooden grip with a real hand hole
  drill       a pistol shape: round motor barrel with windings behind its vents, ribbed chuck, wide battery
  rake        a straight steel head with curved tines, shoulders up to a socket, a knob on the handle
  axe         a curved handle with a swelled knob, a flat poll and a flaring bit with a curved bright edge
  flashlight  a slim ribbed grip, a wide head, a reflector with its bulb behind a glass lens
  toolbox     a hollow red box, a lift-out tray, a raised lid with a top handle and two latches
"""

import importlib
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy  # before mathutils: the venv build only has mathutils once bpy is in
import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
for _m in (common, props_lib):
    importlib.reload(_m)

WOOD = "wood_light"
WOOD_DARK = "wood_dark"
STEEL = "metal_galv"
IRON = "metal_dark"
RUBBER = "rubber"
BLACK = "black"
YELLOW = "paint_yellow"
RED = "cloth_red"
GOLD = "gold"
BULB = "glow_cyan"
LENS = "clear_glass"
LAMP_Z = 0.1          # the flashlight's axis: it keeps the current model's origin, which sits below it
LIP = 0.1402          # where the toolbox lid starts: a hair above the box rim, so their faces never share a plane

PIECES = {}


def piece(name):
    def deco(fn):
        PIECES[name] = fn
        return fn
    return deco


# ===== Shapes ====================================================================================================
AXES = {"x": lambda t, u, v: (t, u, v), "y": lambda t, u, v: (u, t, v), "z": lambda t, u, v: (u, v, t)}


def skin(p, colour, rings, cap=True, wrap=False):
    """A closed solid through rings of equal length: capped at both ends, or (wrap) joined last to first like a tyre."""
    bm = p._bm(colour)
    rows = [[bm.verts.new(Vector(pt)) for pt in ring] for ring in rings]
    pairs = list(zip(rows, rows[1:]))
    if wrap:
        pairs.append((rows[-1], rows[0]))
    n = len(rows[0])
    faces = [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in pairs for k in range(n)]
    if cap and not wrap:
        faces += [bm.faces.new(rows[0]), bm.faces.new(rows[-1][::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def area(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def counter_clockwise(pts):
    return list(pts) if area(list(pts)) > 0 else list(pts)[::-1]


def inset(pts, d):
    """A counter-clockwise outline moved `d` inwards (mitred, the miter capped so a sharp tooth does not fold over)."""
    out = []
    for i, pt in enumerate(pts):
        here = Vector(pt)
        before = (here - Vector(pts[i - 1])).normalized()
        after = (Vector(pts[(i + 1) % len(pts)]) - here).normalized()
        n0 = Vector((-before.y, before.x))
        n1 = Vector((-after.y, after.x))
        miter = (n0 + n1) / max(1.0 + n0.dot(n1), 0.6)
        out.append(tuple(here + miter * d))
    return out


def prism(p, colour, outline, z0, z1, bevel=0.0, plane="z"):
    """An outline drawn in the plane across the `plane` axis, pulled from z0 to z1 along it, with a chamfer on both faces."""
    pts = counter_clockwise(outline)
    place = AXES[plane]
    levels = [(z0, pts), (z1, pts)]
    if bevel:
        small = inset(pts, bevel)
        levels = [(z0, small), (z0 + bevel, pts), (z1 - bevel, pts), (z1, small)]
    skin(p, colour, [[place(z, u, v) for u, v in ring] for z, ring in levels])


def frame(p, colour, outer, inner, z0, z1, bevel=0.0):
    """A flat loop with a hole through it (a saw grip, the walls of a box): `outer` and `inner` have the same number of points."""
    levels = [(z0, outer), (z1, outer), (z1, inner), (z0, inner)]
    if bevel:
        levels = [(z0, inset(outer, bevel)), (z0 + bevel, outer), (z1 - bevel, outer), (z1, inset(outer, bevel)),
                  (z1, inset(inner, -bevel)), (z1 - bevel, inner), (z0 + bevel, inner), (z0, inset(inner, -bevel))]
    skin(p, colour, [[(u, v, z) for u, v in ring] for z, ring in levels], wrap=True)


def chamfered(cu, cv, hu, hv, cut):
    """A rectangle with its corners cut off: eight points, counter-clockwise."""
    return [(cu + hu, cv - hv + cut), (cu + hu, cv + hv - cut), (cu + hu - cut, cv + hv), (cu - hu + cut, cv + hv),
            (cu - hu, cv + hv - cut), (cu - hu, cv - hv + cut), (cu - hu + cut, cv - hv), (cu + hu - cut, cv - hv)]


def oval(n, hu, hv, flute=1.0):
    """n points round an ellipse; with flute below 1 every other point is pulled in, which reads as grooves."""
    pts = []
    for k in range(n):
        r = flute if k % 2 else 1.0
        pts.append((hu * r * cos(2 * pi * k / n), hv * r * sin(2 * pi * k / n)))
    return pts


def tube(p, colour, axis, stations, n=8, flute=1.0):
    """A rounded bar along `axis` through (position, half-width u, half-height v, centre u, centre v) stations."""
    place = AXES[axis]
    rings = [[place(t, cu + u, cv + v) for u, v in oval(n, hu, hv, flute)] for t, hu, hv, cu, cv in stations]
    skin(p, colour, rings)


def pin(p, colour, centre, radius, z0, z1, n=8):
    """A short upright peg, screw head or pivot."""
    tube(p, colour, "z", [(z0, radius, radius, *centre), (z1, radius, radius, *centre)], n=n)


def block(p, colour, lo, hi, cut=0.0):
    """A box from corner lo to corner hi. With `cut`, its upright edges are chamfered and its top and bottom bevelled."""
    cu, cv = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    if not cut:
        p.box(colour, (cu, cv, (lo[2] + hi[2]) / 2), tuple(b - a for a, b in zip(lo, hi)))
        return
    prism(p, colour, chamfered(cu, cv, (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, cut), lo[2], hi[2], bevel=cut / 2)


# ===== Hand tools ================================================================================================
@piece("Hammer")
def hammer():
    p = props_lib.Prop("GT_Hammer_01")
    z = 0.018
    tube(p, RUBBER, "x", [(-0.154, 0.016, 0.015, 0, z), (-0.146, 0.019, 0.018, 0, z), (-0.128, 0.0145, 0.0135, 0, z),
                          (-0.07, 0.016, 0.0145, 0, z), (-0.032, 0.0145, 0.013, 0, z)])
    tube(p, WOOD, "x", [(-0.04, 0.012, 0.01, 0, z), (0.05, 0.0115, 0.0095, 0, z), (0.121, 0.015, 0.012, 0, z),
                        (0.154, 0.013, 0.011, 0, z)])
    block(p, IRON, (0.115, -0.018, 0.001), (0.148, 0.022, 0.035), cut=0.004)
    tube(p, IRON, "y", [(0.018, 0.012, 0.012, 0.132, z), (0.028, 0.011, 0.011, 0.132, z), (0.033, 0.0165, 0.0165, 0.132, z),
                        (0.042, 0.0165, 0.0165, 0.132, z)])
    tube(p, STEEL, "y", [(0.04, 0.018, 0.018, 0.132, z), (0.047, 0.018, 0.018, 0.132, z), (0.05, 0.015, 0.015, 0.132, z)])
    root = [(0.148, -0.012), (0.146, -0.04), (0.139, -0.057), (0.123, -0.047), (0.12, -0.012)]
    prism(p, IRON, root, 0.004, 0.032, bevel=0.003)
    prong = [(0.141, -0.048), (0.133, -0.072), (0.111, -0.097), (0.117, -0.074), (0.123, -0.045)]
    for z0 in (0.005, 0.022):                                  # the two prongs of the fork
        prism(p, STEEL, prong, z0, z0 + 0.009, bevel=0.002)
    return p


def jaw_head(sign, reach=0.122, radius=0.025, gap=0.0105, tilt=15.0):
    """The outline of one open-end head, tilted, its outer horn at x = sign * reach."""
    start = gap / radius
    mouth = radius * (1 - start * start) ** 0.5
    first = 180 * start / pi * 1.05
    pts = [(radius * cos(radians(a)), radius * sin(radians(a))) for a in (first, 55, 90, 130, 180, 230, 270, 305, 360 - first)]
    pts[0], pts[-1] = (mouth, gap), (mouth, -gap)
    pts += [(-0.004, -gap), (-0.009, 0.0), (-0.004, gap)]
    c, s = cos(radians(tilt)), sin(radians(tilt))
    turned = [(x * c - y * s, x * s + y * c) for x, y in pts]
    centre = reach - max(x for x, _ in turned)
    return [(sign * (centre + x), sign * y) for x, y in turned]


@piece("Wrench")
def wrench():
    p = props_lib.Prop("GT_Wrench_01")
    for sign in (1, -1):
        prism(p, STEEL, jaw_head(sign), 0.0, 0.012, bevel=0.0025)
    shank = [(-0.084, -0.0105), (-0.04, -0.008), (0.04, -0.008), (0.084, -0.0105),
             (0.084, 0.0105), (0.04, 0.008), (-0.04, 0.008), (-0.084, 0.0105)]
    prism(p, STEEL, shank, 0.002, 0.01, bevel=0.002)
    prism(p, IRON, chamfered(0, 0, 0.045, 0.004, 0.003), 0.0095, 0.0108)
    return p


@piece("Screwdriver")
def screwdriver():
    p = props_lib.Prop("GT_Screwdriver_01")
    z = 0.01535
    tube(p, BLACK, "x", [(-0.131, 0.012, 0.011, 0, z), (-0.126, 0.0165, z, 0, z), (-0.113, 0.0165, z, 0, z)])
    tube(p, YELLOW, "x", [(-0.116, 0.0145, 0.0125, 0, z), (-0.095, 0.018, z, 0, z), (-0.06, 0.018, z, 0, z),
                          (-0.04, 0.012, 0.0105, 0, z), (-0.028, 0.0145, 0.0125, 0, z)], n=12, flute=0.82)
    tube(p, STEEL, "x", [(-0.031, 0.0095, 0.0095, 0, z), (-0.02, 0.0095, 0.0095, 0, z), (-0.016, 0.0065, 0.0065, 0, z)])
    tube(p, STEEL, "x", [(-0.019, 0.005, 0.005, 0, z), (0.124, 0.005, 0.005, 0, z)])
    tube(p, IRON, "x", [(0.121, 0.0055, 0.0055, 0, z), (0.133, 0.0072, 0.0028, 0, z), (0.143, 0.0068, 0.001, 0, z)])
    return p


PLIER_HANDLE = [(0.016, 0.004), (0.01, 0.017), (-0.006, 0.014), (-0.02, 0.001), (-0.06, -0.02), (-0.098, -0.036),
                (-0.096, -0.04), (-0.056, -0.031), (-0.014, -0.017), (0.006, -0.011), (0.017, -0.004)]
PLIER_JAW = [(0.0911, 0.0), (0.089, 0.0055), (0.06, 0.0145), (0.02, 0.0165), (0.01, 0.004), (0.022, 0.0012),
             (0.03, 0.0055), (0.042, 0.0055), (0.05, 0.0008), (0.058, 0.004), (0.064, 0.0), (0.07, 0.0038),
             (0.076, 0.0), (0.082, 0.0038)]
PLIER_GRIP = [(-0.04, -0.0075), (-0.062, -0.0155), (-0.097, -0.0305), (-0.1031, -0.0385), (-0.098, -0.0445),
              (-0.082, -0.0425), (-0.04, -0.029), (-0.037, -0.017)]


@piece("Pliers")
def pliers():
    p = props_lib.Prop("GT_Pliers_01")
    for side, lift in ((1, 0.0), (-1, 0.002)):                   # the halves sit on two levels, as they do at the joint
        half = [(x, side * y) for x, y in PLIER_HANDLE]
        jaw = [(x, side * y) for x, y in PLIER_JAW]
        grip = [(x, side * y) for x, y in PLIER_GRIP]
        prism(p, IRON, half, 0.001 + lift, 0.012 + lift, bevel=0.0015)
        prism(p, STEEL, jaw, 0.0016 + lift, 0.0114 + lift, bevel=0.0012)
        prism(p, RUBBER, grip, 0.0, 0.0155 + lift / 4, bevel=0.0035)
    pin(p, STEEL, (0.0, 0.0), 0.0075, 0.0005, 0.016, n=10)
    pin(p, IRON, (0.0, 0.0), 0.0032, 0.0154, 0.0167, n=6)
    return p


def saw_blade(teeth=12):
    """The blade's outline: a straight back falling to the toe, and large teeth along the front edge."""
    heel, toe = -0.205, 0.31
    step = (toe - heel) / teeth
    pts = [(heel, 0.048), (toe - 0.012, 0.022), (toe, 0.008)]
    for k in range(teeth):
        x = toe - k * step
        edge = -0.028 - 0.03 * k / teeth
        pts += [(x, edge), (x - step * 0.3, edge - 0.012)]
    pts.append((heel, -0.058))
    return pts


@piece("HandSaw")
def hand_saw():
    p = props_lib.Prop("GT_HandSaw_01")
    prism(p, STEEL, saw_blade(), 0.0095, 0.0125)
    outer = [(-0.185, -0.064), (-0.183, 0.0), (-0.192, 0.052), (-0.222, 0.055), (-0.262, 0.038), (-0.31, 0.046),
             (-0.302, -0.008), (-0.31, -0.062), (-0.255, -0.052), (-0.22, -0.0697)]
    inner = [(-0.222, -0.038), (-0.219, 0.0), (-0.224, 0.024), (-0.237, 0.027), (-0.252, 0.019), (-0.278, 0.02),
             (-0.275, -0.006), (-0.278, -0.034), (-0.254, -0.031), (-0.236, -0.04)]
    frame(p, WOOD_DARK, counter_clockwise(outer), counter_clockwise(inner), 0.0, 0.0235, bevel=0.005)
    for y in (0.036, -0.014, -0.046):
        pin(p, GOLD, (-0.202, y), 0.0065, 0.022, 0.0245)
    return p


# ===== Power and garden tools ====================================================================================
def drill_motor(p):
    """The barrel with its motor: end cap, vent slots with the copper windings showing, gear case and ribbed chuck."""
    z = 0.22
    tube(p, YELLOW, "y", [(-0.042, 0.024, 0.027, 0, z), (-0.028, 0.0292, 0.035, 0, z), (0.072, 0.0292, 0.035, 0, z),
                          (0.096, 0.022, 0.026, 0, z)], n=10)
    tube(p, IRON, "y", [(0.093, 0.017, 0.02, 0, z), (0.103, 0.015, 0.018, 0, z)], n=10)
    for side in (-1, 1):
        x0, x1 = sorted((side * 0.027, side * 0.0296))
        block(p, BLACK, (x0, 0.022, z - 0.02), (x1, 0.07, z + 0.02))
        for y in (0.032, 0.052):
            w0, w1 = sorted((side * 0.029, side * 0.03))
            block(p, GOLD, (w0, y, z - 0.015), (w1, y + 0.008, z + 0.015))
    tube(p, BLACK, "y", [(-0.066, 0.022, 0.025, 0, z), (-0.06, 0.025, 0.029, 0, z), (-0.04, 0.025, 0.029, 0, z)], n=10)
    tube(p, STEEL, "y", [(-0.108, 0.013, 0.013, 0, z), (-0.096, 0.021, 0.021, 0, z), (-0.064, 0.021, 0.021, 0, z)], n=12, flute=0.84)
    tube(p, IRON, "y", [(-0.122, 0.006, 0.006, 0, z), (-0.106, 0.011, 0.011, 0, z)], n=6)
    tube(p, IRON, "y", [(-0.172, 0.0042, 0.0042, 0, z), (-0.12, 0.0042, 0.0042, 0, z)], n=6)
    tube(p, STEEL, "y", [(-0.18, 0.0004, 0.0004, 0, z), (-0.17, 0.0048, 0.0048, 0, z)], n=6)


@piece("CordlessDrill")
def cordless_drill():
    p = props_lib.Prop("GT_CordlessDrill_01")
    drill_motor(p)
    tube(p, YELLOW, "z", [(0.064, 0.022, 0.028, 0, 0.122), (0.082, 0.019, 0.022, 0, 0.116), (0.15, 0.019, 0.022, 0, 0.082),
                          (0.172, 0.022, 0.034, 0, 0.066), (0.194, 0.022, 0.044, 0, 0.056)])
    tube(p, BLACK, "z", [(0.08, 0.0205, 0.011, 0, 0.133), (0.152, 0.0205, 0.011, 0, 0.098)])
    prism(p, BLACK, [(0.064, 0.176), (0.044, 0.172), (0.052, 0.162), (0.047, 0.146), (0.072, 0.138), (0.078, 0.176)],
          -0.008, 0.008, bevel=0.002, plane="x")
    pack = [(0.086, 0.0), (0.172, 0.0), (0.179, 0.012), (0.179, 0.038), (0.166, 0.048), (0.1, 0.048), (0.086, 0.036)]
    prism(p, BLACK, pack, -0.03, 0.03, bevel=0.004, plane="x")
    block(p, IRON, (-0.026, 0.092, 0.046), (0.026, 0.158, 0.058), cut=0.004)
    block(p, YELLOW, (-0.024, 0.096, 0.056), (0.024, 0.15, 0.07), cut=0.005)
    block(p, RED, (-0.007, 0.178, 0.018), (0.007, 0.18, 0.032))
    return p


@piece("Rake")
def rake():
    p = props_lib.Prop("GT_Rake_01")
    block(p, IRON, (-0.21, -0.012, 0.056), (0.21, 0.012, 0.082), cut=0.004)
    for k in range(7):
        x = -0.196 + k * 0.06533
        tube(p, STEEL, "z", [(0.0, 0.006, 0.0025, x, -0.0155), (0.026, 0.011, 0.0055, x, -0.008),
                             (0.062, 0.014, 0.008, x, 0.0)], n=4)
    shoulders = [(-0.095, 0.079), (0.095, 0.079), (0.016, 0.155), (-0.016, 0.155)]
    prism(p, IRON, shoulders, -0.006, 0.006, bevel=0.002, plane="y")
    tube(p, IRON, "z", [(0.078, 0.022, 0.0165, 0, 0), (0.15, 0.018, 0.018, 0, 0), (0.25, 0.0165, 0.0165, 0, 0)])
    tube(p, STEEL, "z", [(0.242, 0.0178, 0.0178, 0, 0), (0.258, 0.0178, 0.0178, 0, 0)])
    tube(p, WOOD, "z", [(0.2, 0.0145, 0.0145, 0, 0), (1.44, 0.016, 0.016, 0, 0), (1.475, 0.014, 0.014, 0, 0),
                        (1.5, 0.018, 0.018, 0, 0), (1.52, 0.012, 0.012, 0, 0)])
    return p


@piece("Axe")
def axe():
    p = props_lib.Prop("GT_Axe_01")
    z = 0.0225
    tube(p, WOOD, "x", [(-0.43, 0.017, 0.016, -0.012, z), (-0.415, 0.022, 0.018, -0.008, z), (-0.385, 0.013, 0.013, 0.004, z),
                        (-0.25, 0.015, 0.014, 0.01, z), (-0.02, 0.0125, 0.012, 0.0, z), (0.22, 0.013, 0.012, -0.008, z),
                        (0.33, 0.016, 0.015, 0.0, z), (0.406, 0.015, 0.014, 0.0, z)])
    cheeks = [(-0.06, 0.348, 0.397, 0.017), (-0.054, 0.344, 0.4, 0.0215), (-0.022, 0.346, 0.399, 0.0225),
              (0.022, 0.348, 0.399, 0.0225), (0.048, 0.342, 0.407, 0.012), (0.08, 0.324, 0.427, 0.006)]
    skin(p, IRON, [[(u, y, v) for u, v in chamfered((x0 + x1) / 2, z, (x1 - x0) / 2, h, h * 0.45)] for y, x0, x1, h in cheeks])
    edge = [(0.326, 0.074), (0.314, 0.092), (0.335, 0.1), (0.372, 0.104), (0.41, 0.101), (0.435, 0.088), (0.425, 0.074)]
    prism(p, STEEL, edge, 0.0185, 0.0265, bevel=0.003)
    block(p, IRON, (0.405, -0.002, 0.014), (0.408, 0.002, 0.031))
    return p


# ===== Flashlight ================================================================================================
def lamp_ring(y, r, n=10):
    """A ring round the flashlight's axis, counter-clockwise seen from the front."""
    return [(r * cos(2 * pi * k / n), y, LAMP_Z + r * 0.887 * sin(2 * pi * k / n)) for k in range(n)]


def turned(p, profile):
    """A shell of revolution from (y, radius, colour of the band that ends here), walked so that each band faces out of the wall."""
    for (y0, r0, _), (y1, r1, colour) in zip(profile, profile[1:]):
        bm = p._bm(colour)
        a = [bm.verts.new(Vector(v)) for v in lamp_ring(y0, r0)]
        b = [bm.verts.new(Vector(v)) for v in lamp_ring(y1, r1)]
        for k in range(len(a)):
            bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k]))


@piece("Flashlight")
def flashlight():
    p = props_lib.Prop("GD_Flashlight_01")
    z = LAMP_Z

    def barrel(colour, stations, n=8):
        tube(p, colour, "y", [(y, r, r * 0.887, 0, z) for y, r in stations], n=n)

    barrel(BLACK, [(-0.085, 0.019), (0.072, 0.019)])
    for k in range(3):                                       # raised rings on the grip
        y = -0.024 + k * 0.024
        barrel(IRON, [(y, 0.0187), (y + 0.003, 0.0214), (y + 0.01, 0.0214), (y + 0.013, 0.0187)])
    barrel(IRON, [(0.068, 0.0222), (0.083, 0.0222), (0.0892, 0.016)])
    barrel(STEEL, [(0.084, 0.006), (0.09, 0.006)], n=6)
    block(p, STEEL, (-0.0065, -0.066, z + 0.015), (0.0065, -0.042, z + 0.022), cut=0.002)
    turned(p, [(-0.074, 0.0185, BLACK), (-0.09, 0.0195, BLACK), (-0.116, 0.0282, BLACK), (-0.14, 0.0282, BLACK),
               (-0.14, 0.03, IRON), (-0.153, 0.03, IRON), (-0.155, 0.0276, STEEL), (-0.155, 0.0245, STEEL),
               (-0.149, 0.024, STEEL), (-0.118, 0.007, STEEL), (-0.118, 0.0001, STEEL)])
    barrel(BULB, [(-0.1195, 0.0055), (-0.129, 0.0055), (-0.135, 0.0025)], n=6)
    barrel(LENS, [(-0.151, 0.0245), (-0.1495, 0.0245)])
    return p


# ===== Toolbox ===================================================================================================
def box_shell(p):
    """The hollow lower box with its dark lining, the fittings on the front and the body's half of the hinge."""
    frame(p, RED, chamfered(0, 0, 0.25, 0.1065, 0.014), chamfered(0, 0, 0.24, 0.0985, 0.01), 0.0, 0.14)
    prism(p, RED, chamfered(0, 0, 0.243, 0.1005, 0.01), 0.001, 0.008)
    prism(p, IRON, chamfered(0, 0, 0.241, 0.0995, 0.01), 0.007, 0.01)
    for x in (-0.15, 0.15):
        block(p, STEEL, (x - 0.014, -0.11, 0.1), (x + 0.014, -0.1055, 0.121))
        block(p, IRON, (x - 0.018, 0.1055, 0.127), (x + 0.018, 0.1095, 0.1385))
        tube(p, IRON, "x", [(x - 0.022, 0.0035, 0.0035, 0.11, 0.14), (x + 0.022, 0.0035, 0.0035, 0.11, 0.14)], n=6)


def tray(p):
    """A lift-out tray along the back half, its ends let into the box's end walls, so the front half stays open to the floor."""
    block(p, STEEL, (-0.241, 0.0128, 0.094), (0.241, 0.0952, 0.099))
    for y in (0.012, 0.092):
        block(p, STEEL, (-0.2405, y, 0.0975), (0.2405, y + 0.004, 0.129))
    for x in (-0.241, -0.002, 0.237):
        block(p, STEEL, (x, 0.0145, 0.098), (x + 0.004, 0.0935, 0.128))
    for x in (-0.06, 0.06):
        block(p, IRON, (x - 0.004, 0.05, 0.097), (x + 0.004, 0.058, 0.152))
    tube(p, IRON, "x", [(-0.068, 0.006, 0.006, 0.054, 0.154), (0.068, 0.006, 0.006, 0.054, 0.154)], n=6)


def lid(p):
    frame(p, RED, chamfered(0, 0, 0.25, 0.1065, 0.014), chamfered(0, 0, 0.24, 0.0985, 0.01), LIP, 0.17)
    top = [(0.168, 0.248, 0.1045, 0.014), (0.176, 0.25, 0.1065, 0.014), (0.195, 0.222, 0.075, 0.012)]
    skin(p, RED, [[(u, v, z) for u, v in chamfered(0, 0, hx, hy, cut)] for z, hx, hy, cut in top])
    for x in (-0.09, 0.09):
        block(p, STEEL, (x - 0.012, -0.014, 0.193), (x + 0.012, 0.014, 0.199))
        block(p, IRON, (x - 0.007, -0.008, 0.197), (x + 0.007, 0.008, 0.23))
    tube(p, IRON, "x", [(-0.108, 0.009, 0.008, 0, 0.231), (-0.096, 0.012, 0.01, 0, 0.231), (0.096, 0.012, 0.01, 0, 0.231),
                        (0.108, 0.009, 0.008, 0, 0.231)], n=6)
    for x in (-0.15, 0.15):
        block(p, STEEL, (x - 0.01, -0.11, 0.1415), (x + 0.01, -0.1055, 0.161))     # the hasp, on the lid
        block(p, STEEL, (x - 0.008, -0.1092, 0.122), (x + 0.008, -0.1066, 0.1435))   # its tongue, hanging clear of the box
    for x in (-0.09, 0.09):
        block(p, IRON, (x - 0.018, 0.1055, 0.1415), (x + 0.018, 0.1095, 0.153))
        tube(p, IRON, "x", [(x - 0.022, 0.0033, 0.0033, 0.11, 0.14), (x + 0.022, 0.0033, 0.0033, 0.11, 0.14)], n=6)


@piece("Toolbox")
def toolbox():
    p = props_lib.Prop("GI_Toolbox_01")
    box_shell(p)
    tray(p)
    with p.part("Lid", pivot=(0, 0.11, 0.14), kind="hinge", axis="x", limit=-110):
        lid(p)
    p.slot("Inside", (0, 0, 0.052), (0.46, 0.19, 0.082))           # under the tray, the box's whole floor
    p.slot("Tray", (-0.12, 0.054, 0.114), (0.22, 0.07, 0.028))     # one of the tray's two bays (the handle is over them)
    return p


def build(names=None):
    """Build the chosen tools and write their GLBs to out/fresh; returns {id: (body object, collection)}."""
    out = common.REPO / "out" / "fresh"
    common.configure(reset=True, out=str(out), glb=str(out), formats="glb")
    made = {}
    for key in names or PIECES:
        prop = PIECES[key]()
        obj, coll = prop.finish()
        common.export_glb(coll, prop.name)
        print(common.stats(obj))
        made[prop.name] = (obj, coll)
    return made


if __name__ == "__main__":
    build()
