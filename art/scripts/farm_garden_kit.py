"""Shapes shared by the garden models (farm_vegetables.py, farm_staked.py, farm_cover.py): closed solids with few faces.

A tip is a folded leaf of four triangles; a blade is farm_corn's six-triangle leaf; a globe is a fruit; a soil ridge is the strip a row stands in.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from farm_corn import UP, bearing, diamond, stick
from mathutils import Matrix, Vector

SOIL = "dirt"
SOIL_HIGH = 0.06                # m: the height of a row's ridge
FOOT = 0.03                     # m: plants start here, inside the ridge


def globe(p, at, radius, colour, rng):
    """A fruit: an uneven eight-faced ball."""
    at = Vector(at)
    turn = rng.uniform(0, pi / 2)
    shell = nat.Shell()
    ring = [shell.vert(at + bearing(turn + pi * k / 2) * radius) for k in range(4)]
    high, low = shell.vert(at + UP * radius * 0.9), shell.vert(at - UP * radius * 0.9)
    for k in range(4):
        after = ring[(k + 1) % 4]
        shell.face((ring[k], after, high), colour)
        shell.face((after, ring[k], low), colour)
    shell.commit(p)


def tip(p, root, end, width, colour, cup=0.3, roll=0.0):
    """A folded leaf of four triangles from `root` to `end`, `width` across the middle. `roll` turns the blade about its rib (radians),
    so that it can face sideways. Returns a point inside it."""
    root, end = Vector(root), Vector(end)
    way = end - root
    side = way.cross(UP)
    side = (side if side.length > 1e-4 else Vector((1, 0, 0))).normalized()
    if roll:
        side = Matrix.Rotation(roll, 3, way.normalized()) @ side
    middle = root + way * 0.45 + side.cross(way).normalized() * width * cup
    shell = nat.Shell()
    edges = [Vector((q.x, q.y, max(0.0, q.z))) for q in (middle - side * width / 2, middle + side * width / 2)]
    r, a, b, t = (shell.vert(q) for q in (root, *edges, end))
    for face in ((r, a, b), (t, b, a), (r, t, a), (r, b, t)):
        shell.face(face, colour)
    shell.commit(p)
    return sum(shell.verts, Vector()) / len(shell.verts)


def blade(p, root, angle, shape, colour):
    """An arching six-triangle leaf: up and out to its widest point, then down to the tip. `shape` is (length, width, rise, droop)."""
    length, width, rise, droop = shape
    root, out = Vector(root), bearing(angle)
    side = bearing(angle + pi / 2) * width / 2
    middle = root + out * length * 0.5 + UP * rise
    roll = UP * width * 0.22
    end = root + out * length + UP * (rise - droop)
    diamond((root, middle - side - roll, middle + side + roll, middle + UP * width * 0.14, end), colour).commit(p)


def bar(p, a, b, radius, colour, thin=0.6):
    """A three-sided stem from a to b, narrowing to `thin` of its radius."""
    stick(a, b, radius, radius * thin, colour).commit(p)


def ridge(p, x0, x1, half, high=SOIL_HIGH, colour=SOIL):
    """The soil a row stands in: a flat-topped ridge along x. Two strips end to end make one."""
    lib.prism(p, colour, [(-half, 0.0), (half, 0.0), (half * 0.6, high), (-half * 0.6, high)], x0, x1, plane="x")


def mound(p, radius, high=SOIL_HIGH, colour=SOIL, centre=(0.0, 0.0), sides=8):
    """A low eight-sided heap of soil under a single plant."""
    shell = nat.Shell()
    cx, cy = centre
    rings = []
    for r, z in ((radius, 0.0), (radius * 0.6, high)):
        rings.append([(cx + r * cos(2 * pi * k / sides), cy + r * sin(2 * pi * k / sides), z) for k in range(sides)])
    shell.loft(rings, colour).commit(p)


def centre(obj):
    """A Prop's `post` hook: move the finished mesh so that it stands centred on its origin."""
    verts = obj.data.vertices
    for axis in (0, 1):
        values = [v.co[axis] for v in verts]
        off = (min(values) + max(values)) / 2
        for v in verts:
            v.co[axis] -= off


def tile(length, over=0.15):
    """A Prop's `post` hook for a row `length` long: draw whatever reaches past its ends in, to at most `over` past them."""
    def squeeze(obj):
        half = length / 2
        verts = obj.data.vertices
        for side in (-1.0, 1.0):
            most = max(v.co.x * side for v in verts) - half
            if most > over:
                for v in verts:
                    past = v.co.x * side - half
                    if past > 0:
                        v.co.x = side * (half + past * over / most)
    return squeeze


def spots(count, length):
    """The x of `count` plants evenly along a strip of `length`, half a spacing in from each end."""
    step = length / count
    return [-length / 2 + step * (k + 0.5) for k in range(count)]
