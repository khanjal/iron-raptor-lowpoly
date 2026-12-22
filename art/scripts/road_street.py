"""Street pieces of the roadside shopfront: newspaper rack, cash machine, coin ride, scenic viewer, postcard rack and firewood rack.

Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (B). Parts of every model are listed in its function's docstring.
"""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh
from mathutils import Vector

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

CHROME, DARK, BLACK, WHITE = "metal_galv", "metal_dark", "black", "enamel_white"
RED, BLUE, LABEL, YELLOW = "label_red", "label_blue", "label_white", "paint_yellow"


def _paper_front(p, x, y, z0, z1):
    """A newspaper standing in a box's window: a sheet with a heading bar, a picture and gray lines for text."""
    marks = [(BLACK, road.rect(x - 0.11, z1 - 0.075, x + 0.11, z1 - 0.035)), ("fur_grey", road.rect(x - 0.11, z1 - 0.2, x + 0.005, z1 - 0.1))]
    for i in range(3):
        marks.append(("fur_grey", road.rect(x + 0.025, z1 - 0.12 - 0.035 * i, x + 0.11, z1 - 0.105 - 0.035 * i)))
        marks.append(("fur_grey", road.rect(x - 0.11, z1 - 0.245 - 0.035 * i, x + 0.11, z1 - 0.23 - 0.035 * i)))
    road.card(p, "paper", road.rect(x - 0.13, z0, x + 0.13, z1), marks, road.face_front(y), road.FRONT, (0, 0.012, 0))


def _news_box(p, x, paint, style, role):
    """One newspaper box standing on the rail at z 0.4: hollow case, papers, coin box and a door that drops forward."""
    top = (1.17, 1.13, 1.1)[style]
    kit.shell(p, paint, "office_dark", kit.rrect(x - 0.205, x + 0.205, 0.4, top, 0.025, seg=1),
              kit.rrect(x - 0.17, x + 0.17, 0.5, top - 0.07, 0.01, seg=1), -0.17, 0.19, 0.16, bev=0.012)
    p.box("paper", (x, 0.02, 0.533), (0.28, 0.24, 0.074))
    p.box("hair_grey", (x, 0.02, 0.578), (0.27, 0.23, 0.018))
    _paper_front(p, x, -0.085, 0.568, top - 0.14)
    if style == 0:                                                           # flat top with a lip over the door
        kit.block(p, paint, (x - 0.215, -0.215, top - 0.004), (x + 0.215, 0.195, top + 0.045), r=0.012, bev=0.006)
        coin_z = top + 0.044
    elif style == 1:                                                         # top sloping down to the front
        side = [(-0.17, top - 0.004), (0.19, top - 0.004), (0.19, top + 0.11), (-0.17, top + 0.025)]
        lib.prism(p, paint, side, x - 0.205, x + 0.205, bevel=0.008, plane="x")
        coin_z = top + 0.078
    else:                                                                    # round top
        arc = [(x + 0.205 * cos(pi * i / 8), top - 0.004 + 0.12 * sin(pi * i / 8)) for i in range(9)]
        lib.prism(p, paint, arc, -0.17, 0.19, bevel=0.008, plane="y")
        coin_z = top + 0.108
    kit.block(p, CHROME, (x - 0.06, 0.02, coin_z - 0.02), (x + 0.06, 0.12, coin_z + 0.085), r=0.015, bev=0.006)
    p.box(BLACK, (x, 0.02, coin_z + 0.048), (0.045, 0.006, 0.012))
    high = top - 0.08
    pivot = (x, -0.186, 0.495)
    kit.knuckles(p, CHROME, "x", pivot, (x - 0.15, x + 0.15), 0.014, (0, 1, 0), 0.02, length=0.03)
    with p.part(role, pivot=pivot, axis="x", limit=75):
        kit.barrel(p, CHROME, "x", pivot, x - 0.1495, x + 0.1495, 0.014)
        kit.frame(p, paint, road.rect(x - 0.195, 0.495, x + 0.195, high + 0.035), road.rect(x - 0.14, 0.62, x + 0.14, high - 0.025), "y",
                  -0.2, -0.172, bev=0.006)
        p.box("clear_glass", (x, -0.185, (0.62 + high - 0.025) / 2), (0.29, 0.005, high - 0.625))
        road.pill(p, CHROME, (x - 0.07, -0.222, high + 0.008), (x + 0.07, -0.222, high + 0.008), 0.012)
        for side in (-0.055, 0.055):
            p.box(CHROME, (x + side, -0.209, high + 0.008), (0.018, 0.026, 0.018))


