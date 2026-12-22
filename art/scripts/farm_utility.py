"""A short service pole, a phone junction box and a plank bridge for a farm pond.

Run:  blender --python art/scripts/farm_utility.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. Front is -Y. The pole and the bridge stand on z = 0; the box hangs on a
wall with its origin at the mount's middle and its back on y = 0, as GL_ServiceEntry_01 does.
"""

import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Prop

POLE, END, CHINA, IRON, ZINC, BLACK = "log", "wood_light", "porcelain", "metal_dark", "metal_galv", "black"
CASE, BRASS, RED_WIRE, GREEN_WIRE = "office_grey", "gold", "cloth_red", "plant_green"
BOARD, OLD, BEAM = "wood_light", "wood_grey", "wood_dark"
TOP = 5.5

PIECES, piece = lib.registry()


def span(p, colour, x0, x1, y0, y1, z0, z1):
    lib.block(p, colour, (x0, y0, z0), (x1, y1, z1))


def insulator(p, x, y, z):
    """A porcelain pin insulator: a waisted knob on a short iron pin."""
    lib.pin(p, IRON, (x, y), 0.012, z - 0.01, z + 0.06, n=6)
    shape = ((z + 0.04, 0.035), (z + 0.07, 0.045), (z + 0.09, 0.025), (z + 0.11, 0.038), (z + 0.14, 0.018))
    lib.lathe(p, CHINA, shape, centre=(x, y), n=8)


@piece("ServicePole_01")
def pole():
    """The short pole that carries the drop across a yard: a crossarm with two insulators and the drop wire's bracket."""
    p = Prop("GL_ServicePole_01")
    lib.lathe(p, POLE, ((0.0, 0.125), (TOP - 0.02, 0.09)), n=8)
    lib.lathe(p, END, ((TOP - 0.035, 0.084), (TOP, 0.07)), n=8)
    span(p, BEAM, -0.42, 0.42, -0.128, -0.072, TOP - 0.3, TOP - 0.21)
    for x in (-0.34, 0.34):
        insulator(p, x, -0.1, TOP - 0.215)
    for side in (-1, 1):
        lib.sweep(p, IRON, [(side * 0.3, -0.1, TOP - 0.29), (side * 0.03, -0.09, TOP - 0.62)], 0.012, n=4)
    z = TOP - 0.85
    span(p, ZINC, -0.035, 0.035, -0.125, -0.08, z - 0.09, z + 0.09)
    for dz in (-0.065, 0.065):
        span(p, ZINC, -0.02, 0.02, -0.21, -0.11, z + dz - 0.008, z + dz + 0.008)
    lib.pin(p, IRON, (0.0, -0.19), 0.008, z - 0.07, z + 0.07, n=6)
    lib.lathe(p, CHINA, ((z - 0.045, 0.028), (z - 0.02, 0.038), (z, 0.022), (z + 0.02, 0.038), (z + 0.045, 0.028)),
              centre=(0.0, -0.19), n=8)
    lib.sweep(p, BLACK, [(0.0, -0.205, z), (0.05, -0.19, z - 0.12), (0.11, -0.1, z - 0.4), (0.108, -0.04, z - 1.2)], 0.008, n=4)
    for height in (1.6, 2.9):
        lib.lathe(p, ZINC, ((height, 0.116 - height * 0.006), (height + 0.04, 0.116 - height * 0.006)), n=8)
    return p


BOX_W, BOX_D, BOX_H, SKIN_T = 0.15, 0.11, 0.2, 0.012       # half width, depth, half height, sheet


def terminals(p):
    """A board of six pairs of screw posts with their wires."""
    span(p, BLACK, -0.095, 0.095, -0.032, -SKIN_T + 0.002, -0.13, 0.12)
    for row in range(6):
        z = 0.095 - 0.04 * row
        for x in (-0.05, 0.05):
            lib.tube(p, BRASS, "y", [(-0.044, 0.01, 0.01, x, z), (-0.03, 0.01, 0.01, x, z)], n=6)
        wire = RED_WIRE if row % 2 else GREEN_WIRE
        lib.sweep(p, wire, [(-0.05, -0.04, z), (-0.02, -0.048, z - 0.012), (0.05, -0.04, z)], 0.0035, n=4)


