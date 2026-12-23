"""Mailboxes, park signs, boom gate and notice board (docs/assets/briefs/trailer-park.md, group 2). Face -Y. The park's name is invented.

TP_MailboxRow_01  plank 2.6 x 0.22 on three posts at 1.0; eight hollow boxes 0.17 x 0.48 x 0.22, four faded colors, numbers, a Lid and a Flag
                  each, all shut; letters lie inside box 6.
TP_MailboxRow_02  cluster unit 0.78 x 0.45 on a pedestal, 1.58 high: twelve small doors with plates, mail slot, two parcel doors.
TP_ParkSign_01    brick base 2.8 x 0.5 x 0.6 with cap, two piers, board 2.2 x 1.1 with name, star and pine, planting strip, two lamps.
TP_ParkSign_02    two pipes 5.5, light box 2.6 x 1.3 with the name, letter board 2.2 x 0.8, arrow.
TP_BoomGate_01    cabinet 0.40 x 0.35 x 1.05 on a slab, Arm 4.5 with red bands and counterweight (0 to 85), fork post with a stop plate.
TP_ParkBoard_01   two posts, board 1.0 x 0.8 under a roof: rules, map, notices.
TP_SpeedSign_01, TP_OfficeSign_01  a post with a plate.
"""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402,F401
import leaf_lib as leaf  # noqa: E402
import tp_common as tp  # noqa: E402

NAME_TOP, NAME_LOW = "STARLITE PINES", "MOBILE HOME PARK"
BRICK, CAP = "brick", "concrete"
BOX_COLORS = ("fabric_blue", "siding_green", "barn_red", "office_grey")
MAIL_BOX = 5                  # box 6 has letters lying in it


def _arch(cu, z0, half, height, steps=8):
    """A mailbox's end: flat foot, straight sides, round top."""
    rise = height - half
    top = [(cu + half * cos(pi * k / steps), z0 + rise + half * sin(pi * k / steps)) for k in range(steps + 1)]
    return [(cu - half, z0), (cu + half, z0)] + top


def _mailbox(p, k, x, z0):
    """One hollow box with its Lid and Flag."""
    color = BOX_COLORS[k % 4]
    half, front, back, skin = 0.085, -0.24, 0.24, 0.008
    face = tp.front_face(front)
    tp.plate(p, color, _arch(x, z0, half, 0.22), face, 0.0, -(back - front - skin),
             holes=[_arch(x, z0 + skin, half - skin, 0.22 - 2 * skin)])
    tp.prism(p, color, _arch(x, z0, half, 0.22), "y", back - skin, back)
    with p.part(f"Lid{k + 1}", pivot=(x, front - 0.004, z0 + 0.004), kind=tp.HINGE, axis="x", limit=100.0):
        tp.plate(p, color, _arch(x, z0, half + 0.004, 0.224), face, 0.016, 0.001,
                 marks=tp.text_marks(tp.TAG, str(k + 1), x, z0 + 0.06, 0.016))
        tp.box(p, tp.DARK, x - 0.02, x + 0.02, front - 0.03, front - 0.014, z0 + 0.16, z0 + 0.185)
    if k == MAIL_BOX:
        tp.box(p, tp.PAPER, x - 0.055, x + 0.04, front + 0.015, front + 0.085, z0 + skin, z0 + skin + 0.01)
        tp.box(p, "tan_uniform", x - 0.03, x + 0.065, front + 0.045, front + 0.12, z0 + skin + 0.009, z0 + skin + 0.019)
    side = x + half + 0.006
    with p.part(f"Flag{k + 1}", pivot=(side, 0.05, z0 + 0.09), kind=tp.HINGE, axis="x", limit=90.0):
        tp.box(p, tp.RED, side - 0.004, side + 0.004, 0.04, 0.06, z0 + 0.08, z0 + 0.25)
        tp.box(p, tp.RED, side - 0.004, side + 0.004, -0.03, 0.04, z0 + 0.19, z0 + 0.25)
    tp.box(p, tp.DARK, x + half - 0.004, side - 0.003, 0.035, 0.065, z0 + 0.075, z0 + 0.105)


