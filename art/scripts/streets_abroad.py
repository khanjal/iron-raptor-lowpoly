"""What tells a street in Paris, London or Tokyo apart from far off: buses, cabs, a van, a kiosk, a phone box, machines and poles, about 500 triangles each.

Run:  blender --python art/scripts/streets_abroad.py
Sizes and parts are in docs/assets/briefs/streets-abroad.md. Front -Y, origin in the middle on the ground, one mesh each, nothing moves. The doors of
a bus are on the side its city gets on from: the right in Paris, the left in London. No firm's, post's or city's name or emblem is on any of them.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from city_far import BOTTOM, GLASS as SCREEN, LAMP, REAR, cabin, hull, lamps, section, wheels
from facade_kit import AMBER, BLACK, CREAM, DARK, GOLD, PANE, STEEL, Block, bays, rect

PIECES, piece = lib.registry()
WHITE, MINT, RED, IRON, CONCRETE, BRIGHT = "enamel_white", "tile_green", "label_red", "pine", "concrete", "glow_white"
SIDES = (-1, 1)
BACKING = 0.02                                                               # how far behind a panelled wall its backing lies


def panelled(side, rows):
    """A wall in one plane, row by row from the bottom up: ((v0, v1), colour, cells), a cell = (u0, u1, colour) in that row. A cell ends where
    the next begins, so nothing floats and no two colours share a place (colour None: left open for a door through two rows); one plate behind it all shuts the hairlines between the rows."""
    for up, colour, cells in rows:
        at = 0.0
        for u0, u1, other in sorted(cells):
            if u0 - at > 1e-4:
                side.quad(colour, (at, u0), up)
            if other:
                side.quad(other, (u0, u1), up)
            at = u1
        if side.wide - at > 1e-4:
            side.quad(colour, (at, side.wide), up)
    side.quad(rows[0][1], (0.0, side.wide), (rows[0][0][0], rows[-1][0][1]), -BACKING)


def painted(cells, colour=PANE):
    return [(a, b, colour) for a, b in cells]


def leaves(side, doors, up):
    """The glass leaves of a bus's doors, each one pane from the step to its head."""
    for across in doors:
        side.pane(across, up)


def from_front(side, spans):
    """Spans counted from the front of a bus, on its right side, whose u starts at the back."""
    return [(side.wide - b, side.wide - a) for a, b in spans]


def bus_shell(p, size, low, high, cut):
    """A bus's outline with its front corners cut off, its floor and its roof: returns the sides as front, corner, right (+X), back, left, corner."""
    wide, long, tall = size
    x, y, (cx, cy) = wide / 2, long / 2, cut
    block = Block(p, [(cx - x, -y), (x - cx, -y), (x, cy - y), (x, y), (-x, y), (-x, cy - y)])
    block.lid(DARK, low, up=False)
    block.ring(WHITE if size[2] < 4 else RED, [(0.0, high), (-0.12, tall)])
    block.lid(WHITE, tall, -0.12)
    return block.sides


def bus_mirrors(p, half, y, z):
    for side in SIDES:
        p.box(BLACK, (side * (half + 0.10), y, z), (0.24, 0.14, 0.42))


