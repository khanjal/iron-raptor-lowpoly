"""Buildings for real corners of San Francisco, each after the kind and size of a real one with details of its own, as shells for the view from a window.

Run:  blender --python art/scripts/sf_corners.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/san-francisco-corners.md. No real name or sign text.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import CONCRETE, DARK, GOLD, GREY, ROOF, SLATE, STEEL, TAR, Block, bays, rect, storeys
from landmark_kit import FAR, NEAR, arched, cap, circle, colonnade, columns, dial, doorway, dotted, even, ribs, spire, tapered

PIECES, piece = lib.registry()
COPPER, PALE, CREAMY, WHITE, GRANITE = "siding_green", "linen", "cream", "enamel_white", "rust_dark"
GRIT, SAND, WOOD = "siding_grey", "tan_uniform", "dark_brown"
SIDES = (-1, 1)


# ===== By the water ===============================================================================================

def ferry_wing(p, s):
    """One wing of the ferry hall: two floors of arches to the street and to the water under a low hipped roof with a strip of roof lights."""
    body = Block(p, rect(79.0, 20.0, s * 60.5, 2.0))
    for side in body.sides:
        side.wall(PALE, 0.0, 13.0)
        if side is body.sides[1 if s < 0 else 3]:                            # this end is inside the middle part
            continue
        n = 10 if side.wide > 30 else 2
        for a, b in bays(1.5, side.wide - 1.5, n, 4.4):
            arched(side, GREY, (a + b) / 2, 2.2, (0.8, 4.6), NEAR, 5)
            side.pane((a + 0.5, b - 0.5), (9.0, 11.4), NEAR)
    body.ledge(PALE, 7.9, 0.5, 0.4)
    body.ring(PALE, [(0.0, 12.4), (0.9, 12.7), (0.9, 13.3), (0.0, 13.3)])
    body.ring(SLATE, [(0.0, 13.3), (-6.0, 16.2)])
    body.lid(GREY, 16.2, -6.0)


@piece("FerryHall")
def ferry_hall():
    """A long stone ferry hall of 1898 at the foot of the main street: arcades on both sides, a taller middle with three great arches, and a slim clock tower
    that ends in an eight-sided temple under a copper cap."""
    p = lib.Prop("GB_FerryHall_01")
    for s in SIDES:
        ferry_wing(p, s)
    middle = Block(p, rect(42.0, 26.0))
    front = middle.sides[0]
    for side in middle.sides:
        side.wall(PALE, 0.0, 17.0)
        if side.wide > 30:
            for u in (9.0, 21.0, 33.0):
                arched(side, GREY, u, 3.9, (1.0, 8.5), NEAR, 7, False)
    for u in (9.0, 21.0, 33.0):
        for side in middle.sides[::2]:
            doorway(side, u, 5.2, 7.5, DARK, 3, 0.3)
    for u in (1.6, 3.6, 14.1, 15.9, 26.1, 27.9, 38.4, 40.4):                 # columns in pairs beside the great arches
        front.column(PALE, u, (0.0, 14.0), 0.6, 1.0, 8)
    front.box(PALE, (0.4, 41.6), (14.0, 15.4), 1.9, -0.1)
    middle.ring(PALE, [(0.0, 16.0), (1.0, 16.4), (1.0, 17.2), (-0.5, 17.4), (-0.5, 16.4)])
    middle.lid(ROOF, 16.4, -0.5)
    clock_tower(p)
    return p


def clock_tower(p):
    """The slim tower of the ferry hall, from its roof up: windows in pairs, four clocks, a belfry, a small temple and the copper cap."""
    tower = Block(p, rect(9.6, 9.6))
    for side in tower.sides:
        side.wall(PALE, 16.3, 49.0)
        for v in (20.0, 25.5, 31.0):
            for across in columns(side, 2, 0.34, 1.2):
                side.pane(across, (v, v + 3.0), NEAR)
        dial(side, 4.8, 42.5, 3.1, NEAR)
    for z, out in ((36.5, 0.4), (48.2, 0.8)):
        tower.ledge(PALE, z, 0.9, out)
    tower.lid(PALE, 49.0)
    stage = Block(p, rect(7.2, 7.2))
    for side in stage.sides:
        side.wall(PALE, 48.9, 56.5)
        arched(side, GREY, 3.6, 1.5, (50.0, 53.2), NEAR, 5)
    stage.ledge(PALE, 55.9, 0.6, 0.5)
    stage.lid(PALE, 56.5)
    colonnade(p, PALE, (0.0, 0.0), 56.4, 2.6, 7.6, 8, DARK, 0.3)
    lib.lathe(p, COPPER, [(64.0, 3.2), (66.0, 2.8), (68.5, 1.3), (69.3, 0.5), (75.0, 0.0)], n=8, phase=pi / 8)


def slab_walls(slab, k, up):
    """The walls of slab k of five: windows in pairs to the front and back, and on the two flanks that no other slab covers."""
    low, top = up
    for side in slab.sides:
        if side.wide < 10.0:
            dotted(side, PALE, up, columns(side, 2, 0.5, 0.5), even(low + 2.0, top - 3.0, 15, 0.74), FAR)
        elif (k, side) in ((0, slab.sides[3]), (4, slab.sides[1])):
            dotted(side, PALE, up, columns(side, 4, 0.3, 1.5), even(low + 2.0, top - 3.0, 15, 0.74), FAR)
        else:
            side.wall(PALE, low, top)


@piece("SlabCluster")
def slab_cluster():
    """An office tower of the 1970s made of five thin concrete slabs that stand side by side, each set back from the next and each a little lower, with narrow
    upright windows."""
    p = lib.Prop("GB_SlabCluster_01")
    low = 9.0
    foot = Block(p, rect(45.0, 25.0))
    for side, n in zip(foot.sides, (7, 4, 7, 4)):
        side.grid(PALE, (0.0, low), columns(side, n, 0.74, 0.8), [(0.5, 7.4)], 0.6, fill=kit.only((PALE,), *(((3, 0),) if side is foot.sides[0] else ())))
    doorway(foot.sides[0], 22.5, 5.4, 7.8, DARK, 3, 0.3)
    cap(foot, PALE, low + 0.9, 0.9)
    for k, (top, deep, shift) in enumerate(((118.0, 17.0, 1.0), (136.0, 20.0, -0.5), (150.0, 24.0, 0.0), (143.0, 20.0, 1.5), (126.0, 16.0, -1.0))):
        slab = Block(p, rect(8.4, deep, -18.0 + 9.0 * k, shift))
        slab_walls(slab, k, (low, top))
        cap(slab, PALE, top + 0.9, 0.9, out=0.1)
        if k:                                                                # the glazed joint between two slabs
            joint = Block(p, rect(0.8, 13.0, -22.5 + 9.0 * k, 0.0))
            for side in joint.sides[::2]:
                side.wall(DARK, low, min(top, 118.0) - 2.0)
            joint.lid(DARK, min(top, 118.0) - 2.0)
    return p


@piece("IslandPrison")
def island_prison():
    """A rock in the bay with an old prison: cliffs, a long cell house on the flat top, a lighthouse, a water tower on legs, and barracks over the landing."""
    p = lib.Prop("GB_IslandPrison_01")
    shore = [(-150, -12), (-118, -42), (-60, -56), (5, -60), (70, -48), (122, -34), (150, -4), (128, 30), (70, 52), (0, 60), (-70, 50), (-126, 28)]
    levels = ((0.0, 1.0, 0.0), (10.0, 0.95, 4.0), (19.0, 0.82, -4.0), (23.0, 0.52, 0.0))
    rings = [[(x * grow + (shift if k % 2 else -shift), y * grow, z) for k, (x, y) in enumerate(shore)] for z, grow, shift in levels]
    for (a, b), colour in zip(zip(rings, rings[1:]), ("rock", "fur_grey", "rock")):
        kit.inlay.shell(p, [a, b], lambda band, k, colour=colour: colour)
    kit.inlay.face(p, "leaf_dark", rings[-1])
    kit.inlay.face(p, "rock", rings[0][::-1])
    house = Block(p, rect(110.0, 28.0, 8.0, 2.0))
    for side, n in zip(house.sides, (22, 4, 22, 4)):
        dotted(side, CREAMY, (21.5, 34.0), columns(side, n, 0.34, 1.5), [(23.6, 26.6), (28.6, 31.6)], NEAR)
    cap(house, CREAMY, 34.6, 1.0)
    lib.block(p, GREY, (-34.0, -2.5, 33.7), (50.0, 6.5, 36.8))               # the long roof light
    lib.lathe(p, CONCRETE, [(21.5, 2.6), (44.0, 1.8), (44.0, 2.8), (45.0, 2.8)], centre=(-52.0, -8.0), n=8)
    lib.lathe(p, "glow_warm", [(44.9, 1.5), (47.4, 1.5)], centre=(-52.0, -8.0), n=8)
    lib.lathe(p, DARK, [(47.3, 2.0), (49.0, 0.0)], centre=(-52.0, -8.0), n=8)
    x, y = 74.0, 8.0
    for s in SIDES:
        for t in SIDES:
            lib.rod(p, STEEL, (x + s * 4.0, y + t * 4.0, 17.0), (x + s * 2.6, y + t * 2.6, 40.0), 0.35, n=4)
    lib.lathe(p, WHITE, [(39.5, 0.0), (39.8, 4.6), (48.0, 4.6), (50.5, 0.0)], centre=(x, y), n=10)
    barracks = Block(p, rect(44.0, 12.0, 45.0, -49.0))
    for side, n in zip(barracks.sides, (10, 2, 10, 2)):
        if side is not barracks.sides[0]:                                    # dug into the slope
            side.wall(SAND, 1.0, 22.0)
            continue
        dotted(side, SAND, (1.0, 22.0), columns(side, n, 0.36, 1.2), storeys(4.0, 5, 3.4, 0.8, 1.7), NEAR, [(22.0, 4.0, 5.0)])
        doorway(side, 22.0, 3.0, 4.8, WOOD, 2, 0.3, 1.6)
    cap(barracks, SAND, 22.6, 0.9)
    lib.block(p, CONCRETE, (18.0, -61.0, 0.0), (72.0, -44.0, 1.6))             # the landing
    return p


# ===== Columbus Avenue and the hills ==============================================================================

def copper_bay(side, u, up, floors):
    """A square copper bay of several floors with a pane in its front on every floor."""
    low, high = up
    side.box(COPPER, (u - 1.5, u + 1.5), up, 0.9, -0.05)
    for v0, v1 in storeys(low, floors, (high - low) / floors, 0.9, 1.9):
        side.pane((u - 1.15, u + 1.15), (v0, v1), 0.9 + 0.06)


@piece("CopperWedge")
def copper_wedge():
    """A narrow three-cornered office building of 1907: white tile with copper bays on both long sides, a round turret with a pointed cap over the crossing."""
    p = lib.Prop("GB_CopperWedge_01")
    wall, low, floors, storey = WHITE, 4.6, 6, 3.5
    top = low + floors * storey + 1.2
    body = Block(p, [(-2.0, -14.0), (2.0, -14.0), (8.5, 14.0), (-8.5, 14.0)])
    for side in body.sides:
        long = side.wide > 20
        if side is body.sides[0]:
            side.wall(wall, 0.0, top)
            doorway(side, 2.0, 2.2, 3.4, WOOD, 2, 0.2, gap=0.06)
            continue
        side.grid(DARK, (0.0, low), columns(side, 7 if long else 4, 0.8, 0.6), [(0.6, 3.6)], 0.3)
        if long:
            side.wall(wall, low, top)
            for u in (5.4, 11.3, 17.2, 23.1):
                copper_bay(side, u, (low + 0.2, top - 1.4), floors)
        else:
            dotted(side, wall, (low, top), columns(side, 5, 0.42, 0.6), storeys(low, floors, storey, 0.9, 1.9), 0.06)
    body.ledge(COPPER, low - 0.3, 0.5, 0.3)
    body.cornice(COPPER, top - 1.1, 1.1, 1.3)
    body.parapet(wall, top - 0.9, 0.9, over=0.0)
    corner_turret(p, (0.0, -13.4), (low, top), storeys(low, floors, storey, 1.1, 1.8))
    kit.hut(p, wall, (-3.0, 6.0, top - 0.9), (3.0, 11.0, top + 2.4), DARK)
    return p


def corner_turret(p, at, up, rows):
    """The round copper turret over the door of the wedge, with panes to the crossing and a bell-shaped cap."""
    low, top = up
    round_bay = Block(p, circle(2.7, 10, *at))
    round_bay.ring(COPPER, [(-1.9, low - 0.6), (0.0, low + 0.6)])
    for k, side in enumerate(round_bay.sides):
        side.wall(COPPER, low + 0.6, top + 1.4)
        if k in (7, 8, 9, 0, 1):                                             # side 9 is the front
            for row in rows:
                side.pane((0.16, side.wide - 0.16), row, 0.06)
    ribs(p, COPPER, (circle(2.7, 10, *at),) * 2, (low + 0.6, top + 1.4), 0.12, 0.13)
    lib.lathe(p, COPPER, [(top + 1.3, 3.1), (top + 1.8, 3.1), (top + 3.4, 2.5), (top + 4.0, 1.0), (top + 7.0, 0.0)], centre=at, n=10)


@piece("TwinSpireChurch")
def twin_spire_church():
    """A white church with two slim open-topped towers: three doors under a round window, tall side windows, and eight-sided spires with little pinnacles."""
    p = lib.Prop("GB_TwinSpireChurch_01")
    nave = Block(p, rect(18.0, 44.0, 0.0, 3.0))
    for side in nave.sides:
        side.wall(WHITE, 0.0, 19.0)
        if side.wide > 30:
            for across in columns(side, 7, 0.34, 3.0):
                side.pane(across, (6.0, 14.5), NEAR)
    kit.gable_roof(p, TAR, (18.0, 44.0), 19.0, 8.0, 0.3, "y", 0.3, WHITE, centre=(0.0, 3.0), ends=0.1)
    for s in SIDES:
        aisle(p, s)
        church_tower(p, s)
    church_front(p)
    lib.lathe(p, WHITE, [(0.0, 7.5), (15.0, 7.5), (18.5, 0.0)], centre=(0.0, 25.0), n=10)
    return p


def aisle(p, s):
    """One low side of the church, with its windows on the outer wall."""
    low = Block(p, rect(5.5, 36.0, s * 11.7, 5.0))
    for side in low.sides:
        side.wall(WHITE, 0.0, 9.0)
    for across in columns(low.sides[1 if s > 0 else 3], 7, 0.3, 2.0):
        low.sides[1 if s > 0 else 3].pane(across, (2.5, 6.8), NEAR)
    low.lid(TAR, 9.0)


def church_front(p):
    """The flat front between the towers: a door under an arch, a round window and a row of small ones."""
    front = Block(p, rect(13.4, 3.0, 0.0, -20.5))
    face = front.sides[0]
    for across in columns(face, 5, 0.3, 1.2):
        face.pane(across, (20.3, 22.8), NEAR)
    for side in front.sides:
        side.wall(WHITE, 0.0, 24.0)
    front.lid(WHITE, 24.0)
    lib.lathe(p, GREY, [(-22.3, 3.2), (-21.9, 3.2)], centre=(0.0, 16.0), axis="y", n=12)
    lib.lathe(p, "glass_green", [(-22.36, 2.6), (-22.2, 2.6)], centre=(0.0, 16.0), axis="y", n=12)
    arched(face, GREY, 6.7, 2.4, (0.0, 5.2), 0.3, 6, False)
    doorway(face, 6.7, 3.2, 4.6, WOOD, 2, 0.45)


def church_tower(p, s):
    """One of the two towers, with a door, a belfry, four pinnacles and an eight-sided spire."""
    tower = Block(p, rect(7.6, 7.6, s * 10.5, -18.8))
    for side in tower.sides:
        side.wall(WHITE, 0.0, 34.0)
        arched(side, GREY, 3.8, 1.5, (24.5, 30.0), NEAR, 5)
        side.pane((3.1, 4.5), (13.0, 19.0), NEAR)
    arched(tower.sides[0], GREY, 3.8, 1.7, (0.0, 4.2), 0.3, 6, False)
    doorway(tower.sides[0], 3.8, 2.4, 3.6, WOOD, 2, 0.45)
    for z in (11.0, 22.5, 33.2):
        tower.ledge(WHITE, z, 0.7, 0.35)
    tower.lid(WHITE, 34.0)
    for a in SIDES:
        for b in SIDES:
            spire(p, WHITE, (s * 10.5 + a * 3.2, -18.8 + b * 3.2), [(33.9, 0.6), (37.0, 0.6), (41.0, 0.0)])
    lib.lathe(p, WHITE, [(33.9, 2.9), (38.5, 2.9), (38.5, 3.2), (39.1, 3.2), (57.0, 0.25), (58.0, 0.0)], centre=(s * 10.5, -18.8), n=8, phase=pi / 8)


@piece("HillTower")
def hill_tower():
    """A white lookout on a hill: a round shaft with twelve deep flutes on a low square base, a ring of tall openings at the top, and a shallow cap."""
    p = lib.Prop("GB_HillTower_01")
    foot = Block(p, rect(24.0, 22.0))
    for side, n in zip(foot.sides, (5, 5, 5, 5)):
        side.grid(CONCRETE, (0.0, 7.5), columns(side, n, 0.34, 1.5), [(1.2, 5.6)], 0.5, fill=kit.only((CONCRETE,), *(((2, 0),) if side is foot.sides[0] else ())))
    doorway(foot.sides[0], 12.0, 3.0, 6.2, DARK, 2, 0.3)
    cap(foot, CONCRETE, 8.4, 0.9)
    n = 12

    def fluted(r, z):
        points = []
        for k in range(n):
            for turn, reach in ((-11.0, 1.0), (11.0, 1.0), (15.0, 0.9)):
                a = 2 * pi * k / n + radians(turn)
                points.append((r * reach * cos(a), r * reach * sin(a), z))
        return points
    lib.skin(p, WHITE, [fluted(8.0, 7.5), fluted(7.2, 50.0)])
    drum = Block(p, circle(7.0, 12))
    drum.lid(WHITE, 49.9, up=False)
    for side in drum.sides:
        side.wall(WHITE, 49.9, 61.0)
        side.quad(DARK, (0.9, side.wide - 0.9), (51.5, 58.8), NEAR)
    drum.ring(WHITE, [(0.0, 60.2), (0.5, 60.5), (0.5, 61.3), (-2.0, 62.6)])
    drum.ring(SLATE, [(-2.0, 62.6), (-5.0, 64.0)])
    drum.lid(SLATE, 64.0, -5.0)
    return p


# ===== Downtown ===================================================================================================

@piece("TaperTower")
def taper_tower():
    """A slim white tower of our own for the spot where the city's best known one stands: four upright square stages, each narrower than the last and with a
    dark joint under it, and a steel mast."""
    p = lib.Prop("GB_TaperTower_01")
    stages = ((22.5, 11.0, 104.0, 7, 12), (16.5, 107.0, 168.0, 5, 8), (11.0, 171.0, 210.0, 3, 5), (6.5, 213.0, 235.0, 2, 3))
    lobby = Block(p, rect(53.0, 53.0))
    for side in lobby.sides:
        doors = [(26.5, 7.0, 5.0)] if side is lobby.sides[0] else []
        dotted(side, CONCRETE, (0.0, 9.0), columns(side, 9, 0.74, 1.0), [(0.6, 7.2)], FAR, doors)
    doorway(lobby.sides[0], 26.5, 7.0, 5.0, STEEL, 3, 0.35)
    cap(lobby, CONCRETE, 9.9, 0.9)
    for half, z, top, n, rows in stages:
        lib.block(p, DARK, (-half * 0.9, -half * 0.9, z - 3.2), (half * 0.9, half * 0.9, z + 0.1))
        stage = Block(p, rect(half * 2, half * 2))
        for side in stage.sides:
            dotted(side, WHITE, (z, top), columns(side, n, 0.62, 1.6), even(z + 1.5, top - 2.0, rows, 0.7), FAR)
        stage.lid(WHITE, z, up=False)
        cap(stage, WHITE, top + 0.9, 0.9, out=0.3)
    spire(p, STEEL, (0.0, 0.0), [(234.9, 1.0), (248.0, 0.7), (260.0, 0.0)])
    return p


def bayed(p, wall, size, up, counts, rows):
    """One stage of a tower whose walls are folded into pointed bays all the way round, a pane on both faces of every fold."""
    (w, d), (low, top), (n, m) = size, up, counts
    out, points = 1.5, []
    for (x0, y0), (x1, y1), k in (((-w, -d), (w, -d), n), ((w, -d), (w, d), m), ((w, d), (-w, d), n), ((-w, d), (-w, -d), m)):
        dx, dy = (x1 - x0) / k, (y1 - y0) / k
        size_ = (dx * dx + dy * dy) ** 0.5
        for j in range(k):
            points += [(x0 + dx * j, y0 + dy * j), (x0 + dx * (j + 0.5) + dy / size_ * out, y0 + dy * (j + 0.5) - dx / size_ * out)]
    block = Block(p, points)
    for side in block.sides:
        side.wall(wall, low, top)
        for row in rows:
            side.pane((0.9, side.wide - 0.9), row, FAR)
    ribs(p, wall, (points, points), up, 0.5, 0.35)
    return block


@piece("GraniteBays")
def granite_bays():
    """A broad dark red granite tower of 1969 with pointed bays all the way up, whose top steps back twice under a roof house."""
    p = lib.Prop("GB_GraniteBays_01")
    lobby = Block(p, rect(66.0, 37.0))
    for side, n in zip(lobby.sides, (9, 5, 9, 5)):
        doors = [(33.0, 8.0, 6.0)] if side is lobby.sides[0] else []
        dotted(side, "metal_dark", (0.0, 13.0), columns(side, n, 0.8, 0.6), [(0.6, 11.0)], FAR, doors)
    doorway(lobby.sides[0], 33.0, 8.0, 6.0, STEEL, 3, 0.35)
    lobby.lid(ROOF, 13.0)
    for (w, d), up, counts, rows in (((35.0, 20.0), (12.0, 192.0), (9, 5), 18), ((27.0, 16.0), (192.0, 218.0), (7, 4), 2), ((17.0, 12.0), (218.0, 236.0), (4, 3), 1)):
        block = bayed(p, GRANITE, (w, d), up, counts, even(up[0] + 2.0, up[1] - 3.0, rows, 0.82))
        block.lid(ROOF, up[1])
        if up[0] < 20.0:
            block.lid(GRANITE, up[0], up=False)
    lib.block(p, GRANITE, (-9.0, -6.0, 235.9), (9.0, 6.0, 240.0))
    return p


@piece("RoundTaper")
def round_taper():
    """A plain round glass tower of our own, the tallest of the skyline: straight for half its height, then leaning in to a plain dark top."""
    p = lib.Prop("GB_RoundTaper_01")
    n = 14
    lobby = Block(p, circle(25.0, n))
    for k, side in enumerate(lobby.sides):
        side.wall("office_grey", 0.0, 14.0)
        if k != n - 1:
            side.pane((0.6, side.wide - 0.6), (0.8, 12.0), FAR)
    ribs(p, "office_grey", (circle(25.0, n), circle(25.0, n)), (0.0, 14.0))
    doorway(lobby.sides[n - 1], lobby.sides[n - 1].wide / 2, 7.0, 6.0, STEEL, 3, 0.35)
    rings = ((25.0, 14.0), (25.0, 170.0), (23.0, 232.0), (18.5, 282.0), (14.5, 306.0))
    for (r0, z0), (r1, z1), rows in zip(rings, rings[1:], (14, 6, 5, 2)):
        tapered(p, GRIT, (circle(r0, n), circle(r1, n)), (z0, z1), even(z0 + 0.5, z1 - 0.5, rows, 0.84), 2, 0.84)
        ribs(p, GRIT, (circle(r0, n), circle(r1, n)), (z0, z1))
    tapered(p, DARK, (circle(14.5, n), circle(11.8, n)), (306.0, 322.0), (), 1, panes=False)
    Block(p, circle(11.8, n)).ring(STEEL, [(0.0, 322.0), (0.0, 326.0), (-0.8, 326.0), (-0.8, 322.0)])
    Block(p, circle(11.8, n)).lid(ROOF, 322.0)
    return p


@piece("DomeHall")
def dome_hall():
    """A civic palace of 1915: a wide grey stone block with columns in front and behind, a ring of columns on its roof, and a tall copper dome with a gold
    lantern."""
    p = lib.Prop("GB_DomeHall_01")
    wall = GRIT
    body = Block(p, rect(120.0, 86.0))
    for side, n in zip(body.sides, (19, 13, 19, 13)):
        dotted(side, wall, (0.0, 24.0), columns(side, n, 0.4, 1.5), [(1.5, 5.5), (8.5, 15.0), (17.6, 20.4)], NEAR, [(60.0, 34.0, 24.0)] if side.wide > 100 else [])
    body.ledge(wall, 6.6, 0.6, 0.5)
    body.ring(wall, [(0.0, 22.2), (1.0, 22.8), (1.0, 24.0), (-0.6, 24.6), (-0.6, 23.6)])
    body.lid(ROOF, 23.6, -0.6)
    for side in body.sides[::2]:                                             # a temple front in the middle of both long sides
        side.box(wall, (43.0, 77.0), (0.0, 7.4), 4.0, -0.1)
        for k in range(6):
            side.column(wall, 46.0 + 5.6 * k, (7.4, 21.0), 0.85, 2.8, 8)
        side.box(wall, (43.0, 77.0), (21.0, 23.8), 4.2, -0.1)
        side.gable(wall, (43.0, 77.0), 23.8, 5.6, 4.2, -6.0)
        for u in (48.8, 54.4, 60.0, 65.6, 71.2):
            side.pane((u - 1.1, u + 1.1), (9.0, 18.5), NEAR)
        for u in (52.0, 60.0, 68.0):
            doorway(side, u, 3.2, 5.0, GOLD, 2, 4.2)
    drum = Block(p, circle(16.0, 16))
    for side in drum.sides:
        side.wall(wall, 23.5, 52.0)
        side.pane((1.9, side.wide - 1.9), (36.0, 45.0), FAR)
    drum.ledge(wall, 31.0, 1.6, 2.4)
    for k in range(16):
        a = 2 * pi * k / 16 - pi / 2 + pi / 16
        lib.lathe(p, wall, [(32.5, 0.75), (47.2, 0.65)], centre=(17.4 * cos(a), 17.4 * sin(a)), n=5)
    drum.ring(wall, [(0.0, 47.0), (2.3, 47.0), (2.3, 49.0), (0.0, 49.0)])
    drum.ring(wall, [(0.0, 51.2), (0.8, 51.4), (0.8, 52.2), (-0.5, 52.2)])
    lib.lathe(p, COPPER, [(52.1, 15.4), (58.0, 14.6), (64.0, 12.2), (69.0, 8.6), (72.0, 4.4)], n=16, phase=pi / 16)
    lib.lathe(p, GOLD, [(71.9, 4.9), (72.8, 4.9), (72.8, 3.2), (81.0, 3.0), (81.0, 3.7), (82.0, 3.7), (86.0, 1.0), (94.0, 0.0)], n=8, phase=pi / 8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
