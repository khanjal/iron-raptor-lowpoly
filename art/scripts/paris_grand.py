"""The great monuments seen from real corners of Paris, each after the kind and size of a real one with details of its own, as shells for the view from a window.

Run:  blender --python art/scripts/paris_grand.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/paris-corners.md. No real name, no statue, no inscription.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import DARK, GOLD, GREY, SLATE, Block, bays, rect, storeys
from landmark_kit import (FAR, NEAR, arch_wall, arched, circle, columns, disc, dome, dome_ribs, doorway, dotted, drum, mansard, spire)

PIECES, piece = lib.registry()
STONE, PALE, WHITE, COPPER, LEAD = "linen", "paint_white", "enamel_white", "siding_green", "siding_grey"
WOOD, GLAZING = "dark_brown", "book_blue"
SIDES = (-1, 1)


# ===== The opera ==================================================================================================

def loggia(front):
    """The street front of the opera: seven arches below, big single columns between seven windows above, and a deep attic."""
    wide = front.wide
    for a, b in bays(0.0, wide, 7, 0.0):
        u = (a + b) / 2
        arched(front, GREY, u, 2.3, (1.2, 6.0), NEAR, 7, False)
        doorway(front, u, 3.4, 5.2, WOOD, 2, 0.3, 1.2)
        front.slab("rust_dark", (u - 2.4, u + 2.4), (11.0, 19.0), 0.2)
        front.pane((u - 1.7, u + 1.7), (11.4, 18.4), 0.35)
    for k in range(8):
        front.column(WHITE, wide * k / 7 * 0.97 + wide * 0.015, (10.6, 20.4), 0.85, 1.3, 10)
    front.box(STONE, (-0.2, wide + 0.2), (9.4, 10.6), 2.4, -0.1)
    front.box(STONE, (-0.2, wide + 0.2), (20.4, 22.4), 2.5, -0.1)
    for a, b in bays(0.0, wide, 7, 3.0):
        front.slab(GOLD, (a, b), (23.2, 25.0), 0.25)
    kit.steps(front, STONE, (-3.0, wide + 3.0), 4, 0.3, 0.6)


def opera_pavilion(p, s):
    """An end of the opera's front, with a small copper dome."""
    wing = Block(p, rect(13.0, 36.0, s * 28.5, -59.0))
    for side in wing.sides:
        n = 1 if side.wide < 20 else 4
        dotted(side, STONE, (0.0, 27.6), columns(side, n, 0.3, 1.5), [(1.6, 6.4), (11.4, 18.4)], NEAR)
    wing.ledge(STONE, 9.4, 1.2, 0.8)
    wing.cornice(STONE, 20.4, 2.0, 1.2)
    wing.cornice(STONE, 26.2, 1.4, 1.2)
    wing.lid(COPPER, 27.6)
    wing.sides[0].slab(GOLD, (5.0, 8.0), (23.2, 25.0), 0.25)
    lib.lathe(p, STONE, [(27.5, 4.6), (29.4, 4.6)], centre=(s * 28.5, -70.0), n=8, phase=pi / 8)
    dome(p, COPPER, (s * 28.5, -70.0), 29.3, 4.3, 4.6, 8)
    lib.lathe(p, GOLD, [(33.7, 0.7), (35.0, 0.9), (36.6, 0.0)], centre=(s * 28.5, -70.0), n=6)


def opera_back(p):
    """The high gabled stage house and the offices behind it, with the door of the people who work there."""
    stage = Block(p, rect(52.0, 30.0, 0.0, 26.0))
    for side in stage.sides:
        dotted(side, STONE, (0.0, 42.0), columns(side, 6, 0.3, 3.0) if side.n.x else [], [(1.6, 6.4), (11.4, 18.4), (33.0, 37.0)], NEAR)
    stage.cornice(STONE, 40.6, 1.4, 1.0)
    kit.gable_roof(p, COPPER, (52.0, 30.0), 42.0, 13.4, 0.6, "y", 0.5, STONE, centre=(0.0, 26.0))
    offices = Block(p, rect(60.0, 36.0, 0.0, 59.0))
    for side in offices.sides:
        doors = [(30.0, 4.0, 6.0)] if side is offices.sides[2] else []
        n = round(side.wide / 6) if side is not offices.sides[0] else 0      # the front is against the stage
        dotted(side, STONE, (0.0, 24.0), columns(side, n, 0.34, 1.5) if n else [], storeys(0.0, 4, 5.8, 1.6, 3.0), NEAR, doors)
    doorway(offices.sides[2], 30.0, 3.6, 5.6, WOOD, 2, 0.3)
    offices.cornice(STONE, 23.0, 1.0, 0.9)
    mansard(offices, LEAD, 24.0, 6.0, 5.0)


