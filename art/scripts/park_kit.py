"""What the far pieces of a city park share (park_play.py, park_sights.py, park_trees.py; docs/assets/briefs/park.md): blocks, fences, ground plates, lumps of leaves."""

import sys
from math import cos, hypot, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib

SIDES = (-1, 1)
WHITE, RED, YELLOW, BLUE, TEAL, LEAF = "enamel_white", "cloth_red", "paint_yellow", "truck_blue", "trailer_teal", "plant_green"
WOOD, IRON, GREY, STONE, WATER = "crust", "pine", "office_grey", "stucco", "water_blue"


def box(p, colour, across, along, up):
    """A block from three pairs: left and right, front and back, bottom and top."""
    lib.block(p, colour, *zip(across, along, up))


def pair(s, a, b):
    """The same span on the left (s = -1) or on the right (s = 1)."""
    return sorted((s * a, s * b))


def plate(p, colour, half, marks=(), top=0.05):
    """A plate on the ground with its markings in the surface. half = half its width and length."""
    x, y = half
    inlay.slab(p, colour, inlay.rect(-x, -y, x, y), inlay.plane((0, 0, top), (1, 0, 0), (0, 1, 0)), top, marks)


def lines(colour, inner, outline, wide):
    """A closed line `wide` m thick inside an outline of points round the origin, as two markings: the line, and what it goes round."""
    return [(colour, outline), (inner, lib.inset(lib.counter_clockwise(outline), wide))]


def fence(p, colour, path, high, step, rails=(0.06, 0.5, 1.0), wires=True, foot=0.0):
    """A fence along a path: posts, rails at shares of its height, and in every bay two crossed wires that stand for the mesh."""
    ends = []
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        n = max(1, round(hypot(x1 - x0, y1 - y0) / step))
        ends += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
        for share in rails:
            z = foot + (high - 0.03) * share
            lib.rod(p, colour, (x0, y0, z), (x1, y1, z), 0.035, n=3)
    ends.append(path[-1])
    for x, y in ends:
        lib.rod(p, colour, (x, y, foot), (x, y, foot + high), 0.045, n=3)
    if wires:
        low, top = foot + high * 0.06, foot + high - 0.03
        for a, b in zip(ends, ends[1:]):
            lib.rod(p, colour, (*a, low), (*b, top), 0.016, n=3)
            lib.rod(p, colour, (*a, top), (*b, low), 0.016, n=3)


def bench(p, at, along=True, way=1, foot=0.0):
    """A park bench with a back, 1.6 m long. along = it runs from left to right and its sitters look to the front; otherwise it runs from front to back,
    its back on the right (way 1) or on the left (way -1). foot = how high it stands."""
    x, y = at
    parts = [(WOOD, (-0.8, 0.8), (-0.22, 0.2), (0.4, 0.46)), (WOOD, (-0.8, 0.8), (0.19, 0.25), (0.5, 0.85))]
    for s in SIDES:
        parts += [("metal_dark", pair(s, 0.6, 0.66), (-0.2, 0.26), (0.0, 0.42)), ("metal_dark", pair(s, 0.6, 0.66), (0.22, 0.28), (0.3, 0.8))]
    for paint, u, v, up in parts:
        across, deep = (u, v) if along else (sorted(way * q for q in v), u)
        box(p, paint, [x + q for q in across], [y + q for q in deep], [foot + q for q in up])


def lump(p, colour, at, wide, tall, turn=0.0, n=6):
    """A lump of leaves: four rings, widest just under the middle."""
    x, y, z = at
    rows = ((0.55, -1.0), (1.0, -0.2), (0.78, 0.55), (0.25, 1.0))
    lib.skin(p, colour, [[(x + wide * f * cos(a), y + wide * f * sin(a), z + tall * h) for a in (2 * pi * (j + 0.5 * i) / n + turn for j in range(n))]
                         for i, (f, h) in enumerate(rows)])
