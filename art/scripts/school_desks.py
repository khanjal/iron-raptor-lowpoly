"""Classroom furniture: desks, tables, chairs, the teacher's desk and a lectern.

Run:  blender --python art/scripts/school_desks.py
Sizes are in docs/assets/briefs/school.md. Front is -Y. The pupil faces -Y, so a chair's back is at +Y, a desk opens toward +Y and
the drawers of the teacher's desk pull out toward +Y, with the modesty panel to the class at -Y. The sitter's right is -X.

Desk_01  chair shell and laminate top on one bent-tube frame, riser on the right only, wire book basket
Desk_02  steel book box under a laminate top, open to the pupil, two books in it, four tapered legs
Desk_03  wooden lift-lid desk (Lid hinged at the far edge), pencil groove, notebook and ruler inside, steel legs
Desk_04  table for two, T legs with a stretcher, a bag hook at each end
Desk_05  trapezoid table: the sides are at 60 degrees, six make a hexagon
Desk_06  old schoolhouse desk: scrolled iron sides, slatted folding Seat and a back rest, sloped top with an ink well
Desk_07  Desk_02 with a chair upside down on it: the seat on the top, the back hanging over the pupil's edge
Desk_08  Desk_02 tipped on its side, the books and papers slid out
Chair_01 molded shell on four splayed tube legs
Chair_02 the shell on two sled runners
Chair_03 bent ply seat and back band on a square steel frame
Chair_04 shell chair with a writing Tablet that tips up to the side, and a basket
Chair_05 four chairs stacked: each rests on the one below on two buffers, its wider legs outside the lower seats
Chair_06 a small child's chair, seat 0.30
TeacherDesk_01  wooden desk, a pedestal of two drawers and a centre drawer; _02 the same in use
Lectern_01      panel to the listeners, sloped top with a lip, two shelves open to the speaker
"""

import sys
from math import atan, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes
import furniture_shapes as furniture
import school_lib as school
from mathutils import Matrix, Vector

SHELL, STEEL, WIRE = "truck_blue", "metal_galv", "metal_dark"
TOP, EDGE, GROOVE = "laminate", "dark_brown", "khaki_dark"
BURGUNDY, RED, GREEN = "barn_red", "cloth_red", "tractor_green"
ORANGE, YELLOW, TEAL, SKY = "food_orange", "paint_yellow", "trailer_teal", "tile_blue"
OAK, PINE, LEATHER, IRON = "wood_dark", "wood_light", "leather_brown", "black"
PAPER, COVER_RED, COVER_BLUE, LINING = "paper", "book_red", "book_blue", "cream"

PIECES, piece = school.registry()


@piece("Chair01")
def shell_chair():
    p = school.Prop("SL_Chair_01")
    school.shell_seat(p, SHELL)
    school.shell_frame(p, STEEL)
    return p


def _rail_z(y, radius):
    """The height of shell_frame's side rail at `y` from the chair's origin: straight between the three points it is bent through."""
    nodes = [(at, school.shell_underside(at, 0.66) - radius * 0.9) for at in (-0.135, -0.01, 0.110)]
    (y0, z0), (y1, z1) = nodes[:2] if y < nodes[1][0] else nodes[1:]
    return z0 + (z1 - z0) * (y - y0) / (y1 - y0)


def _basket(p, chair_y, radius=0.013):
    """A wire tray under the seat: a rim, three bottom wires and uprights, hung by two wires a side from the frame's side rails."""
    low, high, half_d, centre_y = 0.17, 0.27, 0.11, chair_y - 0.005
    x_low, x_high = school.shell_leg_x(low), school.shell_leg_x(high)
    for z, half in ((low, x_low - 0.01), (high, x_high)):
        school.bent_tube(p, WIRE, [(-half, centre_y - half_d, z), (half, centre_y - half_d, z), (half, centre_y + half_d, z),
                                   (-half, centre_y + half_d, z)], 0.005, bend=0.02, n=4, seg=2, closed=True)
    for k in range(3):
        x = (x_low - 0.01) * (k - 1) / 1.7
        school.bent_tube(p, WIRE, [(x, centre_y - half_d, low), (x, centre_y + half_d, low)], 0.004, n=4)
    for y in (centre_y - half_d, centre_y + half_d):
        for s in (-1, 1):
            school.bent_tube(p, WIRE, [(s * (x_low - 0.01), y, low), (s * x_high, y, high)], 0.005, n=4)
        school.bent_tube(p, WIRE, [(0, y, low), (0, y, high)], 0.004, n=4)
    for s in (-1, 1):
        for y in (-0.085, 0.07):
            school.bent_tube(p, WIRE, [(s * x_high, chair_y + y, high), (s * 0.150, chair_y + y, _rail_z(y, radius))], 0.006, n=4)


