"""Faces that carry their markings in the surface, and the other shared shells of the containers and street furniture (fresh_drums.py and friends).

`inlay` makes one flat face out of triangles, each painted by the marking it lies in, so stripes, labels and patches have no height and share
their edges. `slab` closes that face into a solid plate; `shell` paints a ring surface face by face; `lattice` makes a sheet with holes.
"""

from math import cos, pi, radians, sin

import bpy  # noqa: F401  before mathutils: the venv build only has mathutils once bpy is in
import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from fresh_lib import area, skin

AREA_TOLERANCE = 1e-6            # m2: how far the painted triangles may differ from the outline they fill
EPSILON = 1e-6


def plane(origin, u, v):
    """A placement for 2D points on a flat face: origin + a*u + b*v; the face looks towards u x v."""
    o, u, v = Vector(origin), Vector(u), Vector(v)
    return lambda a, b: o + u * a + v * b


def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def regular(n, radius, cu=0.0, cv=0.0, turn=0.0):
    """n points on a circle, the first one `turn` degrees round from +u."""
    return [(cu + radius * cos(radians(turn) + 2 * pi * k / n), cv + radius * sin(radians(turn) + 2 * pi * k / n)) for k in range(n)]


def inside(pt, poly):
    x, y = pt
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def clip(poly, lo, hi):
    """The part of a polygon inside the rectangle from corner lo to corner hi."""
    for axis, limit, keep in ((0, lo[0], 1), (0, hi[0], -1), (1, lo[1], 1), (1, hi[1], -1)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = (a[axis] - limit) * keep, (b[axis] - limit) * keep
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        poly = out
    return poly


def stripes(lo, hi, width, lean=1.0):
    """Slanted stripes of one colour (the other shows between them) clipped to a rectangle; lean is the run per rise (1 is 45 degrees)."""
    rise = hi[1] - lo[1]
    out = []
    x = lo[0] - abs(lean) * rise
    while x < hi[0] + abs(lean) * rise:
        poly = clip([(x, lo[1]), (x + width, lo[1]), (x + width + lean * rise, hi[1]), (x + lean * rise, hi[1])], lo, hi)
        if len(poly) > 2 and abs(area(poly)) > EPSILON:
            out.append(poly)
        x += 2 * width
    return out


def triangulate(outline, marks=(), holes=()):
    """The outline cut into triangles along every marking's and hole's edge: (points, [(i, j, k, centroid)]), all counter-clockwise."""
    points, edges = [], []
    for poly in [outline] + [m[1] for m in marks] + list(holes):
        start = len(points)
        points += [Vector(q) for q in poly]
        edges += [(start + i, start + (i + 1) % len(poly)) for i in range(len(poly))]
    verts, _, faces, _, _, _ = delaunay_2d_cdt(points, edges, [], 0, EPSILON)
    out, total = [], 0.0
    for f in faces:
        a, b, c = (verts[i] for i in f)
        mid = ((a.x + b.x + c.x) / 3, (a.y + b.y + c.y) / 3)
        if not inside(mid, list(outline)) or any(inside(mid, list(h)) for h in holes):
            continue
        size = ((b - a).cross(c - a)) / 2
        if abs(size) < 1e-10:
            continue
        total += abs(size)
        out.append((*(f if size > 0 else f[::-1]), mid))
    wanted = abs(area(list(outline))) - sum(abs(area(list(h))) for h in holes)
    if abs(total - wanted) > AREA_TOLERANCE + wanted * 1e-4:
        raise ValueError(f"inlay: the triangles cover {total:.6f} m2 of an outline of {wanted:.6f} m2")
    return [(v.x, v.y) for v in verts], out


def paint_at(mid, base, marks):
    """The colour at a point: the last marking it lies in, else the base."""
    for colour, poly in reversed(list(marks)):
        if inside(mid, list(poly)):
            return colour
    return base


def face(p, colour, points):
    """One flat polygon, wound counter-clockwise as seen from outside."""
    bm = p._bm(colour)
    bm.faces.new([bm.verts.new(Vector(q)) for q in points])


def inlay(p, base, outline, place, marks=(), holes=()):
    """A flat face on `place` (see plane) with coloured markings in it; returns the triangulation for slab."""
    points, tris = triangulate(outline, marks, holes)
    for i, j, k, mid in tris:
        face(p, paint_at(mid, base, marks), [place(*points[n]) for n in (i, j, k)])
    return points, tris


def slab(p, base, outline, place, depth, marks=(), holes=(), back_colour=None):
    """A closed plate of `depth` behind an inlaid face: the face, a plain back and the walls round the outline and round any hole. The back
    and walls take `back_colour`, or the base colour."""
    points, tris = inlay(p, base, outline, place, marks, holes)
    normal = (place(1, 0) - place(0, 0)).cross(place(0, 1) - place(0, 0)).normalized()
    back = [place(*q) - normal * depth for q in points]
    edges = {}
    plain = back_colour or base
    for i, j, k, _ in tris:
        face(p, plain, [back[n] for n in (k, j, i)])
        for a, b in ((i, j), (j, k), (k, i)):
            edges[(a, b)] = True
    for edge in edges:
        a, b = edge
        if (b, a) not in edges:
            face(p, plain, [place(*points[b]), place(*points[a]), back[a], back[b]])


def ring(n, radius, z, cx=0.0, cy=0.0, turn=0.0):
    """A horizontal ring of n points at height z, counter-clockwise seen from above."""
    return [(x, y, z) for x, y in regular(n, radius, cx, cy, turn)]


def shell(p, rings, paint, caps=(None, None)):
    """A surface through rings of equal length, painted face by face: paint(band, side) is a colour. Going up the outside of a turned shape
    and down its inside, the faces look the right way. caps = colours closing the first ring (facing down) and the last one (facing up)."""
    n = len(rings[0])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            face(p, paint(i, k), [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
    for colour, row, step in ((caps[0], rings[0], -1), (caps[1], rings[-1], 1)):
        if colour is None:
            continue
        mid = sum((Vector(q) for q in row), Vector()) / n
        for k in range(n):
            face(p, colour, [mid, row[k], row[(k + 1) % n]][::step])


def turned(p, colour, profile, n, centre=(0.0, 0.0), turn=0.0, caps=True):
    """A turned skin of one colour from (z, radius) pairs, capped at both ends."""
    rings = [ring(n, r, z, centre[0], centre[1], turn) for z, r in profile]
    shell(p, rings, lambda i, k: colour, caps=(colour, colour) if caps else (None, None))


def _solid(p, colour, faces):
    """A closed solid from faces given as lists of hashable corner keys with their positions: shared corners, normals worked out."""
    bm = p._bm(colour)
    verts = {}
    made = []
    for corners in faces:
        row = []
        for key, pos in corners:
            if key not in verts:
                verts[key] = bm.verts.new(Vector(pos))
            row.append(verts[key])
        made.append(bm.faces.new(row))
    bmesh.ops.recalc_face_normals(bm, faces=made)


_SIDES = (((0, -1), (0, 0), (1, 0)), ((1, 0), (1, 0), (1, 1)), ((0, 1), (1, 1), (0, 1)), ((-1, 0), (0, 1), (0, 0)))


def lattice(p, colour, us, vs, place, filled, wrap=False):
    """A sheet of cells with real holes: cell (i, j) spans us[i:i+2] and vs[j:j+2] and is solid when filled(i, j). place(u, v, w) puts a
    point of the near (w = 0) or far (w = 1) face in space; wrap joins the last column to the first."""
    nu, nv = len(us) - 1, len(vs) - 1
    cells = {(i, j) for i in range(nu) for j in range(nv) if filled(i, j)}

    def corner(i, j, w):
        key = (i % nu if wrap else i, j, w)
        return key, place(us[i], vs[j], w)

    faces = []
    for i, j in cells:
        faces.append([corner(i + a, j + b, 0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
        faces.append([corner(i + a, j + b, 1) for a, b in ((0, 1), (1, 1), (1, 0), (0, 0))])
        for (di, dj), (a, b), (c, d) in _SIDES:
            other = ((i + di) % nu if wrap else i + di, j + dj)
            if other not in cells:
                faces.append([corner(i + a, j + b, 0), corner(i + c, j + d, 0), corner(i + c, j + d, 1), corner(i + a, j + b, 1)])
    _solid(p, colour, faces)


def ribbon(p, colour, outer, inner, t0, t1, place):
    """A folded sheet: two 2D paths of the same length, its two faces, pulled from t0 to t1; place(u, v, t) puts a point in space."""
    sides = {"o": outer, "i": inner}

    def corner(side, k, t):
        return (side, k, t), place(*sides[side][k], t)

    faces = []
    for k in range(len(outer) - 1):
        for side in "oi":
            faces.append([corner(side, k, t0), corner(side, k + 1, t0), corner(side, k + 1, t1), corner(side, k, t1)])
        for t in (t0, t1):
            faces.append([corner("o", k, t), corner("o", k + 1, t), corner("i", k + 1, t), corner("i", k, t)])
    for k in (0, len(outer) - 1):
        faces.append([corner("o", k, t0), corner("o", k, t1), corner("i", k, t1), corner("i", k, t0)])
    _solid(p, colour, faces)


def face_towards(p, colour, points, direction):
    """One flat polygon, wound so that it looks towards `direction`."""
    pts = [Vector(q) for q in points]
    normal = sum((pts[i].cross(pts[(i + 1) % len(pts)]) for i in range(len(pts))), Vector())
    face(p, colour, pts if normal.dot(Vector(direction)) > 0 else pts[::-1])


def bar(p, colour, points, radius, n=4):
    """A bar along a path with mitred bends: every straight keeps the same section from end to end, without twist. `radius` is one number
    or one per point."""
    pts = [Vector(q) for q in points]
    headings = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    radii = radius if isinstance(radius, (list, tuple)) else [radius] * len(pts)
    first = headings[0]
    side = first.cross(Vector((0, 0, 1)) if abs(first.z) < 0.9 else Vector((1, 0, 0))).normalized()
    other = first.cross(side)
    offsets = [side * cos(2 * pi * k / n + pi / n) + other * sin(2 * pi * k / n + pi / n) for k in range(n)]
    rings = [[pts[0] + o * radii[0] for o in offsets]]
    for i in range(1, len(pts)):
        arriving = headings[i - 1]
        leaving = headings[i] if i < len(headings) else arriving
        joint = (arriving + leaving).normalized()
        offsets = [o - arriving * (o.dot(joint) / arriving.dot(joint)) for o in offsets]
        rings.append([pts[i] + o * radii[i] for o in offsets])
        offsets = [o - leaving * o.dot(leaving) for o in offsets]
    skin(p, colour, rings)
