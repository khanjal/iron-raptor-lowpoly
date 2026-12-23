"""The class C motorhome (docs/assets/briefs/trailer-park.md, group 2). Faces -Y (hood to the front), curb side -X, wheels on the ground.

TP_Motorhome_01 (w x d x h, m)
  part           size                              where                                  attaches to
  chassis        two rails, cross members, axles   x +-0.49, z 0.40..0.52                 body and cab floors
  wheels         r 0.37 front, paired back         y -3.0 and 1.0                         axles
  hood           0.90 long, 1.70 wide, fenders     y -3.65..-2.75                         rails, firewall
  cab            floor 0.62, sides, windshield     y -2.75..-1.85                         chassis, body
  cab doors      CabDoor_L, CabDoor_R, window      x +-1.15                               hinged at the front
  seats, dash    two seats 0.46, dash, wheel       cab                                    floor
  body           2.60 x 5.60, floor 0.80, roof 3.32 y -1.85..3.75                         chassis
  cab opening    1.05 x 1.75, step down 0.18       front wall of the body                 body, cab
  bunk           2.50 x 1.50, sloped window front  y -3.35..-1.85, z 2.55..3.32           body, cab
  Door, Step     1.26 x 2.22 leaf, two treads      -X, y -0.97..0.29                      body
  windows        sliders                           sill 1.80                              walls
  washroom       1.15 x 1.20, BathDoor             back corner on +X                      walls, floor
  back           ladder to the roof, spare wheel   y 3.75                                 back wall
  lamps          head, turn, tail, markers, porch
  roof gear      vent 0.36, AC 0.70 x 1.0 x 0.28     on the roof
  grab handle    upright, two standoffs              ahead of the Door
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402,F401
import tp_common as tp  # noqa: E402

HALF, WALL = 1.30, 0.06
FLOOR, ROOF_IN, ROOF = 0.80, 3.20, 3.32
Y0, Y1 = -1.85, 3.75
CAB, CAB_FRONT, CAB_FLOOR = 1.15, -2.75, 0.62
BUNK, BUNK_Z = 1.25, 2.55
DOOR_Y = -0.97
FRONT_AXLE, REAR_AXLE, TIRE = -3.0, 1.0, 0.37


def _wave(z, thick, phase):
    """A waving band along the body side."""
    ys = [Y0 - 0.1 + 0.3 * k for k in range(21)]
    line = [(y, z + 0.14 * sin(y * 1.7 + phase)) for y in ys]
    return line + [(y, v + thick) for y, v in reversed(line)]


def _side(p, s):
    door = s < 0
    bottom = [(Y1, FLOOR)]
    if door:
        u0, u1 = DOOR_Y - tp.DOOR_GAP, DOOR_Y + tp.LEAF_W + tp.DOOR_GAP
        top = FLOOR + tp.LEAF_H + 0.022
        bottom += [(u1, FLOOR), (u1, top), (u0, top), (u0, FLOOR)]
    face = tp.side_face(s, HALF)
    windows = [(0.85, 1.95), (2.40, 3.40)] if door else [(-1.45, -0.35), (0.75, 1.85)]
    marks = [(tp.TEAL, _wave(1.42, 0.20, 0.0)), (tp.NAVY, _wave(1.16, 0.12, 0.6))]
    tp.plate(p, tp.WHITE, [(Y0, FLOOR), (Y0, ROOF), (Y1, ROOF)] + bottom, face, 0.0, -WALL, marks=marks, back=tp.CREAM,
             holes=[tp.round_rect(a, 1.80, b, 2.40, 0.12) for a, b in windows])
    for a, b in windows:
        tp.window(p, face, a, 1.80, b, 2.40)
    for u in (-1.6, 3.55):
        tp.lamp(p, tp.AMBER, face, u, 3.10, w=0.11, h=0.06)
    for a, b in ((Y0, DOOR_Y - 0.03), (DOOR_Y + tp.LEAF_W + 0.03, 0.58), (1.44, Y1)):
        tp.box(p, tp.GREY, s * 1.245, s * 1.295, a, b, 0.52, FLOOR + 0.002)
    if door:
        tp.door_trim(p, face, DOOR_Y - tp.DOOR_GAP, FLOOR, DOOR_Y + tp.LEAF_W + tp.DOOR_GAP, FLOOR + tp.LEAF_H + 0.022)
        tp.door_leaf(p, face, DOOR_Y, FLOOR + 0.008, True, tp.WHITE, tp.CREAM)
        tp.porch_lamp(p, face, DOOR_Y - 0.22, 2.45)
        _grab_handle(p, face, DOOR_Y - 0.18)


def _grab_handle(p, face, u):
    """An upright grab handle on two standoffs beside the doorway."""
    tp.tube(p, tp.GALV, [face(u, 1.35, -0.005), face(u, 1.40, 0.07), face(u, 1.95, 0.07), face(u, 2.0, -0.005)], 0.018)


def _roof_gear(p):
    """The vent and the air conditioner, as on the travel trailer."""
    tp.box(p, tp.PALE, -0.18, 0.18, 2.20, 2.56, ROOF - 0.005, ROOF + 0.10)
    tp.box(p, tp.WHITE, -0.35, 0.35, -0.20, 0.80, ROOF - 0.005, ROOF + 0.28)
    tp.box(p, tp.GREY, -0.30, 0.30, -0.24, -0.19, ROOF + 0.04, ROOF + 0.22)


def _body(p):
    tp.box(p, tp.WOOD, -HALF, HALF, Y0, Y1, 0.74, FLOOR)
    inner = HALF - WALL
    tp.box(p, tp.PALE, -inner, inner, Y0, Y1, ROOF_IN, ROOF)
    for s in (-1, 1):
        _side(p, s)
    front = tp.front_face(Y0)
    tp.plate(p, tp.WHITE, tp.rect(-inner, FLOOR, inner, ROOF_IN), front, 0.0, -WALL, back=tp.CREAM,
             holes=[tp.rect(-0.525, FLOOR - 0.1, 0.525, BUNK_Z), tp.rect(-1.19, BUNK_Z + 0.04, 1.19, 3.16)])
    back = tp.back_face(Y1)
    win = (-1.05, 1.80, -0.05, 2.40)
    tp.plate(p, tp.WHITE, tp.rect(-inner, FLOOR, inner, ROOF_IN), back, 0.0, -WALL, back=tp.CREAM, holes=[tp.round_rect(*win, 0.12)])
    tp.window(p, back, *win)
    for u in (-1.05, 1.05):
        tp.lamp(p, "glow_red", back, u, 1.0, w=0.14, h=0.24)
        tp.lamp(p, tp.AMBER, back, u, 3.10, w=0.11, h=0.06)
    tp.washroom(p, inner, Y1 - WALL, FLOOR, ROOF_IN + 0.01, tp.CREAM, tp.PALE)
    _ladder(p, 0.55, 0.90)
    _spare(p, -0.75, 1.30)


def _ladder(p, x0, x1):
    y = Y1 + 0.08
    for x in (x0, x1):
        tp.tube(p, tp.GALV, [(x, y, 0.95), (x, y, 3.36), (x, y - 0.20, 3.43), (x, y - 0.22, ROOF - 0.01)], 0.02)
        for z in (1.2, 2.9):
            tp.bar(p, tp.GALV, (x, Y1 - 0.01, z), (x, y, z), 0.016, n=4)
    for k in range(8):
        z = 1.05 + 0.30 * k
        tp.bar(p, tp.GALV, (x0, y, z), (x1, y, z), 0.015, n=4)


def _spare(p, x, z):
    tp.box(p, tp.DARK, x - 0.08, x + 0.08, Y1 - 0.01, Y1 + 0.07, z - 0.08, z + 0.08)
    tp.lathe(p, tp.RUBBER, [(Y1 + 0.06, 0.30), (Y1 + 0.09, TIRE - 0.02), (Y1 + 0.22, TIRE - 0.02), (Y1 + 0.25, 0.30)], at=(x, z),
             axis="y", n=14)
    tp.lathe(p, tp.GALV, [(Y1 + 0.24, 0.20), (Y1 + 0.265, 0.17)], at=(x, z), axis="y", n=12)


def _bunk(p):
    inner = BUNK - WALL
    profile = [(Y0, BUNK_Z), (-3.15, BUNK_Z), (-3.35, 2.76), (-2.95, ROOF), (Y0, ROOF)]
    for s in (-1, 1):
        tp.plate(p, tp.WHITE, profile, tp.side_face(s, BUNK), 0.0, -WALL, back=tp.CREAM)
        tp.lamp(p, tp.AMBER, tp.side_face(s, BUNK), -2.9, 3.14, w=0.10, h=0.06)
    lip = [(Y0, BUNK_Z), (-3.15, BUNK_Z), (-3.35, 2.76), (-3.30, 2.78), (-3.13, 2.60), (Y0, 2.60)]
    tp.prism(p, tp.WHITE, lip, "x", -inner, inner)
    tp.prism(p, tp.PALE, [(Y0, ROOF), (-2.95, ROOF), (-2.89, 3.23), (Y0, 3.23)], "x", -inner, inner)
    length = (0.40 ** 2 + 0.56 ** 2) ** 0.5
    slope = tp.slope_face(-3.35, 2.76, -2.95, ROOF)
    win = (-0.75, 0.17, 0.75, 0.52)
    tp.plate(p, tp.WHITE, tp.rect(-inner, 0.0, inner, length), slope, 0.0, -0.05, back=tp.CREAM, holes=[tp.round_rect(*win, 0.10)])
    tp.window(p, slope, *win, panes=3, wall=0.05, r=0.10)


def _cab_outline():
    return [(CAB_FRONT, 0.80), (-2.56, 0.80), (-2.50, CAB_FLOOR), (Y0, CAB_FLOOR), (Y0, BUNK_Z), (-2.45, BUNK_Z), (CAB_FRONT, 1.45)]


def _cab_side(p, s):
    face = tp.side_face(s, CAB)
    hole = [(-2.70, 0.84), (-2.54, 0.84), (-2.48, 0.67), (-1.93, 0.67), (-1.93, 2.47), (-2.40, 2.47), (-2.70, 1.52)]
    leaf = [(-2.69, 0.85), (-2.535, 0.85), (-2.475, 0.68), (-1.94, 0.68), (-1.94, 2.46), (-2.393, 2.46), (-2.69, 1.515)]
    glass = [(-2.56, 1.58), (-2.03, 1.58), (-2.03, 2.33), (-2.33, 2.33)]
    tp.plate(p, tp.WHITE, _cab_outline(), face, 0.0, -0.05, holes=[hole], back=tp.GREY)
    with p.part("CabDoor_R" if s > 0 else "CabDoor_L", pivot=face(-2.70, 0.85, 0.012), kind=tp.HINGE, axis="z", limit=-s * 70.0):
        tp.plate(p, tp.WHITE, leaf, face, 0.0, -0.045, holes=[glass], back=tp.GREY)
        tp.plate(p, tp.GLASS, glass, face, -0.018, -0.024)
        tp.plate(p, tp.DARK, tp.rect(-2.14, 1.38, -2.01, 1.43), face, 0.022, -0.004)
        tp.box(p, tp.DARK, s * 1.155, s * 1.29, -2.66, -2.62, 1.55, 1.58)
        tp.box(p, tp.DARK, s * 1.24, s * 1.31, -2.68, -2.60, 1.45, 1.80)


def _windshield(p):
    length = (0.30 ** 2 + 1.10 ** 2) ** 0.5
    slope = tp.slope_face(CAB_FRONT, 1.45, -2.45, BUNK_Z)
    hole = tp.round_rect(-1.03, 0.10, 1.03, length - 0.08, 0.10)
    tp.plate(p, tp.WHITE, tp.rect(-CAB + 0.05, 0.0, CAB - 0.05, length), slope, 0.0, -0.05, holes=[hole], back=tp.GREY)
    tp.plate(p, tp.GLASS, tp.round_rect(-1.035, 0.095, 1.035, length - 0.075, 0.10), slope, -0.022, -0.028)
    tp.plate(p, tp.DARK, tp.rect(-0.02, 0.09, 0.02, length - 0.07), slope, -0.01, -0.04)
    for s in (-1, 1):
        tp.bar(p, tp.DARK, slope(s * 0.15, 0.13, 0.015), slope(s * 0.70, 0.30, 0.015), 0.012, n=4)


def _seat(p, x):
    tp.box(p, tp.DARK, x - 0.14, x + 0.14, -2.24, -1.98, CAB_FLOOR, 0.92)
    tp.box(p, "fabric_grey", x - 0.23, x + 0.23, -2.36, -1.90, 0.92, 1.06)
    tp.box(p, "fabric_grey", x - 0.23, x + 0.23, -2.00, -1.88, 1.05, 1.80)


def _controls(p):
    tp.box(p, tp.DARK, -1.10, 1.10, -2.73, -2.48, 1.22, 1.45)
    tp.box(p, tp.GREY, -1.10, 1.10, -2.73, -2.67, CAB_FLOOR, 1.23)
    tp.bar(p, tp.DARK, (0.72, -2.52, 1.28), (0.72, -2.34, 1.36), 0.025)
    ring = [(0.72 + 0.20 * cos(2 * pi * k / 12), -2.33 + 0.09 * sin(2 * pi * k / 12), 1.36 + 0.18 * sin(2 * pi * k / 12))
            for k in range(12)]
    tp.lib.sweep(p, tp.BLACK, ring, 0.02, n=4, closed=True)
    for a in (0, 4, 8):
        tp.bar(p, tp.BLACK, (0.72, -2.335, 1.36), ring[a], 0.012, n=4)


def _cab(p):
    floor = [(CAB, -2.55), (CAB, Y0), (-CAB, Y0), (-CAB, -2.55), (-0.84, -2.55), (-0.84, -2.73), (0.84, -2.73), (0.84, -2.55)]
    tp.plate(p, tp.DARK, floor, tp.top_face(CAB_FLOOR), 0.0, -0.06)
    tp.box(p, tp.DARK, -CAB, CAB, Y0 - 0.02, Y0 + 0.005, 0.56, FLOOR - 0.004)
    tp.box(p, tp.WHITE, -CAB + 0.05, CAB - 0.05, CAB_FRONT, CAB_FRONT + 0.05, 0.80, 1.45)
    for s in (-1, 1):
        _cab_side(p, s)
        _seat(p, s * 0.74)
    _windshield(p)
    _controls(p)


def _hood(p):
    profile = [(-3.65, 0.55), (CAB_FRONT + 0.01, 0.55), (CAB_FRONT + 0.01, 1.45), (-3.52, 1.30), (-3.65, 1.14)]
    tp.prism(p, tp.WHITE, profile, "x", -0.84, 0.84)
    front = tp.front_face(-3.65)
    bars = [(tp.GALV, tp.rect(-0.40, 0.72 + 0.09 * k, 0.40, 0.76 + 0.09 * k)) for k in range(4)]
    tp.plate(p, tp.DARK, tp.round_rect(-0.44, 0.68, 0.44, 1.08, 0.06), front, 0.012, -0.004, marks=bars)
    for s in (-1, 1):
        tp.lamp(p, "lamp_shade", front, s * 0.63, 0.98, w=0.22, h=0.16)
        tp.lamp(p, tp.AMBER, front, s * 0.63, 0.74, w=0.18, h=0.08)
        ahead = [(-3.60, 0.55), (-3.60, 0.70), (-3.36, 0.92), (CAB_FRONT, 0.92), (CAB_FRONT, 0.84), (-3.27, 0.84), (-3.46, 0.68),
                 (-3.46, 0.55)]
        behind = [(CAB_FRONT, 0.92), (-2.68, 0.92), (-2.50, 0.72), (-2.50, 0.62), (-2.55, 0.62), (-2.60, 0.76), (CAB_FRONT, 0.84)]
        tp.prism(p, tp.WHITE, ahead, "x", s * 0.835, s * 1.17)
        tp.prism(p, tp.WHITE, behind, "x", s * 0.835, s * 1.095)        # narrower beside the cab door, which swings past it
    tp.box(p, tp.GALV, -1.16, 1.16, -3.70, -3.58, 0.40, 0.58)


def _chassis(p):
    for s in (-1, 1):
        tp.box(p, tp.DARK, s * 0.45, s * 0.53, -3.60, 3.60, 0.40, 0.52)
        tp.wheel(p, s, 0.86, 1.14, FRONT_AXLE, TIRE, role="Wheel_F" + ("R" if s > 0 else "L"))
        with p.part("Wheel_B" + ("R" if s > 0 else "L"), pivot=(s * 1.01, REAR_AXLE, 0.36), kind=tp.SPIN, axis="x", limit=360.0):
            tp.wheel(p, s, 0.76, 1.0, REAR_AXLE, 0.36)
            tp.wheel(p, s, 1.02, 1.26, REAR_AXLE, 0.36)
    for y, z in ((FRONT_AXLE, TIRE), (REAR_AXLE, 0.36)):
        tp.bar(p, tp.DARK, (-1.05, y, z), (1.05, y, z), 0.045)
        for s in (-1, 1):
            tp.box(p, tp.DARK, s * 0.45, s * 0.53, y - 0.08, y + 0.08, z - 0.02, 0.41)
    for y in (-3.4, -2.2, -1.2, 0.2, 1.9, 2.8, 3.55):
        tp.box(p, tp.DARK, -0.54, 0.54, y - 0.05, y + 0.05, 0.50, 0.745 if y > Y0 else 0.565)


def motorhome_01():
    """Class C motorhome: chassis, hood, cab with two doors, seats and wheel, body, over-cab bunk, side Door and Step, washroom."""
    p = tp.Prop("TP_Motorhome_01")
    _chassis(p)
    _hood(p)
    _cab(p)
    _body(p)
    _bunk(p)
    _roof_gear(p)
    tp.steps(p, -1, HALF, DOOR_Y + 0.155, DOOR_Y + 1.105, (0.54, 0.28), 0.742)
    return p


MODELS = {"TP_Motorhome_01": motorhome_01}