@piece("Desk01")
def combination_desk():
    p = school.Prop("SL_Desk_01")
    chair_at = (0.0, 0.205, 0.0)
    top_z, thick, radius = 0.725, 0.032, 0.016
    top_y, top_w, top_d = -0.215, 0.61, 0.46
    under = top_z - thick
    school.shell_seat(p, BURGUNDY, chair_at)
    school.shell_frame(p, STEEL, chair_at, radius=0.014)

    school.laminate_top(p, (0.0, top_y), (top_w, top_d), top_z, thick=thick, top=TOP, edge=EDGE, seg=2)
    groove = school.kit.rrect(-0.2, 0.2, top_y - 0.18, top_y - 0.152, 0.013, seg=2)
    decor_shapes.paint(p, TOP, [(GROOVE, groove)], view=(0, 0, 1))

    front_y, leg_x = -0.36, 0.245
    for s in (-1, 1):
        school.bent_tube(p, STEEL, [(s * leg_x, front_y - 0.02, 0.0), (s * leg_x, front_y, under)], radius)
        school.glide(p, s * leg_x, front_y - 0.02, radius * 1.5)
        school.bent_tube(p, STEEL, [(s * leg_x, front_y, under - radius * 0.7), (s * leg_x, -0.07, under - radius * 0.7)], radius)
    school.bent_tube(p, STEEL, [(-leg_x, front_y - 0.012, 0.29), (leg_x, front_y - 0.012, 0.29)], radius * 0.9)

    rail_z = shell_rail_z()
    arm_x = -0.268
    school.bent_tube(p, STEEL, [(-0.15, chair_at[1] + 0.03, rail_z), (arm_x, chair_at[1] - 0.06, rail_z),
                                (arm_x, -0.02, rail_z + 0.02), (arm_x, -0.1, under - radius * 0.7),
                                (-leg_x, -0.2, under - radius * 0.7)], radius, bend=0.07)
    low = 0.11
    chair_foot_y = chair_at[1] - 0.215 + (0.215 - 0.135) * low / 0.42
    school.bent_tube(p, STEEL, [(-leg_x, front_y - 0.015, low), (-school.shell_leg_x(low), chair_foot_y, low)], radius * 0.9)
    _basket(p, chair_at[1], radius=0.014)
    return p


def shell_rail_z():
    """The height of the chair's side rail where the desk's riser leaves it."""
    return school.shell_underside(0.03) - 0.014


# ---- shared by several pieces --------------------------------------------------------------------------------------------------

def _turned_box(p, outer, lining, size, at, wall):
    """A lined box open toward +Y (the pupil), `size` wide, deep and high, its floor middle at `at`."""
    w, d, h = size
    before = furniture.snapshot(p)
    school.carcass(p, outer, lining, (-w / 2, -d / 2, 0.0), (w / 2, d / 2, h), wall=wall)
    furniture.move_since(p, before, Matrix.Translation(at) @ Matrix.Rotation(pi, 4, "Z"))


def _book(p, colour, low, size):
    """A closed book lying flat, `low` its corner nearest -x, -y and the floor: two boards, the spine and the pages."""
    x, y, z = low
    w, d, h = size
    school.block(p, colour, (x, y, z), (x + w, y + d, z + 0.005))
    school.block(p, colour, (x, y, z + h - 0.005), (x + w, y + d, z + h))
    school.block(p, colour, (x + 0.0006, y + 0.0006, z + 0.004), (x + 0.008, y + d - 0.0006, z + h - 0.004))
    school.block(p, PAPER, (x + 0.007, y + 0.005, z + 0.004), (x + w - 0.005, y + d - 0.005, z + h - 0.004))


def _poly_top(p, outline, top_z, thick, top, edge, band=0.016):
    """A top of any outline [(x, y)], chamfered, with its own edge band (school_lib.laminate_top for other shapes)."""
    pts = school.lib.counter_clockwise(outline)
    bevel = 0.005

    def ring(inset, z):
        return school.kit.ring("z", z, school.lib.inset(pts, inset) if inset else pts)

    rings = [ring(bevel, top_z - thick), ring(0, top_z - thick + bevel), ring(0, top_z - bevel), ring(bevel, top_z), ring(band, top_z)]
    school.kit.skin(p, rings, [edge] * 4 + [edge, top])


def _wall(p, colour, outline, x0, x1, bevel=0.0):
    """A side view (y, z) pushed from x0 to x1."""
    school.lib.prism(p, colour, outline, x0, x1, bevel=bevel, plane="x")


# ---- desks and tables -----------------------------------------------------------------------------------------------------------

