"""Rocks, cave pieces and ice: boulders, clusters, flat stones, pebbles, stalagmites, stalactites, ice blocks and icicles.

Run:  blender --python art/scripts/nature_rocks.py
Sizes and parts are in docs/assets/briefs/nature.md. Front is -Y. A thing that stands has its foot on z = 0; a thing that hangs
(stalactites, icicles) has its mount at z = 0 and hangs below it.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

STONE, WORN = "rock", "hair_grey"
PALE, CREAM, DAMP, RUST = "stucco", "cream", "laminate", "rust"
SAND, BAND, BLUE_STONE, BROWN_STONE = "tan", "tan_uniform", "shingle", "fabric_brown"
ICE, SNOW = "clear_water", "label_white"

PIECES, piece = lib.registry()


# ---- boulders ----------------------------------------------------------------------------------------------------------------------

@piece("Boulder01")
def boulder_erratic():
    """A glacial erratic: rounded, a broad low belly, a few big worn facets."""
    p = Prop("NT_Boulder_01")
    worn = [((0.15, -0.35, 1), 0.76), ((-0.9, -0.5, 0.45), 0.82), ((0.85, -0.3, 0.65), 0.82)]
    nat.cut_rock(p, (0, 0, 0), (1.5, 1.2, 1.0), 11, 34, depth=(0.9, 1.0), big=worn, sink=0.32, up=0.45)
    return p


def block_points():
    """The frost-split block before it split: a squarish solid with big slanting corners broken off it."""
    cuts = [((1, 0, 0.12), 0.88), ((-1, 0, 0.2), 0.86), ((0, -1, 0.1), 0.82), ((0, 1, 0.15), 0.84), ((0.1, -0.05, 1), 0.86),
            ((-1, -0.15, 0.85), 0.82), ((1, 0.2, 0.7), 0.88), ((-0.75, -0.75, 0.05), 0.98), ((0.8, -0.6, -0.05), 1.02),
            ((-0.2, -0.7, 0.75), 0.93), ((0.3, 0.7, 0.7), 0.98), ((-0.85, 0.6, 0.25), 1.05)]
    return nat.rock_points((1.6, 1.2, 1.3), 5, 8, depth=(1.05, 1.25), big=cuts, sink=0.16)


@piece("Boulder02")
def boulder_split():
    """A frost-split block: the smaller half has come away, leaning out and standing lower, over a wedge of a crack."""
    p = Prop("NT_Boulder_02")
    hinge, split, lean = 0.2, 0.16, radians(8)
    way = Vector((cos(radians(-6)), sin(radians(-6)), 0))
    pivot = Vector((split, 0, hinge))
    whole = block_points()
    big = nat.clip(whole, pivot, way)
    small = nat.clip(nat.clip(whole, pivot, -way), (split, 0, 1.19), (0.22, -0.08, 1))
    turn = Matrix.Rotation(lean, 3, way.cross(Vector((0, 0, 1))) * -1)
    small = nat.foot([turn @ (pt - pivot) + pivot for pt in small])
    # keep its underside off the other half's: two faces never share the floor
    small = nat.clip(small, (split, 0, 0), -way * 0.1 - Vector((0, 0, 0.04)))
    nat.fit(big + small, (1.7, 1.2, 1.3))
    for half in (big, small):
        nat.add_stone(p, half, STONE, top=WORN)
    return p


def bed_points(shape, z0, z1, joints, rng):
    """One sandstone bed: a flat slab of the boulder's outline, broken back to its own joints (normal, distance)."""
    top = rng.uniform(0.95, 0.99)
    points = nat.ring(shape, z0, 1.05, 0.7) + nat.ring(shape, z1, 1.05 * top, 0.7 * top)
    for normal, dist in joints:
        way = Vector(normal).normalized()
        points = nat.clip(points, way * dist, way)
    return points


