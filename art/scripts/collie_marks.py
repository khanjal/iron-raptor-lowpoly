"""The merle's blotches and the brindle's stripes: outlines cut into the collie's skin, so that a pattern's edge need not follow the mesh.

An outline lives on a chart, a flat view of one region: "trunk" and "ruff" (along the dog, round from the back line: + is its left), the four legs, the tail
and the two sides of the head (all seen from the side: y back, z up). A cut adds points inside the faces and on their edges only, so the surface stays as it
was, and the points that no colour boundary needs are taken out again (`_Skin.thin`). `apply` cuts one pattern and paints it.
"""
import math
import random

import bpy
import clip_kit
import common
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

PART = "part"                                    # face attribute: which region a face belongs to
# the region of each mesh part (quadruped_builder names them <model>_<part>); what is not here is not cut
REGIONS = ("body", "neck", "mane", "head", "tail", "leg_front_l", "leg_front_r", "leg_hind_l", "leg_hind_r")


def part_code(name):
    """The PART value of the mesh part called <model>_<style>_<part> (0: a part that is not cut)."""
    for code, region in enumerate(REGIONS, 1):
        if name.endswith("_" + region):
            return code
    return 0


def tag(parts):
    """Note on every face of the parts which region it belongs to, before they are joined."""
    for obj in parts:
        values = obj.data.attributes.new(PART, "INT", "FACE").data
        code = part_code(obj.name)
        for item in values:
            item.value = code


def _chart(region, centre):
    """(the chart's name, point -> (u, v)) for a face of `region` whose middle is `centre`."""
    side = "l" if centre.x >= 0 else "r"
    if region in ("body", "neck", "mane"):
        axis = 0.39 if region == "body" else 0.43

        def around(p):
            return Vector((p.y, math.atan2(p.x, p.z - axis) * 0.14))
        return ("trunk" if region == "body" else "ruff"), around

    def flat(p):
        return Vector((p.y, p.z))
    if region.startswith("leg_"):
        return region, flat
    return f"{region}_{side}", flat


def _stripe(y, v, length, width, slant=0.35, bend=0.006):
    """A tapering stripe from (y, v), running down the chart's v and back (+u) by `slant`; `length` below zero runs it the other way."""
    along = Vector((slant, 1.0)).normalized() * length
    across = Vector((-along.y, along.x)).normalized() * (width / 2)
    start = Vector((y, v))
    knee = start + along * 0.40 + Vector((bend, 0.0))
    return [start, knee + across, start + along, knee - across]


def _flat_stripe(y, z, length, width, slant=0.35):
    """The same on a side view, running down (-z) and back."""
    return [Vector((p.x, 2 * z - p.y)) for p in _stripe(y, z, length, width, slant)]


