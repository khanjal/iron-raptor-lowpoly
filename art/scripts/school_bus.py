"""School buses, built from one set of shapes and the shared vehicle parts of fresh_vehicles.py.

  GV_SchoolBus_01  conventional long-hood bus, 9.4 x 2.44 x 3.35, 8 rows, dual rear wheels, hood tips forward
  GV_SchoolBus_02  short bus on a van front, 6.6 long, 4 rows, raked one-piece windshield, the driver's own door, single rear wheels
  GV_SchoolBus_03  the first bus abandoned for years: two flat tires (it leans), broken panes, rust and moss, litter, things hanging off

All face -Y, wheels on the ground, driver at +X, entry door on the -X side.

Parts (size in m, what each sits on):
  frame rails 0.12 x 0.15 at x +-0.45, z 0.56..0.70: carry the floor, axles (leaf springs), bumpers, exhaust and fuel tank
  wheels r 0.50 (0.40 on the short bus), spin parts on their axles
  bumpers 2.44 wide, z 0.54..0.85, on irons to the rails
  nose: long bus has fenders over the front wheels and a tipping Hood; the short one a van nose with arches and a lifting Hood
  cowl wall closes the cabin from the engine bay; windshield on it, header (8 warning lamps with those at the back) and roof above
  side walls x +-1.17..1.22 with inner lining, sash windows; roof crown 3.345, lining 2.32 over the floor at z 0.95
  floor z 0.90..0.95 with ribs, three treads down to the door; humps over the long bus's rear wheels
  Door1, Door2: two outward leaves; EmergencyDoor in the back wall; DriverDoor (short bus); Hatch1, Hatch2 on the roof
  StopArm: octagon 0.5 across on the +X side; mirrors on arms; ceiling ribs and two lamp panels inside
  driver's seat, wheel, dash and pedals; benches of two, seat top 0.45 over the floor, backs 0.65 above it, on a wall rail
"""

import math
import sys
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fresh_lib as lib  # noqa: E402
import engines  # noqa: E402
import fresh_vehicles as fv  # noqa: E402
from mathutils import Matrix, Vector as V  # noqa: E402
from mathutils.geometry import tessellate_polygon  # noqa: E402

PIECES, piece = lib.registry()

BODY = "paint_yellow"
FADED = "apple_yellow"        # panels the sun has bleached
ROOF = "paint_white"
SEAT = "book_green"           # not the engine's green, so the seats paint apart
RAIL = "black_b"
BUMPER = "black_c"
LINER = "office_grey"
CEIL = "porcelain"
FLOOR = "office_dark"
RIB = "rubber_b"
LAMP_RED = "fabric_red"
LAMP_AMBER = "food_orange"
HEADLAMP = "lamp_shade"
CEIL_LAMP = "egg_white"
STOP_RED = "label_red"
STOP_WHITE = "label_white"
NOSING = "enamel_white"
FOAM = "straw"
RUST, RUST_DEEP, MOSS, MOSS_DEEP, DIRT = "rust", "rust_dark", "mould", "leaf_dark", "dirt"

SKIRT = 0.55                  # the bottom of the body
FLOOR_Z = 0.95
SILL, HEAD_Z = 1.80, 2.62     # the side windows
BAND_TOP = 2.95               # where the roof starts to curve
CAP_Z = 2.755                 # the underside of the headers over the windshield and the emergency door
HW = 1.22                     # half the body's width
SKIN_IN = 1.17                # inside face of the outer skin
LINE_IN = 1.15                # inside face of the lining
DOOR_Z0, DOOR_Z1 = 0.365, 2.735
AISLE_HALF, BENCH_END = 0.25, 1.128      # 2.2 cm short of the lining
DRIVER_WINDOW = (-2.82, -1.86)
HIP_Z = FLOOR_Z + 0.45 + fv.CUSHION_DROP
HOOD_HW = 0.72
HOOD_FOOT = 0.994             # the hood's lower edge sits down on its hinge
HOOD_TOP = (1.66, 1.84)
ROOF_OUT = [(1.22, BAND_TOP), (1.19, 3.11), (1.08, 3.225), (0.82, 3.30), (0.45, 3.335), (0.0, 3.345)]
ROOF_IN = [(1.15, BAND_TOP), (1.12, 3.07), (1.02, 3.17), (0.80, 3.245), (0.45, 3.275), (0.0, 3.284)]
CEIL_Z = ROOF_IN[-1][1] - 0.008
FLAT_DROP = 0.17              # how far an axle end comes down on a flat tire


@dataclass(frozen=True)
class Layout:
    """Where everything stands along one bus (y, metres)."""

    name: str
    van: bool
    front_axle: float
    rear_axle: float
    wheel_r: float
    front_wheel: tuple          # (x, width)
    rear_wheels: tuple          # one or two (x, width)
    arch_r: float
    cowl: float                 # the front face of the wall between engine and cabin
    front: float                # its back face
    back: float                 # the inner face of the back wall
    door: tuple                 # the entry door's opening
    windows: tuple              # the side windows behind the doors, as (y0, y1)
    side_from: tuple            # where the plain side walls start on the right and left
    screen: tuple               # the windshield's (y, z) foot and head
    header: tuple               # the wall over the windshield; the roof starts at its back
    benches: tuple              # (first hip y, pitch, rows)
    driver: tuple               # (hip y, dash face y, steering wheel y)
    stop_y: float
    hatches: tuple
    ribs: tuple
    lamps: tuple                # the two ceiling lamps
    bumpers: tuple              # the front and back faces
    mirror_y: float
    wrecked: bool = False


def _window_row(y0, pitch, width, count):
    return tuple((y0 + pitch * k, y0 + pitch * k + width) for k in range(count))


LONG = Layout("GV_SchoolBus_01", False, -3.70, 2.10, 0.50, (1.03, 0.30), ((1.04, 0.23), (0.79, 0.23)), 0.62, -2.99, -2.93, 4.56,
              (-2.72, -1.82), _window_row(-1.76, 0.62, 0.53, 10), (-1.82, -2.93), ((-2.965, 1.86), (-2.90, CAP_Z)), (-2.93, -2.87),
              (-1.20, 0.71, 8), (-2.13, -2.73, -2.50), -1.62, (0.05, 2.53), (-1.81, 0.67, 3.15), (-0.57, 1.91), (-4.70, 4.70), -2.96)
SHORT = Layout("GV_SchoolBus_02", True, -2.55, 1.55, 0.40, (1.00, 0.28), ((1.00, 0.28),), 0.49, -2.50, -2.44, 3.16,
               (-2.00, -1.10), _window_row(-1.04, 0.69, 0.58, 6), (-1.10, -1.15), ((-2.45, 1.62), (-2.03, CAP_Z)), (-2.06, -2.00),
               (-0.45, 0.74, 4), (-1.50, -2.197, -1.88), -0.85, (0.20, 2.00), (-0.40, 1.00), (0.30, 1.70), (-3.30, 3.30), -2.22)
ABANDONED = replace(LONG, name="GV_SchoolBus_03", wrecked=True)

# what has happened to the abandoned bus
ROLL = -math.atan2(FLAT_DROP, 2 * LONG.front_wheel[0])      # about Y: the right side (-x) goes down
REST = {"Door1": 48.0, "StopArm": -22.0, "Hood": 9.0}       # degrees open
PANES = {(1, 1): "jagged", (1, 2): "gone", (1, 6): "gone", (-1, 0): "jagged", (-1, 4): "gone", (-1, 7): "jagged"}
TIPPED, TORN_SEAT, TORN_BACK = (2, -1), (4, 1), (5, -1)     # (row, side)


def _both(line):
    """A half roof profile (x, z) from the side to the crown, mirrored into the whole one from -x to +x."""
    return [(-x, z) for x, z in line] + [(x, z) for x, z in reversed(line[:-1])]


# ===== lined shapes ===============================================================================================================
def _lined(p, colour, outer, inner, lining=LINER, rim=None):
    """A closed slab between two rings of the same length: `inner`'s face is lining, the rest the body's (or `rim` the edges)."""
    middle = sum((V(q) for q in outer + inner), V((0.0, 0.0, 0.0))) / (2 * len(outer))
    p.poly(colour, outer, away_from=middle)
    p.poly(lining, inner, away_from=middle)
    for i in range(len(outer)):
        p.poly(rim or colour, [outer[i - 1], outer[i], inner[i], inner[i - 1]], away_from=middle)


def _lined_box(p, colour, lo, hi, axis, way, lining=LINER, rim=None):
    """A box whose face on side `way` of `axis` (0 x, 1 y, 2 z) is lining."""
    a, b = [k for k in range(3) if k != axis]

    def ring(at):
        out = []
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            q = [0.0, 0.0, 0.0]
            q[axis], q[a], q[b] = at, (lo[a], hi[a])[i], (lo[b], hi[b])[j]
            out.append(tuple(q))
        return out
    near, far = (lo[axis], hi[axis]) if way < 0 else (hi[axis], lo[axis])
    _lined(p, colour, ring(far), ring(near), lining, rim)


def _wall(p, s, y0, y1, z0, z1):
    """A piece of a side wall on side s: yellow outside; its inner face and the reveals of its openings are lining."""
    xs = sorted((s * LINE_IN, s * HW))
    _lined_box(p, BODY, (xs[0], y0, z0), (xs[1], y1, z1), 0, -s, rim=LINER)


def _across(p, s, outline):
    """A side-view outline (y, z) as a lined wall on side s (it may follow an arch or a slope)."""
    _lined(p, BODY, [(s * HW, y, z) for y, z in outline], [(s * LINE_IN, y, z) for y, z in outline], rim=LINER)


def _under(y0, y1, yc, zc, r, zb, n=14):
    """The lower edge of a panel from y0 to y1 that passes over a wheel arch."""
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    return [(y, max(zb, zc + math.sqrt(max(0.0, r * r - (y - yc) ** 2)))) for y in ys]


