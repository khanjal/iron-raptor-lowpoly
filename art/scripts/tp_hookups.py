"""Hookup posts, sewer hose, satellite dishes and propane cylinders (docs/assets/briefs/trailer-park.md, group 2). Face -Y.

TP_HookupPost_01  slab; metal pedestal 0.25 x 0.16 x 1.10; sloped hood with a lamp; Lid over three sockets and breakers; number plate;
                  tap on a riser beside it; capped sewer pipe in the slab.
TP_HookupPost_02  wooden post 0.14 square 1.40; gray box 0.25 x 0.12 x 0.35 with a Lid on the front; cable pipe into the ground; tap with a
                  hose hook; number on the post.
TP_SewerHose_01   hose r 0.045 with ribs, 3.0 long along x, falling 0.30 to 0.12 over a folding rack of six supports; bayonet end; clear
                  elbow into a ground pipe r 0.055 with a collar.
TP_SatDish_01     oval dish 0.60 x 0.55 (Dish turns about z) on a mast, arm with receiver, cable to the foot, tripod with a sandbag.
TP_SatDish_02     mesh dish 2.4 across, 12 ribs, three struts to the feed (Dish turns), tilt motor, pipe 0.10 to 1.7.
TP_PropanePair_01 slab; two cylinders r 0.19, 1.20 high; regulator, pigtails into a pipe; post with a chain.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402,F401
from mathutils import Vector  # noqa: E402
import tp_common as tp  # noqa: E402

HOSE_C = "siding_grey"
LID = "Lid"
DISH = "Dish"
COPPER = "copper"


def _tap(p, x, y, height):
    """A hose tap on its riser pipe."""
    tp.cylinder(p, tp.GALV, (x, y), 0.0, height, 0.017, n=8)
    tp.box(p, "gold", x - 0.03, x + 0.03, y - 0.03, y + 0.03, height - 0.01, height + 0.045)
    tp.bar(p, "gold", (x, y - 0.02, height + 0.015), (x, y - 0.09, height - 0.015), 0.016)
    tp.bar(p, "gold", (x, y, height + 0.04), (x, y, height + 0.08), 0.008, n=4)
    tp.box(p, tp.RED, x - 0.045, x + 0.045, y - 0.01, y + 0.01, height + 0.075, height + 0.093)


def hookup_post_01():
    """Metal pedestal on a slab: hood with a lamp, hinged Lid over sockets and breakers, number plate, tap, sewer pipe."""
    p = tp.Prop("TP_HookupPost_01")
    tp.box(p, tp.CONCRETE, -0.45, 0.50, -0.30, 0.30, 0.0, 0.06)
    tp.box(p, tp.GREY, -0.125, 0.125, -0.08, 0.08, 0.05, 1.10)
    tp.prism(p, tp.DARK, [(-0.13, 1.095), (0.10, 1.095), (0.10, 1.22), (-0.02, 1.22), (-0.13, 1.14)], "x", -0.14, 0.14)
    front = tp.front_face(-0.08)
    tp.plate(p, "lamp_shade", tp.rect(-0.08, 1.02, 0.08, 1.07), front, 0.008, -0.004)
    tp.plate(p, tp.BLACK, tp.rect(-0.10, 0.60, 0.10, 0.96), front, 0.004, -0.004)
    for k, x in enumerate((-0.055, 0.055, 0.0)):
        z = 0.86 if k < 2 else 0.77
        tp.plate(p, tp.PALE, tp.circle(x, z, 0.04), front, 0.016, 0.0, marks=[(tp.BLACK, tp.rect(x - 0.018, z - 0.01, x - 0.008, z + 0.015)),
                                                                             (tp.BLACK, tp.rect(x + 0.008, z - 0.01, x + 0.018, z + 0.015))])
    for x in (-0.06, 0.0, 0.06):
        tp.plate(p, tp.DARK, tp.rect(x - 0.022, 0.63, x + 0.022, 0.70), front, 0.022, 0.0)
    with p.part(LID, pivot=(0.0, -0.108, 0.975), kind=tp.HINGE, axis="x", limit=-110.0):
        tp.box(p, tp.GREY, -0.115, 0.115, -0.115, -0.103, 0.58, 0.975)
        tp.box(p, tp.DARK, -0.03, 0.03, -0.128, -0.114, 0.60, 0.62)
    for x in (-0.118, 0.118):
        tp.box(p, tp.GREY, x - 0.008, x + 0.008, -0.112, -0.079, 0.955, 0.995)
    tp.plate(p, tp.TAG, tp.rect(-0.08, 0.36, 0.08, 0.48), front, 0.008, -0.004, marks=tp.text_marks(tp.BLACK, "17", 0.0, 0.385, 0.014))
    _tap(p, 0.30, -0.05, 0.62)
    tp.cylinder(p, tp.DARK, (-0.30, 0.05), 0.04, 0.17, 0.055)
    tp.cylinder(p, tp.BLACK, (-0.30, 0.05), 0.16, 0.20, 0.065)
    return p


def hookup_post_02():
    """Wooden post with a gray socket box (Lid), cable pipe, tap with hose hook and a painted number."""
    p = tp.Prop("TP_HookupPost_02")
    tp.box(p, tp.WOOD, -0.07, 0.07, -0.07, 0.07, 0.0, 1.40)
    tp.box(p, tp.DARK, -0.085, 0.085, -0.085, 0.085, 1.385, 1.42)
    tp.box(p, tp.GREY, -0.125, 0.125, -0.185, -0.065, 0.95, 1.30)
    front = tp.front_face(-0.185)
    tp.plate(p, tp.BLACK, tp.rect(-0.09, 0.99, 0.09, 1.25), front, 0.004, -0.004)
    for x in (-0.045, 0.045):
        tp.plate(p, tp.PALE, tp.circle(x, 1.11, 0.035), front, 0.014, 0.0)
    with p.part(LID, pivot=(0.0, -0.212, 1.29), kind=tp.HINGE, axis="x", limit=-110.0):
        tp.box(p, tp.GREY, -0.115, 0.115, -0.218, -0.206, 0.96, 1.29)
    for x in (-0.118, 0.118):
        tp.box(p, tp.DARK, x - 0.007, x + 0.007, -0.215, -0.184, 1.275, 1.305)
    tp.cylinder(p, tp.GALV, (0.06, -0.125), 0.0, 0.96, 0.02, n=8)
    number = tp.text_marks(tp.BLACK, "8", 0.0, 0.72, 0.018)
    tp.plate(p, tp.TAG, tp.rect(-0.06, 0.70, 0.06, 0.83), tp.front_face(-0.07), 0.006, -0.004, marks=number)
    _tap(p, 0.20, 0.0, 0.70)
    tp.box(p, tp.DARK, 0.065, 0.19, -0.012, 0.012, 0.50, 0.525)
    tp.tube(p, tp.DARK, [(-0.065, 0.0, 0.62), (-0.16, 0.0, 0.62), (-0.17, 0.0, 0.69)], 0.012, n=4)
    return p


def _hose_z(x):
    """The hose's centre height at x: 0.30 at the trailer end, 0.12 at the pipe end."""
    return 0.30 - 0.18 * (x + 1.5) / 2.75