@piece("OperaPalace")
def opera_palace():
    """A palace of a theater of 1875: a front of arches and tall columns between two pavilions with small copper domes, a wide low dome over the hall, and the
    high gabled roof of the stage behind."""
    p = lib.Prop("GB_OperaPalace_01")
    middle = Block(p, rect(44.0, 34.0, 0.0, -58.0))
    for side in middle.sides:
        side.wall(STONE, 0.0, 26.4)
    loggia(middle.sides[0])
    middle.cornice(STONE, 25.0, 1.4, 1.4)
    middle.lid(COPPER, 26.4)
    for s in SIDES:
        opera_pavilion(p, s)
    hall = Block(p, rect(60.0, 52.0, 0.0, -15.0))
    for side in hall.sides:
        dotted(side, STONE, (0.0, 30.0), columns(side, 9, 0.34, 2.0), [(1.6, 6.4), (11.4, 18.4), (22.0, 25.6)] if side.n.x else [], NEAR)
    hall.ledge(STONE, 9.4, 1.0, 0.6)
    hall.cornice(STONE, 28.6, 1.4, 1.2)
    hall.lid(LEAD, 30.0)
    drum(p, STONE, (0.0, -18.0), 17.0, (29.9, 35.0), 16, (31.0, 34.0), 0.4)
    rings = dome(p, COPPER, (0.0, -18.0), 34.9, 17.6, 9.5, 16)
    dome_ribs(p, GOLD, (0.0, -18.0), rings, 16, 0.25, 0.2)
    lib.lathe(p, GOLD, [(44.2, 2.4), (47.0, 2.2), (49.0, 1.0), (51.0, 0.0)], centre=(0.0, -18.0), n=8)
    opera_back(p)
    return p


# ===== The arch ===================================================================================================

@piece("TriumphArch")
def triumph_arch():
    """A very large stone arch on a round square: one tall vault front to back, two lower ones from side to side, plain sunk panels and a heavy flat top."""
    p = lib.Prop("GB_TriumphArch_01")
    big, small, half, deep = 7.3, 4.2, 22.4, 11.1
    low, mid = 14.4, 22.0
    for s in SIDES:
        x0, x1 = sorted((s * big, s * half))
        for t in SIDES:
            y0, y1 = sorted((t * small, t * deep))
            lib.block(p, STONE, (x0, y0, 0.0), (x1, y1, low))
        arch_wall(p, STONE, deep, (low, 20.0), small, (x0, x1), "x")
        lib.block(p, STONE, (x0, -deep, 20.0), (x1, deep, mid))
    arch_wall(p, STONE, half, (mid, 32.0), big, (-deep, deep), "y")
    body = Block(p, rect(half * 2, deep * 2))
    for side in body.sides:
        side.wall(STONE, 32.0, 46.0)
    body.cornice(STONE, 33.0, 2.2, 1.8)
    body.cornice(STONE, 44.0, 2.0, 1.6)
    body.parapet(STONE, 48.0, 1.5)
    for side in body.sides:
        side.wall(STONE, 46.0, 49.5)
    for side in body.sides[::2]:
        for u in (7.55, 37.25):                                              # a tall plain panel on each pier, and a smaller one over the arch's spring
            side.slab(PALE, (u - 4.6, u + 4.6), (5.0, 17.0), 0.35)
            side.slab(STONE, (u - 5.4, u + 5.4), (0.0, 4.0), 1.2)
            side.slab(PALE, (u - 4.6, u + 4.6), (24.0, 30.0), 0.35)
        for a, b in bays(0.0, side.wide, 13, 1.9):
            arched(side, PALE, (a + b) / 2, 0.95, (37.0, 40.5), 0.2, 6, False)
        side.slab(STONE, (half - 1.4, half + 1.4), (29.6, 33.0), 1.0)        # the key stone
    for side in body.sides[1::2]:
        for a, b in bays(0.0, side.wide, 6, 1.9):
            arched(side, PALE, (a + b) / 2, 0.95, (37.0, 40.5), 0.2, 6, False)
        side.slab(PALE, (6.0, 16.2), (23.6, 30.0), 0.35)
    return p


