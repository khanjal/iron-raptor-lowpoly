"""School hall pieces: lockers, changing bench, trophies and cases, hall benches, drinking fountains, lost-and-found, coat pegs and bins.

Run:  blender --python art/scripts/school_hall.py
Sizes are in docs/assets/briefs/school.md. Front is -Y; the back stands against a wall.

Locker_01 (0.92 x 0.38 x 1.83)
  plinth     dark base, set back at the front                              on the floor, under the carcass
  carcass    one lined box open to the front, two dividers                 0.10 to 1.83
  shelves    one in each bay at 1.45, with three hooks under it            between the walls
  Door1..3   slab with louver slots cut top and bottom, number plate,      hinged on its left edge (two exposed hinges),
             a recessed cup with a lift handle                             opens 110 degrees

The others (parts, and what they touch):
  Locker_02/03/05  the same plinth and carcass; dividers and shelves wall to wall, a hook per door, doors hinged on the left.
                   05: dented sheet; its right door hangs from the bent top hinge and lies against the left door's face.
  Locker_04, 06    one 0.305 bay. 04: books on the shelf, coat on the hook, shoes on the floor, mirror and snapshots on the door.
                   06: clear inside 0.28 x 0.34 x 1.70, hooks high, a wedge top from 1.83 up to the wall.
  benches          boards or a cushion on pedestals, cast ends or tapered legs.
  trophies         stepped base, turned stem, cup / figure / star / shield / medal. Cases: lined box, glass shelves on brackets,
                   trophies standing on them; 01 has two sliding doors in separate tracks, 02 two hinged doors.
  fountains        basin with a hollow and drain, spout inside its guard, push bar or faucet; back panel or pedestal under it.
  lost and found   01: slat bin, a heap of clothes and what lies on it. 02: rail on two end frames, coats on S hooks, low shelf.
  coat hooks       wall rail, six pegs; coats and a bag hang by their loops.
  bins             hollow with a liner edge; a swing flap in the hood (01), a flap in each of three lid openings (02).
"""

import sys
from collections import namedtuple
from math import cos, pi, radians, sin
from pathlib import Path

import bpy  # noqa: F401  before mathutils: the venv build only has mathutils once bpy is in
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as school

BODY, DOOR, LINING, BASE = "office_grey", "truck_blue", "office_dark", "black"
METAL, PLATE, HANDLE, CUP = "metal_galv", "paint_white", "metal_dark", "shadow"

RED, GREEN, ORANGE, YELLOW, BURGUNDY = "label_red", "tractor_green", "basket_orange", "paint_yellow", "barn_red"
BLUE, TEAL, NAVY, LINEN = "label_blue", "trailer_teal", "navy", "linen"
GOLD, WOOD, OAK = "gold", "wood_dark", "wood_light"
FIRST, SECOND = "Door1", "Door2"                # the doors that are named in more than one place
WIDTH, BACK, BOTTOM, TOP = 0.92, 0.19, 0.10, 1.83
FACE, THICK = -0.183, 0.016                     # the doors' face and thickness
FRONT = FACE + THICK + 0.002                    # the carcass front, just behind the doors
WALL, SHELF = 0.014, 1.45
BAY = WIDTH / 3
DOOR_HALF = BAY / 2 - 0.008
PIVOT_Y = FACE - 0.007
HINGES = (0.34, 1.56)

PIECES, piece = school.registry()


def _interior(p, centre):
    """What is inside one bay: the shelf and three hooks under it."""
    half = BAY / 2 - WALL / 2 + 0.002
    school.block(p, LINING, (centre - half, FRONT + 0.012, SHELF), (centre + half, BACK - WALL + 0.002, SHELF + 0.012))
    back = BACK - WALL + 0.002
    for dx, z in ((-0.07, SHELF - 0.05), (0.07, SHELF - 0.05), (0.0, SHELF - 0.16)):
        school.block(p, METAL, (centre + dx - 0.012, back - 0.008, z - 0.022), (centre + dx + 0.012, back, z + 0.022))
        school.bent_tube(p, METAL, [(centre + dx, back - 0.004, z), (centre + dx, back - 0.07, z - 0.035),
                                    (centre + dx, back - 0.095, z + 0.005)], 0.006, bend=0.025, n=4, seg=1)


# how one locker door is dressed: louver slots at the top and the bottom, the number plate (from, to), the lift handle and the hinges
DoorStyle = namedtuple("DoorStyle", "top_slots low_slots slot_len low_top plate handle_z hinges hinge_half handle_scale plain")
TALL = DoorStyle(4, 3, 0.17, 0.19, (1.50, 1.545), 1.02, HINGES, 0.04, 1.0, False)


def _marks(centre, rect, style, handle_x):
    z0, z1 = rect[2], rect[3]
    marks = school.slots(centre, z1 - 0.07, style.top_slots, style.slot_len, pitch=0.032)
    marks += school.slots(centre, z0 + style.low_top, style.low_slots, style.slot_len, pitch=0.032)
    if style.plain:                                     # small doors: square-ended slots, half the triangles
        marks = [(colour, hole[::2]) for colour, hole in marks]
    marks.append((PLATE, school.kit.rrect(centre - 0.045, centre + 0.045, style.plate[0], style.plate[1], 0.008, seg=1)))
    k, hz = style.handle_scale, style.handle_z
    marks.append((None, school.kit.rrect(handle_x - 0.026, handle_x + 0.026, hz - 0.065 * k, hz + 0.065 * k, 0.012, seg=1)))
    return marks


def _handle(p, handle_x, style):
    """The cup behind the handle hole, and the lift tab in it."""
    k, hz = style.handle_scale, style.handle_z
    school.block(p, CUP, (handle_x - 0.032, FACE + THICK - 0.003, hz - 0.072 * k), 
                 (handle_x + 0.032, FACE + THICK + 0.0015, hz + 0.072 * k))
    school.block(p, HANDLE, (handle_x - 0.014, FACE + 0.001, hz - 0.03 * k), (handle_x + 0.014, FACE + THICK - 0.002, hz + 0.012 * k),
                 cut=0.0 if style.plain else 0.004)


def _door(p, role, colour, rect, style, rest=0.0, swing=110):
    """A door from rect (left, right, bottom, top), hinged on its left edge. `rest` is how far it stands open (degrees, negative)."""
    left, right, z0, z1 = rect
    centre, handle_x = (left + right) / 2, right - 0.05
    outline = school.kit.rrect(left, right, z0, z1, 0.008, seg=1)
    with p.part(role, pivot=(left, PIVOT_Y, (z0 + z1) / 2), axis="z", limit=-swing, rest=rest):
        school.kit.painted(p, colour, outline, _marks(centre, rect, style, handle_x), lambda u, v: (u, FACE, v), (0, -1, 0),
                           depth=(0, THICK, 0))
        _handle(p, handle_x, style)
        for z in style.hinges:
            school.hinge_leaf(p, METAL, left, PIVOT_Y, z, half=style.hinge_half)
    for z in style.hinges:
        school.hinge_fixed(p, METAL, left, PIVOT_Y, z, half=style.hinge_half, reach=FRONT - PIVOT_Y + 0.001)


@piece("Locker01")
def three_lockers():
    p = school.Prop("SL_Locker_01")
    half = WIDTH / 2
    school.block(p, BASE, (-half + 0.012, FRONT + 0.03, 0.0), (half - 0.012, BACK - 0.012, BOTTOM + 0.004), cut=0.008)
    school.carcass(p, BODY, LINING, (-half, FRONT, BOTTOM), (half, BACK, TOP), wall=WALL)
    for s in (-0.5, 0.5):
        x = s * BAY
        school.block(p, BODY, (x - WALL / 2, FRONT, BOTTOM + WALL - 0.002), (x + WALL / 2, BACK - WALL + 0.002, TOP - WALL + 0.002))
    for k in range(3):
        centre = (k - 1) * BAY
        _interior(p, centre)
        _door(p, f"Door{k + 1}", DOOR, (centre - DOOR_HALF, centre + DOOR_HALF, BOTTOM + 0.015, TOP - 0.015), TALL)
    return p


# ---- other locker banks: same depth, height and base as Locker_01 -----------------------------------------------------------------

LOW_DOOR = DoorStyle(3, 0, 0.17, 0.11, (0.0, 0.0), 0.0, (), 0.03, 0.85, True)
BOX_DOOR = DoorStyle(2, 0, 0.15, 0.0, (0.0, 0.0), 0.0, (), 0.02, 0.55, True)


def _cabinet(p, width, body=BODY):
    """The plinth and the lined carcass every bank stands in."""
    half = width / 2
    school.block(p, BASE, (-half + 0.012, FRONT + 0.03, 0.0), (half - 0.012, BACK - 0.012, BOTTOM + 0.004), cut=0.008)
    school.carcass(p, body, LINING, (-half, FRONT, BOTTOM), (half, BACK, TOP), wall=WALL)


def _upright(p, x):
    school.block(p, BODY, (x - WALL / 2, FRONT, BOTTOM + WALL - 0.002), (x + WALL / 2, BACK - WALL + 0.002, TOP - WALL + 0.002))


def _level(p, width, z, colour=BODY):
    """A shelf wall to wall with its front flush with the carcass."""
    half = width / 2 - WALL + 0.002
    school.block(p, colour, (-half, FRONT + 0.001, z - 0.006), (half, BACK - WALL + 0.003, z + 0.006))


def _hook(p, x, z):
    """A coat hook on the back wall: plate and a wire that comes forward and turns up."""
    back = BACK - WALL + 0.002
    school.block(p, METAL, (x - 0.012, back - 0.008, z - 0.022), (x + 0.012, back, z + 0.022))
    school.bent_tube(p, METAL, [(x, back - 0.004, z), (x, back - 0.07, z - 0.035), (x, back - 0.095, z + 0.005)], 0.006,
                     bend=0.025, n=4, seg=1)


def _styled(style, z0, z1):
    """A short door's style with the plate, handle and hinges put at the right heights for a door from z0 to z1."""
    height = z1 - z0
    top = z1 - 0.045 - 0.032 * style.top_slots
    if style.top_slots > 2:
        return style._replace(plate=(top - 0.045, top), handle_z=z0 + height * 0.45, hinges=(z0 + 0.07, z1 - 0.07))
    return style._replace(plate=(top - 0.032, top), handle_z=z0 + height * 0.38, hinges=(z0 + height / 2,))


