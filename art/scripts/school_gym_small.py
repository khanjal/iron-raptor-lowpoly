"""Gym mats, ball carts and racks, and the small things: hoops, jump ropes, whistle, cones, hurdles' neighbors, pinnies, balls.

Run:  blender --python art/scripts/school_gym_small.py
Sizes are in docs/assets/briefs/school.md. Front is -Y, floor z = 0; wall pieces have their back at y = 0 and the middle of the mount
at the origin. The apparatus is in school_gym_more.py. The sports balls follow the site's own (fresh_balls.py), at their true size; the
balls here are the same patterns cut with fewer faces, because several stand together.
"""

import random
import sys
from math import cos, pi, radians, sin, sqrt, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as school
import bmesh
import bpy
import common
import decor_shapes
import fresh_balls as balls
from mathutils import Matrix, Vector

lib, kit = school.lib, school.kit
PIECES, piece = school.registry()

GALV, DARK = "metal_galv", "metal_dark"
BLUE, RED, YELLOW, GREEN = "truck_blue", "cloth_red", "paint_yellow", "tractor_green"
SINK = 0.004           # how far a ball presses into what it rests on: its flat facets would otherwise stand clear
BLACK = "black"
CORD = "paint_white"
BASKET = "basket"
VOLLEY = "volley"
SOCCER = "soccer"


def rod(p, colour, a, b, radius, n=6):
    lib.sweep(p, colour, [a, b], radius, n=n)


def slab(p, colour, lo, hi, axis="z", r=0.012, bev=0.006):
    kit.block(p, colour, lo, hi, r=r, bev=bev, axis=axis)


def paint_on(p, base, marks, view, where):
    """decor_shapes.paint on a surface made with appliance_kit, which keeps its faces by swatch number and not by name."""
    decor_shapes.paint(p, common.swatch_index(base), marks, view=view, where=where)


# ---- balls ------------------------------------------------------------------------------------------------------------------

def light_basketball(steps=4):
    """fresh_balls' basketball (the same seams and colors) with `steps` faces along each quarter instead of eight."""
    p = school.Prop("GS_Basketball_01")
    radius, centre, half = 0.1225, Vector((0, 0, 0.1225)), 0.034
    last = pi / 2 - half

    def corner(f, target, sx, sz):
        return balls._bb_corner(f, target, sx, sz, sin(half))
    rows = [lambda th, s=s: half + s * (balls._bb_oval(th) - 2 * half) for s in (0, 1 / 3, 2 / 3, 1)]
    rows += [lambda th, s=s: balls._bb_oval(th) + half + s * (last - balls._bb_oval(th) - half) for s in (0, 1 / 3, 2 / 3, 1)]

    def top(_):
        return last
    for sx in (1, -1):
        for sz in (1, -1):
            balls._bb_quarter(p, rows, corner, sx, sz, radius, centre, steps)
        balls._bb_equator(p, rows, corner, sx, radius, centre)
    for sz in (1, -1):
        for k in range(steps):
            points = [corner(k / steps, top, 1, sz), corner((k + 1) / steps, top, 1, sz), corner((k + 1) / steps, top, -1, sz),
                      corner(k / steps, top, -1, sz)]
            balls._sphere_face(p, BLACK, points, radius, centre)
    for f in (0, 1):
        points = [corner(f, top, 1, 1), corner(f, top, -1, 1), corner(f, top, -1, -1), corner(f, top, 1, -1)]
        balls._sphere_face(p, BLACK, points, radius, centre)
    balls.exact(p, 0.245, 0.245, 0.245)
    return p


