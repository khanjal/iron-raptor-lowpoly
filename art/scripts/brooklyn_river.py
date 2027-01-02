"""Two buildings for an old factory district by a river, under two large bridges: a brick coffee warehouse for a row, and a concrete loft with a clock tower, as shells.

Run:  blender --python art/scripts/brooklyn_river.py
What each is like, its size and its parts are in docs/assets/briefs/neighbours-more.md; how a wall is made is in facade_kit.py and landmark_kit.py. Each is a
kind of building with details of its own, and nothing is written on it.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facade_kit as kit
import fresh_lib as lib
from facade_kit import CONCRETE, DARK, GREY, STEEL, TAR, WHITE, WOOD, Block, bays, brackets, building, rect, storeys
from landmark_kit import dial, doorway, spire

PIECES, piece = lib.registry()
IRON, SEDUM, LEAF, PALE = "office_dark", "tractor_green", "leaf_dark", "stucco"


# ===== The brick warehouse ==========================================================================================

def arch(side, u, half, up, colour=DARK, n=6):
    """An opening with a round head: a dark face, and unless it is shut in iron a pane up to where the head begins."""
    low, spring = up
    head = [(u + half * cos(pi * k / n), spring + half * sin(pi * k / n), 0.05) for k in range(n + 1)]
    side.face(colour, [(u - half, low, 0.05), (u + half, low, 0.05), *head])
    if colour == DARK:
        side.pane((u - half + 0.1, u + half - 0.1), (low + 0.1, spring), 0.05 + kit.GAP)


def iron_shutters(side, u, half, up, shut):
    """Two leaves of iron, open flat against the wall or shut over the opening."""
    low, high = up
    if shut:
        for a, b in ((u - half + 0.04, u - 0.03), (u + 0.03, u + half - 0.04)):
            side.slab(IRON, (a, b), (low, high), 0.14, 0.05)
        return
    for a, b in ((u - 2 * half - 0.02, u - half - 0.04), (u + half + 0.04, u + 2 * half + 0.02)):
        side.slab(IRON, (a, b), (low, high), 0.1, 0.0)


def warehouse_front(side, wall, storey, count, turn):
    """One of the two long-windowed fronts: wide arches on the ground, arched windows with shutters above, iron stars that hold the floors, a brick cornice."""
    top = storey * count + 1.3
    side.wall(wall, 0.0, top)
    share = side.wide / 6
    for k in range(6):
        u = share * (k + 0.5)
        arch(side, u, 1.15, (0.0, 2.35))
        for j in range(1, count):
            low = storey * j + 0.9
            shut = (k * 2 + j * 3 + turn) % 7 == 0
            arch(side, u, 0.62, (low, low + 1.5), IRON if shut else DARK, 4)
            iron_shutters(side, u, 0.62, (low + 0.02, low + 1.5), shut)
            side.slab(PALE, (u - 0.8, u + 0.8), (low - 0.2, low), 0.12, edges="lrtb")
    for k in range(1, 6):
        for j in range(2, count):
            u, v = share * k, storey * j + 0.1
            side.face(DARK, [(u, v - 0.3, 0.06), (u + 0.3, v, 0.06), (u, v + 0.3, 0.06), (u - 0.3, v, 0.06)])
    side.slab(PALE, (0.0, side.wide), (storey - 0.05, storey + 0.2), 0.14)
    side.slab(wall, (0.0, side.wide), (top - 0.55, top + 0.05), 0.35, -0.4)
    brackets(side, wall, 20, top - 1.0, 0.46, 0.28, 0.4)


@piece("CoffeeWarehouse")
def coffee_warehouse():
    """A brick warehouse of the 1880s for coffee, one of a row that stand wall to wall: five floors of arched windows with iron shutters, a hoist over the middle, and a garden with a glass room on the roof."""
    p, body = building("GB_CoffeeWarehouse_01", rect(20.0, 30.0))
    wall, storey, count = "rust", 4.1, 5
    front, right, back, left = body.sides
    warehouse_front(front, wall, storey, count, 0)
    warehouse_front(back, wall, storey, count, 3)
    roof, top = storey * count, storey * count + 1.3
    for side in (right, left):                                                                   # the next one stands against it
        side.wall(wall, 0.0, top)
    body.parapet(wall, roof, 1.3, TAR, 0.4, cap=PALE)
    front.box(DARK, (9.8, 10.2), (top + 0.05, top + 0.4), 2.0, -1.2)                              # the beam and wheel of the hoist
    front.box(DARK, (9.7, 10.3), (top - 0.6, top + 0.06), 1.8, 1.3)
    lib.block(p, WOOD, (-2.2, -13.0, roof - 0.01), (2.2, 3.1, roof + 0.12))                       # a deck between beds of low plants
    for s in (-1, 1):
        for y0, y1 in ((-13.0, -5.6), (-4.4, 3.0)):
            xs = sorted((s * 2.9, s * 8.8))
            lib.block(p, GREY, (xs[0], y0, roof - 0.01), (xs[1], y1, roof + 0.4))
            lib.block(p, SEDUM, (xs[0] + 0.2, y0 + 0.2, roof + 0.38), (xs[1] - 0.2, y1 - 0.2, roof + 0.52))
            for k in range(4):
                x, y = s * (4.0 + 3.4 * (k % 2)), y0 + 1.3 + 1.6 * k
                lib.lathe(p, LEAF, [(roof + 0.5, 0.45), (roof + 0.95, 0.75), (roof + 1.5, 0.2)], centre=(x, y), n=6)
        for y in (-9.5, -1.0):
            xs = sorted((s * 1.3, s * 1.9))
            lib.block(p, PALE, (xs[0], y - 1.0, roof + 0.1), (xs[1], y + 1.0, roof + 0.55))
    room = Block(p, rect(12.0, 7.0, 0.0, 7.5))
    for side in room.sides:
        side.grid(DARK, (roof, roof + 3.2), bays(0.1, side.wide - 0.1, round(side.wide / 2.0), side.wide / round(side.wide / 2.0) - 0.25), [(roof + 0.3, roof + 2.8)], 0.1)
    room.ring(WHITE, [(0.0, roof + 3.2), (0.7, roof + 3.2), (0.7, roof + 3.5)])
    room.lid(WHITE, roof + 3.5, 0.7)
    kit.hut(p, wall, (-8.6, 11.0, roof), (-5.0, 14.4, roof + 2.9), DARK)
    kit.cooler(p, (5.8, 12.8), roof, (3.4, 2.4, 1.5))
    return p


# ===== The loft with the clock ======================================================================================

def loft_wall(side, wall, low, rows, n, street, gates=()):
    """A side of the loft: wide factory windows in three parts between flat piers, over a tall ground floor of shop windows, or to the yard small ones and, in the columns `gates`, steel gates."""
    edge = 1.0
    share = (side.wide - 2 * edge) / n
    cols = bays(edge, side.wide - edge, n, share - 1.3)
    top = rows[-1][1] + 0.9
    side.grid(wall, (low, top), cols, rows, 0.4)
    for a, b in cols:
        for k in (1, 2):
            u = a + (b - a) * k / 3
            side.quad(IRON, (u - 0.07, u + 0.07), (rows[0][0], rows[-1][1]), -0.4 + kit.GAP)
    door = n // 2 if street and n % 2 else None
    side.grid(wall, (0.0, low), [q for k, q in enumerate(cols) if k != door], [(0.5 if street else 1.6, low - 1.1)], 0.4, fill=lambda i, j: "" if i in gates else None)
    for k in gates:
        side.box(STEEL, cols[k], (0.0, low - 1.05), 0.04, -0.39)
    return None if door is None else sum(cols[door]) / 2


def clock_tower(p, wall, z):
    """The tower on the roof: a floor of windows, a clock on every side, a cornice, and a steep copper roof with a lantern."""
    tower = Block(p, rect(16.0, 16.0, 0.0, -15.0))
    for side in tower.sides:
        side.grid(wall, (z, z + 5.6), bays(1.6, 14.4, 4, 2.1), [(z + 1.6, z + 4.4)], 0.3)
        side.wall(wall, z + 5.6, z + 16.0)
        for a, b in ((0.0, 1.5), (14.5, 16.0)):
            side.slab(wall, (a, b), (z + 5.6, z + 15.2), 0.3)
        dial(side, 8.0, z + 10.3, 3.3)
    tower.ledge(PALE, z + 5.3, 0.5, 0.45)
    tower.cornice(PALE, z + 15.0, 1.2, 1.0)
    spire(p, "roof_green", (0.0, -15.0), [(z + 16.2, 8.4), (z + 16.6, 8.4), (z + 21.6, 2.0), (z + 21.7, 2.0)])
    lantern = Block(p, rect(3.0, 3.0, 0.0, -15.0))
    for side in lantern.sides:
        side.grid(PALE, (z + 21.7, z + 24.0), [(0.6, 2.4)], [(z + 22.0, z + 23.6)], 0.2)
    spire(p, "roof_green", (0.0, -15.0), [(z + 23.95, 1.9), (z + 24.2, 1.9), (z + 26.2, 0.06)])


@piece("ClockLoft")
def clock_loft():
    """A loft building of 1914 in pale concrete: twelve floors of wide factory windows round a court that is open at the back, and a square clock tower with a green roof over the front."""
    plan = [(-29.0, -30.0), (29.0, -30.0), (29.0, 30.0), (10.0, 30.0), (10.0, 2.0), (-10.0, 2.0), (-10.0, 30.0), (-29.0, 30.0)]
    p, body = building("GB_ClockLoft_01", plan)
    wall, low, storey = "linen", 6.0, 3.9
    rows = storeys(low, 11, storey, 0.9, 2.5)
    roof = low + storey * 11
    for side, n, gates in zip(body.sides, (9, 9, 3, 4, 3, 4, 3, 9), ((), (), (0, 2), (), (1,), (), (0, 2), ())):
        door = loft_wall(side, wall, low, rows, n, n == 9, gates)
        side.wall(wall, rows[-1][1] + 0.9, roof + 1.3)
        if door:
            doorway(side, door, 4.4, 4.9, DARK, 3, 0.3, gap=kit.GAP)
    body.ledge(PALE, low - 0.5, 0.5, 0.35)
    body.ledge(PALE, roof - storey - 0.1, 0.4, 0.3)
    body.cornice(PALE, roof + 0.1, 1.0, 0.8)
    body.parapet(wall, roof, 1.3, TAR, 0.4, cap=PALE)
    clock_tower(p, wall, roof)
    kit.tank(p, (-20.0, 8.0), roof, (2.1, 4.0), 3.0)
    kit.tank(p, (20.0, 8.0), roof, (2.1, 4.0), 3.0)
    for s in (-1, 1):
        kit.hut(p, wall, (s * 20.0 - 3.0, 17.0, roof), (s * 20.0 + 3.0, 23.0, roof + 3.4), DARK)
        for y in (-20.0, -12.0):
            kit.cooler(p, (s * 20.0, y), roof, (4.0, 5.5, 2.0))
    lib.block(p, CONCRETE, (-9.6, 2.4, 0.0), (9.6, 30.0, 0.05))                                   # the yard
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
