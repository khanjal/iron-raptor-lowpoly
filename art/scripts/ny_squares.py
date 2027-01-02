"""Buildings round Times Square and at the Flatiron corner of New York, after the real ones in outline and size, as shells for the view from a window.

Run:  blender --python art/scripts/ny_squares.py
Which street each front looks on, sizes, sources and parts are in docs/assets/briefs/new-york-corners.md. No real name, logo or sign text.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import (AMBER, BLACK, CONCRETE, CREAM, DARK, GLOW_RED, GREY, ROOF, STEEL, STONE, TAR, WARM, Block, bays, rect, storeys)
from landmark_kit import FAR, NEAR, arched, cap, colonnade, columns, dial, doorway, dotted, even, spire, striped, tier

PIECES, piece = lib.registry()
GLASS_WALL, LIME, MARBLE, BRIGHT, CYAN, VIOLET = "office_dark", "linen", "porcelain", "glow_white", "glow_cyan", "glow_violet"
SIDES = (-1, 1)


# ===== Times Square ===============================================================================================

@piece("SignTower")
def sign_tower():
    """The thin tower at the south end of the square: lit screens one over the other up its narrow front, glass sides, and the ball on its pole."""
    p = lib.Prop("GB_SignTower_01")
    low = Block(p, [(-3.05, -21.3), (3.05, -21.3), (9.0, 21.3), (-9.0, 21.3)])
    step, top = 96.0, 111.0
    front, right, back, left = low.sides
    front.wall(DARK, 0.0, step)
    for side, n in ((right, 9), (left, 9), (back, 4)):
        dotted(side, GLASS_WALL, (0.0, step), columns(side, n, 0.86, 0.5), [(0.6, 5.2), *even(6.5, step - 1.5, 15, 0.8)],
               doors=[(back.wide / 2, 4.0, 4.6)] if side is back else ())
    doorway(back, back.wide / 2, 4.0, 4.6, STEEL)
    cap(low, STEEL, step + 0.9)
    high = Block(p, [(-6.55, 4.0), (6.55, 4.0), (8.9, 21.2), (-8.9, 21.2)])   # the part by 42nd Street stands higher
    for side, n in zip(high.sides, (3, 4, 4, 4)):
        dotted(side, GLASS_WALL, (step, top - 0.9), columns(side, n, 0.86, 0.5), even(step + 2.0, top - 1.5, 2, 0.8))
    cap(high, STEEL, top)
    frame = Block(p, rect(7.6, 1.6, 0.0, -21.9))                             # the frame that carries the screens, and the screens
    frame.ring(DARK, [(0.0, 7.0), (0.0, 103.0)])
    frame.lid(DARK, 103.0)
    frame.lid(DARK, 7.0, up=False)
    z = 8.0
    for tall, colour in ((4.0, AMBER), (15.0, CYAN), (9.0, GLOW_RED), (17.0, BRIGHT), (12.0, VIOLET), (15.0, WARM), (20.0, CYAN)):
        frame.sides[0].slab(colour, (0.3, 7.3), (z, z + tall - 0.5), 0.15)
        z += tall
    porch = Block(p, rect(4.4, 2.5, 0.0, -20.6))                              # the way in under the screens
    porch.ring(BLACK, [(0.0, 0.0), (0.0, 7.1)])
    doorway(porch.sides[0], 2.2, 3.6, 4.4, STEEL, out=0.15)
    lib.lathe(p, STEEL, [(top - 1.0, 0.45), (127.0, 0.2)], centre=(0.0, 6.5), n=6)
    lib.lathe(p, BRIGHT, [(119.2, 0.3), (120.2, 1.5), (121.1, 1.85), (122.0, 1.5), (123.0, 0.3)], centre=(0.0, 6.5), n=8)
    return p


@piece("GlobeTower")
def globe_tower():
    """A brick office building of 1926 that climbs in even steps from both sides to a clock on every face and a glass globe; a theater wing behind."""
    p = lib.Prop("GB_GlobeTower_01")
    wall, trim = "laminate", LIME
    wide, front = 61.0, -31.5
    plan = rect(wide, 27.0, 0.0, front + 13.5)
    base, z = 20.0, 68.0
    foot = Block(p, plan)
    for side, n in zip(foot.sides, (9, 4, 0, 4)):
        if not n:                                                            # the theater stands against it
            side.wall(trim, 0.0, base)
            continue
        side.grid(trim, (0.0, base), columns(side, n, 0.66, 1.4), [(0.5, 5.0), (7.0, 17.6)], 0.6)
    shaft = tier(p, plan, (base, z), (13, 6, 0, 6), (wall, trim), storeys(base, 12, 4.0, 1.1, 2.2), share=0.46)
    for across in columns(shaft.sides[2], 9, 0.4):                           # the back has windows where it clears the theater
        for row in storeys(base, 12, 4.0, 1.1, 2.2)[7:]:
            shaft.sides[2].pane(across, row, NEAR)
    shaft.ledge(trim, base - 0.4, 0.8, 0.5)
    cap(shaft, trim, z + 0.9)
    steps = ((53.0, 24.0, 76.0), (46.0, 22.0, 84.0), (39.0, 20.0, 92.0), (32.0, 18.0, 99.0), (25.0, 16.0, 106.0))
    for w, d, top in steps:
        block = Block(p, rect(w, d, 0.0, front + 13.5))
        for side in block.sides:
            dotted(side, wall, (z, top), columns(side, round(side.wide / 4.6), 0.46), even(z + 1.5, top - 0.8, 2, 0.58))
        cap(block, trim, top + 0.9)
        z = top
    tower = Block(p, rect(15.5, 13.5, 0.0, front + 13.5))
    for side in tower.sides:
        side.wall(wall, z, 117.0)
        dial(side, side.wide / 2, 111.6, 3.8, face=LIME)
    cap(tower, trim, 117.9, 1.2)
    centre = (0.0, front + 13.5)
    spire(p, trim, centre, [(117.0, 5.0), (121.0, 4.6), (121.0, 3.6), (125.0, 3.2), (125.0, 2.2), (129.4, 1.5)])
    lib.lathe(p, "copper", [(129.3, 1.2), (130.4, 1.3)], centre=centre, n=10)
    lib.lathe(p, BRIGHT, [(130.3, 1.2), (131.4, 2.4), (133.2, 2.9), (135.0, 2.4), (136.1, 1.2), (136.3, 0.0)], centre=centre, n=10)
    lib.lathe(p, "copper", [(136.2, 0.3), (139.0, 0.0)], centre=centre, n=4)
    hall = Block(p, rect(wide - 0.4, 36.0, 0.0, front + 45.0))                # the theater wing, nearly blind
    for side, n in zip(hall.sides, (0, 5, 8, 5)):
        dotted(side, wall, (0.0, 44.0), columns(side, n, 0.3) if n else (), [(6.0, 9.0), (36.0, 40.0)])
    cap(hall, trim, 44.9)
    sign = foot.sides[0]                                                     # the arched entrance and its marquee
    arched(sign, DARK, wide / 2, 5.6, (0.0, 11.5), FAR)
    sign.slab(trim, (wide / 2 - 6.6, wide / 2 - 5.6), (0.0, 12.0), 0.6)
    sign.slab(trim, (wide / 2 + 5.6, wide / 2 + 6.6), (0.0, 12.0), 0.6)
    sign.box(DARK, (wide / 2 - 6.0, wide / 2 + 6.0), (5.0, 7.0), 3.6)
    sign.slab(WARM, (wide / 2 - 5.8, wide / 2 + 5.8), (5.3, 6.7), 3.75, 3.6)
    return p


def hotel_slab(p, wall, s, half, middle, top):
    """One of the hotel's two thin slabs: two strips of window on its ends, fifteen on the street side, none towards the court."""
    slab = Block(p, rect(11.0, 92.0, s * (half - 5.6), middle))
    for side in slab.sides:
        if side.n.x * s < -0.5:
            side.wall(wall, 36.0, top)
            continue
        n, share, tall = (2, 0.28, 0.7) if side.wide < 20 else (15, 0.4, 0.74)
        striped(side, (wall, DARK), (36.0, top), n, even(38.0, top - 8.0, 10, tall), share=share, depth=0.7, gap=FAR, edge=1.6, ends=(1.0, 7.0))
    cap(slab, wall, top + 0.9, 1.5)


