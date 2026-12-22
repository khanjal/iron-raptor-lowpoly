"""Boards, screens, projectors, globes and maps of a classroom.

Run:  blender --python art/scripts/school_boards.py
Sizes are in docs/assets/briefs/school.md. A wall piece: its back is at y = 0 and the origin is the middle of the board.

Blackboard_01 (2.44 x 0.10 x 1.22)
  frame      oak, 6 cm wide, chamfered                                   back on the wall
  slate      inlaid 1.4 cm behind the frame's front; drawings in it        inside the frame
  tray       oak ledge with a lip under the bottom rail                   on the frame, 10 cm out from the wall
  chalk      five sticks (white, yellow, pink) and a felt eraser          lying in the tray

The rest, each a list of part, size and what it touches, is in the docstring of its builder. Wall pieces have their back at y = 0 and the
origin in the middle; the floor pieces (turnover board, cart, globes, map stand) stand on z = 0; the ceiling projector hangs from z = 0.
"""

import sys
from math import cos, log, pi, radians, sin, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as school
from mathutils import Matrix, Vector, geometry

WOOD, SLATE, CHALK, YELLOW, PINK = "wood_light", "roof_green", "paint_white", "paint_yellow", "pink"
FELT, BACKING = "fabric_grey", "fabric_blue"

# colours and words used in several places
C_AFRICA = "africa"
C_ALIEN_VIOLET = "alien_violet"
C_BLACK = "black"
C_CLOTH_RED = "cloth_red"
C_EUROPE = "europe"
C_FOOD_ORANGE = "food_orange"
C_GLOW_CYAN = "glow_cyan"
C_GLOW_GREEN = "glow_green"
C_GLOW_WHITE = "glow_white"
C_LABEL_BLUE = "label_blue"
C_LABEL_RED = "label_red"
C_LEATHER_BROWN = "leather_brown"
C_METAL_DARK = "metal_dark"
C_METAL_GALV = "metal_galv"
C_OCEANIA = "oceania"
C_OFFICE_DARK = "office_dark"
C_OFFICE_GREY = "office_grey"
C_PAINT_WHITE = "paint_white"
C_PAINT_YELLOW = "paint_yellow"
C_PLANT_GREEN = "plant_green"
C_PORCELAIN = "porcelain"
C_RUBBER = "rubber"
C_STRAW = "straw"
C_TERRACOTTA = "terracotta"
C_TILE_BLUE = "tile_blue"
C_WATER_BLUE = "water_blue"
C_WOOD_DARK = "wood_dark"
C_WOOD_LIGHT = "wood_light"

PIECES, piece = school.registry()


def _sun(cx, cz, radius):
    marks = school.ring_marks(YELLOW, (cx, cz), (radius, radius), SLATE, width=0.016, n=10)
    for k in range(8):
        a = 2 * pi * k / 8 + pi / 16
        way = (cos(a), sin(a))
        marks.append((YELLOW, school.line((cx + way[0] * radius * 1.35, cz + way[1] * radius * 1.35),
                                          (cx + way[0] * radius * 1.95, cz + way[1] * radius * 1.95), 0.016)))
    return marks


def _triangle(cx, cz, size):
    a, b, c = (cx - size, cz), (cx + size, cz), (cx - size, cz + size * 1.25)
    marks = [(CHALK, school.line(u, v)) for u, v in ((a, b), (b, c), (c, a))]
    corner = 0.055
    marks.append((CHALK, school.stroke([(a[0] + corner, a[1]), (a[0] + corner, a[1] + corner), (a[0], a[1] + corner)], 0.009)))
    return marks


def _dots(cx, cz, count):
    """A group of `count` chalk dots in a row, the sums the class counts."""
    return [(CHALK, school.dot(cx + (k - (count - 1) / 2) * 0.052, cz, 0.017)) for k in range(count)]


def _sum(left, z, first, second):
    """first + second = first + second, in dots."""
    marks, x = [], left
    for count, sign in ((first, "+"), (second, "="), (first + second, "")):
        x += count * 0.026
        marks += _dots(x, z, count)
        x += count * 0.026 + 0.045
        if sign == "+":
            marks += [(CHALK, school.line((x - 0.028, z), (x + 0.028, z))), (CHALK, school.line((x, z - 0.028), (x, z + 0.028)))]
        elif sign:
            marks += [(CHALK, school.line((x - 0.028, z + dz), (x + 0.028, z + dz))) for dz in (-0.014, 0.014)]
        x += 0.075
    return marks


def _saucer(cx, cz):
    """A little flying saucer with three beams: a dome, a flat disc with lights and dashes under it."""
    dome = [(cx + 0.085 * cos(pi * k / 6), cz + 0.02 + 0.085 * sin(pi * k / 6)) for k in range(7)]
    marks = [(CHALK, school.stroke(dome))]
    marks += school.ring_marks(CHALK, (cx, cz), (0.19, 0.052), SLATE, width=0.013, n=10)
    marks += [(PINK, school.dot(cx + dx, cz, 0.014)) for dx in (-0.1, 0.0, 0.1)]
    for dx in (-0.09, 0.0, 0.09):
        marks.append((YELLOW, school.line((cx + dx, cz - 0.085), (cx + dx * 1.5, cz - 0.16), 0.011)))
    return marks


def _scribbles(left, z, lengths):
    """Lines of "writing": wavy strokes, no letters."""
    marks, x = [], left
    for length in lengths:
        steps = max(2, int(length / 0.045))
        pts = [(x + length * k / steps, z + (0.013 if k % 2 else -0.013)) for k in range(steps + 1)]
        marks.append((CHALK, school.stroke(pts, 0.009)))
        x += length + 0.06
    return marks


def _drawings():
    marks = _sun(-0.85, 0.24, 0.09)
    marks += _triangle(-0.1, 0.11, 0.2)
    marks += _sum(-1.04, -0.14, 2, 3)
    marks += _sum(-1.04, -0.29, 4, 1)
    marks += _saucer(0.68, 0.23)
    marks += _scribbles(0.28, -0.12, (0.19, 0.11, 0.27))
    marks += _scribbles(0.28, -0.24, (0.12, 0.23, 0.1))
    marks.append((YELLOW, school.line((0.27, -0.33), (0.92, -0.325), 0.014)))
    return marks


def _tray(p, width, z_top):
    """The ledge under the board, from the wall out to y = -0.10, with a raised lip."""
    x = width / 2 - 0.03
    school.block(p, WOOD, (-x, -0.096, z_top - 0.028), (x, -0.006, z_top), cut=0.006)
    school.block(p, WOOD, (-x + 0.004, -0.1, z_top - 0.022), (x - 0.004, -0.087, z_top + 0.016), cut=0.004)


def _chalk(p, colour, x, z, length, y=-0.062):
    school.kit.disc(p, colour, (x, y, z + 0.014), 0.014, length, n=6, axis="x")


@piece("Blackboard01")
def blackboard():
    p = school.Prop("SL_Blackboard_01")
    width, height, depth = 2.44, 1.22, 0.036
    school.board(p, WOOD, SLATE, (width, height), _drawings(), depth=depth, border=0.06)
    tray_top = -height / 2 + 0.004
    _tray(p, width, tray_top)
    for colour, x, length in ((CHALK, -0.62, 0.09), (CHALK, -0.49, 0.055), (YELLOW, -0.36, 0.085), (PINK, -0.22, 0.07),
                              (CHALK, 0.16, 0.08)):
        _chalk(p, colour, x, tray_top, length)
    school.block(p, FELT, (0.45, -0.084, tray_top - 0.001), (0.62, -0.038, tray_top + 0.024), cut=0.006)
    school.block(p, BACKING, (0.448, -0.086, tray_top + 0.023), (0.622, -0.036, tray_top + 0.05), cut=0.01)
    return p


# ---- geography: outlines as (longitude, latitude) degrees -----------------------------------------------------------------------

NORTH_AMERICA = ((-168, 66), (-162, 70), (-141, 70), (-120, 70), (-105, 68), (-95, 69), (-85, 69), (-81, 67), (-92, 62), (-94, 58),
                 (-82, 55), (-79, 52), (-77, 62), (-65, 60), (-56, 52), (-66, 45), (-70, 42), (-76, 36), (-81, 31), (-80, 25),
                 (-83, 29), (-90, 30), (-97, 28), (-97, 21), (-91, 19), (-87, 21), (-88, 16), (-83, 11), (-78, 8), (-83, 8),
                 (-95, 16), (-105, 20), (-110, 24), (-117, 32), (-124, 40), (-124, 48), (-135, 57), (-152, 60), (-165, 55),
                 (-158, 59), (-167, 61))
SOUTH_AMERICA = ((-78, 8), (-72, 12), (-61, 10), (-51, 4), (-50, 0), (-35, -6), (-39, -14), (-41, -22), (-48, -26), (-57, -36),
                 (-65, -41), (-68, -52), (-74, -52), (-72, -38), (-71, -30), (-70, -18), (-76, -14), (-81, -5), (-78, 2))
GREENLAND = ((-72, 77), (-60, 80), (-32, 80), (-18, 76), (-22, 70), (-42, 60), (-50, 64), (-54, 70))
AFRICA = ((-17, 15), (-17, 21), (-10, 30), (-6, 36), (10, 37), (19, 30), (32, 31), (34, 28), (43, 12), (51, 12), (40, -3), (40, -15),
          (35, -24), (27, -34), (18, -34), (12, -18), (9, -1), (9, 4), (-8, 4), (-13, 9))