def _bank(p, colour, width, columns, levels, style):
    """A grid of doors, one hook behind each, the dividers and shelves between them."""
    bay = width / columns
    step = (TOP - BOTTOM) / levels
    for c in range(1, columns):
        _upright(p, -width / 2 + bay * c)
    for k in range(1, levels):
        _level(p, width, BOTTOM + step * k)
    for c in range(columns):
        centre = -width / 2 + bay * (c + 0.5)
        for k in range(levels):
            z0, z1 = BOTTOM + step * k + 0.014, BOTTOM + step * (k + 1) - 0.014
            _hook(p, centre, z1 - 0.07)
            rect = (centre - bay / 2 + 0.008, centre + bay / 2 - 0.008, z0, z1)
            _door(p, f"Door{(levels - 1 - k) * columns + c + 1}", colour, rect, _styled(style, z0, z1))


@piece("Locker02")
def double_tier():
    p = school.Prop("SL_Locker_02")
    _cabinet(p, WIDTH)
    _bank(p, RED, WIDTH, 3, 2, LOW_DOOR)
    return p


@piece("Locker03")
def box_lockers():
    p = school.Prop("SL_Locker_03")
    _cabinet(p, 0.61)
    _bank(p, GREEN, 0.61, 2, 5, BOX_DOOR)
    return p


# ---- cloth ------------------------------------------------------------------------------------------------------------------------

COAT_ROWS = (  # (depth below the collar, half width / shoulder, half depth, fold)
    (0.000, 0.34, 0.017, 0.00), (0.060, 1.00, 0.030, 0.06), (0.140, 0.90, 0.038, 0.16),
    (0.300, 0.80, 0.036, 0.26), (0.460, 0.90, 0.040, 0.34), (0.520, 0.96, 0.042, 0.40))
COAT_SIDES = 12
ZIP_AT = 9              # the point of a coat ring that faces the front (-Y)


def _coat_point(centre, top, row, k, width, long):
    drop, share, deep, fold = row
    a = 2 * pi * k / COAT_SIDES
    wave = 1 + fold * sin(5 * a + 0.7)
    return (centre[0] + width * share * cos(a) * (1 + 0.25 * fold * sin(7 * a)), centre[1] + deep * sin(a) * wave,
            top - drop * long)


def _sleeve(p, colour, trim, side, centre, top, width, long):
    x, y = centre
    path = [(x + side * width * 0.62, y, top - 0.050), (x + side * width * 1.04, y - 0.004, top - 0.105),
            (x + side * width * 1.20, y - 0.006, top - 0.22 * long - 0.05), (x + side * width * 1.14, y - 0.016, top - 0.43 * long),
            (x + side * width * 1.18, y - 0.026, top - 0.54 * long)]
    thick = min(width * 0.29, 0.036)
    school.lib.sweep(p, colour, path, [thick * 0.9, thick * 1.1, thick, thick * 0.92, thick * 0.78], n=6)
    end, before = path[-1], path[-2]
    cuff = [tuple(e + (b - e) * 0.16 for e, b in zip(end, before)), tuple(e - (b - e) * 0.04 for e, b in zip(end, before))]
    school.lib.sweep(p, trim, cuff, thick * 0.9, n=6)


def _coat(p, colour, trim, hook, width, long):
    """A coat hanging by its loop from a peg whose rod passes through `hook` (x, y, z): body with folds, two sleeves, collar, zip."""
    x, y, z = hook
    centre, top = (x, y), z - 0.028
    rings = [[_coat_point(centre, top, row, k, width, long) for k in range(COAT_SIDES)] for row in COAT_ROWS]
    school.lib.skin(p, colour, rings)
    for side in (-1, 1):
        _sleeve(p, colour, trim, side, centre, top, width, long)
    collar = [(x + width * 0.37 * cos(a), y + 0.021 * sin(a), top - 0.0065 - 0.006 * max(0.0, -sin(a)))
              for a in (2 * pi * k / 6 for k in range(6))]
    school.lib.sweep(p, trim, collar, 0.012, n=4, closed=True)
    front = [_coat_point(centre, top, row, ZIP_AT, width, long) for row in COAT_ROWS[1:]]
    school.lib.sweep(p, trim, [(px, py - 0.001, pz) for px, py, pz in front], 0.006, n=4)
    loop = [(x + 0.013 * cos(a), y, z - 0.011 + 0.019 * sin(a)) for a in (2 * pi * k / 6 for k in range(6))]
    school.lib.sweep(p, trim, loop, 0.0038, n=4, closed=True)


def _book(p, colour, lo, hi, page="paper"):
    """A standing book: covers and spine in `colour`, the page edges showing on top."""
    school.block(p, colour, lo, hi, cut=0.003)
    school.block(p, page, (lo[0] + 0.004, lo[1] + 0.006, hi[2] - 0.006), (hi[0] - 0.004, hi[1] - 0.004, hi[2] + 0.002))


def _locker_load(p):
    """Books on the shelf, a lunch box and a pair of shoes on the floor, the coat on its hook."""
    base = SHELF + 0.012
    for colour, x, wide, tall in (("book_red", -0.11, 0.032, 0.22), ("book_blue", -0.075, 0.028, 0.245),
                                  ("book_green", -0.044, 0.036, 0.20), (YELLOW, -0.005, 0.026, 0.23)):
        _book(p, colour, (x, -0.02, base), (x + wide, 0.14, base + tall))
    school.block(p, "book_blue", (0.03, -0.10, base), (0.125, 0.08, base + 0.035), cut=0.004)
    school.block(p, "paper", (0.04, -0.102, base + 0.008), (0.115, 0.07, base + 0.027))
    floor = BOTTOM + WALL
    for x in (-0.062, 0.018):
        _shoe(p, (x + 0.02, -0.025, floor), RED, PLATE)
    _drop_hook(p, 0.012, -0.06, SHELF)
    _coat(p, "fabric_blue", NAVY, (0.012, -0.06, SHELF - 0.085), 0.082, 1.15)


def _drop_hook(p, x, y, under):
    """A coat hook screwed to the underside of the shelf, near the front: a plate and a wire that turns up toward the door."""
    school.block(p, METAL, (x - 0.014, y - 0.004, under - 0.006), (x + 0.014, y + 0.05, under + 0.002))
    school.bent_tube(p, METAL, [(x, y + 0.03, under - 0.004), (x, y + 0.03, under - 0.075), (x, y - 0.014, under - 0.094),
                                (x, y - 0.035, under - 0.062)], 0.006, bend=0.022, n=4, seg=1)


def _shoe(p, at, upper, sole):
    """A sneaker 25 cm long, toe toward -Y, standing on `at`."""
    x, y, z = at
    outline = school.kit.rrect(x - 0.040, x + 0.040, y - 0.125, y + 0.115, 0.036, seg=2)
    school.kit.slab(p, sole, outline, "z", z, z + 0.022, bev=0.006)
    rings = []
    for dy, half, high in ((-0.112, 0.022, 0.040), (-0.085, 0.034, 0.055), (-0.02, 0.035, 0.064), (0.02, 0.035, 0.092),
                           (0.07, 0.035, 0.100), (0.102, 0.026, 0.088)):
        rings.append([(x + half * u, y + dy, z + 0.018 + (high - 0.018) * v)
                      for u, v in ((-1, 0), (-1, 0.55), (-0.55, 1), (0.55, 1), (1, 0.55), (1, 0))])
    school.lib.skin(p, upper, rings)
    school.block(p, LINING, (x - 0.02, y + 0.025, z + 0.094), (x + 0.02, y + 0.085, z + 0.104), cut=0.006)


def _door_dressing(p, left, right):
    """Inside the open door: a mirror and two snapshots, each with its little picture drawn in."""
    y = FACE + THICK
    mid = (left + right) / 2
    school.block(p, METAL, (mid - 0.062, y - 0.001, 1.34), (mid + 0.062, y + 0.008, 1.52), cut=0.004)
    school.block(p, "glass", (mid - 0.05, y + 0.006, 1.352), (mid + 0.05, y + 0.0095, 1.508))
    _snapshot(p, (mid - 0.045, 1.19), "water_blue", "plant_green", y)
    _snapshot(p, (mid + 0.038, 1.06), "lamp_shade", RED, y)


def _snapshot(p, centre, sky, ground, y):
    cx, cz = centre
    outline = school.kit.rrect(cx - 0.048, cx + 0.048, cz - 0.055, cz + 0.055, 0.003, seg=1)
    marks = [(sky, school.kit.rrect(cx - 0.040, cx + 0.040, cz - 0.040, cz + 0.047, 0.002, seg=1)),
             (ground, [(cx - 0.036, cz - 0.036), (cx + 0.036, cz - 0.036), (cx + 0.01, cz + 0.012), (cx - 0.008, cz - 0.008)]),
             (GOLD, school.dot(cx + 0.02, cz + 0.028, 0.011, n=8))]
    school.kit.painted(p, PLATE, outline, marks, lambda u, v: (u, y + 0.003, v), (0, 1, 0), depth=(0, -0.004, 0))


@piece("Locker04")
def locker_in_use():
    p = school.Prop("SL_Locker_04")
    width = 0.305
    _cabinet(p, width)
    _level(p, width, SHELF + 0.006)
    _locker_load(p)
    z0, z1 = BOTTOM + 0.015, TOP - 0.015
    left, right = -width / 2 + 0.008, width / 2 - 0.008
    _door(p, FIRST, ORANGE, (left, right, z0, z1), TALL, rest=-145, swing=150)
    with p.part(FIRST, pivot=(left, PIVOT_Y, (z0 + z1) / 2), axis="z", limit=-150, rest=-145):
        _door_dressing(p, left, right)
    return p


@piece("Locker06")
def hiding_locker():
    p = school.Prop("SL_Locker_06")
    width = 0.305
    _cabinet(p, width)
    _sloped_top(p, width)
    _hook(p, -0.06, 1.77)
    _hook(p, 0.06, 1.77)
    rect = (-width / 2 + 0.008, width / 2 - 0.008, BOTTOM + 0.015, TOP - 0.015)
    _door(p, FIRST, BURGUNDY, rect, TALL)
    return p


def _sloped_top(p, width):
    """A wedge on the carcass: its front edge at the height of the other banks, rising to the back."""
    half = width / 2
    side = [(FRONT, TOP - 0.004), (BACK, TOP - 0.004), (BACK, TOP + 0.11), (BACK - 0.03, TOP + 0.11), (FRONT, TOP + 0.012)]
    school.lib.prism(p, BODY, side, -half, half, bevel=0.005, plane="x")


# ---- the dented pair ---------------------------------------------------------------------------------------------------------------

DENTED = DoorStyle(4, 3, 0.17, 0.19, (1.50, 1.545), 1.02, HINGES, 0.04, 1.0, False)
SAG = 7.0                                        # degrees the broken door has dropped
TORN = THICK + 0.001                             # how far the bent top hinge holds it out from its place


