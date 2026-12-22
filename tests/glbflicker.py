"""Faces that would flicker: two triangles of different colours lying on one another in the same plane, facing the same way, where the
overlap can be seen. Same-colour overlaps look the same whichever wins, so they are fine.

Triangles are (swatch, ((x, y, z), ...)) in glTF's axes (y up), as tests.test_flush_marks.triangles reads them. Pairs are found by sweeping
over the triangles' bounding boxes, so no pair can fall between two buckets.
"""
from math import floor, sqrt

from tests.test_vehicle_seams import cross, dot, hit, minus

APART = 4e-4                                        # m between two planes that the depth buffer cannot tell apart
PARALLEL = 0.9995                                   # cosine of the widest angle between their normals
AREA = 1e-4                                         # m2 of overlap that shows
LOOKS = ((0.0, 0.0), (0.5, 0.2), (-0.5, -0.2), (0.2, -0.6), (-0.2, 0.6))     # tilts of the directions a face may be seen from
BELOW = -0.35                                       # directions steeper than this downwards are not looked from: the underside
SPAN = 128                                          # more cells than a normal's part can take, to number a cell with one integer
AROUND = tuple((i * SPAN + j) * SPAN + k for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1))     # to each neighbouring cell


class Face:
    """One triangle with its plane and bounding box."""

    def __init__(self, swatch, tri, normal):
        self.swatch, self.tri, self.normal = swatch, tri, normal
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = tri
        self.low = (min(x0, x1, x2), min(y0, y1, y2), min(z0, z1, z2))
        self.high = (max(x0, x1, x2), max(y0, y1, y2), max(z0, z1, z2))


def faces(tris):
    out = []
    for swatch, tri in tris:
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = tri
        ux, uy, uz, vx, vy, vz = x1 - x0, y1 - y0, z1 - z0, x2 - x0, y2 - y0, z2 - z0
        x, y, z = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx           # the cross product, written out for speed
        size = sqrt(x * x + y * y + z * z)
        if size > 1e-8:
            out.append(Face(swatch, tri, (x / size, y / size, z / size)))
    return out


def meet(a, b):
    """Whether two faces are of different colours, near-parallel and, across x and y, have boxes that touch."""
    return (a.swatch != b.swatch
            and a.low[0] <= b.high[0] + APART and b.low[0] <= a.high[0] + APART
            and a.low[1] <= b.high[1] + APART and b.low[1] <= a.high[1] + APART
            and dot(a.normal, b.normal) >= PARALLEL)


def in_reach(order, parallel, axis, slack, either=False):
    """For each face of `order`, sorted by `low[axis]`: its number, the face and the numbers, in order, of the earlier faces that may face
    within `parallel` (a cosine) of its way, or with `either` of the opposite way, and that still reach it along `axis`. The faces in
    reach are kept by the way they face, so that only those in neighbouring cells of that are looked at."""
    cell = 1.01 * sqrt(2 - 2 * parallel)        # normals that near are no farther apart, so in the same or neighbouring cells
    ways = (1, -1) if either else (1,)
    keys = [[(floor(s * x / cell) * SPAN + floor(s * y / cell)) * SPAN + floor(s * z / cell) for s in ways]
            for x, y, z in (face.normal for face in order)]
    cells = {key[0]: [] for key in keys}
    near = {}
    for i, (face, key) in enumerate(zip(order, keys)):
        reach, met = face.low[axis] - slack, []
        for way in key:
            around = near.get(way)
            if around is None:
                around = near[way] = [cells[way + step] for step in AROUND if way + step in cells]
            for bucket in around:
                if bucket:
                    bucket[:] = [j for j in bucket if order[j].high[axis] >= reach]
                    met += bucket
        yield i, face, sorted(set(met)) if either else sorted(met)
        cells[key[0]].append(i)


def pairs(found):
    """The pairs of differently coloured, near-parallel faces whose boxes touch, found by a sweep along z."""
    if len({face.swatch for face in found}) < 2:
        return
    order = sorted(found, key=lambda f: f.low[2])
    for _, face, earlier in in_reach(order, PARALLEL, 2, APART):
        for j in earlier:
            if meet(order[j], face):
                yield order[j], face


def side_of(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def clipped(subject, window):
    """The part of the 2D polygon `subject` inside the triangle `window`."""
    if side_of(window[0], window[1], window[2]) < 0:
        window = window[::-1]
    poly = subject
    for a, b in zip(window, window[1:] + window[:1]):
        kept = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            u, w = side_of(a, b, p), side_of(a, b, q)
            if u >= 0:
                kept.append(p)
            if (u >= 0) != (w >= 0):
                t = u / (u - w)
                kept.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = kept
        if len(poly) < 3:
            return []
    return poly


def overlap(a, b):
    """(area, a point on `a` in the middle of it) where b lies on a, else None."""
    axis = max(range(3), key=lambda k: abs(a.normal[k]))
    keep = [k for k in range(3) if k != axis]
    flat = [[tuple(p[k] for k in keep) for p in face.tri] for face in (a, b)]
    poly = clipped(flat[0], flat[1])
    if not poly:
        return None
    area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2 / abs(a.normal[axis])
    if area <= AREA:
        return None
    middle = [0.0, 0.0, 0.0]
    for i, k in enumerate(keep):
        middle[k] = sum(p[i] for p in poly) / len(poly)
    middle[axis] = a.tri[0][axis] - sum(a.normal[k] * (middle[k] - a.tri[0][k]) for k in keep) / a.normal[axis]
    if abs(dot(b.normal, minus(middle, b.tri[0]))) > APART:
        return None
    return area, tuple(middle)


def seen(found, point, normal):
    """Whether some direction out of the face leaves the model without meeting another face."""
    start = tuple(point[k] + normal[k] * 2e-3 for k in range(3))
    across = (normal[2], normal[0], normal[1])
    for turn, lift in LOOKS:
        way = [normal[k] + turn * across[k] for k in range(3)]
        way[1] += lift
        if way[1] >= BELOW and not any((t := hit(start, way, face.tri)) is not None and t > 1e-5 for face in found):
            return True
    return False


def flicker(tris):
    """[(area in m2, swatch, swatch, point)] of the overlaps that can be seen."""
    if len({swatch for swatch, _ in tris}) < 2:
        return []
    found = faces(tris)
    out = []
    for a, b in pairs(found):
        shared = overlap(a, b)
        if shared and seen(found, shared[1], a.normal):
            out.append((round(shared[0], 5), a.swatch, b.swatch, tuple(round(v, 2) for v in shared[1])))
    return out
