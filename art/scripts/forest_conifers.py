"""Forest conifers for the campground: balsam fir, Douglas fir, white pine, cedar and black spruce.

Run:  blender --python art/scripts/forest_conifers.py
Sizes and parts are in docs/assets/briefs/campground-trees.md. Each is one mesh with the palette material, nothing moves and there are no
transparent cards. The origin is on the ground at the trunk's middle; the trunk runs ROOT_DEPTH below it.
"""

import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forest_lib as wood
import fresh_lib as lib
from fresh_lib import Prop

BARK, PLATES, DEAD = "bark", "log", "dead_wood"
NEEDLES, TIPS, SHADE = "pine", "plant_green", "leaf_dark"
PINE_BOUGH = (TIPS, NEEDLES)

PIECES, piece = lib.registry()


def _stack(p, layers, look, rng, lean=lambda z: (0.0, 0.0)):
    """Whorls from (z, radius, droop, rise, boughs) rows, each turned against the one below."""
    for i, (z, radius, droop, rise, boughs) in enumerate(layers):
        wood.whorl(p, wood.Whorl(z, radius, droop, rise, boughs, turn=2.4 * i + rng.uniform(-0.2, 0.2), centre=lean(z)), look, rng)


def _root(radius, centre=(0.0, 0.0)):
    return (-wood.ROOT_DEPTH, radius, centre)


@piece("Conifer_02")
def balsam_fir():
    p = Prop("NT_Conifer_02")
    rng = Random(3102)
    wood.trunk(p, (_root(0.06), (0.0, 0.055, (0, 0)), (2.6, 0.02, (0, 0))), 6, BARK)
    layers = ((0.47, 0.90, 0.30, 0.55, 6), (0.83, 0.82, 0.29, 0.55, 5), (1.19, 0.72, 0.27, 0.54, 5), (1.55, 0.62, 0.25, 0.52, 5),
              (1.90, 0.51, 0.22, 0.48, 5), (2.24, 0.39, 0.19, 0.44, 4), (2.55, 0.27, 0.15, 0.65, 4))
    _stack(p, layers, wood.Look(NEEDLES, TIPS, notch=0.55), rng)
    return p


@piece("Conifer_03")
def douglas_fir():
    p = Prop("NT_Conifer_03")
    rng = Random(3103)
    stations = (_root(0.52), (0.0, 0.45, (0, 0)), (1.4, 0.39, (0, 0)), (5.0, 0.34, (0, 0)), (10.0, 0.28, (0, 0)), (20.2, 0.05, (0, 0)))
    wood.trunk(p, stations, 6, BARK, plate=PLATES, flute=0.06, rng=rng)
    for z, angle, length in ((3.3, 0.4, 0.45), (4.8, 3.5, 0.7), (6.0, 1.9, 0.35), (6.9, 5.3, 0.8), (7.9, 2.8, 0.5)):
        base = wood.around(angle, 0.15, z)
        tip = wood.around(angle, 0.38 + length, z - 0.15)
        wood.limb(p, (base, tip), (0.2, 0.13), BARK, end=DEAD)
    look = wood.Look(NEEDLES, SHADE, notch=0.62, ragged=0.2)
    # height, radius, droop, rise, boughs, offset x, offset y
    for i, (z, radius, droop, rise, boughs, x, y) in enumerate((
            (8.9, 1.9, 0.6, 1.5, 3, 0.8, -0.3), (10.3, 3.1, 0.85, 2.3, 5, -0.35, 0.2), (12.3, 2.5, 0.7, 2.0, 4, 0.55, 0.35),
            (13.7, 3.0, 0.8, 2.3, 5, -0.4, -0.3), (15.7, 2.1, 0.6, 1.9, 4, 0.45, 0.0), (16.9, 2.35, 0.65, 2.1, 4, -0.25, 0.2),
            (18.5, 1.85, 0.55, 1.7, 4, 0.1, -0.15), (19.5, 1.45, 0.45, 1.5, 4, 0.0, 0.0))):
        wood.whorl(p, wood.Whorl(z, radius, droop, rise, boughs, 2.4 * i + rng.uniform(-0.3, 0.3), (x, y)), look, rng)
    return p


# height of a tier, then (heading, reach) of each of its boughs; the longest a third of the way up and toward +x
PINE_TIERS = ((5.0, ((0.2, 2.6), (3.4, 1.4))), (6.05, ((1.9, 2.3), (5.0, 2.8))), (7.45, ((0.1, 3.7), (2.8, 2.3), (4.6, 1.9))),
              (8.35, ((0.9, 3.2), (2.2, 2.0), (5.6, 3.3))), (9.75, ((6.1, 3.1), (3.5, 2.6))),
              (10.6, ((5.2, 2.3), (1.9, 2.7))), (12.0, ((0.5, 2.6), (3.0, 1.7))), (12.85, ((4.9, 2.0), (1.8, 1.4))),
              (13.95, ((0.2, 1.4), (3.3, 1.0))))


