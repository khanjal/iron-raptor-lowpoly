"""Cafeteria pieces besides the open folding table: tables, serving line, trays, cooler and crates, kitchen equipment, wall pieces.

Run:  blender --python art/scripts/school_canteen_more.py
Sizes are in docs/assets/briefs/school.md. Front is -Y (the customer side of the serving line).

The serving line: ServingCounter_01..04 share one cross-section so that sections butt together with flush ends.
  body       y -0.235..0.425, z 0.10..0.86, on a recessed kick
  countertop top at z 0.90, 4 cm thick, y -0.255..0.425, stainless
  tray rail  three tubes at z 0.80, y -0.425..-0.265, on brackets under the countertop
  guard      posts at y -0.20; a clear pane from (y -0.245, z 1.07) leaning back to (y -0.11, z 1.33), a shelf to y 0.06 at z 1.35
A section is 1.50 long and ends exactly at x = +-0.75; the corner piece is square and turns the same rail round its outer corner.

Each builder's docstring lists its parts, sizes and what they touch.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as decor
import school_canteen as canteen
import school_lib as school
from mathutils import Matrix, Vector

# colors
STEEL, DARK, BLACK, RUBBER, GLASS = "metal_galv", "metal_dark", "black", "rubber", "clear_glass"
WHITE, CREAM, PORCELAIN, ICE, LABEL = "enamel_white", "enamel_cream", "porcelain", "egg_white", "label_white"
RED, ORANGE, YELLOW, GREEN, TEAL, BLUE = "label_red", "food_orange", "paint_yellow", "plant_green", "trailer_teal", "label_blue"
PEA, CORN, MEAT, BREAD, BERRY, APPLE = "apple_green", "corn_cob", "meat_red", "crust", "berry_red", "apple_green"
MASH, CHEESE, SAUCE, TRAY_A, TRAY_B = "dough", "cheese_cut", "barn_red", "fabric_red", "straw"
FRONT, KICK, TOP_STEEL = TEAL, "office_dark", STEEL
SHELF = "office_grey"
CRATE_SIDE, CRATE_MIDDLE = "barn_red", "truck_blue"
X_AXIS, Y_AXIS, Z_AXIS = "x", "y", "z"
C_GLOW_GREEN = "glow_green"
C_HINGE = "hinge"
C_LADLE = "ladle"
C_OFFICE_DARK = "office_dark"
C_OFFICE_GREY = "office_grey"
C_PAPER = "paper"
C_SLOTTED = "slotted"
C_SPATULA = "spatula"
C_TILE_BLUE = "tile_blue"
C_WOOD_DARK = "wood_dark"
C_WOOD_LIGHT = "wood_light"
C_FABRIC_BLUE = "fabric_blue"

PIECES, piece = school.registry()


# ---- shared helpers -------------------------------------------------------------------------------------------------------------

def _tube(p, colour, points, radius, n=6, closed=False):
    school.lib.sweep(p, colour, points, radius, n=n, closed=closed)


def _box(p, colour, lo, hi, cut=0.0):
    school.block(p, colour, lo, hi, cut=cut)


def _disc(p, colour, at, radius, depth, axis=Z_AXIS, n=10):
    school.kit.disc(p, colour, at, radius, depth, n=n, axis=axis)


def _lathe(p, colour, profile, at=(0.0, 0.0), n=12, axis=Z_AXIS):
    school.lib.lathe(p, colour, profile, centre=at, axis=axis, n=n)


def _rect(x0, x1, y0, y1, radius=0.01, seg=1):
    return school.kit.rrect(x0, x1, y0, y1, radius, seg=seg)


def _moved(p, matrix, build):
    """Build in a scratch prop and put the result into `p` through `matrix`: for folded, tipped and tucked copies."""
    scratch = school.Prop("scratch")
    build(scratch)
    for colour, bm in scratch.parts.items():
        bm.transform(matrix)
        if matrix.determinant() < 0:
            for face in bm.faces:
                face.normal_flip()
        mesh = school.lib.bpy.data.meshes.new("moved")
        bm.to_mesh(mesh)
        p._bm(colour).from_mesh(mesh)
        school.lib.bpy.data.meshes.remove(mesh)
        bm.free()


def _at(x, y, z, turn=0.0):
    """A move to (x, y, z), turned `turn` degrees about the upright."""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z")


def _heap(p, colour, at, half, height, bumps=3):
    """A chunky heap of food `half` = (x, y) wide: a mound and lumps on it, resting on z = at[2]."""
    x, y, z = at
    hx, hy = half
    decor.blob(p, colour, (x, y, z + height * 0.25), (hx * 0.85, hy * 0.85, height * 0.55), n=8, rings=2)
    for k in range(bumps):
        a = 2 * pi * k / bumps + 0.6
        decor.blob(p, colour, (x + hx * 0.45 * cos(a), y + hy * 0.45 * sin(a), z + height * (0.45 + 0.035 * k)),
                   (hx * 0.36, hy * 0.36, height * 0.4), n=6, rings=2, rot=(0, 0, 40 * k))


def _ball(p, colour, at, radius, n=8, rings=3):
    decor.blob(p, colour, at, (radius, radius, radius * 0.95), n=n, rings=rings)


def _pan(p, colour, x, y, z_top, half, depth):
    """A hollow steam-table pan with a lip: its rim at z_top, `half` = (x, y) inside the lip, `depth` deep."""
    hx, hy = half

    def ring(inset, z):
        return [Vector((u, v, z)) for u, v in _rect(x - hx + inset, x + hx - inset, y - hy + inset, y + hy - inset, 0.025)]

    rings = [ring(0.012, z_top - depth), ring(0.004, z_top - 0.012), ring(0.0, z_top - 0.004), ring(-0.014, z_top - 0.002),
             ring(-0.014, z_top + 0.006), ring(0.008, z_top + 0.006), ring(0.02, z_top - depth + 0.008)]
    school.kit.skin(p, rings, colour)


def _ladle(p, at, lean, length=0.26, colour=STEEL):
    """A ladle standing in food: its bowl at `at`, the handle up and outward along `lean` = (x, y), a hook at its end."""
    base = Vector(at)
    way = Vector((lean[0], lean[1], 1.0)).normalized()
    end = base + way * length
    decor.blob(p, colour, at, (0.045, 0.045, 0.03), n=8, rings=2)
    side = Vector((lean[0], lean[1], 0)).normalized() * 0.035
    _tube(p, colour, [base, end, end + side, end + side - Vector((0, 0, 0.035))], 0.007, n=5)


def _four_casters(p, xs, ys, top_z, radius):
    for x in xs:
        for y in ys:
            school.caster(p, x, y, top_z, radius=radius, yaw=30 if x > 0 else -30)


def _carton(p, x, y, z, side=0.028, body=0.085, band=BLUE):
    """A half-pint milk carton (the shape of FD_MilkCarton_01): square body with a color band, gable roof and its fin."""
    def ring(hx, hy, zz):
        return [Vector((x + hx, y - hy, zz)), Vector((x + hx, y + hy, zz)), Vector((x - hx, y + hy, zz)), Vector((x - hx, y - hy, zz))]

    ridge = z + body + side * 0.75
    rings = [ring(side, side, z), ring(side, side, z + body * 0.22), ring(side, side, z + body * 0.68), ring(side, side, z + body),
             ring(side, 0.004, ridge), ring(side, 0.004, ridge + 0.014)]
    school.kit.skin(p, rings, [LABEL, band, LABEL, LABEL, LABEL, LABEL, LABEL])


# ---- lunch tables ---------------------------------------------------------------------------------------------------------------

FOLD_X, FOLD_Z, TUCK = 0.165, 0.19, 0.55
HALF = canteen.LENGTH / 2


def _fold(side, squash):
    """From the open half (x toward its end, z up) to the folded one: standing on its inner end, tops facing each other, the parts
    under the top squashed toward it by `squash` (the stool frames fold up)."""
    return Matrix(((0, 0, -side * squash, side * (FOLD_X + canteen.HEIGHT * squash)), (0, 1, 0, 0), (side, 0, 0, FOLD_Z), (0, 0, 0, 1)))


def _folded_top(q, side):
    inner, outer = side * canteen.SEAM, side * HALF
    school.laminate_top(q, ((inner + outer) / 2, 0.0), (abs(outer - inner), canteen.WIDTH), canteen.HEIGHT, thick=canteen.THICK,
                        top=canteen.TOP, edge=canteen.EDGE, under=canteen.UNDER, radius=0.03, band=0.018, seg=2)


def _folded_half(p, side):
    """One half standing: top, two rails, the stool pairs tucked against them and its end legs folded flat."""
    _moved(p, _fold(side, 1.0), lambda q: _folded_top(q, side))
    back = side * (FOLD_X + canteen.THICK)
    for y in (-canteen.RAIL_Y, canteen.RAIL_Y):
        _box(p, STEEL, (min(back, back + side * 0.04) - 0.001, y - 0.018, FOLD_Z + 0.03),
             (max(back, back + side * 0.04), y + 0.018, FOLD_Z + HALF - 0.08))
    for stool_x in canteen.STOOL_XS:
        _moved(p, _fold(side, TUCK), lambda q, at=side * stool_x: canteen._stool_pair(q, at))
    for y in (-canteen.LOW_Y, canteen.LOW_Y):
        low = side * (FOLD_X + (canteen.HEIGHT - canteen.LOW_Z) * TUCK)
        _tube(p, STEEL, [(low, y, FOLD_Z + 0.2), (low, y, FOLD_Z + 1.72)], 0.018)
        _tube(p, STEEL, [(back - side * 0.004, y, FOLD_Z + 0.2), (low, y, FOLD_Z + 0.2)], 0.016)    # welded to the top
        _tube(p, STEEL, [(back - side * 0.004, y, FOLD_Z + 1.72), (low, y, FOLD_Z + 1.72)], 0.016)    # welded to the top
    x = back + side * 0.06
    for y in (-0.33, 0.33):
        _tube(p, STEEL, [(x, y, FOLD_Z + 0.74), (x, y, FOLD_Z + 1.44)], 0.02)
        _disc(p, RUBBER, (x, y, FOLD_Z + 0.73), 0.032, 0.03)
    _tube(p, STEEL, [(x, -0.33, FOLD_Z + 1.43), (x, 0.33, FOLD_Z + 1.43)], 0.02)
    for y in (-canteen.RAIL_Y, canteen.RAIL_Y):
        _tube(p, STEEL, [(back + side * 0.02, y, FOLD_Z + 1.43), (x, y, FOLD_Z + 1.43)], 0.018)


def _folded_tower(p):
    """The base it stands and rolls on: two long side bars on four casters, two posts and the links into the halves."""
    for y in (-0.41, 0.41):
        _tube(p, STEEL, [(-0.4, y, 0.16), (0.4, y, 0.16)], 0.024)
        _tube(p, STEEL, [(0, y, 0.15), (0, y, 1.15)], 0.024)
        for s in (-1, 1):
            school.caster(p, s * 0.37, y, 0.145, radius=0.055, yaw=s * 90)
            _tube(p, STEEL, [(s * 0.3, y, 0.16), (0, y, 0.52)], 0.016)
            for z in (0.23, 1.12):
                _tube(p, DARK, [(0, y, z), (s * (FOLD_X + 0.02), y * 0.9, z)], 0.015)
        _disc(p, RUBBER, (0, y, 1.16), 0.032, 0.035)
    _tube(p, STEEL, [(0, -0.41, 0.16), (0, 0.41, 0.16)], 0.022)


@piece("LunchTable02")
def folded_table():
    """SL_LunchTable_02 (0.95 x 1.50 x 2.02): LunchTable_01 folded. Two halves standing on their inner ends, tops facing each
    other, twelve stools tucked outward, end legs flat, on the base with four casters; links join base and halves."""
    p = school.Prop("SL_LunchTable_02")
    for side in (-1, 1):
        _folded_half(p, side)
    _folded_tower(p)
    return p


def _seat(p, colour, x, y, radius=0.165, z=canteen.STOOL_Z):
    _lathe(p, colour, [(z - 0.045, radius - 0.016), (z - 0.016, radius), (z, radius - 0.015), (z - 0.007, radius * 0.55)],
           at=(x, y))


@piece("LunchTable03")
def round_table():
    """SL_LunchTable_03 (2.1 across x 0.74): round top 1.5 across on a column; four feet with glides; eight round stools at 0.43 on
    arms from the column."""
    p = school.Prop("SL_LunchTable_03")

    def circle(r):
        return [(r * cos(2 * pi * k / 28), r * sin(2 * pi * k / 28)) for k in range(28)]

    rings = [school.kit.ring(Z_AXIS, z, circle(r)) for z, r in ((0.705, 0.745), (0.71, 0.75), (0.735, 0.75), (0.74, 0.745),
                                                               (0.74, 0.725))]
    school.kit.skin(p, rings, [canteen.EDGE] * 4 + [canteen.UNDER, canteen.TOP])
    _tube(p, STEEL, [(0, 0, 0.1), (0, 0, 0.71)], 0.065, n=10)
    _disc(p, DARK, (0, 0, 0.69), 0.24, 0.035, n=12)
    for k in range(4):
        a = pi / 4 + pi / 2 * k
        foot = Vector((0.62 * cos(a), 0.62 * sin(a), 0.035))
        _tube(p, STEEL, [(0, 0, 0.16), foot], 0.028)
        school.glide(p, foot.x, foot.y, 0.04, 0.035)
    for k in range(8):
        a = 2 * pi * k / 8
        x, y = 0.9 * cos(a), 0.9 * sin(a)
        _tube(p, STEEL, [(0, 0, 0.24), (x * 0.82, y * 0.82, 0.24), (x, y, 0.3), (x, y, 0.4)], 0.02)
        _seat(p, "fabric_red", x, y)
    return p


@piece("LunchTable04")
def bench_table():
    """SL_LunchTable_04 (1.80 x 1.52 x 0.74): laminate top 1.8 x 0.76; a bench each side at 0.43; at each end one bent tube frame
    with glides carries top and benches; a stretcher between the ends."""
    p = school.Prop("SL_LunchTable_04")
    school.laminate_top(p, (0, 0), (1.8, 0.76), 0.74, thick=0.035, top="laminate", edge="dark_brown", under="wood_grey")
    for y in (-0.62, 0.62):
        school.laminate_top(p, (0, y), (1.8, 0.28), 0.43, thick=0.035, top="food_orange", edge="rust", radius=0.04, seg=2)
    for x in (-0.7, 0.7):
        for y in (-1, 1):
            _tube(p, STEEL, [(x, y * 0.72, 0.02), (x, y * 0.58, 0.38), (x, y * 0.3, 0.38), (x, y * 0.22, 0.71)], 0.024)
            school.glide(p, x, y * 0.72, 0.035, 0.035)
            _box(p, DARK, (x - 0.04, y * 0.62 - 0.05, 0.384), (x + 0.04, y * 0.62 + 0.05, 0.398))
        _tube(p, STEEL, [(x, -0.32, 0.38), (x, 0.32, 0.38)], 0.022)
        _tube(p, STEEL, [(x, -0.28, 0.695), (x, 0.28, 0.695)], 0.02)
    _tube(p, STEEL, [(-0.7, 0, 0.38), (0.7, 0, 0.38)], 0.022)
    for y in (-0.25, 0.25):
        _tube(p, STEEL, [(-0.7, y, 0.695), (0.7, y, 0.695)], 0.016)
    return p


# ---- the serving line -----------------------------------------------------------------------------------------------------------

BODY_Y0, BODY_Y1, TOP_Z, TOP_Y0 = -0.235, 0.425, 0.90, -0.255
RAIL_Z, RAIL_YS = 0.80, (-0.41, -0.35, -0.29)
END = 0.75
BODY_TOP = TOP_Z - 0.04          # the body stops under the countertop


def _counter_top(p, x0, x1, y0, y1, holes=()):
    marks = [(None, hole) for hole in holes]
    school.kit.painted(p, TOP_STEEL, _rect(x0, x1, y0, y1, 0.004), marks, lambda u, v: (u, v, TOP_Z), (0, 0, 1), depth=(0, 0, -0.04))


def _section_body(p, holes=()):
    """Body, kick, countertop and tray rail of a straight section: see the module docstring."""
    _box(p, KICK, (-END + 0.02, BODY_Y0 + 0.06, 0.0), (END - 0.02, BODY_Y1 - 0.06, 0.11))
    _box(p, FRONT, (-END, BODY_Y0, 0.10), (END, BODY_Y0 + 0.03, BODY_TOP))
    for x0, x1 in ((-END, -END + 0.03), (END - 0.03, END)):
        _box(p, FRONT, (x0, BODY_Y0 + 0.028, 0.10), (x1, BODY_Y1, BODY_TOP))
    _box(p, SHELF, (-END + 0.028, BODY_Y0 + 0.028, 0.101), (END - 0.028, BODY_Y1 - 0.005, 0.13))
    _box(p, SHELF, (-END + 0.028, BODY_Y0 + 0.028, 0.42), (END - 0.028, BODY_Y1 - 0.02, 0.445))
    _box(p, SHELF, (-0.015, 0.16, 0.128), (0.015, BODY_Y1 - 0.004, 0.858))
    _box(p, SHELF, (-END + 0.028, BODY_Y1 - 0.035, 0.80), (END - 0.028, BODY_Y1 - 0.005, BODY_TOP))
    for x in (-0.5, 0.0, 0.5):
        _box(p, C_TILE_BLUE, (x - 0.16, BODY_Y0 - 0.004, 0.2), (x + 0.16, BODY_Y0 + 0.003, 0.72), cut=0.003)
    _counter_top(p, -END, END, TOP_Y0, BODY_Y1, holes)
    for y in RAIL_YS:
        _tube(p, STEEL, [(-END, y, RAIL_Z), (END, y, RAIL_Z)], 0.014, n=8)
    for x in (-0.62, 0.0, 0.62):
        _box(p, DARK, (x - 0.014, -0.42, RAIL_Z - 0.035), (x + 0.014, BODY_Y0 + 0.0005, RAIL_Z - 0.01))
        _box(p, DARK, (x - 0.012, BODY_Y0 - 0.022, RAIL_Z - 0.033), (x + 0.012, BODY_Y0 + 0.002, TOP_Z - 0.036))


def _sneeze_guard(p):
    for x in (-0.722, 0.722):
        _tube(p, STEEL, [(x, -0.2, TOP_Z - 0.005), (x, -0.2, 1.07), (x, -0.095, 1.335), (x, 0.055, 1.335)], 0.014, n=8)
        _disc(p, STEEL, (x, -0.2, TOP_Z + 0.006), 0.028, 0.012)
        _tube(p, STEEL, [(x, -0.2, 1.07), (x, -0.245, 1.07)], 0.009)
    _box(p, GLASS, (-0.73, -0.11, 1.345), (0.73, 0.07, 1.355))
    low, high = Vector((0, -0.245, 1.07)), Vector((0, -0.108, 1.34))
    school.kit.facet(p, GLASS, [(-0.715, low.y, low.z), (0.715, low.y, low.z), (0.715, high.y, high.z), (-0.715, high.y, high.z)],
                     (0, -1, 0.5))
    _tube(p, STEEL, [(-0.722, low.y, low.z), (0.722, low.y, low.z)], 0.007)
    _tube(p, STEEL, [(-0.722, -0.095, 1.335), (0.722, -0.095, 1.335)], 0.009)


WELLS = (-0.525, -0.175, 0.175, 0.525)


def _well_food(p, k, x):
    """The food in one hot well: a filled layer with mash, peas, meatballs in sauce or corn on it, and a ladle."""
    y, floor = 0.095, TOP_Z - 0.108
    base = (MASH, PEA, SAUCE, CORN)[k]
    _box(p, base, (x - 0.138, y - 0.216, floor - 0.002), (x + 0.138, y + 0.216, floor + 0.074), cut=0.022)
    if k == 0:
        _heap(p, MASH, (x, y, floor + 0.064), (0.13, 0.2), 0.082, bumps=5)
    else:
        lump, radius = ((PEA, 0.027), (MEAT, 0.038), (CORN, 0.027))[k - 1]
        for i in range(9):
            at = (x - 0.078 + 0.078 * (i % 3) + 0.012 * (i % 2), y - 0.14 + 0.135 * (i // 3), floor + 0.077 + 0.0017 * (i % 4))
            _ball(p, lump, at, radius * 1.15, n=6, rings=2)
    _ladle(p, (x + 0.02, y - 0.02, floor + 0.095), (0.12, 0.7 if k % 2 else -0.05))


@piece("ServingCounter01")
def hot_counter():
    """SL_ServingCounter_01 (1.50 x 0.85 x 1.36): the shared section with four hollow pans (mash, peas, meatballs, corn) each with a
    ladle, a sneeze guard, a control strip with knobs on the server's side."""
    p = school.Prop("SL_ServingCounter_01")
    holes = [_rect(x - 0.15, x + 0.15, -0.135, 0.325, 0.025) for x in WELLS]
    _section_body(p, holes)
    for k, x in enumerate(WELLS):
        _pan(p, STEEL, x, 0.095, TOP_Z, (0.148, 0.228), 0.115)
        _well_food(p, k, x)
        _disc(p, BLACK, (x, BODY_Y1 + 0.004, 0.832), 0.02, 0.024, axis=Y_AXIS)
    _box(p, "glow_red", (0.66, BODY_Y1 - 0.008, 0.822), (0.682, BODY_Y1 + 0.004, 0.842))
    _sneeze_guard(p)
    return p


