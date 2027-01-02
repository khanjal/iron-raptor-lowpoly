"""A street cable car like San Francisco's single-ended ones: benches facing out in an open front, a closed cabin behind, a platform at the back.

Run:  blender --python art/scripts/cable_car.py
Sizes and parts are in docs/assets/briefs/cable-car.md. Front -Y, origin on the street under the middle. One mesh; it carries no number or name.
"""

import sys
from math import cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from elevated import collared
from facade_kit import BLACK, CREAM, DARK, GOLD, PANE, WARM, WOOD, Block, Side, bays, rect

PIECES, piece = lib.registry()
BODY, TRIM, ROOF, RED = "barn_red", CREAM, "fabric_grey", "glow_red"
SIDES = (-1, 1)
FLOOR, SILL, EAVE = 0.82, 1.5, 2.6                                           # the floor's top, the foot of the windows, the underside of the roof
HALF, FRONT, BULKHEAD, TAIL = 1.02, -3.95, -0.35, 3.3                        # half the body's width; the dash, the cabin's front wall and its back wall
NOSE = ((-HALF, FRONT + 0.4), (-0.6, FRONT), (0.6, FRONT), (HALF, FRONT + 0.4))    # the outline of the rounded front
AXLE = 0.3 * cos(pi / 8)                                                     # an eight-sided wheel stands on a flat
ARCH = ((1.17, EAVE), (1.17, 2.66), (0.9, 2.79), (0.5, 2.86))                # half the roof's outline, from the eave up to the raised middle


def running_gear(p):
    """Two trucks of four wheels under a dark frame, a step along each side, and the floor."""
    lib.block(p, DARK, (-0.46, -3.85, 0.42), (0.46, 3.95, 0.74))
    floor = [*NOSE, (HALF, 4.1), (-HALF, 4.1)]                               # its front follows the dash, a little behind it
    lib.skin(p, WOOD, [[(x * 0.99, y + 0.02, z) for x, y in floor] for z in (0.74, FLOOR)])
    for y in (-2.3, 2.3):
        for d in (-0.62, 0.62):
            for side in SIDES:
                x = sorted((side * 0.5, side * 0.62))
                lib.lathe(p, BLACK, [(x[0], 0.3), (x[1], 0.3)], centre=(y + d, AXLE), axis="x", n=8, phase=pi / 8)
            lib.block(p, DARK, (-0.5, y + d - 0.05, 0.27), (0.5, y + d + 0.05, 0.45))
    for side in SIDES:
        x = sorted((side * 0.9, side * 1.22))
        lib.block(p, WOOD, (x[0], -3.5, 0.36), (x[1], 4.05, 0.42))
        for y in (-3.3, -1.8, -0.4, 1.4, 3.1):                               # brackets from the floor down to the step
            lib.block(p, DARK, (min(side * 0.92, side * 0.98), y - 0.03, 0.42), (max(side * 0.92, side * 0.98), y + 0.03, 0.74))


def dash(p):
    """The rounded front: a painted apron with a lamp, and a windscreen of three panes over it."""
    y = FRONT
    inner = [(x * 0.94, q + 0.07) for x, q in NOSE]
    for colour, low, high in ((BODY, 0.6, SILL - 0.08), (TRIM, SILL - 0.08, SILL)):
        lib.skin(p, colour, [[(*a, low), (*a, high), (*b, high), (*b, low)] for a, b in zip(NOSE, inner)])
    for x, q in inner:
        lib.rod(p, TRIM, (x, q - 0.03, SILL - 0.02), (x, q - 0.03, EAVE + 0.03), 0.045, n=4)
    for (x0, y0), (x1, y1) in zip(inner, inner[1:]):                         # glass seen from both sides, its edge let into the posts
        for turn, back in ((1, 0.04), (-1, 0.02)):
            inlay.face(p, PANE, [(x0, y0 - back, SILL), (x1, y1 - back, SILL), (x1, y1 - back, EAVE), (x0, y0 - back, EAVE)][::turn])
    lib.lathe(p, GOLD, [(y - 0.1, 0.17), (y + 0.01, 0.14)], centre=(0.0, 1.16), axis="y", n=8)
    lib.lathe(p, WARM, [(y - 0.13, 0.11), (y - 0.09, 0.13)], centre=(0.0, 1.16), axis="y", n=8)


