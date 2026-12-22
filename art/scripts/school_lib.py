"""Shapes shared by the school models (school_*.py): bent tube, feet and casters, the molded chair shell and its frame,
laminate tops, framed wall boards, louvers, door hinges, lined carcasses and screw heads.

Everything is a closed solid in one palette colour, added to a props_lib.Prop. Front is -Y (the sitter of a chair faces -Y).
`PIECES, piece = lib.registry()` and `lib.run(PIECES, "School")` come from fresh_lib, re-exported here as `registry` and `run`.

    round_path(points, bend)                    a path with rounded corners
    bent_tube(p, colour, points, radius, bend)  a tube along that path (ends flat on the floor)
    glide(p, x, y)                              the rubber foot under a tube end
    caster(p, x, y, top_z)                      a swivel caster: plate, fork, wheel
    shell_seat(p, colour, at)                   the molded plastic chair shell with a hand hole
    shell_frame(p, colour, at)                  its two bent-tube leg sides, cross tubes and glides
    laminate_top(p, centre, size, top_z)        a top with its own colour edge band and rounded corners
    board(p, frame_colour, surface_colour, size, marks)   a wall board: frame and inlaid surface with drawings in it
    stroke / line / dot / ring_marks            outlines for drawing on a board
    slots(cu, top_v, ...)                       louver slots, cut out of a door with appliance_kit.painted
    hinge_fixed / hinge_leaf                    the two halves of an exposed door hinge
    carcass(p, outer, lining, lo, hi, wall)     a hollow lined box open to the front
    screw(p, at, axis)                          a screw head
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import appliance_kit as kit
import camp_lib as cloth
import fresh_lib as lib
from fresh_lib import Prop, block, registry, run
from mathutils import Vector

__all__ = ["Prop", "block", "registry", "run", "kit", "cloth", "lib"]

RUBBER, FORK, HUB = "rubber", "metal_dark", "metal_galv"
THICK_SHELL = 0.008


# ---- tubes, feet and casters ----------------------------------------------------------------------------------------------------

def round_path(points, bend, seg=3, closed=False):
    """The polyline with each corner replaced by a curve that starts `bend` metres before it (less on a short leg)."""
    pts = [Vector(q) for q in points]
    count = len(pts)
    out = []
    for i, here in enumerate(pts):
        if not closed and i in (0, count - 1):
            out.append(here)
            continue
        before, after = pts[i - 1], pts[(i + 1) % count]
        reach_in = min(bend, (here - before).length * 0.49)
        reach_out = min(bend, (after - here).length * 0.49)
        a = here + (before - here).normalized() * reach_in
        b = here + (after - here).normalized() * reach_out
        for k in range(seg + 1):
            t = k / seg
            out.append(a * (1 - t) ** 2 + here * 2 * t * (1 - t) + b * t ** 2)
    return out


def bent_tube(p, colour, points, radius, bend=0.04, n=6, seg=2, closed=False):
    """A tube along `points` with rounded corners. Ends on the floor are cut flat. `closed` joins the last point to the first."""
    path = round_path(points, bend, seg, closed)
    if closed:
        lib.sweep(p, colour, path, radius, n=n, closed=True)
    else:
        cloth.tube(p, colour, path, radius, n=n)


def glide(p, x, y, radius=0.018, height=0.022, colour=RUBBER):
    """The foot under a tube end: a short rubber cap, wider at the floor."""
    lib.lathe(p, colour, [(0.0, radius), (height * 0.4, radius), (height, radius * 0.72)], centre=(x, y), n=8)


def caster(p, x, y, top_z, radius=0.045, yaw=0.0, colour=RUBBER, fork=FORK):
    """A swivel caster under a leg end at (x, y, top_z): a round plate, a fork and a wheel that trails behind the stem toward
    `yaw` (degrees, 0 is +Y). The wheel rests on the floor. `top_z` must be at least 2.4 * radius."""
    turn = yaw * pi / 180
    way = Vector((-sin(turn), cos(turn), 0))
    axle = Vector((x, y, radius)) + way * radius * 0.45
    side = Vector((way.y, -way.x, 0))
    half = radius * 0.34
    lib.lathe(p, fork, [(top_z - 0.014, radius * 0.55), (top_z, radius * 0.55)], centre=(x, y), n=8)
    crown = radius * 2.15
    cloth.tube(p, fork, [(x, y, crown - 0.004), (x, y, top_z - 0.012)], radius * 0.26, n=6)
    for s in (-1, 1):
        offset = side * s * (half + 0.004)
        cloth.tube(p, fork, [Vector((x, y, crown)) + offset * 0.7, axle + offset], radius * 0.14, n=4)
    cloth.tube(p, fork, [Vector((x, y, crown)) - side * (half + 0.004), Vector((x, y, crown)) + side * (half + 0.004)],
               radius * 0.2, n=4)
    _disc_on(p, colour, axle, side, radius, half, 8)
    _disc_on(p, HUB, axle, side, radius * 0.42, half + 0.008, 6)


def _disc_on(p, colour, axle, side, radius, half, n):
    """A wheel or hub of `n` sides round `axle`, `half` thick to each side of it, its lowest corner straight under the axle."""
    way = Vector((-side.y, side.x, 0))
    rings = []
    for offset in (-half, half):
        mid = axle + side * offset
        rings.append([mid + way * (radius * sin(2 * pi * k / n)) - Vector((0, 0, radius * cos(2 * pi * k / n))) for k in range(n)])
    lib.skin(p, colour, rings)


# ---- the molded chair shell -----------------------------------------------------------------------------------------------------

# the shell's centre line from the front lip to the top of the back: (y, z, half width, how much it is "back" (0 seat, 1 back))
SHELL_ROWS = (
    (-0.222, 0.420, 0.208, 0.0), (-0.227, 0.436, 0.217, 0.0), (-0.206, 0.446, 0.224, 0.0), (-0.150, 0.447, 0.228, 0.0),
    (-0.050, 0.437, 0.228, 0.0), (0.060, 0.434, 0.222, 0.0), (0.125, 0.446, 0.208, 0.15), (0.168, 0.482, 0.188, 0.6),
    (0.184, 0.535, 0.176, 1.0), (0.192, 0.600, 0.182, 1.0), (0.198, 0.660, 0.204, 1.0), (0.206, 0.700, 0.214, 1.0),
    # the two top corners: one quarter circle of radius 0.058
    (0.2135, 0.732, 0.214, 1.0), (0.2180, 0.7542, 0.2096, 1.0), (0.2216, 0.7730, 0.1970, 1.0), (0.2240, 0.7856, 0.1782, 1.0),
    (0.2250, 0.7900, 0.1560, 1.0))
SHELL_COLUMNS = (-1.0, -0.86, -0.58, -0.30, 0.0, 0.30, 0.58, 0.86, 1.0)
HOLE_ROW = 11                       # the cells between rows 11 and 12 ...
HOLE_CELLS = (3, 4)                 # ... and these columns are left open: the hand hole
DISH, WRAP = 0.016, 0.042
WIDEST = 0.224


def shell_point(row, u, at=(0, 0, 0)):
    """The outer (sitting side) point of the shell in row `row` of SHELL_ROWS, `u` across from -1 to 1."""
    y, z, half, back = SHELL_ROWS[row]
    edge = u * u * half / WIDEST          # in step with the row's width, so the four corners of every cell lie in one plane
    y -= WRAP * back * edge
    z += DISH * (1 - back) * edge
    if row in (HOLE_ROW, HOLE_ROW + 1) and abs(abs(u) - 0.30) < 0.01:           # round the hole's four corners
        lift = 0.007 if row == HOLE_ROW else -0.007
        y, z = y + 0.22 * lift, z + lift
    return Vector((at[0] + u * half, at[1] + y, at[2] + z))


def shell_seat(p, colour, at=(0, 0, 0), thick=THICK_SHELL):
    """The curved plastic shell: waterfall front edge, dished seat, wrapping back with a hand hole. `at` moves it; its seat top is
    at z = 0.445 and the back reaches 0.79."""
    sheet = cloth.Cloth()
    rows = [[shell_point(i, u, at) for u in SHELL_COLUMNS] for i in range(len(SHELL_ROWS))]
    sheet.grid(rows, colour, skip={(HOLE_ROW, j) for j in HOLE_CELLS})
    sheet.commit(p, thick=thick, inside=(at[0], at[1] + 1.2, at[2] - 0.4))


def shell_underside(y, u=0.67):
    """The height of the shell's underside over `y` (seat part, at the place across `u`) for hanging a frame under it."""
    seat = [shell_point(i, u) for i in range(2, 7)]
    for a, b in zip(seat, seat[1:]):
        if a.y <= y <= b.y:
            return a.z + (b.z - a.z) * (y - a.y) / (b.y - a.y) - THICK_SHELL
    return seat[-1].z - THICK_SHELL


