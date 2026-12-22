"""Shapes shared by the alien races (GA_*): faceted solids drawn into a props_lib.Prop."""

from math import cos, pi, sin, tau

from mathutils import Euler, Matrix, Vector


def _frame(axis):
    """Two unit vectors square to `axis`."""
    d = Vector(axis).normalized()
    up = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.95 else Vector((0.0, 1.0, 0.0))
    u = d.cross(up).normalized()
    return u, d.cross(u).normalized()


def ring(centre, axis, rx, ry=None, n=6, spin=0.0):
    """n points round `centre`, square to `axis`."""
    u, v = _frame(axis)
    ry = rx if ry is None else ry
    c = Vector(centre)
    return [c + u * (rx * cos(tau * i / n + spin)) + v * (ry * sin(tau * i / n + spin)) for i in range(n)]


def tube_rings(points, radii, n=6):
    """The rings of a tube through `points`: each carried on from the one before, so the tube never twists."""
    pts = [Vector(q) for q in points]
    rings, u = [], None
    for i, q in enumerate(pts):
        axis = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            u = _frame(axis)[0]
        u = (u - axis * u.dot(axis)).normalized()
        v = axis.cross(u)
        r = radii[i]
        rx, ry = r if isinstance(r, (tuple, list)) else (r, r)
        rings.append([q + u * (rx * cos(tau * j / n)) + v * (ry * sin(tau * j / n)) for j in range(n)])
    return rings


def path(p, colour, points, radii, n=6):
    """A faceted tube through `points`, one radius (or (rx, ry)) per point."""
    p.loft_rings(colour, tube_rings(points, radii, n))


def stack(p, colour, rows, n=6, spin=0.0, wave=0.0):
    """A solid of level rings: rows of (z, cx, cy, rx, ry). `wave` folds every other corner in or out (cloth)."""
    rings = []
    for z, cx, cy, rx, ry in rows:
        out = []
        for i in range(n):
            a = tau * i / n + spin
            k = 1.0 + (wave if i % 2 else -wave)
            out.append(Vector((cx + rx * k * cos(a), cy + ry * k * sin(a), z)))
        rings.append(out)
    p.loft_rings(colour, rings)


def ball(p, colour, centre, r, n=8, rings=4, squash=1.0, deep=1.0):
    """A faceted ball; `squash` scales its height, `deep` its size along Y."""
    cx, cy, cz = centre
    rows = []
    for k in range(rings + 1):
        a = -pi / 2 + pi * k / rings
        rr = max(r * cos(a), r * 0.02)
        rows.append((cz + r * squash * sin(a), cx, cy, rr, rr * deep))
    stack(p, colour, rows, n=n)


def spike(p, colour, base, tip, r, n=4):
    path(p, colour, (base, tip), (r, 0.001), n=n)


def shard(p, colour, centre, length, width, rot=(0, 0, 0), thick=None):
    """A two-ended crystal."""
    m = Euler([a * pi / 180 for a in rot], "XYZ").to_matrix()
    c = Vector(centre)
    t = width * 0.4 if thick is None else thick
    mid = [c + m @ Vector(q) for q in ((width / 2, 0, 0), (0, t / 2, 0), (-width / 2, 0, 0), (0, -t / 2, 0))]
    top, low = c + m @ Vector((0, 0, length / 2)), c + m @ Vector((0, 0, -length / 2))
    for i in range(4):
        a, b = mid[i], mid[(i + 1) % 4]
        for end in (top, low):
            p.poly(colour, (a, b, end), away_from=c)


def torus(p, colour, centre, big, small, rot=(0, 0, 0), n=16, m=4, arc=1.0):
    """A ring (or an arc of one, 0..1) lying in the XY plane before `rot`."""
    mat = Euler([a * pi / 180 for a in rot], "XYZ").to_matrix()
    c = Vector(centre)
    steps = int(n * arc)
    rings = []
    for i in range(steps + 1):
        a = tau * i / n
        out, up = Vector((cos(a), sin(a), 0)), Vector((0, 0, 1))
        rings.append([c + mat @ (out * (big + small * cos(tau * j / m)) + up * (small * sin(tau * j / m))) for j in range(m)])
    p.loft_rings(colour, rings, cap=arc < 1.0)


def slab(p, colour, outline, thick, offset=(0, 0, 0)):
    """A flat plate: `outline` (3D points in order) pushed `thick` (a vector) thick."""
    o = Vector(offset)
    a = [Vector(q) + o for q in outline]
    b = [q + Vector(thick) for q in a]
    p.loft_rings(colour, [a, b])


def turned(point, about, deg):
    """`point` turned about a vertical axis through `about`."""
    m = Matrix.Rotation(deg * pi / 180, 3, "Z")
    return Vector(about) + m @ (Vector(point) - Vector(about))


