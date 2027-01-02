"""A building site and road works for the view from a window, far pieces: a rising frame, scaffolding, a fence with its gate, offices, an excavator, a dump truck,
building materials, a skip, toilets, a dug-up street.

Run:  blender --python art/scripts/building_site.py
Sizes and parts are in docs/assets/briefs/building-site.md. Front -Y, origin in the middle on the ground, one mesh each, nothing moves, nobody on them.
The tower crane that goes with them is GB_TowerCrane_01 (city_sky.py).
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from city_far import wheels
from park_kit import BLUE, GREY, RED, SIDES, WHITE, WOOD, YELLOW, box, pair

PIECES, piece = lib.registry()
DARK, BLACK, STEEL, CONCRETE, ORANGE, EARTH, SAND, BRICK, RUST, CASE = ("metal_dark", "black", "metal_galv", "concrete", "food_orange", "dirt", "tan", "brick", "rust", "office_dark")
PANE = "curtain_dark"


def heap(p, colour, at, r, high, n=7):
    """A pile of earth, sand or rubble."""
    x, y = at
    lib.skin(p, colour, [[(x + q * r * (1.12 if k % 2 else 0.9) * cos(2 * pi * k / n), y + q * r * (0.92 if k % 2 else 1.08) * sin(2 * pi * k / n), z) for k in range(n)]
                         for q, z in ((1.0, 0.0), (0.72, high * 0.55), (0.12, high))])


# ===== The building =================================================================================================

def columns(p, top, thick):
    """The twelve columns up to the newest floor, whose top side is at `top` + `thick`, and the bars for the columns of the next one."""
    for x in (-9.4, -3.1, 3.1, 9.4):
        for y in (-6.9, 0.0, 6.9):
            box(p, CONCRETE, (x - 0.25, x + 0.25), (y - 0.25, y + 0.25), (thick - 0.01, top + 0.01))
            for d in SIDES:
                lib.rod(p, RUST, (x + d * 0.15, y, top + thick - 0.01), (x + d * 0.15, y, top + 1.4), 0.03, n=3)


HOIST = -3.45                # where the hoist stands along the right side: between two columns


def edge_rails(p, half, deep, z, colour):
    """Two rails round the edge of a floor at `z`, on eight posts, open where the hoist stops on the right."""
    for high in (0.55, 1.05):
        for s in SIDES:
            lib.rod(p, colour, (-half - 0.03, s * deep, z + high), (half + 0.03, s * deep, z + high), 0.04, n=4)
            lib.rod(p, colour, (half, s * deep, z + high), (half, HOIST + s * 0.9, z + high), 0.035, n=4)
        lib.rod(p, colour, (-half, -deep, z + high), (-half, deep, z + high), 0.035, n=4)
    for x, y in [(x, s * deep) for x in (-half, 0.0, half) for s in SIDES] + [(half, HOIST + s * 0.93) for s in SIDES]:
        lib.rod(p, DARK, (x, y, z - 0.01), (x, y, z + 1.1), 0.035, n=3)


@piece("SiteFrame")
def site_frame():
    """A concrete building five floors up, without walls: floors on columns, a shaft for stairs and lifts that is a floor ahead, rails round every open edge but where the hoist stops, steel bars out of the top, props under the newest floor, and a hoist up the right side."""
    p = lib.Prop("GB_SiteFrameFar_01")
    half, deep, floor, thick = 10.0, 7.5, 3.6, 0.3
    for k in range(6):
        box(p, CONCRETE, (-half, half), (-deep, deep), (floor * k, floor * k + thick))
    columns(p, 5 * floor, thick)
    box(p, GREY, (-2.6, 2.6), (1.2, 5.6), (thick - 0.01, 6 * floor + 0.6))
    for k in range(6):
        box(p, BLACK, (-0.6, 0.6), (1.13, 1.25), (floor * k + thick - 0.005, floor * k + thick + 2.2))
    for k in range(1, 6):
        edge_rails(p, half - 0.1, deep - 0.1, floor * k + thick, ORANGE if k > 3 else YELLOW)
    for k in range(5):
        for y in (-5.0, -2.2):
            x = -7.6 + 3.8 * k
            lib.rod(p, RED, (x, y, 4 * floor + thick - 0.01), (x, y, 5 * floor + 0.01), 0.05, n=3)
    for y in (HOIST - 0.5, HOIST + 0.5):                                                      # the hoist: two rails, ties to the floors, a cage
        lib.rod(p, YELLOW, (half + 0.9, y, 0.0), (half + 0.9, y, 6 * floor), 0.07, n=4)
    for k in range(1, 6):
        box(p, YELLOW, (half - 0.02, half + 0.95), (HOIST - 0.55, HOIST + 0.55), (floor * k + 0.1, floor * k + 0.2))
    box(p, YELLOW, (half + 0.95, half + 2.3), (HOIST - 0.9, HOIST + 0.9), (floor * 2 + 0.3, floor * 2 + 2.7))
    box(p, DARK, (half + 0.93, half + 2.32), (HOIST - 0.7, HOIST + 0.7), (floor * 2 + 1.2, floor * 2 + 2.4))
    heap(p, SAND, (-6.0, -3.5), 1.3, 0.9 + thick)
    return p


def ladder_at(k):
    """Where the ladder of floor `k` stands: by turns left and right, so that the next one starts beside the hatch of the last."""
    return -3.6 if k % 2 else -2.9


def ladder_and_crosses(p, half, deep, z, lift, k):
    """Between floor `k` and the next: a cross tube at each end, the other way on every other floor, and a ladder that ends 0.9 m above its hatch."""
    a, b = (-deep, deep) if k % 2 else (deep, -deep)
    for s in SIDES:
        lib.rod(p, STEEL, (s * half, a, z + 0.05), (s * half, b, z + lift), 0.025, n=3)
    x = ladder_at(k)
    for d in (-0.2, 0.2):
        lib.rod(p, YELLOW, (x + d, -0.4, z + 0.05), (x + d, 0.1, z + lift + 0.9), 0.025, n=3)
    lib.rod(p, YELLOW, (x - 0.32, -0.053, z + lift + 0.03), (x + 0.32, -0.053, z + lift + 0.03), 0.025, n=3)        # it leans on the edges of the hatch
    for i in range(6):
        t = 0.1 + 0.15 * i
        lib.rod(p, YELLOW, (x - 0.2, -0.4 + 0.5 * t, z + 0.05 + (lift + 0.85) * t), (x + 0.2, -0.4 + 0.5 * t, z + 0.05 + (lift + 0.85) * t), 0.02, n=3)


@piece("Scaffold")
def scaffold():
    """Scaffolding for the front of a building, 14.4 m long and five lifts high: uprights on feet, planks with rails at every lift, crosses at both ends, ladders through hatches, and green netting over the upper half. The building is behind it."""
    p = lib.Prop("GB_ScaffoldFar_01")
    half, deep, lift, n, lifts = 7.2, 0.6, 2.0, 6, 5
    for k in range(n + 1):
        x = -half + 2 * half * k / n
        for y in (-deep, deep):
            lib.rod(p, STEEL, (x, y, 0.0), (x, y, lift * lifts + 1.1), 0.035, n=3)
            box(p, WOOD, (x - 0.15, x + 0.15), (y - 0.15, y + 0.15), (0.0, 0.05))
    for k in range(1, lifts + 1):
        z = lift * k
        hatch = ladder_at(k - 1)
        for xs, ys in (((-half, hatch - 0.28), (-deep + 0.02, deep - 0.02)), ((hatch + 0.28, half), (-deep + 0.02, deep - 0.02)),
                       ((hatch - 0.29, hatch + 0.29), (-deep + 0.02, -0.25)), ((hatch - 0.29, hatch + 0.29), (0.16, deep - 0.02))):
            box(p, WOOD, xs, ys, (z, z + 0.06))
        for y in (-deep, deep):
            lib.rod(p, STEEL, (-half - 0.1, y, z - 0.03), (half + 0.1, y, z - 0.03), 0.03, n=3)
        for high in (0.5, 1.0):
            lib.rod(p, STEEL, (-half - 0.1, -deep, z + high), (half + 0.1, -deep, z + high), 0.025, n=3)
    for k in range(lifts):
        ladder_and_crosses(p, half, deep, lift * k, lift, k)
    for k, (a, b) in enumerate(((-half, -2.5), (-2.5, 2.4), (2.4, half))):
        low = lift * (3 if k == 1 else 2) + 0.1
        box(p, "tractor_green", (a + 0.03, b - 0.03), (-deep - 0.07, -deep - 0.03), (low, lift * lifts + 1.05))
    return p


@piece("SiteFence")
def site_fence():
    """A painted board fence round a building site, 12 m long and 2.4 m high, with a gate of two wire leaves open to the inside, blocks that hold the posts, and a lamp on each gate post."""
    p = lib.Prop("GR_SiteFenceFar_01")
    high = 2.4
    for s in SIDES:
        box(p, BLUE, pair(s, 2.5, 6.0), (-0.03, 0.03), (0.06, high))
        box(p, WHITE, pair(s, 2.47, 6.03), (-0.05, 0.05), (high - 0.03, high + 0.06))
        for x in (2.5, 4.25, 5.9):
            box(p, WOOD, pair(s, x - 0.06, x + 0.06), (0.02, 0.16), (0.0, high))
            foot = max(x, 2.88)                                                # clear of the open leaf
            lib.rod(p, WOOD, (s * foot, 1.0, 0.25), (s * foot, 0.06, 1.7), 0.05, n=3)
            box(p, CONCRETE, pair(s, foot - 0.3, foot + 0.3), (0.75, 1.35), (0.0, 0.35))
        x = s * 2.44                                                           # an open leaf
        for y in (0.2, 2.55):
            lib.rod(p, STEEL, (x, y, 0.05), (x, y, 2.1), 0.035, n=4)
        for z in (0.12, 1.1, 2.07):
            lib.rod(p, STEEL, (x, 0.2, z), (x, 2.55, z), 0.03, n=3)
        for k in range(1, 8):
            y = 0.2 + 2.35 * k / 8
            lib.rod(p, STEEL, (x, y, 0.1), (x, y, 2.08), 0.012, n=3)
        box(p, STEEL, pair(s, 2.4, 2.5), (0.1, 0.24), (0.3, 0.4))
        box(p, STEEL, pair(s, 2.4, 2.5), (0.1, 0.24), (1.8, 1.9))
        box(p, "glow_amber", pair(s, 2.42, 2.58), (-0.08, 0.08), (high + 0.05, high + 0.24))
    return p


def cabin(p, half, deep, z, tall, colour, door, windows):
    """One office from `z` up: walls, corner posts, and in the front its door and windows with their sills."""
    box(p, colour, (-half, half), (-deep, deep), (z, z + tall - 0.02))
    for x in (-half, half):
        for y in (-deep, deep):
            box(p, CASE, (x - 0.09, x + 0.09), (y - 0.09, y + 0.09), (z - 0.02, z + tall))
    box(p, CASE, (door - 0.45, door + 0.45), (-deep - 0.04, -deep + 0.02), (z + 0.08, z + 2.15))
    for x in windows:
        box(p, PANE, (x - 0.6, x + 0.6), (-deep - 0.03, -deep + 0.02), (z + 1.0, z + 2.0))
        box(p, GREY, (x - 0.68, x + 0.68), (-deep - 0.07, -deep + 0.02), (z + 0.9, z + 1.0))


@piece("SiteOffices")
def site_offices():
    """Two site offices the size of a 20 ft container, one on the other, with doors and windows to the front and an outside stair to the upper one."""
    p = lib.Prop("GR_SiteOfficesFar_01")
    half, deep, tall = 3.03, 1.22, 2.59
    cabin(p, half, deep, 0.15, tall, WHITE, 2.0, (-2.0, 0.1))
    cabin(p, half, deep, 0.15 + tall, tall, BLUE, -2.2, (-0.5, 1.6))
    for x in (-2.6, 2.6):
        box(p, WOOD, (x - 0.15, x + 0.15), (-deep + 0.05, deep - 0.05), (0.0, 0.16))
    deck = 0.15 + tall + 0.05
    box(p, STEEL, (-2.9, -1.5), (-deep - 1.1, -deep), (deck - 0.07, deck))      # the landing before the upper door, and the stair down to the right
    for x in (-2.85, -1.55):
        lib.rod(p, STEEL, (x, -deep - 1.05, 0.0), (x, -deep - 1.05, deck + 1.0), 0.04, n=4)
    n = 12
    for k in range(n):
        x, z = -1.5 + 0.25 * k, deck - deck * (k + 1) / (n + 1)
        box(p, STEEL, (x, x + 0.27), (-deep - 1.08, -deep - 0.25), (z - 0.05, z))
    low = (-1.5 + 0.25 * n, 0.0)
    for y in (-deep - 1.1, -deep - 0.25):
        lib.skin(p, GREY, [[(x, y + d, z) for x, z in ((-1.52, deck - 0.3), (low[0] - 0.1, 0.0), (low[0] + 0.2, 0.0), (-1.52, deck - 0.02))] for d in (-0.02, 0.03)])
    lib.sweep(p, YELLOW, [(-2.85, -deep - 0.05, deck + 1.0), (-2.85, -deep - 1.08, deck + 1.0), (-1.5, -deep - 1.08, deck + 1.0), (low[0], -deep - 1.08, 1.0)], 0.03, n=3)
    lib.rod(p, YELLOW, (low[0], -deep - 1.08, 0.0), (low[0], -deep - 1.08, 1.02), 0.03, n=3)
    lib.rod(p, YELLOW, (-2.85, -deep - 0.05, deck - 0.02), (-2.85, -deep - 0.05, deck + 1.02), 0.03, n=3)
    return p


# ===== Machines =====================================================================================================

def arm(p):
    """The excavator's arm in the middle: boom, dipper and bucket as thick plates, and the four bright rams that move them."""
    plates = ((YELLOW, 0.2, ((-0.55, 1.2), (-0.95, 1.55), (-2.9, 4.3), (-3.5, 4.5), (-5.85, 3.65), (-5.8, 3.3), (-3.5, 3.75), (-1.6, 1.35))),
              (YELLOW, 0.15, ((-6.2, 4.3), (-5.7, 4.2), (-4.55, 1.2), (-4.85, 1.0), (-5.95, 3.1))),
              (CASE, 0.55, ((-4.45, 1.25), (-4.95, 1.05), (-5.3, 0.4), (-5.0, 0.0), (-4.4, 0.03), (-4.05, 0.5))))
    for colour, half, outline in plates:
        lib.skin(p, colour, [[(x, y, z) for y, z in outline] for x in (-half, half)])
    lib.skin(p, BLACK, [[(x, y, z) for y, z in ((-4.416, 1.123), (-4.116, 0.561), (-4.072, 0.584), (-4.372, 1.147))] for x in (-0.48, 0.48)])      # the mouth of the bucket
    for x in (-0.4, -0.13, 0.13, 0.4):
        box(p, STEEL, (x - 0.05, x + 0.05), (-4.12, -3.88), (0.42, 0.5))
    for s in SIDES:
        lib.rod(p, STEEL, (s * 0.27, -0.95, 1.2), (s * 0.27, -2.6, 3.3), 0.07, n=5)
        lib.rod(p, DARK, (s * 0.15, -2.55, 3.25), (s * 0.3, -2.65, 3.35), 0.07, n=4)
    lib.rod(p, STEEL, (0.0, -3.3, 4.4), (0.0, -6.1, 4.25), 0.07, n=5)
    lib.rod(p, STEEL, (0.0, -6.0, 3.6), (0.0, -4.9, 0.95), 0.06, n=5)


