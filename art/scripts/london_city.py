"""Buildings of the old middle of London, each after the kind and size of a real one with details of its own, as shells for the view from a window.

Run:  blender --python art/scripts/london_city.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/london-corners.md. No real name, statue or advertisement:
the panels of the sign corner are blank.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import BLACK, DARK, GOLD, GREY, SLATE, STEEL, Block, bays, rect
from landmark_kit import (FAR, NEAR, arc_lid, arched, cap, circle, colonnade, columns, dial, dome, dome_ribs, doorway, dotted, drum, mansard, ribs, spire, tapered)

PIECES, piece = lib.registry()
STONE, LEAD, WOOD = "linen", "siding_grey", "dark_brown"
SIDES = (-1, 1)


# ===== The great domed church =====================================================================================

def west_tower(p, s):
    """A front tower of the cathedral: a square foot, a belfry with an opening a side, a round stage and a small ribbed dome."""
    at = (s * 22.0, -69.0)
    foot = Block(p, rect(13.0, 15.0, *at))
    for side in foot.sides:
        rows = [(6.0, 13.0), (21.0, 28.0)] if side.n.y < 0.5 and side.n.x * s > -0.5 else []
        dotted(side, STONE, (0.0, 38.0), columns(side, 1, 0.26, 3.0), rows, FAR)
        for u in (1.0, side.wide - 1.0):
            side.slab(STONE, (u - 0.8, u + 0.8), (0.0, 33.0), 0.5, 0.0, "lr")
    foot.ledge(STONE, 16.4, 1.3, 1.0)
    foot.cornice(STONE, 33.0, 1.6, 1.3)
    foot.lid(LEAD, 38.0)
    bell = Block(p, rect(10.4, 10.4, *at))
    for side in bell.sides:
        side.wall(STONE, 37.9, 51.0)
        arched(side, GREY, 5.2, 1.7, (40.5, 46.0), FAR, 7)
        for u in (1.3, 9.1):
            side.slab(STONE, (u - 0.7, u + 0.7), (39.0, 49.0), 0.8, 0.0, "lr")
        side.slab(STONE, (-0.4, 10.8), (38.0, 39.1), 1.5, 0.0, "lrt")
    bell.cornice(STONE, 48.9, 2.1, 1.7)
    bell.lid(LEAD, 51.0)
    drum(p, STONE, at, 4.0, (50.9, 57.5), 8, (52.2, 56.2), 0.44, FAR, 0.35)
    Block(p, circle(4.0, 8, *at)).ledge(STONE, 56.7, 0.9, 0.8)
    dome(p, LEAD, at, 57.5, 4.2, 5.4, 8, 0.8, 4)
    spire(p, GOLD, at, [(62.8, 0.7), (64.2, 0.6), (67.0, 0.0)], 6)


def church_windows(side, n, clear):
    """Two rows of windows along a wall of the church, arched below; `clear` tells from a point on the wall whether something stands in front of it."""
    for a, b in columns(side, n, 0.3, 1.5):
        if not clear(side.at((a + b) / 2, 0.0)):
            continue
        arched(side, GREY, (a + b) / 2, (b - a) / 2, (5.4, 13.0), FAR, 6)
        side.pane((a + 0.3, b - 0.3), (21.0, 28.0), FAR)


def church_block(p, size, y, top, ridge):
    """One of the two crossing bodies of the church: plain walls with a band and a cornice, and a low roof inside the edge."""
    block = Block(p, rect(*size, 0.0, y))
    for side in block.sides:
        side.wall(STONE, 0.0, 33.0)
    block.ledge(STONE, 16.4, 1.3, 0.9)
    block.cornice(STONE, 31.4, top - 31.4, 1.3)
    block.lid(LEAD, top)
    kit.gable_roof(p, LEAD, ridge[0], 32.9, 4.0, 0.0, ridge[1], 0.2, STONE, centre=(0.0, y), ends=0.0)
    return block


def church_body(p):
    """The long body of the cathedral with its arms, two storeys high all round, and the round end."""
    nave = church_block(p, (37.0, 140.0), 3.0, 33.0, ((14.0, 139.0), "y"))
    for side in nave.sides[1::2]:
        church_windows(side, 14, lambda q: abs(q.y - 14.0) >= 16.0 and q.y >= -60.0)
    arms = church_block(p, (75.0, 26.0), 14.0, 33.12, ((74.0, 12.0), "x"))   # a hand higher, or their edge lies in the roof of the nave
    for side in arms.sides[::2]:
        church_windows(side, 10, lambda q: abs(q.x) >= 21.0)
    for side in arms.sides[1::2]:
        church_windows(side, 2, lambda q: True)
    for s in SIDES:
        arm_porch(p, s)
    lib.lathe(p, STONE, [(0.0, 10.0), (31.0, 10.0), (31.0, 11.0), (32.4, 11.0), (32.8, 10.0)], centre=(0.0, 72.5), n=16, phase=pi / 16)
    apse = Block(p, circle(10.0, 16, 0.0, 72.5))
    for k in (5, 7, 9):
        side = apse.sides[k]
        side.pane((side.wide / 2 - 1.1, side.wide / 2 + 1.1), (21.0, 28.0), FAR)


def arm_porch(p, s):
    """The round porch of six columns at the end of an arm of the church, with a door up four steps."""
    x = s * 37.5
    lib.lathe(p, STONE, [(0.0, 7.4), (1.6, 7.4)], centre=(x, 14.0), n=12, phase=pi / 12)
    lib.lathe(p, STONE, [(14.0, 7.2), (16.6, 7.2), (18.6, 3.0)], centre=(x, 14.0), n=12, phase=pi / 12)
    for k in range(6):
        a = radians(-75.0 + 30.0 * k) + (0.0 if s > 0 else pi)
        lib.lathe(p, STONE, [(1.5, 0.7), (14.1, 0.6)], centre=(x + 6.2 * cos(a), 14.0 + 6.2 * sin(a)), n=6)
    end = Block(p, rect(75.0, 26.0, 0.0, 14.0)).sides[1 if s > 0 else 3]
    doorway(end, 13.0, 3.6, 9.0, WOOD, 2, 0.3, 1.6, FAR)
    kit.steps(end, STONE, (10.9, 15.1), 4, 0.4, 0.5, 7.1)


def church_front(p):
    """The west front: a porch of two rows of six columns under a gable, doors behind it, and a wide flight of steps."""
    front = Block(p, rect(31.0, 4.2, 0.0, -69.9))
    for side in front.sides:
        side.wall(STONE, 0.0, 33.0)
    front.lid(LEAD, 32.9)
    face = front.sides[0]
    for u, wide, high in ((5.43, 2.6, 9.0), (15.5, 3.2, 12.0), (25.57, 2.6, 9.0)):
        doorway(face, u, wide, high, WOOD, 2, 0.3, 2.4, FAR)
    for u in (5.43, 15.5, 25.57):
        arched(face, GREY, u, 1.5, (20.6, 26.0), FAR, 7)
    for low, high, rim in ((2.4, 15.4, 18.2), (18.2, 30.6, 33.06)):
        for a, b in bays(0.4, 30.6, 6, 0.0):
            face.column(STONE, (a + b) / 2, (low, high), 0.85, 3.6, 6)
        face.box(STONE, (-0.2, 31.2), (high, rim), 4.9, -0.1)
    face.gable(STONE, (-0.6, 31.6), 33.06, 7.0, 5.2, -6.0)
    kit.steps(face, STONE, (-2.5, 33.5), 6, 0.4, 0.6, 5.4)
    face.box(STONE, (-2.5, 33.5), (0.0, 2.4), 5.42, -0.1)


@piece("ColumnDomeCathedral")
def column_dome_cathedral():
    """A very large church of 1710: a tall ribbed lead dome over a ring of columns, a front with two rows of columns between two towers, and pale stone walls two
    storeys high."""
    p = lib.Prop("GB_ColumnDomeCathedral_01")
    church_body(p)
    church_front(p)
    for s in SIDES:
        west_tower(p, s)
    at = (0.0, 14.0)
    lib.lathe(p, STONE, [(32.8, 20.8), (44.0, 20.8), (44.0, 21.4), (45.4, 21.4)], centre=at, n=20, phase=pi / 20)
    drum(p, STONE, at, 16.0, (45.3, 62.0), 20, (48.5, 57.0), 0.42, FAR, 0.0)
    for k in range(20):
        a = 2 * pi * k / 20
        lib.lathe(p, STONE, [(45.3, 0.72), (58.6, 0.62)], centre=(19.4 * sin(a), at[1] + 19.4 * cos(a)), n=6)
    lib.lathe(p, STONE, [(58.5, 15.9), (58.5, 20.6), (61.0, 20.6), (61.0, 15.9)], centre=at, n=20, phase=pi / 20)
    drum(p, STONE, at, 15.4, (60.9, 69.6), 20, (63.0, 66.8), 0.36, FAR, 0.3)
    Block(p, circle(15.4, 20, *at)).ledge(STONE, 68.2, 1.4, 1.1)
    rings = dome(p, LEAD, at, 69.6, 15.6, 22.5, 20, 0.66, 5, 0.2)
    dome_ribs(p, STONE, at, rings, 10, 0.4, 0.35)
    lib.lathe(p, STONE, [(91.9, 4.4), (93.0, 4.4)], centre=at, n=8, phase=pi / 8)
    drum(p, STONE, at, 2.7, (92.9, 100.0), 8, (94.2, 98.6), 0.5, FAR, 0.3)
    Block(p, circle(2.7, 8, *at)).ledge(STONE, 99.2, 0.8, 0.7)
    spire(p, LEAD, at, [(99.9, 2.8), (103.0, 1.6), (105.0, 0.7)], 8)
    spire(p, GOLD, at, [(104.9, 0.9), (106.4, 0.9), (111.0, 0.0)], 8)
    return p


# ===== The bank crossing ==========================================================================================

@piece("EightColumnHall")
def eight_column_hall():
    """A stone hall of 1844 that widens to the back: eight very large columns under a plain gable at the front, round arches along both sides, and a low round
    clock tower at the far end."""
    p = lib.Prop("GB_EightColumnHall_01")
    front, back, y0, y1, top = 17.0, 26.0, -37.0, 47.0, 22.0
    body = Block(p, [(-front, y0), (front, y0), (back, y1), (-back, y1)])
    for k, side in enumerate(body.sides):
        side.wall(STONE, 0.0, top)
        if k == 0:
            continue
        for a, b in columns(side, round(side.wide / 7.2), 0.5, 2.6):
            u = (a + b) / 2
            if k == 2 and abs(u - side.wide / 2) < 4.0:
                continue
            arched(side, GREY, u, 1.9, (0.8, 6.0), NEAR, 8)
            side.pane((u - 1.1, u + 1.1), (11.6, 16.8), NEAR)
        for a, b in columns(side, round(side.wide / 7.2) - 1, 0.0, 2.6 + 3.5):
            side.slab(STONE, (a - 0.6, a + 0.6), (9.8, 19.6), 0.5, 0.0, "lr")
    body.ledge(STONE, 8.9, 1.0, 0.7)
    body.cornice(STONE, 19.6, 1.6, 1.3)
    cap(body, STONE, top + 0.9, 0.9, LEAD, 0.1)
    face = body.sides[0]
    for u, wide, high in ((8.8, 1.9, 7.6), (17.0, 2.0, 7.6), (25.2, 1.9, 7.6)):
        arched(face, GREY, u, wide / 2 + 0.1, (1.8, high), NEAR, 8, False)
        doorway(face, u, wide, high, WOOD, 2, 0.3, 1.8)
    for a, b in bays(0.6, 33.4, 8, 0.0):
        face.column(STONE, (a + b) / 2, (1.8, 18.2), 1.05, 6.2, 10)
    face.box(STONE, (-0.2, 34.2), (18.2, 22.0), 7.8, -0.1)
    face.gable(STONE, (-0.8, 34.8), 22.0, 7.6, 8.3, -6.0)
    face.box(STONE, (-1.0, 35.0), (0.0, 1.8), 8.0, -0.1)
    kit.steps(face, STONE, (-1.0, 35.0), 6, 0.3, 0.4, 8.0)
    doorway(body.sides[2], body.sides[2].wide / 2, 4.0, 6.6, WOOD, 2, 0.3)
    hall_clock(p, (0.0, 37.0), top)
    return p


def hall_clock(p, at, top):
    """The clock tower of the hall: a square foot with a dial to each side and a round temple with a small dome on it."""
    foot = Block(p, rect(8.0, 8.0, *at))
    for side in foot.sides:
        side.wall(STONE, top, 33.0)
        dial(side, 4.0, 28.6, 2.0, 0.12)
    foot.cornice(STONE, 31.6, 1.4, 0.9)
    foot.lid(LEAD, 33.0)
    colonnade(p, STONE, at, 32.9, 2.9, 7.0)
    dome(p, LEAD, at, 39.8, 3.3, 3.2, 8, 0.8, 4)
    spire(p, GOLD, at, [(42.9, 0.4), (46.0, 0.0)], 6)


def niche_wall(side, front):
    """One side of the bank's outer wall: blank arched niches, with a pair of columns round each at the front and flat piers elsewhere."""
    side.wall(STONE, 0.0, 10.4)
    for a, b in bays(4.0, side.wide - 4.0, round(side.wide / 9.0), 3.4):
        u = (a + b) / 2
        if front and abs(u - 54.0) < 12.0:                                   # the gate
            continue
        arched(side, LEAD, u, 1.6, (2.0, 5.4), 0.06, 8, False)
        for x in (a - 1.1, b + 1.1):
            if front:
                side.column(STONE, x, (1.2, 8.4), 0.45, 0.62, 6)
            else:
                side.slab(STONE, (x - 0.5, x + 0.5), (1.1, 8.4), 0.45, 0.0, "lr")
    side.slab(STONE, (0.0, side.wide), (0.0, 1.2), 1.3, 0.0, "t")


