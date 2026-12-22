"""Gym apparatus: stand, ropes, net, stall bars, scoreboards, wall hoop, horse, vaulting box, springboard, beams, bars, trampoline.

Run:  blender --python art/scripts/school_gym_more.py
Sizes are in docs/assets/briefs/school.md. Front is -Y, floor z = 0; wall pieces have their back at y = 0; ceiling pieces hang from
z = 0 down. The small things (mats, ball carts, hoops, pinnies ...) are in school_gym_small.py. Each builder's docstring lists its parts.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as school
from mathutils import Vector

lib, kit = school.lib, school.kit
PIECES, piece = school.registry()

GALV, DARK, RUBBER = "metal_galv", "metal_dark", "rubber"
BLUE, RED, YELLOW = "truck_blue", "cloth_red", "paint_yellow"
WOOD, LEATHER = "wood_light", "tan"
NET, ROPE, WHIP = "label_white", "hay", "cloth_red"
HIDE = "leather_brown"
AMBER = "glow_amber"
DIM = "office_dark"
UNLIT = "rubber"  # the bars and lamps of the wall scoreboard that are off
DARK_WOOD = "wood_dark"
WHITE = "paint_white"
ORANGE = "basket_orange"
CLOCK = "glow_green"


def disc(p, colour, centre, radius, depth, axis="z", n=10):
    kit.disc(p, colour, centre, radius, depth, n=n, axis=axis)


def rod(p, colour, a, b, radius, n=8):
    lib.sweep(p, colour, [a, b], radius, n=n)


def slab(p, colour, lo, hi, axis="z", r=0.012, bev=0.006):
    kit.block(p, colour, lo, hi, r=r, bev=bev, axis=axis)


def cord(p, colour, points, radius, n=4):
    lib.sweep(p, colour, points, radius, n=n)


# ---- the tip-and-roll stand ---------------------------------------------------------------------------------------------------

STAND_ROWS = 3
STAND_FRAMES = (-1.18, 0.0, 1.18)


def _stand_row(i):
    """(middle y of the seat, top of the seat, top of its footboard) of row i."""
    return -0.40 + 0.50 * i, 0.36 + 0.27 * i, 0.085 + 0.27 * i


def _stand_frame(p, x):
    wheel_y = 0.72
    rod(p, BLUE, (x, -0.74, 0.025), (x, wheel_y, 0.025), 0.024, n=6)
    for i in range(STAND_ROWS):
        y, seat, foot = _stand_row(i)
        rod(p, BLUE, (x, y + 0.05, 0.02), (x, y + 0.05, seat - 0.03), 0.022, n=6)
        rod(p, BLUE, (x, y - 0.24, 0.02), (x, y - 0.24, foot - 0.012), 0.018, n=6)
        rod(p, BLUE, (x, y - 0.25, foot - 0.02), (x, y + 0.05, foot - 0.02), 0.016, n=6)
    rod(p, BLUE, (x, -0.66, 0.03), (x, 0.60, _stand_row(2)[1] - 0.09), 0.018, n=6)
    school.glide(p, x, -0.72, 0.035, 0.03)


@piece("Bleachers03")
def stand():
    """Three seat planks (end caps), three footboards, three side frames (blue tube: floor rail, posts, brace), two wheels at the back
    on an axle, three front feet."""
    p = school.Prop("SL_Bleachers_03")
    for i in range(STAND_ROWS):
        y, seat, foot = _stand_row(i)
        slab(p, GALV, (-1.35, y - 0.13, seat - 0.045), (1.35, y + 0.13, seat), axis="x", r=0.014)
        for s in (-1, 1):
            slab(p, RUBBER, (s * 1.335 - 0.02, y - 0.136, seat - 0.05), (s * 1.335 + 0.02, y + 0.136, seat + 0.004), axis="x", r=0.016)
        slab(p, "office_grey", (-1.32, y - 0.36, foot - 0.028), (1.32, y - 0.14, foot), axis="x", r=0.008, bev=0.004)
    for x in STAND_FRAMES:
        _stand_frame(p, x)
    rod(p, GALV, (-1.29, 0.72, 0.085), (1.29, 0.72, 0.085), 0.016, n=6)
    for x in (-1.265, 1.265):
        disc(p, RUBBER, (x, 0.72, 0.085), 0.085, 0.06, axis="x", n=12)
        disc(p, DIM, (x, 0.72, 0.085), 0.035, 0.07, axis="x", n=8)
    for x in (-1.18, 1.18):
        rod(p, BLUE, (x, 0.72, 0.085), (x, 0.60, 0.025), 0.02, n=6)
    return p


# ---- ropes ------------------------------------------------------------------------------------------------------------------

def rope(p, points, radius=0.022, pitch=0.24):
    """A laid rope along `points`: a six-sided fluted section that turns as it goes, one flute in each strand darker."""
    pts = [Vector(q) for q in points]
    path, lengths = [pts[0]], [0.0]
    for a, b in zip(pts, pts[1:]):
        steps = max(1, round((b - a).length / (pitch / 3.0)))
        for k in range(1, steps + 1):
            path.append(a.lerp(b, k / steps))
            lengths.append(lengths[-1] + (b - a).length / steps)
    rings, side = [], None
    for i, here in enumerate(path):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if side is None:
            side = way.cross(Vector((0, 1, 0))).normalized()
        side = (side - way * side.dot(way)).normalized()
        over = way.cross(side)
        turn = 2 * pi * lengths[i] / pitch / 3
        ring = []
        for k in range(6):
            angle = turn + 2 * pi * k / 6
            r = radius * (0.80 if k % 2 == 0 else 1.0)
            ring.append(here + (side * cos(angle) + over * sin(angle)) * r)
        rings.append(ring)
    _strands(p, rings)


def _strands(p, rings):
    """Skin the rope's rings, the faces beside each groove in the darker straw."""
    for colour, columns in ((ROPE, (1, 2, 4)), ("straw", (0, 3, 5))):
        for k in columns:
            m = (k + 1) % 6
            for a, b in zip(rings, rings[1:]):
                p.poly(colour, [a[k], a[m], b[m], b[k]], away_from=(sum(a, Vector()) + sum(b, Vector())) / 12)
    p.poly(ROPE, rings[0], away_from=sum(rings[1], Vector()) / 6)
    p.poly(ROPE, rings[-1], away_from=sum(rings[-2], Vector()) / 6)


