"""The two travel trailers of the park (docs/assets/briefs/trailer-park.md, group 2). Faces -Y (hitch in front), curb side -X.

TP_TravelTrailer_01 (w x d x h, m)
  part         size                              where                               attaches to
  frame        rails 0.08 x 0.15, cross bars     x +-0.79, z 0.41..0.56              floor, axles, tongue
  floor        2.60 x 6.60 x 0.06                top 0.62, notched over the wheels   frame
  side walls   0.06, swoosh of two bands         x +-1.30, z 0.62..3.14              floor
  shell        front raked 0.35, rounded back    between the side walls              floor, side walls
  back wall    0.06 with a window                y 3.24..3.30                        shell
  Door         1.26 x 2.22 x 0.05, window        -X, y 1.20..2.46                    hinged at its front edge
  Step         two treads 0.95 wide, slides      under the door                      runners under the floor
  windows      1.1 x 0.6 (two a side), 1.4 back  sill 1.62                           walls
  awning       3.6 x 2.3 striped, tube, arms     -X, 3.00 falling to 2.86            wall
  washroom     1.15 x 1.20, BathDoor 1.06        back corner on +X                   walls, floor
  wheels       r 0.34, two axles, fenders        y -0.04 and 0.80                    frame
  tongue       A bars, coupler, jack, 2 gas      y -3.3..-4.55                       frame
  stabilizers  four scissor jacks                corners                             frame
  roof         vent box 0.36, AC 0.70 x 1.0      top 3.14                            shell
  lamps        2 tail, 4 markers, porch          walls

TP_TravelTrailer_02
  frame        rails, cross bars                 x +-0.70, z 0.34..0.49              floor
  floor        2.50 x 4.60 x 0.06                top 0.55                            frame
  side walls   0.06, Z band with a metal line    x +-1.25                            floor
  shell        roof and ends in 26 planes        peak 3.01                           side walls
  Door         1.26 x 2.22, window               -X, y -1.33..-0.07                  hinged at its front edge
  Step         two treads                        under the door                      floor
  windows      front 1.5 x 0.55 (3 panes, visor), one a side, one back                walls
  wheels       r 0.32, one axle, hub caps        y 0.38 (42 % from the rear)         frame
  tongue       A bars, coupler, one gas          y -2.2..-3.5                        frame
"""

import sys
from math import asin, cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402,F401
import tp_common as tp  # noqa: E402

AWNING_STRIPE = "fabric_red"
TAIL = "glow_red"
FRAME_01_X = 0.79


def _swoosh(points, thick):
    """A band of constant height along a (y, z) line."""
    return points + [(y, z + thick) for y, z in reversed(points)]


# ===== TP_TravelTrailer_01 ========================================================================================================
OUTER_1 = [(-3.30, 0.62), (-3.30, 1.88), (-2.95, 2.92), (-2.90, 3.05), (-2.80, 3.12), (-2.66, 3.14),
           (3.00, 3.14), (3.15, 3.12), (3.25, 3.05), (3.30, 2.92)]
THICK_1 = [0.06, 0.06, 0.08, 0.10, 0.12, 0.12, 0.10, 0.08, 0.06]
HALF_1, WALL = 1.30, 0.06
DOOR_Y_1 = 1.20
AXLES_1 = (-0.04, 0.80)
NOTCH_1 = (-0.40, 1.15)
SWOOSH = [(-3.4, 1.06), (2.55, 1.06), (3.0, 2.30), (3.4, 2.40)]        # bends behind the last window and the door


def _side_1(p, s):
    door = s < 0
    bottom = [(3.30, 0.62)]
    if door:
        u0, u1 = DOOR_Y_1 - tp.DOOR_GAP, DOOR_Y_1 + tp.LEAF_W + tp.DOOR_GAP
        bottom += [(u1, 0.62), (u1, 0.62 + tp.LEAF_H + 0.012), (u0, 0.62 + tp.LEAF_H + 0.012), (u0, 0.62)]
    bottom += [(NOTCH_1[1], 0.62), (NOTCH_1[1], 0.74), (NOTCH_1[0], 0.74), (NOTCH_1[0], 0.62)]
    face = tp.side_face(s, HALF_1)
    windows = [(-2.30, -1.20), (-0.85, 0.25) if door else (0.20, 1.30)]
    marks = [(tp.TEAL, _swoosh(SWOOSH, 0.20)), (tp.MUSTARD, _swoosh([(y, z - 0.20) for y, z in SWOOSH], 0.10))]
    tp.plate(p, tp.WHITE, OUTER_1 + bottom, face, 0.0, -WALL, marks=marks, back=tp.CREAM,
             holes=[tp.round_rect(a, 1.62, b, 2.22, 0.12) for a, b in windows])
    for a, b in windows:
        tp.window(p, face, a, 1.62, b, 2.22)
    arch = [(-0.48, 0.56), (-0.48, 0.67), (-0.34, 0.81), (1.08, 0.81), (1.185, 0.70), (1.185, 0.56), (NOTCH_1[1], 0.56),
            (NOTCH_1[1], 0.74), (NOTCH_1[0], 0.74), (NOTCH_1[0], 0.56)]
    tp.plate(p, tp.GALV, arch, face, 0.022, -0.004)
    for u in (-2.85, 3.10):
        tp.lamp(p, tp.AMBER, face, u, 2.55, w=0.10, h=0.06)
    if door:
        tp.door_trim(p, face, DOOR_Y_1 - tp.DOOR_GAP, 0.62, DOOR_Y_1 + tp.LEAF_W + tp.DOOR_GAP, 2.852)
        tp.door_leaf(p, face, DOOR_Y_1, 0.625, False, tp.WHITE, tp.CREAM, marks=marks)
        tp.porch_lamp(p, face, 2.72, 2.30)


