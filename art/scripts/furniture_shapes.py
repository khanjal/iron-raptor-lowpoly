"""Shapes shared by the furniture scripts (furniture_home.py, furniture_storage.py, furniture_office.py): soft blocks, extruded
side views, round bars, cushions and the small helpers that place them. Everything is built on props_lib.Prop.

Blender axes: x right, y back, z up, the front is -y; metres.
"""

from math import cos, pi, radians, sin

from mathutils import Matrix, Vector

import props_lib

WOOD = "wood_light"
DARK = "wood_dark"
GREY = "fabric_grey"
WHITE = "paint_white"
BROWN = "fabric_brown"
STUFFING = "horn_cream"
GREEN = "tractor_green"
RUST = "rust_dark"
LINEN = "linen"
BLACK = "black"
OFFICE = "office_dark"
RUBBER = "rubber"
GALV = "metal_galv"
IRON = "metal_dark"


def maker(prop_id, fn):
    """The builder the piece tables want: a function that returns the finished-to-be Prop."""
    def build(**options):
        p = props_lib.Prop(prop_id)
        fn(p, **options)
        return p
    return build


def ajar(role):
    """How far open a part hangs in the Damaged pose, as a fraction of its limit: different for every part, the same every run."""
    return 0.35 + 0.15 * (sum(ord(c) for c in role) % 4)


def floor(p):
    """Nothing below the floor: the ends of splayed legs and leaning cushions finish flat."""
    for bm in p.parts.values():
        for v in bm.verts:
            v.co.z = max(v.co.z, 0.0)


def puffy(p, colour, centre, size, rot=(0, 0, 0)):
    """A scatter cushion standing on edge: pointed corners, pinched edges, a fat middle. size is (width, thickness, height)."""
    w, t, h = size
    turn = Matrix.Translation(Vector(centre)) @ (Matrix.Rotation(radians(rot[2]), 4, "Z") @ Matrix.Rotation(radians(rot[1]), 4, "Y")
                                                 @ Matrix.Rotation(radians(rot[0]), 4, "X"))
    edge = [(-0.5, -0.5), (0.0, -0.44), (0.5, -0.5), (0.44, 0.0), (0.5, 0.5), (0.0, 0.44), (-0.5, 0.5), (-0.44, 0.0)]
    rings = [[turn @ Vector((u * w * s, y * t, v * h * s)) for u, v in edge] for y, s in ((-0.5, 0.62), (-0.08, 1.0), (0.08, 1.0), (0.5, 0.62))]
    p.loft_rings(colour, rings)


def octagon(cx, cy, w, d, c):
    """A rectangle w x d with its corners cut by c, as (x, y) pairs, counter-clockwise."""
    a, b = w / 2, d / 2
    return [(cx - a + c, cy - b), (cx + a - c, cy - b), (cx + a, cy - b + c), (cx + a, cy + b - c),
            (cx + a - c, cy + b), (cx - a + c, cy + b), (cx - a, cy + b - c), (cx - a, cy - b + c)]


def pad(p, colour, centre, size, c=0.04, e=0.03, rot=(0, 0, 0), crown=0.0):
    """A soft block: corners cut by c seen from above, top and bottom edges bevelled by e, the top raised by crown in the middle."""
    cx, cy, cz = centre
    w, d, h = size
    e = min(e, h * 0.45)
    turn = Matrix.Translation(Vector(centre)) @ (Matrix.Rotation(radians(rot[2]), 4, "Z") @ Matrix.Rotation(radians(rot[1]), 4, "Y")
                                                 @ Matrix.Rotation(radians(rot[0]), 4, "X")) @ Matrix.Translation(-Vector(centre))
    layers = [(cz - h / 2, e), (cz - h / 2 + e, 0.0), (cz + h / 2 - e, 0.0), (cz + h / 2, e)] if e else [(cz - h / 2, 0.0), (cz + h / 2, 0.0)]
    if crown:
        layers.append((cz + h / 2 + crown, min(w, d) * 0.28))
    rings = [[turn @ Vector((x, y, z)) for x, y in octagon(cx, cy, w - 2 * i, d - 2 * i, max(c - i * 0.4, 0.004))] for z, i in layers]
    p.loft_rings(colour, rings)


def extrude(p, colour, outline, axis, a, b, bevel=0.0):
    """A flat shape pushed from a to b along axis. outline: (y, z) for x, (x, z) for y, (x, y) for z. bevel shrinks the two end faces."""
    def point(u, v, t):
        return Vector({"x": (t, u, v), "y": (u, t, v), "z": (u, v, t)}[axis])
    mu = sum(u for u, _ in outline) / len(outline)
    mv = sum(v for _, v in outline) / len(outline)

    def ring(t, inset):
        out = []
        for u, v in outline:
            du, dv = u - mu, v - mv
            n = max((du * du + dv * dv) ** 0.5, 1e-6)
            out.append(point(u - du / n * inset, v - dv / n * inset, t))
        return out
    if bevel:
        s = 1 if b > a else -1
        p.loft_rings(colour, [ring(a, bevel), ring(a + s * bevel, 0), ring(b - s * bevel, 0), ring(b, bevel)])
    else:
        p.loft_rings(colour, [ring(a, 0), ring(b, 0)])


def tube(p, colour, path, radius, n=5, radii=None):
    """A round bar along a polyline (radii: one per point, else radius throughout)."""
    pts = [Vector(q) for q in path]
    rings = []
    side = None
    for i, q in enumerate(pts):
        ahead = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        ahead.normalize()
        if side is None:
            side = ahead.orthogonal().normalized()
        side = (side - ahead * side.dot(ahead)).normalized()
        other = ahead.cross(side)
        r = radii[i] if radii else radius
        rings.append([q + side * r * cos(2 * pi * k / n + pi / n) + other * r * sin(2 * pi * k / n + pi / n) for k in range(n)])
    p.loft_rings(colour, rings)


def arc(cx, cz, r, a0, a1, n):
    """(u, v) points on a circle from a0 to a1 degrees."""
    return [(cx + r * cos(radians(a0 + (a1 - a0) * k / n)), cz + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def snapshot(p):
    return {c: len(bm.verts) for c, bm in p.parts.items()}


def move_since(p, before, matrix):
    """Transform everything added to the body since snapshot()."""
    for c, bm in p.parts.items():
        bm.verts.ensure_lookup_table()
        for v in list(bm.verts)[before.get(c, 0):]:
            v.co = matrix @ v.co


def turn_about(pivot, axis, deg):
    return Matrix.Translation(Vector(pivot)) @ Matrix.Rotation(radians(deg), 4, axis) @ Matrix.Translation(-Vector(pivot))


