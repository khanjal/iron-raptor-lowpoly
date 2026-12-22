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
TOMATO, POD = "berry_red", "apple_green"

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


def tomato_plant(p, x, y, rng, leaves=26, fruits=3):
    kit.bar(p, (x, y, 0.0), (x, y, 1.66), 0.022, WOOD, thin=0.85)
    ends = foliage(p, x, y, leaves, 1.45, 0.41, rng)
    for k in range(fruits):
        end = ends[2 + k * (leaves // (fruits + 2))][0]
        kit.globe(p, (end.x, end.y, max(0.07, end.z - 0.03)), 0.06, TOMATO, rng)


def bean_plant(p, x, y, rng, leaves=22, pods=4):
    kit.bar(p, (x, y, 0.0), (x, y, 1.8), 0.02, WOOD, thin=0.85)
    ends = foliage(p, x, y, leaves, 1.65, 0.41, rng)
    for k in range(pods):
        end, root = ends[3 + k * 4]
        out = root.lerp(end, 0.5)
        kit.tip(p, root, (out.x, out.y, max(0.03, root.z - rng.uniform(0.22, 0.28))), 0.06, POD, roll=1.2)


@piece("Tomato_01")
def tomato_one():
    p = Prop("NT_Tomato_01")
    kit.mound(p, 0.3)
    tomato_plant(p, 0.0, 0.0, Random(5501), leaves=80, fruits=8)
    return p


@piece("TomatoRow_01")
def tomato_row():
    p = Prop("NT_TomatoRow_01")
    rng = Random(5502)
    kit.ridge(p, -1.0, 1.0, 0.3)
    for x in kit.spots(4, 2.0):
        tomato_plant(p, x, rng.uniform(-0.03, 0.03), rng, leaves=28)
    return p


@piece("Beans_01")
def beans_one():
    p = Prop("NT_Beans_01")
    kit.mound(p, 0.27)
    bean_plant(p, 0.0, 0.0, Random(5601), leaves=104, pods=8)
    return p


@piece("BeanRow_01")
def bean_row():
    p = Prop("NT_BeanRow_01")
    rng = Random(5602)
    kit.ridge(p, -1.0, 1.0, 0.25)
    for x in kit.spots(5, 2.0):
        bean_plant(p, x, 0.0, rng, leaves=25, pods=2)
    kit.bar(p, (-1.0, 0.0, 1.7), (1.0, 0.0, 1.7), 0.016, WOOD, thin=1.0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
