"""Vending machines of the roadside theme: soda, snacks, hot drinks and gumballs. Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (B).

Parts of every model are listed in its function's docstring.
"""

from contextlib import contextmanager
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

CHROME, DARK, BLACK, WHITE = "metal_galv", "metal_dark", "black", "enamel_white"
RED, BLUE, LABEL, GOLD = "label_red", "label_blue", "label_white", "gold"
CANDY = (RED, "paint_yellow", BLUE, "tractor_green", "food_orange", LABEL, "pink")


@contextmanager
def _hinged_door(p, role, x, y_mid, heights, paint):
    """Three short knuckles at `heights` for an upright door whose slab ends at its right edge x, just inside the cabinet's side; the
    body of the `with` is the door."""
    radius = 0.012
    pivot = (x + radius, y_mid, heights[1])
    back = y_mid + 0.029                                             # the door's back face, just before the cabinet's front
    for z in heights:
        for cap in (z - 0.0413, z + 0.0413):
            kit.disc(p, paint, (pivot[0], y_mid, cap), radius, 0.022, n=8, axis="z")
            p.box(paint, (pivot[0], (y_mid + back) / 2 + 0.006, cap), (0.008, back - y_mid + 0.012, 0.02))
            p.box(paint, (x - 0.008, back + 0.0075, cap), (0.048, 0.013, 0.02))
    with kit.side_door(p, role, "right", pivot[0], y_mid, pivot[2]):
        for z in heights:
            kit.disc(p, paint, (pivot[0], y_mid, z), radius, 0.06, n=8, axis="z")
        yield


def _bottle_end(p, x, z, cap):
    """A bottle lying on its sloping shelf with its cap towards the buyer."""
    points = [(x, y, z + 0.12 * (y + 0.245)) for y in (-0.245, -0.2, -0.17, -0.02)]
    lib.sweep(p, "glass_green", points, [0.015, 0.015, 0.036, 0.036], n=6)
    lib.lathe(p, cap, [(-0.26, 0.031), (-0.244, 0.031)], centre=(x, z), axis="y", n=6)


def _racks(p):
    """Seven sloping shelves of bottles on two uprights, and the cooling unit under them."""
    for x in (-0.213, 0.253):
        p.box("shadow", (x, 0.1, 0.8), (0.018, 0.03, 1.25))
    for i in range(7):
        z = 0.69 + 0.105 * i
        shelf = [(-0.19, z - 0.033), (0.29, z + 0.0246), (0.29, z + 0.0326), (-0.19, z - 0.025)]
        lib.prism(p, "shadow", shelf, -0.215, 0.255, plane="x")
        for k, x in enumerate((-0.15, 0.02, 0.18)):
            _bottle_end(p, x, z, ("paint_yellow", LABEL, BLUE, RED)[(i + k) % 4])
    kit.block(p, DARK, (-0.24, -0.04, 0.179), (0.06, 0.285, 0.4), r=0.02, bev=0.008)
    lib.lathe(p, DARK, [(0.179, 0.08), (0.36, 0.08), (0.42, 0.035)], centre=(0.16, 0.13), n=10)
    lib.sweep(p, "copper", [(0.16, 0.13, 0.41), (0.16, 0.13, 0.5), (-0.1, 0.13, 0.5), (-0.1, 0.13, 0.39)], 0.012, n=4)