def _back_1(p):
    face = tp.back_face(3.30)
    win = (-1.20, 1.62, 0.0, 2.22)
    tp.plate(p, tp.WHITE, tp.rect(-1.24, 0.62, 1.24, 2.92), face, 0.0, -WALL, back=tp.CREAM, holes=[tp.round_rect(*win, 0.12)])
    tp.window(p, face, *win)
    for u in (-0.95, 0.95):
        tp.lamp(p, TAIL, face, u, 0.90, w=0.20, h=0.12)


def _running_1(p):
    for s in (-1, 1):
        tp.box(p, tp.DARK, s * 0.75, s * 0.83, -3.30, 3.30, 0.41, 0.562)
        tp.wheel_well(p, s, 0.96, 1.242, NOTCH_1[0], NOTCH_1[1], 0.56, 0.762, tp.CREAM)
        for k, y in enumerate(AXLES_1):
            tp.wheel(p, s, 1.02, 1.24, y, 0.34, role=f"Wheel_{k}{'R' if s > 0 else 'L'}")
            tp.box(p, tp.DARK, s * 0.75, s * 0.83, y - 0.10, y + 0.10, 0.31, 0.42)
        for y in (-2.95, 2.95):
            _jack(p, s * FRAME_01_X, y)
    for y in AXLES_1:
        tp.bar(p, tp.DARK, (-1.04, y, 0.34), (1.04, y, 0.34), 0.035)
    for y in (-3.26, -1.8, 1.9, 3.26):
        tp.box(p, tp.DARK, -0.76, 0.76, y - 0.04, y + 0.04, 0.45, 0.555)


def _jack(p, x, y):
    tp.cylinder(p, tp.GALV, (x, y), 0.0, 0.03, 0.10)
    for way in (-1, 1):
        tp.bar(p, tp.GALV, (x, y + way * 0.06, 0.02), (x, y - way * 0.14, 0.415), 0.022, n=4)
    tp.box(p, tp.DARK, x - 0.05, x + 0.05, y - 0.19, y + 0.19, 0.39, 0.415)


def _tongue(p, y_root, y_tip, half, z):
    """The A of two bars with its coupler and a jack on a small wheel."""
    for s in (-1, 1):
        tp.bar(p, tp.DARK, (s * half, y_root, z), (s * 0.02, y_tip, z), 0.045, n=4)
    tp.box(p, tp.DARK, -0.07, 0.07, y_tip - 0.14, y_tip + 0.10, z - 0.045, z + 0.035)
    tp.lathe(p, tp.GALV, [(z + 0.03, 0.055), (z + 0.08, 0.04), (z + 0.10, 0.015)], at=(0.0, y_tip - 0.08))
    y = y_tip + 0.30
    tp.box(p, tp.DARK, -0.14, 0.14, y - 0.06, y + 0.06, z - 0.02, z + 0.035)
    tp.cylinder(p, tp.GALV, (0.0, y), 0.12, z + 0.30, 0.03, n=8)
    tp.bar(p, tp.DARK, (0.0, y, z + 0.29), (0.14, y, z + 0.29), 0.012, n=4)
    for s in (-1, 1):
        tp.box(p, tp.DARK, s * 0.028, s * 0.04, y - 0.03, y + 0.03, 0.06, 0.16)
    tp.lathe(p, tp.RUBBER, [(-0.027, 0.06), (-0.015, 0.075), (0.015, 0.075), (0.027, 0.06)], at=(y, 0.075), axis="x")


def _tray(p, y, z, width, tanks, radius=0.16):
    tp.box(p, tp.DARK, -width, width, y - 0.19, y + 0.19, z - 0.025, z)
    for x in tanks:
        tp.cylinder_tank(p, x, y, z - 0.04, 0.72, radius)


