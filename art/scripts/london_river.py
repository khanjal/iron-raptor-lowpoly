"""Buildings along the river in London, each after the kind and size of a real one with details of its own, as shells for the view from a window.

Run:  blender --python art/scripts/london_river.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/london-corners.md. No real name, statue or coat of arms.
"""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import DARK, GREY, SLATE, Block, bays, rect
from landmark_kit import NEAR, arc_lid, arched, circle, columns, doorway, dotted, mansard, spire

PIECES, piece = lib.registry()
HONEY, PALE, RAG, LEAD, WOOD, TILE = "wallpaper", "linen", "paint_white", "siding_grey", "dark_brown", "fabric_brown"
SIDES = (-1, 1)


# ===== The long Gothic palace =====================================================================================

def gothic_bay(side, u, rows, places=SIDES):
    """A pair of narrow arched windows in every storey of one bay, and a plain panel between the storeys."""
    for low, spring in rows:
        for s in places:
            arched(side, GREY, u + s * 1.15, 0.85, (low - 0.4, spring), 0.05, 5, False)
            side.pane((u + s * 1.15 - 0.65, u + s * 1.15 + 0.65), (low, spring), 0.1)


def buttress(side, u, top, wide=0.5):
    """A slim buttress with a pinnacle that stands up over the parapet."""
    side.slab(HONEY, (u - wide, u + wide), (0.0, top), 0.9, 0.0, "lrt")
    pinnacle(side, u, top)


def pinnacle(side, u, top):
    """The pointed top of a buttress."""
    at = side.at(u, 0.0, 0.42)
    spire(side.p, HONEY, (at.x, at.y), [(top - 0.1, 0.48), (top + 1.6, 0.48), (top + 4.6, 0.0)])


def palace_front(side, rows):
    """The front or back of the long body: bays of windows with a buttress each, left free in the middle for the higher part, and level bands."""
    for n in (0, 1, 2, 3, 6, 7, 8, 9):
        if n in (3, 6):                                                      # the turrets take half of these bays: one window in what is left
            gothic_bay(side, 20.3 if n == 3 else 39.7, rows, (0.0,))
        else:
            gothic_bay(side, 6.0 * n + 3.0, rows)
        if n not in (0, 6):
            buttress(side, 6.0 * n, 23.4)
    side.slab(HONEY, (59.5, 60.0), (0.0, 23.4), 0.9, 0.0, "lrt")             # half a buttress at each end; the next piece has the other half
    side.slab(HONEY, (0.0, 0.5), (0.0, 23.4), 0.9, 0.0, "lrt")
    pinnacle(side, 0.0, 23.4)
    for v, tall in ((6.0, 0.9), (12.6, 0.8), (20.2, 0.9)):
        for across in ((0.0, 23.4), (36.6, 60.0)):
            side.slab(HONEY, across, (v, v + tall), 0.5, 0.0, "tb")
    side.slab(HONEY, (0.0, 60.0), (22.2, 23.0), 0.4, 0.0, "tb")


def palace_middle(side, rows):
    """The front or back of the higher part: two bays over a door."""
    for u in (3.9, 9.1):
        gothic_bay(side, u, rows)
    arched(side, GREY, 6.5, 2.4, (0.0, 3.6), 0.05, 8, False)
    doorway(side, 6.5, 3.0, 3.9, WOOD, 2, 0.35, gap=0.06)
    for v, tall in ((6.9, 0.8), (12.6, 0.8), (19.8, 0.8), (26.6, 1.0)):
        side.slab(HONEY, (0.0, 13.0), (v, v + tall), 0.5, 0.0, "tb")


