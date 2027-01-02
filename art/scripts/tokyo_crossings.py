"""Shops and stores round two crossings in Tokyo, each after the kind and size of a real one with details of its own, as shells for the view from a window.

Run:  blender --python art/scripts/tokyo_crossings.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/tokyo-corners.md. No real name or sign text: the panels
are blank.
"""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import BLACK, DARK, GREY, STEEL, Block, bays, rect
from landmark_kit import NEAR, arched, cap, circle, columns, dial, dome, dome_ribs, doorway, dotted, drum, even, ribs, striped

PIECES, piece = lib.registry()
WHITE, PALE, STONE, COPPER, LEAD, LIT = "porcelain", "paint_white", "linen", "siding_green", "siding_grey", "glow_white"


def corner_plan(half, front, back, r, n=6):
    """A footprint whose front right corner is round: `half` its half width, `front` and `back` its y, r and n the radius and the flats of the corner."""
    x, y = half - r, front + r
    arc = [(x + r * cos(radians(-90.0 + 90.0 * k / n)), y + r * sin(radians(-90.0 + 90.0 * k / n))) for k in range(n + 1)]
    return [(-half, front), *arc, (half, back), (-half, back)]


def panel(side, across, up, out=0.5, rim=0.35):
    """A blank sign panel: a black face in a steel frame."""
    (u0, u1), (v0, v1) = across, up
    side.slab(STEEL, (u0 - rim, u1 + rim), (v0 - rim, v1 + rim), out)
    side.quad(BLACK, across, up, out + 0.06)


def shop_front(side, n, high, doors=(), edge=0.6):
    """Shop windows along the street, n across, with a pair of doors at the numbers in `doors`, all under a thin canopy."""
    for k, (a, b) in enumerate(bays(edge, side.wide - edge, n, (side.wide - 2 * edge) / n - 0.5)):
        if k in doors:
            doorway(side, (a + b) / 2, min(b - a, 4.4), high, STEEL, 2, 0.2, gap=0.06)
        else:
            side.pane((a, b), (0.5, high), 0.06)
    side.slab(DARK, (0.0, side.wide), (high + 0.4, high + 0.8), 1.2, 0.0, "lrtb")


# ===== The big crossing ===========================================================================================

def wedge_side(side, flip):
    """A street side of the wedge behind the round tower: a blank panel high up, two rows of windows and shop windows. `flip` mirrors it."""
    def place(a, b):
        return (side.wide - b, side.wide - a) if flip else (a, b)
    panel(side, place(9.0, 24.0), (20.0, 31.0), 0.4)
    for a, b in bays(8.0, 25.0, 5, 2.5):
        for row in ((0.5, 3.6), (7.0, 9.4), (13.0, 15.4)):
            side.pane(place(a, b), row, 0.06)
    side.slab(DARK, place(6.4, side.wide - 0.2), (4.4, 5.0), 1.2)


@piece("RoundFashionTower")
def round_fashion_tower():
    """A fashion store in the fork of two streets: a round tower to the crossing with a ring of glass at every floor, and a wedge of plain walls with blank sign
    panels spreading out behind it."""
    p = lib.Prop("GB_RoundFashionTower_01")
    body = Block(p, [(-4.0, -9.0), (4.0, -9.0), (17.5, 15.0), (-17.5, 15.0)])
    back = body.sides[2]
    for side in body.sides:
        side.wall(WHITE, 0.0, 34.0)
    for side in body.sides[1::2]:
        wedge_side(side, side is body.sides[3])
    dotted(back, WHITE, (0.0, 34.0), columns(back, 8, 0.45, 1.5), even(6.0, 33.0, 6, 0.45), 0.06, [(17.5, 5.0, 4.0)])
    doorway(back, 17.5, 3.0, 3.4, STEEL, 2, 0.2, gap=0.06)
    cap(body, WHITE, 34.9, 0.9, kit.ROOF, 0.2)
    lib.block(p, GREY, (-7.0, 4.0, 34.0), (7.0, 12.0, 37.4))
    tower = Block(p, circle(8.6, 16, 0.0, -6.5))
    for k, side in enumerate(tower.sides):
        side.wall(LEAD, 0.0, 43.0)
        if side.n.y > 0.5:                                                   # inside the wedge
            continue
        if k in (15, 2, 12):
            doorway(side, side.wide / 2, 2.6, 3.9, STEEL, 2, 0.2, gap=NEAR)
        else:
            side.pane((0.35, side.wide - 0.35), (0.5, 3.9), NEAR)
        for v in (7.0, 11.5, 16.0, 20.5, 25.0, 29.5, 34.0):
            side.pane((0.25, side.wide - 0.25), (v, v + 2.2), NEAR)
    ribs(p, LEAD, (tower.points, tower.points), (4.9, 43.0), 0.12, 0.22)
    tower.ledge(DARK, 4.4, 0.6, 1.4)
    for v in (5.4, 39.4, 40.9):
        tower.ledge(PALE, v, 0.7, 0.35)
    cap(tower, PALE, 45.0, 2.2, kit.ROOF, 0.5)
    return p