def _awning(p):
    def sheet(u, v, d=0.0):
        return (-(HALF_1 + v), u, 3.00 - 0.14 * v / 2.3 + d)       # nearly level: the open door passes under

    stripes = [(AWNING_STRIPE, tp.rect(-0.35 + 0.45 * k, -0.1, -0.35 + 0.45 * k + 0.225, 2.4)) for k in range(8)]
    tp.plate(p, tp.CREAM, tp.rect(-0.35, 0.02, 3.25, 2.3), sheet, 0.0, -0.014, marks=stripes, back=tp.CREAM)
    tp.box(p, tp.GALV, -1.36, -1.296, -0.36, 3.26, 2.965, 3.025)
    tp.bar(p, tp.GALV, (-3.62, -0.40, 2.855), (-3.62, 3.30, 2.855), 0.05, n=8)
    for y in (-0.30, 3.20):
        tp.bar(p, tp.GALV, (-3.62, y, 2.84), (-1.31, y, 0.90), 0.022, n=4)
        tp.bar(p, tp.GALV, (-1.33, y, 2.96), (-3.62, y, 2.83), 0.022, n=4)
        tp.box(p, tp.DARK, -1.34, -1.296, y - 0.04, y + 0.04, 0.84, 0.96)


def travel_trailer_01():
    """Box trailer: shell, floor, frame, two axles, tongue with two cylinders, awning, Door, Step, washroom."""
    p = tp.Prop("TP_TravelTrailer_01")
    tp.notched_floor(p, tp.WOOD, HALF_1, -3.30, 3.30, 0.56, 0.62, 0.96, *NOTCH_1)
    inner = tp.offset_path(OUTER_1, THICK_1)
    tp.band(p, OUTER_1, inner, HALF_1 - WALL, [tp.WHITE] * 2 + [tp.PALE] * 7, tp.CREAM)
    for s in (-1, 1):
        _side_1(p, s)
    _back_1(p)
    tp.washroom(p, HALF_1 - WALL, 3.30 - WALL, 0.62, 3.03, tp.CREAM, tp.PALE)
    _running_1(p)
    tp.steps(p, -1, HALF_1, DOOR_Y_1 + 0.155, DOOR_Y_1 + 1.105, (0.40, 0.20), 0.562)
    _tongue(p, -3.15, -4.42, FRAME_01_X, 0.47)
    _tray(p, -3.64, 0.54, 0.48, (-0.19, 0.19))
    _awning(p)
    tp.box(p, tp.PALE, -0.18, 0.18, 1.0, 1.36, 3.135, 3.24)
    tp.box(p, tp.WHITE, -0.35, 0.35, -1.3, -0.3, 3.135, 3.42)
    tp.box(p, tp.GREY, -0.30, 0.30, -1.34, -1.29, 3.18, 3.36)
    return p


# ===== TP_TravelTrailer_02 ========================================================================================================
FRONT_2 = [(-2.28, 0.55), (-2.37, 0.70), (-2.43, 0.95), (-2.45, 1.25), (-2.45, 1.55), (-2.45, 2.20), (-2.43, 2.37), (-2.37, 2.53),
           (-2.27, 2.67), (-2.11, 2.78), (-1.88, 2.87), (-1.52, 2.94), (-0.85, 2.99)]
OUTER_2 = FRONT_2 + [(0.0, 3.01)] + [(-y, z) for y, z in reversed(FRONT_2)]        # the canned ham: close planes where it bends
HALF_2, FLOOR_2 = 1.25, 0.55
DOOR_Y_2 = -1.33
AXLE_2, CUT_Z, CUT_R = 0.38, 0.32, 0.42                 # the axle 42 % of the length from the rear
Z_BAND = [(-2.7, 1.12), (-0.50, 1.12), (0.45, 0.82), (2.7, 0.82), (2.7, 1.22), (0.55, 1.22), (-0.40, 1.52), (-2.7, 1.52)]
Z_LINE = [(-2.7, 1.085), (-0.505, 1.085), (0.445, 0.785), (2.7, 0.785), (2.7, 1.255), (0.555, 1.255), (-0.395, 1.555), (-2.7, 1.555)]


def _arc_over(y, z, r, z_floor, steps=8):
    """The points of the arc of a circle above z_floor, from its far (+y) end to its near end."""
    a0 = asin((z_floor - z) / r)
    return [(y + r * cos(a), z + r * sin(a)) for a in (a0 + (pi - 2 * a0) * k / steps for k in range(steps + 1))]