@piece("BlindWallBank")
def blind_wall_bank():
    """A bank that fills its block: one storey of stone wall all round with columns and no windows at all, and a high stone block that stands three rows of windows and a roof above it, well
    back inside it."""
    p = lib.Prop("GB_BlindWallBank_01")
    wall = Block(p, rect(108.0, 98.0))
    for k, side in enumerate(wall.sides):
        niche_wall(side, k == 0)
    wall.ledge(STONE, 0.0, 1.1, 1.3)
    wall.cornice(STONE, 8.4, 2.0, 1.4)
    wall.lid(LEAD, 9.8, -0.6)
    wall.ring(STONE, [(0.0, 10.4), (-0.6, 10.4), (-0.6, 9.8)])
    face = wall.sides[0]
    face.box(STONE, (43.0, 65.0), (0.0, 11.6), 2.2, -2.0)
    gate = Block(p, rect(22.0, 4.2, 0.0, -49.1)).sides[0]
    for u in (4.2, 11.0, 17.8):
        arched(gate, GREY, u, 1.9, (0.0, 4.6), 0.06, 8, False)
        doorway(gate, u, 2.8, 4.8, WOOD, 2, 0.2, gap=0.06)
    for u in (1.2, 7.6, 14.4, 20.8):
        gate.column(STONE, u, (0.0, 9.6), 0.7, 0.9, 8)
    gate.box(STONE, (-0.3, 22.3), (9.6, 11.6), 1.9, -0.1)
    inner_block(p)
    return p