def mailbox_row_01():
    """Eight rural boxes on a plank on three posts, each with a Lid and a Flag."""
    p = tp.Prop("TP_MailboxRow_01")
    for x in (-1.1, 0.0, 1.1):
        tp.box(p, "wood_dark", x - 0.05, x + 0.05, -0.05, 0.05, 0.0, 0.96)
    tp.box(p, tp.WOOD, -1.3, 1.3, -0.11, 0.11, 0.955, 1.0)
    for k in range(8):
        _mailbox(p, k, -1.12 + 0.32 * k, 0.999)
    return p


def _cluster_door(p, role, u0, v0, u1, v1, number, face):
    def build():
        plate_at = tp.rect((u0 + u1) / 2 - 0.05, v1 - 0.065, (u0 + u1) / 2 + 0.05, v1 - 0.015)
        marks = [(tp.TAG, plate_at)] + tp.text_marks(tp.BLACK, number, (u0 + u1) / 2, v1 - 0.058, 0.007)
        tp.plate(p, tp.GREY, tp.rect(u0, v0, u1, v1), face, 0.01, -0.004, marks=marks)
        tp.plate(p, tp.DARK, tp.circle(u1 - 0.04, (v0 + v1) / 2 - 0.02, 0.012), face, 0.018, 0.006)
    if role is None:
        build()
        return
    with p.part(role, pivot=face(u0, v0, 0.012), kind=tp.HINGE, axis="z", limit=-100.0):
        build()


def mailbox_row_02():
    """Metal cluster unit on a pedestal: twelve small doors, an outgoing slot and two parcel doors."""
    p = tp.Prop("TP_MailboxRow_02")
    tp.box(p, tp.CONCRETE, -0.30, 0.30, -0.22, 0.22, 0.0, 0.06)
    tp.box(p, tp.DARK, -0.12, 0.12, -0.10, 0.10, 0.05, 0.55)
    tp.box(p, "metal_galv", -0.39, 0.39, -0.22, 0.22, 0.54, 1.53)
    tp.box(p, tp.DARK, -0.41, 0.41, -0.245, 0.245, 1.52, 1.58)
    face = tp.front_face(-0.22)
    for k in range(12):
        col, row = k % 3, k // 3
        u, v = -0.36 + 0.245 * col, 1.30 - 0.14 * row
        _cluster_door(p, "Door1" if k == 4 else None, u, v, u + 0.23, v + 0.125, str(k + 1), face)
    tp.plate(p, tp.DARK, tp.rect(-0.14, 1.44, 0.14, 1.50), face, 0.014, -0.004, marks=[(tp.BLACK, tp.rect(-0.11, 1.462, 0.11, 1.478))])
    for k, u in enumerate((-0.36, 0.01)):
        _cluster_door(p, f"ParcelDoor{k + 1}", u, 0.57, u + 0.35, 0.86, "P" + str(k + 1), face)
    return p


def _star(cu, cv, outer, inner):
    return [(cu + (inner if k % 2 else outer) * sin(pi * k / 5), cv + (inner if k % 2 else outer) * cos(pi * k / 5)) for k in range(10)]


def _pine(cu, v0):
    return [(cu - 0.035, v0), (cu + 0.035, v0), (cu + 0.035, v0 + 0.08), (cu + 0.22, v0 + 0.08), (cu + 0.08, v0 + 0.21),
            (cu + 0.17, v0 + 0.21), (cu + 0.05, v0 + 0.34), (cu + 0.11, v0 + 0.34), (cu, v0 + 0.47), (cu - 0.11, v0 + 0.34),
            (cu - 0.05, v0 + 0.34), (cu - 0.17, v0 + 0.21), (cu - 0.08, v0 + 0.21), (cu - 0.22, v0 + 0.08), (cu - 0.035, v0 + 0.08)]


