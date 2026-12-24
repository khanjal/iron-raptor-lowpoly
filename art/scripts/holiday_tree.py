"""A 1.5 m Christmas tree on a wooden cross stand: decorated, and bare under snow (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday_tree.py
Tiers of drooping branches, each with tufts of flat needles; baubles hang on threads under the branches. Front is -Y, stands on z = 0.
"""

from math import cos, pi, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()

WOOD, BARK, SNOW = "wood_dark", "bark", "paint_white"
TIERS = ((0.34, 0.50, 7), (0.50, 0.44, 7), (0.66, 0.37, 6), (0.82, 0.30, 6), (0.98, 0.23, 5), (1.13, 0.165, 4), (1.26, 0.11, 4))
BAUBLES = ("cloth_red", "gold", "truck_blue", "metal_galv")
LIGHTS = ("glow_amber", "glow_red", "glow_green", "glow_cyan")


def _stand(p):
    for half_x, half_y in ((0.27, 0.035), (0.035, 0.27)):
        lib.block(p, WOOD, (-half_x, -half_y, 0.0), (half_x, half_y, 0.05 if half_x > half_y else 0.049), cut=0.012)
    lib.lathe(p, WOOD, [(0.04, 0.07), (0.12, 0.058)], n=8)
    lib.lathe(p, BARK, [(0.03, 0.042), (0.7, 0.03), (1.40, 0.008)], n=6)


def _branches(rng):
    """Every branch as (root, middle, tip)."""
    out = []
    for tier, (height, reach, count) in enumerate(TIERS):
        for k in range(count):
            turn = 2 * pi * (k + 0.5 * (tier % 2)) / count + rng.uniform(-0.15, 0.15) + tier * 0.4
            way = Vector((cos(turn), sin(turn), 0))
            long = reach * rng.uniform(0.9, 1.06)
            out.append((Vector((0, 0, height + 0.11)), way * long * 0.55 + Vector((0, 0, height + 0.015)),
                        way * long + Vector((0, 0, height - 0.015 + rng.uniform(-0.012, 0.02)))))
    return out


def _foliage(p, branches, rng):
    for root, middle, tip in branches:
        lib.sweep(p, BARK, [root, middle, tip], [0.013, 0.009, 0.004], n=3)
        out = (tip - middle).normalized()
        size = min(0.13, 0.05 + tip.to_2d().length * 0.2)
        for at, count in ((root.lerp(middle, 0.6), 4), (middle.lerp(tip, 0.25), 3), (middle.lerp(tip, 0.75), 4)):
            hol.needles(p, at, out + Vector((0, 0, -0.1)), rng, (size, size * 0.3), count=count, spread=0.95)
    for height, reach, _ in TIERS:                              # a dark heart, so that nobody looks through the tree
        lib.lathe(p, "pine", [(height - 0.01, reach * 0.34), (height + 0.17, 0.02)], n=6)
    hol.needles(p, (0, 0, 1.33), (0, 0, 1), rng, (0.11, 0.032), count=5, spread=0.7)


def _bauble(p, hang, number):
    centre = hang - Vector((0, 0, 0.075))
    lib.sweep(p, "metal_dark", [hang, centre + Vector((0, 0, 0.024))], 0.003, n=3)
    hol.ball(p, BAUBLES[number % len(BAUBLES)], centre, 0.033, n=6)


def _trimmings(p, branches):
    for number, (_, middle, tip) in enumerate(branches[::2]):
        _bauble(p, middle.lerp(tip, 0.8), number)
    for number, (_, middle, tip) in enumerate(branches[1::2]):
        at = middle.lerp(tip, 0.9)
        with p.part("Lights", pivot=(0, 0, 0), kind="lamp", limit=0):
            lib.sweep(p, LIGHTS[number % len(LIGHTS)], [at, at + Vector((0, 0, 0.022)), at + Vector((0, 0, 0.042))],
                      [0.010, 0.015, 0.002], n=4)


def _star(p):
    points = [((0.085 if k % 2 == 0 else 0.036) * sin(pi * k / 5), 1.475 + (0.085 if k % 2 == 0 else 0.036) * cos(pi * k / 5))
              for k in range(10)]
    lib.prism(p, "glow_amber", points, -0.014, 0.014, plane="y")
    lib.lathe(p, "gold", [(1.34, 0.012), (1.45, 0.010)], n=6)


def _snow(p, start, end):
    """A flat pad of snow lying on the outer part of a branch."""
    along = end - start
    side = along.cross(Vector((0, 0, 1))).normalized() * (along.length * 0.3)
    middle = start + along * 0.55
    rim = [start, middle - side, end, middle + side]
    levels = [[v + Vector((0, 0, 0.012)) for v in rim], [middle.lerp(v, 0.55) + Vector((0, 0, 0.04)) for v in rim]]
    lib.skin(p, SNOW, levels)


@piece("Tree")
def tree():
    p = Prop("GD_ChristmasTree_01")
    rng = Random(3)
    branches = _branches(rng)
    _stand(p)
    _foliage(p, branches, rng)
    _trimmings(p, branches)
    _star(p)
    p.emit("light", "Lights", pos=(0, -0.3, 0.8), colour="warm", range=3.0, intensity=0.6, flicker=False, when="on", shape="point")
    p.trait("power", "blackout")
    return p


@piece("TreeSnowy")
def tree_snowy():
    p = Prop("GD_ChristmasTree_02")
    rng = Random(8)
    branches = _branches(rng)
    _stand(p)
    _foliage(p, branches, rng)
    for root, middle, tip in branches:
        _snow(p, root.lerp(middle, 0.7), tip)
    hol.ball(p, SNOW, (0, 0, 1.42), 0.03, n=6)
    return p


if __name__ == "__main__":
    lib.run(PIECES, hol.FOLDER)