def inner_block(p):
    """The high block inside the bank's wall, with a porch of columns in the middle of its front and a steep slate roof."""
    block = Block(p, rect(82.0, 70.0))
    for side in block.sides:
        n = round(side.wide / 4.1)
        rows = [(10.8, 12.8), (14.2, 16.6), (17.8, 20.0)]
        dotted(side, STONE, (9.7, 23.0), columns(side, n, 0.36, 1.6), rows, 0.06, [(41.0, 26.0, 30.0)] if side is block.sides[0] else [])
    block.cornice(STONE, 21.4, 1.6, 1.2)
    mansard(block, SLATE, 23.0, 3.4, 3.4)
    porch = Block(p, rect(26.0, 5.0, 0.0, -36.0))
    for side in porch.sides:
        side.wall(STONE, 9.7, 24.0)
    face = porch.sides[0]
    for a, b in bays(1.0, 25.0, 7, 1.7):
        for row in ((11.0, 13.6), (15.0, 18.6)):
            face.pane((a, b), row, 0.06)
    for k in range(8):
        face.column(STONE, 1.0 + 24.0 * k / 7, (9.8, 20.4), 0.55, 1.1, 8)
    face.box(STONE, (-0.3, 26.3), (20.4, 22.6), 1.9, -0.1)
    porch.lid(STONE, 24.0)
    face.gable(STONE, (-0.3, 26.3), 22.6, 4.4, 1.9, -6.0)
    for a, _ in bays(4.0, 78.0, 9, 0.0):
        if abs(a - 41.0) > 15.0:
            kit.dormer(block.sides[0], STONE, a, 23.5, (1.8, 2.0), 0.5, 2.4, SLATE)