def _set_lens(p, centre, radii, n, way, colours, deep, back=False):
    """A round lamp or mirror head across y whose lens is let into its rim, in one plane: nothing lies on anything.
    `radii` and `colours` are (rim, lens); the sides run `deep` back from the face, and `back` closes them."""
    x, y, z = centre
    turns = [math.tau * k / n for k in range(n)]
    outer, inner = ([(x + r * math.cos(a), y, z + r * math.sin(a)) for a in turns] for r in radii)
    behind = [(a, y - way * deep, c) for a, _, c in outer]
    middle = (x, y - way * deep / 2, z)
    for i in range(n):
        p.poly(colours[0], [outer[i - 1], outer[i], inner[i], inner[i - 1]], facing=(0, way, 0))
        p.poly(colours[0], [outer[i - 1], outer[i], behind[i], behind[i - 1]], away_from=middle)
    p.poly(colours[1], inner, facing=(0, way, 0))
    if back:
        p.poly(colours[0], behind, facing=(0, -way, 0))


# ===== the lean of the abandoned bus ==============================================================================================
def _lean():
    """(rotation, drop) that lets the body down on its flat right-hand tires, turning about the good left-hand hubs."""
    rot = Matrix.Rotation(ROLL, 3, "Y")
    hub = V((LONG.front_wheel[0], 0.0, LONG.wheel_r))
    return rot, -(hub - rot @ hub).z


def _leant(q):
    rot, low = _lean()
    return rot @ V(q) - V((0.0, 0.0, low))


def _unleant(q):
    rot, low = _lean()
    return rot.transposed() @ (V(q) + V((0.0, 0.0, low)))


def _turn(verts, pivot, axis, deg):
    rot = Matrix.Rotation(math.radians(deg), 3, axis)
    for v in verts:
        v.co = rot @ (v.co - V(pivot)) + V(pivot)


@contextmanager
def _turned(p, pivot, axis, deg):
    """Turn whatever is added inside about a line: a bench tipped over, a cushion thrown down."""
    bms = p._cur["parts"] if p._cur is not None else p.parts
    before = {c: len(bm.verts) for c, bm in bms.items()}
    try:
        yield
    finally:
        for colour, bm in bms.items():
            bm.verts.ensure_lookup_table()
            _turn(bm.verts[before.get(colour, 0):], pivot, axis, deg)


def _moving(p, bus, role, pivot, axis, limit):
    return p.part(role, pivot=pivot, kind=fv.HINGE, axis=axis, limit=limit, rest=REST.get(role, 0.0) if bus.wrecked else 0.0)


# ===== chassis and running gear ===================================================================================================
def _chassis(p, bus):
    y0, y1 = bus.bumpers[0] + 0.15, bus.bumpers[1] - 0.15
    for s in (-1, 1):
        fv.span(p, fv.DARK, s * 0.39, s * 0.51, y0, y1, 0.56, 0.701)
        for y in (bus.front_axle, bus.rear_axle):                                     # leaf springs between axle and rail
            fv.span(p, fv.DARK, s * 0.41, s * 0.49, y - 0.55, y + 0.55, bus.wheel_r, 0.56)
    for y in (y0 + 0.13, bus.door[1] - 0.5, bus.rear_axle - 0.9, y1 - 0.1):
        fv.span(p, fv.DARK, -0.40, 0.40, y - 0.04, y + 0.04, 0.58, 0.67)
    for y in (bus.front_axle, bus.rear_axle):
        p.cyl(fv.BLK, (0, y, bus.wheel_r), 0.06, 2 * bus.front_wheel[0] - 0.06, n=6, axis="x")
    fv.driveline(p, bus.front_axle + 0.45, bus.rear_axle - 0.9, bus.rear_axle, 0.585, bus.wheel_r)


def _flat_rings(x, y, z, r, w, ground, n=9):
    """A tire with no air: its bottom lies flat at z = ground and its walls bulge out above it."""
    rings = []
    for dx, rr, bulge in ((-w / 2, r - 0.04, 0.0), (-w / 2 + 0.04, r, 0.9), (w / 2 - 0.04, r, 0.9), (w / 2, r - 0.04, 0.0)):
        ring = []
        for k in range(n):
            a = math.tau * k / n
            low = max(0.0, -math.sin(a)) ** 2
            ring.append(V((x + dx * (1 + bulge * low), y + rr * math.cos(a) * (1 + 0.24 * low), max(ground, z + rr * math.sin(a)))))
        rings.append(ring)
    return rings


def _flat_wheel(p, centre, r, w):
    """A wheel on a flat tire: part of the body, since it cannot turn."""
    x, y, z = centre
    out = 1 if x >= 0 else -1
    ground = 0.001 if abs(x) < 0.95 else 0.0         # the inner of two duals: their bulging bottoms overlap
    p.loft_rings(fv.TYRE, _flat_rings(x, y, z, r, w, ground))
    face = x + out * w / 2
    for colour, proud, share, sides in ((fv.TRIM, 0.001, 0.60, 10), (fv.BLK, 0.002, 0.40, 8), (RUST, 0.003, 0.16, 6)):
        fv.disc(p, colour, "x", (face + out * proud, y, z), r * share, sides, out)


def _take_back(bms, built):
    """Take the vertices added to `bms` since `built` counted them back through the lean, so that they end up where they were built."""
    for colour, bm in bms.items():
        bm.verts.ensure_lookup_table()
        for v in bm.verts[built.get(colour, 0):]:
            v.co = _unleant(v.co)


def _leaning_wheel(p, bus, role, s, y, size):
    """A wheel of the abandoned bus: built where it ends up, then taken back through the lean that the whole model gets."""
    x, w = size
    at = _leant((s * x, y, bus.wheel_r))
    if s < 0:
        built = {colour: len(bm.verts) for colour, bm in p.parts.items()}
        _flat_wheel(p, (at.x, at.y, at.z), bus.wheel_r, w)
        _take_back(p.parts, built)
        return
    built = {colour: len(bm.verts) for colour, bm in p.groups[role]["parts"].items()} if role in p.groups else {}
    fv.wheel(p, role, at.x, y, bus.wheel_r, w, n=8)
    group = p.groups[role]
    _take_back(group["parts"], built)
    group["pivot"] = _unleant((at.x, y, bus.wheel_r))          # its axle, so that it turns true


def _wheels(p, bus):
    for s, side in ((1, "L"), (-1, "R")):
        for role, y, sizes in ((f"Wheel_F{side}", bus.front_axle, (bus.front_wheel,)), (f"Wheel_R{side}", bus.rear_axle, bus.rear_wheels)):
            for size in sizes:
                if bus.wrecked:
                    _leaning_wheel(p, bus, role, s, y, size)
                else:
                    fv.wheel(p, role, s * size[0], y, bus.wheel_r, size[1])


def _tank_and_boxes(p, bus):
    """Fuel tank under the right side, a battery box under the left, mud flaps behind the rear wheels."""
    y0, y1 = bus.door[1] + 1.0, bus.rear_axle - bus.arch_r - 0.3
    lib.tube(p, fv.DARK, "y", [(y0, 0.19, 0.18, -0.90, 0.64), (y0 + 0.04, 0.24, 0.22, -0.90, 0.64), (y1 - 0.04, 0.24, 0.22, -0.90, 0.64),
                               (y1, 0.19, 0.18, -0.90, 0.64)], n=10)
    for y in (y0 + 0.22, y1 - 0.22):
        fv.span(p, fv.TRIM, -0.95, -0.85, y - 0.03, y + 0.03, 0.84, 0.905)
        fv.span(p, fv.DARK, -0.70, -0.50, y - 0.03, y + 0.03, 0.60, 0.66)
    fv.span(p, fv.BLK, 0.62, 1.16, y0, y1 - 0.3, 0.52, 0.905)
    fv.span(p, fv.DARK, 0.50, 0.63, y0 + 0.3, y0 + 0.4, 0.60, 0.68)
    flap = bus.rear_axle + bus.wheel_r + 0.18
    for s in (-1, 1):
        fv.span(p, fv.TYRE, s * 0.66, s * 1.17, flap, flap + 0.025, 0.20, 0.76)
        fv.span(p, fv.DARK, s * 0.68, s * 1.14, flap - 0.005, flap + 0.03, 0.74, 0.905)


def _exhaust(p, bus, at, size):
    fv.exhaust_run(p, engines.outlet(engines.DIESEL, at, scale=size), 0.44, bus.bumpers[1] - 0.04, 0.56)
    for y in (bus.door[1] + 0.2, bus.rear_axle - 1.0, bus.bumpers[1] - 0.8):
        fv.span(p, fv.DARK, 0.48, 0.57, y - 0.02, y + 0.02, 0.47, 0.57)


def _bumpers(p, bus):
    for way, face in zip((-1, 1), bus.bumpers):
        inner = face - way * 0.11
        fv.span(p, BUMPER, -HW - 0.012, HW + 0.012, face, inner, 0.54, 0.85)
        for x in (-0.45, 0.45):
            fv.span(p, fv.DARK, x - 0.05, x + 0.05, inner, inner - way * 0.14, 0.58, 0.68)


# ===== the long bus's nose ========================================================================================================
def _hood_section(top, shrink=0.0):
    """The hood's cross-section (x, z) from the left foot to the right one, `shrink` inwards for its inside."""
    x, t = HOOD_HW - shrink, top - shrink
    half = [(x, HOOD_FOOT), (x, t - 0.15), (x - 0.10, t - 0.035), (x - 0.34, t)]
    return [(-u, z) for u, z in half] + half[::-1]


def _hood_shell(p, bus):
    y0, y1 = bus.bumpers[0] + 0.15, bus.cowl - 0.005
    ends = [(y0 + 0.055, HOOD_TOP[0]), (y1, HOOD_TOP[1])]
    outer = [[(x, y, z) for x, z in _hood_section(top)] for y, top in ends]
    inner = [[(x, y, z) for x, z in _hood_section(top, 0.028)] for y, top in ends]
    for i in range(len(outer[0]) - 1):
        fv.hexa(p, BODY, [outer[0][i], outer[0][i + 1], inner[0][i + 1], inner[0][i]],
                [outer[1][i], outer[1][i + 1], inner[1][i + 1], inner[1][i]])
    lib.prism(p, BODY, _hood_section(HOOD_TOP[0] + 0.004), y0, y0 + 0.055, plane="y")


