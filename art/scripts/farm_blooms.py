"""A rose bush and a hydrangea about 1.2 m high, and sunflowers: one tall one and a thick clump.

Run:  blender --python art/scripts/farm_blooms.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. The shrubs are leaves over an uneven form (farm_bushes.py) with their flower
heads sitting in them; the flower colours are paint parts, so a preset is another colour of the same plant.
"""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_bushes as bushes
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
SMALL = leaf.Foliage(length=0.2, width=0.15, leaves=3, tones=bushes.GREENS[:3])
ROSE_FORM = bushes.Shrub(0.42, ((0, 0.98), (60, 0.88), (130, 1.03), (190, 0.9), (250, 0.99), (310, 0.87)), 128, 6101, ())
HYDRANGEA_FORM = bushes.Shrub(0.5, ((0, 0.9), (65, 0.98), (125, 0.86), (195, 0.95), (260, 0.84), (315, 0.93)), 132, 6201, ())

PIECES, piece = lib.registry()


def heads(spots, high, count, apart, rng):
    """`count` places for flower heads among the upper leaves, at least `apart` from each other."""
    upper = [spot for spot in spots if spot[0][2] > high * 0.35]
    rng.shuffle(upper)
    chosen = []
    for spot in upper:
        if len(chosen) < count and all(leaf.length_of(leaf.plus(spot[0], other[0], -1.0)) > apart for other in chosen):
            chosen.append(spot)
    return chosen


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
    """A hydrangea's mophead: a lumpy ball of two six-sided rings in two shades. 24 faces."""
    at = Vector(at)
    turn = rng.uniform(0, pi)
    shell = nat.Shell()
    low_ring, top_ring = [[shell.vert(at + bearing(turn + pi * (2 * k + j) / 6) * radius * rng.uniform(0.85, 1.15)
                                      + UP * radius * (-0.35 if j == 0 else 0.35)) for k in range(6)] for j in (0, 1)]
    high, low = shell.vert(at + UP * radius * 0.85), shell.vert(at - UP * radius * 0.75)
    for k in range(6):
        m = (k + 1) % 6
        for face, shade in (((low_ring[m], low_ring[k], low), 1), ((low_ring[k], low_ring[m], top_ring[k]), 0),
                            ((low_ring[m], top_ring[m], top_ring[k]), 1), ((top_ring[k], top_ring[m], high), k % 2)):
            shell.face(face, HYDRANGEA[shade])
    shell.commit(p)


def flowering(name, form):
    """The leafy part of a small flowering shrub: its Prop, the tuft places, their height and the dice."""
    p = Prop(name)
    rng = Random(form.seed)
    rings, apex = bushes.form(form, bushes.PROFILE, bushes.SIDES, rng)
    leaf.add(p, leaf.loft(rings, bushes.GREENS[0], apex=apex))
    spots = bushes.surface_spots(rings, apex, form.tufts, rng)
    high = max(spot[0][2] for spot in spots)
    for spot in spots:
        leaf.add(p, bushes.sprig(spot, SMALL, high, rng))
    leaf.double_sided(p)
    return p, spots, high, rng


@piece("Rose_01")
def rose():
    p, spots, high, rng = flowering("NT_Rose_01", ROSE_FORM)
    for at, out in heads(spots, high, 18, 0.2, rng):
        rose_head(p, leaf.plus(at, out, 0.035), out, rng.uniform(0.07, 0.085), rng)
    return p


@piece("Hydrangea_01")
def hydrangea():
    p, spots, high, rng = flowering("NT_Hydrangea_01", HYDRANGEA_FORM)
    for at, out in heads(spots, high, 11, 0.3, rng):
        mop_head(p, leaf.plus(at, out, 0.05), rng.uniform(0.1, 0.125), rng)
    return p


def petal(p, root, way, length, width):
    """One ray petal of a sunflower head that faces -y: a closed four-sided sliver."""
    side = Vector((way.z, 0.0, -way.x)) * width / 2
    middle = root + way * length * 0.45
    shell = nat.Shell()
    r, a, b, t = (shell.vert(q) for q in (root + Vector((0, 0.016, 0)), middle + side, middle - side, root + way * length))
    for face in ((r, a, b), (t, b, a), (r, t, a), (r, b, t)):
        shell.face(face, PETAL)
    shell.commit(p)


def flower_head(p, at, radius, rng):
    """A seed disc facing -y, ringed with petals."""
    at = Vector(at)
    turn = rng.uniform(0, pi)
    lib.lathe(p, SEEDS, [(at.y - 0.03, radius * 0.6), (at.y - 0.012, radius), (at.y + 0.02, radius * 0.9)], centre=(at.x, at.z),
              axis="y", n=10, phase=turn)
    for k in range(12):
        angle = turn + 2 * pi * k / 12
        way = Vector((cos(angle), 0.0, sin(angle)))
        petal(p, at + way * radius * 0.82, way, radius * rng.uniform(0.9, 1.15), radius * 0.62)


def sunflower_plant(p, foot, high, leaves, rng):
    """A stalk from the soil with broad leaves all the way up and one head at the top."""
    foot = Vector((*foot, 0.0))
    top = foot + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.04, 0.02), high - 0.19))
    kit.bar(p, foot, top, 0.022, LEAF, thin=0.7)
    turn = rng.uniform(0, 2 * pi)
    for k in range(leaves):
        share = (k + 0.6) / (leaves + 0.6)
        root = foot.lerp(top, share * 0.88)
        angle = turn + 2.4 * k
        reach = rng.uniform(0.27, 0.36) * (1.15 - 0.4 * share)
        end = root + bearing(angle) * reach + UP * rng.uniform(-0.04, 0.12)
        kit.tip(p, root, end, reach * 0.8, SHADE if share < 0.45 else LEAF, cup=0.2, roll=rng.uniform(-0.6, 0.6))
    flower_head(p, top + Vector((0.0, -0.022, 0.02)), 0.09, rng)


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