# ===== The round crossing with the signs ==========================================================================

QUADRANT_ROWS = [(7.6, 10.4), (11.8, 14.4), (15.8, 17.8)]


def quadrant_bay(side, top):
    """One flat part of the hollow front: an arch with a shop door, and a window in each storey over it."""
    u = side.wide / 2
    side.wall(STONE, 0.0, top)
    arched(side, GREY, u, 1.75, (0.0, 3.6), 0.06, 8, False)
    doorway(side, u, 2.9, 3.8, WOOD, 2, 0.2, gap=0.06)
    for row in QUADRANT_ROWS:
        side.pane((u - 0.95, u + 0.95), row, 0.06)


@piece("QuadrantCorner")
def quadrant_corner():
    """A pale stone block of 1924 whose front bends inwards round a crossing: arches with shops below, columns up two storeys between the windows, and one
    row of dormers in a steep slate roof."""
    p = lib.Prop("GB_QuadrantCorner_01")
    n, r, centre = 9, 48.0, -56.0

    def arc(k):
        a = radians(90.0 + 27.0 - 54.0 * k / n)
        return r * cos(a), centre + r * sin(a)
    front = [arc(k) for k in range(n + 1)]
    edge, half = front[0][1], front[-1][0]
    body = Block(p, [*front, (half, edge + 15.0), (-half, edge + 15.0)])
    top = 20.6
    for side in body.sides[:n]:
        quadrant_bay(side, top)
    for side in body.sides[n:]:
        long = side.wide > 30.0
        doors = [(side.wide / 2, 3.0, 4.6)] if long else []
        dotted(side, STONE, (0.0, top), columns(side, 11 if long else 3, 0.36, 1.2), [(1.2, 4.4), *QUADRANT_ROWS], 0.06, doors)
    doorway(body.sides[n + 1], body.sides[n + 1].wide / 2, 2.0, 3.0, WOOD, 1, 0.2, gap=0.06)
    for k in range(1, n):
        x, y = arc(k)
        long = (x * x + (y - centre) ** 2) ** 0.5
        ux, uy = -x / long, (centre - y) / long
        lib.lathe(p, STONE, [(6.8, 0.5), (14.9, 0.42)], centre=(x + ux * 0.75, y + uy * 0.75), n=8)
    body.ring(STONE, [(0.0, 5.9), (1.4, 5.9), (1.4, 6.8), (0.0, 6.8)])
    body.ring(STONE, [(0.0, 14.8), (1.4, 14.8), (1.4, 15.5), (0.0, 15.5)])
    body.cornice(STONE, top - 1.4, 1.4, 1.2)
    body.ring(SLATE, [(0.0, top), (-1.9, top + 5.4)])                       # no further in: the slopes of the end bays would cross
    arc_lid(body, LEAD, top + 5.4, n, -1.9)
    for side in body.sides:
        if side in (body.sides[0], body.sides[n - 1]):                       # the hips are here
            continue
        spots = [side.wide / 2] if side.wide < 10.0 else [(a + b) / 2 for a, b in bays(3.0, side.wide - 3.0, round(side.wide / 5.5), 0.0)]
        for u in spots:
            kit.dormer(side, STONE, u, top + 0.7, (1.5, 2.0), 0.7 * 1.9 / 5.4, 1.4, SLATE, peak=0.6)
    for s in SIDES:
        lib.block(p, STONE, (s * (half - 4.4) - 1.0, edge + 6.0, top + 4.0), (s * (half - 4.4) + 1.0, edge + 9.0, top + 7.6))
    return p