def _hood_marks(p, bus):
    """Four louvers cut into each side of the hood, and on the abandoned bus its rust."""
    for s in (-1, 1):
        marks = []
        for k in range(4):
            slot = fv.rect(-4.02 + 0.15 * k, -3.95 + 0.15 * k, 1.17, 1.44)
            marks.append((slot, [(fv.BLK, slot, [])]))
        if bus.wrecked:
            foot = _up(HOOD_FOOT)
            marks += [_creep((-4.48, -3.95), 0.16, 3 + s, foot, ORANGE), _creep((-3.42, -3.02), 0.24, 7 + s, foot, ORANGE)]
        fv.inlay(p, s, HOOD_HW, *marks)


def _nose_face(p, bus):
    """The black grille and two round headlamps with a turn lamp outboard."""
    y = bus.bumpers[0] + 0.15
    fv.grille(p, 0.36, y - 0.004, 1.08, 1.52, bars=5)
    for s in (-1, 1):
        _set_lens(p, (s * 0.53, y - 0.014, 1.30), (0.11, 0.082), 8, -1, (fv.TRIM, HEADLAMP), 0.02)
        fv.span(p, LAMP_AMBER, s * 0.46, s * 0.60, y - 0.012, y + 0.01, 1.09, 1.15)


def _long_hood(p, bus):
    pivot = (0.0, bus.bumpers[0] + 0.17, 0.982)
    with _moving(p, bus, "Hood", pivot, "x", 55.0):
        knuckles = (0.0,) if bus.wrecked else (-0.45, 0.45)       # leaning, only the middle of the line stays put as it swings
        fv.hinge(p, "Hood", "x", pivot, fv.LID_R, 1.20, knuckles, BODY)
        _hood_shell(p, bus)
        _nose_face(p, bus)
        _hood_marks(p, bus)


def _fender(p, bus, s):
    angles = [math.radians(5 + 170 * k / 10) for k in range(11)]
    rings = []
    for a in angles:
        cy, cz = bus.front_axle, bus.wheel_r
        inner = (cy + 0.60 * math.cos(a), cz + 0.60 * math.sin(a))
        outer = (cy + 0.72 * math.cos(a), cz + 0.72 * math.sin(a))
        rings.append([(s * 0.726, *inner), (s * HW, *inner), (s * HW, *outer), (s * 0.726, *outer)])
    lib.skin(p, BODY, rings)
    fv.arch_lip(p, s * HW, bus.front_axle, bus.wheel_r, 0.60, SKIRT)
    fv.span(p, fv.DARK, s * 0.63, s * 0.74, bus.front_axle - 0.06, bus.front_axle + 0.06, 1.105, 1.16)


def _fender_foot(p, bus, s):
    """The mirror stalk's foot plate, lying on the fender's slope outboard of the hood."""
    cy, cz = bus.front_axle, bus.wheel_r
    a, b = ((cy + 0.72 * math.cos(math.radians(d)), cz + 0.72 * math.sin(math.radians(d))) for d in (107, 124))

    def on(y, lift):
        return y, b[1] + (a[1] - b[1]) * (y - b[0]) / (a[0] - b[0]) + lift
    low, high = ([(s * x, *on(y, lift)) for x, y in ((0.90, -4.09), (1.04, -4.09), (1.04, -4.01), (0.90, -4.01))]
                 for lift in (-0.006, 0.022))
    fv.hexa(p, fv.BLK, low, high)


def _wing_foot(p, s):
    """The short bus's mirror foot: a plate on the outer face of the front wing, clear of the hood's edge."""
    ends = ((-3.00, -0.006), (-2.92, -0.006), (-2.92, 0.022), (-3.00, 0.022))
    low, high = ([(s * (_van_half(y) + out), y, z) for y, out in ends] for z in (1.12, 1.18))
    fv.hexa(p, fv.BLK, low, high)


def _crossing_mirror(p, s, foot, head):
    fv._rod(p, fv.BLK, (s * foot[0], foot[1], foot[2]), (s * head[0], head[1], head[2] - 0.06), 0.03)
    at = (s * head[0], head[1], head[2])
    _set_lens(p, (at[0], at[1] + 0.035, at[2]), (0.11, 0.09), 7, 1, (fv.BLK, fv.TRIM), 0.07, back=True)


def _long_engine(p, bus):
    at, size = (0.0, bus.front_axle - 0.02, 0.72), (1.30, 1.45, 1.20)
    fire = bus.cowl - 0.03
    fv.engine_bay(p, fv.DARK, 0.62, bus.bumpers[0] + 0.24, fire, 0.72, [(-4.55, 1.14), (fire, 1.14)])      # low walls: the diesel shows
    with fv.tag(p, fv.ENGINE):
        engines.place(p, engines.DIESEL, at, scale=size)
        engines.radiator(p, (0, -4.40, 0.718), 0.90, 0.74)
        engines.battery(p, (0.46, -4.12, 0.90))
        fv.span(p, fv.DARK, 0.33, 0.625, -4.24, -4.00, 0.87, 0.902)
        engines.hose(p, [(-0.27, -4.38, 1.42), (-0.14, -4.22, 1.48), (0.0, -4.05, 1.40)], 0.07)
        engines.hose(p, [(0.22, -4.38, 0.85), (0.22, -4.20, 0.90), (0.12, -4.05, 0.95)], 0.07)
        fv._barrel(p, fv.DARK, (-0.45, -3.45, 1.40), 0.14, 0.40, "y")             # the air cleaner, on the firewall
        fv.span(p, fv.DARK, -0.49, -0.41, -3.27, bus.cowl + 0.005, 1.37, 1.43)
        fv._rod(p, fv.BLK, (-0.45, -3.60, 1.40), (-0.20, -3.80, 1.30), 0.09)
        fv.span(p, fv.BLK, 0.36, 0.60, -3.20, bus.cowl + 0.005, 1.24, 1.46)          # the fuse box
    _exhaust(p, bus, at, size)


def _long_nose(p, bus):
    _long_engine(p, bus)
    _long_hood(p, bus)
    fv.span(p, BODY, -0.64, 0.64, -4.52, -4.46, 0.70, 0.969)                        # the apron that carries the hood's hinge
    for s in (-1, 1):
        _fender(p, bus, s)
        _fender_foot(p, bus, s)
        _crossing_mirror(p, s, (0.97, -4.05, 1.14), (1.10, -4.50, 1.72))
    _lined_box(p, BODY, (-HW, bus.cowl, SKIRT), (HW, bus.front, SILL + 0.035), 1, 1)
    fv.span(p, LINER, -1.15, 1.15, -2.956, bus.front + 0.001, SILL + 0.034, SILL + 0.038)       # the cowl's top inside the glass


# ===== the short bus's van nose ===================================================================================================
def _van_half(y):
    """Half the width of the van nose at y."""
    return 1.08 + 0.12 * min(1.0, max(0.0, (y + 3.18) / 0.5))


def _van_top(y):
    return 1.25 + (1.62 - 1.25) * (y + 3.18) / 0.68


def _van_side(p, bus, s):
    """A front wing: the panel under the hood with the wheel arch cut from it."""
    low = _under(-3.15, bus.cowl, bus.front_axle, bus.wheel_r, bus.arch_r, SKIRT)
    top = [(y, _van_top(y) - 0.031) for y in (bus.cowl, -2.68, -3.15)]
    outline = low + top
    lib.skin(p, BODY, [[(s * (_van_half(y) - d), y, z) for y, z in outline] for d in (0.07, 0.0)])
    fv.arch_lip(p, s * _van_half(bus.front_axle), bus.front_axle, bus.wheel_r, bus.arch_r, SKIRT)


def _van_face(p):
    """A broad grille and square lamps on an upright nose."""
    _lined_box(p, BODY, (-1.075, -3.18, SKIRT), (1.075, -3.12, 1.218), 1, 1, lining=fv.DARK)
    fv.grille(p, 0.50, -3.184, 0.88, 1.14, bars=3)
    for s in (-1, 1):
        fv.span(p, fv.TRIM, s * 0.60, s * 0.98, -3.195, -3.17, 0.88, 1.14)
        fv.span(p, HEADLAMP, s * 0.63, s * 0.84, -3.203, -3.19, 0.91, 1.11)
        fv.span(p, LAMP_AMBER, s * 0.87, s * 0.95, -3.203, -3.19, 0.91, 1.11)


def _van_hood(p, bus):
    """A short sloping hood, hinged at the windshield: its front lifts."""
    pivot = (0.0, bus.cowl - 0.02, 1.603)
    with _moving(p, bus, "Hood", pivot, "x", -55.0):
        fv.hinge(p, "Hood", "x", pivot, fv.LID_R, 2.0, (-0.7, 0.7), BODY)
        rings = []
        for y in (-3.19, -2.68, bus.cowl - 0.02):
            w, z = _van_half(y), _van_top(y)
            rings.append([(-w, y, z), (-0.55, y, z + 0.035), (0.55, y, z + 0.035), (w, y, z), (w, y, z - 0.03), (-w, y, z - 0.03)])
        lib.skin(p, BODY, rings)


def _van_engine(p, bus):
    at, size = (0.0, -2.76, 0.62), (1.0, 0.85, 0.85)
    fire = bus.cowl - 0.03
    fv.engine_bay(p, fv.DARK, 0.62, -3.10, fire, 0.62, [(-3.2, 1.14), (fire, 1.14)])
    with fv.tag(p, fv.ENGINE):
        engines.place(p, engines.DIESEL, at, scale=size)
        engines.radiator(p, (0, -3.04, 0.618), 0.80, 0.50)
        engines.battery(p, (0.46, -2.76, 0.82))
        fv.span(p, fv.DARK, 0.33, 0.625, -2.88, -2.64, 0.79, 0.822)
        engines.hose(p, [(-0.24, -3.02, 1.08), (-0.12, -2.92, 1.14), (0.0, -2.84, 1.08)], 0.07)
    _exhaust(p, bus, at, size)


