"""A spruce for planting a forest: a near model of a few hundred triangles and a far one of under forty, with the same outline.

Run:  blender --python art/scripts/farm_conifer.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. Both are one mesh with the palette material, nothing moves, no transparent
cards. The origin is on the ground at the trunk's middle; the trunk runs ROOT below it, so a tree on a slope has no daylight under it.
"""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop
from mathutils import Vector

NEEDLES, TIPS, BARK = "pine", "plant_green", "bark"
ROOT_DEPTH = 0.5
HEIGHT = 10.0
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


def point(angle, radius, z):
    return Vector((radius * cos(angle), radius * sin(angle), z))


# (height of the layer, radius of its longest boughs, how far the tips hang, boughs, turn in radians)
LAYERS = ((2.45, 2.08, 0.62, 7, 0.0), (3.45, 1.92, 0.58, 7, 0.45), (4.45, 1.70, 0.52, 6, 0.1), (5.45, 1.47, 0.47, 6, 0.62),
          (6.4, 1.22, 0.42, 5, 0.3), (7.3, 0.98, 0.36, 5, 0.95), (8.15, 0.74, 0.30, 4, 0.2))
RISE = 1.4                     # the top of a layer above its boughs' roots, so it reaches into the layer over it


def star_layer(shell, layer, rng):
    """One whorl: a closed star of tented boughs with deep notches between them, hanging from the trunk."""
    z, radius, droop, boughs, turn = layer
    step = 2 * pi / boughs
    ring = []
    for k in range(boughs):
        angle = turn + step * k + rng.uniform(-0.12, 0.12) * step
        long = radius * rng.uniform(0.88, 1.06)
        low = droop * rng.uniform(0.85, 1.15)
        notch = turn + step * (k - 0.5) + rng.uniform(-0.08, 0.08) * step
        ring.append(point(notch, radius * rng.uniform(0.44, 0.54), z + 0.12 * radius))
        ring.append(point(angle - 0.25 * step, long * 0.80, z - low * 0.92))
        ring.append(point(angle, long, z - low * 0.82))
        ring.append(point(angle + 0.24 * step, long * 0.76, z - low * 0.98))
    top = shell.vert((0, 0, z + min(RISE, HEIGHT - 0.55 - z)))
    under = shell.vert((0, 0, z + 0.18))
    rows = [shell.vert(pt) for pt in ring]
    for i, here in enumerate(rows):
        after = rows[(i + 1) % len(rows)]
        lit = i % 4 in (1, 2)                                    # the two faces that meet at a bough's tip
        shell.face((top, here, after), TIPS if lit else NEEDLES)
        shell.face((under, after, here), NEEDLES)


def trunk(shell, sides, stations):
    rings = [[point(2 * pi * k / sides, radius, z) for k in range(sides)] for z, radius in stations]
    shell.loft(rings, BARK)


@piece("Conifer_01")
def near_spruce():
    p = Prop("NT_Conifer_01")
    rng = Random(2201)
    stem = nat.Shell()
    trunk(stem, 6, ((-ROOT_DEPTH, 0.27), (0.0, 0.25), (8.9, 0.05)))
    stem.commit(p)
    for layer in LAYERS:
        shell = nat.Shell()
        star_layer(shell, layer, rng)
        shell.commit(p)
    leader(p)
    return p


def leader(p):
    """The pointed top, a small four-sided spire that starts inside the highest whorl."""
    shell = nat.Shell()
    foot = [shell.vert(point(2 * pi * k / 4 + 0.6, 0.30, 8.75)) for k in range(4)]
    tip = shell.vert((0, 0, HEIGHT))
    for k in range(4):
        shell.face((foot[k], foot[(k + 1) % 4], tip), TIPS if k % 2 else NEEDLES)
    shell.face(foot, NEEDLES)
    shell.commit(p)


# (height of the rim, radius, top, bottom, turn) of the three tiers that stand for the near tree's whorls at a distance
TIERS = ((1.81, 2.12, 7.04, 2.54, -0.93), (3.99, 1.58, 8.7, 4.21, 1.3), (6.0, 1.11, HEIGHT, 6.32, -1.02))


def tier(shell, spec, rng):
    """A five-cornered bipyramid: its corners go in and out a little, so the outline is not a cone's."""
    z, radius, top, under, turn = spec
    rim = [shell.vert(point(turn + 2 * pi * k / 5, radius * rng.uniform(0.9, 1.08), z + rng.uniform(-0.12, 0.12))) for k in range(5)]
    high, low = shell.vert((0, 0, top)), shell.vert((0, 0, under))
    for k in range(5):
        after = rim[(k + 1) % 5]
        shell.face((high, rim[k], after), NEEDLES if k in (0, 2) else TIPS)
        shell.face((low, after, rim[k]), NEEDLES)


@piece("ConiferFar_01")
def far_spruce():
    p = Prop("NT_ConiferFar_01")
    rng = Random(2202)
    stem = nat.Shell()
    trunk(stem, 3, ((-ROOT_DEPTH, 0.30), (2.9, 0.22)))
    stem.commit(p)
    for spec in TIERS:
        shell = nat.Shell()
        tier(shell, spec, rng)
        shell.commit(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