MADAGASCAR = ((44, -25), (47, -25), (50, -16), (49, -12), (44, -17))
EUROPE = ((-9, 37), (-9, 43), (-2, 44), (-5, 48), (2, 51), (8, 54), (8, 57), (11, 54), (19, 55), (22, 59), (29, 60), (22, 61),
          (25, 66), (18, 63), (18, 59), (13, 55), (11, 59), (5, 59), (5, 62), (14, 68), (26, 71), (40, 68), (60, 69), (60, 55),
          (50, 46), (40, 44), (30, 46), (28, 41), (23, 37), (19, 40), (13, 45), (18, 40), (16, 38), (8, 44), (3, 43), (-1, 38),
          (-6, 36))
ASIA = ((60, 69), (75, 73), (105, 77), (140, 73), (160, 70), (179, 68), (179, 65), (163, 60), (156, 51), (156, 58), (142, 59),
        (135, 54), (141, 48), (129, 42), (129, 35), (126, 35), (124, 40), (118, 39), (122, 31), (110, 20), (108, 16), (109, 11),
        (105, 9), (100, 13), (104, 1), (98, 8), (95, 16), (90, 22), (80, 15), (77, 8), (73, 19), (67, 25), (57, 25), (48, 30),
        (56, 25), (59, 22), (52, 16), (43, 13), (35, 28), (36, 36), (27, 37), (28, 41), (40, 44), (50, 46), (60, 55))
BRITAIN = ((-5, 50), (1, 51), (1, 53), (-2, 56), (-2, 58), (-6, 58), (-5, 55), (-3, 54), (-5, 52))
JAPAN = ((130, 31), (135, 34), (140, 35), (142, 40), (145, 44), (140, 43), (139, 38), (132, 34))
SUMATRA = ((95, 5), (101, 2), (106, -6), (101, -4))
BORNEO = ((109, 1), (117, 7), (119, 1), (115, -4), (110, -2))
NEW_GUINEA = ((131, -1), (138, -2), (146, -6), (150, -10), (141, -9), (137, -5))
AUSTRALIA = ((114, -22), (122, -17), (130, -12), (137, -12), (136, -16), (141, -17), (142, -11), (146, -19), (153, -28), (150, -37),
             (141, -38), (136, -35), (129, -32), (115, -34))
NEW_ZEALAND = ((173, -35), (178, -38), (175, -41), (170, -46), (167, -45), (173, -41))
ANTARCTICA = ((-180, -78), (-150, -76), (-120, -73), (-75, -72), (-62, -64), (-57, -64), (-60, -75), (-35, -78), (-10, -70),
              (30, -69), (70, -68), (100, -66), (140, -67), (165, -71), (180, -78), (180, -90), (-180, -90))

LANDS = {"na": (NORTH_AMERICA, GREENLAND), "sa": (SOUTH_AMERICA,), C_EUROPE: (EUROPE, BRITAIN), "asia": (ASIA, JAPAN, SUMATRA, BORNEO),
         C_AFRICA: (AFRICA, MADAGASCAR), C_OCEANIA: (AUSTRALIA, NEW_GUINEA, NEW_ZEALAND), "ice": (ANTARCTICA,)}


def _land_marks(colours, place):
    """(colour, outline) for every land mass, each point put where `place(lon, lat)` says; `colours` maps the keys of LANDS."""
    return [(colours[key], [place(*pt) for pt in outline]) for key, outlines in LANDS.items() for outline in outlines]


# ---- flat maps and paper --------------------------------------------------------------------------------------------------------

def _miller(lat):
    lat = max(min(lat, 82), -80)
    return 1.25 * log(tan(pi / 4 + 0.4 * radians(lat)))


def _world(width, middle_x, middle_z):
    """The Miller projection of a world `width` wide centred on (middle_x, middle_z), as a function of (lon, lat)."""
    scale = width / (2 * pi)
    return lambda lon, lat: (middle_x + radians(lon) * scale, middle_z + (_miller(lat) - _miller(1.0)) * scale)


def _rect(x0, x1, z0, z1, cut=0.006):
    return school.kit.rrect(x0, x1, z0, z1, cut, seg=1)


def _sheet(p, colour, span, y, marks, thick=0.004):
    """A thin sheet of paper across (x0, x1, z0, z1), its face at y, with its print cut into it, and a plain back behind it."""
    school.kit.painted(p, colour, _rect(*span), marks, lambda u, v: (u, y, v), (0, -1, 0))
    school.block(p, colour, (span[0] + 0.002, y + 0.001, span[2] + 0.002), (span[1] - 0.002, y + thick, span[3] - 0.002))


def _rod(p, colour, half, at, radius, n=10):
    """A round bar along x, `half` long each way from the middle, through (y, z)."""
    school.kit.disc(p, colour, (0, at[0], at[1]), radius, half * 2, n=n, axis="x")


def _roller_case(p, colour, ends, half, y, z, radius):
    """A tube that holds a rolled sheet, its two end caps and the brackets that hold it to the wall at y = 0."""
    _rod(p, colour, half, (y, z), radius)
    for s in (-1, 1):
        school.kit.disc(p, ends, (s * (half + 0.008), y, z), radius * 1.14, 0.02, n=10, axis="x")
        school.block(p, ends, (s * (half - 0.06) - 0.02, y + radius * 0.6, z - radius * 0.5),
                     (s * (half - 0.06) + 0.02, 0.0, z + radius * 0.75), cut=0.004)


def _pull_ring(p, colour, at, radius=0.022):
    """A cord and a ring hanging from a bar at `at` (x, y, z of the bar's underside)."""
    x, y, z = at
    lib_sweep(p, colour, [(x, y, z + 0.004), (x, y, z - 0.022)], 0.0035, n=5)
    pts = [(x + radius * cos(2 * pi * k / 10), y, z - 0.02 - radius + radius * sin(2 * pi * k / 10)) for k in range(10)]
    lib_sweep(p, colour, pts, 0.0045, n=5, closed=True)


def lib_sweep(p, colour, points, radius, n=6, closed=False):
    school.lib.sweep(p, colour, points, radius, n=n, closed=closed)


# ---- the long and the turnover blackboards --------------------------------------------------------------------------------------

HAZE, REMNANT = "pine", "siding_green"
STEEL, IRON, ALU = C_METAL_GALV, C_METAL_DARK, C_METAL_GALV


def _swipes(cx, turn):
    """The zigzag one eraser leaves on a panel: straight bands an eraser wide, slightly arced, joined at their turns."""
    ends = ((-0.43, 0.37), (0.42, 0.21), (-0.42, 0.03), (0.43, -0.12), (-0.36, -0.33))
    marks = []
    for k, (a, b) in enumerate(zip(ends, ends[1:])):
        first, last = (cx + a[0], a[1] + 0.012 * turn), (cx + b[0], b[1] - 0.012 * turn)
        middle = ((first[0] + last[0]) / 2, (first[1] + last[1]) / 2 + (0.025 if k % 2 else 0.035))
        marks.append((HAZE, school.stroke([first, middle, last], 0.128)))
    return marks


def _smears():
    marks = []
    for k, cx in enumerate((-1.19, 0.0, 1.19)):
        marks += _swipes(cx, k - 1)
    # what the eraser missed: the foot and one side of a triangle, a few dashes of a sun, a line of writing
    faint = (((-0.34, -0.2), (-0.11, -0.2)), ((-0.03, -0.2), (0.12, -0.2)), ((-0.34, -0.2), (-0.21, -0.05)),
             ((-0.16, 0.01), (-0.11, 0.07)), ((-1.45, 0.25), (-1.38, 0.28)), ((-1.33, 0.3), (-1.26, 0.28)),
             ((1.02, -0.02), (1.1, 0.0)), ((1.15, -0.02), (1.29, 0.0)))
    marks += [(REMNANT, school.line(a, b, 0.009)) for a, b in faint]
    marks += [(CHALK, school.line((0.66, -0.45), (0.82, -0.44), 0.008)), (YELLOW, school.dot(1.58, 0.45, 0.014))]
    return marks


def _map_rail(p, width, z):
    """The aluminium strip along the top rail with its sliding clips, each a jaw with a hanging hook."""
    half = width / 2 - 0.03
    school.block(p, ALU, (-half, -0.049, z - 0.016), (half, -0.034, z + 0.016), cut=0.004)
    for x in (-1.4, -0.7, 0.0, 0.7, 1.4):
        school.block(p, IRON, (x - 0.02, -0.056, z - 0.035), (x + 0.02, -0.046, z + 0.012), cut=0.003)
        lib_sweep(p, ALU, [(x, -0.052, z - 0.032), (x, -0.052, z - 0.065), (x, -0.062, z - 0.067), (x, -0.065, z - 0.052)],
                  0.0038, n=5)


@piece("Blackboard02")
def long_blackboard():
    """SL_Blackboard_02 (3.66 x 0.10 x 1.22): oak frame on the wall; wiped slate with eraser swipes, inlaid in the frame; two oak
    dividers make three panels; an aluminium map rail with five clips on the top rail; a tray with chalk and two erasers."""
    p = school.Prop("SL_Blackboard_02")
    width, height = 3.66, 1.22
    school.board(p, WOOD, SLATE, (width, height), _smears(), depth=0.036, border=0.06)
    for x in (-0.61, 0.61):
        school.block(p, WOOD, (x - 0.018, -0.033, -height / 2 + 0.054), (x + 0.018, -0.02, height / 2 - 0.054), cut=0.003)
    _map_rail(p, width, height / 2 - 0.028)
    tray_top = -height / 2 + 0.004
    _tray(p, width, tray_top)
    for colour, x, length in ((CHALK, -1.3, 0.08), (CHALK, -1.17, 0.045), (YELLOW, 0.1, 0.07), (CHALK, 0.24, 0.09)):
        _chalk(p, colour, x, tray_top, length)
    for x in (-0.62, 1.12):
        _eraser(p, x, tray_top)
    return p