def news_rack():
    """Three newspaper boxes of different shapes on one stand.

    Parts: two floor bars with four short legs carrying a long rail; on it three boxes (flat top, sloped top, round top), each with a stack of
    papers and a paper standing inside, a coin box on top and a windowed door hinged at its foot.

    Paint sections (swatch -> name):
    metal_dark -> Stand
    metal_galv -> Coin boxes and handles
    label_blue -> Left box
    label_red -> Middle box
    paint_yellow -> Right box
    office_dark -> Box lining
    clear_glass -> Windows
    paper -> Papers
    hair_grey -> Folded edges
    fur_grey -> Print and pictures
    black -> Headlines and slots
    """
    p = kit.prop("RS_NewsRack_01")
    for x in (-0.6, 0.6):
        kit.block(p, DARK, (x - 0.035, -0.22, 0.0), (x + 0.035, 0.22, 0.035), r=0.008, bev=0.004)
        p.box(DARK, (x, 0.04, 0.2), (0.045, 0.045, 0.36))
    kit.block(p, DARK, (-0.66, -0.08, 0.36), (0.66, 0.14, 0.402), r=0.008, bev=0.004)
    for i, (paint, x) in enumerate(((BLUE, -0.45), (RED, 0.0), (YELLOW, 0.45))):
        _news_box(p, x, paint, i, f"Door_{i + 1}")
    return p


def _sloped(lift):
    """A placement on the cash machine's sloped face: (u, v) is (x, distance up the slope)."""
    foot, way = Vector((-0.25, 0.9)), Vector((0.13, 0.32)).normalized()
    out = Vector((-way.y, way.x))

    def place(u, v):
        at = foot + way * v + out * lift
        return (u, at.x, at.y)

    return place, out


