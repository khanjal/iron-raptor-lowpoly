"""The oak and the pine (vegetation.py builds them)."""

import math
import random

from mathutils import Vector

import props_lib
from shapes import BARK, PINE, hull, tube

Prop = props_lib.Prop


def leaf_clump(p, colour, centre, size, rng):
    """One irregular mass of leaves: a jittered, flattened many-sided lump."""
    cx, cy, cz = centre
    rx, ry, rz = size
    pts = [(cx, cy, cz + rz), (cx, cy, cz - rz * 0.75)]
    turn = rng.uniform(0, math.tau)
    for level, spread, n in ((-0.42, 0.82, 6), (0.08, 1.0, 7), (0.62, 0.68, 5)):
        for k in range(n):
            a = turn + math.tau * k / n + level
            r = spread * rng.uniform(0.82, 1.12)
            pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a), cz + rz * (level + rng.uniform(-0.16, 0.16))))
    hull(p, colour, pts)


OAK_LIMBS = (
    ([(-0.1, 0, 2.0), (-0.9, -0.1, 3.05), (-1.5, -0.25, 3.5), (-2.1, -0.3, 4.4)], 0.27),
    ([(0.1, 0, 2.0), (0.85, 0.05, 2.95), (1.6, -0.1, 3.55), (2.1, -0.05, 4.4)], 0.27),
    ([(0.02, 0, 2.2), (-0.15, -0.05, 3.7), (0.25, 0.1, 5.0), (0.1, 0, 6.2)], 0.27),
    ([(0, 0.05, 2.15), (-0.25, 0.7, 3.4), (-0.8, 1.1, 4.6)], 0.2),
    ([(0, -0.05, 2.15), (0.45, -0.7, 3.5), (0.9, -0.9, 4.7)], 0.2),
    ([(-0.9, -0.1, 3.05), (-1.1, 0.4, 3.9), (-1.5, 0.6, 4.8)], 0.13),
    ([(-0.15, -0.05, 3.7), (-0.7, -0.6, 4.6), (-0.9, -0.8, 5.6)], 0.12),
)
# three crowns, each a few masses sunk deep into one another: left, right and top
OAK_DARK = (
    ((-2.1, -0.3, 4.6), (1.15, 1.15, 0.9)), ((-1.35, 0.7, 4.95), (1.2, 1.15, 0.9)), ((-1.3, -0.8, 5.0), (1.1, 1.1, 0.85)),
    ((2.2, -0.05, 4.6), (1.15, 1.15, 0.9)), ((1.35, -0.85, 5.0), (1.15, 1.1, 0.9)), ((1.45, 0.75, 5.0), (1.15, 1.15, 0.9)),
    ((-0.55, 0.65, 5.85), (1.35, 1.3, 1.0)), ((0.75, -0.3, 5.9), (1.35, 1.25, 1.0)),
)
OAK_LIGHT = (((0.1, -0.15, 6.6), (1.35, 1.3, 0.9)), ((-1.45, -0.15, 5.6), (1.0, 1.0, 0.75)), ((1.55, 0.2, 5.65), (1.05, 1.05, 0.75)))


def oak():
    """English oak: a short thick bole splitting low into crooked limbs, under three overlapping crowns wider than the tree is tall below them."""
    p = Prop("FM_TreeOak_01")
    rng = random.Random(7)  # NOSONAR: seeded modelling variation
    tube(p, BARK, [(0, 0, 0), (0, 0, 0.35), (0.04, 0, 1.3), (0.0, 0.02, 2.3)], [0.62, 0.43, 0.35, 0.36], n=8)
    for a in (20, 140, 265):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube(p, BARK, [(c * 0.85, s * 0.85, 0.06), (c * 0.42, s * 0.42, 0.16), (c * 0.2, s * 0.2, 0.55)], [0.06, 0.16, 0.14], n=5)
    for path, thick in OAK_LIMBS:
        radii = [thick * (1.0 - 0.65 * i / (len(path) - 1)) for i in range(len(path))]
        tube(p, BARK, path, radii, n=5)
    for colour, clumps in (("leaf_dark", OAK_DARK), ("corn_leaf", OAK_LIGHT)):
        for centre, size in clumps:
            leaf_clump(p, colour, (centre[0] * 1.05, centre[1] * 1.45, centre[2]), size, rng)
    return p


def bough(p, angle, z, length, rng):
    """One drooping pine bough: a broad ragged pad, thick at the trunk, sagging outwards, its tip lifted."""
    out = Vector((math.cos(angle), math.sin(angle), 0))
    side = Vector((-out.y, out.x, 0))

    def at(along, across, rise):
        return out * (length * along) + side * (length * across) + Vector((0, 0, z + rise * length))

    wide = rng.uniform(0.34, 0.46)
    hull(p, PINE, [at(0.02, 0.1, 0.34), at(0.02, -0.1, 0.34), at(0.02, 0, -0.08),
                   at(0.6, wide, -0.2), at(0.52, -wide, -0.16), at(0.5, 0, 0.17), at(0.55, 0, -0.24),
                   at(1.0, rng.uniform(-0.08, 0.08), -0.13), at(0.82, wide * 0.5, -0.29), at(0.86, -wide * 0.55, -0.27)])


def pine():
    """Young eastern white pine: deep layered boughs that droop and overlap, a ragged outline, a soft pointed top."""
    p = Prop("FM_TreePine_01")
    rng = random.Random(11)  # NOSONAR: seeded modelling variation
    tube(p, BARK, [(0, 0, 0), (0, 0, 0.3), (0, 0, 2.4), (0, 0, 4.8), (0, 0, 6.6)], [0.34, 0.24, 0.19, 0.11, 0.04], n=7)
    tiers = ((1.9, 1.85, 7), (2.55, 1.75, 7), (3.2, 1.55, 7), (3.85, 1.45, 6), (4.45, 1.2, 6), (5.05, 1.05, 6), (5.6, 0.82, 5), (6.15, 0.62, 5))
    for i, (z, length, n) in enumerate(tiers):
        for k in range(n):
            angle = math.tau * (k + 0.5 * (i % 2) + 0.13 * i) / n + rng.uniform(-0.2, 0.2)
            bough(p, angle, z + rng.uniform(-0.14, 0.14), length * rng.uniform(0.84, 1.16), rng)
    for z, r, h in ((2.9, 0.5, 1.5), (4.3, 0.42, 1.4), (5.5, 0.34, 1.2), (6.8, 0.3, 1.0)):
        p.cyl(PINE, (0, 0, z), r, h, n=6, top_radius=0.01)
    return p