def light_soccerball():
    """The same 12 black pentagons and 20 white hexagons as fresh_balls' soccer ball, each a flat fan to its middle, no seam bands."""
    p = school.Prop("GS_Soccerball_01")
    radius, phi = 0.11, (1 + 5 ** 0.5) / 2
    centre = Vector((0, 0, radius))
    ico = [Vector(v) for a in (-1, 1) for b in (-phi, phi) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    edge = min((ico[0] - q).length for q in ico[1:])
    near = [[j for j, q in enumerate(ico) if abs((v - q).length - edge) < 1e-4] for v in ico]

    def third(i, j):
        return ((ico[i] * 2 + ico[j]) / 3).normalized()
    for colour, keys in balls._soccer_panels(ico, near, third):
        ring = [third(*k) for k in keys]
        middle = sum(ring, Vector()).normalized()
        for a, b in zip(ring, ring[1:] + ring[:1]):
            balls._sphere_face(p, colour, [middle, a, b], radius, centre)
    balls.exact(p, 0.22, 0.22, 0.22)
    return p


def light_volleyball():
    """fresh_balls' volleyball as six sides of three panels, each side lying across its neighbors, on a coarser grid without seams."""
    p = school.Prop("GS_Volleyball_01")
    radius = 0.1065
    centre = Vector((0, 0, radius))
    cuts = (-1, -1 / 3, 0, 1 / 3, 1)

    def at(face, a, b):
        axis, sign = face // 2, 1 if face % 2 else -1
        v = [0.0, 0.0, 0.0]
        v[axis] = sign
        v[(axis + 1) % 3] = tan(a * pi / 4)
        v[(axis + 2) % 3] = tan(b * pi / 4)
        return Vector(v).normalized()
    for face in range(6):
        for i, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
            colour = "label_blue" if i in (1, 2) else YELLOW
            for v0, v1 in zip(cuts, cuts[1:]):
                balls._sphere_face(p, colour, [at(face, u0, v0), at(face, u1, v0), at(face, u1, v1), at(face, u0, v1)], radius, centre)
    balls.exact(p, 0.213, 0.213, 0.213)
    return p


BALLS = {BASKET: (light_basketball, 0.1225), VOLLEY: (light_volleyball, 0.1065), SOCCER: (light_soccerball, 0.11)}


class _Verts:
    """What the ball's finishing hook (balls.exact) reads: a mesh with all the ball's corners."""

    def __init__(self, verts):
        self.data = self
        self.vertices = verts


def put_ball(p, kind, at, turn=(0.0, 0.0, 0.0)):
    """The site's ball `kind` with its middle at `at`, turned by `turn` degrees."""
    build, radius = BALLS[kind]
    ball = build()
    ball.post(_Verts([v for bm in ball.parts.values() for v in bm.verts]))
    move = (Matrix.Translation(Vector(at)) @ Matrix.Rotation(radians(turn[2]), 4, "Z") @ Matrix.Rotation(radians(turn[1]), 4, "Y")
            @ Matrix.Rotation(radians(turn[0]), 4, "X") @ Matrix.Translation((0, 0, -radius)))
    for colour, bm in ball.parts.items():
        bmesh.ops.transform(bm, matrix=move, verts=bm.verts)
        mesh = bpy.data.meshes.new("ball")
        bm.to_mesh(mesh)
        p._bm(colour).from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
        bm.free()


def _rest_height(x, y, radius, floor, placed, sink):
    z = floor + radius
    for other, r in placed:
        flat = (x - other.x) ** 2 + (y - other.y) ** 2
        reach = (radius + r - sink) ** 2
        if flat < reach:
            z = max(z, other.z + sqrt(reach - flat))
    return z


def pile(radii, half_x, half_y, floor, seed=3, sink=0.0):
    """Where balls of these radii come to rest, dropped one after another into a box: [(middle, radius)], none inside another."""
    # seeded modeling variation, not security
    rng = random.Random(seed)  # NOSONAR
    placed = []
    for radius in radii:
        best = None
        for _ in range(500):
            x = rng.uniform(radius - half_x, half_x - radius)          # NOSONAR
            y = rng.uniform(radius - half_y, half_y - radius)          # NOSONAR
            z = _rest_height(x, y, radius, floor, placed, sink)
            if best is None or z < best.z:
                best = Vector((x, y, z))
        placed.append((best, radius))
    return placed


# ---- mats -------------------------------------------------------------------------------------------------------------------

def _soft_slab(p, colour, x0, x1, y0, y1, z0, z1, bevel=0.012, corner=0.03):
    """A padded slab seen from above: rounded corners, soft top and bottom edges."""
    def ring(inset, z):
        outline = kit.rrect(x0 + inset, x1 - inset, y0 + inset, y1 - inset, max(corner - inset, 0.005), seg=1)
        return kit.ring("z", z, outline)
    kit.skin(p, [ring(bevel, z0), ring(0, z0 + bevel), ring(0, z1 - bevel), ring(bevel, z1)], [colour] * 5)


def _rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _panel(p, colour, x0, x1, z0, strips):
    """One 5 cm panel of a folding mat; `strips` are the x of hook strips cut into its top."""
    _soft_slab(p, colour, x0, x1, -0.6, 0.6, z0, z0 + 0.05)
    marks = [(BLACK, _rect(x - 0.035, x + 0.035, -0.56, 0.56)) for x in strips]
    if marks:
        paint_on(p, colour, marks, view=(0, 0, 1), where=lambda c: c.z > z0 + 0.045)


@piece("GymMat01")
def folding_mat():
    """Four panels side by side, a fold seam between each two, hook strips at both ends."""
    p = school.Prop("SL_GymMat_01")
    for i in range(4):
        x0 = -1.2 + 0.6 * i
        strips = {0: [-1.14], 3: [1.14]}.get(i, [])
        _panel(p, BLUE, x0 + 0.004, x0 + 0.596, 0.0, strips)
    for x in (-0.6, 0.0, 0.6):
        slab(p, "navy", (x - 0.012, -0.585, 0.012), (x + 0.012, 0.585, 0.04), axis="y", r=0.006, bev=0.004)
    for y in (-0.3, 0.3):
        for x in (-1.205, 1.205):
            slab(p, BLACK, (x - 0.012, y - 0.08, 0.014), (x + 0.012, y + 0.08, 0.036), r=0.008, bev=0.004)
    return p


@piece("GymMat02")
def folded_mat():
    """The same four panels folded in a zigzag: each joined to the next by its fold seam, by turns on the right and the left."""
    p = school.Prop("SL_GymMat_02")
    for i in range(4):
        _panel(p, RED, -0.3 + 0.004, 0.3 - 0.004, 0.052 * i, [-0.24] if i == 3 else [])
    for i in range(3):
        side = 1 if i % 2 == 0 else -1
        x = side * 0.298
        z = 0.052 * i + 0.025
        outline = [(x - side * 0.012, z - 0.014), (x + side * 0.004, z - 0.014), (x + side * 0.02, z + 0.012),
                   (x + side * 0.02, z + 0.04), (x + side * 0.004, z + 0.066), (x - side * 0.012, z + 0.066)]
        lib.prism(p, "barn_red", outline, -0.585, 0.585, bevel=0.004, plane="y")
    for y in (-0.3, 0.3):
        slab(p, BLACK, (-0.309, y - 0.08, 0.17), (-0.285, y + 0.08, 0.192), r=0.008, bev=0.004)
    return p


@piece("GymMat03")
def crash_mat():
    """A thick landing mat: gray slip-proof base, deep green cover with yellow bands cut into its top, three handles on each long side."""
    p = school.Prop("SL_GymMat_03")
    _soft_slab(p, "fabric_grey", -1.19, 1.19, -0.74, 0.74, 0.0, 0.05, bevel=0.012, corner=0.06)
    _soft_slab(p, GREEN, -1.2, 1.2, -0.75, 0.75, 0.035, 0.30, bevel=0.05, corner=0.09)
    marks = [(YELLOW, _rect(x - 0.05, x + 0.05, -0.70, 0.70)) for x in (-0.62, 0.62)]
    paint_on(p, GREEN, marks, view=(0, 0, 1), where=lambda c: c.z > 0.29)
    for x in (-0.75, 0.0, 0.75):
        for s in (-1, 1):
            lib.sweep(p, BLACK, [(x - 0.11, s * 0.74, 0.17), (x - 0.08, s * 0.775, 0.17), (x + 0.08, s * 0.775, 0.17),
                                   (x + 0.11, s * 0.74, 0.17)], 0.013, n=6)
    return p


@piece("GymMat04")
def wall_pad():
    """A wall pad: wooden backing board with screwed flanges above and below, rounded vinyl padding, two stitched seams."""
    p = school.Prop("SL_GymMat_04")
    slab(p, "wood_light", (-0.3, -0.014, -0.9), (0.3, 0.0, 0.9), axis="y", r=0.008, bev=0.003)

    def ring(inset, y):
        return kit.ring("y", y, kit.rrect(-0.3 + inset, 0.3 - inset, -0.84 + inset, 0.84 - inset, 0.035, seg=2))
    kit.skin(p, [ring(0.002, -0.01), ring(0, -0.028), ring(0.008, -0.043), ring(0.025, -0.05)], [BLUE] * 5)
    marks = [("navy", _rect(-0.27, 0.27, z - 0.008, z + 0.008)) for z in (-0.28, 0.28)]
    paint_on(p, BLUE, marks, view=(0, -1, 0), where=lambda c: c.y < -0.048)
    for x in (-0.22, 0.0, 0.22):
        for z in (-0.87, 0.87):
            school.screw(p, (x, -0.014, z), "y", radius=0.012, depth=0.008)
    return p


def _spiral(turns, inner, pitch, thick, steps=14):
    """The cross section (y, z) of a rolled sheet: along the outer face outward, then back along the inner face."""
    count = int(turns * steps)
    outer, under = [], []
    for k in range(count + 1):
        a = 2 * pi * k / steps - pi / 2 - 2 * pi * turns
        r = inner + pitch * k / steps
        outer.append(((r + thick) * cos(a), (r + thick) * sin(a)))
        under.append((r * cos(a), r * sin(a)))
    return under, outer


@piece("GymMat05")
def rolled_mat():
    """A wrestling mat rolled up: a real spiral of sheet seen at both ends, red inside face, two buckled straps."""
    p = school.Prop("SL_GymMat_05")
    turns, inner, pitch, thick = 3.5, 0.07, 0.066, 0.058
    under, outer = _spiral(turns, inner, pitch, thick)
    low = min(z for _, z in outer)
    half = 1.0
    for k in range(len(under) - 1):
        ring = [under[k], outer[k], outer[k + 1], under[k + 1]]
        a = [Vector((-half, y, z - low)) for y, z in ring]
        b = [Vector((half, y, z - low)) for y, z in ring]
        middle = sum(a + b, Vector()) / 8
        p.poly(YELLOW, [a[1], a[2], b[2], b[1]], away_from=middle)
        p.poly(RED, [a[0], a[3], b[3], b[0]], away_from=middle)
        p.poly(YELLOW, a, away_from=middle)
        p.poly(YELLOW, b, away_from=middle)
    for k, facing in ((0, -1), (len(under) - 1, 1)):
        near = k - facing
        end = [Vector((x, y, z - low)) for x, (y, z) in ((-half, under[k]), (-half, outer[k]), (half, outer[k]), (half, under[k]))]
        back = Vector((0, under[near][0], under[near][1] - low))
        p.poly(YELLOW, end, away_from=back)
    _mat_straps(p, outer, low)
    return p


def _mat_straps(p, outer, low, steps=14):
    """Two straps round the last turn of the roll, each a closed band with a buckle."""
    last = outer[-(steps + 1):-1]
    for x in (-0.6, 0.6):
        rings = [[(x + dx, y * grow, max(z * grow - low, 0.0005)) for dx, grow in
                  ((-0.035, 0.985), (0.035, 0.985), (0.035, 1.02), (-0.035, 1.02))] for y, z in last]
        lib.skin(p, BLACK, rings, cap=False, wrap=True)
        y, z = min(last, key=lambda q: q[0])
        front = (x, y * 1.02, z * 1.02 - low)
        slab(p, GALV, (x - 0.045, front[1] - 0.012, front[2] - 0.035), (x + 0.045, front[1] + 0.008, front[2] + 0.035),
             axis="y", r=0.008, bev=0.003)


# ---- ball carts and rack ---------------------------------------------------------------------------------------------------

def _ball_height(rail_z, offset, ball_r, rail_r):
    """The height of a ball resting on two rails `offset` to each side of it."""
    return rail_z + sqrt((ball_r + rail_r) ** 2 - offset ** 2) - SINK


def _cart_end(p, x):
    loop = [(x, -0.22, 0.13), (x, -0.22, 0.95), (x, -0.16, 1.0), (x, 0.16, 1.0), (x, 0.22, 0.95), (x, 0.22, 0.13)]
    school.bent_tube(p, BLUE, loop, 0.017, bend=0.05, closed=True)
    for y in (-0.22, 0.22):
        school.caster(p, x, y, 0.135, radius=0.05, yaw=25 if x > 0 else -20)


@piece("BallCart01")
def ball_cart():
    """Two tube end frames on four casters; three shelves of two carrying rails and two guard rails; three basketballs, three soccer
    balls and three volleyballs resting on the rails."""
    p = school.Prop("SL_BallCart_01")
    for x in (-0.53, 0.53):
        _cart_end(p, x)
    rail_r, offset = 0.012, 0.085
    for row, (kind, rail_z) in enumerate(((VOLLEY, 0.17), (SOCCER, 0.45), (BASKET, 0.73))):
        height = _ball_height(rail_z, offset, BALLS[kind][1], rail_r)
        for s in (-1, 1):
            rod(p, GALV, (-0.53, s * offset, rail_z), (0.53, s * offset, rail_z), rail_r, n=6)
            rod(p, GALV, (-0.53, s * 0.175, height), (0.53, s * 0.175, height), 0.01, n=6)
        for x in (-0.53, 0.53):
            for z in (rail_z, height):
                rod(p, BLUE, (x, -0.22, z), (x, 0.22, z), 0.012)
        for k, x in enumerate((-0.33, 0.0, 0.33)):
            put_ball(p, kind, (x, 0.0, height), turn=(17 * k + 11 * row, 40 * k, 25 * row + 31 * k))
    return p


def _cage_walls(p, half_x, half_y, low, high):
    for z in (low, high):
        school.bent_tube(p, BLUE, [(-half_x, -half_y, z), (half_x, -half_y, z), (half_x, half_y, z), (-half_x, half_y, z)],
                         0.016, bend=0.03, closed=True)
    for i in range(12):
        x = -half_x + 0.04 + i * (2 * half_x - 0.08) / 11
        for y in (-half_y, half_y):
            rod(p, GALV, (x, y, low), (x, y, high), 0.006, n=4)
    for j in range(1, 5):
        y = -half_y + j * 2 * half_y / 5
        for x in (-half_x, half_x):
            rod(p, GALV, (x, y, low), (x, y, high), 0.006, n=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(p, BLUE, (sx * half_x, sy * half_y, 0.12), (sx * half_x, sy * half_y, high), 0.018)
            school.caster(p, sx * (half_x - 0.01), sy * (half_y - 0.01), 0.14, radius=0.055, yaw=30 * sx)


def _cage_lid(p, half_x, half_y, z):
    school.bent_tube(p, RED, [(-half_x, -half_y, z), (half_x, -half_y, z), (half_x, half_y, z), (-half_x, half_y, z)],
                     0.014, bend=0.03, closed=True)
    for i in range(1, 9):
        x = -half_x + i * 2 * half_x / 9
        rod(p, RED, (x, -half_y, z), (x, half_y, z), 0.006, n=4)
    rod(p, RED, (-half_x, 0, z), (half_x, 0, z), 0.007, n=4)
    for x in (-0.3, 0.3):
        kit.disc(p, DARK, (x, half_y, z), 0.022, 0.07, n=8, axis="x")
    slab(p, DARK, (-0.06, -half_y - 0.035, z - 0.014), (0.06, -half_y + 0.01, z + 0.014), r=0.008, bev=0.004)


@piece("BallCart02")
def caged_cart():
    """A barred cage on casters with a solid floor tray; nine balls heaped in it; `Lid`, a barred frame hinged along the back."""
    p = school.Prop("SL_BallCart_02")
    half_x, half_y, low, high = 0.53, 0.26, 0.2, 0.9
    _cage_walls(p, half_x, half_y, low, high)
    slab(p, "office_dark", (-half_x, -half_y, low - 0.012), (half_x, half_y, low + 0.012), r=0.03)
    kinds = [BASKET, SOCCER, VOLLEY] * 3
    spots = pile([BALLS[k][1] for k in kinds], half_x - 0.008, half_y - 0.008, low + 0.012 - SINK, sink=2 * SINK)
    for i, (kind, (at, _)) in enumerate(zip(kinds, spots)):
        put_ball(p, kind, at, turn=(37 * i, 53 * i, 19 * i))
    with p.part("Lid", pivot=(0, half_y, high + 0.028), kind="hinge", axis="x", limit=-100):
        _cage_lid(p, half_x, half_y, high + 0.028)
    return p


def _rack_side(p, x):
    slab(p, DARK, (x - 0.035, -0.014, -0.40), (x + 0.035, 0.0, 0.32), axis="y", r=0.012, bev=0.004)
    for z in (-0.35, 0.27):
        school.screw(p, (x, -0.014, z), "y", radius=0.012, depth=0.008)
    for z in (-0.31, 0.05):
        rod(p, BLUE, (x, -0.008, z), (x, -0.275, z), 0.017)
        rod(p, BLUE, (x, -0.008, z - 0.08), (x, -0.20, z), 0.012)


@piece("BallRack01")
def ball_rack():
    """Two wall plates with arms; on each of two tiers two rails carry three basketballs."""
    p = school.Prop("SL_BallRack_01")
    for x in (-0.50, 0.50):
        _rack_side(p, x)
    rail_r, middle, offset = 0.012, -0.165, 0.092
    for tier, rail_z in enumerate((-0.31, 0.05)):
        for s in (-1, 1):
            rod(p, GALV, (-0.54, middle + s * offset, rail_z + 0.014), (0.54, middle + s * offset, rail_z + 0.014), rail_r)
        height = _ball_height(rail_z + 0.014, offset, 0.1225, rail_r)
        for k, x in enumerate((-0.30, 0.0, 0.30)):
            put_ball(p, BASKET, (x, middle, height), turn=(23 * k + 40 * tier, 15 * k, 50 * k + 20 * tier))
    return p


# ---- peg racks: hoops, jump ropes, pinnies ---------------------------------------------------------------------------------------

def _peg_rail(p, half, z, pegs, reach):
    """A screwed wooden wall rail with pegs that end in a knob; returns nothing, the pegs' tops are at z + 0.012."""
    slab(p, "wood_light", (-half, -0.03, z - 0.05), (half, 0.0, z + 0.05), axis="x", r=0.012)
    for x in (-half + 0.05, half - 0.05):
        school.screw(p, (x, -0.03, z), "y", radius=0.012, depth=0.008)
    for x in pegs:
        rod(p, DARK, (x, -0.02, z), (x, -reach, z), 0.012, n=8)
        kit.disc(p, DARK, (x, -reach, z), 0.019, 0.018, n=8, axis="y")


@piece("Hoops01")
def hoops():
    """A peg rail; six plastic hoops hung two to a peg, the pegs' hoops one in front of the other."""
    p = school.Prop("SL_Hoops_01")
    pegs, rail_z, ring_r, tube_r = (-0.45, 0.0, 0.45), 0.32, 0.34, 0.013
    _peg_rail(p, 0.6, rail_z, pegs, 0.21)
    hang, reach = rail_z + 0.012 - 0.001, ring_r - tube_r
    hung = ((RED, pegs[0], -0.050), (BLUE, pegs[1], -0.110), (YELLOW, pegs[2], -0.170))
    for colour, x, y in hung:
        for swing, back in ((-0.10, 0.0), (0.09, 0.028)):
            cx, cz = x + reach * sin(swing), hang - reach * cos(swing)
            ring = [(cx + ring_r * sin(2 * pi * k / 24), y - back, cz + ring_r * cos(2 * pi * k / 24)) for k in range(24)]
            lib.sweep(p, colour, ring, tube_r, n=6, closed=True)
    return p


def _jump_rope(p, colour, x, peg_z, drop):
    """A rope doubled over its peg: a handle hangs at each end, the two loops of the bight hang between."""
    top = peg_z + 0.018
    low = peg_z - drop
    path = [(x - 0.055, -0.052, low + 0.17), (x - 0.04, -0.055, peg_z - 0.05), (x - 0.008, -0.055, top), (x + 0.02, -0.058, top - 0.01),
            (x + 0.032, -0.064, peg_z - 0.2), (x + 0.028, -0.07, low + 0.04), (x, -0.072, low), (x - 0.028, -0.07, low + 0.04),
            (x - 0.022, -0.082, peg_z - 0.2), (x - 0.008, -0.085, top - 0.004), (x + 0.012, -0.085, top), (x + 0.04, -0.082, peg_z - 0.05),
            (x + 0.058, -0.078, low + 0.25)]
    lib.sweep(p, colour, path, 0.0085, n=5)
    for end in (path[0], path[-1]):
        hx, hy, hz = end
        lib.lathe(p, BLACK, [(hz - 0.14, 0.012), (hz - 0.125, 0.018), (hz - 0.03, 0.015), (hz - 0.012, 0.02), (hz + 0.008, 0.012)],
                  centre=(hx, hy), n=8)


@piece("JumpRopes01")
def jump_ropes():
    """A peg rail with four jump ropes doubled over the pegs, their black handles hanging."""
    p = school.Prop("SL_JumpRopes_01")
    pegs, rail_z = (-0.33, -0.11, 0.11, 0.33), 0.38
    _peg_rail(p, 0.45, rail_z, pegs, 0.115)
    for i, x in enumerate(pegs):
        _jump_rope(p, RED if i % 2 == 0 else BLUE, x, rail_z, 0.78 - 0.05 * (i % 3))
    return p


def _bib(p, colour, x, peg_z, y):
    """A mesh bib hung by its neck: the peg goes through the neck opening, small holes make the mesh."""
    top = peg_z + 0.012 + 0.03
    half = [(0.075, -0.64), (0.205, -0.625), (0.215, -0.34), (0.15, -0.29), (0.125, -0.19), (0.135, -0.03), (0.095, 0.0)]
    outline = half + [(-u, v) for u, v in half[::-1]]
    outline = [(x + u, top + v) for u, v in outline]
    holes = [(None, kit.oval(x, top - 0.085, 0.062, 0.055, n=12))]
    for row in range(4):
        for column in range(4 - row % 2):
            u = -0.105 + 0.07 * column + 0.035 * (row % 2)
            holes.append((None, kit.oval(x + u, top - 0.36 - 0.065 * row, 0.014, 0.014, n=4)))
    kit.painted(p, colour, outline, holes, lambda u, v: (u, y + 0.006 * sin((u - x) * 28) * min(1.0, (top - v) * 3), v), (0, -1, 0),
                depth=(0, 0.007, 0))


@piece("Pinnies01")
def pinnies():
    """A peg rail with four team pinnies hung by their neck openings."""
    p = school.Prop("SL_Pinnies_01")
    pegs, rail_z = (-0.69, -0.23, 0.23, 0.69), 0.30
    _peg_rail(p, 0.9, rail_z, pegs, 0.10)
    for x, colour in zip(pegs, (RED, YELLOW, GREEN, RED)):
        _bib(p, colour, x, rail_z, -0.065)
    return p


# ---- small things ---------------------------------------------------------------------------------------------------------

@piece("Whistle01")
def whistle():
    """A referee's whistle lying on its side: round pea chamber, flat mouthpiece, window, ring and a lanyard looped on the floor."""
    p = school.Prop("SL_Whistle_01")
    kit.disc(p, GALV, (0, 0, 0.012), 0.02, 0.024, n=14, axis="z")
    slab(p, GALV, (-0.055, -0.02, 0.001), (0.004, -0.001, 0.023), r=0.004, bev=0.002)
    paint_on(p, GALV, [(BLACK, _rect(-0.02, -0.004, -0.018, -0.006))], view=(0, 0, 1), where=lambda c: c.z > 0.021)
    slab(p, BLACK, (-0.059, -0.018, 0.005), (-0.052, -0.003, 0.019), r=0.002, bev=0.001)
    eye = [(0.022 + 0.008 * cos(2 * pi * k / 10), 0.008 * sin(2 * pi * k / 10), 0.01) for k in range(10)]
    lib.sweep(p, DARK, eye, 0.0028, n=5, closed=True)
    loop = [(0.029, 0.002, 0.008), (0.055, 0.02, 0.005), (0.085, 0.065, 0.005), (0.06, 0.11, 0.005), (-0.01, 0.12, 0.005),
            (-0.085, 0.095, 0.005), (-0.095, 0.05, 0.005), (-0.05, 0.028, 0.005), (0.01, 0.04, 0.005), (0.055, 0.02, 0.009),
            (0.07, -0.012, 0.005), (0.05, -0.025, 0.005), (0.029, -0.002, 0.008)]
    lib.sweep(p, RED, school.round_path(loop, 0.02, seg=2), 0.0045, n=5)
    slab(p, BLACK, (0.046, 0.012, 0.0), (0.064, 0.028, 0.016), r=0.004, bev=0.002)
    return p


CONE_HIGH, CONE_STEP = 0.30, 0.052


def _cone(p, colour, z):
    """A marker cone with an open square foot, so that the next one sits down over it."""
    outer = kit.rrect(-0.12, 0.12, -0.12, 0.12, 0.025, seg=2)
    hole = kit.oval(0, 0, 0.071, 0.071, n=len(outer))
    start = min(range(len(hole)), key=lambda k: (hole[k][0] - 0.05) ** 2 + (hole[k][1] + 0.05) ** 2)
    hole = hole[start:] + hole[:start]
    kit.skin(p, [kit.ring("z", z, outer), kit.ring("z", z + 0.018, outer), kit.ring("z", z + 0.018, hole), kit.ring("z", z, hole)],
             colour, loop=True)

    def radius(h):
        return 0.078 + (0.022 - 0.078) * (h - 0.03) / 0.27
    lib.lathe(p, colour, [(z + 0.012, 0.085), (z + 0.03, 0.078), (z + CONE_HIGH, 0.022), (z + CONE_HIGH, 0.015),
                          (z + 0.014, 0.0705)], n=14, wrap=True)
    for z0, z1 in ((0.13, 0.175), (0.21, 0.235)):
        lib.lathe(p, "label_white", [(z + z0, radius(z0) + 0.0015), (z + z1, radius(z1) + 0.0015), (z + z1, radius(z1) - 0.002),
                                     (z + z0, radius(z0) - 0.002)], n=14, wrap=True)


@piece("Cones01")
def cones():
    """Five marker cones stacked, each sitting over the one under it, in four colors."""
    p = school.Prop("SL_Cones_01")
    for i, colour in enumerate(("food_orange", YELLOW, GREEN, BLUE, "food_orange")):
        _cone(p, colour, CONE_STEP * i)
    return p


@piece("ScooterBoard01")
def scooter_board():
    """A square molded seat board with rounded corners and two real hand slots, on four swivel casters."""
    p = school.Prop("SL_ScooterBoard_01")
    outline = kit.rrect(-0.2, 0.2, -0.2, 0.2, 0.06, seg=3)
    slots = [(None, kit.rrect(x - 0.02, x + 0.02, -0.08, 0.08, 0.019, seg=2)) for x in (-0.145, 0.145)]
    kit.painted(p, RED, outline, slots, lambda u, v: (u, v, 0.108), (0, 0, 1), depth=(0, 0, -0.03))
    for x in (-0.12, 0.12):
        for y in (-0.13, 0.13):
            slab(p, DARK, (x - 0.04, y - 0.04, 0.072), (x + 0.04, y + 0.04, 0.084), r=0.008, bev=0.003)
    for i, (x, y) in enumerate(((-0.12, -0.13), (0.12, -0.13), (-0.12, 0.13), (0.12, 0.13))):
        school.caster(p, x, y, 0.078, radius=0.03, yaw=35 * i - 40)
    return p


def _ball_of_panels(p, centre, radius, colour_of, around=20, levels=10, flat=0.0):
    """A ball of `around` x `levels` faces colored by colour_of(column, level); `flat` presses its bottom."""
    centre = Vector(centre)

    def point(i, j):
        a, b = 2 * pi * i / around, -pi / 2 + pi * j / levels
        q = Vector((cos(b) * cos(a), cos(b) * sin(a), max(sin(b), -1.0 + flat)))
        return centre + q * radius
    for j in range(levels):
        for i in range(around):
            corners = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
            if j == 0:
                corners = corners[1:]
            elif j == levels - 1:
                corners = corners[:3]
            p.poly(colour_of(i, j), corners, away_from=centre)


@piece("MedicineBall01")
def medicine_ball():
    """A heavy leather ball, 0.32 across: eight panels with dark stitched seams and a colored weight band, pressed flat where it rests."""
    p = school.Prop("SL_MedicineBall_01")
    radius, flat = 0.16, 0.06

    def colour(i, j):
        if j in (5, 6):
            return RED
        return "dark_brown" if i % 4 == 0 else "leather_brown"
    _ball_of_panels(p, (0, 0, radius * (1 - flat)), radius, colour, around=32, levels=12, flat=flat)
    return p


FOAM = 0.089


def _foam_ball(p, colour, at):
    for tri in balls._geodesic(2):
        p.poly(colour, [at + q * FOAM for q in tri], away_from=at)


CORD_R, NET_CLEAR, NET_FOOT = 0.0045, 0.0055, 0.0045


def _tight_pack():
    """Seven foam balls: three on the floor touching, three in the hollows above them turned 60 degrees, one on top."""
    reach = 2 * (FOAM - 1.75 * SINK)          # faceted balls only meet when pressed into one another
    out = reach / sqrt(3)
    rise = sqrt(reach ** 2 - out ** 2)
    low = FOAM + CORD_R * 2
    spots = [Vector((out * cos(a), out * sin(a), low + rise * layer))
             for layer in (0, 1) for a in (2 * pi * k / 3 + layer * pi / 3 for k in range(3))]
    return [*spots, Vector((0, 0, low + rise * 2))], out


def _teardrop(spots, out, neck):
    """The net's profile as (reach, height) from the knot to the neck: the tight convex line outside every ball, turned round."""
    points = [(0.02, NET_FOOT), (0.028, neck)]
    size = FOAM + NET_CLEAR
    for z in sorted({round(at.z, 4) for at in spots}):
        off = out if any(abs(at.z - z) < 1e-3 and at.xy.length > 1e-3 for at in spots) else 0.0
        for k in range(-8, 9):
            a = k * pi / 18
            points.append((off + size * cos(a), max(z + size * sin(a), NET_FOOT)))
    line = []
    for r, z in sorted(points, key=lambda q: (q[1], q[0])):
        while len(line) > 1 and _turns_in(line[-2], line[-1], (r, z)):
            line.pop()
        line.append((r, z))
    return line


def _turns_in(a, b, c):
    """Whether b lies on or inside the straight line from a to c (seen as reach over height)."""
    return (b[0] - a[0]) * (c[1] - a[1]) <= (c[0] - a[0]) * (b[1] - a[1])


def _reach_at(line, z):
    for (r0, z0), (r1, z1) in zip(line, line[1:]):
        if z0 <= z <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return line[-1][0]


def _thinned(line, spacing=0.028):
    """The profile with points closer than `spacing` to the last one kept left out."""
    kept = [line[0]]
    for r, z in line[1:-1]:
        if sqrt((r - kept[-1][0]) ** 2 + (z - kept[-1][1]) ** 2) >= spacing:
            kept.append((r, z))
    return [*kept, line[-1]]


def _bag_net(p, spots, out):
    """Twelve cords from the neck ring over the pack to a knot below, six level rings, the drawstring and a carrying loop."""
    top = max(at.z for at in spots) + FOAM
    neck = top + 0.11
    line = _thinned(_teardrop(spots, out, neck))
    turns = [(cos(2 * pi * i / 12), sin(2 * pi * i / 12)) for i in range(12)]
    for c, s in turns:
        lib.sweep(p, CORD, [(0, 0, NET_FOOT), *((c * r, s * r, z) for r, z in line)], CORD_R, n=3)
    for k in range(1, 7):
        z = NET_FOOT + (top - NET_FOOT) * k / 7
        r = _reach_at(line, z)
        lib.sweep(p, CORD, [(c * r, s * r, z) for c, s in turns], CORD_R * 0.8, n=3, closed=True)
    lib.lathe(p, CORD, [(0.0, 0.012), (NET_FOOT, 0.024), (NET_FOOT + 0.008, 0.012)], n=8)
    for z, r in ((neck - 0.015, 0.033), (neck + 0.008, 0.03)):
        ring = [(r * cos(2 * pi * k / 10), r * sin(2 * pi * k / 10), z) for k in range(10)]
        lib.sweep(p, BLACK, ring, 0.009, n=5, closed=True)
    handle = [(-0.028, 0, neck + 0.005), (-0.065, 0, neck + 0.07), (0, 0, neck + 0.1), (0.065, 0, neck + 0.07), (0.028, 0, neck + 0.005)]
    lib.sweep(p, BLACK, school.round_path(handle, 0.05), 0.008, n=6)


@piece("Dodgeballs01")
def dodgeballs():
    """Seven foam balls packed tight (three, three, one) in a teardrop net of cords with a drawstring neck and a carrying loop."""
    p = school.Prop("SL_Dodgeballs_01")
    spots, out = _tight_pack()
    for i, at in enumerate(spots):
        _foam_ball(p, (RED, BLUE, GREEN)[i % 3], at)
    _bag_net(p, spots, out)
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