def _stripes_table():
    """{chart: [outline]}: the brindle. Spacing, length and width all uneven; a few stripes fork; thin on the neck, the thighs and the upper legs."""
    out = {"trunk": []}
    for sign, rows in ((1, ((-0.045, 0.012, 0.17, 0.022), (0.012, -0.004, 0.20, 0.027), (0.058, 0.035, 0.13, 0.016), (0.112, 0.006, 0.19, 0.029),
                            (0.178, 0.020, 0.15, 0.019), (0.228, 0.002, 0.17, 0.025))),
                       (-1, ((-0.028, 0.004, 0.19, 0.025), (0.034, 0.030, 0.14, 0.017), (0.088, -0.006, 0.20, 0.028), (0.150, 0.026, 0.13, 0.018),
                             (0.205, 0.004, 0.18, 0.027)))):
        for y, v, length, width in rows:
            out["trunk"].append([Vector((p.x, sign * p.y)) for p in _stripe(y, v, length * 1.2, width * 1.1)])
    # the forks: a short tine leaving a stripe
    for sign, y, v in ((1, 0.040, 0.082), (-1, 0.108, 0.070)):
        out["trunk"].append([Vector((p.x, sign * p.y)) for p in _stripe(y, v, 0.085, 0.016, slant=0.95)])
    # the ruff: short streaks along the fur
    out["ruff"] = [[Vector((p.x, sign * p.y)) for p in _stripe(y, v, length, 0.023, slant=1.5)]
                   for sign, y, v, length in ((1, -0.235, 0.055, 0.085), (1, -0.175, 0.115, 0.07), (-1, -0.215, 0.075, 0.09), (-1, -0.15, 0.035, 0.065))]
    for leg, rows in (("leg_hind_l", ((0.125, 0.425, 0.10, 0.022), (0.185, 0.440, 0.13, 0.019), (0.150, 0.275, 0.065, 0.017), (0.190, 0.320, 0.085, 0.018))),
                      ("leg_hind_r", ((0.115, 0.400, 0.12, 0.018), (0.198, 0.425, 0.10, 0.023), (0.165, 0.310, 0.08, 0.018))),
                      ("leg_front_l", ((-0.205, 0.285, 0.06, 0.015),)),
                      ("leg_front_r", ((-0.180, 0.300, 0.07, 0.016),))):
        out[leg] = [_flat_stripe(y, z, length, width, slant=0.9 if z < 0.32 else 0.45) for y, z, length, width in rows]
    out["tail_l"] = [_flat_stripe(0.345, 0.455, 0.075, 0.018, 0.9), _flat_stripe(0.445, 0.350, 0.065, 0.016, 0.9)]
    out["tail_r"] = [_flat_stripe(0.385, 0.425, 0.08, 0.019, 0.9)]
    return out


def _blotch(u, v, across, high, points, seed, turn=0.0):
    """A torn patch: points round (u, v) at uneven angles and distances, so that the edge is ragged, with a point here and there."""
    rng, out = random.Random(seed), []
    for k in range(points):
        angle = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / points
        reach = rng.uniform(1.10, 1.45) if k % 2 == 0 else rng.uniform(0.62, 0.95)
        x, y = math.cos(angle) * across / 2 * reach, math.sin(angle) * high / 2 * reach
        out.append(Vector((u + x * math.cos(turn) - y * math.sin(turn), v + x * math.sin(turn) + y * math.cos(turn))))
    return out


def _blotches_table():
    """{chart: [outline]}: the blue merle, patches of 4 to 18 cm that cross the back line and differ from side to side, and a few flecks."""
    return {
        "trunk": [_blotch(0.010, 0.050, 0.15, 0.18, 11, 3, 0.4), _blotch(0.190, -0.060, 0.17, 0.19, 13, 5, -0.3), _blotch(0.140, 0.165, 0.09, 0.10, 7, 8),
                  _blotch(0.060, -0.170, 0.09, 0.11, 7, 13, 0.5), _blotch(0.275, 0.090, 0.07, 0.09, 6, 21), _blotch(0.095, 0.070, 0.025, 0.030, 3, 9),
                  _blotch(0.070, 0.130, 0.020, 0.024, 3, 61), _blotch(0.215, 0.115, 0.024, 0.018, 3, 62), _blotch(0.135, -0.075, 0.020, 0.026, 3, 63),
                  _blotch(0.255, -0.135, 0.026, 0.022, 3, 64), _blotch(0.000, -0.150, 0.022, 0.020, 3, 65)],
        "ruff": [_blotch(-0.150, -0.020, 0.08, 0.09, 7, 17, 0.6)],
        "leg_hind_l": [_blotch(0.170, 0.385, 0.12, 0.11, 8, 31, -0.5), _blotch(0.215, 0.215, 0.030, 0.045, 3, 6)],
        "leg_hind_r": [_blotch(0.135, 0.330, 0.075, 0.095, 6, 33, 0.3), _blotch(0.180, 0.240, 0.022, 0.026, 3, 66)],
        "leg_front_l": [_blotch(-0.165, 0.215, 0.030, 0.042, 3, 14)],
        "tail_l": [_blotch(0.385, 0.405, 0.10, 0.075, 6, 41, -0.8)],
        "tail_r": [_blotch(0.465, 0.300, 0.055, 0.065, 5, 43, 0.4), _blotch(0.385, 0.385, 0.022, 0.024, 3, 67)],
        "head_l": [_blotch(-0.320, 0.650, 0.11, 0.09, 8, 51, 0.3)],
    }