def soda_machine():
    """A 1950s upright bottle machine with round shoulders.

    Parts: feet; round-shouldered cabinet open to the front; seven sloping shelves of bottles lying caps forward; cooling unit and pipe on
    the floor; full front door on three knuckles at the right with the bottle window, coin slot, coin return, price card and a star burst;
    narrow glass door hinged on the front door over the window.

    Paint sections (swatch -> name):
    cloth_red -> Cabinet and door
    enamel_cream -> Star and card
    metal_galv -> Trim and fittings
    clear_glass -> Window
    shadow -> Bottle shelves
    glass_green -> Bottles
    paint_yellow -> Gold caps
    label_white -> White caps
    label_blue -> Second caps
    label_red -> Red caps
    flannel -> Price figures
    black -> Coin slot
    metal_dark -> Cooling unit
    copper -> Cooling pipe
    """
    p = kit.prop("RS_SodaMachine_01")
    paint = "cloth_red"
    outline = kit.rrect(-0.35, 0.35, 0.06, 1.65, 0.035, 0.19, seg=4)
    kit.legs(p, DARK, (-0.29, 0.29), (-0.2, 0.26), 0.07, 0.03)
    kit.shell(p, paint, "enamel_cream", outline, kit.rrect(-0.3, 0.3, 0.18, 1.45, 0.02, 0.1, seg=4), -0.262, 0.325, 0.28, bev=0.018)
    _racks(p)
    with _hinged_door(p, "Door", 0.34, -0.295, (0.33, 0.8, 1.27), paint):
        window = road.rect(-0.232, 0.625, -0.068, 1.39)
        kit.painted(p, paint, kit.rrect(-0.349, 0.34, 0.075, 1.645, 0.035, 0.19, seg=4), [(None, window)], road.face_front(-0.325),
                    road.FRONT, depth=(0, 0.059, 0))
        burst = [(0.12 + (0.105 if i % 2 == 0 else 0.045) * cos(tau * i / 16), 1.44 + (0.105 if i % 2 == 0 else 0.045) * sin(tau * i / 16))
                 for i in range(16)]
        road.card(p, "enamel_cream", burst, [], road.face_front(-0.331), road.FRONT, (0, 0.009, 0))
        road.card(p, "enamel_cream", road.rect(0.035, 1.14, 0.235, 1.26), road.bold_marks("flannel", "10", 0.092, 1.16, 0.08),
                  road.face_front(-0.33), road.FRONT, (0, 0.009, 0))
        kit.block(p, CHROME, (0.09, -0.342, 0.96), (0.18, -0.323, 1.09), r=0.012, bev=0.005)
        p.box(BLACK, (0.135, -0.343, 1.035), (0.012, 0.006, 0.06))
        road.pill(p, CHROME, (0.135, -0.36, 0.84), (0.135, -0.36, 0.9), 0.016)
        p.box(CHROME, (0.135, -0.338, 0.87), (0.02, 0.035, 0.02))
        kit.frame(p, CHROME, road.rect(0.08, 0.55, 0.19, 0.66), road.rect(0.095, 0.565, 0.175, 0.645), "y", -0.345, -0.322, bev=0.005)
        p.box(BLACK, (0.135, -0.326, 0.605), (0.082, 0.006, 0.082))
        for z in (0.38, 0.45):
            kit.block(p, CHROME, (-0.29, -0.335, z), (0.29, -0.322, z + 0.03), r=0.006, bev=0.003)
        pivot = (-0.258, -0.336, 1.0)
        kit.knuckles(p, CHROME, "z", pivot, (0.68, 1.32), 0.009, (0, 1, 0), 0.012, length=0.025)
        with p.part("BottleDoor", pivot=pivot, axis="z", limit=-100, on="Door"):
            kit.barrel(p, CHROME, "z", pivot, 0.679, 1.321, 0.009)
            kit.frame(p, CHROME, road.rect(-0.258, 0.597, -0.043, 1.418), road.rect(-0.235, 0.622, -0.066, 1.393), "y", -0.345, -0.327,
                      bev=0.004)
            p.box("clear_glass", (-0.1505, -0.336, 1.0075), (0.175, 0.006, 0.779))
            road.pill(p, CHROME, (-0.054, -0.356, 0.96), (-0.054, -0.356, 1.06), 0.009)
            p.box(CHROME, (-0.054, -0.349, 1.01), (0.012, 0.012, 0.03))
    return p


def _spiral(p, x, z, y0, y1, radius):
    """A wire coil running back from y0 to y1 about the line (x, ., z)."""
    steps = 8
    points = [(x + radius * cos(tau * i / 5 - pi / 2), y0 + (y1 - y0) * i / steps, z + radius * sin(tau * i / 5 - pi / 2))
              for i in range(steps + 1)]
    lib.sweep(p, CHROME, points, 0.0045, n=3)


def _snack(p, x, y, z, colour, kind):
    """A bag (pinched top) or a flat bar standing in a coil."""
    if kind:
        rings = [kit.ring("z", z + dz, road.rect(x - w, y - d, x + w, y + d))
                 for dz, w, d in ((0.0, 0.055, 0.012), (0.035, 0.062, 0.028), (0.135, 0.058, 0.008))]
        kit.skin(p, rings, colour)
        p.box(LABEL, (x, y - 0.0235, z + 0.058), (0.06, 0.008, 0.035))
    else:
        p.box(colour, (x, y, z + 0.035), (0.085, 0.03, 0.07))


