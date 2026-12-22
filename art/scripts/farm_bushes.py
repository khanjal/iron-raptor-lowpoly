"""Bushes and hedges of single leaves (leaf_lib.py), each with a low distant version, to hide someone crouching.

Run:  blender --python art/scripts/farm_bushes.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. A bush or a 2 m piece of hedge is soft lobes of leaf tufts on stems round dark
sheets that leave nothing to look through below a metre; the hedge pieces repeat end to end.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import leaf_lib as leaf
from fresh_lib import Prop

GREENS = ("pine", "plant_green", "corn_green", "corn_leaf")
BLOSSOM = ("alien_violet", "fabric_pink")

PIECES, piece = lib.registry()


@dataclass(frozen=True)
class Plant:
    lobes: tuple
    style: leaf.Foliage
    heart: tuple                # (half width, half depth or 0, height) of the dark sheets inside
    seed: int
    far: tuple                  # the distant outline: (width and height against the lobes, the share of its height that is dark,
    flowers: int = 0            #                       (n, k): every face k of n is dark or, on a flowering one, blossom)


def column(x, z, rx, rz):
    return (x, 0.0, z, rx, 0.37, rz)


def deeper(lobes, share=1.2):
    """A bush's lobes made deeper than wide, so that the sheet running front to back stays inside the leaves."""
    return tuple((x, y, z, rx, ry * share, rz) for x, y, z, rx, ry, rz in lobes)


def bush(count, length, width, **more):
    return leaf.Foliage(count=count, length=length, width=width, tones=GREENS, stem_count=4, **more)


PLANTS = {
    "Bush_01": Plant(deeper(((-.22, .05, .50, .50, .52, .48), (.36, -.12, .42, .44, .46, .40), (.02, .10, .93, .40, .40, .40),
                      (-.05, -.40, .34, .38, .30, .32))), bush(60, .38, .26), (.51, .51, 1.12), 5, (1.3, 1.11, 0.0, (7, 3))),
    "Bush_02": Plant(deeper(((-.38, .05, .48, .42, .42, .47), (.34, .10, .52, .42, .42, .50), (.42, .02, 1.0, .28, .28, .32),
                      (-.02, -.30, .40, .40, .32, .38), (-.18, .12, .86, .32, .32, .32))), bush(66, .36, .24), (.51, .51, 1.12), 18, (1.38, 1.08, 0.0, (3, 1))),
    "Bush_03": Plant(deeper(((-.22, .0, .60, .46, .48, .56), (.28, -.08, .52, .44, .44, .48), (.05, .06, 1.04, .38, .38, .36)), 1.3),
                     leaf.Foliage(count=48, length=.38, width=.26, tones=GREENS[:3], stems=GREENS[0], stem_count=3),
                     (.51, .51, 1.12), 6, (1.3, 1.17, 1.4, (17, 0)), flowers=9),
    "Hedge_01": Plant(tuple(column(x, .62, .37, .62) for x in (-.78, -.27, .27, .78)),
                      bush(92, .31, .21, top=1.25, half=1.0), (1.0, 0.0, 1.12), 9, (1.22, 1.08, 0.0, (5, 0))),
    "Hedge_02": Plant(tuple(column(x, 1.0, .39, 1.0) for x in (-.76, -.26, .26, .76)),
                      bush(100, .40, .27, top=2.0, half=1.0, core_sides=4), (1.0, 0.0, 1.78), 11, (1.38, 1.2, 0.5, (9, 1))),
}


def sheet(half, high, turned, limit):
    """A thin upright slab with uneven edges, never past `limit`; `turned`, it runs along y instead of x."""
    rings = []
    for share, z in ((1.0, 0.0), (1.02, high * 0.36), (0.99, high * 0.7), (1.0, high)):
        x = min(half * share, limit)
        ring = [(-x, -0.003, z), (x, -0.003, z), (x, 0.003, z), (-x, 0.003, z)]
        rings.append([(q[1], -q[0], q[2]) for q in ring] if turned else ring)
    return leaf.loft(rings, GREENS[0])


def heart(p, half_wide, half_deep, high, limit):
    """Dark leaves deep in the middle, seen as shade between the outer ones: nothing shows through below a metre."""
    faces = sheet(half_wide, high, False, limit)
    if half_deep:
        faces += sheet(half_deep, high + 0.008, True, limit)    # a little higher, so that the tops do not flicker
    leaf.add(p, faces)


def near(name, plant):
    p = Prop(f"NT_{name}")
    rng = Random(plant.seed)
    spots = leaf.heap(p, plant.lobes, rng, plant.style)
    heart(p, *plant.heart, limit=plant.style.half or 2.0)
    if plant.flowers:
        leaf.blossoms(p, spots, Random(plant.seed + 1), plant.flowers, BLOSSOM, 0.27)
    return p


def far(name, plant):
    """The distant version: one closed outline, darker below and lighter above."""
    kind, number = name.split("_")
    p = Prop(f"NT_{kind}Far_{number}")
    wide, tall, dark, step = plant.far
    lobes = tuple((x, y, z, rx * wide, ry * wide, rz * tall) for x, y, z, rx, ry, rz in plant.lobes)
    high = leaf.height(lobes, plant.style)
    faces = []
    for k, (_, points) in enumerate(leaf.outline(lobes, GREENS[0], replace(plant.style, floor=0.0))):
        colour = GREENS[0] if sum(q[2] for q in points) < high * dark else GREENS[1]
        if step and k % step[0] == step[1]:
            colour = BLOSSOM[0] if plant.flowers else GREENS[0]
        faces.append((colour, points))
    leaf.add(p, faces)
    return p


for _name, _plant in PLANTS.items():
    piece(_name)(lambda name=_name, plant=_plant: near(name, plant))
    piece(_name.replace("_", "Far_"))(lambda name=_name, plant=_plant: far(name, plant))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
