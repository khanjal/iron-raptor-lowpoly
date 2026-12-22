"""Corn for a field: three single plants and a young one, a 3 m row that repeats, and a trampled patch. Under 60 triangles a plant.

Run:  blender --python art/scripts/farm_corn.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. A plant is a three-sided stalk, leaves of six triangles that arch out and
hang at the tip, an ear against the stalk and a tassel; every one of them is a closed solid that starts inside the stalk.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop
from mathutils import Vector

STALK, LEAF, EAR, TASSEL, SOIL = "corn_green", "corn_leaf", "lettuce_heart", "hay", "dirt"
UP = Vector((0, 0, 1))
FOOT = 0.004                    # m: stalks start this far up, inside the soil of a row
ROW = 3.0                       # m: the length a row repeats at
SPACING = 0.3

PIECES, piece = lib.registry()


def bearing(angle):
    return Vector((cos(angle), sin(angle), 0.0))


def stick(a, b, ra, rb, colour):
    """A three-sided closed bar from a to b."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = way.cross(UP if abs(way.z) < 0.9 else Vector((1, 0, 0))).normalized()
    other = way.cross(side)
    rings = [[at + (side * cos(2 * pi * k / 3 + pi / 2) + other * sin(2 * pi * k / 3 + pi / 2)) * r for k in range(3)]
             for at, r in ((a, ra), (b, rb))]
    return nat.Shell().loft(rings, colour)


def diamond(points, colour):
    """A closed solid of six triangles: a root, two edges and a raised middle, and a tip."""
    shell = nat.Shell()
    r, a, b, u, t = (shell.vert(q) for q in points)
    for face in ((r, a, u), (r, u, b), (r, b, a), (t, u, a), (t, b, u), (t, a, b)):
        shell.face(face, colour)
    return shell


def leaf(root, angle, length, width, rise, droop):
    """An arching leaf: up and out to its widest point, then over and down to the tip."""
    root, out = Vector(root), bearing(angle)
    side = bearing(angle + pi / 2) * width / 2
    middle = root + out * length * 0.5 + UP * rise
    roll = UP * width * 0.34                                      # one edge lifted, so that the blade shows from the side too
    return diamond((root, middle - side - roll, middle + side + roll, middle + UP * 0.022, root + out * length + UP * (rise - droop)), LEAF)


def ear(root, angle, long, lift=1.0):
    """A husked ear standing off the stalk: two three-sided points base to base."""
    root, out = Vector(root), bearing(angle)
    way = (out * 0.35 + UP * lift).normalized()
    middle = root + out * 0.022 + way * long * 0.45
    side = way.cross(out).normalized()
    other = way.cross(side)
    shell = nat.Shell()
    low, high = shell.vert(root - out * 0.004), shell.vert(root + out * 0.02 + way * long)
    ring = [shell.vert(middle + (side * cos(2 * pi * k / 3) + other * sin(2 * pi * k / 3)) * long * 0.21) for k in range(3)]
    for k in range(3):
        after = ring[(k + 1) % 3]
        shell.face((low, after, ring[k]), EAR)
        shell.face((high, ring[k], after), EAR)
    return shell


def spike(root, way, long, thick, colour=TASSEL):
    """A thin four-faced point: a tassel branch."""
    root, way = Vector(root), Vector(way).normalized()
    side = way.cross(bearing(0.7)).normalized()
    other = way.cross(side)
    shell = nat.Shell()
    ring = [shell.vert(root + (side * cos(2 * pi * k / 3) + other * sin(2 * pi * k / 3)) * thick) for k in range(3)]
    tip = shell.vert(root + way * long)
    shell.face(ring, colour)
    for k in range(3):
        shell.face((ring[k], ring[(k + 1) % 3], tip), colour)
    return shell


