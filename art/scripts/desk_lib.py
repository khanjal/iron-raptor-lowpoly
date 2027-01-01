"""Shapes shared by the desk plants, desk toys and collectibles (office_plants.py, desk_toys.py, desk_finds.py;
docs/assets/briefs/desk-decor.md): leaves with two sides and a middle stripe, flat leaves cut to an outline, filled pots, thorns.

Every leaf is a closed solid, so it is seen from both sides in an engine that culls backs.
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

import bpy  # noqa: F401  before mathutils: the venv build only has mathutils once bpy is in
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
from fresh_lib import lathe

SOIL = "dirt"
UP = Vector((0.0, 0.0, 1.0))


def polar(bearing, radius, z=0.0, centre=(0.0, 0.0)):
    """A point `radius` out from the centre line, `bearing` degrees round from +X."""
    a = radians(bearing)
    return Vector((centre[0] + radius * cos(a), centre[1] + radius * sin(a), z))


def arch(root, bearing, length, rise, bend, steps):
    """A leaf's midline: leaves `root` at `rise` degrees above level and turns down by `bend` degrees on its way to the tip."""
    here, out = Vector(root), [Vector(root)]
    for k in range(steps):
        pitch = radians(rise - bend * (k + 0.5) / steps)
        here = here + (polar(bearing, cos(pitch)) + UP * sin(pitch)) * (length / steps)
        out.append(here)
    return out


def _headings(spine):
    ways = [(b - a).normalized() for a, b in zip(spine, spine[1:])]
    return [ways[0]] + [(a + b).normalized() for a, b in zip(ways, ways[1:])] + [ways[-1]]


def _section(wide, thick, fold, stripe):
    """A leaf's cross-section, counter-clockwise seen from its tip: edge, top, edge, underside; five points with a middle stripe."""
    if stripe:
        s = wide * stripe
        return [(wide, fold), (s, thick), (-s, thick), (-wide, fold), (0.0, -thick)]
    return [(wide, fold), (0.0, thick), (-wide, fold), (0.0, -thick)]


def leaf(p, colours, spine, widths, thick, fold=0.0, stripe=0.0, side=None):
    """A solid leaf along `spine`, `widths` its half-width at each point. colours = (blade, stripe or None, tip or None); `fold` lifts the
    edges into a trough (a share of the half-width); `side` is the way across when the leaf stands upright and has no bearing."""
    spine = [Vector(q) for q in spine]
    blade, line, tip = colours
    most = max(widths)
    rings = []
    for here, way, wide in zip(spine, _headings(spine), widths):
        across = Vector(side) if side is not None else UP.cross(way)
        across = (across - way * across.dot(way)).normalized()
        top = way.cross(across)
        share = min(1.0, 1.4 * wide / most)
        rings.append([here + across * u + top * v for u, v in _section(wide, thick * share, fold * wide, stripe)])

    def paint(band, k):
        if tip and band == len(rings) - 2:
            return tip
        return line if stripe and k == 1 else blade
    inlay.shell(p, rings, paint, caps=(blade, tip or blade))


def sheet(p, colour, outline, place, thick, marks=(), holes=()):
    """A flat leaf cut to `outline` and bent by `place(u, v, w)` (w is the height over its middle): both faces and the edge all round."""
    points, tris = inlay.triangulate(outline, marks, holes)
    over = [Vector(place(u, v, thick / 2)) for u, v in points]
    under = [Vector(place(u, v, -thick / 2)) for u, v in points]
    edges = set()
    for i, j, k, mid in tris:
        paint = inlay.paint_at(mid, colour, marks)
        inlay.face(p, paint, [over[n] for n in (i, j, k)])
        inlay.face(p, paint, [under[n] for n in (k, j, i)])
        edges.update(((i, j), (j, k), (k, i)))
    for a, b in edges:
        if (b, a) not in edges:
            inlay.face(p, colour, [over[b], over[a], under[a], under[b]])