@piece("Boulder03")
def boulder_sandstone():
    """Bedded sandstone: five beds tilted 8 degrees, ledges stepping out on the right, a flat broken top."""
    p = Prop("NT_Boulder_03")
    rng = Random(33)
    shape = nat.outline(11, rng, 0.08)
    front, back, left, right = (0.05, -1, 0.14), (0.0, 1, 0.16), (-1, -0.05, 0.2), (1, 0.1, 0.1)
    low_corner, high_corner = (0.7, -0.72, 0.15), (-0.7, -0.62, 0.45)
    # (thickness, colour, distance of the front, back, left and right joints, low corner, high corner; None = not broken there)
    beds = ((0.37, SAND, (0.62, 0.65, 0.97, 1.0, 0.92, None)), (0.15, BAND, (0.592, 0.625, 0.95, 0.8, 0.895, None)),
            (0.29, SAND, (0.605, 0.637, 0.962, 0.9, None, 0.8)), (0.075, "terracotta", (0.578, 0.61, 0.937, 0.82, None, 0.778)),
            (0.22, SAND, (0.56, 0.6, 0.92, 0.85, None, 0.76)))
    tilt = Matrix.Rotation(radians(8), 3, "Y")
    stack, z = [], -0.17
    for thick, colour, reach in beds:
        joints = [(n, d) for n, d in zip((front, back, left, right, low_corner, high_corner), reach) if d]
        if colour == SAND and z > 0.6:                          # the top bed broke off flat, with one step out of it
            joints += [((-0.1, 0.05, 1), z + thick - 0.02), ((0.55, -0.3, 0.8), 0.93)]
        points = bed_points(shape, z, z + thick, joints, rng)
        stack.append((nat.foot([tilt @ pt for pt in points]), colour))
        z += thick - 0.01
    nat.fit([pt for pts, _ in stack for pt in pts], (2.0, 1.3, 1.1))
    for pts, colour in stack:
        nat.add_stone(p, pts, colour, flatten=6.0)
    return p


# ---- clusters ----------------------------------------------------------------------------------------------------------------------

def leaning(size, seed, planes, degrees, toward):
    """A rounded field stone tipped `degrees` against the neighbour it stands beside (`toward`: its direction from that neighbour)."""
    pts = nat.rock_points(size, seed, planes, depth=(0.86, 1.02), big=[((0.2, -0.3, 1), 0.76)], sink=0.28)
    way = Vector((cos(radians(toward)), sin(radians(toward)), 0))
    tip = Matrix.Rotation(radians(degrees), 3, way.cross(Vector((0, 0, 1))))
    return nat.foot([tip @ pt for pt in pts])


def tucked(anchor, size, seed, planes, toward, overlap=0.27):
    """A stone of `size` leaning on `anchor` from the direction `toward`, `overlap` of its width buried in it."""
    return nat.beside(anchor, leaning(size, seed, planes, 5, toward), toward, overlap * size[0])


@piece("RockCluster01")
def cluster_field():
    """Field stones: one big, two middle and three small ones leaning on each other."""
    p = Prop("NT_RockCluster_01")
    big = nat.rock_points((1.05, 0.9, 0.66), 41, 19, depth=(0.86, 1.02), big=[((-0.2, -0.4, 1), 0.74), ((0.9, -0.5, 0.3), 0.8)])
    left = tucked(big, (0.72, 0.66, 0.43), 47, 16, 196, 0.16)
    right = tucked(big, (0.66, 0.66, 0.39), 43, 16, 18, 0.16)
    front = tucked(big, (0.45, 0.42, 0.27), 44, 12, 262)
    third = tucked(left, (0.38, 0.36, 0.23), 52, 11, 285)
    fourth = tucked(right, (0.34, 0.34, 0.2), 46, 11, 260)
    stones = [big, left, right, front, third, fourth]
    nat.fit([pt for s in stones for pt in s], (1.8, 1.4, 0.68))
    for stone in stones:
        nat.add_stone(p, stone, STONE, top=WORN)
    return p


def stratum(size, base, top, lean=25):
    """A thick slab of rock (thickness, depth, height) broken off along `top`, a (normal) through its height, then leaned over to +x."""
    thick, depth, height = size
    points = box_points((-thick / 2, -depth / 2, -0.4), (thick / 2, depth / 2, height + 0.3))
    points = nat.clip(points, (0, 0, height), top)
    points = nat.clip(points, (thick * 0.3, -depth * 0.5, 0), (0.7, -0.7, 0.15))
    points = nat.clip(points, (-thick * 0.4, depth * 0.45, 0), (-0.6, 0.75, 0.1))
    points = nat.clip(points, (-thick * 0.5, -depth * 0.36, height * 0.8), (-0.5, -0.8, 0.5))
    tip = Matrix.Rotation(radians(lean), 3, "Y")
    return nat.foot([tip @ pt + Vector((base[0], base[1], 0)) for pt in points])