def whipping(p, x, z, half=0.045, radius=0.027):
    lib.lathe(p, WHIP, [(z - half, radius * 0.85), (z - half * 0.6, radius), (z + half * 0.6, radius), (z + half, radius * 0.85)],
              centre=(x, 0), n=10)


def clamp(p, x):
    """A ceiling plate with four screws, a swivel eye and the jaws that grip the rope's top."""
    slab(p, DARK, (x - 0.08, -0.08, -0.018), (x + 0.08, 0.08, 0.0), r=0.02, bev=0.004)
    for dx in (-0.055, 0.055):
        for dy in (-0.055, 0.055):
            school.screw(p, (x + dx, dy, -0.018), "z")
    lib.lathe(p, GALV, [(-0.05, 0.014), (-0.015, 0.022)], centre=(x, 0), n=8)
    ring = [(x + 0.033 * cos(2 * pi * k / 10), 0, -0.075 + 0.033 * sin(2 * pi * k / 10)) for k in range(10)]
    lib.sweep(p, GALV, ring, 0.009, n=6, closed=True)
    lib.lathe(p, DARK, [(-0.19, 0.03), (-0.17, 0.036), (-0.11, 0.034), (-0.095, 0.014)], centre=(x, 0), n=10)


def leather_end(p, x, z):
    """The stitched leather sleeve that finishes a rope, its bottom at z."""
    lib.lathe(p, HIDE, [(z, 0.018), (z + 0.02, 0.03), (z + 0.2, 0.03), (z + 0.24, 0.024)], centre=(x, 0), n=10)
    for dz in (0.035, 0.185):
        lib.lathe(p, "dark_brown", [(z + dz, 0.0315), (z + dz + 0.012, 0.0315)], centre=(x, 0), n=10)


@piece("ClimbingRope01")
def climbing_rope():
    """Ceiling clamp; 5 m of twisted rope; a knot above the end; whipping under the clamp and at the knot; leather sleeve."""
    p = school.Prop("SL_ClimbingRope_01")
    clamp(p, 0.0)
    rope(p, [(0, 0, -0.17), (0, 0, -4.82)])
    whipping(p, 0.0, -0.245, 0.055)
    lib.lathe(p, ROPE, [(-4.56, 0.022), (-4.52, 0.05), (-4.47, 0.062), (-4.42, 0.048), (-4.39, 0.022)], centre=(0, 0), n=10)
    for k, z in enumerate((-4.51, -4.47, -4.43)):
        ring = [(0.058 * cos(a * pi / 4), 0.058 * sin(a * pi / 4), z + 0.014 * cos(a * pi / 4 + k)) for a in range(8)]
        lib.sweep(p, ROPE, ring, 0.014, n=4, closed=True)
    whipping(p, 0.0, -4.62, 0.035)
    leather_end(p, 0.0, -5.0)
    return p


@piece("ClimbingRope02")
def climbing_rope_up():
    """The same rope tied up out of reach: down to a loop 2.2 m under the ceiling, back up over a hook by the clamp, the leather end
    hanging short below the hook."""
    p = school.Prop("SL_ClimbingRope_02")
    clamp(p, 0.0)
    bend = [(0.22 - 0.22 * cos(a * pi / 8), 0, -2.0 - 0.22 * sin(a * pi / 8)) for a in range(9)]
    top = [(0.475 - 0.035 * cos(a * pi / 6), 0, -0.25 + 0.035 * sin(a * pi / 6)) for a in range(7)]
    rope(p, [(0, 0, -0.17), *bend, *top, (0.51, 0, -0.75)])
    whipping(p, 0.0, -0.245, 0.055)
    whipping(p, 0.51, -0.72, 0.035)
    leather_end(p, 0.51, -0.96)
    slab(p, DARK, (0.42, -0.06, -0.018), (0.54, 0.06, 0.0), r=0.02, bev=0.004)
    for x in (0.45, 0.51):
        school.screw(p, (x, 0.035, -0.018), "z")
    lib.sweep(p, GALV, [(0.475, -0.035, -0.01), (0.475, -0.035, -0.285), (0.475, -0.02, -0.308), (0.475, 0.0, -0.3065),
                        (0.475, 0.04, -0.3065), (0.475, 0.05, -0.275)], 0.0115, n=6)
    return p


# ---- cargo net ----------------------------------------------------------------------------------------------------------------

NET_HALF, NET_TOP, NET_BOTTOM = 1.14, -0.20, -3.92


def _net_point(i, j, columns, rows):
    x = -NET_HALF + 2 * NET_HALF * i / columns
    z = NET_TOP + (NET_BOTTOM - NET_TOP) * j / rows
    pinch = 0.035 * sin(pi * j / rows) * (-x / NET_HALF)
    return (x + pinch, 0.0, z)


def _knot(p, at, r=0.026):
    x, y, z = at
    top, bottom = (x, y, z + r), (x, y, z - r)
    ring = [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z)]
    for k in range(4):
        for tip in (top, bottom):
            p.poly("straw", [ring[k], ring[(k + 1) % 4], tip], away_from=at)


@piece("CargoNet01")
def cargo_net():
    """Beam on two ceiling hangers; a net of seven upright and eleven level ropes with knots; a weighted bottom pole with end caps."""
    p = school.Prop("SL_CargoNet_01")
    for x in (-0.95, 0.95):
        slab(p, DARK, (x - 0.07, -0.05, -0.016), (x + 0.07, 0.05, 0.0), r=0.015, bev=0.004)
        rod(p, DARK, (x, 0, -0.012), (x, 0, -0.08), 0.014, n=6)
    rod(p, WOOD, (-1.2, 0, -0.12), (1.2, 0, -0.12), 0.05, n=10)
    for x in (-1.205, 1.205):
        disc(p, DARK, (x, 0, -0.12), 0.055, 0.03, axis="x")
    columns, rows = 6, 11
    for i in range(columns + 1):
        points = [_net_point(i, j, columns, rows) for j in range(rows + 1)]
        cord(p, ROPE, [(points[0][0], 0, -0.13), *points], 0.015, n=4)
    for j in range(1, rows + 1):
        cord(p, ROPE, [_net_point(i, j, columns, rows) for i in range(columns + 1)], 0.012, n=3)
    for i in range(columns + 1):
        x = _net_point(i, 0, columns, rows)[0]
        lib.tube(p, WHIP, "x", [(x - 0.024, 0.056, 0.056, 0, -0.12), (x + 0.024, 0.056, 0.056, 0, -0.12)], n=8)
        for j in range(1, rows):
            _knot(p, _net_point(i, j, columns, rows))
    rod(p, DARK, (-1.2, 0, NET_BOTTOM), (1.2, 0, NET_BOTTOM), 0.035, n=8)
    for x in (-1.19, 1.19):
        disc(p, RUBBER, (x, 0, NET_BOTTOM), 0.048, 0.05, axis="x")
    return p