def pot(p, colour, foot, rim, height, n=12, lip=0.006, wall=0.006, soil=SOIL, centre=(0.0, 0.0)):
    """A plant pot with a rolled rim, filled to just under it. Returns the height of the soil at the middle."""
    band = height * 0.2
    inner = rim + lip - wall
    low = height - 0.14 * height
    profile = [(0.0, foot), (height - band, rim), (height - band, rim + lip), (height, rim + lip), (height, inner), (low, inner)]
    lathe(p, colour, profile, centre=centre, n=n)
    lathe(p, soil, [(low - 0.001, inner - 0.001), (low + 0.002, inner + 0.001), (low + 0.006, inner * 0.55)], centre=centre, n=n)
    return low + 0.006


def thorn(p, colour, root, way, length, width):
    """A spine or crystal point with three sides, its foot sunk by a fifth of its length."""
    way = Vector(way).normalized()
    across = way.cross(UP if abs(way.z) < 0.9 else Vector((1.0, 0.0, 0.0))).normalized()
    other = way.cross(across)
    foot = Vector(root) - way * length * 0.2
    ring = [foot + (across * cos(2 * pi * k / 3) + other * sin(2 * pi * k / 3)) * width for k in range(3)]
    tip = Vector(root) + way * length * 0.8
    inlay.face(p, colour, ring[::-1])
    for k in range(3):
        inlay.face(p, colour, [ring[k], ring[(k + 1) % 3], tip])


def rosette(p, colours, centre, tiers, thick, turn=0.0, fine=True):
    """Plump leaves in tiers round a point, each tier = (count, leaf length, half-width, rise in degrees, lift above the centre). Small ones
    (fine=False) have one bend less. A tip colour takes the last fifth of each leaf."""
    x, y, z = centre
    picks, shares = ((0, 2, 4, 5), (0.45, 0.95, 0.72, 0.06)) if fine else ((0, 3, 5), (0.5, 1.0, 0.06))
    for t, (count, length, wide, rise, lift) in enumerate(tiers):
        for k in range(count):
            bearing = turn + 360.0 * (k + 0.5 * (t % 2)) / count
            path = arch(polar(bearing, length * 0.06, z + lift, (x, y)), bearing, length, rise, -14.0, 5)
            leaf(p, colours, [path[n] for n in picks], [wide * share for share in shares], thick, fold=0.25)


def drooping(root, bearing, rise, bend, length, fold=0.0):
    """A placement for `sheet`: v runs from `root` along a leaf that starts `rise` degrees above level and turns down by `bend` degrees over
    `length`, u across it; `fold` lifts both halves off the midrib."""
    root, out, curl = Vector(root), polar(bearing, 1.0), radians(bend) / length
    across = out.cross(UP)
    start = radians(rise)

    def place(u, v, w):
        pitch = start - curl * v
        mid = root + out * ((sin(start) - sin(pitch)) / curl) + UP * ((cos(pitch) - cos(start)) / curl)
        top = UP * cos(pitch) - out * sin(pitch)
        return mid + across * u + top * (w + fold * abs(u))
    return place


def mirrored(half):
    """A closed outline from its right half, given from the stalk to the tip (the points on the midline are kept once)."""
    return half + [(-u, v) for u, v in reversed(half) if abs(u) > 1e-9]


def centred(p):
    """Move everything in a prop, its moving parts with it, so that the middle of its width and depth is at the origin."""
    bodies = [p.parts] + [g["parts"] for g in p.groups.values()]
    spots = [v.co for parts in bodies for bm in parts.values() for v in bm.verts]
    shift = Vector([-(min(q[i] for q in spots) + max(q[i] for q in spots)) / 2 for i in (0, 1)] + [0.0])
    for q in spots:
        q[:] = q + shift
    for g in p.groups.values():
        g["pivot"] += shift
    return p