def sewer_hose_01():
    """Ribbed hose on six folding supports, bayonet end, clear elbow into the ground pipe."""
    p = tp.Prop("TP_SewerHose_01")
    points, radii = [], []
    for k in range(111):
        x = -1.45 + 2.7 * k / 110
        points.append((x, 0.0, _hose_z(x)))
        radii.append(0.045 if k % 2 else 0.038)
    tp.lib.sweep(p, HOSE_C, points, radii, n=10)
    tp.bar(p, tp.BLACK, (-1.52, 0.0, _hose_z(-1.52)), (-1.44, 0.0, _hose_z(-1.44)), 0.058, n=10)
    for s in (-1, 1):
        tp.box(p, tp.BLACK, -1.53, -1.50, s * 0.05, s * 0.078, _hose_z(-1.5) - 0.012, _hose_z(-1.5) + 0.012)
    tp.tube(p, "clear_glass", [(1.23, 0.0, _hose_z(1.23)), (1.37, 0.0, 0.118), (1.43, 0.0, 0.08), (1.45, 0.0, 0.02)], 0.052, n=10)
    tp.cylinder(p, tp.DARK, (1.45, 0.0), 0.0, 0.035, 0.068)
    tp.cylinder(p, tp.BLACK, (1.45, 0.0), 0.03, 0.06, 0.06)
    for k in range(6):
        x = -1.25 + 0.45 * k
        top = _hose_z(x) - 0.04
        for s in (-1, 1):
            tp.bar(p, tp.PALE, (x, s * 0.11, 0.008), (x, s * 0.04, top), 0.012, n=4)
        tp.box(p, tp.PALE, x - 0.015, x + 0.015, -0.05, 0.05, top - 0.014, top + 0.004)
    for s in (-1, 1):
        tp.bar(p, tp.PALE, (-1.27, s * 0.105, 0.015), (1.02, s * 0.105, 0.015), 0.008, n=4)
    return p


