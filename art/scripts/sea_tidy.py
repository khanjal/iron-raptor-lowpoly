"""Cleans a finished shell of the flat and needle-thin triangles that cutting marking edges, levelling rings and fanning n-gons leave behind.

Only a shell that would export such a triangle is touched, and it keeps the exporter's own diagonals everywhere else (other ones shade a twisted face
differently). A needle's short edge is closed up; a cap (a corner all but on the opposite side) has its corner pushed off that side by less than a pin's
width, or where it lies exactly on it, that side is turned to the other diagonal. None of these leaves a T-junction, the shell stays closed, and the worst
triangle is always taken first with mirror-neutral tie-breaks, so the two sides are treated alike.
"""

from math import dist

import bpy

THIN = 3.2e-4                        # of the model's longest side: a triangle lower than this over its longest side is mended
SHORT = 1.5e-3                       # of the same: the longest edge that may be closed up
ON_MIDLINE = 1e-7                    # m from x = 0


def height(a, b, c):
    """The height of a triangle over its longest side."""
    longest = max(dist(a, b), dist(b, c), dist(c, a))
    return (b - a).cross(c - a).length / longest if longest else 0.0


def longest_side(shells):
    points = [v for sh in shells for v in sh.verts]
    return max(max(p[k] for p in points) - min(p[k] for p in points) for k in range(3))


def tidy(shells, lift):
    """Mend every shell of one model, in place. lift: the shift the mesh is built with; the exporter's diagonals in a polygon with a corner on a side
    depend on the rounding, so they are asked for where the mesh will be."""
    size = longest_side(shells)
    for sh in shells:
        _tidy_shell(sh, size, lift)


def _loop_triangles(verts, faces, lift):
    """(face, corners) of each triangle the exporter would write."""
    me = bpy.data.meshes.new("tidy")
    me.from_pydata([v + lift for v in verts], [], faces)
    me.calc_loop_triangles()
    out = [(t.polygon_index, list(t.vertices)) for t in me.loop_triangles]
    bpy.data.meshes.remove(me)
    return out


def _tidy_shell(sh, size, lift):
    made = _loop_triangles(sh.verts, sh.faces, lift)
    if all(height(*(sh.verts[i] for i in t)) >= THIN * size for _, t in made):
        return
    mesh = _Mesh(sh.verts, made, size)
    mesh.mend()
    sh.verts, sh.faces, sh.colours = _rebuilt(mesh, sh.faces, sh.colours, lift)


def _whole_faces(mesh, faces, lift):
    """Face index -> corners of the faces that can stay one polygon."""
    whole = {}
    for f in sorted({row[1] for row in mesh.tris} - mesh.turned):
        corners = list(dict.fromkeys(mesh.now(i) for i in faces[f]))
        if len(corners) >= 3:
            whole[f] = corners
    names = list(whole)
    for f, t in _loop_triangles(mesh.verts, list(whole.values()), lift):
        if mesh.low(t) < mesh.thin:
            whole.pop(names[f], None)
    return whole


def _rebuilt(mesh, faces, colours, lift):
    """(verts, faces, colours) of a mended shell. A face stays one polygon, and so keeps its one normal, unless an edge of it was turned or it would still
    export a low triangle; then it becomes its mended triangles."""
    whole = _whole_faces(mesh, faces, lift)
    out = [(corners, colours[f]) for f, corners in whole.items()]
    out += [(t, colours[f]) for t, f in mesh.tris if f not in whole]
    used = sorted({i for t, _ in out for i in t})
    index = {old: new for new, old in enumerate(used)}
    return [mesh.verts[i] for i in used], [[index[i] for i in t] for t, _ in out], [c for _, c in out]


