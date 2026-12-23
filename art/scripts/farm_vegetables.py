"""Vegetables in the ground: a single plant and a 2 m kitchen garden row of each, and a plainer 4 m row for the fields.

Run:  blender --python art/scripts/farm_vegetables.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. Every model is one mesh of closed solids; every plant starts inside the soil.
Rows run along x and end flat, so that the next one carries straight on.
"""

import sys
from math import cos, pi
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_garden_kit as kit
import fresh_lib as lib
import nature_lib as nat
from farm_corn import UP, bearing
from fresh_lib import Prop
from mathutils import Vector

OUTER, HEAD, HEART = "fabric_green", "grape_green", "lettuce_heart"
FRILL, PALE = "apple_green", "lettuce_heart"
FROND, TUFT, ROOT = "plant_green", "corn_leaf", "food_orange"
VINE, LEAF, PUMPKIN = "leaf_dark", "plant_green", "food_orange"

PIECES, piece = lib.registry()


# ---- cabbage -------------------------------------------------------------------------------------------------------------------------

# a head's outline from foot to crown: (share of its radius, height in radii); above the last ring it closes to a point
ROUND = ((0.6, 0.0), (0.96, 0.4), (1.0, 0.95), (0.7, 1.5))
CROWN = 1.72


def head_radius(z):
    """The share of the radius a round head has at the height `z` (in radii)."""
    levels = (*ROUND, (0.0, CROWN))
    for (a, low), (b, high) in zip(levels, levels[1:]):
        if z <= high:
            return a + (b - a) * (z - low) / (high - low)
    return 0.0


def cabbage_head(p, at, radius, rng, sides, profile):
    """The tight ball, round and closed."""
    turn = rng.uniform(0, pi)
    shell = nat.Shell()
    rings = [[shell.vert(at + bearing(turn + 2 * pi * k / sides) * radius * share * rng.uniform(0.95, 1.05) + UP * radius * z)
              for k in range(sides)] for share, z in profile]
    crown = shell.vert(at + UP * radius * CROWN)
    for low, high in zip(rings, rings[1:]):
        for k in range(sides):
            m = (k + 1) % sides
            shell.face((low[k], low[m], high[m], high[k]), HEAD)
    for k in range(sides):
        shell.face((rings[-1][k], rings[-1][(k + 1) % sides], crown), HEAD)
    shell.face(rings[0][::-1], HEAD)
    shell.commit(p)


def wrapper(p, at, radius, angle):
    """A leaf wrapping from the side of a head over its crown: hugging it, with pale edges."""
    def point(turn, z, lift):
        r = radius * head_radius(z) + lift
        return at + bearing(angle + turn) * r + UP * (radius * z + lift * (z > 1.2))

    shell = nat.Shell()
    rim = [shell.vert(point(t, z, 0.012)) for t, z in ((0.0, 0.3), (0.75, 0.8), (0.7, 1.35), (0.0, 1.68), (-0.7, 1.35), (-0.75, 0.8))]
    mid = [shell.vert(point(0.0, z, 0.024)) for z in (0.8, 1.35)]
    back = shell.vert(point(0.0, 1.0, -0.012))
    low, high = mid
    for face, colour in (((rim[0], rim[1], low), HEART), ((rim[1], rim[2], low), HEART), ((low, rim[2], high), HEAD),
                         ((rim[2], rim[3], high), HEART), ((rim[3], rim[4], high), HEART), ((high, rim[4], low), HEAD),
                         ((rim[4], rim[5], low), HEART), ((rim[5], rim[0], low), HEART)):
        shell.face(face, colour)
    for k in range(6):
        shell.face((rim[(k + 1) % 6], rim[k], back), HEAD)
    shell.commit(p)


def cabbage(p, x, y, rng, leaves=7, full=True):
    """A round head with leaves wrapping over it, in a cup of broad outer leaves."""
    base = Vector((x, y, kit.FOOT))
    radius = rng.uniform(0.118, 0.132)
    cabbage_head(p, base + UP * 0.02, radius, rng, 8 if full else 6, ROUND if full else (ROUND[0], ROUND[2], ROUND[3]))
    turn = rng.uniform(0, 2 * pi)
    if full:
        for k in range(3):
            wrapper(p, base + UP * 0.02, radius, turn + 2 * pi * k / 3 + rng.uniform(-0.2, 0.2))
    else:
        kit.tip(p, base + bearing(turn) * radius * 0.9 + UP * radius * 1.1, base + UP * (radius * CROWN + 0.035), 0.11, HEART, cup=0.3)
    for k in range(leaves):
        angle = turn + 0.5 + 2 * pi * k / leaves + rng.uniform(-0.2, 0.2)
        reach = rng.uniform(0.2, 0.245)
        kit.tip(p, base, base + bearing(angle) * reach + UP * rng.uniform(0.15, 0.19), 0.21, OUTER, cup=-0.3)


# ---- lettuce -------------------------------------------------------------------------------------------------------------------------