def _sink(dents, u, v):
    """How far back the sheet is pushed at (u, v): every dent is (u, v, radius, depth), deepest in its middle."""
    return sum(deep * min(1.0, max(0.0, (radius - ((u - cu) ** 2 + (v - cv) ** 2) ** 0.5) / (radius * 0.75)))
               for cu, cv, radius, deep in dents)


def _dent_marks(dents):
    """Rings of door colour that give the sheet points to bend at."""
    return [(YELLOW, school.kit.oval(cu, cv, radius * k, radius * k * 0.85, n=7)) for cu, cv, radius, _ in dents for k in (1.0, 0.55, 0.18)]


def _bent_door(p, rect, dents, corner):
    """A shut or hanging door with dents in it (call inside its part); `corner` is how far the bottom free corner is bent forward."""
    left, right, z0, z1 = rect
    handle_x = right - 0.05
    outline = school.kit.rrect(left, right, z0, z1, 0.008, seg=1)
    marks = _marks((left + right) / 2, rect, DENTED, handle_x) + _dent_marks(dents)
    if corner > 0:
        marks.append((YELLOW, [(right - 0.19, z0 + 0.004), (right - 0.004, z0 + 0.004), (right - 0.004, z0 + 0.22)]))

    def place(u, v):
        lift = corner * max(0.0, 1.0 - (right - u + v - z0) / 0.2)
        return (u, FACE + _sink(dents, u, v) - lift, v)
    school.kit.painted(p, YELLOW, outline, marks, place, (0, -1, 0), depth=(0, THICK, 0))
    _handle(p, handle_x, DENTED)
    for z in DENTED.hinges:
        school.hinge_leaf(p, METAL, left, PIVOT_Y, z)


def _sag(p, role, pivot):
    """Move a part's mesh to where it hangs: forward off its frame and turned down about the top hinge."""
    turn = Matrix.Translation(pivot + Vector((0.0, -TORN, 0.0))) @ Matrix.Rotation(radians(SAG), 4, "Y") @ Matrix.Translation(-pivot)
    for bm in p.groups[role]["parts"].values():
        bmesh.ops.transform(bm, matrix=turn, verts=bm.verts)


@piece("Locker05")
def dented_pair():
    p = school.Prop("SL_Locker_05")
    width = 0.61
    _cabinet(p, width)
    _upright(p, 0.0)
    for centre in (-width / 4, width / 4):
        for dx in (-0.06, 0.06):
            _hook(p, centre + dx, SHELF - 0.05)
    _level(p, width, SHELF + 0.006)
    z0, z1 = BOTTOM + 0.015, TOP - 0.015
    half = width / 4 - 0.008
    top = HINGES[1]
    shut = (-width / 4 - half, -width / 4 + half, z0, z1)
    with p.part(FIRST, pivot=(shut[0], PIVOT_Y, (z0 + z1) / 2), axis="z", limit=-110):
        _bent_door(p, shut, [(-0.17, 0.78, 0.125, 0.045), (-0.11, 1.28, 0.075, 0.03), (-0.2, 0.45, 0.06, 0.022)], 0.0)
    for z in HINGES:
        school.hinge_fixed(p, METAL, shut[0], PIVOT_Y, z, reach=FRONT - PIVOT_Y + 0.001)
    hung = (width / 4 - half, width / 4 + half, z0, z1)
    pivot = Vector((hung[0], PIVOT_Y, top))
    with p.part(SECOND, pivot=(hung[0], PIVOT_Y - TORN, top), axis="y", limit=4):
        _bent_door(p, hung, [(0.2, 0.86, 0.11, 0.022), (0.21, 1.3, 0.065, 0.018)], 0.05)
    _sag(p, SECOND, pivot)
    school.hinge_fixed(p, METAL, hung[0], PIVOT_Y, top, reach=FRONT - PIVOT_Y + 0.001)
    with p.part(SECOND, pivot=(hung[0], PIVOT_Y - TORN, top), axis="y", limit=4):
        school.block(p, METAL, (hung[0] - 0.006, PIVOT_Y - TORN - 0.004, top - 0.004), (hung[0] + 0.02, PIVOT_Y + 0.004, top + 0.028))
    school.block(p, METAL, (-0.012, FRONT - 0.0025, HINGES[0] - 0.035), (0.004, FRONT + 0.002, HINGES[0] + 0.01))
    for z in (HINGES[0] - 0.025, HINGES[0]):
        school.screw(p, (-0.004, FRONT - 0.0025, z), "y", colour=HANDLE)
    return p


# ---- benches ----------------------------------------------------------------------------------------------------------------------

def _screws(p, xs, ys, z):
    for x in xs:
        for y in ys:
            school.screw(p, (x, y, z), "z")


def _pedestal(p, x, top):
    """A steel changing-bench pedestal: floor flange, tube and the plate under the board."""
    school.lib.lathe(p, HANDLE, [(0.0, 0.085), (0.012, 0.085), (0.022, 0.055), (0.03, 0.038)], centre=(x, 0.0), n=12)
    school.lib.lathe(p, HANDLE, [(0.025, 0.032), (top - 0.01, 0.032)], centre=(x, 0.0), n=10)
    school.block(p, HANDLE, (x - 0.045, -0.11, top - 0.014), (x + 0.045, 0.11, top), cut=0.006)
    for dx, dy in ((-0.07, 0.0), (0.07, 0.0), (0.0, -0.07), (0.0, 0.07)):
        school.screw(p, (x + dx, dy, 0.017), "z")


@piece("LockerBench01")
def locker_bench():
    """Board 1.50 x 0.30 x 0.05 on two pedestals 1.10 apart; seat at 0.45."""
    p = school.Prop("SL_LockerBench_01")
    under = 0.40
    school.block(p, OAK, (-0.75, -0.15, under), (0.75, 0.15, 0.45), cut=0.012)
    for x in (-0.55, 0.55):
        _pedestal(p, x, under + 0.001)
        _screws(p, (x,), (-0.07, 0.07), 0.45)
    return p


def _bench_end(p, x):
    """A cast end of the slat bench: front leg, back leg that carries on up as the back post, seat bearer and arm rest."""
    frame = HANDLE
    school.bent_tube(p, frame, [(x, -0.21, 0.0), (x, -0.20, 0.40)], 0.024, n=8)
    school.bent_tube(p, frame, [(x, 0.25, 0.0), (x, 0.17, 0.30), (x, 0.17, 0.46), (x, 0.25, 0.84)], 0.024, bend=0.08, n=8, seg=3)
    school.block(p, frame, (x - 0.022, -0.22, 0.385), (x + 0.022, 0.19, 0.425), cut=0.006)
    school.bent_tube(p, frame, [(x, -0.205, 0.40), (x, -0.215, 0.62), (x, -0.16, 0.65), (x, 0.20, 0.65)], 0.02, bend=0.05, n=8, seg=3)
    school.bent_tube(p, frame, [(x, -0.19, 0.17), (x, 0.205, 0.17)], 0.014)
    for y in (-0.21, 0.25):
        school.glide(p, x, y, radius=0.034)


@piece("HallBench01")
def slat_bench():
    """1.50 x 0.55 x 0.86: two cast ends, five seat slats at 0.45, three back slats leaning with the back posts."""
    p = school.Prop("SL_HallBench_01")
    for x in (-0.68, 0.68):
        _bench_end(p, x)
    for k in range(5):
        y = -0.215 + k * 0.088
        school.block(p, OAK, (-0.75, y, 0.424), (0.75, y + 0.072, 0.45), cut=0.008)
    for z in (0.56, 0.66, 0.76):
        y = 0.17 + (z - 0.46) * 0.08 / 0.38 - 0.034
        school.lib.prism(p, OAK, [(y - 0.011, z - 0.038), (y + 0.013, z - 0.038), (y + 0.029, z + 0.038), (y + 0.005, z + 0.038)],
                         -0.75, 0.75, bevel=0.006, plane="x")
    return p


def _pad(p, colour, centre, size, radius, round_edge):
    """An upholstered cushion: rounded corners in plan, a soft rolled edge and a slight crown."""
    cx, cy, z0 = centre
    wide, deep, high = size

    def ring(pull, z):
        outline = school.kit.rrect(cx - wide / 2 + pull, cx + wide / 2 - pull, cy - deep / 2 + pull, cy + deep / 2 - pull,
                                   max(radius - pull, 0.01), seg=4)
        return school.kit.ring("z", z, outline)

    rings = [ring(round_edge, z0), ring(0, z0 + round_edge), ring(0, z0 + high - round_edge),
             ring(round_edge * 0.35, z0 + high - round_edge * 0.3),
             ring(round_edge, z0 + high - 0.004), ring(deep * 0.35, z0 + high + 0.006)]
    school.kit.skin(p, rings, colour)


@piece("HallBench02")
def padded_bench():
    """1.50 x 0.55 x 0.45: a round-cornered cushion on a wood base with four short tapered legs."""
    p = school.Prop("SL_HallBench_02")
    _pad(p, TEAL, (0.0, 0.0, 0.31), (1.50, 0.55, 0.14), 0.16, 0.035)
    school.kit.slab(p, WOOD, school.kit.rrect(-0.72, 0.72, -0.245, 0.245, 0.13, seg=4), "z", 0.26, 0.315, bev=0.008)
    seam = [(x, y, 0.345) for x, y in school.kit.rrect(-0.751, 0.751, -0.276, 0.276, 0.161, seg=4)]
    school.lib.sweep(p, NAVY, seam, 0.006, n=4, closed=True)
    for x in (-0.6, 0.6):
        for y in (-0.17, 0.17):
            school.lib.lathe(p, WOOD, [(0.012, 0.022), (0.265, 0.038)], centre=(x, y), n=10)
            school.lib.lathe(p, METAL, [(0.0, 0.026), (0.02, 0.024)], centre=(x, y), n=10)
    return p


# ---- trophies ---------------------------------------------------------------------------------------------------------------------

SILVER, COPPER, MARBLE = "metal_galv", "copper", "porcelain"