def _small_dish(p):
    """The oval dish, tipped up, with its back bracket, feed arm and receiver."""
    tilt = radians(20)
    up = Vector((0, sin(tilt), cos(tilt)))
    ahead = Vector((0, -cos(tilt), sin(tilt)))
    right = Vector((1, 0, 0))
    centre = Vector((0, -0.07, 0.66))

    def at(r, a, d):
        return centre + right * (0.30 * r * cos(a)) + up * (0.275 * r * sin(a)) + ahead * d

    grid = [[at(r, 2 * pi * k / 16, 0.07 * r * r) for k in range(16)] for r in (0.12, 0.5, 0.8, 1.0)]
    p.quads(tp.PALE, grid, thick=0.012, wrap=True, facing=tuple(ahead))
    tp.bar(p, tp.PALE, at(0.0, 0, -0.012), at(0.0, 0, 0.004), 0.045, n=10)
    tp.bar(p, tp.DARK, at(0.0, 0, -0.005), (0.0, 0.0, 0.62), 0.028, n=8)
    feed = at(0.0, 0, 0.0) + ahead * 0.34 - up * 0.05
    tp.tube(p, tp.DARK, [at(1.0, -pi / 2, 0.065), at(1.0, -pi / 2, 0.065) + ahead * 0.06, feed], 0.012, n=4)
    tp.bar(p, tp.GREY, feed - ahead * 0.02, feed + ahead * 0.06, 0.035, n=8)


def _sandbag(p):
    """A flat sagging bag slung over the legs' crossing: a lobe hanging each side of a thin neck."""
    stations = ((-0.21, 0.175, 0.035, 0.012), (-0.18, 0.185, 0.085, 0.040), (-0.11, 0.215, 0.095, 0.042), (-0.045, 0.325, 0.050, 0.018),
                (0.0, 0.352, 0.045, 0.016), (0.045, 0.325, 0.050, 0.018), (0.11, 0.215, 0.095, 0.042), (0.18, 0.185, 0.085, 0.040),
                (0.21, 0.175, 0.035, 0.012))
    rings = [tp.kit.ring("x", x, tp.kit.oval(0.0, z, half_y, half_z, n=8)) for x, z, half_y, half_z in stations]
    tp.kit.skin(p, rings, "tan_uniform")


def sat_dish_01():
    """Small dish on a tripod with a sandbag; the Dish turns about z."""
    p = tp.Prop("TP_SatDish_01")
    for k in range(3):
        a = radians(90 + 120 * k)
        foot = (0.33 * cos(a), 0.33 * sin(a), 0.012)
        tp.bar(p, tp.GALV, foot, (0.0, 0.0, 0.34), 0.014)
        tp.cylinder(p, tp.DARK, foot[:2], 0.0, 0.02, 0.035, n=8)
    tp.cylinder(p, tp.GALV, (0.0, 0.0), 0.10, 0.50, 0.025, n=8)
    _sandbag(p)
    with p.part(DISH, pivot=(0.0, 0.0, 0.50), kind=tp.HINGE, axis="z", limit=180.0):
        tp.cylinder(p, tp.DARK, (0.0, 0.0), 0.495, 0.66, 0.032, n=8)
        _small_dish(p)
    tp.tube(p, tp.BLACK, [(0.0, 0.028, 0.42), (0.03, 0.06, 0.20), (0.10, 0.14, 0.015), (0.35, 0.25, 0.01)], 0.008, n=4)
    return p