# ---- stall bars ------------------------------------------------------------------------------------------------------------------

BAR_RUNGS, BAR_FIRST, BAR_PITCH = 14, 0.20, 0.163
UP_Y = -0.085


def _oval_rung(p, x0, x1, y, z):
    lib.tube(p, LEATHER, "x", [(x0, 0.021, 0.017, y, z), (x1, 0.021, 0.017, y, z)], n=8)


def _bar_upright(p, x):
    """One upright: foot, the straight plank, its top curving forward to carry the standing-out rung, two wall brackets."""
    slab(p, WOOD, (x - 0.024, UP_Y - 0.045, 0.025), (x + 0.024, UP_Y + 0.035, 2.33), axis="x", r=0.012)
    top = [(UP_Y + 0.035, 2.30), (UP_Y - 0.045, 2.30), (UP_Y - 0.125, 2.45), (UP_Y - 0.125, 2.57), (UP_Y - 0.095, 2.60),
           (UP_Y - 0.025, 2.60), (UP_Y + 0.035, 2.50)]
    lib.prism(p, WOOD, top, x - 0.0232, x + 0.0232, bevel=0.006, plane="x")
    slab(p, RUBBER, (x - 0.032, UP_Y - 0.055, 0.0), (x + 0.032, UP_Y + 0.045, 0.035), r=0.01, bev=0.004)
    for z in (0.34, 2.22):
        slab(p, DARK, (x - 0.045, -0.012, z - 0.07), (x + 0.045, 0.0, z + 0.07), axis="y", r=0.01, bev=0.003)
        slab(p, DARK, (x - 0.014, UP_Y + 0.025, z - 0.025), (x + 0.014, -0.006, z + 0.025), r=0.004, bev=0.003)
        for dz in (-0.045, 0.045):
            school.screw(p, (x + 0.028, -0.012, z + dz), "y")


def _wall_bars(name, uprights):
    p = school.Prop(name)
    for x in uprights:
        _bar_upright(p, x)
    for x0, x1 in zip(uprights, uprights[1:]):
        # the rungs pass through the planks: their ends show a little proud of the outer faces
        left = x0 - 0.03 if x0 == uprights[0] else x0 + 0.012
        right = x1 + 0.03 if x1 == uprights[-1] else x1 - 0.012
        for i in range(BAR_RUNGS - 1):
            _oval_rung(p, left, right, UP_Y - 0.01, BAR_FIRST + BAR_PITCH * i)
        _oval_rung(p, left, right, UP_Y - 0.095, 2.53)
    return p


@piece("StallBars01")
def wall_bars():
    """One bay: two uprights (rubber feet, forward top), thirteen oval rungs through them and one standing out, four wall brackets."""
    return _wall_bars("SL_StallBars_01", (-0.45, 0.45))


@piece("StallBars02")
def wall_bars_double():
    """Two bays sharing the middle upright."""
    return _wall_bars("SL_StallBars_02", (-0.90, 0.0, 0.90))


# ---- scoreboards --------------------------------------------------------------------------------------------------------------

SEGMENTS = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abfgcd"}


def _bar(cu, cv, length, thick, upright):
    """A six-cornered bar of a seven-bar digit."""
    h, t = length / 2, thick / 2
    pts = [(-h, 0), (-h + t, -t), (h - t, -t), (h, 0), (h - t, t), (-h + t, t)]
    if upright:
        pts = [(-v, u) for u, v in pts]
    return [(cu + u, cv + v) for u, v in pts]


def digit(colour, value, cu, cv, w, h, thick, spare=None):
    """The marks of one seven-bar digit w by h round (cu, cv); `spare` colors the bars that are off."""
    places = {"a": (cu, cv + h / 2, w, False), "g": (cu, cv, w, False), "d": (cu, cv - h / 2, w, False),
              "f": (cu - w / 2, cv + h / 4, h / 2, True), "b": (cu + w / 2, cv + h / 4, h / 2, True),
              "e": (cu - w / 2, cv - h / 4, h / 2, True), "c": (cu + w / 2, cv - h / 4, h / 2, True)}
    out = []
    for key, (u, v, length, upright) in places.items():
        lit = key in SEGMENTS[value]
        if lit or spare:
            out.append((colour if lit else spare, _bar(u, v, length - 0.006, thick, upright)))
    return out


def _score_marks():
    marks = []
    for colour, side, values in (("glow_red", -1, (4, 2)), (AMBER, 1, (3, 8))):
        for k, value in enumerate(values):
            marks += digit(colour, value, side * 0.76 + (k - 0.5) * 0.24, 0.02, 0.15, 0.30, 0.036, UNLIT)
    for k, value in enumerate((0, 5, 2, 7)):
        cu = (-0.25, -0.11, 0.11, 0.25)[k]
        marks += digit(CLOCK, value, cu, 0.32, 0.085, 0.17, 0.022, UNLIT)
    marks += [(CLOCK, school.dot(0.0, v, 0.014, n=4)) for v in (0.285, 0.355)]
    marks += digit(AMBER, 2, 0.0, -0.07, 0.11, 0.22, 0.032)
    for colour, side in (("glow_red", -1), (AMBER, 1)):
        for k in range(5):
            lit = colour if k < 3 else UNLIT
            marks.append((lit, school.dot(side * 0.76 + (k - 2) * 0.09, -0.29, 0.027, n=6)))
    for k in range(9):
        marks.append((CLOCK if k < 4 else UNLIT, school.dot((k - 4) * 0.09, -0.35, 0.02, n=6)))
    return marks