@piece("Excavator")
def excavator():
    """A 20-ton excavator on tracks: the cab on its left, the engine with a counterweight at the back, and the arm folded with its bucket on the ground in front."""
    p = lib.Prop("GV_ExcavatorFar_01")
    for s in SIDES:
        track = [(-1.6, 0.0), (1.6, 0.0), (2.1, 0.45), (1.75, 0.86), (-1.75, 0.86), (-2.1, 0.45)]
        lib.skin(p, BLACK, [[(s * x, y, z) for y, z in track] for x in (0.89, 1.49)])
        for y in (-1.6, -0.55, 0.55, 1.6):
            lib.lathe(p, CASE, sorted([(s * 1.45, 0.3), (s * 1.53, 0.24)]), centre=(y, 0.43), axis="x", n=6)
    box(p, CASE, (-0.95, 0.95), (-0.9, 0.9), (0.4, 0.85))
    lib.lathe(p, DARK, [(0.8, 0.7), (1.02, 0.7)], n=8)
    box(p, YELLOW, (-1.35, 1.35), (-1.0, 2.1), (1.0, 1.3))
    lib.skin(p, YELLOW, [[(x, y, z) for y, z in ((0.55, 1.28), (2.15, 1.28), (2.15, 2.1), (0.55, 2.25))] for x in (-1.35, 1.35)])
    lib.skin(p, CASE, [[(x, y, z) for x, y in ((-1.3, 2.1), (1.3, 2.1), (0.9, 2.75), (-0.9, 2.75))] for z in (1.05, 2.0)])
    left, right = (0.45, 1.35), (-1.35, -0.5)                                  # the driver looks to the front, so the left is +X
    for lo, hi, colour, d in ((1.28, 1.75, YELLOW, 0.0), (1.74, 2.78, PANE, 0.02), (2.77, 2.95, YELLOW, 0.0)):       # the cab: body, glass, roof
        box(p, colour, (left[0] + d, left[1] - d), (-1.05 + d, 0.5 - d), (lo, hi))
    for x in (left[0] + 0.03, left[1] - 0.03):
        for y in (-1.02, -0.2, 0.47):
            box(p, YELLOW, (x - 0.05, x + 0.05), (y - 0.05, y + 0.05), (1.7, 2.8))
    box(p, YELLOW, right, (-0.9, 0.58), (1.28, 1.85))
    arm(p)
    lib.rod(p, DARK, (-0.9, 1.3, 2.1), (-0.9, 1.3, 2.75), 0.08, n=5)
    return p


