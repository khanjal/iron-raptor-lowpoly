"""The drifting things of the space set: rocks, junk, a spent rocket stage, a lost glove, a comet and a rubber duck."""

import importlib
from math import cos, radians, sin

from mathutils import Matrix, Vector

import common
import props_lib
import space_kit as kit
importlib.reload(kit)


def rock_1(name):
    p = props_lib.Prop(name)
    kit.lump(p, (0, 0, 0), 0.75, 3, kit.ROCK, (1.0, 0.85, 0.8), rough=0.3)
    return p.finish()


def rock_2(name):
    p = props_lib.Prop(name)
    kit.lump(p, (0, 0, 0), 2.0, 11, kit.BROWN, (1.5, 0.85, 0.65), rough=0.2, pits=3, pit_colour="dark_brown", blunt=True)
    return p.finish()


def rock_3(name):
    p = props_lib.Prop(name)
    kit.lump(p, (0, 0, 0), 4.5, 5, kit.ASH, (1.0, 0.9, 1.05), rough=0.11, pits=5, pit_colour="fur_grey")
    return p.finish()


def rock_cluster(name):
    """Seven separate rocks with air between them."""
    p = props_lib.Prop(name)
    rocks = (((0, 0, 0), 1.3, kit.ROCK), ((2.6, 0.2, 0.7), 0.8, kit.BROWN), ((-2.4, 0, 1.2), 0.7, kit.ASH), ((0.7, 0, -2.4), 0.6, kit.ASH),
             ((-2.0, 0.3, -1.5), 0.42, kit.BROWN), ((3.0, 0, -1.1), 0.38, kit.ROCK), ((0.3, 0, 2.3), 0.33, kit.BROWN))
    for k, (centre, radius, colour) in enumerate(rocks):
        kit.lump(p, centre, radius, 20 + k, colour, rough=0.22)
    return p.finish()


def junk_panel(name):
    p = props_lib.Prop(name)
    kit.plate(p, (-0.6, 0, 0), (0.6, 0, 0), (0, 0.6, 0), 0.06, kit.BLUE, kit.SILVER, 3)
    bend = Matrix.Rotation(radians(-42), 3, "Y")
    kit.plate(p, tuple(bend @ Vector((0.42, -0.12, 0))), tuple(bend @ Vector((0.42, 0, 0))), (0, 0.48, 0), 0.06, kit.BLUE, kit.SILVER, 2)
    kit.plate(p, tuple(bend @ Vector((0.95, 0.3, 0))), tuple(bend @ Vector((0.13, 0, 0))), (0, 0.17, 0), 0.06, kit.BLUE, kit.SILVER, 1)
    kit.tube(p, kit.SILVER, [(-1.1, -0.45, 0), (-1.55, -0.52, -0.45), (-1.62, -0.45, -0.85)], [0.035, 0.035, 0.03], n=6, ends=False)
    kit.tube(p, kit.DARK, [(0.0, -0.625, 0), (0.0, 0.625, 0)], [0.055, 0.055], n=8, ends=False)
    return p.finish()


def junk_bolt(name):
    p = props_lib.Prop(name)
    p.cyl(kit.SILVER, (0, 0, 0.048), 0.03, 0.022, n=6)
    p.cyl(kit.PALE, (0, 0, 0.062), 0.022, 0.006, n=6)
    p.cyl(kit.SILVER, (0, 0, 0.033), 0.02, 0.008, n=10)
    p.cyl(kit.SILVER, (0, 0, -0.022), 0.012, 0.11, n=10)
    for k in range(5):
        p.cyl(kit.DARK, (0, 0, -0.022 - 0.012 * k), 0.015, 0.005, n=10)
    p.cyl(kit.SILVER, (0, 0, -0.08), 0.008, 0.008, n=10, top_radius=0.012)
    return p.finish()