def _van_nose(p, bus):
    _van_engine(p, bus)
    _van_face(p)
    _van_hood(p, bus)
    for s in (-1, 1):
        _van_side(p, bus, s)
        _wing_foot(p, s)
        _crossing_mirror(p, s, (_van_half(-2.96) + 0.012, -2.96, 1.15), (1.24, -3.14, 1.68))
    fv.span(p, BODY, -0.84, 0.84, bus.cowl, bus.front, SKIRT, 0.93)
    _lined_box(p, BODY, (-1.21, bus.cowl, 0.93), (1.21, bus.front, 1.62), 1, 1)


# ===== windshield and headers =====================================================================================================
def _pillar(p, x0, x1, side, lining_x):
    """A windshield post with the side-view outline `side` (front foot, rear foot, rear head, front head), lined behind and inside."""
    a = [(x0, y, z) for y, z in side]
    b = [(x1, y, z) for y, z in side]
    middle = sum((V(q) for q in a + b), V((0.0, 0.0, 0.0))) / 8
    for i in range(4):
        p.poly(LINER if i == 1 else BODY, [a[i - 0], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], away_from=middle)
    for ring, x in ((a, x0), (b, x1)):
        p.poly(LINER if abs(x - lining_x) < 1e-6 else BODY, ring, away_from=middle)


def _posts(p, bus):
    (y0, z0), (y1, z1) = bus.screen
    foot, head = (z0 - 0.04, z1 + 0.005)
    deep = 0.09 if bus.van else 0.075
    side = [(y0 - 0.018, foot), (y0 - 0.018 + deep, foot), (y1 - 0.013 + deep, head), (y1 - 0.013, head)]
    for s in (-1, 1):
        _pillar(p, s * 1.105, s * 1.216, side, s * 1.105)
    if not bus.van:
        _pillar(p, -0.025, 0.025, side, 9.0)


def _jag(p, corners, facing):
    """What is left of a smashed pane: shards along the foot and in one upper corner. `corners` are bottom a, bottom b, top b, top a."""
    a, b, c, d = [V(q) for q in corners]

    def at(u, v):
        return tuple(a.lerp(b, u).lerp(d.lerp(c, u), v))
    for tri in (((0, 0), (0.32, 0), (0.08, 0.52)), ((0.38, 0), (0.68, 0), (0.55, 0.20)), ((0.72, 0), (1, 0), (1, 0.64)),
                ((1, 1), (0.52, 1), (0.86, 0.66))):
        p.poly(fv.GLASS, [at(u, v) for u, v in tri], facing=facing)


def _screen_pane(p, x0, x1, screen, state):
    (y0, z0), (y1, z1) = screen
    quad = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]
    fv.frame(p, fv.BLK, quad, 0.05)
    if state == "jagged":
        _jag(p, quad, (0, -1, 0.3))
    else:
        p.poly(fv.GLASS, quad, facing=(0, -1, 0.3))


def _windshield(p, bus):
    (y0, z0), (y1, _) = bus.screen
    if bus.van:
        _screen_pane(p, -1.10, 1.10, bus.screen, "whole")
    else:
        for s in (-1, 1):
            _screen_pane(p, s * 0.045, s * 1.10, bus.screen, "jagged" if bus.wrecked and s < 0 else "whole")
    slope = (y1 - y0) / (bus.screen[1][1] - z0)
    for s in (-1, 1):
        a = (s * 0.55, y0 - 0.035, z0 - 0.02)
        b = (s * 0.20, y0 + slope * 0.46 - 0.035, z0 + 0.46)
        fv._rod(p, fv.BLK, a, b, 0.018)                                               # a wiper
        fv.span(p, fv.BLK, s * 0.52, s * 0.58, y0 - 0.047, y0 + 0.013, z0 - 0.053, z0 - 0.003)
    _posts(p, bus)


def _cap(p, y_out, y_in):
    """The end wall of the roof above a header line: yellow outside, lining inside."""
    way = 1 if y_out > y_in else -1
    outer = [(x, y_out, z) for x, z in [(-HW, CAP_Z), (HW, CAP_Z)] + _both(ROOF_OUT)[::-1]]
    inner = [(x, y_in, z) for x, z in [(-LINE_IN, CAP_Z), (LINE_IN, CAP_Z)] + _both(ROOF_IN)[::-1]]
    p.poly(BODY, outer, facing=(0, way, 0))
    p.poly(LINER, inner, facing=(0, -way, 0))
    p.poly(LINER, [(-HW, y_out, CAP_Z), (HW, y_out, CAP_Z), (HW, y_in, CAP_Z), (-HW, y_in, CAP_Z)], facing=(0, 0, -1))


def _warning_lamps(p, y_face, way, missing=None):
    """Two red and two amber lamps in black housings on an end wall, and the board between them. `missing`: (side, x) of a lost one."""
    for s in (-1, 1):
        for x, colour in ((0.98, LAMP_RED), (0.74, LAMP_AMBER)):
            if (s, x) == missing:
                fv._rod(p, fv.BLK, (s * x, y_face + way * -0.01, 3.02), (s * x - 0.05, y_face + way * 0.05, 2.90), 0.016)
                continue
            _set_lens(p, (s * x, y_face + way * 0.05, 3.02), (0.105, 0.078), 6, way, (fv.BLK, colour), 0.06)
    fv.span(p, fv.BLK, -0.52, 0.52, y_face, y_face + way * 0.012, 2.91, 3.11)


def _interior_mirror(p, bus):
    y = bus.header[1]
    fv.span(p, fv.BLK, -0.40, 0.40, y + 0.015, y + 0.045, 2.62, 2.79)
    fv.plate(p, fv.TRIM, -0.37, 0.37, y + 0.047, 2.64, 2.77, 1)
    fv.span(p, fv.DARK, -0.03, 0.03, y - 0.005, y + 0.02, 2.75, 2.78)


def _side_mirror(p, bus, s):
    y = bus.mirror_y
    broken = bus.wrecked and s > 0
    for z in (1.82, 2.34):
        fv._rod(p, fv.BLK, (s * 1.19, y, z), (s * (1.30 if broken else 1.44), y - 0.08, z), 0.035)
    if broken:                                                                    # the head is gone: two bent arms are left
        return
    fv.span(p, fv.BLK, s * 1.40, s * 1.53, y - 0.12, y - 0.06, 1.76, 2.40)
    fv.plate(p, fv.TRIM, min(s * 1.415, s * 1.515), max(s * 1.415, s * 1.515), y - 0.058, 1.79, 2.37, 1)


def _front(p, bus):
    _windshield(p, bus)
    _cap(p, bus.header[0], bus.header[1])
    _warning_lamps(p, bus.header[0], -1, (-1, 0.98) if bus.wrecked else None)
    _interior_mirror(p, bus)
    for s in (-1, 1):
        _side_mirror(p, bus, s)


# ===== side walls =================================================================================================================
def _creep(along, depth, seed, place, colours):
    """A ragged patch that grows from an edge: `place`(t, d) is the point t along the edge and d in from it.
    Returns an fv.inlay mark: a rim of one colour and, inside a deep enough one, a darker core."""
    a, b = along
    n = max(3, min(5, round((b - a) / 0.2)))
    ts = [a + (b - a) * (k + 0.3 * math.sin(seed + k * 4.1)) / n for k in range(1, n)]
    deep = [depth * (0.3 + 0.7 * abs(math.sin(seed * 1.3 + k * 2.3))) for k in range(1, n)]
    outline = [place(a, 0.0)] + [place(t, d) for t, d in zip(ts, deep)] + [place(b, 0.0)]
    rim, core = colours
    if depth < 0.18:
        return outline, [(rim, outline, [])]
    inner = [place(ts[0], 0.006)] + [place(t, d * 0.55) for t, d in zip(ts, deep)] + [place(ts[-1], 0.006)]
    return outline, [(rim, outline, [inner]), (core, inner, [])]


def _up(z):
    return lambda t, d: (t, z + 0.002 + d)


def _down(z):
    return lambda t, d: (t, z - 0.002 - d)


def _streak(y, top, wide, long):
    """Rust that has run down from a window corner."""
    z = top - 0.002
    outline = [(y - wide / 2, z), (y + wide / 2, z), (y + wide * 0.22, z - long * 0.3), (y + 0.035, z - long * 0.5),
               (y + 0.014, z - long), (y - 0.012, z - long * 0.72), (y - wide * 0.3, z - long * 0.28)]
    inner = [(y - wide * 0.22, z - 0.006), (y + wide * 0.2, z - 0.006), (y + 0.004, z - long * 0.5)]
    return outline, [(RUST, outline, [inner]), (RUST_DEEP, inner, [])]


def _arch_rust(bus, start, end, thick, seed):
    """Rust round a wheel arch's lip, from angle `start` to `end` over the wheel."""
    def place(deg, d):
        a, out = math.radians(deg), bus.arch_r + 0.012 + d
        return bus.rear_axle + out * math.cos(a), bus.wheel_r + out * math.sin(a)
    n = 3
    degs = [start + (end - start) * k / n for k in range(n + 1)]
    deep = [thick * (0.35 + 0.65 * abs(math.sin(seed + k * 2.2))) for k in range(n + 1)]
    outline = [place(a, 0.0) for a in degs] + [place(a, d) for a, d in zip(degs[::-1], deep[::-1])]
    inner = [place(a, 0.012) for a in degs[1:-1]] + [place(a, 0.012 + d * 0.45) for a, d in zip(degs[-2:0:-1], deep[-2:0:-1])]
    return outline, [(RUST, outline, [inner]), (RUST_DEEP, inner, [])]


