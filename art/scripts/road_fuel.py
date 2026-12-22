"""Fuel pumps of the roadside theme. Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (A).

RS_FuelPump_01 parts (size, where, touches)
  plinth 1.05 x 0.55 x 0.12 on the floor; two end posts 0.12 x 0.30 x 1.85 on the plinth; header box 1.05 x 0.40 x 0.24 on the posts
  lower cabinet 0.81 x 0.32 between the posts, open in front behind PanelFront (paper roll and reader inside)
  head cabinet 0.81 x 0.32 from 0.90 to 1.62, on the lower one, with screen, prices, keypad, card slot, three grade buttons
  neck panel behind the hoses up to the header; per side a swivel under the header, a socket on the head face,
  NozzleFront / NozzleBack (nozzle body, spout in the socket, guard, lever, hose from the swivel)
RS_FuelPump_03 parts
  plinth; rounded case 0.50 x 0.36 x 1.40 hollow behind the Door (meter, motor, pipes); chrome band and crest; dial face in a
  chrome frame; collar and neck; globe 0.42; Nozzle at the right side (swivel, hose, spout into a socket); Crank on the left side
RS_FuelPump_02 parts
  plinth 0.62 x 0.45 x 0.08; column 0.40 x 0.28 up to 0.95; head extruded from a side profile with a canted face, on the column;
  face plate on the slope; band round the head foot; Nozzle at the right side (socket, swivel on the head, hose)
RS_FuelPump_04 parts
  stepped base 0.55 dia; fluted column to 1.24; lower ring, glass cylinder with fuel and gallon scale, four tie rods, upper ring,
  cap, neck, globe; Lever on a boss at the left of the column; Nozzle in a socket at the right, hose from the lower ring
RS_FuelPump_05 parts
  plinth 0.90 x 0.55; steel cabinet 0.70 x 0.42 open low in front behind Door (filter, meter); cap; face plate (display, keys);
  Nozzle at the right side, fat hose from an arm on the cap
RS_FuelPump_06 parts
  the case of 03, dented and patched; bent Door hanging open; empty works; broken dial; bare globe ring; hose stub
The forecourt fixtures (canopies, booth, island, air, vacuum, tanks) are in road_forecourt.py and join MODELS here.
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh
from mathutils import Matrix, Vector

import appliance_kit as kit
import fresh_lib as lib
import road_forecourt
import road_lib as road

WHITE, RED, DARK, CHROME, BLACK, SCREEN, PAPER = "enamel_white", "label_red", "metal_dark", "metal_galv", "black", "screen", "paper"
STRIPE = RED
GRADES = ("tractor_green", "paint_yellow", "label_blue")
RUBBER, KNOB, INSIDE, SHADOW = "rubber", "shoe_black", "office_dark", "shadow"
FITTING, IRON_GREY, GRIP = "siding_grey", "fabric_grey", "hair_grey"
MOTOR, BASE_METAL, COPPER = "grey_cat", "shingle", "copper"
RUST, RUST_DEEP, FADED, STEEL = "rust", "rust_dark", "terracotta", "office_grey"
DOOR = "beard_grey"


def _turn_z(points, turns):
    """Points turned by half turns about the vertical axis (1 puts a front fitting on the back)."""
    m = Matrix.Rotation(pi * turns, 3, "Z")
    return [m @ Vector(q) for q in points]


def _modern_face(p, side):
    """The fittings of one face of the head; side 0 is the front, 1 the back (the same, turned round)."""
    face = -0.16
    sign = -1 if side else 1

    def place(u, v, out=0.0):
        return (sign * u, sign * (face - out), v)

    def plate(colour, u0, v0, u1, v1, marks, out):
        road.card(p, colour, road.rect(u0, v0, u1, v1), marks, lambda u, v: place(u, v, out), (0, -sign, 0), (0, sign * (out + 0.006), 0))

    def pad(colour, u, v, w, h, out):
        x = sorted((place(u, v)[0], place(u + w, v)[0]))
        y = sorted((place(u, v, out)[1], sign * (face + 0.005)))
        p.box(colour, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, v + h / 2), (w, y[1] - y[0], h))

    # screen above, three big price rows below it with their grade buttons
    plate("grey_suit", -0.37, 1.385, 0.07, 1.585, [("black_b", road.rect(-0.35, 1.4, 0.05, 1.57)), (SCREEN, road.rect(-0.335, 1.415, 0.035, 1.555))]
          + [("glow_cyan", road.rect(-0.3, 1.44 + 0.035 * k, 0.0 - 0.09 * (k % 2), 1.458 + 0.035 * k)) for k in range(3)], 0.012)
    for k, price in enumerate(("3.19", "3.49", "3.79")):
        v = 0.935 + 0.145 * k
        plate(PAPER, -0.385, v, -0.055, v + 0.13, road.bold_marks(BLACK, price, -0.355, v + 0.014, 0.102), 0.012)
        pad(GRADES[k], -0.035, v + 0.012, 0.095, 0.106, 0.028)
    # keypad and card slot
    plate("shoe_black", 0.12, 1.31, 0.295, 1.49, [("office_grey", road.rect(0.135 + 0.05 * col, 1.33 + 0.038 * row, 0.173 + 0.05 * col,
                                                                            1.358 + 0.038 * row)) for row in range(4) for col in range(3)], 0.012)
    plate("office_grey", 0.13, 1.51, 0.285, 1.56, [("shadow", road.rect(0.145, 1.528, 0.27, 1.542))], 0.018)
    # the socket the spout goes into: a chrome collar round a dark mouth
    kit.frame(p, "siding_grey", kit.rrect(sign * 0.19 - 0.065, sign * 0.19 + 0.065, 1.075, 1.215, 0.03, seg=1),
              kit.rrect(sign * 0.19 - 0.026, sign * 0.19 + 0.026, 1.119, 1.171, 0.02, seg=1), "y", sign * (face - 0.035), sign * face)
    kit.disc(p, "shadow", place(0.19, 1.145, 0.002), 0.031, 0.008, n=8)


def _nozzle(p, grip_colour, metal, guard, origin, out, k=1.0):
    """A dispensing nozzle. Its spout runs from the mouth of a socket at `origin` along -out; `out` is the horizontal way it is
    pulled. Returns where the hose enters it."""
    o, out = Vector(origin), Vector(out)
    up = Vector((0, 0, 1))

    def at(a, z):
        return o + out * (a * k) + up * (z * k)

    lib.sweep(p, metal, [at(-0.012, 0), at(0.075, 0)], 0.017 * k, n=6)
    lib.sweep(p, metal, [at(0.06, 0.0), at(0.085, 0.0), at(0.098, -0.002)], [0.022 * k, 0.028 * k, 0.028 * k], n=6)
    # body and hand grip
    lib.sweep(p, grip_colour, [at(0.085, 0.0), at(0.11, 0.004), at(0.145, -0.012), at(0.165, -0.055)], [0.03 * k, 0.036 * k, 0.034 * k, 0.025 * k], n=6)
    # guard under the grip and the lever in it
    lib.sweep(p, guard, [at(0.09, -0.015), at(0.08, -0.075), at(0.1, -0.095), at(0.165, -0.095), at(0.17, -0.05)], 0.009 * k, n=4)
    lib.sweep(p, metal, [at(0.1, -0.02), at(0.11, -0.06), at(0.165, -0.072)], 0.008 * k, n=4)
    return at(0.165, -0.05)


def _modern_nozzle(p, side):
    """One face's nozzle, hose and swivel, a part that swings out from the swivel under the header."""
    sign = -1 if side else 1
    swivel = (sign * 0.33, sign * -0.235, 1.91)
    role = "NozzleBack" if side else "NozzleFront"
    with p.part(role, pivot=swivel, axis="x", limit=-sign * 22):
        kit.disc(p, "hair_grey", swivel, 0.026, 0.07, n=10, axis="x")
        end = _nozzle(p, "hair_black" if side else "plant_green", CHROME, "black_c", (sign * 0.19, sign * -0.195, 1.145), (0, -sign, 0))
        start = (swivel[0], swivel[1], swivel[2] - 0.015)
        road.hose(p, "rubber", [start, (sign * 0.5, sign * -0.29, 0.2), (sign * 0.18, sign * -0.31, 0.05), end], 0.022, n=5, segments=9)
    # the fixed arm of the swivel under the header
    lib.block(p, DARK, (swivel[0] - 0.052, min(sign * -0.26, sign * -0.16), 1.9), (swivel[0] - 0.035, max(sign * -0.26, sign * -0.16), 1.96))
    lib.block(p, DARK, (swivel[0] + 0.035, min(sign * -0.26, sign * -0.16), 1.9), (swivel[0] + 0.052, max(sign * -0.26, sign * -0.16), 1.96))


