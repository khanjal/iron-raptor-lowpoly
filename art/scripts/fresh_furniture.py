"""An independent redraw of the furniture (trial of ten). Built with props_lib.Prop, GLB only.

Blender axes: x right, y back, z up, the front is -y; metres. Run headless:
    python art/scripts/fresh_furniture.py [ID ...]        # writes out/fresh/<ID>.glb
"""

import importlib
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import props_lib  # noqa: E402

importlib.reload(common)
importlib.reload(props_lib)
Prop = props_lib.Prop

WOOD = "wood_light"
DARK = "wood_dark"
GREY = "fabric_grey"
WHITE = "paint_white"
BROWN = "fabric_brown"
STUFFING = "horn_cream"
GREEN = "tractor_green"
RUST = "rust_dark"
LINEN = "linen"
BLACK = "black"
OFFICE = "office_dark"
RUBBER = "rubber"


# ---------------------------------------------------------------- shapes

def octagon(cx, cy, w, d, c):
    """A rectangle w x d with its corners cut by c, as (x, y) pairs, counter-clockwise."""
    a, b = w / 2, d / 2
    return [(cx - a + c, cy - b), (cx + a - c, cy - b), (cx + a, cy - b + c), (cx + a, cy + b - c),
            (cx + a - c, cy + b), (cx - a + c, cy + b), (cx - a, cy + b - c), (cx - a, cy - b + c)]


def pad(p, colour, centre, size, c=0.04, e=0.03, rot=(0, 0, 0), crown=0.0):
    """A soft block: corners cut by c seen from above, top and bottom edges bevelled by e, the top raised by crown in the middle."""
    cx, cy, cz = centre
    w, d, h = size
    e = min(e, h * 0.45)
    turn = Matrix.Translation(Vector(centre)) @ (Matrix.Rotation(radians(rot[2]), 4, "Z") @ Matrix.Rotation(radians(rot[1]), 4, "Y")
                                                 @ Matrix.Rotation(radians(rot[0]), 4, "X")) @ Matrix.Translation(-Vector(centre))
    layers = [(cz - h / 2, e), (cz - h / 2 + e, 0.0), (cz + h / 2 - e, 0.0), (cz + h / 2, e)] if e else [(cz - h / 2, 0.0), (cz + h / 2, 0.0)]
    if crown:
        layers.append((cz + h / 2 + crown, min(w, d) * 0.28))
    rings = [[turn @ Vector((x, y, z)) for x, y in octagon(cx, cy, w - 2 * i, d - 2 * i, max(c - i * 0.4, 0.004))] for z, i in layers]
    p.loft_rings(colour, rings)


def extrude(p, colour, outline, axis, a, b, bevel=0.0):
    """A flat shape pushed from a to b along axis. outline: (y, z) for x, (x, z) for y, (x, y) for z. bevel shrinks the two end faces."""
    def point(u, v, t):
        return Vector({"x": (t, u, v), "y": (u, t, v), "z": (u, v, t)}[axis])
    mu = sum(u for u, _ in outline) / len(outline)
    mv = sum(v for _, v in outline) / len(outline)

    def ring(t, inset):
        out = []
        for u, v in outline:
            du, dv = u - mu, v - mv
            n = max((du * du + dv * dv) ** 0.5, 1e-6)
            out.append(point(u - du / n * inset, v - dv / n * inset, t))
        return out
    if bevel:
        s = 1 if b > a else -1
        p.loft_rings(colour, [ring(a, bevel), ring(a + s * bevel, 0), ring(b - s * bevel, 0), ring(b, bevel)])
    else:
        p.loft_rings(colour, [ring(a, 0), ring(b, 0)])


def tube(p, colour, path, radius, n=5, radii=None):
    """A round bar along a polyline (radii: one per point, else radius throughout)."""
    pts = [Vector(q) for q in path]
    rings = []
    side = None
    for i, q in enumerate(pts):
        ahead = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        ahead.normalize()
        if side is None:
            side = ahead.orthogonal().normalized()
        side = (side - ahead * side.dot(ahead)).normalized()
        other = ahead.cross(side)
        r = radii[i] if radii else radius
        rings.append([q + side * r * cos(2 * pi * k / n + pi / n) + other * r * sin(2 * pi * k / n + pi / n) for k in range(n)])
    p.loft_rings(colour, rings)


