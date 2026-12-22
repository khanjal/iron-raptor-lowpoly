"""Tall cover: a wild bush, a flowering shrub and a clipped hedge piece that joins end to end, dense to the ground.

Run:  blender --python art/scripts/farm_hedges.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. Each is a closed body that reaches the floor, so that nobody crouching
behind it shows through, with leaf clumps sunk into its surface.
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

DEEP, GREEN, LIGHT, BARK, BLOSSOM = "leaf_dark", "plant_green", "corn_leaf", "bark", "alien_violet"
GREENS = (DEEP, GREEN, DEEP, LIGHT)

PIECES, piece = lib.registry()


def cone_of_blossom(p, centre, radius, tall, rng):
    """A pointed head of small flowers: six points, eight faces."""
    shell = nat.Shell()
    centre = Vector(centre)
    turn = rng.uniform(0, pi / 2)
    ring = [shell.vert(centre + Vector((cos(turn + pi * k / 2), sin(turn + pi * k / 2), 0.0)) * radius) for k in range(4)]
    low, high = shell.vert(centre - Vector((0, 0, radius))), shell.vert(centre + Vector((0, 0, tall)))
    for k in range(4):
        shell.face((ring[k], ring[(k + 1) % 4], high), BLOSSOM)
        shell.face((ring[(k + 1) % 4], ring[k], low), BLOSSOM)
    shell.commit(p)


def tuft(p, root, out, size, colour, rng):
    """A spray of leaves standing out of the surface: a three-sided point whose foot is sunk in the body."""
    out = (Vector(out) + Vector((0, 0, rng.uniform(0.05, 0.6)))).normalized()
    side = out.cross(Vector((0.3, 0.1, 1.0))).normalized()
    other = out.cross(side)
    foot = Vector(root) - out * size * 0.45
    shell = nat.Shell()
    ring = []
    for k in range(3):
        at = foot + (side * cos(2 * pi * k / 3) + other * sin(2 * pi * k / 3)) * size * rng.uniform(0.75, 1.1)
        at.z = max(at.z, 0.0)
        ring.append(shell.vert(at))
    end = Vector(root) + out * size * rng.uniform(0.6, 1.0)
    end.z = max(end.z, 0.02)
    tip = shell.vert(end)
    shell.face(ring, colour)
    for k in range(3):
        shell.face((ring[k], ring[(k + 1) % 3], tip), colour)
    shell.commit(p)


def core(p, stations, sides, seed, colours, squash):
    """The dense middle: ragged rings from a flat foot to the top, its faces in several greens. Returns the points above the floor."""
    shape = nat.outline(sides, Random(seed), 0.14, squash)
    rng = Random(seed + 1)
    rings = []
    for i, (z, radius) in enumerate(stations):
        ring = []
        for u, v in shape:
            reach = radius * rng.uniform(0.86, 1.14)
            ring.append(Vector((u * reach, v * reach, z + (rng.uniform(-0.08, 0.08) if i else 0.0))))
        rings.append(ring)
    nat.Shell().loft(rings, lambda _s, _k: colours[rng.randrange(len(colours))], caps=(colours[0], colours[-1])).commit(p)
    return [pt for ring in rings[1:] for pt in ring]


def leaves(p, points, size, colours, rng):
    """A tuft on every one of these points of the body, pointing away from its upright middle line."""
    for k, at in enumerate(points):
        tuft(p, at, (at.x, at.y, max(0.0, at.z - 0.8)), size * rng.uniform(0.85, 1.2), colours[k % len(colours)], rng)


@piece("Hedge_01")
def wild_bush():
    p = Prop("NT_Hedge_01")
    rng = Random(4101)
    skin = core(p, ((0.0, 0.62), (0.3, 0.74), (0.62, 0.72), (0.92, 0.62), (1.12, 0.42), (1.24, 0.18)), 8, 4102, (DEEP, GREEN, DEEP),
                0.82)
    leaves(p, skin, 0.17, GREENS, rng)
    return p


@piece("Hedge_02")
def lilac():
    """A flowering shrub: several stems at the foot, a taller body and cones of blossom."""
    p = Prop("NT_Hedge_02")
    rng = Random(4201)
    skin = core(p, ((0.0, 0.52), (0.35, 0.64), (0.75, 0.68), (1.08, 0.54), (1.3, 0.22)), 8, 4202, (GREEN, DEEP, GREEN),
                0.85)
    blooms = skin[16::3] + skin[-3::2]
    leaves(p, [pt for pt in skin if pt not in blooms], 0.15, GREENS, rng)
    for at in blooms:
        out = Vector((at.x, at.y, 0.25)).normalized()
        cone_of_blossom(p, at + out * 0.03, 0.085, 0.19, rng)
    for x, y in ((-0.55, -0.12), (0.52, 0.2), (0.1, -0.52)):
        lib.rod(p, BARK, (x * 1.02, y * 1.02, 0.02), (x * 0.75, y * 0.75, 0.55), 0.028, n=3)
    return p


# the cut hedge's cross-section (y, z): flat foot, upright sides, rounded shoulders
SECTION = ((-0.36, 0.0), (0.36, 0.0), (0.39, 0.55), (0.37, 1.05), (0.26, 1.22), (0.0, 1.27), (-0.26, 1.22), (-0.37, 1.05),
           (-0.39, 0.55))
LENGTH, STATIONS = 2.0, 10


@piece("Hedge_03")
def clipped():
    """A clipped hedge 2 m long. Both ends have the plain cross-section, so the next piece carries straight on."""
    p = Prop("NT_Hedge_03")
    rng = Random(4301)
    rings = []
    for i in range(STATIONS):
        x = -LENGTH / 2 + LENGTH * i / (STATIONS - 1)
        rough = 0.0 if i in (0, STATIONS - 1) else 0.045
        rings.append([Vector((x + rng.uniform(-rough, rough), y + rng.uniform(-rough, rough),
                              max(0.0, z + (rng.uniform(-rough, rough) if z else 0.0)))) for y, z in SECTION])
    nat.Shell().loft(rings, lambda _s, k: (DEEP, GREEN, DEEP)[rng.randrange(3)] if k else DEEP, caps=(DEEP, DEEP)).commit(p)
    for i in range(1, STATIONS - 1):
        for k in (3, 7) if i % 2 else (4, 6):
            at = rings[i][k]
            tuft(p, at, (0.0, at.y, at.z - 0.9), 0.09, GREENS[(i + k) % 4], rng)
        side = rings[i][2 if i % 2 else 8]
        tuft(p, side, (0.0, side.y, 0.0), 0.085, GREENS[i % 4], rng)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