@piece("ScreenBlock")
def screen_block():
    """A block of glass floors on a crossing with one round corner, and a very large blank panel over its doors."""
    p = lib.Prop("GB_ScreenBlock_01")
    body = Block(p, corner_plan(15.0, -12.5, 12.5, 7.0))
    top, step = 40.0, 4.3
    for k, side in enumerate(body.sides):
        side.wall(WHITE, 0.0, top)
        wide = side.wide
        if k == 0:
            shop_front(side, 4, 3.8, (1, 2))
            panel(side, (1.2, 21.2), (12.0, 27.0))
            rows = [(6.4 + step * j, 9.2 + step * j) for j in (0, 5, 6, 7)]  # the panel covers the floors between
            cols = bays(0.8, wide - 0.4, 5, 3.9)
        elif wide < 4.0:
            side.pane((0.2, wide - 0.2), (0.5, 3.8), 0.06)
            side.slab(DARK, (-0.12, wide + 0.12), (4.2, 4.6), 1.2)
            rows, cols = [(6.4 + step * j, 9.2 + step * j) for j in range(8)], [(0.1, wide - 0.1)]
        else:
            rows, cols = [(6.4 + step * j, 9.2 + step * j) for j in range(8)], columns(side, round(wide / 4.2), 0.84, 0.5)
            if k == len(body.sides) - 2:
                doorway(side, wide / 2, 2.4, 3.2, STEEL, 2, 0.2, gap=0.06)
            else:
                shop_front(side, 4, 3.8)
        for across in cols:
            for row in rows:
                side.pane(across, row, 0.06)
    cap(body, WHITE, top + 0.9, 1.4, kit.ROOF, 0.3)
    lib.block(p, GREY, (-9.0, 0.0, top), (4.0, 8.0, top + 2.0))
    return p


def station_front(front):
    """The street front of the station: five sets of wide doors with glass between them, under a deep canopy on six posts."""
    for k, (a, b) in enumerate(bays(2.0, 78.0, 9, 7.2)):
        if k in (1, 3, 4, 5, 7):
            doorway(front, (a + b) / 2, 6.6, 4.8, STEEL, 4, 0.25)
        else:
            front.pane((a, b), (0.6, 4.6), NEAR)
    front.box(DARK, (0.5, 79.5), (5.4, 6.2), 4.2, -0.1)
    for u in (10.45, 18.9, 35.8, 44.2, 61.1, 69.55):                         # between the doors
        front.beam(STEEL, (u, 0.0, 3.6), (u, 5.5, 3.6), 0.3, 6)


@piece("StationStore")
def station_store():
    """A station with a department store on top: a long low front with wide doors, bands of glass, a plain tiled store set back over it and a blank sign panel."""
    p = lib.Prop("GB_StationStore_01")
    low = Block(p, rect(80.0, 40.0))
    for side in low.sides:
        dotted(side, WHITE, (0.0, 19.0), columns(side, round(side.wide / 5.0), 0.86, 1.2), [(v, v + 2.2) for v in (7.4, 11.4, 15.2)], NEAR)
    for u in (15.0, 65.0):
        doorway(low.sides[2], u, 4.0, 4.4, STEEL, 2, 0.25)
    station_front(low.sides[0])
    for side in low.sides[1::2]:                                             # shop windows round the corner
        for across in columns(side, 7, 0.7, 1.2):
            side.pane(across, (0.6, 4.4), NEAR)
    low.cornice(PALE, 17.9, 1.1, 0.6)
    cap(low, PALE, 19.9, 0.9, kit.ROOF, 0.2)
    store = Block(p, rect(64.0, 30.0, 4.0, 3.0))
    face = store.sides[0]
    dotted(face, PALE, (19.0, 42.0), [*bays(2.0, 18.0, 4, 2.2), *bays(46.0, 62.0, 4, 2.2)], even(20.5, 40.5, 5, 0.62), NEAR)
    for side in store.sides[1:]:
        n = round(side.wide / 4.0)
        striped(side, (PALE, LEAD), (19.0, 42.0), n, even(20.5, 40.5, 5, 0.62), 0.4, 0.4, NEAR, 2.0, (1.2, 1.4))
    cap(store, PALE, 42.9, 0.9, kit.ROOF, 0.3)
    panel(face, (20.0, 44.0), (24.0, 37.0), 0.5)
    lib.block(p, GREY, (-12.0, 2.0, 42.0), (14.0, 12.0, 45.0))
    return p