def _planting(p):
    """Five small plants of leaf tufts, unevenly spaced in the planting strip."""
    rng = Random(41)
    style = leaf.Foliage(count=20, length=0.11, width=0.065, floor=0.065, base=0.065, stems=None)
    for x, y, size in ((-1.27, -0.45, 1.0), (-0.98, -0.47, 0.75), (-0.27, -0.44, 0.9), (0.28, -0.46, 1.1), (1.17, -0.45, 0.85)):
        leaf.heap(p, [(x, y, 0.11, 0.11 * size, 0.08 * size, 0.09 * size)], rng, style)


def park_sign_01():
    """Low brick entrance sign: base, two piers, painted board with the name, a star over a pine, planting strip and two lamps."""
    p = tp.Prop("TP_ParkSign_01")
    mortar = [("stucco", tp.rect(-1.4, z, 1.4, z + 0.012)) for z in (0.11, 0.22, 0.33, 0.44)]
    for y, face in ((-0.25, tp.front_face(-0.25)), (0.25, tp.rear_reading_face(0.25))):
        tp.plate(p, BRICK, tp.rect(-1.4, 0.0, 1.4, 0.55), face, 0.0, -0.05, marks=mortar)
    tp.box(p, BRICK, -1.4, 1.4, -0.20, 0.20, 0.0, 0.55)
    tp.box(p, CAP, -1.45, 1.45, -0.29, 0.29, 0.54, 0.62)
    for x in (-1.25, 1.25):
        tp.box(p, BRICK, x - 0.15, x + 0.15, -0.18, 0.18, 0.61, 1.75)
        tp.box(p, CAP, x - 0.19, x + 0.19, -0.22, 0.22, 1.74, 1.83)
    marks = tp.text_marks(tp.NAVY, NAME_TOP, 0.0, 0.89, 0.0235) + tp.text_marks("barn_red", NAME_LOW, 0.0, 0.70, 0.0195)
    marks += [(tp.GREEN, _pine(0.0, 1.07)), ("gold", _star(0.0, 1.62, 0.09, 0.038))]
    for face in (tp.front_face(-0.06), tp.rear_reading_face(0.06)):
        tp.plate(p, tp.CREAM, tp.rect(-1.1, 0.62, 1.1, 1.72), face, 0.0, -0.055, marks=marks)
    tp.box(p, "dirt", -1.5, 1.5, -0.65, -0.24, 0.0, 0.07)
    _planting(p)
    for x in (-0.75, 0.75):
        tp.cylinder(p, tp.DARK, (x, -0.58), 0.05, 0.14, 0.02, n=8)
        tp.bar(p, tp.DARK, (x, -0.60, 0.12), (x, -0.52, 0.19), 0.05, n=8)
    return p