@piece("AtriumHotel")
def atrium_hotel():
    """A concrete hotel of 1985: two tall slabs along the side streets, tied at the top by deep beams like a bridge, a glass court between them, and a
    long lit screen over the sidewalk."""
    p = lib.Prop("GB_AtriumHotel_01")
    wall, half, front, rear, top = CONCRETE, 31.7, -66.0, 66.0, 166.0
    foot = Block(p, rect(half * 2, rear - front))
    for side, n in zip(foot.sides, (7, 12, 7, 12)):
        rows = [(0.9, 5.0)] if side is foot.sides[0] else [(0.9, 5.0), *even(7.0, 34.0, 3, 0.7)]     # the screen covers the front's upper floors
        striped(side, (wall, DARK), (0.0, 36.0), n, rows, share=0.6, depth=0.8, edge=1.5)
    cap(foot, wall, 36.9, 1.2)
    doorway(foot.sides[0], half, 12.0, 5.0, STEEL, 4, 0.5)
    for s in SIDES:
        hotel_slab(p, wall, s, half, front + 47.0, top)
    inside = half - 11.1
    court = Block(p, rect(inside * 2, 70.0, 0.0, front + 47.0))              # the court, glazed between the slabs
    for side in (court.sides[0], court.sides[2]):
        dotted(side, GREY, (36.0, 150.0), columns(side, 6, 0.84), even(37.0, 149.0, 9, 0.84), FAR)
    court.lid(ROOF, 150.0)
    for y in (front + 4.0, front + 88.0):                                    # the beams across, two at each end, and the round room on top
        for z, tall in ((144.0, 7.0), (156.0, 11.0)):
            lib.block(p, wall, (-inside - 0.3, y - 2.6, z), (inside + 0.3, y + 2.6, z + tall))
    drum = (0.0, front + 24.0)
    lib.lathe(p, wall, [(149.9, 15.0), (160.0, 15.0), (160.0, 17.0), (163.0, 17.0)], centre=drum, n=16, phase=pi / 16)
    ring = Block(p, [(drum[0] + 16.4 * cos(2 * pi * (k + 0.5) / 16), drum[1] + 16.4 * sin(2 * pi * (k + 0.5) / 16)) for k in range(16)])
    for side in ring.sides:
        dotted(side, DARK, (162.9, 170.0), [(0.4, side.wide - 0.4)], [(164.0, 169.0)], FAR)
    ring.ring(wall, [(0.0, 170.0), (0.9, 170.0), (0.9, 172.0), (-6.0, 174.9)])
    ring.lid(wall, 174.9, -6.0)
    face = foot.sides[0]                                                     # the long screen, in panels of light
    face.box(DARK, (1.0, half * 2 - 1.0), (10.0, 33.5), 1.4, -0.1)
    for k, colour in enumerate((CYAN, WARM, VIOLET, BRIGHT, AMBER)):
        a = 1.6 + 12.1 * k
        face.slab(colour, (a, a + 11.7), (10.6, 32.9), 1.6, 1.4)
    return p


