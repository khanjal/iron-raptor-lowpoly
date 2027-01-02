"""Palaces, a chapel and a department store along the river in Paris, each after the kind and size of a real one with details of its own, as shells for the
view from a window.

Run:  blender --python art/scripts/paris_river.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/paris-corners.md. No real name, statue or sign text.
"""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import GOLD, GREY, SLATE, Block, bays, rect
from landmark_kit import NEAR, arc_lid, arched, cap, circle, columns, dial, disc, dome, dome_ribs, doorway, dotted, mansard, ribs, spire, turret

PIECES, piece = lib.registry()
STONE, PALE, LEAD, IRON, WOOD = "linen", "paint_white", "siding_grey", "book_green", "dark_brown"
SIDES = (-1, 1)


def dormers(side, n, v, colour, run, clear=()):
    """n dormers in a row on a steep roof whose slope goes `run` back for each metre up, v[1] above the eaves at height v[0], except within 6 m of the
    places in `clear`, where a tower stands."""
    (eaves, up), size = v, (1.9, 2.6)
    for a, b in bays(2.0, side.wide - 2.0, n, 0.0):
        u = (a + b) / 2
        if not any(abs(u - place) < 6.0 for place in clear):
            kit.dormer(side, colour, u, eaves + up, size, up * run, size[1] * run + 0.5, SLATE, peak=0.9)


def clock_corner(p):
    """The square clock tower at the corner of the old palace, by the bridge."""
    clock = Block(p, rect(9.0, 9.0, 54.5, -11.5))
    for side in clock.sides:
        side.wall(STONE, 0.0, 33.0)
    for side in clock.sides[:2]:
        for v in (4.0, 9.5, 21.0, 26.5):
            side.pane((3.6, 5.4), (v, v + 2.6), NEAR)
        side.slab(PALE, (2.0, 7.0), (14.2, 19.6), 0.25)
        dial(side, 4.5, 16.9, 1.9, 0.12, out=0.25)
    clock.ledge(STONE, 31.6, 1.4, 0.7)
    clock.lid(STONE, 33.0)
    mansard(clock, SLATE, 33.0, 4.0, 2.4)
    spire(p, SLATE, (54.5, -11.5), [(36.9, 1.7), (39.6, 1.7), (39.6, 2.1), (43.0, 0.0)], 8)


@piece("IslandPalace")
def island_palace():
    """An old palace along the river: a long cream wall under a steep slate roof, a pair of round towers with pointed roofs beside the gate, a third further on,
    and a square clock tower at the corner by the bridge."""
    p = lib.Prop("GB_IslandPalace_01")
    body = Block(p, rect(108.0, 34.0, -4.0, 2.0))
    front = body.sides[0]
    for side in body.sides:
        long = side.wide > 40
        doors = [(54.0, 9.0, 9.0), (36.5, 9.5, 30.0), (71.5, 9.5, 30.0), (10.0, 9.0, 30.0)] if side is front else []
        dotted(side, STONE, (0.0, 18.0), columns(side, 18 if long else 5, 0.34, 1.5), [(2.0, 5.2), (7.6, 11.0), (13.2, 16.0)], NEAR, doors)
    body.cornice(STONE, 16.8, 1.2, 0.8)
    mansard(body, SLATE, 18.0, 11.0, 5.5)
    for side in body.sides[::2]:
        dormers(side, 12, (18.0, 2.0), STONE, 0.5, (10.0, 36.5, 71.5) if side is front else ())
    arched(front, GREY, 54.0, 3.0, (0.0, 4.5), NEAR, 8, False)
    doorway(front, 54.0, 4.2, 5.0, WOOD, 2, 0.35)
    for x, r, high in ((-21.5, 4.2, 23.0), (13.5, 4.2, 23.0), (-48.0, 3.8, 20.0)):
        turret(p, STONE, SLATE, (x, -15.0), (0.0, high), r, 12.0, 14)
        tower = Block(p, circle(r, 14, x, -15.0))
        for k in (12, 13, 0):
            for v in (6.0, 12.0, 17.0):
                side = tower.sides[k]
                side.pane((side.wide * 0.3, side.wide * 0.7), (v, v + 2.0), 0.18)
    clock_corner(p)
    return p


