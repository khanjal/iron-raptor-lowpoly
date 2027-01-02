"""Buildings of the streets inside Chicago's elevated loop and along its park, each after the kind and size of a real one with details of its own, as shells.

Run:  blender --python art/scripts/chicago_loop.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/chicago-corners.md. No real name, logo or sign text.
"""

import sys
from math import hypot, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import facade_kit as kit
from facade_kit import DARK, GOLD, ROOF, STEEL, STONE, TAR, Block, bays, rect, storeys
from landmark_kit import FAR, NEAR, arched, cap, columns, dial, doorway, dotted, even, spire, tier

PIECES, piece = lib.registry()
COPPER, GLASSY = "siding_green", "office_dark"


# ===== The canyon of the banks ====================================================================================

def notched_wings(p, colours):
    """The middle of the exchange: two wings to the street and a deep notch between them, sixty metres of piers and upright strips of window."""
    wall, dark = colours
    wings = [(-26.5, -30.0), (-11.5, -30.0), (-11.5, -15.0), (11.5, -15.0), (11.5, -30.0), (26.5, -30.0), (26.5, 24.0), (-26.5, 24.0)]
    block = Block(p, wings)
    for side, n in zip(block.sides, (3, 3, 4, 3, 3, 10, 10, 10)):
        head = 82.0 if side is block.sides[2] else 94.0                      # the clock's stone covers the top of the notch
        rows = even(34.5, head - 2.0, round(head / 13.0), 0.66)
        cols = columns(side, n, 0.44, 1.5)
        side.grid(wall, (33.0, 94.0), cols, [(34.3, head - 1.0)], 0.6, fill=lambda i, j: (dark,))
        for across in cols:
            for row in rows:
                side.pane(across, row, FAR - 0.6)
    cap(block, wall, 95.0, 1.0)


@piece("BoardTower")
def board_tower():
    """A limestone exchange of 1930 that closes a street: a broad foot with three tall windows, two wings with a deep notch between them, a clock over the
    notch, and a tower with a copper roof cut off under a small lantern."""
    p = lib.Prop("GB_BoardTower_01")
    wall, dark = STONE, "fabric_grey"
    foot = Block(p, rect(53.0, 60.0))
    for side, n in zip(foot.sides, (9, 10, 9, 10)):
        cols = columns(side, n, 0.5, 1.6)
        front = side is foot.sides[0]
        side.grid(wall, (0.0, 33.0), cols[:2] + cols[-2:] if front else cols, [(0.9, 6.5), (8.5, 19.5), (21.5, 31.0)], 0.6)
    front = foot.sides[0]
    for u in (16.5, 26.5, 36.5):                                             # the trading hall's windows, and a door under each
        arched(front, dark, u, 3.5, (9.5, 25.0), 0.15, 6, False)
        arched(front, DARK, u, 2.9, (10.0, 25.0), 0.3, 6)
        doorway(front, u, 4.4, 6.5, DARK, 2, 0.3)
    cap(foot, wall, 34.0, 1.1)
    notched_wings(p, (wall, dark))
    stele = Block(p, rect(13.0, 2.4, 0.0, -15.2))
    for side in stele.sides:
        side.wall(wall, 83.0, 101.0)
    stele.ledge(wall, 99.6, 0.9, 0.35)
    stele.lid(wall, 101.0)
    stele.lid(wall, 83.0, up=False)
    dial(stele.sides[0], 6.5, 92.0, 3.9, NEAR)
    for wide, deep, z, top, n, rows in ((32.0, 34.0, 94.0, 146.0, 6, 5), (27.0, 28.0, 146.0, 155.0, 5, 1)):
        plan = rect(wide, deep, 0.0, 4.0)
        tier(p, plan, (z, top), (n,) * 4, (wall, dark), even(z + (8.5 if z < 100 else 1.5), top - 2.5, rows, 0.66), share=0.44, depth=0.6, gap=FAR, edge=2.0,
             ends=(0.8, 1.8))
        cap(Block(p, plan), wall, top + 1.0, 1.0)
    spire(p, COPPER, (0.0, 4.0), [(155.1, 12.6), (156.4, 12.6), (174.0, 3.4)])
    spire(p, wall, (0.0, 4.0), [(173.9, 2.6), (178.0, 2.6)], 8)
    spire(p, COPPER, (0.0, 4.0), [(177.9, 3.1), (181.0, 0.5), (184.0, 0.0)], 8)
    return p


