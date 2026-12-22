"""Telephones and booths of the roadside theme. Fronts face -Y (wall phone: back at y = 0, origin at the mount's middle), origin mid-base. Brief: docs/assets/briefs/roadside.md (B).

RS_PhoneBooth_01 parts (size, where, touches)
  floor plate 0.95 x 0.95 x 0.05; four posts 0.06 square from it to the header; lit header 0.95 x 0.95 x 0.12 on the posts
  back and side walls: kick panels, rails and glass between the posts; phone board on two back rails, phone box on the board,
  handset hung on the box's side, armored cord from the box's foot to the handset's foot; book shelf under the phone, seat shelf
  HingeDoor: left leaf, hinged on the left post; FoldDoor: right leaf, hinged on HingeDoor's far edge (rides on it), folds inward
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from math import cos, sin

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

CHROME, DARK, BLACK, PANEL, GLASS = "metal_galv", "metal_dark", "black", "office_grey", "clear_glass"
PAINT = "label_blue"                                   # the kick panels and the phone board
LIT, RED = "glow_white", "label_red"
FRONT_PLANE, LEAF = -0.445, 0.015                    # the door's middle and half its thickness
EDGE = 0.415                                          # inner face of the front posts
SWING = 87        # degrees the hinged leaf opens; the other folds twice as far, so that both stand by the jamb and leave the way in


def _glass(p, lo, hi):
    """A pane as a thin closed slab."""
    kit.block(p, GLASS, lo, hi, r=0.001, bev=0.001)


def _wall(p, side):
    """One glazed wall: side is "back", "left" or "right"."""
    def box(colour, u0, u1, z0, z1, half):
        at = 0.445
        if side == "back":
            lo, hi = (u0, at - half, z0), (u1, at + half, z1)
        else:
            x = -at if side == "left" else at
            lo, hi = (x - half, u0, z0), (x + half, u1, z1)
        p.box(colour, [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)])

    u = 0.418
    box(CHROME, -u, u, 0.045, 0.11, 0.022)
    box(PAINT, -u, u, 0.1, 0.56, 0.012)
    for k in range(3):
        box("concrete", -u + 0.04, u - 0.04, 0.19 + 0.12 * k, 0.215 + 0.12 * k, 0.018)
    box(CHROME, -u, u, 0.54, 0.6, 0.022)
    box(GLASS, -u, u, 0.59, 2.34, 0.004)
    box(CHROME, -u, u, 2.33, 2.385, 0.022)
    for z in ((1.08, 1.72) if side == "back" else (1.08,)):
        box(CHROME, -u, u, z, z + 0.04, 0.018)


def _header(p):
    """The lit box on top with a handset drawn on each side."""
    road.rounded_slab(p, "office_grey", kit.rrect(-0.475, 0.475, -0.475, 0.475, 0.04, seg=2), "z", 2.375, 2.5, 0.02, steps=1)
    ear = [(-0.14, 2.405), (-0.06, 2.405), (-0.055, 2.432), (0.055, 2.432), (0.06, 2.405), (0.14, 2.405), (0.135, 2.452),
           (0.09, 2.47), (-0.09, 2.47), (-0.135, 2.452)]
    for place, out in ((lambda u, v: (u, -0.481, v), (0, -1, 0)), (lambda u, v: (-u, 0.481, v), (0, 1, 0)),
                       (lambda u, v: (-0.481, -u, v), (-1, 0, 0)), (lambda u, v: (0.481, u, v), (1, 0, 0))):
        road.card(p, LIT, road.rect(-0.38, 2.392, 0.38, 2.483), [("black_b", ear)], place, out, tuple(-0.008 * c for c in out))
    kit.disc(p, "glow_amber", (0, 0.05, 2.372), 0.12, 0.012, n=16, axis="z")
    p.emit("light", "Ceiling", (0, 0.05, 2.34), color="#fff4d6", energy=3)


def _phone(p):
    """The wall telephone, its handset and armored cord, the book shelf and the seat."""
    kit.block(p, "book_blue", (-0.21, 0.405, 1.09), (0.21, 0.432, 1.76), r=0.03)
    road.rounded_slab(p, BLACK, kit.rrect(-0.12, 0.13, 1.2, 1.66, 0.03, 0.05, seg=3), "y", 0.29, 0.41, 0.012)
    kit.painted(p, "porcelain", road.rect(-0.07, 1.55, 0.09, 1.625), [(BLACK, road.rect(-0.04, 1.58, 0.06, 1.595))],
                road.face_front(0.284), road.FRONT, depth=(0, 0.01, 0))
    for row in range(4):
        for col in range(3):
            p.box("hair_grey", (-0.04 + 0.05 * col, 0.286, 1.36 + 0.045 * row), (0.035, 0.012, 0.032))
    kit.block(p, "hair_grey", (0.015, 0.272, 1.225), (0.095, 0.295, 1.3), r=0.01)
    kit.block(p, BLACK, (0.03, 0.266, 1.238), (0.08, 0.276, 1.268), r=0.005, bev=0.002)
    # hook and handset on the left side
    kit.block(p, "hair_grey", (-0.165, 0.33, 1.52), (-0.115, 0.37, 1.545), r=0.006)
    road.pill(p, "shoe_black", (-0.17, 0.35, 1.35), (-0.17, 0.35, 1.585), 0.022)
    for z in (1.37, 1.565):
        kit.disc(p, "shoe_black", (-0.17, 0.327, z), 0.042, 0.05, n=12)
    road.hose(p, "fabric_grey", [(-0.17, 0.35, 1.355), (-0.2, 0.34, 0.99), (-0.04, 0.3, 0.99), (-0.05, 0.34, 1.21)], 0.01, n=6,
              segments=12)
    # the book shelf under the phone, on two brackets, and its directory
    road.rounded_slab(p, "grey_cat", kit.rrect(-0.3, 0.3, 0.2, 0.44, 0.04, 0.005, seg=1), "z", 0.91, 0.935, 0.006, steps=1)
    for x in (-0.24, 0.24):
        lib.rod(p, "grey_cat", (x, 0.28, 0.918), (x, 0.44, 0.78), 0.012)
        kit.block(p, "grey_cat", (x - 0.02, 0.425, 0.55), (x + 0.02, 0.445, 0.8), r=0.005, bev=0.002)
    for colour, z0, z1, x0 in (("book_red", 0.933, 0.945, 0.0), ("paper", 0.944, 0.985, 0.006), ("book_red", 0.984, 0.996, 0.0)):
        kit.block(p, colour, (-0.09 + x0, 0.23 + x0, z0), (0.15, 0.4, z1), r=0.008, bev=0.003, axis="z")
    road.rounded_slab(p, "wood_light", kit.rrect(0.17, 0.438, 0.06, 0.438, 0.09, 0.005, seg=2), "z", 0.47, 0.5, 0.008, steps=1)
    for y in (0.14, 0.36):
        lib.rod(p, "grey_cat", (0.3, y, 0.478), (0.44, y, 0.36), 0.012)


def _leaf(p, x0, x1):
    """One glazed door leaf between x0 and x1 in the door plane."""
    outer = kit.rrect(x0, x1, 0.57, 2.37, 0.008, seg=1)
    hole = kit.rrect(x0 + 0.04, x1 - 0.04, 0.615, 2.32, 0.02, seg=1)
    kit.frame(p, "siding_grey", outer, hole, "y", FRONT_PLANE - LEAF, FRONT_PLANE + LEAF, bev=0.004)
    _glass(p, (x0 + 0.032, FRONT_PLANE - 0.004, 0.607), (x1 - 0.032, FRONT_PLANE + 0.004, 2.328))
    kit.block(p, "siding_grey", (x0, FRONT_PLANE - LEAF, 0.062), (x1, FRONT_PLANE + LEAF, 0.592), r=0.008, bev=0.004)
    for side in (-1, 1):
        y = FRONT_PLANE + side * (LEAF + 0.002)
        kit.block(p, "truck_blue", (x0 + 0.05, y - 0.004, 0.13), (x1 - 0.05, y + 0.004, 0.51), r=0.02, bev=0.002)


def _doors(p):
    """Two leaves: the first swings in on the left post, the second folds back along it."""
    pivot_a = (-EDGE + LEAF, FRONT_PLANE, 1.2)
    joint = (0.0, FRONT_PLANE - LEAF, 1.2)
    kit.knuckles(p, "fur_grey", "z", pivot_a, (0.3, 2.1), LEAF, (-1, 0, 0), 0.02, length=0.06)
    with p.part("HingeDoor", pivot=pivot_a, axis="z", limit=SWING):
        kit.barrel(p, "fur_grey", "z", pivot_a, 0.3, 2.1, LEAF)
        _leaf(p, pivot_a[0], -0.0015)
    with p.part("FoldDoor", pivot=joint, axis="z", limit=-2 * SWING, on="HingeDoor"):
        _leaf(p, 0.0015, EDGE - 0.0035)
        for z in (0.45, 1.2, 1.95):
            kit.disc(p, "fur_grey", (0.0, joint[1], z), 0.009, 0.14, n=8, axis="z")
        road.pill(p, "office_dark", (0.391, joint[1] - 0.024, 1.0), (0.391, joint[1] - 0.024, 1.3), 0.012)
        for z in (1.03, 1.27):
            p.box("office_dark", (0.391, joint[1] - 0.01, z), (0.02, 0.028, 0.025))


def phone_booth():
    """An aluminum and glass booth with a folding door.

    Paint sections (swatch -> name):
    metal_dark -> Floor
    metal_galv -> Frame
    office_grey -> Roof
    glow_white -> Sign panels
    black_b -> Sign symbols
    glow_amber -> Ceiling lamp
    label_blue -> Wall panels
    concrete -> Wall ribs
    clear_glass -> Glass
    book_blue -> Phone board
    black -> Telephone
    porcelain -> Instruction card
    hair_grey -> Phone fittings
    shoe_black -> Handset
    fabric_grey -> Phone cord
    grey_cat -> Shelf and brackets
    book_red -> Directory cover
    paper -> Directory pages
    wood_light -> Seat
    siding_grey -> Door frames
    truck_blue -> Door panels
    fur_grey -> Hinges
    office_dark -> Door handle
    """
    p = kit.prop("RS_PhoneBooth_01")
    road.rounded_slab(p, DARK, kit.rrect(-0.475, 0.475, -0.475, 0.475, 0.03, seg=2), "z", 0.0, 0.05, 0.01)
    for x in (-0.445, 0.445):
        for y in (-0.445, 0.445):
            kit.block(p, CHROME, (x - 0.03, y - 0.03, 0.04), (x + 0.03, y + 0.03, 2.39), r=0.012, bev=0.004, axis="z")
    for side in ("back", "left", "right"):
        _wall(p, side)
    kit.block(p, CHROME, (-0.42, -0.468, 2.372), (0.42, -0.422, 2.385), r=0.004, bev=0.002)
    for z0, z1 in ((2.352, 2.376), (0.04, 0.068)):          # stops in front of the shut door close the daylight above and below it
        p.box(CHROME, (0, -0.469, (z0 + z1) / 2), (0.89, 0.011, z1 - z0))
    _header(p)
    _phone(p)
    _doors(p)
    return p




WOOD, TRIM, PANELS = "wood_dark", "wood_light", "brown_coat"
WOOD_EDGE = 0.405


def _handset(p, x, y, z0, z1, size=1.0):
    """An upright handset: two round cups on a grip, cups facing the phone."""
    road.pill(p, "shoe_black", (x, y, z0), (x, y, z1), 0.019 * size)
    for z in (z0 + 0.025 * size, z1 - 0.025 * size):
        kit.disc(p, "shoe_black", (x, y + 0.022 * size, z), 0.034 * size, 0.04 * size, n=8)


def _cradle(p, x, y, top, wall, half=0.031):
    """Two prongs beside the grip of a handset at (x, y), their tops under its upper cup, joined at the back to the case at x = wall."""
    for side in (-1, 1):
        p.box(CHROME, (x + side * half, y + 0.032, top - 0.008), (0.012, 0.064, 0.016))
    p.box(CHROME, ((x - half - 0.004 + wall) / 2, y + 0.058, top - 0.008), (wall - x + half + 0.004, 0.012, 0.014))


def _armored(p, controls, radius=0.011):
    """A ribbed steel cord along a curve, fatter at every other ring."""
    points = road.bezier(*controls, n=20)
    lib.sweep(p, CHROME, points, [radius * (1.0 if i % 2 else 0.78) for i in range(len(points))], n=6)


def _keypad(p, colour, x, y, z):
    for row in range(4):
        for col in range(3):
            p.box(colour, (x + 0.036 * col, y, z - 0.036 * row), (0.027, 0.012, 0.025))


def _coin_door(p, x, y, z0, z1, colour):
    """A coin-return cup on the phone's face (front at y) with a flap hinged along its top."""
    kit.frame(p, CHROME, road.rect(x - 0.035, z0, x + 0.035, z1), road.rect(x - 0.024, z0 + 0.012, x + 0.024, z1 - 0.012), "y",
              y - 0.016, y + 0.004, bev=0.003)
    p.box(BLACK, (x, y - 0.001, (z0 + z1) / 2), (0.052, 0.006, z1 - z0 - 0.02))
    pivot = (x, y - 0.0215, z1 - 0.008)
    with p.part("CoinDoor", pivot=pivot, axis="x", limit=-60):
        kit.barrel(p, colour, "x", pivot, x - 0.026, x + 0.026, 0.005)
        p.box(colour, (x, y - 0.0215, (z0 + z1) / 2 - 0.004), (0.052, 0.008, z1 - z0 - 0.012))
    for side in (-1, 1):
        p.box(CHROME, (x + side * 0.031, y - 0.019, z1 - 0.008), (0.009, 0.012, 0.012))