@piece("DumpTruck")
def dump_truck():
    """A truck with a tipping bed, loaded with earth: cab with a screen, side windows and lamps, a steel bed with ribs and a shield over the cab, three axles."""
    p = lib.Prop("GV_DumpTruckFar_01")
    wheels(p, (-2.75, 1.75, 3.1), 0.52, 1.24, 0.34)
    box(p, DARK, (-0.55, 0.55), (-3.7, 3.9), (0.55, 0.95))
    for y in (-2.75, 1.75, 3.1):
        lib.rod(p, DARK, (-0.95, y, 0.52), (0.95, y, 0.52), 0.09, n=5)
    lib.skin(p, WHITE, [[(x, y, z) for y, z in ((-3.95, 0.5), (-1.95, 0.5), (-1.95, 2.75), (-3.5, 2.75), (-3.9, 1.7))] for x in (-1.2, 1.2)])
    for s in SIDES:
        box(p, PANE, pair(s, 1.18, 1.23), (-3.35, -2.35), (1.75, 2.5))
        box(p, "glow_white", pair(s, 0.75, 1.1), (-3.99, -3.93), (0.75, 1.0))
        box(p, "glow_red", pair(s, 0.8, 1.1), (4.08, 4.18), (1.0, 1.1))
        box(p, BLACK, pair(s, 1.19, 1.45), (-3.62, -3.52), (1.7, 2.3))
    lib.skin(p, PANE, [[(x, y, z) for y, z in ((-3.905, 1.79), (-3.585, 2.63), (-3.53, 2.61), (-3.85, 1.77))] for x in (-1.05, 1.05)])
    box(p, CASE, (-0.8, 0.8), (-3.97, -3.9), (1.1, 1.6))
    box(p, CASE, (-1.25, 1.25), (-4.05, -3.85), (0.4, 0.68))
    rim = [(-1.25, -1.75), (1.25, -1.75), (1.25, 4.1), (-1.25, 4.1)]
    lib.frame(p, ORANGE, rim, lib.inset(rim, 0.07), 1.1, 2.3)
    box(p, ORANGE, (-1.25, 1.25), (-1.75, 4.1), (0.98, 1.12))
    box(p, DARK, (-0.5, 0.5), (3.7, 4.05), (0.55, 0.96))
    box(p, CASE, (-1.12, 1.12), (4.04, 4.16), (0.88, 0.99))
    box(p, ORANGE, (-1.2, 1.2), (-2.9, -1.69), (2.84, 2.92))
    for s in SIDES:
        box(p, ORANGE, pair(s, 1.0, 1.2), (-1.78, -1.7), (2.2, 2.9))
        for k in range(5):
            y = -1.45 + 1.28 * k
            box(p, ORANGE, pair(s, 1.22, 1.3), (y - 0.06, y + 0.06), (1.05, 2.28))
    lib.skin(p, EARTH, [[(x * q, 1.17 + y * q, z) for x, y in ((-1.2, -2.87), (1.2, -2.87), (1.2, 2.87), (-1.2, 2.87))] for q, z in ((1.0, 1.9), (1.0, 2.15), (0.45, 2.65))])
    return p