def _eraser(p, x, z, felt=FELT, back=BACKING):
    """A felt eraser lying in a tray whose top is z, its left end at x."""
    school.block(p, felt, (x, -0.084, z - 0.001), (x + 0.17, -0.038, z + 0.024), cut=0.006)
    school.block(p, back, (x - 0.002, -0.086, z + 0.023), (x + 0.172, -0.036, z + 0.05), cut=0.01)


def _turn_face(p, side, marks):
    """One writing face of the turnover board; side -1 is the front, +1 the back (drawn mirrored so it reads from behind)."""
    outline = _rect(-0.752, 0.752, 1.25 - 0.447, 1.25 + 0.447, 0.004)
    flipped = [(colour, [(-side * u, v + 1.25) for u, v in shape]) for colour, shape in marks]
    school.kit.painted(p, SLATE, outline, flipped, lambda u, v: (u, side * 0.008, v), (0, side, 0))


def _turn_front():
    marks = _sun(-0.48, 0.17, 0.08) + _triangle(0.05, 0.03, 0.19) + _sum(-0.62, -0.22, 3, 2)
    return marks + _scribbles(0.34, 0.22, (0.14, 0.1)) + _scribbles(0.34, 0.1, (0.21,)) + _saucer(0.46, -0.2)


def _turn_back():
    """The other side: axes with a rising line, a circle cut in quarters and a house."""
    marks = [(CHALK, school.stroke([(-0.62, 0.3), (-0.62, -0.28), (-0.1, -0.28)])),
             (YELLOW, school.stroke([(-0.58, -0.22), (-0.46, -0.06), (-0.36, -0.12), (-0.26, 0.12), (-0.15, 0.26)], 0.014))]
    marks += school.ring_marks(CHALK, (0.19, 0.05), (0.17, 0.17), SLATE, width=0.014, n=14)
    marks += [(CHALK, school.line((0.02, 0.05), (0.36, 0.05))), (CHALK, school.line((0.19, -0.12), (0.19, 0.22)))]
    marks.append((PINK, [(0.2, 0.06), (0.34, 0.06), (0.29, 0.16), (0.2, 0.2)]))
    marks += [(CHALK, school.stroke([(0.46, 0.0), (0.46, -0.24), (0.68, -0.24), (0.68, 0.0)])),
              (CHALK, school.stroke([(0.43, -0.01), (0.57, 0.13), (0.71, -0.01)]))]
    return marks


def _turn_stand(p):
    """Two steel uprights on their feet with casters, a stretcher, the pivot pins and knobs, and the chalk tray."""
    for s in (-1, 1):
        x = s * 0.87
        school.block(p, STEEL, (x - 0.022, -0.022, 0.12), (x + 0.022, 0.022, 1.83), cut=0.008)
        school.block(p, IRON, (x - 0.028, -0.028, 1.82), (x + 0.028, 0.028, 1.85), cut=0.01)
        school.block(p, STEEL, (x - 0.026, -0.275, 0.108), (x + 0.026, 0.275, 0.148), cut=0.01)
        for y in (-0.245, 0.245):
            school.caster(p, x, y, 0.111, radius=0.044, yaw=90.0)
        school.kit.disc(p, STEEL, (s * 0.83, 0, 1.25), 0.016, 0.05, n=8, axis="x")
        school.kit.disc(p, IRON, (s * 0.9, 0, 1.25), 0.04, 0.022, n=10, axis="x")
        lib_sweep(p, STEEL, [(x, 0, 0.66), (s * 0.82, -0.055, 0.66)], 0.012)
    lib_sweep(p, STEEL, [(-0.87, 0, 0.32), (0.87, 0, 0.32)], 0.018, n=8)
    school.block(p, STEEL, (-0.83, -0.105, 0.648), (0.83, -0.025, 0.668), cut=0.005)
    school.block(p, STEEL, (-0.828, -0.11, 0.652), (0.828, -0.096, 0.695), cut=0.004)
    for colour, x, length in ((CHALK, -0.35, 0.09), (YELLOW, -0.2, 0.06), (PINK, -0.09, 0.08)):
        school.kit.disc(p, colour, (x, -0.065, 0.68), 0.014, length, n=6, axis="x")
    _eraser_at(p, 0.3, -0.06, 0.667)


def _eraser_at(p, x, y, z):
    school.block(p, FELT, (x, y - 0.023, z), (x + 0.16, y + 0.023, z + 0.024), cut=0.006)
    school.block(p, BACKING, (x - 0.002, y - 0.025, z + 0.023), (x + 0.162, y + 0.025, z + 0.05), cut=0.01)


@piece("Blackboard03")
def turnover_board():
    """SL_Blackboard_03 (1.80 x 0.55 x 1.85): two steel uprights at x = +-0.87 on feet with four casters; a stretcher joins them;
    `Board` (oak frame 1.62 x 1.0, a slate face each side) turns about x on two pins at z = 1.25; chalk tray under its swing."""
    p = school.Prop("SL_Blackboard_03")
    _turn_stand(p)
    with p.part("Board", pivot=(0, 0, 1.25), kind="hinge", axis="x", limit=180):
        outer = _rect(-0.81, 0.81, 0.75, 1.75, 0.02)
        hole = _rect(-0.745, 0.745, 0.81, 1.69, 0.004)
        school.kit.frame(p, WOOD, outer, hole, "y", -0.019, 0.019, bev=0.006)
        _turn_face(p, -1, _turn_front())
        _turn_face(p, 1, _turn_back())
    return p


# ---- whiteboard and interactive board -------------------------------------------------------------------------------------------

INK, BLUE_INK, RED_INK, GREEN_INK, BOARD_WHITE = C_BLACK, C_LABEL_BLUE, C_LABEL_RED, C_PLANT_GREEN, "enamel_white"


def _graph():
    """Two axes with ticks, four bars and a curve through them."""
    marks = [(INK, school.stroke([(-1.04, 0.4), (-1.04, -0.36), (-0.2, -0.36)], 0.014))]
    marks += [(INK, school.line((-1.065, z), (-1.04, z), 0.008)) for z in (-0.17, 0.02, 0.21)]
    for x, top, colour in ((-0.94, -0.18, BLUE_INK), (-0.76, -0.04, GREEN_INK), (-0.58, 0.0, BLUE_INK), (-0.4, 0.16, GREEN_INK)):
        marks.append((colour, [(x, -0.353), (x + 0.11, -0.353), (x + 0.11, top), (x, top)]))
    curve = [(-0.95, -0.08), (-0.82, 0.08), (-0.68, 0.11), (-0.54, 0.14), (-0.42, 0.25), (-0.28, 0.36)]
    marks.append((RED_INK, school.stroke(curve, 0.016)))
    return marks


def _oval_at(cx, cz, rx, rz, turn=0.0, n=12):
    return [(cx + rx * cos(2 * pi * k / n) * cos(turn) - rz * sin(2 * pi * k / n) * sin(turn),
             cz + rx * cos(2 * pi * k / n) * sin(turn) + rz * sin(2 * pi * k / n) * cos(turn)) for k in range(n)]


def _cell():
    """A plant cell: green wall, nucleus, three organelles and leader lines to short "labels"."""
    marks = [(GREEN_INK, _oval_at(0.5, 0.03, 0.43, 0.33, n=22)), (BOARD_WHITE, _oval_at(0.5, 0.03, 0.405, 0.305, n=22)),
             (RED_INK, _oval_at(0.37, 0.07, 0.11, 0.1)), (BOARD_WHITE, _oval_at(0.37, 0.07, 0.085, 0.076)),
             (RED_INK, _oval_at(0.39, 0.06, 0.033, 0.033, n=8)), (BLUE_INK, _oval_at(0.64, 0.14, 0.11, 0.07, 0.5)),
             (BOARD_WHITE, _oval_at(0.64, 0.14, 0.088, 0.048, 0.5))]
    for x, z, turn in ((0.63, -0.11, -0.4), (0.33, -0.15, 0.3)):
        marks.append((GREEN_INK, _oval_at(x, z, 0.085, 0.042, turn)))
        marks.append((BOARD_WHITE, school.stroke([(x - 0.045, z), (x - 0.015, z + 0.012), (x + 0.015, z - 0.012), (x + 0.045, z)], 0.008)))
    for a, b in (((0.7, 0.17), (0.99, 0.3)), ((0.67, -0.12), (0.99, -0.22))):
        marks += [(INK, school.line(a, b, 0.007)), (INK, school.line((b[0] + 0.02, b[1]), (b[0] + 0.14, b[1]), 0.012))]
    return marks


def _marker(p, colour, x, z):
    """A marker lying in the tray: white barrel, coloured cap and end."""
    school.kit.disc(p, BOARD_WHITE, (x, -0.064, z + 0.012), 0.012, 0.1, n=8, axis="x")
    school.kit.disc(p, colour, (x + 0.066, -0.064, z + 0.012), 0.0135, 0.04, n=8, axis="x")
    school.kit.disc(p, colour, (x - 0.054, -0.064, z + 0.012), 0.0125, 0.012, n=8, axis="x")