def lettuce(p, x, y, rng, full=True):
    """A loose head: a ring of frilled leaves lying out, an upright ring inside and a pale heart."""
    base = Vector((x, y, kit.FOOT))
    turn = rng.uniform(0, 2 * pi)
    for k in range(7 if full else 5):
        angle = turn + 2 * pi * k / (7 if full else 5) + rng.uniform(-0.2, 0.2)
        if full:
            kit.blade(p, base, angle, (rng.uniform(0.18, 0.22), 0.17, 0.11 + 0.02 * (k % 2), 0.01), FRILL)
        else:
            kit.tip(p, base, base + bearing(angle) * 0.23 + UP * 0.15, 0.22, FRILL)
    if full:
        for k in range(5):
            angle = turn + 0.5 + 2 * pi * k / 5
            kit.tip(p, base, base + bearing(angle) * rng.uniform(0.07, 0.1) + UP * rng.uniform(0.19, 0.23), 0.13, HEAD, cup=0.45)
    for k in range(3):
        angle = turn + 2 * pi * k / 3
        kit.tip(p, base, base + bearing(angle) * 0.03 + UP * rng.uniform(0.13, 0.17), 0.11, PALE, cup=0.45)


# ---- carrot --------------------------------------------------------------------------------------------------------------------------

def frond(p, root, angle, lean, long, leaflets, rng):
    """A feathery carrot leaf: a narrow rib with a leaflet or two standing off it."""
    way = (bearing(angle) * lean + UP).normalized()
    end = root + way * long
    inside = kit.tip(p, root, end, 0.11, FROND)
    for k in range(leaflets):
        side = bearing(angle + (pi / 2 if k % 2 else -pi / 2) + rng.uniform(-0.3, 0.3))
        kit.tip(p, inside - side * 0.01, inside + side * 0.1 + way * (0.06 + 0.07 * k), 0.07, TUFT)


def carrot(p, x, y, rng, fronds=6, leaflets=2, shoulder=True):
    """The orange shoulder standing out of the soil under a tuft of fronds."""
    if shoulder:
        nat.Shell().loft([[Vector((x, y, z)) + bearing(pi * k / 3) * r for k in range(6)]
                          for r, z in ((0.028, kit.FOOT), (0.038, 0.095))], ROOT).commit(p)
    root = Vector((x, y, 0.08 if shoulder else kit.FOOT))
    turn = rng.uniform(0, 2 * pi)
    for k in range(fronds):
        lean = 0.2 + 0.7 * (k % 3) / 2 + rng.uniform(-0.05, 0.05)
        frond(p, root, turn + 2 * pi * k / fronds + rng.uniform(-0.3, 0.3), lean, rng.uniform(0.22, 0.32), leaflets, rng)


# ---- pumpkin -------------------------------------------------------------------------------------------------------------------------

def pumpkin(p, at, radius, rng, ribs=10, profile=((0.55, 0.0), (1.0, 0.45), (0.95, 0.95), (0.5, 1.3))):
    """A squat ribbed globe with a stubby stalk, its foot sunk in the soil."""
    x, y = at
    turn = rng.uniform(0, pi)
    rings = []
    for share, z in profile:
        rings.append([Vector((x, y, kit.FOOT - 0.01 + radius * z))
                      + bearing(turn + 2 * pi * k / ribs) * radius * share * (1.0 if k % 2 else 0.86) for k in range(ribs)])
    nat.Shell().loft(rings, PUMPKIN).commit(p)
    top = Vector((x, y, kit.FOOT - 0.01 + radius * (profile[-1][1] - 0.08)))
    kit.bar(p, top, top + Vector((radius * 0.22, 0.0, radius * 0.45)), radius * 0.14, VINE)


def vine(p, points, rng, leaves, size=0.24, low=(), ends=None):
    """A trailing stem along `points` (x, y), with broad leaves on short stalks standing off it. A leaf near one of the `low` places
    lies flat, so that it does not hide the pumpkin there; with `ends`, no leaf tip passes |x| = ends."""
    path = [Vector((x, y, kit.FOOT)) for x, y in points]
    for a, b in zip(path, path[1:]):
        kit.bar(p, a, b + (b - a).normalized() * 0.03, 0.018, VINE, thin=0.8)
    for k in range(leaves):
        a, b = path[k % (len(path) - 1)], path[k % (len(path) - 1) + 1]
        root = a.lerp(b, rng.uniform(0.15, 0.85))
        angle = rng.uniform(0, 2 * pi)
        long = size * rng.uniform(0.85, 1.15)
        rise = rng.uniform(0.11, 0.2)
        if any((Vector((x, y, kit.FOOT)) - root).xy.length < 0.3 for x, y in low):
            rise = 0.04
        if ends and abs(root.x + cos(angle) * long) > ends:
            angle = pi - angle
        kit.blade(p, root, angle, (long, size * 1.05, rise, 0.03), LEAF if k % 3 else VINE)


# ---- the models ----------------------------------------------------------------------------------------------------------------------