# ===== The cathedral ==============================================================================================

def cathedral_tower(p, s):
    """One of the two front towers: a portal, a pair of windows, a tall belfry with two slits a side, and a low slate cap between four pinnacles."""
    at = (s * 17.0, -56.0)
    tower = Block(p, rect(14.0, 15.0, *at))
    for side in tower.sides:
        side.wall(STONE, 0.0, 66.0)
        mid = side.wide / 2
        if s * side.n.x < 0.0:                                               # towards the other tower only the belfry is free
            rows = ((48.0, 60.0),)
        else:
            rows = ((23.0, 31.0), (48.0, 60.0))
        for v0, v1 in rows:
            for u in (mid - 2.5, mid + 2.5):
                arched(side, GREY, u, 1.5, (v0 - 0.4, v1), NEAR, 6)
        for u in (0.9, side.wide - 0.9):
            side.slab(STONE, (u - 0.9, u + 0.9), (0.0, 64.0), 0.9, 0.0, "lrt")
    portal(tower.sides[0], 7.0, 2.9, 7.0)
    for z, tall in ((18.0, 1.6), (35.5, 1.2), (43.5, 1.4), (64.0, 2.0)):
        tower.ledge(STONE, z, tall, 1.1)
    mansard(tower, SLATE, 66.0, 5.0, 5.5)
    for dx in SIDES:
        for dy in SIDES:
            spire(p, STONE, (at[0] + dx * 6.0, at[1] + dy * 6.5), [(65.9, 0.8), (69.0, 0.8), (73.0, 0.0)])


def portal(side, u, half, spring):
    """A deep pointed doorway, drawn as three arches one inside the other with a pair of doors."""
    for k, paint in enumerate((PALE, GREY, DARK)):
        r = half * (1.25 - 0.2 * k)
        arched(side, paint, u, r, (0.0, spring), 0.15 + 0.15 * k, 8, False)
    doorway(side, u, half * 1.5, spring * 0.86, WOOD, 2, 0.65)


@piece("TwinTowerCathedral")
def twin_tower_cathedral():
    """A Gothic cathedral on an island: two square towers over three portals with a large round window between them, a long slate roof with a slim spire over
    the crossing, side windows between buttresses and a round end."""
    p = lib.Prop("GB_TwinTowerCathedral_01")
    for s in SIDES:
        cathedral_tower(p, s)
    front = Block(p, rect(20.0, 13.0, 0.0, -56.0))
    face = front.sides[0]
    face.wall(STONE, 0.0, 45.0)
    front.sides[2].wall(STONE, 0.0, 45.0)
    front.lid(SLATE, 45.0)
    portal(face, 10.0, 3.4, 8.0)
    for z, tall in ((18.0, 1.6), (35.5, 1.2), (43.5, 1.4)):
        face.slab(STONE, (0.0, 20.0), (z, z + tall), 2.0, 0.0, "tb")
    disc(face, PALE, 10.0, 27.2, 6.4, 0.2, 20)
    disc(face, GLAZING, 10.0, 27.2, 5.4, 0.4, 20)
    for k in range(6):
        a = pi * k / 6
        du, dv = cos(a) * 5.4, sin(a) * 5.4
        face.beam(PALE, (10.0 - du, 27.2 - dv, 0.5), (10.0 + du, 27.2 + dv, 0.5), 0.2, 4)
    for a, b in bays(0.5, 19.5, 7, 1.5):
        face.pane((a, b), (37.4, 42.6), NEAR)
    nave = Block(p, rect(15.0, 84.0, 0.0, -8.0))
    for side in nave.sides[1::2]:
        side.wall(STONE, 0.0, 34.0)
        for u in storey_bays(side):
            arched(side, GREY, u, 1.7, (20.0, 28.0), NEAR, 6)
    nave.sides[2].wall(STONE, 0.0, 34.0)
    kit.gable_roof(p, SLATE, (15.0, 84.0), 34.0, 10.0, 0.5, "y", 0.3, STONE, centre=(0.0, -8.0), ends=0.1)
    crossing = Block(p, rect(46.0, 15.0, 0.0, 6.0))
    for side in crossing.sides:
        side.wall(STONE, 0.0, 34.0)
    for side in crossing.sides[1::2]:
        disc(side, PALE, 7.5, 23.0, 5.6, 0.2, 16)
        disc(side, GLAZING, 7.5, 23.0, 4.8, 0.4, 16)
        portal(side, 7.5, 2.4, 6.0)
    kit.gable_roof(p, SLATE, (46.0, 15.0), 34.0, 10.0, 0.5, "x", 0.3, STONE, centre=(0.0, 6.0), ends=0.1)
    spire(p, SLATE, (0.0, 6.0), [(41.0, 2.4), (52.0, 2.2), (54.0, 1.6), (96.0, 0.0)], 8)
    for s in SIDES:
        cathedral_aisle(p, s)
    round_end(p)
    return p


