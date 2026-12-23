"""Wall and display pieces of the diner: back counter, pass window, pie cases, menu boards, host stand, clock.

Fronts face -Y, origin mid-base; the wall pieces (menu board, clock) have the mount's middle at the origin with their back at y = 0.
Brief: docs/assets/briefs/roadside.md (D). Each function's docstring lists its paint sections.

Parts
  back counter: kick, floor, ends, back, divider, steel top and upstand; two doors on knuckles over a shelf of plates; two drawers on rails
  pass window: wainscot and wall round a steel-lined opening, sills both sides, two dome lamps on arms, order wheel on a stem,
  shutter in guides under its box
  pie cases: chrome base and frames, single panes, shelves of pies and cakes, a glazed door on knuckles
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: F401  before mathutils
from mathutils import Vector

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

CHROME, DARK, BLACK, GLASS = "metal_galv", "metal_dark", "black", "clear_glass"
TRIM, CHINA, CREAM = "office_grey", "porcelain", "enamel_cream"
RED, WHITE, CRUST = "label_red", "label_white", "crust"
WOOD, WOOD_DARK = "wood_light", "wood_dark"


# ===== Back counter ===============================================================================================
def _pull(p, a, b):
    """A straight bar pull from a to b (both on the front face), on two short posts."""
    out = Vector((0, -0.03, 0))
    a, b = Vector(a), Vector(b)
    along = (b - a).normalized() * 0.02
    lib.rod(p, BLACK, a + out - along, b + out + along, 0.01, n=6)
    for end in (a, b):
        lib.rod(p, BLACK, end, end + out, 0.008, n=6)


def _back_door(p, role, pivot_x, far_x, limit):
    """A steel door hinged at pivot_x reaching to far_x, on two knuckles, with a bar handle."""
    y = -0.3125
    pivot = (pivot_x, y, 0.5)
    kit.knuckles(p, DARK, "z", pivot, (0.2, 0.8), 0.0125, (0, 1, 0), 0.016, length=0.03)
    with p.part(role, pivot=pivot, axis="z", limit=limit):
        kit.barrel(p, DARK, "z", pivot, 0.1996, 0.8004, 0.0125)
        kit.block(p, CHROME, (min(pivot_x, far_x), -0.325, 0.125), (max(pivot_x, far_x), -0.3, 0.866), r=0.008)
        x = far_x + (0.05 if pivot_x > far_x else -0.05)
        _pull(p, (x, -0.323, 0.57), (x, -0.323, 0.73))


def _drawer(p, role, z0, z1, load):
    """A drawer in the middle bay: front, box and handle riding on two rails; `load(p, floor_z)` fills it."""
    floor = z0 + 0.035
    for x0, x1 in ((-0.302, -0.27), (0.27, 0.302)):
        lib.block(p, DARK, (x0, -0.29, floor - 0.022), (x1, 0.301, floor - 0.012))
    with p.part(role, pivot=(0, -0.31, (z0 + z1) / 2), kind="slide", axis="y", limit=-0.38):
        kit.block(p, CHROME, (-0.308, -0.325, z0), (0.308, -0.3, z1), r=0.008)
        lib.block(p, TRIM, (-0.286, -0.302, floor - 0.012), (0.286, 0.25, floor))
        for x0, x1 in ((-0.286, -0.274), (0.274, 0.286)):
            lib.block(p, TRIM, (x0, -0.302, floor - 0.001), (x1, 0.25, floor + 0.075))
        lib.block(p, TRIM, (-0.275, 0.236, floor - 0.001), (0.275, 0.249, floor + 0.075))
        _pull(p, (-0.08, -0.323, z1 - 0.065), (0.08, -0.323, z1 - 0.065))
        load(p, floor)


def _cutlery(p, z):
    for k in range(7):
        x = -0.21 + 0.07 * k
        lib.block(p, CHROME, (x - 0.006, -0.24, z - 0.001), (x + 0.006, -0.02, z + 0.009))
        lib.block(p, CHROME, (x - 0.018, -0.022, z - 0.001), (x + 0.018, 0.05, z + 0.012))


def _napkins(p, z):
    for x, count in ((-0.17, 5), (0.0, 3), (0.17, 4)):
        for i in range(count):
            lib.block(p, WHITE if i % 2 else CREAM, (x - 0.075, -0.2, z + 0.03 * i - 0.001), (x + 0.075, 0.06, z + 0.03 * (i + 1)))


def back_counter():
    """A steel back bar: two doors over a shelf of plates, two drawers, an upstand.

    Paint sections (swatch -> name):
    metal_galv -> Top and fronts
    office_grey -> Cabinet and drawers
    hair_grey -> Kick plate
    metal_dark -> Rails and hinges
    black -> Handles
    porcelain -> Plates and cups
    label_white -> Pale napkins
    enamel_cream -> Napkins
    """
    p = kit.prop("RS_BackCounter_01")
    kit.block(p, "hair_grey", (-0.875, -0.27, 0.0), (0.875, 0.3, 0.096), r=0.012, axis="z")
    kit.block(p, TRIM, (-0.9, -0.3, 0.095), (0.9, 0.325, 0.12), r=0.004, bev=0.003)
    for x0, x1 in ((-0.9, -0.875), (0.875, 0.9), (-0.321, -0.3), (0.3, 0.321)):
        lib.block(p, TRIM, (x0, -0.299, 0.119), (x1, 0.31, 0.872))
    lib.block(p, TRIM, (-0.876, 0.3, 0.119), (0.876, 0.325, 0.872))
    road.rounded_slab(p, CHROME, kit.rrect(-0.9, 0.9, -0.33, 0.325, 0.02, seg=2), "z", 0.87, 0.92, 0.014)
    kit.block(p, CHROME, (-0.9, 0.292, 0.918), (0.9, 0.325, 1.03), r=0.012, axis="x")
    _back_door(p, "Door_1", -0.887, -0.312, -100)
    _back_door(p, "Door_2", 0.887, 0.312, 100)
    for x0, x1 in ((-0.876, -0.32), (0.32, 0.876)):
        lib.block(p, TRIM, (x0, -0.24, 0.48), (x1, 0.301, 0.5))
    for x, z, count in ((-0.72, 0.499, 3), (-0.48, 0.499, 2), (-0.6, 0.119, 3), (0.6, 0.119, 4)):
        for i in range(count):
            lib.lathe(p, CHINA, [(z + 0.018 * i - 0.001, 0.07), (z + 0.018 * i + 0.014, 0.11), (z + 0.018 * i + 0.019, 0.1)],
                      centre=(x, 0.0), n=8)
    for x in (0.48, 0.6, 0.72):
        lib.lathe(p, CHINA, [(0.499, 0.028), (0.58, 0.042), (0.583, 0.035), (0.57, 0.032)], centre=(x, -0.05), n=8)
    _drawer(p, "Drawer_1", 0.63, 0.864, _cutlery)
    _drawer(p, "Drawer_2", 0.13, 0.62, _napkins)
    return p


# ===== Pass window ================================================================================================
def _lamp(p, x):
    """A dome heat lamp on an arm from the wall, over the sill."""
    lib.sweep(p, CHROME, [(x, -0.07, 1.87), (x, -0.2, 1.88), (x, -0.2, 1.735)], 0.016, n=6)
    kit.disc(p, DARK, (x, -0.078, 1.87), 0.04, 0.012, n=10)
    lib.lathe(p, CHROME, [(1.7, 0.035), (1.722, 0.04), (1.74, 0.018)], centre=(x, -0.2), n=12)
    lib.lathe(p, RED, [(1.6, 0.113), (1.622, 0.115), (1.678, 0.092), (1.713, 0.03), (1.702, 0.022), (1.668, 0.078),
                       (1.6, 0.1)], centre=(x, -0.2), n=14, wrap=True)
    lib.lathe(p, "glow_amber", [(1.62, 0.02), (1.64, 0.038), (1.67, 0.034), (1.702, 0.018)], centre=(x, -0.2), n=10)


def _order_wheel(p):
    """The wheel of order slips on a stem under the head of the opening."""
    y = -0.075
    lib.rod(p, DARK, (0, y, 1.66), (0, y, 1.585), 0.012)
    with p.part("Wheel", pivot=(0, y, 1.586), kind="spin", axis="z", limit=360):
        lib.lathe(p, CHROME, [(1.55, 0.02), (1.56, 0.03), (1.5852, 0.02)], centre=(0, y), n=10)
        ring = [(0.16 * cos(tau * k / 16), y + 0.16 * sin(tau * k / 16), 1.56) for k in range(16)]
        lib.sweep(p, CHROME, ring, 0.011, n=5, closed=True)
        for k in range(4):
            a = tau * k / 4
            lib.rod(p, CHROME, (0, y, 1.562), (0.16 * cos(a), y + 0.16 * sin(a), 1.56), 0.006, n=4)
        for k in range(6):
            a = tau * (k + 0.25) / 6
            out, along = (cos(a), sin(a)), (-sin(a), cos(a))
            cx, cy = 0.165 * out[0], y + 0.165 * out[1]
            road.card(p, WHITE, road.rect(-0.036, 1.43, 0.036, 1.556),
                      [(DARK, road.rect(-0.024, v, 0.024 - 0.008 * (i + k) % 3, v + 0.008)) for i, v in
                       enumerate((1.455, 1.478, 1.501))],
                      lambda u, v, c=(cx, cy), t=along, n=out: (c[0] + t[0] * u + n[0] * 0.004, c[1] + t[1] * u + n[1] * 0.004, v),
                      (out[0], out[1], 0), (-out[0] * 0.004, -out[1] * 0.004, 0))
            kit.block(p, DARK, (cx - 0.012, cy - 0.012, 1.546), (cx + 0.012, cy + 0.012, 1.566), r=0.004, axis="z")


def _shutter(p):
    """Roll shutter box above the kitchen side, guides down the jambs, and the curtain that slides down."""
    for x0, x1 in ((-0.966, -0.944), (0.944, 0.966)):
        kit.block(p, TRIM, (x0, 0.072, 1.69), (x1, 0.17, 2.345), r=0.004, bev=0.003)
    kit.block(p, TRIM, (-0.945, 0.158, 1.69), (0.945, 0.17, 2.345), r=0.003, bev=0.002)
    kit.block(p, TRIM, (-0.945, 0.074, 2.325), (0.945, 0.159, 2.344), r=0.003, bev=0.002)
    kit.block(p, TRIM, (-0.945, 0.074, 1.691), (0.945, 0.1, 1.71), r=0.003, bev=0.002)
    kit.block(p, TRIM, (-0.945, 0.121, 1.691), (0.945, 0.159, 1.71), r=0.003, bev=0.002)
    for side in (-1, 1):
        for y0, y1, x, far in ((0.088, 0.1, 0.902, 0.934), (0.121, 0.133, 0.902, 0.934), (0.072, 0.133, 0.925, 0.945)):
            a, b = sorted((side * x, side * far))
            kit.block(p, TRIM, (a, y0, 1.049), (b, y1, 1.695), r=0.003, bev=0.002)
    with p.part("Shutter", pivot=(0, 0.11, 1.66), kind="slide", axis="z", limit=-0.608):
        stripes = [(TRIM, road.rect(-0.915, v, 0.915, v + 0.014)) for v in (1.73 + 0.07 * k for k in range(8))]
        road.card(p, CHROME, road.rect(-0.9251, 1.69, 0.9251, 2.3), stripes, road.face_front(0.104), road.FRONT, (0, 0.012, 0))
        kit.block(p, DARK, (-0.9251, 0.1015, 1.66), (0.9251, 0.119, 1.691), r=0.004, bev=0.003)


def pass_window():
    """A wall panel with a pass-through to the kitchen: steel sills, heat lamps, an order wheel and a roll shutter.

    Paint sections (swatch -> name):
    enamel_cream -> Wall
    trailer_teal -> Lower wall
    metal_galv -> Steelwork
    office_grey -> Shutter box
    metal_dark -> Fittings
    label_red -> Lamp shades
    glow_amber -> Lamp bulbs
    label_white -> Order slips
    """
    p = kit.prop("RS_PassWindow_01")
    kit.block(p, "trailer_teal", (-1.2, -0.075, 0.0), (1.2, 0.075, 0.96), r=0.008)
    kit.block(p, CHROME, (-1.2, -0.09, 0.955), (1.2, 0.09, 1.021), r=0.01, axis="x")
    for x0, x1 in ((-1.2, -0.929), (0.929, 1.2)):
        lib.block(p, CREAM, (x0, -0.075, 1.02), (x1, 0.075, 1.68))
    lib.block(p, CREAM, (-1.2, -0.075, 1.679), (1.2, 0.075, 2.7))
    outer = kit.rrect(-0.93, 0.93, 1.02, 1.68, 0.02, seg=1)
    hole = kit.rrect(-0.9, 0.9, 1.049, 1.65, 0.006, seg=1)
    kit.frame(p, CHROME, outer, hole, "y", -0.087, 0.086, bev=0.008)
    for y0, y1 in ((-0.225, -0.07), (0.07, 0.225)):
        road.rounded_slab(p, CHROME, kit.rrect(-0.96, 0.96, y0, y1, 0.025, seg=2), "z", 1.012, 1.05, 0.012)
    for x in (-0.75, 0.0, 0.75):
        for y in (-0.19, 0.19):
            lib.sweep(p, DARK, [(x, y * 0.38, 0.86), (x, y, 1.018)], 0.014, n=4)
    for x in (-0.52, 0.52):
        _lamp(p, x)
    _order_wheel(p)
    _shutter(p)
    p.emit("light", "Heat_Lamps", (0, -0.2, 1.6), color="#ffb860", energy=2)
    return p


# ===== Pies and cakes =============================================================================================
def _plate(p, x, y, z, r):
    """A tin with a sloping wall on a shelf at height z; returns the top of the crust."""
    lib.lathe(p, "fabric_grey", [(z - 0.001, r * 0.72), (z + 0.02, r * 0.98), (z + 0.022, r)], centre=(x, y), n=8)
    return z + 0.02


def _pie(p, x, y, z, r, filling, sides=12):
    """A pie with a crimped crust, a heap of filling and two strips of lattice each way."""
    top = _plate(p, x, y, z, r)
    lib.tube(p, CRUST, "z", [(top - 0.002, r * 0.99, r * 0.99, x, y), (top + 0.016, r * 0.97, r * 0.97, x, y)], n=sides, flute=0.91)
    lib.lathe(p, filling, [(top + 0.014, r * 0.84), (top + 0.028, r * 0.68), (top + 0.035, r * 0.3)], centre=(x, y), n=sides - 4)
    for offset in (-0.3, 0.3):
        half = r * 0.84 * (1 - offset * offset) ** 0.5
        for turn in (0, 1):
            points = []
            for side, lift in ((-1, 0.017), (0, 0.037), (1, 0.017)):
                u, v = (side * half, offset * r) if turn == 0 else (offset * r, side * half)
                points.append((x + u, y + v, top + lift + 0.0012 * turn))
            lib.sweep(p, "dough", points, 0.0055, n=4)


def _cake(p, x, y, z, r, sponge, icing):
    """A layer cake on a stand with a slice gone, the gap turned to the front."""
    lib.lathe(p, CHINA, [(z - 0.001, r * 0.5), (z + 0.006, r * 0.45), (z + 0.014, r * 0.15), (z + 0.022, r * 1.08),
                         (z + 0.028, r * 1.1)], centre=(x, y), n=8)
    base = z + 0.027
    for colour, low, high, radius in ((sponge, 0.0, 0.028, r * 0.95), (CREAM, 0.027, 0.036, r * 0.97),
                                      (sponge, 0.035, 0.062, r * 0.95), (icing, 0.061, 0.078, r)):
        arc = [(x + radius * cos(-0.25 * pi + 1.7 * pi * k / 6), y + radius * sin(-0.25 * pi + 1.7 * pi * k / 6)) for k in range(7)]
        lib.prism(p, colour, [(x, y)] + arc, base + low, base + high)
    for k in range(4):
        a = 0.05 * pi + 0.4 * pi * k
        lib.lathe(p, RED, [(base + 0.076, 0.012), (base + 0.096, 0.004)],
                  centre=(x + 0.66 * r * cos(a), y + 0.66 * r * sin(a)), n=5)


def _case_shell(p):
    """Base, end frames, one pane to each face, roof card, and the frame round the rear door."""
    road.rounded_slab(p, CHROME, kit.rrect(-0.3, 0.3, -0.21, 0.215, 0.035, seg=2), "z", 0.0, 0.055, 0.012)
    profile = [(-0.19, 0.05), (-0.19, 0.27), (-0.178, 0.37), (-0.14, 0.46), (-0.08, 0.53), (0.0, 0.572), (0.07, 0.585)]
    for x in (-0.288, 0.288):
        lib.sweep(p, TRIM, [(x, y, z) for y, z in profile] + [(x, 0.178, 0.585), (x, 0.178, 0.05)], 0.016, n=4)
        kit.pane(p, "x", x, profile + [(0.178, 0.585), (0.178, 0.05)], outward=1 if x > 0 else -1)
    for (y0, z0), (y1, z1) in zip(profile, profile[1:]):
        kit.facet(p, GLASS, [(-0.288, y0, z0), (0.288, y0, z0), (0.288, y1, z1), (-0.288, y1, z1)], (0, -1, 0.5))
    for y, z in ((0.07, 0.585), (0.176, 0.585)):
        lib.rod(p, TRIM, (-0.29, y, z), (0.29, y, z), 0.011)
    road.card(p, TRIM, road.rect(-0.29, 0.07, 0.29, 0.176), [], lambda u, v: (u, v, 0.592), (0, 0, 1), (0, 0, -0.012))
    lib.block(p, TRIM, (-0.296, 0.17, 0.5705), (0.296, 0.208, 0.596))
    lib.block(p, TRIM, (-0.296, 0.17, 0.05), (0.296, 0.208, 0.0695))
    for x0, x1 in ((-0.296, -0.268), (0.264, 0.296)):
        lib.block(p, TRIM, (x0, 0.165, 0.06), (x1, 0.1878, 0.575))


def _shelf(p, z, front):
    """A wire shelf across the case at height z, from y = front to the back."""
    for y in (front, 0.155):
        lib.rod(p, "hair_grey", (-0.29, y, z - 0.0033), (0.29, y, z - 0.0033), 0.0045, n=4)
    for x in (-0.25, -0.135, 0.135, 0.25):
        lib.rod(p, "hair_grey", (x, front, z - 0.0033), (x, 0.155, z - 0.0033), 0.0045, n=4)


def pie_case():
    """A countertop case with a curved glass front, three shelves of pies and cakes.

    Paint sections (swatch -> name):
    metal_galv -> Base
    office_grey -> Case frame
    clear_glass -> Glass
    hair_grey -> Shelves
    fabric_grey -> Pie tins
    crust -> Pie crusts
    dough -> Lattice tops
    berry_red -> Bottom pie filling
    food_orange -> Middle pie filling
    grape_purple -> Top left filling
    meat_red -> Top right filling
    porcelain -> Cake stands
    fabric_brown -> Lower cake sponge
    dark_brown -> Lower cake icing
    siding_yellow -> Upper cake sponge
    fabric_pink -> Upper cake icing
    enamel_cream -> Cake cream
    label_red -> Cake cherries
    siding_grey -> Door frame
    fur_grey -> Hinges
    black -> Door knob
    """
    p = kit.prop("RS_PieCase_01")
    _case_shell(p)
    _shelf(p, 0.235, -0.175)
    _shelf(p, 0.41, -0.11)
    _pie(p, -0.14, -0.04, 0.055, 0.12, "berry_red")
    _cake(p, 0.135, -0.025, 0.055, 0.105, "fabric_brown", "dark_brown")
    _cake(p, -0.14, -0.035, 0.235, 0.095, "siding_yellow", "fabric_pink")
    _pie(p, 0.135, -0.03, 0.235, 0.118, "food_orange")
    _pie(p, -0.135, 0.03, 0.41, 0.11, "grape_purple")
    _pie(p, 0.135, 0.03, 0.41, 0.11, "meat_red")
    pivot = (-0.262, 0.198, 0.32)
    kit.knuckles(p, "fur_grey", "z", pivot, (0.14, 0.5), 0.009, (0, -1, 0), 0.022, length=0.025)
    with p.part("Door", pivot=pivot, axis="z", limit=110):
        kit.barrel(p, "fur_grey", "z", pivot, 0.1396, 0.5004, 0.009)
        outer = kit.rrect(-0.262, 0.268, 0.0735, 0.567, 0.012, seg=1)
        hole = kit.rrect(-0.237, 0.243, 0.098, 0.542, 0.02, seg=1)
        kit.frame(p, "siding_grey", outer, hole, "y", 0.206, 0.19, bev=0.003)
        kit.pane(p, "y", 0.198, kit.rrect(-0.243, 0.249, 0.092, 0.548, 0.02, seg=1), outward=1)
        kit.disc(p, BLACK, (0.232, 0.212, 0.32), 0.012, 0.014, n=10)
    p.emit("light", "Shelves", (0, 0, 0.55), color="#fff4d6", energy=1)
    return p


def _octagon(apothem):
    """An octagon with flat faces to the front, back and sides."""
    r = apothem / cos(pi / 8)
    return [(r * cos(pi / 8 + pi * k / 4), r * sin(pi / 8 + pi * k / 4)) for k in range(8)]


def _prism(p, colour, apothem, z0, z1, bev=0.01):
    kit.slab(p, colour, _octagon(apothem), "z", z0, z1, bev)


def _tall_drum(p):
    """Base cabinet, deck, posts, panes and the lit top of the revolving case; the front face is left to the door."""
    _prism(p, BLACK, 0.29, 0.0, 0.07)
    _prism(p, CHROME, 0.325, 0.065, 0.42, 0.02)
    _prism(p, RED, 0.328, 0.2, 0.27, 0.004)
    _prism(p, TRIM, 0.34, 0.415, 0.475, 0.012)
    corners = _octagon(0.318)
    for x, y in corners:
        lib.rod(p, CHROME, (x, y, 0.47), (x, y, 1.6), 0.012, n=6)
    for k in range(8):
        a, b = corners[k], corners[(k + 1) % 8]
        if (a[1] + b[1]) / 2 > -0.3:
            out = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
            kit.facet(p, GLASS, [(*a, 0.47), (*b, 0.47), (*b, 1.59), (*a, 1.59)], out)
    _prism(p, TRIM, 0.34, 1.58, 1.62, 0.008)
    _prism(p, "glow_white", 0.325, 1.615, 1.69, 0.006)
    _prism(p, CHROME, 0.34, 1.685, 1.75, 0.025)


def pie_case_tall():
    """A tall revolving case: an octagon of glass, a lit top, four shelves that turn and a door.

    Paint sections (swatch -> name):
    black -> Plinth and knob
    metal_galv -> Case and posts
    label_red -> Base band
    office_grey -> Decks and shelves
    clear_glass -> Glass
    glow_white -> Lit sign
    metal_dark -> Center post
    fabric_grey -> Pie tins
    crust -> Pie crusts
    dough -> Lattice tops
    berry_red -> Berry filling
    food_orange -> Peach filling
    grape_purple -> Grape filling
    porcelain -> Cake stands
    fabric_brown -> Chocolate sponge
    dark_brown -> Chocolate icing
    siding_yellow -> Sponge
    fabric_pink -> Pink icing
    enamel_cream -> Cake cream
    """
    p = kit.prop("RS_PieCase_02")
    _tall_drum(p)
    with p.part("Shelves", pivot=(0, 0, 0.475), kind="spin", axis="z", limit=360):
        lib.lathe(p, DARK, [(0.4753, 0.05), (0.49, 0.045), (0.495, 0.016), (1.565, 0.016), (1.57, 0.045), (1.5797, 0.05)], n=10)
        fillings = ("berry_red", "food_orange", "grape_purple")
        for k, z in enumerate((0.56, 0.82, 1.08, 1.34)):
            lib.lathe(p, TRIM, [(z - 0.016, 0.262), (z - 0.004, 0.286), (z, 0.28)], n=12)
            for j in range(3):
                a = 0.9 * k + 0.3 + tau * j / 3
                x, y = 0.151 * cos(a), 0.151 * sin(a)
                if j == 0 and k % 2:
                    icing = ("dark_brown", "fabric_brown") if k == 1 else ("fabric_pink", "siding_yellow")
                    _cake(p, x, y, z, 0.11, icing[1], icing[0])
                else:
                    _pie(p, x, y, z, 0.128, fillings[(j + k) % 3], sides=8)
    y = -0.318
    pivot = (-0.111, y, 1.0)
    kit.knuckles(p, CHROME, "z", pivot, (0.6, 1.45), 0.008, (-1, 0, 0), 0.022, length=0.03)
    with p.part("Door", pivot=pivot, axis="z", limit=-105):
        kit.barrel(p, CHROME, "z", pivot, 0.5996, 1.4504, 0.008)
        kit.frame(p, CHROME, kit.rrect(-0.111, 0.119, 0.478, 1.576, 0.008, seg=1),
                  kit.rrect(-0.091, 0.099, 0.5, 1.554, 0.012, seg=1), "y", y - 0.008, y + 0.008, bev=0.003)
        kit.pane(p, "y", y, kit.rrect(-0.096, 0.104, 0.495, 1.559, 0.012, seg=1), outward=-1)
        kit.disc(p, BLACK, (0.109, y - 0.012, 1.0), 0.011, 0.014, n=8)
    p.emit("light", "Case_Light", (0, 0, 1.55), color="#fff4d6", energy=2)
    return p


# ===== Menu boards ================================================================================================
def _burger(u, v):
    """Flat food picture: a burger whose lower left is (u, v), 0.14 wide."""
    return [(CRUST, road.rect(u, v, u + 0.14, v + 0.018)), ("brown_coat", road.rect(u - 0.004, v + 0.02, u + 0.144, v + 0.038)),
            ("lettuce_heart", road.rect(u - 0.008, v + 0.04, u + 0.148, v + 0.05)),
            (CRUST, [(u, v + 0.052), (u + 0.14, v + 0.052), (u + 0.12, v + 0.085), (u + 0.07, v + 0.095), (u + 0.02, v + 0.085)])]


def _coffee(u, v):
    """A cup of coffee on a saucer."""
    return [("dark_brown", road.rect(u + 0.02, v + 0.07, u + 0.11, v + 0.08)),
            (RED, [(u + 0.03, v + 0.012), (u + 0.1, v + 0.012), (u + 0.112, v + 0.068), (u + 0.018, v + 0.068)]),
            (RED, road.rect(u + 0.112, v + 0.03, u + 0.135, v + 0.052)), (DARK, road.rect(u, v, u + 0.14, v + 0.01)),
            (TRIM, road.rect(u + 0.045, v + 0.088, u + 0.055, v + 0.115)),
            (TRIM, road.rect(u + 0.075, v + 0.092, u + 0.085, v + 0.12))]


def _shake(u, v):
    """A milkshake with cream, cherry and straw."""
    return [("fabric_pink", [(u + 0.05, v), (u + 0.09, v), (u + 0.11, v + 0.075), (u + 0.03, v + 0.075)]),
            (CREAM, road.circle(u + 0.07, v + 0.08, 0.035, 8)), ("berry_red", road.circle(u + 0.07, v + 0.117, 0.012, 8)),
            (DARK, [(u + 0.092, v + 0.09), (u + 0.104, v + 0.087), (u + 0.128, v + 0.135), (u + 0.116, v + 0.14)])]


def _rows(u0, u1, v, prices):
    """Menu rows from height v downwards: a gray line for the name and a price in big figures."""
    marks = []
    for i, price in enumerate(prices):
        base = v - 0.11 * i
        width = road.bold_width(price, 0.072)
        marks.append((TRIM, road.rect(u0, base + 0.022, u1 - width - 0.03 - 0.035 * (i % 2), base + 0.048)))
        marks += road.bold_marks(DARK, price, u1 - width, base, 0.072)
    return marks


def menu_board():
    """A wall menu board between two rails: three panels of food pictures, gray lines and prices.

    Paint sections (swatch -> name):
    wood_dark -> Frame
    metal_galv -> Rails
    enamel_white -> Panels
    cloth_red -> Panel headers
    metal_dark -> Prices
    office_grey -> Item lines
    crust -> Buns
    brown_coat -> Patty
    dark_brown -> Coffee
    lettuce_heart -> Lettuce
    label_red -> Cup
    berry_red -> Cherry
    fabric_pink -> Shake
    enamel_cream -> Whipped cream
    """
    p = kit.prop("RS_MenuBoard_01")
    kit.block(p, WOOD_DARK, (-0.89, -0.03, -0.365), (0.89, 0.0, 0.365), r=0.015)
    for z in (-0.355, 0.355):
        lib.rod(p, CHROME, (-0.9, -0.042, z), (0.9, -0.042, z), 0.018)
    foods = (_burger, _coffee, _shake)
    prices = (("3.25", "4.50", "2.95"), ("1.10", "1.45", "0.95"), ("2.75", "3.15", "2.50"))
    for k, x in enumerate((-0.58, 0.0, 0.58)):
        u0, u1 = x - 0.27, x + 0.27
        marks = [("cloth_red", road.rect(u0 + 0.02, 0.265, u1 - 0.02, 0.31))]
        marks += foods[k](x - 0.07, 0.09)
        marks += _rows(u0 + 0.03, u1 - 0.03, -0.01, prices[k])
        road.card(p, "enamel_white", road.rect(u0, -0.32, u1, 0.33), marks, road.face_front(-0.038), road.FRONT, (0, 0.012, 0))
    return p


def _ribbon(points, width):
    """A flat stroke of `width` along a line of (u, v) points."""
    sides = ([], [])
    for i, (u, v) in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        length = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        nu, nv = (a[1] - b[1]) / length * width / 2, (b[0] - a[0]) / length * width / 2
        sides[0].append((u + nu, v + nv))
        sides[1].append((u - nu, v - nv))
    return sides[0] + sides[1][::-1]


def _soup(u, v):
    """A chalk drawing of a bowl of soup on a plate, its rim at height v: rim ellipse, spoon and curling steam."""
    def ellipse(cv, ru, rv, start=0.0, stop=tau, n=20):
        return [(u + ru * cos(start + (stop - start) * k / n), cv + rv * sin(start + (stop - start) * k / n)) for k in range(n)]

    bowl = ellipse(v, 0.17, 0.155, pi, tau, 14) + [(u + 0.17, v)]
    marks = [(WHITE, ellipse(v - 0.162, 0.2, 0.026)), (WHITE, bowl), (WHITE, ellipse(v, 0.182, 0.052)),
             (BLACK, ellipse(v + 0.002, 0.158, 0.036)), ("paint_yellow", ellipse(v - 0.006, 0.135, 0.024)),
             ("fabric_pink", road.rect(u - 0.09, v - 0.09, u + 0.09, v - 0.068))]
    marks.append((WHITE, _ribbon([(u + 0.04, v), (u + 0.11, v + 0.07), (u + 0.17, v + 0.135)], 0.022)))
    marks.append((WHITE, [(u + 0.19 + 0.03 * cos(tau * k / 10), v + 0.15 + 0.022 * sin(tau * k / 10)) for k in range(10)]))
    for x, lift in ((-0.085, 0.0), (-0.015, 0.035)):
        curl = [(u + x + 0.022 * sin(tau * k / 10), v + 0.07 + lift + 0.017 * k) for k in range(11)]
        marks.append((WHITE, _ribbon(curl, 0.017)))
    return marks


def a_board():
    """A sidewalk A-board with a chalk drawing; the back leaf folds against the front one.

    Paint sections (swatch -> name):
    wood_light -> Front frame
    wood_dark -> Back frame
    black -> Chalkboard
    label_white -> White chalk
    paint_yellow -> Yellow chalk
    fabric_pink -> Pink chalk
    metal_dark -> Hinge
    """
    p = kit.prop("RS_MenuBoard_02")
    lean, thick, gap = 0.27, 0.028, 0.0111
    rise, run_ = cos(lean), sin(lean)
    top = 1.02
    low = thick * run_
    length = (top - low) / rise
    foot = gap + thick / rise + length * run_

    def leaf(side, colour, marks):
        def place(u, v):
            return (u * -side, side * (foot - v * run_), low + v * rise)

        road.card(p, colour, road.rect(-0.31, 0.0, 0.31, length), marks, place, (0, side, run_),
                  (0, -side * thick * rise, -thick * run_))

    chalk = [(BLACK, road.rect(-0.265, 0.12, 0.265, length - 0.07))]
    chalk += [(WHITE, road.rect(-0.2, length - 0.16, 0.2, length - 0.135))]
    chalk += _soup(0.0, 0.53)
    chalk += road.bold_marks("paint_yellow", "4.95", -road.bold_width("4.95", 0.11) / 2, 0.22, 0.11)
    leaf(-1, WOOD, chalk)
    pivot = (0, 0, top - 0.012)
    kit.knuckles(p, DARK, "x", pivot, (-0.2, 0.2), 0.0145, (0, -1, 0), 0.02, length=0.05)
    with p.part("Leaf", pivot=pivot, axis="x", limit=-28):
        kit.barrel(p, DARK, "x", pivot, -0.2004, 0.2004, 0.0145)
        leaf(1, WOOD_DARK, [(BLACK, road.rect(-0.265, 0.12, 0.265, length - 0.07)),
                            (WHITE, road.rect(-0.18, 0.72, 0.18, 0.745)), (WHITE, road.rect(-0.14, 0.6, 0.14, 0.625)),
                            ("paint_yellow", road.circle(0.0, 0.38, 0.11, 14))])
    return p


# ===== Host stand and clock =======================================================================================
def _menus(p):
    """Menus standing in the pocket on the front."""
    for k, colour in enumerate(("cloth_red", "trailer_teal", "cloth_red")):
        x = -0.11 + 0.11 * k
        y = -0.232 - 0.006 * (k % 2)
        road.card(p, colour, road.rect(x - 0.08, 0.561, x + 0.08, 0.88 - 0.025 * k),
                  [(CREAM, road.rect(x - 0.05, 0.79 - 0.02 * k, x + 0.05, 0.83 - 0.02 * k))], road.face_front(y - 0.006),
                  road.FRONT, (0, 0.012, 0))


def host_stand():
    """A host's lectern: a top that slopes down to the host (+Y) with a lamp on its far edge, menus in a front pocket, a drawer on the host's side.

    Paint sections (swatch -> name):
    wood_dark -> Plinth and top
    wood_light -> Sides and front
    fabric_brown -> Menu pocket
    cloth_red -> Red menus
    trailer_teal -> Teal menu
    enamel_cream -> Menu labels
    copper -> Lamp and knob
    fabric_green -> Lamp shade
    glow_amber -> Lamp bulb
    paper -> Booking pages
    """
    p = kit.prop("RS_HostStand_01")
    kit.block(p, WOOD_DARK, (-0.3, -0.25, 0.0), (0.3, 0.25, 0.09), r=0.025, axis="z")
    side = [(-0.21, 0.085), (0.21, 0.085), (0.21, 0.985), (-0.21, 1.035)]
    for x0, x1 in ((-0.27, -0.245), (0.245, 0.27)):
        lib.prism(p, WOOD, side, x0, x1, bevel=0.005, plane="x")
    kit.block(p, WOOD, (-0.246, -0.21, 0.089), (0.246, -0.185, 1.022), r=0.006)
    for z in (0.45, 0.8):
        kit.block(p, WOOD, (-0.246, -0.186, z), (0.246, 0.2, z + 0.022), r=0.004, bev=0.003)
    top = [(-0.25, 1.025), (0.25, 0.965), (0.25, 1.005), (-0.25, 1.065)]
    lib.prism(p, WOOD_DARK, top, -0.3, 0.3, bevel=0.008, plane="x")
    lib.prism(p, "paper", [(-0.06, 1.0407), (0.18, 1.0119), (0.18, 1.0199), (-0.06, 1.0487)], -0.2, 0.08, plane="x")
    for x0, x1 in ((-0.215, -0.2), (0.2, 0.215)):
        kit.block(p, "fabric_brown", (x0, -0.262, 0.54), (x1, -0.205, 0.72), r=0.004)
    kit.block(p, "fabric_brown", (-0.217, -0.265, 0.54), (0.217, -0.25, 0.722), r=0.004)
    kit.block(p, "fabric_brown", (-0.214, -0.26, 0.535), (0.214, -0.205, 0.562), r=0.004)
    _menus(p)
    lib.lathe(p, "copper", [(1.04, 0.045), (1.065, 0.04), (1.075, 0.012)], centre=(0.19, -0.14), n=10)
    lib.sweep(p, "copper", [(0.19, -0.14, 1.07), (0.19, -0.15, 1.17), (0.19, -0.08, 1.21), (0.19, -0.02, 1.185)], 0.01, n=6)
    lib.lathe(p, "fabric_green", [(1.135, 0.06), (1.15, 0.058), (1.19, 0.025), (1.2, 0.008)], centre=(0.19, -0.02), n=12)
    lib.lathe(p, "glow_amber", [(1.118, 0.008), (1.128, 0.022), (1.14, 0.018)], centre=(0.19, -0.02), n=8)
    for x0, x1 in ((-0.246, -0.218), (0.218, 0.246)):
        kit.block(p, WOOD_DARK, (x0, -0.19, 0.822), (x1, 0.1945, 0.8387), r=0.002, bev=0.001)
    with p.part("Drawer", pivot=(0, 0.2, 0.89), kind="slide", axis="y", limit=0.28):
        kit.block(p, WOOD, (-0.243, 0.195, 0.83), (0.243, 0.215, 0.955), r=0.006)
        lib.block(p, WOOD_DARK, (-0.23, -0.14, 0.8387), (0.23, 0.196, 0.852))
        for x0, x1 in ((-0.23, -0.217), (0.217, 0.23)):
            kit.block(p, WOOD_DARK, (x0, -0.14, 0.851), (x1, 0.196, 0.915), r=0.003, bev=0.002)
        kit.block(p, WOOD_DARK, (-0.218, -0.14, 0.851), (0.218, -0.127, 0.915), r=0.003, bev=0.002)
        kit.block(p, "paper", (-0.16, -0.08, 0.851), (0.0, 0.14, 0.878), r=0.006, axis="z")
        kit.disc(p, "copper", (0, 0.224, 0.893), 0.018, 0.02, n=10)
    return p


def _hand(p, role, angle, length, width, y0, y1, pin_from):
    """A clock hand turning on the middle of the face; angle clockwise from twelve."""
    ux, uz = sin(angle), cos(angle)
    outline = [(-ux * 0.035 - uz * width, -uz * 0.035 + ux * width), (-ux * 0.035 + uz * width, -uz * 0.035 - ux * width),
               (ux * length + uz * width * 0.3, uz * length - ux * width * 0.3),
               (ux * length - uz * width * 0.3, uz * length + ux * width * 0.3)]
    with p.part(role, pivot=(0, y0, 0), kind="spin", axis="y", limit=360):
        kit.slab(p, BLACK, outline, "y", y0, y1, 0.001)
        kit.disc(p, DARK, (0, (pin_from + y0 - 0.0003) / 2, 0), 0.012, pin_from - y0 + 0.0003, n=10)


def diner_clock():
    """A round wall clock with a neon ring; both hands turn.

    Paint sections (swatch -> name):
    metal_galv -> Case
    porcelain -> Face
    black -> Figures and hands
    metal_dark -> Hand pins
    glow_red -> Neon tube
    office_grey -> Tube holders
    """
    p = kit.prop("RS_DinerClock_01")
    lib.lathe(p, CHROME, [(-0.062, 0.232), (-0.05, 0.25), (-0.012, 0.25), (0.0, 0.232)], axis="y", n=28)
    marks = []
    for text, u, v in (("12", 0.0, 0.14), ("3", 0.145, 0.0), ("6", 0.0, -0.14), ("9", -0.145, 0.0)):
        marks += road.bold_marks(BLACK, text, u - road.bold_width(text, 0.055) / 2, v - 0.0275, 0.055)
    for hour in (1, 2, 4, 5, 7, 8, 10, 11):
        a = tau * hour / 12
        marks.append((BLACK, road.circle(0.147 * sin(a), 0.147 * cos(a), 0.009, 6)))
    road.card(p, CHINA, road.circle(0, 0, 0.188, 28), marks, road.face_front(-0.066), road.FRONT, (0, 0.006, 0))
    ring = [(0.215 * cos(tau * k / 28), -0.082, 0.215 * sin(tau * k / 28)) for k in range(28)]
    lib.sweep(p, "glow_red", ring, 0.012, n=6, closed=True)
    for k in range(4):
        a = tau * (k + 0.5) / 4
        x, z = 0.215 * cos(a), 0.215 * sin(a)
        kit.block(p, TRIM, (x - 0.012, -0.08, z - 0.012), (x + 0.012, -0.055, z + 0.012), r=0.004)
    _hand(p, "HourHand", tau * 10.15 / 12, 0.095, 0.012, -0.07, -0.074, -0.0662)
    _hand(p, "MinuteHand", tau * 9 / 60, 0.14, 0.009, -0.076, -0.08, -0.0746)
    p.emit("light", "Neon", (0, -0.09, 0), color="#ff5a4a", energy=1)
    return p


MODELS = {"RS_BackCounter_01": back_counter, "RS_PassWindow_01": pass_window, "RS_PieCase_01": pie_case,
          "RS_PieCase_02": pie_case_tall, "RS_MenuBoard_01": menu_board, "RS_MenuBoard_02": a_board,
          "RS_HostStand_01": host_stand, "RS_DinerClock_01": diner_clock}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
