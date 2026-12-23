"""Bushes and hedges of single leaves (leaf_lib.py), each with a low distant version, to hide someone crouching.

Run:  blender --python art/scripts/farm_bushes.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. A bush is small leaves lying all over one uneven dark form, drawn in at the foot and
wider a third of the way up; a 2 m piece of hedge is soft lobes of leaf tufts on stems round a dark sheet, and repeats end to end.
"""

import sys
from dataclasses import dataclass, replace
from math import atan2, cos, pi, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import leaf_lib as leaf
from fresh_lib import Prop

GREENS = ("pine", "plant_green", "corn_green", "corn_leaf")
BLOSSOM = ("alien_violet", "fabric_pink")
SIDES = 12
# a bush's dark form, ring by ring up it: (share of the height, share of the radius); the top is one point
PROFILE = ((0.0, 0.78), (0.16, 0.93), (0.36, 1.0), (0.68, 0.96), (0.93, 0.81))
FAR_PROFILE = ((0.0, 0.8), (0.36, 1.0), (0.68, 0.96), (0.93, 0.81))
PROUD = 0.07                    # m: how far outside the form the tufts sit
BUDS = (4, 4, 3, 4, 3, 4, 4, 3)     # blossoms in each group

PIECES, piece = lib.registry()


@dataclass(frozen=True)
class Shrub:
    radius: float               # of the dark form, at its widest, before its bulges
    humps: tuple                # (degrees round it, height of the form there): the bulges and the dips between them, in order
    tufts: int
    seed: int
    far: tuple                  # the distant outline: (radius added, height added, the share of the height that is dark,
    shoots: tuple = ()          #   (n, k): every face k of n is light or, on a flowering one, blossom)
    flowers: bool = False       # shoots: (x, y, height of the tip), twigs standing above the rest


@dataclass(frozen=True)
class Hedge:
    lobes: tuple
    style: leaf.Foliage
    heart: tuple                # (half width, height) of the dark sheet inside
    seed: int
    far: tuple                  # the distant outline: (width and height against the lobes, dark share, (n, k) as for a bush)


def column(x, z, rx, rz):
    return (x, 0.0, z, rx, 0.37, rz)


LEAVES = leaf.Foliage(length=0.26, width=0.19, leaves=3, tones=GREENS)
SHRUBS = {
    "Bush_01": Shrub(0.57, ((10, 1.17), (70, 1.035), (125, 1.11), (185, 1.065), (240, 1.19), (310, 1.035)), 165, 5,
                     (0.13, 0.15, 0.8, (3, 1)), ((0.44, 0.08, 1.30), (-0.22, -0.38, 1.33), (-0.36, 0.26, 1.24))),
    "Bush_02": Shrub(0.55, ((0, 1.09), (55, 1.31), (115, 1.09), (175, 1.23), (250, 1.125), (315, 1.18)), 170, 18,
                     (0.13, 0.2, 0.8, (3, 1)), ((0.24, 0.38, 1.49), (-0.46, 0.02, 1.42), (0.38, -0.24, 1.34), (-0.1, -0.32, 1.33))),
    "Bush_03": Shrub(0.56, ((20, 1.22), (80, 1.16), (145, 1.40), (210, 1.18), (275, 1.33), (330, 1.14)), 136, 6,
                     (0.1, 0.2, 0.0, (17, 0)), ((-0.38, 0.28, 1.62), (0.04, -0.42, 1.55), (0.4, 0.18, 1.45)), flowers=True),
}
HEDGES = {
    "Hedge_01": Hedge(tuple(column(x, .62, .37, .62) for x in (-.78, -.27, .27, .78)),
                      leaf.Foliage(count=90, length=.31, width=.21, tones=GREENS, stem_count=4, top=1.25, half=1.0),
                      (1.0, 1.12), 9, (1.22, 1.08, 0.0, (5, 0))),
    "Hedge_02": Hedge(tuple(column(x, 1.0, .39, 1.0) for x in (-.76, -.26, .26, .76)),
                      leaf.Foliage(count=86, length=.40, width=.27, tones=GREENS, stem_count=4, top=2.0, half=1.0, core_sides=4),
                      (1.0, 1.95), 11, (1.42, 1.14, 0.4, (4, 0))),
}