def fuel_pump_modern():
    """A two-sided dispenser: hoses hang from swivels under a lit header.

    Paint sections (swatch -> name):
    concrete -> Plinth
    label_white -> End posts
    enamel_white -> Cabinet
    porcelain -> Service door
    label_red -> Stripe
    cloth_red -> Header box
    flannel -> Header symbols
    glow_white -> Header panel
    office_dark -> Cabinet inside
    egg_white -> Paper roll
    fur_grey -> Roll holder
    tash_black -> Card reader
    glow_green -> Ready lamp
    glow_amber -> Busy lamp
    fabric_grey -> Door fittings
    shadow -> Openings
    grey_suit -> Screen panel
    black_b -> Screen surround
    screen -> Screen
    glow_cyan -> Screen text
    paper -> Price labels
    black -> Price figures
    tractor_green -> First grade
    paint_yellow -> Second grade
    label_blue -> Third grade
    office_grey -> Keys and slot
    shoe_black -> Keypad backing
    siding_grey -> Nozzle sockets
    metal_galv -> Nozzle metal
    hair_grey -> Hose swivels
    plant_green -> Front nozzle grip
    hair_black -> Rear nozzle grip
    black_c -> Nozzle guards
    rubber -> Hoses
    metal_dark -> Swivel brackets
    shingle -> Grade sign frame
    """
    p = kit.prop("RS_FuelPump_01")
    road.rounded_slab(p, "concrete", kit.rrect(-0.525, 0.525, -0.275, 0.275, 0.09, seg=2), "z", 0.0, 0.12, 0.025, steps=1)
    for sign in (-1, 1):
        kit.slab(p, "label_white", kit.rrect(sign * 0.465 - 0.06, sign * 0.465 + 0.06, -0.17, 0.17, 0.035, seg=1), "z", 0.11, 1.97, 0.012)
        lib.block(p, STRIPE, (sign * 0.465 - 0.063, -0.173, 0.78), (sign * 0.465 + 0.063, 0.173, 0.9), cut=0.035)
    # lower cabinet: a shell open in front, with the paper and card reader behind the door
    kit.shell(p, WHITE, "office_dark", kit.rrect(-0.41, 0.41, 0.115, 0.92, 0.01, seg=1), kit.rrect(-0.33, 0.13, 0.2, 0.74, 0.01, seg=1),
              -0.16, 0.16, 0.1)
    kit.disc(p, "egg_white", (-0.1, -0.04, 0.34), 0.07, 0.12, n=8, axis="x")
    for x in (-0.168, -0.032):
        kit.disc(p, "fur_grey", (x, -0.04, 0.34), 0.03, 0.02, n=6, axis="x")
        kit.block(p, "fur_grey", (x - 0.01, -0.06, 0.19), (x + 0.01, -0.02, 0.33), r=0.004, bev=0.002)
    kit.block(p, "tash_black", (0.0, -0.06, 0.19), (0.11, 0.105, 0.42), r=0.01)
    for k, colour in enumerate(("glow_green", "glow_amber")):
        p.box(colour, (0.035 + 0.04 * k, -0.062, 0.37), (0.025, 0.006, 0.02))
    kit.knuckles(p, "fabric_grey", "z", (-0.345, -0.173, 0), (0.24, 0.7), 0.012, (0, 1, 0), 0.016)
    with kit.side_door(p, "PanelFront", "left", -0.345, -0.173, 0.47, limit=100):
        kit.barrel(p, "porcelain", "z", (-0.345, -0.173, 0), 0.24, 0.7, 0.012)
        kit.block(p, "porcelain", (-0.345, -0.185, 0.19), (0.145, -0.162, 0.75), r=0.012, bev=0.005)
        kit.block(p, "fabric_grey", (0.07, -0.197, 0.43), (0.11, -0.182, 0.53), r=0.01, bev=0.003)
        kit.painted(p, "shadow", road.rect(-0.24, 0.62, 0.03, 0.665), [("fabric_grey", road.rect(-0.22, 0.636, 0.01, 0.65))],
                    road.face_front(-0.188), road.FRONT, depth=(0, 0.004, 0))
    # red band across the lower cabinet, above the door
    lib.block(p, STRIPE, (-0.41, -0.172, 0.78), (0.41, 0.172, 0.9))
    # head and neck
    road.rounded_slab(p, WHITE, kit.rrect(-0.41, 0.41, 0.915, 1.65, 0.02, 0.05, seg=2), "y", -0.16, 0.16, 0.01, steps=1)
    kit.block(p, WHITE, (-0.405, -0.05, 1.63), (0.405, 0.05, 1.98), r=0.01)
    for sign in (-1, 1):
        road.card(p, "shingle", road.rect(-0.28, 1.69, 0.18, 1.9), [(GRADES[k], road.rect(-0.25 + 0.14 * k, 1.72, -0.15 + 0.14 * k, 1.87))
                                                             for k in range(3)], lambda u, v, sign=sign: (sign * u, -sign * 0.06, v),
                  (0, -sign, 0), (0, sign * 0.012, 0))
    for side in (0, 1):
        _modern_face(p, side)
        _modern_nozzle(p, side)
    # lit header with a fuel drop on each face
    road.rounded_slab(p, "cloth_red", kit.rrect(-0.525, 0.525, 1.955, 2.2, 0.06, seg=2), "y", -0.19, 0.19, 0.022, steps=1)
    drop = [(0.045 * cos(a), 2.055 + 0.045 * sin(a)) for a in [pi * (-1.17 + 1.34 * k / 6) for k in range(7)]] + [(0.0, 2.155)]
    for sign in (-1, 1):
        road.card(p, "glow_white", road.rect(-0.43, 1.99, 0.43, 2.17), [("flannel", drop)] + [
            ("flannel", road.rect(x0, 2.065, x0 + 0.23, 2.095)) for x0 in (-0.36, 0.13)],
            lambda u, v, sign=sign: (sign * u, -sign * 0.196, v), (0, -sign, 0), (0, sign * 0.01, 0))
    p.emit("light", "Header", (0, -0.21, 2.08), color="#fff4d6", energy=2)
    return p