def _open_desk(p, books=True):
    school.laminate_top(p, (0.0, 0.0), (0.61, 0.46), 0.74, thick=0.028, top=TOP, edge=EDGE, seg=2)
    _turned_box(p, TEAL, WIRE, (0.56, 0.41, 0.138), (0.0, 0.0, 0.575), 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot = (sx * 0.27, sy * 0.20, 0.012)
            school.lib.sweep(p, STEEL, [foot, (sx * 0.262, sy * 0.185, 0.58)], [0.012, 0.02], n=8)
            school.glide(p, foot[0], foot[1])
    if books:
        _book(p, COVER_RED, (-0.21, -0.03, 0.584), (0.17, 0.22, 0.034))
        _book(p, COVER_BLUE, (0.01, -0.07, 0.584), (0.16, 0.23, 0.024))


@piece("Desk02")
def open_front_desk():
    p = school.Prop("SL_Desk_02")
    _open_desk(p)
    p.slot("Box", (0.0, 0.03, 0.585), size=(0.5, 0.36, 0.11))
    return p


def _lid_box(p):
    """Desk_03's wooden box: floor, walls that follow the slope, lining and the flat ledge with its pencil groove."""
    school.block(p, OAK, (-0.29, -0.22, 0.60), (0.29, 0.22, 0.612))
    school.block(p, LINING, (-0.278, -0.208, 0.611), (0.278, 0.208, 0.614))
    side = [(-0.22, 0.611), (0.22, 0.611), (0.22, 0.697), (-0.148, 0.740), (-0.22, 0.740)]
    liner = [(-0.209, 0.613), (0.209, 0.613), (0.209, 0.692), (-0.148, 0.734), (-0.209, 0.734)]
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.29, s * 0.278))
        _wall(p, OAK, side, x0, x1)
        x0, x1 = sorted((s * 0.279, s * 0.276))
        _wall(p, LINING, liner, x0, x1)
    school.block(p, OAK, (-0.279, -0.2194, 0.611), (0.279, -0.208, 0.741))
    school.block(p, LINING, (-0.278, -0.209, 0.613), (0.278, -0.206, 0.734))
    school.block(p, OAK, (-0.279, 0.208, 0.611), (0.279, 0.22, 0.697))
    school.block(p, LINING, (-0.278, 0.206, 0.613), (0.278, 0.209, 0.692))
    for y0, y1, top in ((-0.222, -0.206, 0.761), (-0.207, -0.175, 0.748), (-0.176, -0.148, 0.761)):
        school.block(p, OAK, (-0.291, y0, 0.739), (0.291, y1, top))


@piece("Desk03")
def lift_lid_desk():
    p = school.Prop("SL_Desk_03")
    _lid_box(p)
    school.lib.rod(p, YELLOW, (-0.11, -0.191, 0.7535), (0.07, -0.191, 0.7535), 0.006, n=6)
    school.lib.rod(p, IRON, (0.069, -0.191, 0.7535), (0.09, -0.191, 0.7535), 0.0035, n=6)
    _book(p, COVER_BLUE, (-0.2, -0.13, 0.613), (0.18, 0.24, 0.018))
    school.block(p, YELLOW, (0.07, -0.16, 0.613), (0.105, 0.15, 0.618))
    pivot = (0.0, -0.148, 0.761)
    with p.part("Lid", pivot=pivot, axis="x", limit=75):
        _wall(p, PINE, [(-0.146, 0.741), (0.236, 0.697), (0.236, 0.717), (-0.146, 0.761)], -0.30, 0.30, bevel=0.004)
        for x in (-0.18, 0.18):
            school.kit.disc(p, STEEL, (x + 0.02, pivot[1], pivot[2]), 0.007, 0.04, n=8, axis="x")
    for x in (-0.18, 0.18):
        school.kit.disc(p, STEEL, (x - 0.021, pivot[1], pivot[2]), 0.007, 0.04, n=8, axis="x")
    for sx in (-1, 1):
        for sy in (-1, 1):
            school.bent_tube(p, SHELL, [(sx * 0.265, sy * 0.19, 0.012), (sx * 0.265, sy * 0.19, 0.605)], 0.019, n=8)
            school.glide(p, sx * 0.265, sy * 0.19, 0.027)
        school.bent_tube(p, SHELL, [(sx * 0.265, -0.19, 0.13), (sx * 0.265, 0.19, 0.13)], 0.013)
    school.bent_tube(p, SHELL, [(-0.265, -0.19, 0.13), (0.265, -0.19, 0.13)], 0.013)
    p.slot("Box", (0.0, 0.02, 0.615), size=(0.5, 0.36, 0.07))
    return p


