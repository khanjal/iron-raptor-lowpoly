"""The big resorts at real corners of Las Vegas, each after the kind and size of a real one with details of its own, as shells for the view from a window.

Run:  blender --python art/scripts/vegas_strip.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/las-vegas-corners.md. No real name or sign text.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import CONCRETE, DARK, GOLD, GREY, ROOF, STEEL, WARM, Block, bays, rect
from landmark_kit import FAR, NEAR, arched, cap, circle, colonnade, columns, doorway, dotted, even, ribs, spire, striped, tapered, turret

PIECES, piece = lib.registry()
WHITE, CREAMY, PALE, COPPER = "enamel_white", "cream", "linen", "siding_green"
SAND, BRICK, CLAY, RED = "stucco", "brick", "terracotta", "cloth_red"
SIDES = (-1, 1)


@piece("LakeHotel")
def lake_hotel():
    """A cream resort hotel that bends round its lake in three wings, with a pavilion and a low copper dome over the middle and a village of arches in front."""
    p = lib.Prop("GB_LakeHotel_01")
    low, top = 10.0, 118.0
    plan = [(-119.0, 22.0), (-42.0, -10.0), (42.0, -10.0), (119.0, 22.0), (110.0, 42.0), (38.0, 12.0), (-38.0, 12.0), (-110.0, 42.0)]
    body = Block(p, plan)
    for side in body.sides:
        n = max(3, round(side.wide / 6.5))
        striped(side, (CREAMY, PALE), (0.0, top), n, even(low + 4.5, top - 4.0, 17, 0.6), 0.5, 0.6, FAR, 1.6, (low, 3.0))
    for z in (25.7, 95.95):
        body.ledge(WHITE, z, 1.0, 0.8)
    body.cornice(WHITE, top - 2.0, 2.0, 1.8)
    body.ring("rust", [(1.0, top), (-5.0, top + 8.0)])
    body.ring(WHITE, [(-4.9, top + 7.9), (-4.9, top + 8.9), (-5.9, top + 8.9), (-5.9, top + 8.1)])
    body.lid(ROOF, top + 8.1, -5.9)
    for x, y, *size in ((0.0, 1.0, 11.0, 12.0), (-88.0, 20.0, 6.5, 9.0), (88.0, 20.0, 6.5, 9.0)):
        pavilion(p, (x, y), size, top)
    lake_village(p, low)
    return p


def pavilion(p, at, size, top):
    """A house on the roof of the lake hotel with a low copper dome."""
    (x, y), (half, tall) = at, size
    house = Block(p, rect(half * 2, half * 1.6, x, y))
    for side in house.sides:
        side.wall(CREAMY, top + 6.0, top + 8.0 + tall)
        for across in columns(side, 3, 0.44, 1.0):
            side.pane(across, (top + 10.5, top + 6.0 + tall), NEAR)
    house.cornice(WHITE, top + 7.0 + tall, 1.0, 1.2)
    house.lid(ROOF, top + 8.0 + tall, 0.0)
    z = top + 7.9 + tall
    lib.lathe(p, COPPER, [(z, half * 0.74), (z + half * 0.35, half * 0.66), (z + half * 0.62, half * 0.4), (z + half * 0.75, half * 0.14), (z + half * 1.1, 0.0)],
              centre=(x, y), n=12, phase=pi / 12)


def lake_village(p, low):
    """The low arcade in front of the lake hotel under a tile roof."""
    village = Block(p, rect(150.0, 22.0, 0.0, -19.0))
    for side in village.sides[:2] + village.sides[3:]:
        side.wall(SAND, 0.0, low)
        for a, b in bays(1.0, side.wide - 1.0, max(3, round(side.wide / 7.5)), 4.0):
            if abs(a + b - 150.0) < 16.0 and side is village.sides[0]:       # the doors are here
                continue
            arched(side, GREY, (a + b) / 2, 2.0, (0.0, 5.0), NEAR, 5)
    doorway(village.sides[0], 75.0, 9.0, 6.5, GOLD, 4, 0.5)
    village.sides[2].wall(SAND, 0.0, low)
    village.ring(CLAY, [(0.8, low - 0.6), (-5.0, low + 3.2)])
    village.ring(SAND, [(0.0, low - 0.6), (0.8, low - 0.6)])
    village.lid(CLAY, low + 3.2, -5.0)


def temple(p, wall, at, size, z, n, rise):
    """A temple front: n round columns across, a plain beam and a pediment over a porch, standing in front of y = at[1]."""
    (x, y), (wide, deep, high) = at, size
    porch = Block(p, rect(wide, deep, x, y - deep / 2))
    front = porch.sides[0]
    lib.block(p, wall, (x - wide / 2 - 1.0, y - deep - 1.0, z), (x + wide / 2 + 1.0, y + 0.5, z + 0.8))
    kit.steps(front, wall, (-1.0, wide + 1.0), 3, 0.2, 0.5, 1.0, z + 0.6)
    for a, b in bays(0.0, wide, n, 0.0):
        front.column(wall, (a + b) / 2, (z + 0.8, z + high), wide / n * 0.16, -wide / n * 0.3, 10)
    front.box(wall, (-0.4, wide + 0.4), (z + high, z + high + 2.0), 0.4, -deep - 0.3)
    front.gable(wall, (-0.8, wide + 0.8), z + high + 2.0, rise, 0.8, -deep - 0.3)


@piece("RomanHotel")
def roman_hotel():
    """A white hotel tower dressed as a temple: flat piers from foot to top, a colonnade under a pediment on both faces, and a real temple front at the door."""
    p = lib.Prop("GB_RomanHotel_01")
    top = 74.0
    hall = Block(p, rect(56.0, 34.0, 0.0, -8.0))
    for side in hall.sides:
        doors = [(28.0, 22.0, 9.0)] if side is hall.sides[0] else []
        dotted(side, WHITE, (0.0, 12.0), columns(side, round(side.wide / 5), 0.46, 1.5), [(1.0, 7.0)], NEAR, doors)
    cap(hall, WHITE, 12.9, 0.9, out=0.5)
    temple(p, WHITE, (0.0, -24.9), (34.0, 9.0, 10.5), 0.0, 8, 6.0)
    for u in (20.0, 28.0, 36.0):
        doorway(hall.sides[0], u, 4.2, 7.0, GOLD, 2, 0.3, 0.8)
    tower = Block(p, rect(58.0, 20.0))
    for side in tower.sides:
        n = 10 if side.wide > 30 else 3
        striped(side, (WHITE, PALE), (0.0, top), n, even(16.0, top - 2.0, 15, 0.56), 0.6, 0.6, FAR, 1.2, (14.0, 1.0))
    tower.cornice(WHITE, top - 1.5, 1.5, 1.5)
    tower.lid(ROOF, top)
    crown = Block(p, rect(54.0, 15.0))
    for side in crown.sides:
        side.wall(SAND, top - 0.1, top + 9.0)
    for side in crown.sides[::2]:
        for u in range(9):
            side.column(WHITE, 3.0 + 6.0 * u, (top - 0.1, top + 8.0), 0.8, 1.1, 8)
        side.box(WHITE, (-0.6, 54.6), (top + 8.0, top + 9.6), 2.3, -0.1)
    for side in crown.sides[1::2]:
        side.slab(WHITE, (-0.1, 15.1), (top + 8.0, top + 9.6), 0.6)
    crown.sides[0].gable(WHITE, (-1.0, 55.0), top + 9.6, 6.8, 2.6, -17.6)
    return p


def merlons(side, colour, z, n, tall=1.6, thick=0.9):
    """The teeth on top of a castle wall."""
    for a, b in bays(0.0, side.wide, n, side.wide / n * 0.55):
        side.slab(colour, (a, b), (z, z + tall), 0.0, -thick, "lrtk")


def rooms(p, plan, top):
    """One block of rooms of the castle, with a toothed edge and a flat roof."""
    block = Block(p, plan)
    for side in block.sides:
        if side.wide < 20.0 and side is not block.sides[0]:
            side.wall(WHITE, 0.0, top)
        elif side.a.x * side.n.x < 0.0 and abs(side.n.x) > 0.5:          # towards the court; the back block covers the rest of it
            span = (22.0, 51.0) if side.n.x < 0.0 else (3.0, 32.0)
            dotted(side, WHITE, (0.0, top), bays(*span, 7, 1.9), even(14.0, top - 2.0, 11, 0.5), NEAR)
        else:
            dotted(side, WHITE, (0.0, top), columns(side, round(side.wide / 4.6), 0.42, 3.0), even(14.0, top - 2.0, 11, 0.5), NEAR)
        merlons(side, WHITE, top, round(side.wide / 4))
    block.ledge(PALE, top - 1.4, 0.7, 0.35)
    block.lid(ROOF, top, 0.0)


@piece("CastleHotel")
def castle_hotel():
    """A white toy castle of a hotel: two tall blocks of rooms and one across the back, a toothed wall with a gate, and round towers of every height whose
    pointed roofs are red, blue and pale green."""
    p = lib.Prop("GB_CastleHotel_01")
    for plan, top in ((rect(18.0, 54.0, -42.0, 9.0), 56.0), (rect(18.0, 54.0, 42.0, 9.0), 56.0), (rect(66.0, 16.0, 0.0, 28.0), 62.0)):
        rooms(p, plan, top)
    wall = Block(p, rect(106.0, 20.0, 0.0, -26.0))
    front = wall.sides[0]
    for side in wall.sides:
        side.wall(PALE, 0.0, 12.0)
        merlons(side, PALE, 12.0, round(side.wide / 3.5))
    wall.lid(ROOF, 12.0)
    arched(front, DARK, 53.0, 4.6, (0.0, 5.0), NEAR, 7, False)
    doorway(front, 53.0, 7.4, 5.0, "dark_brown", 4, 0.3, gap=0.06)
    for u in (22.0, 30.0, 76.0, 84.0):
        arched(front, GREY, u, 1.6, (3.0, 6.0), NEAR, 5)
    roofs = (RED, "truck_blue", COPPER)
    spots = ((-8.6, -36.0, 24.0, 2.9, 11.0), (8.6, -36.0, 24.0, 2.9, 11.0), (-53.0, -36.0, 20.0, 3.2, 10.0), (53.0, -36.0, 20.0, 3.2, 10.0),
             (-34.0, -24.0, 34.0, 3.4, 13.0), (34.0, -24.0, 34.0, 3.4, 13.0), (-20.0, -22.0, 42.0, 3.0, 14.0), (20.0, -22.0, 42.0, 3.0, 14.0),
             (-51.0, -18.0, 66.0, 3.6, 14.0), (51.0, -18.0, 66.0, 3.6, 14.0), (-33.0, -18.0, 60.0, 3.0, 13.0), (33.0, -18.0, 60.0, 3.0, 13.0),
             (-51.0, 36.0, 62.0, 3.4, 13.0), (51.0, 36.0, 62.0, 3.4, 13.0), (-33.0, 20.0, 66.0, 3.0, 14.0), (33.0, 20.0, 66.0, 3.0, 14.0))
    for k, (x, y, high, r, tall) in enumerate(spots):
        turret(p, WHITE if k > 3 else PALE, roofs[(k // 2) % 3], (x, y), (0.0, high), r, tall, 8)
    return p


PYRAMID, STEPS, LANTERN = "pyramid", "steps", "lantern"                     # tops of the small towers


def old_tower(p, size, at, top, paint, look):
    """One of the small old skyscrapers of the skyline hotel: a shaft with piers or plain rows of windows, and one of six tops."""
    (w, d), (x, y), (wall, trim) = size, at, paint
    rows = even(15.0, top - 3.0, round((top - 15.0) / 8.0), 0.56)
    shaft = Block(p, rect(w, d, x, y))
    for side in shaft.sides:
        n = round(side.wide / 4.2)
        if look in (STEPS, "fins", LANTERN):
            striped(side, (wall, trim), (11.0, top), n, rows, 0.5, 0.5, NEAR, 1.0, (1.0, 2.0))
        else:
            dotted(side, wall, (11.0, top), columns(side, n, 0.46, 1.0), rows, NEAR)
    shaft.cornice(trim, top - 1.4, 1.4, 0.9)
    shaft.lid(ROOF, top)
    r = min(w, d) / 2
    if look == PYRAMID:
        shaft.ring("roof_green", [(0.3, top), (-r + 0.4, top + r * 1.7)])
        shaft.lid("roof_green", top + r * 1.7, -r + 0.4)
    elif look in (STEPS, "fins"):
        for k in range(1, 4):
            lib.block(p, wall, (x - w / 2 + k * w * 0.1, y - d / 2 + k * d * 0.1, top + 4.0 * (k - 1) - 0.1),
                      (x + w / 2 - k * w * 0.1, y + d / 2 - k * d * 0.1, top + 4.0 * k))
        spire(p, trim if look == STEPS else GOLD, (x, y), [(top + 11.9, r * 0.45), (top + 15.0, r * 0.4), (top + 22.0, 0.0)])
    elif look == LANTERN:
        colonnade(p, wall, (x, y), top - 0.1, r * 0.62, 7.0, 8, DARK, 0.4)
        lib.lathe(p, COPPER, [(top + 6.8, r * 0.72), (top + 9.0, r * 0.6), (top + 11.0, r * 0.3), (top + 15.0, 0.0)], centre=(x, y), n=8, phase=pi / 8)
    elif look == "tank":
        kit.tank(p, (x, y), top, (1.9, 3.4))
    else:
        lib.block(p, wall, (x - w * 0.3, y - d * 0.3, top - 0.1), (x + w * 0.3, y + d * 0.3, top + 5.0))
        lib.block(p, trim, (x - w * 0.34, y - d * 0.34, top + 4.9), (x + w * 0.34, y + d * 0.34, top + 5.7))


@piece("SkylineHotel")
def skyline_hotel():
    """A casino hotel built as a bunch of small old skyscrapers in different colours over one row of street fronts; the towers are made up."""
    p = lib.Prop("GB_SkylineHotel_01")
    base = Block(p, rect(110.0, 58.0))
    for side in base.sides:
        n = round(side.wide / 8)
        doors = [(55.0, 12.0, 9.0)] if side is base.sides[0] else []
        for k, across in enumerate(bays(0.0, side.wide, n, side.wide / n)):  # a row of street fronts, each in its own paint
            side.wall((BRICK, SAND, CLAY, PALE)[k % 4], 0.0, 11.0, across)
            u = sum(across) / 2
            if not any(abs(u - mid) < wide / 2 + 3.4 for mid, wide, _ in doors):
                side.pane((u - 2.8, u + 2.8), (0.5, 4.0), 0.06)
                for s in SIDES:
                    side.pane((u + s * 1.7 - 0.8, u + s * 1.7 + 0.8), (6.0, 9.0), 0.06)
    base.sides[0].slab(SAND, (47.2, 62.8), (0.0, 10.9), 0.3, 0.0, "lrt")
    doorway(base.sides[0], 55.0, 12.0, 7.0, GOLD, 5, 0.5, gap=0.06)
    cap(base, PALE, 12.0, 1.0)
    for size, at, top, paint, look in (
            ((17.0, 17.0), (4.0, 8.0), 136.0, (SAND, "rust"), STEPS), ((15.0, 15.0), (-17.0, -14.0), 110.0, (BRICK, PALE), PYRAMID),
            ((14.0, 16.0), (23.0, -13.0), 98.0, ("siding_grey", "office_dark"), "fins"), ((16.0, 14.0), (-37.0, -15.0), 76.0, (CREAMY, WHITE), LANTERN),
            ((15.0, 15.0), (43.0, -14.0), 84.0, (CLAY, CREAMY), "box"), ((16.0, 15.0), (-20.0, 13.0), 124.0, ("office_grey", GREY), "box"),
            ((14.0, 14.0), (28.0, 13.0), 116.0, ("fabric_brown", SAND), PYRAMID), ((17.0, 15.0), (-44.0, 14.0), 92.0, (SAND, BRICK), "tank"),
            ((13.0, 13.0), (47.0, 15.0), 70.0, (BRICK, WHITE), "tank")):
        old_tower(p, size, at, top, paint, look)
    return p


@piece("EmeraldHotel")
def emerald_hotel():
    """A huge green glass hotel on a plan like a cross: bands of windows from end to end, white corners, and a low casino with a lit canopy round its foot."""
    p = lib.Prop("GB_EmeraldHotel_01")
    wall, low, top = "beetle_green", 12.0, 84.0
    a, b, c, d = 72.0, 11.0, 13.0, 38.0
    body = Block(p, [(-a, -b), (-c, -b), (-c, -d), (c, -d), (c, -b), (a, -b), (a, b), (c, b), (c, d), (-c, d), (-c, b), (-a, b)])
    for side in body.sides:
        n = max(2, round(side.wide / 9))
        dotted(side, wall, (low, top), columns(side, n, 0.84, 1.2), even(low + 1.5, top - 2.0, 13, 0.62), FAR)
        for u in (0.0, side.wide - 1.0):
            side.slab(WHITE, (u, u + 1.0), (low, top), 0.35, 0.0, "lrt")
        side.wall("book_green", top, top + 6.0)
    body.ledge(GOLD, top - 0.3, 0.8, 0.8)
    body.ring(GOLD, [(0.0, top + 5.4), (0.6, top + 5.4), (0.6, top + 6.2), (-0.6, top + 6.2), (-0.6, top + 5.0)])
    body.lid(ROOF, top + 5.0, -0.6)
    for x, y in ((-40.0, 0.0), (40.0, 0.0), (0.0, 0.0)):
        kit.cooler(p, (x, y), top + 5.0, (9.0, 7.0, 3.0))
    casino = Block(p, rect(148.0, 84.0))
    for side in casino.sides:
        doors = [(74.0, 30.0, 8.0)] if side is casino.sides[0] else []
        dotted(side, "book_green", (0.0, low), columns(side, round(side.wide / 9), 0.72, 1.0), [(0.6, 6.6)], NEAR, doors)
    front = casino.sides[0]
    for u in (64.0, 74.0, 84.0):
        doorway(front, u, 6.0, 5.6, GOLD, 3, 0.4)
    front.box(GOLD, (58.0, 90.0), (7.4, 9.6), 7.0, -0.1)
    for k in range(4):
        front.slab(WARM, (58.4, 89.6), (7.6 + 0.5 * k, 7.8 + 0.5 * k), 7.1, 7.0)
    for u in (59.5, 68.5, 79.5, 88.5):
        front.column(GOLD, u, (0.0, 7.4), 0.6, 6.0, 8)
    cap(casino, GOLD, low + 0.9, 0.9)
    return p


@piece("BlackPyramid")
def black_pyramid():
    """A black glass pyramid in three leaning steps with gold seams, lit edges and a bright light on its tip, and a low entrance hall in front."""
    p = lib.Prop("GB_BlackPyramid_01")
    glass, line = "screen", "grey_suit"
    stages = ((90.0, 58.0, 0.0, 40.0), (55.0, 31.0, 40.0, 70.0), (28.0, 3.0, 70.0, 101.0))
    for k, (foot, head, z, top) in enumerate(stages):
        plans, up = (rect(foot * 2, foot * 2), rect(head * 2, head * 2)), (z, top)
        tapered(p, glass, plans, up, (), 1, panes=False)
        ribs(p, WARM, plans, up, 1.2, 0.7)
        for share in (0.2, 0.4, 0.6, 0.8):                                   # thin seams between the rows of glass, on all four faces
            r, v = foot + (head - foot) * share, z + (top - z) * share
            fall = (foot - head) / (top - z)
            Block(p, rect(r * 2, r * 2)).ring(line, [(0.25, v), (0.25 - 0.9 * fall, v + 0.9)])
        if k < 2:
            step = Block(p, rect(head * 2, head * 2))
            step.ring(GOLD, [(0.0, top - 0.6), (0.7, top - 0.6), (0.7, top + 0.4), (-0.6, top + 0.4), (-0.6, top)])
            step.lid(line, top, -0.6)
    spire(p, "glow_white", (0.0, 0.0), [(100.9, 3.3), (102.0, 3.3), (107.0, 0.0)])
    hall = Block(p, rect(46.0, 30.0, 0.0, -82.0))
    for k, side in enumerate(hall.sides):
        doors = [(23.0, 14.0, 9.0)] if side is hall.sides[0] else []
        if side is hall.sides[2]:
            side.wall(glass, 0.0, 12.0)
            continue
        ends = {1: (1.0, 6.6), 3: (23.4, 29.4)}                             # the far end of both flanks is under the slope
        span = bays(*ends[k], 1, 4.6) if k in ends else columns(side, 8, 0.72, 1.0)
        dotted(side, glass, (0.0, 12.0), span, [(0.8, 7.0)], NEAR, doors)
    doorway(hall.sides[0], 23.0, 12.0, 8.0, GOLD, 4, 0.5)
    cap(hall, GOLD, 12.9, 0.9)
    return p


def leg(p, colour, turn, stations):
    """One leg of the tower: a box section that leans in, through (height, distance from the middle, depth, width)."""
    rings = []
    for z, r, deep, wide in stations:
        ring = []
        for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = s * wide / 2, -r + t * deep / 2
            ring.append((x * cos(turn) - y * sin(turn), x * sin(turn) + y * cos(turn), z))
        rings.append(ring)
    lib.skin(p, colour, rings)


@piece("PodTower")
def pod_tower():
    """A lookout tower 350 m high: three white legs that bend in to one shaft, a round glass drum between two saucers, and a red and white needle."""
    p = lib.Prop("GB_PodTower_01")
    for k in range(3):
        leg(p, WHITE, pi / 3 + 2 * pi * k / 3, [(0.0, 20.0, 9.0, 5.0), (30.0, 13.0, 8.0, 4.6), (62.0, 7.0, 7.0, 4.4), (92.0, 4.6, 5.0, 4.2), (236.0, 4.0, 4.0, 3.6)])
    lib.lathe(p, GREY, [(60.0, 4.2), (240.0, 3.6)], n=9)
    for z in (118.0, 146.0, 174.0, 202.0):
        lib.lathe(p, WHITE, [(z, 7.1), (z + 1.6, 7.1)], n=12)
    drum_low, drum_top, r = 250.0, 268.0, 16.0
    lib.lathe(p, WHITE, [(234.0, 5.4), (244.0, 12.0), (248.0, 19.0), (250.2, 19.0)], n=12, phase=pi / 12)
    drum = Block(p, circle(r, 12))
    for side in drum.sides:
        side.wall(WHITE, drum_low, drum_top)
        for row in even(drum_low + 0.8, drum_top - 0.6, 4, 0.72):
            side.pane((0.7, side.wide - 0.7), row, FAR)
    ribs(p, WHITE, (circle(r, 12),) * 2, (drum_low, drum_top), 0.5, 0.4)
    lib.lathe(p, "glow_violet", [(drum_top - 0.1, 18.2), (drum_top + 0.9, 18.2)], n=12, phase=pi / 12)
    lib.lathe(p, WHITE, [(drum_top + 0.8, 19.0), (drum_top + 2.6, 19.0), (drum_top + 7.0, 11.0), (drum_top + 15.0, 7.0), (drum_top + 22.0, 3.0)], n=12, phase=pi / 12)
    needle = drum_top + 21.5
    for k, paint in enumerate((RED, WHITE, RED, WHITE)):
        share = (350.0 - needle) / 4
        spire(p, paint, (0.0, 0.0), [(needle + share * k, 1.9 - 0.42 * k), (needle + share * (k + 1), 1.48 - 0.42 * k if k < 3 else 0.0)], 6)
    lobby = Block(p, circle(13.0, 12))
    for k, side in enumerate(lobby.sides):
        side.wall(CONCRETE, 0.0, 8.0)
        if k != 11:                                                          # the door is on the front, between two legs
            side.pane((0.8, side.wide - 0.8), (0.8, 6.0), NEAR)
    ribs(p, CONCRETE, (circle(13.0, 12),) * 2, (0.0, 8.0), 0.5, 0.35)
    doorway(lobby.sides[11], lobby.sides[11].wide / 2, 4.0, 5.0, STEEL, 2, 0.5)
    lobby.lid(ROOF, 8.0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
