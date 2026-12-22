"""Weeds: the 26 models of group 6 (docs/assets/briefs/nature-ground.md).

Run:  blender --python art/scripts/nature_weeds.py
Every part is one closed solid; leaves, stems and flower heads come from scatter_lib. Leaves and stems start in a root crown or on a
stem, roots go to z = -0.05, each model is then sized to its brief (width over x and y, height above the ground).

Parts of each kind (part, size in m, what it attaches to):
  Dandelion  root crown 0.02 (ground); 5-9 toothed leaves 0.06-0.11 long (crown); flower stems 0.15-0.23 (ground); yellow head 0.06,
             bud 0.03, clock 0.09 of 14-18 spokes on a core 0.02 (stem tips)
  Thistle    stem 0.6-1.0 (ground); branches (stem); spiny leaves 0.1-0.25 (stem, crown); spiny cup 0.05 (stem tip); brush 0.08 (cup)
  Dock       crown; wavy leaves 0.2-0.4 (crown, stem); seed stem 0.9 (ground); rust seed beads 0.02 (stem, side stalks)
  Plantain   crown; oval ribbed or narrow leaves 0.1-0.14 (crown); spike stems 0.15-0.2 (ground); rat-tail ears 0.05 (stem tips)
  Nettle     square stem 0.45-0.8 (ground); crossed pairs of saw-toothed leaves, smaller upwards (stem); hanging tassels (stem)
  Burdock    crown; stem 1.2 (ground); heart leaves 0.3-0.6 on stalks (stem, crown); burs 0.06 (branch tips)
  Ragweed    stem (ground); deeply cut leaves 0.12-0.25 (stem); green flower spikes (stem and branch tips)
  Chickweed  low runners (ground); pairs of tiny oval leaves (runners); white star flowers 0.02 (runner tips)
  Bindweed   square post 0.09 x 1.1 (ground); twining stem (round the post, from the ground); arrow leaves and white trumpets (stem);
             02: runners flat on the ground with the same leaves and trumpets
  Crabgrass  flat jointed stems (ground); short blades (joints); seed stem and 3-4 finger spikes (joint)
  CrackWeeds a crooked line of small grass tufts, little rosettes and plantains, each with its own root
"""

from math import atan2, cos, pi, radians, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
import scatter_lib as sc
from fresh_lib import Prop
from mathutils import Vector

GREEN, DEEP, LIGHT, STEM = "grass", "leaf_dark", "corn_leaf", "corn_green"
YELLOW, GOLD, WHITE, CREAM = "paint_yellow", "golden", "label_white", "cream"
PURPLE, PINK, RUST, DARK_RUST = "alien_violet", "pink", "rust", "rust_dark"
TAN, BROWN, HAY = "tan", "fabric_brown", "hay"
POST, POST_END = "wood_grey", "wood_light"
DEPTH = 0.05

PIECES, piece = lib.registry()

# outlines: (share along the midrib, half width as a share of the half width), and the midrib's own vertices
DANDELION = (((0.14, 0.6), (0.28, 0.22), (0.34, 0.85), (0.48, 0.28), (0.56, 1.0)), (0.5,))
THISTLE = (((0.24, 0.95), (0.33, 0.5), (0.52, 1.0), (0.6, 0.48), (0.77, 0.74)), (0.5,))
NETTLE = (((0.2, 1.0), (0.24, 0.74), (0.45, 0.92), (0.49, 0.62), (0.7, 0.62)), (0.45,))
NETTLE_SMALL = (((0.3, 1.0), (0.36, 0.66), (0.62, 0.7)), (0.45,))
DOCK = (((0.22, 0.8, 0.12), (0.42, 1.0, -0.2), (0.64, 0.8, 0.2), (0.84, 0.46, -0.1)), (0.3, 0.65))
PLANTAIN = (((0.22, 0.7), (0.5, 1.0), (0.78, 0.72)), (0.5,))
NARROW = (((0.3, 0.8), (0.58, 1.0), (0.82, 0.6)), (0.5,))
HEART = (((-0.27, 0.74), (0.12, 1.0, 0.08), (0.46, 0.86, -0.1), (0.76, 0.46, 0.06)), (0.25, 0.6))
ROUND_HEART = (((-0.3, 0.5), (-0.17, 0.98), (0.24, 1.0, 0.06), (0.68, 0.62, -0.05)), (0.36,))
CUT = (((0.2, 0.26), (0.38, 1.0), (0.4, 0.24), (0.66, 0.84), (0.64, 0.22)), (0.5,))
TINY = (((0.5, 1.0),), (0.5,))
ARROW = (((-0.22, 0.8), (0.14, 0.52), (0.55, 0.52)), (0.35,))


# ---- shared helpers ----------------------------------------------------------------------------------------------------------------

def out(angle, reach, z=0.0):
    return sc.bearing(angle) * reach + Vector((0, 0, z))


def arch(start, angle, length, up, down, floor=0.004):
    """The midrib of a leaf from `start`: out towards `angle`, rising `up` degrees, then falling to `down` degrees at its end."""
    first, second = radians(up), radians(down)
    middle = start + out(angle, length * 0.55 * cos(first), length * 0.55 * sin(first))
    end = middle + out(angle, length * 0.45 * cos(second), length * 0.45 * sin(second))
    end.z = max(end.z, floor)
    return [start, middle, end]


def a_leaf(shape, points, width, greens=(GREEN, DEEP), fold=0.34, ribs=(), lobes=None):
    """A leaf of one of the outlines: two greens either side of the midrib."""
    outline, mids = shape
    ribbed = LIGHT if ribs else greens[0]
    return sc.leaf(points, outline, width, (greens[0], greens[1], greens[1], ribbed), mids=mids, fold=fold, ribs=ribs,
                   lobes=lobes, keel=shape is not TINY)