def junk_tank(name):
    p = props_lib.Prop(name)
    props_lib.lathe(p, "copper", [(-0.8, 0.12), (-0.75, 0.27), (-0.64, 0.38), (-0.45, 0.45), (0.45, 0.45), (0.64, 0.38), (0.75, 0.27), (0.8, 0.12)], n=14)
    for z in (-0.3, 0.3):
        p.cyl(kit.DARK, (0, 0, z), 0.47, 0.08, n=14)
    p.cyl(kit.SILVER, (0, 0, 0.86), 0.07, 0.16, n=8)
    p.box(kit.SILVER, (0, 0, 0.95), (0.26, 0.07, 0.05))
    kit.tube(p, kit.SILVER, [(0.08, 0, -0.78), (0.28, 0, -0.95), (0.55, -0.05, -0.92)], [0.04, 0.04, 0.035], n=6, ends=False)
    return p.finish()


def rocket_stage(name):
    p = props_lib.Prop(name)
    kit.shell(p, [(-2.9, 1.52), (4.6, 1.52), (5.4, 1.45)], 0.12, kit.WHITE, kit.DARK, n=14)
    p.cyl("copper", (0, 0, 2.3), 1.41, 0.3, n=14)
    for k, a in enumerate((0, 2.1, 4.2)):
        p.cyl(kit.SILVER, (0.6 * cos(a), 0.6 * sin(a), 2.4 + (0.5 + 0.3 * k) / 2), 0.42, 0.5 + 0.3 * k, n=8)
    for z in (-0.4, 2.0, 4.55):
        p.cyl(kit.SILVER, (0, 0, z), 1.55, 0.16, n=14)
    scorched = (common.ring_z(-3.5, 0, 0, 1.54, 1.54, n=14),
                [Vector((v.x, v.y, -2.45 + (0.45 if k % 2 else 0.0) + (0.25 if k % 5 == 0 else 0.0))) for k, v in enumerate(common.ring_z(0, 0, 0, 1.54, 1.54, n=14))])
    p.loft_rings("rust_dark", list(scorched))
    p.cyl(kit.BLACK, (0, 0, -3.6), 1.56, 0.3, n=14)
    p.cyl(kit.DARK, (0, 0, -4.0), 0.55, 0.7, n=10)
    kit.shell(p, [(-6.6, 1.2), (-5.7, 0.95), (-4.9, 0.62), (-4.2, 0.32)], 0.07, "rust_dark", kit.BLACK, n=14)
    return p.finish()


def glove(name):
    p = props_lib.Prop(name)
    p.loft_rings(kit.SUIT, [common.ring_z(z, 0, y, hx, hy, n=10, p=2.6) for z, y, hx, hy in
                            ((-0.085, 0, 0.05, 0.038), (-0.04, 0, 0.066, 0.036), (0.02, 0, 0.07, 0.034), (0.062, -0.006, 0.063, 0.028))])
    for k, (x, length) in enumerate(((-0.047, 0.08), (-0.016, 0.104), (0.016, 0.1), (0.047, 0.07))):
        foot = Vector((x, -0.004, 0.05))
        lean = sin(radians((k - 1.5) * 7))
        middle = foot + Vector((lean * 0.5, -0.22, 1.0)).normalized() * length * 0.6
        tip = middle + Vector((lean * 0.3, -0.85, 0.7)).normalized() * length * 0.5
        kit.tube(p, kit.SUIT, [tuple(foot), tuple(middle)], [0.0145, 0.014], n=7)
        kit.tube(p, kit.PALE, [tuple(middle), tuple(tip)], [0.014, 0.0125], n=7)
    kit.tube(p, kit.SUIT, [(-0.052, -0.004, -0.035), (-0.1, -0.02, 0.005), (-0.112, -0.048, 0.047)], [0.022, 0.017, 0.0135], n=7)
    p.cyl(kit.SILVER, (0, 0, -0.092), 0.066, 0.026, n=14)
    p.cyl("fabric_red", (0, 0, -0.11), 0.069, 0.01, n=14)
    p.cyl(kit.SILVER, (0, 0, -0.128), 0.066, 0.026, n=14)
    p.cyl(kit.SUIT, (0, 0, -0.175), 0.056, 0.07, n=14, top_radius=0.063)
    return p.finish()