# ===== Small things ==================================================================================================

@piece("Materials")
def materials():
    """What a site keeps by its gate: a pallet of bricks, one of cement bags, a bundle of pipes, a stack of boards, a heap of sand with a shovel in it, and steel bars."""
    p = lib.Prop("GR_MaterialsFar_01")
    for x, colour in ((-3.0, BRICK), (-1.5, GREY)):
        box(p, WOOD, (x - 0.6, x + 0.6), (0.3, 1.3), (0.0, 0.14))
        for k in range(3):
            d = 0.03 * (k % 2)
            box(p, colour, (x - 0.54 + d, x + 0.54 - d), (0.36 + d, 1.24 - d), (0.13 + 0.3 * k, 0.44 + 0.3 * k))
    for row, count in enumerate((4, 3, 2)):
        for k in range(count):
            x = 0.95 + 0.42 * (k - (count - 1) / 2)
            lib.frame(p, CASE, lib.circle(6, 0.21, x, 0.182 + 0.36 * row), lib.circle(6, 0.16, x, 0.182 + 0.36 * row), -0.6, 1.6, plane="y")
    for x in (2.5, 3.5):
        box(p, WOOD, (x - 0.06, x + 0.06), (-0.5, 1.3), (0.0, 0.12))
    for k in range(4):
        box(p, ("crust", "wood_light")[k % 2], (2.2 + 0.03 * (k % 2), 3.8 - 0.02 * (k % 2)), (-0.4 + 0.04 * k, 1.2 - 0.04 * k), (0.11 + 0.1 * k, 0.22 + 0.1 * k))
    heap(p, SAND, (-2.4, -1.0), 1.0, 0.85)
    lib.rod(p, WOOD, (-2.2, -1.25, 0.5), (-1.95, -1.6, 1.45), 0.03, n=4)
    lib.rod(p, DARK, (-1.95, -1.6, 1.45), (-1.9, -1.67, 1.5), 0.06, n=4)
    for k in range(5):
        x = 0.4 + 0.12 * k
        lib.rod(p, RUST, (x - 0.9, -1.1 - 0.06 * k, 0.04), (x + 2.7, -1.35 + 0.1 * k, 0.04), 0.045, n=3)
    return p