def hump(humps, degrees):
    """The height of the form in the direction `degrees`, smoothly from one hump to the next."""
    for k, (at, high) in enumerate(humps):
        after, next_high = humps[(k + 1) % len(humps)]
        span, into = (after - at) % 360, (degrees - at) % 360
        if into < span:
            return high + (next_high - high) * (1 - cos(pi * into / span)) / 2
    return humps[0][1]


def form(shrub, profile, sides, rng, wider=0.0, taller=0.0):
    """The rings and the top point of a bush's uneven form: it bulges where it is high and draws in between."""
    turn = rng.uniform(0, 2 * pi)
    tops = [hump(shrub.humps, 360 * k / sides) for k in range(sides)]
    low, high = min(h for _, h in shrub.humps), max(h for _, h in shrub.humps)
    bumps = [0.9 + 0.24 * (top - low) / (high - low) + rng.uniform(0.0, 0.04) + 0.02 * (1 + cos(4 * pi * k / sides + turn))
             for k, top in enumerate(tops)]
    rings = []
    for j, (up, share) in enumerate(profile):
        ring = []
        for k in range(sides):
            r = (shrub.radius + wider) * share * (bumps[k] if j else 1.0 + (bumps[k] - 1.0) * 0.4)
            z = up * (tops[k] + taller)
            ring.append((r * cos(2 * pi * k / sides), r * sin(2 * pi * k / sides), z))
        rings.append(ring)
    return rings, (0.0, 0.0, sum(tops) / sides + taller)


def between(a, b, share):
    return leaf.plus(a, leaf.plus(b, a, -1.0), share)


def on_form(rings, apex, band, up, around):
    """The point of the form in `band` (0 is the lowest), `up` of the way through it and `around` of the way round (0 to 1)."""
    sides = len(rings[0])
    k = int(around * sides) % sides
    part = around * sides % 1.0
    low, high = rings[band], rings[band + 1] if band + 1 < len(rings) else [apex] * sides
    a, b = (between(ring[k], ring[(k + 1) % sides], part) for ring in (low, high))
    return between(a, b, up)


def surface_spots(rings, apex, count, rng):
    """Tuft places spread evenly by area over the form: a list of (point, way out)."""
    areas = []
    for j, low in enumerate(rings):
        high = rings[j + 1] if j + 1 < len(rings) else [apex] * len(low)
        wide = sum(leaf.length_of((*q[:2], 0.0)) for q in (*low, *high)) / (2 * len(low))
        tall = sum(leaf.length_of(leaf.plus(h, w, -1.0)) for w, h in zip(low, high)) / len(low)
        areas.append(wide * tall)
    out = []
    for n in range(count):
        share, band = (n + 0.5) / count * sum(areas), 0
        while share > areas[band] and band < len(areas) - 1:
            share -= areas[band]
            band += 1
        point = on_form(rings, apex, band, share / areas[band], (n * leaf.GOLDEN / (2 * pi) + rng.uniform(-0.03, 0.03)) % 1.0)
        rise = 0.1 if band < len(rings) - 2 else 0.5 + 0.4 * (band == len(rings) - 1)
        way = leaf.unit((*leaf.unit((point[0], point[1], 0.0))[:2], rise if band else -0.1))
        proud = PROUD + (rng.uniform(0.0, 0.05) if band == len(rings) - 1 else 0.0)
        out.append((leaf.plus(point, way, proud), way))
    return out