def atm():
    """A freestanding cash machine.

    Parts: floor plate; safe cabinet open to the front with a cash cassette inside; safe door with dial and handle on knuckles at its left;
    head on the safe with card and cash slots, keypad ledge and sloped screen; hood roof and cheeks round the screen; lit topper on the roof.

    Paint sections (swatch -> name):
    truck_blue -> Cabinet and head
    office_dark -> Hood
    metal_dark -> Floor plate
    metal_galv -> Fittings
    shadow -> Safe lining
    office_grey -> Safe door
    fur_grey -> Cash cassette
    tractor_green -> Notes and buttons
    screen -> Screen
    glow_cyan -> Screen lines
    black -> Slots
    hair_grey -> Keys
    glow_white -> Topper
    label_red -> Topper symbol
    paint_yellow -> Card chip
    """
    p = kit.prop("RS_Atm_01")
    paint = "truck_blue"
    kit.block(p, DARK, (-0.25, -0.24, 0.0), (0.25, 0.29, 0.055), r=0.02, bev=0.008, axis="z")
    kit.shell(p, paint, "shadow", kit.rrect(-0.24, 0.24, 0.05, 0.725, 0.02, seg=1), kit.rrect(-0.195, 0.195, 0.1, 0.665, 0.01, seg=1),
              -0.22, 0.275, 0.23, bev=0.012)
    kit.block(p, "fur_grey", (-0.11, -0.15, 0.099), (0.11, 0.23, 0.3), r=0.015, bev=0.006)
    road.pill(p, CHROME, (-0.05, -0.165, 0.24), (0.05, -0.165, 0.24), 0.012, n=6)
    for x in (-0.04, 0.04):
        p.box(CHROME, (x, -0.155, 0.24), (0.014, 0.016, 0.014))
    p.box("tractor_green", (0, 0.04, 0.315), (0.15, 0.26, 0.032))
    pivot = (-0.205, -0.243, 0.39)
    kit.knuckles(p, CHROME, "z", pivot, (0.1056, 0.6594), 0.018, (0, 1, 0), 0.025, length=0.04)
    with p.part("Door", pivot=pivot, axis="z", limit=-110):
        kit.barrel(p, CHROME, "z", pivot, 0.105, 0.66, 0.018)
        kit.block(p, "office_grey", (-0.205, -0.261, 0.105), (0.19, -0.225, 0.66), r=0.012, bev=0.006)
        lib.lathe(p, CHROME, [(-0.285, 0.035), (-0.26, 0.045)], centre=(0.03, 0.44), axis="y", n=12)
        p.box(BLACK, (0.03, -0.287, 0.46), (0.01, 0.006, 0.03))
        road.pill(p, CHROME, (0.11, -0.285, 0.34), (0.11, -0.285, 0.48), 0.013)
        p.box(CHROME, (0.11, -0.272, 0.41), (0.022, 0.026, 0.022))
    head = [(-0.25, 0.72), (0.275, 0.72), (0.275, 1.22), (-0.12, 1.22), (-0.25, 0.9)]
    lib.prism(p, paint, head, -0.23, 0.23, bevel=0.012, plane="x")
    place, out = _sloped(0.007)
    road.card(p, "screen", road.rect(-0.155, 0.05, 0.155, 0.29),
              [("glow_cyan", road.rect(-0.11, 0.21, 0.11, 0.235)), ("glow_cyan", road.rect(-0.11, 0.15, 0.05, 0.17)),
               ("glow_cyan", road.rect(-0.11, 0.09, 0.08, 0.11))], place, (0, out.x, out.y), (0, -out.x * 0.012, -out.y * 0.012))
    for x in (-0.19, 0.19):
        for i in range(3):
            q = place(x, 0.11 + 0.055 * i)
            p.box("tractor_green", q, (0.03, 0.022, 0.026))
    kit.block(p, "office_dark", (-0.21, -0.315, 0.84), (0.21, -0.24, 0.885), r=0.012, bev=0.006)
    for row in range(3):
        for col in range(3):
            p.box("hair_grey", (-0.075 + 0.042 * col, -0.301 + 0.02 * row, 0.886), (0.03, 0.015, 0.008))
    p.box("tractor_green", (0.075, -0.281, 0.886), (0.035, 0.05, 0.008))
    for x0, x1, z in ((-0.17, -0.03, 0.775), (0.03, 0.18, 0.765)):
        kit.block(p, CHROME, (x0, -0.268, z - 0.028), (x1, -0.245, z + 0.028), r=0.008, bev=0.004)
        p.box(BLACK, ((x0 + x1) / 2, -0.269, z), (x1 - x0 - 0.04, 0.006, 0.012))
    for side in (-1, 1):
        cheek = [(-0.27, 1.2), (-0.14, 0.93), (-0.03, 1.219), (-0.03, 1.235), (-0.27, 1.235)]
        lib.prism(p, "office_dark", cheek, side * 0.229, side * 0.25, bevel=0.005, plane="x")
    kit.block(p, "office_dark", (-0.25, -0.27, 1.218), (0.25, 0.28, 1.25), r=0.012, bev=0.006)
    road.rounded_slab(p, paint, kit.rrect(-0.22, 0.22, 1.249, 1.45, 0.05, seg=3), "y", -0.03, 0.08, 0.012)
    road.card(p, "glow_white", road.rect(-0.175, 1.28, 0.175, 1.42),
              [(RED, road.rect(-0.16, 1.37, 0.16, 1.395)), (YELLOW, road.rect(-0.13, 1.305, -0.07, 1.35))], road.face_front(-0.037),
              road.FRONT, (0, 0.012, 0))
    return p