def court_block_wall(side, paint, top, front):
    """A street side of the red block: a stone foot behind round columns, brick floors in groups that end in arches, slim piers. In the front the two
    bays in the middle are left to the entrance."""
    wall, base, trim = paint
    n, skip = 14, (6, 7) if front else ()
    cols, share = columns(side, n, 0.52, 1.0), (side.wide - 2.0) / n
    side.grid(base, (0.0, 10.5), columns(side, n, 0.62, 1.0), [(0.7, 4.4), (5.6, 9.2)], 0.6, fill=lambda i, j: (base,) if i in skip else None)
    for z, floors in ((10.5, 3), (26.5, 3), (42.5, 2)):
        side.grid(wall, (z, z + floors * 4.0), cols, storeys(z, floors, 4.0, 0.9, 2.3), 0.4)
    for z in (22.5, 38.5):                                                   # the floors that end in arches
        side.wall(wall, z, z + 4.0)
        for a, b in cols:
            arched(side, DARK, (a + b) / 2, (b - a) / 2, (z + 0.5, z + 2.3), NEAR, 4)
    for k in range(0, n + 1, 2):
        u = min(max(1.0 + share * k, 0.5), side.wide - 0.5)
        side.slab(wall, (u - 0.45, u + 0.45), (10.5, top - 0.6), 0.45, 0.0, "lr")
    for k in range(1, n):
        if not skip or k not in (6, 7, 8):
            side.column(trim, 1.0 + share * k, (0.0, 4.9), 0.42, 0.5, 6, cap=False)
    for span in ((0.3, 19.6), (32.4, side.wide - 0.3)) if front else ((0.3, side.wide - 0.3),):
        side.slab(trim, span, (4.9, 5.4), 0.95, 0.0)
    side.wall(wall, 50.5, top)


@piece("RedCourtBlock")
def red_court_block():
    """A red-brown office block of the 1880s round a court: two floors of rough stone with round columns, brick above with rows of arches, slim piers,
    and small turrets with pointed caps."""
    p = lib.Prop("GB_RedCourtBlock_01")
    wall, base, trim, well, top = "rust", "fabric_brown", "rust_dark", 11.0, 51.5
    body = Block(p, rect(52.0, 50.0))
    for side in (body.sides[0], body.sides[1], body.sides[3]):
        court_block_wall(side, (wall, base, trim), top, side is body.sides[0])
    back = body.sides[2]
    dotted(back, base, (0.0, 10.5), columns(back, 14, 0.52, 1.0), [(1.2, 4.0), (6.2, 9.0)], NEAR)
    dotted(back, wall, (10.5, top), columns(back, 14, 0.52, 1.0), storeys(10.5, 10, 4.0, 0.9, 2.3), NEAR)
    front = body.sides[0]
    front.quad(base, (22.2, 29.8), (0.1, 10.0), 0.02)                        # plain stone round the arch
    arched(front, trim, 26.0, 3.5, (0.0, 5.6), 0.3, 8, False)                # the entrance, one wide arch
    arched(front, DARK, 26.0, 2.8, (0.0, 5.6), 0.45, 8, False)
    doorway(front, 26.0, 4.4, 4.6, GOLD, 3, 0.5)
    for z, out in ((10.1, 0.6), (26.1, 0.5), (42.1, 0.5)):
        body.ledge(trim, z, 0.6, out)
    body.ledge(wall, top - 0.7, 0.7, 0.7)
    for x, y, r in ((-25.6, -24.6, 1.3), (25.6, -24.6, 1.3), (-7.14, -25.2, 0.82), (7.14, -25.2, 0.82), (-25.6, 24.6, 1.3), (25.6, 24.6, 1.3)):
        lib.lathe(p, wall, [(43.5, 0.2), (46.0, r), (52.6, r)], centre=(x, y), n=8)
        lib.lathe(p, trim, [(52.5, r + 0.35), (53.0, r + 0.35), (55.8, 0.0)], centre=(x, y), n=8)
    court = Block(p, rect(well * 2, well * 2))
    for k in range(4):                                                       # the court: white-tiled walls that look inward
        inner = kit.Side(p, court.points[(k + 1) % 4], court.points[k])
        dotted(inner, "porcelain", (0.0, top), columns(inner, 5, 0.5, 1.2), storeys(6.0, 11, 4.0, 0.9, 2.3), NEAR)
    out, hole = body.loop(0.0, top), court.loop(0.0, top)
    for k in range(4):
        inlay.face(p, ROOF, [out[k], out[(k + 1) % 4], hole[(k + 1) % 4], hole[k]])
    lib.block(p, GLASSY, (-well, -well, 0.0), (well, well, 5.4))
    return p