def crown(radius, height, colour=STEM, at=(0.0, 0.0)):
    """The root knot the leaves of a rosette start in: from 5 cm below the ground to just above it."""
    base = Vector((at[0], at[1], -DEPTH))
    return sc.spindle(base, Vector((at[0], at[1], height)), radius, colour, sides=4, waists=(0.82,))


def rosette(shape, count, length, width, rng, up=(12, 40), down=(-30, -5), greens=None, ribs=(), turn=0.0, at=(0.0, 0.0),
            fold=0.34, lobes=None):
    """`count` leaves round a crown, each with its own angle, length and lift."""
    shells = []
    pairs = greens or ((GREEN, DEEP), (LIGHT, GREEN), (DEEP, GREEN))
    for k in range(count):
        angle = turn + k * sc.GOLDEN + rng.uniform(-0.45, 0.45)
        long = length * rng.uniform(0.62, 1.0)
        start = Vector((at[0], at[1], 0.004)) + out(angle, 0.002)
        points = arch(start, angle, long, rng.uniform(*up), rng.uniform(*down))
        points = [points[0], points[-1]] if lobes or shape is NARROW else points    # a spiny or ribbed leaf is stiff
        shells.append(a_leaf(shape, points, width * rng.uniform(0.85, 1.1), pairs[k % len(pairs)], fold=fold, ribs=ribs, lobes=lobes))
    return shells


def stem_line(angle, lean, height, rng, foot=0.01, bend=10):
    """The points of a stem from the ground: a gentle curve leaning towards `angle`."""
    start = out(angle, foot, -DEPTH)
    ground = out(angle, foot, 0.0)
    middle = ground + out(angle, height * 0.55 * sin(radians(lean)), height * 0.55)
    end = middle + out(angle + rng.uniform(-0.3, 0.3), height * 0.45 * sin(radians(lean + bend)), height * 0.45)
    return [start, ground, middle, end]


def stem(points, radius, colour=STEM, sides=3, taper=0.55):
    return sc.stalk(points, radius, colour, sides=sides, taper=taper)


def on(points, z):
    """The point of a stem at height `z`."""
    for a, b in zip(points, points[1:]):
        if b.z >= z > a.z:
            return a.lerp(b, (z - a.z) / (b.z - a.z))
    return points[-1].copy()


def petiole(start, end, radius, colour=STEM):
    return sc.stalk([start, end], radius, colour, taper=0.7)


# ---- dandelion ---------------------------------------------------------------------------------------------------------------------

def yellow_head(tip, rng, radius=0.031):
    """A thick domed head facing up: a ring of notched rays, a smaller raised ring turned half a step, a small green cup."""
    lean = Vector((rng.uniform(-0.3, 0.3), -0.4, 1)).normalized()
    turn = rng.uniform(0, 1)
    centre = tip + lean * radius * 0.42
    return [sc.ball(tip + lean * radius * 0.08, radius * 0.48, (DEEP, STEM), long=0.8, axis=lean),
            sc.ray_head(centre, lean, radius, 9, YELLOW, GOLD, 0.4, 0.3, turn=turn),
            sc.ray_head(centre + lean * radius * 0.36, lean, radius * 0.62, 6, YELLOW, GOLD, 0.55, 0.3, turn=turn + pi / 9)]


def bud(tip):
    return [sc.spindle(tip - Vector((0, 0, 0.006)), tip + Vector((0, 0, 0.03)), 0.011, DEEP, sides=4),
            sc.spindle(tip + Vector((0, 0, 0.018)), tip + Vector((0, 0, 0.042)), 0.006, YELLOW)]


def clock(tip, radius, rng, blown=False):
    """A pale soft globe: a low ball with many very short thin spikes all round; `blown`: half gone, the brown core showing."""
    centre = tip + Vector((0, 0, radius * 0.6))
    gone = Vector((0.7, -0.6, 0.45)).normalized() if blown else None
    ball = radius * 0.62
    shells = [sc.puff(centre, ball, (WHITE, CREAM), gone=gone, core=BROWN)]
    total = 22
    turn = rng.uniform(0, 2 * pi)
    for k in range(total):
        z = 1 - 2 * (k + 0.5) / total
        flat = (1 - z * z) ** 0.5
        way = Vector((cos(turn + k * sc.GOLDEN) * flat, sin(turn + k * sc.GOLDEN) * flat, z))
        if gone and way.dot(gone) > 0.05:
            continue
        shells.append(sc.needle(centre + way * ball * (0.66 if gone else 0.74), centre + way * ball * 1.36, ball * 0.2, WHITE if k % 3 else CREAM))
    return shells


def dandelion(variant, seed):
    rng = Random(seed)
    leaves = {2: 6, 4: 8}.get(variant, 7)
    shells = [crown(0.014, 0.02)]
    for k in range(leaves):                                  # nearly flat, only the tip lifted
        angle = k * sc.GOLDEN + rng.uniform(-0.4, 0.4)
        long = 0.12 * rng.uniform(0.68, 1.0)
        path = arch(out(angle, 0.002, 0.003 + 0.0016 * k), angle, long, rng.uniform(2, 9), rng.uniform(14, 34))
        shells.append(a_leaf(DANDELION, path, long * 0.23, ((GREEN, DEEP), (LIGHT, GREEN), (DEEP, GREEN))[k % 3], fold=0.45))
    heads = {1: ("flower", "flower"), 2: ("clock", "blown"), 3: ("bud", "flower", "clock"), 4: ()}[variant]
    tall = {"flower": 0.175, "clock": 0.175, "blown": 0.13, "bud": 0.11}
    turn = rng.uniform(0, 2 * pi)
    for k, what in enumerate(heads):
        angle = turn + k * 2.3
        high = tall[what] * (0.8 if k and what == "flower" else 1.0)
        tip = out(angle, 0.012 + high * rng.uniform(0.18, 0.3), high)
        shells.append(sc.stalk([out(angle, 0.008, -DEPTH), tip], 0.0042, LIGHT, taper=0.8))
        if what == "flower":
            shells += yellow_head(tip, rng)
        elif what == "bud":
            shells += bud(tip)
        else:
            shells += clock(tip, 0.031, rng, what == "blown")
    return shells


