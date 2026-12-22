"""Geometry for planets.py: a sphere triangulated along outlines, so that coasts and maria have clean edges (mathutils only, no scene).

Directions: latitude and longitude in degrees, north pole +Z, longitude 0 facing -Y, east towards +X seen from in front.
"""

from math import asin, atan2, cos, degrees, radians, sin, sqrt

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


def direction(lat, lon):
    la, lo = radians(lat), radians(lon)
    return Vector((cos(la) * sin(lo), -cos(la) * cos(lo), sin(la)))


def lat_lon(v):
    n = v.normalized()
    return degrees(asin(max(-1.0, min(1.0, n.z)))), degrees(atan2(n.x, -n.y))


def angle(a, b):
    """The great-circle angle between two directions, in degrees."""
    return degrees(a.angle(b, 0.0))


def slerp_points(a, b, step):
    """a and the points after it towards b (b left out), no more than step degrees apart."""
    n = max(1, int(angle(a, b) / step) + 1)
    om = a.angle(b, 0.0)
    if om < 1e-6:
        return [a]
    return [(a * sin((1 - i / n) * om) + b * sin(i / n * om)) / sin(om) for i in range(n)]


def icosphere(freq):
    """The vertices of an icosahedron with every edge cut into freq parts, pushed out to the unit sphere."""
    t = (1 + sqrt(5)) / 2
    base = [Vector(v).normalized() for v in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
                                             (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    out = {}
    for a, b, c in faces:
        for i in range(freq + 1):
            for j in range(freq + 1 - i):
                v = (base[a] * (freq - i - j) + base[b] * i + base[c] * j).normalized()
                out[tuple(round(x, 5) for x in v)] = v
    return list(out.values())


def _segment_gap(p, a, b):
    """Degrees from p to the short arc a-b (the chord is close enough for arcs of a few degrees)."""
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return degrees((p - (a + ab * t)).length)


class Sphere:
    """A closed triangulation of the unit sphere whose edges follow the outlines given.

    rings    closed outlines as lists of directions; their points are kept and joined by edges
    fill     other points to use; those nearer than clear degrees to an outline are left out
    pole     a direction far from every outline, the centre of the projection the triangulation is made in
    """

    def __init__(self, rings, fill, pole, clear=2.0):
        self.points, index, edges, self.rings = [], {}, set(), []
        for ring in rings:
            ids = [self._index(index, p) for p in ring]
            self.rings.append(ids)
            edges |= {tuple(sorted((a, b))) for a, b in zip(ids, ids[1:] + ids[:1]) if a != b}
        segments = [(self.points[a], self.points[b]) for a, b in edges]
        for p in fill:
            if all(_segment_gap(p, a, b) >= clear for a, b in segments):
                self._index(index, p)
        self.turn = pole.normalized().rotation_difference(Vector((0, 0, 1))).to_matrix()
        self.flat = [self._project(p) for p in self.points]
        self.triangles = self._triangulate(sorted(edges), pole.normalized())

    def _index(self, index, p):
        key = tuple(round(x, 5) for x in p)
        if key not in index:
            index[key] = len(self.points)
            self.points.append(p.normalized())
        return index[key]

    def _project(self, p):
        q = self.turn @ p
        return Vector((q.x / (1 - q.z), q.y / (1 - q.z)))

    def _triangulate(self, edges, pole):
        out = delaunay_2d_cdt(self.flat, edges, [], 0, 1e-10)
        verts, faces, origins = out[0], out[2], out[3]
        if len(verts) != len(self.points):
            raise ValueError(f"outlines cross near {self._crossings(verts, origins)}")
        ids = [o[0] for o in origins]
        tris = [tuple(ids[i] for i in f) for f in faces]
        # the delaunay output is wound one way in the plane, so an edge of the hull is one whose reverse no triangle has
        flat_area = [(verts[f[1]] - verts[f[0]]).cross(verts[f[2]] - verts[f[0]]) for f in faces]
        tris = [t if area > 0 else (t[0], t[2], t[1]) for t, area in zip(tris, flat_area)]
        directed = {e for t in tris for e in zip(t, t[1:] + t[:1])}
        apex = len(self.points)
        self.points.append(pole)
        tris += [(b, a, apex) for a, b in directed if (b, a) not in directed]
        # the projection turns every triangle the same way, so the first test settles them all, slivers too
        big = max(range(len(tris)), key=lambda n: self._volume(tris[n]))
        a, b, c = (self.points[i] for i in tris[big])
        flip = (b - a).cross(c - a).dot(a + b + c) <= 0
        return [(t[0], t[2], t[1]) if flip else t for t in tris]

    def _crossings(self, verts, origins):
        found = []
        for v, o in zip(verts, origins):
            if not o:
                m = v.length_squared
                p = self.turn.inverted() @ Vector((2 * v.x / (1 + m), 2 * v.y / (1 + m), (m - 1) / (1 + m)))
                found.append(tuple(round(x, 1) for x in lat_lon(p)))
        return found

    def _volume(self, t):
        a, b, c = (self.points[i] for i in t)
        return abs((b - a).cross(c - a).dot(a + b + c))

    def centre(self, t):
        a, b, c = (self.points[i] for i in t)
        return (a + b + c).normalized()

    def inside(self, ring, t):
        """True when the triangle lies inside the outline (ring: its point numbers, from self.rings)."""
        if max(t) == len(self.points) - 1:
            return False
        c = (self.flat[t[0]] + self.flat[t[1]] + self.flat[t[2]]) / 3
        hit = False
        pts = [self.flat[i] for i in ring]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if (a.y > c.y) != (b.y > c.y) and c.x < a.x + (c.y - a.y) * (b.x - a.x) / (b.y - a.y):
                hit = not hit
        return hit


def _fans(triangles):
    """For each point, its triangles in order around it."""
    at = {}
    for n, t in enumerate(triangles):
        for k in range(3):
            at.setdefault(t[k], {})[t[(k + 1) % 3]] = (t[(k + 2) % 3], n)
    fans = {}
    for v, nexts in at.items():
        start = next(iter(nexts))
        fan, cur = [], start
        while True:
            cur, n = nexts[cur]
            fan.append(n)
            if cur == start:
                break
        fans[v] = fan
    return fans


def _sea_run(fan, land):
    """The first run of sea triangles that follows land, going round a point."""
    first = [land[n] for n in fan].index(True)
    run = []
    for n in fan[first:] + fan[:first]:
        if not land[n]:
            run.append(n)
        elif run:
            break
    return run


def unpinch(sphere, land):
    """Fill land in where two pieces of land meet at a single point, which would leave the coast walls joined along one edge."""
    fans = _fans(sphere.triangles)
    changed = True
    while changed:
        changed = False
        for fan in fans.values():
            flags = [land[n] for n in fan]
            if sum(a != b for a, b in zip(flags, flags[1:] + flags[:1])) > 2:
                for n in _sea_run(fan, land):
                    land[n] = True
                changed = True
    return land


def rim_edges(sphere, high):
    """(a, b) for every edge between a high triangle and a low one, in the high triangle's winding."""
    side = {}
    for t, h in zip(sphere.triangles, high):
        for a, b in zip(t, t[1:] + t[:1]):
            side[(a, b)] = h
    return [(a, b) for (a, b), h in side.items() if h and not side[(b, a)]]