def _case_outline(x, z0, z1, rb, rt):
    return kit.rrect(-x, x, z0, z1, rb, rt, seg=3)


def _old_case(p):
    """The enamel case: rounded shoulders front and side, open at the lower front."""
    outline = _case_outline(0.25, 0.09, 1.5, 0.03, 0.17)
    hole = _case_outline(0.19, 0.2, 0.66, 0.025, 0.05)
    rings = [(0.18, 0.04), (0.17, 0.014), (0.145, 0.0), (-0.145, 0.0), (-0.17, 0.014), (-0.18, 0.04)]
    lofts = [kit.ring("y", y, kit.inset(outline, by)) for y, by in rings]
    lofts += [kit.ring("y", -0.18, hole), kit.ring("y", 0.11, hole)]
    colours = [RED] * 6 + ["office_dark", RED, "office_dark"]
    kit.skin(p, lofts, colours)


def _works(p):
    """Meter, motor and pipes behind the lower door."""
    lib.lathe(p, "shingle", [(0.19, 0.07), (0.3, 0.07)], centre=(-0.09, 0.0), n=12)
    kit.disc(p, "copper", (-0.09, 0.0, 0.34), 0.045, 0.09, n=10, axis="z")
    kit.disc(p, "grey_cat", (0.07, 0.04, 0.45), 0.075, 0.14, n=14, axis="y")
    kit.disc(p, "shingle", (0.07, -0.04, 0.45), 0.04, 0.03, n=10, axis="y")
    kit.block(p, "shingle", (0.02, 0.0, 0.19), (0.12, 0.08, 0.39))
    lib.sweep(p, "copper", [(-0.09, 0.0, 0.37), (-0.09, 0.0, 0.57), (0.07, 0.03, 0.57), (0.07, 0.03, 0.5)], 0.016, n=8)
    lib.sweep(p, "copper", [(0.07, 0.05, 0.5), (0.14, 0.08, 0.6), (0.14, 0.11, 0.6)], 0.014, n=8)


def _dial(p):
    """The round-topped face: two rows of figure drums for the sale and the gallons, a small price under them."""
    outline = kit.rrect(-0.175, 0.175, 0.83, 1.355, 0.02, 0.14, seg=3)
    kit.frame(p, "office_grey", kit.rrect(-0.205, 0.205, 0.8, 1.385, 0.035, 0.165, seg=3), outline, "y", -0.212, -0.175, bev=0.012)
    marks = []
    for row, (text, z) in enumerate((("4.75", 1.13), ("15.2", 0.99))):
        width = road.bold_width(text, 0.072)
        marks.append((BLACK, road.rect(-0.14, z - 0.02, 0.14, z + 0.092)))
        marks += road.bold_marks("egg_white", text, -width / 2, z, 0.072)
        if row:
            marks.append(("flannel", road.rect(-0.06, z + 0.108, 0.06, z + 0.12)))
    width = road.bold_width("31.9", 0.045)
    marks.append(("flannel", road.rect(-0.085, 0.855, 0.085, 0.935)))
    marks += road.bold_marks("egg_white", "31.9", -width / 2, 0.872, 0.045)
    road.card(p, PAPER, kit.rrect(-0.18, 0.18, 0.825, 1.36, 0.02, 0.143, seg=3), marks, road.face_front(-0.196), road.FRONT, (0, 0.02, 0))


def _old_nozzle(p):
    """Swivel on the right shoulder, a hose that loops low and a nozzle in a socket on the right side."""
    swivel = (0.305, -0.02, 1.2)
    socket = (0.268, -0.02, 0.93)
    kit.disc(p, "siding_grey", (0.262, swivel[1], swivel[2]), 0.035, 0.03, n=12, axis="x")
    kit.disc(p, "siding_grey", (0.2745, swivel[1], swivel[2]), 0.017, 0.025, n=8, axis="x")
    kit.frame(p, "siding_grey", kit.rrect(-0.08, 0.04, socket[2] - 0.06, socket[2] + 0.06, 0.03, seg=2),
              kit.rrect(-0.044, 0.004, socket[2] - 0.024, socket[2] + 0.024, 0.02, seg=2), "x", socket[0], 0.245)
    kit.disc(p, "shadow", (0.252, -0.02, socket[2]), 0.028, 0.008, n=10, axis="x")
    with p.part("Nozzle", pivot=swivel, axis="y", limit=-24):
        kit.disc(p, "siding_grey", swivel, 0.019, 0.034, n=12, axis="y")
        end = _nozzle(p, "hair_grey", "hair_grey", "black_c", (socket[0], socket[1], socket[2]), (1, 0, 0))
        start = (0.322, -0.02, 1.2)
        road.hose(p, "rubber", [start, (0.5, -0.03, 1.2), (0.49, -0.04, 0.4), (0.38, -0.04, 0.34)], 0.021, n=5, segments=8)
        road.hose(p, "rubber", [(0.38, -0.04, 0.34), (0.29, -0.04, 0.29), (0.33, -0.02, 0.66), end], 0.021, n=5, segments=8)


def _crank(p):
    """The reset crank on the left side."""
    pivot = (-0.262, -0.02, 1.02)
    kit.disc(p, "fabric_grey", (-0.258, pivot[1], pivot[2]), 0.045, 0.024, n=14, axis="x")
    with p.part("Crank", pivot=pivot, kind="spin", axis="x", limit=360):
        kit.disc(p, "fabric_grey", (-0.2835, -0.02, 1.02), 0.022, 0.027, n=10, axis="x")
        road.pill(p, "fabric_grey", (-0.29, -0.02, 1.02), (-0.29, -0.02, 0.92), 0.012)
        road.pill(p, "shoe_black", (-0.29, -0.02, 0.925), (-0.34, -0.02, 0.925), 0.016)