def payphone_wall():
    """A wall payphone between two side wings, with a hood over it.

    Parts (size, where, touches): back plate 0.55 x 0.03 x 0.81 on the wall; two wings and hood on the plate, 0.60 overall; phone case
    0.25 x 0.12 x 0.53 on the plate; keypad, coin slot, price card on the case; cradle on the case's left side under the handset's upper
    cup; armored cord from the case's underside to the handset's foot (one part with the handset); coin-return cup and flap low on the case.

    Paint sections (swatch -> name):
    label_blue -> Shell
    metal_dark -> Hood
    metal_galv -> Fittings and cord
    black -> Case
    porcelain -> Price card
    label_red -> Price figures
    hair_grey -> Keys
    shoe_black -> Handset
    fur_grey -> Coin flap
    """
    p = kit.prop("RS_Payphone_01")
    kit.block(p, "label_blue", (-0.28, -0.03, -0.41), (0.28, 0.0, 0.4), r=0.01)
    for side in (-1, 1):
        wing = [(-0.4, -0.12), (-0.18, -0.34), (-0.001, -0.425), (-0.001, 0.425), (-0.34, 0.425), (-0.4, 0.36)]
        lib.prism(p, "label_blue", wing, side * 0.275, side * 0.3, bevel=0.006, plane="x")
    kit.block(p, DARK, (-0.28, -0.37, 0.385), (0.28, -0.02, 0.415), r=0.008)
    road.rounded_slab(p, BLACK, kit.rrect(-0.08, 0.175, -0.2, 0.33, 0.03, 0.065, seg=3), "y", -0.15, -0.028, 0.012)
    kit.painted(p, "porcelain", road.rect(-0.05, 0.16, 0.145, 0.275), road.bold_marks("label_red", "25", 0.0, 0.178, 0.078),
                road.face_front(-0.156), road.FRONT, depth=(0, 0.01, 0))
    kit.block(p, CHROME, (0.105, -0.164, 0.285), (0.14, -0.145, 0.345), r=0.006, bev=0.002)
    p.box(BLACK, (0.1225, -0.164, 0.318), (0.008, 0.004, 0.038))
    for row in range(4):
        for col in range(3):
            p.box("hair_grey", (-0.02 + 0.055 * col, -0.152, 0.11 - 0.052 * row), (0.042, 0.012, 0.038))
    _coin_door(p, 0.095, -0.15, -0.18, -0.1, "fur_grey")
    _cradle(p, -0.135, -0.13, 0.232, -0.078, half=0.039)
    kit.disc(p, CHROME, (0.0, -0.09, -0.205), 0.02, 0.016, n=8, axis="z")
    pivot = (0.0, -0.09, -0.213)
    with p.part("Handset", pivot=pivot, axis="x", limit=25):
        _armored(p, [pivot, (0.0, -0.13, -0.44), (-0.135, -0.15, -0.4), (-0.135, -0.13, 0.002)], radius=0.013)
        _handset(p, -0.135, -0.13, 0.0, 0.29, size=1.25)
    return p