@piece("SpireChapel")
def spire_chapel():
    """A tall slim Gothic chapel of 1248: almost all window between thin buttresses, a steep slate roof and one needle of a spire."""
    p = lib.Prop("GB_SpireChapel_01")
    body = Block(p, rect(13.0, 26.0, 0.0, -2.0))
    front = body.sides[0]
    for side in body.sides:
        side.wall(STONE, 0.0, 28.0)
    for side in body.sides[1::2]:
        for a, b in bays(0.0, 26.0, 4, 3.4):
            arched(side, GREY, (a + b) / 2, 1.7, (2.0, 6.0), NEAR, 6)
            arched(side, "book_blue", (a + b) / 2, 1.9, (10.0, 23.0), NEAR, 6)
        for k in range(5):
            u = 0.6 + 24.8 * k / 4
            side.slab(STONE, (u - 0.6, u + 0.6), (0.0, 26.0), 1.9, 0.0, "lrt")
            mid = side.at(u, 0.0, 1.2)
            spire(p, STONE, (mid.x, mid.y), [(25.9, 0.6), (28.0, 0.6), (32.0, 0.0)])
    body.ledge(STONE, 26.8, 1.0, 0.5)
    arched(front, GREY, 6.5, 2.4, (0.0, 4.6), NEAR, 8, False)
    doorway(front, 6.5, 3.2, 4.4, WOOD, 2, 0.4)
    front.slab(STONE, (0.0, 13.0), (8.6, 9.4), 1.0)
    disc(front, PALE, 6.5, 18.0, 4.7, NEAR, 16)
    disc(front, "book_blue", 6.5, 18.0, 4.0, 0.3, 16)
    for u in (0.9, 12.1):
        front.slab(STONE, (u - 0.9, u + 0.9), (0.0, 30.0), 1.0, 0.0, "lrt")
        mid = front.at(u, 0.0, 0.2)
        spire(p, STONE, (mid.x, mid.y), [(28.0, 1.2), (33.0, 1.2), (40.0, 0.0)], 8)
    kit.gable_roof(p, SLATE, (13.0, 26.0), 28.0, 11.0, 0.3, "y", 0.3, STONE, centre=(0.0, -2.0), ends=0.1)
    end = circle(6.5, 10, 0.0, 11.0)
    ribs(p, STONE, (end, end), (0.0, 28.0), 0.4, 0.4)
    for side in Block(p, end).sides:                  # the round end is glass as well
        side.wall(STONE, 0.0, 28.0)
        if side.n.y > 0.2:
            arched(side, GREY, side.wide / 2, 1.1, (2.0, 6.0), NEAR, 6)
            arched(side, "book_blue", side.wide / 2, 1.3, (10.0, 23.0), NEAR, 6)
    lib.lathe(p, SLATE, [(27.9, 6.9), (39.0, 0.0)], centre=(0.0, 11.0), n=10)
    spire(p, SLATE, (0.0, 2.0), [(37.5, 1.7), (46.0, 1.5), (46.0, 1.9), (47.0, 1.9), (75.0, 0.0)], 8)
    return p


def pavilion(p, at, size, tall, doors=()):
    """A taller part of the long palace: columns in two storeys at its middle, a window between each, and a high hipped slate roof."""
    block = Block(p, rect(*size, *at))
    for side in block.sides:
        rows = [(2.2, 7.0), (10.4, 15.4), (18.4, 21.0)]
        dotted(side, PALE, (0.0, tall), columns(side, 3, 0.34, 2.0) if side.n.y or side.n.x * at[0] > 0.0 else [], rows, 0.06, doors)
    for z, high, out in ((8.6, 1.0, 0.7), (16.8, 1.0, 0.7), (tall - 1.2, 1.2, 1.1)):
        block.ledge(PALE, z, high, out)
    for side in block.sides[::2]:
        for u in (1.2, size[0] * 0.355, size[0] * 0.645, size[0] - 1.2):
            side.slab(PALE, (u - 0.7, u + 0.7), (0.0, tall - 1.2), 0.5, 0.0, "lr")
    mansard(block, SLATE, tall, 9.0, 4.4)
    top = Block(p, rect(size[0] - 8.8, size[1] - 8.8, *at))
    top.ledge(GOLD, tall + 8.4, 0.6, 0.3)
    return block


@piece("PalaceWing")
def palace_wing():
    """A very long cream palace wing by the river: three rows of windows, a tall pavilion at each end and one in the middle with a door and a gable, all
    under high slate roofs."""
    p = lib.Prop("GB_PalaceWing_01")
    for s in SIDES:
        wing = Block(p, rect(64.0, 16.0, s * 45.0, 0.0))
        for side in wing.sides[::2]:
            dotted(side, PALE, (0.0, 20.0), columns(side, 13, 0.36, 1.2), [(2.2, 7.0), (10.4, 15.4), (17.0, 18.6)], 0.06)
            for k in range(14):
                u = 1.2 + 61.6 * k / 13
                side.slab(PALE, (u - 0.35, u + 0.35), (9.6, 19.0), 0.35, 0.0, "lr")
        wing.ledge(PALE, 8.6, 1.0, 0.6)
        wing.cornice(PALE, 19.0, 1.0, 0.9)
        mansard(wing, SLATE, 20.0, 5.4, 4.0)
        for side in wing.sides[::2]:
            dormers(side, 6, (20.0, 1.0), PALE, 0.74)
        pavilion(p, (s * 83.0, 0.0), (14.0, 19.0), 23.0)
    middle = pavilion(p, (0.0, 0.0), (26.0, 19.0), 23.0, [(13.0, 4.6, 7.4)])
    for side in middle.sides[::2]:
        side.gable(PALE, (6.0, 20.0), 23.0, 4.4, 0.9, -5.0)
        doorway(side, 13.0, 4.6, 7.4, WOOD, 2, 0.3, gap=0.06)
    return p


