"""Shapes shared by the nature and terrain models (nature_rocks.py, and the wood and plant scripts after it).

A `Shell` is one closed solid with a colour on every face: its normals are made to point outward over the whole solid and each face is
then written into the prop's bmesh of its colour, so two colours share their edge positions exactly and a marking is in the surface.

Stones are convex: they are handled as lists of points (clip, weld, hull), and only the final hull becomes faces. Cave and ice pieces
are lofts of uneven rings. `fit` stretches the points of a whole model to the size in its brief.
"""

import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
# fresh_lib imports bpy before mathutils, and reloads common and props_lib
import fresh_lib  # noqa: F401
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

TOP_NZ = 0.6                                                     # a face that looks up more than this takes the top colour
SLIVER = 0.04                                                    # edges shorter than this share of the size are dissolved


def _pick(colour, segment, k):
    """The colour of face k of a loft segment: one name, one name per segment, or a function of (segment, k)."""
    if callable(colour):
        return colour(segment, k)
    if isinstance(colour, (list, tuple)):
        return colour[segment % len(colour)]
    return colour


class Shell:
    """The vertices and coloured faces of one closed solid."""

    def __init__(self):
        self.verts = []
        self.faces = []                                          # [vertex indices, colour]

    def vert(self, point):
        self.verts.append(Vector(point))
        return len(self.verts) - 1

    def face(self, indices, colour):
        self.faces.append([list(indices), colour])
        return len(self.faces) - 1

    def loft(self, rings, colour, caps=None):
        """Join rings of equal length and close both ends. `caps` is the (first, last) end colour."""
        rows = [[self.vert(pt) for pt in ring] for ring in rings]
        n = len(rows[0])
        for segment, (a, b) in enumerate(zip(rows, rows[1:])):
            for k in range(n):
                self.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), _pick(colour, segment, k))
        first, last = caps or (_pick(colour, 0, 0), _pick(colour, len(rows) - 2, 0))
        self.face(rows[0], first)
        self.face(rows[-1][::-1], last)
        return self

    def split_face(self, index, share, colour):
        """Colour an inner polygon of face `index` (planar), `share` of its size, in the same plane: a ring of the old colour is left."""
        loop, outer = self.faces[index]
        middle = sum((self.verts[i] for i in loop), Vector()) / len(loop)
        inner = [self.vert(middle.lerp(self.verts[i], share)) for i in loop]
        n = len(loop)
        for k in range(n):
            self.face((loop[k], loop[(k + 1) % n], inner[(k + 1) % n], inner[k]), outer)
        self.faces[index] = [inner, colour]

    def commit(self, p, top=None, up=TOP_NZ):
        """Make the normals point outward and add the faces to the prop. A face whose normal rises by more than `up` takes `top`, if given."""
        bm = bmesh.new()
        verts = [bm.verts.new(v) for v in self.verts]
        made = [(bm.faces.new([verts[i] for i in loop]), colour) for loop, colour in self.faces]
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.normal_update()
        by_colour = {}
        for face, colour in made:
            if top and face.normal.z > up:
                colour = top
            target = p._bm(colour)
            shared = by_colour.setdefault(colour, {})
            loop = []
            for vert in face.verts:
                if vert not in shared:
                    shared[vert] = target.verts.new(vert.co)
                loop.append(shared[vert])
            target.faces.new(loop)
        bm.free()


# ---- convex solids as point lists --------------------------------------------------------------------------------------------------

def _hull_bm(points):
    bm = bmesh.new()
    verts = [bm.verts.new(pt) for pt in points]
    out = bmesh.ops.convex_hull(bm, input=verts, use_existing_faces=False)
    loose = {v for v in out["geom_interior"] + out["geom_unused"] if isinstance(v, bmesh.types.BMVert) and v.is_valid}
    bmesh.ops.delete(bm, geom=[v for v in loose if not v.link_faces], context="VERTS")
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    return bm


def clip(points, origin, normal):
    """The convex solid of `points` with everything beyond the plane (on the side `normal` points to) cut away."""
    bm = _hull_bm(points)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=Vector(origin), plane_no=Vector(normal).normalized(), clear_outer=True)
    out = [v.co.copy() for v in bm.verts]
    bm.free()
    return out


def foot(points, z=0.0):
    """Cut the foot flat."""
    return clip(points, (0, 0, z), (0, 0, -1))


def weld(points, dist):
    """Merge points closer than `dist` into their average; a point on the floor stays on the floor."""
    groups = []
    for pt in points:
        near = next((g for g in groups if (g[0] - pt).length < dist), None)
        if near is None:
            groups.append([pt])
        else:
            near.append(pt)
    out = []
    for group in groups:
        mean = sum(group, Vector()) / len(group)
        if any(abs(pt.z) < 1e-5 for pt in group):
            mean.z = 0.0
        out.append(mean)
    return out


def shell_of(points, colour, flatten=4.0):
    """The hull of `points` as a Shell, faces within `flatten` degrees of each other merged into one plane."""
    bm = _hull_bm(points)
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(flatten), verts=bm.verts[:], edges=bm.edges[:])
    bm.verts.index_update()
    shell = Shell()
    for v in bm.verts:
        shell.vert(v.co)
    for f in bm.faces:
        shell.face([v.index for v in f.verts], colour)
    bm.free()
    return shell


def add_stone(p, points, colour, top=None, flatten=4.0, up=TOP_NZ):
    """One convex stone: slivers welded away, then the hull, coloured by which way its faces look."""
    size = max(max(pt[i] for pt in points) - min(pt[i] for pt in points) for i in range(3))
    shell_of(weld(points, size * SLIVER), colour, flatten).commit(p, top=top, up=up)