@piece("Desk04")
def two_person_table():
    p = school.Prop("SL_Desk_04")
    school.laminate_top(p, (0.0, 0.0), (1.20, 0.50), 0.74, thick=0.032, top=TOP, edge=EDGE, seg=2)
    for s in (-1, 1):
        x = s * 0.50
        school.block(p, RED, (x - 0.03, -0.18, 0.678), (x + 0.03, 0.18, 0.71), cut=0.008)
        school.block(p, RED, (x - 0.028, -0.035, 0.04), (x + 0.028, 0.035, 0.69), cut=0.012)
        school.bent_tube(p, RED, [(x, -0.22, 0.016), (x, -0.16, 0.045), (x, 0.16, 0.045), (x, 0.22, 0.016)], 0.022, n=8)
        for y in (-0.22, 0.22):
            school.glide(p, x, y, 0.028)
        school.bent_tube(p, STEEL, [(s * 0.572, 0.08, 0.712), (s * 0.572, 0.08, 0.60), (s * 0.625, 0.08, 0.59),
                                    (s * 0.63, 0.08, 0.63)], 0.008, bend=0.025)
    school.bent_tube(p, RED, [(-0.49, 0.0, 0.16), (0.49, 0.0, 0.16)], 0.022, n=8)
    return p


@piece("Desk05")
def trapezoid_table():
    p = school.Prop("SL_Desk_05")
    long, depth = 1.20, 0.52
    short = long - 2 * depth / 3 ** 0.5                                 # sides at 60 degrees to the long edge
    corners = [(-short / 2, -depth / 2), (short / 2, -depth / 2), (long / 2, depth / 2), (-long / 2, depth / 2)]
    _poly_top(p, corners, 0.72, 0.032, SKY, WIRE)
    legs = school.lib.inset(corners, 0.075)
    for x, y in legs:
        school.bent_tube(p, STEEL, [(x, y, 0.012), (x, y, 0.69)], 0.022, n=8)
        school.glide(p, x, y, 0.028)
    for a, b in zip(legs, legs[1:] + legs[:1]):
        school.bent_tube(p, STEEL, [(a[0], a[1], 0.672), (b[0], b[1], 0.672)], 0.018, n=4)
    return p


def _iron_side(p, x):
    """One scrolled cast-iron side: a foot, the post under the top, the seat's arm and the post of the back rest."""
    paths = (([(x, -0.40, 0.022), (x, -0.30, 0.05), (x, 0.28, 0.05), (x, 0.41, 0.022)], 0.022),
             ([(x, -0.30, 0.05), (x, -0.18, 0.20), (x, -0.20, 0.45), (x, -0.30, 0.60), (x, -0.30, 0.70)], 0.022),
             ([(x, -0.30, 0.70), (x, -0.10, 0.66), (x, -0.08, 0.57), (x, -0.16, 0.53), (x, -0.21, 0.58), (x, -0.17, 0.62)], 0.014),
             ([(x, -0.18, 0.20), (x, 0.02, 0.27), (x, 0.10, 0.40), (x, 0.36, 0.40)], 0.018),
             ([(x, 0.28, 0.05), (x, 0.17, 0.17), (x, 0.20, 0.30), (x, 0.31, 0.31), (x, 0.33, 0.23), (x, 0.27, 0.21)], 0.014),
             ([(x, 0.28, 0.05), (x, 0.36, 0.40), (x, 0.385, 0.56), (x, 0.41, 0.77)], 0.02))
    for points, radius in paths:
        school.bent_tube(p, IRON, points, radius * 1.1, bend=0.09, n=4)
    for y in (-0.40, 0.41):
        school.block(p, IRON, (x - 0.032, y - 0.032, 0.0), (x + 0.032, y + 0.032, 0.026), cut=0.012)


def _old_top(p):
    """The sloped writing board, the flat ledge with its ink well and the shelf under them."""
    _wall(p, OAK, [(-0.355, 0.738), (-0.06, 0.685), (-0.06, 0.71), (-0.355, 0.763)], -0.31, 0.31, bevel=0.004)
    hole_at = (0.19, -0.392)
    hole = school.lib.circle(8, 0.026, hole_at[0], hole_at[1])
    for x0, x1 in ((-0.31, hole_at[0] - 0.04), (hole_at[0] + 0.04, 0.31)):
        school.block(p, OAK, (x0, -0.434, 0.738), (x1, -0.35, 0.766), cut=0.006)
    square = school.lib.chamfered(hole_at[0], -0.392, 0.042, 0.042, 0.012)
    square = sorted(square, key=lambda q: Vector((q[0] - hole_at[0], q[1] + 0.392)).angle_signed(Vector((1, 0)), 0.0))
    hole = sorted(hole, key=lambda q: Vector((q[0] - hole_at[0], q[1] + 0.392)).angle_signed(Vector((1, 0)), 0.0))
    school.lib.frame(p, OAK, square, hole, 0.738, 0.766)
    school.lib.lathe(p, "glass_brown", [(0.725, 0.022), (0.768, 0.029), (0.772, 0.029), (0.772, 0.018), (0.74, 0.016)],
                     centre=hole_at, n=8)
    school.lib.rod(p, IRON, (-0.19, -0.392, 0.771), (0.03, -0.392, 0.771), 0.006, n=6)
    school.block(p, OAK, (-0.29, -0.385, 0.615), (0.29, -0.13, 0.632))
    for s in (-1, 1):
        school.block(p, IRON, (s * 0.29 - 0.014, -0.33, 0.60), (s * 0.29 + 0.014, -0.27, 0.745))


