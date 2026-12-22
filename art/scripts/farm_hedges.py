"""Tall cover: a wild bush, a flowering shrub and a clipped hedge piece that joins end to end, dense to the ground.

Run:  blender --python art/scripts/farm_hedges.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. A bush is a heap of clumps: irregular faceted blobs of leaves, light on top
and dark below, overlapping round a dark middle that reaches the floor, so that nobody crouching behind it shows through.
"""

import sys
from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop
from mathutils import Euler, Vector
from mathutils.geometry import intersect_ray_tri

DEEP, GREEN, LIGHT, BARK = "leaf_dark", "plant_green", "corn_leaf", "bark"
BLOOM, BLOOM_SHADE = "alien_violet", "grape_purple"

PIECES, piece = lib.registry()


# the twelve corners and twenty faces of the blob every clump starts from
GOLD = (1 + 5 ** 0.5) / 2
CORNERS = [Vector(c).normalized() for c in (
    (-1, GOLD, 0), (1, GOLD, 0), (-1, -GOLD, 0), (1, -GOLD, 0), (0, -1, GOLD), (0, 1, GOLD), (0, -1, -GOLD), (0, 1, -GOLD),
    (GOLD, 0, -1), (GOLD, 0, 1), (-GOLD, 0, -1), (-GOLD, 0, 1))]
FACES = ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1))


def shade(height, k):
    """A face's green by which way it looks: light on top, dark below."""
    if height > 0.45:
        return LIGHT if k % 3 else GREEN
    if height > -0.15:
        return GREEN if k % 2 else DEEP
    return DEEP


def clump(p, centre, radii, rng):
    """An irregular faceted blob of leaves, twenty faces, its underside flattened. `radii` is (rx, ry, rz)."""
    turn = Euler((rng.uniform(0, 2 * pi), rng.uniform(0, 2 * pi), rng.uniform(0, 2 * pi))).to_matrix()
    low = max(0.012, centre[2] - radii[2] * 0.72) + rng.uniform(0.0, 0.015)
    shell = nat.Shell()
    points = []
    for corner in CORNERS:
        way, reach = turn @ corner, rng.uniform(0.84, 1.18)
        at = Vector((centre[0] + way.x * radii[0] * reach, centre[1] + way.y * radii[1] * reach,
                     max(low, centre[2] + way.z * radii[2] * reach)))
        points.append(at)
        shell.vert(at)
    for k, face in enumerate(FACES):
        a, b, c = (points[i] for i in face)
        shell.face(face, shade((b - a).cross(c - a).normalized().z, k))
    shell.commit(p)
    return [[points[i] for i in face] for face in FACES]


def leaf_tip(p, root, out, long, colour):
    """A leaf the size of a hand standing out at the rim, its foot sunk in a clump."""
    root, out = Vector(root), Vector(out).normalized()
    side = out.cross(Vector((0.0, 0.0, 1.0))).normalized() * long * 0.46
    lift = out.cross(side).normalized() * long * 0.2
    shell = nat.Shell()
    r, a, b, u, t = (shell.vert(q) for q in (root - out * long * 0.5, root + out * long * 0.3 - side,
                                              root + out * long * 0.3 + side, root + out * long * 0.3 + lift, root + out * long))
    for face in ((r, a, u), (r, u, b), (r, b, a), (t, u, a), (t, b, u), (t, a, b)):
        shell.face(face, colour)
    shell.commit(p)


def rim(p, clumps, rng):
    """A leaf tip on the outer side of each of these (centre, radii) clumps."""
    for k, (centre, radii) in enumerate(clumps):
        angle = rng.uniform(-0.3, 0.3)
        way = Vector((centre[0], centre[1], 0.0)).normalized()
        out = Vector((way.x * cos(angle) - way.y * sin(angle), way.x * sin(angle) + way.y * cos(angle), rng.uniform(0.2, 0.7)))
        root = (centre[0] + way.x * radii[0] * 0.8, centre[1] + way.y * radii[1] * 0.8, centre[2] + rng.uniform(0.0, 0.08))
        leaf_tip(p, root, out, rng.uniform(0.11, 0.14), LIGHT if k % 2 else GREEN)


def middle(p, stations, turn, seed):
    """The dark inside: a six-sided stack from the floor up, which fills the gaps between the clumps."""
    rng = Random(seed)
    rings = [[Vector((cos(turn + pi * k / 3) * radius * rng.uniform(0.95, 1.08),
                      sin(turn + pi * k / 3) * radius * rng.uniform(0.95, 1.08), z)) for k in range(6)] for z, radius in stations]
    nat.Shell().loft(rings, DEEP).commit(p)


def stems(p, places):
    for x, y in places:
        lib.rod(p, BARK, (x, y, 0.015), (x * 0.62, y * 0.62, 0.5), 0.027, n=3)


def around(count, reach, turn, size, height, rng):
    """`count` clumps round the middle, each a little different."""
    out = []
    for k in range(count):
        angle = turn + 2 * pi * k / count + rng.uniform(-0.15, 0.15)
        grow = rng.uniform(0.86, 1.14)
        out.append(((cos(angle) * reach, sin(angle) * reach, height + rng.uniform(-0.05, 0.05)),
                    (size * grow, size * grow, size * grow * rng.uniform(0.85, 1.05))))
    return out


def heap(p, clumps, rng):
    return [face for centre, radii in clumps for face in clump(p, centre, radii, rng)]