@piece("Skip")
def skip():
    """A builder's skip, 3.6 m long, with slanting ends, two lifting pins on each side, and rubble and two boards in it."""
    p = lib.Prop("GR_SkipFar_01")
    wide, high, thick = 0.85, 1.3, 0.05
    side = ((-1.1, 0.0), (1.1, 0.0), (1.8, high), (-1.8, high))
    inner = ((-1.04, thick), (1.04, thick), (1.64, high - 0.2), (-1.64, high - 0.2))
    for s in SIDES:
        lib.skin(p, YELLOW, [[(x, y, z) for x, z in side] for y in pair(s, wide - thick, wide)])
        for x in (-0.9, 0.9):
            lib.rod(p, DARK, (x, s * (wide - 0.01), 0.95), (x, s * (wide + 0.14), 0.95), 0.06, n=5)
        lib.skin(p, YELLOW, [[(x, y, z) for x, z in ((s * 1.1, 0.0), (s * 1.8, high), (s * 1.73, high), (s * 1.03, 0.0))] for y in (-wide + 0.01, wide - 0.01)])
    lib.skin(p, EARTH, [[(x, y, z) for x, z in inner] for y in (-wide + 0.03, wide - 0.03)])
    for x, y, r, colour in ((-0.9, 0.2, 0.55, GREY), (0.3, -0.15, 0.7, BRICK), (1.1, 0.3, 0.45, GREY)):
        lib.skin(p, colour, [[(x + r * q * cos(pi * k / 3 + x), y + 0.6 * r * q * sin(pi * k / 3 + x), high - 0.25 + z) for k in range(6)] for q, z in ((1.0, 0.0), (0.7, 0.22), (0.2, 0.42))])
    for a, b in (((-1.5, -0.4, 1.1), (0.6, 0.5, 1.85)), ((-0.2, 0.6, 1.1), (1.5, -0.55, 1.75))):
        lib.rod(p, WOOD, a, b, 0.07, n=4)
    return p