def snack_machine():
    """A glass-front spiral snack machine.

    Parts: feet; cabinet open to the front; four trays with price strips; twelve wire coils on the trays, each holding bags or bars; front door
    on knuckles at the right with the window, keypad, screen, coin and note slots and the delivery opening; delivery flap hinged in it.

    Paint sections (swatch -> name):
    truck_blue -> Cabinet and door
    office_dark -> Lining and trays
    metal_galv -> Coils and fittings
    clear_glass -> Window
    paper -> Price strips
    black -> Figures
    shoe_black -> Slots
    screen -> Screen
    office_grey -> Keypad panel
    label_red -> First snacks
    paint_yellow -> Second snacks
    tractor_green -> Third snacks
    food_orange -> Fourth snacks
    label_white -> Wrapper bands
    fur_grey -> Delivery flap
    metal_dark -> Feet
    """
    p = kit.prop("RS_SnackMachine_01")
    paint, inner = "truck_blue", "office_dark"
    kit.legs(p, DARK, (-0.42, 0.42), (-0.27, 0.34), 0.09, 0.035)
    kit.shell(p, paint, inner, kit.rrect(-0.5, 0.5, 0.08, 1.83, 0.05, seg=1), kit.rrect(-0.455, 0.455, 0.2, 1.76, 0.02, seg=1), -0.34,
              0.42, 0.37, bev=0.02)
    snacks = (RED, "paint_yellow", "tractor_green", "food_orange")
    for row in range(4):
        z = 0.58 + 0.29 * row
        p.box(inner, (0, 0.03, z - 0.008), (0.915, 0.69, 0.016))
        prices = (("75", "60", "90"), ("65", "85", "50"), ("95", "70", "80"), ("55", "75", "60"))[row]
        marks = []
        for col, price in enumerate(prices):
            x = -0.3 + 0.22 * col
            marks += road.bold_marks(BLACK, price, x - road.bold_width(price, 0.038) / 2, z - 0.039, 0.038)
            _spiral(p, x, z + 0.062, -0.29, 0.372, 0.064)
            for k in range(2):
                _snack(p, x, -0.235 + 0.133 * k, z - 0.002, snacks[(row + col + (k if col == 1 else 0)) % 4], (row + col) % 3 != 2)
        road.card(p, "paper", road.rect(-0.42, z - 0.044, 0.22, z + 0.004), marks, road.face_front(-0.321), road.FRONT, (0, 0.01, 0))
    with _hinged_door(p, "Door", 0.49, -0.372, (0.33, 0.95, 1.57), paint):
        window = road.rect(-0.44, 0.5, 0.2, 1.74)
        bay = road.rect(-0.415, 0.22, 0.175, 0.4)
        kit.painted(p, paint, kit.rrect(-0.5, 0.49, 0.085, 1.825, 0.05, seg=1), [(None, window), (None, bay)], road.face_front(-0.401),
                    road.FRONT, depth=(0, 0.058, 0))
        p.box("clear_glass", (-0.12, -0.375, 1.12), (0.648, 0.006, 1.248))
        kit.frame(p, CHROME, road.rect(-0.458, 0.482, 0.218, 1.758), road.rect(-0.438, 0.502, 0.198, 1.738), "y", -0.41, -0.398, bev=0.003)
        road.card(p, "office_grey", road.rect(0.25, 0.62, 0.455, 1.6), [("screen", road.rect(0.27, 1.45, 0.435, 1.55))],
                  road.face_front(-0.408), road.FRONT, (0, 0.009, 0))
        for row in range(3):
            for col in range(3):
                p.box(CHROME, (0.295 + 0.057 * col, -0.41, 1.36 - 0.06 * row), (0.04, 0.01, 0.042))
        for x0, z0, x1, z1 in ((0.29, 1.0, 0.33, 1.1), (0.36, 1.035, 0.45, 1.065)):
            kit.block(p, CHROME, (x0 - 0.008, -0.422, z0 - 0.008), (x1 + 0.008, -0.406, z1 + 0.008), r=0.006, bev=0.002)
            p.box("shoe_black", ((x0 + x1) / 2, -0.423, (z0 + z1) / 2), ((x1 - x0) * 0.6, 0.004, (z1 - z0) * 0.3))
        kit.block(p, CHROME, (0.3, -0.425, 0.68), (0.42, -0.406, 0.78), r=0.012, bev=0.004)
        p.box("shoe_black", (0.36, -0.426, 0.73), (0.075, 0.004, 0.05))
        pivot = (-0.12, -0.3935, 0.392)
        with p.part("Flap", pivot=pivot, axis="x", limit=60, on="Door"):
            kit.barrel(p, CHROME, "x", pivot, -0.415, 0.175, 0.0065)
            kit.block(p, "fur_grey", (-0.41, -0.398, 0.228), (0.17, -0.389, 0.392), r=0.008, bev=0.003)
            p.box(CHROME, (-0.12, -0.401, 0.25), (0.24, 0.008, 0.016))
    return p


