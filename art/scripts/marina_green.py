"""Two buildings for the north shore of San Francisco, as shells: an open round hall on a lagoon with curved rows of columns, and a food store of the 1950s under one arched roof.

Run:  blender --python art/scripts/marina_green.py
What each is like, its size and its parts are in docs/assets/briefs/neighbours-more.md; how a wall is made is in facade_kit.py and landmark_kit.py. Both have
details of their own, no statues, and nothing is written on them.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facade_kit as kit
import fresh_lib as lib
from facade_kit import CREAM, DARK, GREY, STEEL, STONE, WHITE, Block, rect
from landmark_kit import back_door, circle, doorway
from neighbours_usa import sign_panel

PIECES, piece = lib.registry()
OCHRE, COPPER, ROCK, SIDES = "wallpaper", "roof_green", "rock", (-1, 1)


# ===== The hall on the lagoon =======================================================================================

def arched_wall(p, side, high, half, spring, thick):
    """A wall with one round arch through it, as thick as `thick`."""
    mid, n = side.wide / 2, 8
    head = [(mid - half * cos(pi * k / n), spring + half * sin(pi * k / n)) for k in range(n + 1)]
    outline = [(0.0, 0.0), (mid - half, 0.0), *head, (mid + half, 0.0), (side.wide, 0.0), (side.wide, high), (0.0, high)]
    lib.skin(p, OCHRE, [[side.at(u, v, out) for u, v in outline] for out in (0.0, -thick)])


def column(p, at, low, high, r, turn, foot=True):
    """A plain column with a square head, and with a square foot where one comes close to it. `turn` is the way it faces, in radians."""
    lib.lathe(p, CREAM, [(low - 0.01, r), (high - 0.9, r * 0.86)], centre=at, n=6 if foot else 5)
    for z0, z1, w in ((low, low + 0.52, 1.25), (high - 0.95, high, 1.3))[0 if foot else 1:]:
        lib.lathe(p, CREAM, [(z0, r * w * 2 ** 0.5), (z1, r * w * 2 ** 0.5)], centre=at, n=4, phase=turn + pi / 4)


def colonnade(p, s):
    """A double row of columns that leaves the hall at its side and comes forward in a bend to the lagoon, under one beam, with tall plain boxes on it."""
    count, low, high = 9, 1.0, 14.5

    def place(k, off):
        """Station k on the curve, `off` m out from its inner row."""
        t, r = radians(9.0 * k), 52.0 + off
        return s * (24.5 + r * sin(t)), r * cos(t) - 58.0
    for k in range(count):
        for off in (0.0, 6.0):
            column(p, place(k, off), low, high, 0.95, s * radians(-9.0 * k), foot=False)
    for z0, z1, wide, past, colour in ((0.0, low + 0.02, 2.4, 0.3, STONE), (high - 0.02, high + 2.2, 1.7, 0.16, OCHRE), (high + 2.1, high + 2.9, 2.3, 0.24, CREAM)):
        edges = [[place(k - past * (k == 0) + past * (k == count - 1), off) for k in range(count)] for off in (-wide, 6.0 + wide)]
        for k in range(count - 1):
            plan = [edges[0][k], edges[0][k + 1], edges[1][k + 1], edges[1][k]]
            lib.skin(p, colour, [[(x, y, z) for x, y in plan] for z in (z0, z1)])
    for k in (1, 3, 5, 7):
        for colour, out, z0, z1 in ((OCHRE, 0.0, 2.85, 5.8), (CREAM, 0.3, 5.78, 6.3)):
            more = 0.235 + out / 8.6                                                              # stations: one is about 8.6 m along the middle of the row
            plan = [place(k - more, 1.0 - out), place(k + more, 1.0 - out), place(k + more, 5.0 + out), place(k - more, 5.0 + out)]
            lib.skin(p, colour, [[(x, y, high + z) for x, y in plan] for z in (z0, z1)])


@piece("LagoonHall")
def lagoon_hall():
    """An open eight-sided hall of 1915 on a lagoon: eight arches between piers with pairs of columns, a tall attic, a green copper dome with a small lantern, and a curved double row of columns to each side."""
    p = lib.Prop("GB_LagoonHall_01")
    r = 19.5
    for n in range(6):                                                                            # six steps all around
        lib.skin(p, STONE, [[(x, y, z) for x, y in circle(r + 4.5 - 0.4 * n, 8)] for z in (max(0.0, n / 6 - 0.02), (n + 1) / 6)])
    hall = Block(p, circle(r, 8))
    for side in hall.sides:
        arched_wall(p, side, 22.0, 5.0, 13.5, 3.0)
    for k in range(8):
        a = pi / 8 + pi * k / 4
        for turn in (-0.085, 0.085):
            column(p, ((r + 0.9) * cos(a + turn), (r + 0.9) * sin(a + turn)), 1.0, 21.6, 1.0, a)
    for colour, z0, z1, out in ((OCHRE, 21.5, 23.0, 3.3), (CREAM, 22.9, 24.0, 4.3), (OCHRE, 23.98, 31.0, 0.6), (CREAM, 30.98, 32.2, 1.8)):    # beam, cornice, attic, cornice
        lib.skin(p, colour, [[(x, y, z) for x, y in circle(r + out, 8)] for z in (z0, z1)])
    for side in Block(p, circle(r + 0.6, 8)).sides:                                               # a raised field on each side of the attic
        side.slab(CREAM, (2.2, side.wide - 2.2), (25.4, 29.6), 0.25)
    lib.lathe(p, OCHRE, [(32.1, 17.6), (34.4, 17.6)], n=16, phase=pi / 16)
    lib.lathe(p, COPPER, [(34.38, 17.2), (38.6, 15.3), (42.2, 11.6), (44.6, 6.6), (45.4, 2.6)], n=16, phase=pi / 16)
    lib.lathe(p, CREAM, [(45.3, 2.2), (47.4, 2.2)], n=8, phase=pi / 8)
    lib.lathe(p, COPPER, [(47.38, 2.7), (47.7, 2.7), (49.0, 0.1)], n=8, phase=pi / 8)
    for s in SIDES:
        colonnade(p, s)
    return p


# ===== The food store ===============================================================================================

def vault(x):
    """How high the underside of the store's roof is, x m from the middle."""
    return 4.4 + 3.9 * (1 - (x / 28.0) ** 2)


