"""A rose bush and a hydrangea about a metre high, and sunflowers: one tall one and a thick clump.

Run:  blender --python art/scripts/farm_blooms.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. The shrubs are arching canes from the ground with leaves along their upper
parts and the flower heads at their tips, open at the foot; the flower colours are paint parts, so a preset is another colour.
"""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_garden_kit as kit
import fresh_lib as lib
import leaf_lib as leaf
import nature_lib as nat
from farm_corn import UP, bearing
from fresh_lib import Prop
from mathutils import Vector

ROSE, ROSE_HEART = "berry_red", "cloth_red"
HYDRANGEA = ("tile_blue", "fabric_blue")
PETAL, SEEDS, LEAF, SHADE = "paint_yellow", "dark_brown", "corn_green", "leaf_dark"
CANE, GREENS = "plant_green", ("pine", "plant_green", "corn_green")
TILT = 0.35                     # radians: how far a sunflower's head hangs forward
PIECES, piece = lib.registry()


def cane_points(rng, angle, reach, high, lift):
    """An arching cane: up from near the middle and leaning out towards its tip."""
    out = bearing(angle)
    foot = out * rng.uniform(0.02, 0.09)
    steps = ((0.0, 0.0), (0.22, 0.42), (0.6, 0.8), (1.0, 1.0))
    return [foot + out * reach * across + UP * (lift + high * up) for across, up in steps]


def along_cane(points, share):
    """The point `share` of the way up a cane."""
    at = min(share, 0.999) * (len(points) - 1)
    k = int(at)
    return points[k].lerp(points[k + 1], at - k)


def canes(p, rng, shape, lift):
    """`shape` is a (reach, height) for every cane; they are spread round the plant and drawn as tapering three-sided bars,
    `lift` above the soil so that their slanted ends sit on it."""
    out = []
    turn = rng.uniform(0, 2 * pi)
    for k, (reach, high) in enumerate(shape):
        points = cane_points(rng, turn + 2.39996 * k + rng.uniform(-0.2, 0.2), reach, high, lift)
        lib.sweep(p, CANE, points, [0.022, 0.017, 0.012, 0.007], n=3)
        out.append(points)
    return out


def cane_leaves(stems, count, size, stray, rng, broad):
    """`count` leaves up the canes, none near the ground, so that the foot stays open. `broad` leaves are folded, of two triangles."""
    faces = []
    style = leaf.Foliage(floor=0.18)
    for k in range(count):
        points = stems[k % len(stems)]
        share = 0.24 + 0.76 * rng.random() ** 0.8
        angle = rng.uniform(0, 2 * pi)
        off = bearing(angle) * rng.uniform(0.0, stray)
        base = along_cane(points, share) + off + UP * rng.uniform(-0.06, 0.04)
        way = leaf.unit((cos(angle), sin(angle), rng.uniform(-0.1, 0.6)))
        out = leaf.unit((cos(angle) * 0.6, sin(angle) * 0.6, 1.0))
        tone = max(1, min(2, int(share * 2.4 + rng.uniform(-0.4, 0.4))))
        long, wide = size[0] * rng.uniform(0.8, 1.1), size[1] * rng.uniform(0.8, 1.1)
        if broad:
            found = leaf.leaf(tuple(base), way, out, (long, wide), (GREENS[tone], GREENS[tone - 1]), style)
            faces += [(colour, [(q[0], q[1], max(0.02, q[2])) for q in corners]) for colour, corners in found]
        else:
            side = leaf.unit(leaf.cross(out, way))
            stalk = leaf.plus(tuple(base), way, long * 0.12)
            points3 = [leaf.plus(tuple(base), way, long), leaf.plus(stalk, side, wide * 0.6), leaf.plus(stalk, side, -wide * 0.6)]
            faces.append((GREENS[tone - (k % 2)], [leaf.kept(q, style) for q in points3]))
    return faces