def box_door(p):
    front = -BOX_D
    pivot = (-BOX_W - 0.006, front - 0.008, 0.0)
    with p.part("Door", pivot=pivot, kind="hinge", axis="z", limit=-110.0):
        span(p, CASE, -BOX_W - 0.002, BOX_W + 0.002, front - 0.016, front - 0.001, -BOX_H - 0.002, BOX_H + 0.002)
        span(p, IRON, BOX_W - 0.045, BOX_W - 0.02, front - 0.026, front - 0.012, -0.03, 0.03)
        span(p, BLACK, -0.06, 0.06, front - 0.019, front - 0.012, 0.08, 0.11)
    for z in (-0.13, 0.13):
        lib.pin(p, IRON, (pivot[0], pivot[1]), 0.008, z - 0.03, z + 0.03, n=6)
        span(p, IRON, pivot[0], -BOX_W + 0.004, front - 0.006, front + 0.012, z - 0.022, z + 0.022)


@piece("PhoneBox_01")
def phone_box():
    """The telephone company's box on a house wall: a hinged cover over the terminals, the cable coming in underneath."""
    p = Prop("GL_PhoneBox_01")
    span(p, CASE, -BOX_W, BOX_W, -SKIN_T, 0.0, -BOX_H, BOX_H)
    for x0, x1 in ((-BOX_W + 0.001, -BOX_W + SKIN_T), (BOX_W - SKIN_T, BOX_W - 0.001)):
        span(p, CASE, x0, x1, -BOX_D, -0.004, -BOX_H + 0.001, BOX_H - 0.001)
    for z0, z1 in ((-BOX_H, -BOX_H + SKIN_T + 0.001), (BOX_H - SKIN_T - 0.001, BOX_H)):
        span(p, CASE, -BOX_W + 0.006, BOX_W - 0.006, -BOX_D + 0.001, -0.005, z0, z1)
    terminals(p)
    box_door(p)
    lib.sweep(p, ZINC, [(0.06, -0.05, -BOX_H + 0.004), (0.06, -0.05, -BOX_H - 0.33), (0.06, -0.025, -BOX_H - 0.38),
                        (0.06, -0.001, -BOX_H - 0.39)], 0.022, n=8)
    lib.pin(p, IRON, (0.06, -0.05), 0.03, -BOX_H - 0.028, -BOX_H + 0.002, n=8)
    span(p, IRON, 0.02, 0.1, -0.078, 0.0, -BOX_H - 0.25, -BOX_H - 0.22)
    lib.sweep(p, BLACK, [(-0.06, -0.05, -BOX_H + 0.005), (-0.065, -0.04, -BOX_H - 0.18), (-0.06, -0.01, -BOX_H - 0.3)], 0.008)
    return p


DECK, HALF_LONG, HALF_WIDE = 0.32, 1.5, 0.55
WEATHERED = (1, 4, 5, 10, 14, 16)      # the planks gone grey, in no pattern


@piece("PlankBridge_01")
def plank_bridge():
    """Planks across two beams that rest on a sill at each bank; no rails."""
    p = Prop("GR_PlankBridge_01")
    for y in (-HALF_LONG + 0.14, HALF_LONG - 0.14):
        span(p, BEAM, -HALF_WIDE - 0.03, HALF_WIDE + 0.03, y - 0.1, y + 0.1, 0.0, 0.1)
    for x in (-0.36, 0.36):
        span(p, BEAM, x - 0.07, x + 0.07, -HALF_LONG + 0.02, HALF_LONG - 0.02, 0.098, DECK - 0.048)
    rng = Random(5101)
    count = 18
    pitch = 2 * HALF_LONG / count
    for k in range(count):
        y = -HALF_LONG + pitch * k
        over, lift = rng.uniform(-0.035, 0.035), rng.uniform(-0.004, 0.004)
        colour = OLD if k in WEATHERED else BOARD
        span(p, colour, -HALF_WIDE + over, HALF_WIDE + over, y + 0.004, y + pitch - 0.004, DECK - 0.05, DECK + lift)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Utility")