@piece("Whiteboard01")
def whiteboard():
    """SL_Whiteboard_01 (2.44 x 0.10 x 1.22): aluminium frame on the wall with four dark corner caps; white face inlaid in it
    with a bar graph and a cell; an aluminium tray under it with four markers and an eraser."""
    p = school.Prop("SL_Whiteboard_01")
    width, height = 2.44, 1.22
    school.board(p, ALU, BOARD_WHITE, (width, height), _graph() + _cell(), depth=0.03, border=0.032, recess=0.008)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (width / 2 - 0.03), sz * (height / 2 - 0.03)
            school.block(p, IRON, (x - 0.031, -0.037, z - 0.031), (x + 0.031, -0.006, z + 0.031), cut=0.012)
    tray_top = -height / 2 - 0.002
    school.block(p, ALU, (-0.75, -0.1, tray_top - 0.02), (0.75, -0.004, tray_top), cut=0.005)
    school.block(p, ALU, (-0.748, -0.104, tray_top - 0.016), (0.748, -0.092, tray_top + 0.012), cut=0.003)
    for s in (-1, 1):
        school.block(p, IRON, (s * 0.755 - 0.012, -0.108, tray_top - 0.024), (s * 0.755 + 0.012, -0.002, tray_top + 0.016), cut=0.005)
    for colour, x in ((INK, -0.55), (BLUE_INK, -0.38), (RED_INK, -0.21), (GREEN_INK, -0.04)):
        _marker(p, colour, x, tray_top)
    _eraser(p, 0.3, tray_top, back="truck_blue")
    return p


SPACE, PLANET, BAND, CORAL = "navy", C_FOOD_ORANGE, "dough", C_TERRACOTTA


def _planet_picture():
    """A ringed planet with bands, a moon and stars on a dark sky, as shown on the lit screen."""
    cx, cz = -0.12, -0.14
    tilt = 0.3
    marks = [(C_GLOW_CYAN, _oval_at(cx, cz, 0.6, 0.17, tilt, n=26)), (SPACE, _oval_at(cx, cz, 0.49, 0.115, tilt, n=26)),
             (PLANET, _oval_at(cx, cz, 0.31, 0.31, n=26))]
    for dz, half, thick, colour in ((0.17, 0.235, 0.025, BAND), (0.06, 0.29, 0.02, CORAL), (-0.15, 0.25, 0.035, BAND),
                                    (-0.235, 0.17, 0.018, CORAL)):
        marks.append((colour, _oval_at(cx, cz + dz, half, thick, 0.04, n=14)))
    front = [(cx + 0.6 * cos(a) * cos(tilt) - 0.17 * sin(a) * sin(tilt), cz + 0.6 * cos(a) * sin(tilt) + 0.17 * sin(a) * cos(tilt))
             for a in [pi + pi * k / 14 for k in range(15)]]
    inner = [(cx + 0.49 * cos(a) * cos(tilt) - 0.115 * sin(a) * sin(tilt), cz + 0.49 * cos(a) * sin(tilt) + 0.115 * sin(a) * cos(tilt))
             for a in [pi + pi * k / 14 for k in range(15)]]
    marks.append((C_GLOW_CYAN, front + inner[::-1]))
    marks += [(C_GLOW_WHITE, _oval_at(0.52, 0.11, 0.075, 0.075)), (ALU, _oval_at(0.54, 0.13, 0.022, 0.022, n=8)),
              (ALU, _oval_at(0.49, 0.085, 0.015, 0.015, n=6))]
    for k, (x, z) in enumerate(((-0.68, 0.2), (-0.52, -0.42), (-0.4, 0.27), (0.2, 0.24), (0.66, -0.12), (0.45, -0.38),
                                (-0.7, -0.14), (0.71, 0.25), (0.3, -0.5))):
        marks.append((C_GLOW_WHITE if k % 3 else "glow_amber", school.kit.oval(x, z, 0.014, 0.014, n=4)))
    return marks


def _short_throw(p):
    """The wall plate, the boom and the projector that looks back down at the board."""
    school.block(p, ALU, (-0.14, -0.03, 0.39), (0.14, 0.0, 0.67), cut=0.012)
    school.block(p, ALU, (-0.045, -0.8, 0.585), (0.045, -0.025, 0.635), cut=0.01)
    lib_sweep(p, ALU, [(0, -0.02, 0.43), (0, -0.33, 0.59)], 0.018, n=8)
    school.block(p, C_PORCELAIN, (-0.17, -0.98, 0.52), (0.17, -0.72, 0.645), cut=0.03)
    school.block(p, ALU, (-0.06, -0.83, 0.635), (0.06, -0.75, 0.66), cut=0.008)
    school.kit.disc(p, IRON, (0, -0.722, 0.57), 0.042, 0.03, n=12)
    school.kit.disc(p, C_GLOW_WHITE, (0, -0.703, 0.57), 0.026, 0.008, n=12)
    for x in (-0.13, -0.1, -0.07):
        school.block(p, C_BLACK, (x, -0.985, 0.545), (x + 0.015, -0.975, 0.62))
    school.block(p, C_GLOW_GREEN, (0.11, -0.986, 0.575), (0.13, -0.976, 0.595))
    lib_sweep(p, C_BLACK, [(0.03, -0.75, 0.64), (0.06, -0.4, 0.645), (0.05, -0.06, 0.645), (0.05, -0.012, 0.66)], 0.007, n=5)


@piece("InteractiveBoard01")
def interactive_board():
    """SL_InteractiveBoard_01 (1.70 x 0.99 x 1.35): dark bezel on the wall round a lit screen with a ringed planet; pen ledge with
    two pens under it; wall plate, boom with a brace and a short-throw projector above, lens facing the board."""
    p = school.Prop("SL_InteractiveBoard_01")
    outer = _rect(-0.85, 0.85, -0.675, 0.375, 0.03)
    hole = _rect(-0.79, 0.79, -0.615, 0.315, 0.008)
    school.kit.frame(p, C_RUBBER, outer, hole, "y", -0.055, 0.0, bev=0.012)
    school.kit.painted(p, SPACE, _rect(-0.798, 0.798, -0.623, 0.323, 0.008), _planet_picture(),
                       lambda u, v: (u, -0.04, v), (0, -1, 0))
    school.block(p, C_RUBBER, (-0.8, -0.034, -0.62), (0.8, -0.002, 0.32))
    school.block(p, ALU, (-0.42, -0.1, -0.668), (0.42, -0.045, -0.65), cut=0.005)
    for colour, x in ((C_LABEL_RED, -0.22), (C_GLOW_CYAN, 0.08)):
        school.kit.disc(p, C_PORCELAIN, (x, -0.078, -0.639), 0.012, 0.13, n=8, axis="x")
        school.kit.disc(p, colour, (x + 0.075, -0.078, -0.639), 0.0128, 0.025, n=8, axis="x")
    school.block(p, C_GLOW_GREEN, (0.72, -0.059, -0.652), (0.745, -0.052, -0.638))
    _short_throw(p)
    p.emit("light", "Screen", pos=(0, -0.2, -0.15), colour="cool", range=2.0, intensity=0.6, flicker=False, when="on", shape="area")
    return p


# ---- pull-down screens ----------------------------------------------------------------------------------------------------------

SCREEN_CASE, CASE_END, BAR = "enamel_cream", C_METAL_DARK, C_METAL_GALV


def _screen_case(p, z):
    """The long roller housing (flat sides, chamfered) under its mounting brackets."""
    school.block(p, SCREEN_CASE, (-0.975, -0.1, z - 0.05), (0.975, -0.016, z + 0.05), cut=0.025)
    for s in (-1, 1):
        school.block(p, CASE_END, (s * 0.985 - 0.015, -0.103, z - 0.053), (s * 0.985 + 0.015, -0.012, z + 0.053), cut=0.014)
        school.block(p, CASE_END, (s * 0.84 - 0.025, -0.05, z - 0.04), (s * 0.84 + 0.025, 0.0, z + 0.052), cut=0.006)


def _screen_bar(p, z):
    """The weighted bar with end caps and the pull ring under it."""
    _rod(p, BAR, 0.96, (-0.058, z), 0.017)
    for s in (-1, 1):
        school.kit.disc(p, CASE_END, (s * 0.967, -0.058, z), 0.021, 0.02, n=10, axis="x")
    _pull_ring(p, CASE_END, (0, -0.058, z - 0.016))


@piece("ProjectorScreen01")
def projector_screen():
    """SL_ProjectorScreen_01 (2.0 x 0.10 x 1.6): case on two wall brackets; white sheet with a black border hanging from it; a
    weighted bar at its foot with a pull ring. Static: a sheet cannot truthfully slide up into the case."""
    p = school.Prop("SL_ProjectorScreen_01")
    _screen_case(p, 0.75)
    black = [(C_BLACK, _rect(-0.95, 0.95, -0.74, 0.71, 0.002)), (C_PAINT_WHITE, _rect(-0.89, 0.89, -0.68, 0.61, 0.002))]
    _sheet(p, C_PAINT_WHITE, (-0.951, 0.951, -0.742, 0.712), -0.06, black)
    _screen_bar(p, -0.74)
    return p


@piece("ProjectorScreen02")
def rolled_screen():
    """SL_ProjectorScreen_02 (2.0 x 0.10 x 0.19): the same case with the sheet rolled away, the bar drawn up against it and the ring."""
    p = school.Prop("SL_ProjectorScreen_02")
    _screen_case(p, 0.04)
    _screen_bar(p, -0.024)
    return p


# ---- projectors -----------------------------------------------------------------------------------------------------------------