@piece("ParisBus")
def paris_bus():
    """A 12 m low-floor city bus in white over pale green, two double doors on its right."""
    p = lib.Prop("GV_ParisBusFar_01")
    low, sill, head, high = 0.32, 1.05, 2.38, 2.86
    front, near, right, back, left, off = bus_shell(p, (2.55, 12.0, 3.0), low, high, (0.28, 0.22))

    def wall(side, windows, doors=(), blank=()):
        step = (low + 0.06, sill)
        panelled(side, [((low, step[0]), MINT, ()), (step, MINT, painted(doors, None)),
                        ((sill, head), BLACK, painted(windows) + painted(doors, None) + painted(blank, WHITE)), ((head, high), WHITE, ())])
        leaves(side, doors, (step[0], head))
    wall(left, from_front(left, ((1.4, 2.7), (2.78, 4.08), (4.16, 5.3), (6.9, 8.1), (8.18, 9.38), (9.46, 10.6))),
         from_front(left, ((0.12, 0.66), (0.7, 1.24), (5.44, 6.06), (6.1, 6.72))), [(0.0, 1.06)])
    wall(right, bays(0.1, right.wide - 1.0, 7, 1.44), blank=[(right.wide - 1.0, right.wide)])
    for side in (near, off):
        wall(side, [(0.0, side.wide)])
    w = front.wide
    panelled(front, [((low, 0.62), MINT, ()), ((0.62, 0.84), MINT, [(0.1, 0.5, LAMP), (w - 0.5, w - 0.1, LAMP)]), ((0.84, sill), MINT, ()),
                     ((sill, head), BLACK, painted([(0.03, w / 2 - 0.02), (w / 2 + 0.02, w - 0.03)])), ((head, 2.46), WHITE, ()),
                     ((2.46, 2.74), WHITE, [(0.3, w - 0.3, AMBER)]), ((2.74, high), WHITE, ())])
    w = back.wide
    panelled(back, [((low, 0.8), MINT, ()), ((0.8, 1.2), MINT, [(0.1, 0.3, REAR), (w - 0.3, w - 0.1, REAR)]), ((1.2, 1.45), MINT, ()),
                    ((1.45, head), WHITE, painted([(0.3, w - 0.3)])), ((head, high), WHITE, ())])
    p.box(STEEL, (0, 1.6, 3.08), (1.6, 2.8, 0.2), taper=0.9)
    bus_mirrors(p, 1.0, -6.02, 2.2)
    wheels(p, (-3.3, 2.75), 0.48, 1.305, 0.33)
    return p


@piece("DoubleDecker")
def double_decker():
    """A red two-deck bus with its doors on the left, a blank panel where the stairs are and a cream line between the decks."""
    p = lib.Prop("GV_DoubleDeckerFar_01")
    low, step, sill, head, high = 0.3, 0.38, 1.12, 2.12, 4.24
    belt, upper = (2.52, 2.64), (2.92, 3.76)
    front, near, right, back, left, off = bus_shell(p, (2.52, 11.2, 4.39), low, high, (0.3, 0.24))

    def decks(side, lower, above, doors=()):
        panelled(side, [((low, step), RED, ()), ((step, sill), RED, painted(doors, None)), ((sill, head), RED, painted(lower) + painted(doors, None)),
                        ((head, belt[0]), RED, ()), (belt, CREAM, ()), ((belt[1], upper[0]), RED, ()), (upper, RED, painted(above)), ((upper[1], high), RED, ())])
        leaves(side, doors, (step, head))
    long = right.wide
    above = bays(0.06, long - 0.1, 7, 1.42)
    decks(right, [(1.42, 2.72), (2.84, 4.14), (6.0, 7.3), (7.42, 8.72)], above, ((0.1, 0.66), (0.7, 1.26), (4.5, 5.1), (5.14, 5.74)))
    decks(left, [(2.2, 3.5), (3.62, 4.92), (5.04, 6.34), (6.46, 7.76), (9.7, long - 0.06)], above)
    for side in (near, off):
        decks(side, [(0.0, side.wide)], [(0.0, side.wide)])
    w = front.wide
    panelled(front, [((low, 0.62), RED, ()), ((0.62, 0.84), RED, [(0.06, 0.42, LAMP), (w - 0.42, w - 0.06, LAMP)]), ((0.84, sill), RED, ()),
                     ((sill, head), BLACK, painted([(0.03, w - 0.03)])), ((head, 2.24), RED, ()), ((2.24, 2.68), RED, [(0.3, w - 0.3, AMBER)]), ((2.68, upper[0]), RED, ()),
                     (upper, BLACK, painted([(0.03, w / 2 - 0.03), (w / 2 + 0.03, w - 0.03)])), ((upper[1], high), RED, ())])
    w = back.wide
    panelled(back, [((low, 0.8), RED, ()), ((0.8, 1.25), RED, [(0.08, 0.26, REAR), (w - 0.26, w - 0.08, REAR)]), ((1.25, belt[0]), RED, ()), (belt, CREAM, ()),
                    ((belt[1], upper[0]), RED, ()), (upper, RED, painted([(0.3, w - 0.3)])), ((upper[1], high), RED, ())])
    bus_mirrors(p, 0.98, -5.62, 2.0)
    wheels(p, (-3.05, 2.75), 0.48, 1.29, 0.33)
    return p