def fallen(size, centre, turn, seed):
    """A block that has dropped off the outcrop and lies at its foot."""
    points = nat.rock_points(size, seed, 6, depth=(0.95, 1.2), sink=0.16,
                             big=[((1, 0.1, 0), 0.8), ((-1, 0, 0.15), 0.8), ((0, -1, 0), 0.8), ((0, 1, 0), 0.82), ((0.15, 0, 1), 0.75)])
    spin = Matrix.Rotation(radians(turn), 3, "Z")
    return [spin @ pt + Vector((centre[0], centre[1], 0)) for pt in points]


@piece("RockCluster02")
def cluster_outcrop():
    """A broken outcrop: thick slabs of strata all leaning the same way, two fallen blocks at their foot."""
    p = Prop("NT_RockCluster_02")
    stones = [stratum((0.32, 0.72, 0.66), (-0.5, 0.02), (-0.45, -0.1, 1)), stratum((0.36, 0.9, 1.27), (-0.18, 0.08), (0.3, -0.25, 1)),
              stratum((0.31, 0.82, 0.95), (0.14, -0.03), (-0.55, 0.15, 1)), stratum((0.35, 0.7, 0.72), (0.46, 0.09), (0.25, 0.3, 1)),
              fallen((0.42, 0.34, 0.27), (-0.42, -0.45), 25, 58), fallen((0.34, 0.31, 0.22), (0.36, -0.42), -30, 59)]
    nat.fit([pt for s in stones for pt in s], (1.6, 1.2, 1.3))
    for stone in stones:
        nat.add_stone(p, stone, STONE, top=WORN)
    return p


# ---- flat stones, pebbles, cairn -------------------------------------------------------------------------------------------------

def slab(p, shape, z0, thick, rx, ry, centre=(0.0, 0.0)):
    """A flat stone: a worn edge round a flat top."""
    rings = [nat.ring(shape, z0, rx * 0.9, ry * 0.9, centre), nat.ring(shape, z0 + thick * 0.55, rx, ry, centre),
             nat.ring(shape, z0 + thick, rx * 0.88, ry * 0.88, centre)]
    nat.Shell().loft(rings, (STONE, WORN), caps=(STONE, WORN)).commit(p)


@piece("FlatStone01")
def stepping_stone():
    """A stepping stone: an irregular rounded outline and a flat worn top."""
    p = Prop("NT_FlatStone_01")
    shape = nat.outline(10, Random(64), 0.24)
    rings = [nat.ring(shape, 0.0, 0.93), nat.ring(shape, 0.042, 1.0), nat.ring(shape, 0.07, 0.88)]
    nat.fit([pt for r in rings for pt in r], (0.55, 0.42, 0.07))
    nat.Shell().loft(rings, (STONE, STONE), caps=(STONE, WORN)).commit(p)
    return p


@piece("FlatStone02")
def flagstones():
    """Three flagstones stacked, each with its own outline, turned and set back."""
    p = Prop("NT_FlatStone_02")
    # (sides, seed, half width, half depth, turn, x, y, thickness)
    stones = ((7, 71, 0.29, 0.235, 0, 0.0, 0.0, 0.074), (6, 74, 0.245, 0.19, 24, 0.025, 0.02, 0.065),
              (5, 76, 0.19, 0.155, -31, -0.015, 0.035, 0.065))
    z = 0.0
    for n, seed, rx, ry, turn, x, y, thick in stones:
        spin = Matrix.Rotation(radians(turn), 2)
        shape = [tuple(spin @ Vector((u * rx, v * ry))) for u, v in nat.outline(n, Random(seed), 0.19)]
        slab(p, shape, z, thick, 1.0, 1.0, (x, y))
        z += thick - 0.002
    return p


def pebble(p, centre, size, turn, colour, seed, band=False):
    """A smooth flattened oval lying on the floor, lofted along its length; `band` puts a ring of quartz round it."""
    length = size[0]
    shape = nat.outline(6, Random(seed), 0.09)
    stations = [(-1.0, 0.42), (-0.64, 0.83), (0.0, 1.0), (0.66, 0.8), (1.0, 0.4)]
    if length < 0.06:
        stations = [(-1.0, 0.45), (-0.55, 0.9), (0.4, 0.95), (1.0, 0.42)]
    if band:
        stations.insert(3, (0.24, 0.96))
    rings = [[Vector((t, u * r, max(v * r, -0.55))) for u, v in shape] for t, r in stations]
    points = [pt for r in rings for pt in r]
    lowest = min(pt.z for pt in points)
    for pt in points:
        pt.z -= lowest
    nat.fit(points, size)
    spin = Matrix.Rotation(radians(turn), 3, "Z")
    moved = [[spin @ pt + Vector((centre[0], centre[1], 0)) for pt in r] for r in rings]
    colours = [SNOW if band and i == 2 else colour for i in range(len(moved) - 1)]
    nat.Shell().loft(moved, colours, caps=(colour, colour)).commit(p)


