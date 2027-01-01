"""Shapes shared by the desk gear (desk_gear.py and the desk_*.py files it gathers): keys, moulded hulls, hollow cups, and a part drawn level
and then turned into place. Coordinates are Blender's: the user sits at -Y, the front of a model faces -Y, metres."""

from contextlib import contextmanager
from math import cos, pi, sin

import bpy
from mathutils import Matrix, Vector

import fresh_lib as lib

Prop, skin = lib.Prop, lib.skin
UP = (0, 0, 1)
SINK = 0.001                          # m: how deep a part sits in what carries it, so that no daylight and no shared plane is left

PIECES, piece = lib.registry()


@contextmanager
def placed(p, *steps):
    """What is added inside is drawn about the origin, then moved by the matrices in `steps`, the last one first (as they are written)."""
    matrix = Matrix.Identity(4)
    for step in steps:
        matrix = matrix @ step
    outside, p.parts = p.parts, {}
    try:
        yield
    finally:
        drawn, p.parts = p.parts, outside
        for colour, bm in drawn.items():
            bm.transform(matrix)
            mesh = bpy.data.meshes.new("placed")
            bm.to_mesh(mesh)
            bm.free()
            p._bm(colour).from_mesh(mesh)
            bpy.data.meshes.remove(mesh)


def move(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def turn(degrees, axis):
    return Matrix.Rotation(degrees * pi / 180, 4, axis)


def key(p, colour, centre, size, floor, height=0.007, pinch=0.0022):
    """One key cap: narrower at the top, its open foot sunk in the deck. `floor` gives the deck's height at a y."""
    (x, y), (w, d) = centre, size
    rings = []
    for inset, lift in ((0.0, -SINK), (pinch, height)):
        hw, hd = w / 2 - inset, d / 2 - inset
        rings.append([Vector((x + sx * hw, y + sy * hd, floor(y + sy * hd) + lift)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    bm = p._bm(colour)
    low, top = ([bm.verts.new(v) for v in ring] for ring in rings)
    for k in range(4):
        bm.faces.new((low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]))
    bm.faces.new(top)


def round_key(p, colour, centre, radius, z0, z1, n=6):
    """A round key cap, open underneath where the deck hides it."""
    low, top = ([(centre[0] + r * cos(2 * pi * k / n), centre[1] + r * sin(2 * pi * k / n), z) for k in range(n)] for z, r in ((z0, radius * 0.92), (z1, radius)))
    p.quads(colour, [low, top], wrap=True, away_from=(*centre, z0))
    p.poly(colour, top, facing=UP)


def key_rows(rows, left, back, pitch):
    """The keys of rows given as widths in key units (a negative number is a gap): (row, number in the row, centre, width in units)."""
    for r, row in enumerate(rows):
        x = left
        for k, units in enumerate(row):
            wide = abs(units) * pitch
            if units > 0:
                yield r, k, (x + wide / 2, back - (r + 0.5) * pitch), units
            x += wide


def deck(p, colour, outline_half, y0, y1, heights, cut=0.006):
    """A keyboard's case: a wedge from y0 (front, `heights`[0] tall) to y1 (back), its corners cut. Returns the height of its top at a y."""
    (h0, h1), w = heights, outline_half
    outline = lib.chamfered(0.0, (y0 + y1) / 2, w, (y1 - y0) / 2, cut)

    def top(y):
        return h0 + (h1 - h0) * (y - y0) / (y1 - y0)

    small = lib.inset(outline, 0.0015)
    skin(p, colour, [[(x, y, 0.0) for x, y in small], [(x, y, 0.0015) for x, y in outline], [(x, y, top(y) - 0.0015) for x, y in outline],
                     [(x, y, top(y)) for x, y in small]])
    return top


def hull(p, colour, stations, section):
    """A moulded body along Y: at each (y, half width, height) the `section` (x and z as shares of those) is one ring."""
    skin(p, colour, [[(x * w, y, z * h) for x, z in section] for y, w, h in stations])


DOME = [(-0.90, 0.0), (-1.0, 0.30), (-0.86, 0.72), (-0.45, 0.97), (0.45, 0.97), (0.86, 0.72), (1.0, 0.30), (0.90, 0.0)]


def cup(p, colour, profile, wall=0.004, floor=0.006, n=16):
    """A hollow vessel: (z, radius) pairs up the outside, then back down the inside, `wall` thick, to a `floor`."""
    inside = [(z, r - wall) for z, r in profile[1:-1] if z > floor + 0.004]
    top_z, top_r = profile[-1]
    low = next(r for z, r in profile if z > 0.0) - wall
    lib.lathe(p, colour, [*profile, (top_z, top_r - wall), *inside[::-1], (floor, low)], n=n)


def handle(p, colour, radius, z0, z1, reach, thick=0.005, n=6, low=None):
    """A cup's handle on the right (+X), out of the wall at z1 and back into it at z0, where a flared cup's wall has the radius `low`."""
    x, mid = radius - 0.002, (z0 + z1) / 2
    path = [(x, 0, z1), (x + reach * 0.62, 0, z1 + 0.001), (x + reach, 0, z1 - (z1 - mid) * 0.5), (x + reach, 0, mid - (mid - z0) * 0.35),
            (x + reach * 0.6, 0, z0 + 0.002), ((low or radius) - 0.002, 0, z0)]
    lib.sweep(p, colour, path, thick, n=n)


def disc(radius, n, cu=0.0, cv=0.0):
    return [(cu + radius * cos(2 * pi * k / n), cv + radius * sin(2 * pi * k / n)) for k in range(n)]


def arc(radius, start, end, steps, cu=0.0, cv=0.0):
    """Points on a circle from `start` to `end` degrees."""
    return [(cu + radius * cos((start + (end - start) * k / steps) * pi / 180), cv + radius * sin((start + (end - start) * k / steps) * pi / 180))
            for k in range(steps + 1)]