def body(p, colour, low, high, seam):
    """A car's two-part body: a dark-bottomed lower half with sunk ends, and the upper half up to the belt line."""
    hull(p, [section(y, z0, seam, w) for y, z0, w in low], lambda band, side: DARK if side == BOTTOM else colour, (colour, colour))
    hull(p, [section(y, seam - 0.02, z, w) for y, z, w in high], lambda band, side: colour, (colour, colour))


@piece("BlackCab")
def black_cab():
    """A tall black cab: short upright bonnet with a bright grille and round lamps, a roof high enough to keep a hat on, the lit sign over the screen."""
    p = lib.Prop("GV_BlackCabFar_01")
    body(p, BLACK, ((-2.38, 0.34, 0.86), (-2.15, 0.22, 0.95), (2.2, 0.22, 0.95), (2.4, 0.34, 0.9)),
         ((-2.34, 0.96, 0.74), (-2.05, 1.04, 0.84), (-1.2, 1.1, 0.93), (2.2, 1.1, 0.93), (2.37, 1.07, 0.88)), 0.66)
    cabin(p, BLACK, ((-1.34, 1.14, 0.88, 0.86, "glass"), (-0.78, 1.8, 0.89, 0.77, "window"), (-0.12, 1.88, 0.9, 0.77, "post"), (0.02, 1.88, 0.9, 0.77, "window"),
                     (1.0, 1.88, 0.9, 0.77, "post"), (1.14, 1.87, 0.9, 0.77, "window"), (1.96, 1.8, 0.9, 0.76, "glass"), (2.26, 1.14, 0.87, 0.82, "glass")), 1.1)
    p.box(STEEL, (0, -2.375, 0.72), (0.66, 0.1, 0.5))
    p.box(DARK, (0, -2.43, 0.73), (0.52, 0.04, 0.36))
    for side in SIDES:
        lib.lathe(p, LAMP, [(-2.41, 0.12), (-2.2, 0.13)], centre=(side * 0.56, 0.78), axis="y", n=6, phase=pi / 6)
        p.box(BLACK, (side * 1.0, -0.98, 1.16), (0.2, 0.12, 0.16))
    lamps(p, REAR, 2.385, 0.84, 0.74, (0.16, 0.26))
    for y in (-2.38, 2.4):
        p.box(STEEL, (0, y, 0.43), (1.8, 0.1, 0.1))
    p.box(AMBER, (0, -0.66, 1.9), (0.56, 0.16, 0.16))
    wheels(p, (-1.52, 1.47), 0.35, 0.98, 0.24)
    return p