@piece("ColumnBank")
def column_bank():
    """A grey stone bank of the 1920s: six tall columns across its front over a few steps, eleven plain floors, a low top storey under a deep cornice."""
    p = lib.Prop("GB_ColumnBank_01")
    wall, dark = "concrete", "fabric_grey"
    body = Block(p, rect(50.0, 46.0, 0.0, 2.0))
    low, high, top = 21.0, 66.0, 74.0
    spots = bays(6.0, 44.0, 5, 3.0)
    for side, n in zip(body.sides, (11, 10, 11, 10)):
        cols = columns(side, n, 0.44, 1.6)
        if side is body.sides[0]:
            side.grid(wall, (0.0, low), spots, [(0.8, 6.4), (7.6, 17.0)], 0.6, fill=lambda i, j: (dark,) if j == 0 else None)
        else:
            side.grid(wall, (0.0, low), cols, [(1.2, 5.6), (7.6, 17.0)], 0.5)
        dotted(side, wall, (low, high), cols, storeys(low, 11, 4.0, 1.5, 2.3), NEAR)
        side.grid(wall, (high, top), cols, [(high + 2.6, high + 5.8)], 0.4)
    front = body.sides[0]
    kit.steps(front, wall, (4.0, 46.0), 4, 0.2, 0.45, 3.6)
    front.slab(wall, (4.0, 46.0), (0.0, 0.8), 3.6, 0.0, "lrt")
    for k in range(6):                                                       # columns between the windows, with an entablature along them
        front.column(wall, 6.0 + 7.6 * k, (0.8, 17.6), 1.15, 2.1, 10)
    front.box(wall, (4.2, 45.8), (17.6, 20.6), 3.7, -0.1)
    front.box(wall, (3.8, 46.2), (20.6, 21.4), 4.1, -0.1)
    for across in spots[1:4]:
        doorway(front, sum(across) / 2, 3.0, 6.4, GOLD, 2, 0.1, 0.8)
    for z, out in ((low + 0.4, 0.5), (high - 0.3, 0.7)):
        for side in body.sides if z > 40 else body.sides[1:]:
            side.slab(wall, (0.0, side.wide), (z, z + 0.9), out, 0.0)
    body.ring(wall, [(0.0, top - 1.4), (0.8, top - 0.9), (1.5, top), (1.5, top + 0.9), (-0.5, top + 1.0), (-0.5, top)])
    body.lid(ROOF, top, -0.5)
    kit.hut(p, wall, (-8.0, 0.0, top), (8.0, 9.0, top + 4.0), DARK)
    return p


# ===== State Street ===============================================================================================

def corner_clock(p, at, z):
    """A big dark clock with four faces and a gilded roof that hangs from the corner of a building on a bracket."""
    x, y = at
    case = Block(p, rect(2.9, 2.9, x, y))
    for side in case.sides:
        side.wall(DARK, z, z + 3.3)
        dial(side, 1.45, z + 1.65, 1.15, 0.05, marks=4)
    case.lid(DARK, z, up=False)
    case.ring(GOLD, [(0.0, z + 3.3), (0.3, z + 3.3), (0.3, z + 3.6), (-1.0, z + 4.6)])
    case.lid(GOLD, z + 4.6, -1.0)
    spire(p, DARK, at, [(z - 1.5, 0.05), (z + 0.05, 0.7)])
    for h in (z + 0.6, z + 2.8):
        lib.rod(p, DARK, (x, y, h), (x + 2.9, y + 2.9, h), 0.16, n=4)