def _plinth(p, at, colour, size, k, lite=False):
    """A square stepped base at `at` (its underside), `size` (width, height) before scaling by k. Returns its top."""
    x, y, z = at
    half, high = size[0] / 2 * k, size[1] * k
    if lite:                                            # inside a case: one plain block and its plate
        school.block(p, colour, (x - half * 0.9, y - half * 0.9, z), (x + half * 0.9, y + half * 0.9, z + high))
        school.block(p, GOLD, (x - half * 0.5, y - half * 0.9 - 0.003 * k, z + high * 0.3), (x + half * 0.5, y - half * 0.88, z + high * 0.7))
        return z + high
    school.block(p, colour, (x - half, y - half, z), (x + half, y + half, z + high * 0.45), cut=half * 0.12)
    school.block(p, colour, (x - half * 0.82, y - half * 0.82, z + high * 0.4),
                 (x + half * 0.82, y + half * 0.82, z + high), cut=half * 0.1)
    school.block(p, GOLD, (x - half * 0.5, y - half * 0.82 - 0.003 * k, z + high * 0.55), (x + half * 0.5, y - half * 0.8, z + high * 0.85))
    return z + high


def _turned(p, colour, at, profile, k, n):
    """A lathed shape standing at `at`; the profile is (height, radius) before scaling by k."""
    x, y, z = at
    school.lib.lathe(p, colour, [(z + h * k, r * k) for h, r in profile], centre=(x, y), n=n)


def _cup(p, at, metal, base, k=1.0, n=14, lite=False):
    """A two-handled cup, hollow to near its stem: about 0.36 high at k = 1."""
    x, y, _ = at
    top = _plinth(p, at, base, (0.17, 0.075), k, lite) - 0.004 * k
    bowl = [(0.0, 0.055), (0.018, 0.05), (0.03, 0.018), (0.075, 0.016), (0.088, 0.03), (0.1, 0.018), (0.115, 0.04),
            (0.14, 0.078), (0.19, 0.096), (0.27, 0.104), (0.288, 0.112), (0.29, 0.104), (0.27, 0.095), (0.19, 0.087),
            (0.14, 0.068), (0.122, 0.035), (0.12, 0.004)]
    if lite:
        bowl = [(0.0, 0.055), (0.03, 0.018), (0.1, 0.018), (0.15, 0.082), (0.29, 0.11), (0.27, 0.095), (0.14, 0.068),
                (0.12, 0.004)]
    _turned(p, metal, (x, y, top), bowl, k, n)
    for side in (-1, 1):
        path = [(x + side * r * k, y, top + h * k) for h, r in ((0.262, 0.1), (0.272, 0.142), (0.24, 0.158), (0.19, 0.142), (0.152, 0.082))]
        if lite:
            school.lib.sweep(p, metal, [path[0], path[2], path[4]], 0.012 * k, n=4)
        else:
            school.bent_tube(p, metal, path, 0.011 * k, bend=0.03 * k, n=6 if n > 10 else 4, seg=2 if n > 10 else 1)


def _figure(p, at, metal, k, sides=6):
    """A runner holding a ball over their head, about 0.14 high at k = 1."""
    x, y, z = at

    def limb(points, radius):
        school.lib.sweep(p, metal, [(x + dx * k, y + dy * k, z + h * k) for dx, dy, h in points], radius * k, n=sides)

    limb([(-0.03, 0.01, 0.0), (-0.014, 0.0, 0.032), (-0.006, 0.0, 0.062)], 0.009)
    limb([(0.034, -0.012, 0.014), (0.02, -0.02, 0.04), (0.006, 0.0, 0.062)], 0.009)
    limb([(0.0, 0.0, 0.056), (0.0, -0.004, 0.11)], 0.015)
    for side in (-1, 1):
        limb([(side * 0.01, -0.004, 0.102), (side * 0.034, -0.006, 0.118), (side * 0.02, -0.006, 0.15)], 0.0065)
    _turned(p, metal, (x, y - 0.004 * k, z + 0.11 * k), [(0.0, 0.006), (0.006, 0.014), (0.018, 0.014), (0.026, 0.006)], k, sides + 2)
    _turned(p, metal, (x, y - 0.006 * k, z + 0.142 * k), [(0.0, 0.008), (0.008, 0.02), (0.022, 0.02), (0.03, 0.008)], k, sides + 4)


def _column(p, at, metal, base, k=1.0, n=14, lite=False):
    """A fluted column on a base with a figure on its cap: about 0.45 high at k = 1."""
    x, y, _ = at
    top = _plinth(p, at, base, (0.16, 0.07), k, lite)
    _turned(p, metal, (x, y, top - 0.003), [(0.0, 0.052), (0.02, 0.052), (0.03, 0.038)], k, n)
    stem = [(top + h * k, r * k, r * k, x, y) for h, r in ((0.02, 0.034), (0.2, 0.028))]
    school.lib.tube(p, metal, "z", stem, n=16 if n > 10 else 10 - 2 * lite, flute=1.0 if lite else 0.8)
    _turned(p, metal, (x, y, top + 0.19 * k), [(0.0, 0.03), (0.012, 0.048), (0.03, 0.048), (0.036, 0.04)], k, n)
    _figure(p, (x, y, top + 0.223 * k), metal, k, 3 if lite else 6)


def _star_outline(cx, cz, outer, inner):
    return [(cx + (outer, inner)[i % 2] * cos(pi / 2 + i * pi / 5), 
             cz + (outer, inner)[i % 2] * sin(pi / 2 + i * pi / 5)) for i in range(10)]


def _star(p, at, metal, base, k=1.0, n=12, lite=False):
    """A thick five-pointed star on a short stem: about 0.3 high at k = 1."""
    x, y, _ = at
    top = _plinth(p, at, base, (0.15, 0.065), k, lite)
    _turned(p, metal, (x, y, top - 0.003), [(0.0, 0.038), (0.012, 0.035), (0.025, 0.012), (0.095, 0.012), (0.122, 0.022)], k, n)
    middle = top + 0.163 * k
    school.lib.prism(p, metal, _star_outline(x, middle, 0.11 * k, 0.047 * k), y - 0.02 * k, y + 0.02 * k, bevel=0.0 if lite else 0.007 * k, plane="y")
    school.lib.prism(p, metal, _star_outline(x, middle, 0.058 * k, 0.025 * k), y - 0.028 * k, y + 0.028 * k, bevel=0.0 if lite else 0.004 * k, plane="y")


def _shield(k, cx, cz, grow):
    pts = ((-1.0, 1.0), (-0.45, 0.86), (0.0, 1.0), (0.45, 0.86), (1.0, 1.0), (0.96, 0.1), (0.72, -0.5), (0.4, -0.82),
           (0.0, -1.0), (-0.4, -0.82), (-0.72, -0.5), (-0.96, 0.1))
    return [(cx + u * 0.15 * k * grow, cz + v * 0.18 * k * grow) for u, v in pts]


@piece("Trophy01")
def trophy_cup():
    p = school.Prop("SL_Trophy_01")
    _cup(p, (0.0, 0.0, 0.0), GOLD, WOOD)
    return p


@piece("Trophy02")
def trophy_column():
    p = school.Prop("SL_Trophy_02")
    _column(p, (0.0, 0.0, 0.0), SILVER, MARBLE)
    return p


@piece("Trophy03")
def trophy_star():
    p = school.Prop("SL_Trophy_03")
    _star(p, (0.0, 0.0, 0.0), COPPER, WOOD)
    return p


@piece("Trophy04")
def trophy_shield():
    """Wall plaque 0.30 x 0.05 x 0.36: wood shield, a silver shield on it, a gold star and a name plate."""
    p = school.Prop("SL_Trophy_04")
    school.lib.prism(p, WOOD, _shield(1.0, 0.0, 0.0, 1.0), -0.028, 0.0, bevel=0.008, plane="y")
    school.lib.prism(p, SILVER, _shield(1.0, 0.0, 0.004, 0.74), -0.038, -0.024, bevel=0.004, plane="y")
    school.lib.prism(p, GOLD, _star_outline(0.0, 0.035, 0.058, 0.025), -0.048, -0.034, bevel=0.003, plane="y")
    school.block(p, GOLD, (-0.055, -0.042, -0.07), (0.055, -0.032, -0.04), cut=0.003)
    for x in (-0.115, 0.115):
        school.screw(p, (x, -0.028, 0.135), "y", colour=GOLD, radius=0.008)
    return p


def _medal(p, at, metal, base, k=1.0, n=16, lite=False):
    """A medal hung by a ribbon from the arm of a little wooden stand: about 0.26 high at k = 1."""
    x, y, z = at
    school.block(p, base, (x - 0.085 * k, y - 0.05 * k, z), (x + 0.085 * k, y + 0.055 * k, z + 0.028 * k), cut=0.0 if lite else 0.01 * k)
    school.block(p, base, (x - 0.012 * k, y + 0.022 * k, z + 0.02 * k), (x + 0.012 * k, y + 0.038 * k, z + 0.25 * k), cut=0.0 if lite else 0.004 * k)
    school.block(p, base, (x - 0.06 * k, y - 0.012 * k, z + 0.232 * k), (x + 0.06 * k, y + 0.04 * k, z + 0.252 * k), cut=0.0 if lite else 0.004 * k)
    face = y - 0.016 * k
    for side, colour in ((-1, RED), (1, BLUE)):
        strip = [(x + side * 0.052 * k, z + 0.25 * k), (x + side * 0.018 * k, z + 0.25 * k), (x - side * 0.008 * k, z + 0.124 * k),
                 (x + side * 0.02 * k, z + 0.118 * k)]
        deep = 0.002 * k * side
        school.lib.prism(p, colour, strip, face + deep, face + deep + 0.004 * k, plane="y")
    hub = z + 0.088 * k
    if lite:
        school.lib.prism(p, metal, school.dot(x, hub, 0.047 * k, n=n), face - 0.008 * k, face + 0.008 * k, plane="y")
        return
    school.lib.prism(p, metal, school.dot(x, hub, 0.047 * k, n=n), face - 0.008 * k, face + 0.008 * k, bevel=0.0 if lite else 0.004 * k, plane="y")
    school.lib.prism(p, metal, _star_outline(x, hub, 0.028 * k, 0.012 * k), face - 0.012 * k, face - 0.006 * k, plane="y")
    school.lib.prism(p, metal, school.dot(x, z + 0.134 * k, 0.012 * k, n=8), face - 0.0052 * k, face + 0.0052 * k, plane="y")


@piece("Trophy05")
def trophy_medal():
    p = school.Prop("SL_Trophy_05")
    _medal(p, (0.0, 0.0, 0.0), GOLD, WOOD)
    return p


# ---- trophy cases ------------------------------------------------------------------------------------------------------------------

VELVET, WARM = "fabric_blue", "glow_white"