@piece("TaxiTokyo")
def tokyo_taxi():
    """A tall hatchback taxi in deep blue: wing mirrors far forward, a lamp on the roof, the side windows nearly to the tail."""
    p = lib.Prop("GV_TaxiTokyoFar_01")
    blue = "navy"
    body(p, blue, ((-2.17, 0.32, 0.72), (-1.9, 0.2, 0.82), (1.95, 0.2, 0.83), (2.17, 0.32, 0.78)),
         ((-2.14, 0.82, 0.66), (-1.8, 0.94, 0.78), (-1.15, 1.0, 0.82), (1.95, 1.0, 0.82), (2.14, 0.98, 0.76)), 0.62)
    cabin(p, blue, ((-1.34, 1.02, 0.77, 0.75, "glass"), (-0.55, 1.68, 0.78, 0.66, "window"), (0.1, 1.72, 0.79, 0.67, "post"), (0.22, 1.72, 0.79, 0.67, "window"),
                    (1.06, 1.7, 0.79, 0.67, "post"), (1.16, 1.7, 0.79, 0.67, "window"), (1.84, 1.65, 0.78, 0.66, "glass"), (2.08, 1.03, 0.75, 0.7, "glass")), 1.0)
    p.box(STEEL, (0, -2.15, 0.66), (0.9, 0.06, 0.14))
    p.box(DARK, (0, -2.16, 0.44), (1.3, 0.06, 0.16))
    lamps(p, LAMP, -2.15, 0.72, 0.57, (0.2, 0.14))
    lamps(p, REAR, 2.16, 0.82, 0.68, (0.12, 0.28))
    for side in SIDES:
        p.box(blue, (side * 0.78, -1.5, 1.03), (0.16, 0.1, 0.18))
    p.box("glow_warm", (0, -0.3, 1.755), (0.5, 0.18, 0.13), taper=0.85)
    wheels(p, (-1.4, 1.35), 0.32, 0.85, 0.22)
    return p


@piece("KeiVan")
def kei_van():
    """A very small white box of a van, its driver over the front wheels."""
    p = lib.Prop("GV_KeiVanFar_01")
    body(p, WHITE, ((-1.68, 0.32, 0.66), (-1.58, 0.2, 0.72), (1.6, 0.2, 0.73), (1.68, 0.28, 0.71)),
         ((-1.67, 0.94, 0.66), (-1.5, 1.0, 0.72), (1.6, 1.0, 0.73), (1.67, 0.98, 0.71)), 0.6)
    cabin(p, WHITE, ((-1.56, 1.02, 0.69, 0.67, "glass"), (-1.12, 1.82, 0.7, 0.62, "window"), (-0.52, 1.89, 0.71, 0.63, "post"), (-0.42, 1.89, 0.71, 0.63, "window"),
                     (0.5, 1.89, 0.71, 0.63, "post"), (0.6, 1.89, 0.71, 0.63, "window"), (1.5, 1.87, 0.71, 0.63, "post"), (1.64, 1.84, 0.7, 0.62, "post")), 1.0)
    p.box("glass", (0, 1.64, 1.42), (1.1, 0.04, 0.56))
    for y in (-1.67, 1.67):
        p.box(DARK, (0, y, 0.4), (1.36, 0.06, 0.18))
    lamps(p, LAMP, -1.68, 0.72, 0.5, (0.26, 0.2))
    lamps(p, REAR, 1.68, 0.76, 0.62, (0.12, 0.3))
    for side in SIDES:
        p.box(BLACK, (side * 0.765, -1.3, 1.16), (0.18, 0.1, 0.22))
    wheels(p, (-1.2, 1.2), 0.28, 0.745, 0.2)
    return p