def _bowl(p, colour, x, y, z, radius, filling):
    """A small round bowl on z with a fruit or pudding surface in it."""
    _lathe(p, colour, [(z, radius * 0.55), (z + radius * 0.75, radius), (z + radius * 0.8, radius * 0.94),
                       (z + radius * 0.22, radius * 0.5)], at=(x, y), n=8)
    decor.blob(p, filling, (x, y, z + radius * 0.5), (radius * 0.72, radius * 0.72, radius * 0.36), n=6, rings=2)


def _cold_food(p):
    """Ice in the trough with fruit, fruit cups and puddings bedded on it."""
    ice = TOP_Z - 0.06
    _box(p, ICE, (-0.655, -0.12, ice - 0.052), (0.655, 0.31, ice))
    for i in range(18):
        x = -0.6 + 0.234 * (i % 6) + 0.03 * (i // 6)
        y = -0.052 + 0.147 * (i // 6)
        _box(p, ICE, (x - 0.05, y - 0.045, ice - 0.008), (x + 0.05, y + 0.045, ice + 0.004 + 0.003 * (i % 3)))
    for i in range(12):
        x, y = -0.6 + 0.075 * (i % 4) + 0.03 * (i // 8), -0.045 + 0.085 * (i // 4)
        colour = (RED, APPLE, ORANGE)[i // 4]
        _ball(p, colour, (x, y, ice + 0.033), 0.037, n=7, rings=2 if i < 8 else 3)
        _tube(p, C_WOOD_DARK, [(x, y, ice + 0.055), (x + 0.006, y, ice + 0.083)], 0.004, n=4)
    for i in range(3):
        y = -0.06 + 0.1 * i
        _tube(p, "banana_yellow", [(-0.22, y, ice + 0.018), (-0.15, y - 0.03, ice + 0.022), (-0.07, y - 0.02, ice + 0.022),
                                   (0.0, y + 0.025, ice + 0.03)], 0.022)
    for i in range(12):
        x, y = 0.12 + 0.14 * (i % 4), -0.055 + 0.14 * (i // 4)
        _bowl(p, PORCELAIN, x, y, ice + 0.001, 0.055, (BERRY, CHEESE, "dark_brown")[i // 4])


@piece("ServingCounter02")
def cold_counter():
    """SL_ServingCounter_02 (1.50 x 0.85 x 1.36): the shared section with one long ice trough holding apples, oranges, bananas and
    twelve bowls; the same sneeze guard."""
    p = school.Prop("SL_ServingCounter_02")
    _section_body(p, [_rect(-0.67, 0.67, -0.135, 0.325, 0.03)])
    _pan(p, STEEL, 0.0, 0.095, TOP_Z, (0.668, 0.228), 0.11)
    _cold_food(p)
    _sneeze_guard(p)
    return p


def _register(p):
    """The register on the countertop: a drawer that slides to the cashier, keys and a screen on a neck."""
    x0, x1 = -0.45, 0.01
    _box(p, DARK, (x0, -0.04, TOP_Z), (x0 + 0.02, 0.35, TOP_Z + 0.1))
    _box(p, DARK, (x1 - 0.02, -0.04, TOP_Z), (x1, 0.35, TOP_Z + 0.1))
    _box(p, DARK, (x0 + 0.018, -0.04, TOP_Z), (x1 - 0.018, -0.015, TOP_Z + 0.1))
    _box(p, C_OFFICE_GREY, (x0 - 0.004, -0.045, TOP_Z + 0.095), (x1 + 0.004, 0.355, TOP_Z + 0.135), cut=0.012)
    for a, b in ((x0 + 0.018, x0 + 0.029), (x1 - 0.029, x1 - 0.018)):        # the runners the drawer stays on when out
        _box(p, STEEL, (a, -0.02, TOP_Z + 0.011), (b, 0.345, TOP_Z + 0.016))
    for i in range(16):
        x, y = -0.41 + 0.05 * (i % 4), 0.11 + 0.052 * (i // 4)
        _box(p, RED if i == 3 else WHITE, (x, y, TOP_Z + 0.132), (x + 0.036, y + 0.036, TOP_Z + 0.147), cut=0.005)
    _box(p, BLACK, (-0.17, 0.12, TOP_Z + 0.133), (-0.03, 0.3, TOP_Z + 0.139))
    _box(p, DARK, (-0.23, 0.0, TOP_Z + 0.133), (-0.19, 0.04, TOP_Z + 0.24))
    _box(p, DARK, (-0.33, -0.015, TOP_Z + 0.22), (-0.09, 0.05, TOP_Z + 0.35), cut=0.01)
    _box(p, C_GLOW_GREEN, (-0.3, -0.019, TOP_Z + 0.245), (-0.12, -0.012, TOP_Z + 0.325))
    _box(p, "screen", (-0.31, 0.046, TOP_Z + 0.235), (-0.11, 0.054, TOP_Z + 0.335))
    with p.part("Drawer1", pivot=(-0.22, 0.35, TOP_Z + 0.05), kind="slide", axis=Y_AXIS, limit=0.22):
        _box(p, C_OFFICE_GREY, (-0.428, 0.335, TOP_Z + 0.008), (-0.012, 0.36, TOP_Z + 0.09), cut=0.006)
        _box(p, BLACK, (-0.42, 0.01, TOP_Z + 0.008), (-0.02, 0.337, TOP_Z + 0.02))
        for x in (-0.418, -0.318, -0.22, -0.12, -0.032):
            _box(p, BLACK, (x, 0.012, TOP_Z + 0.017), (x + 0.01, 0.335, TOP_Z + 0.06))
        for k in range(4):
            _box(p, GREEN if k % 2 else C_PAPER, (-0.405 + 0.1 * k, 0.1, TOP_Z + 0.019), (-0.325 + 0.1 * k, 0.3, TOP_Z + 0.035))
        _disc(p, STEEL, (-0.22, 0.362, TOP_Z + 0.05), 0.012, 0.012, n=6, axis=Y_AXIS)


@piece("ServingCounter03")
def cashier_counter():
    """SL_ServingCounter_03 (1.50 x 0.85 x 1.25): the shared section with a register (keys, two-sided screen, `Drawer1` sliding to the
    cashier), a keypad on a post for the customer and a basket of apples."""
    p = school.Prop("SL_ServingCounter_03")
    _section_body(p)
    _register(p)
    _box(p, DARK, (0.24, -0.16, TOP_Z), (0.28, -0.12, TOP_Z + 0.1))
    _box(p, RUBBER, (0.2, -0.19, TOP_Z + 0.09), (0.32, -0.09, TOP_Z + 0.135), cut=0.012)
    for i in range(9):
        x, y = 0.222 + 0.028 * (i % 3), -0.18 + 0.022 * (i // 3)
        _box(p, WHITE, (x, y, TOP_Z + 0.132), (x + 0.02, y + 0.015, TOP_Z + 0.143))
    _box(p, C_GLOW_GREEN, (0.222, -0.11, TOP_Z + 0.132), (0.298, -0.095, TOP_Z + 0.14))
    _lathe(p, C_WOOD_LIGHT, [(TOP_Z, 0.11), (TOP_Z + 0.07, 0.15), (TOP_Z + 0.075, 0.138), (TOP_Z + 0.015, 0.1)], at=(0.53, 0.1))
    for i, (dx, dy, dz) in enumerate(((-0.06, -0.03, 0.05), (0.05, -0.05, 0.05), (0.02, 0.055, 0.05), (-0.005, 0.0, 0.1))):
        _ball(p, APPLE if i % 2 else RED, (0.53 + dx, 0.1 + dy, TOP_Z + dz), 0.045)
    return p


@piece("ServingCounter04")
def corner_counter():
    """SL_ServingCounter_04 (0.85 x 0.85 x 0.90): the corner of the line. Square body and countertop with the shared profile on its
    -X and +Y faces; the tray rail runs along the front and round to the right side."""
    p = school.Prop("SL_ServingCounter_04")
    x0, x1 = -0.425, 0.235
    _box(p, KICK, (x0 + 0.02, BODY_Y0 + 0.06, 0.0), (x1 - 0.06, BODY_Y1, 0.11))
    _box(p, FRONT, (x0, BODY_Y0, 0.10), (x1, BODY_Y0 + 0.03, BODY_TOP))
    _box(p, FRONT, (x1 - 0.03, BODY_Y0 + 0.028, 0.10), (x1, BODY_Y1, BODY_TOP))
    _box(p, SHELF, (x0 + 0.003, BODY_Y0 + 0.028, 0.101), (x1 - 0.028, BODY_Y1 - 0.004, 0.13))
    _box(p, SHELF, (x0 + 0.003, BODY_Y0 + 0.028, 0.42), (x1 - 0.028, BODY_Y1 - 0.02, 0.445))
    _box(p, SHELF, (x0 + 0.005, BODY_Y0 + 0.031, 0.128), (x0 + 0.035, BODY_Y0 + 0.06, BODY_TOP))
    _box(p, SHELF, (x1 - 0.06, BODY_Y1 - 0.03, 0.128), (x1 - 0.028, BODY_Y1 - 0.002, BODY_TOP))
    _box(p, C_TILE_BLUE, (-0.31, BODY_Y0 - 0.004, 0.2), (0.12, BODY_Y0 + 0.003, 0.72), cut=0.003)
    _box(p, C_TILE_BLUE, (x1 - 0.003, -0.12, 0.2), (x1 + 0.004, 0.31, 0.72), cut=0.003)
    _counter_top(p, x0, x1 + 0.02, TOP_Y0, BODY_Y1)
    for off in (-0.41, -0.35, -0.29):
        _tube(p, STEEL, [(x0, off, RAIL_Z), (-off, off, RAIL_Z), (-off, BODY_Y1, RAIL_Z)], 0.014, n=8)
    for at in (-0.28, 0.08):
        _box(p, DARK, (at - 0.014, -0.42, RAIL_Z - 0.035), (at + 0.014, BODY_Y0 + 0.0005, RAIL_Z - 0.01))
        _box(p, DARK, (at - 0.012, BODY_Y0 - 0.022, RAIL_Z - 0.033), (at + 0.012, BODY_Y0 + 0.002, TOP_Z - 0.036))
        _box(p, DARK, (x1 - 0.002, -at - 0.014, RAIL_Z - 0.035), (0.42, -at + 0.014, RAIL_Z - 0.01))
        _box(p, DARK, (x1 - 0.0005, -at - 0.012, RAIL_Z - 0.033), (x1 + 0.022, -at + 0.012, TOP_Z - 0.036))
    return p


# ---- trays ----------------------------------------------------------------------------------------------------------------------

TRAY_W, TRAY_D, TRAY_H = 0.44, 0.32, 0.028
CELLS = ((-0.2, -0.062, 0.012, 0.142), (-0.05, 0.075, 0.012, 0.142), (0.087, 0.2, 0.012, 0.142),
         (-0.2, -0.04, -0.142, -0.008), (-0.028, 0.2, -0.142, -0.008))


def _tray(p, colour, at=(0, 0, 0), seg=2, radius=0.022):
    """A five-compartment tray standing on at: a thin floor and a slab above it with five real recesses in it."""
    x, y, z = at
    _box(p, colour, (x - TRAY_W / 2 + 0.008, y - TRAY_D / 2 + 0.008, z), (x + TRAY_W / 2 - 0.008, y + TRAY_D / 2 - 0.008, z + 0.008))
    holes = [(None, _rect(x + a, x + b, y + c, y + d, radius, seg)) for a, b, c, d in CELLS]
    outline = _rect(x - TRAY_W / 2, x + TRAY_W / 2, y - TRAY_D / 2, y + TRAY_D / 2, 0.035, seg)
    school.kit.painted(p, colour, outline, holes, lambda u, v: (u, v, z + TRAY_H), (0, 0, 1), depth=(0, 0, -0.022))


@piece("LunchTray01")
def empty_tray():
    """SL_LunchTray_01 (0.44 x 0.32 x 0.028): one tray, five compartments with rounded corners."""
    p = school.Prop("SL_LunchTray_01")
    _tray(p, TRAY_A)
    return p


def _fork(p, x, y, z, spoon=False):
    """A fork or spoon lying flat, its handle toward -Y."""
    _box(p, STEEL, (x - 0.005, y - 0.065, z), (x + 0.005, y + 0.015, z + 0.006))
    if spoon:
        decor.blob(p, STEEL, (x, y + 0.035, z + 0.004), (0.017, 0.026, 0.005), n=8, rings=2)
        return
    _box(p, STEEL, (x - 0.013, y + 0.012, z + 0.0004), (x + 0.013, y + 0.032, z + 0.0054))
    for dx in (-0.009, 0.0, 0.009):
        _box(p, STEEL, (x + dx - 0.0028, y + 0.03, z + 0.0009), (x + dx + 0.0028, y + 0.062, z + 0.0048))


@piece("LunchTray02")
def meal_tray():
    """SL_LunchTray_02 (0.44 x 0.32 x 0.12): the tray with peas, mash, a carton of milk, an apple and meat on bread in its
    compartments, a fork on the rim."""
    p = school.Prop("SL_LunchTray_02")
    _tray(p, TRAY_B)
    floor = 0.008
    _heap(p, PEA, (-0.131, 0.077, floor + 0.002), (0.058, 0.056), 0.03)
    _heap(p, MASH, (0.012, 0.077, floor + 0.006), (0.055, 0.056), 0.045, bumps=4)
    _carton(p, 0.143, 0.077, floor)
    _ball(p, RED, (-0.12, -0.075, floor + 0.04), 0.043)
    _tube(p, C_WOOD_DARK, [(-0.12, -0.075, floor + 0.078), (-0.112, -0.075, floor + 0.098)], 0.004, n=4)
    _box(p, BREAD, (0.03, -0.125, floor), (0.15, -0.025, floor + 0.022), cut=0.018)
    _box(p, "leather_brown", (0.04, -0.115, floor + 0.02), (0.14, -0.035, floor + 0.04), cut=0.022)
    _box(p, CHEESE, (0.05, -0.105, floor + 0.038), (0.13, -0.045, floor + 0.046), cut=0.008)
    _fork(p, 0.181, -0.055, floor)
    return p


@piece("LunchTray03")
def tray_stack():
    """SL_LunchTray_03 (0.44 x 0.32 x 0.20): seven trays nested in a stack, alternating colors."""
    p = school.Prop("SL_LunchTray_03")
    for k in range(7):
        z = 0.0285 * k
        if k < 6:
            _box(p, TRAY_A if k % 2 else TRAY_B, (-TRAY_W / 2, -TRAY_D / 2, z), (TRAY_W / 2, TRAY_D / 2, z + 0.028), cut=0.03)
        else:
            _tray(p, TRAY_A if k % 2 else TRAY_B, (0, 0, z))
    return p


@piece("TrayRack01")
def tray_rack():
    """SL_TrayRack_01 (0.43 x 0.65 x 1.70): four posts on casters, top and bottom frames, seven pairs of angle runners along the
    depth with a tray resting on each pair."""
    p = school.Prop("SL_TrayRack_01")
    xs, ys = (-0.195, 0.195), (-0.305, 0.305)
    for x in xs:
        for y in ys:
            _box(p, STEEL, (x - 0.014, y - 0.014, 0.14), (x + 0.014, y + 0.014, 1.7), cut=0.004)
    _four_casters(p, xs, ys, 0.143, 0.058)
    for z in (0.18, 1.66):
        for y in ys:
            _box(p, STEEL, (-0.183, y - 0.01, z), (0.183, y + 0.01, z + 0.028))
        for x in xs:
            _box(p, STEEL, (x - 0.01, -0.293, z), (x + 0.01, 0.293, z + 0.028))
    for k in range(7):
        z = 0.33 + 0.18 * k
        for s in (-1, 1):
            _box(p, STEEL, (s * 0.191 - 0.008, -0.293, z - 0.004), (s * 0.191 + 0.008, 0.293, z + 0.026))
            lo, hi = sorted((s * 0.137, s * 0.186))
            _box(p, STEEL, (lo, -0.291, z - 0.003), (hi, 0.291, z + 0.002))
        _moved(p, _at(0, -0.02 if k % 3 else 0.03, z + 0.001, 90), lambda q, c=k: _tray(q, TRAY_A if c % 2 else TRAY_B, seg=1))
    return p


def _tray_stack(p, colour, x):
    """Six trays on one another: plain slabs, and a real tray on top."""
    for k in range(5):
        z = 0.845 + 0.0285 * k
        _box(p, colour, (x - TRAY_W / 2, -0.06 - TRAY_D / 2, z), (x + TRAY_W / 2, -0.06 + TRAY_D / 2, z + TRAY_H), cut=0.03)
    _tray(p, colour, (x, -0.06, 0.845 + 0.0285 * 5), seg=1)


@piece("TrayStand01")
def tray_stand():
    """SL_TrayStand_01 (1.00 x 0.50 x 1.12): a steel stand with a lower shelf on glides; two stacks of trays on its top, three
    silverware bins with forks and spoons standing in them on a raised step behind."""
    p = school.Prop("SL_TrayStand_01")
    for x in (-0.47, 0.47):
        for y in (-0.22, 0.22):
            _box(p, DARK, (x - 0.018, y - 0.018, 0.028), (x + 0.018, y + 0.018, 0.82))
            school.glide(p, x, y, 0.026, 0.032)
    for z in (0.22, 0.81):
        _box(p, STEEL, (-0.5, -0.25, z), (0.5, 0.25, z + 0.035), cut=0.008)
    _tray_stack(p, BLUE, -0.25)
    _tray_stack(p, "fabric_green", 0.23)
    for x in (-0.3, 0.0, 0.3):
        _box(p, STEEL, (x - 0.12, 0.11, 0.843), (x + 0.12, 0.25, 0.97))
        _box(p, C_OFFICE_GREY, (x - 0.11, 0.12, 0.968), (x + 0.11, 0.24, 1.04), cut=0.012)
        for k in range(6):
            dx = -0.075 + 0.03 * k
            top = (x + dx * 1.2, 0.17 + 0.012 * (k % 3), 1.12)
            _tube(p, STEEL, [(x + dx, 0.18, 1.03), top], 0.005, n=4)
            decor.blob(p, STEEL, top, (0.011, 0.006, 0.022), n=6, rings=2)
    return p


# ---- milk -----------------------------------------------------------------------------------------------------------------------

CRATE_HALF, CRATE_H = 0.165, 0.27
LID_AJAR = (-75, 0)      # the milk cooler as exported: its left lid open, its right one shut


def _crate(p, colour):
    """A plastic milk crate on z = 0: a floor, corner posts, three rails round and uprights in the sides."""
    a = CRATE_HALF
    _box(p, colour, (-a + 0.004, -a + 0.004, 0.0), (a - 0.004, a - 0.004, 0.015))
    outline = _rect(-a, a, -a, a, 0.022)
    hole = _rect(-a + 0.016, a - 0.016, -a + 0.016, a - 0.016, 0.012)
    for z0, z1 in ((0.008, 0.055), (0.118, 0.138), (CRATE_H - 0.055, CRATE_H)):
        school.kit.frame(p, colour, outline, hole, Z_AXIS, z0, z1, bev=0.004)
    for u in (-a + 0.01, a - 0.01):
        for v in (-a + 0.01, a - 0.01):
            _box(p, colour, (u - 0.008, v - 0.008, 0.05), (u + 0.008, v + 0.008, CRATE_H - 0.05))
    for u in (-0.055, 0.055):
        for v in (-a + 0.008, a - 0.008):
            _box(p, colour, (u - 0.006, v - 0.005, 0.05), (u + 0.006, v + 0.005, CRATE_H - 0.05))
            _box(p, colour, (v - 0.005, u - 0.006, 0.05), (v + 0.005, u + 0.006, CRATE_H - 0.05))


def _crate_of_milk(p, colour, columns=4):
    """A crate with four rows of cartons, the first `columns` columns of each."""
    _crate(p, colour)
    for i in [k for k in range(16) if k % 4 < columns]:
        band = RED if i % 5 == 0 else BLUE
        _carton(p, -0.108 + 0.072 * (i % 4), -0.108 + 0.072 * (i // 4), 0.014, side=0.032, body=0.17, band=band)


@piece("MilkCrate01")
def empty_crate():
    """SL_MilkCrate_01 (0.33 x 0.33 x 0.27): one open plastic crate."""
    p = school.Prop("SL_MilkCrate_01")
    _crate(p, CRATE_SIDE)
    return p


@piece("MilkCrate02")
def full_crate():
    """SL_MilkCrate_02 (0.33 x 0.33 x 0.27): the crate with sixteen cartons standing in it."""
    p = school.Prop("SL_MilkCrate_02")
    _crate_of_milk(p, CRATE_MIDDLE)
    return p


def _cooler_box(p):
    """The chest: four casters, a floor, walls round it and a raised inner floor the crates stand on."""
    _four_casters(p, (-0.53, 0.53), (-0.3, 0.3), 0.14, 0.055)
    outline = _rect(-0.6, 0.6, -0.375, 0.375, 0.04)
    hole = _rect(-0.55, 0.55, -0.325, 0.325, 0.02)
    school.kit.frame(p, WHITE, outline, hole, Z_AXIS, 0.14, 0.95, bev=0.012)
    _box(p, WHITE, (-0.56, -0.335, 0.145), (0.56, 0.335, 0.17))
    _box(p, STEEL, (-0.555, -0.33, 0.65), (0.555, 0.33, 0.67))
    school.kit.frame(p, STEEL, _rect(-0.6, 0.6, -0.375, 0.375, 0.04), _rect(-0.545, 0.545, -0.32, 0.32, 0.018), Z_AXIS, 0.945, 0.965,
                     bev=0.004)
    _box(p, C_FABRIC_BLUE, (-0.5, -0.38, 0.62), (0.5, -0.372, 0.72))
    _box(p, BLACK, (0.3, -0.381, 0.25), (0.48, -0.372, 0.34))
    for k in range(5):
        _box(p, STEEL, (0.31, -0.384, 0.258 + 0.016 * k), (0.47, -0.379, 0.266 + 0.016 * k))


@piece("MilkCooler01")
def milk_cooler():
    """SL_MilkCooler_01 (1.20 x 0.76 x 1.00): a white chest on casters, hollow and lined, three crates of cartons on its inner floor;
    two lids `Lid1` `Lid2` hinged on the back rim, each with a handle; the left one rests open. Cartons only where the open
    lid shows them."""
    p = school.Prop("SL_MilkCooler_01")
    _cooler_box(p)
    for x, colour, columns in ((-0.36, CRATE_SIDE, 4), (0.0, CRATE_MIDDLE, 2), (0.36, CRATE_SIDE, 0)):
        _moved(p, _at(x, -0.02, 0.668), lambda q, c=colour, n=columns: _crate_of_milk(q, c, n))
    for k, x in enumerate((-0.3, 0.3)):
        _box(p, DARK, (x - 0.06, 0.366, 0.93), (x + 0.06, 0.384, 0.966))
        with p.part(f"Lid{k + 1}", pivot=(x, 0.365, 0.972), kind=C_HINGE, axis=X_AXIS, limit=-100, rest=LID_AJAR[k]):
            _box(p, STEEL, (x - 0.296, -0.385, 0.964), (x + 0.296, 0.365, 1.0), cut=0.012)
            _box(p, BLACK, (x - 0.1, -0.4, 0.972), (x + 0.1, -0.38, 0.99), cut=0.004)
            _disc(p, DARK, (x, 0.366, 0.974), 0.012, 0.13, axis=X_AXIS)
    return p


# ---- carts and machines ---------------------------------------------------------------------------------------------------------

def _dirty_tray(p, at, turn, colour):
    """A used tray: smears in two compartments, a crust, a cup and a fork lying across."""
    def build(q):
        _tray(q, colour, seg=1, radius=0.0)
        _box(q, MASH, (-0.165, 0.052, 0.008), (-0.095, 0.108, 0.016))
        _box(q, SAUCE, (0.01, -0.098, 0.008), (0.11, -0.042, 0.014))
        _box(q, BREAD, (-0.16, -0.11, 0.008), (-0.08, -0.06, 0.028))
        _lathe(q, PORCELAIN, [(0.008, 0.028), (0.075, 0.035), (0.075, 0.03), (0.016, 0.024)], at=(0.14, 0.077), n=6)
        _box(q, STEEL, (0.005, -0.025, 0.008), (0.015, 0.075, 0.014))

    _moved(p, _at(at[0], at[1], at[2], turn), build)


@piece("DishReturn01")
def dish_return():
    """SL_DishReturn_01 (1.05 x 0.58 x 1.20): a cart on casters with a push handle: three lipped shelves; dirty trays on the top two,
    a bus tub with stacked bowls and cups on the lowest."""
    p = school.Prop("SL_DishReturn_01")
    xs, ys = (-0.47, 0.47), (-0.25, 0.25)
    for x in xs:
        for y in ys:
            _tube(p, STEEL, [(x, y, 0.14), (x, y, 1.02)], 0.018, n=6)
    _four_casters(p, xs, ys, 0.143, 0.056)
    for z in (0.22, 0.6, 0.98):
        _box(p, C_OFFICE_GREY, (-0.49, -0.27, z), (0.49, 0.27, z + 0.022), cut=0.006)
        school.kit.frame(p, C_OFFICE_DARK, _rect(-0.5, 0.5, -0.28, 0.28, 0.03), _rect(-0.475, 0.475, -0.255, 0.255, 0.014), Z_AXIS,
                         z + 0.014, z + 0.048, bev=0.004)
    for y in ys:
        _tube(p, STEEL, [(0.47, y, 0.99), (0.54, y, 1.06), (0.54, y, 1.12)], 0.016)
    _tube(p, RUBBER, [(0.54, -0.27, 1.12), (0.54, 0.27, 1.12)], 0.022, n=6)
    _dirty_tray(p, (-0.24, 0.0, 1.002), 90, TRAY_A)
    _dirty_tray(p, (0.22, -0.01, 1.002), 97, TRAY_B)
    _dirty_tray(p, (0.22, -0.01, 1.031), 84, BLUE)
    _dirty_tray(p, (-0.18, 0.0, 0.622), 5, "fabric_green")
    _dirty_tray(p, (0.24, 0.01, 0.622), -86, TRAY_A)
    school.kit.frame(p, C_FABRIC_BLUE, _rect(-0.36, 0.36, -0.2, 0.2, 0.05), _rect(-0.335, 0.335, -0.175, 0.175, 0.03), Z_AXIS,
                     0.25, 0.39, bev=0.006)
    _box(p, C_FABRIC_BLUE, (-0.345, -0.185, 0.24), (0.345, 0.185, 0.262))
    for i, (x, y) in enumerate(((-0.2, -0.05), (-0.04, 0.07), (0.13, -0.06), (0.24, 0.07))):
        for k in range(3 - i % 2):
            z = 0.26 + 0.015 * k
            _lathe(p, PORCELAIN, [(z, 0.038), (z + 0.052, 0.07), (z + 0.056, 0.066), (z + 0.016, 0.035)], at=(x, y), n=6)
    return p


def _juice_tank(p, x, juice):
    """One clear tank on the base: glass sides and lid, the juice inside, a faucet with a lever in front."""
    a, z0, z1 = 0.11, 0.2, 0.55
    glass = _rect(x - a, x + a, -a, a, 0.035, 2)
    for i, (u, v) in enumerate(glass):
        nu, nv = glass[(i + 1) % len(glass)]
        out = ((u + nu) / 2 - x, (v + nv) / 2, 0)
        school.kit.facet(p, GLASS, [(u, v, z0), (nu, nv, z0), (nu, nv, z1), (u, v, z1)], out)
    school.kit.skin(p, [school.kit.ring(Z_AXIS, z, _rect(x - a + 0.008, x + a - 0.008, -a + 0.008, a - 0.008, 0.028, 2))
                        for z in (z0, 0.47)], juice)
    school.kit.skin(p, [school.kit.ring(Z_AXIS, z, _rect(x - a - d, x + a + d, -a - d, a + d, 0.038, 2))
                        for z, d in ((z1 - 0.005, 0.004), (z1 + 0.035, 0.004), (z1 + 0.045, -0.012))], BLACK)
    _disc(p, STEEL, (x, 0, z1 + 0.055), 0.03, 0.024)
    _box(p, BLACK, (x - 0.022, -a - 0.045, z0 - 0.005), (x + 0.022, -a + 0.01, z0 + 0.04), cut=0.006)
    _disc(p, STEEL, (x, -a - 0.028, z0 - 0.016), 0.011, 0.026)
    _box(p, RED, (x - 0.012, -a - 0.075, z0 + 0.01), (x + 0.012, -a - 0.043, z0 + 0.06), cut=0.005)


@piece("JuiceDispenser01")
def juice_dispenser():
    """SL_JuiceDispenser_01 (0.52 x 0.36 x 0.62): a base on four feet with a drip tray and grille; two clear tanks of juice on it,
    each with a lid, knob, faucet and lever."""
    p = school.Prop("SL_JuiceDispenser_01")
    for x in (-0.22, 0.22):
        for y in (-0.09, 0.11):
            _disc(p, RUBBER, (x, y, 0.012), 0.022, 0.024)
    _box(p, STEEL, (-0.26, -0.12, 0.02), (0.26, 0.15, 0.2), cut=0.025)
    _box(p, BLACK, (-0.22, -0.125, 0.06), (0.22, -0.115, 0.14))
    _box(p, STEEL, (-0.23, -0.215, 0.02), (0.23, -0.11, 0.045), cut=0.008)
    for k in range(9):
        x = -0.2 + 0.05 * k
        _box(p, DARK, (x - 0.008, -0.2, 0.043), (x + 0.008, -0.13, 0.05))
    _juice_tank(p, -0.125, ORANGE)
    _juice_tank(p, 0.125, BERRY)
    return p


def _warmer_pans(p):
    """Five pans of food on runners inside the cabinet."""
    for k in range(5):
        z = 0.34 + 0.24 * k
        for s in (-1, 1):
            lo, hi = sorted((s * 0.228, s * 0.282))
            _box(p, STEEL, (lo, -0.3, z - 0.008), (hi, 0.33, z))
        _pan(p, STEEL, 0.0, 0.0, z + 0.052, (0.255, 0.27), 0.052)
        colour = (MASH, CORN, BREAD, PEA, SAUCE)[k]
        _box(p, colour, (-0.236, -0.255, z + 0.004), (0.236, 0.255, z + 0.035), cut=0.03)
        for i in range(4):
            decor.blob(p, colour, (-0.12 + 0.24 * (i % 2), -0.12 + 0.24 * (i // 2), z + 0.035), (0.1, 0.1, 0.03), n=6, rings=2)


@piece("FoodWarmer01")
def food_warmer():
    """SL_FoodWarmer_01 (0.68 x 0.80 x 1.78): a hollow lined cabinet on casters, five pans on runners; `Door` with a window hinged on
    the left, latch; a control box with a lamp and dial on top; push handles at the sides."""
    p = school.Prop("SL_FoodWarmer_01")
    _four_casters(p, (-0.28, 0.28), (-0.3, 0.31), 0.16, 0.065)
    school.carcass(p, STEEL, C_OFFICE_GREY, (-0.32, -0.36, 0.16), (0.32, 0.38, 1.6), wall=0.038, bev=0.02)
    _warmer_pans(p)
    _box(p, DARK, (-0.3, -0.355, 1.595), (0.3, 0.37, 1.72), cut=0.02)
    _disc(p, BLACK, (-0.12, -0.36, 1.66), 0.035, 0.02, axis=Y_AXIS)
    _box(p, "glow_amber", (0.02, -0.362, 1.64), (0.06, -0.35, 1.68))
    _box(p, "screen", (0.1, -0.362, 1.63), (0.22, -0.35, 1.69))
    for s in (-1, 1):
        _tube(p, STEEL, [(s * 0.31, -0.2, 1.05), (s * 0.355, -0.2, 1.05), (s * 0.355, 0.22, 1.05), (s * 0.31, 0.22, 1.05)], 0.014)
    for z in (0.4, 1.35):
        school.hinge_fixed(p, DARK, -0.318, -0.385, z, half=0.05, radius=0.012, reach=0.055)    # back onto the side wall
    with p.part("Door", pivot=(-0.318, -0.385, 0.88), kind=C_HINGE, axis=Z_AXIS, limit=-110):
        school.kit.frame(p, STEEL, _rect(-0.305, 0.318, 0.165, 1.595, 0.02), _rect(-0.23, 0.24, 0.3, 1.46, 0.015), Y_AXIS, -0.392,
                         -0.362, bev=0.008)
        school.kit.facet(p, GLASS, [(x, -0.375, z) for x, z in _rect(-0.234, 0.244, 0.296, 1.464, 0.015)], (0, -1, 0))
        _tube(p, BLACK, [(0.28, -0.39, 0.78), (0.28, -0.425, 0.8), (0.28, -0.425, 0.98), (0.28, -0.39, 1.0)], 0.012)
        for z in (0.4, 1.35):
            school.hinge_leaf(p, DARK, -0.318, -0.385, z, half=0.05, radius=0.012)
    p.emit("light", "Inside", pos=(0, -0.2, 1.5), colour="warm", range=1.0, intensity=0.6, flicker=False, when="on", shape="point")
    return p


def _mixer_frame(p):
    """Base, column, the motor head over the bowl and the bowl's cradle arms."""
    _box(p, DARK, (-0.3, 0.02, 0.0), (0.3, 0.4, 0.09), cut=0.035)
    for s in (-1, 1):
        _box(p, DARK, (s * 0.24 - 0.07, -0.36, 0.0), (s * 0.24 + 0.07, 0.06, 0.07), cut=0.025)
    _box(p, CREAM, (-0.11, 0.14, 0.085), (0.11, 0.36, 1.06), cut=0.05)
    _box(p, CREAM, (-0.15, -0.24, 1.04), (0.15, 0.37, 1.31), cut=0.075)
    _box(p, STEEL, (-0.152, -0.245, 1.12), (0.152, -0.15, 1.2), cut=0.04)
    for s in (-1, 1):
        _tube(p, DARK, [(s * 0.09, 0.15, 0.6), (s * 0.235, 0.0, 0.62), (s * 0.235, -0.1, 0.66)], 0.028)


def _mixer_bowl(p):
    """The steel bowl, open so that one sees into it, with dough at its bottom and two ears on the cradle."""
    _lathe(p, STEEL, [(0.42, 0.08), (0.44, 0.15), (0.5, 0.205), (0.73, 0.22), (0.745, 0.235), (0.75, 0.21), (0.52, 0.19),
                      (0.465, 0.12), (0.45, 0.05)], at=(0, -0.09), n=16)
    _heap(p, MASH, (0, -0.09, 0.455), (0.13, 0.13), 0.09)
    for s in (-1, 1):
        _box(p, STEEL, (min(s * 0.205, s * 0.25), -0.125, 0.635), (max(s * 0.205, s * 0.25), -0.065, 0.69), cut=0.008)


@piece("FloorMixer01")
def floor_mixer():
    """SL_FloorMixer_01 (0.62 x 0.80 x 1.31): feet and base, column, motor head; planetary disc with an off-center spiral hook; a
    hollow bowl with dough on cradle arms; speed lever with a knob on the side; a wire guard ring round the bowl's top; switches."""
    p = school.Prop("SL_FloorMixer_01")
    _mixer_frame(p)
    _mixer_bowl(p)
    _disc(p, STEEL, (0, -0.09, 1.015), 0.11, 0.06, n=16)
    _disc(p, DARK, (0.035, -0.11, 0.97), 0.05, 0.04, n=12)
    hook = [(0.035, -0.11, 0.97), (0.035, -0.11, 0.78)]
    hook += [(0.035 + 0.07 * sin(a), -0.11 + 0.07 * (cos(a) - 1) + 0.04, 0.72 - 0.026 * k)
             for k, a in enumerate([pi * k / 4 for k in range(9)])]
    _tube(p, DARK, hook, 0.017, n=8)
    ring = [(0.255 * cos(2 * pi * k / 20), -0.09 + 0.255 * sin(2 * pi * k / 20), 0.82) for k in range(20)]
    _tube(p, STEEL, ring, 0.008, n=5, closed=True)
    for k in range(10, 21):
        x, y, z = ring[k % 20]
        _tube(p, STEEL, [(x, y, z), (x * 0.9, -0.09 + (y + 0.09) * 0.9, 0.99)], 0.005, n=4)
    upper = [(x * 0.9, -0.09 + (y + 0.09) * 0.9, 0.99) for x, y, _ in (ring[k % 20] for k in range(10, 21))]
    _tube(p, STEEL, upper, 0.008, n=5)
    for s in (-1, 1):
        _tube(p, STEEL, [(s * 0.229, -0.09, 0.99), (s * 0.14, -0.05, 1.07)], 0.009)
    _disc(p, STEEL, (0.158, 0.1, 1.17), 0.035, 0.022, axis=X_AXIS)
    _tube(p, STEEL, [(0.163, 0.1, 1.17), (0.21, 0.02, 1.26)], 0.012)
    _ball(p, BLACK, (0.21, 0.02, 1.26), 0.028)
    for y, colour in ((-0.04, C_GLOW_GREEN), (0.03, RED)):
        _disc(p, colour, (-0.152, y, 1.17), 0.022, 0.018, axis=X_AXIS)
    return p


def _kettle_stand(p):
    """Two side posts on a braced base with the trunnion bearings."""
    for s in (-1, 1):
        x = s * 0.4
        _box(p, DARK, (x - 0.05, -0.2, 0.0), (x + 0.05, 0.26, 0.05), cut=0.016)
        _box(p, STEEL, (x - 0.045, -0.06, 0.045), (x + 0.045, 0.06, 0.74), cut=0.016)
        _disc(p, STEEL, (x, 0, 0.74), 0.065, 0.092, axis=X_AXIS, n=12)
    _tube(p, STEEL, [(-0.4, 0.17, 0.035), (0.4, 0.17, 0.035)], 0.024, n=8)
    _tube(p, STEEL, [(-0.4, 0.04, 0.22), (0.4, 0.04, 0.22)], 0.02, n=8)


def _kettle_crank(p):
    """The tilting crank on the right trunnion: a spoked wheel with a grip."""
    x = 0.475
    _disc(p, DARK, (x - 0.015, 0, 0.74), 0.024, 0.05, axis=X_AXIS)
    rim = [(x, 0.13 * cos(2 * pi * k / 16), 0.74 + 0.13 * sin(2 * pi * k / 16)) for k in range(16)]
    _tube(p, BLACK, rim, 0.013, n=6, closed=True)
    for k in (0, 4, 8, 12):
        _tube(p, DARK, [(x, 0, 0.74), rim[k]], 0.01, n=5)
    _tube(p, BLACK, [(x, rim[2][1], rim[2][2]), (x + 0.07, rim[2][1], rim[2][2])], 0.017, n=8)


@piece("SoupKettle01")
def soup_kettle():
    """SL_SoupKettle_01 (1.00 x 0.62 x 0.99): two posts on a braced base carry `Kettle` (a hollow steel bowl with soup, pouring lip
    and ladle) on trunnion pins, tilting forward; a spoked crank wheel on the right post."""
    p = school.Prop("SL_SoupKettle_01")
    _kettle_stand(p)
    _kettle_crank(p)
    with p.part("Kettle", pivot=(0, 0, 0.74), kind=C_HINGE, axis=X_AXIS, limit=60):
        _lathe(p, STEEL, [(0.46, 0.1), (0.51, 0.22), (0.6, 0.28), (0.87, 0.29), (0.885, 0.31), (0.9, 0.3), (0.895, 0.272),
                          (0.62, 0.255), (0.54, 0.19), (0.515, 0.08)], n=18)
        _lathe(p, ORANGE, [(0.515, 0.08), (0.55, 0.19), (0.63, 0.253), (0.79, 0.262)], n=18)
        for i in range(12):
            a = 2.4 * i
            r = 0.05 + 0.015 * i
            _ball(p, (PEA, CHEESE, MEAT)[i % 3], (r * cos(a), r * sin(a), 0.788), 0.022, n=5)
        for s in (-1, 1):
            _disc(p, DARK, (s * 0.325, 0, 0.74), 0.03, 0.09, axis=X_AXIS)
        _box(p, STEEL, (-0.05, -0.345, 0.875), (0.05, -0.28, 0.898), cut=0.012)
        _ladle(p, (0.08, 0.05, 0.79), (0.45, 0.35), length=0.24, colour=DARK)
    return p


@piece("LunchTrash01")
def canteen_bin():
    """SL_LunchTrash_01 (0.62 x 0.62 x 1.00): a tall round bin, hollow, with a rim, two handles and trash in it, sitting on a
    five-caster dolly."""
    p = school.Prop("SL_LunchTrash_01")
    _disc(p, BLACK, (0, 0, 0.13), 0.27, 0.035, n=16)
    for k in range(5):
        a = 2 * pi * k / 5 + 0.3
        school.caster(p, 0.21 * cos(a), 0.21 * sin(a), 0.116, radius=0.045, yaw=72 * k)
    _lathe(p, GREEN, [(0.145, 0.235), (0.17, 0.25), (0.9, 0.29), (0.91, 0.31), (0.95, 0.31), (0.95, 0.275), (0.2, 0.225),
                          (0.19, 0.1)], n=18)
    for z in (0.34, 0.74):
        _lathe(p, C_OFFICE_DARK, [(z, 0.25), (z + 0.004, 0.292), (z + 0.03, 0.293), (z + 0.034, 0.256)], n=18)
    _lathe(p, "shadow", [(0.19, 0.1), (0.83, 0.262)], n=18)
    for i in range(9):
        a = 2.4 * i
        r = 0.02 + 0.02 * i
        colour = (C_PAPER, LABEL, BLUE, BREAD)[i % 4]
        _box(p, colour, (r * cos(a) - 0.055, r * sin(a) - 0.045, 0.812 + 0.0021 * i),
             (r * cos(a) + 0.055, r * sin(a) + 0.045, 0.86 + 0.0048 * i), cut=0.022)
    _carton(p, -0.08, -0.06, 0.845)
    for s in (-1, 1):
        _tube(p, C_OFFICE_DARK, [(s * 0.3, -0.09, 0.9), (s * 0.355, -0.07, 0.9), (s * 0.355, 0.07, 0.9), (s * 0.3, 0.09, 0.9)], 0.018)
    return p


# ---- wall pieces and the condiment stand ----------------------------------------------------------------------------------------

def _icon_apple(cx, cz):
    return [(RED, _rounds(cx - 0.035, cz - 0.01, 0.07, 0.085)), (RED, _rounds(cx + 0.035, cz - 0.01, 0.07, 0.085)),
            (C_WOOD_DARK, school.line((cx, cz + 0.06), (cx + 0.015, cz + 0.11), 0.014)),
            (GREEN, _rounds(cx + 0.055, cz + 0.095, 0.04, 0.018))]


def _rounds(cx, cz, rx, rz, n=14):
    return school.kit.oval(cx, cz, rx, rz, n=n)


def _quad(cx, cz, w, h, radius=0.012):
    return school.kit.rrect(cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2, radius, seg=2)


def _icon_burger(cx, cz):
    bun = [(cx + 0.11 * cos(pi * k / 10), cz + 0.025 + 0.075 * sin(pi * k / 10)) for k in range(11)]
    return [(BREAD, bun), (GREEN, _quad(cx, cz + 0.008, 0.245, 0.022)), ("leather_brown", _quad(cx, cz - 0.022, 0.23, 0.034)),
            (CHEESE, [(cx - 0.11, cz - 0.004), (cx - 0.03, cz - 0.004), (cx - 0.07, cz - 0.04)]),
            (BREAD, _quad(cx, cz - 0.062, 0.22, 0.038, 0.018))]


def _icon_carton(cx, cz):
    return [(LABEL, [(cx - 0.06, cz - 0.1), (cx + 0.06, cz - 0.1), (cx + 0.06, cz + 0.05), (cx, cz + 0.105), (cx - 0.06, cz + 0.05)]),
            (BLUE, _quad(cx, cz - 0.02, 0.12, 0.07, 0.004)), (LABEL, _rounds(cx, cz - 0.02, 0.022, 0.022, 10)),
            (BLUE, _quad(cx, cz + 0.112, 0.07, 0.018, 0.004))]


def _icon_pizza(cx, cz):
    crust = [(cx - 0.11, cz + 0.07), (cx - 0.055, cz + 0.095), (cx, cz + 0.103), (cx + 0.055, cz + 0.095), (cx + 0.11, cz + 0.07)]
    marks = [(CHEESE, [*crust, (cx, cz - 0.11)]), (BREAD, school.stroke(crust, 0.03))]
    return marks + [(SAUCE, _rounds(cx + dx, cz + dz, 0.022, 0.022, 10)) for dx, dz in ((-0.035, 0.035), (0.04, 0.03), (0.0, -0.035))]


def _icon_drumstick(cx, cz):
    return [(BREAD, _rounds(cx - 0.025, cz + 0.02, 0.085, 0.07)), (PORCELAIN, school.line((cx + 0.03, cz - 0.02), (cx + 0.1, cz - 0.075),
                                                                                         0.03)),
            (PORCELAIN, _rounds(cx + 0.098, cz - 0.092, 0.022, 0.022, 8)), (PORCELAIN, _rounds(cx + 0.116, cz - 0.068, 0.022, 0.022, 8))]


def _icon_salad(cx, cz):
    bowl = [(cx + 0.11 * cos(pi + pi * k / 10), cz - 0.01 + 0.085 * sin(pi + pi * k / 10)) for k in range(11)]
    leaves = [(GREEN if k % 2 else PEA, _rounds(cx - 0.07 + 0.035 * k, cz + 0.015 + 0.012 * (k % 2), 0.035, 0.032, 10))
              for k in range(5)]
    return leaves + [(RED, _rounds(cx - 0.02, cz + 0.045, 0.02, 0.02, 8)), (ORANGE, _rounds(cx + 0.05, cz + 0.038, 0.018, 0.018, 8)),
                     (BLUE, bowl)]


@piece("MenuBoard01")
def menu_board():
    """SL_MenuBoard_01 (1.50 x 0.04 x 1.05): a wood frame on the wall; six cream cards each with a flat food picture and a price bar;
    a colored band along the top."""
    p = school.Prop("SL_MenuBoard_01")
    marks = [(YELLOW, _quad(0, 0.405, 1.34, 0.09, 0.02))]
    marks += [(RED, _rounds(x, 0.405, 0.025, 0.025, 10)) for x in (-0.54, -0.27, 0.0, 0.27, 0.54)]
    icons = (_icon_apple, _icon_burger, _icon_carton, _icon_pizza, _icon_drumstick, _icon_salad)
    for k, icon in enumerate(icons):
        cx, cz = -0.46 + 0.46 * (k % 3), 0.155 - 0.4 * (k // 3)
        marks.append((CREAM, _quad(cx, cz, 0.42, 0.35, 0.025)))
        marks += icon(cx, cz + 0.025)
        marks.append((DARK, _quad(cx - 0.04, cz - 0.135, 0.2, 0.022, 0.008)))
        marks.append((RED, _quad(cx + 0.13, cz - 0.135, 0.07, 0.028, 0.008)))
    school.board(p, C_WOOD_LIGHT, "roof_green", (1.5, 1.05), marks, depth=0.04, border=0.055, recess=0.012)
    return p


def _pump(p, x, y, z, colour):
    """A pump dispenser: a round tub, a collar, the plunger and its spout toward the front."""
    _lathe(p, colour, [(z, 0.07), (z + 0.01, 0.078), (z + 0.2, 0.078), (z + 0.215, 0.066)], at=(x, y), n=12)
    _disc(p, BLACK, (x, y, z + 0.228), 0.032, 0.03)
    _tube(p, STEEL, [(x, y, z + 0.23), (x, y, z + 0.3), (x, y - 0.09, z + 0.3), (x, y - 0.11, z + 0.272)], 0.011)
    _disc(p, BLACK, (x, y, z + 0.305), 0.028, 0.024)


@piece("CondimentStand01")
def condiment_stand():
    """SL_CondimentStand_01 (0.95 x 0.55 x 1.25): a cabinet on glides with two doors' panels and a countertop; on it three pump
    dispensers (ketchup, mustard, relish), a napkin holder, salt and pepper, two cups of spoons."""
    p = school.Prop("SL_CondimentStand_01")
    for x in (-0.4, 0.4):
        for y in (-0.2, 0.2):
            school.glide(p, x, y, 0.03, 0.05)
    _box(p, "fabric_mustard", (-0.45, -0.25, 0.045), (0.45, 0.25, 0.86), cut=0.015)
    for s in (-1, 1):
        _box(p, C_WOOD_LIGHT, (min(s * 0.02, s * 0.41), -0.258, 0.12), (max(s * 0.02, s * 0.41), -0.244, 0.76), cut=0.004)
        _disc(p, STEEL, (s * 0.06, -0.264, 0.52), 0.016, 0.022, axis=Y_AXIS)
    _box(p, "laminate", (-0.475, -0.275, 0.855), (0.475, 0.275, 0.895), cut=0.012)
    for x, colour in ((-0.34, RED), (-0.16, YELLOW), (0.02, GREEN)):
        _pump(p, x, 0.08, 0.893, colour)
    _box(p, STEEL, (0.14, -0.02, 0.893), (0.3, 0.13, 0.91))
    for y in (-0.02, 0.118):
        _box(p, STEEL, (0.14, y, 0.905), (0.3, y + 0.012, 1.04), cut=0.003)
    _box(p, C_PAPER, (0.155, -0.009, 0.908), (0.285, 0.119, 1.06), cut=0.006)
    for x, colour in ((0.36, PORCELAIN), (0.43, DARK)):
        _lathe(p, colour, [(0.893, 0.026), (0.97, 0.022)], at=(x, -0.13), n=10)
        _lathe(p, STEEL, [(0.968, 0.023), (0.99, 0.018)], at=(x, -0.13), n=10)
    for x in (-0.3, -0.14):
        _lathe(p, C_TILE_BLUE, [(0.893, 0.045), (1.01, 0.055), (1.01, 0.048), (0.91, 0.038)], at=(x, -0.14), n=10)
        for k in range(4):
            top = (x + 0.035 * cos(1.6 * k), -0.14 + 0.035 * sin(1.6 * k), 1.08)
            _tube(p, STEEL, [(x, -0.14, 0.91), top], 0.005, n=4)
            decor.blob(p, STEEL, top, (0.013, 0.008, 0.02), n=6, rings=2)
    return p


def _hung_tool(p, x, kind):
    """One tool on the rail: a hook over the rail, its handle and the working end."""
    _tube(p, DARK, [(x, -0.045, 0.165), (x, -0.062, 0.19), (x, -0.078, 0.165), (x, -0.078, 0.13)], 0.005, n=5)
    length = {C_LADLE: 0.3, "big": 0.36, C_SLOTTED: 0.3, C_SPATULA: 0.26, "whisk": 0.2, "fork": 0.3}[kind]
    low = 0.135 - length
    _tube(p, STEEL, [(x, -0.078, 0.14), (x, -0.078, low)], 0.008, n=6)
    _tube(p, BLACK, [(x, -0.078, 0.125), (x, -0.078, 0.02)], 0.013, n=8)
    if kind in (C_LADLE, "big"):
        r = 0.052 if kind == C_LADLE else 0.07
        _lathe(p, STEEL, [(-0.1, r * 0.55), (-0.078, r * 0.9), (-0.055, r), (-0.055, r * 0.88), (-0.09, r * 0.45)],
               at=(x, low - r * 0.7), n=12, axis=Y_AXIS)
    elif kind == C_SLOTTED:
        school.kit.painted(p, STEEL, school.kit.oval(x, low - 0.05, 0.05, 0.065, n=12),
                           [(None, _quad(x + dx, low - 0.05, 0.012, 0.075, 0.005)) for dx in (-0.024, 0.0, 0.024)],
                           lambda u, v: (u, -0.084, v), (0, -1, 0), depth=(0, 0.01, 0))
    elif kind == C_SPATULA:
        _box(p, STEEL, (x - 0.045, -0.083, low - 0.1), (x + 0.045, -0.074, low + 0.008), cut=0.012)
    elif kind == "fork":
        _box(p, STEEL, (x - 0.026, -0.083, low - 0.014), (x + 0.026, -0.074, low + 0.008))
        for dx in (-0.018, 0.018):
            _box(p, STEEL, (x + dx - 0.006, -0.082, low - 0.09), (x + dx + 0.006, -0.075, low - 0.01))
    else:
        for k in range(4):
            a = pi * k / 4
            loop = [(x + 0.045 * sin(pi * i / 8) * cos(a) * side, -0.078 + 0.045 * sin(pi * i / 8) * sin(a) * side,
                     low - 0.13 * sin(pi * i / 16)) for side, i in [(1, i) for i in range(9)] + [(-1, i) for i in range(7, -1, -1)]]
            _tube(p, STEEL, loop, 0.0035, n=4)


@piece("LadleRack01")
def ladle_rack():
    """SL_LadleRack_01 (1.00 x 0.12 x 0.60): a steel rail on two wall brackets with six hooked tools: ladle, large ladle, slotted
    spoon, spatula, whisk, meat fork."""
    p = school.Prop("SL_LadleRack_01")
    for x in (-0.46, 0.46):
        _box(p, DARK, (x - 0.03, -0.012, 0.11), (x + 0.03, 0.0, 0.23), cut=0.004)
        _tube(p, DARK, [(x, -0.008, 0.17), (x, -0.062, 0.17)], 0.012)
    _tube(p, STEEL, [(-0.49, -0.062, 0.17), (0.49, -0.062, 0.17)], 0.013, n=8)
    for x, kind in zip((-0.36, -0.21, -0.06, 0.09, 0.23, 0.36), (C_LADLE, "big", C_SLOTTED, C_SPATULA, "whisk", "fork")):
        _hung_tool(p, x, kind)
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