def _oh_stage(p):
    """The stage face seen from above: lit glass with a transparency sheet on it, drawn with a little diagram."""
    def sheet(x0, x1, y0, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    marks = [(C_TILE_BLUE, sheet(-0.095, 0.1, -0.135, 0.085)), ("label_white", sheet(-0.083, 0.088, -0.123, 0.073)),
             (C_LABEL_BLUE, sheet(-0.065, -0.045, -0.095, -0.02)), (C_LABEL_RED, sheet(-0.03, -0.01, -0.095, 0.015)),
             (C_PLANT_GREEN, sheet(0.005, 0.025, -0.095, -0.005)), (C_BLACK, school.line((-0.075, -0.098), (0.05, -0.098), 0.005)),
             (C_LABEL_RED, school.kit.oval(0.05, 0.035, 0.026, 0.026, n=10)),
             (C_BLACK, school.line((-0.07, 0.05), (0.0, 0.05), 0.008)), (C_BLACK, school.line((-0.07, 0.03), (-0.02, 0.03), 0.008))]
    school.kit.painted(p, C_GLOW_WHITE, sheet(-0.14, 0.14, -0.165, 0.105), marks, lambda u, v: (u, v, 0.1745), (0, 0, 1))


def _oh_body(p):
    school.kit.block(p, C_OFFICE_GREY, (-0.18, -0.21, 0.014), (0.18, 0.15, 0.165), r=0.02, bev=0.012, axis="z")
    for sx in (-1, 1):
        for sy in (-0.17, 0.11):
            school.block(p, C_RUBBER, (sx * 0.14 - 0.018, sy - 0.018, 0.0), (sx * 0.14 + 0.018, sy + 0.018, 0.018), cut=0.005)
    school.kit.frame(p, C_OFFICE_DARK, _rect(-0.16, 0.16, -0.185, 0.125, 0.012), _rect(-0.135, 0.135, -0.16, 0.1, 0.004),
                     "z", 0.182, 0.16, bev=0.005)
    _oh_stage(p)
    for k in range(5):
        school.block(p, C_BLACK, (0.176, -0.14 + 0.04 * k, 0.05), (0.182, -0.12 + 0.04 * k, 0.12))
    school.block(p, C_LABEL_RED, (-0.11, -0.218, 0.07), (-0.075, -0.206, 0.1), cut=0.004)
    school.kit.disc(p, C_OFFICE_DARK, (0.09, -0.214, 0.085), 0.026, 0.016, n=10)


@piece("OverheadProjector01")
def overhead_projector():
    """SL_OverheadProjector_01 (0.36 x 0.42 x 0.75): body on four feet with vents, switch and knob; lit stage in a dark rim with a
    transparency; post at the back with a focus knob, arm to a lens head over the stage; `Head` is the tilting mirror on it."""
    p = school.Prop("SL_OverheadProjector_01")
    _oh_body(p)
    school.block(p, C_METAL_DARK, (-0.035, 0.14, 0.05), (0.035, 0.19, 0.21), cut=0.008)
    lib_sweep(p, ALU, [(0, 0.166, 0.19), (0, 0.166, 0.58)], 0.018, n=8)
    school.kit.disc(p, C_BLACK, (0.028, 0.166, 0.37), 0.026, 0.028, n=10, axis="x")
    school.block(p, C_OFFICE_DARK, (-0.03, 0.135, 0.545), (0.03, 0.195, 0.605), cut=0.008)
    school.block(p, C_OFFICE_DARK, (-0.022, 0.03, 0.555), (0.022, 0.15, 0.59), cut=0.006)
    school.block(p, C_OFFICE_GREY, (-0.075, -0.1, 0.53), (0.075, 0.05, 0.605), cut=0.02)
    school.kit.disc(p, C_BLACK, (0, -0.025, 0.522), 0.052, 0.022, n=12, axis="z")
    school.kit.disc(p, C_TILE_BLUE, (0, -0.025, 0.51), 0.036, 0.006, n=12, axis="z")
    school.kit.disc(p, C_BLACK, (0, -0.025, 0.61), 0.05, 0.014, n=12, axis="z")
    for s in (-1, 1):
        school.block(p, C_OFFICE_DARK, (s * 0.072 - 0.006, 0.02, 0.59), (s * 0.072 + 0.006, 0.05, 0.63), cut=0.003)
    with p.part("Head", pivot=(0, 0.035, 0.622), kind="hinge", axis="x", limit=30):
        _oh_mirror(p)
    p.emit("light", "Stage", pos=(0, -0.03, 0.21), colour="cool", range=1.2, intensity=0.8, flicker=False, when="on", shape="point")
    return p


def _oh_mirror(p):
    """The mirror in its frame, leaning at 45 degrees from the hinge toward the front, its glass down toward the lens."""
    tilt = Matrix.Rotation(radians(-45), 3, "X")
    origin = Vector((0, 0.035, 0.622))

    def place(u, v, w):
        return origin + tilt @ Vector((u, -v, w))

    def plate(colour, half, v0, v1, w0, w1):
        rings = [[place(u, v, w) for u, v in ((-half, v0), (half, v0), (half, v1), (-half, v1))] for w in (w0, w1)]
        school.lib.skin(p, colour, rings)

    plate(C_BLACK, 0.075, -0.004, 0.158, 0.0, 0.012)
    plate(C_METAL_GALV, 0.064, 0.012, 0.145, -0.004, 0.001)
    lib_sweep(p, C_OFFICE_DARK, [(-0.072, 0.035, 0.622), (0.072, 0.035, 0.622)], 0.007)


@piece("Projector01")
def ceiling_projector():
    """SL_Projector_01 (0.36 x 0.34 x 0.45): ceiling plate with screws, a pole, a tilt head, the body hanging on it with a lens in
    front, slotted sides, a lit lamp and cables at the back."""
    p = school.Prop("SL_Projector_01")
    school.block(p, ALU, (-0.09, -0.09, -0.018), (0.09, 0.09, 0.0), cut=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            school.screw(p, (sx * 0.06, sy * 0.06, -0.019), "z", colour=C_METAL_DARK, radius=0.008, depth=0.006)
    school.kit.disc(p, ALU, (0, 0, -0.165), 0.024, 0.31, n=10, axis="z")
    school.kit.disc(p, C_METAL_DARK, (0, 0, -0.04), 0.042, 0.05, n=10, axis="z")
    school.kit.disc(p, C_METAL_DARK, (0, 0, -0.306), 0.036, 0.03, n=10, axis="z")
    school.block(p, C_METAL_DARK, (-0.085, -0.07, -0.335), (0.085, 0.07, -0.315), cut=0.006)
    school.kit.block(p, C_PORCELAIN, (-0.18, -0.15, -0.45), (0.18, 0.15, -0.33), r=0.035, bev=0.014, axis="z")
    school.kit.disc(p, C_METAL_DARK, (-0.075, -0.158, -0.39), 0.048, 0.026, n=14)
    school.kit.disc(p, ALU, (-0.075, -0.172, -0.39), 0.037, 0.01, n=14)
    school.kit.disc(p, C_TILE_BLUE, (-0.075, -0.178, -0.39), 0.028, 0.006, n=14)
    for k in range(4):
        school.block(p, C_BLACK, (0.03 + 0.03 * k, -0.155, -0.425), (0.045 + 0.03 * k, -0.146, -0.362))
        for s in (-1, 1):
            school.block(p, C_BLACK, (s * 0.18 - 0.004, -0.08 + 0.045 * k, -0.425), (s * 0.18 + 0.004, -0.058 + 0.045 * k, -0.36))
    school.block(p, C_GLOW_GREEN, (0.12, -0.11, -0.333), (0.14, -0.09, -0.326))
    lib_sweep(p, C_BLACK, [(0.05, 0.145, -0.37), (0.05, 0.175, -0.36), (0.02, 0.1, -0.3), (0.012, 0.012, -0.27),
                           (0.012, 0.022, -0.02)], 0.008)
    return p


# ---- the television cart --------------------------------------------------------------------------------------------------------

CART, TV, PLAYER, STRAP = "navy", C_OFFICE_GREY, C_RUBBER, C_CLOTH_RED
TEST_CARD = (C_PAINT_WHITE, C_PAINT_YELLOW, C_GLOW_CYAN, C_PLANT_GREEN, C_ALIEN_VIOLET, C_LABEL_RED, C_LABEL_BLUE)


def _cart_frame(p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            school.block(p, CART, (sx * 0.36 - 0.018, sy * 0.25 - 0.018, 0.15), (sx * 0.36 + 0.018, sy * 0.25 + 0.018, 1.22), cut=0.006)
            school.caster(p, sx * 0.36, sy * 0.25, 0.153, radius=0.062, yaw=sx * sy * 35.0)
    for z in (0.22, 0.74, 1.20):
        school.block(p, CART, (-0.4, -0.29, z), (0.4, 0.29, z + 0.03), cut=0.008)
        school.block(p, "rubber_b", (-0.37, -0.26, z + 0.028), (0.37, 0.26, z + 0.034))
    for s in (-1, 1):
        lib_sweep(p, CART, [(s * 0.36, -0.25, 0.3), (s * 0.36, 0.25, 0.68)], 0.01)


def _screen_point(u, v):
    """A point of the curved tube face; u and v run from -1 to 1 across it."""
    bulge = 0.028 * (1 - 0.7 * u * u) * (1 - 0.7 * v * v)
    return (u * 0.262, -0.262 - bulge, 1.54 + v * 0.155)


def _tube_face(p):
    """The curved screen with a test card: seven colour bars over a row of grays and black."""
    columns, rows = 7, (-1.0, -0.55, -0.15, 0.3, 0.68, 1.0)
    for j in range(len(rows) - 1):
        for i in range(columns):
            u0, u1 = -1 + 2 * i / columns, -1 + 2 * (i + 1) / columns
            colour = TEST_CARD[i] if j else (C_BLACK, "fabric_grey")[i % 2]
            p.poly(colour, [_screen_point(u0, rows[j]), _screen_point(u1, rows[j]), _screen_point(u1, rows[j + 1]),
                            _screen_point(u0, rows[j + 1])], facing=(0, -1, 0))


def _tube_tv(p):
    """The set on the top shelf: bezel round the tube, deep back that narrows, control panel with knobs and speaker slots."""
    school.kit.frame(p, TV, _rect(-0.33, 0.33, 1.234, 1.748, 0.03), _rect(-0.265, 0.265, 1.383, 1.697, 0.01), "y", -0.29, -0.17,
                     bev=0.012)
    school.kit.skin(p, [school.kit.ring("y", -0.171, _rect(-0.32, 0.32, 1.234, 1.738, 0.03)),
                        school.kit.ring("y", -0.04, _rect(-0.3, 0.3, 1.234, 1.72, 0.05)),
                        school.kit.ring("y", 0.2, _rect(-0.19, 0.19, 1.25, 1.6, 0.05))], "wood_grey")
    school.block(p, C_BLACK, (-0.27, -0.252, 1.375), (0.27, -0.17, 1.705))
    _tube_face(p)
    school.block(p, C_RUBBER, (-0.265, -0.298, 1.262), (0.265, -0.285, 1.362), cut=0.004)
    for x in (0.1, 0.165, 0.23):
        school.kit.disc(p, ALU, (x, -0.303, 1.312), 0.022, 0.016, n=10)
    for k in range(6):
        school.block(p, C_BLACK, (-0.24 + 0.032 * k, -0.303, 1.282), (-0.224 + 0.032 * k, -0.295, 1.342))
    school.block(p, "glow_red", (0.02, -0.303, 1.305), (0.038, -0.295, 1.32))


def _strap(p):
    """A webbing band over the set and down to the shelf on each side, with a buckle."""
    path = [(-0.35, -0.11, 1.215), (-0.338, -0.11, 1.5), (-0.325, -0.11, 1.736), (-0.2, -0.11, 1.753), (0.2, -0.11, 1.753),
            (0.325, -0.11, 1.736), (0.338, -0.11, 1.5), (0.35, -0.11, 1.215)]
    rings = []
    for i, here in enumerate(path):
        before, after = Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, len(path) - 1)])
        over = (after - before).normalized().cross(Vector((0, 1, 0))).normalized() * 0.004
        rings.append([Vector(here) + over + Vector((0, -0.028, 0)), Vector(here) + over + Vector((0, 0.028, 0)),
                      Vector(here) - over + Vector((0, 0.028, 0)), Vector(here) - over + Vector((0, -0.028, 0))])
    school.lib.skin(p, STRAP, rings)
    school.block(p, ALU, (-0.355, -0.145, 1.42), (-0.33, -0.075, 1.48), cut=0.006)