@piece("NewsKiosk")
def news_kiosk():
    """A dark green news kiosk: an open counter under a deep eave, rows of magazines, lit posters on its ends and a long ribbed dome with a finial."""
    p = lib.Prop("GR_NewsKioskFar_01")
    x, y, cut = 1.6, 0.95, 0.4
    block = Block(p, [(cut - x, -y), (x - cut, -y), (x, cut - y), (x, y - cut), (x - cut, y), (cut - x, y), (-x, y - cut), (-x, cut - y)])
    block.ring(IRON, [(0.06, 0.0), (0.06, 0.18), (0.0, 0.18)])
    front, *rest = block.sides
    w, high = front.wide, 2.45
    front.grid(IRON, (0.18, high), [(0.1, w - 0.1)], [(0.98, 2.2)], 0.5, fill=lambda i, j: (DARK,))
    front.box("wood_light", (0.04, w - 0.04), (0.92, 1.0), 0.28, -0.5)       # the counter
    colours = ("label_red", "paint_yellow", "label_blue", "paper", "pink", "tile_blue")
    for k, (a, b) in enumerate(bays(0.14, w - 0.14, 6, 0.3)):                # magazines: a row leaning on the counter, one on the back wall
        front.box(colours[k], (a, b), (1.0, 1.05), 0.24, -0.1)
        front.box(colours[(k + 2) % 6], (a, b), (1.72, 2.1), -0.44, -0.5)
    for k, side in enumerate(rest):
        side.wall(IRON, 0.18, high)
        if k in (1, 5):                                                      # the two ends carry a lit poster
            side.slab("label_blue", (0.14, side.wide - 0.14), (0.6, 1.2), 0.03)
            side.slab(LAMP, (0.14, side.wide - 0.14), (1.2, 2.1), 0.03)
    block.ring(IRON, [(0.0, high), (0.35, high + 0.1), (0.35, high + 0.26), (0.05, high + 0.34), (-0.05, high + 0.7), (-0.3, high + 1.0), (-0.62, high + 1.16)])
    block.lid(IRON, high + 1.16, -0.62)
    lib.lathe(p, GOLD, [(high + 1.14, 0.1), (high + 1.3, 0.12), (high + 1.62, 0.0)], n=6)
    return p