def sprig(spot, style, high, rng):
    """Three or four one-triangle leaves round a place, each broad near the stalk and lying almost flat on the form, so that they cover it."""
    at, out = spot
    share = 0.10 + 0.62 * at[2] / high + 0.25 * max(0.0, out[2]) + rng.uniform(-0.12, 0.12)
    tone = max(1, min(len(style.tones) - 1, int(share * (len(style.tones) - 0.5))))
    first = leaf.unit(leaf.cross(out, (0.0, 0.0, 1.0)))
    second = leaf.cross(out, first)
    number = style.leaves + (rng.random() < 0.3)
    phase = rng.uniform(0, 2 * pi)
    faces = []
    for j in range(number):
        angle = phase + 2 * pi * j / number + rng.uniform(-0.25, 0.25)
        flat = leaf.plus(leaf.plus((0.0, 0.0, 0.0), first, cos(angle)), second, sin(angle))
        way = leaf.unit(leaf.plus(flat, out, rng.uniform(0.04, 0.3)))
        side = leaf.unit(leaf.cross(out, way))
        long, wide = style.length * rng.uniform(0.75, 1.0), style.width * rng.uniform(0.8, 1.0)
        start = leaf.plus(at, out, 0.008 * j - 0.02)        # each at its own depth, so that none flicker
        stalk = leaf.plus(start, way, long * 0.1)
        corners = [leaf.plus(stalk, side, wide * k) for k in (0.62, -0.62)]
        points = [leaf.kept(q, style) for q in (leaf.plus(start, way, long), corners[0], corners[1])]
        faces.append((style.tones[tone - (j % 2)], points))
    return faces


def blossom(at, size, colour, shade, rng):
    """A small closed blossom of four triangles."""
    turn = rng.uniform(0, 2 * pi)
    ring = [leaf.plus(at, (cos(turn + 2 * pi * k / 3), sin(turn + 2 * pi * k / 3), -0.35), size * 0.62) for k in range(3)]
    top = leaf.plus(at, (0.0, 0.0, 1.0), size * 0.55)
    faces = [(colour, [ring[0], ring[2], ring[1]])]
    return faces + [(shade if k == 0 else colour, [ring[k], ring[(k + 1) % 3], top]) for k in range(3)]


def group_places(spots):
    """One spot for each group of blossoms, each in its own part of the way round and clear of the others."""
    chosen = []
    for k in range(len(BUDS)):
        for at, out in spots:
            angle = (atan2(at[1], at[0]) + pi / len(BUDS)) % (2 * pi)
            if int(angle / (2 * pi) * len(BUDS)) == k and all(leaf.length_of(leaf.plus(at, o, -1.0)) > 0.3 for o, _ in chosen):
                chosen.append((at, out))
                break
    return chosen


def flower_groups(spots, high, rng):
    """Blossoms in groups of three to five, all round the upper two thirds, standing just clear of the leaves."""
    upper = [spot for spot in spots if high * 0.4 < spot[0][2] < high * 0.85]
    rng.shuffle(upper)
    faces = []
    for (at, out), number in zip(group_places(upper), BUDS):
        side = leaf.unit(leaf.cross(out, (0.0, 0.0, 1.0)))
        up = leaf.cross(side, out)
        for k in range(number):
            angle = 2 * pi * k / number + rng.uniform(-0.3, 0.3)
            spread = 0.075 if k else 0.02
            place = leaf.plus(leaf.plus(leaf.plus(at, side, spread * cos(angle)), up, spread * sin(angle)), out, 0.11 + 0.006 * k)
            faces += blossom(place, rng.uniform(0.085, 0.1), BLOSSOM[1] if k % 3 else BLOSSOM[0], BLOSSOM[0], rng)
    return faces


def shoot(tip, rng):
    """A twig standing out of the top of a bush, with leaves in turn up it."""
    foot = (tip[0] * 0.7, tip[1] * 0.7, tip[2] - 0.5)
    faces = leaf.loft([leaf.around(foot, 0.014, 0.014, foot[2], 3), leaf.around(tip, 0.006, 0.006, tip[2] - 0.05, 3)], GREENS[0])
    turn = rng.uniform(0, 2 * pi)
    for k in range(9):
        share = 0.46 + 0.06 * k
        start = between(foot, (tip[0], tip[1], tip[2] - 0.08), share)
        way = leaf.unit((cos(turn + 2.4 * k), sin(turn + 2.4 * k), 0.75 if k < 8 else 3.0))
        side = leaf.unit(leaf.cross(way, (0.0, 0.0, 1.0)))
        stalk = leaf.plus(start, way, 0.03)
        points = [leaf.plus(start, way, 0.22), leaf.plus(stalk, side, 0.09), leaf.plus(stalk, side, -0.09)]
        faces.append((GREENS[1 + (k > 3) + (k % 2)], points))
    return faces