# ---- thistle -----------------------------------------------------------------------------------------------------------------------

def brush(base, axis, radius, height):
    """The purple tuft of a thistle: 7 points spreading to a flat top, from a root inside its cup."""
    axis = Vector(axis).normalized()
    side = sc._side_of(axis)
    over = axis.cross(side)
    shell = nat.Shell()
    rim = []
    for k in range(14):
        angle = k * pi / 7
        far, high = (1.0, 1.0) if k % 2 == 0 else (0.55, 0.8)
        rim.append(shell.vert(base + axis * height * high + (side * cos(angle) + over * sin(angle)) * radius * far))
    low, top = shell.vert(base), shell.vert(base + axis * height * 0.86)
    for k in range(14):
        j = (k + 1) % 14
        shell.face((rim[j], rim[k], low), PURPLE)
        shell.face((rim[k], rim[j], top), PINK if k % 5 == 0 else PURPLE)
    return shell


def thistle_head(tip, axis, size):
    axis = Vector(axis).normalized()
    centre = tip + axis * 0.024 * size
    return [sc.spiky(centre, 0.028 * size, 1.15, (STEM, DEEP), tip=HAY, long=1.15, axis=axis),
            brush(centre + axis * 0.012 * size, axis, 0.046 * size, 0.062 * size)]


def spiny_leaf(path, width, greens):
    return a_leaf(THISTLE, path, width, greens, fold=0.28, lobes=LIGHT)


def spiny_leaves(points, heights, length, width, rng, turn):
    shells = []
    for k, z in enumerate(heights):
        angle = turn + k * sc.GOLDEN + rng.uniform(-0.3, 0.3)
        size = 1.0 - 0.45 * k / max(1, len(heights))
        path = arch(on(points, z), angle, length * size * rng.uniform(0.85, 1.1), rng.uniform(15, 45), rng.uniform(-35, -5))
        shells.append(spiny_leaf([path[0], path[-1]], width * size, ((STEM, DEEP), (GREEN, DEEP))[k % 2]))
    return shells


def spiny_rosette(count, length, width, rng, up, turn=0.0):
    return rosette(THISTLE, count, length, width, rng, up=up, down=(-22, -4), turn=turn, fold=0.28, lobes=LIGHT,
                   greens=((STEM, DEEP), (GREEN, DEEP)))


def tall_thistle(seed):
    rng = Random(seed)
    main = stem_line(0.6, 4, 0.9, rng, foot=0.0)
    main = [main[0], main[2], main[3]]
    shells = [stem(main, 0.016, taper=0.4)]
    shells += thistle_head(main[-1], (0.05, -0.1, 1), 1.0)
    for angle, z, high in ((2.9, 0.42, 0.33), (5.4, 0.55, 0.27)):
        start = on(main, z)
        end = start + out(angle, 0.19, high)
        shells.append(stem([start, end], 0.009))
        shells += thistle_head(end, out(angle, 0.3, 1.0), 0.85)
    shells += spiny_leaves(main, (0.04, 0.11, 0.18, 0.27, 0.35, 0.45, 0.55), 0.34, 0.14, rng, 1.2)
    for angle, z, high in ((2.9, 0.42, 0.33), (5.4, 0.55, 0.27)):                        # on the branches
        branch = [on(main, z), on(main, z) + out(angle, 0.19, high)]
        shells += spiny_leaves(branch, (branch[0].z + high * 0.45,), 0.19, 0.09, rng, angle + 1.4)
    return shells + spiny_leaves(main, (0.72,), 0.3, 0.12, rng, 0.2)


def single_thistle(seed):
    rng = Random(seed)
    main = stem_line(2.0, 6, 0.51, rng, foot=0.0, bend=4)
    shells = [stem([main[0], main[-1]], 0.011, taper=0.5)]
    shells += thistle_head(main[-1], (-0.1, -0.15, 1), 0.95)
    foot = [main[0], Vector((0, 0, 0)), main[-1]]
    return shells + spiny_leaves(foot, (0.03, 0.09, 0.17, 0.25, 0.33, 0.41), 0.26, 0.11, rng, 0.3)


def young_thistle(seed):
    """The first year: a flat star of spiny leaves and two new ones standing in the middle."""
    rng = Random(seed)
    shells = [crown(0.022, 0.025)] + spiny_rosette(3, 0.17, 0.075, rng, (10, 24))
    return shells + spiny_rosette(2, 0.13, 0.05, rng, (48, 60), turn=1.0)


# ---- dock --------------------------------------------------------------------------------------------------------------------------

def seeds(points, low, count, rng):
    """Rust seeds crowded round the upper part of a stalk, from the share `low` of the line `points` to its tip."""
    path = sc.Line(points)
    shells = []
    for k in range(count):
        share = low + (1 - low) * k / count
        at = path.at(share)
        way = out(k * sc.GOLDEN + rng.uniform(-0.3, 0.3), 0.55, rng.uniform(0.6, 1.1)).normalized()
        size = 1.15 - 0.45 * k / count
        shells.append(sc.needle(at - way * 0.008, at + way * 0.055 * size * rng.uniform(0.85, 1.15), 0.034 * size,
                                RUST if k % 3 else DARK_RUST))
    return shells


def tall_dock(seed):
    rng = Random(seed)
    shells = [crown(0.03, 0.03)] + rosette(DOCK, 5, 0.34, 0.09, rng, up=(30, 62), down=(-30, 5))
    main = stem_line(1.0, 3, 0.9, rng, foot=0.0, bend=2)
    shells.append(stem(main, 0.012, taper=0.3))
    shells += seeds(main, 0.6, 14, rng)
    for angle, z, far, top in ((0.3, 0.38, 0.11, 0.78), (3.4, 0.46, 0.12, 0.84), (5.1, 0.5, 0.08, 0.72)):
        start = on(main, z)
        branch = [start, Vector((start.x, start.y, top)) + out(angle, far)]
        shells.append(stem(branch, 0.006))
        shells += seeds(branch, 0.4, 6, rng)
    return shells


