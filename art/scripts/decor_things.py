"""Toys, plants and clutter (decor.py builds them). Recognisable at 256 px:
  teddy bear     a jointed bear: round head and ears, cream muzzle, belly and paws, a red bow
  toy truck      a red cab with light windows and grille bars, an open yellow tray, four fat wheels
  vase flowers   a waisted glass vase with daisies, tulips and a pompom flower
  suitcase       a 1950s hard case: round corners, two straps, corner caps, latches, a top handle
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import (BLACK, CREAM, GALV, LEAF, RED, RUBBER, SHADE, STRAP, WHITE, YELLOW, blob, piece, prism, rect_loop, rrect, side_prism, slab,
                          star, tube)


@piece("toys", "TeddyBear")
def teddy_bear():
    p = Prop("GD_TeddyBear_01")
    fur, pale = "teddy", CREAM
    blob(p, fur, (0, 0.005, 0.145), (0.076, 0.055, 0.085))
    blob(p, pale, (0, -0.040, 0.136), (0.056, 0.018, 0.064), rings=2)
    blob(p, fur, (0, 0, 0.272), (0.075, 0.060, 0.070))
    blob(p, pale, (0, -0.050, 0.251), (0.043, 0.025, 0.033), rings=2)
    blob(p, BLACK, (0, -0.074, 0.264), (0.014, 0.008, 0.009), n=6, rings=1)
    for s in (-1, 1):
        blob(p, BLACK, (s * 0.029, -0.052, 0.296), (0.009, 0.007, 0.010), n=6, rings=1)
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


@piece("toys", "ToyTruck")
def toy_truck():
    p = Prop("GD_ToyTruck_01")
    p.box(RUBBER, (0, 0.010, 0.036), (0.062, 0.224, 0.018))
    cab = [(-0.104, 0.040), (-0.104, 0.084), (-0.072, 0.092), (-0.056, 0.147), (-0.012, 0.147), (-0.012, 0.040)]
    side_prism(p, RED, cab, 0.040, 0.005)
    screen = [(-0.0712, 0.100), (-0.0605, 0.137), (-0.0570, 0.137), (-0.0677, 0.100)]
    side_prism(p, "glass", screen, 0.031, 0.002)
    for z in (0.052, 0.063, 0.074):
        p.box(GALV, (0, -0.1045, z), (0.040, 0.004, 0.005))
    for s in (-1, 1):
        side_prism(p, "glass", [(-0.052, 0.104), (-0.046, 0.134), (-0.022, 0.134), (-0.022, 0.104)], 0.002, 0.0005, cx=s * 0.040)
        p.cyl(YELLOW, (s * 0.028, -0.106, 0.070), 0.008, 0.008, n=8, axis="y")
        p.box(RED, (s * 0.051, -0.064, 0.068), (0.030, 0.060, 0.007))
        for y in (-0.064, 0.078):
            p.cyl(RUBBER, (s * 0.053, y, 0.030), 0.030, 0.024, n=10, axis="x")
            p.cyl(YELLOW, (s * 0.066, y, 0.030), 0.013, 0.004, n=8, axis="x")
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


def _daisy(p, x, y, z, r):
    prism(p, WHITE, star(x, z, r, r * 0.56, 8), y - 0.004, y + 0.005)
    p.cyl(YELLOW, (x, y - 0.007, z), r * 0.38, 0.009, n=8, axis="y", top_radius=r * 0.38)


def _tulip(p, x, y, z):
    lathe(p, RED, [(0, 0.008), (0.014, 0.027), (0.030, 0.026)], n=8, cx=x, cy=y, z0=z)
    for k in range(3):
        a = radians(30 + 120 * k)
        lathe(p, RED, [(0.022 + 0.002 * k, 0.011), (0.052 - 0.002 * k, 0.0008)], n=4, cx=x + 0.011 * cos(a), cy=y + 0.011 * sin(a), z0=z)


@piece("plants", "VaseFlowers")
def vase_flowers():
    p = Prop("GD_VaseFlowers_01")
    glass = "clear_glass"
    body = [(0.008, 0.050), (0.045, 0.069), (0.095, 0.064), (0.170, 0.034), (0.215, 0.032), (0.245, 0.047)]
    lathe(p, glass, [(0, 0.043)] + body, n=10, cap=False)                        # one outward layer: see-through
    p.poly(glass, common.ring_z(0.0, 0, 0, 0.043, 0.043, n=10), facing=(0, 0, -1))
    heads = {
        "daisy_high": (0.000, 0.000, 0.424),
        "daisy_low": (-0.036, -0.030, 0.345),
        "tulip_left": (-0.040, 0.030, 0.370),
        "tulip_right": (0.038, -0.012, 0.362),
        "pompom": (0.022, 0.050, 0.392),
    }
    for k, (x, y, z) in enumerate(heads.values()):
        a = radians(72 * k + 20)
        foot = (0.022 * cos(a), 0.022 * sin(a), 0.001)
        neck = (x * 0.18, y * 0.18, 0.215)
        tube(p, LEAF, [foot, neck, (x, y + 0.006, z + 0.004)], 0.0022, n=4)
    _daisy(p, *heads["daisy_high"], 0.036)
    _daisy(p, *heads["daisy_low"], 0.030)
    _tulip(p, *heads["tulip_left"])
    _tulip(p, *heads["tulip_right"])
    blob(p, "fabric_pink", heads["pompom"], (0.027, 0.027, 0.027), n=7)
    for tip, mid in (((-0.068, -0.012, 0.300), (-0.030, -0.014, 0.278)), ((0.066, 0.016, 0.292), (0.030, 0.008, 0.268))):
        tube(p, LEAF, [(0, 0, 0.222), mid, tip], [0.002, 0.010, 0.001], n=4)
    return p


@piece("clutter", "Suitcase")
def suitcase():
    p = Prop("GD_Suitcase_01")
    case = "fabric_brown"
    z0, z1, w, r = 0.008, 0.500, 0.592, 0.060
    zc, h = (z0 + z1) / 2, z1 - z0
    slab(p, case, (0, zc), (w, h), r, -0.108, 0.108, 0.018)
    seam = [(-0.007, rrect(0, zc, w + 0.005, h + 0.005, r)), (0.007, rrect(0, zc, w + 0.005, h + 0.005, r)),
            (0.007, rrect(0, zc, w - 0.012, h - 0.012, r - 0.006)), (-0.007, rrect(0, zc, w - 0.012, h - 0.012, r - 0.006))]
    p.loft_rings(STRAP, [[Vector((x, y, z)) for x, z in loop] for y, loop in seam + seam[:1]], cap=False)   # a band round the case, not a plate through it
    for sx in (-1, 1):
        for y in (-0.1110, 0.1110):
            p.box(STRAP, (sx * 0.150, y, zc), (0.048, 0.008, h + 0.012))
        for z in (z0 - 0.002, z1 + 0.002):
            p.box(STRAP, (sx * 0.150, 0, z), (0.048, 0.216, 0.008))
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