def _glass_shelf(p, half, y0, y1, z, mids):
    """A glass shelf wall to wall at height z (its top), resting on brackets at both ends and along the back."""
    school.block(p, "clear_glass", (-half, y0, z - 0.012), (half, y1, z))
    school.block(p, METAL, (-half + 0.002, y0 - 0.004, z - 0.013), (half - 0.002, y0 + 0.002, z + 0.001))
    for s in (-1, 1):
        for y in (y0 + 0.05, y1 - 0.05):
            school.block(p, HANDLE, (min(s * half, s * (half - 0.028)), y - 0.01, z - 0.026),
                         (max(s * half, s * (half - 0.028)), y + 0.01, z - 0.0115))
    for x in mids:
        school.block(p, HANDLE, (x - 0.011, y1 - 0.045, z - 0.026), (x + 0.011, y1 + 0.004, z - 0.0115))


def _picture(p, at, wide, high):
    """A framed photo standing on a shelf and leaning on nothing: frame, the picture drawn in, a prop behind."""
    x, y, z = at
    outline = school.kit.rrect(x - wide / 2, x + wide / 2, z, z + high, 0.006, seg=1)
    marks = [("water_blue", school.kit.rrect(x - wide / 2 + 0.018, x + wide / 2 - 0.018, z + 0.018, z + high - 0.018, 0.003, seg=1))]
    marks += [(RED, school.dot(x + dx, z + 0.07, 0.022, n=5)) for dx in (-0.055, 0.0, 0.055)]
    marks += [("skin", school.dot(x + dx, z + 0.11, 0.015, n=4)) for dx in (-0.055, 0.0, 0.055)]
    school.kit.painted(p, GOLD, outline, marks, lambda u, v: (u, y, v), (0, -1, 0), depth=(0, 0.016, 0))
    school.block(p, WOOD, (x - 0.015, y + 0.014, z), (x + 0.015, y + 0.06, z + high * 0.5), cut=0.004)


def _ball(p, at, radius, colour, seam, ring=True, sides=14):
    """A ball with a seam round it, by default on a turned ring."""
    x, y, z = at
    if ring:
        _turned(p, WOOD, at, [(0.0, 0.055), (0.012, 0.055), (0.028, 0.038)], 1.0, sides - 4)
    middle = z + 0.02 + radius
    steps = [-0.98, -0.82, -0.5, -0.12, 0.12, 0.5, 0.82, 0.98]
    if sides < 14:
        steps = [-0.98, -0.6, 0.0, 0.6, 0.98]
    profile = [(middle - z + radius * t, radius * max(0.12, 1 - t * t) ** 0.5) for t in steps]
    _turned(p, colour, at, profile, 1.0, sides)
    band = [(x + radius * 1.0 * cos(a), y + radius * 1.0 * sin(a), middle) for a in (2 * pi * k / sides for k in range(sides))]
    school.lib.sweep(p, seam, band, 0.004, n=4, closed=True)


def _sliding_door(p, role, x0, x1, y, z0, z1, travel):
    """A glazed sliding door in its track: a thin metal frame, the pane in it and a finger pull."""
    with p.part(role, pivot=((x0 + x1) / 2, y, (z0 + z1) / 2), kind="slide", axis="x", limit=travel):
        outline = school.kit.rrect(x0, x1, z0, z1, 0.004, seg=1)
        hole = school.kit.rrect(x0 + 0.018, x1 - 0.018, z0 + 0.018, z1 - 0.018, 0.002, seg=1)
        school.kit.frame(p, METAL, outline, hole, "y", y - 0.0055, y + 0.0055, bev=0.002)    # fills its track
        school.kit.pane(p, "y", y, school.kit.rrect(x0 + 0.012, x1 - 0.012, z0 + 0.012, z1 - 0.012, 0.002, seg=1))
        pull = x1 - 0.045 if travel > 0 else x0 + 0.045
        school.block(p, HANDLE, (pull - 0.008, y - 0.009, 1.02), (pull + 0.008, y - 0.001, 1.16))


def _case_body(p):
    """Plinth, the closed cabinet below, the lined display box above it and the crown with its lamp."""
    school.block(p, BASE, (-0.89, -0.17, 0.0), (0.89, 0.19, 0.085), cut=0.01)
    front = school.kit.rrect(-0.915, 0.915, 0.08, 0.50, 0.008, seg=1)
    marks = []
    for x in (-0.455, 0.455):
        marks.append(("bark", school.kit.rrect(x - 0.40, x + 0.40, 0.13, 0.44, 0.012, seg=1)))
        marks.append((WOOD, school.kit.rrect(x - 0.375, x + 0.375, 0.155, 0.415, 0.008, seg=1)))
    marks += [(GOLD, school.dot(x, 0.30, 0.018, n=8)) for x in (-0.1, 0.1)]
    school.kit.painted(p, WOOD, front, marks, lambda u, v: (u, -0.21, v), (0, -1, 0), depth=(0, 0.414, 0))
    school.block(p, OAK, (-0.92, -0.215, 0.488), (0.92, 0.21, 0.502))
    for x0, x1 in ((-0.915, -0.865), (0.865, 0.915)):
        school.block(p, WOOD, (x0, -0.21, 0.50), (x1, 0.21, 1.80), cut=0.008)
    school.block(p, VELVET, (-0.87, 0.19, 0.50), (0.87, 0.203, 1.80))
    school.block(p, WOOD, (-0.875, 0.201, 0.495), (0.875, 0.209, 1.805))
    school.block(p, WOOD, (-0.915, -0.21, 1.795), (0.915, 0.21, 1.86), cut=0.008)
    school.block(p, WOOD, (-0.93, -0.22, 1.855), (0.93, 0.215, 1.90), cut=0.016)
    school.block(p, WARM, (-0.82, -0.12, 1.783), (0.82, -0.05, 1.797))


def _tracks(p):
    for z0, z1 in ((0.501, 0.515), (1.783, 1.797)):
        for y0, y1 in ((-0.209, -0.201), (-0.188, -0.182), (-0.169, -0.162)):
            school.block(p, HANDLE, (-0.868, y0, z0), (0.868, y1, z1))


def _case_contents(p):
    """Eight trophies, a ball and a framed photo on the floor of the case and its three shelves."""
    floor, low, mid, high = 0.50, 0.90, 1.22, 1.52
    for z in (low, mid, high):
        _glass_shelf(p, 0.866, -0.14, 0.19, z, (-0.3, 0.3))
    cups = ((-0.55, 0.03, floor, GOLD, WOOD, 0.95), (0.05, 0.02, low, COPPER, MARBLE, 0.7), (-0.2, 0.02, high, SILVER, WOOD, 0.62),
            (0.02, 0.03, mid, SILVER, MARBLE, 0.55), (0.34, 0.03, high, GOLD, WOOD, 0.58))
    for x, y, z, metal, base, k in cups:
        _cup(p, (x, y, z), metal, base, k=k, n=8, lite=True)
    _column(p, (-0.17, 0.05, floor), SILVER, MARBLE, k=0.8, n=8, lite=True)
    _column(p, (-0.42, 0.04, mid), GOLD, WOOD, k=0.55, n=8, lite=True)
    _ball(p, (0.2, 0.03, floor), 0.095, ORANGE, BASE, sides=10)
    _picture(p, (0.55, 0.05, floor), 0.27, 0.19)
    _star(p, (-0.55, 0.04, low), SILVER, WOOD, k=0.82, n=8, lite=True)
    _medal(p, (0.57, 0.02, low), GOLD, WOOD, k=1.0, n=8, lite=True)
    _medal(p, (0.36, 0.02, mid), SILVER, WOOD, k=0.9, n=8, lite=True)


@piece("TrophyCase01")
def trophy_case():
    p = school.Prop("SL_TrophyCase_01")
    _case_body(p)
    _tracks(p)
    _case_contents(p)
    _sliding_door(p, "DoorLeft", -0.866, 0.022, -0.195, 0.508, 1.790, 0.83)
    _sliding_door(p, "DoorRight", -0.022, 0.866, -0.175, 0.508, 1.790, -0.83)
    p.emit("light", "Case", (0.0, -0.085, 1.76))
    return p


def _glazed_leaf(p, role, hinge_x, toward, y, z0, z1, wide):
    """A hinged glass door with a wood frame; `toward` is the way from the hinge to the free edge."""
    x0, x1 = sorted((hinge_x, hinge_x + toward * wide))
    with p.part(role, pivot=(hinge_x, y - 0.011, (z0 + z1) / 2), axis="z", limit=-toward * 105):
        outline = school.kit.rrect(x0, x1, z0, z1, 0.006, seg=1)
        hole = school.kit.rrect(x0 + 0.04, x1 - 0.04, z0 + 0.04, z1 - 0.04, 0.004, seg=1)
        school.kit.frame(p, OAK, outline, hole, "y", y - 0.011, y + 0.011, bev=0.004)
        school.kit.pane(p, "y", y, school.kit.rrect(x0 + 0.034, x1 - 0.034, z0 + 0.034, z1 - 0.034, 0.003, seg=1))
        knob = hinge_x + toward * (wide - 0.022)
        school.kit.disc(p, GOLD, (knob, y - 0.019, (z0 + z1) / 2), 0.012, 0.018, n=8)
        for z in (z0 + 0.1, z1 - 0.1):
            school.kit.disc(p, HANDLE, (hinge_x, y - 0.011, z), 0.008, 0.04, n=6, axis="z")
    for z in (z0 + 0.1, z1 - 0.1):
        _case_knuckles(p, hinge_x, toward, y, z)


def _case_knuckles(p, hinge_x, toward, y, z):
    """The case's half of a door hinge: a knuckle above and below the door's on the same pin and a leaf back into the case's front."""
    for dz in (-0.0285, 0.0285):
        school.kit.disc(p, HANDLE, (hinge_x, y - 0.011, z + dz), 0.0088, 0.018, n=5, axis="z")
    x0, x1 = sorted((hinge_x - toward * 0.0095, hinge_x - toward * 0.0008))
    school.block(p, HANDLE, (x0, y - 0.011, z - 0.036), (x1, y + 0.016, z + 0.036))