def leafy_dock(seed):
    rng = Random(seed)
    shells = [crown(0.03, 0.03)]
    for k in range(6):
        angle = k * sc.GOLDEN + rng.uniform(-0.35, 0.35)
        long = 0.3 * rng.uniform(0.75, 1.05)
        rise = rng.uniform(36, 66)
        path = arch(out(angle, 0.004, 0.006), angle, long, rise, rise - rng.uniform(60, 85))
        shells.append(a_leaf(DOCK, path, 0.072, ((GREEN, DEEP), (LIGHT, GREEN), (DEEP, GREEN))[k % 3], fold=0.3))
    return shells


# ---- plantain ----------------------------------------------------------------------------------------------------------------------

def plantain(variant, seed):
    rng = Random(seed)
    if variant == 1:
        leaves = rosette(PLANTAIN, 4, 0.11, 0.07, rng, up=(10, 24), down=(-18, -4), ribs=((0.42, 0.66),), turn=0.5)
        spikes = ((0.5, 0.185), (3.4, 0.15))
    else:
        leaves = rosette(NARROW, 2, 0.14, 0.03, rng, up=(30, 52), down=(-28, -4), ribs=((0.3, 0.62),))
        leaves += rosette(NARROW, 3, 0.125, 0.026, rng, up=(12, 40), down=(-24, -4), turn=2 * sc.GOLDEN)
        spikes = ((1.7, 0.2), (4.4, 0.165))
    shells = [crown(0.014, 0.018)] + leaves
    for angle, high in spikes:
        tip = out(angle, 0.008 + high * 0.14, high * 0.68)
        shells.append(sc.stalk([out(angle, 0.008, -DEPTH), tip], 0.0035, LIGHT, taper=0.8))
        way = (tip - out(angle, 0.008)).normalized()
        thick = 0.008 if variant == 1 else 0.011
        top = tip + way * high * (0.33 if variant == 1 else 0.24)
        shells.append(sc.spindle(tip - way * 0.008, top, thick, TAN if variant == 1 else BROWN, waists=(0.3, 0.72)))
    return shells


# ---- nettle ------------------------------------------------------------------------------------------------------------------------

def nettle_stem(foot, height, pairs, size, shape, rng, turn, tip_shape=None):
    """A square stem with crossed pairs of drooping leaves, longest in the lower third and smaller upwards."""
    at = Vector((foot[0], foot[1], 0))
    lean = Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0)) * height
    points = [at + Vector((0, 0, -DEPTH)), at + lean * 0.4 + Vector((0, 0, height * 0.5)), at + lean + Vector((0, 0, height))]
    shells = [stem(points, 0.006 + height * 0.008, sides=4, taper=0.35)]
    for k in range(pairs):
        share = k / (pairs - 1)
        node = on(points, height * (0.2 + 0.76 * share))
        long = size * (1.0 - 0.55 * abs(share - 0.2)) * rng.uniform(0.9, 1.08)
        for side in (0, 1):
            angle = turn + k * pi / 2 + side * pi + rng.uniform(-0.2, 0.2)
            up = rng.uniform(5, 25) if k < pairs - 1 else rng.uniform(45, 60)
            path = arch(node, angle, long, up, up - rng.uniform(48, 66))
            leaf_shape = tip_shape if tip_shape and k == pairs - 1 else shape
            shells.append(a_leaf(leaf_shape, path, long * 0.74, ((GREEN, DEEP), (DEEP, GREEN))[k % 2], fold=0.45))
    for side in (0, 1):         # the youngest pair, nearly upright and closing to a point: without it the top looks cut off flat
        path = arch(on(points, height * 0.985), turn + pairs * pi / 2 + side * pi, size * 0.42, 82, 68)
        shells.append(a_leaf(tip_shape or shape, path, size * 0.24, (GREEN, DEEP), fold=0.45))
    return shells


def tall_nettle(seed):
    return nettle_stem((0, 0), 0.78, 6, 0.24, NETTLE, Random(seed), 0.3, tip_shape=NETTLE_SMALL)


def nettle_clump(seed):
    rng = Random(seed)
    shells = []
    feet = (((-0.08, 0.04), 0.43), ((0.08, 0.03), 0.36), ((0.0, -0.08), 0.28), ((-0.11, -0.06), 0.2), ((0.11, -0.05), 0.24))
    for k, (foot, high) in enumerate(feet):
        shells += nettle_stem(foot, high, 3, 0.15, NETTLE_SMALL, rng, 0.5 + k * 1.1)
    return shells


# ---- burdock -----------------------------------------------------------------------------------------------------------------------

def stalked_heart(start, angle, stalk_long, rise, long, width, rng, greens):
    """A heart leaf on its stalk."""
    end = start + out(angle, stalk_long * cos(radians(rise)), stalk_long * sin(radians(rise)))
    path = arch(end - out(angle, 0.008), angle + rng.uniform(-0.2, 0.2), long, rng.uniform(5, 22), rng.uniform(-40, -15), floor=0.02)
    return [petiole(start, end, 0.004 + long * 0.016, LIGHT), a_leaf(HEART, path, width, greens, fold=0.3)]


def bur(tip, size):
    return [sc.spiky(tip + Vector((0, 0, 0.03 * size)), 0.034 * size, 1.2, (PURPLE, BROWN), tip=BROWN, turn=tip.x * 9,
                     axis=(0.2, -0.3, 1))]