def coffee_vendor():
    """A hot drink vending machine.

    Parts: feet; cabinet open to the front; three ingredient hoppers on a shelf and a water tank below; front door on knuckles at the right with
    the cup picture, four lit buttons, coin slot and the cup bay; bay liner with drip grate and cup on the door; clear flap hinged over the bay.

    Paint sections (swatch -> name):
    dark_brown -> Cabinet and door
    enamel_cream -> Picture panel
    label_white -> Cup picture
    food_orange -> Picture band
    hair_grey -> Picture steam
    glow_amber -> Buttons
    metal_galv -> Trim and fittings
    metal_dark -> Bay and feet
    paper -> Cup
    clear_glass -> Bay flap
    brown_coat -> Coffee hopper
    porcelain -> Sugar and milk
    water_blue -> Water tank
    black -> Coin slot
    """
    p = kit.prop("RS_CoffeeVendor_01")
    paint = "dark_brown"
    kit.legs(p, DARK, (-0.31, 0.31), (-0.22, 0.28), 0.09, 0.03)
    kit.shell(p, paint, "enamel_cream", kit.rrect(-0.375, 0.375, 0.08, 1.83, 0.05, seg=2),
              kit.rrect(-0.33, 0.33, 0.14, 1.76, 0.02, seg=2), -0.29, 0.35, 0.31, bev=0.02)
    p.box(DARK, (0, 0.16, 1.1), (0.665, 0.31, 0.022))
    for x, colour in ((-0.2, "brown_coat"), (0.0, "porcelain"), (0.2, "porcelain")):
        kit.block(p, colour, (x - 0.085, 0.04, 1.11), (x + 0.085, 0.27, 1.5), r=0.02, bev=0.006, axis="z")
        kit.block(p, DARK, (x - 0.09, 0.035, 1.497), (x + 0.09, 0.275, 1.54), r=0.02, bev=0.006, axis="z")
    kit.block(p, "water_blue", (-0.22, 0.05, 0.14), (0.22, 0.29, 0.55), r=0.04, bev=0.012, axis="z")
    with _hinged_door(p, "Door", 0.365, -0.322, (0.33, 0.95, 1.57), paint):
        hole = road.rect(-0.13, 0.68, 0.13, 1.0)
        kit.painted(p, paint, kit.rrect(-0.374, 0.365, 0.085, 1.825, 0.05, seg=2), [(None, hole)], road.face_front(-0.351), road.FRONT,
                    depth=(0, 0.058, 0))
        cup = [(-0.13, 1.52), (0.1, 1.52), (0.095, 1.45), (0.14, 1.45), (0.165, 1.42), (0.14, 1.36), (0.08, 1.355), (0.05, 1.33),
               (-0.08, 1.33), (-0.11, 1.37)]
        steam = [[(x - 0.014, 1.55), (x + 0.012, 1.55), (x + 0.04, 1.61), (x + 0.002, 1.69), (x - 0.02, 1.69), (x + 0.016, 1.61)]
                 for x in (-0.08, 0.02)]
        road.card(p, "enamel_cream", road.rect(-0.3, 1.24, 0.3, 1.76), [("food_orange", road.rect(-0.29, 1.25, 0.29, 1.31)), (LABEL, cup),
                  ("hair_grey", steam[0]), ("hair_grey", steam[1])], road.face_front(-0.36), road.FRONT, (0, 0.012, 0))
        for i in range(4):
            x = -0.21 + 0.14 * i
            kit.block(p, CHROME, (x - 0.048, -0.362, 1.115), (x + 0.048, -0.346, 1.195), r=0.012, bev=0.004)
            kit.block(p, "glow_amber", (x - 0.034, -0.372, 1.13), (x + 0.034, -0.359, 1.18), r=0.012, bev=0.004)
        kit.block(p, CHROME, (0.2, -0.368, 0.82), (0.3, -0.348, 0.98), r=0.012, bev=0.005)
        p.box(BLACK, (0.25, -0.369, 0.925), (0.012, 0.006, 0.06))
        kit.shell(p, DARK, DARK, road.rect(-0.155, 0.655, 0.155, 1.025), road.rect(-0.13, 0.68, 0.13, 1.0), -0.296, -0.15, -0.165,
                  bev=0.006)
        for i in range(5):
            p.box(CHROME, (0, -0.31 + 0.028 * i, 0.686), (0.22, 0.014, 0.012))
        kit.block(p, CHROME, (-0.025, -0.28, 0.93), (0.025, -0.16, 0.99), r=0.006, bev=0.003)      # the spout over the cup
        lib.lathe(p, "paper", [(0.69, 0.03), (0.8, 0.045), (0.81, 0.047)], centre=(0, -0.25), n=10)
        kit.frame(p, CHROME, road.rect(-0.155, 0.655, 0.155, 1.025), road.rect(-0.128, 0.682, 0.128, 0.998), "y", -0.362, -0.349, bev=0.004)
        pivot = (0, -0.37, 0.999)
        for x in (-0.142, 0.142):
            p.box(CHROME, (x, -0.366, 0.999), (0.016, 0.012, 0.016))
        with p.part("Flap", pivot=pivot, axis="x", limit=-80, on="Door"):
            kit.barrel(p, CHROME, "x", pivot, -0.134, 0.134, 0.007)
            p.box("clear_glass", (0, -0.37, 0.85), (0.255, 0.007, 0.29))
            p.box(CHROME, (0, -0.374, 0.715), (0.1, 0.012, 0.018))
    return p