ORANGE = (RUST, RUST_DEEP)
GREEN = (MOSS, MOSS_DEEP)
# by side: (from, to, depth) along an edge, (y, width, length) for a streak
SKIRT_RUST = {-1: [(-1.795, -1.05, 0.34), (0.25, 1.22, 0.40), (3.00, 3.50, 0.18), (3.80, 4.54, 0.46)],
              1: [(-2.80, -2.15, 0.24), (-1.70, -0.55, 0.44), (3.05, 4.05, 0.34), (4.20, 4.52, 0.16)]}
SILL_MOSS = {-1: [(-1.70, -0.75, 0.10), (0.15, 1.15, 0.11), (1.60, 3.10, 0.07)],
             1: [(-2.80, -1.90, 0.10), (-1.60, -0.30, 0.07), (2.90, 4.00, 0.09)]}
STREAKS = {-1: [(-0.50, 0.26, 0.50), (1.36, 0.15, 0.28), (3.68, 0.34, 0.60)],
           1: [(0.10, 0.30, 0.55), (2.55, 0.17, 0.30), (4.42, 0.15, 0.42)]}
GUTTER_MOSS = {-1: [(-1.75, -0.70, 0.08), (0.40, 1.90, 0.11)],
               1: [(-2.80, -1.40, 0.07), (2.40, 4.05, 0.09)]}
GUTTER_RUST = {-1: [(-0.55, 0.05, 0.22), (2.15, 2.85, 0.27)],
               1: [(-1.10, -0.55, 0.25), (4.20, 4.52, 0.27)]}


def _wall_stains(p, bus, s):
    """Rust along the skirt, round the arch and under the window corners; moss under the windows and along the gutter."""
    skirt, sill, gutter = _up(SKIRT), _down(SILL - 0.012), _down(BAND_TOP)
    low = [_creep((a, b), d, a, skirt, ORANGE) for a, b, d in SKIRT_RUST[s]]
    low += [_creep((a, b), d, a + s, sill, GREEN) for a, b, d in SILL_MOSS[s]]
    low += [_streak(y, SILL - 0.012, wide, long) for y, wide, long in STREAKS[s]]
    low += [_arch_rust(bus, 24, 96, 0.20, 1.0 + s), _arch_rust(bus, 118, 158, 0.11, 2.5 + s)]
    fv.inlay(p, s, HW, *low)
    band = [_creep((a, b), d, b, gutter, GREEN) for a, b, d in GUTTER_MOSS[s]]
    band += [_creep((a, b), d, a, gutter, ORANGE) for a, b, d in GUTTER_RUST[s]]
    fv.inlay(p, s, HW, *band)


def _repaint(p, colour, wanted):
    """Give the body-colour faces that `wanted` picks (by their corners) another swatch."""
    bm = p.parts[BODY]
    found = [f for f in bm.faces if wanted([v.co for v in f.verts])]
    for face in found:
        p.poly(colour, [tuple(v.co) for v in face.verts], facing=tuple(face.normal))
        bm.faces.remove(face)


def _side_face(s, z0, z1):
    return lambda cs: all(abs(c.x - s * HW) < 1e-4 and z0 - 1e-3 <= c.z <= z1 + 1e-3 for c in cs)


def _fender_end(cs):
    return all(abs(c.x) > 0.72 and c.y < -3.0 and c.z < 0.80 for c in cs)


def _weather(p, bus):
    """Sun-bleached panels, then the rust and moss. Done after the cull: a cut panel is no longer a closed solid."""
    for role in ("Hood", "EmergencyDoor"):
        parts = p.groups[role]["parts"]
        parts[FADED] = parts.pop(BODY)
    bm = p.parts[BODY]
    bm.normal_update()
    _repaint(p, FADED, _side_face(1, SKIRT, SILL))
    _repaint(p, FADED, _side_face(-1, HEAD_Z, BAND_TOP))
    _repaint(p, RUST, _fender_end)
    for s in (-1, 1):
        _wall_stains(p, bus, s)


def _lower_wall(p, bus, s, y0):
    """The wall under the windows with the rear wheel's arch cut out of it."""
    pts = fv.arch_points(bus.rear_axle, bus.wheel_r, bus.arch_r, SKIRT, y0, bus.back)
    top = SILL - 0.012                                                            # the sill on top of it is lining
    outline = pts + [(bus.back, top), (y0, top)]
    fv.prism(p, BODY, outline, s * SKIN_IN, s * HW)
    low = fv.arch_points(bus.rear_axle, bus.wheel_r, bus.arch_r, FLOOR_Z - 0.06, y0, bus.back)
    fv.prism(p, LINER, low + [(bus.back, top), (y0, top)], s * LINE_IN, s * SKIN_IN)
    fv.span(p, LINER, s * LINE_IN, s * 1.21, y0, bus.back, top, SILL)
    fv.arch_lip(p, s * HW, bus.rear_axle, bus.wheel_r, bus.arch_r, SKIRT)


def _seal(p, s, run, half):
    """The black seal of a side window: its two faces and the reveal; the edge buried in the wall is left out."""
    y0, y1 = run
    def ring(grow, proud):
        x = s * (1.195 + proud)
        return [(x, y0 - grow, SILL - grow), (x, y1 + grow, SILL - grow), (x, y1 + grow, HEAD_Z + grow), (x, y0 - grow, HEAD_Z + grow)]
    outer, inner = ring(half, half), ring(-half, half)
    far, near = ring(half, -half), ring(-half, -half)
    middle = (s * 1.195, (y0 + y1) / 2, (SILL + HEAD_Z) / 2)
    for i in range(4):
        p.poly(fv.BLK, [outer[i - 1], outer[i], inner[i], inner[i - 1]], facing=(s, 0, 0))
        p.poly(fv.BLK, [far[i - 1], far[i], near[i], near[i - 1]], facing=(-s, 0, 0))
        p.poly(fv.BLK, [inner[i - 1], inner[i], near[i], near[i - 1]], toward=middle)


def _sash(p, s, y0, y1, state="whole"):
    """A sash window: black frame, the bar between its two sashes and the pane."""
    x = s * 1.195
    quad = [(x, y0, SILL), (x, y1, SILL), (x, y1, HEAD_Z), (x, y0, HEAD_Z)]
    _seal(p, s, (y0, y1), 0.019)
    fv.span(p, fv.BLK, s * 1.185, s * 1.21, y0, y1, 2.215, 2.25)
    pane = [(x - s * 0.005, y, z) for _, y, z in quad]
    if state == "jagged":
        _jag(p, pane, (s, 0, 0))
    elif state == "whole":
        p.poly(fv.GLASS, pane, facing=(s, 0, 0))


def _driver_window(p, s, y0, y1):
    """The driver's sliding window: a frame round two panes side by side, with the catch on the inner one."""
    x = s * 1.195
    quad = [(x, y0, SILL), (x, y1, SILL), (x, y1, HEAD_Z), (x, y0, HEAD_Z)]
    fv.frame(p, fv.BLK, quad, 0.045)
    mid = (y0 + y1) / 2
    fv.span(p, fv.BLK, s * 1.18, s * 1.212, mid - 0.025, mid + 0.025, SILL, HEAD_Z)
    fv.span(p, fv.TRIM, s * 1.165, s * 1.182, mid + 0.01, mid + 0.05, 2.14, 2.24)
    p.poly(fv.GLASS, [(x - s * 0.005, y, z) for _, y, z in quad], facing=(s, 0, 0))


def _pillars(p, bus, s, y0):
    driver = (DRIVER_WINDOW,) if s > 0 and not bus.van else ()
    edges = [y0] + [y for pair in driver + bus.windows for y in pair] + [bus.back]
    for a, b in zip(edges[::2], edges[1::2]):
        _wall(p, s, a, b, SILL, HEAD_Z)
    for a, b in driver:
        _driver_window(p, s, a, b)
    for n, (a, b) in enumerate(bus.windows):
        _sash(p, s, a, b, PANES.get((s, n), "whole") if bus.wrecked else "whole")


def _rails(p, bus, s, y0, y1):
    """Black rub rails at floor, seat and window line; the floor one breaks at a tall wheel arch."""
    x0, x1 = s * (HW - 0.002), s * (HW + 0.025)
    runs = [(y0, y1)]
    if bus.wheel_r + bus.arch_r > 0.91:
        half = math.sqrt((bus.arch_r + 0.04) ** 2 - (0.90 - bus.wheel_r) ** 2)
        runs = [(y0, bus.rear_axle - half), (bus.rear_axle + half, y1)]
    for a, b in runs:
        fv.span(p, RAIL, x0, x1, a, b, 0.90, 0.98)
    for z in (1.34, 1.70):
        fv.span(p, RAIL, x0, x1, y0, y1, z, z + 0.07)


def _side(p, bus, s):
    """The long walls behind the doors and the letter board over the windows."""
    y0 = bus.side_from[0] if s < 0 else bus.side_from[1]
    _lower_wall(p, bus, s, y0)
    _pillars(p, bus, s, y0)
    _wall(p, s, max(y0, bus.header[1]), bus.back, HEAD_Z, BAND_TOP)
    _rails(p, bus, s, y0 + (0.02 if s < 0 else 0.0), bus.back + 0.06)


def _long_front_walls(p, bus):
    """Beside the long bus's doors: the driver's window on the left, the post ahead of the entry door on the right."""
    y0, y1 = bus.door
    _wall(p, -1, bus.front, y0, DOOR_Z0, SILL)
    _wall(p, -1, bus.front, y0, SILL, HEAD_Z)
    _wall(p, -1, bus.header[1], y0, HEAD_Z, BAND_TOP)
    _wall(p, -1, y0, y1, DOOR_Z1 + 0.005, BAND_TOP)
    fv.span(p, RAIL, -HW - 0.025, -HW + 0.002, bus.front, y0 - 0.02, 1.34, 1.41)