def tail(p, colour, head_x, shape):
    """A comet tail of one color, widening backwards from the head and breaking into ragged spikes: shape is (rise, end radius, length)."""
    rise, wide, length = shape
    n = 10
    rows = []
    for k in range(5):
        f = k / 4
        x, z, r = head_x + length * 0.68 * f, rise * f * f * 0.6, 0.85 + (wide - 0.85) * f
        rows.append(common.ring_x(x, 0.0, z, r, r, n=n))
    p.loft_rings(colour, rows, cap=False)
    last = rows[-1]
    middle = sum(last, Vector()) / n
    for k in range(n):
        a, b = last[k], last[(k + 1) % n]
        reach = length * (0.34 if k % 2 else 0.17) * (1.0 - 0.02 * k)
        point = (a + b) / 2 + Vector((reach, 0, rise * 0.45 * reach / (length * 0.34)))
        for face in ([a, b, point], [b, a, middle]):
            p.poly(colour, face, away_from=middle + Vector((0.1, 0, 0)) if face[2] is point else point)


def comet(name):
    p = props_lib.Prop(name)
    kit.lump(p, (-8.0, 0, 0), 1.55, 41, "egg_blue", rough=0.22, pits=4, pit_colour="siding_blue")
    tail(p, "clear_white", -7.8, (0.3, 2.1, 17.0))
    tail(p, "clear_cyan", -7.6, (4.2, 1.1, 12.5))
    return p.finish()


DUCK_BODY = "paint_yellow"


HEAD, HEAD_SIZE = Vector((0, -0.021, 0.022)), 0.023


def eye(p, side):
    """A round black eye with a white glint, standing a little proud of the head."""
    out = Vector((side * 0.55, -0.78, 0.29)).normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    for colour, centre, radius, deep, high in ((kit.BLACK, out, 0.0048, -0.0025, 0.0007),
                                               (kit.SUIT, (out + Vector((0, -0.04, 0.09))).normalized(), 0.0014, -0.001, 0.0015)):
        at = HEAD + centre * HEAD_SIZE
        p.loft_rings(colour, [kit.ring(at + out * d, u, v, radius, radius, 8) for d in (deep, high)])


def duck(name):
    p = props_lib.Prop(name)
    kit.globe(p, (0, 0.002, -0.012), (0.032, 0.044, 0.022), lambda d: DUCK_BODY, n=16, rings=10)
    for side in (-1, 1):
        kit.tube(p, DUCK_BODY, [(side * 0.028, -0.012, -0.008), (side * 0.03, 0.008, -0.008), (side * 0.024, 0.031, -0.002)], [0.007, 0.0065, 0.002], n=6)
    p.loft_rings(DUCK_BODY, [common.ring_y(y, 0, z, hx, hz, n=8) for y, z, hx, hz in
                             ((0.03, -0.006, 0.018, 0.01), (0.046, 0.004, 0.009, 0.005), (0.052, 0.016, 0.002, 0.0015))])
    kit.globe(p, tuple(HEAD), (HEAD_SIZE, HEAD_SIZE, 0.022), lambda d: DUCK_BODY, n=16, rings=10)
    for side in (-1, 1):
        eye(p, side)
    for z, hx, deep, colour in ((0.0185, 0.012, 0.022, "food_orange"), (0.0145, 0.0095, 0.017, "basket_orange")):
        p.loft_rings(colour, [common.ring_y(y, 0, z, w, h, n=8) for y, w, h in
                              ((z * 0.4 - 0.0454, hx, 0.0032), (-0.038 - deep * 0.6, hx * 0.95, 0.0028), (-0.038 - deep, hx * 0.6, 0.0016))])
    return p.finish()