def shell_leg_x(z, top_x=0.150, floor_x=0.212, top_z=0.42):
    """How far from the middle a leg of shell_frame is at height `z`."""
    return floor_x + (top_x - floor_x) * z / top_z


def shell_frame(p, colour, at=(0, 0, 0), radius=0.013, floor_x=0.212, front_y=-0.215, back_y=0.232):
    """The chair's steel: on each side one bent tube (front leg, a rail under the seat, rear leg), two cross tubes under the
    seat and four rubber glides. `at` is the chair's origin."""
    ax, ay, az = at
    top_x, front_top, mid, back_top = 0.150, -0.135, -0.01, 0.110
    for s in (-1, 1):
        foot_front = (ax + s * floor_x, ay + front_y, az)
        foot_back = (ax + s * floor_x, ay + back_y, az)
        rail = [(ax + s * top_x, ay + y, az + shell_underside(y, 0.66) - radius * 0.9) for y in (front_top, mid, back_top)]
        bent_tube(p, colour, [foot_front, *rail, foot_back], radius, bend=0.05)
        for y in (front_y, back_y):
            glide(p, ax + s * floor_x, ay + y, radius * 1.5)
    for y in (front_top + 0.05, back_top - 0.04):
        z = shell_underside(y, 0.0) - radius * 0.9
        bent_tube(p, colour, [(ax - top_x, ay + y, az + z), (ax + top_x, ay + y, az + z)], radius * 0.85)