def fuel_pump_fifties():
    """A round-shouldered pump of the 1950s with a glass globe.

    Paint sections (swatch -> name):
    metal_dark -> Plinth
    label_red -> Case
    office_dark -> Case inside
    shingle -> Meter base
    grey_cat -> Meter motor
    copper -> Pipes
    metal_galv -> Chrome bands
    office_grey -> Dial frame
    paper -> Dial face
    black -> Figure windows
    egg_white -> Figures
    flannel -> Price tags
    cloth_red -> Lower door
    concrete -> Door trim
    fur_grey -> Globe mount
    glow_white -> Globe faces
    fabric_red -> Globe rim
    cap_red -> Grade badges
    label_white -> Grade figures
    siding_grey -> Hose fittings
    shadow -> Nozzle socket
    hair_grey -> Nozzle
    black_c -> Nozzle guard
    rubber -> Hose
    fabric_grey -> Crank
    shoe_black -> Crank knob
    """
    p = kit.prop("RS_FuelPump_03")
    road.rounded_slab(p, DARK, kit.rrect(-0.29, 0.29, -0.225, 0.225, 0.07, seg=2), "z", 0.0, 0.1, 0.02, steps=1)
    _old_case(p)
    _works(p)
    road.ribbed_band(p, CHROME, kit.rrect(-0.262, 0.262, -0.192, 0.192, 0.032, seg=2), 0.695, 0.76, depth=0.007, ribs=1)
    road.ribbed_band(p, CHROME, kit.rrect(-0.268, 0.268, -0.2, 0.2, 0.034, seg=2), 0.095, 0.15, depth=0.007, ribs=1)
    _dial(p)
    kit.knuckles(p, "concrete", "z", (-0.205, -0.192, 0), (0.23, 0.61), 0.012, (0, 1, 0), 0.016)
    with kit.side_door(p, "Door", "left", -0.205, -0.192, 0.42, limit=105):
        kit.barrel(p, "cloth_red", "z", (-0.205, -0.192, 0), 0.23, 0.61, 0.012)
        louvers = [("concrete", road.rect(-0.12, 0.29 + 0.045 * k, 0.12, 0.31 + 0.045 * k)) for k in range(4)]
        road.card(p, "cloth_red", kit.rrect(-0.205, 0.205, 0.183, 0.677, 0.035, 0.06, seg=2), louvers, road.face_front(-0.204),
                  road.FRONT, (0, 0.023, 0))
        kit.disc(p, "concrete", (0.15, -0.21, 0.52), 0.022, 0.016, n=10)
    # crown: collar, neck and globe
    lib.lathe(p, "fur_grey", [(1.485, 0.13), (1.51, 0.125), (1.535, 0.075), (1.545, 0.05), (1.58, 0.05), (1.59, 0.085), (1.605, 0.08)], n=12)
    road.globe(p, "glow_white", "fabric_red", (0.0, 0.0, 1.805), 0.21, 0.19, n=14)
    _globe_print(p)
    _old_nozzle(p)
    _crank(p)
    p.emit("light", "Globe", (0, -0.14, 1.8), color="#fff0d0", energy=2)
    return p


def _globe_print(p, z=1.805, y=0.099):
    """A grade number on each face of the globe."""
    for sign in (-1, 1):
        width = road.bold_width("98", 0.086)
        road.card(p, "cap_red", road.circle(0.0, z, 0.085, n=10), road.bold_marks("label_white", "98", -width / 2, z - 0.043, 0.086),
                  lambda u, v, sign=sign: (sign * u, -sign * y, v), (0, -sign, 0), (0, sign * 0.012, 0))


# ---------------------------------------------------------------- slim single-sided pump

def _slim_face(p):
    """The canted face of the slim head: display, two big prices, keys, card slot and grade button."""
    y0, z0, y1, z1 = -0.2, 0.98, -0.085, 1.66
    lean = Vector((0, y1 - y0, z1 - z0)).normalized()
    out = Vector((0, -lean.z, lean.y))
    long = (z1 - z0) / lean.z

    def place(u, v, lift=0.006):
        t = v / long
        return tuple(Vector((u - 0.03, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)) + out * lift)

    marks = [("black_b", road.rect(-0.18, 0.45, 0.18, 0.65)), (SCREEN, road.rect(-0.165, 0.465, 0.165, 0.635))]
    marks += [("glow_cyan", road.rect(-0.13, 0.495 + 0.045 * k, 0.02 + 0.08 * (k % 2), 0.517 + 0.045 * k)) for k in range(3)]
    for k, price in enumerate(("3.19", "3.79")):
        v = 0.2 + 0.115 * k
        marks.append((PAPER, road.rect(-0.18, v, 0.09, v + 0.1)))
        marks += road.bold_marks(BLACK, price, -0.15, v + 0.012, 0.076)
        marks.append((GRADES[2 * k], road.rect(0.11, v, 0.18, v + 0.1)))
    marks.append((KNOB, road.rect(-0.18, 0.015, 0.02, 0.175)))
    marks += [(STEEL, road.rect(-0.163 + 0.06 * col, 0.028 + 0.036 * row, -0.118 + 0.06 * col, 0.054 + 0.036 * row))
              for row in range(4) for col in range(3)]
    marks += [(STEEL, road.rect(0.045, 0.07, 0.18, 0.17)), (SHADOW, road.rect(0.06, 0.112, 0.165, 0.128))]
    road.card(p, "grey_suit", road.rect(-0.2, 0.0, 0.2, 0.67), marks, place, tuple(out), tuple(-out * 0.008))