def payphone_pedestal():
    """A payphone on a post under a curved hood, with a shelf and a phone book.

    Parts: base plate with four bolts; post to the hood's back panel; hood profile 0.03 thick with two cheeks; phone case on the panel;
    shelf under the case with the book; handset on the case's left side, armored cord from the case's foot to the handset's foot.

    Paint sections (swatch -> name):
    metal_dark -> Base
    metal_galv -> Post and cord
    label_blue -> Hood
    office_grey -> Hood cheeks
    black -> Case
    porcelain -> Price card
    label_red -> Price figures
    hair_grey -> Keys
    shoe_black -> Handset
    grey_cat -> Shelf
    paint_yellow -> Book cover
    paper -> Book pages
    glow_white -> Hood lamp
    """
    p = kit.prop("RS_Payphone_02")
    road.rounded_slab(p, DARK, kit.rrect(-0.24, 0.24, -0.1, 0.3, 0.05, seg=2), "z", 0.0, 0.03, 0.01)
    road.post(p, CHROME, 0.0, 0.22, 0.02, 1.02, 0.05, base=0.075)
    outer = [(0.27, 1.0), (0.27, 1.72), (0.2, 1.97), (0.02, 2.1), (-0.18, 2.09), (-0.33, 1.98)]
    inner = [(-0.315, 1.955), (-0.175, 2.058), (0.01, 2.068), (0.175, 1.945), (0.235, 1.72), (0.235, 1.0)]
    lib.prism(p, "label_blue", outer + inner, -0.32, 0.32, plane="x")
    for side in (-1, 1):
        cheek = [(0.276, 0.996), (0.276, 1.722), (0.206, 1.975), (0.023, 2.107), (-0.183, 2.097), (-0.34, 1.982), (-0.2, 1.66),
                 (0.02, 1.3), (0.08, 0.996)]
        lib.prism(p, "office_grey", cheek, side * 0.315, side * 0.35, bevel=0.008, plane="x")
    p.box("glow_white", (0, -0.03, 2.063), (0.3, 0.12, 0.014))
    road.rounded_slab(p, BLACK, kit.rrect(-0.08, 0.17, 1.2, 1.68, 0.025, 0.055, seg=3), "y", 0.12, 0.237, 0.012)
    kit.painted(p, "porcelain", road.rect(-0.045, 1.54, 0.135, 1.65), road.bold_marks("label_red", "35", 0.01, 1.562, 0.066),
                road.face_front(0.114), road.FRONT, depth=(0, 0.01, 0))
    _keypad(p, "hair_grey", -0.02, 0.118, 1.49)
    p.box(CHROME, (0.11, 0.116, 1.27), (0.07, 0.012, 0.05))
    road.rounded_slab(p, "grey_cat", kit.rrect(-0.29, 0.29, -0.02, 0.237, 0.04, 0.005, seg=2), "z", 1.04, 1.075, 0.008, steps=1)
    for colour, z0, z1 in (("paint_yellow", 1.073, 1.09), ("paper", 1.088, 1.135), ("paint_yellow", 1.133, 1.15)):
        kit.block(p, colour, (0.0, 0.0, z0), (0.22, 0.17, z1), r=0.008, bev=0.003, axis="z")
    _cradle(p, -0.12, 0.132, 1.567, -0.078)
    kit.disc(p, CHROME, (-0.02, 0.165, 1.195), 0.018, 0.016, n=8, axis="z")
    pivot = (-0.02, 0.165, 1.187)
    with p.part("Handset", pivot=pivot, axis="x", limit=25):
        _armored(p, [pivot, (-0.02, 0.11, 1.05), (-0.14, 0.08, 1.04), (-0.12, 0.13, 1.4)])
        _handset(p, -0.12, 0.132, 1.4, 1.62)
    return p