@piece("Scoreboard01")
def scoreboard():
    """Blue case (chamfered, back on the wall); black face with red and amber score digits, a green clock, period digit and lamp
    rows cut into it; wire cage: four upright and three level bars with their ends bent into the case."""
    p = school.Prop("SL_Scoreboard_01")
    w, h = 1.16, 0.56
    outer = kit.rrect(-1.2, 1.2, -0.6, 0.6, 0.05, seg=1)
    hole = kit.rrect(-w, w, -h + 0.08, h - 0.08, 0.02, seg=1)
    kit.frame(p, BLUE, outer, hole, "y", -0.12, -0.0, bev=0.012)
    face = kit.rrect(-w - 0.005, w + 0.005, -h + 0.075, h - 0.075, 0.02, seg=1)
    kit.painted(p, "black", face, _score_marks(), lambda u, v: (u, -0.085, v), (0, -1, 0), depth=(0, 0.08, 0))
    for x in (-0.985, -0.51, 0.51, 0.985):
        lib.sweep(p, GALV, [(x, -0.11, -0.55), (x, -0.146, -0.53), (x, -0.146, 0.53), (x, -0.11, 0.55)], 0.006, n=4)
    for z in (-0.525, 0.16, 0.525):
        lib.sweep(p, GALV, [(-1.175, -0.11, z), (-1.15, -0.153, z), (1.15, -0.153, z), (1.175, -0.11, z)], 0.006, n=4)
    p.emit("light", "Digits", pos=(0.0, -0.1, 0.1), colour="red", range=1.5, intensity=0.5, flicker=False, when="on", shape="point")
    return p


def _flip_card(p, colour, value, cu, side, lean, layer):
    """One card of a pad on the rings: `side` -1 faces the front, 1 the back; `layer` 0 is the front card with the digit."""
    y_top, y_low = side * (0.012 + 0.006 * (2 - layer)), side * (lean + 0.006 * (2 - layer))
    z_top, z_low = 0.222, 0.032

    def place(u, v):
        f = (z_top - v) / (z_top - z_low)
        return (u, y_top + (y_low - y_top) * f, v)

    marks = digit("label_white", value, cu, 0.115, 0.055, 0.11, 0.018) if layer == 0 else []
    outline = kit.rrect(cu - 0.074, cu + 0.074, z_low, z_top + 0.012, 0.01, seg=1)
    kit.painted(p, colour if layer != 1 else "paper", outline, marks, place, (0, side, 0.2), depth=(0, -side * 0.0045, 0))


@piece("Scoreboard02")
def flip_scoreboard():
    """Wooden base; two end posts carrying a rod; two pads of cards (red and blue, front and back) on two rings each."""
    p = school.Prop("SL_Scoreboard_02")
    slab(p, DARK_WOOD, (-0.2, -0.1, 0.0), (0.2, 0.1, 0.026), r=0.02)
    for x in (-0.182, 0.182):
        slab(p, DARK, (x - 0.008, -0.012, 0.02), (x + 0.008, 0.012, 0.235), r=0.004, bev=0.003)
        disc(p, GALV, (x, 0, 0.228), 0.012, 0.028, axis="x")
    rod(p, GALV, (-0.187, 0, 0.228), (0.187, 0, 0.228), 0.0055, n=8)
    for colour, cu, front, back in ((RED, -0.082, 7, 3), (BLUE, 0.082, 4, 9)):
        for layer in range(3):
            _flip_card(p, colour, front, cu, -1, 0.062, layer)
            _flip_card(p, colour, back, cu, 1, 0.062, layer)
        for dx in (-0.045, 0.045):
            ring = [(cu + dx, 0.021 * cos(2 * pi * k / 12), 0.222 + 0.024 * sin(2 * pi * k / 12)) for k in range(12)]
            lib.sweep(p, GALV, ring, 0.0035, n=5, closed=True)
    return p


# ---- the wall hoop ------------------------------------------------------------------------------------------------------------

HOOP_FACE, HOOP_END = -1.72, -1.40           # the board's front face, and the upright hinge the board turns on
HOOP_PIVOT = -0.22                           # the swing hinge, far enough out that the folded frame clears the wall
HOOP_RIM_Y, HOOP_RIM_Z, HOOP_RIM = HOOP_FACE - 0.375, 0.05, 0.2286


def _hoop_wall(p):
    """What stays on the wall: two plates with screws and the two lower halves of the swing hinge."""
    for z in (0.75, -0.75):
        slab(p, GALV, (-0.17, -0.018, z - 0.13), (0.17, 0.0, z + 0.13), axis="y", r=0.02, bev=0.004)
        for x in (-0.125, 0.125):
            for dz in (-0.085, 0.085):
                school.screw(p, (x, -0.018, z + dz), "y", colour=DARK, radius=0.014, depth=0.01)
        slab(p, GALV, (-0.04, HOOP_PIVOT - 0.012, z - 0.062), (0.04, -0.012, z - 0.032), r=0.006, bev=0.003)
        slab(p, GALV, (-0.04, HOOP_PIVOT - 0.012, z + 0.032), (0.04, -0.012, z + 0.062), r=0.006, bev=0.003)
        rod(p, DARK, (0, HOOP_PIVOT, z - 0.07), (0, HOOP_PIVOT, z + 0.07), 0.016, n=8)


def _hoop_frame(p):
    """The folding frame: a knuckle on each plate, level arms and diagonal braces that open toward the board, two end posts and the
    cross tubes carrying the board's hinge."""
    pivot_y = HOOP_PIVOT
    for z in (0.75, -0.75):
        disc(p, BLUE, (0, pivot_y, z), 0.035, 0.06, n=10)
    for s in (-1, 1):
        x = s * 0.17
        rod(p, BLUE, (0, pivot_y, 0.75), (x, HOOP_END + 0.02, 0.75), 0.028, n=6)
        rod(p, BLUE, (s * 0.008, pivot_y, -0.75), (x, HOOP_END + 0.02, 0.10), 0.028, n=6)
        rod(p, BLUE, (s * 0.01, pivot_y, -0.73), (x * 0.55, HOOP_END * 0.55, 0.75), 0.018, n=6)
        rod(p, BLUE, (x, HOOP_END + 0.02, 0.07), (x, HOOP_END + 0.02, 0.79), 0.03, n=6)
    for z in (0.12, 0.72):
        rod(p, BLUE, (-0.17, HOOP_END + 0.02, z), (0.17, HOOP_END + 0.02, z), 0.026, n=6)
        slab(p, BLUE, (-0.03, HOOP_END - 0.03, z - 0.035), (0.03, HOOP_END + 0.03, z + 0.035), r=0.006)


