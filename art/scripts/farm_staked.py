"""Tomatoes on stakes and beans on poles, tall and dense enough to hide someone crouching: a single plant and a 2 m row of each.

Run:  blender --python art/scripts/farm_staked.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. One mesh each: stakes standing in the soil, single folded leaves coming off
them from the ground up, turned every way, and the fruit hanging at the leaf ends.
"""

import sys
from math import pi
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_garden_kit as kit
import fresh_lib as lib
from farm_corn import UP, bearing
from fresh_lib import Prop
from mathutils import Vector

DARK, LIGHT, WOOD = "leaf_dark", "corn_green", "wood_light"
TOMATO, POD = "berry_red", "lettuce_heart"
RIPENING, UNRIPE = "food_orange", "apple_green"
TRUSS = (TOMATO, TOMATO, RIPENING, TOMATO, UNRIPE)

PIECES, piece = lib.registry()

def foliage(p, x, y, count, top, long, rng):
    """`count` leaves off a stake from near the ground to `top`, a golden angle apart, shorter towards the top, darker below.
    Returns each one's end and a point inside it."""
    ends = []
    turn = rng.uniform(0, 2 * pi)
    for k in range(count):
        share = (k + 0.5) / count
        z = 0.06 + (top - 0.06) * share
        angle = turn + 2.39996 * k + rng.uniform(-0.3, 0.3)
        reach = long * (1.02 - 0.32 * share) * rng.uniform(0.82, 1.18)
        end = Vector((x, y, max(0.04, z + rng.uniform(-0.12, 0.14)))) + bearing(angle) * reach
        inside = kit.tip(p, (x, y, z), end, reach * 0.78, DARK if share < 0.45 else LIGHT, cup=0.22,
                roll=rng.uniform(0.5, 1.4) * (1 if k % 2 else -1))
        ends.append((end, inside))
    return ends


def spread(ends, count, low, high, rng):
    """`count` leaf ends for the fruit: evenly up the plant from `low` to `high`, each a third of a turn on from the last."""
    chosen = []
    turn = rng.uniform(0, 2 * pi)
    for k in range(count):
        height = low + (high - low) * (k + 0.5) / count
        way = bearing(turn + 2 * pi * k / 3)

        def miss(item, height=height, way=way):
            end = item[0]
            flat = Vector((end.x, end.y, 0.0))
            return abs(end.z - height) + 0.25 * (1.0 - flat.normalized().dot(way)) - 0.3 * flat.length
        chosen.append(min((e for e in ends if e not in chosen), key=miss))
    return chosen


def truss(p, hold, number, first, rng):
    """`number` tomatoes hanging in a bunch from the end of a leaf, touching it and each other."""
    side = bearing(rng.uniform(0, 2 * pi))
    end, inside = hold
    top = end.lerp(inside, 0.2) - UP * 0.012
    places = (top, top + side * 0.042 - UP * 0.016, top - side * 0.038 - UP * 0.022, top - UP * 0.055, top - side * 0.03 + UP * 0.022)
    for k, at in enumerate(places[:number]):
        kit.globe(p, (at.x, at.y, max(0.046, at.z)), 0.046, TRUSS[(first + k) % len(TRUSS)], rng)


def tomato_plant(p, x, y, rng, leaves, bunches, long=0.41):
    """`bunches` is the number of tomatoes in each truss."""
    kit.bar(p, (x, y, 0.0), (x, y, 1.66), 0.022, WOOD, thin=0.85)
    ends = foliage(p, x, y, leaves, 1.45, long, rng)
    local = [(end - Vector((x, y, 0.0)), inside) for end, inside in ends]
    stake = Vector((x, y, 0.0))
    for k, (end, inside) in enumerate(spread(local, len(bunches), 0.25, 1.35, rng)):
        truss(p, (end + stake, inside), bunches[k], 2 * k, rng)


def bean_plant(p, x, y, rng, leaves, bunches, long=0.41):
    """`bunches` of three long pods hanging from leaf ends."""
    kit.bar(p, (x, y, 0.0), (x, y, 1.8), 0.02, WOOD, thin=0.85)
    ends = foliage(p, x, y, leaves, 1.65, long, rng)
    local = [(end - Vector((x, y, 0.0)), inside) for end, inside in ends]
    for end, inside in spread(local, bunches, 0.45, 1.55, rng):
        at = (end + Vector((x, y, 0.0))).lerp(inside, 0.35)
        side = bearing(rng.uniform(0, 2 * pi))
        for k in (-1.0, 0.0, 1.0):
            root = at + side * 0.004 * k
            low = at + side * 0.06 * k + Vector((end.x, end.y, 0.0)).normalized() * 0.03 - UP * rng.uniform(0.2, 0.28)
            kit.tip(p, root, (low.x, low.y, max(0.03, low.z)), 0.045, POD, roll=1.2 + 0.7 * k)


@piece("Tomato_01")
def tomato_one():
    p = Prop("NT_Tomato_01")
    kit.mound(p, 0.3)
    tomato_plant(p, 0.0, 0.0, Random(5501), 70, (4, 3, 5, 4, 3, 4))
    return p


@piece("TomatoRow_01")
def tomato_row():
    p = Prop("NT_TomatoRow_01")
    p.post = kit.tile(2.0)
    rng = Random(5502)
    kit.ridge(p, -1.0, 1.0, 0.3)
    for x in kit.spots(4, 2.0):
        tomato_plant(p, x, rng.uniform(-0.03, 0.03), rng, 21, (3, 3), long=0.48)
    return p


@piece("Beans_01")
def beans_one():
    p = Prop("NT_Beans_01")
    kit.mound(p, 0.27)
    bean_plant(p, 0.0, 0.0, Random(5601), 100, 9)
    return p


@piece("BeanRow_01")
def bean_row():
    p = Prop("NT_BeanRow_01")
    p.post = kit.tile(2.0)
    rng = Random(5602)
    kit.ridge(p, -1.0, 1.0, 0.25)
    for x in kit.spots(5, 2.0):
        bean_plant(p, x, 0.0, rng, 20, 2, long=0.48)
    kit.bar(p, (-1.0, 0.0, 1.7), (1.0, 0.0, 1.7), 0.016, WOOD, thin=1.0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