def _van_front_walls(p, bus):
    """The short bus's corner posts under the raked windshield, and the walls round both doors."""
    y0, y1 = bus.door
    (_, sz), (ty, tz) = bus.screen
    for s in (-1, 1):
        low = _under(bus.front, y0, bus.front_axle, bus.wheel_r, bus.arch_r, 0.93, n=5)
        _across(p, s, low + [(y0, CAP_Z), (ty + 0.01, tz), (bus.front, sz)])
        fv.span(p, RAIL, s * (HW - 0.002), s * (HW + 0.025), bus.front, y0 - 0.02, 1.34, 1.41)
    _wall(p, -1, y0, y1, DOOR_Z1 + 0.005, BAND_TOP)
    _wall(p, -1, bus.header[1], y0, CAP_Z, BAND_TOP)
    _wall(p, 1, y0, bus.side_from[1], 2.705, BAND_TOP)
    _wall(p, 1, bus.header[1], y0, CAP_Z, BAND_TOP)
    _wall(p, 1, y0, bus.side_from[1], SKIRT, 0.615)


def _driver_door(p, bus):
    """The short bus driver's own door, hinged at its front edge."""
    y0, y1 = bus.door[0] + 0.005, bus.side_from[1] - 0.005
    role, pivot = "DriverDoor", (HW + 0.012, y0, 1.66)
    with p.part(role, pivot=pivot, kind=fv.HINGE, axis="z", limit=-75.0):
        fv.hinge(p, role, "z", pivot, 0.012, 1.90, (-0.7, 0.7), BODY)
        _wall(p, 1, y0, y1, 0.62, SILL)
        _wall(p, 1, y0, y1, HEAD_Z, 2.70)
        for a, b in ((y0, y0 + 0.08), (y1 - 0.08, y1)):
            _wall(p, 1, a, b, SILL, HEAD_Z)
        _sash(p, 1, y0 + 0.08, y1 - 0.08)
        for z, h in ((0.90, 0.08), (1.34, 0.07), (1.70, 0.07)):
            fv.span(p, RAIL, HW - 0.002, HW + 0.025, y0 + 0.02, y1, z, z + h)
        for x in (HW + 0.02, LINE_IN - 0.02):                                       # handle outside and in
            fv.span(p, fv.BLK, x - 0.022, x + 0.022, y1 - 0.20, y1 - 0.06, 1.50, 1.56)


# ===== roof =======================================================================================================================
def _roof_paint(i, count):
    """The two lowest segments of each shoulder are body colour, the crown is the roof's."""
    return BODY if min(i, count - 1 - i) < 2 else ROOF


def _face_marks(p, colour, a, b, run, marks):
    """The strip of roof from profile point a to b along `run`, with fv.inlay-style marks in (u, y) cut into its face."""
    def place(u, y):
        return (a[0] + (b[0] - a[0]) * u, y, a[1] + (b[1] - a[1]) * u)
    normal = (a[1] - b[1], 0.0, b[0] - a[0])
    whole = [(0.0, run[0]), (1.0, run[0]), (1.0, run[1]), (0.0, run[1])]
    fills = [(colour, whole, [outline for outline, _ in marks])] + [fill for _, found in marks for fill in found]
    for fill, outline, holes in fills:
        loops = [outline] + holes
        points = [q for loop in loops for q in loop]
        for tri in tessellate_polygon([[V((u, y, 0.0)) for u, y in loop] for loop in loops]):
            p.poly(fill, [place(*points[i]) for i in tri], facing=normal)