def _hoop_board(p):
    """The board: its carrier behind, glass, aluminum frame, white target rectangle, padding round the lower edge."""
    back = HOOP_FACE + 0.024
    for z in (0.12, 0.72):
        slab(p, DARK, (-0.035, back + 0.02, z - 0.03), (0.035, HOOP_END - 0.02, z + 0.03), r=0.006)
        disc(p, GALV, (0, HOOP_END, z), 0.018, 0.14, n=8)
        slab(p, DARK, (-0.62, back - 0.012, z - 0.03), (0.62, back + 0.028, z + 0.03), axis="x", r=0.006)
    slab(p, DARK, (-0.05, back, -0.02), (0.05, back + 0.04, 0.78), r=0.008)
    for x in (-0.6, 0.6):
        slab(p, DARK, (x - 0.025, back - 0.008, -0.085), (x + 0.025, back + 0.022, 0.95), r=0.006)
    lib.block(p, "clear_glass", (-0.89, HOOP_FACE, -0.085), (0.89, HOOP_FACE + 0.016, 0.945))
    outer = kit.rrect(-0.915, 0.915, -0.11, 0.97, 0.02, seg=1)
    hole = kit.rrect(-0.875, 0.875, -0.07, 0.93, 0.01, seg=1)
    kit.frame(p, "office_grey", outer, hole, "y", HOOP_FACE - 0.014, HOOP_FACE + 0.032, bev=0.006)
    target = kit.rrect(-0.30, 0.30, 0.06, 0.51, 0.008, seg=1)
    inner = kit.rrect(-0.25, 0.25, 0.11, 0.46, 0.006, seg=1)
    kit.frame(p, WHITE, target, inner, "y", HOOP_FACE - 0.003, HOOP_FACE + 0.019, bev=0.002)
    slab(p, "navy", (-0.93, HOOP_FACE - 0.032, -0.135), (0.93, HOOP_FACE + 0.046, -0.072), axis="x", r=0.022, bev=0.008)
    for x in (-0.905, 0.905):
        slab(p, "navy", (x - 0.027, HOOP_FACE - 0.029, -0.10), (x + 0.027, HOOP_FACE + 0.043, 0.24), r=0.012)


def _rim_ring(radius, z, turn):
    return [(radius * cos(2 * pi * (k + turn) / 12), HOOP_RIM_Y + radius * sin(2 * pi * (k + turn) / 12), z) for k in range(12)]


def _hoop_rim(p):
    """The orange ring with its mounting block and two stays, and a net of crossing cords below it."""
    slab(p, ORANGE, (-0.09, HOOP_FACE - 0.022, -0.055), (0.09, HOOP_FACE + 0.004, 0.085), axis="y", r=0.012)
    slab(p, ORANGE, (-0.07, HOOP_RIM_Y + HOOP_RIM - 0.006, 0.03), (0.07, HOOP_FACE - 0.012, 0.062), r=0.006, bev=0.004)
    for x in (-0.055, 0.055):
        rod(p, ORANGE, (x, HOOP_FACE - 0.012, -0.035), (x * 1.9, HOOP_RIM_Y + HOOP_RIM * 0.82, HOOP_RIM_Z - 0.008), 0.008, n=6)
    lib.sweep(p, ORANGE, _rim_ring(HOOP_RIM, HOOP_RIM_Z, 0), 0.012, n=6, closed=True)
    levels = [_rim_ring(r, HOOP_RIM_Z - dz, turn) for r, dz, turn in
              ((HOOP_RIM, 0.004, 0), (0.185, 0.13, 0.5), (0.155, 0.26, 0), (0.148, 0.40, 0.5))]
    for step, (upper, lower) in enumerate(zip(levels, levels[1:])):
        for k in range(12):
            other = (k - 1) % 12 if step % 2 == 0 else (k + 1) % 12
            cord(p, NET, [upper[k], lower[k]], 0.0052, n=3)
            cord(p, NET, [upper[k], lower[other]], 0.0052, n=3)


@piece("WallHoop01")
def wall_hoop():
    """On the wall: two plates and hinge lugs. `Frame` swings flat to the side about the upright hinge on the plates; `Board`
    (glass, frame, padding, rim, net) rides on it and counter-turns so that it stays facing the court."""
    p = school.Prop("SL_WallHoop_01")
    _hoop_wall(p)
    with p.part("Frame", pivot=(0, HOOP_PIVOT, 0), kind="hinge", axis="z", limit=90):
        _hoop_frame(p)
    with p.part("Board", pivot=(0, HOOP_END, 0), kind="hinge", axis="z", limit=-90, on="Frame"):
        _hoop_board(p)
        _hoop_rim(p)
    return p


# ---- pommel horse -------------------------------------------------------------------------------------------------------------

def _superring(hy, hz, z, n=12, power=2.8):
    out = []
    for k in range(n):
        a = 2 * pi * (k + 0.5) / n
        c, s = cos(a), sin(a)
        out.append((hy * abs(c) ** (2 / power) * (1 if c > 0 else -1), z + hz * abs(s) ** (2 / power) * (1 if s > 0 else -1)))
    return out


def _horse_body(p):
    """Leather body with rounded ends, two seam bands."""
    stations = ((-0.80, 0.45), (-0.775, 0.68), (-0.73, 0.85), (-0.66, 0.95), (-0.55, 1.0), (-0.33, 1.0))
    ends = list(stations) + [(-x, f) for x, f in stations[::-1]]
    rings = [[(x, y, z) for y, z in _superring(0.18 * f, 0.135 * f, 0.945)] for x, f in ends]
    lib.skin(p, LEATHER, rings)
    for x in (-0.56, 0.56):
        lib.skin(p, HIDE, [[(x + dx, y, z) for y, z in _superring(0.1835, 0.1385, 0.945)] for dx in (-0.012, 0.012)])


def _horse_grip(p, x):
    top = 1.08
    for y in (-0.095, 0.095):
        slab(p, GALV, (x - 0.035, y - 0.03, top - 0.02), (x + 0.035, y + 0.03, top + 0.008), r=0.01, bev=0.003)
    arch = [(x, -0.095, top - 0.005), (x, -0.095, top + 0.062), (x, -0.062, top + 0.098), (x, 0.0, top + 0.105),
            (x, 0.062, top + 0.098), (x, 0.095, top + 0.062), (x, 0.095, top - 0.005)]
    lib.sweep(p, WOOD, arch, 0.021, n=8)


def _horse_leg(p, sx, sy):
    top = Vector((sx * 0.46, sy * 0.09, 0.85))
    foot = Vector((sx * 0.66, sy * 0.30, 0.025))
    mid = top.lerp(foot, 0.55)
    rod(p, BLUE, top, mid, 0.032, n=6)
    rod(p, GALV, top.lerp(foot, 0.5), foot, 0.023, n=6)
    rod(p, DARK, top.lerp(foot, 0.52), top.lerp(foot, 0.58), 0.038, n=6)
    knob = top.lerp(foot, 0.55)
    rod(p, RED, knob, knob + Vector((sx * 0.065, 0, 0)), 0.014, n=6)
    slab(p, RUBBER, (foot.x - 0.06, foot.y - 0.05, 0.0), (foot.x + 0.06, foot.y + 0.05, 0.03), r=0.016, bev=0.006)
    return top.lerp(foot, 0.78)