def _side_2(p, s):
    door = s < 0
    bottom = []
    arc = _arc_over(AXLE_2, CUT_Z, CUT_R, FLOOR_2)
    bottom += arc
    if door:
        u0, u1 = DOOR_Y_2 - tp.DOOR_GAP, DOOR_Y_2 + tp.LEAF_W + tp.DOOR_GAP
        top = FLOOR_2 + tp.LEAF_H + 0.012
        bottom += [(u1, FLOOR_2), (u1, top), (u0, top), (u0, FLOOR_2)]
    face = tp.side_face(s, HALF_2)
    a, b = (0.18, 1.23) if door else (-0.75, 0.35)
    tp.plate(p, tp.CREAM, OUTER_2 + bottom, face, 0.0, -WALL, marks=[(tp.GALV, Z_LINE), (tp.TEAL, Z_BAND)], back=tp.PALE,
             holes=[tp.round_rect(a, 1.60, b, 2.20, 0.14)])
    tp.window(p, face, a, 1.60, b, 2.20, r=0.14)
    trim = _arc_over(AXLE_2, CUT_Z, CUT_R + 0.04, FLOOR_2 - 0.02)
    tp.plate(p, tp.GALV, trim + _arc_over(AXLE_2, CUT_Z, CUT_R, FLOOR_2 - 0.02)[::-1], face, 0.016, -0.004)
    for u in (-2.20, 2.20):
        tp.lamp(p, tp.AMBER, face, u, 2.30, w=0.09, h=0.06)
    if door:
        tp.door_trim(p, face, DOOR_Y_2 - tp.DOOR_GAP, FLOOR_2, DOOR_Y_2 + tp.LEAF_W + tp.DOOR_GAP, FLOOR_2 + tp.LEAF_H + 0.012)
        tp.door_leaf(p, face, DOOR_Y_2, FLOOR_2 + 0.005, False, tp.TEAL, tp.PALE)
        tp.porch_lamp(p, face, 0.04, 2.35)


def _shell_2(p):
    inner = tp.offset_path(OUTER_2, WALL)
    low, high = tp.TEAL, tp.CREAM
    for a, b, colors in ((0, 5, [low] * 4), (5, 22, [high] * 16), (22, 27, [low] * 4)):
        tp.band(p, OUTER_2[a:b], inner[a:b], HALF_2 - WALL, colors, tp.PALE)
    half = HALF_2 - WALL
    for face, win, panes in ((tp.front_face(-2.45), (-0.75, 1.60, 0.75, 2.15), 3), (tp.back_face(2.45), (-0.50, 1.60, 0.50, 2.15), 2)):
        tp.plate(p, high, tp.rect(-half, 1.55, half, 2.20), face, 0.0, -WALL, back=tp.PALE, holes=[tp.round_rect(*win, 0.12)])
        tp.window(p, face, *win, panes=panes)
    tp.box(p, tp.GALV, -0.82, 0.82, -2.60, -2.445, 2.20, 2.225)
    for u in (-0.95, 0.95):
        tp.lamp(p, TAIL, tp.back_face(2.45), u, 1.38, w=0.12, h=0.16)


def travel_trailer_02():
    """The 1950s trailer: one curve for roof and ends, Z band, one axle, one cylinder, Door and Step."""
    p = tp.Prop("TP_TravelTrailer_02")
    half_cut = (CUT_R ** 2 - (FLOOR_2 - CUT_Z) ** 2) ** 0.5
    y0, y1 = AXLE_2 - half_cut, AXLE_2 + half_cut
    tp.notched_floor(p, tp.WOOD, HALF_2, -2.30, 2.30, 0.49, 0.55, 0.93, y0, y1)
    _shell_2(p)
    for s in (-1, 1):
        _side_2(p, s)
        tp.wheel_well(p, s, 0.93, 1.192, y0, y1, 0.49, 0.765, tp.PALE)
        tp.wheel(p, s, 0.97, 1.19, AXLE_2, 0.32, role=f"Wheel_{'R' if s > 0 else 'L'}")
        tp.box(p, tp.DARK, s * 0.66, s * 0.74, -2.24, 2.24, 0.34, 0.492)
    tp.bar(p, tp.DARK, (-0.99, AXLE_2, 0.32), (0.99, AXLE_2, 0.32), 0.035)
    for y in (-2.2, -0.8, 0.9, 2.2):
        tp.box(p, tp.DARK, -0.67, 0.67, y - 0.035, y + 0.035, 0.39, 0.485)
    tp.steps(p, -1, HALF_2, DOOR_Y_2 + 0.155, DOOR_Y_2 + 1.105, (0.34, 0.17), 0.492)
    _tongue(p, -2.05, -3.35, 0.70, 0.41)
    _tray(p, -2.72, 0.48, 0.34, (0.0,))
    return p


MODELS = {"TP_TravelTrailer_01": travel_trailer_01, "TP_TravelTrailer_02": travel_trailer_02}