def theater_windows(side, n, free, door):
    """Shop windows, a row of plain windows and a row of arched ones, n across except at the places in `free`; no shop window at `door`."""
    for j, (a, b) in enumerate(bays(1.0, side.wide - 1.0, n, 2.2)):
        if j in free:
            continue
        if j != door:
            side.pane((a - 0.7, b + 0.7), (0.6, 3.6), 0.06)
        side.pane((a, b), (6.6, 9.6), 0.06)
        arched(side, GREY, (a + b) / 2, 1.1, (11.0, 13.2), 0.05, 7, False)
        side.pane((a + 0.25, b - 0.25), (11.4, 13.2), 0.1)


def theater_columns(side, n, free):
    """Columns two storeys high between the windows, on a ledge over the shops and under a beam."""
    for j in range(n + 1):
        if j not in free:
            side.column(STONE, 1.0 + (side.wide - 2.0) * j / n, (5.4, 15.0), 0.5, 0.7, 8)
    for v0, v1 in ((4.2, 5.4), (15.0, 16.4)):
        side.slab(STONE, (-0.1, side.wide + 0.1), (v0, v1), 1.5)


def theater_arch(p, face):
    """The middle bay of the front: a wide arch full of glass between two columns, under a plain gable."""
    face.box(STONE, (11.3, 26.7), (5.4, 18.8), 1.2, -1.0)
    bay = Block(p, rect(15.4, 2.2, 0.0, -13.1)).sides[0]
    arched(bay, GREY, 7.7, 5.0, (6.2, 9.4), 0.06, 12, False)
    for a, b in bays(3.2, 12.2, 5, 1.5):
        high = 9.4 + (max(0.0, 4.6 ** 2 - max(abs(a - 7.7), abs(b - 7.7)) ** 2)) ** 0.5
        bay.pane((a, b), (6.6, high - 0.3), 0.12)
    for u in (1.0, 14.4):
        bay.column(STONE, u, (5.4, 15.0), 0.55, 0.8, 8)
    bay.box(STONE, (-0.3, 15.7), (15.0, 18.8), 1.5, -0.1)
    bay.gable(STONE, (-0.5, 15.9), 18.8, 3.4, 1.7, -3.0)