@piece("Pebbles01")
def river_pebbles():
    """Nine river pebbles in a patch: four stone colours, one with a quartz band."""
    p = Prop("NT_Pebbles_01")
    grey, buff, blue, brown = STONE, PALE, "shingle", "fabric_brown"
    # (x, y, length, width, height, turn, colour)
    stones = ((0.0, 0.0, 0.11, 0.078, 0.042, 20, blue), (-0.112, 0.03, 0.082, 0.063, 0.033, -50, buff),
              (0.108, -0.018, 0.09, 0.06, 0.035, 75, grey), (0.018, -0.108, 0.075, 0.055, 0.028, -12, brown),
              (0.035, 0.105, 0.085, 0.058, 0.032, 8, buff), (-0.085, -0.082, 0.058, 0.046, 0.025, 40, grey),
              (0.172, 0.072, 0.052, 0.042, 0.022, -30, brown), (-0.19, -0.03, 0.045, 0.036, 0.02, 65, blue),
              (0.14, -0.11, 0.042, 0.034, 0.018, 15, buff))
    for i, (x, y, length, width, height, turn, colour) in enumerate(stones):
        pebble(p, (x, y), (length, width, height), turn, colour, 80 + i, band=i == 0)
    return p


def cairn_stone(p, rng, z0, size, centre, finish):
    """One flat oval stone of the cairn with rounded edges, flat enough under and over to carry the next; `tip` leans it."""
    turn, colour, top, tip = finish
    w, d, h = size
    shape = nat.outline(7, rng, 0.11)
    levels = ((0.0, 0.66), (0.16, 0.9), (0.52, 1.0), (0.84, 0.9), (1.0, 0.64))
    spin = Matrix.Rotation(radians(turn), 3, "Z")
    rings = [[spin @ pt for pt in nat.ring(shape, t * h, r)] for t, r in levels]
    nat.fit([pt for r in rings for pt in r], (w, d, h))
    lean = Matrix.Rotation(radians(tip), 3, "Y")
    low = min((lean @ pt).z for r in rings for pt in r)          # a leaning stone rests on its lower edge
    moved = [[lean @ pt + Vector((centre[0], centre[1], z0 - low)) for pt in r] for r in rings]
    nat.Shell().loft(moved, colour, caps=(colour, top)).commit(p)


@piece("Pebbles02")
def cairn():
    """A balanced cairn: five flat rounded stones of four colours, big to small, each resting on the one below."""
    p = Prop("NT_Pebbles_02")
    rng = Random(93)
    # (w, d, h, x, y, turn, colour, top colour, tip)
    stones = ((0.22, 0.19, 0.095, 0.0, 0.0, 0, STONE, WORN, 0), (0.195, 0.16, 0.083, 0.014, -0.006, 25, BROWN_STONE, BROWN_STONE, 0),
              (0.17, 0.14, 0.073, -0.012, 0.008, 115, PALE, PALE, 0), (0.145, 0.118, 0.063, 0.01, 0.0, -35, BLUE_STONE, BLUE_STONE, 0),
              (0.122, 0.1, 0.054, -0.008, 0.004, 40, STONE, WORN, 5))
    z = 0.0
    for w, d, h, x, y, turn, colour, top, tip in stones:
        cairn_stone(p, rng, z, (w, d, h), (x, y), (turn, colour, top, tip))
        z += h - 0.002
    return p


# ---- cave ---------------------------------------------------------------------------------------------------------------------------

def bands(colours):
    """A colour per loft segment."""
    return lambda segment, _k: colours[segment % len(colours)]


def seeped(lows, highs):
    """A colour per face: damp below, stone, wet cream above, the two boundaries at a different segment on each side."""
    def colour(segment, k):
        if segment < lows[k % len(lows)]:
            return DAMP
        return CREAM if segment >= highs[k % len(highs)] else PALE
    return colour


