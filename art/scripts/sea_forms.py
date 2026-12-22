"""Shared forms of the reef and shore things (metres): rings about the upright axis, closed skins over rows of points, cones and balls."""

from math import cos, pi, sin

import sea_shapes as S

V, TAU = S.V, 2 * pi


def heading(a):
    """The level unit vector at angle a from the front (-Y) towards the left."""
    return V((sin(a), -cos(a), 0))


def around(n, radius, z, phase=0.0):
    """n points round the upright axis at height z. radius and z may be functions of (j, angle). With phase 0 or .5 the ring mirrors left to right."""
    out = []
    for j in range(n):
        a = TAU * (j + phase) / n
        r = radius(j, a) if callable(radius) else radius
        h = z(j, a) if callable(z) else z
        out.append(heading(a) * r + V((0, 0, h)))
    return out


def skin_faces(low, rows, high, colour):
    """The faces of a closed skin: a fan from the point `low` to the first row, bands between rows of equally many points, a fan to `high`.
    colour(band, j) paints them; band 0 is the low fan, len(rows) the high one."""
    n = len(rows[0])
    faces = [(colour(0, j), [low, rows[0][(j + 1) % n], rows[0][j]]) for j in range(n)]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        faces += [(colour(i + 1, j), S._handed([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])) for j in range(n)]
    faces += [(colour(len(rows), j), [high, rows[-1][j], rows[-1][(j + 1) % n]]) for j in range(n)]
    return faces


def closed(name, low, rows, high, colour, on=""):
    return S.make_shell(name, skin_faces(low, rows, high, colour), S.BODY, on)


def frame_of(direction):
    """Two unit vectors square to the direction."""
    d = direction.normalized()
    a = d.cross(S.X if abs(d.x) < .8 else S.Y).normalized()
    return a, d.cross(a)


def spike(name, base, tip, radius, colour, on, sides=3):
    """A closed cone from a ring at `base` to the point `tip`."""
    a, b = frame_of(tip - base)
    ring = [base + a * (radius * cos(TAU * j / sides)) + b * (radius * sin(TAU * j / sides)) for j in range(sides)]
    faces = [(colour, ring)] + [(colour, [ring[j], ring[(j + 1) % sides], tip]) for j in range(sides)]
    return S.make_shell(name, faces, S.FIN, on)


def pair(sea, shell, skin=None):
    """Add a shell built for the left side and its mirror image."""
    name = shell.name
    shell.name = f"{name}_L"
    sea.add(shell, skin)
    sea.add(S.mirrored(shell, f"{name}_R"), skin)


def ball(name, centre, radius, colour, on, n=10):
    """A small round ball."""
    rows = [around(n, radius * sin(t), centre.z - radius * cos(t), .5) for t in (pi * k / 6 for k in range(1, 6))]
    rows = [[p + V((centre.x, centre.y, 0)) for p in row] for row in rows]
    return closed(name, centre - V((0, 0, radius)), rows, centre + V((0, 0, radius)), lambda i, j: colour, on)


def placed(faces, matrix):
    """The faces turned by the matrix."""
    return [(colour, [matrix @ p for p in pts]) for colour, pts in faces]