def rose_head(p, at, out, radius, rng):
    """A cupped bloom: five petal points round a darker heart, closed underneath. Ten faces."""
    at, out = Vector(at), Vector(out)
    way = (out + UP * 0.7).normalized()
    first = way.cross(Vector((0.0, 1.0, 0.01))).normalized()
    second = way.cross(first)
    turn = rng.uniform(0, pi)
    shell = nat.Shell()
    ring = [shell.vert(at + (first * cos(turn + 2 * pi * k / 5) + second * sin(turn + 2 * pi * k / 5)) * radius + way * radius * 0.35)
            for k in range(5)]
    heart, under = shell.vert(at + way * radius * 0.7), shell.vert(at - way * radius * 0.5)
    for k in range(5):
        after = ring[(k + 1) % 5]
        shell.face((ring[k], after, heart), ROSE_HEART if k % 2 else ROSE)
        shell.face((after, ring[k], under), ROSE)
    shell.commit(p)


def mop_head(p, at, radius, rng):
    """A hydrangea's domed flower head in two shades: two eight-sided rings and a crown, flat underneath. Thirty faces."""
    at = Vector(at)
    turn = rng.uniform(0, pi)
    shell = nat.Shell()
    low, mid = [[shell.vert(at + bearing(turn + pi * (2 * k + j) / 8) * radius * share * rng.uniform(0.88, 1.12)
                            + UP * radius * up) for k in range(8)] for j, share, up in ((0, 1.0, 0.0), (1, 0.72, 0.5))]
    crown = shell.vert(at + UP * radius * 0.78)
    for k in range(8):
        m = (k + 1) % 8
        shell.face((low[k], low[m], mid[k]), HYDRANGEA[k % 2])
        shell.face((low[m], mid[m], mid[k]), HYDRANGEA[0])
        shell.face((mid[k], mid[m], crown), HYDRANGEA[(k + 1) % 2])
    shell.face(low[::-1], HYDRANGEA[1])
    shell.commit(p)


@piece("Rose_01")
def rose():
    p = Prop("NT_Rose_01")
    p.post = kit.centre
    rng = Random(6103)
    stems = canes(p, rng, ((0.22, 0.94), (0.17, 1.14), (0.28, 0.72), (0.1, 1.24), (0.25, 0.88), (0.2, 0.6), (0.14, 1.02), (0.27, 0.99)), 0.004)
    leaf.add(p, cane_leaves(stems, 440, (0.15, 0.11), 0.09, rng, False))
    leaf.double_sided(p)
    for k, points in enumerate(stems):
        for share, off in ((1.0, 0.0), (0.66 + 0.04 * (k % 3), 0.09)):
            at = along_cane(points, share)
            outward = Vector((at.x, at.y, 0.0)).normalized()
            rose_head(p, at + outward * off * 0.7 + UP * 0.02, outward, rng.uniform(0.07, 0.085), rng)
    return p


@piece("Hydrangea_01")
def hydrangea():
    p = Prop("NT_Hydrangea_01")
    p.post = kit.centre
    rng = Random(6203)
    stems = canes(p, rng, ((0.50, 0.66), (0.30, 0.88), (0.56, 0.52), (0.16, 0.92), (0.46, 0.76), (0.54, 0.62), (0.40, 0.84),
                           (0.24, 0.72), (0.52, 0.7), (0.1, 0.66)), 0.009)
    leaf.add(p, cane_leaves(stems, 170, (0.26, 0.21), 0.15, rng, True))
    leaf.double_sided(p)
    for points in stems:
        mop_head(p, along_cane(points, 1.0) + UP * 0.035, rng.uniform(0.095, 0.105), rng)
    return p


FACE = Vector((0.0, -cos(TILT), -sin(TILT)))       # where a sunflower looks: forward and a little down
RISE = Vector((0.0, -sin(TILT), cos(TILT)))