def sat_dish_02():
    """Large mesh dish on a pipe: 12 ribs, three struts and a feed; the Dish turns about z."""
    p = tp.Prop("TP_SatDish_02")
    tp.box(p, tp.CONCRETE, -0.35, 0.35, -0.35, 0.35, 0.0, 0.12)
    tp.cylinder(p, tp.GALV, (0.0, 0.0), 0.10, 1.70, 0.05, n=10)
    tilt = radians(35)
    up = Vector((0, sin(tilt), cos(tilt)))
    ahead = Vector((0, -cos(tilt), sin(tilt)))
    right = Vector((1, 0, 0))
    centre = Vector((0, -0.22, 1.98))

    def at(r, a, d=0.0):
        return centre + right * (1.2 * r * cos(a)) + up * (1.2 * r * sin(a)) + ahead * (0.32 * r * r + d)

    with p.part(DISH, pivot=(0.0, 0.0, 1.70), kind=tp.HINGE, axis="z", limit=180.0):
        tp.cylinder(p, tp.DARK, (0.0, 0.0), 1.695, 1.80, 0.08, n=10)
        tp.box(p, tp.DARK, -0.09, 0.09, -0.06, 0.07, 1.79, 2.02)
        tp.bar(p, tp.DARK, at(0.0, 0, -0.03), (0.0, 0.0, 1.92), 0.06, n=8)
        tp.bar(p, tp.GREY, (0.0, 0.06, 1.74), at(0.45, -pi / 2, -0.02), 0.035, n=6)
        grid = [[at(r, 2 * pi * k / 24) for k in range(24)] for r in (0.12, 0.35, 0.6, 0.8, 1.0)]
        p.quads("clear_white", grid, thick=0.004, wrap=True, facing=tuple(ahead))
        tp.bar(p, tp.GALV, at(0.0, 0, -0.04), at(0.0, 0, 0.03), 0.17, n=12)
        for k in range(12):
            a = 2 * pi * k / 12
            tp.tube(p, tp.GALV, [at(r, a, -0.008) for r in (0.1, 0.4, 0.7, 1.0)], 0.016, n=4)
        rim = [at(1.0, 2 * pi * k / 24) for k in range(24)]
        tp.lib.sweep(p, tp.GALV, rim, 0.022, n=4, closed=True)
        feed = centre + ahead * 0.95
        for k in range(3):
            tp.bar(p, tp.DARK, at(0.99, 2 * pi * k / 3 - pi / 2), feed, 0.022, n=6)
        tp.bar(p, tp.DARK, feed - ahead * 0.05, feed + ahead * 0.10, 0.07, n=8)
    return p


def _chain(p, z):
    """From the post round the back, outside, front and inner side of each cylinder and back to the post."""
    def arc(x, a0, a1):
        angles = [radians(a0 + (a1 - a0) * k / 16) for k in range(17)]
        return [(x + 0.195 * cos(a), 0.195 * sin(a), z) for a in angles]

    path = [(-0.03, 0.205, z)] + arc(-0.23, 90, 345) + arc(0.23, 195, 450) + [(0.03, 0.205, z)]
    tp.tube(p, tp.DARK, path, 0.008, n=4)


def propane_pair_01():
    """Two tall cylinders on a slab with a regulator, pigtails, a pipe and a chain to a post."""
    p = tp.Prop("TP_PropanePair_01")
    tp.box(p, tp.CONCRETE, -0.55, 0.55, -0.32, 0.32, 0.0, 0.08)
    for x in (-0.23, 0.23):
        tp.cylinder_tank(p, x, 0.0, 0.07, 1.20, 0.19)
    tp.box(p, tp.WOOD, -0.035, 0.035, 0.20, 0.27, 0.07, 1.33)
    tp.box(p, tp.GREY, -0.07, 0.07, 0.14, 0.21, 1.20, 1.31)
    for x in (-0.23, 0.23):
        tp.tube(p, COPPER, [(x, 0.0, 1.235), (x * 0.9, 0.06, 1.34), (x * 0.45, 0.15, 1.34), (x * 0.2, 0.17, 1.28)], 0.012)
    tp.tube(p, tp.GALV, [(0.04, 0.17, 1.21), (0.04, 0.17, 1.10), (0.42, 0.26, 1.05), (0.42, 0.26, 0.04)], 0.016)
    _chain(p, 0.79)
    return p


MODELS = {"TP_HookupPost_01": hookup_post_01, "TP_HookupPost_02": hookup_post_02, "TP_SewerHose_01": sewer_hose_01,
          "TP_SatDish_01": sat_dish_01, "TP_SatDish_02": sat_dish_02, "TP_PropanePair_01": propane_pair_01}