def _fin(p, outline, x0, x1, plane):
    lib.prism(p, RED, outline, x0, x1, bevel=0.012, plane=plane)


def coin_ride():
    """A coin-operated rocket ride for a child.

    Parts: rounded plinth; two cheek plates leaning up from it to the rocker pin (the rocker arm); the rocket on the pin: hub lug, lathed body
    with window and bands, three fins, saddle with backrest, handlebar, footrests and tail nozzle; coin box on a post on the plinth.

    Paint sections (swatch -> name):
    truck_blue -> Plinth
    metal_dark -> Rocker arm
    enamel_white -> Rocket body
    label_red -> Nose and fins
    metal_galv -> Bands and handlebar
    black -> Saddle
    clear_glass -> Porthole
    paint_yellow -> Coin box
    glow_amber -> Nozzle glow
    label_white -> Coin figures
    office_dark -> Nozzle
    rubber -> Grips and footrests
    """
    p = kit.prop("RS_CoinRide_01")
    road.rounded_slab(p, "truck_blue", kit.rrect(-0.35, 0.35, -0.68, 0.68, 0.2, seg=4), "z", 0.0, 0.2, 0.035)
    road.rounded_slab(p, CHROME, kit.rrect(-0.29, 0.29, -0.62, 0.62, 0.16, seg=3), "z", 0.19, 0.222, 0.01, steps=1)
    arm = [(0.08, 0.215), (0.34, 0.215), (0.07, 0.56), (0.02, 0.6), (-0.055, 0.56), (-0.055, 0.5)]
    for side in (-1, 1):
        lib.prism(p, DARK, arm, side * 0.052, side * 0.09, bevel=0.007, plane="x")
    pivot = (0.0, 0.0, 0.55)
    for side in (-1, 1):
        kit.disc(p, CHROME, (side * 0.0965, 0, 0.55), 0.035, 0.013, n=10, axis="x")
    with p.part("Rocket", pivot=pivot, axis="x", limit=8):
        kit.barrel(p, CHROME, "x", pivot, -0.0515, 0.0515, 0.028)
        lib.prism(p, WHITE, [(-0.07, 0.535), (0.06, 0.535), (0.11, 0.7), (-0.13, 0.7)], -0.045, 0.045, bevel=0.008, plane="x")
        body = [(-0.74, 0.012), (-0.69, 0.07), (-0.58, 0.14), (-0.42, 0.19), (0.3, 0.2), (0.5, 0.165), (0.6, 0.12)]
        lib.lathe(p, WHITE, body[2:], centre=(0.0, 0.85), axis="y", n=12)
        lib.lathe(p, RED, body[:2] + [(-0.577, body[2][1])], centre=(0.0, 0.85), axis="y", n=12)
        for y, r in ((-0.43, 0.197), (0.34, 0.206)):
            lib.lathe(p, CHROME, [(y - 0.025, r), (y + 0.025, r)], centre=(0.0, 0.85), axis="y", n=12)
        for side in (-1, 1):
            lib.lathe(p, CHROME, [(side * 0.17, 0.07), (side * 0.208, 0.062)], centre=(-0.29, 0.86), axis="x", n=10)
            lib.lathe(p, "clear_glass", [(side * 0.2, 0.046), (side * 0.215, 0.034)], centre=(-0.29, 0.86), axis="x", n=10)
        _fin(p, [(0.22, 0.99), (0.6, 0.93), (0.72, 1.5), (0.55, 1.5)], -0.022, 0.022, "x")
        for side in (-1, 1):
            _fin(p, [(side * 0.13, 0.22), (side * 0.34, 0.6), (side * 0.34, 0.74), (side * 0.13, 0.58)], 0.79, 0.825, "z")
        lib.lathe(p, "office_dark", [(0.58, 0.1), (0.67, 0.125), (0.69, 0.11)], centre=(0.0, 0.85), axis="y", n=12)
        lib.lathe(p, "glow_amber", [(0.68, 0.085), (0.715, 0.05)], centre=(0.0, 0.85), axis="y", n=10)
        road.rounded_slab(p, BLACK, kit.rrect(-0.095, 0.095, -0.17, 0.18, 0.06, seg=3), "z", 1.025, 1.09, 0.022)
        road.rounded_slab(p, BLACK, kit.rrect(-0.085, 0.085, 1.06, 1.24, 0.06, seg=3), "y", 0.15, 0.2, 0.018)
        lib.sweep(p, CHROME, [(-0.14, -0.2, 1.18), (-0.08, -0.23, 1.2), (-0.035, -0.25, 1.03), (0.035, -0.25, 1.03), (0.08, -0.23, 1.2),
                              (0.14, -0.2, 1.18)], 0.016, n=6)
        for side in (-1, 1):
            road.pill(p, "rubber", (side * 0.11, -0.215, 1.19), (side * 0.19, -0.185, 1.175), 0.024)
            lib.rod(p, CHROME, (side * 0.14, -0.12, 0.75), (side * 0.25, -0.12, 0.69), 0.018)
            kit.block(p, "rubber", (side * 0.23 - 0.05, -0.19, 0.665), (side * 0.23 + 0.05, -0.05, 0.695), r=0.015, bev=0.006, axis="z")
    road.post(p, CHROME, 0.285, -0.5, 0.2, 0.72, 0.03, base=0.055, n=8, bolts=False)
    road.rounded_slab(p, YELLOW, kit.rrect(0.225, 0.345, 0.7, 0.94, 0.03, seg=3), "y", -0.56, -0.45, 0.014)
    p.box(BLACK, (0.285, -0.562, 0.885), (0.012, 0.006, 0.055))
    road.card(p, "truck_blue", road.rect(0.235, 0.73, 0.335, 0.835), road.bold_marks(LABEL, "25", 0.245, 0.75, 0.06),
              road.face_front(-0.567), road.FRONT, (0, 0.01, 0))
    return p