def open_section(p):
    """Benches that face the street on both sides, the gripman's levers between them, and brass poles up to the roof."""
    for side in SIDES:
        def across(a, b, side=side):
            return sorted((side * a, side * b))
        x = across(0.38, 0.78)
        lib.block(p, WOOD, (x[0], -3.2, 1.16), (x[1], BULKHEAD, 1.22))
        x = across(0.34, 0.4)
        lib.block(p, WOOD, (x[0], -3.2, FLOOR), (x[1], BULKHEAD, 1.72))
        x = across(0.62, 0.68)
        lib.block(p, BODY, (x[0], -3.2, FLOOR), (x[1], BULKHEAD, 1.16))
        for y in (-3.15, -2.25, -1.35):
            lib.rod(p, GOLD, (side * 1.07, y, 0.41), (side * 1.07, y, EAVE + 0.03), 0.028, n=4)
    for x, lean in ((-0.12, 0.25), (0.14, -0.15)):
        lib.rod(p, DARK, (x, -2.2, FLOOR), (x, -2.2 + lean, 1.85), 0.03, n=4)


def cabin(p):
    """The closed half: painted panels below, a row of windows, doors in both end walls, and the platform behind with its rail and lamps."""
    long = TAIL - BULKHEAD
    block = Block(p, rect(HALF * 2, long, 0.0, (TAIL + BULKHEAD) / 2))
    front, right, back, left = block.sides
    for side in (right, left):
        side.wall(BODY, FLOOR, SILL)
        side.slab(GOLD, (0.0, side.wide), (1.36, 1.41), 0.012)
        side.grid(TRIM, (SILL, EAVE), bays(0.06, side.wide - 0.06, 5, 0.58), [(SILL + 0.1, EAVE - 0.16)], 0.05)
    for side in (front, back):
        side.grid(TRIM, (FLOOR, EAVE), [(0.14, 0.58), (0.68, 1.36), (1.46, 1.9)], [(SILL + 0.1, EAVE - 0.16)], 0.05)
        side.slab(WOOD, (0.64, 1.4), (FLOOR, SILL + 0.04), 0.02)
    lib.block(p, BODY, (-0.98, 3.985, FLOOR - 0.02), (0.98, 4.06, SILL))    # right across the back: people get on from the sides
    for side in SIDES:
        x = side * 0.95
        lib.rod(p, GOLD, (x, 4.02, FLOOR - 0.02), (x, 4.02, EAVE + 0.03), 0.028, n=4)
        lib.block(p, RED, (x - 0.07, 4.05, 1.2), (x + 0.07, 4.09, 1.34))


def roof(p):
    """A low arched roof over everything, and along its middle the raised part with little windows; a bell in front."""
    section = [*ARCH, *[(-x, z) for x, z in ARCH[::-1]]]
    lib.skin(p, ROOF, [[(x, y, z) for x, z in section] for y in (-4.17, 4.21)])
    lib.block(p, BODY, (-0.46, -3.4, 2.84), (0.46, 3.5, 3.08))
    lib.block(p, ROOF, (-0.55, -3.5, 3.08), (0.55, 3.6, 3.15))
    for side in (Side(p, (0.46, -3.4), (0.46, 3.5)), Side(p, (-0.46, 3.5), (-0.46, -3.4))):
        side.slab(TRIM, (0.1, side.wide - 0.1), (2.9, 3.05), 0.012)
        for a, b in bays(0.2, side.wide - 0.2, 6, 0.8):
            collared(side, (a, b), (2.93, 3.02), 0.024, 0.012)
    lib.lathe(p, GOLD, [(2.86, 0.13), (2.9, 0.12), (3.0, 0.07), (3.03, 0.0)], centre=(0.0, -3.75), n=6)


@piece("CableCar")
def cable_car():
    """A street cable car: open benches in front, a closed cabin behind, running boards, brass poles, a raised roof and a bell."""
    p = lib.Prop("GV_CableCar_01")
    running_gear(p)
    dash(p)
    open_section(p)
    cabin(p)
    roof(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