def chain(p, a, b, links, radius=0.02):
    """Chain links from a to b, each turned a quarter from the one before."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = way.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(way)
    step = (b - a).length / links
    for i in range(links):
        mid = a + way * step * (i + 0.5)
        across = side if i % 2 else up
        half = step * 0.62
        ring = [mid + way * (half * cos(2 * pi * k / 8)) + across * (radius * sin(2 * pi * k / 8)) for k in range(6)]
        lib.sweep(p, GALV, ring, 0.0055, n=3, closed=True)


@piece("PommelHorse01")
def pommel_horse():
    """Leather body (rounded ends) on a steel saddle; two arched wooden grips on metal feet; four splayed legs (blue sleeve, pin knob,
    steel inner tube, rubber foot); end braces; a chain with a turnbuckle holding the two ends."""
    p = school.Prop("SL_PommelHorse_01")
    _horse_body(p)
    slab(p, DARK, (-0.58, -0.12, 0.79), (0.58, 0.12, 0.83), axis="x", r=0.012)
    for x in (-0.46, 0.46):
        slab(p, DARK, (x - 0.07, -0.13, 0.815), (x + 0.07, 0.13, 0.865), axis="x", r=0.012)
    for x in (-0.21, 0.21):
        _horse_grip(p, x)
    low = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            low[(sx, sy)] = _horse_leg(p, sx, sy)
    for sx in (-1, 1):
        rod(p, BLUE, low[(sx, -1)], low[(sx, 1)], 0.018, n=8)
    ends = [(low[(sx, -1)] + low[(sx, 1)]) / 2 for sx in (-1, 1)]
    for sx, end in zip((-1, 1), ends):
        disc(p, DARK, end, 0.028, 0.04, axis="x", n=8)
    z = ends[0].z
    chain(p, ends[0], (-0.11, 0, z), 7)
    chain(p, (0.11, 0, z), ends[1], 7)
    rod(p, DARK, (-0.075, 0, z), (0.075, 0, z), 0.022, n=8)
    for x in (-0.095, 0.095):
        rod(p, GALV, (x - 0.035, 0, z), (x + 0.035, 0, z), 0.008, n=6)
    return p


# ---- vaulting box -------------------------------------------------------------------------------------------------------------

BOX_SECTION, BOX_WALL = 0.188, 0.032


def _half_x(z):
    return 0.75 - 0.19 * z


def _half_y(z):
    return 0.40 - 0.16 * z


def _box_wall(p, z0, z1, side, end):
    """One wall of a section: `end` False is a long side (faces -Y/+Y), True an end wall; a rounded hand hole through it."""
    z = z0 + (z1 - z0) * 0.58
    hole = [(None, kit.rrect(-0.085, 0.085, z - 0.027, z + 0.027, 0.026, seg=1))]
    if end:
        u = lambda h: _half_y(h) - BOX_WALL
        outline = [(-u(z0), z0), (u(z0), z0), (u(z1), z1), (-u(z1), z1)]
        kit.painted(p, WOOD, outline, hole, lambda a, v: (side * _half_x(v), a, v), (side, 0, 0.19), depth=(-side * BOX_WALL, 0, 0))
    else:
        outline = [(-_half_x(z0), z0), (_half_x(z0), z0), (_half_x(z1), z1), (-_half_x(z1), z1)]
        kit.painted(p, WOOD, outline, hole, lambda a, v: (a, side * _half_y(v), v), (0, side, 0.16), depth=(0, -side * BOX_WALL, 0))


def _box_section(p, index):
    z0 = 0.2 * index
    z1 = z0 + BOX_SECTION
    for side in (-1, 1):
        _box_wall(p, z0, z1, side, False)
        _box_wall(p, z0, z1, side, True)
    band = BOX_WALL + 0.006
    for s in (-1, 1):
        y = s * (_half_y(z0) - band)
        under = z0 - (0.016 if index else 0.0)
        lib.block(p, DARK_WOOD, (-_half_x(z0) + band, y - 0.007, under), (_half_x(z0) - band, y + 0.007, z0 + 0.04))
        x = s * (_half_x(z0) - band)
        lib.block(p, DARK_WOOD, (x - 0.007, -_half_y(z0) + band + 0.004, under),
                  (x + 0.007, _half_y(z0) - band - 0.004, z0 + 0.036))


def _box_top(p):
    hx, hy = _half_x(1.0), _half_y(1.0)
    rings = [kit.ring("z", z, kit.rrect(-hx - d, hx + d, -hy - d, hy + d, 0.06, seg=1))
             for z, d in ((0.986, 0.004), (1.012, 0.022), (1.06, 0.022), (1.088, 0.008), (1.10, -0.035))]
    kit.skin(p, rings, [LEATHER] * 6)
    seam = [kit.ring("z", z, kit.rrect(-hx - 0.025, hx + 0.025, -hy - 0.025, hy + 0.025, 0.062, seg=1)) for z in (1.02, 1.034)]
    kit.skin(p, seam, HIDE)


@piece("VaultBox01")
def vault_box():
    """Five hollow tapering sections with real hand holes and a locating lip each, the top pad on the fifth. Section2..5 lift off."""
    p = school.Prop("SL_VaultBox_01")
    _box_section(p, 0)
    for index in range(1, 5):
        with p.part(f"Section{index + 1}", pivot=(0, 0, 0.2 * index), kind="slide", axis="z", limit=0.3 + 0.08 * index):
            _box_section(p, index)
            if index == 4:
                _box_top(p)
    return p


# ---- springboard --------------------------------------------------------------------------------------------------------------

def _board_z(y):
    f = (y + 0.60) / 1.20
    return 0.035 + 0.175 * f ** 1.6


def _board_skin(p, colour, half, y0, y1, low, high, steps=10):
    rings = []
    for k in range(steps + 1):
        y = y0 + (y1 - y0) * k / steps
        z = _board_z(y)
        rings.append([(-half, y, z + low), (half, y, z + low), (half, y, z + high - 0.006), (half - 0.006, y, z + high),
                      (-half + 0.006, y, z + high), (-half, y, z + high - 0.006)])
    lib.skin(p, colour, rings)


def _spring(p, x, y, z0, z1, radius=0.04, turns=3):
    points = [(x + radius * cos(2 * pi * k / 8), y + radius * sin(2 * pi * k / 8), z0 + (z1 - z0) * k / (8 * turns))
              for k in range(8 * turns + 1)]
    lib.sweep(p, GALV, points, 0.008, n=4)


@piece("Springboard01")
def springboard():
    """A flat wooden base on rubber pads; a curved laminated board bolted at the front and rising to the back; two coil springs and a
    wooden block under its high end; a blue carpet with a white take-off line."""
    p = school.Prop("SL_Springboard_01")
    slab(p, DARK_WOOD, (-0.306, -0.60, 0.012), (0.306, 0.56, 0.045), axis="x", r=0.012)
    for x in (-0.25, 0.25):
        for y in (-0.53, 0.49):
            slab(p, RUBBER, (x - 0.045, y - 0.045, 0.0), (x + 0.045, y + 0.045, 0.02), r=0.012, bev=0.004)
    _board_skin(p, WOOD, 0.30, -0.60, 0.60, 0.0, 0.032)
    _board_skin(p, BLUE, 0.275, -0.34, 0.585, 0.028, 0.042)
    _board_skin(p, WHITE, 0.276, 0.31, 0.36, 0.0285, 0.0428, steps=2)
    for x in (-0.19, 0.19):
        _spring(p, x, 0.38, 0.05, _board_z(0.38) - 0.004)
        for z in (0.05, _board_z(0.38) - 0.006):
            disc(p, DARK, (x, 0.38, z), 0.052, 0.012, n=10)
    rod(p, HIDE, (-0.26, 0.04, 0.066), (0.26, 0.04, 0.066), 0.028, n=10)
    for x in (-0.22, 0.22):
        for y in (-0.55, -0.45):
            school.screw(p, (x, y, _board_z(y) + 0.032), "z", radius=0.012, depth=0.008)
    return p


# ---- balance beams ------------------------------------------------------------------------------------------------------------

def _beam_body(p, top, side):
    """The 5 m beam: a rounded wooden core covered in suede, end caps."""
    core = kit.rrect(-0.05, 0.05, top - 0.16, top - 0.012, 0.03, seg=2)
    kit.skin(p, [kit.ring("x", x, core) for x in (-2.49, 2.49)], side)
    pad = kit.rrect(-0.052, 0.052, top - 0.045, top, 0.02, seg=2)
    kit.skin(p, [kit.ring("x", x, pad) for x in (-2.492, 2.492)], LEATHER)
    cap = kit.rrect(-0.056, 0.056, top - 0.164, top + 0.002, 0.032, seg=2)
    for s in (-1, 1):
        kit.skin(p, [kit.ring("x", s * x, cap) for x in (2.47, 2.502)], DARK)


@piece("BalanceBeam01")
def balance_beam():
    """The beam 1.25 high on two stands: saddle, a sliding steel upright with pin knob, blue sleeve, splayed legs on rubber feet."""
    p = school.Prop("SL_BalanceBeam_01")
    _beam_body(p, 1.25, "fabric_brown")
    for x in (-1.9, 1.9):
        slab(p, DARK, (x - 0.1, -0.075, 1.065), (x + 0.1, 0.075, 1.10), axis="x", r=0.008)
        rod(p, GALV, (x, 0, 0.55), (x, 0, 1.08), 0.038, n=10)
        rod(p, BLUE, (x, 0, 0.16), (x, 0, 0.75), 0.055, n=10)
        rod(p, DARK, (x, 0, 0.72), (x, 0, 0.77), 0.064, n=10)
        rod(p, RED, (x, -0.05, 0.745), (x, -0.12, 0.745), 0.018, n=8)
        for sy in (-1, 1):
            lib.sweep(p, BLUE, [(x, sy * 0.02, 0.45), (x, sy * 0.42, 0.045)], 0.032, n=8)
            school.glide(p, x, sy * 0.42, 0.06, 0.055)
        for sx in (-1, 1):
            lib.sweep(p, BLUE, [(x, 0, 0.22), (x + sx * 0.32, 0, 0.045)], 0.028, n=8)
            school.glide(p, x + sx * 0.32, 0, 0.055, 0.055)
    rod(p, GALV, (-1.9, 0, 0.22), (1.9, 0, 0.22), 0.022, n=8)
    return p


@piece("BalanceBeam02")
def low_beam():
    """The practice beam, 0.30 high, resting in two padded blue base blocks with slip-proof soles."""
    p = school.Prop("SL_BalanceBeam_02")
    _beam_body(p, 0.30, DARK_WOOD)
    for x in (-1.85, 1.85):
        outline = [(-0.27, 0.02), (0.27, 0.02), (0.27, 0.07), (0.10, 0.19), (-0.10, 0.19), (-0.27, 0.07)]
        lib.prism(p, BLUE, outline, x - 0.11, x + 0.11, bevel=0.012, plane="x")
        slab(p, RUBBER, (x - 0.125, -0.285, 0.0), (x + 0.125, 0.285, 0.028), r=0.02, bev=0.006)
    return p


# ---- parallel bars --------------------------------------------------------------------------------------------------------------

def _bars_post(p, x, y):
    rod(p, BLUE, (x, y * 1.5, 0.08), (x, y, 0.95), 0.045, n=10)
    rod(p, GALV, (x, y * 1.03, 0.85), (x, y, 1.66), 0.03, n=10)
    rod(p, DARK, (x, y * 1.01, 0.91), (x, y * 0.98, 0.99), 0.054, n=10)
    rod(p, RED, (x, y, 0.95), (x + (0.09 if x > 0 else -0.09), y, 0.95), 0.016, n=8)
    slab(p, DARK, (x - 0.06, y - 0.035, 1.645), (x + 0.06, y + 0.035, 1.69), axis="x", r=0.01)


@piece("ParallelBars01")
def parallel_bars():
    """Two oval wooden rails 3.4 long, 0.48 apart; four adjustable uprights with collar knobs; a floor frame of two long and two cross
    beams on rubber pads."""
    p = school.Prop("SL_ParallelBars_01")
    for y in (-0.24, 0.24):
        lib.tube(p, WOOD, "x", [(-1.72, 0.012, 0.015, y, 1.715), (-1.69, 0.025, 0.033, y, 1.715), (1.69, 0.025, 0.033, y, 1.715),
                                (1.72, 0.012, 0.015, y, 1.715)], n=12)
        for x in (-1.15, 1.15):
            _bars_post(p, x, y)
    for x in (-1.15, 1.15):
        slab(p, BLUE, (x - 0.07, -0.55, 0.03), (x + 0.07, 0.55, 0.11), axis="x", r=0.025)
        for y in (-0.49, 0.49):
            slab(p, RUBBER, (x - 0.11, y - 0.09, 0.0), (x + 0.11, y + 0.09, 0.045), r=0.03, bev=0.008)
    for y in (-0.30, 0.30):
        slab(p, BLUE, (-1.14, y - 0.035, 0.045), (1.14, y + 0.035, 0.095), axis="x", r=0.015)
    return p


# ---- mini trampoline ------------------------------------------------------------------------------------------------------------

TRAMP_HALF, TRAMP_BED = 0.60, 0.37


def _tramp_z(y):
    """The frame slopes: low at the front, higher at the back."""
    return 0.38 + 0.14 * y / TRAMP_HALF


def _sloped(x, y, dz=0.0):
    return (x, y, _tramp_z(y) + dz)


def _sloped_slab(p, colour, outline, low, high):
    rings = [[_sloped(x, y, dz) for x, y in ring] for ring, dz in
             ((lib.inset(outline, 0.012), low), (outline, low + 0.012), (outline, high - 0.012), (lib.inset(outline, 0.012), high))]
    lib.skin(p, colour, rings)


def _tramp_springs(p):
    """A zigzag of cords from the bed's edge out to the frame on each side."""
    n = 8
    for turn in range(4):
        angle = turn * pi / 2
        points = []
        for k in range(2 * n + 1):
            u = -0.90 + 1.80 * k / (2 * n)
            v = TRAMP_BED if k % 2 == 0 else 0.475
            u *= v
            points.append(_sloped(u * cos(angle) - v * sin(angle), u * sin(angle) + v * cos(angle), 0.0))
        lib.sweep(p, GALV, points, 0.008, n=4)