def tall_burdock(seed):
    rng = Random(seed)
    main = stem_line(2.4, 3, 1.16, rng, foot=0.0, bend=3)
    shells = [stem(main, 0.022, sides=4, taper=0.3)]
    for k, angle in enumerate((0.2, 2.3, 4.3)):
        long = 0.48 - 0.04 * k
        shells += stalked_heart(Vector((0, 0, 0.012)), angle, 0.22, 46 + 6 * k, long, long * 0.82, rng,
                                ((GREEN, DEEP), (DEEP, GREEN))[k % 2])
    for k, (angle, z) in enumerate(((1.2, 0.48), (4.0, 0.68))):
        shells += stalked_heart(on(main, z), angle, 0.11, 35, 0.32 - 0.07 * k, 0.27 - 0.06 * k, rng, (LIGHT, GREEN))
    shells += bur(main[-1], 1.15)
    for angle, z, high, far in ((0.6, 0.85, 0.2, 0.15), (2.6, 0.78, 0.2, 0.19), (4.6, 0.93, 0.15, 0.13)):
        start = on(main, z)
        end = start + out(angle, far, high)
        shells.append(stem([start, end], 0.008, STEM))
        shells += bur(end, 1.15)
    return shells


def young_burdock(seed):
    """Five big heart leaves, their two round lobes either side of the stalk."""
    rng = Random(seed)
    shells = []
    leaves = ((0.3, 40, 0.38), (1.6, 24, 0.33), (2.85, 46, 0.36), (4.1, 20, 0.4), (5.35, 52, 0.31))
    for k, (angle, rise, long) in enumerate(leaves):
        start = Vector((0, 0, 0.009 - DEPTH))
        end = start + out(angle, long * 0.8 * cos(radians(rise)), long * 0.8 * sin(radians(rise)))
        path = arch(end - out(angle, 0.008), angle + rng.uniform(-0.15, 0.15), long, rng.uniform(8, 20), rng.uniform(-28, -10), floor=0.02)
        shells.append(petiole(start, end, 0.004 + long * 0.016, LIGHT))
        shells.append(a_leaf(ROUND_HEART, path, long * 0.9, ((GREEN, DEEP), (DEEP, GREEN), (LIGHT, GREEN))[k % 3], fold=0.25))
    return shells


# ---- ragweed -----------------------------------------------------------------------------------------------------------------------

def green_spike(base, long, beads, rng):
    """A thin upright spike with small drooping flower cups up it."""
    top = base + Vector((rng.uniform(-0.01, 0.01), rng.uniform(-0.01, 0.01), long))
    shells = [sc.stalk([base - Vector((0, 0, 0.01)), top], 0.0045, STEM, taper=0.5)]
    for k in range(beads):
        at = base.lerp(top, 0.18 + 0.82 * (k + 0.5) / beads)
        way = out(k * sc.GOLDEN, 1.0, -0.4).normalized()
        thick = 0.0125 * (1 - 0.3 * k / beads)
        shells.append(sc.spindle(at - way * 0.004, at + way * thick * 3.0, thick, LIGHT if k % 3 else STEM, sides=3, waists=(0.6,)))
    return shells


def cut_leaves(points, heights, length, rng, turn):
    shells = []
    for k, z in enumerate(heights):
        angle = turn + k * sc.GOLDEN + rng.uniform(-0.3, 0.3)
        long = length * (1.0 - 0.4 * k / len(heights)) * rng.uniform(0.85, 1.1)
        path = arch(on(points, z), angle, long, rng.uniform(20, 45), rng.uniform(-30, 0))
        shells.append(a_leaf(CUT, path, long * 0.8, ((STEM, DEEP), (GREEN, DEEP))[k % 2], fold=0.25))
    return shells


def tall_ragweed(seed):
    rng = Random(seed)
    main = stem_line(4.0, 3, 0.62, rng, foot=0.0, bend=2)
    shells = [stem(main, 0.012, taper=0.45)] + green_spike(main[-1], 0.19, 5, rng)
    for angle, z in ((0.8, 0.27), (3.9, 0.4)):
        start = on(main, z)
        end = start + out(angle, 0.18, 0.22)
        shells.append(stem([start, start + out(angle, 0.12, 0.09), end], 0.007))
        shells += green_spike(end, 0.13, 4, rng)
    return shells + cut_leaves(main, (0.07, 0.14, 0.23, 0.33, 0.43, 0.54), 0.26, rng, 2.0)


def small_ragweed(seed):
    rng = Random(seed)
    main = stem_line(1.0, 5, 0.31, rng, foot=0.0, bend=2)
    shells = [stem(main, 0.007, taper=0.55)] + green_spike(main[-1], 0.09, 4, rng)
    return shells + cut_leaves(main, (0.04, 0.1, 0.17, 0.24), 0.17, rng, 0.4)


# ---- chickweed ---------------------------------------------------------------------------------------------------------------------

def runner(angle, reach, rng):
    """A low crooked stem from the middle of the mat."""
    side = rng.choice((-1, 1))
    start = out(angle, 0.004, -DEPTH)
    ground = out(angle, 0.012, 0.004)
    middle = ground + out(angle + side * rng.uniform(0.4, 0.9), reach * 0.45, rng.uniform(0.01, 0.026))
    return [start, ground, middle, middle + out(angle - side * rng.uniform(0.2, 0.7), reach * 0.55, rng.uniform(-0.006, 0.014))]


def leaf_pair(node, way, long, rng, greens):
    shells = []
    for sign in (-1, 1):
        angle = way + sign * rng.uniform(0.9, 1.7)
        path = [node, node + out(angle, long * rng.uniform(0.75, 1.15), rng.uniform(-0.004, 0.014))]
        shells.append(a_leaf(TINY, path, long * 0.72, greens, fold=0.3))
    return shells


def flower_on(at, high, rng):
    top = at + Vector((0, 0, high))
    return [sc.stalk([at, top], 0.0022, LIGHT),
            sc.star_head(top + Vector((0, 0, 0.002)), (rng.uniform(-0.2, 0.2), -0.25, 1), 0.02, 5, WHITE, STEM, high=0.28, deep=0.35,
                         notch=0.42, turn=rng.uniform(0, 1))]