# ---- tops and boards ------------------------------------------------------------------------------------------------------------

def laminate_top(p, centre, size, top_z, thick=0.03, top="laminate", edge="dark_brown", band=0.014, radius=0.035, under=None,
                 seg=3):
    """A table or desk top: `size` (width, depth) round `centre` (x, y), its face at `top_z`, rounded corners, chamfered edges and a
    band of another colour round the face. The face itself is the `top` colour, so decor_shapes.paint can draw on it."""
    cx, cy = centre
    w, d = size
    z0 = top_z - thick

    def ring(inset, z):
        outline = kit.rrect(cx - w / 2 + inset, cx + w / 2 - inset, cy - d / 2 + inset, cy + d / 2 - inset,
                            max(radius - inset, 0.004), seg=seg)
        return kit.ring("z", z, outline)

    bevel = 0.005
    rings = [ring(bevel, z0), ring(0, z0 + bevel), ring(0, top_z - bevel), ring(bevel, top_z), ring(band, top_z)]
    kit.skin(p, rings, [edge] * 4 + [under or edge, top])


def line(a, b, width=0.012):
    """The outline of a straight stroke from a to b (pairs on a flat face), for appliance_kit.painted."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    over = Vector((-way.y, way.x)) * width / 2
    a, b = a - way * width / 2, b + way * width / 2
    return [tuple(a - over), tuple(b - over), tuple(b + over), tuple(a + over)]


def stroke(points, width=0.012):
    """The outline of a line of even width through `points` (pairs), mitred at its corners: one polygon, so it costs few
    triangles. For a closed shape or a turn sharper than a right angle, draw separate strokes."""
    pts = [Vector(q) for q in points]
    ways = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    left, right = [], []
    for i, here in enumerate(pts):
        before, after = ways[max(i - 1, 0)], ways[min(i, len(ways) - 1)]
        n0, n1 = Vector((-before.y, before.x)), Vector((-after.y, after.x))
        miter = (n0 + n1) / max(1.0 + n0.dot(n1), 0.5) * width / 2
        left.append(tuple(here + miter))
        right.append(tuple(here - miter))
    return right + left[::-1]


def dot(cu, cv, radius, n=6):
    return kit.oval(cu, cv, radius, radius, n=n)


def ring_marks(colour, centre, radii, surface, width=0.012, n=12):
    """An outline circle (or ellipse) drawn on a face: the outer shape in `colour`, the inside put back in `surface`."""
    cu, cv = centre
    ru, rv = radii
    return [(colour, kit.oval(cu, cv, ru, rv, n=n)), (surface, kit.oval(cu, cv, ru - width, rv - width, n=n))]


def board(p, frame_colour, surface_colour, size, marks=(), depth=0.035, border=0.05, recess=0.014):
    """A wall board: its back at y = 0, the middle of the board at the origin, size (width, height). A chamfered frame with the
    surface set `recess` behind its front; `marks` are (colour, outline in (x, z)) drawn into the surface."""
    w, h = size
    outer = kit.rrect(-w / 2, w / 2, -h / 2, h / 2, 0.012, seg=1)
    hole = kit.rrect(-w / 2 + border, w / 2 - border, -h / 2 + border, h / 2 - border, 0.004, seg=1)
    kit.frame(p, frame_colour, outer, hole, "y", -depth, 0.0, bev=0.008)
    face_y = -depth + recess
    sheet = kit.rrect(-w / 2 + border - 0.006, w / 2 - border + 0.006, -h / 2 + border - 0.006, h / 2 - border + 0.006, 0.004, seg=1)
    kit.painted(p, surface_colour, sheet, list(marks), lambda u, v: (u, face_y, v), (0, -1, 0))
    # the drawn face has its rim inside the frame; a plain back closes the board against the wall
    block(p, frame_colour, (-w / 2 + border - 0.008, face_y + 0.006, -h / 2 + border - 0.008),
          (w / 2 - border + 0.008, -0.002, h / 2 - border + 0.008))


def slots(cu, top_v, count, length, height=0.012, pitch=0.028):
    """Hole marks (colour None) for a stack of `count` louver slots, `length` wide, going down from `top_v`."""
    return [(None, kit.rrect(cu - length / 2, cu + length / 2, top_v - k * pitch - height, top_v - k * pitch, height * 0.45, seg=1))
            for k in range(count)]


# ---- doors and boxes ------------------------------------------------------------------------------------------------------------

def hinge_fixed(p, colour, x, y, z, half=0.04, radius=0.007, reach=0.025):
    """The body's half of an upright hinge on the pivot line (x, y) of a door whose face is `radius` behind the line and whose
    free end is toward +x: the lower knuckle and a
    leaf beside the door's edge, back to the body's face at y + `reach`."""
    kit.disc(p, colour, (x, y, z - half / 2), radius, half, n=8, axis="z")
    block(p, colour, (x - 0.0065, y, z - half + 0.004), (x - 0.0008, y + reach, z - 0.004))


def hinge_leaf(p, colour, x, y, z, half=0.04, radius=0.007, toward=1):
    """The door's half (call inside its part): the upper knuckle and its leaf on the door's face, which is at y + `radius`."""
    kit.disc(p, colour, (x, y, z + half / 2 + 0.0005), radius, half, n=8, axis="z")
    lo, hi = sorted((x + toward * 0.0006, x + toward * 0.022))        # just inside the door's edge, not flush with it
    block(p, colour, (lo, y + radius - 0.003, z + 0.004), (hi, y + radius + 0.001, z + half - 0.004))


def carcass(p, outer, lining, lo, hi, wall=0.012, bev=0.006):
    """A hollow box from lo to hi open to the front (-Y), walls `wall` thick, the inside in the `lining` colour."""
    outline = kit.rrect(lo[0], hi[0], lo[2], hi[2], bev, seg=1)
    hole = kit.rrect(lo[0] + wall, hi[0] - wall, lo[2] + wall, hi[2] - wall, 0.002, seg=1)
    kit.shell(p, outer, lining, outline, hole, lo[1], hi[1], hi[1] - wall, bev=bev)


def screw(p, at, axis, colour="metal_galv", radius=0.006, depth=0.004):
    """A screw or rivet head, a disc half sunk in the face it holds; `at` is its middle and `axis` points out of the face."""
    kit.disc(p, colour, at, radius, depth, n=6, axis=axis)