@piece("Desk06")
def schoolhouse_desk():
    p = school.Prop("SL_Desk_06")
    for s in (-1, 1):
        _iron_side(p, s * 0.29)
    _old_top(p)
    for z in (0.60, 0.72):
        y = 0.355 + (z - 0.40) * 0.14
        school.block(p, LEATHER, (-0.31, y, z - 0.045), (0.31, y + 0.022, z + 0.045), cut=0.006)
    pivot = (0.0, 0.335, 0.432)
    school.bent_tube(p, IRON, [(-0.29, 0.335, 0.41), (0.29, 0.335, 0.41)], 0.012)
    for s in (-1, 1):
        school.block(p, IRON, (s * 0.20 - 0.014, 0.325, 0.405), (s * 0.20 + 0.014, 0.345, 0.428))
    with p.part("Seat", pivot=pivot, axis="x", limit=-82):
        for k in range(4):
            y = 0.075 + k * 0.069
            school.kit.block(p, LEATHER, (-0.27, y, 0.438), (0.27, y + 0.06, 0.46), r=0.008, bev=0.004, axis="x")
        for s in (-1, 1):
            school.block(p, IRON, (s * 0.20 - 0.016, 0.085, 0.425), (s * 0.20 + 0.016, 0.342, 0.44))
    return p


def _upside_down_chair(p, colour, over, shift):
    """A shell chair resting on its seat on a top at height `over`, its back hanging beyond the +Y edge."""
    seat = [school.shell_point(row, u) for row in range(2, 7) for u in (-1.0, 0.0, 1.0)]
    lowest = over + max(q.z for q in seat)
    before = furniture.snapshot(p)
    school.shell_seat(p, colour)
    school.shell_frame(p, WIRE)
    furniture.move_since(p, before, Matrix.Translation((0.0, shift, lowest)) @ Matrix.Rotation(pi, 4, "Y"))


@piece("Desk07")
def desk_with_chair_up():
    p = school.Prop("SL_Desk_07")
    _open_desk(p)
    _upside_down_chair(p, ORANGE, 0.74, 0.105)
    return p


@piece("Desk08")
def tipped_desk():
    p = school.Prop("SL_Desk_08")
    before = furniture.snapshot(p)
    _open_desk(p, books=False)
    # it lies on the edge of its top and two feet: both on the floor
    lean = pi / 2 - atan((0.305 - 0.288) / 0.735)
    turn = Matrix.Rotation(lean, 4, "Y")
    drop = 0.0004 - (turn @ Vector((0.305, 0.0, 0.735))).z
    furniture.move_since(p, before, Matrix.Translation((-0.37, 0.0, drop)) @ turn)
    for colour, at, angle, size in ((COVER_RED, (0.08, 0.34), 0.35, (0.17, 0.22, 0.034)),
                                    (COVER_BLUE, (-0.14, 0.40), -0.6, (0.16, 0.23, 0.024))):
        before = furniture.snapshot(p)
        _book(p, colour, (-size[0] / 2, -size[1] / 2, 0.0), size)
        furniture.move_since(p, before, Matrix.Translation((at[0], at[1], 0.0)) @ Matrix.Rotation(angle, 4, "Z"))
    for k, (x, y, angle) in enumerate(((0.24, 0.45, -0.3), (0.0, 0.27, 0.5), (-0.31, 0.24, 0.1))):
        before = furniture.snapshot(p)
        school.block(p, PAPER, (-0.074, -0.105, 0.0), (0.074, 0.105, 0.002 + 0.0006 * k))
        furniture.move_since(p, before, Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(angle, 4, "Z"))
    return p


# ---- chairs ---------------------------------------------------------------------------------------------------------------------

@piece("Chair02")
def sled_chair():
    p = school.Prop("SL_Chair_02")
    school.shell_seat(p, RED)
    radius = 0.013
    front, back = -0.135, 0.110
    for s in (-1, 1):
        rail = [(s * 0.150, y, school.shell_underside(y, 0.66) - radius * 0.9) for y in (front, -0.01, back)]
        runner = [(s * 0.232, -0.205, radius + 0.006), (s * 0.232, 0.235, radius + 0.006)]
        school.bent_tube(p, STEEL, [*rail, runner[1], runner[0]], radius, bend=0.055, seg=2, closed=True)
        for y in (-0.15, 0.18):
            school.block(p, IRON, (s * 0.232 - 0.018, y - 0.025, 0.0), (s * 0.232 + 0.018, y + 0.025, 0.012), cut=0.006)
    for y in (front + 0.05, back - 0.04):
        z = school.shell_underside(y, 0.0) - radius * 0.9
        school.bent_tube(p, STEEL, [(-0.15, y, z), (0.15, y, z)], radius * 0.85)
    return p