@piece("Stalagmite01")
def stalagmite_single():
    """A slender stalagmite: a splayed foot, one long taper with gentle swellings, a slight lean and a blunt top."""
    p = Prop("NT_Stalagmite_01")
    stations = ((0.0, 0.225), (0.09, 0.16), (0.21, 0.133), (0.33, 0.123), (0.47, 0.102), (0.6, 0.1), (0.73, 0.08),
                (0.86, 0.077), (0.98, 0.06), (1.07, 0.052), (1.1, 0.036))
    shifts = [(0.075 * (z / 1.1) ** 2, 0.012 * sin(z * 5)) for z, _r in stations]
    rings = nat.cone_rings(stations, 8, 101, rough=0.11, shifts=shifts)
    colour = seeped((3, 2, 2, 3, 4, 3, 3, 4), (7, 8, 8, 7, 6, 6, 7, 6))
    nat.Shell().loft(rings, colour, caps=(DAMP, CREAM)).commit(p)
    return p


def stalagmite(p, centre, height, radius, seed, n):
    """One cone of the group, its foot flaring into the mound."""
    stations = [(0.035, radius * 1.9), (0.115, radius * 1.22), (height * 0.45, radius * 0.93), (height * 0.75, radius * 0.72),
                (height * 0.95, radius * 0.5), (height, radius * 0.3)]
    rings = nat.cone_rings(stations, n, seed, rough=0.13, centre=centre, wobble=radius * 0.08)
    nat.Shell().loft(rings, bands((PALE, PALE, PALE, PALE, CREAM)), caps=(PALE, CREAM)).commit(p)


@piece("Stalagmite02")
def stalagmite_group():
    """A stout stalagmite and three smaller ones, their feet merged in one flowstone mound."""
    p = Prop("NT_Stalagmite_02")
    shape = nat.outline(8, Random(111), 0.2)
    rings = [nat.ring(shape, 0.0, 0.45, 0.35), nat.ring(shape, 0.05, 0.4, 0.31), nat.ring(shape, 0.1, 0.29, 0.23, (-0.02, 0.01)),
             nat.ring(shape, 0.13, 0.13, 0.11, (-0.05, 0.03))]
    nat.fit([pt for r in rings for pt in r], (0.9, 0.7, 0.13))
    nat.Shell().loft(rings, bands((DAMP, DAMP, PALE)), caps=(DAMP, PALE)).commit(p)
    stalagmite(p, (-0.07, 0.06), 0.8, 0.115, 112, 8)
    stalagmite(p, (0.2, 0.0), 0.47, 0.068, 113, 6)
    stalagmite(p, (-0.26, -0.05), 0.34, 0.058, 114, 6)
    stalagmite(p, (0.04, -0.17), 0.24, 0.05, 115, 5)
    return p


def hanging(p, top, length, radius, seed, colours, shares, n=6):
    """A cone hanging straight down from `top` (x, y, z), as (share of its length, share of its radius) stations."""
    x, y, z = top
    stations = [(z - length * t, radius * r) for t, r in shares]
    rings = nat.cone_rings(stations, n, seed, rough=0.12, centre=(x, y))
    nat.Shell().loft(rings, bands(colours), caps=(colours[0], colours[-1])).commit(p)


def ceiling(p, shape, rx, ry, bulges, edge):
    """A patch of cave ceiling: flat on top at z = 0, `edge` thick at its rim, its underside sagging to each (x, y, depth) bulge."""
    rim = [(u * rx, v * ry) for u, v in shape]
    flat = [Vector(pt) for pt in rim + [(x, y) for x, y, _z in bulges]]
    loop = [(i, (i + 1) % len(rim)) for i in range(len(rim))]
    _co, _edges, faces, origin, _e, _f = delaunay_2d_cdt(flat, loop, [], 1, 1e-6)
    shell = nat.Shell()
    under = [shell.vert((x, y, -edge)) for x, y in rim] + [shell.vert((x, y, -z)) for x, y, z in bulges]
    over = [shell.vert((x, y, 0.0)) for x, y in rim]
    shell.face(over, PALE)
    for face in faces:
        shell.face([under[origin[i][0]] for i in face], PALE)
    for i, j in loop:
        shell.face((over[i], over[j], under[j], under[i]), PALE)
    shell.commit(p)


