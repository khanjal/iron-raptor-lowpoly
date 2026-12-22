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
    rng = random.Random(7)  # NOSONAR
    tube(p, BARK, [(0, 0, 0), (0, 0, 0.35), (0.04, 0, 1.3), (0.0, 0.02, 2.3)], [0.62, 0.43, 0.35, 0.36], n=8)
    for a in (20, 140, 265):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        root = ((c * 0.85, s * 0.85, 0.06), (c * 0.42, s * 0.42, 0.14), (c * 0.2, s * 0.2, 0.55))
        for (start, stop), radii in zip(zip(root, root[1:]), ([0.055, 0.11], [0.11, 0.11])):
            tube(p, BARK, [start, stop], radii, n=5)
    for path, thick in OAK_LIMBS:
        radii = [thick * (1.0 - 0.65 * i / (len(path) - 1)) for i in range(len(path))]
        tube(p, BARK, path, radii, n=5)
    for colour, clumps in (("leaf_dark", OAK_DARK), ("corn_leaf", OAK_LIGHT)):
        for centre, size in clumps:
            leaf_clump(p, colour, (centre[0] * 1.05, centre[1] * 1.45, centre[2]), size, rng)
    return p


def skirt(p, base, r, h, n, turn, seed):
    """One whorl of a pine: the shade side is closed underneath; the outer third of each facet is the lit, lighter green."""
    cx, cy, z = base
    apex = Vector((cx, cy, z + h))
    under = Vector((cx, cy, z + h * 0.3))
    rim = []
    for k in range(2 * n):
        a = turn + math.pi * k / n
        tip = k % 2 == 0
        rr = r * (1.0 + 0.1 * math.sin(k * 2.3 + seed * 1.9)) * (1.0 if tip else 0.64)
        rim.append(Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), z + (0.0 if tip else h * 0.17))))
    mid = [apex.lerp(q, 0.68) + Vector((0, 0, 0.02 * h)) for q in rim]
    for k in range(2 * n):
        j = (k + 1) % (2 * n)
        p.poly(PINE, [apex, mid[k], mid[j]], away_from=under)
        p.poly("plant_green", [mid[k], rim[k], rim[j], mid[j]], away_from=under)
        p.poly(PINE, [under, rim[j], rim[k]], facing=(0, 0, -1))


def pine():
    """A 7.3 m pine: a bare foot with stub branches, then six ragged skirts whose tips hang down, each turned and set off centre."""
    p = Prop("FM_TreePine_01")
    tube(p, BARK, [(0.0, 0.0, 0.0), (0.0, 0.0, 0.18), (0.03, 0.0, 0.8), (0.08, 0.01, 2.4), (0.02, 0.0, 6.0)],
         [0.36, 0.25, 0.19, 0.15, 0.04], n=7)
    for az, z, length in ((30, 0.95, 0.45), (165, 1.25, 0.55), (285, 1.45, 0.4)):
        c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
        tube(p, BARK, [(c * 0.1 + 0.04, s * 0.1, z), (c * length + 0.04, s * length, z - 0.08)], [0.06, 0.02], n=4)
    tiers = ((1.55, 1.85, 1.75), (2.5, 1.6, 1.65), (3.4, 1.35, 1.55), (4.25, 1.08, 1.45), (5.05, 0.84, 1.3), (5.8, 0.6, 1.5))
    for i, (z, r, h) in enumerate(tiers):
        skirt(p, (0.07 - 0.012 * i, 0.012 * (-1) ** i, z), r, h, 8 if i < 3 else 7, i * 0.41, i)
    return p