def coin_viewer():
    """A coin-operated scenic viewer.

    Parts: round foot; post; step on two brackets at the front; coin box on the post; on the post's top the turning head: hub, yoke arms,
    pivot pins, rounded housing with two eyepieces towards the viewer, two objective lenses away and a brow.

    Paint sections (swatch -> name):
    metal_dark -> Foot and step
    metal_galv -> Post and yoke
    label_blue -> Head
    black -> Eyepieces
    office_dark -> Lens barrels
    clear_glass -> Lenses
    paint_yellow -> Coin box
    label_white -> Coin figures
    rubber -> Step tread
    office_grey -> Brow
    """
    p = kit.prop("RS_CoinViewer_01")
    lib.lathe(p, DARK, [(0.0, 0.25), (0.03, 0.245), (0.07, 0.12), (0.1, 0.08)], n=16)
    lib.lathe(p, CHROME, [(0.095, 0.052), (0.9, 0.045), (1.26, 0.045)], n=10)
    for x in (-0.12, 0.12):
        lib.rod(p, DARK, (x * 0.3, -0.03, 0.15), (x, -0.22, 0.19), 0.018)
    road.rounded_slab(p, DARK, kit.rrect(-0.2, 0.2, -0.32, -0.14, 0.03, seg=2), "z", 0.19, 0.215, 0.008, steps=1)
    road.rounded_slab(p, "rubber", kit.rrect(-0.17, 0.17, -0.3, -0.16, 0.02, seg=1), "z", 0.213, 0.228, 0.005, steps=1)
    road.rounded_slab(p, YELLOW, kit.rrect(-0.085, 0.085, 0.86, 1.12, 0.035, seg=3), "y", -0.11, -0.035, 0.014)
    p.box(BLACK, (0, -0.112, 1.07), (0.012, 0.006, 0.05))
    road.card(p, "label_blue", road.rect(-0.065, 0.89, 0.065, 1.0), road.bold_marks(LABEL, "25", -0.043, 0.912, 0.066),
              road.face_front(-0.117), road.FRONT, (0, 0.01, 0))
    pivot = (0.0, 0.0, 1.26)
    with p.part("Head", pivot=pivot, kind="spin", axis="z", limit=360):
        lib.lathe(p, CHROME, [(1.2599, 0.085), (1.31, 0.08)], n=12)
        yoke = [(-0.215, 1.305), (0.215, 1.305), (0.215, 1.52), (0.175, 1.52), (0.175, 1.345), (-0.175, 1.345), (-0.175, 1.52),
                (-0.215, 1.52)]
        lib.prism(p, CHROME, yoke, -0.035, 0.035, bevel=0.007, plane="y")
        for side in (-1, 1):
            kit.disc(p, DARK, (side * 0.19, 0, 1.49), 0.032, 0.062, n=10, axis="x")
        road.rounded_slab(p, "label_blue", kit.rrect(-0.165, 0.165, 1.385, 1.615, 0.1, seg=4), "y", -0.16, 0.17, 0.04)
        for side in (-1, 1):
            x = side * 0.065
            lib.lathe(p, "office_dark", [(-0.2, 0.032), (-0.155, 0.04)], centre=(x, 1.515), axis="y", n=10)
            lib.lathe(p, BLACK, [(-0.245, 0.052), (-0.22, 0.05), (-0.198, 0.036)], centre=(x, 1.515), axis="y", n=12)
            lib.lathe(p, "clear_glass", [(-0.253, 0.02), (-0.244, 0.028)], centre=(x, 1.515), axis="y", n=10)
            x = side * 0.075
            lib.lathe(p, "office_dark", [(0.16, 0.06), (0.24, 0.066), (0.255, 0.064)], centre=(x, 1.485), axis="y", n=12)
            lib.lathe(p, "clear_glass", [(0.254, 0.05), (0.268, 0.03)], centre=(x, 1.485), axis="y", n=12)
        road.rounded_slab(p, "office_grey", kit.rrect(-0.1, 0.1, -0.17, 0.12, 0.04, seg=2), "z", 1.607, 1.65, 0.014)
    return p