@piece("Stalactite01")
def stalactite_group():
    """Five stalactites grown from a thin patch of ceiling, three close together and two apart, their roots flaring into it."""
    p = Prop("NT_Stalactite_01")
    # (x, y, depth of the ceiling's bulge, how far down the tip is, radius)
    cones = ((-0.15, 0.02, 0.13, 0.9, 0.072), (-0.045, -0.05, 0.11, 0.55, 0.055), (-0.22, -0.065, 0.09, 0.32, 0.043),
             (0.13, 0.055, 0.105, 0.43, 0.05), (0.23, -0.05, 0.08, 0.2, 0.036))
    shape = nat.outline(9, Random(121), 0.14)
    ceiling(p, shape, 0.42, 0.265, [(x, y, z) for x, y, z, _l, _r in cones], 0.01)
    for i, (x, y, depth, reach, radius) in enumerate(cones):
        top = -depth * 0.45
        length = reach + top
        flare = (depth * 0.55 + 0.035) / length
        shares = ((0, 2.2), (flare, 1.1), (0.55, 0.64), (0.82, 0.42), (1.0, 0.22)) if reach > 0.35 else (
            (0, 2.2), (flare, 1.1), (0.65, 0.6), (1.0, 0.24))
        colours = (DAMP, PALE, PALE, CREAM) if reach > 0.35 else (DAMP, PALE, CREAM)
        hanging(p, (x, y, top), length, radius, 122 + i, colours, shares)
    return p


# the curtain's columns: (share of the way along, how far down the sheet reaches there). Six drips of different length hang from its
# lower edge.
CURTAIN = ((0.0, 0.22), (0.07, 0.37), (0.13, 0.31), (0.21, 0.34), (0.27, 0.48), (0.33, 0.39), (0.42, 0.43), (0.5, 0.62), (0.57, 0.47),
           (0.64, 0.45), (0.7, 0.55), (0.76, 0.42), (0.81, 0.39), (0.86, 0.47), (0.92, 0.33), (1.0, 0.23))
# the rows from the root to the edge, as shares of the drop, and the bands between them: (colour, first and last column it runs over).
# Where a band stops, its colour ends in a point. The upper rows follow the edge smoothed, only the lowest ones every drip.
CURTAIN_ROWS = (0.0, 0.2, 0.36, 0.42, 0.61, 0.65, 0.85, 0.89, 1.0)
CURTAIN_BANDS = ((PALE, 0, 15), (CREAM, 1, 9), (CREAM, 5, 15), (PALE, 0, 15), (RUST, 4, 15), (CREAM, 0, 15), (RUST, 0, 11), (CREAM, 0, 15))


def curtain_point(u, drop, share, side, shake):
    """A point of the sheet: `share` of the way down to its edge; thick at the root and thin below, folded once and a half."""
    fold = 0.055 * sin(u * 2 * pi * 1.4 + 0.7) * (0.45 + 0.55 * share) + 0.012 * sin(u * 17 + 1.0) * share
    thick = 0.043 * (1 - 0.72 * share) + 0.004 * shake
    return Vector((-0.44 + 0.88 * u + 0.014 * sin(share * 5) * share, fold + side * thick / 2, -0.025 - share * (drop - 0.025)))


def curtain_lip(p):
    """The ledge of ceiling the curtain grew from: flat on top at z = 0, 4 to 6 cm thick, uneven."""
    rng = Random(131)
    rings = []
    for k in range(9):
        u = k / 8
        y = 0.055 * sin(u * 2 * pi * 1.4 + 0.7) * 0.45
        deep, thick = rng.uniform(0.055, 0.085), rng.uniform(0.042, 0.06)
        x = -0.47 + 0.94 * u + (rng.uniform(-0.02, 0.02) if 0 < k < 8 else 0)
        rings.append([Vector((x, y - deep, 0.0)), Vector((x, y + deep * 0.8, 0.0)), Vector((x, y + deep, -thick * 0.45)),
                      Vector((x, y + deep * 0.4, -thick)), Vector((x, y - deep * 0.45, -thick * 0.92)),
                      Vector((x, y - deep * 1.05, -thick * 0.5))])
    nat.Shell().loft(rings, lambda s, k: DAMP if k in (3, 4) and s % 3 else PALE, caps=(PALE, PALE)).commit(p)