@piece("PosterColumn")
def poster_column():
    """A round poster column: green foot and frame, posters in two rows round the drum, a wide eave and a scaled dome with a spike."""
    p = lib.Prop("GR_PosterColumnFar_01")
    n = 12
    profile = ((0.0, 0.82), (0.3, 0.82), (0.34, 0.7), (0.86, 0.7), (1.0, 0.66), (2.5, 0.66), (4.0, 0.66), (4.06, 0.72), (4.2, 0.95), (4.42, 0.95), (4.5, 0.7), (5.0, 0.56), (5.35, 0.3), (5.5, 0.12))
    lower = ("label_blue", "paper", "paint_yellow", "label_red", "paper", "navy")
    upper = ("paper", "label_red", "navy", "paint_yellow", "tile_blue", "pink")

    def paint(band, k):
        return {4: lower, 5: upper}[band][k // 2] if band in (4, 5) else IRON
    inlay.shell(p, [inlay.ring(n, r, z) for z, r in profile], paint, (IRON, IRON))
    for k in range(6):                                                       # the strips between the posters
        a = pi * k / 3
        c, s = cos(a), sin(a)
        lib.rod(p, IRON, (0.655 * c, 0.655 * s, 0.95), (0.655 * c, 0.655 * s, 4.03), 0.045, n=4)
    lib.lathe(p, GOLD, [(5.46, 0.1), (5.66, 0.15), (5.8, 0.05), (6.2, 0.0)], n=6)
    return p


@piece("StreetLamp_Paris")
def paris_lamp():
    """A cast-iron street lamp 5 m tall: stepped foot, fluted post with two collars and a cross bar, a four-sided lantern under a little crown."""
    p = lib.Prop("GR_StreetLamp_ParisFar_01")
    iron = BLACK
    lib.lathe(p, iron, [(0.0, 0.24), (0.14, 0.24), (0.2, 0.17), (0.75, 0.15), (0.84, 0.19), (0.94, 0.11), (1.9, 0.075), (1.96, 0.1), (2.04, 0.07), (3.72, 0.05), (3.84, 0.11), (3.92, 0.12)], n=8)
    lib.rod(p, iron, (-0.36, 0, 3.45), (0.36, 0, 3.45), 0.03, n=4)           # where the lamplighter leaned the ladder
    foot, wide, low, high = 0.13, 0.25, 3.9, 4.5
    panes = [[(s * a, t * a, z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in ((foot, low), (wide, high))]
    inlay.shell(p, panes, lambda band, k: LAMP, (iron, iron))
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lib.rod(p, iron, (s * foot, t * foot, low), (s * wide, t * wide, high), 0.022, n=4)
    lib.lathe(p, iron, [(high - 0.02, 0.4), (high + 0.05, 0.4), (high + 0.2, 0.2), (high + 0.22, 0.12), (high + 0.34, 0.12), (high + 0.4, 0.04), (high + 0.5, 0.0)], n=4, phase=pi / 4)
    return p


@piece("PhoneBoxRed")
def phone_box():
    """A red cast-iron phone box: three glazed sides of eight rows, wide panes in the middle, a lit sign under a low dome on each side."""
    p = lib.Prop("RS_PhoneBoxRedFar_01")
    half = 0.44
    lib.block(p, BLACK, (-0.455, -0.455, 0.0), (0.455, 0.455, 0.1))
    block = Block(p, rect(half * 2, half * 2))
    w, rows = half * 2, 8
    low, high = 0.42, 2.02
    share = (high - low) / rows
    cols = ((0.11, 0.2), (0.225, w - 0.225), (w - 0.2, w - 0.11))
    for k, side in enumerate(block.sides):
        if k == 2:                                                           # the back is a plain panel: the phone hangs on it
            panelled(side, [((0.1, 2.12), RED, ()), ((2.12, 2.26), RED, [(0.14, w - 0.14, BRIGHT)]), ((2.26, 2.34), RED, ())])
            continue
        bars = [row for j in range(rows) for row in (((low + share * j, low + share * (j + 1) - 0.035), RED, painted(cols, SCREEN)), ((low + share * (j + 1) - 0.035, low + share * (j + 1)), RED, ()))]
        panelled(side, [((0.1, low), RED, ()), *bars, ((high, 2.12), RED, ()), ((2.12, 2.26), RED, [(0.14, w - 0.14, BRIGHT)]), ((2.26, 2.34), RED, ())])
    block.ring(RED, [(0.0, 2.34), (0.025, 2.34), (0.025, 2.38), (-0.06, 2.43), (-0.2, 2.5)])
    block.lid(RED, 2.5, -0.2)
    return p


@piece("PillarBox")
def pillar_box():
    """A round red post box on a black foot: fluted cap, a mouth under a hood, and the white plate with the times."""
    p = lib.Prop("GR_PillarBoxFar_01")
    lib.lathe(p, BLACK, [(0.0, 0.25), (0.24, 0.25), (0.28, 0.23)], n=12, phase=pi / 12)
    lib.lathe(p, RED, [(0.26, 0.225), (1.36, 0.225), (1.38, 0.27), (1.46, 0.28), (1.52, 0.22), (1.58, 0.08), (1.6, 0.0)], n=12, phase=pi / 12)
    lib.block(p, RED, (-0.16, -0.26, 1.12), (0.16, -0.14, 1.3))
    lib.block(p, BLACK, (-0.13, -0.268, 1.17), (0.13, -0.24, 1.22))
    lib.block(p, "label_white", (-0.06, -0.226, 0.82), (0.06, -0.2, 1.02))
    for z in (0.34, 1.08):                                                   # the edges of its door
        lib.sweep(p, BLACK, [(0.226 * cos(a), 0.226 * sin(a), z) for a in (pi * k / 12 for k in (-9, -7, -5, -3))], 0.008, n=3)
    return p


@piece("VendingMachines")
def vending_machines():
    """Two drink machines side by side, one red and one white: a lit window of bottles over the buttons, and the slot they drop into."""
    p = lib.Prop("GR_VendingMachinesFar_01")
    drinks = (("cloth_red", "tractor_green", "food_orange", "truck_blue", "paint_yellow"), ("tractor_green", "glass_brown", "label_blue", "cloth_red", "leaf_dark"))
    for k, paint in enumerate((RED, WHITE)):
        x = (k - 0.5) * 1.04
        block = Block(p, rect(1.0, 0.73, x))
        front, *rest = block.sides
        lib.block(p, BLACK, (x - 0.46, -0.32, 0.0), (x + 0.46, 0.33, 0.07))
        rows = [((0.06, 0.24), paint, ()), ((0.24, 0.44), paint, [(0.18, 0.82, BLACK)]), ((0.44, 0.74), paint, ()), ((0.74, 0.8), paint, [(0.08, 0.92, DARK)])]
        for j in range(3):
            z = 0.8 + 0.32 * j
            shelf = drinks[(j + k) % 2]
            bottles = [(a, b, shelf[(i + 2 * j) % 5]) for i, (a, b) in enumerate(bays(0.1, 0.9, 5, 0.085))]
            rows += [((z, z + 0.04), BRIGHT, ()), ((z + 0.04, z + 0.25), BRIGHT, bottles), ((z + 0.25, z + 0.32), BRIGHT, ())]
        panelled(front, [*rows, ((1.76, 1.83), paint, ())])
        for side in rest:
            side.wall(paint, 0.06, 1.83)
        block.lid(paint, 1.83)
        block.lid(DARK, 0.06, up=False)
    return p


@piece("UtilityPole")
def utility_pole():
    """A tapering concrete pole crowded like those of Tokyo: two cross arms with insulators, a transformer can, a street lamp, climbing bolts and a
    striped guard round its foot. No wires."""
    p = lib.Prop("GR_UtilityPoleFar_01")
    tall = 12.0

    def radius(z):
        return 0.19 - 0.08 * z / tall
    lib.lathe(p, CONCRETE, [(0.0, radius(0)), (tall, radius(tall))], n=8)
    guard = [inlay.ring(8, radius(z) + 0.012, z) for z in (0.6, 0.85, 1.1, 1.35, 1.6, 1.85)]
    inlay.shell(p, guard, lambda band, k: BLACK if band % 2 else "paint_yellow", (BLACK, BLACK))
    for z, half in ((11.55, 0.95), (10.75, 0.75)):
        lib.block(p, STEEL, (-half, -0.2, z - 0.045), (half, -0.1, z + 0.045))
        for x in (-half + 0.08, 0.35 - half, half - 0.08):
            lib.lathe(p, "porcelain", [(z + 0.03, 0.05), (z + 0.2, 0.065), (z + 0.24, 0.03)], centre=(x, -0.15), n=4)
    lib.block(p, STEEL, (-0.09, -0.46, 8.5), (0.09, 0.0, 8.6))
    lib.block(p, STEEL, (-0.09, -0.3, 9.2), (0.09, 0.0, 9.28))
    lib.lathe(p, "office_grey", [(8.58, 0.27), (9.42, 0.27), (9.5, 0.2)], centre=(0.0, -0.46), n=8)
    for x in (-0.12, 0.12):
        lib.lathe(p, "porcelain", [(9.46, 0.05), (9.68, 0.035)], centre=(x, -0.46), n=4)
    lib.block(p, DARK, (-0.17, -0.34, 6.3), (0.17, -0.1, 6.85))
    lib.rod(p, STEEL, (0, 0, 5.2), (0, -1.1, 5.5), 0.03, n=4)
    lib.block(p, STEEL, (-0.11, -1.5, 5.47), (0.11, -0.95, 5.56))
    lib.block(p, BRIGHT, (-0.08, -1.46, 5.44), (0.08, -1.05, 5.49))
    for k in range(8):
        side = 1 if k % 2 else -1
        z = 2.4 + 0.5 * k
        lib.rod(p, STEEL, (side * (radius(z) - 0.03), 0, z), (side * (radius(z) + 0.16), 0, z), 0.014, n=3)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