def round_end(p):
    """The round choir of the cathedral: a low ring of chapels with a window between buttresses, struts, and the high end of the nave behind."""
    for r, n, y, top, rows in ((19.0, 14, 43.0, 13.0, (3.0, 8.5)), (7.5, 12, 34.0, 34.0, (20.0, 28.0))):
        for side in Block(p, circle(r, n, 0.0, y)).sides:
            side.wall(STONE, 0.0, top)
            if side.n.y > 0.1:
                arched(side, GREY, side.wide / 2, 1.3, rows, NEAR, 6)
    lib.lathe(p, SLATE, [(12.9, 19.4), (16.0, 8.0)], centre=(0.0, 43.0), n=14)
    lib.lathe(p, SLATE, [(33.9, 8.0), (44.0, 0.0)], centre=(0.0, 34.0), n=12, phase=pi / 12)
    for k in range(1, 7):
        a = pi * k / 7                                                       # on the corners, between the windows
        ux, uy = cos(a), sin(a)
        lib.rod(p, STONE, (20.5 * ux, 43.0 + 20.5 * uy, 17.0), (7.0 * ux, 34.0 + 7.0 * uy, 30.0), 0.5, n=4)
        spire(p, STONE, (20.5 * ux, 43.0 + 20.5 * uy), [(0.0, 0.9), (18.0, 0.9), (22.0, 0.0)])


def storey_bays(side):
    """The middles of the side windows, clear of the crossing."""
    return [u for u in (4.0 + 6.9 * k for k in range(12)) if not any(abs(u - q) < 10.5 for q in ((56.0,) if side.n.x > 0 else (28.0,))) and 2.5 < u < side.wide - 2.5]


def cathedral_aisle(p, s):
    """The low side of the cathedral with its windows between buttresses, each with a pinnacle and a leaning strut up to the nave."""
    for y0, y1 in ((-48.5, -1.5), (13.5, 42.0)):
        aisle = Block(p, rect(16.0, y1 - y0, s * 15.0, (y0 + y1) / 2))
        outer = aisle.sides[1 if s > 0 else 3]
        outer.wall(STONE, 0.0, 13.0)
        n = round((y1 - y0) / 6.9)
        for a, b in bays(0.0, outer.wide, n, 2.8):
            arched(outer, GREY, (a + b) / 2, 1.4, (3.0, 8.5), NEAR, 6)
        aisle.ring(SLATE, [(0.0, 13.0), (-7.0, 16.5)])
        aisle.lid(SLATE, 16.5, -7.0)
        for k in range(n + 1):
            y = y0 + (y1 - y0) * k / n
            if y in (y0, y1):
                continue
            spire(p, STONE, (s * 23.7, y), [(0.0, 0.9), (18.0, 0.9), (22.0, 0.0)])
            lib.rod(p, STONE, (s * 23.6, y, 17.0), (s * 7.4, y, 29.5), 0.5, n=4)