@piece("Trampoline01")
def mini_trampoline():
    """A square steel frame sloping up to the back; four padded side rolls (red sides, blue front and back) over it; black bed hung
    on zigzag springs; four legs with rubber feet and two braces."""
    p = school.Prop("SL_Trampoline_01")
    h = TRAMP_HALF
    corners = [(-h + 0.07, -h + 0.07), (h - 0.07, -h + 0.07), (h - 0.07, h - 0.07), (-h + 0.07, h - 0.07)]
    lib.sweep(p, GALV, [_sloped(x, y, -0.02) for x, y in corners], 0.028, n=8, closed=True)
    bed = lib.chamfered(0, 0, TRAMP_BED + 0.012, TRAMP_BED + 0.012, 0.05)
    lib.skin(p, "black", [[_sloped(x, y, dz) for x, y in bed] for dz in (-0.006, 0.006)])
    _tramp_springs(p)
    for colour, x0, x1, y0, y1 in ((BLUE, -h, h, -h, -0.47), (BLUE, -h, h, 0.47, h), (RED, -h, -0.47, -0.47, 0.47),
                                   (RED, 0.47, h, -0.47, 0.47)):
        outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        _sloped_slab(p, colour, outline, -0.006, 0.06)
    for x, y in corners:
        foot = (x * 1.08, y * 1.08, 0.03)
        lib.sweep(p, GALV, [_sloped(x, y, -0.02), foot], 0.022, n=8)
        school.glide(p, foot[0], foot[1], 0.04, 0.045)
    for x in (-0.56, 0.56):
        rod(p, GALV, (x, -0.562, 0.11), (x, 0.562, 0.11), 0.015, n=6)
    return p


