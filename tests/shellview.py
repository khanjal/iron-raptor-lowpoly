"""Looking at a building that is a shell: what a viewer that draws only the front of a face would see, without Blender or a browser.

`holes` looks at the whole model from one side and says how much of it shows the back of a face: a hole, or a part with its back left off.
`hidden` says which window panes have something solid close in front of them. Triangles are ((x, y, z), ...) in glTF's axes (y up).
"""
from math import cos, floor, hypot, sin

LINE = 1e-9
REACH = 0.7                                     # m in front of a pane in which something solid hides it: nearer than an awning or a balcony's front
SHARES = (0.07, 0.22, 0.44, 0.69, 0.91)         # where across a pane it is looked at: unevenly, so as not to fall in step with its bars


def minus(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def basis(turn, tilt):
    """Right, up and towards the eye, for an eye `turn` round from the front and `tilt` above the level (radians)."""
    towards = (sin(turn) * cos(tilt), sin(tilt), cos(turn) * cos(tilt))
    right = (cos(turn), 0.0, -sin(turn))
    return right, cross(towards, right), towards


def spots(flat, step):
    """The sample points (i, j) inside a flat triangle, with its depth at each: (i, j, depth)."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = flat
    size = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if abs(size) < LINE:
        return
    for i in range(floor(min(ax, bx, cx) / step), floor(max(ax, bx, cx) / step) + 2):
        for j in range(floor(min(ay, by, cy) / step), floor(max(ay, by, cy) / step) + 2):
            x, y = (i + 0.317) * step, (j + 0.283) * step
            v = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / size
            w = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / size
            if v >= 0 and w >= 0 and v + w <= 1:
                yield i, j, az + v * (bz - az) + w * (cz - az)


def holes(tris, turn, tilt, step):
    """(share of the picture that is the back of a face, one such place), seen from far off with a sample every `step` metres."""
    right, up, towards = basis(turn, tilt)
    nearest = {}
    for tri in tris:
        flat = [(dot(p, right), dot(p, up), dot(p, towards)) for p in tri]
        front = (flat[1][0] - flat[0][0]) * (flat[2][1] - flat[0][1]) - (flat[1][1] - flat[0][1]) * (flat[2][0] - flat[0][0]) > 0
        for i, j, depth in spots(flat, step):
            if (i, j) not in nearest or nearest[i, j][0] < depth - 1e-5 or (front and abs(nearest[i, j][0] - depth) <= 1e-5):
                nearest[i, j] = depth, front, tri
    backs = [seen for seen in nearest.values() if not seen[1]]
    return len(backs) / max(1, len(nearest)), backs[0][2] if backs else None


def struck(start, way, tri):
    """How far along `way` a ray meets a triangle, or None."""
    a, b, c = tri
    u, v = minus(b, a), minus(c, a)
    p = cross(way, v)
    size = dot(u, p)
    if abs(size) < LINE:
        return None
    s = minus(start, a)
    m = dot(s, p) / size
    q = cross(s, u)
    n = dot(way, q) / size
    return dot(v, q) / size if m >= 0 and n >= 0 and m + n <= 1 else None


def hidden(panes, solid):
    """The panes of which half or more lies behind something in `solid`, as (share hidden, a corner)."""
    boxes = [([min(p[k] for p in tri) for k in range(3)], [max(p[k] for p in tri) for k in range(3)], tri) for tri in solid]
    out = []
    for one, two in panes:
        n = cross(minus(one[1], one[0]), minus(one[2], one[0]))
        way = tuple(c / hypot(*n) for c in n)
        ends = [*one, *two]
        ends += [tuple(c + REACH * w for c, w in zip(p, way)) for p in ends]
        low, high = [min(p[k] for p in ends) for k in range(3)], [max(p[k] for p in ends) for k in range(3)]
        near = [tri for lo, hi, tri in boxes if all(lo[k] <= high[k] and hi[k] >= low[k] for k in range(3))]
        corner = one[0]
        far = max((p for p in (*one, *two)), key=lambda p, c=corner: hypot(*minus(p, c)))
        side = next(p for p in one if p not in (corner, far))
        across, along = minus(side, corner), minus(far, side)
        points = [tuple(corner[k] + across[k] * s + along[k] * t for k in range(3)) for s in SHARES for t in SHARES]
        blocked = sum(any(0.001 < (struck(p, way, tri) or 0.0) < REACH for tri in near) for p in points)
        if blocked * 2 >= len(points):
            out.append((blocked / len(points), corner))
    return out