def _ply(p, rows, colour, thick, inside):
    sheet = school.cloth.Cloth()
    sheet.grid(rows, colour)
    sheet.commit(p, thick=thick, inside=inside)


@piece("Chair03")
def wooden_chair():
    p = school.Prop("SL_Chair_03")
    across = (-1.0, -0.86, -0.45, 0.0, 0.45, 0.86, 1.0)
    seat = ((-0.224, 0.424, 0.190), (-0.214, 0.444, 0.205), (-0.17, 0.450, 0.210), (-0.03, 0.440, 0.210),
            (0.10, 0.441, 0.205), (0.18, 0.449, 0.186))
    _ply(p, [[(u * half, y, z + 0.012 * u * u * half / 0.21) for u in across] for y, z, half in seat], PINE, 0.015, (0.0, 0.0, -0.6))

    def post_y(z):
        return 0.165 + 0.055 * max(z - 0.44, 0.0) / 0.35

    band = ((0.655, 0.190), (0.668, 0.204), (0.725, 0.210), (0.782, 0.204), (0.800, 0.188))
    _ply(p, [[(u * half, post_y(z) - 0.008 - 0.03 * u * u * half / 0.21, z) for u in across] for z, half in band], PINE, 0.014,
         (0.0, 1.0, 0.72))
    for s in (-1, 1):
        x = s * 0.172
        school.lib.sweep(p, WIRE, [(x, -0.175, 0.012), (x, -0.175, 0.432)], 0.018, n=4)
        school.lib.sweep(p, WIRE, [(x, 0.195, 0.012), (x, 0.165, 0.43), (x, post_y(0.60), 0.60), (x, post_y(0.775), 0.775)],
                         0.018, n=4)
        for z in (0.425, 0.16):
            school.lib.sweep(p, WIRE, [(x, -0.175, z), (x, 0.172 if z > 0.3 else 0.182, z)], 0.015, n=4)
        school.glide(p, x, -0.175, 0.022)
        school.glide(p, x, 0.195, 0.022)
        for z in (0.70, 0.755):
            school.screw(p, (s * 0.16, post_y(z) - 0.0335, z), "y", radius=0.008, depth=0.008)
    school.lib.sweep(p, WIRE, [(-0.172, -0.175, 0.415), (0.172, -0.175, 0.415)], 0.015, n=4)
    school.lib.sweep(p, WIRE, [(-0.172, 0.005, 0.16), (0.172, 0.005, 0.16)], 0.014, n=4)
    return p


TABLET = ((-0.30, -0.27), (-0.02, -0.27), (0.085, -0.20), (0.07, -0.09), (-0.08, -0.03), (-0.13, 0.085), (-0.30, 0.085))


@piece("Chair04")
def tablet_arm_chair():
    p = school.Prop("SL_Chair_04")
    school.shell_seat(p, GREEN)
    school.shell_frame(p, STEEL)
    hinge_x, hinge_z = -0.30, 0.663
    rail_z = school.shell_underside(0.06, 0.66) - 0.014
    school.bent_tube(p, STEEL, [(-0.15, 0.06, rail_z), (hinge_x, 0.06, rail_z - 0.01), (hinge_x, 0.06, hinge_z),
                                (hinge_x, -0.21, hinge_z)], 0.012, bend=0.05)
    with p.part("Tablet", pivot=(hinge_x, -0.08, hinge_z), axis="y", limit=-90):
        _poly_top(p, list(TABLET), 0.70, 0.025, TOP, EDGE, band=0.014)
        for y in (-0.17, -0.02):
            school.kit.disc(p, WIRE, (hinge_x, y, hinge_z), 0.017, 0.035, n=6, axis="y")
    _basket(p, 0.0)
    return p


def _stacking_frame(p, at):
    """A frame made to stack: the legs stand wider than the seat and turn in under it, and two buffers under the seat rest on
    the chair below."""
    ax, ay, az = at
    radius = 0.013
    front, back = -0.135, 0.110
    for s in (-1, 1):
        under = {y: az + school.shell_underside(y, 0.66) - radius * 0.9 for y in (front, -0.01, back)}
        path = [(s * 0.262, ay - 0.215, az), (s * 0.250, ay + front - 0.004, under[front]),
                (s * 0.150, ay + front, under[front]), (s * 0.150, ay - 0.01, under[-0.01]), (s * 0.150, ay + back, under[back]),
                (s * 0.250, ay + back + 0.004, under[back]), (s * 0.262, ay + 0.232, az)]
        school.bent_tube(p, STEEL, path, radius, bend=0.022, n=4, seg=1)
        for y in (-0.215, 0.232):
            school.lib.lathe(p, IRON, [(az, 0.019), (az + 0.022, 0.014)], centre=(s * 0.262, ay + y), n=6)
    for y in (front + 0.05, back - 0.04):
        z = az + school.shell_underside(y, 0.0) - radius * 0.9
        school.bent_tube(p, STEEL, [(ax - 0.15, ay + y, z), (ax + 0.15, ay + y, z)], radius * 0.85)


