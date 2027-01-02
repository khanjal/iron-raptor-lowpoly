"""Things on the pavement that belong to one city: stairs to the trains, a café terrace, a food cart, a market stall, flags; about 400 triangles each.

Run:  blender --python art/scripts/street_corners.py
Sizes and parts are in docs/assets/briefs/streets-abroad.md. Front -Y, origin in the middle on the ground, one mesh each, nothing moves. Every sign,
flag and board is blank.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from facade_kit import AMBER, BLACK, CREAM, DARK, GREY, STEEL

PIECES, piece = lib.registry()
WHITE, RED, IRON, CONCRETE, WOOD, LEAF = "enamel_white", "label_red", "pine", "concrete", "crust", "plant_green"
YELLOW, BLUE, LAWN = "paint_yellow", "truck_blue", "tractor_green"
SIDES = (-1, 1)


def stairwell(p, wide, deep, kerb):
    """A way down from the pavement, open at the front, as a far view needs it: a kerb round three sides, and treads that lie flat and get darker."""
    x, y, t = wide / 2, deep / 2, 0.22
    for s in SIDES:
        a, b = sorted((s * x, s * (x - t)))
        lib.block(p, kerb, (a, -y, 0.0), (b, y, 0.2))
    lib.block(p, kerb, (t - x, y - t, 0.0), (x - t, y, 0.2))
    paints = (CONCRETE, GREY, CONCRETE, "office_dark", DARK, "rubber", BLACK)
    run = (deep - t) / len(paints)
    for k, paint in enumerate(paints):
        lib.block(p, paint, (t - x, -y + run * k, 0.0), (x - t, -y + run * (k + 1), 0.06 - 0.005 * k))


def fence(p, colour, ends, posts, high, corners=True):
    """A railing on a kerb from one end to the other: posts, a hand rail, and a foot rail."""
    (x0, y0), (x1, y1) = ends
    for k in range(posts) if corners else range(1, posts - 1):
        f = k / (posts - 1)
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        lib.rod(p, colour, (x, y, 0.18), (x, y, high), 0.04, n=3)
    for z in (0.34, high - 0.04):
        lib.rod(p, colour, (x0, y0, z), (x1, y1, z), 0.04, n=3)


@piece("MetroStairs")
def metro_stairs():
    """The stairs to a metro station in Paris: a stone kerb with a green iron railing round three sides, and two curved stems with an amber lamp each that hold a blank sign."""
    p = lib.Prop("GR_MetroStairsFar_01")
    wide, deep = 3.2, 6.4
    stairwell(p, wide, deep, CREAM)
    x, y = wide / 2 - 0.11, deep / 2 - 0.11
    for s in SIDES:
        fence(p, IRON, ((s * x, -y), (s * x, y)), 4, 1.15)
        for k in range(3):                                                   # a shield in every field of the railing
            at = -y + 2 * y * (k + 0.5) / 3
            lib.block(p, IRON, (s * x - 0.02, at - 0.6, 0.36), (s * x + 0.02, at + 0.6, 0.95))
        stem = [(s * x, 1.1), (s * (x + 0.06), 2.0), (s * (x - 0.05), 2.9), (s * (x - 0.3), 3.5)]
        for (a, low), (b, high) in zip(stem, stem[1:]):
            lib.rod(p, IRON, (a, -y, low), (b, -y, high + 0.02), 0.06, n=4)
        lib.lathe(p, AMBER, [(3.3, 0.05), (3.48, 0.16), (3.66, 0.14), (3.82, 0.0)], centre=(s * (x - 0.38), -y), n=6)
    fence(p, IRON, ((-x, y), (x, y)), 3, 1.15, False)
    lib.block(p, IRON, (-x, -y - 0.05, 2.5), (x, -y + 0.05, 3.15))
    lib.block(p, YELLOW, (-x + 0.2, -y - 0.07, 2.6), (x - 0.2, -y + 0.07, 3.05))
    return p


@piece("SubwayStairs")
def subway_stairs():
    """The stairs to a subway station in New York: a plain dark green railing with two rails, a globe lamp on each front post and a blank black board at the back."""
    p = lib.Prop("GR_SubwayStairsFar_01")
    wide, deep = 2.6, 5.6
    stairwell(p, wide, deep, CONCRETE)
    x, y = wide / 2 - 0.11, deep / 2 - 0.11
    for s in SIDES:
        fence(p, IRON, ((s * x, -y), (s * x, y)), 6, 1.25)
        lib.block(p, IRON, (s * x - 0.07, -y - 0.07, 0.18), (s * x + 0.07, -y + 0.07, 2.3))
        lib.lathe(p, "glow_green", [(2.28, 0.1), (2.36, 0.19), (2.5, 0.19), (2.6, 0.1)], centre=(s * x, -y), n=6)
        lib.lathe(p, WHITE, [(2.24, 0.06), (2.29, 0.11)], centre=(s * x, -y), n=6)
    fence(p, IRON, ((-x, y), (x, y)), 4, 1.25, False)
    lib.block(p, BLACK, (-x, y - 0.06, 1.3), (x, y + 0.06, 1.95))
    for s in SIDES:
        lib.block(p, IRON, (s * (x - 0.15) - 0.03, y - 0.03, 1.2), (s * (x - 0.15) + 0.03, y + 0.03, 1.32))
    return p


def parasol(p, at, colour, high=2.5, r=1.0):
    """A parasol whose pole goes down through the middle of a table."""
    lib.rod(p, WOOD, (*at, 0.7), (*at, high - 0.05), 0.03, n=3)
    lib.lathe(p, colour, [(high - 0.55, r), (high - 0.42, r), (high, 0.0)], centre=at, n=6)


@piece("CafeTerrace")
def cafe_terrace():
    """The terrace of a café: three round tables with two cane chairs each, a parasol through the two outer ones and two boxes of green plants to close it off."""
    p = lib.Prop("GR_CafeTerraceFar_01")
    for k in range(3):
        x = 1.9 * (k - 1)
        lib.lathe(p, DARK, [(0.0, 0.22), (0.04, 0.05), (0.7, 0.05)], centre=(x, 0.0), n=4)
        lib.lathe(p, WHITE, [(0.69, 0.34), (0.74, 0.34)], centre=(x, 0.0), n=8)
        for s in SIDES:
            lib.block(p, WOOD, (x + s * 0.62 - 0.2, -0.2, 0.42), (x + s * 0.62 + 0.2, 0.2, 0.47))
            a, b = sorted((x + s * 0.78, x + s * 0.82))
            lib.block(p, WOOD, (a, -0.2, 0.0), (b, 0.2, 0.9))                # the back and its legs in one
            a, b = sorted((x + s * 0.43, x + s * 0.47))
            lib.block(p, WOOD, (a, -0.18, 0.0), (b, 0.18, 0.43))
    for s in SIDES:
        parasol(p, (s * 1.9, 0.0), RED)
        a, b = sorted((s * 2.95, s * 3.3))
        lib.block(p, IRON, (a, -0.8, 0.0), (b, 0.8, 0.5))
        lib.block(p, LEAF, (a + 0.05, -0.75, 0.49), (b - 0.05, 0.75, 0.95))
    return p


@piece("FoodCart")
def food_cart():
    """A steel food cart of New York under a large green and white umbrella: two bicycle wheels, lids over the pans, a shelf with bottles."""
    p = lib.Prop("GR_FoodCartFar_01")
    lib.block(p, STEEL, (-0.9, -0.4, 0.45), (0.9, 0.4, 1.05))
    for y in (-0.405, 0.405):
        lib.block(p, "label_blue", (-0.84, y - 0.01, 0.55), (0.84, y + 0.01, 0.95))
    lib.block(p, STEEL, (-1.15, -0.46, 1.04), (0.9, 0.46, 1.09))
    for k in range(3):
        lib.block(p, GREY, (-0.75 + 0.5 * k, -0.3, 1.08), (-0.33 + 0.5 * k, 0.25, 1.17))
    for k, paint in enumerate((RED, AMBER, RED, WHITE)):
        lib.lathe(p, paint, [(1.08, 0.04), (1.28, 0.04), (1.34, 0.015)], centre=(-1.05 + 0.02 * (k % 2), -0.3 + 0.2 * k), n=5)
    for s in SIDES:
        a, b = (-0.35, s * 0.42), (-0.35, s * 0.47)
        lib.rod(p, "rubber", (a[0], a[1], 0.3), (b[0], b[1], 0.3), 0.3, n=12)
        lib.rod(p, STEEL, (a[0], a[1], 0.3), (b[0], s * 0.485, 0.3), 0.08, n=6)
    lib.block(p, DARK, (-0.4, -0.42, 0.26), (-0.3, 0.42, 0.46))
    for s in SIDES:
        lib.block(p, DARK, (0.74, s * 0.3 - 0.03, 0.0), (0.8, s * 0.3 + 0.03, 0.46))
        lib.rod(p, DARK, (0.88, s * 0.3, 0.95), (1.25, s * 0.3, 1.0), 0.025, n=4)
    lib.rod(p, DARK, (1.25, -0.33, 1.0), (1.25, 0.33, 1.0), 0.03, n=4)
    lib.rod(p, WHITE, (-0.29, 0.0, 1.05), (-0.29, 0.0, 2.5), 0.03, n=5)
    rings = [[(-0.29 + r * cos(pi * k / 4), r * sin(pi * k / 4), z) for k in range(8)] for z, r in ((2.05, 1.07), (2.17, 1.07), (2.6, 0.02))]
    inlay.shell(p, rings, lambda band, k: LAWN if k % 2 else WHITE, (LAWN, LAWN))
    return p


@piece("NewsBoxes")
def news_boxes():
    """Four newspaper boxes in a row on an American pavement, each in its own color on a post, with a dark window and a coin slot."""
    p = lib.Prop("GR_NewsBoxesFar_01")
    for k, paint in enumerate((BLUE, RED, YELLOW, "book_green")):
        x = 0.56 * (k - 1.5)
        lib.block(p, DARK, (x - 0.2, -0.18, 0.0), (x + 0.2, 0.18, 0.05))
        lib.block(p, DARK, (x - 0.05, -0.05, 0.04), (x + 0.05, 0.05, 0.5))
        lib.block(p, paint, (x - 0.24, -0.2, 0.48), (x + 0.24, 0.2, 1.1))
        lib.skin(p, paint, [[(x - 0.24, -0.06, 1.09), (x + 0.24, -0.06, 1.09), (x + 0.24, 0.2, 1.09), (x - 0.24, 0.2, 1.09)],
                            [(x - 0.24, 0.0, 1.27), (x + 0.24, 0.0, 1.27), (x + 0.24, 0.2, 1.27), (x - 0.24, 0.2, 1.27)]])
        lib.block(p, "screen", (x - 0.19, -0.215, 0.66), (x + 0.19, -0.19, 1.04))
        lib.block(p, "paper", (x - 0.15, -0.225, 0.7), (x + 0.15, -0.21, 0.88))
        lib.block(p, STEEL, (x + 0.08, -0.07, 1.13), (x + 0.16, -0.01, 1.2))
    return p


@piece("MarketStall")
def market_stall():
    """A street market stall of London: a wooden table of fruit in boxes under a striped canvas roof on four poles."""
    p = lib.Prop("GR_MarketStallFar_01")
    x, y = 1.35, 0.85
    for s in SIDES:
        for t, high in ((-1, 2.05), (1, 2.4)):
            lib.block(p, STEEL, (s * x - 0.03, t * y - 0.03, 0.0), (s * x + 0.03, t * y + 0.03, high))
    lib.block(p, WOOD, (-x, -0.7, 0.72), (x, 0.3, 0.8))
    lib.block(p, IRON, (-x + 0.04, -0.66, 0.0), (x - 0.04, 0.24, 0.74))       # a cloth all round, down to the pavement
    fruit = (RED, "food_orange", "apple_green", YELLOW, "grape_purple", "apple_green", RED, "food_orange")
    for k, paint in enumerate(fruit):
        u, v = -x + 0.1 + 0.64 * (k % 4), -0.66 + 0.48 * (k // 4)
        z = 0.79 + 0.12 * (k // 4)
        lib.block(p, "wood_light", (u, v, 0.79), (u + 0.58, v + 0.44, z + 0.14))
        lib.skin(p, paint, [[(u + a, v + b, z + 0.13) for a, b in ((0.04, 0.04), (0.54, 0.04), (0.54, 0.4), (0.04, 0.4))],
                            [(u + a, v + b, z + 0.24) for a, b in ((0.14, 0.12), (0.44, 0.12), (0.44, 0.32), (0.14, 0.32))]])
    for k in range(8):                                                       # the canvas, strip by strip, with a hanging edge at the front
        a, b = -1.55 + 3.1 * k / 8, -1.55 + 3.1 * (k + 1) / 8
        outline = [(-1.15, 1.72), (-1.11, 1.72), (-1.09, 1.94), (1.08, 2.41), (1.08, 2.47), (-1.15, 2.0)]
        lib.skin(p, WHITE if k % 2 else "roof_green", [[(q, v, z) for v, z in outline] for q in (a, b)])
    return p


@piece("CrossingBeacon")
def crossing_beacon():
    """The beacon of a zebra crossing in London: a pole in black and white rings with a lit amber globe on it."""
    p = lib.Prop("GR_CrossingBeaconFar_01")
    lib.lathe(p, DARK, [(0.0, 0.14), (0.06, 0.12)], n=8)
    edges = [0.05 + 0.36 * k for k in range(8)]
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        lib.lathe(p, WHITE if k % 2 else BLACK, [(a, 0.055), (b, 0.055)], n=8)
    lib.lathe(p, DARK, [(edges[-1] - 0.01, 0.075), (edges[-1] + 0.06, 0.075)], n=8)
    z = edges[-1] + 0.05
    lib.lathe(p, AMBER, [(z, 0.07), (z + 0.07, 0.15), (z + 0.17, 0.18), (z + 0.27, 0.15), (z + 0.35, 0.0)], n=10)
    return p


@piece("ShopFlags")
def shop_flags():
    """Three tall narrow flags before a shop in Tokyo, blank, in red, white and blue, each on a pole with a cross arm in a water-filled foot."""
    p = lib.Prop("GR_ShopFlagsFar_01")
    for k, paint in enumerate((RED, WHITE, "label_blue")):
        x = k - 0.91                                                         # the foot stands off to the left, the flag makes up for it
        lib.lathe(p, WHITE, [(0.0, 0.2), (0.14, 0.2), (0.2, 0.08)], centre=(x - 0.3, 0.0), n=8)
        lib.rod(p, GREY, (x - 0.3, 0.0, 0.15), (x - 0.3, 0.0, 2.52), 0.02, n=4)
        lib.rod(p, GREY, (x - 0.32, 0.0, 2.45), (x + 0.32, 0.0, 2.45), 0.035, n=4)
        strips = [[(x - 0.29 + 0.6 * j / 3, y + s * 0.006, z) for j, y in enumerate((0.0, -0.03, 0.025, 0.0))] for s in (-1, 1) for z in (0.65, 2.45)]
        lib.skin(p, paint, [[a[j], b[j], d[j], c[j]] for j in range(4) for a, b, c, d in (strips,)])
        for v in (0.9, 1.5, 2.1):                                            # the loops that hold it to the pole
            lib.block(p, GREY, (x - 0.325, -0.025, v), (x - 0.275, 0.025, v + 0.05))
    return p


@piece("StoneLantern")
def stone_lantern():
    """A stone lantern of a Japanese temple: a six-sided foot and post, a fire box with a lit opening to every side and a wide roof with a bud on it."""
    p = lib.Prop("GR_StoneLanternFar_01")
    n, turn = 6, pi / 6
    lib.lathe(p, "rock", [(0.0, 0.48), (0.16, 0.48), (0.24, 0.36), (0.32, 0.36), (0.36, 0.17), (0.8, 0.15), (1.2, 0.17), (1.26, 0.3), (1.36, 0.38), (1.44, 0.38)], n=n, phase=turn)
    lib.lathe(p, "rock", [(1.43, 0.27), (1.84, 0.27)], n=n, phase=turn)
    for k in range(n):
        a = pi / 3 * k + turn + pi / 6
        reach = 0.27 * cos(pi / 6)
        c, s = cos(a), sin(a)
        lib.skin(p, "glow_warm", [[(far * c - w * s, far * s + w * c, z) for w, z in ((-0.08, 1.52), (0.08, 1.52), (0.08, 1.76), (-0.08, 1.76))]
                                  for far in (reach - 0.02, reach + 0.012)])
    lib.lathe(p, "rock", [(1.83, 0.3), (1.86, 0.56), (1.94, 0.58), (2.1, 0.3), (2.22, 0.13), (2.26, 0.15), (2.36, 0.15), (2.52, 0.0)], n=n, phase=turn)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