@piece("GrandStore")
def grand_store():
    """A great department store of the 1900s: show windows under three floors of granite, wide windows above, a row of columns round the top, four columns
    at the door, and a clock out over the corner."""
    p = lib.Prop("GB_GrandStore_01")
    wall, trim = "siding_grey", STONE
    body = Block(p, rect(50.0, 52.0))
    low, high, top = 15.0, 35.4, 44.0
    for side in body.sides:
        n, front = 9, side is body.sides[0]
        wide = columns(side, n, 0.7, 1.2)
        middle = ((4, 0),) if front else ()
        side.grid(wall, (0.0, low), wide, [(0.6, 4.6), (6.0, 9.2), (10.4, 13.6)], 0.6, fill=kit.only((wall,), *middle))
        side.grid(wall, (low, high), wide, storeys(low, 5, 4.0, 0.9, 2.5), 0.45, bars=(DARK, "post"))
        side.grid(trim, (high, top), columns(side, n * 2, 0.6, 1.2), [(high + 1.0, high + 7.2)], 0.9)
    front = body.sides[0]
    front.slab(trim, (15.8, 34.2), (0.0, 0.3), 3.0, 0.0, "lrt")
    for u in (17.07, 22.36, 27.64, 32.93):
        front.column(trim, u, (0.3, 13.9), 0.75, 1.7, 8)
    front.box(trim, (15.9, 34.1), (13.9, 15.6), 2.8, -0.1)
    doorway(front, 25.0, 3.7, 4.9, DARK, 2, 0.25)
    for side in body.sides:
        spans = ((0.0, 15.9), (34.1, side.wide)) if side is front else ((0.0, side.wide),)
        for span in spans:
            side.slab(wall, span, (low - 0.5, low + 0.3), 0.5, 0.0)
        side.slab(trim, (0.0, side.wide), (high - 0.3, high + 0.4), 0.6, 0.0)
    body.cornice(trim, top - 0.1, 1.0, 1.4)
    body.parapet(wall, top, 1.0, over=0.0)
    kit.hut(p, wall, (-9.0, 4.0, top), (3.0, 14.0, top + 5.0), DARK)
    kit.tank(p, (12.0, 12.0), top, (2.0, 4.0), 3.0)
    corner_clock(p, (-27.2, -28.2), 6.5)
    return p


# ===== Along the park =============================================================================================

def slope(y):
    """How high the slanting roof is at a depth."""
    return 124.0 + (y + 21.0) / 42.0 * 52.8


def striped_wall(side, wall, low):
    """A white wall with a band of windows at every floor, cut off along the slanting roof."""
    ya, yb = side.a.y, side.a.y + side.u.y * side.wide
    side.face(wall, [(0.0, low, 0.0), (side.wide, low, 0.0), (side.wide, slope(yb), 0.0), (0.0, slope(ya), 0.0)])
    n = max(3, round(side.wide / 9.0))
    for v0, v1 in storeys(low, 42, 4.0, 1.2, 2.2):
        a, b = 0.5, side.wide - 0.5
        if v1 + 1.0 > max(slope(ya), slope(yb)):
            break
        if v1 + 1.0 > min(slope(ya), slope(yb)):
            edge = (v1 + 1.0 - slope(ya)) / (slope(yb) - slope(ya)) * side.wide
            a, b = (edge, b) if yb > ya else (a, edge)
        if b - a > 1.5:
            fit = max(1, round((b - a) / side.wide * n))
            for across in bays(a, b, fit, (b - a) / fit - 0.25):
                side.pane(across, (v0, v1), NEAR)


