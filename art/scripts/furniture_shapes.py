"""Shapes shared by the furniture scripts (furniture_home.py, furniture_storage.py, furniture_office.py): soft blocks, extruded
side views, round bars, cushions and the small helpers that place them. Everything is built on props_lib.Prop.

Blender axes: x right, y back, z up, the front is -y; metres.
"""

from math import atan2, cos, degrees, pi, radians, sin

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
    e = min(e, h * 0.45, min(w, d) * 0.25)
    turn = Matrix.Translation(Vector(centre)) @ (Matrix.Rotation(radians(rot[2]), 4, "Z") @ Matrix.Rotation(radians(rot[1]), 4, "Y")
                                                 @ Matrix.Rotation(radians(rot[0]), 4, "X")) @ Matrix.Translation(-Vector(centre))
    layers = [(cz - h / 2, e), (cz - h / 2 + e, 0.0), (cz + h / 2 - e, 0.0), (cz + h / 2, e)] if e else [(cz - h / 2, 0.0), (cz + h / 2, 0.0)]
    if crown:
        layers.append((cz + h / 2 + crown, min(w, d) * 0.28))
    rings = []
    for z, i in layers:
        a, b = w - 2 * i, d - 2 * i
        cut = min(max(c - i * 0.4, 0.004), 0.45 * min(a, b))       # corners cut past the middle would cross and turn the block inside out
        rings.append([turn @ Vector((x, y, z)) for x, y in octagon(cx, cy, a, b, cut)])
    p.loft_rings(colour, rings)


def extrude(p, colour, outline, axis, a, b, bevel=0.0):
    """A flat shape pushed from a to b along axis. outline: (y, z) for x, (x, z) for y, (x, y) for z. bevel shrinks the two end faces."""
    bevel = min(bevel, abs(b - a) * 0.4)        # more than half the depth would cross the two ends and turn the shape inside out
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


def _tangent(pts, i, loop):
    """The way a path runs at point i; on a loop the first and last point look across the join."""
    last = len(pts) - 1
    if loop and i in (0, last):
        return pts[1] - pts[last - 1]
    return pts[min(i + 1, last)] - pts[max(i - 1, 0)]


def tube(p, colour, path, radius, n=5, radii=None):
    """A round bar along a polyline (radii: one per point, else radius throughout)."""
    pts = [Vector(q) for q in path]
    loop = len(pts) > 3 and (pts[0] - pts[-1]).length < 1e-5
    rings = []
    side = None
    for i, q in enumerate(pts):
        ahead = _tangent(pts, i, loop)
        ahead.normalize()
        if side is None:
            side = ahead.orthogonal().normalized()
        side = (side - ahead * side.dot(ahead)).normalized()
        other = ahead.cross(side)
        r = radii[i] if radii else radius
        rings.append([q + side * r * cos(2 * pi * k / n + pi / n) + other * r * sin(2 * pi * k / n + pi / n) for k in range(n)])
    if loop:
        rings[-1] = rings[0]                        # a ring of rod joins itself: no end caps buried in it
    p.loft_rings(colour, rings, cap=not loop)


def arc(cx, cz, r, a0, a1, n):
    """(u, v) points on a circle from a0 to a1 degrees."""
    return [(cx + r * cos(radians(a0 + (a1 - a0) * k / n)), cz + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def stroke(p, colour, a, b, y, width=0.016, proud=0.002):
    """A flat line drawn from a to b, (x, z) pairs, on a face that looks towards -y: a strip barely standing off it."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    p.box(colour, ((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2), ((dx * dx + dz * dz) ** 0.5, proud, width), rot=(0, -degrees(atan2(dz, dx)), 0))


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




# ---------------------------------------------------------------- hinges
# A barrel is two knuckles round one axis, the hinge line: the pivot, on the body's front (or back) edge at the door's outer corner.
# Each knuckle is a sector that keeps out of the other half's way through the whole swing.

KNUCKLE = 0.012
LEAF = 0.004                 # a leaf's thickness, proud of the face it is screwed to
FLAP = 0.03                  # and its width, from the hinge line
INSET = 0.001                # and ends inside its knuckle's ends
CLEAR = 0.003                # a leaf starts this far from the line, so the other half swings past it
_UPRIGHT = {1: ((25, 165), (-165, -20)), -1: ((15, 155), (200, 345))}       # by hinge side: (on the body, on the door)
_LID_BACK = ((195, 335), (25, 165))
_FLAP_TOP = ((-75, 75), (105, 255))


def _knuckle(p, colour, centre, angles, axis, a, b):
    u, v = centre
    extrude(p, colour, [(u, v)] + arc(u, v, KNUCKLE, angles[0], angles[1], 4), axis, a, b)


def _leaf_plate(p, colour, xs, ys, zs):
    p.box(colour, (sum(xs) / 2, sum(ys) / 2, sum(zs) / 2), (abs(xs[1] - xs[0]), abs(ys[1] - ys[0]), abs(zs[1] - zs[0])))


def hinge_body(p, colour, x, y, side, z, half=0.045):
    """The body's knuckle of an upright hinge at (x, y): the lower one of the pair. side: +1 for a door hinged on the right."""
    _knuckle(p, colour, (x, y), _UPRIGHT[side][0], "z", z - half, z)
    _leaf_plate(p, colour, (x, x + side * LEAF), (y + CLEAR, y + FLAP), (z - half + INSET, z - INSET))


def hinge_door(p, colour, x, y, side, z, half=0.045):
    """The door's knuckle of an upright hinge, sitting on the body's one."""
    _knuckle(p, colour, (x, y), _UPRIGHT[side][1], "z", z, z + half)
    _leaf_plate(p, colour, (x, x + side * LEAF), (y - 0.018, y - CLEAR), (z + INSET, z + half - INSET))


def lid_hinge(p, colour, y, z, x, on_lid):
    """A knuckle of a lid hinged along the back: the two halves lie side by side along x."""
    a, b = x - 0.045 + 0.045 * on_lid, x + 0.045 * on_lid
    _knuckle(p, colour, (y, z), _LID_BACK[on_lid], "x", a, b)
    _leaf_plate(p, colour, (a + INSET, b - INSET), (y, y + LEAF), (z + (2 * on_lid - 1) * CLEAR, z + (2 * on_lid - 1) * FLAP))


def flap_hinge(p, colour, y, z, x, on_door):
    """A knuckle of a flap hinged along its top."""
    a, b = x - 0.045 + 0.045 * on_door, x + 0.045 * on_door
    _knuckle(p, colour, (y, z), _FLAP_TOP[on_door], "x", a, b)
    _leaf_plate(p, colour, (a + INSET, b - INSET), (y + CLEAR - 2 * CLEAR * on_door, y + FLAP - 0.048 * on_door), (z, z + LEAF))