@piece("GothicRiverWing")
def gothic_river_wing():
    """A piece of a very long Gothic palace by a river, made to stand end to end with itself: ten bays of paired windows between buttresses with pinnacles,
    and a higher part with four eight-sided turrets in the middle."""
    p = lib.Prop("GB_GothicRiverWing_01")
    rows = [(2.0, 4.6), (8.0, 11.4), (14.4, 18.0)]
    body = Block(p, rect(60.0, 31.0))
    for side in body.sides:
        side.wall(HONEY, 0.0, 23.0)
    for side in body.sides[::2]:                                             # the ends stand against the next piece
        palace_front(side, rows)
    kit.gable_roof(p, SLATE, (60.0, 31.0), 23.0, 6.5, 0.0, "x", 0.2, HONEY, ends=0.0)
    middle = Block(p, rect(13.0, 33.0))
    for side in middle.sides:
        side.wall(HONEY, 0.0, 28.0)
    for side in middle.sides[::2]:
        palace_middle(side, [*rows[1:], (21.6, 25.0)])
    mansard(middle, SLATE, 28.0, 5.0, 4.6)
    for x in SIDES:
        for y in SIDES:
            at = (x * 6.4, y * 16.4)
            spire(p, HONEY, at, [(0.0, 1.5), (31.0, 1.5), (31.0, 1.8), (31.8, 1.8), (31.8, 1.3), (37.0, 0.0)], 8)
    return p


def tower_side(side, top):
    """One side of the tower above its foot: two tiers of three tall windows with a bar in the middle, small ones below, and rows of plain panels."""
    side.wall(HONEY, 0.0, top)
    for u in (4.9, 10.0, 15.1):
        for low, spring in ((29.0, 42.0), (54.0, 69.0)):
            arched(side, GREY, u, 1.75, (low - 0.6, spring), NEAR, 7)
            side.slab(HONEY, (u - 0.14, u + 0.14), (low - 0.6, spring + 1.5), 0.42, 0.0, "lr")
        arched(side, GREY, u, 1.0, (21.0, 23.4), NEAR, 5)
    for u in (7.45, 12.55):
        side.slab(HONEY, (u - 0.45, u + 0.45), (18.3, top - 2.0), 0.6, 0.0, "lr")
    for a, b in bays(2.6, 17.4, 9, 0.9):
        side.slab(PALE, (a, b), (47.2, 50.6), 0.25)
        side.slab(PALE, (a, b), (74.6, 77.6), 0.25)
    for u in (5.0, 10.0, 15.0):
        at = side.at(u, 0.0, -0.6)
        spire(side.p, HONEY, (at.x, at.y), [(top - 0.1, 0.5), (top + 2.2, 0.5), (top + 5.0, 0.0)])


@piece("GothicSquareTower")
def gothic_square_tower():
    """A very tall square Gothic tower at the end of the palace: a deep arch through its foot, two tiers of three tall windows, and an eight-sided turret with
    a pointed slate cap on every corner."""
    p = lib.Prop("GB_GothicSquareTower_01")
    half, top = 10.0, 82.0
    body = Block(p, rect(half * 2, half * 2))
    for side in body.sides:
        tower_side(side, top)
    for side in body.sides[::2]:
        for k, paint in enumerate((PALE, GREY, DARK)):
            arched(side, paint, 10.0, 5.2 - 0.7 * k, (0.0, 9.0), 0.15 + 0.15 * k, 10, False)
        doorway(side, 10.0, 5.0, 6.4, WOOD, 2, 0.65)
    for side in body.sides[1::2]:                                            # blind arches, where there is no door
        for u in (5.6, 14.4):
            arched(side, PALE, u, 2.4, (3.0, 11.0), NEAR, 8, False)
            arched(side, HONEY, u, 1.8, (3.6, 11.0), NEAR * 2, 8, False)
    for z, tall in ((17.0, 1.4), (26.0, 1.0), (45.0, 1.2), (51.6, 1.0), (72.4, 1.0), (79.6, 1.8)):
        body.ledge(HONEY, z, tall, 0.8)
    mansard(body, SLATE, top, 5.0, 8.0)
    for x in SIDES:
        for y in SIDES:
            at = (x * half, y * half)
            spire(p, HONEY, at, [(0.0, 2.0), (88.0, 2.0), (88.0, 2.4), (89.2, 2.4)], 8)
            spire(p, SLATE, at, [(89.1, 2.2), (98.0, 0.0)], 8)
    return p


# ===== The fortress ===============================================================================================

def battlement(block, colour, z, step=2.4, thick=0.7, tall=1.1):
    """Square teeth along the top of every wall of a Block whose roof lies at z: a low parapet all round, and teeth on it."""
    block.ring(colour, [(0.0, z), (0.0, z + tall), (-thick, z + tall), (-thick, z)])
    for side in block.sides:
        n = max(1, round(side.wide / step))
        for a, b in bays(0.0, side.wide, n, side.wide / n * 0.52):
            side.box(colour, (a, b), (z + tall - 0.05, z + tall * 1.9), -0.02, 0.02 - thick)