def _roof_patches(i, count):
    """Long strips of moss in the gutters and where the white crown starts, by strip of roof."""
    found = {0: [((-2.55, -0.90), 0.55, GREEN), ((1.70, 4.30), 0.45, GREEN)],
             count - 1: [((-0.60, 1.80), 0.60, GREEN), ((2.60, 4.45), 0.35, GREEN)],
             2: [((0.10, 2.60), 0.34, GREEN)], count - 3: [((-2.30, -0.20), 0.28, GREEN), ((3.10, 4.40), 0.50, ORANGE)]}
    marks = []
    for along, depth, colours in found.get(i, []):
        def place(y, d, far=i > count // 2):
            u = 0.01 + d
            return (1.0 - u if far else u), y
        marks.append(_creep(along, depth, along[0] + i, place, colours))
    return marks


def _rib(p, outer, raised, y0, y1):
    """A pressed rib over the roof: its top and its two sides."""
    for i in range(len(outer) - 1):
        colour = _roof_paint(i, len(outer) - 1)
        (xa, za), (xb, zb) = raised[i], raised[i + 1]
        p.poly(colour, [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], away_from=(0.0, (y0 + y1) / 2, 2.0))
        for y, way in ((y0, -1), (y1, 1)):
            p.poly(colour, [(outer[i][0], y, outer[i][1]), (outer[i + 1][0], y, outer[i + 1][1]), (xb, y, zb), (xa, y, za)],
                   facing=(0, way, 0))


def _ceiling(p, bus, lining):
    """The ceiling: its lining, a rib or two across it and two lamp panels on the crown."""
    y0, y1 = bus.header[1], bus.back
    for (xa, za), (xb, zb) in zip(lining, lining[1:]):
        p.poly(CEIL, [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], toward=(0.0, 0.0, 2.0))
    low = [(x * 0.99, z - 0.018) for x, z in lining]
    for y in bus.ribs[1:2] if bus.wrecked else bus.ribs[1:3]:
        for i in range(len(low) - 1):
            (xa, za), (xb, zb) = low[i], low[i + 1]
            p.poly(LINER, [(xa, y - 0.04, za), (xb, y - 0.04, zb), (xb, y + 0.04, zb), (xa, y + 0.04, za)], toward=(0.0, y, 2.0))
            for side, way in ((y - 0.04, -1), (y + 0.04, 1)):
                p.poly(LINER, [(xa, side, za), (xb, side, zb), (lining[i + 1][0], side, lining[i + 1][1]),
                               (lining[i][0], side, lining[i][1])], facing=(0, way, 0))
    for y in bus.lamps:
        _lined_box(p, fv.TRIM, (-0.17, y - 0.28, CEIL_Z - 0.022), (0.17, y + 0.28, CEIL_Z + 0.006), 2, -1, lining=CEIL_LAMP)


def _roof(p, bus):
    outer, inner = _both(ROOF_OUT), _both(ROOF_IN)
    count = len(outer) - 1
    run = (bus.header[1], bus.back)
    for i in range(count):
        _face_marks(p, _roof_paint(i, count), outer[i], outer[i + 1], run, _roof_patches(i, count) if bus.wrecked else [])
    _ceiling(p, bus, [(x * 0.995, z - 0.008) for x, z in inner])
    raised = [(x * 1.008, z + 0.012) for x, z in outer]
    for y in () if bus.wrecked else bus.ribs:                     # the pressed ribs are lost under the grime
        _rib(p, outer, raised, y - 0.025, y + 0.025)


def _hatch(p, n, y):
    y0, y1 = y - 0.33, y + 0.33
    for x0, x1, a, b in ((-0.37, -0.31, y0, y1), (0.31, 0.37, y0, y1), (-0.31, 0.31, y0, y0 + 0.06), (-0.31, 0.31, y1 - 0.06, y1)):
        fv.span(p, fv.TRIM, x0, x1, a, b, 3.30, 3.356)
    fv.span(p, fv.BLK, -0.31, 0.31, y0 + 0.06, y1 - 0.06, 3.30, 3.349)
    role, pivot = f"Hatch{n}", (0.0, y0, 3.372)
    with p.part(role, pivot=pivot, kind=fv.HINGE, axis="x", limit=40.0):
        fv.hinge(p, role, "x", pivot, 0.012, 0.56, (0.0,), fv.DARK)
        lib.block(p, fv.TRIM, (-0.355, y0, 3.36), (0.355, y1 - 0.01, 3.385), cut=0.03)
        fv.span(p, fv.BLK, -0.09, 0.09, y1 - 0.06, y1 + 0.01, 3.364, 3.378)


# ===== back =======================================================================================================================
def _back_piece(p, bus, x0, x1, z0, z1):
    _lined_box(p, BODY, (min(x0, x1), bus.back, z0), (max(x0, x1), bus.back + 0.06, z1), 1, -1)


def _back_wall(p, bus):
    end = bus.back + 0.06
    fv.span(p, BODY, -HW, HW, bus.back, end, SKIRT, FLOOR_Z - 0.001)
    for s in (-1, 1):
        _back_piece(p, bus, s * 0.40, s * 0.52, FLOOR_Z - 0.001, CAP_Z)
        _back_piece(p, bus, s * 1.08, s * HW, FLOOR_Z - 0.001, CAP_Z)
        for z0, z1 in ((FLOOR_Z - 0.001, SILL), (HEAD_Z, CAP_Z)):
            _back_piece(p, bus, s * 0.52, s * 1.08, z0, z1)
        quad = [(s * 0.52, end - 0.025, SILL), (s * 1.08, end - 0.025, SILL), (s * 1.08, end - 0.025, HEAD_Z),
                (s * 0.52, end - 0.025, HEAD_Z)]
        fv.frame(p, fv.BLK, quad, 0.04)
        if not (bus.wrecked and s > 0):
            p.poly(fv.GLASS, quad, facing=(0, 1, 0))
        fv.span(p, fv.BLK, s * 0.375, s * 0.43, bus.back - 0.01, bus.back + 0.001, FLOOR_Z, 2.77)          # jambs behind the door's seams
        for x, colour, z in ((0.95, LAMP_RED, 1.22), (0.70, LAMP_AMBER, 1.22), (0.95, fv.TRIM, 1.02)):
            fv.disc(p, colour, "y", (s * x, end + 0.014, z), 0.085, 6, 1, deep=0.02)
        fv.span(p, RAIL, s * 0.43, s * HW, end - 0.001, end + 0.022, 1.34, 1.41)
    fv.span(p, fv.BLK, -0.43, 0.43, bus.back - 0.01, bus.back + 0.001, 2.72, 2.77)
    _cap(p, end, bus.back)
    _warning_lamps(p, end, 1)


def _emergency_door(p, bus):
    y0, y1 = bus.back + 0.002, bus.back + 0.06
    role, pivot = "EmergencyDoor", (-0.40, y1 + 0.012, 1.85)
    with p.part(role, pivot=pivot, kind=fv.HINGE, axis="z", limit=95.0):
        fv.hinge(p, role, "z", pivot, 0.012, 1.60, (0.0,), BODY)
        x0, x1 = -0.396, 0.396
        for a, b, z0, z1 in ((x0, x1, FLOOR_Z, SILL - 0.25), (x0, x1, HEAD_Z, 2.745), (x0, -0.27, SILL - 0.25, HEAD_Z),
                             (0.27, x1, SILL - 0.25, HEAD_Z)):
            _lined_box(p, BODY, (a, y0, z0), (b, y1, z1), 1, -1)
        quad = [(-0.27, y1 - 0.02, SILL - 0.25), (0.27, y1 - 0.02, SILL - 0.25), (0.27, y1 - 0.02, HEAD_Z), (-0.27, y1 - 0.02, HEAD_Z)]
        fv.frame(p, fv.BLK, [(x, y + 0.005, z) for x, y, z in quad], 0.04)        # proud of the door's face
        p.poly(fv.GLASS, quad, facing=(0, 1, 0))
        fv.span(p, fv.BLK, 0.16, 0.36, y1, y1 + 0.03, 1.40, 1.46)                                       # the handle
        fv.span(p, RAIL, -0.38, 0.396, y1 - 0.001, y1 + 0.022, 1.34, 1.39)


# ===== entry door and steps =======================================================================================================
def _leaf(p, bus, role, hinge_y, other_y, limit):
    """One leaf of the entry door: yellow frame round two tall panes, hinged at its outer edge, lined inside."""
    pivot = (-HW - 0.012, hinge_y, (DOOR_Z0 + DOOR_Z1) / 2)
    lo, hi = sorted((hinge_y, other_y))
    x0, x1 = -HW, -HW + 0.038
    with _moving(p, bus, role, pivot, "z", limit):
        sag = -5.0 if bus.wrecked and role == "Door1" else 0.0                     # the free edge has dropped off its lower hinge
        fv.hinge(p, role, "z", pivot, 0.012, 2.10, (0.85,), BODY)
        with _turned(p, (x0, hinge_y, DOOR_Z1), "X", sag):
            _leaf_panel(p, x0, x1, lo, hi, bus.wrecked and role == "Door1")
            inward = math.copysign(1.0, hinge_y - other_y)                             # the rubber seal along the free edge
            fv.span(p, fv.BLK, x1 - 0.001, x1 + 0.007, other_y + 0.004 * inward, other_y + 0.026 * inward, DOOR_Z0 + 0.02,
                    DOOR_Z1 - 0.04)


def _leaf_panel(p, x0, x1, lo, hi, broken):
    for a, b in ((lo, lo + 0.07), (hi - 0.07, hi)):
        _lined_box(p, BODY, (x0, a, DOOR_Z0), (x1, b, DOOR_Z1), 0, 1)
    for z0, z1 in ((DOOR_Z0, 0.55), (1.34, 1.44), (DOOR_Z1 - 0.11, DOOR_Z1)):
        _lined_box(p, BODY, (x0, lo + 0.07, z0), (x1, hi - 0.07, z1), 0, 1)
    for n, (z0, z1) in enumerate(((0.55, 1.34), (1.44, DOOR_Z1 - 0.11))):
        x = x0 + 0.018
        quad = [(x, lo + 0.07, z0), (x, hi - 0.07, z0), (x, hi - 0.07, z1), (x, lo + 0.07, z1)]
        fv.frame(p, fv.BLK, quad, 0.028)
        if broken and n:
            _jag(p, quad, (-1, 0, 0))
        else:
            p.poly(fv.GLASS, quad, facing=(-1, 0, 0))


def _entry_door(p, bus):
    y0, y1 = bus.door
    mid = (y0 + y1) / 2
    _leaf(p, bus, "Door1", y0 + 0.003, mid - 0.002, 95.0)
    _leaf(p, bus, "Door2", y1 - 0.003, mid + 0.002, -95.0)
    for y in (y0, y1):
        fv.span(p, fv.BLK, -1.178, -1.166, y - 0.018, y + 0.018, DOOR_Z0 + 0.008, DOOR_Z1 + 0.017)
    fv.span(p, fv.BLK, -1.178, -1.166, y0, y1, DOOR_Z1 - 0.012, DOOR_Z1 + 0.016)
    fv.span(p, fv.BLK, -HW - 0.02, -1.16, y0 + 0.004, y1 - 0.004, 0.30, 0.368)


def _steps(p, bus):
    """Three treads from the door up to the floor, with their risers and the two sides of the well."""
    a, b = bus.door
    for x0, x1, z in ((-1.172, -0.94, 0.40), (-0.94, -0.72, 0.58), (-0.72, -0.50, 0.76)):
        fv.span(p, FLOOR, x0, x1, a, b, z - 0.045, z)
        fv.span(p, NOSING, x0 - 0.004, x0 + 0.035, a + 0.02, b - 0.02, z - 0.02, z + 0.004)
    for x, z0, z1 in ((-0.94, 0.39, 0.535), (-0.72, 0.57, 0.715), (-0.50, 0.75, 0.905)):
        fv.span(p, FLOOR, x - 0.012, x + 0.012, a, b, z0, z1)
    for y0, y1 in ((a - 0.02, a + 0.004), (b - 0.004, b + 0.02)):
        fv.span(p, LINER, -1.168, -0.49, y0, y1, 0.36, 0.94)


def _grab_rails(p, bus):
    """A rail up the step's rear side, from a post on the well's wall to the stanchion at the top step."""
    y = bus.door[1] + 0.01
    fv._rod(p, fv.TRIM, (-1.10, y, 0.92), (-1.10, y, 1.12), 0.035)
    fv._rod(p, fv.TRIM, (-1.10, y, 1.10), (-0.50, y, 1.95), 0.035)
    fv._rod(p, fv.TRIM, (-0.50, y, FLOOR_Z - 0.004), (-0.50, y, 3.26), 0.04)


# ===== cabin ======================================================================================================================
def _humped(bus):
    return bus.wheel_r + bus.arch_r > 0.91


def _well(bus):
    return bus.rear_axle - 0.65, bus.rear_axle + 0.65


def _floor(p, bus):
    a, b = _well(bus)
    d0, d1 = bus.door
    y0, y1 = bus.front, bus.back
    outer = [(y0, a), (b, y1)] if _humped(bus) else [(y0, y1)]
    right = [(y0, d0), (d1, a), (b, y1)] if _humped(bus) else [(y0, d0), (d1, y1)]
    for x0, x1, runs in ((-0.50, 0.62, [(y0, y1)]), (0.62, LINE_IN, outer), (-0.62, -0.50, [(y0, d0), (d1, y1)]), (-LINE_IN, -0.62, right)):
        for c, e in runs:
            fv.span(p, FLOOR, x0, x1, c, e, 0.90, FLOOR_Z)
    for x in (-0.15, -0.05, 0.05, 0.15):
        fv.span(p, RIB, x - 0.018, x + 0.018, bus.benches[0] - 0.4, bus.back - 0.02, FLOOR_Z - 0.002, FLOOR_Z + 0.008)


def _wheel_humps(p, bus):
    a, b = _well(bus)
    for s in (-1, 1):
        fv.span(p, FLOOR, s * 0.62, s * LINE_IN, a, b, 1.125, 1.155)
        fv.span(p, FLOOR, s * 0.62, s * 0.645, a, b, 0.90, 1.126)
        for y in (a, b - 0.025):
            fv.span(p, FLOOR, s * 0.645, s * LINE_IN, y, y + 0.025, 0.90, 1.126)


def _driver(p, bus):
    y, dash, wheel_y = bus.driver
    hip = (0.72, y, FLOOR_Z + fv.SEAT_DROP)
    with fv.tag(p, fv.CABIN_TAG):
        wall = bus.front
        if bus.van:                                             # the raked glass needs a shelf between the cowl and the dash
            wall = bus.front + 0.11
            fv.span(p, LINER, -LINE_IN, LINE_IN, bus.front - 0.001, wall + 0.005, 1.60, 1.621)
        fv.dashboard(p, LINE_IN, wall, dash, hip[2], -hip[0], bus.screen)
        fv.steering_wheel(p, (hip[0], wheel_y, hip[2] + 0.33), 0.23, (hip[0], dash - 0.02, hip[2] + 0.17))
        fv.pedals(p, hip[0], bus.front, FLOOR_Z)
        fv.bucket_seat(p, hip, FLOOR_Z, 0.60, 0.92, width=0.50)
    _seat_mark(p, bus, 1, hip)


def _seat_mark(p, bus, n, hip):
    fv.seat_mark(p, n, tuple(_leant(hip)) if bus.wrecked else hip)


def _barrier(p, x0, x1, y):
    """A padded partition on two posts in front of the first bench."""
    lib.prism(p, SEAT, lib.chamfered((x0 + x1) / 2, 1.66, (x1 - x0) / 2, 0.36, 0.08), y - 0.025, y + 0.025, plane="y")
    for x in (x0 + 0.06, x1 - 0.06):
        fv._rod(p, fv.TRIM, (x, y, FLOOR_Z - 0.005), (x, y, 1.34), 0.03)


def _cushion(p, x0, x1, y):
    seat = HIP_Z - fv.CUSHION_DROP
    top = [(y - 0.20, seat), (y + 0.20, seat)]
    fv.prism(p, SEAT, [(y - 0.24, seat - 0.11), (y - 0.25, seat - 0.02), *top, (y + 0.20, seat - 0.11)], x0, x1)


def _bench_back(p, x0, x1, y, top):
    """A padded back 0.10 thick, leaning, with a rounded top edge."""
    seat = HIP_Z - fv.CUSHION_DROP
    fv.prism(p, SEAT, [(y + 0.15, seat - 0.09), (y + 0.258, seat - 0.09), (y + 0.385, top - 0.05), (y + 0.362, top),
                       (y + 0.305, top - 0.005), (y + 0.274, top - 0.055)], x0, x1)


def _torn_back(p, x0, x1, s, y):
    """A back with its outer top corner ripped away, the foam showing."""
    top = FLOOR_Z + 1.10
    mid = (x0 + x1) / 2
    aisle, wall = ((x0, mid), (mid, x1)) if s > 0 else ((mid, x1), (x0, mid))
    _bench_back(p, *aisle, y, top)
    _bench_back(p, *wall, y, top - 0.22)
    lo, hi = wall
    tuft = [(lo, top - 0.232), (hi, top - 0.232), (lo + (hi - lo) * 0.7, top - 0.13), (lo + (hi - lo) * 0.45, top - 0.19),
            (lo + (hi - lo) * 0.2, top - 0.09)]                                   # its base is sunk in what is left of the back
    lib.prism(p, FOAM, tuft, y + 0.31, y + 0.35, plane="y")


def _bench(p, s, y, state=""):
    """One two-place bench: cushion, a high back, two legs at the aisle and a cross rail to the wall rail."""
    x0, x1 = sorted((s * AISLE_HALF, s * BENCH_END))
    seat = HIP_Z - fv.CUSHION_DROP
    if state == "seatless":
        fv.span(p, FOAM, x0 + 0.1, x1 - 0.3, y - 0.05, y + 0.14, seat - 0.115, seat - 0.09)
        for dy in (-0.21, 0.17):
            fv.span(p, fv.DARK, x0, x1, y + dy - 0.02, y + dy + 0.02, seat - 0.135, seat - 0.085)
    else:
        _cushion(p, x0, x1, y)
    if state == "torn":
        _torn_back(p, x0 + 0.004, x1 - 0.004, s, y)
    else:
        _bench_back(p, x0 + 0.004, x1 - 0.004, y, FLOOR_Z + 1.10)
    leg = s * (AISLE_HALF + 0.05)
    for dy in (-0.19, 0.17):
        fv._rod(p, fv.DARK, (leg, y + dy, FLOOR_Z - 0.004), (leg, y + dy, seat - 0.10), 0.035)
    fv.span(p, fv.DARK, s * (AISLE_HALF + 0.03), s * (BENCH_END + 0.01), y - 0.02, y + 0.03, seat - 0.15, seat - 0.108)


def _bench_at(p, bus, row, s, y):
    state = ""
    if bus.wrecked and (row, s) == TIPPED:
        with _turned(p, (0.0, y + 0.17, FLOOR_Z), "X", -19.0):
            _bench(p, s, y)
        return
    if bus.wrecked:
        state = {TORN_SEAT: "seatless", TORN_BACK: "torn"}.get((row, s), "")
    _bench(p, s, y, state)


def _benches(p, bus):
    number = 2
    first, pitch, rows = bus.benches
    seat = HIP_Z - fv.CUSHION_DROP
    for s in (-1, 1):                                                             # the rail along each wall that the benches bolt to
        fv.span(p, fv.DARK, s * (BENCH_END - 0.008), s * (LINE_IN + 0.002), first - 0.15, first + pitch * (rows - 1) + 0.22,
                seat - 0.155, seat - 0.105)
    for k in range(rows):
        y = first + pitch * k
        for s in (1, -1):
            _bench_at(p, bus, k, s, y)
            for x in (AISLE_HALF + 0.22, AISLE_HALF + 0.66):
                _seat_mark(p, bus, number, (s * x, y, HIP_Z))
                number += 1


def _litter(p, bus):
    """The torn-off cushion in the aisle, dead leaves and dirt on the floor and the steps."""
    y = bus.benches[0] + bus.benches[1] * 4 + 0.35
    with _turned(p, (0.0, y, FLOOR_Z + 0.06), "Y", 7.0):
        lib.block(p, SEAT, (-0.20, y - 0.42, FLOOR_Z + 0.012), (0.20, y + 0.42, FLOOR_Z + 0.11), cut=0.03)
    for k in range(14):
        x = 0.95 * math.sin(k * 7.3 + 1.0)
        if abs(x) < 0.24:                                        # clear of the floor's ribs, so that it lies on the floor
            x += math.copysign(0.27, x)
        at_y = bus.front + 0.5 + (bus.back - bus.front - 0.7) * ((k * 0.381) % 1.0)
        if x < -0.45 and at_y < bus.door[1] + 0.05:
            x = -x
        if abs(x) > 0.55 and _humped(bus) and abs(at_y - bus.rear_axle) < 0.75:
            x *= 0.55                                            # not under a wheel hump
        a, r = k * 1.9, 0.045 + 0.02 * (k % 3)
        corners = ((0.0, 1.0), (2.4, 0.6), (3.9, 0.6))
        leaf = [(x + r * math.cos(a + turn) * long, at_y + r * math.sin(a + turn) * long) for turn, long in corners]
        p.poly((RUST_DEEP, DIRT, MOSS)[k % 3], [(u, v, FLOOR_Z + 0.0015) for u, v in leaf], facing=(0, 0, 1))
    for n, z in enumerate((0.4015, 0.5815, 0.7615)):
        cx, cy = -1.04 + 0.22 * n, bus.door[0] + 0.25 + 0.2 * n
        p.poly(DIRT, [(cx + 0.09 * math.cos(k), cy + 0.16 * math.sin(k), z) for k in (0.0, 1.1, 2.2, 3.3, 4.4, 5.4)], facing=(0, 0, 1))


def _cabin(p, bus):
    _floor(p, bus)
    if _humped(bus):
        _wheel_humps(p, bus)
    _steps(p, bus)
    _grab_rails(p, bus)
    _driver(p, bus)
    screen_y = bus.benches[0] - 0.42
    _barrier(p, 0.28, LINE_IN, screen_y)
    _barrier(p, -LINE_IN, -0.50, screen_y - 0.02)
    _benches(p, bus)
    if bus.wrecked:
        _litter(p, bus)


# ===== stop arm ===================================================================================================================
def _hand(y, z):
    """The outline of an open hand centred near (y, z)."""
    shape = [(-0.055, -0.13), (0.055, -0.13), (0.07, -0.04), (0.072, 0.075), (0.045, 0.078), (0.042, 0.005), (0.032, 0.005),
             (0.032, 0.115), (0.008, 0.118), (0.006, 0.01), (-0.004, 0.01), (-0.004, 0.13), (-0.028, 0.128), (-0.03, 0.01),
             (-0.04, 0.008), (-0.042, 0.095), (-0.065, 0.092), (-0.07, -0.01), (-0.115, 0.025), (-0.128, 0.0), (-0.075, -0.075)]
    return [(y + a, z + b) for a, b in shape]


def _stop_sign(p, x0, x1, y, z):
    """A red octagon with a white border and a white hand on both faces, flush."""
    outer = [(y + 0.25 * math.cos(math.radians(22.5 + 45 * k)), z + 0.25 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    inner = [(y + (a - y) * 0.84, z + (b - z) * 0.84) for a, b in outer]
    hand = _hand(y + 0.012, z)
    for way, x in ((1, x1), (-1, x0)):
        fv._cut(p, STOP_WHITE, way, x, [outer, inner])
        fv._cut(p, STOP_RED, way, x, [inner, hand])
        fv._cut(p, STOP_WHITE, way, x, [hand])
    for (ya, za), (yb, zb) in zip(outer, outer[1:] + outer[:1]):
        p.poly(STOP_WHITE, [(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], away_from=((x0 + x1) / 2, y, z))


def _stop_arm(p, bus):
    y, z = bus.stop_y, 1.55
    pivot = (HW + 0.05, y, z)
    for dz in (-0.14, 0.14):
        fv.span(p, fv.BLK, HW - 0.002, HW + 0.05, y - 0.04, y + 0.02, z + dz - 0.025, z + dz + 0.025)
    with _moving(p, bus, "StopArm", pivot, "z", -90.0):
        fv.hinge(p, "StopArm", "z", pivot, 0.012, 0.38, (0.14,) if bus.wrecked else (-0.14, 0.14), fv.DARK)
        with _turned(p, pivot, "X", -20.0 if bus.wrecked else 0.0):                 # it sags on its arms
            for dz in (-0.09, 0.09):
                fv.span(p, fv.BLK, HW + 0.042, HW + 0.056, y, y + 0.22, z + dz - 0.018, z + dz + 0.018)
            _stop_sign(p, HW + 0.04, HW + 0.058, y + 0.43, z)


# ===== the buses ==================================================================================================================
def _build(bus):
    p = lib.Prop(bus.name)
    fv.FACTS.setdefault(bus.name, {})
    _chassis(p, bus)
    _wheels(p, bus)
    _tank_and_boxes(p, bus)
    _bumpers(p, bus)
    (_van_nose if bus.van else _long_nose)(p, bus)
    _front(p, bus)
    (_van_front_walls if bus.van else _long_front_walls)(p, bus)
    for s in (-1, 1):
        _side(p, bus, s)
    if bus.van:
        _driver_door(p, bus)
    _roof(p, bus)
    for n, y in enumerate(bus.hatches, 1):
        _hatch(p, n, y)
    _back_wall(p, bus)
    _emergency_door(p, bus)
    _entry_door(p, bus)
    _cabin(p, bus)
    _stop_arm(p, bus)
    fv.cull_buried(p)
    if bus.wrecked:
        _weather(p, bus)
        _settle(p)
    fv.FACTS[bus.name][fv.CEILING] = CEIL_Z
    return p


def _settle(p):
    """Let the whole bus down on its flat tires: the body after it is joined, the moving parts as they are built."""
    rot, low = _lean()

    def lower(obj):
        for v in obj.data.vertices:
            v.co = rot @ v.co - V((0.0, 0.0, low))
    p.post, p.settled = lower, (rot, low)


@piece("SchoolBus")
def school_bus():
    return _build(LONG)


@piece("ShortBus")
def short_bus():
    return _build(SHORT)


@piece("AbandonedBus")
def abandoned_bus():
    return _build(ABANDONED)


if __name__ == "__main__":
    lib.run(PIECES, "School")