@piece("Hedge_01")
def wild_bush():
    p = Prop("NT_Hedge_01")
    rng = Random(4101)
    middle(p, ((0.0, 0.45), (0.62, 0.47), (1.08, 0.33)), 0.2, 4102)
    low = around(5, 0.42, 0.3, 0.3, 0.34, rng)
    high = around(4, 0.29, 0.9, 0.32, 0.83, rng)
    crown = [((0.11, -0.07, 1.14), (0.3, 0.3, 0.27)), ((-0.2, 0.11, 1.07), (0.25, 0.25, 0.23))]
    heap(p, low + high + crown, rng)
    rim(p, low + high + crown, rng)
    stems(p, ((-0.52, -0.25), (0.36, -0.49), (0.49, 0.31)))
    return p


def blossom(p, centre, out, colour, rng):
    """A loose cone of flowers: a three-sided head with its point up and out, six faces."""
    shell = nat.Shell()
    centre, way = Vector(centre), (Vector(out) + Vector((0.0, 0.0, 0.6))).normalized()
    side = way.cross(Vector((0.3, 0.9, 0.1))).normalized()
    other = way.cross(side)
    turn = rng.uniform(0, 2 * pi)
    wide = [shell.vert(centre + (side * cos(turn + 2 * pi * k / 3) + other * sin(turn + 2 * pi * k / 3)) * rng.uniform(0.1, 0.125))
            for k in range(3)]
    low, high = shell.vert(centre - way * 0.09), shell.vert(centre + way * rng.uniform(0.11, 0.15))
    for k in range(3):
        shell.face((wide[k], wide[(k + 1) % 3], high), colour)
        shell.face((wide[(k + 1) % 3], wide[k], low), colour)
    shell.commit(p)


def surface(faces, start, way):
    """The farthest point of these triangles along `way` from `start`."""
    hits = (intersect_ray_tri(*face, way, start, True) for face in faces)
    return max((hit for hit in hits if hit is not None), key=lambda hit: (hit - start).dot(way))


def blooms(p, faces, count, rng):
    """`count` cones of blossom spread over the upper half of the heap, each sitting on its surface."""
    start = Vector((0.0, 0.0, 0.85))
    for k in range(count):
        rise = 0.02 + 0.9 * (k + 0.5) / count
        angle = 2.4 * k + rng.uniform(-0.15, 0.15)
        way = Vector((cos(angle) * sqrt(1 - rise * rise), sin(angle) * sqrt(1 - rise * rise), rise))
        blossom(p, surface(faces, start, way) + way * 0.02, way, BLOOM if k % 3 else BLOOM_SHADE, rng)


@piece("Hedge_02")
def lilac():
    """A flowering shrub: stems at the foot, a heap of clumps and loose cones of blossom over the upper half."""
    p = Prop("NT_Hedge_02")
    rng = Random(4201)
    middle(p, ((0.0, 0.43), (0.65, 0.39), (1.1, 0.3)), 0.5, 4202)
    low = around(5, 0.37, 0.1, 0.32, 0.38, rng)
    high = around(4, 0.28, 0.85, 0.33, 0.88, rng)
    crown = [((0.02, 0.02, 1.15), (0.3, 0.3, 0.27))]
    faces = heap(p, low + high + crown, rng)
    rim(p, low[2::2], rng)
    blooms(p, faces, 12, rng)
    stems(p, ((-0.52, -0.17), (0.48, 0.23), (0.08, -0.52)))
    return p


LENGTH = 2.0
STATIONS = 5                    # clumps along the hedge, a fifth of its length apart, so the next piece carries the rhythm on


@piece("Hedge_03")
def clipped():
    """A clipped hedge 2 m long: two rows of clumps low down and one along the top, round a dark middle. The end clumps close it,
    and reach far enough past the end to meet the next piece's."""
    p = Prop("NT_Hedge_03")
    rng = Random(4301)
    section = ((-0.33, 0.0), (0.33, 0.0), (0.14, 1.02), (-0.14, 1.02))
    ends = ((-1.002, 0.45, 0.8), (-0.9, 1.0, 1.0), (0.9, 1.0, 1.0), (1.002, 0.45, 0.8))     # (x, width, height): slim at the ends
    nat.Shell().loft([[Vector((x, y * wide, z * tall)) for y, z in section] for x, wide, tall in ends], DEEP).commit(p)
    for i in range(STATIONS):
        x = -LENGTH / 2 + LENGTH / STATIONS * (i + 0.5)
        wide = 0.32 if i in (0, STATIONS - 1) else 0.27           # the end clumps reach further, to close the joint
        out = 0.05 * ((i == STATIONS - 1) - (i == 0))                  # and stand out over the ends
        for side in (-1, 1):
            centre = (x + out + rng.uniform(-0.04, 0.04), side * 0.16, 0.38 + rng.uniform(-0.04, 0.05))
            clump(p, centre, (wide, 0.25, 0.53), rng)
        centre = (x + out + rng.uniform(-0.03, 0.03), rng.uniform(-0.05, 0.05), 0.97 + rng.uniform(-0.04, 0.04))
        faces = clump(p, centre, (wide, 0.34, 0.29 + rng.uniform(-0.02, 0.04)), rng)
        if i % 2:
            continue
        way = Vector((0.3, 1.0 if i % 4 else -1.0, 0.45)).normalized()
        leaf_tip(p, surface(faces, Vector(centre), way), way, 0.11, LIGHT)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