# ===== The crossing of the stores =================================================================================

def arcade_bay(side, across, top_row):
    """One bay of the clock store: a wide shop window under the ledge, two pairs of plain windows and a tall round-headed one over them."""
    a, b = across
    u, half = (a + b) / 2, (b - a) / 2
    for v in (7.2, 11.0):
        for x0, x1 in ((a, u - 0.2), (u + 0.2, b)):
            side.pane((x0, x1), (v, v + 2.4), 0.06)
    arched(side, GREY, u, half, (14.6, 21.4), 0.05, 8, False)
    for x0, x1 in ((a + 0.25, u - 0.12), (u + 0.12, b - 0.25)):
        side.pane((x0, x1), (15.0, 21.4), 0.1)
    for x0, x1 in ((a, u - 0.2), (u + 0.2, b)):
        side.pane((x0, x1), top_row, 0.06)


def stone_side(side):
    """A street side of the clock store: a bay every 4.6 m with a shop window below, and the doors in the middle bay where the side is long."""
    side.wall(STONE, 0.0, 29.0)
    n = round(side.wide / 4.6)
    door = n // 2 if side.wide > 25.0 else None
    for k, across in enumerate(bays(0.8, side.wide - 0.8, n, 3.1)):
        arcade_bay(side, across, (24.4, 26.6))
        if k == door:
            doorway(side, sum(across) / 2, 2.4, 4.2, STEEL, 2, 0.25, gap=0.06)
        else:
            side.pane((across[0] - 0.3, across[1] + 0.3), (0.7, 4.2), 0.06)


def stone_corner(side, door):
    """One flat of the round corner of the clock store."""
    side.wall(STONE, 0.0, 29.0)
    mid = side.wide / 2
    arcade_bay(side, (mid - 1.25, mid + 1.25), (24.4, 26.6))
    if door:
        doorway(side, mid, 2.8, 4.2, STEEL, 2, 0.25, gap=0.06)
    else:
        side.pane((mid - 1.2, mid + 1.2), (0.7, 4.2), 0.06)


@piece("ClockTurretStore")
def clock_turret_store():
    """A pale stone store of 1932 on a corner: tall round-headed windows, a round corner with the doors in it, and over the corner an eight-sided clock turret
    with a small copper dome."""
    p = lib.Prop("GB_ClockTurretStore_01")
    body = Block(p, corner_plan(15.0, -15.0, 15.0, 10.0, 5))
    top = 29.0
    for k, side in enumerate(body.sides):
        if side.wide < 5.0:
            stone_corner(side, k == 3)
        else:
            stone_side(side)
    for z, tall, out in ((5.4, 0.9, 0.8), (13.4, 0.6, 0.35), (23.3, 0.6, 0.35)):
        body.ledge(STONE, z, tall, out)
    body.cornice(STONE, 27.6, 1.4, 1.0)
    cap(body, STONE, top + 0.9, 0.9, kit.ROOF, 0.1)
    clock_turret(p, (7.6, -7.6), top)
    return p


def clock_turret(p, at, top):
    """The turret over the round corner: an eight-sided foot with a dial on four sides, a ring and a ribbed dome."""
    foot = Block(p, circle(3.9, 8, *at))
    for k, side in enumerate(foot.sides):
        side.wall(STONE, top - 0.2, top + 6.4)
        if k % 2:
            dial(side, side.wide / 2, top + 3.6, 1.15, 0.05)
        else:
            side.pane((side.wide / 2 - 0.45, side.wide / 2 + 0.45), (top + 2.2, top + 4.8), 0.06)
    foot.cornice(STONE, top + 5.2, 1.2, 0.7)
    foot.lid(STONE, top + 6.4)
    rings = dome(p, COPPER, at, top + 6.4, 3.3, 3.0, 8, 0.8, 4, 0.16)
    dome_ribs(p, STONE, at, rings, 8, 0.14, 0.1)
    lib.lathe(p, COPPER, [(top + 9.25, 0.8), (top + 9.5, 0.8), (top + 9.5, 0.55), (top + 10.0, 0.5), (top + 11.0, 0.0)], centre=at, n=8)