@piece("TrophyCase02")
def wall_cabinet():
    """1.20 x 0.30 x 1.00, back on the wall: lined box, one glass shelf, lamp, two glass doors, four trophies."""
    p = school.Prop("SL_TrophyCase_02")
    school.carcass(p, WOOD, VELVET, (-0.6, -0.27, -0.5), (0.6, 0.0, 0.5), wall=0.035, bev=0.008)
    school.block(p, WOOD, (-0.615, -0.285, 0.492), (0.615, 0.0, 0.522), cut=0.01)
    school.block(p, WOOD, (-0.615, -0.285, -0.522), (0.615, 0.0, -0.492), cut=0.01)
    school.block(p, WARM, (-0.45, -0.22, 0.454), (0.45, -0.17, 0.467))
    _glass_shelf(p, 0.567, -0.23, -0.031, -0.02, (0.0,))
    floor = -0.466
    _cup(p, (-0.3, -0.135, floor), GOLD, WOOD, k=0.9, n=8)
    _column(p, (0.27, -0.13, floor), SILVER, MARBLE, k=0.82, n=7)
    _star(p, (-0.25, -0.13, -0.02), COPPER, WOOD, k=0.85, n=8)
    _medal(p, (0.27, -0.13, -0.02), GOLD, WOOD, k=1.0, n=9)
    for role, toward in (("DoorLeft", 1), ("DoorRight", -1)):
        _glazed_leaf(p, role, -toward * 0.585, toward, -0.281, -0.487, 0.487, 0.583)
    p.emit("light", "Case", (0.0, -0.19, 0.44))
    return p


# ---- drinking fountains -----------------------------------------------------------------------------------------------------------

STEEL, DARK_STEEL, DRAIN, CHINA = METAL, LINING, "shadow", "porcelain"


def _basin(p, colour, centre, size, rim_z, deep, radius):
    """A rounded basin with a real hollow: the outside drawn in toward the bottom, a flat rim, the inside sloping to its floor.
    `centre` (x, y), `size` (width, depth). Returns the height of the floor inside."""
    cx, cy = centre
    wide, long = size

    def ring(pull, z):
        outline = school.kit.rrect(cx - wide / 2 + pull, cx + wide / 2 - pull, cy - long / 2 + pull, cy + long / 2 - pull,
                                   max(radius - pull, 0.012), seg=3)
        return school.kit.ring("z", z, outline)

    floor = rim_z - deep * 0.6
    rings = [ring(0.075, rim_z - deep), ring(0.015, rim_z - deep * 0.55), ring(0.0, rim_z - 0.012), ring(0.008, rim_z),
             ring(0.028, rim_z), ring(0.045, rim_z - 0.02), ring(0.085, floor)]
    school.kit.skin(p, rings, colour)
    return floor


def _drain(p, x, y, floor):
    school.lib.lathe(p, METAL, [(floor - 0.002, 0.032), (floor + 0.004, 0.032), (floor + 0.005, 0.02)], centre=(x, y), n=10)
    school.lib.lathe(p, DRAIN, [(floor + 0.003, 0.016), (floor + 0.007, 0.016)], centre=(x, y), n=8)


def _bubbler(p, x, y, rim_z, height=0.06):
    """A drinking spout on the rim at (x, y), its nozzle aiming forward and up, inside a wire mouth guard."""
    school.lib.lathe(p, METAL, [(rim_z - 0.004, 0.028), (rim_z + 0.012, 0.024), (rim_z + 0.018, 0.015)], centre=(x, y), n=10)
    school.bent_tube(p, METAL, [(x, y, rim_z + 0.01), (x, y, rim_z + height - 0.012), (x, y - 0.03, rim_z + height)], 0.011, bend=0.02, n=8)
    guard = [(x - 0.028, y - 0.004, rim_z), (x - 0.028, y - 0.035, rim_z + height + 0.025), (x + 0.028, y - 0.035, rim_z + height + 0.025),
             (x + 0.028, y - 0.004, rim_z)]
    school.bent_tube(p, METAL, guard, 0.0055, bend=0.022, n=6)


def _push_bar(p, role, x, front_y, z, wide):
    """A push bar on a front face at y = front_y: two guide pins and the bar, which slides in."""
    with p.part(role, pivot=(x, front_y - 0.02, z), kind="slide", axis="y", limit=0.012):
        school.block(p, DARK_STEEL, (x - wide / 2, front_y - 0.03, z - 0.022), (x + wide / 2, front_y - 0.014, z + 0.022), cut=0.008)
        for s in (-1, 1):
            school.kit.disc(p, METAL, (x + s * wide * 0.3, front_y - 0.006, z), 0.012, 0.022, n=8)


@piece("DrinkingFountain01")
def wall_fountain():
    """0.46 x 0.48 x 0.55, back at y = 0: wall box with a slatted service panel, the basin on it, spout, push bar and drain."""
    p = school.Prop("SL_DrinkingFountain_01")
    louvers = school.slots(0.0, -0.13, 4, 0.22, pitch=0.03)
    box = school.kit.rrect(-0.19, 0.19, -0.29, 0.045, 0.03, seg=2)
    school.kit.painted(p, STEEL, box, [(DRAIN, hole) for _, hole in louvers], lambda u, v: (u, -0.19, v), (0, -1, 0), depth=(0, 0.19, 0))
    school.block(p, STEEL, (-0.21, -0.022, -0.30), (0.21, 0.0, 0.26), cut=0.01)
    floor = _basin(p, STEEL, (0.0, -0.25), (0.46, 0.42), 0.15, 0.13, 0.11)
    _drain(p, 0.0, -0.27, floor)
    _bubbler(p, 0.11, -0.085, 0.15)
    _push_bar(p, "Button", 0.0, -0.443, 0.11, 0.2)
    for x in (-0.175, 0.175):
        for z in (0.22, -0.27):
            school.screw(p, (x, -0.022, z), "y", colour=DARK_STEEL, radius=0.009)
    return p


@piece("DrinkingFountain02")
def two_height_fountain():
    """0.95 x 0.48 x 1.35 against a wall: a back panel on the floor, a low and a high basin, a bottle filler above the high one."""
    p = school.Prop("SL_DrinkingFountain_02")
    school.block(p, DARK_STEEL, (-0.43, -0.07, 0.0), (0.43, 0.0, 0.09), cut=0.008)
    school.block(p, STEEL, (-0.45, -0.075, 0.085), (0.025, 0.0, 0.99), cut=0.012)
    school.block(p, STEEL, (0.02, -0.075, 0.085), (0.45, 0.0, 1.35), cut=0.012)
    for x, rim, role in ((-0.24, 0.84, "ButtonLow"), (0.235, 0.985, "ButtonHigh")):
        school.lib.prism(p, DARK_STEEL, [(-0.065, rim - 0.33), (-0.34, rim - 0.11), (-0.34, rim - 0.085), (-0.065, rim - 0.085)],
                         x - 0.11, x + 0.11, bevel=0.008, plane="x")
        floor = _basin(p, STEEL, (x, -0.27), (0.43, 0.41), rim, 0.12, 0.11)
        _drain(p, x, -0.29, floor)
        _bubbler(p, x + 0.1, -0.11, rim)
        _push_bar(p, role, x, -0.473, rim - 0.038, 0.18)
    _filler(p, 0.235)
    return p


def _filler(p, x):
    """The bottle filler: an alcove standing out from the back panel with a nozzle in its ceiling and a drip tray below."""
    outline = school.kit.rrect(x - 0.15, x + 0.15, 1.08, 1.35, 0.03, seg=2)
    hole = school.kit.rrect(x - 0.11, x + 0.11, 1.115, 1.30, 0.015, seg=2)
    school.kit.shell(p, STEEL, DARK_STEEL, outline, hole, -0.19, -0.06, -0.085, bev=0.01)
    school.lib.lathe(p, METAL, [(1.265, 0.012), (1.28, 0.022), (1.302, 0.022)], centre=(x, -0.14), n=10)
    school.block(p, DRAIN, (x - 0.085, -0.182, 1.113), (x + 0.085, -0.1, 1.121), cut=0.002)
    for k in range(5):
        school.block(p, METAL, (x - 0.068 + k * 0.031, -0.178, 1.12), (x - 0.056 + k * 0.031, -0.104, 1.125))
    school.kit.disc(p, BLUE, (x, -0.191, 1.325), 0.016, 0.006, n=10)


@piece("DrinkingFountain03")
def old_fountain():
    """0.36 x 0.36 x 0.98: porcelain pedestal with a fluted stem and a hollow round bowl, brass spout and side faucet."""
    p = school.Prop("SL_DrinkingFountain_03")
    school.lib.lathe(p, CHINA, [(0.0, 0.16), (0.04, 0.16), (0.065, 0.12), (0.1, 0.1)], n=16)
    school.lib.tube(p, CHINA, "z", [(z, r, r, 0.0, 0.0) for z, r in ((0.095, 0.09), (0.45, 0.07), (0.79, 0.075))], n=16, flute=0.9)
    bowl = [(0.77, 0.07), (0.79, 0.1), (0.815, 0.085), (0.86, 0.15), (0.915, 0.18), (0.93, 0.178), (0.93, 0.155),
            (0.905, 0.14), (0.877, 0.08), (0.872, 0.02)]
    school.lib.lathe(p, CHINA, bowl, n=18)
    school.lib.lathe(p, GOLD, [(0.87, 0.028), (0.877, 0.028), (0.879, 0.016)], n=10)
    school.lib.lathe(p, DRAIN, [(0.875, 0.012), (0.881, 0.012)], n=8)
    y = 0.135
    school.lib.lathe(p, GOLD, [(0.9, 0.024), (0.94, 0.022), (0.95, 0.013)], centre=(0.0, y + 0.02), n=10)
    school.bent_tube(p, GOLD, [(0.0, y + 0.02, 0.945), (0.0, y + 0.02, 0.965), (0.0, y - 0.02, 0.975)], 0.009, bend=0.016, n=8)
    with p.part("Handle", pivot=(0.175, 0.0, 0.905), axis="x", limit=40):
        school.kit.disc(p, GOLD, (0.182, 0.0, 0.905), 0.017, 0.02, n=10, axis="x")
        for a in (0.0, pi / 2):
            school.lib.rod(p, GOLD, (0.19, -0.035 * cos(a), 0.905 - 0.035 * sin(a)), (0.19, 0.035 * cos(a), 0.905 + 0.035 * sin(a)),
                           0.006)
    return p


# ---- lost and found, coat pegs ------------------------------------------------------------------------------------------------------

def _soft(p, colour, centre, rows, wobble, sides=14):
    """A lumpy soft heap or bag: rows of (height, half width, half depth) rings round `centre` (x, y), each ring dented by `wobble`."""
    cx, cy = centre
    rings = []
    for i, (z, half_w, half_d) in enumerate(rows):
        ring = []
        for k in range(sides):
            a = 2 * pi * k / sides
            swell = 1 + wobble * sin(3 * a + i * 1.9) * sin(2 * a - i)
            lift = wobble * 0.22 * sin(2 * a + i * 2.3) if 0 < i else 0.0
            ring.append((cx + half_w * swell * cos(a), cy + half_d * swell * sin(a), z + lift))
        rings.append(ring)
    school.lib.skin(p, colour, rings)


