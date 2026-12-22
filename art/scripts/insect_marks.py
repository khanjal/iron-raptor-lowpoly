"""Cut markings into a closed surface, so that a spot or a stripe is colour in the surface itself (used by insect_shapes.solid).

A mark is (colour, points, direction, both faces too, reach): its outline is carried along `direction` onto every face that looks that way and is within
reach. A face holding whole marks is re-triangulated round them (the cheap way: draw a spot inside one face where it can be); one a
(convex) mark crosses is cut along its edges. The new points on a shared edge are
given to the face on the other side too, so the surface stays closed, with no T-junctions, and nothing lies on top of anything else.
"""

from mathutils import Vector
from mathutils.geometry import intersect_ray_tri, tessellate_polygon

NEAR = 1e-3                      # mm: points closer than this are one
FACING = 0.12                    # how squarely a face has to look along a mark's direction to take it


def inlay(faces, marks):
    """faces: [(colour, [Vector])] wound outwards; returns the faces with the marks cut in."""
    out = []
    for colour, pts in faces:
        out.extend(_marked(colour, pts, marks))
    return _closed(out)


def _normal(pts):
    n = Vector((0, 0, 0))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += a.cross(b)
    return n.normalized()


def _marked(colour, pts, marks):
    n = _normal(pts)
    touching = [m for m in marks if _takes(pts, n, m)]
    if not touching:
        return [(colour, pts)]
    origin = pts[0]
    edge = pts[1] - pts[0]
    u = (edge - n * edge.dot(n)).normalized()
    v = n.cross(u)
    flat = [((q - origin).dot(u), (q - origin).dot(v)) for q in pts]
    bent = max(abs((q - pts[0]).dot(n)) for q in pts) > 0.01
    drawn = []
    for m in touching:
        shape = []
        for q in m[1]:
            on = q + m[2] * ((origin - q).dot(n) / m[2].dot(n))
            shape.append(((on - origin).dot(u), (on - origin).dot(v)))
        if _area(shape) < 0:
            shape.reverse()
        if _meets(shape, flat):
            drawn.append((m[0], shape))
    if not drawn:
        return [(colour, pts)]

    def lift(p2):
        """The point of the face (of the fan of triangles it is drawn as) under p2."""
        q = origin + u * p2[0] + v * p2[1]
        for i in range(1, len(pts) - 1) if bent else ():
            hit = intersect_ray_tri(pts[0], pts[i], pts[i + 1], n, q - n * 100.0, True)
            if hit is not None:
                return hit
        return q

    if all(_within(shape, flat) for _, shape in drawn) and not _overlapping(drawn):
        return _holed(colour, pts, flat, drawn, lift)
    if bent:                                                     # crossed and not flat: mark its triangles one by one
        a = 0 if len(pts) != 4 or (pts[0] - pts[2]).length <= (pts[1] - pts[3]).length else 1
        turned = pts[a:] + pts[:a]
        parts = [[turned[0], turned[i], turned[i + 1]] for i in range(1, len(turned) - 1)]
        return [piece for tri in parts for piece in _marked(colour, tri, marks)]
    pieces = [(colour, flat)]
    for mark_colour, shape in drawn:
        pieces = [out for piece in pieces for out in _cut(piece, mark_colour, shape)]
    if len(pieces) == 1:
        return [(pieces[0][0], pts)]
    return [(c, [lift(q) for q in piece]) for c, piece in pieces]


def _takes(pts, n, mark):
    """Whether this face looks along the mark's direction, is within its reach and lies under it."""
    _, shape, d, both, reach = mark
    facing = n.dot(d)
    if (abs(facing) if both else facing) < FACING:
        return False
    centre = sum(shape, Vector((0, 0, 0))) / len(shape)
    if abs((pts[0] - centre).dot(n) / facing) > reach:
        return False
    a = d.orthogonal().normalized()
    b = d.cross(a)
    mine = [(q.dot(a), q.dot(b)) for q in pts]
    theirs = [(q.dot(a), q.dot(b)) for q in shape]
    return all(max(p[k] for p in mine) > min(p[k] for p in theirs) + NEAR and min(p[k] for p in mine) < max(p[k] for p in theirs) - NEAR for k in (0, 1))


