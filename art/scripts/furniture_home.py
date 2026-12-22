"""The home furniture: seats, sofas, tables, beds and soft things. household.py and home_styles.py build these.

Blender axes: x right, y back, z up, the front is -y; metres.
"""

from math import cos, pi, radians, sin

from mathutils import Matrix, Vector

import props_lib
from furniture_shapes import (BLACK, BROWN, RUBBER, DARK, GALV, GREEN, GREY, IRON, LINEN, RUST, STUFFING, WHITE, WOOD, arc, extrude, floor,
                              move_since, octagon, pad, puffy, snapshot, stroke, tube, turn_about)

GREY_WOOD = "wood_grey"
CHARCOAL = "grey_suit"
CREAM = "cream"
BLANKET = "fabric_blue"
RED = "cloth_red"
SEATING = "seating"
TABLES = "tables"

# ---------------------------------------------------------------- seating

def sofa_modern(p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(p, GALV, [(sx * 1.08, sy * 0.40, 0.0), (sx * 0.99, sy * 0.32, 0.19)], 0.03, n=6, radii=[0.018, 0.036])
    pad(p, GREY, (0, 0.0, 0.25), (2.14, 0.86, 0.15), c=0.05, e=0.035)
    for k in (-1, 0, 1):                                              # three fat seat cushions, proud of the frame
        pad(p, WHITE, (k * 0.657, -0.095, 0.415), (0.648, 0.73, 0.18), c=0.07, e=0.055, crown=0.018)
    for sx in (-1, 1):                                                # slim arms that flare outward, rounded on top
        outline = [(sx * 0.985, 0.177), (sx * 1.10, 0.177), (sx * 1.175, 0.60), (sx * 1.165, 0.655), (sx * 1.11, 0.685),
                   (sx * 1.035, 0.665), (sx * 0.993, 0.60)]
        extrude(p, GREY, outline, "y", -0.465, 0.442, bevel=0.022)
    extrude(p, GREY, [(0.27, 0.18), (0.43, 0.18), (0.475, 0.66), (0.36, 0.68)], "x", -1.04, 1.04, bevel=0.025)
    for k in (-1, 0, 1):                                              # back cushions leaning back
        pad(p, GREY, (k * 0.657, 0.29, 0.652), (0.65, 0.175, 0.34), c=0.05, e=0.05, rot=(-12, 0, 0), crown=0.01)
    for sx in (-1, 1):                                                  # scatter cushions, a mirrored pair leaning on the back cushions
        puffy(p, CREAM, (sx * 0.70, 0.135, 0.69), (0.36, 0.13, 0.32), rot=(-14, sx * -10, sx * -6))
    floor(p)


def stuffing(p, x, y, z, s):
    """A lump of filling: two skewed pyramids base to base."""
    a = radians(x * 190)
    base = [Vector((x + s * 0.55 * cos(a + k * 1.257), y + s * 0.45 * sin(a + k * 1.257), z + s * 0.05 * (k % 2))) for k in range(5)]
    top = [Vector((x + s * 0.1 + (q.x - x) * 0.25, y + (q.y - y) * 0.25, z + s * 0.3)) for q in base]
    under = [Vector((x + (q.x - x) * 0.5, y + (q.y - y) * 0.5, z - s * 0.22)) for q in base]
    p.loft_rings(STUFFING, [under, base, top])


def spring(p, x, y, z0, z1, r, lean):
    turns, per = 3, 5
    n = turns * per
    path = [(x + r * cos(2 * pi * k / per) + lean * k / n, y + r * sin(2 * pi * k / per), z0 + (z1 - z0) * k / n) for k in range(n + 1)]
    tube(p, GALV, path, 0.016, n=3)


def rolled_arm(p, colour, sx, x, y0, y1, ztop, r, base=0.12, bevel=0.018):
    """A rolled arm seen end on: a wall with a fat round roll turned outward, extruded front to back."""
    cz = ztop - r
    top = arc(x + 0.035, cz, r, -60, 200, 9)
    outline = [(x - 0.075, base), (x + 0.075, base)] + top + [(x - 0.075, cz - r * 0.7)]
    extrude(p, colour, [(sx * u, v) for u, v in outline], "y", y0, y1, bevel=bevel)


def _wreck_body(p):
    """The sofa itself, built level; sofa_damaged() then drops its right end to the floor."""
    p.box(BROWN, (0, 0.04, 0.28), (1.80, 0.86, 0.18))
    for sx in (-1, 1):
        rolled_arm(p, BROWN, sx, 0.91, -0.43, 0.49, 0.74, 0.13, base=0.193, bevel=0.0)
    extrude(p, BROWN, [(0.30, 0.36), (0.49, 0.36), (0.55, 0.80), (0.50, 0.90), (0.40, 0.93), (0.31, 0.86)], "x", -0.89, 0.89, bevel=0.025)
    for y in (-0.34, 0.40):
        tube(p, DARK, [(-0.90, y, 0.0), (-0.90, y, 0.20)], 0.045, n=4, radii=[0.03, 0.055])
    pad(p, BROWN, (-0.57, -0.11, 0.45), (0.57, 0.68, 0.16), c=0.06, e=0.05, rot=(2, -4, 2), crown=0.012)
    pad(p, BROWN, (0.60, -0.11, 0.425), (0.55, 0.68, 0.13), c=0.06, e=0.045, rot=(-3, 6, -4))
    for x, y, z, lean in ((-0.17, -0.22, 0.66, -0.05), (0.05, -0.06, 0.72, 0.02), (0.22, -0.26, 0.60, 0.07)):
        spring(p, x, y, 0.36, z, 0.085, lean)
    p.box(BLACK, (0.60, -0.13, 0.503), (0.13, 0.50, 0.008), rot=(-3, 6, 28))              # the gash, and what bursts out of it
    for x, y, z, size in ((0.55, -0.24, 0.53, 0.17), (0.64, -0.08, 0.53, 0.21), (0.70, 0.06, 0.51, 0.14)):
        stuffing(p, x, y, z, size)
    for x, lean, roll, z in ((-0.58, -10, -2, 0.71), (0.0, -34, 15, 0.64), (0.58, -16, 14, 0.66)):
        pad(p, BROWN, (x, 0.23 if x else 0.16, z), (0.56, 0.18, 0.40), c=0.06, e=0.055, rot=(lean, roll, 0))
    stuffing(p, -0.55, 0.14, 0.79, 0.15)


def sofa_damaged(p):
    before = snapshot(p)
    _wreck_body(p)
    move_since(p, before, turn_about((-0.90, 0.0, 0.0), "Y", 5.6))
    pad(p, BROWN, (-0.50, -0.575, 0.262), (0.56, 0.14, 0.40), c=0.05, e=0.045, rot=(-22, 9, -6))   # a cushion pulled out, on the floor
    for x, y, size in ((0.34, -0.56, 0.18),):
        stuffing(p, x, y, size * 0.25, size)
    tube(p, DARK, [(0.86, -0.55, 0.035), (1.09, -0.40, 0.04)], 0.04, n=6, radii=[0.025, 0.045])   # the leg that gave way
    floor(p)


def armchair(p):
    for sx in (-1, 1):
        for y, splay in ((-0.33, -0.05), (0.30, 0.07)):
            tube(p, WOOD, [(sx * 0.47, y + splay, 0.0), (sx * 0.43, y, 0.09), (sx * 0.42, y, 0.19)], 0.04, n=6, radii=[0.022, 0.03, 0.055])
    pad(p, GREEN, (0, -0.01, 0.275), (0.96, 0.74, 0.19), c=0.03, e=0.025)
    pad(p, GREEN, (0, -0.075, 0.445), (0.66, 0.66, 0.16), c=0.07, e=0.055, crown=0.022)
    for sx in (-1, 1):
        rolled_arm(p, GREEN, sx, 0.405, -0.405, 0.32, 0.70, 0.13, base=0.20)
        button = [(sx * 0.44 + u, 0.57 + v) for u, v in arc(0, 0, 0.055, 0, 315, 7)]
        extrude(p, RUST, button, "y", -0.408, -0.40, bevel=0.003)
        wing = [(0.33, 0.55), (0.10, 0.66), (0.06, 0.80), (0.09, 0.96), (0.16, 1.09), (0.34, 1.17), (0.40, 0.55)]
        before = snapshot(p)
        extrude(p, GREEN, wing, "x", sx * 0.33, sx * 0.43, bevel=0.028)
        move_since(p, before, turn_about((sx * 0.38, 0, 0.55), "Y", sx * 8))
    before = snapshot(p)
    crest = [(-0.39, 0.34), (0.39, 0.34), (0.39, 1.09), (0.30, 1.19), (0.15, 1.25), (-0.15, 1.25), (-0.30, 1.19), (-0.39, 1.09)]
    extrude(p, GREEN, crest, "y", 0.235, 0.375, bevel=0.035)
    move_since(p, before, turn_about((0, 0.30, 0.45), "X", -5))
    puffy(p, RUST, (0.02, 0.15, 0.68), (0.40, 0.15, 0.32), rot=(-14, 8, 4))
    floor(p)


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
    floor(p)


# ---------------------------------------------------------------- tables and beds

def dining_table(p):
    for k in range(5):                                                # five planks and two cross-grain end caps
        p.box(WOOD, (0, -0.36 + k * 0.18, 0.7425), (1.448, 0.174, 0.045))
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
        p.box(DARK, (sx * 0.638, 0, 0.29), (0.09, 0.065, 0.085))
    p.box(DARK, (0, 0, 0.29), (1.08, 0.055, 0.12))


def pillow(p, colour, centre, size, rot=(0, 0, 0)):
    pad(p, colour, centre, size, c=min(size[0], size[1]) * 0.2, e=size[2] * 0.32, rot=rot, crown=size[2] * 0.22)


def double_bed(p):
    pad(p, BLACK, (0, -0.05, 0.05), (1.56, 1.90, 0.10), c=0.02, e=0)                      # recessed plinth: the platform floats over it
    pad(p, BLACK, (0, -0.02, 0.19), (1.76, 2.14, 0.19), c=0.04, e=0.015)
    pad(p, BLACK, (0, 1.065, 0.66), (1.76, 0.07, 0.98), c=0.02, e=0.012)                  # headboard, five padded channels on it
    for k in range(-2, 3):
        pad(p, CHARCOAL, (k * 0.344, 1.005, 0.725), (0.335, 0.09, 0.82), c=0.035, e=0.025)
    pad(p, WHITE, (0, -0.07, 0.385), (1.60, 2.02, 0.21), c=0.06, e=0.04)                   # mattress in its white sheet
    for sx in (-1, 1):
        pillow(p, WHITE, (sx * 0.40, 0.73, 0.54), (0.66, 0.38, 0.13), rot=(12, 0, sx * -3))
    pad(p, GREY, (0, -0.41, 0.47), (1.66, 1.36, 0.10), c=0.05, e=0.03, crown=0.012)        # grey blanket over the lower two thirds
    pad(p, WHITE, (0, 0.33, 0.505), (1.665, 0.17, 0.06), c=0.03, e=0.022)                  # the sheet turned down over it
    for sx in (-1, 1):
        p.box(GREY, (sx * 0.822, -0.41, 0.385), (0.018, 1.30, 0.17))


def bunk_bed(p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.45, sy * 0.955
            pad(p, DARK, (x, y, 0.855), (0.09, 0.09, 1.71), c=0.018, e=0)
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
        p.box(BLANKET, (0, -0.30, z + 0.232), (0.87, 1.16, 0.045))   # blanket, turned down, hanging over the open side
        p.box(LINEN, (0, 0.31, z + 0.245), (0.876, 0.13, 0.05))
    p.box(BLANKET, (0.479, -0.36, 1.505), (0.022, 0.58, 0.20), rot=(0, -4, 0))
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
    floor(p)


# ---------------------------------------------------------------- more seats

def chair_kitchen(p):
    """A small bow-back kitchen chair, the plain cousin of the Windsor rocker."""
    for sx in (-1, 1):
        for y, out in ((-0.15, -0.045), (0.14, 0.055)):
            tube(p, WOOD, [(sx * 0.195, y + out, 0.0), (sx * 0.15, y, 0.43)], 0.022, n=6, radii=[0.018, 0.028])
        tube(p, WOOD, [(sx * 0.18, -0.175, 0.15), (sx * 0.18, 0.174, 0.15)], 0.013, n=4)
    tube(p, WOOD, [(-0.181, 0.0, 0.15), (0.181, 0.0, 0.15)], 0.013, n=4)
    seat = [(-0.18, -0.22), (0.18, -0.22), (0.22, -0.12), (0.20, 0.12), (0.12, 0.20), (-0.12, 0.20), (-0.20, 0.12), (-0.22, -0.12)]
    extrude(p, WOOD, seat, "z", 0.415, 0.47, bevel=0.016)
    bow = [(-0.17, 0.45), (-0.195, 0.66), (-0.165, 0.81), (-0.09, 0.88), (0.0, 0.90), (0.09, 0.88), (0.165, 0.81), (0.195, 0.66), (0.17, 0.45)]
    tube(p, WOOD, [(x, 0.14 + (z - 0.45) * 0.13, z) for x, z in bow], 0.02, n=6)
    for x, z in ((-0.10, 0.868), (-0.034, 0.897), (0.034, 0.897), (0.10, 0.868)):
        tube(p, WOOD, [(x * 0.8, 0.14, 0.45), (x, 0.14 + (z - 0.45) * 0.13, z)], 0.012, n=4)
    floor(p)


def bench(p):
    """Two weathered planks on splayed A-frame ends with a through stretcher."""
    for sy in (-1, 1):
        pad(p, GREY_WOOD, (0, sy * 0.1005, 0.445), (1.50, 0.195, 0.06), c=0.015, e=0.008)
    for sx in (-1, 1):
        x = sx * 0.56
        p.box(GREY_WOOD, (x, 0, 0.395), (0.10, 0.34, 0.045))
        p.box(GREY_WOOD, (x, 0, 0.19), (0.05, 0.27, 0.05))
        for sy in (-1, 1):
            tube(p, GREY_WOOD, [(x, sy * 0.17, 0.0), (x, sy * 0.09, 0.39)], 0.045, n=4)
    p.box(GREY_WOOD, (0, 0, 0.19), (1.18, 0.05, 0.08))
    for sx in (-1, 1):
        p.box(GREY_WOOD, (sx * 0.603, 0, 0.19), (0.04, 0.08, 0.04))
    floor(p)


def bar_stool(p):
    """A chrome diner stool: weighted foot, one post, a foot ring and a fat red seat."""
    props_lib.lathe(p, GALV, [(0.0, 0.20), (0.025, 0.205), (0.055, 0.07), (0.09, 0.045)], n=12)
    p.cyl(GALV, (0, 0, 0.38), 0.035, 0.62, n=8)
    ring = [(0.155 * cos(2 * pi * k / 12), 0.155 * sin(2 * pi * k / 12), 0.27) for k in range(13)]
    tube(p, GALV, ring, 0.014, n=4)
    for k in range(3):
        a = 2 * pi * k / 3
        tube(p, GALV, [(0.02 * cos(a), 0.02 * sin(a), 0.27), (0.155 * cos(a), 0.155 * sin(a), 0.27)], 0.011, n=4)
    props_lib.lathe(p, GALV, [(0.66, 0.10), (0.685, 0.215), (0.705, 0.215)], n=14)
    props_lib.lathe(p, RED, [(0.70, 0.205), (0.725, 0.22), (0.755, 0.21), (0.775, 0.15), (0.78, 0.05)], n=14)


def sofa_retro(p):
    """A seventies sofa: a high back in upright padded channels, fat round arms, short turned legs."""
    orange = "orange_cat"
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(p, RUST, [(sx * 0.99, sy * 0.38, 0.0), (sx * 0.93, sy * 0.33, 0.17)], 0.035, n=6, radii=[0.022, 0.048])
    pad(p, orange, (0, 0.0, 0.24), (1.90, 0.86, 0.16), c=0.04, e=0.03)
    for sx in (-1, 1):
        pad(p, orange, (sx * 0.43, -0.08, 0.40), (0.85, 0.72, 0.18), c=0.09, e=0.06, crown=0.02)
        rolled_arm(p, orange, sx, 0.93, -0.46, 0.44, 0.68, 0.115, base=0.165)
    for k in range(6):
        x = -0.75 + k * 0.30
        top = 0.99 if k in (0, 5) else 1.04
        extrude(p, orange, [(x - 0.147, 0.30), (x + 0.147, 0.30), (x + 0.147, top - 0.06), (x + 0.085, top), (x - 0.085, top),
                            (x - 0.147, top - 0.06)], "y", 0.25, 0.43, bevel=0.035)
    pad(p, RUST, (0, 0.0, 0.19), (1.93, 0.885, 0.035), c=0.04, e=0)
    for sx in (-1, 1):
        puffy(p, "rust", (sx * 0.62, 0.17, 0.645), (0.38, 0.14, 0.34), rot=(-12, sx * 8, sx * -8))
    floor(p)


# ---------------------------------------------------------------- more tables

def table_coffee(p):
    """A low mid-century table: a rounded-end top, a shelf under it and four splayed tapered legs."""
    pad(p, DARK, (0, 0, 0.42), (1.0, 0.55, 0.04), c=0.16, e=0.008)
    pad(p, DARK, (0, 0, 0.17), (0.80, 0.385, 0.025), c=0.02, e=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(p, DARK, [(sx * 0.43, sy * 0.215, 0.0), (sx * 0.35, sy * 0.155, 0.41)], 0.025, n=6, radii=[0.016, 0.034])
    floor(p)


def table_side(p):
    """A round pedestal table: turned column on three feet."""
    props_lib.lathe(p, DARK, [(0.525, 0.20), (0.545, 0.25)], n=12)
    props_lib.lathe(p, WOOD, [(0.545, 0.25), (0.57, 0.245)], n=12)
    props_lib.lathe(p, WOOD, [(0.10, 0.055), (0.16, 0.075), (0.24, 0.035), (0.36, 0.028), (0.48, 0.05), (0.53, 0.09)], n=8)
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 2
        ux, uy = cos(a), sin(a)
        tube(p, DARK, [(0.03 * ux, 0.03 * uy, 0.15), (0.14 * ux, 0.14 * uy, 0.10), (0.22 * ux, 0.22 * uy, 0.012)], 0.028, n=5,
             radii=[0.032, 0.026, 0.02])
    floor(p)


def workbench(p):
    """A heavy bench: thick top, square legs, a shelf, a tool board with tools and a vice on the front corner."""
    pad(p, WOOD, (0, -0.02, 0.865), (2.0, 0.66, 0.07), c=0.01, e=0.008)
    for sx in (-1, 1):
        for y in (-0.28, 0.25):
            p.box(DARK, (sx * 0.89, y, 0.42), (0.10, 0.10, 0.84))
        p.box(DARK, (sx * 0.89, -0.015, 0.22), (0.07, 0.44, 0.07))
        p.box(DARK, (sx * 0.91, 0.3255, 1.117), (0.08, 0.045, 0.554))
    p.box(DARK, (0, -0.015, 0.27), (1.82, 0.50, 0.035))
    p.box(DARK, (0, 0.31, 1.13), (1.80, 0.025, 0.46))
    p.box(WOOD, (0, 0.29, 1.375), (1.906, 0.12, 0.05))
    p.box(DARK, (0, -0.33, 0.79), (1.70, 0.035, 0.09))
    for x, w, h in ((-0.62, 0.05, 0.30), (-0.45, 0.04, 0.24), (-0.30, 0.035, 0.20)):           # handles with their heads
        p.box(GALV, (x, 0.284, 1.12), (w, 0.03, h))
        p.box(GALV, (x, 0.282, 1.12 + h / 2), (w * 2.6, 0.036, 0.055))
    extrude(p, GALV, [(0.05, 1.02), (0.55, 1.10), (0.55, 1.22), (0.05, 1.24)], "y", 0.272, 0.30, bevel=0.006)     # a saw
    p.box(GALV, (0.59, 0.282, 1.16), (0.09, 0.035, 0.13))
    pad(p, GALV, (0.72, -0.30, 0.935), (0.16, 0.09, 0.08), c=0.015, e=0.01)                     # the vice
    pad(p, GALV, (0.72, -0.365, 0.935), (0.18, 0.04, 0.09), c=0.012, e=0.008)
    tube(p, GALV, [(0.61, -0.405, 0.92), (0.83, -0.405, 0.92)], 0.012, n=5)
    p.cyl(GALV, (0.72, -0.40, 0.92), 0.022, 0.03, n=6, axis="y")


def counter_bar(p):
    """A pub counter: panelled front, a thick overhanging top with a rounded edge, a foot rail on brackets."""
    pad(p, DARK, (0, 0.06, 0.55), (2.60, 0.46, 1.06), c=0.01, e=0.006)
    pad(p, WOOD, (0, -0.05, 1.11), (2.70, 0.75, 0.07), c=0.06, e=0.02)
    pad(p, DARK, (0, -0.04, 1.062), (2.66, 0.70, 0.03), c=0.05, e=0)
    for k in range(-2, 3):
        x = k * 0.505
        extrude(p, WOOD, [(x - 0.19, 0.30), (x + 0.19, 0.30), (x + 0.19, 0.93), (x - 0.19, 0.93)], "y", -0.169, -0.19, bevel=0.012)
    for k in range(6):
        pad(p, DARK, (-1.2625 + k * 0.505, -0.19, 0.55), (0.085, 0.05, 1.02), c=0.015, e=0)
    p.box(DARK, (0, 0.06, 0.04), (2.66, 0.50, 0.08))
    tube(p, WOOD, [(-1.27, -0.36, 0.17), (1.27, -0.36, 0.17)], 0.028, n=8)
    for k in (-2.5, -0.5, 0.5, 2.5):
        p.box(DARK, (k * 0.505, -0.27, 0.165), (0.05, 0.19, 0.04))


# ---------------------------------------------------------------- more beds

def _spindle_end(p, y, width, top, post):
    """A head or foot board: two posts, two rails and a row of spindles."""
    half = width / 2 - post / 2
    for sx in (-1, 1):
        pad(p, WOOD, (sx * half, y, (top + 0.04) / 2), (post, post, top + 0.04), c=post * 0.2, e=0)
        props_lib.lathe(p, WOOD, [(top + 0.04, post * 0.3), (top + 0.07, post * 0.55), (top + 0.10, post * 0.2)], n=6, cx=sx * half, cy=y)
    for z, h in ((0.30, 0.10), (top - 0.03, 0.075)):
        p.box(WOOD, (0, y, z), (2 * half, post * 0.45, h))
    for k in range(1, 6):
        x = -half + 2 * half * k / 6
        p.box(WOOD, (x, y, (0.35 + top - 0.06) / 2), (0.035, 0.03, top - 0.41))


def _made_bed(p, width, y0, y1, deck, blanket, pillow_colour, mattress_colour):
    """Side rails, mattress, pillow and a blanket between a foot board at y0 and a head board at y1."""
    mid, length = (y0 + y1) / 2, y1 - y0
    for sx in (-1, 1):
        p.box(WOOD, (sx * (width / 2 - 0.04), mid, deck), (0.04, length, 0.13))
    p.box(WOOD, (0, mid, deck), (width - 0.08, length, 0.03))
    pad(p, mattress_colour, (0, mid, deck + 0.09), (width - 0.09, length - 0.04, 0.16), c=0.05, e=0.035)
    pillow(p, pillow_colour, (0, y1 - 0.28, deck + 0.21), (width * 0.62, 0.30, 0.11), rot=(9, 0, 4))
    end = y0 + length * 0.62
    pad(p, blanket, (0, (y0 + end) / 2 + 0.03, deck + 0.155), (width - 0.03, end - y0 - 0.06, 0.07), c=0.05, e=0.025, crown=0.015)
    pad(p, mattress_colour, (0, end + 0.03, deck + 0.175), (width - 0.02, 0.13, 0.05), c=0.03, e=0.018)


def bed_single(p):
    _spindle_end(p, -0.955, 0.98, 0.46, 0.085)
    _spindle_end(p, 1.025, 0.98, 0.66, 0.085)
    _made_bed(p, 0.98, -0.94, 1.01, 0.30, "fabric_red", LINEN, LINEN)


def bed_child(p):
    """A child's bed: rounded heart-notched boards, a pink quilt and a guard rail on the open side."""
    for y, top in ((-0.77, 0.45), (0.815, 0.63)):
        board = [(-0.42, 0.0), (-0.30, 0.0), (-0.28, 0.14), (0.28, 0.14), (0.30, 0.0), (0.42, 0.0), (0.42, top - 0.10), (0.34, top),
                 (0.17, top + 0.03), (0.0, top - 0.07), (-0.17, top + 0.03), (-0.34, top), (-0.42, top - 0.10)]
        extrude(p, WOOD, board, "y", y - 0.03, y + 0.03, bevel=0.01)
    _made_bed(p, 0.82, -0.75, 0.80, 0.22, "fabric_pink", LINEN, LINEN)
    p.box(WOOD, (-0.408, 0.16, 0.55), (0.028, 0.66, 0.06))
    for y in (-0.14, 0.16, 0.46):
        p.box(WOOD, (-0.406, y, 0.40), (0.022, 0.05, 0.26))


def cot(p):
    """A crib: four knobbed posts, slatted sides and ends, the mattress held at half height."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.31, sy * 0.61
            pad(p, WOOD, (x, y, 0.33), (0.055, 0.055, 0.66), c=0.012, e=0)
            props_lib.lathe(p, WOOD, [(0.66, 0.018), (0.68, 0.034), (0.70, 0.015)], n=6, cx=x, cy=y)
    for z in (0.23, 0.60):
        for s in (-1, 1):
            p.box(WOOD, (s * 0.31, 0, z), (0.03, 1.22, 0.045))
            p.box(WOOD, (0, s * 0.61, z), (0.62, 0.03, 0.045))
    for k in range(1, 9):
        y = -0.61 + 1.22 * k / 9
        for sx in (-1, 1):
            p.box(WOOD, (sx * 0.31, y, 0.415), (0.018, 0.024, 0.35))
    for k in range(1, 5):
        x = -0.31 + 0.62 * k / 5
        for sy in (-1, 1):
            p.box(WOOD, (x, sy * 0.61, 0.415), (0.024, 0.018, 0.35))
    pad(p, LINEN, (0, 0, 0.30), (0.612, 1.20, 0.12), c=0.04, e=0.03)
    pillow(p, LINEN, (0, 0.40, 0.38), (0.34, 0.22, 0.07), rot=(6, 0, -5))
    pad(p, LINEN, (0, -0.18, 0.37), (0.595, 0.62, 0.05), c=0.04, e=0.018)


def gurney(p):
    """An ambulance trolley: crossed folding legs on castors, a raised backrest, side rails and two straps."""
    for sx in (-1, 1):
        x = sx * 0.27
        tube(p, GALV, [(x, -0.72, 0.12), (x + sx * 0.012, 0.60, 0.62)], 0.022, n=6)
        tube(p, GALV, [(x - sx * 0.012, 0.72, 0.12), (x, -0.60, 0.62)], 0.022, n=6)
        p.box(GALV, (sx * 0.30, 0.0, 0.63), (0.05, 1.86, 0.05))
        rail = [(sx * 0.335, -0.45, 0.63), (sx * 0.34, -0.40, 0.80), (sx * 0.34, 0.20, 0.80), (sx * 0.335, 0.25, 0.63)]
        tube(p, GALV, rail, 0.014, n=5)
        for y in (-0.72, 0.72):
            p.box(IRON, (x, y, 0.10), (0.024, 0.06, 0.07))
            p.cyl(RUBBER, (x, y, 0.055), 0.055, 0.04, n=8, axis="x")
    for y in (-0.72, 0.72):
        tube(p, GALV, [(-0.27, y, 0.12), (0.27, y, 0.12)], 0.018, n=5)
    p.box(GALV, (0, 0.0, 0.65), (0.56, 1.84, 0.012))                              # the steel pan the mattress lies on
    for y in (-0.93, 0.0, 0.93):
        tube(p, GALV, [(-0.30, y, 0.63), (0.30, y, 0.63)], 0.022, n=5)
    pad(p, LINEN, (0, -0.26, 0.71), (0.58, 1.32, 0.11), c=0.07, e=0.035)
    pad(p, LINEN, (0, 0.62, 0.78), (0.58, 0.54, 0.10), c=0.07, e=0.03, rot=(22, 0, 0))
    tube(p, GALV, [(0, 0.55, 0.63), (0, 0.72, 0.77)], 0.018, n=5)
    for y in (-0.62, -0.10):
        p.box(IRON, (0, y, 0.766), (0.60, 0.07, 0.005))


# ---------------------------------------------------------------- soft things and the office board

def toy_box(p):
    """A blue chest with its lid propped open and toys heaped over the rim."""
    blue = "fabric_blue"
    for sy in (-1, 1):
        pad(p, blue, (0, sy * 0.205, 0.21), (0.82, 0.06, 0.36), c=0.015, e=0.008)
    for sx in (-1, 1):
        pad(p, blue, (sx * 0.38, 0, 0.21), (0.06, 0.37, 0.36), c=0.01, e=0.008)
        for sy in (-1, 1):
            p.box(WOOD, (sx * 0.38, sy * 0.19, 0.015), (0.07, 0.07, 0.03))
    p.box(WOOD, (0, 0, 0.05), (0.72, 0.37, 0.03))
    for sy in (-1, 1):
        p.box(WOOD, (0, sy * 0.205, 0.40), (0.82, 0.07, 0.035))
    for sx in (-1, 1):
        p.box(WOOD, (sx * 0.38, 0, 0.40), (0.07, 0.36, 0.035))
    star = [(0.14 * (1 if k % 2 == 0 else 0.45) * cos(pi / 2 + k * pi / 5), 0.22 + 0.14 * (1 if k % 2 == 0 else 0.45) * sin(pi / 2 + k * pi / 5))
            for k in range(10)]
    extrude(p, "paint_yellow", star, "y", -0.234, -0.237)
    p.box(WOOD, (0, 0, 0.27), (0.70, 0.35, 0.05))                                  # what the heap lies on
    props_lib.ball(p, "tractor_green", (-0.17, -0.03, 0.40), 0.13, n=8, rings=3)
    p.box(RED, (0.12, -0.06, 0.37), (0.16, 0.16, 0.16), rot=(18, 25, 30))
    p.box(WOOD, (0.25, 0.04, 0.38), (0.11, 0.11, 0.18), rot=(-10, 14, -20))
    tube(p, RED, [(-0.02, 0.06, 0.28), (0.04, 0.10, 0.54)], 0.025, n=6)
    props_lib.ball(p, RED, (0.045, 0.102, 0.545), 0.042, n=6, rings=3)


def coat_rack(p):
    """A bentwood stand with curled hooks, a coat hanging from one and a hat on top."""
    p.cyl(DARK, (0, 0, 0.90), 0.03, 1.66, n=8)
    for k in range(4):
        a = pi / 4 + k * pi / 2
        ux, uy = cos(a), sin(a)
        tube(p, DARK, [(0.02 * ux, 0.02 * uy, 0.36), (0.22 * ux, 0.22 * uy, 0.18), (0.47 * ux, 0.47 * uy, 0.025)], 0.028, n=5)
        a2 = k * pi / 2
        ux, uy = cos(a2), sin(a2)
        tube(p, DARK, [(0.02 * ux, 0.02 * uy, 1.56), (0.17 * ux, 0.17 * uy, 1.64), (0.21 * ux, 0.21 * uy, 1.74)], 0.018, n=5)
    coat = [(-0.10, 0.80), (0.14, 0.80), (0.12, 1.20), (0.17, 1.52), (0.04, 1.66), (-0.06, 1.66), (-0.19, 1.52), (-0.11, 1.20)]
    extrude(p, GREY, coat, "y", -0.14, -0.022, bevel=0.035)
    for sx in (-1, 1):
        tube(p, GREY, [(sx * 0.11, -0.09, 1.52), (sx * 0.17, -0.10, 1.20), (sx * 0.14, -0.11, 0.95)], 0.042, n=6, radii=[0.045, 0.042, 0.032])
    props_lib.lathe(p, BROWN, [(1.72, 0.17), (1.74, 0.165), (1.745, 0.095), (1.84, 0.08), (1.86, 0.045)], n=10)
    floor(p)


def whiteboard_easel(p):
    """The room's whiteboard: an A-frame easel with a tray of pens and a few scribbles."""
    lean = 0.14
    for sx in (-1, 1):
        tube(p, GALV, [(sx * 0.73, -0.23, 0.0), (sx * 0.73, -0.23 + 1.90 * lean, 1.88)], 0.022, n=6)
        tube(p, GALV, [(sx * 0.73, 0.41, 0.0), (sx * 0.73, -0.23 + 1.72 * lean, 1.70)], 0.02, n=6)
        tube(p, IRON, [(sx * 0.73, -0.129, 0.72), (sx * 0.73, 0.268, 0.72)], 0.01, n=4)
    before = snapshot(p)
    p.box(GALV, (0, 0, 1.34), (1.46, 0.035, 1.00))
    p.box("enamel_white", (0, -0.022, 1.34), (1.36, 0.012, 0.90))
    for x, z, w, tilt in ((-0.35, 1.62, 0.42, 3), (-0.40, 1.50, 0.30, -2), (-0.31, 1.40, 0.46, 2), (0.30, 1.18, 0.30, 38), (0.44, 1.22, 0.24, -52)):
        p.box(IRON, (x, -0.0284 + min(tilt, 0) * 0.00004, z), (w, 0.002, 0.022), rot=(0, tilt, 0))      # drawn on the board
    ring = [(0.33 + 0.16 * cos(2 * pi * k / 10), 1.55 + 0.13 * sin(2 * pi * k / 10)) for k in range(11)]
    for k, (a, b) in enumerate(zip(ring, ring[1:])):
        over = [(a[i] - b[i]) * 0.03 for i in (0, 1)]                # run on past the corner, so no notch shows
        stroke(p, IRON, (a[0] + over[0], a[1] + over[1]), (b[0] - over[0], b[1] - over[1]), -0.0285 - 0.0008 * (k % 2))
    p.box(GALV, (0, -0.055, 0.83), (1.40, 0.09, 0.025))
    for x, w in ((-0.30, 0.13), (-0.12, 0.13), (0.34, 0.16)):
        p.box(IRON, (x, -0.06, 0.857), (w, 0.03, 0.03))
    move_since(p, before, Matrix.Translation((0, -0.23 + 1.34 * lean - 0.018, 0)) @ turn_about((0, 0, 1.34), "X", -8))
    floor(p)


HOUSEHOLD = [(SEATING, "Chair_Kitchen", "GH_Chair_Kitchen_01", chair_kitchen), (SEATING, "Chair_Dining", "GH_Chair_Dining_01", dining_chair),
             (SEATING, "RockingChair", "GH_RockingChair_01", rocking_chair), (SEATING, "Bench", "GH_Bench_01", bench),
             (SEATING, "BarStool", "GH_BarStool_01", bar_stool), (TABLES, "Table_Dining", "GH_Table_Dining_01", dining_table),
             (TABLES, "Table_Coffee", "GH_Table_Coffee_01", table_coffee), (TABLES, "Table_Side", "GH_Table_Side_01", table_side),
             (TABLES, "Workbench", "GH_Workbench_01", workbench), (TABLES, "Counter_Bar", "GH_Counter_Bar_01", counter_bar),
             ("beds", "Bed_Single", "GH_Bed_Single_01", bed_single), ("beds", "Bed_Bunk", "GH_Bed_Bunk_01", bunk_bed),
             ("beds", "Bed_Child", "GH_Bed_Child_01", bed_child), ("beds", "Cot", "GH_Cot_01", cot), ("beds", "Gurney", "GH_Gurney_01", gurney),
             ("soft", "ToyBox", "GH_ToyBox_01", toy_box), ("soft", "CoatRack", "GH_CoatRack_01", coat_rack),
             ("office", "Whiteboard", "GH_Whiteboard_01", whiteboard_easel)]