def chickweed(runners, radius, forks, flowers, leaf, seed):
    """Crooked runners of differing length, some forking, thick with leaves in the middle."""
    rng = Random(seed)
    shells = [crown(0.012, 0.02)]
    greens = ((GREEN, DEEP), (LIGHT, GREEN), (DEEP, GREEN))
    for k in range(runners):
        angle = k * 2 * pi / runners + rng.uniform(-0.45, 0.45)
        points = runner(angle, radius * (1.0, 0.6, 0.85, 0.5)[k % 4] * rng.uniform(0.85, 1.1), rng)
        shells.append(stem(points, 0.0032, LIGHT, taper=0.7))
        path = sc.Line(points)
        for n, share in enumerate((0.3, 0.97) if k % 2 else (0.55, 0.97)):
            shells += leaf_pair(path.at(share), angle, leaf * rng.uniform(0.8, 1.2), rng, greens[(k + n) % 3])
        if k < forks:
            node = path.at(0.55)
            way = angle + rng.choice((-1, 1)) * rng.uniform(0.8, 1.3)
            end = node + out(way, radius * rng.uniform(0.28, 0.45), rng.uniform(-0.004, 0.012))
            shells.append(stem([node, end], 0.0026, LIGHT))
            shells += leaf_pair(end, way, leaf * 0.85, rng, greens[k % 3])
        if k < flowers:
            shells += flower_on(path.at(0.97 if k % 2 else 0.6), 0.03, rng)
    return shells


# ---- bindweed ----------------------------------------------------------------------------------------------------------------------

POST_HALF = 0.045