def arc(cx, cz, r, a0, a1, n):
    """(u, v) points on a circle from a0 to a1 degrees."""
    return [(cx + r * cos(radians(a0 + (a1 - a0) * k / n)), cz + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def snapshot(p):
    return {c: len(bm.verts) for c, bm in p.parts.items()}


def move_since(p, before, matrix):
    """Transform everything added to the body since snapshot()."""
    for c, bm in p.parts.items():
        bm.verts.ensure_lookup_table()
        for v in list(bm.verts)[before.get(c, 0):]:
            v.co = matrix @ v.co


def turn_about(pivot, axis, deg):
    return Matrix.Translation(Vector(pivot)) @ Matrix.Rotation(radians(deg), 4, axis) @ Matrix.Translation(-Vector(pivot))


# ---------------------------------------------------------------- seating

def sofa_modern(p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(p, WHITE, [(sx * 1.08, sy * 0.40, 0.0), (sx * 0.99, sy * 0.32, 0.19)], 0.03, n=6, radii=[0.018, 0.036])
    pad(p, GREY, (0, 0.0, 0.25), (2.14, 0.86, 0.15), c=0.05, e=0.035)
    for k in (-1, 0, 1):                                              # three fat seat cushions, proud of the frame
        pad(p, GREY, (k * 0.657, -0.095, 0.415), (0.648, 0.73, 0.18), c=0.07, e=0.055, crown=0.018)
    for sx in (-1, 1):                                                # slim arms that flare outward, rounded on top
        outline = [(sx * 0.985, 0.177), (sx * 1.10, 0.177), (sx * 1.175, 0.60), (sx * 1.165, 0.655), (sx * 1.11, 0.685),
                   (sx * 1.035, 0.665), (sx * 0.993, 0.60)]
        extrude(p, GREY, outline, "y", -0.465, 0.442, bevel=0.022)
    extrude(p, GREY, [(0.27, 0.18), (0.43, 0.18), (0.475, 0.66), (0.36, 0.68)], "x", -1.04, 1.04, bevel=0.025)
    for k in (-1, 0, 1):                                              # back cushions leaning back
        pad(p, GREY, (k * 0.657, 0.29, 0.652), (0.65, 0.175, 0.34), c=0.05, e=0.05, rot=(-12, 0, 0), crown=0.01)
    for sx, tilt, z in ((-1, 14, 0.675), (1, -20, 0.668)):            # two white scatter cushions in the corners
        pad(p, WHITE, (sx * 0.80, 0.135, z), (0.34, 0.11, 0.32), c=0.05, e=0.045, rot=(-18, tilt, sx * -8))


def stuffing(p, x, y, z, s):
    """A lump of filling: two skewed pyramids base to base."""
    a = radians(x * 190)
    base = [Vector((x + s * 0.55 * cos(a + k * 1.257), y + s * 0.45 * sin(a + k * 1.257), z + s * 0.05 * (k % 2))) for k in range(5)]
    top = [Vector((x + s * 0.1 + (q.x - x) * 0.25, y + (q.y - y) * 0.25, z + s * 0.3)) for q in base]
    under = [Vector((x + (q.x - x) * 0.5, y + (q.y - y) * 0.5, z - s * 0.22)) for q in base]
    p.loft_rings(STUFFING, [under, base, top])


def spring(p, x, y, z0, z1, r):
    turns, per = 2, 5
    path = [(x + r * cos(2 * pi * k / per), y + r * sin(2 * pi * k / per), z0 + (z1 - z0) * k / (turns * per)) for k in range(turns * per + 1)]
    tube(p, "metal_galv", path, 0.014, n=3)


def rolled_arm(p, colour, sx, x, y0, y1, ztop, r, base=0.12, bevel=0.018):
    """A rolled arm seen end on: a wall with a fat round roll turned outward, extruded front to back."""
    cz = ztop - r
    top = arc(x + 0.035, cz, r, -60, 200, 9)
    outline = [(x - 0.075, base), (x + 0.075, base)] + top + [(x - 0.075, cz - r * 0.7)]
    extrude(p, colour, [(sx * u, v) for u, v in outline], "y", y0, y1, bevel=bevel)


def sofa_damaged(p):
    before = snapshot(p)
    p.box(BROWN, (0, 0.04, 0.24), (1.82, 0.86, 0.22))
    for sx in (-1, 1):
        rolled_arm(p, BROWN, sx, 0.93, -0.43, 0.49, 0.70, 0.13, bevel=0.0)
    extrude(p, BROWN, [(0.30, 0.34), (0.49, 0.34), (0.55, 0.80), (0.50, 0.90), (0.40, 0.93), (0.31, 0.86)], "x", -0.91, 0.91, bevel=0.025)
    for x, y in ((-0.92, 0.40), (-0.92, -0.34), (0.92, -0.34)):       # three legs left; the back right one has snapped off
        tube(p, DARK, [(x, y, 0.0), (x, y, 0.135)], 0.04, n=4, radii=[0.028, 0.048])
    pad(p, BROWN, (-0.57, -0.11, 0.425), (0.57, 0.68, 0.16), c=0.06, e=0.05, rot=(2, -4, 2), crown=0.012)
    pad(p, BROWN, (0.575, -0.11, 0.41), (0.57, 0.68, 0.15), c=0.06, e=0.05, rot=(-3, 3, -3))
    for k in range(3):                                                # the bare deck under the missing middle cushion
        spring(p, -0.16 + k * 0.16, -0.22 + 0.11 * (k % 2), 0.34, 0.47 + 0.02 * k, 0.06)
    for dx, l, a in ((0.45, 0.30, 34), (0.60, 0.36, 28), (0.73, 0.22, 40)):     # three slashes with the filling bursting out
        p.box(BLACK, (dx, -0.14, 0.487), (0.028, l, 0.006), rot=(-3, 3, a))
        stuffing(p, dx + 0.02, -0.14 + 0.03 * (a % 3 - 1), 0.495, 0.085)
    for x, lean, roll, z in ((-0.59, -10, -2, 0.69), (0.0, -30, 11, 0.62), (0.59, -8, 4, 0.67)):
        pad(p, BROWN, (x, 0.24 if x else 0.17, z), (0.575, 0.18, 0.40), c=0.06, e=0.055, rot=(lean, roll, 0))
    stuffing(p, -0.55, 0.14, 0.77, 0.14)
    move_since(p, before, Matrix.Translation((0.04, 0.0, 0.03)) @ turn_about((-0.92, 0.0, 0.0), "Y", 4.0) @ turn_about((0, -0.34, 0.0), "X", -2.0))
    pad(p, BROWN, (-0.52, -0.575, 0.262), (0.56, 0.14, 0.40), c=0.05, e=0.045, rot=(-22, 9, -6))   # the pulled-out cushion, on the floor against the front
    for x, y, s in ((0.56, -0.56, 0.16), (-0.12, -0.57, 0.11)):
        stuffing(p, x, y, s * 0.25, s)
    tube(p, DARK, [(0.98, 0.52, 0.035), (1.09, 0.38, 0.035)], 0.035, n=6, radii=[0.022, 0.038])  # the snapped leg


def armchair(p):
    for sx in (-1, 1):
        for y, splay in ((-0.33, -0.05), (0.30, 0.07)):
            tube(p, RUST, [(sx * 0.47, y + splay, 0.0), (sx * 0.43, y, 0.09), (sx * 0.42, y, 0.19)], 0.04, n=6, radii=[0.022, 0.03, 0.055])
    pad(p, GREEN, (0, -0.01, 0.275), (0.96, 0.74, 0.19), c=0.03, e=0.025)
    pad(p, GREEN, (0, -0.075, 0.445), (0.66, 0.66, 0.16), c=0.07, e=0.055, crown=0.022)
    for sx in (-1, 1):
        rolled_arm(p, GREEN, sx, 0.405, -0.405, 0.32, 0.70, 0.13, base=0.20)
        button = [(sx * 0.44 + u, 0.57 + v) for u, v in arc(0, 0, 0.055, 0, 315, 7)]
        extrude(p, RUST, button, "y", -0.428, -0.40, bevel=0.012)
        wing = [(0.33, 0.55), (0.10, 0.66), (0.06, 0.80), (0.09, 0.96), (0.16, 1.09), (0.34, 1.17), (0.40, 0.55)]
        before = snapshot(p)
        extrude(p, GREEN, wing, "x", sx * 0.33, sx * 0.43, bevel=0.028)
        move_since(p, before, turn_about((sx * 0.38, 0, 0.55), "Y", sx * 8))
    before = snapshot(p)
    crest = [(-0.39, 0.34), (0.39, 0.34), (0.39, 1.09), (0.30, 1.19), (0.15, 1.25), (-0.15, 1.25), (-0.30, 1.19), (-0.39, 1.09)]
    extrude(p, GREEN, crest, "y", 0.235, 0.375, bevel=0.035)
    move_since(p, before, turn_about((0, 0.30, 0.45), "X", -5))
    pad(p, RUST, (0.04, 0.16, 0.66), (0.40, 0.13, 0.27), c=0.07, e=0.05, rot=(-14, 9, 4))


def rocker_z(y):
    return 0.022 + 0.33 * (y + 0.02) ** 2


def rocking_chair(p):
    ys = [-0.45, -0.34, -0.22, -0.10, 0.02, 0.14, 0.26, 0.37, 0.455]
    for sx in (-1, 1):                                                # long curved rockers, the tail longer and higher than the toe
        side = [(y, rocker_z(y) - 0.022) for y in ys] + [(y, rocker_z(y) + 0.026) for y in reversed(ys)]
        extrude(p, DARK, side, "x", sx * 0.215, sx * 0.265, bevel=0.01)
        for top, foot in (((sx * 0.18, -0.17, 0.45), (sx * 0.24, -0.27, rocker_z(-0.27))),
                          ((sx * 0.17, 0.16, 0.45), (sx * 0.24, 0.24, rocker_z(0.24)))):
            tube(p, WOOD, [foot, top], 0.024, n=6, radii=[0.022, 0.03])
        tube(p, WOOD, [(sx * 0.222, -0.232, 0.20), (sx * 0.217, 0.213, 0.20)], 0.015, n=5)
    tube(p, WOOD, [(-0.218, 0.0, 0.20), (0.218, 0.0, 0.20)], 0.015, n=5)
    seat = [(-0.20, -0.245), (-0.07, -0.265), (0.07, -0.265), (0.20, -0.245), (0.255, -0.12), (0.235, 0.12),
            (0.16, 0.22), (0.0, 0.245), (-0.16, 0.22), (-0.235, 0.12), (-0.255, -0.12)]
    extrude(p, WOOD, seat, "z", 0.425, 0.485, bevel=0.018)

    def back_y(z):
        return 0.17 + (z - 0.47) * 0.36

    bow = [(-0.205, 0.47), (-0.232, 0.66), (-0.232, 0.84), (-0.205, 0.97), (-0.135, 1.065), (0.0, 1.10),
           (0.135, 1.065), (0.205, 0.97), (0.232, 0.84), (0.232, 0.66), (0.205, 0.47)]
    tube(p, WOOD, [(x, back_y(z), z) for x, z in bow], 0.022, n=6)
    for x, top, z1 in ((-0.135, -0.165, 1.04), (-0.068, -0.082, 1.082), (0.0, 0.0, 1.095), (0.068, 0.082, 1.082), (0.135, 0.165, 1.04)):
        tube(p, WOOD, [(x, back_y(0.47), 0.47), (top, back_y(z1), z1)], 0.012, n=5)
    for sx in (-1, 1):
        tube(p, WOOD, [(sx * 0.215, -0.13, 0.47), (sx * 0.262, -0.17, 0.685)], 0.02, n=6)
        tube(p, WOOD, [(sx * 0.228, 0.04, 0.47), (sx * 0.262, 0.0, 0.685)], 0.012, n=5)
        arm = [(sx * 0.215, -0.235), (sx * 0.29, -0.215), (sx * 0.29, -0.13), (sx * 0.268, 0.0), (sx * 0.25, back_y(0.70) + 0.01),
               (sx * 0.215, back_y(0.70) + 0.01), (sx * 0.232, -0.06)]
        extrude(p, DARK, arm, "z", 0.675, 0.715, bevel=0.01)


def dining_chair(p):
    for sx in (-1, 1):
        tube(p, DARK, [(sx * 0.19, -0.19, 0.0), (sx * 0.175, -0.175, 0.45)], 0.03, n=4, radii=[0.021, 0.033])
        post = [(sx * 0.19, 0.20, 0.0), (sx * 0.175, 0.155, 0.25), (sx * 0.172, 0.15, 0.46), (sx * 0.172, 0.17, 0.72), (sx * 0.165, 0.20, 0.93)]
        tube(p, DARK, post, 0.028, n=4, radii=[0.022, 0.028, 0.032, 0.026, 0.022])
        tube(p, DARK, [(sx * 0.184, -0.184, 0.17), (sx * 0.180, 0.169, 0.17)], 0.013, n=4)
    tube(p, DARK, [(-0.182, 0.0, 0.17), (0.182, 0.0, 0.17)], 0.013, n=4)
    pad(p, DARK, (0, -0.005, 0.445), (0.43, 0.43, 0.05), c=0.04, e=0.012)
    pad(p, BROWN, (0, -0.02, 0.488), (0.37, 0.36, 0.036), c=0.07, e=0.016, crown=0.012)
    top = arc(0.0, 0.905, 0.165, 0, 180, 8)                           # hooped top rail, then a cross inside the frame
    hoop = [(x, 0.20, 0.905 + (z - 0.905) * 0.72) for x, z in top]
    tube(p, DARK, hoop, 0.024, n=6)
    tube(p, DARK, [(-0.172, 0.157, 0.59), (0.172, 0.157, 0.59)], 0.018, n=4)
    for sx, dy in ((-1, -0.006), (1, 0.006)):
        tube(p, DARK, [(sx * 0.16, 0.157 + dy, 0.60), (sx * 0.02, 0.175 + dy, 0.76), (-sx * 0.135, 0.20 + dy, 0.975)], 0.017, n=4)
    boss = arc(0.0, 0.762, 0.034, 0, 315, 7)
    extrude(p, DARK, boss, "y", 0.150, 0.20, bevel=0.01)


# ---------------------------------------------------------------- tables and beds

def dining_table(p):
    for k in range(5):                                                # five planks and two cross-grain end caps
        p.box(WOOD, (0, -0.36 + k * 0.18, 0.7425), (1.45, 0.174, 0.045))
    for sx in (-1, 1):
        p.box(DARK, (sx * 0.762, 0, 0.7425), (0.076, 0.90, 0.045))
    for sy in (-1, 1):
        p.box(WOOD, (0, sy * 0.31, 0.69), (1.22, 0.035, 0.065))
    for sx in (-1, 1):                                                # trestle ends: cap, waisted slab, shoe
        x0, x1 = sx * 0.50, sx * 0.62
        extrude(p, DARK, [(-0.34, 0.0), (-0.24, 0.0), (-0.14, 0.035), (0.14, 0.035), (0.24, 0.0), (0.34, 0.0),
                          (0.34, 0.055), (0.13, 0.11), (-0.13, 0.11), (-0.34, 0.055)], "x", x0, x1, bevel=0.012)
        side = [(-0.17, 0.09), (-0.095, 0.21), (-0.07, 0.38), (-0.10, 0.52), (-0.24, 0.66), (0.24, 0.66), (0.10, 0.52),
                (0.07, 0.38), (0.095, 0.21), (0.17, 0.09)]
        extrude(p, WOOD, side, "x", sx * 0.525, sx * 0.595, bevel=0.012)
        extrude(p, DARK, [(-0.37, 0.67), (-0.30, 0.645), (0.30, 0.645), (0.37, 0.67), (0.37, 0.725), (-0.37, 0.725)], "x", x0, x1, bevel=0.012)
        p.box(WOOD, (sx * 0.64, 0, 0.29), (0.05, 0.045, 0.14))     # the wedge through the stretcher's tongue
        p.box(DARK, (sx * 0.64, 0, 0.29), (0.085, 0.065, 0.085))
    p.box(DARK, (0, 0, 0.29), (1.08, 0.055, 0.12))


def pillow(p, colour, centre, size, rot=(0, 0, 0)):
    pad(p, colour, centre, size, c=min(size[0], size[1]) * 0.2, e=size[2] * 0.32, rot=rot, crown=size[2] * 0.22)


def double_bed(p):
    for sx in (-1, 1):
        for y in (-0.97, 1.0):
            pad(p, BLACK, (sx * 0.80, y, 0.075), (0.14, 0.14, 0.15), c=0.035, e=0)
        p.box(BLACK, (sx * 0.825, 0.0, 0.265), (0.07, 1.92, 0.27))

    def sleigh(y, out, h, lean):
        """An end board in side view: it rises, then curls away from the mattress into a roll."""
        face = [(0.0, 0.13), (0.0, h * 0.55), (lean * 0.35, h * 0.8), (lean, h - 0.06)]
        back = [(lean + 0.075, h - 0.085), (lean * 0.35 + 0.085, h * 0.76), (0.085, h * 0.52), (0.085, 0.13)]
        extrude(p, BLACK, [(y + out * u, z) for u, z in face + back], "x", -0.83, 0.83, bevel=0.012)
        roll = [(y + out * (lean + 0.035) + u, h - 0.065 + v) for u, v in arc(0, 0, 0.065, 0, 324, 9)]
        extrude(p, BLACK, roll, "x", -0.88, 0.88, bevel=0.015)

    sleigh(0.905, 1, 1.15, 0.12)
    sleigh(-0.905, -1, 0.70, 0.05)
    p.box(GREY, (0, 0.0, 0.36), (1.54, 1.80, 0.20))                        # mattress
    pad(p, WHITE, (0, -0.215, 0.475), (1.63, 1.35, 0.12), c=0.07, e=0.05, crown=0.015)      # duvet over it
    pad(p, WHITE, (0, 0.475, 0.52), (1.65, 0.17, 0.07), c=0.04, e=0.028)                    # its folded-back edge
    for sx in (-1, 1):
        pillow(p, WHITE, (sx * 0.39, 0.735, 0.55), (0.68, 0.34, 0.13), rot=(14, 0, sx * -3))
    pad(p, GREY, (0, -0.56, 0.515), (1.75, 0.46, 0.085), c=0.04, e=0.032, rot=(0, 0, 1.5))  # a throw across the foot
    for sx in (-1, 1):
        pad(p, GREY, (sx * 0.872, -0.56 + sx * 0.022, 0.41), (0.016, 0.44, 0.21), c=0.008, e=0, rot=(0, sx * -3, 1.5))


def bunk_bed(p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.45, sy * 0.955
            pad(p, WOOD, (x, y, 0.855), (0.09, 0.09, 1.71), c=0.018, e=0)
            props_lib.lathe(p, DARK, [(1.70, 0.028), (1.75, 0.055), (1.80, 0.022)], n=6, cx=x, cy=y)
    for z in (0.34, 1.34):
        for sx in (-1, 1):
            p.box(WOOD, (sx * 0.45, 0, z), (0.045, 1.83, 0.14))
        for sy in (-1, 1):                                            # end boards: an arched head and foot on each bunk
            y = sy * 0.955
            arch = [(-0.41, z - 0.07), (0.41, z - 0.07), (0.41, z + 0.29), (0.25, z + 0.355), (0.0, z + 0.385), (-0.25, z + 0.355), (-0.41, z + 0.29)]
            extrude(p, WOOD, arch, "y", y - 0.022, y + 0.022)
        p.box(WOOD, (0, 0, z + 0.045), (0.88, 1.84, 0.03))             # the deck the mattress lies on
        pad(p, LINEN, (0, 0, z + 0.135), (0.87, 1.82, 0.17), c=0.04, e=0.035)
        pad(p, LINEN, (0, 0.68, z + 0.26), (0.58, 0.32, 0.10), c=0.07, e=0.035, rot=(8, 0, 3 if z < 1 else -4))
        p.box(DARK, (0, -0.30, z + 0.232), (0.87, 1.16, 0.045))   # blanket, turned down, hanging over the open side
        p.box(LINEN, (0, 0.31, z + 0.245), (0.876, 0.13, 0.05))
    p.box(DARK, (0.479, -0.36, 1.505), (0.022, 0.58, 0.20), rot=(0, -4, 0))
    y0, y1 = -0.93, 0.12                                            # guard rail along the top bunk, open where the ladder lands
    p.box(WOOD, (0.46, (y0 + y1) / 2, 1.70), (0.035, y1 - y0, 0.075))
    p.box(WOOD, (-0.46, 0, 1.70), (0.035, 1.84, 0.075))
    for x, y in ((0.46, -0.42), (0.46, 0.10), (-0.46, -0.45), (-0.46, 0.45)):
        p.box(WOOD, (x, y, 1.54), (0.028, 0.05, 0.27))
    for y in (0.20, 0.56):                                            # leaning ladder, its rails hooked onto the top side rail
        tube(p, DARK, [(0.645, y, 0.0), (0.49, y, 1.40), (0.482, y, 1.70), (0.462, y, 1.77)], 0.028, n=4)
    for k in range(4):
        z = 0.27 + k * 0.31
        x = 0.645 - 0.155 * z / 1.40
        tube(p, WOOD, [(x, 0.20, z), (x, 0.56, z)], 0.024, n=4)


# ---------------------------------------------------------------- storage

def dresser(p):
    for sx in (-1, 1):
        for y in (-0.205, 0.215):
            props_lib.lathe(p, DARK, [(0.0, 0.028), (0.022, 0.05), (0.044, 0.03)], n=6, cx=sx * 0.555, cy=y)
    pad(p, DARK, (0, 0.012, 0.047), (1.20, 0.522, 0.018), c=0.008, e=0.004)          # bottom board
    for sx in (-1, 1):
        p.box(DARK, (sx * 0.586, 0.012, 0.468), (0.032, 0.52, 0.824))                  # sides
        for y in (-0.24, 0.264):                                                       # reeded corner posts
            pad(p, WOOD, (sx * 0.597, y, 0.468), (0.036, 0.036, 0.80), c=0.012, e=0)
    p.box(DARK, (0, 0.256, 0.468), (1.14, 0.018, 0.824))                               # back
    for z in (0.305, 0.594):
        p.box(DARK, (0, -0.232, z), (1.142, 0.03, 0.012))                              # rails between the drawers
    pad(p, WOOD, (0, 0.0, 0.901), (1.24, 0.568, 0.038), c=0.02, e=0.012)               # thick overhanging top
    p.box(DARK, (0, 0.0, 0.874), (1.21, 0.535, 0.016))
    pivots = {1: 0.165, 2: 0.45, 3: 0.74}
    spans = {1: (0.060, 0.295), 2: (0.315, 0.585), 3: (0.603, 0.860)}
    floors = {1: 0.070, 2: 0.350, 3: 0.632}
    for k, (z0, z1) in spans.items():
        name = f"Drawer{k}"
        zc, h, zf = (z0 + z1) / 2, z1 - z0, floors[k]
        with p.part(name, pivot=(0, -0.25, pivots[k]), kind="slide", axis="y", limit=-0.38):
            extrude(p, DARK, [(-0.566, z0), (0.566, z0), (0.566, z1), (-0.566, z1)], "y", -0.250, -0.268, bevel=0.0)
            extrude(p, WOOD, octagon(0, zc, 1.05, h - 0.07, 0.045), "y", -0.267, -0.279, bevel=0.007)     # one long raised panel
            for sx in (-1, 1):
                knob = arc(0, 0, 0.032, 0, 300, 5)
                extrude(p, DARK, [(sx * 0.30 + u, zc + v) for u, v in knob], "y", -0.278, -0.306)
            p.box(WOOD, (0, -0.031, zf - 0.005), (1.06, 0.448, 0.012))                  # an open box behind the front
            for sx in (-1, 1):
                p.box(WOOD, (sx * 0.536, -0.031, zf + 0.068), (0.016, 0.446, 0.14))
            p.box(WOOD, (0, 0.186, zf + 0.062), (1.058, 0.016, 0.128))
        p.slot(name, (0, -0.03, {1: 0.07, 2: 0.36, 3: 0.64}[k]), (1.02, 0.4, {1: 0.1944, 2: 0.1872, 3: 0.2016}[k]), part=name)
    p.slot("Top", (0, 0, 0.92), (1.1, 0.4, 0.4))


# ---------------------------------------------------------------- office

def caster(p, tip, out):
    """A stem and two small wheels under one tip of the star base; out is the spoke's direction."""
    ux, uy = out
    p.box(BLACK, (tip[0], tip[1], 0.066), (0.03, 0.03, 0.04))
    for side in (-1, 1):
        rings = []
        for off in (0.006, 0.026):
            cx, cy = tip[0] - uy * side * off, tip[1] + ux * side * off
            rings.append([Vector((cx + ux * 0.033 * cos(pi * i / 4), cy + uy * 0.033 * cos(pi * i / 4), 0.033 + 0.033 * sin(pi * i / 4))) for i in range(8)])
        p.loft_rings(RUBBER, rings)


def office_chair(p):
    hub = (0.0, -0.02)
    for k in range(5):                                                # five-star base, a caster under each tip
        a = radians(-90 + 72 * k)
        ux, uy = cos(a), sin(a)
        tip = (hub[0] + ux * 0.30, hub[1] + uy * 0.30)
        tube(p, BLACK, [(hub[0], hub[1], 0.13), (tip[0], tip[1], 0.085)], 0.028, n=4, radii=[0.042, 0.024])
        caster(p, tip, (ux, uy))
    p.cyl(BLACK, (hub[0], hub[1], 0.135), 0.052, 0.075, n=8)
    p.cyl(RUBBER, (hub[0], hub[1], 0.235), 0.040, 0.14, n=8)
    p.cyl(BLACK, (hub[0], hub[1], 0.355), 0.026, 0.12, n=8)
    pad(p, BLACK, (0, 0.0, 0.425), (0.26, 0.24, 0.05), c=0.05, e=0.012)
    seat = [(-0.19, -0.262), (0.19, -0.262), (0.235, -0.20), (0.235, 0.14), (0.19, 0.20), (-0.19, 0.20), (-0.235, 0.14), (-0.235, -0.20)]
    extrude(p, OFFICE, seat, "z", 0.445, 0.53, bevel=0.028)
    tube(p, BLACK, [(0, 0.08, 0.43), (0, 0.235, 0.45), (0, 0.262, 0.57), (0, 0.245, 0.76)], 0.028, n=4)
    # the back: waisted outline, wrapped a little round the sitter and leaning away towards the top
    rows = [(0.605, 0.155, 0.212), (0.665, 0.19, 0.195), (0.80, 0.185, 0.202), (0.99, 0.215, 0.238), (1.05, 0.20, 0.25), (1.072, 0.165, 0.256)]
    rings = []
    for z, w, y in rows:
        front = [(-w, y - 0.038), (-w * 0.5, y - 0.004), (0.0, y + 0.006), (w * 0.5, y - 0.004), (w, y - 0.038)]
        rear = [(w * 1.0, y - 0.008), (w * 0.5, y + 0.022), (0.0, y + 0.03), (-w * 0.5, y + 0.022), (-w * 1.0, y - 0.008)]
        rings.append([Vector((x, yy, z)) for x, yy in front + rear])
    p.loft_rings(OFFICE, rings)
    for sx in (-1, 1):                                                # loop arms with soft pads
        tube(p, BLACK, [(sx * 0.21, 0.05, 0.455), (sx * 0.285, 0.05, 0.47), (sx * 0.30, 0.04, 0.66)], 0.02, n=4)
        pad(p, RUBBER, (sx * 0.30, -0.015, 0.677), (0.068, 0.27, 0.04), c=0.022, e=0.012)


MODELS = {
    "GH_Sofa_Modern_01": sofa_modern,
    "GH_Sofa_Damaged_01": sofa_damaged,
    "GH_Armchair_Retro_01": armchair,
    "GH_RockingChair_01": rocking_chair,
    "GH_Chair_Dining_01": dining_chair,
    "GH_Table_Dining_01": dining_table,
    "GH_Bed_Double_Modern_01": double_bed,
    "GH_Bed_Bunk_01": bunk_bed,
    "GI_Dresser_01": dresser,
    "GO_Chair_Office_01": office_chair,
}


def build(names):
    out = common.REPO / "out"
    common.configure(out=str(out / "fresh_build"), glb=str(out / "fresh"), formats="glb")
    for name in names:
        p = Prop(name)
        MODELS[name](p)
        for bm in p.parts.values():                                  # nothing below the floor: feet end flat
            for v in bm.verts:
                v.co.z = max(v.co.z, 0.0)
        _, coll = p.finish()
        common.export_glb(coll, name)
        for o in list(coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(coll)


if __name__ == "__main__":
    build([a for a in sys.argv[1:] if a in MODELS] or list(MODELS))