# ===== Two domes ==================================================================================================

@piece("GoldRibChurch")
def gold_rib_church():
    """A square church of 1706 with two rows of columns on its front and a tall slate dome with eight gold ribs and a gold lantern."""
    p = lib.Prop("GB_GoldRibChurch_01")
    body = Block(p, rect(52.0, 50.0, 0.0, 1.0))
    front = body.sides[0]
    for side in body.sides:
        doors = [(26.0, 22.0, 30.0)] if side is front else []
        dotted(side, STONE, (0.0, 31.0), columns(side, 7, 0.26, 2.0), [(4.0, 10.0), (18.0, 25.0)], FAR, doors)
    body.ledge(STONE, 14.0, 1.4, 0.9)
    body.cornice(STONE, 29.4, 1.6, 1.3)
    body.lid(LEAD, 31.0)
    porch = Block(p, rect(20.0, 4.0, 0.0, -25.0))
    face = porch.sides[0]
    for side in porch.sides:
        side.wall(STONE, 0.0, 31.0)
    porch.lid(LEAD, 31.0)
    doorway(face, 10.0, 4.4, 8.5, WOOD, 2, 0.3, 0.6)
    face.pane((8.0, 12.0), (18.5, 25.0), FAR)
    for low, high in ((0.6, 13.4), (16.0, 28.6)):
        for u in (1.4, 5.0, 15.0, 18.6):
            face.column(STONE, u, (low, high), 0.8, 1.4, 8)
        face.box(STONE, (-0.4, 20.4), (high, high + 2.4), 2.6, -0.1)
    face.slab(STONE, (-1.0, 21.0), (0.0, 0.6), 3.0, 0.0, "lrt")
    kit.steps(face, STONE, (4.0, 16.0), 2, 0.2, 0.4, 3.0)
    face.gable(STONE, (-0.8, 20.8), 31.0, 5.4, 2.8, -4.0)
    drum(p, STONE, (0.0, 1.0), 14.5, (30.9, 50.0), 16, (36.0, 45.5), 0.42, FAR, 0.8)
    ring = Block(p, circle(14.5, 16, 0.0, 1.0))
    ring.ledge(STONE, 33.0, 1.2, 1.6)
    ring.ledge(STONE, 48.6, 1.4, 1.8)
    ring.lid(LEAD, 50.0)
    drum(p, STONE, (0.0, 1.0), 13.0, (49.9, 59.0), 16, (52.0, 57.0), 0.36, FAR, 0.6)
    Block(p, circle(13.0, 16, 0.0, 1.0)).ledge(STONE, 58.0, 1.1, 1.2)
    rings = dome(p, SLATE, (0.0, 1.0), 59.0, 13.6, 26.0, 16, 0.62, 7, 0.2)
    dome_ribs(p, GOLD, (0.0, 1.0), rings, 8, 0.8, 0.35)
    for z, r in ((84.8, 3.6), (93.0, 3.0)):
        lib.lathe(p, GOLD, [(z, r), (z + 1.0, r)], centre=(0.0, 1.0), n=8, phase=pi / 8)
    lib.lathe(p, GOLD, [(85.0, 2.3), (93.5, 2.1)], centre=(0.0, 1.0), n=8, phase=pi / 8)
    lib.lathe(p, GOLD, [(93.9, 2.3), (97.0, 1.0), (107.0, 0.0)], centre=(0.0, 1.0), n=8, phase=pi / 8)
    return p