def _area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def _off(a, b, q):
    """How far q lies to the left of the line a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = (dx * dx + dy * dy) ** 0.5
    return (dx * (q[1] - a[1]) - dy * (q[0] - a[0])) / length if length > NEAR / 10 else 0.0


def _inside(q, poly):
    """Strictly inside: not on an edge."""
    odd = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / (dx * dx + dy * dy or 1.0)))
        if (q[0] - a[0] - t * dx) ** 2 + (q[1] - a[1] - t * dy) ** 2 < (10 * NEAR) ** 2:
            return False
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < a[0] + dx * (q[1] - a[1]) / dy:
            odd = not odd
    return odd


def _cross(a, b, c, d):
    return _off(a, b, c) * _off(a, b, d) < 0 and _off(c, d, a) * _off(c, d, b) < 0


def _within(shape, face):
    if not all(_inside(q, face) for q in shape) or any(_inside(q, shape) for q in face):
        return False
    return not _crossing(shape, face)


def _crossing(one, other):
    return any(_cross(a, b, c, d) for a, b in zip(one, one[1:] + one[:1]) for c, d in zip(other, other[1:] + other[:1]))


def _meets(one, other):
    """Whether two outlines share any area."""
    probes = [[((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(poly, poly[1:] + poly[:1])] + poly for poly in (one, other)]
    probes[0].append((sum(q[0] for q in one) / len(one), sum(q[1] for q in one) / len(one)))
    return any(_inside(q, other) for q in probes[0]) or any(_inside(q, one) for q in probes[1]) or _crossing(one, other)


def _overlapping(drawn):
    return any(_meets(a, b) for i, (_, a) in enumerate(drawn) for _, b in drawn[i + 1:])


def _holed(colour, pts, flat, drawn, lift):
    """The face round its marks, as triangles, and the marks themselves."""
    loops = [[Vector((q[0], q[1], 0)) for q in flat]] + [[Vector((q[0], q[1], 0)) for q in reversed(shape)] for _, shape in drawn]
    every = list(pts) + [lift(q) for _, shape in drawn for q in reversed(shape)]
    flats = list(flat) + [q for _, shape in drawn for q in reversed(shape)]
    out = []
    for tri in tessellate_polygon(loops):
        tri = list(tri)
        if _area([flats[i] for i in tri]) < 0:
            tri.reverse()
        out.append((colour, [every[i] for i in tri]))
    return out + [(c, [lift(q) for q in shape]) for c, shape in drawn]


def _half(poly, a, b, keep):
    """The part of the convex polygon on the left (keep=1) or right (keep=-1) of the line a to b."""
    out = []
    off = [keep * _off(a, b, q) for q in poly]
    off = [0.0 if abs(o) < NEAR else o for o in off]
    for i, q in enumerate(poly):
        j = (i + 1) % len(poly)
        if off[i] >= 0:
            out.append(q)
        if off[i] * off[j] < 0:
            t = off[i] / (off[i] - off[j])
            out.append((q[0] + (poly[j][0] - q[0]) * t, q[1] + (poly[j][1] - q[1]) * t))
    return out if len(out) > 2 and abs(_area(out)) > NEAR * NEAR else []


def _cut(piece, mark_colour, shape):
    colour, inner = piece
    outside = []
    for a, b in zip(shape, shape[1:] + shape[:1]):
        if any(_off(a, b, q) < -NEAR for q in shape):
            raise ValueError("a concave mark has to lie within one face")
        away = _half(inner, a, b, -1)
        inner = _half(inner, a, b, 1)
        if away:
            outside.append((colour, away))
        if not inner:
            return [piece]
    return outside + [(mark_colour, inner)]


def _closed(faces):
    """Weld the points, give every edge the points other faces put on it, and triangulate the faces that got any."""
    points, ids = [], []

    def index(q):
        for i, p in enumerate(points):
            if abs(p.x - q.x) < 2 * NEAR and abs(p.y - q.y) < 2 * NEAR and abs(p.z - q.z) < 2 * NEAR:
                return i
        points.append(q)
        return len(points) - 1

    for colour, pts in faces:
        loop = []
        for q in pts:
            i = index(q)
            if i not in loop:
                loop.append(i)
        if len(loop) > 2:
            ids.append((colour, loop))
    out = []
    for colour, loop in ids:
        full = []
        for a, b in zip(loop, loop[1:] + loop[:1]):
            full.append(a)
            full.extend(_between(points, a, b))
        if len(full) == len(loop):
            out.append((colour, [points[i] for i in loop]))
        else:
            out.extend((colour, [points[i] for i in tri]) for tri in _ears(points, full))
    return out


def _between(points, a, b):
    start, d = points[a], points[b] - points[a]
    found = []
    for i, q in enumerate(points):
        t = (q - start).dot(d) / d.length_squared
        if i not in (a, b) and 0.0 < t < 1.0 and (q - start - d * t).length < 2 * NEAR:
            found.append((t, i))
    return [i for _, i in sorted(found)]


def _ears(points, loop):
    """Triangles of a convex face with points along its edges, none of them flat: cut the fattest ear off, over and over."""
    loop = list(loop)
    n = _normal([points[i] for i in loop])

    def fatness(k):
        a, b, c = (points[loop[(k + d) % len(loop)]] for d in (-1, 0, 1))
        area = (b - a).cross(c - a).dot(n)
        longest = max((b - a).length_squared, (c - b).length_squared, (a - c).length_squared)
        if area <= 1e-9 or any((q - a).cross(c - a).length < NEAR * (c - a).length and 0 < (q - a).dot(c - a) < (c - a).length_squared
                               for q in (points[i] for i in loop)):
            return 0.0
        return area / longest

    out = []
    while len(loop) > 3:
        k = max(range(len(loop)), key=fatness)
        out.append([loop[k - 1], loop[k], loop[(k + 1) % len(loop)]])
        del loop[k]
    return out + [loop]
