"""Faces that would flicker: two triangles of different colours lying on one another in the same plane, facing the same way, where the
overlap can be seen. Same-colour overlaps look the same whichever wins, so they are fine.

Triangles are (swatch, ((x, y, z), ...)) in glTF's axes (y up), as tests.test_flush_marks.triangles reads them. Pairs are found by sweeping
over the triangles' bounding boxes, so no pair can fall between two buckets.
"""
from math import sqrt

from tests.test_vehicle_seams import cross, dot, hit, minus

APART = 4e-4                                        # m between two planes that the depth buffer cannot tell apart
PARALLEL = 0.9995                                   # cosine of the widest angle between their normals
AREA = 1e-4                                         # m2 of overlap that shows
LOOKS = ((0.0, 0.0), (0.5, 0.2), (-0.5, -0.2), (0.2, -0.6), (-0.2, 0.6))     # tilts of the directions a face may be seen from
BELOW = -0.35                                       # directions steeper than this downwards are not looked from: the underside


class Face:
    """One triangle with its plane and bounding box."""

    def __init__(self, swatch, tri, normal):
        self.swatch, self.tri, self.normal = swatch, tri, normal
        self.low = [min(p[i] for p in tri) for i in range(3)]
        self.high = [max(p[i] for p in tri) for i in range(3)]


def faces(tris):
    out = []
    for swatch, tri in tris:
        n = cross(minus(tri[1], tri[0]), minus(tri[2], tri[0]))
        size = sqrt(dot(n, n))
        if size > 1e-8:
            out.append(Face(swatch, tri, (n[0] / size, n[1] / size, n[2] / size)))
    return out


def pairs(found):
    """The pairs of differently coloured, near-parallel faces whose boxes touch."""
    active = []
    for face in sorted(found, key=lambda f: f.low[2]):
        active = [other for other in active if other.high[2] >= face.low[2] - APART]
        for other in active:
            if (other.swatch != face.swatch
                    and all(other.low[i] <= face.high[i] + APART and face.low[i] <= other.high[i] + APART for i in (0, 1))
                    and dot(other.normal, face.normal) >= PARALLEL):
                yield other, face
        active.append(face)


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
    found = faces(tris)
    out = []
    for a, b in pairs(found):
        shared = overlap(a, b)
        if shared and seen(found, shared[1], a.normal):
            out.append((round(shared[0], 5), a.swatch, b.swatch, tuple(round(v, 2) for v in shared[1])))
    return out