def _packed(centre, step, count):
    """The places of a close packing about `centre`, `count` steps each way, layer by layer upwards."""
    cx, cy, cz = centre
    for k in range(-count, count + 1):
        for j in range(-count, count + 1):
            for i in range(-count, count + 1):
                yield cx + (i + 0.5 * ((j + k) % 2)) * step, cy + (j + 0.5 * (k % 2)) * step * 0.87, cz + k * step * 0.82


def _heap(p, centre, radius, ball, level, colours, floor):
    """Balls packed in a globe: a plain core stands on `floor` and only the outer layer and the top are drawn, none above `level`."""
    cx, cy, cz = centre
    step = ball * 1.72
    count = int(radius / step) + 2
    n = 0
    core = radius - ball * 0.55
    low, high = max(floor, cz - core), min(level - ball * 1.1, cz + core)
    profile = [(at, max((core ** 2 - (at - cz) ** 2) ** 0.5 if abs(at - cz) < core else 0.0, ball)) for at in
               (low + (high - low) * i / 3 for i in range(4))]
    lib.lathe(p, colours[-1], [(floor - 0.004, profile[0][1])] + profile[1:], centre=(cx, cy), n=8)
    for x, y, z in _packed(centre, step, count):
        if z < floor + ball * 0.75 or z > level:
            continue
        far = ((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) ** 0.5
        top = z > level - step * 0.82
        if far <= radius and (far > radius - step * 0.75 or top):
            road.ball(p, colours[n % len(colours)], (x, y, z), ball)
            n += 3


def _chute(p, role, x, y, z, colour):
    """A spout on the face at y with a flap hinged along its top."""
    kit.frame(p, CHROME, road.rect(x - 0.04, z, x + 0.04, z + 0.06), road.rect(x - 0.028, z + 0.01, x + 0.028, z + 0.048), "y",
              y - 0.025, y + 0.012, bev=0.004)
    p.box(BLACK, (x, y + 0.004, z + 0.029), (0.06, 0.008, 0.042))
    pivot = (x, y - 0.0305, z + 0.048)
    for side in (-1, 1):
        p.box(CHROME, (x + side * 0.035, y - 0.027, z + 0.048), (0.008, 0.012, 0.01))
    with p.part(role, pivot=pivot, axis="x", limit=-70):
        kit.barrel(p, colour, "x", pivot, x - 0.031, x + 0.031, 0.0045)
        p.box(colour, (x, y - 0.0305, z + 0.028), (0.058, 0.007, 0.04))


def _knob(p, role, x, y, z, size=1.0):
    """A coin knob on the face at y: a disc with a grip bar that spins."""
    kit.disc(p, CHROME, (x, y - 0.004, z), 0.04 * size, 0.012, n=12)
    with p.part(role, pivot=(x, y - 0.01, z), kind="spin", axis="y", limit=360):
        kit.disc(p, CHROME, (x, y - 0.019, z), 0.028 * size, 0.018, n=10)
        road.pill(p, CHROME, (x - 0.034 * size, y - 0.032, z), (x + 0.034 * size, y - 0.032, z), 0.009 * size, n=6)


def gumball_machine():
    """One glass globe of gumballs on a cast stand.

    Parts: round cast base; chrome post; coin body with knob, chute and flap on its front; collar; clear globe holding a heap of balls; lid
    with a knob.

    Paint sections (swatch -> name):
    cloth_red -> Base and body
    metal_galv -> Post and fittings
    clear_glass -> Globe
    black -> Chute opening
    label_red -> First balls
    paint_yellow -> Second balls
    label_blue -> Third balls
    tractor_green -> Fourth balls
    food_orange -> Fifth balls
    label_white -> Sixth balls
    pink -> Seventh balls
    fur_grey -> Chute flap
    """
    p = kit.prop("RS_GumballMachine_01")
    paint = "cloth_red"
    lib.lathe(p, paint, [(0.0, 0.17), (0.025, 0.175), (0.05, 0.14), (0.075, 0.065), (0.11, 0.038)], n=16)
    lib.lathe(p, CHROME, [(0.105, 0.024), (0.76, 0.024)], n=10)
    lib.lathe(p, CHROME, [(0.4, 0.034), (0.43, 0.034)], n=10)
    road.rounded_slab(p, paint, kit.rrect(-0.11, 0.11, -0.11, 0.11, 0.04, seg=2), "z", 0.74, 0.92, 0.016)
    lib.lathe(p, paint, [(0.915, 0.1), (0.945, 0.095), (0.965, 0.075)], n=14)
    lib.lathe(p, CHROME, [(0.94, 0.06), (0.972, 0.06)], n=10)
    _knob(p, "Knob", 0, -0.11, 0.864)
    _chute(p, "Chute", 0, -0.11, 0.755, "fur_grey")
    centre = (0.0, 0.0, 1.088)
    profile = [(0.952, 0.06)] + [(1.088 - 0.16 * cos(pi * k / 9), 0.16 * sin(pi * k / 9)) for k in range(2, 8)] + [(1.228, 0.072)]
    lib.lathe(p, "clear_glass", profile, n=14)
    _heap(p, centre, 0.135, 0.025, 1.12, CANDY, 0.97)
    lib.lathe(p, paint, [(1.222, 0.085), (1.24, 0.08), (1.262, 0.035)], n=14)
    road.ball(p, CHROME, (0, 0, 1.268), 0.022)
    return p


def _head_contents(p, x, kind):
    """What is in one square head, on its floor at z 0.872."""
    if kind == 0:
        _heap(p, (x, 0.0, 0.925), 0.078, 0.022, 0.97, CANDY, 0.872)
    elif kind == 1:
        spots = ((-0.052, -0.048, 0, 0), (0.005, -0.052, 0, 1), (0.055, -0.04, 0, 0), (-0.035, 0.025, 0, 1), (0.035, 0.03, 0, 0),
                 (-0.047, -0.043, 1, 1), (0.008, -0.048, 1, 0))
        for i, (dx, dy, layer, turn) in enumerate(spots):
            dz = 0.042 * layer
            at = (x + dx, dy, 0.894 + dz)
            lib.lathe(p, LABEL, [(at[2] - 0.022, 0.014), (at[2] - 0.006, 0.026), (at[2], 0.026)], centre=at[:2], n=6, phase=turn)
            lib.lathe(p, (RED, "truck_blue", "plant_green")[i % 3], [(at[2] - 0.001, 0.027), (at[2] + 0.014, 0.022), (at[2] + 0.024, 0.008)],
                      centre=at[:2], n=6, phase=turn)
    else:
        for i in range(28):
            layer, spot = divmod(i, 16)
            dx, dy = -0.063 + 0.042 * (spot % 4), -0.063 + 0.042 * (spot // 4)
            if layer < 2 or spot % 3 == 0:
                p.box(("tan", "crust", "brown_coat")[(i * 7) % 3], (x + dx, dy, 0.89 + 0.033 * layer), (0.042, 0.036, 0.036),
                      rot=(0, 0, (i * 37) % 90))


def gumball_row():
    """Three square candy heads side by side on one stand.

    Parts: base plate; two posts; crossbar; on it three heads, each a coin base with knob and chute, a clear box with its own contents (balls,
    capsules, nuts) and a lid.

    Paint sections (swatch -> name):
    metal_dark -> Stand base
    metal_galv -> Posts and fittings
    cloth_red -> Left head
    label_blue -> Middle head
    truck_blue -> Second candy
    tractor_green -> Right head
    plant_green -> Third candy
    clear_glass -> Glass boxes
    label_red -> Red candy
    paint_yellow -> Yellow balls
    food_orange -> Orange balls
    label_white -> Capsule shells
    pink -> Pink balls
    tan -> Light nuts
    crust -> Roasted nuts
    brown_coat -> Dark nuts
    black -> Chute openings
    fur_grey -> Chute flaps
    """
    p = kit.prop("RS_GumballMachine_02")
    road.rounded_slab(p, DARK, kit.rrect(-0.3, 0.3, -0.15, 0.15, 0.06, seg=2), "z", 0.0, 0.03, 0.01)
    for x in (-0.19, 0.19):
        road.post(p, CHROME, x, 0.0, 0.025, 0.71, 0.022, base=0.05, n=10, bolts=False)
    kit.block(p, CHROME, (-0.36, -0.045, 0.7), (0.36, 0.045, 0.74), r=0.01, bev=0.005)
    for i, paint in enumerate(("cloth_red", BLUE, "tractor_green")):
        x = -0.245 + 0.245 * i
        road.rounded_slab(p, paint, kit.rrect(x - 0.11, x + 0.11, -0.11, 0.11, 0.025, seg=1), "z", 0.739, 0.872, 0.012, steps=1)
        _knob(p, f"Knob_{i + 1}", x, -0.11, 0.838, size=0.75)
        _chute(p, f"Chute_{i + 1}", x, -0.11, 0.742, "fur_grey")
        for dx in (-0.09, 0.09):
            for dy in (-0.09, 0.09):
                p.box(CHROME, (x + dx, dy, 0.966), (0.014, 0.014, 0.19))
        for axis, at in (("y", -0.092), ("y", 0.092), ("x", x - 0.092), ("x", x + 0.092)):
            size = (0.17, 0.005, 0.186) if axis == "y" else (0.005, 0.17, 0.186)
            p.box("clear_glass", (x, at, 0.964) if axis == "y" else (at, 0, 0.964), size)
        _head_contents(p, x, i)
        road.rounded_slab(p, paint, kit.rrect(x - 0.115, x + 0.115, -0.115, 0.115, 0.03, seg=1), "z", 1.056, 1.09, 0.01, steps=1)
        lib.lathe(p, paint, [(1.088, 0.085), (1.125, 0.04), (1.135, 0.015)], centre=(x, 0), n=8)
        road.ball(p, CHROME, (x, 0, 1.146), 0.016)
    return p


MODELS = {"RS_SodaMachine_01": soda_machine, "RS_SnackMachine_01": snack_machine, "RS_CoffeeVendor_01": coffee_vendor,
          "RS_GumballMachine_01": gumball_machine, "RS_GumballMachine_02": gumball_row}
COUPLED = {"RS_SodaMachine_01": (("Door", "BottleDoor"),), "RS_SnackMachine_01": (("Door", "Flap"),),
           "RS_CoffeeVendor_01": (("Door", "Flap"),)}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