def fuel_pump_slim():
    """A slim one-sided dispenser with a canted head and one hose at its side.

    Paint sections (swatch -> name):
    concrete -> Plinth
    label_white -> Column
    enamel_white -> Head
    truck_blue -> Head band
    cloth_red -> Cap
    porcelain -> Column panel
    office_dark -> Vent slots
    grey_suit -> Face panel
    black_b -> Screen surround
    screen -> Screen
    glow_cyan -> Screen text
    paper -> Price labels
    black -> Price figures
    tractor_green -> First grade
    label_blue -> Second grade
    shoe_black -> Keypad backing
    office_grey -> Keys and slot
    shadow -> Openings
    siding_grey -> Hose fittings
    plant_green -> Nozzle grip
    metal_galv -> Nozzle metal
    black_c -> Nozzle guard
    rubber -> Hose
    """
    p = kit.prop("RS_FuelPump_02")
    road.rounded_slab(p, "concrete", kit.rrect(-0.29, 0.23, -0.225, 0.225, 0.07, seg=3), "z", 0.0, 0.08, 0.02)
    kit.slab(p, "label_white", kit.rrect(-0.23, 0.17, -0.14, 0.14, 0.05, seg=2), "z", 0.07, 0.95, 0.015)
    kit.painted(p, "porcelain", road.rect(-0.19, 0.2, 0.13, 0.78), [(INSIDE, road.rect(-0.14, 0.27 + 0.05 * k, 0.08, 0.29 + 0.05 * k))
                                                                   for k in range(4)],
                road.face_front(-0.148), road.FRONT, depth=(0, 0.009, 0))
    profile = [(-0.2, 0.93), (0.19, 0.93), (0.19, 1.68), (0.14, 1.72), (-0.085, 1.72), (-0.085, 1.66), (-0.2, 0.98)]
    kit.slab(p, WHITE, profile, "x", -0.27, 0.21, 0.015)
    road.ribbed_band(p, "truck_blue", kit.rrect(-0.282, 0.222, -0.212, 0.202, 0.03, seg=2), 0.89, 0.96, depth=0.005, ribs=1)
    road.rounded_slab(p, "cloth_red", kit.rrect(-0.285, 0.225, -0.14, 0.205, 0.05, seg=2), "z", 1.71, 1.77, 0.018)
    _slim_face(p)
    socket = (0.235, 0.02, 1.08)
    kit.frame(p, FITTING, kit.rrect(-0.045, 0.085, 1.02, 1.14, 0.03, seg=1), kit.rrect(-0.006, 0.046, 1.054, 1.106, 0.02, seg=1),
              "x", socket[0], 0.209)
    kit.disc(p, SHADOW, (0.214, 0.02, 1.08), 0.031, 0.01, n=10, axis="x")
    swivel = (0.265, 0.02, 1.55)
    kit.disc(p, FITTING, (0.222, 0.02, 1.55), 0.035, 0.032, n=10, axis="x")
    kit.disc(p, FITTING, (0.235, 0.02, 1.55), 0.014, 0.026, n=8, axis="x")
    with p.part("Nozzle", pivot=swivel, axis="y", limit=-22):
        kit.disc(p, FITTING, swivel, 0.019, 0.044, n=12, axis="y")
        end = _nozzle(p, "plant_green", CHROME, "black_c", socket, (1, 0, 0))
        road.hose(p, RUBBER, [(0.28, 0.02, 1.55), (0.46, 0.02, 1.55), (0.45, 0.02, 0.4), (0.34, 0.02, 0.35)], 0.02, n=5, segments=9)
        road.hose(p, RUBBER, [(0.34, 0.02, 0.35), (0.23, 0.02, 0.3), (0.34, 0.02, 0.8), end], 0.02, n=5, segments=8)
    return p


# ---------------------------------------------------------------- 1920s visible pump

def _glass_round(p, colour, radius, z0, z1, n=16):
    """A see-through cylinder about the middle, a thin closed tube."""
    wall = [(z0, radius - 0.006), (z0, radius), (z1, radius), (z1, radius - 0.006)]
    lib.lathe(p, colour, wall, n=n, wrap=True)


def _sight_glass(p):
    """Iron rings, tie rods, the glass, the amber fuel and the gallon scale beside it."""
    iron = "metal_dark"
    lib.lathe(p, iron, [(1.22, 0.09), (1.27, 0.2), (1.34, 0.21), (1.37, 0.18), (1.38, 0.15)], n=16)
    lib.lathe(p, iron, [(2.24, 0.15), (2.25, 0.18), (2.28, 0.21), (2.34, 0.2), (2.39, 0.12)], n=16)
    for k in range(4):
        a = tau * (k + 0.5) / 4
        lib.rod(p, iron, (0.188 * cos(a), 0.188 * sin(a), 1.35), (0.188 * cos(a), 0.188 * sin(a), 2.27), 0.012, n=6)
    _glass_round(p, "clear_brown", 0.165, 1.37, 2.043)          # tinted as high as the fuel stands, clear above
    _glass_round(p, "clear_glass", 0.165, 2.0445, 2.25)
    lib.lathe(p, "glow_amber", [(1.37, 0.128), (2.043, 0.128)], n=16)
    marks = []
    for k in range(10):
        v = 1.47 + 0.072 * k
        marks.append((BLACK, road.rect(-0.03, v, 0.005 if k % 2 else 0.022, v + 0.012)))
    for figure, v in (("2", 1.525), ("4", 1.67), ("6", 1.815), ("8", 1.955)):
        marks += road.bold_marks(BLACK, figure, 0.012, v, 0.04)
    road.card(p, "egg_white", road.rect(-0.042, 1.37, 0.045, 2.25), marks, road.face_front(-0.142), road.FRONT, (0, 0.012, 0))


def _lever(p):
    """The long hand lever on the left side, rocking on a boss."""
    pivot = (-0.156, -0.02, 0.86)
    kit.disc(p, FITTING, (-0.115, -0.02, 0.86), 0.05, 0.05, n=12, axis="x")
    with p.part("Lever", pivot=pivot, axis="y", limit=-38):
        kit.disc(p, IRON_GREY, pivot, 0.016, 0.05, n=12, axis="y")
        road.pill(p, IRON_GREY, pivot, (-0.29, -0.02, 1.52), 0.018)
        road.pill(p, KNOB, (-0.282, -0.02, 1.48), (-0.31, -0.02, 1.62), 0.028)