@piece("Conifer_04")
def white_pine():
    p = Prop("NT_Conifer_04")
    rng = Random(3104)
    stations = (_root(0.38), (0.0, 0.33, (0, 0)), (8.0, 0.2, (0, 0)), (14.45, 0.05, (0, 0)))
    wood.trunk(p, stations, 6, BARK)
    for z, boughs in PINE_TIERS:
        for i, (heading, reach) in enumerate(boughs):
            lift = z - 0.15 + (i - 1) * 0.22 + rng.uniform(-0.1, 0.1)
            wood.fan(p, wood.Fan(lift, heading + rng.uniform(-0.15, 0.15), reach, rng.uniform(0.52, 0.64), 0.26 * reach), PINE_BOUGH, rng)
    # the blunt top: two short boughs turned up
    wood.fan(p, wood.Fan(14.45, 1.4, 0.9, 0.45, 0.25), PINE_BOUGH, rng)
    wood.fan(p, wood.Fan(14.1, 4.6, 1.1, 0.45, 0.3), PINE_BOUGH, rng)
    return p


@piece("Conifer_05")
def cedar():
    p = Prop("NT_Conifer_05")
    rng = Random(3105)
    stations = (_root(0.44), (0.0, 0.37, (0, 0)), (0.9, 0.22, (0, 0)), (10.7, 0.06, (0, 0)))
    wood.trunk(p, stations, 8, BARK, flute=0.22, rng=rng)
    look = wood.Look(SHADE, TIPS, notch=0.7, ragged=0.14)
    # height, radius, droop, rise, boughs
    for i, (z, radius, droop, rise, boughs) in enumerate((
            (1.35, 1.35, 0.75, 1.8, 6), (2.45, 1.45, 0.75, 1.9, 6), (3.55, 1.38, 0.7, 1.9, 5), (4.65, 1.42, 0.7, 1.9, 5),
            (5.75, 1.30, 0.7, 1.9, 5), (6.85, 1.22, 0.65, 1.85, 5), (7.95, 1.05, 0.6, 1.75, 5), (9.0, 0.85, 0.55, 1.6, 5),
            (10.0, 0.62, 0.45, 1.2, 4))):
        wood.skirt(p, wood.Whorl(z, radius, droop, rise, boughs, 2.4 * i + rng.uniform(-0.2, 0.2)), look, rng)
    # the leader: up out of the top skirt, its slim tip leaning to one side
    wood.limb(p, ((0, 0, 10.6), (0.03, 0, 11.4), (0.11, 0, 11.85), (0.25, 0, 12.15)), (0.34, 0.19, 0.1, 0), TIPS, sides=4)
    return p


@piece("Conifer_06")
def black_spruce():
    p = Prop("NT_Conifer_06")
    rng = Random(3106)

    def lean(z):
        return (0.55 * max(z, 0.0) / 8.0, 0.0)

    wood.trunk(p, [_root(0.14)] + [(z, r, lean(z)) for z, r in ((0.0, 0.12), (4.0, 0.08), (7.7, 0.03))], 5, BARK)
    for k, z in enumerate((0.55, 0.9, 1.2, 1.45, 1.75, 2.0, 2.3)):
        angle = 2.4 * k + rng.uniform(-0.3, 0.3)
        tip = wood.around(angle, rng.uniform(0.4, 0.65), z - rng.uniform(0.08, 0.2), lean(z))
        wood.limb(p, (wood.around(angle, 0.0, z, lean(z)), tip), (0.055, 0), DEAD)
    layers = ((2.6, 0.74, 0.42, 0.65, 5), (3.15, 0.64, 0.36, 0.75, 4), (3.45, 0.58, 0.34, 0.7, 4), (3.75, 0.82, 0.42, 0.7, 5), (4.3, 0.68, 0.36, 0.8, 4),
              (4.6, 0.56, 0.32, 0.75, 4), (4.95, 0.74, 0.40, 0.75, 4), (5.5, 0.60, 0.34, 0.85, 4), (5.85, 0.54, 0.3, 0.75, 4), (6.2, 0.68, 0.32, 0.7, 4), (6.6, 0.88, 0.36, 0.7, 5),
              (6.95, 0.84, 0.34, 0.7, 5), (7.3, 0.66, 0.28, 0.6, 4), (7.55, 0.42, 0.2, 0.45, 3))
    _stack(p, layers, wood.Look(NEEDLES, "roof_green", notch=0.36, ragged=0.28, full=False), rng, lean)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