def _player(p):
    """The tape player on the middle shelf: a flat box with a slot, keys and a lit clock."""
    school.block(p, PLAYER, (-0.23, -0.24, 0.772), (0.23, 0.11, 0.875), cut=0.01)
    for x in (-0.19, 0.19):
        school.block(p, C_BLACK, (x - 0.02, -0.2, 0.767), (x + 0.02, 0.07, 0.773))
    school.block(p, C_BLACK, (-0.19, -0.246, 0.828), (0.04, -0.238, 0.852), cut=0.002)
    for k in range(5):
        school.block(p, ALU, (-0.18 + 0.045 * k, -0.247, 0.792), (-0.148 + 0.045 * k, -0.238, 0.808))
    school.block(p, "screen", (0.08, -0.245, 0.8), (0.2, -0.238, 0.85))
    for x in (0.096, 0.126, 0.156):
        school.block(p, C_GLOW_GREEN, (x, -0.248, 0.815), (x + 0.018, -0.243, 0.835))


@piece("AVCart01")
def av_cart():
    """SL_AVCart_01 (0.80 x 0.60 x 1.75): four posts on big casters, three lipped shelves, side braces; tube TV with curved screen,
    control panel and deep back on the top shelf, strapped down; tape player on the middle shelf; cords and a coiled spare lead."""
    p = school.Prop("SL_AVCart_01")
    _cart_frame(p)
    _tube_tv(p)
    _strap(p)
    _player(p)
    lib_sweep(p, C_BLACK, school.round_path([(0.06, 0.19, 1.34), (0.06, 0.325, 1.3), (0.06, 0.325, 0.83), (0.06, 0.1, 0.82)], 0.07),
              0.01)
    lib_sweep(p, C_BLACK, school.round_path([(-0.12, 0.1, 0.81), (-0.14, 0.325, 0.79), (-0.18, 0.325, 0.28), (-0.2, 0.2, 0.262)],
                                            0.07), 0.01)
    for k, radius in enumerate((0.115, 0.104)):
        ring = [(-0.06 + radius * cos(2 * pi * i / 14), radius * sin(2 * pi * i / 14), 0.259 + 0.012 * k) for i in range(14)]
        lib_sweep(p, C_BLACK, ring, 0.01, closed=True)
    school.block(p, C_BLACK, (-0.21, 0.185, 0.252), (-0.165, 0.235, 0.282), cut=0.008)
    return p


# ---- globes ---------------------------------------------------------------------------------------------------------------------

AXIS_TILT = radians(23.5)
TILT = Matrix.Rotation(AXIS_TILT, 3, "Y")
AXIS = TILT @ Vector((0, 0, 1))


def _densify(outline, step=11.0):
    """The outline with points added so that no edge is longer than `step` degrees: straight chords would cut into the ball."""
    out = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        parts = max(1, int(max(abs(b[0] - a[0]) * cos(radians((a[1] + b[1]) / 2)), abs(b[1] - a[1])) / step) + 1)
        out += [(a[0] + (b[0] - a[0]) * k / parts, a[1] + (b[1] - a[1]) * k / parts) for k in range(parts)]
    return out


def _inside(point, outline):
    x, y = point
    crossings = sum(1 for a, b in zip(outline, outline[1:] + outline[:1])
                    if (a[1] > y) != (b[1] > y) and x < a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
    return crossings % 2 == 1


def _chart(marks):
    """The flat chart of the ball: points, and triangles with the colour of the land over each (None: the sea). Coasts are edges."""
    lats = sorted({-90, -72, -54, -36, -18, 0, 18, 36, 54, 72, 90} | {lat for _, ol in marks for lon, lat in ol if abs(lon) >= 180})
    frame = [(lon, -90) for lon in range(-180, 180, 24)] + [(180, lat) for lat in lats]
    frame += [(lon, 90) for lon in range(156, -181, -24)] + [(-180, lat) for lat in lats[-2:0:-1]]
    points, edges = [], []
    for outline in [frame] + [ol for _, ol in marks]:
        start = len(points)
        points += [Vector(q) for q in outline]
        edges += [(start + k, start + (k + 1) % len(outline)) for k in range(len(outline))]
    coasts = [list(ol) for _, ol in marks]
    for lon in range(-156, 180, 24):
        for lat in (-72, -54, -36, -18, 0, 18, 36, 54, 72):
            if all(_clear((lon, lat), ol) for ol in coasts):
                points.append(Vector((lon, lat)))
    found, _, triangles = geometry.delaunay_2d_cdt(points, edges, [], 0, 1e-5)[:3]
    out = []
    for tri in triangles:
        middle = (found[tri[0]] + found[tri[1]] + found[tri[2]]) / 3
        over = [colour for colour, ol in marks if _inside(middle, ol)]
        out.append((tri, over[-1] if over else None))
    return found, out


def _clear(point, outline, margin=5.0):
    """Whether a grid point keeps `margin` degrees from a coast, so that no sliver forms beside it."""
    here = Vector(point)
    for a, b in zip(outline, outline[1:] + outline[:1]):
        a, b = Vector(a), Vector(b)
        way = b - a
        t = max(0.0, min(1.0, (here - a).dot(way) / max(way.length_squared, 1e-9)))
        if (a + way * t - here).length < margin:
            return False
    return True


def _ball(p, centre, radius, sea, colours):
    """A sphere, its polar axis tilted, with the land coloured into it. Call inside the spinning part."""
    marks = [(colours[key], _densify(list(ol))) for key, outlines in LANDS.items() for ol in outlines]
    points, triangles = _chart(marks)
    mid = Vector(centre)

    def place(q):
        # longitude -60 (the Americas) faces the front, -Y, with east toward +X
        lon, lat = radians(q.x + 60), radians(max(-90, min(90, q.y)))
        way = Vector((cos(lat) * sin(lon), -cos(lat) * cos(lon), sin(lat)))
        return mid + TILT @ way * radius

    spots = [place(q) for q in points]
    for tri, colour in triangles:
        pts = [spots[i] for i in tri]
        if min((pts[0] - pts[1]).length, (pts[1] - pts[2]).length, (pts[2] - pts[0]).length) > radius * 0.004:
            p.poly(colour or sea, pts, away_from=mid)


def _arc(centre, radius, a0, a1, steps, y=0.0):
    """Points of an arc in the upright plane of the tilted axis; angles from the north pole toward +X, in radians."""
    mid = Vector(centre)
    return [mid + Vector((sin(a) * radius, y, cos(a) * radius)) for a in [a0 + (a1 - a0) * k / steps for k in range(steps + 1)]]


def _pins(p, centre, radius, reach, colour):
    """The two ends of the axis, from inside the ball to the meridian."""
    mid = Vector(centre)
    for s in (-1, 1):
        lib_sweep(p, colour, [mid + AXIS * s * (radius - 0.01), mid + AXIS * s * (reach + 0.006)], 0.0055, n=8)


@piece("Globe01")
def desk_globe():
    """SL_Globe_01 (0.33 x 0.30 x 0.42): a turned wooden base and stem under a brass half meridian; `Globe` (radius 0.15) spins
    on two pins in the meridian, its axis tilted 23.5 degrees."""
    p = school.Prop("SL_Globe_01")
    centre, radius = (0.0, 0.0, 0.245), 0.15
    reach = radius + 0.019
    school.lib.lathe(p, C_WOOD_DARK, [(0.0, 0.11), (0.014, 0.112), (0.03, 0.085), (0.04, 0.035), (0.05, 0.022)], n=16)
    school.kit.disc(p, "gold", (0, 0, 0.062), 0.013, 0.035, n=8, axis="z")
    lib_sweep(p, "gold", _arc(centre, reach, AXIS_TILT, AXIS_TILT + pi, 20), 0.008, n=6)
    _pins(p, centre, radius, reach, "gold")
    colours = {"na": "fabric_mustard", "sa": "grass", C_EUROPE: C_TERRACOTTA, "asia": "apple_green", C_AFRICA: C_FOOD_ORANGE,
               C_OCEANIA: "pink", "ice": C_PAINT_WHITE}
    with p.part("Globe", pivot=centre, kind="spin", axis=tuple(AXIS), limit=360):
        _ball(p, centre, radius, C_LABEL_BLUE, colours)
    return p


def _floor_stand(p, height):
    """Four turned legs from the floor up into the horizon ring, two crossed stretchers and the post under the meridian."""
    for k in range(4):
        a = pi / 4 + pi / 2 * k
        way = Vector((cos(a), sin(a), 0))
        path = [way * 0.325 + Vector((0, 0, 0.012)), way * 0.285 + Vector((0, 0, 0.12)), way * 0.245 + Vector((0, 0, 0.24)),
                way * 0.27 + Vector((0, 0, 0.5)), way * 0.285 + Vector((0, 0, 0.66)), way * 0.285 + Vector((0, 0, height))]
        school.lib.sweep(p, C_WOOD_DARK, path, [0.02, 0.03, 0.022, 0.032, 0.022, 0.024], n=6)
        school.glide(p, way.x * 0.325, way.y * 0.325, radius=0.026, colour="gold")
        lib_sweep(p, C_WOOD_DARK, [way * 0.25 + Vector((0, 0, 0.24)), Vector((0, 0, 0.26))], 0.018, n=8)
    school.lib.lathe(p, C_WOOD_DARK, [(0.225, 0.032), (0.25, 0.055), (0.29, 0.03), (0.4, 0.022), (0.5, 0.035), (0.552, 0.018),
                                      (0.572, 0.04)], n=12)


@piece("Globe02")
def floor_globe():
    """SL_Globe_02 (0.65 x 0.65 x 1.06): four turned legs and stretchers with a centre post; a flat horizon ring on the legs; a
    brass meridian circle resting on the post; `Globe` (radius 0.22) in old map colours spins on the tilted axis."""
    p = school.Prop("SL_Globe_02")
    centre, radius = (0.0, 0.0, 0.812), 0.22
    reach = radius + 0.022
    _floor_stand(p, centre[2] - 0.015)
    n = 24

    def round_(r):
        return [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n)) for k in range(n)]
    school.kit.frame(p, C_WOOD_LIGHT, round_(0.323), round_(reach - 0.004), "z", centre[2] + 0.012, centre[2] - 0.022, bev=0.008)
    lib_sweep(p, "gold", _arc(centre, reach, 0.0, 2 * pi, 28)[:-1], 0.009, n=6, closed=True)
    _pins(p, centre, radius, reach, "gold")
    colours = {"na": C_TERRACOTTA, "sa": "fabric_mustard", C_EUROPE: "book_red", "asia": C_LEATHER_BROWN, C_AFRICA: "fabric_green",
               C_OCEANIA: "rust", "ice": "linen"}
    with p.part("Globe", pivot=centre, kind="spin", axis=tuple(AXIS), limit=360):
        _ball(p, centre, radius, "wallpaper", colours)
    return p