@piece("SlantTower")
def slant_tower():
    """A tower of white and glass bands from the 1980s with a prow to the park, cut off by one slanting plane, so that its roof is a diamond leaning to
    the front."""
    p = lib.Prop("GB_SlantTower_01")
    wall, low = "paint_white", 9.0
    body = Block(p, [(0.0, -21.0), (21.0, -5.0), (21.0, 21.0), (-21.0, 21.0), (-21.0, -5.0)])
    fronts = (body.sides[0], body.sides[4])
    for side in body.sides:
        doors = [(side.wide / 2, 4.6, 4.4)] if side in fronts else []
        dotted(side, GLASSY, (0.0, low), columns(side, 5, 0.84, 0.4), [(0.5, 7.6)], NEAR, doors)
        for door in doors:
            doorway(side, *door, STEEL, 2, 0.3)
        striped_wall(side, wall, low)
    body.ledge(wall, low - 0.4, 0.8, 0.4)
    inlay.face(p, wall, [(x, y, slope(y)) for x, y in body.points])
    rise = 52.8 / 42.0
    up = [c * FAR / hypot(1.0, rise) for c in (-rise, 1.0)]                  # the roof's own bands stand off along its slope
    for k in range(13):
        y0, y1 = -18.6 + 3.0 * k, -16.9 + 3.0 * k
        half = [min(21.0, (y + 21.0) / 16.0 * 21.0) - 0.9 for y in (y0, y1)]
        inlay.face(p, GLASSY, [(x, y + up[0], slope(y) + up[1]) for x, y in ((-half[0], y0), (half[0], y0), (half[1], y1), (-half[1], y1))])
    return p


@piece("ChevronTower")
def chevron_tower():
    """A tall grey tower of 1990 seen across the park: a square shaft whose front and back end in a gable, two narrower steps that do the same, and an eight-sided
    spire."""
    p = lib.Prop("GB_ChevronTower_01")
    wall, trim = "siding_grey", "office_grey"
    steps = ((42.0, 42.0, 0.0, 200.0, 11.0, 6, 13), (33.0, 36.0, 200.0, 236.0, 19.0, 5, 2), (24.0, 30.0, 236.0, 262.0, 15.0, 4, 1))
    for wide, deep, z, top, first, n, rows in steps:
        block = Block(p, rect(wide, deep))
        for k, side in enumerate(block.sides):
            dotted(side, wall, (z, top), columns(side, n, 0.62, 1.6), even(z + (2.0 if k % 2 and z > 1.0 else first), top - 2.0, rows + (k % 2 if z > 1.0 else 0), 0.8), FAR)
            if k % 2 == 0:
                side.gable(trim, (0.0, side.wide), top, wide * 0.42, 0.25, -3.5)
        block.lid(ROOF, top)
        if z < 1.0:
            doorway(block.sides[0], 21.0, 9.0, 8.0, STEEL, 3, 0.4)
    lib.lathe(p, trim, [(261.9, 11.0), (266.0, 11.0), (286.0, 1.0), (303.0, 0.1)], n=8, phase=pi / 8)
    return p


@piece("WhiteShaft")
def white_shaft():
    """A plain white tower of the 1970s seen across the park: one square shaft with cut corners and narrow upright windows from a tall lobby to a dark band
    under the roof."""
    p = lib.Prop("GB_WhiteShaft_01")
    wall, w, c = "enamel_white", 29.5, 3.6
    body = Block(p, [(-w + c, -w), (w - c, -w), (w, -w + c), (w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c)])
    low, high, top = 13.0, 318.0, 334.0
    for side in body.sides:
        if side.wide < 10.0:
            side.wall(wall, 0.0, top)
            continue
        doors = [(side.wide / 2, 9.0, 6.0)] if side is body.sides[0] else []
        dotted(side, wall, (0.0, top), columns(side, 12, 0.46, 0.8), [(0.8, low - 1.5), *even(low, high, 9, 0.94)], FAR, doors)
        for door in doors:
            doorway(side, *door, STEEL, 3, 0.4)
        side.quad(DARK, (0.8, side.wide - 0.8), (high + 3.0, high + 11.0), FAR)
    cap(body, wall, top + 0.9)
    lib.block(p, TAR, (-14.0, -14.0, top + 0.1), (14.0, 14.0, top + 4.5))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