def single(name, seed, build, radius):
    p = Prop(name)
    kit.mound(p, radius)
    build(p, 0.0, 0.0, Random(seed))
    return p


def row(name, seed, build, count, length, **options):
    """`count` plants on a ridge `length` long, a spacing apart and half a spacing from the ends."""
    p = Prop(name)
    rng = Random(seed)
    kit.ridge(p, -length / 2, length / 2, 0.19)
    for x in kit.spots(count, length):
        build(p, x, rng.uniform(-0.025, 0.025), rng, **options)
    return p


@piece("Cabbage_01")
def cabbage_one():
    return single("NT_Cabbage_01", 5101, cabbage, 0.2)


@piece("CabbageRow_01")
def cabbage_row():
    return row("NT_CabbageRow_01", 5102, cabbage, 4, 2.0, leaves=7)


@piece("CabbageField_01")
def cabbage_field():
    return row("NT_CabbageField_01", 5103, cabbage, 8, 4.0, leaves=5, full=False)


@piece("Lettuce_01")
def lettuce_one():
    return single("NT_Lettuce_01", 5201, lettuce, 0.17)


@piece("LettuceRow_01")
def lettuce_row():
    return row("NT_LettuceRow_01", 5202, lettuce, 6, 2.0)


@piece("LettuceField_01")
def lettuce_field():
    return row("NT_LettuceField_01", 5203, lettuce, 10, 4.0, full=False)


@piece("CarrotTop_01")
def carrot_one():
    return single("NT_CarrotTop_01", 5301, carrot, 0.14)


@piece("CarrotRow_01")
def carrot_row():
    return row("NT_CarrotRow_01", 5302, carrot, 9, 2.0, fronds=5, leaflets=1)


@piece("CarrotField_01")
def carrot_field():
    return row("NT_CarrotField_01", 5303, carrot, 20, 4.0, fronds=5, leaflets=0, shoulder=False)


@piece("PumpkinVine_01")
def pumpkin_vine():
    p = Prop("NT_PumpkinVine_01")
    p.post = kit.centre
    rng = Random(5401)
    kit.mound(p, 0.2)
    pumpkin(p, (0.24, -0.16), 0.17, rng)
    pumpkin(p, (-0.3, 0.22), 0.1, rng)
    low = ((0.24, -0.16), (-0.3, 0.22))
    vine(p, ((0.0, 0.0), (0.22, 0.06), (0.24, -0.16)), rng, 5, low=low)
    vine(p, ((0.0, 0.0), (-0.16, 0.18), (-0.3, 0.22), (-0.45, 0.02)), rng, 6, low=low)
    vine(p, ((0.0, 0.0), (-0.08, -0.26), (0.12, -0.42)), rng, 3, low=low)
    return p


@piece("PumpkinRow_01")
def pumpkin_row():
    p = Prop("NT_PumpkinRow_01")
    rng = Random(5402)
    kit.ridge(p, -1.0, 1.0, 0.3)
    pumpkins = (((-0.62, -0.1), 0.17), ((0.08, 0.12), 0.2), ((0.68, -0.08), 0.14))
    for at, radius in pumpkins:
        pumpkin(p, at, radius, rng)
    vine(p, ((-0.98, 0.0), (-0.62, 0.14), (-0.3, -0.06), (0.08, 0.0), (0.4, -0.12), (0.7, 0.1), (0.97, 0.0)), rng, 22,
         low=[at for at, _ in pumpkins], ends=1.0)
    return p


@piece("PumpkinPatch_01")
def pumpkin_patch():
    p = Prop("NT_PumpkinPatch_01")
    rng = Random(5403)
    lib.prism(p, kit.SOIL, [(-2.0, -1.0), (2.0, -1.0), (2.0, 1.0), (-2.0, 1.0)], 0.0, 0.035)
    pumpkins = (((-1.45, -0.4), 0.19), ((-0.7, 0.45), 0.16), ((0.15, -0.3), 0.22), ((0.95, 0.4), 0.15), ((1.45, -0.45), 0.18))
    for at, radius in pumpkins:
        pumpkin(p, at, radius, rng, ribs=8, profile=((0.6, 0.0), (1.0, 0.6), (0.55, 1.25)))
    low = [at for at, _ in pumpkins]
    vine(p, ((-1.8, 0.35), (-1.3, 0.05), (-0.75, -0.2), (-0.2, 0.15), (0.35, 0.3), (0.95, 0.0), (1.5, 0.12), (1.82, 0.5)), rng, 18,
         size=0.34, low=low, ends=2.0)
    vine(p, ((-1.3, 0.05), (-1.1, 0.6), (-0.4, 0.7)), rng, 5, size=0.3, low=low)
    vine(p, ((0.35, 0.3), (0.55, -0.65), (1.05, -0.6)), rng, 6, size=0.3, low=low)
    vine(p, ((-0.75, -0.2), (-0.8, -0.7), (-0.2, -0.75)), rng, 5, size=0.3, low=low)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