def _card_place(turn, lean_z, bottom, top):
    """A placement on one side of the postcard rack: u across the side, v up, leaning from `bottom` out to `top` in."""
    def place(u, v, lift=0.0):
        out = bottom + (top - bottom) * (v - lean_z) / 0.17 + lift
        return ((u, -out, v), (out, u, v), (-u, out, v), (-out, -u, v))[turn]

    return place


def _postcards(p, turn, tier, z):
    """The two cards leaning in one pocket, each with its view."""
    place = _card_place(turn, z, 0.165, 0.11)
    facing = ((0, -1, 0.3), (1, 0, 0.3), (0, 1, 0.3), (-1, 0, 0.3))[turn]
    back = tuple(-0.006 * c for c in facing)
    for k, x in enumerate((-0.068, 0.068)):
        kind = (turn + tier + k) % 3
        picture = road.rect(x - 0.048, z + 0.015, x + 0.048, z + 0.155)
        ground = road.rect(x - 0.048, z + 0.015, x + 0.048, z + 0.065)
        hill = [(x - 0.046, z + 0.064), (x - 0.012, z + 0.12), (x + 0.03, z + 0.064)]
        marks = [("water_blue", picture), (("tan", "tractor_green", "truck_blue")[kind], ground),
                 (YELLOW, road.circle(x + 0.022, z + 0.122, 0.018, 6))]
        if kind < 2:
            marks.append(("tractor_green" if kind == 0 else "tan", hill))
        road.card(p, LABEL, road.rect(x - 0.058, z + 0.004, x + 0.058, z + 0.17), marks, place, facing, back)