def glass_bay(side, across, floors, storey):
    """One bay of the store's front: wide panes between iron posts, a yellow tile panel under each."""
    u0, u1 = across
    for k in range(floors):
        v = 5.4 + storey * k
        side.slab("siding_yellow", (u0, u1), (v, v + 0.9), 0.12)
        for a, b in bays(u0, u1, 3, (u1 - u0) / 3 - 0.3):
            side.pane((a, b), (v + 1.2, v + storey - 0.35), 0.06)


@piece("GlassStore")
def glass_store():
    """A department store of 1905: fronts of glass between green iron posts with yellow tile panels, and round corners under ribbed glass domes."""
    p = lib.Prop("GB_GlassStore_01")
    floors, storey, top = 4, 4.9, 25.6
    body = Block(p, rect(56.0, 46.0))
    for side in body.sides:
        side.wall(IRON, 0.0, top)
        n = round((side.wide - 12.0) / 11)                                  # clear of the round corners
        for k, across in enumerate(bays(6.0, side.wide - 6.0, n, (side.wide - 12.0) / n - 0.9)):
            glass_bay(side, across, floors, storey)
            u = sum(across) / 2
            if k == n // 2:
                doorway(side, u, 5.0, 4.2, WOOD, 4, 0.25, gap=0.06)
            else:
                side.pane((across[0] + 0.2, across[1] - 0.2), (0.5, 4.0), 0.06)
            side.slab(IRON, (across[1] + 0.2, across[1] + 0.7), (0.0, top - 1.0), 0.45, 0.0, "lrt")
        side.slab(PALE, (4.0, side.wide - 4.0), (4.4, 4.8), 1.8)
    body.cornice(PALE, top - 1.0, 1.0, 1.0)
    cap(body, IRON, top + 0.9, 0.9, kit.ROOF, 0.1)
    mid = Block(p, rect(38.0, 28.0))
    for side in mid.sides:
        dotted(side, PALE, (top, top + 3.6), columns(side, round(side.wide / 4), 0.6, 1.0), [(top + 1.2, top + 2.8)], 0.06)
    mansard(mid, LEAD, top + 3.6, 1.6, 4.0)
    for x in (-27.0, 27.0):
        for y in (-22.0, 22.0):
            store_corner(p, (x, y), top)
    return p


def store_corner(p, at, top):
    """A round corner of the store: five rows of panes to the street and a glass dome with iron ribs."""
    tower = Block(p, circle(4.6, 12, *at))
    for side in tower.sides:
        side.wall(PALE, 0.0, top + 2.4)
        if side.n.x * at[0] + side.n.y * at[1] > 12.0:
            for v in (0.8, 6.4, 11.3, 16.2, 21.1):
                side.pane((0.35, side.wide - 0.35), (v, v + 3.2), 0.06)
    tower.ledge(PALE, 4.6, 0.6, 0.4)
    tower.cornice(PALE, top + 1.4, 1.0, 0.8)
    rings = dome(p, "tile_blue", at, top + 2.3, 4.7, 4.6, 12, 0.66, 3, 0.16)
    dome_ribs(p, IRON, at, rings, 4, 0.16, 0.16)
    lib.lathe(p, IRON, [(top + 6.7, 1.05), (top + 7.6, 1.05), (top + 9.2, 0.0)], centre=at, n=6)


def wing_heads(p):
    """The plain higher blocks at both ends of the curved wing, with the doors."""
    for s in SIDES:
        head = Block(p, rect(15.0, 20.0, s * 40.0, -10.0))
        for side in head.sides:
            side.wall(STONE, 0.0, 25.0)
        for side in (head.sides[0], head.sides[1 if s > 0 else 3]):
            for a, b in columns(side, 3, 0.4, 2.0):
                side.pane((a, b), (7.6, 20.0), 0.06)
        doorway(head.sides[0], 7.5, 7.0, 5.6, WOOD, 4, 0.35, gap=0.06)
        cap(head, STONE, 25.9, 0.9, LEAD, 0.35)


@piece("CurvedWing")
def curved_wing():
    """A long pale wing of 1937 that curves round a garden: tall narrow windows between flat piers from end to end, and a plain higher block at each end."""
    p = lib.Prop("GB_CurvedWing_01")
    n, centre, inner, outer, top = 15, -78.0, 72.0, 87.0, 20.0

    def arc(r, k):
        a = radians(60.0 + 60.0 * k / n)
        return r * cos(a), centre + r * sin(a)
    body = Block(p, [*(arc(inner, n - k) for k in range(n + 1)), *(arc(outer, k) for k in range(n + 1))])
    for side in body.sides:
        side.wall(STONE, 0.0, top)
        if side.wide > 12.0:
            continue
        mid = side.wide / 2
        if abs(side.at(mid, 0.0).x) < 32.0:                                  # the last ones stand against the end blocks
            side.pane((mid - 1.25, mid + 1.25), (4.6, 16.4), 0.06)
        for u in (0.55, side.wide - 0.55):
            side.slab(STONE, (u - 0.55, u + 0.55), (1.2, 17.6), 0.45, 0.0, "lrtb")
    body.ledge(STONE, 0.0, 1.2, 0.9)
    body.cornice(STONE, 18.6, 1.4, 0.9)
    arc_lid(body, LEAD, top, n)
    wing_heads(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