# ---- wall maps ------------------------------------------------------------------------------------------------------------------

def _hung_map(p, half, top, bottom, sea, marks, colours):
    """A map pulled down from its roller: the case on brackets, the paper with its print, the wooden bar and the pull ring."""
    case, ends, bar = colours
    _roller_case(p, case, ends, half - 0.02, -0.042, top, 0.038)
    _sheet(p, sea, (-half + 0.03, half - 0.03, bottom, top), -0.078, marks)
    _rod(p, bar, half - 0.015, (-0.076, bottom), 0.016)
    for s in (-1, 1):
        school.kit.disc(p, ends, (s * (half - 0.006), -0.076, bottom), 0.022, 0.022, n=10, axis="x")
    _pull_ring(p, ends, (0, -0.076, bottom - 0.015))


def _border(x0, x1, z0, z1, ink, paper, width=0.012):
    """A printed frame line round (x0, x1, z0, z1)."""
    return [(ink, _rect(x0, x1, z0, z1, 0.002)), (paper, _rect(x0 + width, x1 - width, z0 + width, z1 - width, 0.002))]


@piece("WallMap01")
def world_map():
    """SL_WallMap_01 (1.80 x 0.08 x 1.35): roller case on two wall brackets, paper with a blue world in six colours and a white
    south, an equator and tropic lines, a key of six swatches; a wooden bar and a pull ring."""
    p = school.Prop("SL_WallMap_01")
    top, bottom = 0.637, -0.62
    marks = _border(-0.845, 0.845, -0.575, 0.565, "navy", C_WATER_BLUE)
    project = _world(1.66, 0.0, 0.05)
    marks += [(C_TILE_BLUE, school.line(project(-178, lat), project(178, lat), 0.006)) for lat in (-23.5, 0.0, 23.5)]
    colours = {"na": "basket_orange", "sa": C_PLANT_GREEN, C_EUROPE: C_ALIEN_VIOLET, "asia": C_PAINT_YELLOW, C_AFRICA: C_CLOTH_RED,
               C_OCEANIA: "fabric_pink", "ice": C_PAINT_WHITE}
    marks += _land_marks(colours, project)
    keys = ("na", "sa", C_EUROPE, C_AFRICA, "asia", C_OCEANIA)
    marks += [(colours[key], _rect(-0.27 + 0.095 * k, -0.2 + 0.095 * k, -0.555, -0.52, 0.006)) for k, key in enumerate(keys)]
    _hung_map(p, 0.9, top, bottom, C_WATER_BLUE, marks, ("roof_green", C_METAL_DARK, C_WOOD_DARK))
    return p


US_POINTS = {
    "nw": (-124.7, 48.4), "or": (-124, 46.2), "cn": (-124.2, 42), "sf": (-122.5, 37.8), "pc": (-120.6, 34.5), "sd": (-117.1, 32.5),
    "yu": (-114.8, 32.5), "az": (-111, 31.3), "nm": (-108.2, 31.3), "nm2": (-108.2, 31.8), "ep": (-106.5, 31.8), "bb": (-103, 29),
    "dr": (-101, 29.8), "la": (-99.5, 27.5), "br": (-97.4, 25.9), "cc": (-97, 28), "gv": (-94, 29.6), "lc": (-91, 29.2),
    "no": (-89, 29), "ms": (-89.6, 30.2), "al": (-88, 30.4), "pan": (-85.2, 29.7), "bend": (-83.6, 30), "tp": (-82.7, 27.8),
    "sw": (-81.2, 25.2), "mi": (-80.1, 25.8), "cv": (-80.5, 28.5), "jx": (-81.4, 30.7), "sc": (-79.5, 33), "ht": (-75.5, 35.3),
    "vab": (-75.9, 36.6), "md": (-75.1, 38.5), "nj": (-74, 39.7), "ny": (-73.9, 40.7), "li": (-72, 41.1), "cod": (-70, 41.8),
    "bos": (-70.8, 42.5), "me": (-70.2, 43.7), "me2": (-67, 44.8), "me3": (-67.8, 47.1), "me4": (-69.2, 47.4), "nh": (-71.1, 45.3),
    "vt": (-73.3, 45), "sl": (-74.7, 45), "lo": (-76.4, 43.6), "ng": (-79, 43.3), "er": (-80.5, 42.3), "to": (-83.4, 41.7),
    "dt": (-82.9, 42.3), "ph": (-82.4, 43), "th": (-82.9, 44), "sg": (-83.8, 43.6), "al2": (-83.3, 45), "mk": (-84.7, 45.8),
    "wm": (-86.5, 44.2), "wm2": (-86.3, 42), "ch": (-87.6, 41.7), "mw": (-87.9, 43.3), "gb": (-87.4, 45), "gb2": (-87.9, 44.7),
    "up1": (-87.7, 45.3), "up2": (-85.8, 45.9), "up3": (-84.4, 46.5), "up4": (-86.5, 46.6), "up5": (-88.2, 47.3),
    "up6": (-90.4, 46.6), "du": (-92.1, 46.7), "gp": (-89.6, 48), "lw": (-95.2, 49), "nd": (-97.2, 49), "mt": (-104, 49),
    "id": (-116, 49),
    # inner borders
    "a": (-120, 42), "b": (-117, 42), "c": (-111, 42), "d": (-111, 44.5), "e": (-114.5, 45.6), "f": (-116, 47.7), "g": (-120, 39),
    "h": (-114.6, 35), "i": (-114, 37), "j": (-109, 37), "k": (-109, 41), "l": (-111, 41), "m": (-103, 37), "n": (-103, 36.5),
    "o": (-103, 32), "o2": (-106.6, 32), "q": (-104, 45), "r": (-104, 41), "s": (-102, 41), "t": (-102, 37), "u": (-100, 36.5),
    "v": (-100, 34.6), "w": (-97, 33.9), "x": (-94.4, 33.6), "y": (-94, 33), "z": (-94.6, 36.5), "A": (-94.6, 39),
    "B": (-95.4, 40.2), "C": (-96.3, 42.5), "D": (-96.5, 46), "E": (-91.2, 40.4), "F": (-90.5, 42.5), "G": (-87.8, 42.5),
    "H": (-90.3, 38.7), "I": (-89.2, 37), "J": (-88, 37.8), "K": (-86, 38), "L": (-84.8, 39.1), "M": (-82.6, 38.4),
    "N": (-80.6, 40.4), "O": (-82, 37.5), "P": (-83.6, 36.6), "Q": (-81.6, 36.6), "R": (-90.2, 35), "S": (-91.2, 32.5),
}