def curtain_sheets(shell):
    """The vertices of the front and the back of the sheet, column by column from the root to the edge."""
    rng = Random(132)
    rows = len(CURTAIN_ROWS) - 1
    wander = [[rng.uniform(-0.035, 0.035) if 0 < j < rows else 0.0 for j in range(rows + 1)] for _ in CURTAIN]
    shake = [rng.uniform(-1, 1) for _ in CURTAIN]
    drops = [drop for _u, drop in CURTAIN]
    near = [drops[max(0, i - 2):i + 3] for i in range(len(drops))]
    calm = [sum(some) / len(some) * 0.94 for some in near]

    def column(i, side):
        u, drop = CURTAIN[i]
        return [shell.vert(curtain_point(u, calm[i] + (drop - calm[i]) * t ** 3, t + wander[i][j], side, shake[i]))
                for j, t in enumerate(CURTAIN_ROWS)]
    return [[column(i, side) for i in range(len(CURTAIN))] for side in (-1, 1)]


def band_colours(i, band):
    """The colours of the two triangles of a band's quad in column i: the band ends in a point where it stops short of the sheet's edge."""
    colour, first, end = band
    if not first <= i < end:
        return PALE, PALE
    return PALE if i == first != 0 else colour, PALE if i == end - 1 and end != len(CURTAIN) - 1 else colour


@piece("Stalactite02")
def curtain():
    """Cave bacon: a folded sheet hanging from a lip of rock, thick above and thin below, its rust bands following the wavy lower edge,
    which ends in six drips."""
    p = Prop("NT_Stalactite_02")
    curtain_lip(p)
    shell = nat.Shell()
    front, back = curtain_sheets(shell)
    last, rows = len(CURTAIN) - 1, len(CURTAIN_ROWS) - 1
    for i in range(last):
        for j, band in enumerate(CURTAIN_BANDS):
            upper, lower = band_colours(i, band)
            for sheet in (front, back):
                a, b, c, d = sheet[i][j], sheet[i + 1][j], sheet[i + 1][j + 1], sheet[i][j + 1]
                shell.face((a, b, c), upper)
                shell.face((a, c, d), lower)
        for j in (0, rows):
            shell.face((front[i][j], front[i + 1][j], back[i + 1][j], back[i][j]), CREAM)
    for i in (0, last):
        for j in range(rows):
            shell.face((front[i][j], front[i][j + 1], back[i][j + 1], back[i][j]), PALE)
    shell.commit(p)
    return p


# ---- ice ------------------------------------------------------------------------------------------------------------------------------