@piece("SiteToilets")
def site_toilets():
    """Two plastic toilet cabins side by side, each with a door, a white roof and a vent pipe."""
    p = lib.Prop("GR_SiteToiletsFar_01")
    for s in SIDES:
        x = s * 0.65
        box(p, DARK, (x - 0.56, x + 0.56), (-0.58, 0.58), (0.0, 0.16))
        box(p, BLUE, (x - 0.55, x + 0.55), (-0.57, 0.57), (0.15, 2.1))
        box(p, WHITE, (x - 0.4, x + 0.4), (-0.61, -0.55), (0.2, 2.0))
        box(p, GREY, (x + 0.24, x + 0.34), (-0.64, -0.6), (1.0, 1.2))
        lib.skin(p, WHITE, [[(x + q * i, 0.6 * j * q / 0.58, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((0.58, 2.08), (0.58, 2.16), (0.35, 2.34))])
        lib.rod(p, GREY, (x + 0.42, 0.45, 2.1), (x + 0.42, 0.45, 2.6), 0.05, n=4)
    return p


def striped(p, across, y):
    """A long board on edge in red and white."""
    n, (x0, x1) = 12, across
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        box(p, WHITE if k % 2 else RED, (a, b), (y - 0.06, y + 0.06), (0.7, 0.98))


@piece("RoadDig")
def road_dig():
    """A dug-up strip of street, 8.8 m long, to lay on the road: planks round a pit with a blue pipe in it, a heap of earth, barriers with red and white boards and lamps, and a small compressor."""
    p = lib.Prop("GR_RoadDigFar_01")
    half, deep = 4.5, 1.8
    ground = inlay.plane((0, 0, 0.06), (1, 0, 0), (0, 1, 0))
    pit = inlay.rect(-3.2, -0.55, 1.6, 0.75)
    inlay.slab(p, SAND, inlay.rect(-half + 0.1, -deep + 0.1, half - 0.1, deep - 0.1), ground, 0.06, [(EARTH, inlay.rect(-3.45, -0.8, 1.85, 1.0)), ("hair_black", pit)])
    lib.rod(p, BLUE, (-3.2, 0.1, 0.12), (1.6, 0.1, 0.12), 0.12, n=6)
    for y in (-0.68, 0.88):
        box(p, WOOD, (-3.3, 1.7), (y - 0.1, y + 0.1), (0.05, 0.14))
    heap(p, EARTH, (3.0, 0.5), 0.95, 0.9)
    box(p, ORANGE, (2.4, 3.9), (-1.3, -0.6), (0.3, 1.05))                       # the compressor on its two wheels
    for y in (-1.34, -0.56):
        lib.lathe(p, BLACK, [(y - 0.05, 0.26), (y + 0.05, 0.26)], centre=(3.1, 0.3), axis="y", n=8)
    lib.rod(p, DARK, (2.45, -0.95, 0.4), (1.9, -0.95, 0.1), 0.04, n=4)
    for y in (-deep + 0.02, deep - 0.02):
        for x in (-4.1, -1.4, 1.4, 4.1):
            box(p, BLACK, (x - 0.12, x + 0.12), (y - 0.25, y + 0.25), (0.0, 0.1))
            box(p, WHITE, (x - 0.04, x + 0.04), (y - 0.04, y + 0.04), (0.08, 1.05))
        striped(p, (-4.3, 4.3), y)
        for x in (-4.1, 4.1):
            box(p, "glow_amber", (x - 0.09, x + 0.09), (y - 0.07, y + 0.07), (1.04, 1.25))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
