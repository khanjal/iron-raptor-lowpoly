"""Shapes shared by the camping models (camp_shelter.py, camp_sleep.py): cloth, poles, guy lines, pegs and mesh.

`Cloth` is a sheet of faces that share their points; `commit` gives it thickness, so it is one closed solid with no daylight at
its seams. A `panel` is a grid of points that sags between its straight edges. Poles, cords and pegs are closed rods; nothing
goes below the floor.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
import bmesh
from mathutils import Vector

CORD = "paint_white"
PEG = "metal_galv"
FLOOR = "office_dark"
MESH = "clear_brown"       # the darkest see-through swatch: it reads as insect mesh
THICK = 0.008           # m: tent cloth
UP = Vector((0, 0, 1))


class Cloth:
    """Faces of one sheet. Points within 0.1 mm of one another are one point, so neighbouring panels join."""

    def __init__(self):
        self.verts = []
        self.faces = []                     # (indices, colour)
        self._index = {}

    def vert(self, point):
        key = tuple(round(c, 4) for c in point)
        if key not in self._index:
            self._index[key] = len(self.verts)
            self.verts.append(Vector(point))
        return self._index[key]

    def face(self, points, colour):
        corners = []
        for point in points:
            i = self.vert(point)
            if i not in corners:
                corners.append(i)
        if len(corners) > 2:
            self.faces.append((corners, colour))

    def grid(self, rows, colour, skip=()):
        """Quads between rows of points; `colour` is a name or a function of (row, column); `skip` holds (row, column) cells left out."""
        for i, (low, high) in enumerate(zip(rows, rows[1:])):
            for j in range(len(low) - 1):
                if (i, j) not in skip:
                    paint = colour(i, j) if callable(colour) else colour
                    self.face((low[j], low[j + 1], high[j + 1], high[j]), paint)

    def commit(self, p, thick=THICK, inside=None, up=False):
        """Add the sheet, `thick` deep, to the prop. The given faces are the outside: they look away from the point `inside`, or
        upwards with `up`; the inner surface lies `thick` behind them."""
        bm = bmesh.new()
        verts = [bm.verts.new(v) for v in self.verts]
        made = [(bm.faces.new([verts[i] for i in corners]), colour) for corners, colour in self.faces]
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.normal_update()
        score = 0.0
        for face, _ in made:
            out = UP if up else face.calc_center_median() - Vector(inside)
            score += face.normal.dot(out) * face.calc_area()
        if score < 0:
            for face, _ in made:
                face.normal_flip()
        bm.normal_update()
        made = _flat_faces(bm, made)
        _solid(p, bm, made, thick)
        bm.free()


def _flat_faces(bm, made):
    """Cut every bent face into triangles, so the two sides of the sheet fold along the same lines and cannot cross; a flat face of
    more than four corners too, or points in a line along its edge end up in hair-thin triangles."""
    out = []
    for face, colour in made:
        origin, normal = face.verts[0].co.copy(), face.normal.copy()
        flat = all(abs((v.co - origin).dot(normal)) < 1e-4 for v in face.verts)
        if flat and len(face.verts) <= 4:
            out.append((face, colour))
        else:
            out.extend((part, colour) for part in bmesh.ops.triangulate(bm, faces=[face], ngon_method="BEAUTY")["faces"])
    bm.normal_update()
    return out


def _behind(vert, thick):
    """The inner point under `vert`: back along the mean normal, far enough to be `thick` behind every face there."""
    normals = [f.normal for f in vert.link_faces]
    mean = sum(normals, Vector())
    if mean.length < 1e-6:
        mean = normals[0].copy()
    mean.normalize()
    reach = thick / max(min(mean.dot(n) for n in normals), 0.4)
    point = vert.co - mean * reach
    if vert.co.z >= 0:
        point.z = max(point.z, 0.0)
    return point


class _Writer:
    """Faces written into the prop's bmesh of their colour, the colours sharing edge positions exactly."""

    def __init__(self, p):
        self.p = p
        self.shared = {}

    def face(self, keyed, colour):
        target = self.p._bm(colour)
        shared = self.shared.setdefault(colour, {})
        for key, co in keyed:
            if key not in shared:
                shared[key] = target.verts.new(co)
        target.faces.new([shared[key] for key, _ in keyed])


