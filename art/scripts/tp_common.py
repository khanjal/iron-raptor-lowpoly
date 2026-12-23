"""Shared shapes of the trailer park set, group 2 (docs/assets/briefs/trailer-park.md): painted plates, shells, wheels, windows, doors, lettering.

Every solid is closed. A "face" is a function (u, v, d) -> point: u and v lie in a surface and d is the distance out of it, so the same window
or door code serves side walls, end walls and sloped fronts.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402,F401  before mathutils and bmesh
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import appliance_kit as kit  # noqa: E402
import fresh_lib as lib  # noqa: E402
import props_lib  # noqa: E402
from road_preview import GLYPHS  # noqa: E402

Prop = props_lib.Prop

WHITE, CREAM, PALE = "enamel_white", "enamel_cream", "porcelain"
GALV, DARK, BLACK, RUBBER = "metal_galv", "metal_dark", "black", "rubber"
RED, TEAL, MUSTARD, BLUE, NAVY = "label_red", "trailer_teal", "fabric_mustard", "truck_blue", "navy"
AMBER, GLASS, GREY, CONCRETE = "food_orange", "clear_glass", "office_grey", "concrete"
WOOD, TAG, PAPER, GREEN = "wood_grey", "label_white", "paper", "pine"
HINGE, SLIDE, SPIN = "hinge", "slide", "spin"
DOOR = "Door"

LEAF_W, LEAF_H, LEAF_T, DOOR_GAP = 1.26, 2.22, 0.05, 0.01


# ===== faces ======================================================================================================================
def side_face(s, x):
    """The outer face of a side wall at x * s: u runs along y, v up."""
    return lambda u, v, d=0.0: (s * (x + d), u, v)


def back_face(y):
    """A face at y looking towards +Y: u runs along x."""
    return lambda u, v, d=0.0: (u, y + d, v)


def front_face(y):
    """A face at y looking towards -Y: u runs along x, reading left to right."""
    return lambda u, v, d=0.0: (u, y - d, v)


def rear_reading_face(y):
    """A face at y looking towards +Y with u mirrored, so that lettering reads right from behind."""
    return lambda u, v, d=0.0: (-u, y + d, v)


def top_face(z):
    """A level face at z looking up: u is x, v is y."""
    return lambda u, v, d=0.0: (u, v, z + d)


def slope_face(y0, z0, y1, z1):
    """A sloped end looking up and forward: u is x, v is the distance up the slope from (y0, z0) towards (y1, z1)."""
    length = ((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
    dy, dz = (y1 - y0) / length, (z1 - z0) / length
    return lambda u, v, d=0.0: (u, y0 + dy * v - dz * d, z0 + dz * v + dy * d)


# ===== outlines ===================================================================================================================
def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def round_rect(u0, v0, u1, v1, r=0.08):
    return kit.rrect(u0, u1, v0, v1, r, seg=4)


def circle(cu, cv, r, n=10):
    return kit.oval(cu, cv, r, r, n=n)


def text_width(text, cell):
    return (len(text) * 6 - 1) * cell


def text_marks(color, text, cu, v0, cell):
    """Marks writing `text` in a 5 x 5 block figure, centered on cu with its foot at v0: color in the surface."""
    marks, u = [], cu - text_width(text, cell) / 2
    for char in text:
        rows = GLYPHS[char].split()
        for row, bits in enumerate(rows):
            top = v0 + (len(rows) - row) * cell
            col = 0
            while col < len(bits):
                end = col
                while end < len(bits) and bits[end] == "1":
                    end += 1
                if end > col:
                    marks.append((color, rect(u + col * cell, top - cell, u + end * cell, top)))
                col = end + 1
        u += 6 * cell
    return marks


# ===== solids =====================================================================================================================
def box(p, color, x0, x1, y0, y1, z0, z1):
    size = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    p.box(color, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), size)


def prism(p, color, outline, axis, a, b):
    """The (u, v) outline run from a to b along `axis`."""
    kit.skin(p, [kit.ring(axis, a, outline), kit.ring(axis, b, outline)], color)


def bar(p, color, a, b, radius, n=6):
    lib.sweep(p, color, [a, b], radius, n=n)


def tube(p, color, points, radius, n=6):
    lib.sweep(p, color, points, radius, n=n)


def lathe(p, color, profile, at=(0.0, 0.0), axis="z", n=10):
    lib.lathe(p, color, profile, centre=at, axis=axis, n=n)


def cylinder(p, color, at, z0, z1, radius, n=10):
    lathe(p, color, [(z0, radius), (z1, radius)], at=at, n=n)


def plate(p, color, outline, face, d0, d1, marks=(), holes=(), back=None, edge=None):
    """A closed plate between depths d0 (painted: `color` with `marks` in the surface) and d1 (plain `back`), with `holes` through it."""
    every = list(marks) + [(None, hole) for hole in holes]
    points, triangles = kit._tiles(outline, every)
    colors = [color] + [c for c, _ in every]
    kept = [(tri, colors[top]) for tri, top in triangles if colors[top] is not None]
    bm = bmesh.new()
    front = [bm.verts.new(Vector(face(u, v, d0))) for u, v in points]
    behind = [bm.verts.new(Vector(face(u, v, d1))) for u, v in points]
    faces = [(bm.faces.new([front[i] for i in tri]), c) for tri, c in kept]
    faces += [(bm.faces.new([behind[i] for i in tri[::-1]]), back or color) for tri, _ in kept]
    edges = {}
    for tri, _ in kept:
        for a, b in zip(tri, list(tri[1:]) + [tri[0]]):
            edges.setdefault(frozenset((a, b)), []).append((a, b))
    faces += [(bm.faces.new((front[a], front[b], behind[b], behind[a])), edge or color)
              for a, b in (use[0] for use in edges.values() if len(use) == 1)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def _meet(a0, a1, b0, b1):
    """Where the line a0-a1 crosses the line b0-b1 (their shared point if they run the same way)."""
    da, db = a1 - a0, b1 - b0
    cross = da.x * db.y - da.y * db.x
    if abs(cross) < 1e-9:
        return b0
    t = ((b0.x - a0.x) * db.y - (b0.y - a0.y) * db.x) / cross
    return a0 + da * t


def offset_path(path, thick):
    """A (y, z) path running front to back over the top, moved `thick` inwards (one number, or one per segment). Ends keep their height."""
    pts = [Vector(q) for q in path]
    widths = thick if isinstance(thick, (list, tuple)) else [thick] * (len(pts) - 1)
    lines = []
    for (a, b), t in zip(zip(pts, pts[1:]), widths):
        d = (b - a).normalized()
        shift = Vector((d.y, -d.x)) * t
        lines.append((a + shift, b + shift))
    inner = [Vector((lines[0][0].x, pts[0].y))]
    inner += [_meet(a[0], a[1], b[0], b[1]) for a, b in zip(lines, lines[1:])]
    inner.append(Vector((lines[-1][1].x, pts[-1].y)))
    return [tuple(q) for q in inner]


def band(p, outer, inner, half, colors, lining):
    """One closed curved wall: the strip between two (y, z) paths, run from x = -half to half. colors: a name per segment."""
    bm = bmesh.new()
    rows = [[[bm.verts.new((x, y, z)) for y, z in path] for x in (-half, half)] for path in (outer, inner)]
    (ol, orr), (il, ir) = rows
    faces = []
    for i in range(len(outer) - 1):
        shade = colors[i]
        faces.append((bm.faces.new((ol[i], orr[i], orr[i + 1], ol[i + 1])), shade))
        faces.append((bm.faces.new((il[i + 1], ir[i + 1], ir[i], il[i])), lining))
        faces.append((bm.faces.new((ol[i + 1], il[i + 1], il[i], ol[i])), shade))
        faces.append((bm.faces.new((orr[i], ir[i], ir[i + 1], orr[i + 1])), shade))
    for i in (0, len(outer) - 1):
        faces.append((bm.faces.new((ol[i], il[i], ir[i], orr[i])), colors[min(i, len(colors) - 1)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


# ===== running gear ===============================================================================================================
def wheel(p, s, x0, x1, y, r, role=None, hub=GALV):
    """A tire from |x| = x0 to x1 on side s with a disc and hub cap on the outside; with `role` it spins."""
    def build():
        profile = sorted([(s * x0, r * 0.82), (s * (x0 + 0.035), r), (s * (x1 - 0.035), r), (s * x1, r * 0.82)])
        lathe(p, RUBBER, profile, at=(y, r), axis="x", n=14)
        lathe(p, hub, sorted([(s * (x1 - 0.02), r * 0.58), (s * (x1 + 0.012), r * 0.52)]), at=(y, r), axis="x", n=14)
        lathe(p, DARK, sorted([(s * (x1 + 0.008), r * 0.2), (s * (x1 + 0.035), r * 0.12)]), at=(y, r), axis="x", n=8)
    if role is None:
        build()
        return
    with p.part(role, pivot=(s * (x0 + x1) / 2, y, r), kind=SPIN, axis="x", limit=360.0):
        build()


def lamp(p, color, face, u, v, w=0.14, h=0.09):
    """A lamp housing with a lens standing on a face, sunk 4 mm."""
    plate(p, GALV, round_rect(u - w / 2 - 0.012, v - h / 2 - 0.012, u + w / 2 + 0.012, v + h / 2 + 0.012, 0.02), face, 0.012, -0.004)
    plate(p, color, round_rect(u - w / 2, v - h / 2, u + w / 2, v + h / 2, 0.02), face, 0.035, 0.008)


def porch_lamp(p, face, u, v):
    lamp(p, "lamp_shade", face, u, v, w=0.12, h=0.16)
    p.emit("light", "Porch", pos=face(u, v, 0.08))


# ===== openings ===================================================================================================================
def window(p, face, u0, v0, u1, v1, panes=2, wall=0.06, r=0.12):
    """Frame and see-through glazing of a rounded opening (cut the wall with round_rect(u0, v0, u1, v1, r))."""
    hole = round_rect(u0, v0, u1, v1, r)
    rim = round_rect(u0 - 0.04, v0 - 0.04, u1 + 0.04, v1 + 0.04, r + 0.04)
    plate(p, GALV, rim, face, 0.014, -0.006, holes=[hole])
    plate(p, GALV, rim, face, -wall + 0.006, -wall - 0.014, holes=[hole])
    mid = -wall / 2
    plate(p, GLASS, round_rect(u0 - 0.004, v0 - 0.004, u1 + 0.004, v1 + 0.004, r), face, mid + 0.003, mid - 0.003)
    for k in range(1, panes):
        u = u0 + (u1 - u0) * k / panes
        plate(p, GALV, rect(u - 0.014, v0 - 0.002, u + 0.014, v1 + 0.002), face, mid + 0.012, mid - 0.012)


def door_trim(p, face, u0, v0, u1, v1):
    """A flat trim round the two sides and the head of a doorway (its outer corner is the opening u0..u1 x v0..v1)."""
    outline = [(u0 - 0.04, v0), (u0, v0), (u0, v1), (u1, v1), (u1, v0), (u1 + 0.04, v0), (u1 + 0.04, v1 + 0.04), (u0 - 0.04, v1 + 0.04)]
    plate(p, GALV, outline, face, 0.012, -0.006)


def door_leaf(p, face, u0, v0, hinge_high, color, lining, role=DOOR, width=LEAF_W, height=LEAF_H, window_size=0.4, limit=165.0, marks=()):
    """A hinged leaf whose lower corner is (u0, v0), with a small window and a handle. The hinge is on the higher u edge if hinge_high.
    `face` must be a side or end face of a wall; the leaf opens outwards."""
    u1, v1 = u0 + width, v0 + height
    edge = u1 if hinge_high else u0
    far = u0 + 0.12 if hinge_high else u1 - 0.12
    pivot = face(edge, v0, 0.016)
    probe = Vector(face(far, v0, 0.016)) - Vector(pivot)
    out = Vector(face(edge, v0, 1.0)) - Vector(face(edge, v0, 0.0))
    turn = 1.0 if probe.cross(out).z > 0 else -1.0
    with p.part(role, pivot=pivot, kind=HINGE, axis="z", limit=turn * limit):
        mid = (u0 + u1) / 2
        hole = round_rect(mid - window_size / 2, v0 + 1.45, mid + window_size / 2, v0 + 1.45 + window_size, 0.08)
        plate(p, color, rect(u0, v0, u1, v1), face, 0.0, -LEAF_T, marks=marks, holes=[hole] if window_size else (), back=lining)
        if window_size:
            plate(p, GLASS, round_rect(mid - window_size / 2 - 0.004, v0 + 1.446, mid + window_size / 2 + 0.004,
                                       v0 + 1.454 + window_size, 0.08), face, -0.022, -0.028)
        for side, d in ((0.0, 1.0), (-LEAF_T, -1.0)):
            plate(p, DARK, rect(far - 0.02, v0 + 1.05, far + 0.02, v0 + 1.09), face, side + d * 0.04, side - d * 0.004)
            plate(p, DARK, rect(far - 0.07, v0 + 1.055, far + 0.07, v0 + 1.085), face, side + d * 0.06, side + d * 0.036)


def washroom(p, x_wall, y_back, z0, z1, color, door_color):
    """The washroom partition in the back corner on +X: 1.15 x 1.20, its BathDoor (1.06) in the front wall."""
    x0, y0 = x_wall - 1.15, y_back - 1.20
    face = front_face(y0)
    hole = rect(x0 + 0.045, z0 - 0.1, x0 + 1.115, z0 + 2.21)
    plate(p, color, rect(x0, z0, x_wall, z1), face, 0.0, -0.04, holes=[hole])
    box(p, color, x0, x0 + 0.04, y0 + 0.04, y_back, z0, z1)
    door_leaf(p, front_face(y0 - 0.001), x0 + 0.05, z0 + 0.006, True, door_color, door_color, role="BathDoor", width=1.06, height=2.195,
              window_size=0.0, limit=95.0)


def wheel_well(p, s, x0, x1, y0, y1, z0, z1, color):
    """The box inside the body over the wheels: top, inner side and ends (the floor and wall are notched there)."""
    box(p, color, s * x0, s * x1, y0, y1, z1 - 0.025, z1)
    box(p, color, s * x0, s * (x0 + 0.025), y0, y1, z0, z1 - 0.025)
    for a, b in ((y0, y0 + 0.025), (y1 - 0.025, y1)):
        box(p, color, s * (x0 + 0.025), s * x1, a, b, z0, z1 - 0.025)


def notched_floor(p, color, half, y0, y1, z0, z1, notch_x, notch_y0, notch_y1):
    """A floor with a notch in each long edge for the wheels."""
    right = [(half, y0), (half, notch_y0), (notch_x, notch_y0), (notch_x, notch_y1), (half, notch_y1), (half, y1)]
    left = [(-x, y) for x, y in reversed(right)]
    plate(p, color, right + left, top_face(z0), z1 - z0, 0.0)


def steps(p, s, x_wall, y0, y1, treads, hang, role="Step", slide=0.48):
    """A two-tread step under a door on side s, sliding in under the floor. treads: the height of each tread's top, upper first;
    hang: the underside of the floor."""
    going = 0.27
    ends = (y0, y1)
    with p.part(role, pivot=(s * x_wall, (y0 + y1) / 2, treads[0]), kind=SLIDE, axis="x", limit=-s * slide):
        for k, z in enumerate(treads):
            a = x_wall + k * (going - 0.04) - 0.06
            box(p, GALV, s * a, s * (a + going), y0 + 0.02, y1 - 0.02, z - 0.035, z)
        low, high = treads[-1] - 0.035, treads[0]
        outline = [(x_wall - 0.2, high - 0.035), (x_wall + 0.14, high - 0.035), (x_wall + 0.42, low), (x_wall + 0.3, low),
                   (x_wall + 0.08, high - 0.09), (x_wall - 0.2, high - 0.09)]
        for y in ends:
            a, b = (y, y + 0.025) if y == y0 else (y - 0.025, y)
            prism(p, DARK, [(s * u, v) for u, v in outline], "y", a, b)
    for y in ends:
        a, b = (y - 0.02, y) if y == y0 else (y, y + 0.02)
        box(p, DARK, s * (x_wall - 0.55), s * (x_wall - 0.06), a, b, treads[0] - 0.09, hang)


def cylinder_tank(p, x, y, z0, height, radius):
    """A gas cylinder with a domed shoulder, a valve and a protective collar."""
    top = z0 + height
    lathe(p, DARK, [(z0, radius * 0.75), (z0 + 0.05, radius * 0.75)], at=(x, y), n=12)
    lathe(p, WHITE, [(z0 + 0.04, radius * 0.85), (z0 + 0.09, radius), (top - 0.17, radius), (top - 0.10, radius * 0.8),
                     (top - 0.07, radius * 0.35)], at=(x, y), n=12)
    cylinder(p, "copper", (x, y), top - 0.08, top - 0.03, 0.028, n=6)
    for a in range(3):
        angle = 2 * pi * a / 3
        cu, cv = x + radius * 0.55 * cos(angle), y + radius * 0.55 * sin(angle)
        bar(p, WHITE, (cu, cv, top - 0.13), (cu, cv, top), 0.016, n=4)
    ring = [(x + radius * 0.55 * cos(2 * pi * k / 10), y + radius * 0.55 * sin(2 * pi * k / 10), top) for k in range(10)]
    lib.sweep(p, WHITE, ring, 0.016, n=4, closed=True)