def petal(p, root, way, length, width):
    """One ray petal of a sunflower head: a closed four-sided sliver."""
    side = FACE.cross(way) * width / 2
    middle = root + way * length * 0.45
    shell = nat.Shell()
    r, a, b, t = (shell.vert(q) for q in (root - FACE * 0.016, middle + side, middle - side, root + way * length))
    for face in ((r, a, b), (t, b, a), (r, t, a), (r, b, t)):
        shell.face(face, PETAL)
    shell.commit(p)


def flower_head(p, at, radius, rng):
    """A seed disc looking forward and down, ringed with petals."""
    turn = rng.uniform(0, pi)
    ways = [Vector((1.0, 0.0, 0.0)) * cos(turn + 2 * pi * k / 10) + RISE * sin(turn + 2 * pi * k / 10) for k in range(10)]
    nat.Shell().loft([[at + FACE * deep + way * radius * share for way in ways]
                      for deep, share in ((-0.02, 0.9), (0.012, 1.0), (0.032, 0.6))], SEEDS).commit(p)
    for k in range(12):
        angle = turn + 2 * pi * k / 12
        way = Vector((1.0, 0.0, 0.0)) * cos(angle) + RISE * sin(angle)
        petal(p, at + way * radius * 0.82, way, radius * rng.uniform(0.9, 1.15), radius * 0.62)


def heart_leaf(root, angle, long, droop, colour):
    """A heart-shaped leaf: two halves with round lobes beside the stalk and a point, a hair apart along the midrib."""
    out, side = bearing(angle), bearing(angle + pi / 2)
    faces = []
    for sign in (1.0, -1.0):
        notch = root + out * long * 0.16 + side * sign * 0.002
        lobe = root + out * long * 0.05 + side * sign * long * 0.36 + UP * long * 0.14
        wide = root + out * long * 0.5 + side * sign * long * 0.45 + UP * (long * 0.08 - droop * 0.55)
        tip = root + out * long * 1.1 + side * sign * 0.002 - UP * droop
        for corners in ((notch, lobe, wide), (notch, wide, tip)):
            faces.append((colour, [(q.x, q.y, max(0.012, q.z)) for q in corners]))
    return faces


def sunflower_plant(p, foot, high, leaves, rng):
    """A thick stalk from the soil with heart-shaped leaves in turn up it and one head at the top."""
    foot = Vector((*foot, 0.0))
    top = foot + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.04, 0.02), high - 0.17))
    kit.bar(p, foot, top, 0.036, LEAF, thin=0.65)
    turn = rng.uniform(0, 2 * pi)
    for k in range(leaves):
        share = (k + 0.6) / (leaves + 0.6)
        root = foot.lerp(top, 0.08 + share * 0.78)
        angle = turn + pi * k + 0.45 * k + rng.uniform(-0.2, 0.2)
        long = rng.uniform(0.26, 0.3) * (1.05 - 0.15 * share)
        leaf.add(p, heart_leaf(root, angle, long, rng.uniform(0.11, 0.17), SHADE if share < 0.4 else LEAF))
    leaf.double_sided(p)
    flower_head(p, top + FACE * 0.04 + UP * 0.02, 0.1, rng)


@piece("Sunflower_01")
def sunflower():
    p = Prop("NT_Sunflower_01")
    kit.mound(p, 0.2)
    sunflower_plant(p, (0.0, 0.0), 2.0, 11, Random(6301))
    return p


@piece("SunflowerClump_01")
def sunflower_clump():
    p = Prop("NT_SunflowerClump_01")
    rng = Random(6302)
    kit.mound(p, 0.55)
    feet = ((0.0, 0.0), (-0.3, -0.05), (0.3, 0.02), (-0.13, 0.22), (0.15, -0.22), (-0.2, -0.24), (0.2, 0.24))
    for k, foot in enumerate(feet):
        sunflower_plant(p, foot, 2.0 - 0.09 * k + rng.uniform(-0.04, 0.04), 11, rng)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