def _solid(p, bm, made, thick):
    """The sheet's outer faces, their copies behind them and the walls round every open edge."""
    bm.verts.index_update()
    inner = {v.index: _behind(v, thick) for v in bm.verts}
    writer = _Writer(p)
    for face, colour in made:
        writer.face([((0, v.index), v.co.copy()) for v in face.verts], colour)
        writer.face([((1, v.index), inner[v.index]) for v in list(face.verts)[::-1]], colour)
        for corner in face.loops:
            if len(corner.edge.link_faces) == 1:
                a, b = corner.vert, corner.link_loop_next.vert
                writer.face([((0, b.index), b.co.copy()), ((0, a.index), a.co.copy()),
                             ((1, a.index), inner[a.index]), ((1, b.index), inner[b.index])], colour)


def panel(corners, nu, nv, sag=0.0, way=(0, 0, -1)):
    """Rows of points over the four corners (low left, low right, high right, high left): `nv` rows of `nu` cells. Inner points
    move `sag` along `way`; the edges, which are seams, stay straight."""
    a, b, c, d = (Vector(v) for v in corners)
    def point(left, right, u, v):
        return left.lerp(right, u) + Vector(way) * (sag * sin(pi * u) * sin(pi * v))
    ends = [(i / max(1, nv), a.lerp(d, i / max(1, nv)), b.lerp(c, i / max(1, nv))) for i in range(nv + 1)]
    return [[point(left, right, j / max(1, nu), v) for j in range(nu + 1)] for v, left, right in ends]


def tube(p, colour, points, radius, n=5):
    """A closed rod along a path; where the path is on or above the floor, nothing of the rod goes below it."""
    pts = [Vector(q) for q in points]
    rings, side = [], None
    for i, here in enumerate(pts):
        way = lib._heading(pts, i, False)
        if side is None:
            ref = UP if abs(way.z) < 0.9 else Vector((1, 0, 0))
            side = way.cross(ref)
        side = (side - way * side.dot(way)).normalized()
        over = way.cross(side)
        ring = [here + (side * cos(2 * pi * k / max(1, n)) + over * sin(2 * pi * k / max(1, n))) * radius for k in range(n)]
        if here.z >= 0:
            for point in ring:
                point.z = max(point.z, 0.0)
        rings.append(ring)
    lib.skin(p, colour, rings)


def hoop(p, colour, centre, radius, thick, normal, n=8):
    """A ring of rod (a metal ring, a stove collar) whose hole looks along `normal`."""
    normal = Vector(normal).normalized()
    ref = UP if abs(normal.z) < 0.9 else Vector((1, 0, 0))
    side = normal.cross(ref).normalized()
    over = normal.cross(side)
    def ring(a):
        out = side * cos(a) + over * sin(a)
        here = Vector(centre) + out * radius
        return [here + out * thick, here + normal * thick, here - out * thick, here - normal * thick]
    lib.skin(p, colour, [ring(2 * pi * k / max(1, n)) for k in range(n)], cap=False, wrap=True)


def peg(p, at, lean):
    """A tent peg with its point at `at` on the floor and its head toward `lean` (x, y), 9 cm up."""
    way = Vector((lean[0], lean[1], 0)).normalized() * 0.035
    foot = Vector((at[0], at[1], 0))
    tube(p, PEG, [foot, foot + way + UP * 0.09], 0.009, n=4)
    return foot + way * 0.8 + UP * 0.072


def guy(p, start, ground, radius=0.004):
    """A cord from a point on the cloth or a pole to a peg in the ground, the peg's head leaning away from the tent."""
    head = peg(p, ground, (ground[0] - start[0], ground[1] - start[1]))
    tube(p, CORD, [start, head], radius, n=3)


def floor(p, outline, top=0.012, colour=FLOOR):
    """The floor sheet: an outline [(x, y)] as a thin slab on the ground, its edges inside the walls."""
    lib.prism(p, colour, outline, 0.0, top)


def mesh_window(p, centre, size, facing, seam=None):
    """Insect mesh across a hole in a wall: one thin see-through panel in the middle of the cloth, its edges hidden in it.
    `facing` is "x" or "y", the axis the window looks along; `size` is (width, height); `seam` colours one upright seam."""
    width, height = size
    half, over = width / 2 + 0.012, height / 2 + 0.012
    stations = (-half, -0.011, 0.011, half) if seam else (-half, half)
    place = lib.AXES[facing]
    cx, cy, cz = centre
    middle = (cx, cy) if facing == "x" else (cy, cx)
    rings = [[Vector(place(middle[0] + d, middle[1] + at, cz + up)) for d, up in ((-0.0025, -over), (0.0025, -over),
                                                                                 (0.0025, over), (-0.0025, over))]
             for at in stations]
    nat.Shell().loft(rings, [MESH, seam, MESH] if seam else MESH, caps=(MESH, MESH)).commit(p)