def _directions(count, rng, jitter):
    """`count` directions spread evenly over the sphere (a golden spiral), turned and shaken."""
    turn = Matrix.Rotation(rng.uniform(0, 2 * pi), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.6, 0.6), 3, "X")
    out = []
    for k in range(count):
        z = 1 - 2 * (k + 0.5) / count
        a = k * pi * (3 - sqrt(5))
        d = turn @ Vector((cos(a) * sqrt(1 - z * z), sin(a) * sqrt(1 - z * z), z))
        shake = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * jitter
        out.append((d + shake).normalized())
    return out


def rock_points(size, seed, planes, depth=(0.86, 1.0), big=(), sink=0.3):
    """The points of a stone of `size` (w, d, h) standing on z = 0: a box cut by `planes` planes near the unit sphere at distances in
    `depth`, plus the `big` (normal, distance) planes that shape it deliberately. `sink` is the share of the ball below the floor,
    which puts the widest part low."""
    rng = Random(seed)
    points = [Vector((x, y, z)) for x in (-1.15, 1.15) for y in (-1.15, 1.15) for z in (-1.15, 1.15)]
    cuts = [(d, rng.uniform(*depth)) for d in _directions(planes, rng, 0.18)]
    cuts += [(Vector(n).normalized(), dist) for n, dist in big]
    for normal, dist in cuts:
        points = clip(points, normal * dist, normal)
    points = foot([Vector((pt.x, pt.y, pt.z + 1 - 2 * sink)) for pt in points])
    return fit(points, size)


def cut_rock(p, centre, size, seed, planes, colour="rock", top="hair_grey", tilt=None, up=TOP_NZ, **shape):
    """A stone cut from a solid (see rock_points), its foot on the floor at `centre`. `tilt` is (axis, degrees), then re-cut flat."""
    points = rock_points(size, seed, planes, **shape)
    if tilt:
        turn = Matrix.Rotation(radians(tilt[1]), 3, tilt[0])
        points = foot([turn @ pt for pt in points])
    add_stone(p, [pt + Vector(centre) for pt in points], colour, top=top, up=up)


def fit(points, size):
    """Stretch points (in place, and returned) to `size` (w, d, h): centred in x and y, scaled about z = 0, so a model that stands on the
    floor or hangs from a mount there stays on it."""
    lo = [min(pt[i] for pt in points) for i in range(3)]
    hi = [max(pt[i] for pt in points) for i in range(3)]
    scale = [size[i] / (hi[i] - lo[i]) for i in range(3)]
    for pt in points:
        pt.x = (pt.x - (lo[0] + hi[0]) / 2) * scale[0]
        pt.y = (pt.y - (lo[1] + hi[1]) / 2) * scale[1]
        pt.z *= scale[2]
    return points


def overlaps(a, b):
    """Whether the surfaces of two convex point sets cross."""
    trees = []
    for points in (a, b):
        bm = _hull_bm(points)
        trees.append(BVHTree.FromBMesh(bm))
        bm.free()
    return bool(trees[0].overlap(trees[1]))


def beside(anchor, stone, degrees, sink):
    """`stone` moved across the floor from the middle of `anchor` toward `degrees` (0 = +x), stopping `sink` inside it."""
    way = Vector((cos(radians(degrees)), sin(radians(degrees)), 0))
    middle = sum(anchor, Vector()) / len(anchor)
    start = Vector((middle.x, middle.y, 0))
    near, far = 0.0, 4.0
    for _ in range(24):
        mid = (near + far) / 2
        if overlaps(anchor, [pt + start + way * mid for pt in stone]):
            near = mid
        else:
            far = mid
    return [pt + start + way * (near - sink) for pt in stone]


# ---- rings for flagstones, pebbles, cave and ice ---------------------------------------------------------------------------------

def outline(n, rng, rough, squash=1.0):
    """n irregular points round a circle of radius about 1, unevenly spaced."""
    pts = []
    for k in range(n):
        a = 2 * pi * (k + rng.uniform(-0.28, 0.28)) / n
        r = 1 + rng.uniform(-rough, rough)
        pts.append((r * cos(a), r * squash * sin(a)))
    return pts


def ring(shape, z, rx, ry=None, centre=(0.0, 0.0)):
    """An outline scaled to radii (rx, ry) at height z."""
    ry = rx if ry is None else ry
    return [Vector((centre[0] + u * rx, centre[1] + v * ry, z)) for u, v in shape]


def cone_rings(stations, n, seed, rough=0.12, centre=(0.0, 0.0), wobble=0.0, shifts=None):
    """Uneven rings through (z, radius) stations round a vertical axis at `centre`: every vertex a little in or out, the same way up
    the cone, so it has ridges and is not a turned part. `wobble` moves each ring but the first off the axis by up to that much;
    `shifts` gives each ring its own (x, y) offset, to lean or bend it."""
    rng = Random(seed)
    flute = outline(n, rng, rough)
    rings = []
    for i, (z, r) in enumerate(stations):
        dx, dy = shifts[i] if shifts else (0.0, 0.0)
        if wobble and i:
            dx, dy = dx + rng.uniform(-wobble, wobble), dy + rng.uniform(-wobble, wobble)
        shaken = [1 + rng.uniform(-rough, rough) / 2 for _ in flute]
        rings.append(ring([(u * k, v * k) for (u, v), k in zip(flute, shaken)], z, r, centre=(centre[0] + dx, centre[1] + dy)))
    return rings