def box_points(lo, hi):
    return [Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


@piece("IceBlock01")
def ice_sawn():
    """A sawn 300 lb block: a clean slab with chipped corners, clear round a cloudy white core."""
    p = Prop("NT_IceBlock_01")
    half = Vector((0.51, 0.255, 0.125))
    points = box_points((-half.x, -half.y, 0.0), (half.x, half.y, 2 * half.z))
    # (corner as signs, how far the chip reaches along each edge)
    chips = (((-1, -1, 1), 0.09), ((1, -1, 1), 0.045), ((1, 1, 1), 0.075), ((-1, 1, 1), 0.035), ((1, -1, -1), 0.06), ((-1, -1, -1), 0.03))
    for (sx, sy, sz), reach in chips:
        corner = Vector((sx * half.x, sy * half.y, half.z + sz * half.z))
        normal = Vector((sx, sy, sz * 1.2)).normalized()
        points = nat.clip(points, corner - normal * reach * 0.62, normal)
    nat.shell_of(points, ICE, flatten=1.0).commit(p)
    core = nat.rock_points((0.72, 0.29, 0.155), 131, 14, depth=(0.8, 1.0), sink=0.22)
    nat.add_stone(p, [pt + Vector((0, 0, 0.042)) for pt in core], SNOW)
    return p


def jagged(rng, shape, z, rx, ry, centre=(0.0, 0.0)):
    """A ring of a broken chunk: each corner in or out, and above the floor up or down, on its own."""
    pts = nat.ring([(u * rng.uniform(0.75, 1.25), v * rng.uniform(0.75, 1.25)) for u, v in shape], z, rx, ry, centre)
    for pt in pts:
        pt.z += rng.uniform(-0.05, 0.05) if z else 0.0
    return pts


@piece("IceBlock02")
def ice_chunk():
    """A natural chunk of clear ice, jagged, with snow lying on its top planes."""
    p = Prop("NT_IceBlock_02")
    rng = Random(146)
    shape = nat.outline(7, rng, 0.2)
    rings = [jagged(rng, shape, 0.0, 0.28, 0.2), jagged(rng, shape, 0.15, 0.36, 0.26)]
    upper = jagged(rng, shape, 0.28, 0.27, 0.19, (-0.02, 0.01))
    for pt, height in zip(upper, (0.44, 0.33, 0.37, 0.24, 0.27, 0.31, 0.25)):    # a broken ridge, highest on one side
        pt.z = height
    rings.append(upper)
    rings.append([Vector((pt.x * 0.45 + 0.04, pt.y * 0.45 + 0.02, 0.22 + pt.z * 0.34)) for pt in upper])
    nat.fit([pt for r in rings for pt in r], (0.7, 0.5, 0.45))
    nat.Shell().loft(rings, ICE).commit(p, top=SNOW)
    return p


def eave_lip(p, stations):
    """A lip of ice along an eave, through (x, depth, thickness) stations: flat on top at z = 0."""
    rings = [[Vector((x, -depth / 2, 0.0)), Vector((x, depth / 2, 0.0)), Vector((x, depth * 0.4, -thick)),
              Vector((x, -depth * 0.4, -thick))] for x, depth, thick in stations]
    nat.Shell().loft(rings, ICE).commit(p)


@piece("Icicles01")
def icicle_row():
    """Seven icicles of uneven length flaring into an uneven lip of ice."""
    p = Prop("NT_Icicles_01")
    eave_lip(p, ((-0.5, 0.078, 0.03), (-0.29, 0.148, 0.072), (-0.13, 0.092, 0.034), (0.02, 0.156, 0.078),
                 (0.5, 0.068, 0.028)))
    long = ((0, 1.45), (0.14, 0.95), (0.58, 0.45), (1.0, 0.1))
    short = ((0, 1.4), (0.3, 0.78), (1.0, 0.12))
    # (x, lowest point, radius)
    drips = ((-0.415, 0.24, 0.027), (-0.29, 0.43, 0.042), (-0.155, 0.17, 0.024), (-0.01, 0.55, 0.048), (0.135, 0.31, 0.033),
             (0.275, 0.46, 0.039), (0.42, 0.2, 0.025))
    for i, (x, reach, radius) in enumerate(drips):
        hanging(p, (x, 0.004 * (-1) ** i, -0.012), reach - 0.012, radius, 151 + i, (ICE,), long if reach > 0.4 else short, n=5)
    return p


def icicle(p, centre, stations, n, seed):
    """An icicle straight down along `centre` through (z, radius) stations, rounded off at both ends."""
    rings = nat.cone_rings(stations, n, seed, rough=0.16, centre=centre)
    nat.Shell().loft(rings, ICE).commit(p)


@piece("Icicles02")
def frozen_drip():
    """A frozen drip: a thick column grown from several icicles, ringed where the water froze in steps and ending in two points,
    with four icicles hanging straight down beside its upper part."""
    p = Prop("NT_Icicles_02")
    eave_lip(p, ((-0.2, 0.11, 0.025), (-0.09, 0.22, 0.05), (0.08, 0.21, 0.045), (0.2, 0.11, 0.022)))
    icicle(p, (0.0, 0.0), ((-0.012, 0.125), (-0.09, 0.09), (-0.16, 0.107), (-0.25, 0.082), (-0.33, 0.096), (-0.45, 0.07),
                           (-0.53, 0.088), (-0.66, 0.06), (-0.8, 0.014)), 8, 161)
    icicle(p, (0.078, -0.04), ((-0.24, 0.03), (-0.36, 0.05), (-0.46, 0.04), (-0.55, 0.044), (-0.68, 0.008)), 6, 162)
    # (x, y, where it starts inside the column, its lowest point, radius)
    sides = ((-0.104, -0.01, -0.07, -0.47, 0.04), (0.106, 0.018, -0.05, -0.34, 0.036), (-0.038, 0.094, -0.09, -0.4, 0.033),
             (0.03, -0.098, -0.11, -0.3, 0.03))
    for i, (x, y, top, low, radius) in enumerate(sides):
        span = top - low
        icicle(p, (x, y), ((top, radius * 0.45), (top - span * 0.14, radius), (top - span * 0.55, radius * 0.6), (low, 0.006)), 5, 163 + i)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
