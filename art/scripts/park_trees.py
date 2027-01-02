"""Trees for parks and avenues far off, each known by its outline and color: weeping willow, cherry in blossom, maple in autumn, ginkgo, poplar, a bare tree.

Run:  blender --python art/scripts/park_trees.py
Sizes and parts are in docs/assets/briefs/park.md. Origin at the foot of the trunk, one mesh each, no front.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from park_kit import lump

PIECES, piece = lib.registry()
BARK = "bark"


def trunk(p, colour, points, thick, limbs=()):
    """A trunk along `points`, and limbs as (where it starts, where it ends) that taper from half its thickness."""
    lib.sweep(p, colour, points, [thick * f for f in (1.0, 0.7, 0.4)[:len(points)]], n=5)
    for a, b in limbs:
        lib.sweep(p, colour, [a, b], [thick * 0.45, thick * 0.2], n=3)


@piece("Willow")
def willow():
    """A weeping willow for the edge of a pond: a round head on a short thick trunk, and curtains of thin twigs that hang almost to the ground."""
    p = lib.Prop("NT_WillowFar_01")
    light, dark = "corn_leaf", "corn_green"
    trunk(p, BARK, [(0, 0, 0), (0, 0, 3.0), (0.3, 0.1, 7.5)], 0.5, [((0.1, 0, 2.8), (-2.6, 0.8, 7.0)), ((0.1, 0, 3.0), (2.4, -1.4, 7.2)), ((0.1, 0, 3.0), (0.6, 2.6, 7.2))])
    for k, (x, y, z, wide, tall) in enumerate(((-2.4, 0.9, 8.2, 2.9, 2.0), (2.2, -1.5, 8.4, 2.8, 2.0), (0.7, 2.4, 8.3, 2.8, 2.0), (-0.8, -2.2, 8.0, 2.7, 1.9), (0.1, 0.1, 9.9, 2.6, 1.7))):
        lump(p, light if k % 2 else dark, (x, y, z), wide, tall, k)
    for k in range(19):
        a = 2 * pi * k / 19
        low = (0.9, 2.6, 1.5, 3.1, 1.9)[k % 5]
        rows = ((3.6, 8.7, 0.6), (5.0 + 0.3 * (k % 2), 7.9, 0.95), (5.7 + 0.4 * (k % 2), 5.0, 0.8), (5.7 + 0.4 * (k % 2), low, 0.15))
        lib.skin(p, light if k % 2 else dark, [[((r + d) * cos(a) - t * w * sin(a), (r + d) * sin(a) + t * w * cos(a), z) for d, t in ((-0.25, 0), (0.0, 1), (0.25, 0), (0.0, -1))] for r, z, w in rows])
    return p


@piece("CherryBlossom")
def cherry_blossom():
    """A cherry tree in full blossom: a short dark trunk that forks low, and a wide flat crown of pink clouds."""
    p = lib.Prop("NT_CherryBlossomFar_01")
    ends = [(-2.7, 0.8, 5.3), (2.6, 1.0, 5.5), (0.5, -2.7, 5.2), (-0.3, 2.8, 5.4), (0.2, 0.1, 6.3)]
    trunk(p, "dark_brown", [(0, 0, 0), (0, 0, 2.0)], 0.36, [((0, 0, 1.8), e) for e in ends])
    for k, (x, y, z) in enumerate(ends):
        lump(p, ("pink", "fabric_pink")[k % 2], (x, y, z + 0.5), 2.3, 1.45, k)
    for k, (x, y, z, wide) in enumerate(((-3.9, -1.2, 5.3, 1.3), (3.7, -1.3, 5.6, 1.4), (1.0, 0.6, 7.9, 1.7), (-1.6, -1.3, 7.2, 1.6))):
        lump(p, ("fabric_pink", "pink")[k % 2], (x, y, z), wide, wide * 0.75, k + 0.4)
    for a, b in ((ends[0], (-3.9, -1.2, 5.0)), (ends[1], (3.7, -1.3, 5.3))):
        lib.sweep(p, "dark_brown", [a, b], [0.09, 0.05], n=3)
    return p


@piece("MapleAutumn")
def maple_autumn():
    """A maple in autumn: an even round crown in orange, red and yellow over a clear trunk."""
    p = lib.Prop("NT_MapleAutumnFar_01")
    trunk(p, BARK, [(0, 0, 0), (0, 0, 2.8), (0.1, 0, 7.0)], 0.3, [((0, 0, 2.5), (-1.7, 0.6, 5.2)), ((0, 0, 2.7), (1.7, -0.6, 5.4))])
    crown = ((-1.9, 0.8, 5.0, 2.2, 1.7, "basket_orange"), (1.9, 0.6, 5.3, 2.2, 1.8, "food_orange"), (0.1, -1.9, 4.9, 2.2, 1.7, "terracotta"), (0.1, 2.0, 5.6, 2.0, 1.6, "terracotta"),
             (-0.7, 0.1, 7.6, 2.3, 1.9, "food_orange"), (0.9, -0.3, 8.7, 1.7, 1.7, "basket_orange"))
    for k, (x, y, z, wide, tall, colour) in enumerate(crown):
        lump(p, colour, (x, y, z), wide, tall, k)
    return p


@piece("Ginkgo")
def ginkgo():
    """A ginkgo of an avenue in autumn: tall and narrow, bright yellow, with its boughs in steps up a straight trunk."""
    p = lib.Prop("NT_GinkgoFar_01")
    trunk(p, "wood_grey", [(0, 0, 0), (0, 0, 5.0), (0, 0, 12.0)], 0.28, [((0, 0, 3.4), (-1.5, 0.3, 5.0)), ((0, 0, 3.6), (1.5, -0.3, 5.2))])
    for k, (r, z, wide, tall) in enumerate(((1.25, 5.0, 1.9, 1.5), (1.25, 5.3, 1.9, 1.5), (1.15, 7.2, 1.8, 1.5), (1.15, 7.5, 1.7, 1.5), (0.75, 9.4, 1.6, 1.5), (0.6, 9.8, 1.5, 1.5), (0.0, 12.1, 1.2, 1.9))):
        a = k * pi + 0.9 * (k // 2)
        lump(p, ("paint_yellow", "banana_yellow")[k % 2], (r * cos(a), r * sin(a), z), wide, tall, k)
    return p


@piece("Poplar")
def poplar():
    """A poplar: a green flame 18 m tall and no wider than a car is long, for rows along a river or an avenue."""
    p = lib.Prop("NT_PoplarFar_01")
    trunk(p, BARK, [(0, 0, 0), (0, 0, 3.0)], 0.3)
    for k, (x, y, rows) in enumerate(((0.0, 0.0, ((1.5, 0.7), (4.5, 1.65), (9.5, 1.6), (14.5, 0.95), (18.0, 0.08))), (0.75, 0.35, ((2.0, 0.5), (5.0, 1.1), (9.0, 1.15), (13.0, 0.4))),
                                      (-0.7, -0.45, ((1.8, 0.5), (5.5, 1.2), (10.5, 1.05), (14.2, 0.35))))):
        lib.lathe(p, ("plant_green", "leaf_dark", "grass")[k], rows, centre=(x, y), n=7, phase=k)
    return p


def boughs(p, start, turn, lean, long, thick, level):
    """A bough and, on it, smaller ones: each level has three that fork off and are 0.6 as long."""
    x, y, z = start
    end = (x + long * lean * cos(turn), y + long * lean * sin(turn), z + long * (1 - lean * lean) ** 0.5)
    lib.sweep(p, BARK, [start, end], [thick, thick * 0.45], n=3 if level else 4)
    if level == 2:
        return
    for k, share in enumerate((0.45, 0.7, 0.97)):
        at = tuple(a + (b - a) * share for a, b in zip(start, end))
        boughs(p, at, turn + (k - 1) * 1.15 + 0.3 * level, min(0.9, lean * 0.75 + 0.22), long * 0.6, thick * 0.5, level + 1)


@piece("BareTree")
def bare_tree():
    """A tree without leaves for winter: a trunk, five boughs, and two sizes of branches on each."""
    p = lib.Prop("NT_BareTreeFar_01")
    lib.sweep(p, BARK, [(0, 0, 0), (0, 0, 2.6), (0.15, 0.05, 5.4)], [0.3, 0.22, 0.13], n=5)
    for k in range(5):
        boughs(p, (0.03 * k, 0.01 * k, 2.3 + 0.75 * k), 2.4 * k, 0.72 - 0.13 * k, 3.9 - 0.25 * k, 0.15, 0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