def shop_front(front, xs):
    """The glass under the arch, and the two doors with their hoods."""
    doors = {4, 8}
    for k in range(13):                                                                           # the glass: as high as the lower corner of each field
        a, b = xs[k] + 2.0, xs[k + 1] + 2.0
        top = min(vault(a), vault(b)) - 0.35
        across = (27.0 + a + 0.14, 27.0 + b - 0.14)
        if k not in doors:
            front.pane(across, (0.35, 3.0), kit.GAP)
        if top > 3.9:
            front.pane(across, (3.3, top), kit.GAP)
    for k in doors:
        u = 27.0 + xs[k] + 4.0
        front.box(WHITE, (u - 2.1, u + 2.1), (2.75, 3.1), 1.6)
        doorway(front, u, 3.4, 2.7, DARK, 2, 0.15, gap=kit.GAP)


def cooling_units(p):
    """Three cooling units on legs over the arch."""
    for x in (-8.0, 0.0, 8.0):
        lib.block(p, GREY, (x - 1.5, 9.0, vault(x) + 1.0), (x + 1.5, 13.0, vault(x) + 2.3))
        for dx in (-1.3, 1.3):
            for y in (9.3, 12.7):
                lib.block(p, DARK, (x + dx - 0.1, y - 0.1, vault(x + dx) + 0.3), (x + dx + 0.1, y + 0.1, vault(x) + 1.02))


@piece("ArchedStore")
def arched_store():
    """A food store of the 1950s: one wide roof in a low arch over a front all of glass, a stone wall standing forward at each end, hoods over the doors, and a stone pylon with a blank sign."""
    p = lib.Prop("GB_ArchedStore_01")
    body = Block(p, rect(54.0, 34.0, 0.0, 1.0))
    front, right, back, left = body.sides
    xs = [-28.0 + 4.0 * k for k in range(15)]
    for side, colour in ((front, STEEL), (back, CREAM)):
        sign = 1 if side is front else -1
        ends = [-27.0, *xs[1:-1], 27.0]
        side.face(colour, [(0.0, 0.0, 0.0), (54.0, 0.0, 0.0), *[(27.0 + x, vault(sign * x) + 0.1, 0.0) for x in ends[::-1]]])
    for side in (right, left):
        side.wall(CREAM, 0.0, vault(27.0) + 0.1)
    roof = [(x, vault(x)) for x in xs]
    lib.skin(p, WHITE, [[(x, y, z) for x, z in (*roof, *[(x, z + 0.55) for x, z in roof[::-1]])] for y in (-20.0, 19.0)])
    shop_front(front, xs)
    for s, side in ((1, right), (-1, left)):                                                      # a stone wall stands forward at each end
        xs2 = sorted((s * 26.6, s * 27.4))
        lib.block(p, ROCK, (xs2[0], -19.0, 0.0), (xs2[1], -15.9, vault(27.4) + 0.05))
        side.slab(ROCK, (0.3, 33.7), (0.0, 1.2), 0.12)
    for x in (-15.0, 8.0):                                                                        # gates for deliveries
        lib.block(p, STEEL, (x - 1.9, 17.9, 1.0), (x + 1.9, 18.12, 4.4))
        lib.block(p, GREY, (x - 2.6, 17.9, 0.0), (x + 2.6, 20.0, 1.0))
    back_door(back, 47.0)
    cooling_units(p)
    lib.block(p, ROCK, (20.2, -22.9, 0.0), (21.4, -21.9, 11.0))                                 # the pylon
    pylon = Block(p, rect(6.0, 0.7, 20.8, -22.4))
    lib.block(p, WHITE, (17.8, -22.75, 7.0), (23.8, -22.05, 10.2))
    for side in (pylon.sides[0], pylon.sides[2]):
        sign_panel(side, WHITE, (0.1, 5.9), (7.1, 10.1), 0.35)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