def skin(p, rows, pick, n=8, spin=0.0, cap=True):
    """A lofted solid coloured face by face: rows of (centre, axis, rx, ry); pick(i, j, direction) names the swatch of the face between
    ring i and i+1 at side j, `direction` being the way it faces from the middle."""
    rings = [ring(c, a, rx, ry, n, spin) for c, a, rx, ry in rows]
    for i in range(len(rings) - 1):
        mid = (Vector(rows[i][0]) + Vector(rows[i + 1][0])) / 2
        for j in range(n):
            quad = (rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j])
            way = (sum(quad, Vector()) / 4 - mid).normalized()
            p.poly(pick(i, j, way), quad, away_from=mid)
    if cap:
        for k, other in ((0, 1), (len(rings) - 1, len(rings) - 2)):
            way = (Vector(rows[k][0]) - Vector(rows[other][0])).normalized()
            p.poly(pick(min(k, len(rings) - 2), 0, way), rings[k], facing=way)


def patch_ball(p, centre, r, pick, n=10, rings=6, squash=1.0, deep=1.0):
    """A ball coloured face by face, so an eye's dark middle is colour in its surface: pick(direction) names the swatch."""
    c = Vector(centre)
    rows = []
    for k in range(rings + 1):
        a = -pi / 2 + pi * k / rings
        rr = max(r * cos(a), r * 0.04)
        rows.append([c + Vector((rr * cos(tau * i / n + pi / n), rr * deep * sin(tau * i / n + pi / n), r * squash * sin(a))) for i in range(n)])
    for k in range(rings):
        for j in range(n):
            quad = (rows[k][j], rows[k][(j + 1) % n], rows[k + 1][(j + 1) % n], rows[k + 1][j])
            way = (sum(quad, Vector()) / 4 - c).normalized()
            p.poly(pick(way), quad, away_from=c)
    for row in (rows[0], rows[-1]):
        way = (sum(row, Vector()) / n - c).normalized()
        p.poly(pick(way), row, facing=way)


def eye(p, centre, r, look=(0.0, -1.0, 0.0), ball_colour="paint_yellow", patch="black", size=0.72, n=12, rings=8, squash=1.0, deep=1.0):
    """An eye with its dark middle facing `look`."""
    way = Vector(look).normalized()
    patch_ball(p, centre, r, lambda d: patch if d.dot(way) > size else ball_colour, n=n, rings=rings, squash=squash, deep=deep)


def curve(points, radii, steps=3):
    """A smooth line through `points` (Catmull-Rom) with the radius running along it: (points, radii) ready for path()."""
    pts = [Vector(q) for q in points]
    radii = [Vector(r if isinstance(r, (tuple, list)) else (r, r)) for r in radii]
    out, wide = [], []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(steps):
            u = k / steps
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u * u * u))
            wide.append(tuple(radii[i].lerp(radii[i + 1], u)))
    out.append(pts[-1])
    wide.append(tuple(radii[-1]))
    return out, wide


def flow(p, colour, points, radii, n=6, steps=3):
    pts, wide = curve(points, radii, steps)
    path(p, colour, pts, wide, n=n)


def lens(p, colour, head, radius, way, long, short, tilt=0.0, proud=0.07, n=12):
    """An eye or a slit lying on a ball of `radius` round `head`, facing `way`: its rim just under the surface, its middle proud."""
    c = Vector(head)
    d = Vector(way).normalized()
    side = Vector((0.0, 0.0, 1.0)).cross(d)
    side = Vector((1.0, 0.0, 0.0)) if side.length < 1e-6 else side.normalized()
    up = d.cross(side)
    a = tilt * pi / 180
    across, high = side * cos(a) + up * sin(a), up * cos(a) - side * sin(a)

    def on(u, v, out):
        return c + (d + across * u + high * v).normalized() * radius * out

    rings = []
    for k, out in ((1.0, 0.985), (0.62, 1.0 + proud * 0.8)):
        rings.append([on(long * k * cos(tau * i / n), short * k * sin(tau * i / n) * (1.0 - 0.3 * abs(cos(tau * i / n))), out) for i in range(n)])
    top = on(0.0, 0.0, 1.0 + proud)
    low = c + d * radius * 0.9
    for i in range(n):
        j = (i + 1) % n
        p.poly(colour, (rings[0][i], rings[0][j], rings[1][j], rings[1][i]), away_from=low)
        p.poly(colour, (rings[1][i], rings[1][j], top), away_from=low)
        p.poly(colour, (rings[0][j], rings[0][i], low), facing=-d)


def strand(p, colours, points, radii, n=6, steps=3):
    """One smooth tapering line through `points`, coloured in runs from its root to its tip (the runs share their rings, so it is one surface)."""
    pts, wide = curve(points, radii, steps)
    rings = tube_rings(pts, wide, n)
    last = len(rings) - 1
    for i in range(last):
        colour = colours[i * len(colours) // last]
        for j in range(n):
            quad = (rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j])
            p.poly(colour, quad, away_from=(pts[i] + pts[i + 1]) / 2)
    p.poly(colours[0], rings[0], facing=pts[0] - pts[1])
    p.poly(colours[-1], rings[-1], facing=pts[-1] - pts[-2])