def keep_turret(p, at, half, sides=4):
    """A corner turret of the keep, up past the battlements, with a pointed lead cap."""
    low, high = 0.0, 32.0
    plan = rect(half * 2, half * 2, *at) if sides == 4 else circle(half, sides, *at)
    block = Block(p, plan)
    for side in block.sides:
        side.wall(RAG, low, high)
        outward = side.n.x * at[0] > 0.0 or side.n.y * at[1] > 0.0
        for v in (28.4, 20.0, 11.0) if outward and sides == 4 else (28.4,):
            side.pane((side.wide / 2 - 0.45, side.wide / 2 + 0.45), (v, v + 2.0), 0.06)
    block.ledge(RAG, 26.6, 0.7, 0.3)
    block.lid(LEAD, high)
    battlement(block, RAG, high, 1.9, 0.5, 0.8)
    spire(p, LEAD, at, [(high - 0.05, half * 0.8), (high + 1.6, half * 0.72), (high + 3.4, half * 0.3), (high + 6.6, 0.0)], 8)


def keep_side(side, front):
    """One side of the keep: two rows of round-headed windows, slits below, and flat buttresses; the front leaves room for the door and its stair."""
    side.wall(RAG, 0.0, 26.0)
    n = 4
    for k, (a, b) in enumerate(bays(3.0, side.wide - 3.0, n, 1.7)):
        u = (a + b) / 2
        for low, spring in ((11.0, 13.2), (18.2, 21.0))[1 if front and k == 1 else 0:]:
            arched(side, GREY, u, 1.2, (low - 0.4, spring), 0.05, 6, False)
            side.pane((a, b), (low, spring), 0.1)
        if not front or k in (0, 3):                                         # not behind the stair
            side.pane((u - 0.25, u + 0.25), (4.0, 5.6), 0.06)
    gap = (side.wide - 6.0) / n
    for k in range(1, n):
        u = 3.0 + gap * k
        side.slab(RAG, (u - 0.7, u + 0.7), (0.0, 24.0), 0.5, 0.0, "lrt")


def keep_stair(front, u):
    """The door of the keep high in its wall, a wooden landing on two posts and a straight wooden stair down along the wall."""
    arched(front, GREY, u, 1.7, (9.4, 12.4), 0.05, 7, False)
    doorway(front, u, 2.2, 12.4, WOOD, 2, 0.2, 9.4, 0.06)
    front.box(WOOD, (u - 2.0, u + 2.0), (9.0, 9.4), 3.4, 0.02)
    for a in (u - 1.8, u + 1.8):
        front.beam(WOOD, (a, 0.0, 3.1), (a, 9.1, 3.1), 0.18, 4)
    for k in range(47):
        front.slab(WOOD, (u + 2.0 + 0.27 * k, u + 2.28 + 0.27 * k), (8.72 - 0.1875 * k, 9.1 - 0.1875 * k), 3.3, 1.5, "lrt")
    for out in (1.5, 3.3):
        front.beam(WOOD, (u + 2.0, 8.6, out), (u + 14.6, 0.2, out), 0.16, 4)
    front.beam(WOOD, (u + 2.0, 10.4, 3.3), (u + 14.6, 1.6, 3.3), 0.07)       # a rail on the open side, all the way up
    for k in range(6):
        a, v = u + 2.0 + 2.52 * k, 8.9 - 1.75 * k
        front.beam(WOOD, (a, v, 3.3), (a, v + 1.5, 3.3), 0.07)
    front.railing(WOOD, (u - 1.95, u + 1.95), 9.4, 3.3, 1.05, 3, 2, False)
    for v in (9.9, 10.4):
        front.beam(WOOD, (u - 1.95, v, 3.3), (u - 1.95, v, 0.0), 0.05)


