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
    bent = max(abs((q - pts[0]).dot(n)) for q in pts) > NEAR / 10    # points put back on it must lie on it, or cracks open
    drawn = _drawn(touching, flat, (origin, u, v, n))
    if not drawn:
        return [(colour, pts)]
    lift = _lifter(pts, flat, (origin, u, v, n), bent)
    if all(_within(shape, flat) for _, shape in drawn) and not _overlapping(drawn):
        return _holed(colour, pts, flat, drawn, lift)
    if bent:                                                     # crossed and not flat: mark its triangles one by one
        return [piece for tri in _fan(pts) for piece in _marked(colour, tri, marks)]
    return _sliced(colour, pts, flat, drawn, lift)


def _drawn(touching, flat, frame):
    """(colour, outline) of each mark that lands on the face, in the face's own two axes."""
    origin, u, v, n = frame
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
    return drawn


def _on_outline(p2, pts, flat):
    """The point of the face's outline that p2 lies on, or None. Taken along the 3D edge itself, so that the face on the other side gets the same
    edge: a point put back from the flat drawing of a face that is not quite flat would leave a hairline crack."""
    for i, a in enumerate(flat):
        j = (i + 1) % len(flat)
        dx, dy = flat[j][0] - a[0], flat[j][1] - a[1]
        t = max(0.0, min(1.0, ((p2[0] - a[0]) * dx + (p2[1] - a[1]) * dy) / (dx * dx + dy * dy or 1.0)))
        if (p2[0] - a[0] - t * dx) ** 2 + (p2[1] - a[1] - t * dy) ** 2 < (2 * NEAR) ** 2:
            return pts[i].lerp(pts[j], t)
    return None


def _lifter(pts, flat, frame, bent):
    """p2 -> the point of the face (of the fan of triangles it is drawn as) under it."""
    origin, u, v, n = frame

    def lift(p2):
        edge = _on_outline(p2, pts, flat)
        if edge is not None:
            return edge
        q = origin + u * p2[0] + v * p2[1]
        for tri in _fan(pts) if bent else ():
            hit = intersect_ray_tri(*tri, n, q - n * 100.0, True)
            if hit is not None:
                return hit
        return q

    return lift


def _fan(pts):
    """The triangles of a face, across its shorter diagonal if it has four sides."""
    a = 0 if len(pts) != 4 or (pts[0] - pts[2]).length <= (pts[1] - pts[3]).length else 1
    turned = pts[a:] + pts[:a]
    return [[turned[0], turned[i], turned[i + 1]] for i in range(1, len(turned) - 1)]


def _sliced(colour, pts, flat, drawn, lift):
    """The face cut along the edges of its (convex) marks."""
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
    points, loops = _welded(faces)
    out = []
    for colour, loop in loops:
        full = [i for a, b in zip(loop, loop[1:] + loop[:1]) for i in [a, *_between(points, a, b)]]
        if len(full) == len(loop) <= 4:               # a longer face, a cap say, may have corners in a line
            out.append((colour, [points[i] for i in loop]))
        else:
            out.extend((colour, [points[i] for i in tri]) for tri in _ears(points, full))
    return out


def _welded(faces):
    """(points, [(colour, [point number])]): points within a hair are one, and faces left flat are dropped."""
    points, loops = [], []

    def index(q):
        for i, p in enumerate(points):
            if abs(p.x - q.x) < 2 * NEAR and abs(p.y - q.y) < 2 * NEAR and abs(p.z - q.z) < 2 * NEAR:
                return i
        points.append(q)
        return len(points) - 1

    for colour, pts in faces:
        loop = list(dict.fromkeys(index(q) for q in pts))
        if len(loop) > 2 and not _sliver(points, loop):
            loops.append((colour, loop))
    return points, loops


def _sliver(points, loop):
    """Whether all the corners lie on one line."""
    corners = [points[i] for i in loop]
    a, b = max(((p, q) for p in corners for q in corners), key=lambda pair: (pair[0] - pair[1]).length_squared)
    return all((q - a).cross(b - a).length <= 2 * NEAR * (b - a).length for q in corners)


def _between(points, a, b):
    start, d = points[a], points[b] - points[a]
    found = []
    for i, q in enumerate(points):
        t = (q - start).dot(d) / d.length_squared
        if i not in (a, b) and 0.0 < t < 1.0 and (q - start - d * t).length < 2 * NEAR:
            found.append((t, i))
    return [i for _, i in sorted(found)]


def _inside_ear(q, a, b, c, n):
    return all((y - x).cross(q - x).dot(n) > 1e-9 for x, y in ((a, b), (b, c), (c, a)))


def _fatness(points, loop, k, n):
    """How good an ear the corner k is: 0 if it is flat or another point lies on the side it would leave."""
    a, b, c = (points[loop[(k + d) % len(loop)]] for d in (-1, 0, 1))
    area = (b - a).cross(c - a).dot(n)
    side = c - a
    if area <= 1e-9 or _sliver(points, loop[:k] + loop[k + 1:]) or any((q - a).cross(side).length < NEAR * side.length and 0 < (q - a).dot(side) < side.length_squared
                           for q in (points[i] for i in loop)) or any(_inside_ear(points[i], a, b, c, n) for i in loop):
        return 0.0
    return area / max((b - a).length_squared, (c - b).length_squared, side.length_squared)


def _ears(points, loop):
    """Triangles of a face, hollow corners and all, with points along its edges, none of them flat: cut the fattest ear off, over and over."""
    loop = list(loop)
    n = _normal([points[i] for i in loop])
    out = []
    while len(loop) > 3:
        k = max(range(len(loop)), key=lambda i: _fatness(points, loop, i, n))
        out.append([loop[k - 1], loop[k], loop[(k + 1) % len(loop)]])
        del loop[k]
    return out + [loop]