@piece("Chair05")
def stacked_chairs():
    p = school.Prop("SL_Chair_05")
    rise, forward = 0.066, -0.065
    for k in range(4):
        at = (0.0, (1.5 - k) * -forward, k * rise)
        school.shell_seat(p, ORANGE, at)
        _stacking_frame(p, at)
        if k:
            for x in (-0.09, 0.09):
                y = -0.01
                low = school.shell_underside(y + forward, 0.4) + school.THICK_SHELL - rise
                high = school.shell_underside(y, 0.4) + 0.002
                school.block(p, IRON, (x - 0.016, at[1] + y - 0.02, at[2] + low - 0.001), (x + 0.016, at[1] + y + 0.02, at[2] + high))
    return p


@piece("Chair06")
def child_chair():
    p = school.Prop("SL_Chair_06")
    before = furniture.snapshot(p)
    school.shell_seat(p, YELLOW)
    school.shell_frame(p, SHELL, radius=0.018)
    furniture.move_since(p, before, Matrix.Scale(0.69, 4))
    return p


# ---- the teacher's desk and the lectern -----------------------------------------------------------------------------------------

PEDESTAL_X, PEDESTAL_W = -0.50, 0.42
DRAWER_FRONT = 0.332


def _drawer(p, role, x0, x1, z0, z1):
    """A drawer of the opening x0..x1, z0..z1: a front proud of the case and an open box behind it that slides toward +Y."""
    side, gap = 0.012, 0.004
    lx, hx, lz, hz = x0 + gap, x1 - gap, z0 + gap, z1 - gap
    y0, y1 = -0.22, DRAWER_FRONT
    with p.part(role, pivot=((x0 + x1) / 2, y1, (z0 + z1) / 2), kind="slide", axis="y", limit=0.36):
        school.block(p, LEATHER, (x0 - 0.008, y1, z0 - 0.004), (x1 + 0.008, y1 + 0.018, z1 + 0.004), cut=0.006)
        school.block(p, PINE, (lx, y0, lz), (hx, y1 + 0.001, lz + side))
        for a, b in ((lx, lx + side), (hx - side, hx)):
            school.block(p, PINE, (a, y0, lz + side - 0.002), (b, y1 + 0.001, hz - 0.012))
        school.block(p, PINE, (lx + side - 0.002, y0, lz + side - 0.002), (hx - side + 0.002, y0 + side, hz - 0.012))
        mid, z = (x0 + x1) / 2, (z0 + z1) / 2
        school.bent_tube(p, STEEL, [(mid - 0.06, y1 + 0.016, z), (mid - 0.06, y1 + 0.042, z), (mid + 0.06, y1 + 0.042, z),
                                    (mid + 0.06, y1 + 0.016, z)], 0.007, bend=0.012)


def _runners(p, x0, x1, z):
    """A steel runner on each side of the opening x0..x1, which the drawer's side stays on when it is pulled out."""
    for a, b in ((x0 - 0.002, x0 + 0.003), (x1 - 0.003, x1 + 0.002)):
        school.block(p, STEEL, (a, -0.22, z - 0.006), (b, 0.322, z + 0.006))


def _teacher_desk(p):
    school.laminate_top(p, (0.0, 0.0), (1.52, 0.76), 0.75, thick=0.036, top=PINE, edge=OAK, seg=2)
    wall, low, high = 0.018, 0.05, 0.716
    _turned_box(p, OAK, OAK, (PEDESTAL_W, 0.65, high - low), (PEDESTAL_X, 0.005, low), wall)
    x0, x1 = PEDESTAL_X - PEDESTAL_W / 2 + wall, PEDESTAL_X + PEDESTAL_W / 2 - wall
    school.block(p, OAK, (x0 - 0.002, 0.28, 0.384), (x1 + 0.002, 0.329, 0.40))
    school.block(p, IRON, (x0 - 0.008, -0.30, 0.0), (x1 + 0.008, 0.30, low + 0.004))
    school.block(p, OAK, (0.68, -0.32, 0.0), (0.71, 0.33, high), cut=0.006)
    school.block(p, OAK, (PEDESTAL_X + PEDESTAL_W / 2 - 0.004, -0.31, 0.22), (0.684, -0.29, high))
    _drawer(p, "Drawer1", x0, x1, 0.40, high - wall)
    _drawer(p, "Drawer2", x0, x1, low + wall, 0.384)
    for x in (-0.245, 0.405):
        school.block(p, OAK, (x, -0.24, 0.625), (x + 0.02, 0.328, high))
    _drawer(p, "Drawer3", -0.225, 0.405, 0.632, 0.712)
    for a, b, z in ((x0, x1, 0.54), (x0, x1, 0.22), (-0.225, 0.405, 0.668)):
        _runners(p, a, b, z)
    p.slot("Top", (0.25, 0.0, 0.752), size=(0.8, 0.6, 0.3))