def fuel_pump_visible():
    """A 1920s visible pump: the fuel stands in a glass cylinder over an iron column.

    Paint sections (swatch -> name):
    metal_dark -> Iron base and rings
    barn_red -> Column
    shingle -> Column moldings
    clear_glass -> Glass cylinder
    clear_brown -> Fuel
    glow_amber -> Fuel core
    egg_white -> Scale
    black -> Scale marks
    fur_grey -> Globe mount
    glow_white -> Globe faces
    fabric_red -> Globe rim
    cap_red -> Grade badges
    label_white -> Grade figures
    siding_grey -> Hose fittings
    shadow -> Nozzle socket
    fabric_grey -> Lever
    shoe_black -> Lever grip
    hair_grey -> Nozzle
    black_c -> Nozzle guard
    rubber -> Hose
    """
    p = kit.prop("RS_FuelPump_04")
    lib.lathe(p, "metal_dark", [(0.0, 0.265), (0.02, 0.275), (0.09, 0.275), (0.11, 0.22), (0.19, 0.215), (0.21, 0.17), (0.29, 0.165),
                                (0.31, 0.13)], n=16)
    lib.tube(p, "barn_red", "z", [(t, r, r, 0.0, 0.0) for t, r in ((0.3, 0.12), (1.19, 0.095))], n=16, flute=0.9)
    lib.lathe(p, BASE_METAL, [(0.3, 0.135), (0.37, 0.135), (0.4, 0.115)], n=16)
    lib.lathe(p, BASE_METAL, [(1.12, 0.1), (1.16, 0.135), (1.21, 0.135), (1.23, 0.09)], n=16)
    _sight_glass(p)
    lib.lathe(p, "fur_grey", [(2.38, 0.1), (2.41, 0.1), (2.43, 0.05), (2.48, 0.05), (2.485, 0.085), (2.5, 0.07)], n=12)
    road.globe(p, "glow_white", "fabric_red", (0.0, 0.0, 2.69), 0.205, 0.18, n=16)
    _globe_print(p, 2.69, 0.094)
    socket = (0.15, -0.02, 0.82)
    kit.frame(p, FITTING, kit.rrect(-0.07, 0.03, 0.76, 0.88, 0.03, seg=1), kit.rrect(-0.046, 0.006, 0.794, 0.846, 0.02, seg=1),
              "x", socket[0], 0.085)
    kit.disc(p, SHADOW, (0.092, -0.02, 0.82), 0.031, 0.012, n=10, axis="x")
    swivel = (0.245, -0.02, 1.3)
    kit.disc(p, FITTING, (0.212, -0.02, 1.3), 0.032, 0.02, n=10, axis="x")
    kit.disc(p, FITTING, (0.222, -0.02, 1.3), 0.015, 0.0064, n=8, axis="x")
    with p.part("Nozzle", pivot=swivel, axis="y", limit=-22):
        kit.disc(p, FITTING, swivel, 0.02, 0.04, n=12, axis="y")
        end = _nozzle(p, GRIP, GRIP, "black_c", socket, (1, 0, 0))
        road.hose(p, RUBBER, [(0.258, -0.02, 1.3), (0.44, -0.03, 1.3), (0.43, -0.04, 0.38), (0.33, -0.04, 0.34)], 0.021, n=5, segments=9)
        road.hose(p, RUBBER, [(0.33, -0.04, 0.34), (0.24, -0.04, 0.3), (0.31, -0.02, 0.58), end], 0.021, n=5, segments=8)
    _lever(p)
    p.emit("light", "Globe", (0, -0.14, 2.69), color="#fff0d0", energy=2)
    return p


# ---------------------------------------------------------------- truck diesel

def _diesel_works(p):
    """Filter, meter and pipes behind the diesel pump's door."""
    lib.lathe(p, BASE_METAL, [(0.21, 0.065), (0.42, 0.065), (0.45, 0.04)], centre=(-0.12, -0.02), n=12)
    kit.disc(p, MOTOR, (0.1, 0.03, 0.36), 0.09, 0.14, n=12, axis="y")
    kit.block(p, BASE_METAL, (0.04, -0.02, 0.19), (0.16, 0.08, 0.3))
    lib.sweep(p, COPPER, [(-0.12, -0.02, 0.44), (-0.12, -0.02, 0.55), (0.1, 0.03, 0.55), (0.1, 0.03, 0.43)], 0.022, n=6)


def fuel_pump_diesel():
    """A high-flow truck diesel pump: plain steel, one big display, a fat hose and a green nozzle.

    Paint sections (swatch -> name):
    concrete -> Plinth
    metal_galv -> Steel cabinet
    office_dark -> Cabinet inside
    metal_dark -> Cap and arm
    tractor_green -> Fuel band
    grey_suit -> Display panel
    black_b -> Display surround
    screen -> Display
    glow_green -> Display figures
    shoe_black -> Keypad backing
    office_grey -> Keys
    beard_grey -> Door
    shadow -> Openings
    shingle -> Filter and meter base
    grey_cat -> Meter
    copper -> Pipes
    fabric_grey -> Door fittings
    siding_grey -> Hose fittings
    plant_green -> Nozzle grip
    hair_grey -> Nozzle
    black_c -> Nozzle guard
    rubber -> Hose
    """
    p = kit.prop("RS_FuelPump_05")
    road.rounded_slab(p, "concrete", kit.rrect(-0.45, 0.45, -0.275, 0.275, 0.06, seg=2), "z", 0.0, 0.14, 0.025)
    kit.shell(p, CHROME, INSIDE, kit.rrect(-0.4, 0.28, 0.13, 1.72, 0.015, seg=1), kit.rrect(-0.31, 0.19, 0.19, 0.66, 0.02, seg=1),
              -0.19, 0.19, 0.11)
    _diesel_works(p)
    road.ribbed_band(p, "tractor_green", kit.rrect(-0.415, 0.295, -0.205, 0.205, 0.022, seg=2), 0.72, 0.84, depth=0.006, ribs=1)
    road.rounded_slab(p, "metal_dark", kit.rrect(-0.44, 0.31, -0.225, 0.225, 0.04, seg=2), "z", 1.71, 1.79, 0.02)
    marks = [("black_b", road.rect(-0.35, 1.22, 0.23, 1.64)), (SCREEN, road.rect(-0.325, 1.245, 0.205, 1.615))]
    marks += road.bold_marks("glow_green", "84.60", -0.265, 1.45, 0.13)
    marks += road.bold_marks("glow_green", "21.5", -0.19, 1.28, 0.11)
    marks.append((KNOB, road.rect(-0.32, 0.9, -0.08, 1.16)))
    marks += [(STEEL, road.rect(-0.3 + 0.072 * col, 0.92 + 0.059 * row, -0.245 + 0.072 * col, 0.962 + 0.059 * row))
              for row in range(4) for col in range(3)]
    marks += [(STEEL, road.rect(0.0, 0.98, 0.2, 1.14)), (SHADOW, road.rect(0.02, 1.05, 0.18, 1.075))]
    road.card(p, "grey_suit", road.rect(-0.37, 0.87, 0.25, 1.67), marks, road.face_front(-0.2), road.FRONT, (0, 0.012, 0))
    hinge = (-0.325, -0.204, 0.0)
    kit.knuckles(p, IRON_GREY, "z", hinge, (0.21, 0.64), 0.014, (0, 1, 0), 0.02)
    with kit.side_door(p, "Door", "left", hinge[0], hinge[1], 0.42, limit=105):
        kit.barrel(p, DOOR, "z", hinge, 0.21, 0.64, 0.014)
        kit.painted(p, DOOR, road.rect(-0.325, 0.18, 0.205, 0.67), [(SHADOW, road.rect(-0.24, 0.26 + 0.05 * k, 0.1, 0.28 + 0.05 * k))
                                                                     for k in range(3)],
                    road.face_front(-0.216), road.FRONT, depth=(0, 0.024, 0))
        kit.block(p, IRON_GREY, (0.14, -0.235, 0.46), (0.175, -0.212, 0.58), r=0.012, bev=0.004)
    socket = (0.325, 0.0, 1.08)
    kit.frame(p, FITTING, kit.rrect(-0.06, 0.06, 1.015, 1.145, 0.035, seg=1), kit.rrect(-0.028, 0.028, 1.045, 1.122, 0.009, seg=1),
              "x", 0.405, 0.279)                                                    # a deep boot: the nozzle's collar meets its mouth
    kit.disc(p, SHADOW, (0.284, 0.0, 1.08), 0.033, 0.012, n=10, axis="x")
    lib.sweep(p, "metal_dark", [(0.2, 0.0, 1.77), (0.2, 0.0, 1.85), (0.3, 0.0, 1.87), (0.388, 0.0, 1.87)], 0.028, n=6)
    swivel = (0.405, 0.0, 1.87)
    with p.part("Nozzle", pivot=swivel, axis="y", limit=-18):
        kit.disc(p, FITTING, swivel, 0.019, 0.08, n=12, axis="y")
        end = _nozzle(p, "plant_green", GRIP, "black_c", socket, (1, 0, 0), k=1.4)
        road.hose(p, RUBBER, [(0.42, 0.0, 1.87), (0.68, 0.0, 1.87), (0.67, 0.0, 0.45), (0.56, 0.0, 0.4)], 0.034, n=6, segments=10)
        road.hose(p, RUBBER, [(0.56, 0.0, 0.4), (0.42, 0.0, 0.34), (0.57, 0.0, 0.72), end], 0.034, n=6, segments=9)
    return p