@piece("ProwTower")
def prow_tower():
    """A tower of blue glass from 1990 with a pointed front like a ship's bow that runs up into an open steel spire, and a lower green part beside it."""
    p = lib.Prop("GB_ProwTower_01")
    blue, green, top = "fabric_blue", "tile_green", 176.0
    foot = Block(p, rect(55.0, 57.0))
    for side, n in zip(foot.sides, (7, 7, 7, 7)):
        rows = [(0.9, 5.0)] if side is foot.sides[0] else [(0.9, 5.0), (7.0, 16.0)]     # lit screens cover the front's upper windows
        striped(side, (GREY, DARK), (0.0, 18.0), n, rows, share=0.78, depth=0.6, edge=1.0)
    for a, b, colour in ((3.0, 24.0, CYAN), (31.0, 52.0, WARM)):
        foot.sides[0].box(colour, (a, b), (6.6, 16.6), 0.5, -0.7)
    doorway(foot.sides[0], 27.5, 5.0, 5.0, STEEL)
    cap(foot, GREY, 18.9)
    body = Block(p, [(-12.0, -18.5), (-5.0, -18.5), (3.0, -27.0), (11.0, -18.5), (25.0, -18.5), (25.0, 24.0), (-12.0, 24.0)])
    for side in body.sides:
        n = max(1, round(side.wide / 7.0))
        dotted(side, blue, (18.0, top), columns(side, n, 0.84, 0.4), even(19.0, top - 2.0, 22, 0.72), FAR)
        for k in range(1, n):                                                # bright uprights between the panes
            u = 0.4 + (side.wide - 0.8) * k / n
            side.slab(STEEL, (u - 0.2, u + 0.2), (18.0, top), 0.5, 0.0, "lr")
    cap(body, STEEL, top + 0.9)
    wing = Block(p, rect(13.9, 40.0, -19.0, 3.0))
    for side, n in zip(wing.sides, (2, 0, 2, 6)):
        if n:
            dotted(side, green, (18.0, 112.0), columns(side, n, 0.84, 0.4), even(19.0, 110.0, 12, 0.7))
    cap(wing, STEEL, 112.9)
    lib.block(p, GREY, (-4.0, -6.0, top), (18.0, 14.0, 188.0))
    tip, feet = (3.0, -19.0, 214.0), ((3.0, -26.0), (-3.6, -18.8), (9.6, -18.8))
    for x, y in feet:                                                        # three legs, rings between them, one pole
        lib.rod(p, STEEL, (x, y, top), tip, 0.35, n=3)
    for k in (0.3, 0.6):
        ring = [(x + (tip[0] - x) * k, y + (tip[1] - y) * k, top + (tip[2] - top) * k) for x, y in feet]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            lib.rod(p, STEEL, a, b, 0.25, n=3)
    lib.lathe(p, STEEL, [(188.0, 0.5), (223.0, 0.15)], centre=(tip[0], tip[1]), n=4)
    lib.rod(p, STEEL, (3.0, -19.0, 188.3), (3.0, -5.9, 187.0), 0.3, n=3)
    return p