def pier_side(side, rows, top, doors):
    """A straight side of the pier store: shop windows with doors at the places in `doors`, and slim piers with sunk strips of windows above."""
    side.wall(PALE, 0.0, 5.4)
    striped(side, (PALE, GREY), (5.4, top), round(side.wide / 2.6), rows, 0.56, 0.4, NEAR, 0.9, (0.7, 1.2))
    for j, (a, b) in enumerate(bays(0.6, side.wide - 0.6, 9, (side.wide - 1.2) / 9 - 0.5)):
        if j in doors:
            doorway(side, (a + b) / 2, 3.2, 4.2, STEEL, 2, 0.25)
        else:
            side.pane((a, b), (0.5, 4.2), NEAR)


def round_glass(side, rows, top, door):
    """One flat of the round corner of the pier store: a pane on every floor and a door or glass at the street."""
    side.wall(PALE, 0.0, top)
    for row in rows:
        side.pane((0.16, side.wide - 0.16), row, 0.08)
    if door:
        doorway(side, side.wide / 2, 1.5, 3.8, STEEL, 1, 0.2)
    else:
        side.pane((0.16, side.wide - 0.16), (0.5, 4.2), 0.08)


@piece("PierStore")
def pier_store():
    """A department store of ten floors on a corner: slim white piers from the canopy to the roof with sunk strips of windows between them, a round corner of glass
    and a blank sign panel on the roof."""
    p = lib.Prop("GB_PierStore_01")
    body = Block(p, corner_plan(22.5, -20.0, 20.0, 6.0))
    top, rows = 44.0, even(6.4, 42.0, 9, 0.66)
    for k, side in enumerate(body.sides):
        if side.wide < 4.0:
            round_glass(side, rows, top, k == 3)
        else:
            pier_side(side, rows, top, (4,) if k in (0, len(body.sides) - 2) else ())
    ribs(p, PALE, (body.points, body.points), (5.3, top), 0.12, 0.2)
    body.ledge(DARK, 4.7, 0.6, 1.5)
    cap(body, PALE, top + 0.9, 1.4, kit.ROOF, 0.4)
    house = Block(p, rect(22.0, 10.0, -6.0, -8.0))
    for side in house.sides:
        side.wall(GREY, top, 50.0)
    house.lid(kit.ROOF, 50.0)
    panel(house.sides[0], (1.0, 21.0), (top + 1.4, 49.4), 0.4)
    return p


def lit_side(side, free, floors):
    """A street side of the lit block: glass within `free`, the part the stair leaves, a line of light under every floor, shop windows and a door."""
    side.wall(GREY, 0.0, 52.0)
    for v in floors:
        for across in bays(*free, 5, 3.3):
            side.pane(across, (v + 0.5, v + 3.6), NEAR)
        side.slab(LIT, (0.1, 23.9), (v - 0.25, v + 0.05), 0.3)
    for j, (a, b) in enumerate(bays(*free, 4, 4.1)):
        if j == 2:
            doorway(side, (a + b) / 2, 3.8, 4.4, STEEL, 2, 0.25)
        else:
            side.pane((a, b), (0.5, 4.4), NEAR)


@piece("LitFloorBlock")
def lit_floor_block():
    """A slim glass block of eleven floors between its neighbours: glass from side to side, a line of light along the edge of every floor, and a glass stair at one
    corner."""
    p = lib.Prop("GB_LitFloorBlock_01")
    body = Block(p, rect(24.0, 24.0))
    top, floors = 52.0, [5.8 + 4.6 * j for j in range(10)]
    lit_side(body.sides[0], (0.5, 18.5), floors)
    lit_side(body.sides[1], (5.5, 23.5), floors)
    for side in body.sides[2:]:
        dotted(side, GREY, (0.0, top), columns(side, 5, 0.4, 1.5), [(v + 0.9, v + 2.9) for v in floors], NEAR)
        doorway(side, 12.0, 2.4, 3.2, STEEL, 2, 0.2)
    cap(body, GREY, top + 0.9, 1.2, kit.ROOF, 0.3)
    stair = drum(p, LEAD, (9.6, -9.6), 3.6, (0.0, 56.0), 12, (1.0, 4.4), 0.7, NEAR, 0.0)
    for side in stair.sides:
        if side.n.x - side.n.y > 0.2:
            for v in (*floors, 51.8):
                side.pane((0.2, side.wide - 0.2), (v + 0.3, min(v + 4.0, 55.2)), NEAR)
    ribs(p, LEAD, (stair.points, stair.points), (0.0, 56.0), 0.15, 0.15)
    stair.lid(kit.ROOF, 56.0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