# ---------------------------------------------------------------- abandoned pump

def _dented(outline):
    """The outline with its right shoulder stove in."""
    out = []
    for x, z in outline:
        near = max(0.0, 1.0 - Vector((x - 0.2, z - 1.45)).length / 0.15)
        out.append((x - 0.07 * near, z - 0.085 * near))
    return out


def _wreck_patches():
    """Faded and rusted zones of the front, as (color, outline); none reaches the outline or the door opening."""
    return [(FADED, [(-0.2, 0.71), (-0.06, 0.73), (-0.1, 0.83), (-0.202, 0.88)]),
            (RUST, [(0.02, 0.69), (0.2, 0.68), (0.2, 0.79), (0.13, 0.76), (0.07, 0.78)]),
            (RUST_DEEP, [(0.11, 0.69), (0.19, 0.69), (0.19, 0.73), (0.14, 0.74)]),
            (RUST, [(0.195, 0.3), (0.205, 0.28), (0.205, 0.46), (0.195, 0.42)]),
            (FADED, [(-0.205, 0.2), (-0.195, 0.45), (-0.202, 0.6), (-0.207, 0.3)]),
            (RUST_DEEP, [(-0.17, 0.155), (0.1, 0.15), (0.05, 0.185), (-0.1, 0.175)])]


SIDE_EDGES = (3, 11)                          # the outline's edges that are the right and left sides of the case


def _side_patches(right):
    """Rust and fading on one side as (color, outline in (y, z)): from the foot, under the chrome band and off the edges."""
    if right:
        return [(RUST, [(-0.143, 0.14), (0.143, 0.14), (0.143, 0.22), (0.09, 0.18), (0.05, 0.3), (0.02, 0.21), (-0.05, 0.25),
                        (-0.08, 0.17), (-0.143, 0.2)]),
                (RUST, [(-0.01, 0.692), (0.143, 0.692), (0.143, 0.55), (0.11, 0.62), (0.085, 0.49), (0.06, 0.63), (0.02, 0.65)]),
                (RUST_DEEP, [(0.07, 0.685), (0.135, 0.685), (0.12, 0.63)]),
                (RUST, [(-0.143, 0.93), (-0.1, 0.94), (-0.065, 0.99), (-0.1, 1.04), (-0.085, 1.1), (-0.143, 1.17)]),
                (FADED, [(0.01, 0.84), (0.09, 0.82), (0.142, 0.9), (0.142, 1.13), (0.07, 1.22), (0.04, 1.08), (-0.02, 1.0)])]
    return [(RUST, [(-0.143, 0.14), (0.143, 0.14), (0.143, 0.33), (0.1, 0.24), (0.04, 0.2), (-0.02, 0.23), (-0.09, 0.18), (-0.143, 0.17)]),
            (RUST, [(0.143, 0.78), (0.1, 0.8), (0.06, 0.87), (0.09, 0.93), (0.143, 1.02)]),
            (RUST, [(-0.143, 1.318), (0.02, 1.318), (-0.01, 1.25), (-0.06, 1.27), (-0.08, 1.16), (-0.11, 1.24), (-0.143, 1.2)]),
            (FADED, [(-0.142, 0.72), (-0.04, 0.73), (-0.02, 0.86), (-0.07, 0.99), (-0.142, 0.96)])]


def _wreck_side(bm, corners, patches):
    """One flat side between four ring verts, cut along its patches: (face, color) pairs."""
    outline = [(v.co.y, v.co.z) for v in corners]
    points, triangles = kit._tiles(outline, patches)
    low, high = sorted(corners, key=lambda v: v.co.z)[::3]

    def lifted(q):
        share = (q.y - low.co.z) / (high.co.z - low.co.z)
        return bm.verts.new((low.co.x + (high.co.x - low.co.x) * share, q.x, q.y))

    verts = list(corners) + [lifted(q) for q in list(points)[4:]]
    colours = [RED] + [c for c, _ in patches]
    return [(bm.faces.new([verts[i] for i in tri]), colours[top]) for tri, top in triangles]


def _wreck_colour(x, z, k, band):
    """Rust low down and on one shoulder, faded paint high on one side."""
    if (z < 0.3 and (k + band) % 2) or (x > 0.12 and z > 1.25 and band == 2):
        return RUST
    return FADED if z > 1.3 and x < 0 else RED


def _wreck_case(p):
    """The case of the 1950s pump, dented, faded and rusted, its lower front gaping."""
    outline = _dented(_case_outline(0.25, 0.09, 1.5, 0.03, 0.17))
    hole = _case_outline(0.19, 0.2, 0.66, 0.025, 0.05)
    rings = [(0.18, 0.04), (0.17, 0.014), (0.145, 0.0), (-0.145, 0.0), (-0.17, 0.014), (-0.18, 0.04)]
    bm = bmesh.new()
    lofts = [[bm.verts.new(v) for v in kit.ring("y", y, kit.inset(outline, by))] for y, by in rings]
    n = len(outline)
    faces = [(bm.faces.new(lofts[0]), RED)]
    for band, (a, b) in enumerate(zip(lofts, lofts[1:])):
        for k in range(n):
            x, z = outline[k]
            corners = (a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])
            if band == 2 and k in SIDE_EDGES:                          # the two flat sides, painted in patches
                faces += _wreck_side(bm, corners, _side_patches(k == SIDE_EDGES[0]))
                continue
            faces.append((bm.faces.new(corners), _wreck_colour(x, z, k, band)))
    front = kit.inset(outline, 0.04)
    points, triangles = kit._tiles(front, [(None, hole)] + _wreck_patches())
    colours = [RED, None] + [c for c, _ in _wreck_patches()]
    verts = list(lofts[-1]) + [bm.verts.new((q.x, -0.18, q.y)) for q in list(points)[n:]]
    faces += [(bm.faces.new([verts[i] for i in tri]), colours[top]) for tri, top in triangles if colours[top]]
    mouth = verts[n:n + len(hole)]
    deep = [bm.verts.new((v.co.x, 0.11, v.co.z)) for v in mouth]
    m = len(mouth)
    faces += [(bm.faces.new((mouth[k], mouth[(k + 1) % m], deep[(k + 1) % m], deep[k])), INSIDE) for k in range(m)]
    faces.append((bm.faces.new(deep), INSIDE))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def _wreck_works(p):
    """What is left inside: the empty meter seat and torn pipes."""
    lib.lathe(p, RUST_DEEP, [(0.19, 0.075), (0.23, 0.075), (0.235, 0.03)], centre=(-0.08, 0.02), n=10)
    lib.sweep(p, RUST, [(0.09, 0.115, 0.55), (0.09, 0.03, 0.55), (0.09, 0.02, 0.42), (0.05, 0.0, 0.36)], 0.018, n=6)
    lib.sweep(p, COPPER, [(-0.08, 0.02, 0.22), (-0.08, 0.02, 0.33), (-0.12, -0.02, 0.37)], 0.015, n=5)