# ---- pull-up bar and hurdle -----------------------------------------------------------------------------------------------------

@piece("PullUpBar01")
def pull_up_bar():
    """A wall bar: two plates with four screws each, level arms and diagonal struts to the bar 0.5 out, two grips and end caps.
    Origin in the middle of the plates."""
    p = school.Prop("SL_PullUpBar_01")
    for x in (-0.55, 0.55):
        slab(p, DARK, (x - 0.06, -0.016, -0.24), (x + 0.06, 0.0, 0.24), axis="y", r=0.015, bev=0.004)
        for z in (-0.19, 0.19):
            for dx in (-0.03, 0.03):
                school.screw(p, (x + dx, -0.016, z), "y", radius=0.009, depth=0.006)
        rod(p, BLUE, (x, -0.008, 0.13), (x, -0.50, 0.13), 0.025, n=8)
        rod(p, BLUE, (x, -0.008, -0.17), (x, -0.40, 0.125), 0.02, n=8)
        disc(p, BLUE, (x, -0.50, 0.13), 0.035, 0.07, axis="x")
    rod(p, GALV, (-0.66, -0.50, 0.13), (0.66, -0.50, 0.13), 0.017, n=10)
    for x in (-0.30, 0.30, -0.645, 0.645):
        half = 0.09 if abs(x) < 0.5 else 0.022
        rod(p, RUBBER, (x - half, -0.50, 0.13), (x + half, -0.50, 0.13), 0.024, n=10)
    return p


def _hurdle_side(p, x):
    """An L-shaped side: a base rail reaching back toward the runner's side, the sleeve and the sliding upright."""
    lib.sweep(p, DARK, [(x, -0.36, 0.022), (x, 0.06, 0.022)], 0.022, n=8)
    for y in (-0.36, 0.06):
        school.glide(p, x, y, 0.03, 0.03)
    rod(p, DARK, (x, 0.03, 0.02), (x, 0.03, 0.46), 0.024, n=8)
    rod(p, GALV, (x, 0.03, 0.40), (x, 0.03, 0.74), 0.016, n=8)
    rod(p, YELLOW, (x, 0.03, 0.42), (x, 0.03, 0.47), 0.031, n=8)
    rod(p, YELLOW, (x, 0.0, 0.445), (x, -0.04, 0.445), 0.011, n=6)


@piece("Hurdle01")
def hurdle():
    """Two L-shaped steel sides with height collars; a white board with red stripes on top."""
    p = school.Prop("SL_Hurdle_01")
    for x in (-0.55, 0.55):
        _hurdle_side(p, x)
    stripes = [(RED, [(u, 0.685), (u + 0.12, 0.685), (u + 0.16, 0.77), (u + 0.04, 0.77)]) for u in (-0.55, -0.31, -0.07, 0.17, 0.41)]
    outline = kit.rrect(-0.6, 0.6, 0.69, 0.765, 0.018, seg=2)
    marks = [(c, [(u, min(max(v, 0.69), 0.765)) for u, v in o]) for c, o in stripes]
    kit.painted(p, WHITE, outline, marks, lambda u, v: (u, 0.012, v), (0, -1, 0), depth=(0, 0.034, 0))
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