def park_sign_02():
    """Tall old pole sign: two pipes, a light box with the name, a letter board and an arrow."""
    p = tp.Prop("TP_ParkSign_02")
    for x in (-0.75, 0.75):
        tp.cylinder(p, tp.GALV, (x, 0.0), 0.0, 4.25, 0.07, n=10)
        tp.cylinder(p, tp.CONCRETE, (x, 0.0), 0.0, 0.08, 0.20, n=10)
    tp.box(p, tp.TEAL, -1.34, 1.34, -0.17, 0.17, 4.18, 5.50)
    name = tp.text_marks(tp.NAVY, "STARLITE", 0.0, 4.98, 0.045) + tp.text_marks(tp.NAVY, "PINES", 0.0, 4.66, 0.045)
    name += tp.text_marks("barn_red", NAME_LOW, 0.0, 4.36, 0.022)
    lots = tp.text_marks(tp.BLACK, "LOTS FOR RENT", 0.0, 3.56, 0.026)
    rows = [("siding_grey", tp.rect(-1.05, z, 1.05, z + 0.008)) for z in (3.48, 3.76, 3.92)]
    for side, make in ((-1, tp.front_face), (1, tp.rear_reading_face)):
        tp.plate(p, "lamp_shade", tp.round_rect(-1.24, 4.27, 1.24, 5.42, 0.12), make(side * 0.17), 0.02, -0.004, marks=name)
        tp.plate(p, tp.TAG, tp.rect(-1.1, 3.30, 1.1, 4.10), make(side * 0.08), 0.0, -0.02, marks=rows + lots)
    tp.box(p, tp.DARK, -1.12, 1.12, -0.062, 0.062, 3.28, 4.12)
    arrow = [(-0.95, 2.74), (0.45, 2.74), (0.45, 2.58), (0.95, 2.92), (0.45, 3.26), (0.45, 3.10), (-0.95, 3.10)]
    for side, make in ((-1, tp.front_face), (1, tp.back_face)):
        tp.plate(p, tp.MUSTARD, arrow, make(side * 0.075), 0.0, -0.04)
    tp.box(p, tp.DARK, -0.76, 0.76, -0.036, 0.036, 2.88, 2.96)
    return p


def boom_gate_01():
    """Cabinet on a slab, a banded Arm with a counterweight turning about y, and a fork rest post."""
    p = tp.Prop("TP_BoomGate_01")
    hub = -2.25
    tp.box(p, tp.CONCRETE, hub - 0.35, hub + 0.35, -0.32, 0.32, 0.0, 0.07)
    tp.box(p, tp.MUSTARD, hub - 0.20, hub + 0.20, -0.175, 0.175, 0.06, 1.05)
    tp.box(p, tp.DARK, hub - 0.22, hub + 0.22, -0.19, 0.19, 1.04, 1.09)
    tp.plate(p, tp.DARK, tp.rect(hub - 0.13, 0.20, hub + 0.13, 0.62), tp.front_face(-0.175), 0.008, -0.004)
    tp.bar(p, tp.DARK, (hub, -0.17, 0.92), (hub, -0.24, 0.92), 0.05, n=10)
    with p.part("Arm", pivot=(hub, -0.24, 0.92), kind=tp.HINGE, axis="y", limit=-85.0):
        bands = [(tp.RED, tp.rect(hub + 0.35 + 0.6 * k, 0.8, hub + 0.65 + 0.6 * k, 1.0)) for k in range(7)]
        face = tp.front_face(-0.24)
        tp.plate(p, tp.TAG, tp.rect(hub - 0.12, 0.875, hub + 4.5, 0.965), face, 0.05, 0.0, marks=bands, back=tp.TAG)
        tp.box(p, tp.DARK, hub - 0.55, hub - 0.11, -0.30, -0.18, 0.80, 1.04)
        tp.bar(p, tp.GALV, (hub, -0.28, 0.92), (hub, -0.305, 0.92), 0.035, n=8)
    end = 2.12
    tp.box(p, tp.CONCRETE, end - 0.15, end + 0.15, -0.415, -0.115, 0.0, 0.06)
    tp.cylinder(p, tp.GALV, (end, -0.265), 0.05, 0.84, 0.04, n=10)
    tp.box(p, tp.DARK, end - 0.04, end + 0.04, -0.33, -0.20, 0.83, 0.874)
    for y in (-0.33, -0.216):
        tp.box(p, tp.DARK, end - 0.04, end + 0.04, y, y + 0.016, 0.87, 0.95)
    tp.plate(p, tp.RED, tp.circle(end, 0.62, 0.14, n=8), tp.front_face(-0.30), 0.012, -0.004,
             marks=tp.text_marks(tp.TAG, "STOP", end, 0.595, 0.01))
    return p