@piece("TeacherDesk01")
def teacher_desk():
    p = school.Prop("SL_TeacherDesk_01")
    _teacher_desk(p)
    return p


def _on_the_desk(p, top):
    """Papers, an apple, a cup of pencils and a pile of books, all resting on the top."""
    for k, (x, y, angle) in enumerate(((0.02, 0.10, 0.06), (0.03, 0.11, -0.12), (0.30, 0.16, 0.4))):
        before = furniture.snapshot(p)
        school.block(p, PAPER, (-0.105, -0.148, 0.0), (0.105, 0.148, 0.004))
        furniture.move_since(p, before, Matrix.Translation((x, y, top + 0.0035 * min(k, 1))) @ Matrix.Rotation(angle, 4, "Z"))
    apple = (0.27, -0.16)
    school.lib.lathe(p, RED, [(top, 0.018), (top + 0.015, 0.038), (top + 0.045, 0.043), (top + 0.068, 0.030), (top + 0.066, 0.008)],
                     centre=apple, n=10)
    school.lib.rod(p, OAK, (apple[0], apple[1], top + 0.06), (apple[0] + 0.008, apple[1], top + 0.092), 0.004, n=5)
    cup = (-0.22, -0.20)
    school.lib.lathe(p, SHELL, [(top, 0.040), (top + 0.11, 0.046), (top + 0.11, 0.039), (top + 0.012, 0.035)], centre=cup, n=10)
    for colour, dx, dy in ((YELLOW, 0.032, 0.008), (GREEN, -0.03, 0.012), (RED, 0.004, -0.032), (YELLOW, -0.008, 0.03)):
        low, high = (cup[0] - dx * 0.4, cup[1] - dy * 0.4, top + 0.011), (cup[0] + dx, cup[1] + dy, top + 0.19)
        school.lib.rod(p, colour, low, high, 0.0055, n=6)
    for colour, x, y, z, h in ((COVER_BLUE, 0.44, -0.20, 0.0, 0.045), (COVER_RED, 0.455, -0.19, 0.045, 0.035),
                               (GREEN, 0.45, -0.195, 0.08, 0.028)):
        _book(p, colour, (x, y, top + z), (0.17, 0.23, h))


@piece("TeacherDesk02")
def teacher_desk_in_use():
    p = school.Prop("SL_TeacherDesk_02")
    _teacher_desk(p)
    _on_the_desk(p, 0.75)
    return p


def _slope(y):
    """The height of the lectern's writing face over y: high toward the listeners (-Y)."""
    return 1.14 - (y + 0.225) * 0.11 / 0.45


@piece("Lectern01")
def lectern():
    p = school.Prop("SL_Lectern_01")
    school.block(p, IRON, (-0.29, -0.215, 0.0), (0.29, 0.20, 0.07), cut=0.02)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.262, s * 0.232))
        _wall(p, OAK, [(-0.175, 0.065), (0.17, 0.065), (0.17, _slope(0.17) - 0.02), (-0.175, _slope(-0.175) - 0.02)], x0, x1,
              bevel=0.005)
    diamond = [(0.0, 0.50), (0.09, 0.66), (0.0, 0.82), (-0.09, 0.66)]
    marks = [("gold", diamond), (BURGUNDY, school.lib.inset(diamond, 0.022))]
    marks += [("gold", school.kit.rrect(-0.19, 0.19, z, z + 0.022, 0.004, seg=1)) for z in (0.17, 0.95)]
    outline = school.kit.rrect(-0.234, 0.234, 0.066, _slope(-0.18) - 0.022, 0.004, seg=1)
    school.kit.painted(p, BURGUNDY, outline, marks, lambda u, v: (u, -0.19, v), (0, -1, 0), depth=(0, 0.022, 0))
    for z in (0.42, 0.76):
        school.block(p, PINE, (-0.234, -0.17, z), (0.234, 0.16, z + 0.02))
    _wall(p, PINE, [(-0.225, _slope(-0.225) - 0.025), (0.225, _slope(0.225) - 0.025), (0.225, _slope(0.225)),
                    (-0.225, _slope(-0.225))], -0.30, 0.30, bevel=0.006)
    _wall(p, OAK, [(0.20, _slope(0.20) - 0.004), (0.224, _slope(0.224) - 0.004), (0.224, _slope(0.224) + 0.024),
                   (0.20, _slope(0.20) + 0.024)], -0.29, 0.29, bevel=0.004)
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