def shrub(name, plant):
    p = Prop(f"NT_{name}")
    rng = Random(plant.seed)
    rings, apex = form(plant, PROFILE, SIDES, rng)
    leaf.add(p, leaf.loft(rings, GREENS[0], apex=apex))
    spots = surface_spots(rings, apex, plant.tufts, rng)
    style = replace(LEAVES, tones=GREENS[:3]) if plant.flowers else LEAVES
    high = max(spot[0][2] for spot in spots)
    for spot in spots:
        leaf.add(p, sprig(spot, style, high, rng))
    for tip in plant.shoots:
        twig = shoot(tip, rng)
        if plant.flowers:               # no fourth green on the flowering one
            twig = [(GREENS[min(GREENS.index(c), 2)], points) for c, points in twig]
        leaf.add(p, twig)
    if plant.flowers:
        leaf.add(p, flower_groups(spots, high, Random(plant.seed + 1)))
    leaf.double_sided(p)
    return p


def sheet(half, high, limit):
    """A thin upright slab along x with uneven edges, never past `limit`."""
    rings = []
    for share, z in ((1.0, 0.0), (1.02, high * 0.36), (0.99, high * 0.7), (1.0, high)):
        x = min(half * share, limit)
        rings.append([(-x, -0.003, z), (x, -0.003, z), (x, 0.003, z), (-x, 0.003, z)])
    return leaf.loft(rings, GREENS[0])


def skirt(p, plant, rng):
    """Leaves reaching the ground along both faces of a hedge."""
    style = replace(plant.style, leaves=3)
    for side in (-1.0, 1.0):
        for k in range(9):
            at = (-0.9 + 0.225 * k + rng.uniform(-0.04, 0.04), side * (0.35 + 0.02 * (k % 2)), rng.uniform(0.09, 0.2))
            leaf.add(p, sprig((at, (0.0, side, 0.0)), style, plant.style.top, rng))


def fringe(p, plant, rng):
    """Leaves closing the slits under the top fringe of a tall hedge."""
    style = replace(plant.style, leaves=3)
    for side in (-1.0, 1.0):
        for k in range(8):
            at = (-0.875 + 0.25 * k + rng.uniform(-0.04, 0.04), side * (0.18 + 0.03 * (k % 2)), rng.uniform(1.74, 1.88))
            leaf.add(p, sprig((at, (0.0, side, 0.0)), style, plant.style.top * 0.82, rng))


def hedge(name, plant):
    p = Prop(f"NT_{name}")
    leaf.heap(p, plant.lobes, Random(plant.seed), plant.style)
    leaf.add(p, sheet(*plant.heart, limit=plant.style.half))
    skirt(p, plant, Random(plant.seed + 1))
    if plant.style.top > 1.5:
        fringe(p, plant, Random(plant.seed + 2))
    return p


def outline(name, plant):
    """The distant version's faces (colour, points): one closed shell, darker below and lighter above."""
    if name in SHRUBS:
        wider, taller, dark, step = plant.far
        rings, apex = form(plant, FAR_PROFILE, 8, Random(plant.seed), wider, taller)
        shell, high = leaf.loft(rings, GREENS[0], apex=apex), apex[2]
    else:
        wide, tall, dark, step = plant.far
        lobes = tuple((x, y, z, rx * wide, ry * wide, rz * tall) for x, y, z, rx, ry, rz in plant.lobes)
        shell, high = leaf.outline(lobes, GREENS[0], replace(plant.style, floor=0.0)), leaf.height(lobes, plant.style)
    faces = []
    for k, (_, points) in enumerate(shell):
        colour = GREENS[0] if sum(q[2] for q in points) < high * dark else GREENS[1]
        if step and k % step[0] == step[1]:
            colour = GREENS[0]
            if name in SHRUBS:
                colour = BLOSSOM[0] if plant.flowers else GREENS[2]
        faces.append((colour, points))
    return faces


def far(name, plant):
    kind, number = name.split("_")
    p = Prop(f"NT_{kind}Far_{number}")
    leaf.add(p, outline(name, plant))
    return p


for _near, _plants in ((shrub, SHRUBS), (hedge, HEDGES)):
    for _name, _plant in _plants.items():
        piece(_name)(lambda name=_name, plant=_plant, make=_near: make(name, plant))
        piece(_name.replace("_", "Far_"))(lambda name=_name, plant=_plant: far(name, plant))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