def _wreck_dial(p):
    """The face with its glass gone: empty drum windows and cracks."""
    kit.frame(p, RUST, kit.rrect(-0.205, 0.205, 0.8, 1.385, 0.035, 0.165, seg=3), kit.rrect(-0.175, 0.175, 0.83, 1.355, 0.02, 0.14, seg=3),
              "y", -0.212, -0.175, bev=0.012)
    marks = [(SHADOW, road.rect(-0.14, 1.11, 0.14, 1.222)), (SHADOW, road.rect(-0.14, 0.97, 0.14, 1.082)),
             ("egg_white", road.rect(-0.12, 0.975, -0.06, 1.04)), ("flannel", road.rect(-0.085, 0.855, 0.085, 0.935)),
             (BLACK, [(-0.13, 1.25), (-0.04, 1.265), (0.01, 1.31), (-0.05, 1.273), (-0.128, 1.258)]),
             (BLACK, [(0.155, 1.09), (0.162, 1.092), (0.15, 0.96), (0.11, 0.9), (0.144, 0.962)])]
    road.card(p, "khaki_dark", kit.rrect(-0.18, 0.18, 0.825, 1.36, 0.02, 0.143, seg=3), marks, road.face_front(-0.196), road.FRONT,
              (0, 0.02, 0))


def _wreck_door(p):
    """The lower door, its top corner bent outward, hanging open."""
    hinge = (-0.205, -0.192, 0.0)
    kit.knuckles(p, "concrete", "z", hinge, (0.23, 0.61), 0.012, (0, 1, 0), 0.016)

    def place(u, v):
        bend = max(0.0, v - 0.45) * 0.28 * max(0.0, (u + 0.05) / 0.25)
        return (u, -0.204 - bend, v)

    outline = [(-0.205, 0.183), (0.19, 0.183), (0.205, 0.2), (0.205, 0.45), (0.2, 0.63), (0.15, 0.677), (-0.05, 0.677),
               (-0.205, 0.677), (-0.205, 0.45)]
    marks = [(RUST, [(-0.03, 0.2), (0.16, 0.2), (0.17, 0.29), (0.08, 0.26), (0.02, 0.3)]),
             (RUST_DEEP, [(0.06, 0.205), (0.13, 0.205), (0.12, 0.235)]),
             (FADED, [(-0.17, 0.5), (-0.02, 0.47), (0.0, 0.63), (-0.16, 0.65)])]
    marks += [(SHADOW, road.rect(-0.12, 0.33 + 0.04 * k, 0.1, 0.345 + 0.04 * k)) for k in range(3)]
    with p.part("Door", pivot=(hinge[0], hinge[1], 0.42), axis="z", limit=-105, rest=-68):
        kit.barrel(p, "cloth_red", "z", hinge, 0.23, 0.61, 0.012)
        road.card(p, "cloth_red", outline, marks, place, road.FRONT, (0, 0.022, 0))


def fuel_pump_abandoned():
    """The 1950s pump left to rot: dented, its door hanging, no hose and no globe.

    Paint sections (swatch -> name):
    metal_dark -> Plinth
    label_red -> Case
    terracotta -> Faded paint
    rust -> Rust
    rust_dark -> Deep rust
    office_dark -> Case inside
    copper -> Torn pipe
    metal_galv -> Chrome bands
    khaki_dark -> Dial face
    shadow -> Openings
    egg_white -> Stuck figure
    flannel -> Price tag
    black -> Cracks
    cloth_red -> Lower door
    concrete -> Hinge caps
    fur_grey -> Globe mount
    siding_grey -> Hose fitting
    rubber -> Hose stub
    """
    p = kit.prop("RS_FuelPump_06")
    road.rounded_slab(p, "metal_dark", kit.rrect(-0.29, 0.29, -0.225, 0.225, 0.07, seg=3), "z", 0.0, 0.1, 0.02)
    _wreck_case(p)
    _wreck_works(p)
    road.ribbed_band(p, CHROME, kit.rrect(-0.262, 0.262, -0.192, 0.192, 0.032, seg=2), 0.695, 0.73, depth=0.007, ribs=1)
    road.ribbed_band(p, RUST_DEEP, kit.rrect(-0.268, 0.268, -0.2, 0.2, 0.034, seg=2), 0.095, 0.15, depth=0.007, ribs=1)
    _wreck_dial(p)
    _wreck_door(p)
    lib.lathe(p, "fur_grey", [(1.485, 0.13), (1.51, 0.125), (1.535, 0.075), (1.545, 0.05), (1.6, 0.05)], n=12)
    ring = [(-0.06, 0.16), (-0.06, 0.205), (-0.04, 0.215), (0.04, 0.215), (0.06, 0.205), (0.06, 0.16)]
    lib.lathe(p, RUST, ring, centre=(0.0, 1.8), axis="y", n=16, wrap=True)
    lib.rod(p, RUST_DEEP, (0.0, 0.0, 1.59), (0.0, 0.0, 1.69), 0.012, n=6)
    kit.disc(p, FITTING, (0.25, -0.02, 1.2), 0.035, 0.03, n=10, axis="x")
    lib.sweep(p, RUBBER, [(0.257, -0.02, 1.2), (0.33, -0.02, 1.19), (0.355, -0.025, 1.12), (0.352, -0.03, 1.05)], 0.021, n=5)
    kit.disc(p, RUST_DEEP, (-0.252, -0.02, 1.02), 0.04, 0.025, n=10, axis="x")
    return p


MODELS = {"RS_FuelPump_01": fuel_pump_modern, "RS_FuelPump_02": fuel_pump_slim, "RS_FuelPump_03": fuel_pump_fifties,
          "RS_FuelPump_04": fuel_pump_visible, "RS_FuelPump_05": fuel_pump_diesel, "RS_FuelPump_06": fuel_pump_abandoned,
          **road_forecourt.MODELS}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