def _notices(p, face):
    for u, v, w, h, color in ((0.12, 1.42, 0.16, 0.22, tp.PAPER), (0.30, 1.40, 0.14, 0.18, "lamp_shade"),
                              (0.16, 1.10, 0.20, 0.20, "egg_blue")):
        lines = [(tp.DARK, tp.rect(u + 0.02, v + 0.04 + 0.04 * k, u + w - 0.02, v + 0.052 + 0.04 * k)) for k in range(int(h / 0.05))]
        tp.plate(p, color, tp.rect(u, v, u + w, v + h), face, 0.004, -0.004, marks=lines)


def park_board_01():
    """Rules board under a small roof: title, rule lines, a map of the park and notices."""
    p = tp.Prop("TP_ParkBoard_01")
    for x in (-0.53, 0.53):
        tp.box(p, "wood_dark", x - 0.045, x + 0.045, -0.045, 0.045, 0.0, 1.90)
    face = tp.front_face(-0.03)
    marks = tp.text_marks(tp.NAVY, "PARK RULES", 0.0, 1.70, 0.012)
    marks += [(tp.DARK, tp.rect(-0.43, 1.55 - 0.07 * k, -0.08 - 0.03 * (k % 3), 1.57 - 0.07 * k)) for k in range(8)]
    tp.plate(p, tp.CREAM, tp.rect(-0.50, 0.98, 0.50, 1.80), face, 0.0, -0.05, marks=marks)
    roads = [("siding_grey", tp.rect(0.03, 1.12, 0.05, 1.62)), ("siding_grey", tp.rect(-0.02, 1.36, 0.10, 1.38))]
    tp.plate(p, "siding_green", tp.rect(-0.02, 1.12, 0.10, 1.62), face, 0.004, -0.004, marks=roads)
    _notices(p, face)
    tp.prism(p, "roof_green", [(-0.16, 1.84), (0.0, 1.97), (0.16, 1.84), (0.16, 1.88), (0.0, 2.02), (-0.16, 1.88)], "x", -0.66, 0.66)
    tp.box(p, "wood_dark", -0.60, 0.60, -0.04, 0.04, 1.82, 1.975)
    return p


def _post_sign(name, width, z0, z1, color, marks):
    p = tp.Prop(name)
    tp.cylinder(p, tp.GALV, (0.0, 0.03), 0.0, z1 - 0.05, 0.03, n=8)
    tp.plate(p, color, tp.round_rect(-width / 2, z0, width / 2, z1, 0.05), tp.front_face(0.004), 0.016, -0.004, marks=marks, back=tp.GREY)
    return p


def speed_sign_01():
    """Post with a plate: 5 MPH, kids at play."""
    marks = tp.text_marks(tp.BLACK, "5 MPH", 0.0, 1.50, 0.020) + tp.text_marks(tp.BLACK, "KIDS AT", 0.0, 1.33, 0.012)
    marks += tp.text_marks(tp.BLACK, "PLAY", 0.0, 1.22, 0.012)
    return _post_sign("TP_SpeedSign_01", 0.64, 1.15, 1.67, "paint_yellow", marks)


def office_sign_01():
    """Post with a plate: OFFICE and an arrow."""
    arrow = [(-0.22, 1.21), (0.08, 1.21), (0.08, 1.16), (0.22, 1.245), (0.08, 1.33), (0.08, 1.28), (-0.22, 1.28)]
    marks = tp.text_marks(tp.TAG, "OFFICE", 0.0, 1.39, 0.018) + [(tp.TAG, arrow)]
    return _post_sign("TP_OfficeSign_01", 0.76, 1.12, 1.55, tp.NAVY, marks)


MODELS = {"TP_MailboxRow_01": mailbox_row_01, "TP_MailboxRow_02": mailbox_row_02, "TP_ParkSign_01": park_sign_01,
          "TP_ParkSign_02": park_sign_02, "TP_BoomGate_01": boom_gate_01, "TP_ParkBoard_01": park_board_01,
          "TP_SpeedSign_01": speed_sign_01, "TP_OfficeSign_01": office_sign_01}