def plant(at, height, turn, leaves, ears, seed, tassel=True, foot=0.0):
    """The solids of one plant standing at `at`. `leaves` alternate from side to side up the stalk; `ears` are heights (shares)."""
    rng = Random(seed)
    base = Vector((at[0], at[1], foot))
    top = base + UP * height
    shells = [stick(base, top, 0.028, 0.011, STALK)]
    for k in range(leaves):
        share = 0.14 + 0.72 * k / max(1, leaves - 1)
        angle = turn + pi * k + (k // 2) * 0.55 + rng.uniform(-0.2, 0.2)
        length = height * (0.34 - 0.1 * abs(share - 0.45)) + 0.06
        shells.append(leaf(base + UP * height * share, angle, length * rng.uniform(0.94, 1.06), 0.17 * min(1.0, height / 1.6),
                           length * 0.42, length * rng.uniform(0.5, 0.7)))
    for k, share in enumerate(ears):
        shells.append(ear(base + UP * height * share, turn + pi / 2 + pi * k, 0.36))
    if tassel:
        for k, lean in enumerate((0.0, 0.55, 0.55)):
            way = bearing(turn + 1.1 + pi * k) * lean + UP
            shells.append(spike(top - UP * 0.03, way, 0.3 - lean * 0.1, 0.016))
    return shells


def commit(p, shells):
    for shell in shells:
        shell.commit(p)
    return p


# name, height of the stalk, turn, leaves, ears, seed, tassel
SINGLES = (("NT_CornStalk_01", 2.08, 0.0, 5, (0.5,), 3101, True), ("NT_CornStalk_02", 1.96, 1.2, 4, (0.46, 0.56), 3102, True),
           ("NT_CornStalk_03", 2.2, 2.4, 5, (0.54,), 3103, True))


@piece("CornStalk_01")
def stalk_one():
    name, height, turn, leaves, ears, seed, tassel = SINGLES[0]
    return commit(Prop(name), plant((0, 0), height, turn, leaves, ears, seed, tassel))


@piece("CornStalk_02")
def stalk_two():
    name, height, turn, leaves, ears, seed, tassel = SINGLES[1]
    return commit(Prop(name), plant((0, 0), height, turn, leaves, ears, seed, tassel))


@piece("CornStalk_03")
def stalk_three():
    name, height, turn, leaves, ears, seed, tassel = SINGLES[2]
    return commit(Prop(name), plant((0, 0), height, turn, leaves, ears, seed, tassel))


@piece("CornStalk_Young_01")
def young_stalk():
    shells = plant((0, 0), 1.12, 0.6, 5, (), 3104, tassel=False)
    for k, lean in enumerate((0.12, 0.45, 0.6)):                  # the young leaves still rolled at the tip
        way = bearing(0.6 + 2.3 * k) * lean + UP
        shells.append(spike(UP * (1.06 - 0.02 * k), way, 0.19 - 0.035 * k, 0.019, LEAF))
    return commit(Prop("NT_CornStalk_Young_01"), shells)


@piece("CornRow_01")
def row():
    """Ten plants on a low ridge of soil. The next strip starts where this one ends, a plant's spacing from the last plant."""
    p = Prop("NT_CornRow_01")
    lib.prism(p, SOIL, [(-0.22, 0.0), (0.22, 0.0), (0.09, 0.07), (-0.09, 0.07)], -ROW / 2, ROW / 2, plane="x")
    rng = Random(3200)
    for k in range(round(ROW / SPACING)):
        x = -ROW / 2 + SPACING * (k + 0.5)
        height = rng.uniform(1.95, 2.18)
        turn = pi / 2 + rng.uniform(-0.6, 0.6)
        commit(p, plant((x, rng.uniform(-0.03, 0.03)), height, turn, 5 if k % 3 else 4, (rng.uniform(0.46, 0.56),), 3201 + k, foot=FOOT))
    return p


def fallen(p, start, angle, length, seed):
    """A stalk knocked flat, its leaves pressed to the ground beside it."""
    rng = Random(seed)
    start, way = Vector((start[0], start[1], 0.025)), bearing(angle)
    shells = [stick(start, start + way * length, 0.021, 0.012, STALK)]
    for k in range(5):
        root = start + way * length * (0.18 + 0.17 * k)
        turn = angle + (1 if k % 2 else -1) * radians(rng.uniform(28, 75))
        long = rng.uniform(0.36, 0.55)
        side = bearing(turn + pi / 2) * 0.05
        middle = Vector((root.x, root.y, 0.0)) + bearing(turn) * long * 0.5
        low = UP * (0.004 + 0.001 * k)
        tip = Vector((root.x, root.y, 0.0)) + bearing(turn) * long + low
        shells.append(diamond((root, middle - side + low, middle + side + low, middle + UP * (0.024 + 0.003 * k), tip), LEAF))
    return commit(p, shells)


def trodden(p, seed):
    """The patch of soil: an uneven rim that runs out to nothing on the ground, a little higher further in."""
    rng = Random(seed)
    rim, inner = [], []
    for k in range(16):
        angle = 2 * pi * (k + rng.uniform(-0.3, 0.3)) / 16
        reach = rng.uniform(0.82, 1.12)
        rim.append(Vector((cos(angle) * 0.82 * reach, sin(angle) * 0.66 * reach, 0.0)))
        inner.append(Vector((cos(angle) * 0.56, sin(angle) * 0.44, 0.012)))
    nat.Shell().loft([rim, inner], SOIL).commit(p)


@piece("CornFlat_01")
def trampled():
    """Broken stalks lying every way on trodden soil, with two stumps left standing."""
    p = Prop("NT_CornFlat_01")
    trodden(p, 3310)
    lays = (((-0.7, -0.22), 0.15, 1.15), ((-0.55, 0.3), -0.35, 1.0), ((0.62, 0.28), 3.5, 1.1), ((0.5, -0.4), 2.5, 0.95),
            ((-0.1, -0.55), 1.45, 0.9))
    for k, (start, angle, length) in enumerate(lays):
        fallen(p, start, angle, length, 3300 + k)
    for x, y, height in ((-0.32, 0.02, 0.24), (0.3, -0.05, 0.16)):
        commit(p, [stick((x, y, FOOT), (x + 0.02, y, height), 0.022, 0.016, STALK)])
    commit(p, [ear(Vector((0.08, 0.3, 0.036)), 0.3, 0.24, lift=0.0)])     # an ear lying on its side
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