def square_post():
    """A square timber with a chamfered top."""
    def ring(half, z):
        return [(x * half, y * half, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    rings = [ring(POST_HALF, -DEPTH), ring(POST_HALF, 1.075), ring(POST_HALF * 0.72, 1.1)]
    return nat.Shell().loft(rings, lambda segment, k: POST if segment == 0 else POST_END, caps=(POST, POST_END))


def round_post(angle, gap):
    """The point at `angle` on a square path round the post, `gap` off its faces."""
    way = sc.bearing(angle)
    half = POST_HALF + gap
    return way * (half / max(abs(way.x), abs(way.y)))


def arrow_leaf(node, angle, long, up, down, greens):
    """An arrow leaf on the vine, its foot a little off the stem's middle so that the two overlap."""
    path = arch(node - out(angle, 0.004), angle, long, up, down, floor=0.005)
    return a_leaf(ARROW, path, long * 0.84, greens, fold=0.25)


def white_trumpet(node, way, size):
    way = Vector(way).normalized()
    end = node + way * 0.016
    return [sc.stalk([node, end], 0.003, LIGHT),
            sc.trumpet(end - way * 0.006, way, 0.062 * size, 0.032 * size, WHITE, CREAM)]


def post_bindweed(seed):
    rng = Random(seed)
    # a quarter turn for each segment, from corner to corner, so that the stem lies on the post's faces; 3.5 turns
    start = round_post(-3 * pi / 4, 0.005)
    points = [start - Vector((0, 0, DEPTH)), start + Vector((0, 0, 0.02))]
    for k in range(1, 15):
        points.append(round_post(-3 * pi / 4 + k * pi / 2, 0.005) + Vector((0, 0, 0.02 + 0.07 * k)))
    shells = [square_post(), sc.stalk(points, 0.01, STEM, taper=0.6)]
    path = sc.Line(points)
    for n in range(12):
        node = path.at(0.08 + 0.91 * n / 11)
        face = atan2(node.y, node.x)
        angle = face + (0.7 if n % 2 else -0.7) + rng.uniform(-0.3, 0.3)
        long = (0.19 - 0.005 * n) * rng.uniform(0.85, 1.15)
        shells.append(arrow_leaf(node, angle, long, rng.uniform(-35, -10), rng.uniform(-80, -55), ((GREEN, DEEP), (LIGHT, GREEN))[n % 2]))
    # flowers where the vine crosses the front and the sides, facing out
    for share, angle, size in ((0.2, -1.9, 1.3), (0.38, -0.5, 1.25), (0.52, -2.5, 1.35), (0.68, -1.2, 1.3), (0.96, -1.8, 1.25)):
        node = path.at(share)
        way = out(atan2(node.y, node.x), 0.6) + out(angle, 0.7, 0.4)
        shells += white_trumpet(node, way, size)
    return shells


def runner_leaves(path, angle, shares, k, n, rng):
    """The arrow leaves of a creeping runner, to one side and the other; `n` counts them for the plant, to take turns in colour."""
    shells = []
    for m, share in enumerate(shares):
        way = angle + (rng.uniform(1.0, 2.1) if (m + k) % 2 else -rng.uniform(1.0, 2.1))
        shells.append(arrow_leaf(path.at(share), way, 0.085 * rng.uniform(0.75, 1.15), rng.uniform(10, 35), rng.uniform(-25, 0),
                                 ((GREEN, DEEP), (LIGHT, GREEN))[(n + m) % 2]))
    return shells


def creeping_bindweed(seed):
    rng = Random(seed)
    shells = []
    n = 0
    for k, (angle, reach) in enumerate(((0.2, 0.34), (1.5, 0.24), (2.7, 0.32), (3.9, 0.27), (5.2, 0.36))):
        side = 1 if k % 2 else -1
        start = out(angle, 0.004, 0.008 - DEPTH)
        first = out(angle, 0.02, 0.012)
        second = first + out(angle + side * rng.uniform(0.4, 0.8), reach * 0.35, rng.uniform(0.0, 0.012))
        third = second + out(angle - side * rng.uniform(0.3, 0.7), reach * 0.35, rng.uniform(-0.004, 0.012))
        points = [start, first, second, third, third + out(angle + side * rng.uniform(0.2, 0.6), reach * 0.3, 0.004)]
        points[-1].z = max(points[-1].z, 0.008)
        shells.append(stem(points, 0.006, taper=0.6))
        path = sc.Line(points)
        leaves = runner_leaves(path, angle, (0.4, 0.66, 0.96)[k in (0, 1, 3):], k, n, rng)
        shells += leaves
        n += len(leaves)
        if k != 1:
            node = path.at(0.52 if k % 2 else 0.8)
            shells += white_trumpet(node, out(angle - 1.4 if sin(angle) > 0 else angle, 0.55, 1.0), 0.9)
    crown_shell = crown(0.014, 0.02)
    return shells + [crown_shell]


# ---- crabgrass ---------------------------------------------------------------------------------------------------------------------

def jointed(angle, reach, rng):
    """A flat stem that runs out, turns at a joint and lifts its end."""
    bend = angle + rng.choice((-1, 1)) * rng.uniform(0.25, 0.7)
    start = out(angle, 0.004, 0.008 - DEPTH)
    rise = out(angle, 0.012, 0.008)
    joint = out(angle, reach * 0.5, 0.012)
    return [start, rise, joint, joint + out(bend, reach * 0.45, rng.uniform(0.01, 0.03))], bend


def grass_blade(node, angle, long, rng, colour):
    """A long narrow blade from a joint, lying low."""
    end = node + out(angle, long, rng.uniform(-0.002, 0.035))
    return sc.needle(node - out(angle, 0.003), end, long * 0.17, colour)


def fingers(node, angle, high, rng):
    """A seed stem with its finger-like heads."""
    top = node + out(angle, high * 0.45, high)
    shells = [sc.stalk([node, top], 0.003, LIGHT, taper=0.8)]
    turn = rng.uniform(0, 2 * pi)
    for k in range(4):
        way = out(turn + k * 1.6 + rng.uniform(-0.2, 0.2), 1.0, rng.uniform(0.3, 1.0)).normalized()
        shells.append(sc.spindle(top - way * 0.004, top + way * high * 0.75, 0.0042, TAN if k % 2 else HAY, waists=(0.5,)))
    return shells


def crabgrass(stems, radius, heads, blades, seed):
    rng = Random(seed)
    shells = [crown(0.012, 0.02)]
    for k in range(stems):
        angle = k * sc.GOLDEN + rng.uniform(-0.35, 0.35)
        points, bend = jointed(angle, radius * rng.uniform(0.6, 1.0), rng)
        shells.append(stem(points, 0.0042, (LIGHT, STEM)[k % 2], taper=0.7))
        for n in range(blades):
            node = points[2] if n % 2 else points[3]
            aim = bend + ((0.15, -0.9, 0.85, 1.9)[n % 4] + rng.uniform(-0.3, 0.3))
            shells.append(grass_blade(node, aim, radius * rng.uniform(0.32, 0.55), rng, (GREEN, LIGHT, STEM)[(k + n) % 3]))
        if k < heads:
            shells += fingers(points[2], bend + 1.0, radius * 0.4, rng)
    return shells


# ---- weeds in a crack --------------------------------------------------------------------------------------------------------------

def tuft(at, blades, height, rng):
    """A little grass tuft in a crack: spikes from one spot."""
    shells = []
    turn = rng.uniform(0, 2 * pi)
    for k in range(blades):
        angle = turn + k * sc.GOLDEN + rng.uniform(-0.5, 0.5)
        foot = Vector((at.x, at.y, 0)) + out(angle, rng.uniform(0.002, 0.016))
        tall = height * (1.0 if k == 0 else rng.uniform(0.3, 0.95))
        points = sc.path_points(foot, angle, [radians(rng.uniform(8, 58))], [1.0], max(tall, 0.028))
        shells.append(sc.blade(points, 0.012 * rng.uniform(0.8, 1.4), DEPTH, (GREEN, LIGHT, DEEP)[k % 3]))
    return shells


def small_rosette(at, shape, count, length, rng, flower):
    """A dandelion or plantain growing out of the crack."""
    spot = (at.x, at.y)
    shells = [crown(0.009, 0.014, at=spot)]
    shells += rosette(shape, count, length, length * (0.3 if shape is DANDELION else 0.55), rng, up=(8, 40), down=(-20, 20),
                      turn=rng.uniform(0, 6), at=spot)
    if flower:
        foot = Vector((at.x, at.y, 0))
        top = foot + Vector((0.008, -0.006, length * 0.8))
        shells.append(sc.stalk([foot - Vector((0, 0, DEPTH)), top], 0.0035, LIGHT, taper=0.8))
        shells += yellow_head(top, rng, radius=0.019)
    return shells


def cracked(line, tufts, rng):
    """Tufts along the crooked line through `line`; `tufts` is (share along it, blades, height) each, unevenly spaced."""
    path = sc.Line([Vector((x, y, 0)) for x, y in line])
    shells = []
    for share, blades, height in tufts:
        spot = path.at(share) + Vector((rng.uniform(-0.008, 0.008), rng.uniform(-0.012, 0.012), 0))
        shells += tuft(spot, blades, height, rng)
    return shells


def spread_tufts(shares, sizes, rng, tall):
    """(share, blades, height) for each place; taller the more blades it has."""
    return [(share, blades, 0.03 + tall * blades / max(sizes) * rng.uniform(0.75, 1.0)) for share, blades in zip(shares, sizes)]


def crack_grass(seed):
    rng = Random(seed)
    line = ((-0.4, 0.0), (-0.22, 0.05), (-0.08, -0.03), (0.1, 0.02), (0.22, -0.05), (0.4, 0.0))
    shares = (0.0, 0.05, 0.12, 0.17, 0.22, 0.33, 0.38, 0.46, 0.51, 0.56, 0.68, 0.73, 0.79, 0.86, 0.95, 1.0)
    sizes = (6, 4, 14, 8, 5, 7, 5, 4, 20, 9, 6, 8, 5, 24, 11, 7)
    return cracked(line, spread_tufts(shares, sizes, rng, 0.11), rng)


def crack_mixed(seed):
    rng = Random(seed)
    line = ((-0.45, 0.04), (-0.24, -0.05), (-0.1, 0.03), (0.08, -0.02), (0.27, 0.07), (0.45, 0.0))
    shares = (0.0, 0.06, 0.13, 0.3, 0.36, 0.43, 0.57, 0.64, 0.82, 0.89, 0.94, 1.0)
    sizes = (5, 7, 4, 13, 6, 3, 5, 11, 4, 9, 5, 4)
    shells = cracked(line, spread_tufts(shares, sizes, rng, 0.11), rng)
    path = sc.Line([Vector((x, y, 0)) for x, y in line])
    shells += small_rosette(path.at(0.22), DANDELION, 4, 0.12, rng, True)
    return shells + small_rosette(path.at(0.73), PLANTAIN, 4, 0.085, rng, False)


def crack_corner(seed):
    rng = Random(seed)
    line = ((-0.34, 0.22), (-0.2, 0.26), (-0.06, 0.2), (0.1, 0.25), (0.2, 0.23), (0.22, 0.08), (0.17, -0.06), (0.24, -0.18),
            (0.2, -0.3))
    shares = (0.0, 0.07, 0.2, 0.26, 0.4, 0.46, 0.52, 0.57, 0.7, 0.83, 0.9, 1.0)
    sizes = (5, 4, 5, 4, 8, 14, 9, 6, 5, 11, 4, 4)
    shells = cracked(line, spread_tufts(shares, sizes, rng, 0.12), rng)
    path = sc.Line([Vector((x, y, 0)) for x, y in line])
    shells += small_rosette(path.at(0.33), PLANTAIN, 4, 0.085, rng, False)
    return shells + small_rosette(path.at(0.77), DANDELION, 4, 0.11, rng, True)


# ---- the models --------------------------------------------------------------------------------------------------------------------

def sized(shells, width, height):
    """Centre the model, scale it to `width` (the larger of x and y) and `height` above the ground; what is below ground keeps its
    depth."""
    points = [v for shell in shells for v in shell.verts]
    low = [min(v[k] for v in points) for k in range(2)]
    high = [max(v[k] for v in points) for k in range(2)]
    across = width / max(high[0] - low[0], high[1] - low[1]) if width else 1.0
    up = height / max(v.z for v in points) if height else across
    for v in points:
        v.x = (v.x - (low[0] + high[0]) / 2) * across
        v.y = (v.y - (low[1] + high[1]) / 2) * across
        v.z = v.z * up if v.z > 0 else v.z
    return shells


def built(name, make, args, width, height):
    p = Prop(name)
    for shell in sized(make(*args), width, height):
        shell.commit(p)
    return p


# (key, id, builder, its arguments, width, height; None: as it comes)
MODELS = (
    ("Dandelion01", "Dandelion_01", dandelion, (1, 11), 0.2, 0.22),
    ("Dandelion02", "Dandelion_02", dandelion, (2, 23), 0.2, 0.24),
    ("Dandelion03", "Dandelion_03", dandelion, (3, 35), 0.21, 0.23),
    ("Dandelion04", "Dandelion_04", dandelion, (4, 47), 0.2, None),
    ("Thistle01", "Thistle_01", tall_thistle, (101,), 0.62, 1.0),
    ("Thistle02", "Thistle_02", single_thistle, (113,), 0.34, 0.6),
    ("Thistle03", "Thistle_03", young_thistle, (127,), 0.32, 0.12),
    ("Dock01", "Dock_01", tall_dock, (201,), 0.55, 0.9),
    ("Dock02", "Dock_02", leafy_dock, (213,), None, 0.3),
    ("Plantain01", "Plantain_01", plantain, (1, 301), 0.2, 0.18),
    ("Plantain02", "Plantain_02", plantain, (2, 313), 0.2, 0.2),
    ("Nettle01", "Nettle_01", tall_nettle, (401,), 0.36, 0.8),
    ("Nettle02", "Nettle_02", nettle_clump, (413,), 0.4, 0.45),
    ("Burdock01", "Burdock_01", tall_burdock, (503,), 0.95, 1.2),
    ("Burdock02", "Burdock_02", young_burdock, (517,), 0.85, 0.35),
    ("Ragweed01", "Ragweed_01", tall_ragweed, (601,), 0.48, 0.8),
    ("Ragweed02", "Ragweed_02", small_ragweed, (613,), 0.27, 0.4),
    ("Chickweed01", "Chickweed_01", chickweed, (8, 0.15, 5, 3, 0.038, 701), 0.3, 0.06),
    ("Chickweed02", "Chickweed_02", chickweed, (9, 0.25, 4, 4, 0.052, 719), 0.5, 0.06),
    ("Bindweed01", "Bindweed_01", post_bindweed, (801,), None, 1.1),
    ("Bindweed02", "Bindweed_02", creeping_bindweed, (813,), 0.6, None),
    ("Crabgrass01", "Crabgrass_01", crabgrass, (7, 0.2, 1, 3, 901), 0.4, None),
    ("Crabgrass02", "Crabgrass_02", crabgrass, (9, 0.3, 3, 4, 917), 0.6, None),
    ("CrackWeeds01", "CrackWeeds_01", crack_grass, (1001,), 0.8, None),
    ("CrackWeeds02", "CrackWeeds_02", crack_mixed, (1013,), 0.95, None),
    ("CrackWeeds03", "CrackWeeds_03", crack_corner, (1027,), 0.62, None),
)

for _key, _id, _make, _args, _width, _height in MODELS:
    piece(_key)(lambda n=f"NT_{_id}", m=_make, a=_args, w=_width, h=_height: built(n, m, a, w, h))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