def _wall_box(p, side, colour, u0, u1, z0, z1, half):
    """A board of the wall `side`, from u0 to u1 along it and `half` thick each way; the trim is rounded."""
    at = 0.44
    if side == "back":
        lo, hi = (u0, at - half, z0), (u1, at + half, z1)
    else:
        x = -at if side == "left" else at
        lo, hi = (x - half, u0, z0), (x + half, u1, z1)
    if colour == TRIM:
        kit.block(p, colour, lo, hi, r=0.006, bev=0.004, axis="y" if side == "back" else "x")
    else:
        p.box(colour, [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)])


def _wood_wall(p, side, glazed):
    """One wooden wall: rails with raised panels between them; a side has a window in its upper part."""
    u = 0.41
    for z0, z1 in ((0.045, 0.19), (0.95, 1.07), (2.29, 2.435)):
        _wall_box(p, side, WOOD, -u, u, z0, z1, 0.026)
    spans = [(0.19, 0.95)] if glazed else [(0.19, 0.95), (1.07, 2.29)]
    for z0, z1 in spans:
        _wall_box(p, side, PANELS, -u, u, z0 - 0.01, z1 + 0.01, 0.01)
        _wall_box(p, side, TRIM, -u + 0.08, u - 0.08, z0 + 0.08, z1 - 0.08, 0.022)
    if glazed:
        _glass(p, (-0.444 if side == "left" else 0.436, -u, 1.06), (-0.436 if side == "left" else 0.444, u, 2.3))
        _wall_box(p, side, WOOD, -0.02, 0.02, 1.06, 2.3, 0.016)
        _wall_box(p, side, WOOD, -u, u, 1.66, 1.7, 0.014)