def postcard_rack():
    """A revolving postcard rack.

    Parts: round foot and post; on the post the turning rack: square spine, caps, four sides of four wire pockets on stays, two postcards
    leaning in each pocket with a flat-color view on each.

    Paint sections (swatch -> name):
    metal_dark -> Foot and post
    metal_galv -> Pockets
    cloth_red -> Spine and finial
    label_white -> Card borders
    water_blue -> Skies
    tan -> Sand and ground
    tractor_green -> Hills
    paint_yellow -> Suns
    truck_blue -> Sea
    """
    p = kit.prop("RS_PostcardRack_01")
    lib.lathe(p, DARK, [(0.0, 0.23), (0.025, 0.225), (0.06, 0.07), (0.09, 0.03)], n=16)
    lib.lathe(p, DARK, [(0.085, 0.02), (0.55, 0.02)], n=8)
    with p.part("Rack", pivot=(0, 0, 0.55), kind="spin", axis="z", limit=360):
        p.box("cloth_red", (0, 0, 1.09), (0.19, 0.19, 1.08))
        for z0, z1 in ((0.55, 0.58), (1.6, 1.64)):
            road.rounded_slab(p, "cloth_red", kit.rrect(-0.13, 0.13, -0.13, 0.13, 0.04, seg=2), "z", z0, z1, 0.012, steps=1)
        lib.lathe(p, "cloth_red", [(1.635, 0.04), (1.67, 0.018), (1.7, 0.03)], n=8)
        for turn in range(4):
            for tier in range(4):
                z = 0.62 + 0.245 * tier
                _postcards(p, turn, tier, z)
                place = _card_place(turn, z, 0.165, 0.11)
                lip = _card_place(turn, z, 0.175, 0.175)
                lib.rod(p, CHROME, lip(-0.14, z + 0.022), lip(0.14, z + 0.022), 0.006, n=4)
                for u in (-0.134, 0.134):
                    lib.rod(p, CHROME, lip(u, z + 0.022), _card_place(turn, z, 0.09, 0.09)(u * 0.65, z), 0.005, n=4)
                p.box(CHROME, place(0.0, z + 0.002), (0.25, 0.026, 0.008) if turn % 2 == 0 else (0.026, 0.25, 0.008))
    return p


def _log(p, place, y0, y1):
    """One split log along Y: `place` is (axis x, axis z, radius, first angle, last angle) of its cross-section. The curved side is bark,
    the two split faces pale, the sawn ends plain."""
    x, z, radius, a0, a1 = place
    arc = [(x + radius * cos(a0 + (a1 - a0) * i / 4), z + radius * sin(a0 + (a1 - a0) * i / 4)) for i in range(5)]
    corners = arc if a1 - a0 > 3.0 else [(x, z)] + arc
    bm = bmesh.new()
    a = [bm.verts.new((u, y0, v)) for u, v in corners]
    b = [bm.verts.new((u, y1, v)) for u, v in corners]
    n = len(corners)
    faces = []
    for i in range(n):
        curved = corners[i] in arc and corners[(i + 1) % n] in arc and not (a1 - a0 > 3.0 and i == n - 1)
        faces.append((bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])), "bark" if curved else "wood_light"))
    faces += [(bm.faces.new(a), "dough"), (bm.faces.new(b[::-1]), "dough")]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


# two ways a bundle is packed: (axis x, axis z, radius, first and last angle in degrees) for each of its logs
BUNDLES = (
    ((-0.083, 0.086, 0.086, 180, 360), (0.085, 0.078, 0.078, 180, 360), (0.0, 0.082, 0.096, 58, 122), (-0.072, 0.097, 0.092, 62, 180),
     (0.074, 0.092, 0.09, 0, 116), (0.004, 0.19, 0.078, 0, 180)),
    ((-0.085, 0.0, 0.08, 0, 180), (0.08, 0.0, 0.085, 0, 180), (0.0, 0.035, 0.11, 62, 116), (-0.163, 0.087, 0.11, 0, 62),
     (0.163, 0.09, 0.105, 118, 180), (-0.004, 0.265, 0.125, 236, 304), (-0.06, 0.168, 0.07, 45, 135)),
)