@piece("WhiteKeep")
def white_keep():
    """The square keep of an old fortress: pale stone walls with flat buttresses and round-headed windows, teeth along the top, a turret with a pointed lead cap
    on every corner, one of them round, and a wooden stair up to its door."""
    p = lib.Prop("GB_WhiteKeep_01")
    body = Block(p, rect(34.0, 30.0))
    for side in body.sides:
        keep_side(side, side is body.sides[0])
    body.ledge(RAG, 0.0, 1.6, 0.6)
    body.ledge(RAG, 8.4, 0.6, 0.35)
    body.lid(LEAD, 26.0)
    battlement(body, RAG, 26.0)
    for at, half, sides in (((-16.0, -14.0), 2.8, 4), ((16.0, -14.0), 2.8, 4), ((-16.0, 14.0), 2.8, 4), ((16.0, 14.0), 3.4, 12)):
        keep_turret(p, at, half, sides)
    keep_stair(body.sides[0], 3.0 + 28.0 / 4 * 1.5)
    return p


@piece("CastleWall")
def castle_wall():
    """A straight piece of an outer castle wall, 40 m long: a sloping foot, arrow slits, and a walk between teeth along the top."""
    p = lib.Prop("GB_CastleWall_01")
    wall = Block(p, rect(40.0, 3.0))
    for side in wall.sides:
        side.wall(RAG, 0.0, 7.6)
    for side in wall.sides[::2]:
        side.face(RAG, [(0.0, 0.0, 0.5), (40.0, 0.0, 0.5), (40.0, 1.6, 0.0), (0.0, 1.6, 0.0)])
        for u, turn in ((0.0, 1), (40.0, -1)):
            side.face(RAG, [(u, 0.0, 0.0), (u, 0.0, 0.5), (u, 1.6, 0.0)][::turn])
        for k in range(5):
            u = 4.0 + 8.0 * k
            side.quad(DARK, (u - 0.1, u + 0.1), (3.6, 5.2), 0.05)
            side.quad(DARK, (u - 0.4, u + 0.4), (4.3, 4.5), 0.06)
        side.slab(RAG, (0.0, 40.0), (7.6, 8.3), 0.0, -0.6, "ltbrk")
        for a, b in bays(0.0, 40.0, 16, 1.3):
            side.box(RAG, (a, b), (8.25, 9.1), -0.02, -0.58)
    wall.lid(LEAD, 7.6)
    return p


@piece("CastleWallTower")
def castle_wall_tower():
    """A round tower of the outer castle wall: small windows in three storeys, teeth along the top and a door to the yard behind it."""
    p = lib.Prop("GB_CastleWallTower_01")
    block = Block(p, circle(5.6, 14))
    for k, side in enumerate(block.sides):
        side.wall(RAG, 0.0, 13.0)
        mid = side.wide / 2
        if k % 2:
            for v in (3.2, 7.0, 10.4):
                side.pane((mid - 0.35, mid + 0.35), (v, v + 1.3), 0.04)
    door = block.sides[6]                                                    # the side away from the street
    door.slab(RAG, (door.wide / 2 - 1.1, door.wide / 2 + 1.1), (0.0, 3.5), 0.6, 0.0, "lrt")
    doorway(door, door.wide / 2, 1.5, 2.9, WOOD, 1, 0.7, gap=0.06)
    block.ring(RAG, [(0.5, 0.0), (0.0, 1.8)])
    block.ledge(RAG, 9.2, 0.5, 0.25)
    block.lid(LEAD, 13.0)
    battlement(block, RAG, 13.0, 1.3, 0.6, 0.9)
    return p


# ===== The county offices =========================================================================================

def hall_windows(side, n, edge, skip=()):
    """Six storeys of the offices: a rusticated foot, tall windows in the middle and small ones under the eaves."""
    rows = [(1.4, 4.2), (6.8, 9.6), (11.4, 15.0), (16.6, 20.0), (21.4, 23.8)]
    dotted(side, PALE, (0.0, 27.0), columns(side, n, 0.34, edge), rows, NEAR, skip)