class _Mesh:
    """A closed triangle mesh being mended: verts, [corners, face it came from] rows, the corners closed up and the faces an edge of which was turned."""

    def __init__(self, verts, tris, size):
        self.verts = list(verts)
        self.tris = [[list(t), f] for f, t in tris]
        self.closed, self.turned = {}, set()
        self.thin, self.short = THIN * size, SHORT * size

    def low(self, corners):
        return height(*(self.verts[i] for i in corners))

    def key(self, row):
        """Worst first; a triangle and its mirror image have the same key."""
        pts = [self.verts[i] for i in row[0]]
        return (round(self.low(row[0]), 6), sorted((round(abs(p.x), 4), round(p.y, 4), round(p.z, 4)) for p in pts))

    def mend(self):
        for _ in range(len(self.tris)):
            bad = sorted((row for row in self.tris if self.low(row[0]) < self.thin), key=self.key)
            if not any(self.close_edge(row) or self.raise_corner(row) or self.turn_edge(row) for row in bad):
                return

    def close_edge(self, row):
        """Close up the shortest edge of a needle, if that keeps the surface closed and turns no face over."""
        a, b = min(_edges(row[0]), key=self.length)
        if self.length((a, b)) > self.short:
            return False
        around = [r for r in self.tris if a in r[0] or b in r[0]]
        gone = [r for r in around if a in r[0] and b in r[0]]
        if self.would_pinch(around, a, b, len(gone)):
            return False
        target = self.meeting(a, b)
        kept = [r for r in around if r not in gone]
        if any(self.turned_over(r[0], (a, b), target) for r in kept):
            return False
        for r in kept:
            r[0] = [a if i == b else i for i in r[0]]
        self.verts[a] = target
        self.closed[b] = a
        self.tris = [r for r in self.tris if r not in gone]
        return True

    def length(self, edge):
        return dist(self.verts[edge[0]], self.verts[edge[1]])

    def would_pinch(self, around, a, b, shared):
        """Whether the ends of an edge have more neighbours in common than the triangles on it account for."""
        near = [{i for r in around if end in r[0] for i in r[0]} - {a, b} for end in (a, b)]
        return len(near[0] & near[1]) != shared

    def now(self, corner):
        """The corner that stands for this one since edges were closed up."""
        while corner in self.closed:
            corner = self.closed[corner]
        return corner

    def meeting(self, a, b):
        """Where the ends of an edge meet: half way, or on the midline if just one of them is on it."""
        p, q = self.verts[a], self.verts[b]
        on_p, on_q = abs(p.x) < ON_MIDLINE, abs(q.x) < ON_MIDLINE
        if on_p == on_q:
            return (p + q) / 2
        return p.copy() if on_p else q.copy()

    def turned_over(self, corners, ends, target):
        before = [self.verts[i] for i in corners]
        after = [target if i in ends else self.verts[i] for i in corners]
        return self.low(corners) >= self.thin and _normal(before).dot(_normal(after)) <= 0

    def turn_edge(self, row):
        """Turn a cap's longest side to the other diagonal of the two triangles on it."""
        a, b = max(_edges(row[0]), key=self.length)
        c = next(i for i in row[0] if i not in (a, b))
        other = next(r for r in self.tris if (b, a) in _edges(r[0]))
        d = next(i for i in other[0] if i not in (a, b))
        if c == d or any(c in r[0] and d in r[0] for r in self.tris):
            return False
        new = [[a, d, c], [d, b, c]]
        if not self.better(new, row[0], other[0]):
            return False
        self.turned.update((row[1], other[1]))
        row[0], row[1] = new[0], other[1]
        other[0] = new[1]
        return True

    def better(self, new, old, neighbour):
        """Whether the two new triangles are both higher than the cap they replace and face the way its neighbour did."""
        facing = _normal([self.verts[i] for i in neighbour])
        return min(map(self.low, new)) > self.low(old) and all(_normal([self.verts[i] for i in t]).dot(facing) > 0 for t in new)

    def raise_corner(self, row):
        """Push a cap's corner just far enough off its longest side (at most THIN), if no other triangle gets low by it."""
        a, b = max(_edges(row[0]), key=self.length)
        c = next(i for i in row[0] if i not in (a, b))
        along = (self.verts[b] - self.verts[a]).normalized()
        off = self.verts[c] - self.verts[a]
        off -= along * off.dot(along)
        if off.length < ON_MIDLINE:
            return False
        was = self.verts[c]
        others = [r[0] for r in self.tris if c in r[0] and r is not row and self.low(r[0]) >= self.thin]
        self.verts[c] = was + off.normalized() * (1.02 * self.thin - off.length)
        if self.low(row[0]) >= self.thin and all(self.low(t) >= self.thin for t in others):
            return True
        self.verts[c] = was
        return False


def _edges(corners):
    return list(zip(corners, corners[1:] + corners[:1]))


def _normal(pts):
    return (pts[1] - pts[0]).cross(pts[2] - pts[0])
