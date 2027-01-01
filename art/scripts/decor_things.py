"""Toys, plants and clutter (decor.py builds them). Recognisable at 256 px:
  teddy bear     a jointed bear: round head and ears, cream muzzle, belly and paws, a red bow
  toy truck      a red cab with light windows and grille bars, an open yellow tray, four fat wheels
  vase flowers   a waisted glass vase with daisies, tulips and a pompom flower
  fish bowl      a round glass bowl with an open neck, gravel, water and a water plant; the middle is free for a fish (GN_Goldfish_01)
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import (BLACK, CREAM, GALV, LEAF, RED, RUBBER, SHADE, STRAP, WHITE, YELLOW, blob, piece, prism, rect_loop, rrect, side_prism, slab,
                          star, tube, paint, oval)


@piece("toys", "TeddyBear")
def teddy_bear():
    p = Prop("GD_TeddyBear_01")
    fur, pale = "teddy", CREAM
    blob(p, fur, (0, 0.005, 0.145), (0.076, 0.055, 0.085))
    paint(p, fur, [(pale, oval(0, 0.136, 0.052, 0.060, 10))], where=lambda c: c.y < -0.02)
    blob(p, fur, (0, 0, 0.272), (0.075, 0.060, 0.070))
    blob(p, pale, (0, -0.050, 0.251), (0.043, 0.025, 0.033), rings=2)
    blob(p, BLACK, (0, -0.074, 0.264), (0.014, 0.008, 0.009), n=6, rings=1)
    for s in (-1, 1):
        blob(p, BLACK, (s * 0.029, -0.052, 0.296), (0.009, 0.007, 0.010), n=6, rings=1)
        blob(p, fur, (s * 0.058, 0.002, 0.337), (0.033, 0.019, 0.033), rings=2)
        blob(p, fur, (s * 0.084, -0.008, 0.155), (0.029, 0.031, 0.072), n=6, rot=(0, -s * 24, 0))
        blob(p, fur, (s * 0.050, 0.004, 0.066), (0.040, 0.043, 0.058), n=6, rings=2)
        blob(p, fur, (s * 0.056, -0.022, 0.033), (0.040, 0.047, 0.033), n=7, rings=2)
        paint(p, fur, [(pale, oval(s * 0.058, 0.337, 0.018, 0.018))], where=lambda c, s=s: c.z > 0.31 and s * c.x > 0.035 and c.y > -0.025)
        paint(p, fur, [(pale, oval(s * 0.056, 0.034, 0.025, 0.023))], where=lambda c, s=s: c.z < 0.07 and s * c.x > 0.015 and c.y < -0.05)
        wing = [(0, 0.212), (s * 0.038, 0.232), (s * 0.038, 0.194)]
        prism(p, RED, wing, -0.066, -0.050)
    blob(p, RED, (0, -0.062, 0.212), (0.012, 0.010, 0.012), n=6, rings=1)
    return p


@piece("toys", "ToyTruck")
def toy_truck():
    p = Prop("GD_ToyTruck_01")
    p.box("metal_dark", (0, 0.010, 0.036), (0.062, 0.224, 0.018))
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
    for y in (-0.064, 0.078):
        p.cyl("metal_dark", (0, y, 0.030), 0.006, 0.104, n=8, axis="x")          # the axle: through the chassis, into both wheels
    p.box(YELLOW, (0, -0.105, 0.044), (0.104, 0.012, 0.014))
    p.box("metal_dark", (0, 0.058, 0.0525), (0.050, 0.096, 0.020))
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
    p.quads(glass, [common.ring_z(z, 0, 0, r, r, n=10) for z, r in [(0, 0.043)] + body], wrap=True,          # one outward layer: see-through
            away_from=(0, 0, 0.110))
    p.poly(glass, common.ring_z(0.0, 0, 0, 0.043, 0.043, n=10), facing=(0, 0, -1))
    heads = {
        "daisy_high": (0.000, 0.000, 0.424),
        "daisy_low": (-0.036, -0.030, 0.345),
        "tulip_left": (-0.040, 0.030, 0.370),
        "tulip_right": (0.038, -0.012, 0.362),
        "pompom": (0.022, 0.050, 0.392),
        "tulip_front": (0.008, -0.052, 0.318),
    }
    for k, (x, y, z) in enumerate(heads.values()):
        a = radians(72 * k + 20)
        foot = (0.022 * cos(a), 0.022 * sin(a), 0.001)
        neck = (x * 0.18, y * 0.18, 0.215)
        tube(p, LEAF, [foot, neck, (x, y + 0.006, z + 0.004)], 0.0017, n=3)
    _daisy(p, *heads["daisy_high"], 0.036)
    _daisy(p, *heads["daisy_low"], 0.030)
    _tulip(p, *heads["tulip_left"])
    _tulip(p, *heads["tulip_right"])
    _tulip(p, *heads["tulip_front"])
    blob(p, "cloth_red", heads["pompom"], (0.030, 0.030, 0.030), n=8)
    for tip, mid in (((-0.068, -0.012, 0.300), (-0.030, -0.014, 0.278)), ((0.066, 0.016, 0.292), (0.030, 0.008, 0.268))):
        tube(p, LEAF, [(0, 0, 0.222), mid, tip], [0.002, 0.010, 0.001], n=4)
    return p


# The fish bowl's glass from the foot to the rim: (height, radius). Everything in it takes its width from here.
BOWL = [(0.0, 0.070), (0.022, 0.101), (0.058, 0.125), (0.096, 0.130), (0.132, 0.120), (0.166, 0.098), (0.186, 0.088), (0.200, 0.094)]
BOWL_SIDES = 14


def _inside_bowl(z, gap=0.003):
    """The radius of the bowl at height z, less a gap."""
    for (z0, r0), (z1, r1) in zip(BOWL, BOWL[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0) - gap
    raise ValueError(f"the bowl has no height {z}")


@piece("petcare", "FishBowl")
def fish_bowl():
    """Parts (m): glass 0.26 across and 0.20 high, standing on the floor; lip, a ring round the glass's top edge; gravel, 0.030 deep on the
    glass's foot, heaped at the back; water, a line round its edge at 0.160, 0.005 deep and 0.012 wide; five stones and a plant of five leaves, rooted in the gravel along
    the back. Within 0.082 of the middle, between 0.05 and 0.155 high, nothing stands: the goldfish at 0.62 of its size, its lowest point at 0.078, swims
    round there on a circle of 0.040."""
    p = Prop("GD_FishBowl_01")

    def ring(z, r):
        return common.ring_z(z, 0, 0, r, r, n=BOWL_SIDES)
    p.quads("clear_glass", [ring(z, r) for z, r in BOWL], wrap=True, away_from=(0, 0, 0.100))                # one outward layer: see-through
    p.poly("clear_glass", ring(0.0, BOWL[0][1]), facing=(0, 0, -1))
    top, rim = BOWL[-1]
    edge = [Vector(v) for v in ring(top, rim)]
    tube(p, "glass", edge + edge[:1], 0.003, n=4, cap=False)
    bed = 0.030
    p.loft_rings("trailer_teal", [ring(z, _inside_bowl(z, 0.001)) for z in (0.001, 0.022, bed)] + [
                            common.ring_z(bed + 0.008, 0, 0.030, 0.060, 0.045, n=BOWL_SIDES)])
    level = 0.160
    edge_r = _inside_bowl(level, 0.002)                                              # the water shows at its edge only: a full side or surface would gray the fish
    p.quads("clear_water", [ring(level - 0.005, _inside_bowl(level - 0.005, 0.002)), ring(level, edge_r)], wrap=True, away_from=(0, 0, level))
    p.quads("clear_water", [ring(level, edge_r), ring(level, edge_r - 0.012)], wrap=True, facing=(0, 0, 1))
    for x, y, r, colour in ((-0.075, -0.040, 0.013, "rock"), (-0.055, -0.066, 0.009, "paint_white"), (0.070, -0.050, 0.011, "concrete"),
                            (0.088, -0.018, 0.009, "paint_white"), (-0.088, 0.010, 0.010, "concrete")):
        blob(p, colour, (x, y, bed + r * 0.35), (r, r * 0.9, r * 0.75), n=6, rings=2)
    out = 0.094                                                                     # the leaves stand along the back, out of the fish's way
    for k, (turn, tall) in enumerate(((58, 0.082), (74, 0.108), (91, 0.118), (107, 0.096), (123, 0.072))):
        a0, a1 = radians(turn), radians(turn + (4 if k % 2 else -5))
        tube(p, LEAF, [(out * cos(a0), out * sin(a0), bed - 0.002), (out * cos(a1), out * sin(a1), bed + tall * 0.5),
                       ((out + 0.003) * cos(a0), (out + 0.003) * sin(a0), bed + tall)], [0.004, 0.006, 0.0008], n=4)
    return p