OUTLINES = {"stripes": _stripes_table(), "blotches": _blotches_table()}


def _inside(p, outline):
    hit = False
    for a, b in zip(outline, outline[1:] + outline[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (b.x - a.x) * (p.y - a.y) / (b.y - a.y):
            hit = not hit
    return hit


def _area(a, b, c):
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def _barycentric(p, a, b, c):
    total = _area(a, b, c)
    return _area(p, b, c) / total, _area(a, p, c) / total, _area(a, b, p) / total


def _hidden(tree, points, out):
    """True where another part covers the whole face (the ruff over the shoulders, a thigh over the flank): from its corners and middle, going outwards
    one meets the inside of a surface."""
    middle = sum(points, Vector()) / 3
    for p in (middle, *(middle.lerp(q, 0.8) for q in points)):
        _, normal, _, _ = tree.ray_cast(p + out * 0.0005, out, 0.08)
        if normal is None or normal.dot(out) <= 0:
            return False
    return True


class _Triangle:
    """One triangle of the mesh as the exporter would draw it, with its chart."""

    def __init__(self, mesh, loop_triangle, regions, tree, table):
        self.poly, self.corners = loop_triangle.polygon_index, list(loop_triangle.vertices)
        region = regions[self.poly]
        self.outlines, self.chart = [], None
        self.lengths = {tuple(sorted((a, b))): (mesh.vertices[a].co - mesh.vertices[b].co).length for a, b in zip(self.corners, self.corners[1:] + self.corners[:1])}
        if not region:
            return
        points = [mesh.vertices[i].co for i in self.corners]
        name, to_chart = _chart(REGIONS[region - 1], sum(points, Vector()) / 3)
        chart = [to_chart(p) for p in points]
        normal = (points[1] - points[0]).cross(points[2] - points[0])
        # seen (nearly) edge on, a chart cannot say where on the face a point lies
        if normal.length < 1e-12 or abs(_area(*chart)) < 0.25 * normal.length or _hidden(tree, points, normal.normalized()):
            return
        low = [min(q[k] for q in chart) for k in (0, 1)]
        high = [max(q[k] for q in chart) for k in (0, 1)]
        self.chart = chart
        self.outlines = [o for o in table.get(name, ()) if all(max(q[k] for q in o) >= low[k] and min(q[k] for q in o) <= high[k] for k in (0, 1))]

    def cut(self, extra=()):
        """(points as barycentric weights, triangles of them, whether the pattern covers each). `extra`: points its neighbours put on its edges."""
        coords = list(self.chart) if self.chart else [Vector((0.0, 0.0)), Vector((1.0, 0.0)), Vector((0.0, 1.0))]
        base = list(coords)
        edges = [(0, 1), (1, 2), (2, 0)]
        for weights in extra:
            coords.append(base[0] * weights[0] + base[1] * weights[1] + base[2] * weights[2])
        for outline in self.outlines:
            first = len(coords)
            coords.extend(outline)
            edges.extend((first + i, first + (i + 1) % len(outline)) for i in range(len(outline)))
        found, _, every, _, _, _ = delaunay_2d_cdt(coords, edges, [], 0, 1e-6)
        weights = [_barycentric(p, *base) for p in found]
        faces, marks = [], []
        for face in every:
            # (the triangle's own edges are constraints) the triangulation covers the outlines too: keep what lies in this triangle (no slivers along its edges)
            if min(sum(weights[i][k] for i in face) for k in range(3)) < 1e-5 or abs(_area(*(found[i] for i in face))) < 1e-9 * abs(_area(*base)) + 1e-12:
                continue
            face = list(face) if _area(*(found[i] for i in face)) > 0 else list(face)[::-1]
            faces.append(face)
            middle = sum((found[i] for i in face), Vector((0.0, 0.0))) / len(face)
            marks.append(any(_inside(middle, outline) for outline in self.outlines))
        if _area(*base) < 0:
            faces = [f[::-1] for f in faces]
        return weights, faces, marks


def _edge_key(corners, weights):
    """((vertex, vertex), how far from the first) when the point lies inside an edge of the triangle, else None."""
    zero = [i for i in range(3) if abs(weights[i]) < 1e-5]
    if len(zero) != 1:
        return None
    a, b = [i for i in range(3) if i != zero[0]]
    if corners[a] > corners[b]:
        a, b = b, a
    return (corners[a], corners[b]), weights[b]


NEAR = 0.0008                                    # two points this near on an edge are one (neighbours work them out apart), and so are one and the corner


def _edge_points(triangles):
    """{edge: {how far along it}} of every point an outline puts on an edge."""
    points = {}
    for tri in triangles:
        if not tri.outlines:
            continue
        found, faces, _ = tri.cut()
        # only the corners of the triangles kept: the outlines' own points outside this one come back too
        for weights in (found[i] for i in sorted({i for face in faces for i in face})):
            key = _edge_key(tri.corners, weights)
            if key:
                edge, t = key
                near = NEAR / tri.lengths[edge]
                known = points.setdefault(edge, [])
                if near < t < 1.0 - near and all(abs(k - t) >= near for k in known):
                    known.append(t)
    return points


def _on_edges(tri, points):
    out = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = (i, j) if tri.corners[i] < tri.corners[j] else (j, i)
        for t in sorted(points.get((tri.corners[a], tri.corners[b]), ())):
            weights = [0.0, 0.0, 0.0]
            weights[a], weights[b] = 1.0 - t, t
            out.append(weights)
    return out


def _height(a, b, c):
    """The least height of a triangle: how thin it is."""
    longest = max((b - a).length, (c - b).length, (a - c).length)
    return (b - a).cross(c - a).length / longest if longest else 0.0


class _Skin:
    """The vertices and triangles of the cut faces: each vertex with its bone weights and, for a new one, what it lies on."""

    def __init__(self, mesh):
        self.co = [v.co.copy() for v in mesh.vertices]
        self.groups = [{g.group: g.weight for g in v.groups} for v in mesh.vertices]
        self.faces, self.colours, self.made = [], [], {}
        self.along = {}                           # edge -> how far along it its new vertices are
        self.on = {}                              # new vertex -> the edge (a, b) or the triangle ("in", n) it lies on
        self.around = {}                          # vertex -> the numbers of the triangles with it

    def point(self, tri, number, weights):
        """The vertex at those weights of a triangle: a corner, or a new one (one per place on an edge)."""
        for i in range(3):
            if weights[i] > 1.0 - 1e-5:
                return tri.corners[i]
        edge = _edge_key(tri.corners, weights)
        if edge:
            return self._edge_point(tri, weights, *edge)
        return self._new_point((number, tuple(round(w, 4) for w in weights)), ("in", number), tri, weights)

    def _edge_point(self, tri, weights, edge, t):
        """The vertex `t` of the way along `edge`: its end when that near, else the one a neighbour put there, else a new one."""
        a, b = edge
        near = NEAR / tri.lengths[edge]
        if t < near or t > 1.0 - near:
            return a if t < near else b
        known = self.along.setdefault(edge, [])
        t = next((k for k in known if abs(k - t) < near), t)
        if t not in known:
            known.append(t)
        return self._new_point((edge, t), edge, tri, weights)

    def _new_point(self, key, on, tri, weights):
        """The new vertex of `key`, made if it is not there yet, with the corners' bone weights mixed."""
        if key not in self.made:
            self.made[key] = len(self.co)
            self.on[len(self.co)] = on
            self.co.append(sum((self.co[i] * w for i, w in zip(tri.corners, weights)), Vector()))
            blend = {}
            for i, w in zip(tri.corners, weights):
                for group, value in self.groups[i].items():
                    blend[group] = blend.get(group, 0.0) + value * w
            self.groups.append(blend)
        return self.made[key]

    def face(self, verts, colour):
        for v in verts:
            self.around.setdefault(v, set()).add(len(self.faces))
        self.faces.append(list(verts))
        self.colours.append(colour)

    def _normal(self, verts):
        a, b, c = (self.co[v] for v in verts)
        return (b - a).cross(c - a)

    def _boundary(self, u):
        """The neighbours of u along which the colour changes."""
        sides = {}
        for f in self.around[u]:
            for v in self.faces[f]:
                if v != u:
                    sides.setdefault(v, set()).add(self.colours[f])
        return [v for v, colours in sides.items() if len(colours) > 1]

    def _along(self, u, w):
        """Whether u may slide to w without leaving the edge or the face it lies on."""
        on = self.on[u]
        return on[0] == "in" or w in on or self.on.get(w) == on

    def _keeps_boundary(self, u, w, slack):
        edge = self._boundary(u)
        if not edge:
            return True
        if len(edge) != 2 or w not in edge:
            return False
        other = edge[0] if edge[1] == w else edge[1]
        a, b, p = self.co[w], self.co[other], self.co[u]
        return (p - a).cross(b - a).length <= slack * (b - a).length

    def collapse(self, u, w, slack):
        """Take the new vertex u out by moving its triangles onto its neighbour w, if the surface and the colour boundary (to within `slack`) stay."""
        if u not in self.on or not self._along(u, w) or not self._keeps_boundary(u, w, slack):
            return False
        gone = {f for f in self.around[u] if w in self.faces[f]}
        moved = self.around[u] - gone
        for f in moved:
            new = [w if v == u else v for v in self.faces[f]]
            before, after = self._normal(self.faces[f]), self._normal(new)
            worse = _height(*(self.co[v] for v in new)) < min(0.0012, _height(*(self.co[v] for v in self.faces[f])))
            if after.length < 1e-9 or before.dot(after) <= 0 or worse:
                return False
        for f in gone:
            for v in self.faces[f]:
                self.around[v].discard(f)
            self.faces[f] = None
        for f in moved:
            self.faces[f] = [w if v == u else v for v in self.faces[f]]
            self.around.setdefault(w, set()).add(f)
        del self.around[u], self.on[u]
        return True

    def _reach(self, u):
        return sorted({v for f in self.around[u] for v in self.faces[f]} - {u}, key=lambda v: (self.co[v] - self.co[u]).length)

    def thin(self):
        """Drop every point that no colour boundary needs, then the short edges that make slivers."""
        for slack, near in ((0.0008, None), (0.0035, 0.005), (0.0008, None)):
            dropping = True
            while dropping:
                dropping = self._drop(slack, near)
            self.flip()
        self._mend()
        self.flip()

    def _drop(self, slack, near):
        """One pass over the new points, taking out those that can go (within `near` of their neighbour, when given); True when any went."""
        changed = False
        for u in sorted(self.on):
            if u in self.around and any(self.collapse(u, w, slack) for w in self._reach(u) if near is None or (self.co[w] - self.co[u]).length < near):
                changed = True
        return changed

    def _mend(self):
        """What is left: needles, and a corner that happens to be square."""
        for u in sorted(self.on):
            if u in self.around and (self._needle(u) or self._square(u)):
                any(self.collapse(u, w, 0.012) for w in self._reach(u))
        for u in sorted(self.on):
            if u in self.around and self._square(u):
                self.lean(u)

    def lean(self, u):
        """Move a new point a little along what it lies on (so the surface stays) until neither its corner nor a neighbour's is square."""
        around = sorted({v for f in self.around[u] for v in self.faces[f]} - {u})
        already = {v for v in around if v in self.on and self._square(v)}
        on = self.on[u]
        ends = self._boundary(u) if on[0] == "in" else list(on)
        towards = [(self.co[ends[0]] + self.co[ends[1]]) / 2] if on[0] == "in" else []
        towards += [self.co[v].copy() for v in ends]
        before = [self._normal(self.faces[f]) for f in self.around[u]]
        old = self.co[u]
        for share in (0.15, 0.3, 0.45):
            for target in towards:
                self.co[u] = old.lerp(target, share)
                flipped = any(n.dot(self._normal(self.faces[f])) <= 0 for n, f in zip(before, self.around[u]))
                if not (flipped or self._needle(u) or self._square(u) or any(v in self.on and self._square(v) for v in set(around) - already)):
                    return
        self.co[u] = old

    def _needle(self, u):
        return any(_height(*(self.co[v] for v in self.faces[f])) < 0.0004 for f in self.around[u])

    def _square(self, u):
        ends = self._boundary(u)
        if len(ends) != 2:
            return False
        a, b = (self.co[v] - self.co[u] for v in ends)
        return abs(a.dot(b)) < 0.07 * a.length * b.length

    def flip(self):
        """Turn the inner edge of two triangles of one colour on one face where that leaves them less thin."""
        for _ in range(4):
            touched = set()
            for edge, both in self._share_edge().items():
                if len(both) == 2 and not touched.intersection(both) and self._try_flip(edge, both):
                    touched.update(both)

    def _share_edge(self):
        """{edge: the numbers of the triangles with it}."""
        edges = {}
        for f, verts in enumerate(self.faces):
            for k in range(3 if verts else 0):
                edges.setdefault(frozenset((verts[k], verts[(k + 1) % 3])), []).append(f)
        return edges

    def _thinnest(self, triangles):
        return min(_height(*(self.co[v] for v in t)) for t in triangles)

    def _try_flip(self, edge, both):
        """Turn `edge` of the two triangles `both` if it helps; True when turned."""
        f, g = sorted(both, key=lambda h: self._thinnest((self.faces[h],)))
        needle = self._thinnest((self.faces[f],)) < 0.0004         # too thin to see: it may take its neighbour's colour
        if self.colours[f] != self.colours[g] and not needle:
            return False
        a, b = self.faces[f], self.faces[g]
        c, d = next(v for v in a if v not in edge), next(v for v in b if v not in edge)
        k = a.index(c)
        p, q = a[(k + 1) % 3], a[(k + 2) % 3]
        new = [c, p, d], [c, d, q]
        if not self._flat_enough((a, b), new, needle):
            return False
        self._turn(f, g, new)
        return True

    def _flat_enough(self, old, new, needle):
        """Whether the triangles `old` (the thinner first) may become `new`: flat together (a needle need not be), thin now, less thin after, none turned over."""
        n0, n1 = self._normal(old[1]).normalized(), self._normal(old[0]).normalized()
        thin = self._thinnest(old)
        if (n0.dot(n1) < 0.9999 and not needle) or thin > 0.0012 or self._thinnest(new) <= thin:
            return False
        return all(self._normal(t).dot(n0) > 0 for t in new)

    def _turn(self, f, g, new):
        """Put the triangles `new` in the places f and g, both in g's colour."""
        self.colours[f] = self.colours[g]
        for h, t in zip((f, g), new):
            for v in self.faces[h]:
                self.around[v].discard(h)
            self.faces[h] = t
        for h, t in zip((f, g), new):
            for v in t:
                self.around[v].add(h)


def apply(obj, coat, mark, pattern):
    """Cut the pattern's outlines into the mesh of `obj` (skinned, its faces tagged by `tag`) and paint what of the colour `coat` they cover with `mark`."""
    mesh = obj.data
    regions = [item.value for item in mesh.attributes[PART].data]
    mesh.calc_loop_triangles()
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], [list(p.vertices) for p in mesh.polygons])
    triangles = [_Triangle(mesh, t, regions, tree, OUTLINES[pattern]) for t in mesh.loop_triangles]
    on_edges = _edge_points(triangles)
    cut_polys = {t.poly for t in triangles if t.outlines or _on_edges(t, on_edges)}
    uv = mesh.uv_layers.active.data
    on, index = common.swatch_index(coat), common.swatch_index(mark)
    spot = ((index % common.GRID + 0.5) / common.GRID, 1.0 - (index // common.GRID + 0.5) / common.GRID)
    skin = _Skin(mesh)
    source = []
    for number, tri in enumerate(triangles):
        if tri.poly not in cut_polys:
            continue
        weights, faces, marks = tri.cut(_on_edges(tri, on_edges))
        colour = tuple(uv[mesh.polygons[tri.poly].loop_start].uv)
        painted = common.swatch_of_uv(*colour) == on
        index_of = {i: skin.point(tri, number, weights[i]) for i in sorted({i for face in faces for i in face})}
        for face, marked in zip(faces, marks):
            verts = [index_of[i] for i in face]
            if len(set(verts)) == len(verts):
                skin.face(verts, spot if marked and painted else colour)
                source.append(tri.poly)
    skin.thin()
    _replace(obj, skin, _gathered(mesh, skin, source, cut_polys, uv))


def _gathered(mesh, skin, source, cut_polys, uv):
    """(vertices, colour) of every face of the new mesh: a face no colour boundary crosses stays as it was."""
    cut, whole = {}, set()
    for poly, verts, colour in zip(source, skin.faces, skin.colours):
        if verts:
            cut.setdefault(poly, []).append((verts, colour))
    for poly, faces in cut.items():
        corners = set(mesh.polygons[poly].vertices)
        if len({colour for _, colour in faces}) == 1 and set().union(*(verts for verts, _ in faces)) == corners:
            whole.add(poly)
    out = []
    for poly in mesh.polygons:
        if poly.index not in cut_polys:
            out.append((list(poly.vertices), tuple(uv[poly.loop_start].uv)))
        elif poly.index in whole:
            out.append((list(poly.vertices), cut[poly.index][0][1]))
        else:
            out.extend(cut.get(poly.index, ()))
    return out


def _replace(obj, skin, faces):
    """Put the new faces in the object's place, with the same materials, bone groups and UV layer."""
    old = obj.data
    names = [g.name for g in obj.vertex_groups]
    used = sorted({v for verts, _ in faces for v in verts})
    number = {v: i for i, v in enumerate(used)}
    mesh = bpy.data.meshes.new(old.name + "_cut")
    mesh.from_pydata([skin.co[v] for v in used], [], [[number[v] for v in verts] for verts, _ in faces])
    for material in old.materials:
        mesh.materials.append(material)
    layer = mesh.uv_layers.new(name=old.uv_layers.active.name)
    for poly, (_, colour) in zip(mesh.polygons, faces):
        poly.use_smooth = False
        for li in poly.loop_indices:
            layer.data[li].uv = colour
    mesh.attributes.new(clip_kit.CUT_POINT, "BOOLEAN", "POINT").data.foreach_set("value", [v >= len(old.vertices) for v in used])
    name, old.name = old.name, old.name + "_uncut"
    obj.data = mesh
    mesh.name = name
    obj.vertex_groups.clear()
    groups = [obj.vertex_groups.new(name=n) for n in names]
    for i, v in enumerate(used):
        for group, value in skin.groups[v].items():
            groups[group].add([i], value, "REPLACE")
    bpy.data.meshes.remove(old)