def _band_strip(p, path, wide, thick, colours, across=(0.0, 1.0, 0.0)):
    """A soft flat strip (a scarf, a ribbon) along `path`, `wide` in the `across` direction; `colours` cycle band by band."""
    pts = [Vector(q) for q in path]
    side = Vector(across) * wide / 2
    rings = []
    for i, here in enumerate(pts):
        way = school.lib._heading(pts, i, False)
        over = way.cross(Vector(across)).normalized() * thick / 2
        rings.append([here - side - over, here + side - over, here + side + over, here - side + over])
    bands = len(rings) - 1
    school.kit.skin(p, rings, [colours[i % len(colours)] for i in range(bands)] + [colours[0], colours[(bands - 1) % len(colours)]])


def _cap(p, at, colour, peak, yaw):
    """A ball cap sitting on `at`, its peak toward `yaw` radians (-pi / 2 is the front)."""
    x, y, z = at
    _turned(p, colour, at, [(0.0, 0.095), (0.035, 0.092), (0.072, 0.068), (0.092, 0.03), (0.096, 0.004)], 1.0, 12)
    school.lib.lathe(p, peak, [(z + 0.094, 0.012), (z + 0.105, 0.008)], centre=(x, y), n=8)
    outline = []
    for r, turn in ((0.085, -0.8), (0.15, -0.55), (0.172, -0.22), (0.172, 0.22), (0.15, 0.55), (0.085, 0.8), (0.06, 0.0)):
        outline.append((x + r * cos(yaw + turn), y + r * sin(yaw + turn)))
    school.lib.prism(p, peak, outline, z + 0.008, z + 0.022, bevel=0.004)


def _umbrella(p, foot, tip):
    """A furled umbrella standing from `foot` to the hooked handle past `tip`."""
    a, b = Vector(foot), Vector(tip)

    def at(t):
        return tuple(a.lerp(b, t))

    school.lib.rod(p, METAL, at(0.0), at(1.0), 0.008)
    school.lib.sweep(p, NAVY, [at(t) for t in (0.08, 0.16, 0.45, 0.66, 0.74)], [0.012, 0.022, 0.044, 0.034, 0.011], n=8)
    school.lib.sweep(p, BASE, [at(0.52), at(0.55)], 0.043, n=8)
    top = a.lerp(b, 1.0)
    hook = [top, top + (b - a).normalized() * 0.05, top + Vector((-0.02, 0.0, 0.085)), top + Vector((-0.075, 0.0, 0.07)),
            top + Vector((-0.08, 0.0, 0.02))]
    school.bent_tube(p, OAK, [tuple(q) for q in hook], 0.014, bend=0.03, n=8)


def _bin_body(p):
    """A slatted wooden bin on short feet, open on top, with a question mark painted on its front."""
    for x in (-0.37, 0.37):
        for y in (-0.245, 0.245):
            school.block(p, WOOD, (x - 0.03, y - 0.03, 0.0), (x + 0.03, y + 0.03, 0.575), cut=0.012)
    school.block(p, WOOD, (-0.37, -0.255, 0.08), (0.37, 0.255, 0.11))
    seams = (0.20, 0.32, 0.44)
    mark = school.stroke([(-0.075, 0.415), (-0.05, 0.47), (0.005, 0.49), (0.06, 0.47), (0.08, 0.42), (0.06, 0.37), (0.015, 0.33),
                          (0.0, 0.29), (0.0, 0.245)], width=0.038)
    face = school.kit.rrect(-0.35, 0.35, 0.08, 0.55, 0.006, seg=1)
    back = [(WOOD, school.kit.rrect(-0.345, 0.345, z, z + 0.008, 0.002, seg=1)) for z in seams]
    plain = [(NAVY, school.kit.rrect(-0.15, 0.15, 0.14, 0.53, 0.03, seg=2)), (PLATE, mark),
              (PLATE, school.dot(0.0, 0.19, 0.027, n=8))]
    school.kit.painted(p, OAK, face, plain, lambda u, v: (u, -0.265, v), (0, -1, 0), depth=(0, 0.025, 0))
    school.kit.painted(p, OAK, face, back, lambda u, v: (u, 0.265, v), (0, 1, 0), depth=(0, -0.025, 0))
    for x, way in ((-0.39, -1), (0.39, 1)):
        side = school.kit.rrect(-0.23, 0.23, 0.08, 0.55, 0.006, seg=1)
        lines = [(WOOD, school.kit.rrect(-0.225, 0.225, z, z + 0.008, 0.002, seg=1)) for z in seams]
        school.kit.painted(p, OAK, side, lines, lambda u, v, x=x: (x, u, v), (way, 0, 0), depth=(-way * 0.022, 0, 0))


def _heap(p):
    """What is in the bin: a heap of clothes with a sleeve over the front, a scarf over the side, cap, ball, shoe and umbrella."""
    _soft(p, "fabric_grey", (0.0, 0.0), [(0.105, 0.36, 0.232), (0.40, 0.36, 0.232), (0.50, 0.33, 0.21), (0.55, 0.20, 0.13)], 0.06)
    _soft(p, "fabric_green", (0.12, 0.02), [(0.46, 0.17, 0.14), (0.55, 0.16, 0.13), (0.60, 0.08, 0.07)], 0.16, sides=12)
    sleeve = [(-0.02, -0.09, 0.52), (-0.07, -0.19, 0.585), (-0.10, -0.268, 0.60), (-0.115, -0.303, 0.555), (-0.12, -0.31, 0.44),
              (-0.13, -0.308, 0.34)]
    school.lib.sweep(p, RED, sleeve, [0.05, 0.048, 0.042, 0.038, 0.035, 0.031], n=8)
    school.lib.sweep(p, PLATE, [(-0.1285, -0.3085, 0.352), (-0.1325, -0.3078, 0.31)], 0.033, n=8)
    scarf = [(-0.18, 0.05, 0.54), (-0.30, 0.04, 0.575), (-0.36, 0.035, 0.592), (-0.405, 0.03, 0.588), (-0.418, 0.028, 0.53),
             (-0.416, 0.025, 0.45), (-0.421, 0.02, 0.37), (-0.416, 0.018, 0.29), (-0.419, 0.015, 0.22)]
    _band_strip(p, scarf, 0.11, 0.016, (YELLOW, YELLOW, NAVY))
    for dy in (-0.04, -0.014, 0.012, 0.038):
        school.lib.rod(p, YELLOW, (-0.419, 0.015 + dy, 0.225), (-0.419, 0.015 + dy, 0.17), 0.007, n=4)
    _cap(p, (-0.18, -0.05, 0.515), BLUE, NAVY, -pi / 2 - 0.5)
    _ball(p, (0.2, -0.07, 0.47), 0.095, ORANGE, BASE, ring=False)
    _shoe(p, (0.02, 0.10, 0.525), PLATE, BLUE)
    _umbrella(p, (0.25, 0.11, 0.38), (0.325, 0.18, 0.69))


@piece("LostFound01")
def lost_and_found_box():
    p = school.Prop("SL_LostFound_01")
    _bin_body(p)
    _heap(p)
    return p


def _s_hook(p, x, rail_z):
    """An S hook over a rail that runs along X at y = 0. Returns the point the coat loop hangs on."""
    top = [(x, 0.026, rail_z - 0.02), (x, 0.026, rail_z + 0.02), (x, 0.0, rail_z + 0.020), (x, -0.024, rail_z + 0.010),
           (x, -0.012, rail_z - 0.03), (x, 0.0, rail_z - 0.062), (x, -0.022, rail_z - 0.072), (x, -0.038, rail_z - 0.05)]
    school.bent_tube(p, METAL, top, 0.0055, bend=0.015, n=4, seg=1)
    return (x, -0.018, rail_z - 0.073)


def _mitten(p, colour, cuff, at, side):
    """A mitten lying flat on `at`, fingers toward +Y, the thumb to `side`."""
    x, y, z = at
    outline = [(-0.038, -0.04), (0.038, -0.04), (0.046, -0.01), (0.078, 0.01), (0.078, 0.035), (0.048, 0.035), (0.046, 0.065),
               (0.02, 0.092), (-0.016, 0.092), (-0.042, 0.065)]
    school.lib.prism(p, colour, [(x + side * u, y + v) for u, v in outline], z, z + 0.028, bevel=0.009)
    school.block(p, cuff, (x - 0.041, y - 0.068, z), (x + 0.041, y - 0.034, z + 0.031), cut=0.008)


def _beanie(p, at, colour, fold):
    x, y, z = at
    _turned(p, fold, at, [(0.0, 0.088), (0.012, 0.094), (0.038, 0.092)], 1.0, 8)
    _turned(p, colour, at, [(0.032, 0.086), (0.075, 0.074), (0.105, 0.045), (0.116, 0.012)], 1.0, 8)
    school.lib.lathe(p, fold, [(z + 0.11, 0.016), (z + 0.128, 0.03), (z + 0.148, 0.022), (z + 0.156, 0.008)], centre=(x, y), n=6)


def _lunch_box(p, at, colour, lid):
    x, y, z = at
    school.block(p, colour, (x - 0.12, y - 0.085, z), (x + 0.12, y + 0.085, z + 0.12), cut=0.025)
    school.block(p, lid, (x - 0.123, y - 0.088, z + 0.11), (x + 0.123, y + 0.088, z + 0.16), cut=0.028)
    school.bent_tube(p, HANDLE, [(x - 0.06, y, z + 0.155), (x - 0.055, y, z + 0.2), (x + 0.055, y, z + 0.2), (x + 0.06, y, z + 0.155)],
                     0.01, bend=0.025)
    school.block(p, METAL, (x - 0.018, y - 0.093, z + 0.1), (x + 0.018, y - 0.083, z + 0.13), cut=0.004)