def _wood_leaf(p, x0, x1):
    """A wooden door leaf: a raised panel below, four lights above."""
    kit.frame(p, WOOD, kit.rrect(x0, x1, 0.95, 2.422, 0.008, seg=1), kit.rrect(x0 + 0.055, x1 - 0.055, 1.05, 2.33, 0.015, seg=1), "y",
              -0.46, -0.43, bev=0.004)
    _glass(p, (x0 + 0.045, -0.449, 1.04), (x1 - 0.045, -0.441, 2.34))
    for z in (1.47, 1.9):
        p.box(WOOD, ((x0 + x1) / 2, -0.445, z), (x1 - x0 - 0.1, 0.02, 0.028))
    kit.frame(p, WOOD, kit.rrect(x0, x1, 0.062, 0.952, 0.008, seg=1), kit.rrect(x0 + 0.06, x1 - 0.06, 0.16, 0.86, 0.02, seg=1), "y",
              -0.46, -0.43, bev=0.004)
    kit.block(p, TRIM, (x0 + 0.052, -0.456, 0.152), (x1 - 0.052, -0.434, 0.868), r=0.02, bev=0.006)


def phone_booth_wood():
    """An indoor wooden telephone booth with a folding door, a bench and a ceiling lamp.

    Parts: floor slab; four posts to the cornice; paneled back wall, side walls with windows; cornice roof; bench on brackets on the back
    wall; wall telephone with cord and handset above it; dome lamp under the roof; two door leaves, the second riding on the first.

    Paint sections (swatch -> name):
    wood_dark -> Frame and rails
    brown_coat -> Panel grounds
    wood_light -> Raised panels
    rubber -> Floor mat
    clear_glass -> Glass
    black -> Telephone
    hair_grey -> Dial
    shoe_black -> Handset
    metal_galv -> Cord
    fabric_red -> Seat cushion
    gold -> Brass fittings
    glow_amber -> Ceiling lamp
    """
    p = kit.prop("RS_PhoneBooth_02")
    road.rounded_slab(p, "rubber", kit.rrect(-0.47, 0.47, -0.47, 0.47, 0.02, seg=1), "z", 0.0, 0.05, 0.008, steps=1)
    for x in (-0.44, 0.44):
        for y in (-0.44, 0.44):
            kit.block(p, WOOD, (x - 0.035, y - 0.035, 0.04), (x + 0.035, y + 0.035, 2.44), r=0.012, bev=0.004, axis="z")
    _wood_wall(p, "back", False)
    for side in ("left", "right"):
        _wood_wall(p, side, True)
    kit.block(p, WOOD, (-0.42, -0.462, 2.424), (0.42, -0.41, 2.45), r=0.004, bev=0.002)
    road.rounded_slab(p, WOOD, kit.rrect(-0.478, 0.478, -0.478, 0.478, 0.03, seg=2), "z", 2.432, 2.47, 0.012, steps=1)
    road.rounded_slab(p, TRIM, kit.rrect(-0.45, 0.45, -0.45, 0.45, 0.03, seg=2), "z", 2.468, 2.5, 0.012, steps=1)
    for z0, z1 in ((2.402, 2.426), (0.04, 0.068)):
        p.box(WOOD, (0, -0.4695, (z0 + z1) / 2), (0.87, 0.009, z1 - z0))
    lib.lathe(p, "gold", [(2.4, 0.1), (2.436, 0.11)], centre=(0, 0.08), n=12)
    lib.lathe(p, "glow_amber", [(2.35, 0.03), (2.365, 0.065), (2.402, 0.085)], centre=(0, 0.08), n=12)
    p.emit("light", "Ceiling", (0, 0.08, 2.3), color="#ffdca0", energy=3)
    road.rounded_slab(p, WOOD, kit.rrect(-0.41, 0.41, 0.12, 0.43, 0.05, 0.005, seg=2), "z", 0.42, 0.46, 0.008, steps=1)
    road.rounded_slab(p, "fabric_red", kit.rrect(-0.36, 0.36, 0.15, 0.41, 0.06, seg=2), "z", 0.455, 0.5, 0.02)
    for x in (-0.34, 0.34):
        lib.prism(p, WOOD, [(0.43, 0.16), (0.43, 0.43), (0.2, 0.43)], x - 0.018, x + 0.018, plane="x")
    road.rounded_slab(p, BLACK, kit.rrect(-0.11, 0.13, 1.24, 1.62, 0.025, 0.09, seg=3), "y", 0.31, 0.432, 0.012)
    lib.lathe(p, "hair_grey", [(0.296, 0.06), (0.314, 0.066)], centre=(0.01, 1.39), axis="y", n=12)
    lib.lathe(p, BLACK, [(0.288, 0.022), (0.298, 0.022)], centre=(0.01, 1.39), axis="y", n=8)
    for k in range(8):
        a = 0.7854 * k + 0.6
        kit.disc(p, BLACK, (0.01 + 0.042 * cos(a), 0.296, 1.39 + 0.042 * sin(a)), 0.011, 0.006, n=6)
    for x in (-0.04, 0.06):
        kit.disc(p, "gold", (x, 0.306, 1.56), 0.03, 0.02, n=10)
    kit.block(p, "gold", (-0.165, 0.35, 1.51), (-0.105, 0.39, 1.525), r=0.004, bev=0.002)
    kit.disc(p, "gold", (-0.02, 0.36, 1.235), 0.016, 0.014, n=8, axis="z")
    lib.sweep(p, CHROME, road.bezier((-0.02, 0.36, 1.23), (-0.02, 0.33, 0.9), (-0.17, 0.3, 0.95), (-0.15, 0.35, 1.36), n=12), 0.01,
              n=6)
    _handset(p, -0.15, 0.35, 1.36, 1.6)
    pivot_a, joint = (-WOOD_EDGE + 0.015, -0.445, 1.2), (0.0, -0.46, 1.2)
    kit.knuckles(p, WOOD, "z", pivot_a, (0.3, 2.1), 0.015, (-1, 0, 0), 0.025, length=0.06)
    with p.part("HingeDoor", pivot=pivot_a, axis="z", limit=SWING):
        kit.barrel(p, WOOD, "z", pivot_a, 0.3, 2.1, 0.015)
        _wood_leaf(p, pivot_a[0], -0.0015)
    with p.part("FoldDoor", pivot=joint, axis="z", limit=-2 * SWING, on="HingeDoor"):
        _wood_leaf(p, 0.0015, WOOD_EDGE - 0.0035)
        for z in (0.45, 1.2, 1.95):
            kit.disc(p, "gold", joint[:2] + (z,), 0.009, 0.14, n=8, axis="z")
        road.pill(p, "gold", (0.37, -0.486, 1.0), (0.37, -0.486, 1.28), 0.012)
        for z in (1.03, 1.25):
            p.box("gold", (0.37, -0.47, z), (0.02, 0.028, 0.025))
    return p


MODELS = {"RS_Payphone_01": payphone_wall, "RS_Payphone_02": payphone_pedestal, "RS_PhoneBooth_01": phone_booth,
          "RS_PhoneBooth_02": phone_booth_wood}
COUPLED = {"RS_PhoneBooth_01": (("HingeDoor", "FoldDoor"),), "RS_PhoneBooth_02": (("HingeDoor", "FoldDoor"),)}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