@piece("ColumnTheater")
def column_theater():
    """A theater of 1885 on a corner of its own: columns up two storeys round three sides, a wide arch with glass over the doors, a plain gable and stone urns
    along the top."""
    p = lib.Prop("GB_ColumnTheater_01")
    body = Block(p, rect(38.0, 27.0, 0.0, 0.5))
    face, top = body.sides[0], 18.6
    for k, side in enumerate(body.sides):
        side.wall(STONE, 0.0, top)
        n = 7 if side.wide > 30.0 else 5
        free = (2, 3, 4) if k == 0 else ()                                   # the middle bay of the front stands here
        theater_windows(side, n, free, 3 if k == 2 else None)
        if k != 2:
            theater_columns(side, n, free[1:])
    back = body.sides[2]
    doorway(back, back.wide / 2, 2.4, 3.2, WOOD, 2, 0.2, gap=0.06)
    body.cornice(STONE, 16.4, 1.4, 1.7)
    cap(body, STONE, top + 0.9, 0.9, LEAD, 0.1)
    theater_arch(p, face)
    for u in (14.0, 19.0, 24.0):
        doorway(face, u, 3.6, 3.7, WOOD, 3, 0.2, gap=0.06)
    face.box(DARK, (11.3, 26.7), (4.0, 4.9), 3.2, 0.0)
    for k, side in zip((0, 1, 3), (body.sides[0], body.sides[1], body.sides[3])):
        spots = (1.0, side.wide * 0.2, side.wide * 0.8, side.wide - 1.0)
        for u in {0: spots, 1: spots[1:], 3: spots[:3]}[k]:                  # the corners have one already
            at = side.at(u, 0.0, -0.6)
            lib.lathe(p, STONE, [(top + 0.6, 0.5), (top + 1.4, 0.5), (top + 1.5, 0.2), (top + 2.3, 0.55), (top + 2.9, 0.0)], centre=(at.x, at.y), n=6)
    return p


