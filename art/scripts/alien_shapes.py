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


def path(p, colour, points, radii, n=6):
    """A faceted tube through `points`, one radius (or (rx, ry)) per point."""
    pts = [Vector(q) for q in points]
    rings = []
    for i, q in enumerate(pts):
        axis = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        r = radii[i]
        rx, ry = r if isinstance(r, (tuple, list)) else (r, r)
        rings.append(ring(q, axis, rx, ry, n))
    p.loft_rings(colour, rings)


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