def _hull(points):
    """The convex hull of 2D points, counter-clockwise."""
    def half(run):
        out = []
        for q in run:
            while len(out) > 1 and ((out[-1][0] - out[-2][0]) * (q[1] - out[-2][1])
                                    - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(q)
        return out[:-1]

    ordered = sorted(set(points))
    return half(ordered) + half(ordered[::-1])


def _bundle(p, x, z, shift):
    """Split logs of uneven length packed round a dark middle, with two straps and a carrying handle."""
    logs = BUNDLES[shift % 2]
    points = []
    for i, (u, v, radius, first, last) in enumerate(logs):
        a0, a1 = first * pi / 180, last * pi / 180
        points += [(u + radius * cos(a0 + (a1 - a0) * k / 4), v + radius * sin(a0 + (a1 - a0) * k / 4)) for k in range(5)]
        if last - first < 180:
            points.append((u, v))
        jut = 0.011 * ((3 * i + shift) % 5)
        _log(p, (x + u, z + v, radius, a0, a1), -0.2 + jut, 0.2 - 0.009 * ((i + 2 * shift) % 4))
    _log(p, (x, z + 0.11, 0.055, 0.0, 2 * pi * 0.8), -0.13, 0.13)
    hull = _hull([(round(u, 4), round(max(v, 0.0), 4)) for u, v in points])
    cv = sum(v for _, v in hull) / len(hull)
    outer = [(x + u * 1.035, z + max(cv + (v - cv) * 1.035, 0.0)) for u, v in hull]
    inner = [(x + u * 0.975, z + max(cv + (v - cv) * 0.975, 0.004)) for u, v in hull]
    for y in (-0.11, 0.09):
        kit.frame(p, YELLOW, outer, inner, "y", y, y + 0.035, bev=0.002)
    top = z + max(v for _, v in hull)
    lib.sweep(p, BLACK, [(x, -0.095, top), (x, -0.06, top + 0.045), (x, 0.04, top + 0.045), (x, 0.105, top)], 0.009, n=4)


def firewood_rack():
    """A steel rack of strapped firewood bundles for sale.

    Parts: four posts; three shelves of rails and slats; a top rail with a painted price card; eight bundles of split logs standing on the
    shelves, each with two straps and a handle.

    Paint sections (swatch -> name):
    metal_dark -> Rack
    bark -> Bark
    wood_light -> Split faces
    dough -> Sawn ends
    paint_yellow -> Straps
    black -> Handles
    label_white -> Price card
    label_red -> Price figures
    """
    p = kit.prop("RS_FirewoodRack_01")
    for x in (-0.585, 0.585):
        for y in (-0.23, 0.23):
            p.box(DARK, (x, y, 0.7), (0.035, 0.035, 1.4))
    for i, z in enumerate((0.1, 0.55, 1.0)):
        for y in (-0.23, 0.23):
            p.box(DARK, (0, y, z - 0.035), (1.14, 0.025, 0.03))
        for y in (-0.14, 0.0, 0.14):
            p.box(DARK, (0, y, z - 0.01), (1.15, 0.045, 0.02))
        for x in (-0.57, 0.57):
            p.box(DARK, (x, 0, z - 0.028), (0.02, 0.45, 0.016))
        for k, x in enumerate((-0.37, 0.0, 0.37)):
            if (i, k) != (2, 2):
                _bundle(p, x, z, i + k)
    p.box(DARK, (0, -0.23, 1.385), (1.14, 0.025, 0.03))
    road.card(p, LABEL, road.rect(0.22, 1.285, 0.52, 1.41), road.bold_marks(RED, "5.00", 0.262, 1.3, 0.075), road.face_front(-0.251),
              road.FRONT, (0, 0.012, 0))
    return p


MODELS = {"RS_NewsRack_01": news_rack, "RS_Atm_01": atm, "RS_CoinRide_01": coin_ride, "RS_CoinViewer_01": coin_viewer,
          "RS_PostcardRack_01": postcard_rack, "RS_FirewoodRack_01": firewood_rack}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
