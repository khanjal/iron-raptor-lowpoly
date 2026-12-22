"""Shapes shared by the from-scratch tool and sports models (fresh_tools.py, fresh_garden.py, fresh_workshop.py, fresh_household.py, fresh_sports.py).

Everything is a closed solid in one palette colour, added to a props_lib.Prop. `run` builds a script's pieces and hands them to
common.export_fbx, so tools/build_site_assets.py writes their GLBs like any other group.
"""

import importlib
import sys
from math import cos, pi, sin
from pathlib import Path

import bpy  # before mathutils: the venv build only has mathutils once bpy is in
import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
for _m in (common, props_lib):
    importlib.reload(_m)

Prop = props_lib.Prop
AXES = {"x": lambda t, u, v: (t, u, v), "y": lambda t, u, v: (u, t, v), "z": lambda t, u, v: (u, v, t)}


def skin(p, colour, rings, cap=True, wrap=False):
    """A closed solid through rings of equal length: capped at both ends, or (wrap) joined last to first like a tyre."""
    bm = p._bm(colour)
    rows = [[bm.verts.new(Vector(pt)) for pt in ring] for ring in rings]
    pairs = list(zip(rows, rows[1:]))
    if wrap:
        pairs.append((rows[-1], rows[0]))
    n = len(rows[0])
    faces = [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in pairs for k in range(n)]
    if cap and not wrap:
        faces += [bm.faces.new(rows[0]), bm.faces.new(rows[-1][::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def area(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def counter_clockwise(pts):
    return list(pts) if area(list(pts)) > 0 else list(pts)[::-1]


def inset(pts, d):
    """A counter-clockwise outline moved `d` inwards (mitred, the miter capped so a sharp tooth does not fold over)."""
    out = []
    for i, pt in enumerate(pts):
        here = Vector(pt)
        before = (here - Vector(pts[i - 1])).normalized()
        after = (Vector(pts[(i + 1) % len(pts)]) - here).normalized()
        n0 = Vector((-before.y, before.x))
        n1 = Vector((-after.y, after.x))
        miter = (n0 + n1) / max(1.0 + n0.dot(n1), 0.6)
        out.append(tuple(here + miter * d))
    return out


def prism(p, colour, outline, z0, z1, bevel=0.0, plane="z"):
    """An outline drawn in the plane across the `plane` axis, pulled from z0 to z1 along it, with a chamfer on both faces."""
    pts = counter_clockwise(outline)
    place = AXES[plane]
    levels = [(z0, pts), (z1, pts)]
    if bevel:
        small = inset(pts, bevel)
        levels = [(z0, small), (z0 + bevel, pts), (z1 - bevel, pts), (z1, small)]
    skin(p, colour, [[place(z, u, v) for u, v in ring] for z, ring in levels])


def frame(p, colour, outer, inner, z0, z1, bevel=0.0, plane="z"):
    """A flat loop with a hole through it (a saw grip, the walls of a box): `outer` and `inner` have the same number of points."""
    outer, inner = counter_clockwise(outer), counter_clockwise(inner)
    levels = [(z0, outer), (z1, outer), (z1, inner), (z0, inner)]
    if bevel:
        levels = [(z0, inset(outer, bevel)), (z0 + bevel, outer), (z1 - bevel, outer), (z1, inset(outer, bevel)),
                  (z1, inset(inner, -bevel)), (z1 - bevel, inner), (z0 + bevel, inner), (z0, inset(inner, -bevel))]
    place = AXES[plane]
    skin(p, colour, [[place(z, u, v) for u, v in ring] for z, ring in levels], wrap=True)


def chamfered(cu, cv, hu, hv, cut):
    """A rectangle with its corners cut off: eight points, counter-clockwise."""
    return [(cu + hu, cv - hv + cut), (cu + hu, cv + hv - cut), (cu + hu - cut, cv + hv), (cu - hu + cut, cv + hv),
            (cu - hu, cv + hv - cut), (cu - hu, cv - hv + cut), (cu - hu + cut, cv - hv), (cu + hu - cut, cv - hv)]


def oval(n, hu, hv, flute=1.0, phase=0.0):
    """n points round an ellipse; with flute below 1 every other point is pulled in, which reads as grooves."""
    pts = []
    for k in range(n):
        r = flute if k % 2 else 1.0
        a = 2 * pi * k / n + phase
        pts.append((hu * r * cos(a), hv * r * sin(a)))
    return pts


def circle(n, radius, cu=0.0, cv=0.0, phase=0.0):
    return [(cu + u, cv + v) for u, v in oval(n, radius, radius, phase=phase)]


def tube(p, colour, axis, stations, n=8, flute=1.0, phase=0.0, wrap=False):
    """A rounded bar along `axis` through (position, half-width u, half-height v, centre u, centre v) stations."""
    place = AXES[axis]
    rings = [[place(t, cu + u, cv + v) for u, v in oval(n, hu, hv, flute, phase)] for t, hu, hv, cu, cv in stations]
    skin(p, colour, rings, cap=not wrap, wrap=wrap)


def lathe(p, colour, profile, centre=(0.0, 0.0), axis="z", n=10, phase=0.0, wrap=False):
    """A solid of revolution from (position along the axis, radius) pairs. A profile that goes up the outside and back down the
    inside leaves a hollow vessel, open at the top; with `wrap` the profile is a closed loop (a tyre, a label band)."""
    tube(p, colour, axis, [(t, r, r, *centre) for t, r in profile], n=n, phase=phase, wrap=wrap)


def pin(p, colour, centre, radius, z0, z1, n=8):
    """A short upright peg, screw head or pivot."""
    lathe(p, colour, [(z0, radius), (z1, radius)], centre=centre, n=n)


def rod(p, colour, a, b, radius, n=6):
    """A round bar from point a to point b."""
    sweep(p, colour, [a, b], radius, n=n)


def _heading(pts, i, closed):
    """The direction of a path at its point i: halfway between the segment in and the segment out."""
    here, count = pts[i], len(pts)
    before = pts[i - 1] if closed or i else here
    after = pts[(i + 1) % count] if closed or i < count - 1 else here
    units = [d.normalized() if d.length else Vector() for d in (here - before, after - here)]
    return (units[0] + units[1]).normalized()


def sweep(p, colour, points, radius, n=4, closed=False):
    """A bar of n sides along a path of points; `radius` is one number or one per point. closed joins the end to the start."""
    pts = [Vector(q) for q in points]
    count = len(pts)
    radii = radius if isinstance(radius, (list, tuple)) else [radius] * count
    rings, side = [], None
    for i, here in enumerate(pts):
        d = _heading(pts, i, closed)
        if side is None:
            ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
            side = d.cross(ref)
        side = (side - d * side.dot(d)).normalized()
        other = d.cross(side)
        rings.append([here + (side * cos(2 * pi * k / n + pi / n) + other * sin(2 * pi * k / n + pi / n)) * radii[i] for k in range(n)])
    skin(p, colour, rings, cap=not closed, wrap=closed)


def block(p, colour, lo, hi, cut=0.0):
    """A box from corner lo to corner hi. With `cut`, its upright edges are chamfered and its top and bottom bevelled."""
    cu, cv = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    if not cut:
        p.box(colour, (cu, cv, (lo[2] + hi[2]) / 2), tuple(b - a for a, b in zip(lo, hi)))
        return
    prism(p, colour, chamfered(cu, cv, (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, cut), lo[2], hi[2], bevel=cut / 2)


def registry():
    """An ordered {name: builder} and the decorator that fills it."""
    pieces = {}

    def piece(name):
        def deco(fn):
            pieces[name] = fn
            return fn
        return deco
    return pieces, piece


def run(pieces, folder):
    """Build every piece, export it, lay them out in a row and record their moving parts and slots in art/data/interactions.json."""
    x = 0.0
    for key, build in pieces.items():
        prop = build()
        name = prop.name
        obj, coll = prop.finish()
        common.export_fbx(coll, f"Assets/Art/Global/{folder}/{name}.fbx")
        print(common.stats(obj))
        obj.location = (x, 0, 0)
        x += max(0.3, obj.dimensions.x + 0.4)
    props_lib.write_interactions()