def basilica_body(p):
    """The body of the white church with its side windows, and the porch of three arches up nine steps."""
    body = Block(p, rect(36.0, 48.0, 0.0, -10.0))
    for side in body.sides:
        side.wall(WHITE, 0.0, 26.0)
        for a, b in columns(side, 6, 0.3, 2.0):
            if side is not body.sides[0] or abs((a + b) / 2 - 18.0) > 14.5:  # the porch covers the middle of the front
                arched(side, GREY, (a + b) / 2, (b - a) / 2, (9.0, 16.0), FAR, 6)
    body.ledge(WHITE, 20.0, 1.0, 0.7)
    body.ledge(WHITE, 25.0, 1.0, 0.9)
    body.lid(LEAD, 26.0)
    porch = Block(p, rect(26.0, 7.0, 0.0, -37.0))
    for side in porch.sides:
        side.wall(WHITE, 0.0, 19.0)
    porch.ledge(WHITE, 18.0, 1.0, 0.8)
    porch.lid(WHITE, 19.0)
    for u in (4.6, 13.0, 21.4):
        arched(porch.sides[0], GREY, u, 2.8, (1.8, 9.0), NEAR, 8, False)
        doorway(porch.sides[0], u, 3.4, 7.2, WOOD, 2, 0.4, 1.8)
    kit.steps(porch.sides[0], WHITE, (-2.0, 28.0), 9, 0.2, 0.45)
    face = body.sides[0]
    face.gable(WHITE, (9.0, 27.0), 26.0, 8.0, 0.6, -10.0)
    disc(face, GREY, 18.0, 29.2, 1.9, 0.75, 12)


@piece("HillBasilica")
def hill_basilica():
    """A white church on a hill: a porch of three arches, one tall pointed dome with ribs and four small smooth ones round it, and a square bell tower behind."""
    p = lib.Prop("GB_HillBasilica_01")
    basilica_body(p)
    for x in (-11.5, 11.5):
        for y in (-26.0, 6.0):
            small_dome(p, (x, y), 25.9, 4.6, 15.0)
    drum(p, WHITE, (0.0, -10.0), 9.6, (25.9, 46.0), 12, (34.0, 42.5), 0.44, FAR, 0.5)
    Block(p, circle(9.6, 12, 0.0, -10.0)).ledge(WHITE, 45.0, 1.2, 1.3)
    rings = dome(p, WHITE, (0.0, -10.0), 46.1, 10.0, 26.0, 12, 0.72, 7, 0.16)
    dome_ribs(p, LEAD, (0.0, -10.0), rings, 12, 0.3, 0.25)
    drum(p, WHITE, (0.0, -10.0), 1.9, (71.9, 76.0), 8, (72.8, 75.2), 0.5, NEAR, 0.0)
    lib.lathe(p, WHITE, [(75.9, 2.4), (77.0, 2.2), (83.0, 0.0)], centre=(0.0, -10.0), n=8, phase=pi / 8)
    lib.lathe(p, WHITE, [(0.0, 15.0), (22.0, 15.0), (25.0, 8.0)], centre=(0.0, 18.0), n=12, phase=pi / 12)
    for side in Block(p, circle(15.0, 12, 0.0, 18.0)).sides:
        if side.n.y > 0.2 and abs(side.n.x) > 0.3:                           # the bell tower stands against the middle
            arched(side, GREY, side.wide / 2, 1.3, (9.0, 16.0), FAR, 6)
    tower = Block(p, rect(10.0, 10.0, 0.0, 37.0))
    for side in tower.sides:
        side.wall(WHITE, 0.0, 66.0)
        for u in (3.3, 6.7):
            arched(side, GREY, u, 1.1, (48.0, 60.0), FAR, 6)
    for z in (30.0, 44.0, 64.6):
        tower.ledge(WHITE, z, 1.2, 0.8)
    tower.lid(WHITE, 66.0)
    spire(p, WHITE, (0.0, 37.0), [(65.9, 4.4), (69.0, 4.2), (76.0, 2.6), (79.0, 1.0), (84.0, 0.0)])
    return p


def small_dome(p, at, z, r, tall):
    """One of the four small domes round the big one: a low drum with slits, a pointed dome and a tip."""
    drum(p, WHITE, at, r, (z, z + tall * 0.45), 8, (z + 2.0, z + tall * 0.4), 0.36, FAR, 0.0)
    Block(p, circle(r, 8, *at)).ledge(WHITE, z + tall * 0.45 - 0.7, 0.7, 0.6)
    dome(p, WHITE, at, z + tall * 0.45, r * 1.02, tall * 0.7, 8, 0.72, 5, 0.1)
    spire(p, WHITE, at, [(z + tall * 1.14, 0.5), (z + tall * 1.35, 0.0)], 6)


if __name__ == "__main__":
    lib.run(PIECES, "City")