@piece("SignCorner")
def sign_corner():
    """A corner block whose round front is covered by blank black sign panels over a row of shops, with stone walls and windows on both sides."""
    p = lib.Prop("GB_SignCorner_01")
    n, r, centre, top = 9, 30.0, 14.0, 23.6

    def arc(k):
        a = radians(-90.0 - 46.0 + 92.0 * k / n)
        return r * cos(a), centre + r * sin(a)
    front = [arc(k) for k in range(n + 1)]
    half = front[-1][0]
    body = Block(p, [*front, (half, 16.0), (-half, 16.0)])
    for k, side in enumerate(body.sides):
        u = side.wide / 2
        side.wall(STONE, 0.0, top)
        if side.wide < 10.0:
            sign_bay(side, k, n)
            continue
        cols = columns(side, round(side.wide / 3.6), 0.4, 1.0)
        for a, b in cols:
            if abs((a + b) / 2 - u) > 2.6 or side.wide < 30.0:
                side.pane((a - 0.4, b + 0.4), (0.7, 3.6), 0.06)
            for v in (6.4, 10.2, 14.0, 17.8):
                side.pane((a, b), (v, v + 2.3), 0.06)
        if side.wide > 30.0:
            doorway(side, u, 2.4, 3.2, WOOD, 2, 0.2, gap=0.06)
        side.slab(STONE, (0.0, side.wide), (4.4, 5.2), 0.5, 0.0, "tb")
    body.cornice(STONE, top - 1.4, 1.4, 0.9)
    cap(body, STONE, top + 0.9, 0.9, LEAD, 0.1)
    hut = Block(p, rect(16.0, 8.0, 0.0, 6.0))
    for side in hut.sides:
        side.wall(STONE, top, top + 3.4)
    cap(hut, STONE, top + 3.6, 0.6, LEAD, 0.2)
    return p


def sign_bay(side, k, n):
    """One flat part of the round front: glass and a door at the street, and three sign panels one over the other."""
    wide, u = side.wide, side.wide / 2
    if k in (1, 4, 7):
        doorway(side, u, 2.4, 3.7, STEEL, 2, 0.2, gap=0.06)
    else:
        side.pane((0.4, wide - 0.4), (0.6, 3.6), 0.06)
    side.slab(DARK, (-0.15, wide + 0.15), (4.2, 5.2), 1.6, 0.0, "lrtb")
    rim = (0.3 if k == 0 else 0.0, wide - (0.3 if k == n - 1 else 0.0))
    side.slab("metal_galv", (0.0, wide), (5.6, 21.8), 0.5, 0.0, "lrtb")
    for low, high in ((5.9, 9.4), (9.7, 15.6), (15.9, 21.5)):
        side.quad(BLACK, rim, (low, high), 0.56)


# ===== The tall rounded tower =====================================================================================

@piece("TwelveSideTower")
def twelve_side_tower():
    """A tall office tower with twelve flat sides, widest at the street and drawn in as it goes up, with straight pale ribs on its corners and a top of two
    smaller drums that stand back one behind the other."""
    p = lib.Prop("GB_TwelveSideTower_01")
    levels = [(0.0, 27.0), (8.0, 27.0), (62.0, 26.0), (108.0, 23.0), (142.0, 18.6)]
    n, glass, rim = 12, "fabric_blue", "paint_white"
    plans = [circle(r, n) for _, r in levels]
    foot = Block(p, plans[0])
    for k, side in enumerate(foot.sides):
        side.wall(glass, 0.0, 8.0)
        if k % 3 == 2:                                                       # front, back and both sides
            doorway(side, side.wide / 2, 5.0, 4.4, STEEL, 3, 0.4, gap=FAR)
        else:
            for across in columns(side, 3, 0.8, 0.9):
                side.pane(across, (0.8, 6.8), FAR)
    foot.ledge(rim, 7.4, 0.9, 1.0)
    for j, storeys in ((1, 9), (2, 8), (3, 6)):
        (z0, _), (z1, _) = levels[j], levels[j + 1]
        step = (z1 - z0) / storeys
        rows = [(z0 + step * i + 0.9, z0 + step * (i + 1) - 0.5) for i in range(storeys)]
        tapered(p, glass, (plans[j], plans[j + 1]), (z0, z1), rows, 3, 0.82)
    for j in range(len(levels) - 1):
        ribs(p, rim, (plans[j], plans[j + 1]), (levels[j][0], levels[j + 1][0]), 0.7, 0.7)
    cap(Block(p, plans[-1]), rim, 143.4, 1.6, LEAD, 0.8)
    for r, low, high in ((14.6, 142.0, 161.0), (9.8, 160.0, 180.0)):
        plan = circle(r, n)
        rows = [(low + 2.0 + 4.0 * i, low + 5.0 + 4.0 * i) for i in range(4)]
        tapered(p, glass, (plan, plan), (low, high - 1.0), rows, 2, 0.8)
        ribs(p, rim, (plan, plan), (low, high - 1.0), 0.5, 0.5)
        cap(Block(p, plan), rim, high, 1.4, LEAD, 0.6)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
