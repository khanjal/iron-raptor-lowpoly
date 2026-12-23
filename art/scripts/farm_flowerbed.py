"""A flower bed strip, 2 m long and 0.5 m deep, that joins end to end: a soil ridge, broad leaves low down and blooms on upright leaves.

Run:  blender --python art/scripts/farm_flowerbed.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. One mesh; the three bloom colours are paint parts, so a preset is a colour mix.
"""

import sys
from math import pi
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_garden_kit as kit
import fresh_lib as lib
import nature_lib as nat
from farm_corn import UP, bearing
from fresh_lib import Prop
from mathutils import Vector

LEAF = "plant_green"
BLOOMS = ("berry_red", "paint_yellow", "egg_white")
PLANTS = 14                 # along the strip, alternating front and back

PIECES, piece = lib.registry()


def bloom(p, at, radius, colour, rng):
    """An open flower head: four petal points around a raised middle, closed underneath. Eight faces."""
    at = Vector(at)
    turn = rng.uniform(0, pi / 2)
    shell = nat.Shell()
    ring = [shell.vert(at + bearing(turn + pi * k / 2) * radius + UP * radius * 0.25 * (k % 2)) for k in range(4)]
    middle, under = shell.vert(at + UP * radius * 0.45), shell.vert(at - UP * radius * 0.45)
    for k in range(4):
        after = ring[(k + 1) % 4]
        shell.face((ring[k], after, middle), colour)
        shell.face((after, ring[k], under), colour)
    shell.commit(p)


def plant(p, x, y, high, colour, rng):
    """Two broad leaves from the soil and a narrow upright one that carries the bloom."""
    root = Vector((x, y, kit.FOOT))
    turn = rng.uniform(0, 2 * pi)
    for k in range(2):
        end = root + bearing(turn + pi * k) * rng.uniform(0.11, 0.15) + UP * rng.uniform(0.12, 0.2)
        kit.tip(p, root, end, 0.14, LEAF, cup=0.3)
    head = root + bearing(turn + pi / 2) * rng.uniform(0.0, 0.05)
    head.z = high
    kit.tip(p, root, head, 0.07, LEAF, cup=0.25, roll=rng.uniform(-1.0, 1.0))
    bloom(p, head, rng.uniform(0.085, 0.1), colour, rng)


@piece("FlowerBed_01")
def flower_bed():
    p = Prop("NT_FlowerBed_01")
    rng = Random(5901)
    kit.ridge(p, -1.0, 1.0, 0.24)
    for k, x in enumerate(kit.spots(PLANTS, 2.0)):
        back = k % 2
        plant(p, max(-0.9, min(0.9, x)), 0.1 if back else -0.1, rng.uniform(0.44, 0.54) if back else rng.uniform(0.37, 0.47),
              BLOOMS[k % 3], rng)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