def office_wing(p, s):
    """One of the two long wings, with its door, dormers to the river and four chimneys."""
    wing = Block(p, rect(64.0, 38.0, s * 73.0, 0.0))
    for side in wing.sides:
        inner = side.n.x * s < -0.5
        doors = [(32.0, 5.0, 6.2)] if side is wing.sides[0] else []
        hall_windows(side, 5 if inner else round(side.wide / 4.6), 1.4, doors)
        for u in (0.9, side.wide - 0.9):
            side.slab(PALE, (u - 0.9, u + 0.9), (5.4, 25.0), 0.5, 0.0, "lr")
    doorway(wing.sides[0], 32.0, 4.6, 5.0, WOOD, 3, 0.3)
    wing.ledge(PALE, 4.8, 0.8, 0.6)
    wing.cornice(PALE, 25.0, 2.0, 1.5)
    mansard(wing, TILE, 27.0, 11.0, 9.0)
    for u in (14.0, 50.0):
        for y in (-7.0, 7.0):
            lib.block(p, PALE, (s * 73.0 - 32.0 + u - 1.2, y - 2.0, 33.0), (s * 73.0 - 32.0 + u + 1.2, y + 2.0, 42.0))
    for a, b in bays(4.0, 60.0, 8, 2.2):
        kit.dormer(wing.sides[0], PALE, (a + b) / 2, 28.6, (2.2, 2.8), 1.6 * 9.0 / 11.0, 3.2, TILE, peak=1.0)


@piece("RiverOffices")
def river_offices():
    """Very wide county offices on a river bank: two long wings of pale stone, a middle that curves back in an arc behind a row of tall columns, and steep brown
    tile roofs with chimneys and a slim spire."""
    p = lib.Prop("GB_RiverOffices_01")
    for s in SIDES:
        office_wing(p, s)
    curved_middle(p)
    return p


def curved_middle(p):
    """The hollow middle of the offices: an arc of windows behind columns two storeys high, on a plain foot with arches."""
    n, r, mid = 14, 60.0, -46.0

    def arc(k, extra=0.0):
        a = radians(90.0 + 43.0 - 86.0 * k / n)
        return (r + extra) * cos(a), mid + (r + extra) * sin(a)
    front = [arc(k) for k in range(n + 1)]
    edge = front[0][1]
    front[0], front[-1] = (-41.5, edge), (41.5, edge)
    body = Block(p, [*front, (41.5, 19.0), (-41.5, 19.0)])
    for side in body.sides:
        if side.wide > 40.0:
            hall_windows(side, 17, 1.4, [(41.5, 6.0, 6.2)])
            doorway(side, 41.5, 4.6, 5.0, WOOD, 3, 0.3)
            continue
        side.wall(PALE, 0.0, 27.0)
        if side.wide > 9.0:
            continue                                                         # against the wings
        u = side.wide / 2
        arched(side, GREY, u, 1.5, (0.0, 3.0), NEAR, 7, False)
        doorway(side, u, 2.2, 3.2, WOOD, 2, 0.3)
        for low, high in ((6.8, 9.6), (11.4, 15.0), (16.6, 20.0), (21.4, 23.8)):
            side.pane((u - 0.85, u + 0.85), (low, high), NEAR)
    for k in range(1, n):
        x, y = arc(k, -1.9)
        lib.lathe(p, PALE, [(5.8, 0.85), (20.6, 0.72)], centre=(x, y), n=8)
    for low, high, out in ((4.9, 5.9, 3.0), (20.5, 21.3, 3.0)):
        arc_shelf(p, [arc(k) for k in range(n + 1)], [arc(k, -out) for k in range(n + 1)], (low, high))
    body.cornice(PALE, 25.0, 1.9, 1.3)                                       # a hand lower than the roofs of the wings, which it runs into
    arc_lid(body, LEAD, 26.9, n)
    roof = Block(p, rect(78.0, 7.6, 0.0, 15.2))
    for side in roof.sides:
        side.wall(PALE, 26.8, 27.6)
    mansard(roof, TILE, 27.5, 7.0, 3.0)
    spire(p, PALE, (0.0, 15.2), [(34.0, 2.2), (41.0, 2.0), (41.0, 2.5), (42.0, 2.5)], 8)
    spire(p, LEAD, (0.0, 15.2), [(41.9, 2.2), (45.0, 1.2), (54.0, 0.0)], 8)


def arc_shelf(p, wall, lip, up):
    """A level shelf between two arcs of points."""
    low, high = up
    rows = [[(*a, low), (*b, low), (*b, high), (*a, high)] for a, b in zip(wall, lip)]
    lib.skin(p, PALE, rows)


if __name__ == "__main__":
    lib.run(PIECES, "City")
