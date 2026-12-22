"""Goals and nets drawn again from scratch: basketball hoop, hockey and soccer goals, tennis and volleyball nets.

Run through tools/build_site_assets.py, group "fresh_nets". Every net is thin three-sided cords you can see between.
"""

from math import cos, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, skin, sweep

WHITE = "label_white"
IRON = "metal_dark"
STEEL = "metal_galv"
BLACK = "black"
ORANGE = "basket_orange"
RED = "cloth_red"

PIECES, piece = lib.registry()


def cord(p, colour, points, radius):
    sweep(p, colour, points, radius, n=3)


def lerp(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def mesh(p, colour, corners, across, down, radius):
    """A square-knotted net over the four-cornered patch (top left, top right, bottom right, bottom left): the cords inside its edges."""
    a, b, c, d = corners
    for k in range(1, across):
        cord(p, colour, [lerp(a, b, k / across), lerp(d, c, k / across)], radius)
    for k in range(1, down):
        cord(p, colour, [lerp(a, d, k / down), lerp(b, c, k / down)], radius * 0.8)     # thinner, so no faces are shared at the knots


def goal_frame(p, colour, half, profile, radius):
    """The tubes of a goal: two posts and a crossbar at the mouth, and the side profile of sloping roof, back and ground bars."""
    height = profile[0][1]
    for s in (-1, 1):
        x = s * half
        sweep(p, colour, [(x, 0, 0), (x, 0, height)], radius, n=8)
        sweep(p, colour, [(x, y, z) for y, z in profile] + [(x, 0, radius)], radius * 0.6, n=6)
    sweep(p, colour, [(-half - radius, 0, height), (half + radius, 0, height)], radius, n=8)
    for y, z in profile[1:]:
        sweep(p, colour, [(-half, y, z), (half, y, z)], radius * 0.6, n=6)


def goal_net(p, half, height, depth, back, cells):
    """The sloping roof, the back and the two sides."""
    edge = [(0, height), (depth * 0.42, height), (depth, back), (depth, 0.03)]
    wide = max(2, round(2 * half / cells))
    for (y0, z0), (y1, z1) in zip(edge, edge[1:]):
        rows = max(1, round(((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5 / cells))
        mesh(p, WHITE, [(-half, y0, z0), (half, y0, z0), (half, y1, z1), (-half, y1, z1)], wide, rows, 0.0048)
    levels, columns = round(height / cells), max(2, round(depth / cells))
    for s in (-1, 1):
        x = s * half
        for k in range(1, levels):
            z = height * k / levels
            far = min(depth, depth * 0.42 + depth * 0.58 * (height - z) / (height - back))
            cord(p, WHITE, [(x, 0, z), (x, far, z)], 0.0048)
        for k in range(1, columns):
            y = depth * k / columns
            top = min(height, height - (height - back) * (y - depth * 0.42) / (depth * 0.58))
            cord(p, WHITE, [(x, y, 0.03), (x, y, top)], 0.004)


def goal(p, colour, half, height, depth, back, radius, cells):
    """A goal's tube frame (mouth at y = 0, facing -Y) and its net."""
    goal_frame(p, colour, half, [(0, height), (depth * 0.42, height), (depth, back), (depth, radius)], radius)
    goal_net(p, half, height, depth, back, cells)


@piece("SoccerGoal")
def soccer_goal():
    p = Prop("GS_SoccerGoal_01")
    goal(p, "paint_white", 1.83, 1.83, 1.22, 0.9, 0.05, 0.22)
    return p


def arc(half, depth, z, steps=14):
    """A rounded back line from one post to the other, `depth` behind the mouth: a flattened half oval."""
    points = []
    for k in range(steps + 1):
        a = pi * k / steps
        c, s = cos(a), sin(a)
        points.append((-half * abs(c) ** 0.6 * (1 if c > 0 else -1), depth * s ** 0.6, z))
    return points


@piece("HockeyGoal")
def hockey_goal():
    """A hockey goal: red posts and crossbar, a rounded base and a shallower rounded top frame, the net hung between them."""
    p = Prop("GS_HockeyGoal_01")
    half, height, radius = 0.915, 1.22, 0.035
    for s in (-1, 1):
        sweep(p, RED, [(s * half, 0, 0), (s * half, 0, height)], radius, n=8)
    sweep(p, RED, [(-half - radius, 0, height), (half + radius, 0, height)], radius, n=8)
    ground, top = arc(half, 0.95, radius * 0.6), arc(half, 0.45, height)
    sweep(p, RED, ground, radius * 0.6, n=6)
    sweep(p, RED, top, radius * 0.6, n=6)
    sweep(p, RED, [top[7], ground[7]], radius * 0.45, n=6)
    for k in range(1, len(ground) - 1):
        if k != 7:                                                          # the middle strut stands there
            cord(p, WHITE, [top[k], ground[k]], 0.0045)
        cord(p, WHITE, [(top[k][0], 0, height), top[k]], 0.0045)
    for level in range(1, 7):
        t = level / 7
        cord(p, WHITE, [tuple(a + (b - a) * t for a, b in zip(low, high)) for low, high in zip(ground, top)], 0.0042)
    for y in (0.15, 0.3):
        cord(p, WHITE, [(-half * 0.93, y, height), (half * 0.93, y, height)], 0.0042)
    return p


@piece("TennisNet")
def tennis_net():
    """Posts with winders, a sagging white headband, black netting, a centre strap and a bottom tape."""
    p = Prop("GS_TennisNet_01")
    half = 6.4
    top = lambda x: 0.914 + (1.07 - 0.914) * (x / half) ** 2
    xs = [-half + half * i / 6 for i in range(13)]
    for s in (-1, 1):
        lathe(p, IRON, [(0.0, 0.04), (1.05, 0.04), (1.075, 0.025)], centre=(s * half, 0), n=10)
        block(p, IRON, (s * half - 0.032, -0.04, 0.72), (s * half + 0.032, -0.012, 0.86), cut=0.006)
    skin(p, WHITE, [[(x, v, top(x) + w) for v, w in ((-0.014, -0.07), (0.014, -0.07), (0.014, 0.0), (-0.014, 0.0))] for x in xs])
    for k in range(1, 72):
        x = -half + 2 * half * k / 72
        cord(p, BLACK, [(x, 0, 0.05), (x, 0, top(x) - 0.06)], 0.0045)
    for k in range(1, 8):
        f = k / 8
        cord(p, BLACK, [(x, 0, 0.05 + (top(x) - 0.12) * f) for x in xs], 0.0045)
    block(p, WHITE, (-half, -0.008, 0.035), (half, 0.008, 0.065))
    block(p, WHITE, (-0.027, -0.012, 0.0), (0.027, 0.012, 0.9))
    return p


@piece("VolleyballNet")
def volleyball_net():
    """Two posts on weighted bases, the net between them with tapes top and bottom, side bands and striped antennae."""
    p = Prop("GS_VolleyballNet_01")
    half, low, high = 4.75, 1.43, 2.43
    for s in (-1, 1):
        x = s * (half + 0.4)
        prism(p, IRON, chamfered(x, 0, 0.25, 0.25, 0.08), 0.0, 0.06, bevel=0.015)
        lathe(p, STEEL, [(0.05, 0.05), (1.3, 0.05)], centre=(x, 0), n=10)
        lathe(p, STEEL, [(1.28, 0.038), (2.55, 0.038), (2.575, 0.022)], centre=(x, 0), n=10)
        for z in (low + 0.025, high - 0.035):
            cord(p, BLACK, [(s * half, 0, z), (x, 0, z)], 0.012)
        block(p, WHITE, (s * half - 0.025, -0.012, low), (s * half + 0.025, 0.012, high))
        for k in range(18):                                        # a 1.8 m antenna in 10 cm bands, from the net's foot to 80 cm above it
            z = low + k * 0.1
            lathe(p, RED if k % 2 else WHITE, [(z, 0.007), (z + 0.1, 0.007)], centre=(s * half, -0.018), n=4)
    block(p, WHITE, (-half, -0.011, high - 0.07), (half, 0.011, high))
    block(p, WHITE, (-half, -0.01, low), (half, 0.01, low + 0.05))
    mesh(p, BLACK, [(-half, 0, high - 0.07), (half, 0, high - 0.07), (half, 0, low + 0.05), (-half, 0, low + 0.05)], 68, 7, 0.0048)
    return p


@piece("BasketballHoop")
def basketball_hoop():
    """A driveway hoop: a weighted base, a bent pole, a glass backboard you see the braces through, an orange rim and a diamond net."""
    p = Prop("GS_BasketballHoop_01")
    prism(p, "concrete", chamfered(0, 1.25, 0.5, 0.5, 0.18), 0.0, 0.25, bevel=0.05)
    lathe(p, IRON, [(0.22, 0.11), (0.34, 0.09), (0.38, 0.065)], centre=(0, 1.25), n=10)
    sweep(p, IRON, [(0, 1.25, 0.3), (0, 1.25, 3.2), (0, 1.15, 3.55), (0, 0.9, 3.72), (0, 0.515, 3.62)], 0.065, n=8)
    sweep(p, IRON, [(0, 1.22, 2.9), (0, 0.515, 3.2)], 0.045, n=6)
    y = 0.5
    block(p, "clear_glass", (-0.89, y - 0.012, 2.93), (0.89, y + 0.012, 3.94))
    frame(p, WHITE, chamfered(0, 3.435, 0.92, 0.535, 0.02), chamfered(0, 3.435, 0.875, 0.49, 0.01), y - 0.025, y + 0.025, plane="y")
    frame(p, RED, chamfered(0, 3.3, 0.3, 0.23, 0.005), chamfered(0, 3.3, 0.265, 0.195, 0.004), y - 0.022, y - 0.011, plane="y")
    block(p, ORANGE, (-0.09, 0.3, 3.01), (0.09, y - 0.0105, 3.075))
    cy, radius, rim = 0.09, 0.23, 3.05
    ring = lambda r, z, turn: [(r * cos(2 * pi * (k + turn) / 12), cy + r * sin(2 * pi * (k + turn) / 12), z) for k in range(12)]
    sweep(p, ORANGE, ring(radius, rim, 0), 0.016, n=6, closed=True)
    levels = [ring(radius, rim, 0), ring(0.19, rim - 0.13, 0.5), ring(0.16, rim - 0.27, 0), ring(0.15, rim - 0.4, 0.5)]
    for step, (upper, lower) in enumerate(zip(levels, levels[1:])):
        for k in range(12):
            other = (k - 1) % 12 if step % 2 == 0 else (k + 1) % 12
            cord(p, "paint_white", [upper[k], lower[k]], 0.0055)
            cord(p, "paint_white", [upper[k], lower[other]], 0.0055)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Sports")