# ===== The Flatiron corner ========================================================================================

def canted(side, wall, across, up, out=0.7, flare=0.85, rim=0.25):
    """A shallow bay on a wall: a flat face a little wider than its windows `across`, two slanting cheeks, and its floor and roof."""
    (a, b), (low, high) = across, up
    foot = [(a - flare, 0.0), (a - rim, out), (b + rim, out), (b + flare, 0.0)]
    for (u, w), (u2, w2) in zip(foot, foot[1:]):
        side.face(wall, [(u, low, w), (u2, low, w2), (u2, high, w2), (u, high, w)])
    side.face(wall, [(u, high, w) for u, w in foot])
    side.face(wall, [(u, low, w) for u, w in foot[::-1]])


def flatiron_shaft(side, colours, up, cols):
    """Thirteen floors of paired piers and windows; on the two long sides three shallow bays stand out from the 7th floor to the 14th."""
    wall, spandrel = colours
    rows, (low, high) = storeys(up[0], 13, 4.0, 1.2, 2.2), up
    n, first, last = len(cols), 3, 11
    bay = {k for start in (2, n // 2 - 1, n - 4) for k in (start, start + 1)} if n > 7 else set()
    side.grid(wall, up, cols, [(low + 0.6, high - 0.6)], 0.35, fill=lambda i, j: (spandrel,))
    for k, across in enumerate(cols):
        for j, row in enumerate(rows):
            side.pane(across, row, 0.85 if k in bay and first <= j < last else NEAR - 0.35)
    foot, head = rows[first][0] - 0.9, rows[last - 1][1] + 0.9
    for k in sorted(bay)[::2]:
        canted(side, wall, (cols[k][0], cols[k + 1][1]), (foot, head))


@piece("FlatironOffice")
def flatiron_office():
    """The three-cornered office building of 1902: a rounded edge 2 m wide to the crossing, a stone base, a pale shaft with shallow bays, a tall
    capital of arches under a deep cornice."""
    p = lib.Prop("GB_FlatironOffice_01")
    wall, base, x, y = STONE, LIME, 13.25, 26.5
    nose = [(x - 1.9, -y + 0.5), (x - 1.2, -y), (x - 0.4, -y + 0.1), (x, -y + 0.8)]
    plan = [*nose, (x, y), (-x, y)]
    body = Block(p, plan)
    counts = (1, 1, 1, 14, 7, 16)
    low, high, top = 14.6, 67.0, 84.5
    for side, n in zip(body.sides, counts):
        if n == 1:                                                           # the rounded edge: one window over the other
            side.wall(wall, 0.0, top)
            if side is body.sides[1]:
                for row in storeys(low, 17, 3.95, 1.1, 2.0):
                    side.pane((0.1, side.wide - 0.1), row, NEAR)
            continue
        cols = columns(side, n, 0.5, 1.0)
        side.grid(base, (0.0, low), cols, [(0.5, 4.4), (5.6, 13.4)], 0.5)
        flatiron_shaft(side, (wall, CREAM), (low, high), cols)
        side.grid(wall, (high, top), cols, [(high + 1.0, high + 3.2), (high + 5.0, high + 12.5), (high + 14.2, high + 16.2)], 0.5)
    for z, out in ((4.9, 0.3), (low - 0.5, 0.5), (high - 0.4, 0.4)):
        body.ledge(wall, z, 0.8, out)
    body.ring(wall, [(0.0, top - 1.2), (0.7, top - 0.9), (1.7, top + 0.2), (1.9, top + 1.3), (-0.5, top + 1.6), (-0.5, top)])
    body.lid(ROOF, top, -0.5)
    hut = Block(p, [(4.0, -6.0), (9.0, -6.0), (9.0, 20.0), (-5.0, 20.0)])
    hut.ring(wall, [(0.0, top), (0.0, 89.0)])
    hut.lid(TAR, 89.0)
    shop = Block(p, [(x - 2.2, -y - 5.5), (x + 0.1, -y - 5.5), (x + 0.1, -y + 2.5), (x - 4.2, -y + 2.5)])    # the one-storey shop at the point
    for side in shop.sides[:2] + shop.sides[3:]:
        dotted(side, DARK, (0.0, 3.9), columns(side, 1 if side.wide < 4 else 3, 0.86, 0.15), [(0.6, 3.2)])
    shop.ring(DARK, [(0.0, 3.9), (0.3, 3.9), (0.3, 4.3)])
    shop.lid(STEEL, 4.3, 0.3)
    for side, u in ((body.sides[3], 26.0), (body.sides[5], 28.0)):
        doorway(side, u, 3.4, 4.5, DARK)
    return p


@piece("MarbleClockTower")
def marble_clock_tower():
    """An office tower of 1909 like the bell tower of Venice: a plain pale shaft, a clock of 8 m on each face, arcades, a steep roof and a gilt lantern."""
    p = lib.Prop("GB_MarbleClockTower_01")
    wall = MARBLE
    plan = rect(22.9, 25.9)
    body = Block(p, plan)
    low, eave = 11.0, 128.0
    for side in body.sides:
        side.grid(wall, (0.0, low), columns(side, 3, 0.55, 2.0), [(0.5, 9.0)], 0.7)
        cols = [(u + d, u + d + 1.35) for u in (side.wide * k for k in (0.2, 0.5, 0.8)) for d in (-2.3, -0.68, 0.94)]
        dotted(side, wall, (low, eave), cols, even(low + 2.0, 97.0, 14, 0.56), FAR)
        for across in bays(3.0, side.wide - 3.0, 5, 1.6):
            side.pane(across, (114.5, 117.5), FAR)
        side.slab(CREAM, (side.wide / 2 - 5.2, side.wide / 2 + 5.2), (100.2, 112.4), 0.4)
        dial(side, side.wide / 2, 106.3, 4.04, FAR, face=CREAM, out=0.4)
    body.ledge(wall, low - 0.5, 1.0, 0.6)
    body.ledge(wall, 97.5, 0.8, 0.5)
    body.ring(wall, [(0.0, 118.5), (1.3, 120.0), (1.3, 121.4), (0.0, 121.4)])
    for side in body.sides:                                                  # the arcade over the cornice, five arches a side
        for u in (side.wide * (k + 0.5) / 5 for k in range(5)):
            arched(side, DARK, u, 1.35, (121.6, 125.2), FAR, 4, False)
    cap(body, wall, eave + 0.9, 1.2, out=0.9)
    upper = Block(p, rect(17.0, 20.0))
    for side in upper.sides:
        dotted(side, wall, (eave, 148.0), columns(side, 5, 0.42, 1.2), even(eave + 2.0, 146.5, 4, 0.55), FAR)
    upper.cornice(wall, 147.0, 1.6, 1.2)
    upper.ring(GREY, [(0.6, 148.6), (-6.3, 184.0)])
    upper.lid(GREY, 184.0, -6.3)
    for side in upper.sides:                                                 # little gables on the roof, blind
        for k, z in ((-1, 153.0), (1, 153.0), (0, 161.0)):
            u, back = side.wide / 2 + k * 3.2, (z - 148.6) * 6.9 / 35.4
            side.box(wall, (u - 0.8, u + 0.8), (z, z + 2.6), 1.2 - back, -2.6 - back)
            side.gable(GREY, (u - 1.0, u + 1.0), z + 2.6, 1.2, 1.3 - back, -2.8 - back)
    lib.block(p, wall, (-3.6, -4.6, 183.0), (3.6, 4.6, 186.5))
    colonnade(p, wall, (0.0, 0.0), 186.4, 3.0, 9.0)
    lib.lathe(p, "gold", [(195.3, 3.1), (198.5, 2.7), (201.5, 1.5), (203.0, 1.2)], n=8)
    lib.lathe(p, WARM, [(202.9, 1.0), (206.5, 1.0)], n=8)
    lib.lathe(p, "gold", [(206.4, 1.4), (209.0, 0.5), (213.0, 0.0)], n=8)
    doorway(body.sides[0], 11.45, 3.6, 5.5, DARK, out=0.3)
    return p


def block_foot(side, wall, n, corner):
    """The street floors of the stepped block: a vaulted entrance between two piers in a cut corner, two rows of tall windows in a long side."""
    if corner:
        arched(side, DARK, side.wide / 2, side.wide * 0.36, (0.0, 10.5), FAR)
        side.slab(wall, (0.1, side.wide * 0.1), (0.0, 14.5), 0.5)
        side.slab(wall, (side.wide * 0.9, side.wide - 0.1), (0.0, 14.5), 0.5)
        return
    for across in columns(side, n, 0.6, 0.8):
        side.pane(across, (0.6, 4.6), NEAR)
        side.pane(across, (6.4, 14.0), NEAR)


@piece("SteppedBlock")
def stepped_block():
    """A whole city block of pale stone that climbs in cut-cornered steps and stops broad and flat: the base of a tower of a hundred floors that was
    never built. Vaulted entrances three floors high are cut into its corners."""
    p = lib.Prop("GB_SteppedBlock_01")
    wall = LIME

    def plan(w, d, cut):
        return lib.chamfered(0.0, 0.0, w / 2, d / 2, cut)
    levels = ((60.0, 130.0, 6.0, 0.0, 52.0, (4, 7, 2)), (56.0, 122.0, 9.0, 52.0, 74.0, (3, 6, 1)), (49.0, 106.0, 11.0, 74.0, 94.0, (3, 5, 1)),
              (42.0, 90.0, 12.0, 94.0, 116.0, (2, 4, 1)), (34.0, 74.0, 11.0, 116.0, 137.0, (2, 3, 1)))
    for w, d, cut, z, top, (short, far, corner) in levels:
        block = Block(p, plan(w, d, cut))
        for side in block.sides:
            cut_off = abs(side.n.x * side.n.y) > 0.1
            n = corner if cut_off else 2 * {True: far, False: short}[abs(side.n.x) > 0.5]
            first = z + (17.0 if not z else 1.2)
            dotted(side, wall, (max(0.0, z - 0.9), top - 0.9), columns(side, n, 0.5, 0.8), even(first, top - 2.0, round((top - first) / 7.4), 0.66))
            if not z:
                block_foot(side, wall, n, cut_off)
        cap(block, wall, top)
    lib.block(p, wall, (-9.0, -20.0, 135.0), (9.0, 20.0, 141.0))
    return p


@piece("WideAvenueBlock")
def wide_avenue_block():
    """A broad office block of 1909 on a full avenue front: three floors of stone with shop windows, ten of pale brick, arches under a heavy cornice;
    a light court opens to the back."""
    p = lib.Prop("GB_WideAvenueBlock_01")
    wall, trim = "laminate", LIME
    w, d, well = 30.0, 30.0, 9.0
    body = Block(p, [(-w, -d), (w, -d), (w, d), (well, d), (well, -4.0), (-well, -4.0), (-well, d), (-w, d)])
    low, high, top = 13.6, 52.0, 61.5
    for side, n in zip(body.sides, (14, 13, 4, 6, 3, 6, 4, 13)):
        outer = side.wide > 40
        if not outer:
            dotted(side, wall, (0.0, top), columns(side, n, 0.4, 1.2), storeys(0.0, 15, 4.0, 1.3, 2.0)[1:])
            continue
        cols = columns(side, n, 0.6, 1.4)
        side.grid(trim, (0.0, low), columns(side, n // 2, 0.74, 1.4), [(0.5, 4.8), (6.2, 12.6)], 0.6)
        striped(side, (wall, wall), (low, high), n, storeys(low, 9, 4.2, 1.2, 2.4), share=0.6, depth=0.35, edge=1.4)
        side.wall(trim, high, top)
        for a, b in cols:
            arched(side, DARK, (a + b) / 2, (b - a) / 2, (high + 1.2, high + 5.6), NEAR, 4)
    for z, out in ((low - 0.6, 0.6), (high - 0.3, 0.6)):
        body.ledge(trim, z, 0.9, out)
    body.ring(trim, [(0.0, top - 1.6), (0.9, top - 1.0), (1.8, top + 0.2), (1.8, top + 1.0), (-0.5, top + 1.2), (-0.5, top)])
    body.lid(ROOF, top, -0.5)
    doorway(body.sides[0], w, 5.0, 5.2, "gold", 3, 0.4)
    for x in SIDES:
        kit.hut(p, wall, (x * 19.0 - 4.0, 2.0, top), (x * 19.0 + 4.0, 10.0, top + 4.2), DARK)
    kit.tank(p, (19.0, -14.0), top, (2.0, 4.0), 3.0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