US_REGIONS = (
    (C_PLANT_GREEN, ("nw id f e d c b a cn or",)),                                  # north-west
    ("banana_yellow", ("cn a g h yu sd pc sf",)),                                    # California
    ("fur_grey", ("a b c l k j i h g",)),                                         # the basin
    (C_CLOTH_RED, ("h i j m n o o2 ep nm2 nm az yu",)),                             # south-west
    (C_LEATHER_BROWN, ("id mt q r s t m j k l c d e f",)),                            # mountains
    (C_FOOD_ORANGE, ("o n u v w x y gv cc br la dr bb ep o2",)),                    # Texas
    (C_PAINT_YELLOW, ("mt nd D C B A z x w v u n m t s r q",)),                     # the plains
    (C_ALIEN_VIOLET, ("nd lw gp du up6 up1 gb2 mw G F E B C D",)),                  # upper Midwest
    ("apple_green", ("up6 up5 up4 up3 up2 gb up1",                                  # Great Lakes: upper Michigan ...
                     "G ch wm2 wm mk al2 sg th ph dt to er N M L K J I H E F")),    # ... and the lower states
    ("tile_green", ("B E H I R S ms no lc gv y x z A",)),                            # south central
    ("fabric_pink", ("I J K L M O P Q vab ht sc jx cv mi sw tp bend pan al ms S R",)),  # south-east
    ("basket_orange", ("N er ng lo sl vt ny nj md vab Q P O M",)),                  # mid-Atlantic
    ("barn_red", ("vt nh me4 me3 me2 me bos cod li ny",)),                          # New England
)

ALASKA = ((-168, 66), (-156, 71), (-141, 70), (-141, 60), (-134, 56), (-130, 55), (-137, 59), (-148, 61), (-152, 59), (-164, 55),
          (-157, 59), (-165, 61), (-161, 64))


def _us(lon, lat):
    """The United States on the sheet: longitude squeezed for the mid latitude."""
    return ((lon + 96) * cos(radians(38)) * 0.0325, (lat - 37.6) * 0.0325)


def _insets():
    """Alaska and Hawaii in their own boxes at the foot of the sheet."""
    marks = _border(-0.72, -0.43, -0.52, -0.26, "navy", C_WATER_BLUE, 0.006)
    marks.append((C_PLANT_GREEN, [(-0.575 + (lon + 150) * 0.0055, -0.39 + (lat - 62.5) * 0.0095) for lon, lat in ALASKA]))
    marks += _border(-0.4, -0.18, -0.52, -0.39, "navy", C_WATER_BLUE, 0.006)
    for x, z, r in ((-0.37, -0.435, 0.008), (-0.34, -0.442, 0.012), (-0.3, -0.455, 0.013), (-0.245, -0.478, 0.025)):
        marks.append((C_CLOTH_RED, school.kit.oval(x, z, r, r * 0.75, n=7)))
    return marks


@piece("WallMap02")
def country_map():
    """SL_WallMap_02 (1.60 x 0.08 x 1.25): roller case on wall brackets; paper with the United States as twelve colour regions
    with dark borders, the Great Lakes left as water, Alaska and Hawaii in insets, a compass star; wooden bar and pull ring."""
    p = school.Prop("SL_WallMap_02")
    top, bottom = 0.587, -0.575
    marks = _border(-0.745, 0.745, -0.54, 0.515, "navy", C_WATER_BLUE)
    for colour, shapes in US_REGIONS:
        for names in shapes:
            marks.append((colour, [_us(*US_POINTS[key]) for key in names.split()]))
    marks += _insets()
    for k, colour in enumerate((C_LABEL_RED, "navy", "navy", "navy")):
        a = pi / 2 * (1 - k)
        tip = (0.63 + 0.075 * cos(a), -0.41 + 0.075 * sin(a))
        sides = [(0.63 + 0.017 * cos(a + s * pi / 2), -0.41 + 0.017 * sin(a + s * pi / 2)) for s in (1, -1)]
        marks.append((colour, [sides[0], tip, sides[1], (0.63, -0.41)]))
    _hung_map(p, 0.8, top, bottom, C_WATER_BLUE, marks, ("enamel_cream", C_METAL_DARK, C_WOOD_LIGHT))
    return p


RANGES = ((C_LEATHER_BROWN, ((-150, 62), (-132, 61), (-122, 50), (-112, 44), (-105, 33), (-99, 19), (-106, 24), (-116, 38),
                             (-126, 52))),
          (C_LEATHER_BROWN, ((-78, 4), (-74, -10), (-66, -18), (-68, -30), (-71, -46), (-70, -30), (-72, -18), (-80, -4))),
          (C_LEATHER_BROWN, ((68, 35), (80, 37), (100, 36), (104, 27), (90, 28), (76, 31))),
          (C_LEATHER_BROWN, ((-6, 34), (6, 36), (4, 32), (-8, 30))),
          (C_LEATHER_BROWN, ((5, 45), (14, 48), (26, 46), (20, 43), (12, 45))),
          (C_STRAW, ((-12, 26), (8, 28), (30, 27), (33, 19), (10, 16), (-13, 19))),
          (C_STRAW, ((38, 28), (48, 29), (55, 21), (44, 16))),
          (C_STRAW, ((56, 44), (66, 45), (88, 45), (110, 44), (100, 40), (70, 39), (58, 38))),
          (C_STRAW, ((119, -22), (134, -20), (140, -28), (122, -30))),
          (C_STRAW, ((14, -20), (23, -21), (22, -28), (16, -28))),
          ("pine", ((30, 58), (60, 62), (120, 66), (130, 58), (90, 54), (40, 53))),
          ("pine", ((-130, 57), (-100, 60), (-70, 52), (-80, 48), (-100, 52), (-122, 54))),
          ("leaf_dark", ((-74, 2), (-60, 4), (-50, -3), (-58, -12), (-72, -8))),
          ("leaf_dark", ((10, 3), (28, 3), (28, -5), (12, -5))))


def _tripod(p):
    """Three legs into a hub, the mast with its crossarm and two hooks."""
    for foot in ((-0.62, -0.28), (0.62, -0.28), (0.0, 0.32)):
        lib_sweep(p, C_METAL_DARK, [(foot[0], foot[1], 0.02), (0, 0, 0.62)], 0.018, n=8)
        school.glide(p, foot[0], foot[1], radius=0.03, height=0.03)
        t = 0.45
        lib_sweep(p, ALU, [(foot[0] * (1 - t), foot[1] * (1 - t), 0.02 + 0.6 * t), (0, 0, 0.3)], 0.007, n=6)
    school.kit.disc(p, C_RUBBER, (0, 0, 0.61), 0.042, 0.09, n=10, axis="z")
    school.kit.disc(p, C_RUBBER, (0, 0, 0.3), 0.028, 0.05, n=8, axis="z")
    lib_sweep(p, ALU, [(0, 0, 0.27), (0, 0, 1.1)], 0.02, n=10)
    lib_sweep(p, ALU, [(0, 0, 1.08), (0, 0, 1.985)], 0.014, n=8)
    school.kit.disc(p, C_RUBBER, (0, 0, 1.1), 0.028, 0.06, n=10, axis="z")
    school.kit.disc(p, C_RUBBER, (0, 0, 1.985), 0.022, 0.03, n=8, axis="z")
    lib_sweep(p, C_METAL_DARK, [(-0.5, 0, 1.95), (0.5, 0, 1.95)], 0.013, n=8)
    for x in (-0.44, 0.44):
        lib_sweep(p, C_METAL_DARK, [(x, 0, 1.962), (x, -0.045, 1.955), (x, -0.052, 1.9), (x, -0.045, 1.86)], 0.007, n=6)


@piece("WallMap03")
def stand_map():
    """SL_WallMap_03 (1.45 x 0.62 x 2.0): a tripod with braces, a mast and a crossarm with two hooks; a map hung from them on a top
    rod, showing the world in terrain colours (green lowland, brown ranges, sand deserts, dark forest, white ice)."""
    p = school.Prop("SL_WallMap_03")
    _tripod(p)
    top, bottom = 1.87, 0.82
    project = _world(1.3, 0.0, 1.36)
    marks = _border(-0.69, 0.69, 0.87, 1.825, C_WOOD_DARK, C_WATER_BLUE)
    marks += _land_marks(dict.fromkeys(LANDS, "grass") | {"ice": C_PAINT_WHITE}, project)
    marks += [(colour, [project(*pt) for pt in outline]) for colour, outline in RANGES]
    marks.append((C_PAINT_WHITE, [project(*pt) for pt in GREENLAND]))
    _sheet(p, C_WATER_BLUE, (-0.71, 0.71, bottom, top), -0.052, marks)
    for z in (top, bottom):
        _rod(p, C_WOOD_DARK, 0.72, (-0.05, z), 0.017)
        for s in (-1, 1):
            school.kit.disc(p, "gold", (s * 0.724, -0.05, z), 0.022, 0.018, n=10, axis="x")
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