@piece("LostFound02")
def lost_and_found_rack():
    """1.20 x 0.45 x 1.60: two steel end frames, a rail with three coats on S hooks, a low shelf with what else was left."""
    p = school.Prop("SL_LostFound_02")
    rail, shelf = 1.55, 0.34
    for x in (-0.575, 0.575):
        school.bent_tube(p, HANDLE, [(x, -0.21, 0.03), (x, 0.21, 0.03)], 0.022)
        for y in (-0.21, 0.21):
            school.glide(p, x, y, radius=0.032, height=0.02)
        school.bent_tube(p, HANDLE, [(x, 0.0, 0.03), (x, 0.0, rail + 0.03)], 0.02)
        school.lib.lathe(p, HANDLE, [(rail + 0.02, 0.027), (rail + 0.045, 0.02)], centre=(x, 0.0), n=8)
        for y in (-0.2, 0.2):
            school.bent_tube(p, HANDLE, [(x, 0.0, shelf - 0.19), (x, y * 0.95, shelf - 0.02)], 0.012)
            school.block(p, HANDLE, (x - 0.015, min(y, 0.0), shelf - 0.04), (x + 0.015, max(y, 0.0), shelf - 0.018))
    school.bent_tube(p, METAL, [(-0.575, 0.0, rail), (0.575, 0.0, rail)], 0.015, n=10)
    for k in range(4):
        y = -0.21 + k * 0.108
        school.block(p, OAK, (-0.6, y, shelf - 0.02), (0.6, y + 0.095, shelf), cut=0.006)
    for x, colour, trim, long in ((-0.34, GREEN, NAVY, 1.35), (0.01, RED, PLATE, 1.15),
                                  (0.36, YELLOW, LINING, 1.25)):
        _coat(p, colour, trim, _s_hook(p, x, rail), 0.125, long)
    _lunch_box(p, (-0.38, 0.0, shelf), BLUE, PLATE)
    for x, side in ((-0.16, -1), (-0.05, 1)):
        _mitten(p, RED, PLATE, (x, -0.02, shelf), side)
    _beanie(p, (0.17, 0.02, shelf), TEAL, NAVY)
    _beanie(p, (0.41, -0.02, shelf), ORANGE, PLATE)
    return p


def _peg(p, x, z):
    """A coat peg on the rail at (x, z): a screwed rose, the hook turned up at its end. Returns where a loop hangs."""
    school.kit.disc(p, METAL, (x, -0.028, z), 0.024, 0.012, n=8)
    school.bent_tube(p, METAL, [(x, -0.03, z), (x, -0.085, z - 0.018), (x, -0.115, z - 0.012), (x, -0.125, z + 0.025)], 0.009,
                     bend=0.02, n=5, seg=1)
    school.lib.lathe(p, METAL, [(z + 0.022, 0.009), (z + 0.03, 0.015), (z + 0.042, 0.008)], centre=(x, -0.125), n=6)
    return (x, -0.085, z - 0.014)


def _drawstring_bag(p, hook):
    x, y, z = hook
    top = z - 0.13
    for s in (-1, 1):
        school.bent_tube(p, PLATE, [(x + s * 0.035, y - 0.004, top - 0.012), (x + s * 0.012, y, z - 0.02), (x, y, z + 0.008)],
                         0.0055, bend=0.02)
    _soft(p, "alien_violet", (x, y), [(top - 0.33, 0.07, 0.03), (top - 0.30, 0.115, 0.05), (top - 0.20, 0.12, 0.052),
                                      (top - 0.07, 0.085, 0.038), (top - 0.025, 0.045, 0.022), (top, 0.058, 0.028)], 0.07, sides=10)
    band = [(x + 0.048 * cos(a), y + 0.025 * sin(a), top - 0.022) for a in (2 * pi * k / 10 for k in range(10))]
    school.lib.sweep(p, PLATE, band,
                     0.007, n=4, closed=True)


@piece("CoatHooks01")
def coat_hooks():
    """1.50 wide wall rail with six pegs, four children's coats and a drawstring bag; origin at the middle of the rail."""
    p = school.Prop("SL_CoatHooks_01")
    school.block(p, OAK, (-0.75, -0.025, -0.07), (0.75, 0.0, 0.07), cut=0.008)
    hooks = [_peg(p, -0.65 + 0.26 * k, 0.0) for k in range(6)]
    for x in (-0.72, 0.0, 0.72):
        school.screw(p, (x, -0.025, 0.04), "y", colour=HANDLE, radius=0.009)
    for k, colour, trim, long in ((0, RED, NAVY, 1.1), (1, YELLOW, LINING, 0.95),
                                  (3, TEAL, PLATE, 1.05), (4, GREEN, "cream", 1.15)):
        _coat(p, colour, trim, hooks[k], 0.092, long)
    _drawstring_bag(p, hooks[5])
    return p


# ---- bins --------------------------------------------------------------------------------------------------------------------------

def _liner(p, half_w, half_d, z, radius, colour=LINEN):
    """The edge of a bin's liner bag folded out over the rim."""
    def ring(grow, at):
        outline = school.kit.rrect(-half_w - grow, half_w + grow, -half_d - grow, half_d + grow, radius + grow, seg=3)
        return school.kit.ring("z", at, outline)

    school.kit.skin(p, [ring(0.012, z - 0.055), ring(0.016, z - 0.02), ring(0.008, z + 0.008), ring(-0.016, z + 0.008),
                        ring(-0.018, z - 0.05), ring(-0.004, z - 0.05)], colour, loop=True)


def _tub(p, colour, half_w, half_d, top, radius):
    """A hollow rounded bin: the outside drawn in to a foot, thin walls, the inside floor just above the ground."""
    def ring(pull, z):
        outline = school.kit.rrect(-half_w + pull, half_w - pull, -half_d + pull, half_d - pull, max(radius - pull, 0.01), seg=3)
        return school.kit.ring("z", z, outline)

    school.kit.skin(p, [ring(0.03, 0.0), ring(0.015, 0.03), ring(0.0, top), ring(0.015, top), ring(0.03, 0.05)],
                    [colour, colour, colour, LINING, LINING, LINING])


@piece("TrashCan01")
def swing_bin():
    """0.42 x 0.38 x 0.98: hollow tub with a liner, a hood on the rim with openings front and back and a swing flap."""
    p = school.Prop("SL_TrashCan_01")
    rim = 0.72
    _tub(p, "tile_blue", 0.19, 0.17, rim, 0.07)
    school.kit.skin(p, [school.kit.ring("z", z, school.kit.rrect(-0.182 - g, 0.182 + g, -0.162 - g, 0.162 + g, 0.066, seg=3))
                        for z, g in ((0.04, -0.012), (0.09, -0.006))], BASE)
    _liner(p, 0.19, 0.17, rim, 0.07)
    _hood(p, rim)
    with p.part("Flap", pivot=(0.0, -0.13, 0.925), axis="x", limit=-55):
        school.block(p, "office_grey", (-0.135, -0.142, 0.775), (0.135, -0.13, 0.915), cut=0.004)
        school.lib.rod(p, METAL, (-0.158, -0.134, 0.922), (0.158, -0.134, 0.922), 0.008, n=8)
    return p


def _hood(p, rim):
    """The domed lid of the swing bin: two cheeks, a rounded roof and a back wall, the front left open for the flap."""
    arch = [(-0.175, rim - 0.01), (-0.15, 0.90), (-0.11, 0.955), (-0.04, 0.985), (0.04, 0.985), (0.11, 0.955), (0.15, 0.90),
            (0.175, rim - 0.01)]
    for x0, x1 in ((-0.205, -0.145), (0.145, 0.205)):
        school.lib.prism(p, NAVY, arch, x0, x1, bevel=0.012, plane="x")
    roof = arch[1:-1]
    under = [(y * 0.9, z - 0.022) for y, z in roof]
    school.lib.prism(p, NAVY, roof + under[::-1], -0.147, 0.147, plane="x")
    school.lib.prism(p, NAVY, [(0.14, rim - 0.008), (0.175, rim - 0.008), (0.15, 0.90), (0.125, 0.90)], -0.147, 0.147, plane="x")
    school.block(p, NAVY, (-0.147, -0.18, rim - 0.008), (0.147, -0.135, 0.765), cut=0.006)


def _station_lid(p, rim):
    """The top of the recycling station: one lid with a round hole, a slot and a square hole; a flap hangs in each."""
    holes = [school.kit.oval(-0.34, -0.01, 0.105, 0.105, n=16),
             school.kit.rrect(-0.13, 0.13, -0.05, 0.03, 0.035, seg=3),
             school.kit.rrect(0.24, 0.44, -0.11, 0.09, 0.02, seg=3)]
    face = school.kit.rrect(-0.53, 0.53, -0.23, 0.23, 0.04, seg=3)
    school.kit.painted(p, LINING, face, [(None, hole) for hole in holes], lambda u, v: (u, v, rim + 0.045), (0, 0, 1),
                       depth=(0, 0, -0.045))
    for number, (hole, colour) in enumerate(zip(holes, (BLUE, YELLOW, GREEN)), 1):
        us, vs = [u for u, _ in hole], [v for _, v in hole]
        cu, back = (min(us) + max(us)) / 2, max(vs)
        rim_ring = [(cu + (u - cu) * 1.001, v) for u, v in hole]
        school.lib.sweep(p, colour, [(u, v, rim + 0.046) for u, v in rim_ring], 0.014, n=4, closed=True)
        with p.part(f"Flap{number}", pivot=(cu, back - 0.008, rim + 0.022), axis="x", limit=82, rest=80):
            flap = [(cu + (u - cu) * 0.93, back - 0.008 + (v - back + 0.008) * 0.91) for u, v in hole]
            school.lib.prism(p, DRAIN, flap, rim + 0.016, rim + 0.028)
            school.lib.rod(p, METAL, (min(us) + 0.02, back - 0.004, rim + 0.022), (max(us) - 0.02, back - 0.004, rim + 0.022), 0.006)


@piece("TrashCan02")
def recycling_station():
    """1.06 x 0.46 x 0.94: three lined compartments under one lid with a different opening for each, a color panel on each front."""
    p = school.Prop("SL_TrashCan_02")
    rim = 0.90
    school.block(p, BASE, (-0.5, -0.2, 0.0), (0.5, 0.2, 0.05), cut=0.012)
    school.kit.skin(p, [school.kit.ring("z", z, school.kit.rrect(-w, w, -d, d, 0.03, seg=2))
                        for z, w, d in ((0.045, 0.505, 0.21), (rim, 0.515, 0.22), (rim, 0.495, 0.2), (0.08, 0.49, 0.195))],
                    [METAL, METAL, METAL, DRAIN, DRAIN])
    for x in (-0.17, 0.17):
        school.block(p, DRAIN, (x - 0.008, -0.203, 0.075), (x + 0.008, 0.203, rim - 0.01))
    for x, colour in ((-0.34, BLUE), (0.0, YELLOW), (0.34, GREEN)):
        school.block(p, colour, (x - 0.14, -0.229, 0.14), (x + 0.14, -0.21, 0.74), cut=0.006)
        school.block(p, LINEN, (x - 0.14, -0.206, rim - 0.06), (x + 0.14, -0.192, rim + 0.002), cut=0.004)
        school.block(p, LINEN, (x - 0.14, 0.192, rim - 0.06), (x + 0.14, 0.206, rim + 0.002), cut=0.004)
    _station_lid(p, rim)
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
