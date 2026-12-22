"""School fittings: bookcases, library cart, card catalog, clocks, bells, exit signs, class pictures, pennants, room sign, crossing
paddle, fire alarm, hose reel, extinguisher cabinet and bulletin boards (docs/assets/briefs/school.md, Groups 1 and 3).

Run:  blender --python art/scripts/school_fittings.py
Front is -Y. Wall pieces have their back at y = 0 and the middle of the mount at the origin; floor pieces stand on z = 0.
Books are separate volumes: a cover round a recessed page block, so the paper shows on top.
"""

from math import cos, pi, radians, sin, tan
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import appliance_kit as kit
import decor_clutter
import fresh_lib as lib
import school_lib as school
from decor_shapes import paint
from fresh_lib import Prop
import bmesh
import bpy
from mathutils import Vector

PIECES, piece = lib.registry()

GALV = "metal_galv"
DARK = "metal_dark"
RED = "cloth_red"
WHITE = "paint_white"
YELLOW = "paint_yellow"
WALNUT = "wood_dark"
ORANGE = "food_orange"
BLUE = "book_blue"
GREEN = "tractor_green"
GOLD = "gold"
BLACK = "black"
LEAF = "book_green"
OAK = "wood_light"
NAVY = "navy"
LINEN = "linen"
LEFT = "left"
MAROON = "barn_red"
TEAL = "trailer_teal"
TAN = "tan"
ENAMEL = "enamel_white"
GRAPHITE = "grey_suit"
MUSTARD = "fabric_mustard"
SKY = "tile_blue"
VIOLET = "alien_violet"
SKIN = "skin"
SILVER = "hair_grey"

AXIS_Y = "y"
FRONT = (0, -1, 0)
SIGN_FACE, EXIT_RED = "paint_white", "label_red"
PAGES = "paper"
GLASS_DOOR = "Door"
BOOK_COLOURS = ("book_red", BLUE, LEAF, MUSTARD, SKY, MAROON, ORANGE, "fabric_brown",
                VIOLET, "denim")
BOOK_HEIGHTS = (0.232, 0.198, 0.262, 0.214, 0.180, 0.248, 0.205)
BOOK_WIDTHS = (0.040, 0.058, 0.034, 0.050, 0.064, 0.044)
SKINS = ("skin_pale", SKIN, "skin_tan", "skin_dark")
HAIRS = ("hair_black", "brown_coat", "hair_blond", "orange_cat", "hair_black", "rust_dark")
CLOTHES = (BLUE, RED, GREEN, MUSTARD, VIOLET, ORANGE, WHITE, TEAL)


# ---- books --------------------------------------------------------------------------------------------------------------------

def book(p, place, size, colour, label=None):
    """One closed volume: size (thickness, height, depth); place(u, v, w) maps across, into (0 is the spine) and up to the model.
    The page block is the top face set 4 mm in from the covers. `label` colours a band round the spine and boards."""
    t, h, d = size
    edge = 0.004

    def ring(w, inset):
        corners = ((inset, inset), (t - inset, inset), (t - inset, d - inset), (inset, d - inset))
        return [Vector(place(u, v, w)) for u, v in corners]

    rings, colours = [ring(0.0, 0.0)], []
    if label:
        rings += [ring(h * 0.68, 0.0), ring(h * 0.80, 0.0)]
        colours += [colour, label]
    rings += [ring(h, 0.0), ring(h - 0.004, edge)]
    colours += [colour, colour, colour, PAGES]
    kit.skin(p, rings, colours)


def standing(x, y, z):
    """A book upright with its left board at x and its spine at y."""
    return lambda u, v, w: (x + u, y + v, z + w)


def mirrored(x, y, z):
    """The same with the spine toward +Y."""
    return lambda u, v, w: (x + u, y - v, z + w)


def leaning(pivot_x, y, z, angle):
    """A book tipped toward -X by `angle` radians about its lower left corner."""
    return lambda u, v, w: (pivot_x + u * cos(angle) - w * sin(angle), y + v, z + u * sin(angle) + w * cos(angle))


def lean_book(p, edge_x, spot, size, neighbour, colour):
    """A book resting on the one whose right face is at edge_x (its height `neighbour`); returns where the next one starts."""
    y, z = spot
    angle = radians(16)
    t, h, _ = size
    reach = h * sin(angle) if neighbour >= h * cos(angle) else neighbour * tan(angle)
    pivot = edge_x + reach - 0.0006
    book(p, leaning(pivot, y, z, angle), size, colour)
    return pivot + t * cos(angle)


def shelf_row(p, span, spot, seed, gaps=(), depth=0.21, facing=standing, stout=1.0):
    """Books from span[0] toward span[1] on the shelf at spot (y of the spines, z of the board). `gaps` are (after this many books,
    width, leaning book follows): a hole in the row, the next book leaning back across it onto its neighbour."""
    x, end = span
    y, z = spot
    holes = {count: (width, lean) for count, width, lean in gaps}
    count, last = 0, 0.0
    while True:
        k = seed + count
        t, h = BOOK_WIDTHS[k % len(BOOK_WIDTHS)] * stout, BOOK_HEIGHTS[(k * 3 + seed) % len(BOOK_HEIGHTS)]
        colour = BOOK_COLOURS[(k * 7) % len(BOOK_COLOURS)]
        width, lean = holes.get(count, (0.0, False))
        x += width
        if x + t > end:
            return
        if lean:
            x = lean_book(p, x - width, spot, (t, h, depth), last, colour)
        else:
            label = PAGES if k % 4 == 1 and stout < 1.2 else None
            book(p, facing(x, y, z), (t, h, depth), colour, label)
            x += t
        count, last = count + 1, h


def flat_stack(p, x, y, z, sizes, first=2):
    """Books lying on top of each other, spines to the front; returns the height of the stack."""
    top = z
    for k, (long, deep, thick) in enumerate(sizes):
        left = x + 0.012 * (k % 2)
        book(p, lambda u, v, w, x0=left, z0=top: (x0 + w, y + v, z0 + u), (thick, long, deep), BOOK_COLOURS[(first + k * 3) % 10])
        top += thick - 0.0004
    return top


# ---- bookcases ----------------------------------------------------------------------------------------------------------------

@piece("Bookshelf01")
def bookshelf_low():
    """Sides, back, plinth, three shelves and a top (0.92 x 0.32 x 1.05); books touch their shelf, leaners touch a neighbour."""
    p = Prop("SL_Bookshelf_01")
    wood, back = OAK, "tile_green"
    for s in (-1, 1):
        kit.block(p, wood, (min(s * 0.46, s * 0.438), -0.155, 0.0), (max(s * 0.46, s * 0.438), 0.155, 1.03), r=0.006, bev=0.003)
    kit.block(p, wood, (-0.46, -0.16, 1.024), (0.46, 0.16, 1.05), r=0.008, bev=0.004, axis="x")
    kit.block(p, wood, (-0.439, -0.135, 0.0), (0.439, -0.115, 0.064), r=0.003, bev=0.002)
    kit.block(p, back, (-0.441, 0.135, 0.05), (0.441, 0.150, 1.03), r=0.002, bev=0.001)
    for z in (0.06, 0.39, 0.72):
        kit.block(p, wood, (-0.439, -0.145, z), (0.439, 0.138, z + 0.024), r=0.004, bev=0.003, axis="x")
    span = (-0.4385, 0.4385)
    shelf_row(p, span, (-0.12, 0.7438), 1, gaps=((9, 0.075, True), (12, 0.11, False)))
    shelf_row(p, (-0.4385, 0.11), (-0.12, 0.4138), 4)
    flat_stack(p, 0.15, -0.125, 0.4138, ((0.25, 0.20, 0.045), (0.23, 0.19, 0.035), (0.21, 0.18, 0.04), (0.19, 0.17, 0.028)))
    shelf_row(p, span, (-0.12, 0.0838), 2, gaps=((5, 0.07, True), (14, 0.09, True)))
    return p


def _end_panel(p, s):
    """One end of a stack: a wood panel between two steel posts, all within its own section, so two sections side by side make one
    post of twice the width. `s` is -1 or 1."""
    outer, face, wood_in, post_in = s * 0.475, s * 0.473, s * 0.463, s * 0.459
    lib.block(p, WALNUT, (min(face, wood_in), -0.284, 0.04), (max(face, wood_in), 0.284, 1.846))     # set in from the posts
    for y0, y1 in ((-0.31, -0.28), (0.28, 0.31)):
        kit.block(p, DARK, (min(outer, post_in), y0, 0.0), (max(outer, post_in), y1, 1.85), r=0.002, bev=0.001, axis="z")


@piece("Bookshelf02")
def bookshelf_stack():
    """A two-sided library stack (0.95 x 0.62 x 1.85): end panels, four shelves, a middle stop, a top; books face both ways."""
    p = Prop("SL_Bookshelf_02")
    for s in (-1, 1):
        _end_panel(p, s)
    steel = GALV
    levels = (0.11, 0.54, 0.97, 1.40)
    for z in levels:
        kit.block(p, steel, (-0.4605, -0.304, z - 0.022), (0.4605, 0.304, z), r=0.004, bev=0.003, axis="x")
    kit.block(p, steel, (-0.4605, -0.304, 1.815), (0.4605, 0.304, 1.84), r=0.004, bev=0.003, axis="x")
    lib.block(p, DARK, (-0.46, -0.006, 0.09), (0.46, 0.006, 1.82))
    for row, z in enumerate(levels):
        shelf_row(p, (-0.458, 0.458), (-0.28, z - 0.0002), 3 * row + 1, gaps=((5 + row, 0.09, True),), depth=0.23, stout=1.45)
        shelf_row(p, (-0.458, 0.458), (0.28, z - 0.0002), 3 * row + 2, gaps=((3 + row, 0.14, False),), depth=0.23, facing=mirrored,
                  stout=1.45)
    return p


# ---- cubbies with bins --------------------------------------------------------------------------------------------------------

CUBBY_X = (-0.3933, 0.0, 0.3933)
CUBBY_Z = (0.06, 0.34, 0.62)
TUB_COLOURS = (ORANGE, TEAL, YELLOW)


def _tub(p, colour, cx, floor):
    """A hollow tub whose rim rests on the runners of its cubby; its floor is 14 mm over the board."""
    def ring(half, y0, y1, z):
        return kit.ring("z", z, kit.rrect(cx - half, cx + half, y0, y1, 0.018, seg=1))

    rim = floor + 0.198
    base = floor + 0.014
    rings = [ring(0.152, -0.192, 0.160, base), ring(0.162, -0.203, 0.170, base + 0.008), ring(0.168, -0.208, 0.174, rim),
             ring(0.182, -0.212, 0.176, rim), ring(0.182, -0.212, 0.176, rim + 0.012), ring(0.159, -0.198, 0.165, rim + 0.012),
             ring(0.150, -0.189, 0.157, base + 0.012)]
    kit.skin(p, rings, colour)
    paint(p, None, [(WHITE, kit.rrect(cx - 0.05, cx + 0.05, floor + 0.09, floor + 0.14, 0.008, seg=1))],
          where=lambda c: c.y < -0.19 and abs(c.x - cx) < 0.17)
    return base + 0.012


def _ball(p, colour, x, y, z, r):
    profile = [(z + r - r * cos(a), max(r * sin(a), 0.004)) for a in (pi * k / 6 for k in range(7))]
    lib.lathe(p, colour, profile, centre=(x, y), n=10)


def _tub_balls(p, cx, z):
    _ball(p, RED, cx - 0.07, -0.08, z - 0.002, 0.075)
    _ball(p, BLUE, cx + 0.075, -0.02, z - 0.002, 0.062)
    _ball(p, LEAF, cx - 0.01, 0.08, z - 0.002, 0.058)


def _tub_blocks(p, cx, z):
    spots = ((-0.08, -0.11, 0, RED), (0.0, -0.09, 0, BLUE), (0.08, -0.05, 0, LEAF),
             (-0.06, 0.03, 0, MUSTARD), (0.04, 0.06, 0, VIOLET), (-0.04, -0.09, 1, LEAF),
             (0.05, -0.07, 1, RED))
    for dx, dy, level, colour in spots:
        low = z - 0.001 + level * 0.062
        kit.block(p, colour, (cx + dx - 0.032, dy - 0.032, low), (cx + dx + 0.032, dy + 0.032, low + 0.063), r=0.006, bev=0.004,
                  axis="z")


def _tub_books(p, cx, z):
    flat_stack(p, cx - 0.14, -0.17, z - 0.001, ((0.27, 0.23, 0.05), (0.26, 0.22, 0.045), (0.24, 0.21, 0.06), (0.22, 0.2, 0.04)), 1)


TUB_FILL = {1: _tub_blocks, 3: _tub_books, 5: _tub_balls, 6: _tub_balls, 7: _tub_books}


def _cubby_case(p):
    shell, inner = WHITE, OAK
    for s in (-1, 1):
        kit.block(p, shell, (min(s * 0.6, s * 0.58), -0.21, 0.0), (max(s * 0.6, s * 0.58), 0.21, 0.88), r=0.005, bev=0.003)
    kit.block(p, inner, (-0.6, -0.21, 0.876), (0.6, 0.21, 0.90), r=0.008, bev=0.004, axis="x")
    for z in CUBBY_Z:
        kit.block(p, shell, (-0.581, -0.208, z - 0.02), (0.581, 0.202, z), r=0.003, bev=0.002, axis="x")
    for x in (-0.1967, 0.1967):
        lib.block(p, shell, (x - 0.01, -0.207, 0.041), (x + 0.01, 0.2, 0.878))
    lib.block(p, shell, (-0.582, 0.196, 0.041), (0.582, 0.208, 0.878))
    lib.block(p, DARK, (-0.581, -0.19, 0.0), (0.581, -0.17, 0.042))
    for cx in CUBBY_X:
        for floor in CUBBY_Z:
            for s in (-1, 1):
                wall = cx + s * 0.1875
                lib.block(p, GALV, (min(wall, wall - s * 0.019), -0.206, floor + 0.190),
                          (max(wall, wall - s * 0.019), 0.197, floor + 0.198))


@piece("Bookshelf03")
def cubbies():
    """Cubbies (1.20 x 0.42 x 0.90), 3 x 3, each with a tub on two runners (Bin1..Bin9, out 0.24); a few hold toys and books."""
    p = Prop("SL_Bookshelf_03")
    _cubby_case(p)
    for k in range(9):
        row, col = divmod(k, 3)
        cx, floor = CUBBY_X[col], CUBBY_Z[2 - row]
        with p.part(f"Bin{k + 1}", pivot=(cx, -0.21, floor + 0.1), kind="slide", axis=AXIS_Y, limit=-0.24):
            z = _tub(p, TUB_COLOURS[row], cx, floor)
            if k in TUB_FILL:
                TUB_FILL[k](p, cx, z)
    return p


# ---- library cart -------------------------------------------------------------------------------------------------------------

def _tilt(y0, z0, angle):
    """Points on a shelf leaning back: a runs front to back along it, b stands off it."""
    return lambda x, a, b: (x, y0 + a * cos(angle) + b * sin(angle), z0 - a * sin(angle) + b * cos(angle))


def _tilted_box(p, colour, at, xs, a_span, b_span):
    """A board in the frame of a tilted shelf."""
    ring = [(a_span[0], b_span[0]), (a_span[1], b_span[0]), (a_span[1], b_span[1]), (a_span[0], b_span[1])]
    lib.skin(p, colour, [[at(x, a, b) for a, b in ring] for x in xs])


def _cart_shelf(p, z, seed):
    at = _tilt(-0.01, z, radians(14))
    xs, lips = (-0.4265, 0.4265), (-0.4252, 0.4252)
    _tilted_box(p, YELLOW, at, xs, (-0.14, 0.14), (-0.018, 0.0))
    _tilted_box(p, YELLOW, at, lips, (0.124, 0.1392), (-0.008, 0.15))
    _tilted_box(p, YELLOW, at, lips, (-0.1392, -0.126), (-0.008, 0.022))
    x, count = -0.418, 0
    while count < 40:
        k = seed + count
        t, h = BOOK_WIDTHS[k % 6], BOOK_HEIGHTS[(k * 2 + 1) % 7]
        if x + t > (0.418 if seed % 2 else 0.29):
            return
        book(p, lambda u, v, w, x0=x: at(x0 + u, -0.076 + v, w - 0.0004), (t, h, 0.2005), BOOK_COLOURS[(k * 3) % 10],
             PAGES if k % 3 == 0 else None)
        x, count = x + t, count + 1


@piece("BookCart01")
def book_cart():
    """A library cart (0.90 x 0.45 x 1.05): two round-topped ends on casters, two sloped shelves with a back lip, a flat base."""
    p = Prop("SL_BookCart_01")
    end = GREEN
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.45, s * 0.424))
        kit.slab(p, end, kit.rrect(-0.21, 0.21, 0.116, 1.05, 0.03, 0.17, seg=3), "x", x0, x1, bev=0.006)
        for y in (-0.165, 0.165):
            school.caster(p, s * 0.437, y, 0.122, radius=0.047)
    kit.block(p, YELLOW, (-0.427, -0.19, 0.14), (0.427, 0.19, 0.162), r=0.006, bev=0.003, axis="x")
    _cart_shelf(p, 0.44, 3)
    _cart_shelf(p, 0.76, 6)
    flat_stack(p, -0.3, -0.13, 0.161, ((0.26, 0.21, 0.05), (0.25, 0.2, 0.04), (0.22, 0.19, 0.045)), 4)
    flat_stack(p, 0.05, -0.12, 0.161, ((0.24, 0.2, 0.038), (0.22, 0.19, 0.05)), 0)
    return p


# ---- card catalog -------------------------------------------------------------------------------------------------------------

CARD_X = tuple(-0.312 + 0.156 * k for k in range(5))
CARD_Z = tuple(0.7175 + 0.145 * k for k in range(4))
CARD_MOVING = ((1, 2), (3, 1), (0, 0), (2, 3))
CASE_WOOD = WALNUT


def _rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def _card_front(p, cx, cz):
    """A drawer's front with its painted label frame and a brass pull."""
    outline = _rect(cx - 0.0755, cx + 0.0755, cz - 0.0695, cz + 0.0695)
    marks = [(GOLD, _rect(cx - 0.042, cx + 0.042, cz + 0.004, cz + 0.046)),
             (PAGES, _rect(cx - 0.033, cx + 0.033, cz + 0.013, cz + 0.037))]
    kit.painted(p, OAK, outline, marks, lambda u, v: (u, -0.222, v), FRONT, depth=(0, 0.013, 0))
    kit.disc(p, GOLD, (cx, -0.229, cz - 0.028), 0.015, 0.016, n=8)


def _card_tray(p, cx, cz):
    low = cz - 0.0692                      # its floor rides on the shelf under it
    lib.block(p, CASE_WOOD, (cx - 0.068, -0.212, low), (cx + 0.068, 0.17, low + 0.007))
    for s in (-1, 1):
        x0, x1 = sorted((cx + s * 0.069, cx + s * 0.062))
        lib.block(p, CASE_WOOD, (x0, -0.211, low + 0.002), (x1, 0.168, low + 0.07))
    lib.block(p, CASE_WOOD, (cx - 0.066, 0.162, low + 0.003), (cx + 0.066, 0.169, low + 0.068))
    for k in range(7):
        y = -0.19 + 0.045 * k + (0.007 if k % 3 == 1 else 0.0)
        top = low + (0.108 if k % 4 == 2 else 0.094 + 0.003 * (k % 3))
        lib.block(p, PAGES, (cx - 0.056, y, low + 0.005), (cx + 0.056, y + 0.008, top))


def _card_case(p):
    for s in (-1, 1):
        for y in (-0.19, 0.19):
            lib.tube(p, CASE_WOOD, "z", [(0.0, 0.015, 0.015, s * 0.38, y), (0.63, 0.028, 0.028, s * 0.38, y)], n=8)
        lib.block(p, CASE_WOOD, (s * 0.38 - 0.012, -0.19, 0.17), (s * 0.38 + 0.012, 0.19, 0.20))
    lib.block(p, CASE_WOOD, (-0.38, -0.012, 0.172), (0.38, 0.012, 0.198))
    kit.block(p, CASE_WOOD, (-0.425, -0.225, 0.62), (0.425, 0.225, 0.648), r=0.008, bev=0.006, axis="z")
    kit.block(p, CASE_WOOD, (-0.425, -0.225, 1.222), (0.425, 0.225, 1.25), r=0.008, bev=0.006, axis="z")
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.41, s * 0.387))
        lib.block(p, CASE_WOOD, (x0, -0.21, 0.646), (x1, 0.215, 1.224))
    for k in range(4):
        x = -0.234 + 0.156 * k
        lib.block(p, CASE_WOOD, (x - 0.0035, -0.21, 0.646), (x + 0.0035, 0.208, 1.224))
    for k in range(3):
        z = 0.79 + 0.145 * k
        lib.block(p, CASE_WOOD, (-0.388, -0.209, z - 0.0035), (0.388, 0.207, z + 0.0035))
    lib.block(p, CASE_WOOD, (-0.388, 0.2, 0.646), (0.388, 0.212, 1.224))


@piece("CardCatalog01")
def card_catalog():
    """A card catalog (0.85 x 0.45 x 1.25): case on four legs, 5 x 4 drawers; four of them (Drawer1..4) pull out on hollow trays."""
    p = Prop("SL_CardCatalog_01")
    _card_case(p)
    for col, x in enumerate(CARD_X):
        for row, z in enumerate(CARD_Z):
            if (col, row) not in CARD_MOVING:
                _card_front(p, x, z)
    for k, (col, row) in enumerate(CARD_MOVING):
        cx, cz = CARD_X[col], CARD_Z[row]
        with p.part(f"Drawer{k + 1}", pivot=(cx, -0.21, cz), kind="slide", axis=AXIS_Y, limit=-0.27):
            _card_front(p, cx, cz)
            _card_tray(p, cx, cz)
    return p


# ---- clocks -------------------------------------------------------------------------------------------------------------------

def _clock_point(centre, hour_angle, length, across, side):
    """A point on a dial: `hour_angle` degrees clockwise from twelve, `side` is +1 or -1 for the way right runs."""
    a = radians(hour_angle)
    u = sin(a) * length + cos(a) * across
    v = cos(a) * length - sin(a) * across
    return (centre[0] + side * u, centre[1] + v)


def _hand(centre, angle, long, half, side=1.0, tail=0.025):
    spots = ((-tail, -half), (long * 0.9, -half * 0.8), (long, 0.0), (long * 0.9, half * 0.8), (-tail, half))
    return [_clock_point(centre, angle, length, across, side) for length, across in spots]


def _ticks(centre, radius, side=1.0):
    marks = []
    for k in range(12):
        big = k % 3 == 0
        half, inner = (0.007, 0.73) if big else (0.004, 0.82)
        outline = [_clock_point(centre, 30 * k, length, across, side)
                   for length, across in ((radius * inner, -half), (radius * 0.93, -half), (radius * 0.93, half), (radius * inner, half))]
        marks.append((GRAPHITE, outline))
    return marks


@piece("Clock01")
def wall_clock():
    """A wall clock 0.33 across: rim, dial with ticks, three hands (each turns) on a pin; ten past ten."""
    p = Prop("SL_Clock_01")
    lib.lathe(p, NAVY, [(0.0, 0.158), (-0.042, 0.167), (-0.057, 0.157), (-0.055, 0.143), (0.0, 0.143)], axis="y", n=24, wrap=True)
    dial = kit.oval(0, 0, 0.1445, 0.1445, n=24)
    kit.painted(p, WHITE, dial, _ticks((0, 0), 0.143), lambda u, v: (u, -0.028, v), FRONT, depth=(0, 0.026, 0))
    lib.lathe(p, GALV, [(-0.062, 0.008), (-0.027, 0.008)], axis="y", n=10)
    hands = (("HourHand", BLACK, 305, 0.074, 0.009, -0.038), ("MinuteHand", BLACK, 60, 0.112, 0.0065, -0.045),
             ("SecondHand", RED, 210, 0.12, 0.0025, -0.052))
    for role, colour, angle, long, half, y in hands:
        with p.part(role, pivot=(0, y, 0), kind="spin", axis=AXIS_Y, limit=360):
            lib.prism(p, colour, _hand((0, 0), angle, long, half), y - 0.0025, y + 0.0025, plane="y")
    return p


def _hall_dial(p, side, y, z):
    """One face of the hall clock: dial, ticks and hands looking along +X (side 1) or -X (side -1)."""
    centre = (y, z)
    dial = kit.oval(y, z, 0.1375, 0.1375, n=24)
    kit.painted(p, WHITE, dial, _ticks(centre, 0.136, side), lambda u, v: (side * 0.055, u, v), (side, 0, 0),
                depth=(-side * 0.012, 0, 0))
    for colour, angle, long, half, out in ((BLACK, 305, 0.07, 0.009, 0.059), (BLACK, 60, 0.105, 0.0065, 0.063),
                                           (RED, 210, 0.11, 0.0025, 0.067)):
        x0, x1 = sorted((side * (out - 0.002), side * (out + 0.002)))
        lib.prism(p, colour, _hand(centre, angle, long, half, side), x0, x1, plane="x")
    lib.lathe(p, GALV, [(side * 0.05, 0.008), (side * 0.072, 0.008)], centre=(y, z), axis="x", n=8)


@piece("Clock02")
def hall_clock():
    """A two-faced hall clock: wall plate, arm, hanger and a drum whose dials look up and down the hall."""
    p = Prop("SL_Clock_02")
    case = DARK
    y, z = -0.23, -0.055
    kit.block(p, case, (-0.055, -0.016, -0.02), (0.055, 0.0, 0.22), r=0.012, bev=0.004)
    for sz in (0.01, 0.19):
        school.screw(p, (0, -0.0165, sz), AXIS_Y, GALV, radius=0.008)
    school.bent_tube(p, case, [(0, -0.008, 0.18), (0, y, 0.18), (0, y, z + 0.155)], 0.016, bend=0.06, n=8, seg=4)
    lib.rod(p, case, (0, -0.008, 0.04), (0, -0.14, 0.178), 0.009)
    lib.lathe(p, case, [(z + 0.15, 0.036), (z + 0.172, 0.022)], centre=(0, y), n=10)
    lib.lathe(p, case, [(-0.06, 0.155), (-0.07, 0.146), (-0.064, 0.135), (-0.048, 0.135), (0.048, 0.135), (0.064, 0.135),
                        (0.07, 0.146), (0.06, 0.155)], centre=(y, z), axis="x", n=24, wrap=True)
    for side in (-1, 1):
        _hall_dial(p, side, y, z)
    return p


# ---- bells --------------------------------------------------------------------------------------------------------------------

def _ring_sound(p, pos, event, loud):
    p.emit("sound", "Ring", pos=pos, event=event, loop=False, loudness=loud, when="trigger")


@piece("Bell01")
def school_bell():
    """A school bell: red gong on a post, striker box under it, arm and ball beside the rim."""
    p = Prop("SL_Bell_01")
    gz = 0.02
    box = DARK
    lib.lathe(p, RED, [(-0.040, 0.130), (-0.068, 0.120), (-0.086, 0.080), (-0.096, 0.015), (-0.086, 0.015),
                               (-0.078, 0.072), (-0.062, 0.110), (-0.038, 0.121)], centre=(0, gz), axis="y", n=20, wrap=True)
    lib.lathe(p, box, [(-0.091, 0.017), (0.0, 0.02)], centre=(0, gz), axis="y", n=10)
    lib.lathe(p, GALV, [(-0.106, 0.009), (-0.098, 0.022), (-0.092, 0.022)], centre=(0, gz), axis="y", n=10)
    kit.block(p, box, (-0.055, -0.034, -0.15), (0.055, 0.0, -0.055), r=0.012, bev=0.005)
    lib.block(p, box, (-0.022, -0.02, -0.06), (0.022, -0.001, gz))
    for sx in (-0.035, 0.035):
        school.screw(p, (sx, -0.0345, -0.125), AXIS_Y, GALV, radius=0.007)
    ball = Vector((0.108, -0.045, -0.082))
    lib.sweep(p, GALV, [(0.045, -0.02, -0.12), (0.095, -0.04, -0.12), ball], 0.006, n=6)
    _ball(p, GALV, ball.x, ball.y, ball.z - 0.014, 0.014)
    lib.lathe(p, GALV, [(-0.195, 0.011), (-0.147, 0.011)], centre=(0, -0.014), n=8)
    _ring_sound(p, (0, -0.07, gz), "school_bell", 0.9)
    return p


def _slant_y(z):
    """The front of the loudspeaker box: it leans out at the top."""
    return -0.082 - (z + 0.15) / 0.30 * 0.038


@piece("Loudspeaker01")
def loudspeaker():
    """A slanted wooden loudspeaker box with grille cloth and screws."""
    p = Prop("SL_Loudspeaker_01")
    lib.prism(p, WALNUT, [(0.0, -0.15), (0.0, 0.15), (-0.12, 0.15), (-0.082, -0.15)], -0.15, 0.15, bevel=0.008, plane="x")
    outline = kit.rrect(-0.112, 0.112, -0.112, 0.112, 0.03, seg=2)
    marks = [("fabric_brown", kit.rrect(-0.095, 0.095, z - 0.007, z + 0.007, 0.006, seg=1))
             for z in (-0.072, -0.036, 0.0, 0.036, 0.072)]
    kit.painted(p, TAN, outline, marks, lambda u, v: (u, _slant_y(v) - 0.004, v), FRONT, depth=(0, 0.01, 0))
    for sx in (-0.128, 0.128):
        for sz in (-0.128, 0.128):
            school.screw(p, (sx, _slant_y(sz) - 0.001, sz), AXIS_Y, GALV, radius=0.007, depth=0.006)
    _ring_sound(p, (0, -0.11, 0), "announcement_chime", 0.8)
    return p


@piece("Bell02")
def hand_bell():
    """A brass hand bell (0.13 x 0.25): hollow flared bell, clapper hanging inside, ferrule and turned wooden handle."""
    p = Prop("SL_Bell_02")
    brass, wood = GOLD, WALNUT
    lib.lathe(p, brass, [(0.0, 0.065), (0.008, 0.063), (0.022, 0.050), (0.055, 0.042), (0.090, 0.037), (0.108, 0.024),
                         (0.114, 0.004), (0.102, 0.004), (0.096, 0.022), (0.085, 0.031), (0.052, 0.036), (0.022, 0.044),
                         (0.008, 0.057), (0.0, 0.059)], n=16, wrap=True)
    lib.rod(p, DARK, (0, 0, 0.108), (0, 0, 0.022), 0.0035)
    _ball(p, DARK, 0, 0, 0.004, 0.012)
    lib.lathe(p, brass, [(0.108, 0.018), (0.124, 0.017), (0.130, 0.012)], n=12)
    lib.lathe(p, wood, [(0.127, 0.011), (0.142, 0.015), (0.150, 0.010), (0.185, 0.014), (0.215, 0.019), (0.236, 0.016),
                        (0.246, 0.006), (0.250, 0.003)], n=12)
    _ring_sound(p, (0, 0, 0.05), "hand_bell", 0.7)
    return p


# ---- exit signs ---------------------------------------------------------------------------------------------------------------

def _runner_marks(scale, colour):
    """A figure running to a door and an arrow pointing the way, as outlines in (x, z)."""
    def at(points):
        return [(u * scale, v * scale) for u, v in points]

    def limb(points, width):
        return school.stroke(at(points), width * scale)

    shapes = [
        at(kit.oval(-0.038, 0.047, 0.014, 0.014, n=10)),
        limb([(-0.045, 0.030), (-0.063, -0.012)], 0.024),
        limb([(-0.047, 0.025), (-0.022, 0.012), (-0.008, 0.027)], 0.012),
        limb([(-0.047, 0.025), (-0.078, 0.022), (-0.092, 0.000)], 0.012),
        limb([(-0.060, -0.010), (-0.033, -0.030), (-0.034, -0.060)], 0.015),
        limb([(-0.063, -0.010), (-0.085, -0.040), (-0.116, -0.048)], 0.015),
        limb([(0.002, -0.066), (0.002, 0.064), (0.028, 0.064), (0.028, -0.066)], 0.009),
        at([(0.046, -0.012), (0.092, -0.012), (0.092, 0.012), (0.046, 0.012)]),
        at([(0.090, -0.036), (0.128, 0.0), (0.090, 0.036)]),
    ]
    return [(colour, outline) for outline in shapes]


CAP, STEM = 0.0575, 0.018  # half the letter height, and the width of a stroke
LETTER_WIDTHS = (0.048, 0.060, STEM, 0.052)  # E, X, I, T
LETTER_GAP = 0.016
ARROW_GAP, ARROW_REACH = 0.012, 0.028


def _letter_e(x0, width):
    x1, mid = x0 + width, STEM / 2
    return [(x0, -CAP), (x1, -CAP), (x1, -CAP + STEM), (x0 + STEM, -CAP + STEM), (x0 + STEM, -mid), (x1 - 0.008, -mid),
            (x1 - 0.008, mid), (x0 + STEM, mid), (x0 + STEM, CAP - STEM), (x1, CAP - STEM), (x1, CAP), (x0, CAP)]


def _letter_x(x0, width):
    """Two crossed bars as one outline: the notches sit where the bars' edges cross."""
    x1, mid, arm = x0 + width, x0 + width / 2, STEM * 1.15
    notch_x, notch_z = arm / 2, CAP * arm / (width - arm)
    return [(x0, -CAP), (x0 + arm, -CAP), (mid, -notch_z), (x1 - arm, -CAP), (x1, -CAP), (mid + notch_x, 0.0),
            (x1, CAP), (x1 - arm, CAP), (mid, notch_z), (x0 + arm, CAP), (x0, CAP), (mid - notch_x, 0.0)]


def _letter_i(x0, width):
    return [(x0, -CAP), (x0 + width, -CAP), (x0 + width, CAP), (x0, CAP)]


def _letter_t(x0, width):
    x1, a, b = x0 + width, x0 + (width - STEM) / 2, x0 + (width + STEM) / 2
    return [(a, -CAP), (b, -CAP), (b, CAP - STEM), (x1, CAP - STEM), (x1, CAP), (x0, CAP), (x0, CAP - STEM), (a, CAP - STEM)]


def _exit_marks(colour, arrow=False):
    """The word EXIT, centered, with a chevron pointing right after it when `arrow` is set."""
    total = sum(LETTER_WIDTHS) + 3 * LETTER_GAP
    left = -(total + (ARROW_GAP + ARROW_REACH if arrow else 0.0)) / 2
    shapes = []
    for make, width in zip((_letter_e, _letter_x, _letter_i, _letter_t), LETTER_WIDTHS):
        shapes.append(make(left, width))
        left += width + LETTER_GAP
    if arrow:
        x = left - LETTER_GAP + ARROW_GAP
        shapes.append([(x, -0.036), (x + 0.013, -0.036), (x + ARROW_REACH, 0.0), (x + 0.013, 0.036), (x, 0.036),
                       (x + ARROW_REACH - 0.013, 0.0)])
    return [(colour, outline) for outline in shapes]


def _sign_box(p, half_x, half_z, face, marks):
    kit.block(p, ENAMEL, (-half_x, -0.048, -half_z), (half_x, 0.0, half_z), r=0.012, bev=0.006)
    outline = kit.rrect(-half_x + 0.014, half_x - 0.014, -half_z + 0.014, half_z - 0.014, 0.006, seg=1)
    kit.painted(p, face, outline, marks, lambda u, v: (u, -0.0495, v), FRONT, depth=(0, 0.004, 0))


def _sign_light(p, colour, pos):
    p.emit("light", "Sign", pos=pos, colour=colour, range=1.5, intensity=0.4, flicker=False, when="on", shape="point")


@piece("ExitSign01")
def exit_sign():
    """A US exit box (0.32 x 0.05 x 0.20): white face, red EXIT and a chevron to the right."""
    p = Prop("SL_ExitSign_01")
    _sign_box(p, 0.16, 0.10, SIGN_FACE, _exit_marks(EXIT_RED, arrow=True))
    _sign_light(p, "red", (0, -0.07, 0))
    p.trait("power")
    return p


def _lamp_head(p, x):
    """An emergency lamp on the wall bar: stem, swivel, a can and its lens, tipped down and forward."""
    body = DARK
    lib.rod(p, body, (x, -0.015, -0.085), (x, -0.06, -0.10), 0.011)
    back, front = Vector((x, -0.045, -0.092)), Vector((x, -0.112, -0.112))
    way = (front - back).normalized()
    lib.sweep(p, body, [back, back + way * 0.015, front], [0.026, 0.046, 0.05], n=12)
    lib.sweep(p, "glow_amber", [front - way * 0.004, front + way * 0.006], [0.04, 0.038], n=12)
    p.emit("light", "Lamp" + ("L" if x < 0 else "R"), pos=tuple(front + way * 0.02), colour="warm", range=6.0, intensity=1.0,
           flicker=False, when="on", shape="spot")


@piece("ExitSign02")
def exit_sign_lamps():
    """A red-lettered EXIT box over a wall bar that carries two emergency lamp heads (0.50 x 0.12 x 0.24)."""
    p = Prop("SL_ExitSign_02")
    _sign_box(p, 0.15, 0.09, SIGN_FACE, _exit_marks(EXIT_RED))
    kit.block(p, GALV, (-0.25, -0.022, -0.105), (0.25, 0.0, -0.075), r=0.006, bev=0.003, axis="x")
    for s in (-1, 1):
        _lamp_head(p, s * 0.21)
    _sign_light(p, "red", (0, -0.07, 0))
    p.trait("power")
    return p


@piece("ExitSign03")
def exit_sign_runner():
    """A lit exit box (0.32 x 0.05 x 0.20) with the running figure, door and arrow."""
    p = Prop("SL_ExitSign_03")
    _sign_box(p, 0.16, 0.10, "tractor_green", _runner_marks(1.0, WHITE))
    _sign_light(p, "green", (0, -0.07, 0))
    p.trait("power")
    return p


# ---- pictures -----------------------------------------------------------------------------------------------------------------

def _head_marks(at, size, look, style):
    """Shoulders, neck, head and hair of one sitter. at: head middle (x, z); size: head half-height; look: (skin, hair, clothes);
    style 0 short, 1 long, 2 bun. Returned back to front."""
    x, z = at
    r = size
    skin, hair, clothes = look

    def shape(points):
        return [(x + u * r, z + v * r) for u, v in points]

    marks = []
    if style == 1:
        marks.append((hair, shape([(-1.15, -1.25), (1.15, -1.25), (1.05, 0.5), (0.55, 1.15), (-0.55, 1.15), (-1.05, 0.5)])))
    elif style == 2:
        marks.append((hair, shape([(-0.5, 0.8), (0.5, 0.8), (0.42, 1.55), (-0.42, 1.55)])))
    marks += [
        (clothes, shape([(-1.65, -2.8), (1.65, -2.8), (1.25, -1.2), (-1.25, -1.2)])),
        (skin, shape([(-0.34, -1.3), (-0.8, -0.45), (-0.74, 0.5), (0.0, 1.0), (0.74, 0.5), (0.8, -0.45), (0.34, -1.3)])),
        (hair, shape([(-0.86, 0.12), (0.1, 0.45), (0.86, 0.18), (0.55, 1.0), (-0.55, 1.0)])),
    ]
    return marks


def _sitter(k):
    return SKINS[(k * 3 + k // 4) % 4], HAIRS[(k * 5 + 1) % 6], CLOTHES[(k * 3) % 8]


@piece("ClassPicture01")
def class_picture():
    """A framed class photograph (0.60 x 0.45): three rows of heads and shoulders, the teacher at the end of the back row."""
    p = Prop("SL_ClassPicture_01")
    marks = [("dark_brown", kit.rrect(-0.28, 0.28, -0.2, -0.135, 0.004, seg=1))]
    k = 0
    for count, z, pitch in ((6, 0.092, 0.080), (5, 0.012, 0.092), (6, -0.078, 0.084)):
        for i in range(count):
            look = _sitter(k)
            if k == 5:
                look = (look[0], SILVER, GRAPHITE)
            marks += _head_marks(((i - (count - 1) / 2) * pitch, z), 0.03 if k != 5 else 0.034, look, (k * 7 + 1) % 3)
            k += 1
    school.board(p, WALNUT, "fabric_blue", (0.60, 0.45), marks, depth=0.03, border=0.032, recess=0.01)
    return p


@piece("ClassPicture02")
def portrait_grid():
    """A board of 4 x 5 small portraits (0.70 x 0.90); one place is blank."""
    p = Prop("SL_ClassPicture_02")
    marks = []
    for row in range(5):
        for col in range(4):
            k = row * 4 + col
            x, z = -0.2325 + col * 0.155, 0.324 - row * 0.162
            blank = k == 13
            marks.append((GALV if blank else SKY, _rect(x - 0.062, x + 0.062, z - 0.07, z + 0.07)))
            if not blank:
                marks += _head_marks((x, z + 0.012), 0.028, _sitter(k + 3), (k * 5 + 2) % 3)
    school.board(p, DARK, PAGES, (0.70, 0.90), marks, depth=0.03, border=0.028, recess=0.01)
    return p


def _profile_frame(p, colour, half, profile):
    """A picture frame whose cross-section follows `profile`: (depth toward the viewer, inset from the outer edge) pairs."""
    hx, hz = half
    outer = kit.rrect(-hx, hx, -hz, hz, 0.008, seg=1)
    rings = [[Vector((u - by * (1 if u > 0 else -1), -deep, v - by * (1 if v > 0 else -1))) for u, v in outer] for deep, by in profile]
    kit.skin(p, rings, colour, loop=True)


def _principal_marks():
    head = _head_marks((0.0, 0.055), 0.07, (SKIN, SILVER, NAVY), 0)
    shirt = [(WHITE, [(-0.042, -0.024), (0.042, -0.024), (0.0, -0.11)]),
             (RED, [(-0.009, -0.026), (0.009, -0.026), (0.015, -0.09), (0.0, -0.108), (-0.015, -0.09)])]
    face = [(BLACK, kit.oval(s * 0.022, 0.06, 0.006, 0.006, n=6)) for s in (-1, 1)]
    for s in (-1, 1):
        face += school.ring_marks(DARK, (s * 0.023, 0.059), (0.02, 0.017), SKIN, width=0.004, n=8)
        face.append((BLACK, kit.oval(s * 0.023, 0.059, 0.006, 0.006, n=6)))
    face += [(DARK, [(-0.005, 0.066), (0.005, 0.066), (0.005, 0.062), (-0.005, 0.062)]),
             (SILVER, [(-0.026, 0.013), (0.0, 0.024), (0.026, 0.013), (0.0, 0.015)]),
             ("rust_dark", [(-0.018, 0.004), (0.018, 0.004), (0.01, -0.003), (-0.01, -0.003)])]
    lapels = [(GRAPHITE, school.stroke([(s * 0.05, -0.025), (s * 0.018, -0.115)], 0.012)) for s in (-1, 1)]
    return head[:1] + shirt + head[1:] + lapels + face


@piece("ClassPicture03")
def principal_portrait():
    """A principal's portrait in a molded gilt frame (0.50 x 0.62): bust in suit, shirt, tie and glasses."""
    p = Prop("SL_ClassPicture_03")
    _profile_frame(p, GOLD, (0.25, 0.31), ((0.0, 0.004), (0.028, 0.0), (0.04, 0.014), (0.027, 0.028), (0.033, 0.042),
                                              (0.022, 0.052), (0.008, 0.056), (0.0, 0.056)))
    canvas = kit.rrect(-0.197, 0.197, -0.257, 0.257, 0.004, seg=1)
    marks = [(c, [(u, max(min(v, 0.255), -0.255)) for u, v in outline]) for c, outline in _principal_marks()]
    body = [(NAVY, [(-0.16, -0.254), (0.16, -0.254), (0.145, -0.11), (0.06, -0.045), (-0.06, -0.045), (-0.145, -0.11)])]
    kit.painted(p, MAROON, canvas, body + marks, lambda u, v: (u, -0.012, v), FRONT, depth=(0, 0.011, 0))
    return p


def _turned(centre, degrees):
    """A map turning points (x, z) given round a frame's middle, then moving them to `centre`."""
    a = radians(degrees)
    return lambda u, v: (centre[0] + u * cos(a) - v * sin(a), centre[1] + u * sin(a) + v * cos(a))


def _small_frame(p, spot, half, colours, picture):
    """One frame with its picture. spot: (x, z, tilt); colours: (frame, ground); picture: marks round the frame's middle."""
    x, z, tilt = spot
    turn = _turned((x, z), tilt)
    frame_colour, ground = colours
    hx, hz = half

    def box(a, b):
        return [turn(u, v) for u, v in kit.rrect(-a, a, -b, b, 0.006, seg=1)]

    kit.frame(p, frame_colour, box(hx, hz), box(hx - 0.028, hz - 0.028), "y", -0.028, 0.0, bev=0.006)
    marks = [(colour, [turn(u, v) for u, v in outline]) for colour, outline in picture]
    kit.painted(p, ground, box(hx - 0.022, hz - 0.022), marks, lambda u, v: (u, -0.015, v), FRONT, depth=(0, 0.014, 0))


def _landscape():
    return [(YELLOW, kit.oval(0.06, 0.07, 0.032, 0.032, n=10)),
            (GREEN, [(-0.14, -0.04), (-0.05, 0.04), (0.04, -0.02), (0.09, 0.015), (0.14, -0.03), (0.14, -0.12), (-0.14, -0.12)]),
            ("straw", [(-0.14, -0.07), (-0.02, -0.045), (0.14, -0.08), (0.14, -0.12), (-0.14, -0.12)])]


def _team():
    marks = []
    for k, (x, z) in enumerate(((-0.075, 0.075), (0.0, 0.08), (0.075, 0.075), (-0.04, -0.015), (0.04, -0.015))):
        marks += _head_marks((x, z), 0.028, _sitter(k + 1), k % 3)
    return marks


def _house():
    return [(GREEN, [(-0.13, -0.09), (0.13, -0.09), (0.13, -0.06), (-0.13, -0.06)]),
            (ORANGE, [(-0.07, -0.064), (0.05, -0.064), (0.05, 0.02), (-0.07, 0.02)]),
            (RED, [(-0.085, 0.016), (-0.01, 0.085), (0.065, 0.016)]),
            (BLUE, [(-0.03, -0.064), (0.01, -0.064), (0.01, -0.01), (-0.03, -0.01)]),
            (YELLOW, kit.oval(0.09, 0.065, 0.025, 0.025, n=8))]


@piece("ClassPicture04")
def three_frames():
    """Three small frames on their nails (1.10 x 0.55), the middle one hanging crooked."""
    p = Prop("SL_ClassPicture_04")
    _small_frame(p, (-0.39, 0.0, 0.0), (0.16, 0.14), (WALNUT, LINEN), _landscape())
    _small_frame(p, (0.0, -0.03, 11.0), (0.165, 0.21), (GOLD, "fabric_blue"), _team())
    _small_frame(p, (0.39, 0.0, 0.0), (0.16, 0.14), (DARK, PAGES), _house())
    nail = Vector((0.0, -0.012, 0.255))
    turn = _turned((0.0, -0.03), 11.0)
    corners = [turn(u, 0.195) for u in (-0.11, 0.11)]
    for x, z in corners:
        lib.rod(p, GALV, nail, (x, -0.012, z), 0.0025)
    kit.disc(p, GALV, (0.0, -0.01, 0.255), 0.009, 0.02, n=8)
    return p


# ---- pennants, sign, paddle ---------------------------------------------------------------------------------------------------

def _cord_z(x):
    return 0.06 + 0.10 * x * x


@piece("Pennant01")
def pennants():
    """Seven pennants on a sagging cord pinned at both ends (2.0 x 0.35)."""
    p = Prop("SL_Pennant_01")
    path = [(x / 7, -0.012, _cord_z(x / 7)) for x in range(-7, 8)]
    lib.sweep(p, "horn_cream", path, 0.006, n=6)
    for s in (-1, 1):
        kit.disc(p, DARK, (s * 1.0, -0.011, _cord_z(1.0)), 0.016, 0.022, n=10)
    colours = (RED, YELLOW, GREEN, BLUE)
    for k in range(7):
        mid = (k - 3) * 0.27
        left, right = mid - 0.11, mid + 0.11
        outline = [(left, _cord_z(left) + 0.004), (mid, _cord_z(mid) + 0.004), (right, _cord_z(right) + 0.004),
                   (mid, _cord_z(mid) - 0.235)]
        lib.prism(p, colours[k % 4], outline, -0.017, -0.013, plane="y")
    return p


def _book_symbol(side):
    """An open book, in the across coordinate of one face of the room sign."""
    mid = side * -0.19
    return [(NAVY, [(mid - 0.085, -0.045), (mid - 0.004, -0.06), (mid - 0.004, 0.035), (mid - 0.085, 0.05)]),
            (NAVY, [(mid + 0.004, -0.06), (mid + 0.085, -0.045), (mid + 0.085, 0.05), (mid + 0.004, 0.035)])]


@piece("RoomSign01")
def room_sign():
    """A room sign standing out from the wall on an arm: wall plate, two stubs, a framed panel painted on both sides."""
    p = Prop("SL_RoomSign_01")
    kit.block(p, DARK, (-0.035, -0.012, -0.095), (0.035, 0.0, 0.095), r=0.01, bev=0.003)
    for z in (-0.06, 0.06):
        lib.rod(p, DARK, (0, -0.006, z), (0, -0.05, z), 0.009, n=8)
    kit.slab(p, TEAL, kit.rrect(-0.345, -0.045, -0.1, 0.1, 0.025, seg=2), "x", -0.015, 0.015, bev=0.005)
    for side in (-1, 1):
        panel = sorted((side * -0.32, side * -0.07))
        outline = [(panel[0], -0.078), (panel[1], -0.078), (panel[1], 0.078), (panel[0], 0.078)]

        def on_face(c, way=side):
            return c.x * way > 0.0149

        paint(p, None, [(WHITE, outline)], view=(side, 0, 0), where=on_face)
        paint(p, None, _book_symbol(side), view=(side, 0, 0), where=on_face, level=2)
    return p


def _octagon(r, z):
    return [(r * cos(pi / 8 + k * pi / 4), z + r * sin(pi / 8 + k * pi / 4)) for k in range(8)]


def _paddle_marks(z, flip):
    """The white rim and hand of one face; flip mirrors the thumb for the back."""
    outer, inner = _octagon(0.228, z), _octagon(0.203, z)
    rim = [[outer[k], outer[(k + 1) % 8], inner[(k + 1) % 8], inner[k]] for k in range(8)]
    hand = [kit.rrect(-0.064, 0.062, z - 0.105, z + 0.005, 0.035, seg=2)]
    for k, top in enumerate((0.094, 0.125, 0.112, 0.07)):
        x = -0.064 + k * 0.0322
        hand.append(kit.rrect(x, x + 0.028, z - 0.03, z + top, 0.013, seg=2))
    hand.append([(-0.06, z - 0.085), (-0.06, z - 0.045), (-0.112, z + 0.012), (-0.128, z - 0.006), (-0.09, z - 0.065)])
    return [(WHITE, [(u * flip, v) for u, v in outline]) for outline in rim + hand]


@piece("StopPaddle01")
def stop_paddle():
    """A crossing guard's paddle hung in a wall clip: red octagon with a white hand, a handle with a grip."""
    p = Prop("SL_StopPaddle_01")
    z = 0.145
    lib.prism(p, RED, _octagon(0.2435, z), -0.043, -0.027, bevel=0.003, plane="y")
    for view, flip in ((FRONT, 1.0), ((0, 1, 0), -1.0)):
        paint(p, None, _paddle_marks(z, flip), view=view)
    lib.lathe(p, OAK, [(-0.33, 0.017), (-0.07, 0.017)], centre=(0, -0.035), n=10)
    lib.lathe(p, BLACK, [(-0.375, 0.018), (-0.365, 0.023), (-0.24, 0.022), (-0.23, 0.018)], centre=(0, -0.035), n=10)
    kit.block(p, DARK, (-0.04, -0.008, -0.2), (0.04, 0.0, -0.12), r=0.01, bev=0.003)
    for s in (-1, 1):
        school.bent_tube(p, DARK, [(s * 0.024, -0.004, -0.16), (s * 0.024, -0.056, -0.16), (s * 0.006, -0.06, -0.16)],
                         0.008, bend=0.014, n=6)
    return p


# ---- fire fittings ------------------------------------------------------------------------------------------------------------

@piece("FireAlarm01")
def fire_alarm():
    """A pull station: red box, painted card with a flame, and a T handle hinged at its foot."""
    p = Prop("SL_FireAlarm_01")
    kit.block(p, RED, (-0.065, -0.046, -0.09), (0.065, 0.0, 0.09), r=0.014, bev=0.007)
    card = kit.rrect(-0.045, 0.045, 0.022, 0.078, 0.006, seg=1)
    flame = [(ORANGE, [(0.0, 0.072), (0.016, 0.05), (0.018, 0.04), (0.01, 0.028), (-0.01, 0.028), (-0.018, 0.04),
                              (-0.008, 0.054), (-0.004, 0.047)]),
             (YELLOW, [(0.001, 0.05), (0.008, 0.038), (0.003, 0.03), (-0.006, 0.033), (-0.007, 0.04)])]
    kit.painted(p, WHITE, card, flame, lambda u, v: (u, -0.047, v), FRONT, depth=(0, 0.004, 0))
    pivot = (0.0, -0.053, -0.055)
    for s in (-1, 1):
        lib.block(p, GALV, (min(s * 0.026, s * 0.034), -0.058, -0.063), (max(s * 0.026, s * 0.034), -0.044, -0.047))
    with p.part("Handle", pivot=pivot, kind="hinge", axis="x", limit=40):
        lib.tube(p, GALV, "x", [(-0.0262, 0.006, 0.006, pivot[1], pivot[2]), (0.0262, 0.006, 0.006, pivot[1], pivot[2])], n=8)
        kit.block(p, ENAMEL, (-0.014, -0.061, -0.055), (0.014, -0.048, -0.006), r=0.004, bev=0.002)
        kit.block(p, ENAMEL, (-0.042, -0.064, -0.022), (0.042, -0.047, 0.006), r=0.007, bev=0.004)
    p.emit("sound", "Alarm", pos=(0, -0.05, 0.05), event="fire_alarm", loop=True, loudness=1.0, when="trigger")
    return p


def _knuckles(p, pivot, radius, toward, face):
    """The case's half of a hinge: a pin cap above and below the door's barrel, each with a tab back into the case's front at y = `face`."""
    x, y, z = pivot
    for mid in (z - 0.0265, z + 0.0265):
        kit.disc(p, GALV, (x, y, mid), radius, 0.012, n=12, axis="z")
        x0, x1 = sorted((x, x + toward * 0.022))
        lib.block(p, GALV, (x0, y - radius * 0.7, mid - 0.0052), (x1, face + 0.002, mid + 0.0052))


def _glass_door(p, role, hinge_side, hinge, box, colour, face):
    """A framed glass door before a case whose front is at y = `face`. hinge: (x, y) of the pivot line; box: (x0, x1, z0, z1, thickness); its barrel and the case's knuckles
    sit at a quarter and three quarters of its height."""
    x0, x1, z0, z1, thick = box
    hx, y = hinge
    y0, y1 = y - thick / 2, y + thick / 2
    spots = [z0 + (z1 - z0) * f for f in (0.2, 0.8)]
    pivot = (hx, y, (z0 + z1) / 2)
    with kit.side_door(p, role, hinge_side, hx, y, pivot[2], limit=100):
        outer = kit.rrect(x0, x1, z0, z1, 0.006, seg=1)
        hole = kit.rrect(x0 + 0.035, x1 - 0.035, z0 + 0.035, z1 - 0.035, 0.004, seg=1)
        kit.frame(p, colour, outer, hole, "y", y0, y1, bev=0.003)
        kit.pane(p, "y", y, kit.rrect(x0 + 0.031, x1 - 0.031, z0 + 0.031, z1 - 0.031, 0.004, seg=1))
        knob_x = x1 - 0.018 if hinge_side == LEFT else x0 + 0.018
        kit.disc(p, GALV, (knob_x, y0 - 0.008, pivot[2]), 0.012, 0.018, n=10)
        for z in spots:
            kit.barrel(p, GALV, "z", (hx, y, z), z - 0.02, z + 0.02, thick / 2)
    toward = 1 if hinge_side == LEFT else -1
    for z in spots:
        _knuckles(p, (hx, y, z), thick / 2, toward, face)


def _reel(p, y):
    """One flange of the hose reel: a rim, six spokes and a hub plate."""
    metal = DARK
    lib.lathe(p, metal, [(y - 0.01, 0.252), (y + 0.01, 0.252), (y + 0.01, 0.234), (y - 0.01, 0.234)], axis="y", n=24, wrap=True)
    for k in range(6):
        a = pi * k / 3
        lib.rod(p, metal, (0.05 * cos(a), y, 0.05 * sin(a)), (0.242 * cos(a), y, 0.242 * sin(a)), 0.0065)
    lib.lathe(p, metal, [(y - 0.012, 0.075), (y + 0.012, 0.075)], axis="y", n=16)


def _coil(p, y, start, turns):
    """A flat spiral of hose from the drum outward."""
    steps = int(turns * 14)
    path = []
    for i in range(steps + 1):
        a = start + 2 * pi * i / 14
        r = 0.086 + 0.043 * i / 14
        path.append((r * cos(a), y, r * sin(a)))
    lib.sweep(p, LINEN, path, 0.022, n=6)
    return Vector(path[-1])


def _hose(p):
    lib.lathe(p, GALV, [(-0.19, 0.068), (-0.045, 0.068)], axis="y", n=16)
    _coil(p, -0.093, 0.0, 3.5)
    end = _coil(p, -0.137, pi / 2, 3.25)
    drop = [end, Vector((end.x + 0.05, -0.14, end.z - 0.06)), Vector((0.255, -0.14, -0.08)), Vector((0.265, -0.13, -0.17))]
    lib.sweep(p, LINEN, drop, 0.022, n=6)
    lib.lathe(p, GOLD, [(-0.305, 0.011), (-0.215, 0.022), (-0.185, 0.026), (-0.165, 0.026)], centre=(0.265, -0.13), n=10)
    lib.rod(p, DARK, (0.265, -0.13, -0.2), (0.265, -0.015, -0.2), 0.009)
    lib.lathe(p, DARK, [(-0.212, 0.03), (-0.19, 0.03)], centre=(0.265, -0.13), n=10)


@piece("FireHose01")
def fire_hose():
    """A hose cabinet (0.70 x 0.25 x 0.70): red case, hose coiled between two reel flanges, brass nozzle, valve, glazed door."""
    p = Prop("SL_FireHose_01")
    school.carcass(p, RED, WHITE, (-0.35, -0.228, -0.35), (0.35, 0.0, 0.35), wall=0.02)
    lib.lathe(p, GALV, [(-0.2, 0.03), (-0.015, 0.03)], axis="y", n=12)
    for y in (-0.066, -0.172):
        _reel(p, y)
    lib.lathe(p, GOLD, [(-0.205, 0.024), (-0.196, 0.034), (-0.183, 0.034)], axis="y", n=8)
    _hose(p)
    lib.rod(p, GALV, (-0.27, -0.012, -0.29), (-0.27, -0.09, -0.29), 0.018, n=8)
    lib.lathe(p, RED, [(-0.103, 0.035), (-0.09, 0.045), (-0.078, 0.035)], centre=(-0.27, -0.29), axis="y", n=10)
    _glass_door(p, GLASS_DOOR, LEFT, (-0.358, -0.242), (-0.35, 0.35, -0.35, 0.35, 0.022), MAROON, -0.228)
    return p


def _graft(p, other, offset):
    """Take over another prop's geometry, moved by `offset`."""
    for colour, source in other.parts.items():
        bmesh.ops.translate(source, vec=offset, verts=source.verts)
        mesh = bpy.data.meshes.new("graft")
        source.to_mesh(mesh)
        p._bm(colour).from_mesh(mesh)
        bpy.data.meshes.remove(mesh)


@piece("FireCabinet01")
def fire_cabinet():
    """An extinguisher cabinet: white case, the extinguisher of GD_FireExtinguisher_01 standing on its floor, glazed red door."""
    p = Prop("SL_FireCabinet_01")
    school.carcass(p, ENAMEL, GALV, (-0.17, -0.2, -0.33), (0.17, 0.0, 0.33), wall=0.018)
    _graft(p, decor_clutter.fire_extinguisher(), (0.012, -0.102, -0.3125))
    lib.block(p, DARK, (-0.06, -0.03, 0.02), (0.085, -0.016, 0.045))
    _glass_door(p, GLASS_DOOR, LEFT, (-0.178, -0.211), (-0.17, 0.17, -0.33, 0.33, 0.02), MAROON, -0.2)
    return p


# ---- bulletin boards ------------------------------------------------------------------------------------------------------------

def _sheet(cx, cz, w, h, degrees):
    turn = _turned((cx, cz), degrees)
    return [turn(u, v) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def _paper_marks(cx, cz, size, degrees, colour, art):
    """A pinned sheet and the drawing on it (art 0 a heading band, 1 a round picture, 2 a mountain)."""
    w, h = size
    turn = _turned((cx, cz), degrees)
    marks = [(colour, _sheet(cx, cz, w, h, degrees))]
    if art == 0:
        marks.append((SKY, [turn(u * w, v * h) for u, v in ((-0.38, 0.18), (0.38, 0.18), (0.38, 0.36), (-0.38, 0.36))]))
        marks += [("fur_grey", [turn(u * w, (v + b) * h) for u, v in ((-0.36, 0.0), (0.3, 0.0), (0.3, 0.06), (-0.36, 0.06))])
                  for b in (-0.34, -0.18, -0.02)]
    elif art == 1:
        marks.append((ORANGE, [turn(u, v) for u, v in kit.oval(0, h * 0.08, w * 0.28, w * 0.28, n=10)]))
        marks.append((RED, [turn(u * w, v * h) for u, v in ((-0.3, -0.38), (0.3, -0.38), (0.3, -0.27), (-0.3, -0.27))]))
    else:
        marks.append((GREEN, [turn(u * w, v * h) for u, v in ((-0.4, -0.35), (0.4, -0.35), (0.12, 0.15), (-0.05, -0.08),
                                                                        (-0.18, 0.02))]))
        marks.append((YELLOW, [turn(u, v) for u, v in kit.oval(w * 0.2, h * 0.26, w * 0.12, w * 0.12, n=8)]))
    return marks


def _pin(p, x, z, y, colour):
    kit.disc(p, colour, (x, y - 0.004, z), 0.010, 0.009, n=6)


PINS = (RED, BLUE, GREEN, YELLOW)


def _pinned(p, papers, face_y):
    """Marks for a list of (x, z, width, height, tilt, colour, art) sheets, with a pin at the head of each."""
    marks = []
    for k, (x, z, w, h, tilt, colour, art) in enumerate(papers):
        marks += _paper_marks(x, z, (w, h), tilt, colour, art)
        px, pz = _turned((x, z), tilt)(0, h / 2 - 0.018)
        _pin(p, px, pz, face_y, PINS[k % 4])
    return marks


@piece("BulletinBoard01")
def glazed_board():
    """A bulletin board (1.2 x 0.9): aluminum case, cork with pinned papers, two locking glass doors (Door1, Door2)."""
    p = Prop("SL_BulletinBoard_01")
    school.carcass(p, GALV, TAN, (-0.6, -0.052, -0.45), (0.6, 0.0, 0.45), wall=0.028)
    face = -0.029
    papers = ((-0.40, 0.14, 0.21, 0.29, 3, PAGES, 0), (-0.14, 0.18, 0.18, 0.22, -5, YELLOW, 1),
              (-0.39, -0.22, 0.27, 0.19, -3, WHITE, 2), (-0.15, -0.15, 0.16, 0.23, 6, "pink", 0),
              (0.15, 0.12, 0.22, 0.30, -2, WHITE, 2), (0.41, 0.19, 0.18, 0.22, 5, PAGES, 1),
              (0.34, -0.17, 0.26, 0.28, 2, LINEN, 0), (0.11, -0.25, 0.14, 0.14, -8, "hi_vis", 1))
    cork = kit.rrect(-0.577, 0.577, -0.427, 0.427, 0.004, seg=1)
    kit.painted(p, TAN, cork, _pinned(p, papers, face), lambda u, v: (u, face, v), FRONT, depth=(0, 0.006, 0))
    for role, side, hx, x0, x1 in (("Door1", LEFT, -0.606, -0.598, -0.001), ("Door2", "right", 0.606, 0.001, 0.598)):
        _glass_door(p, role, side, (hx, -0.061), (x0, x1, -0.448, 0.448, 0.018), GRAPHITE, -0.052)
    return p


def _scallops(length, place, count):
    """One border strip with a wavy inner edge: place(along, in) maps to (x, z)."""
    step = length / count
    points = [place(0.0, 0.0)]
    for k in range(count):
        points += [place(k * step + step * f, 0.055 + 0.03 * sin(pi * f)) for f in (0.0, 0.3, 0.7)]
    points += [place(length, 0.055), place(length, 0.0)]
    return points


def _border_marks():
    hx, hz = 1.196, 0.596
    sides = (_scallops(2 * hx, lambda a, d: (-hx + a, hz - d), 20), _scallops(2 * hx, lambda a, d: (-hx + a, -hz + d), 20),
             _scallops(2 * hz, lambda a, d: (-hx + d, -hz + a), 10), _scallops(2 * hz, lambda a, d: (hx - d, -hz + a), 10))
    return [(TEAL, outline) for outline in sides]


def _leaf_marks(x, z, degrees, colour, long):
    turn = _turned((x, z), degrees)
    shape = ((-0.5, 0.0), (-0.2, 0.28), (0.2, 0.26), (0.5, 0.0), (0.2, -0.26), (-0.2, -0.28))
    leaf = [turn(u * long, v * long) for u, v in shape]
    rib = [turn(u * long, v * long) for u, v in ((-0.62, -0.025), (0.3, -0.012), (0.3, 0.012), (-0.62, 0.025))]
    return [(colour, leaf), ("dark_brown", rib)]


@piece("BulletinBoard02")
def long_board():
    """A long cork board (2.4 x 1.2) with a scalloped paper border, pinned work and cut-out leaves."""
    p = Prop("SL_BulletinBoard_02")
    face = -0.022
    papers = ((-0.90, 0.17, 0.26, 0.34, 4, WHITE, 2), (-0.56, -0.17, 0.30, 0.24, -5, YELLOW, 1),
              (-0.24, 0.16, 0.26, 0.34, -2, PAGES, 0), (0.12, -0.13, 0.28, 0.36, 3, WHITE, 1),
              (0.47, 0.17, 0.32, 0.26, -4, LINEN, 2), (0.82, -0.15, 0.26, 0.34, 5, "pink", 0))
    marks = _border_marks() + _pinned(p, papers, face)
    leaves = ((-0.93, -0.3, 30, LEAF, 0.17), (-0.57, 0.3, -20, ORANGE, 0.16), (-0.25, -0.31, 160, RED, 0.15),
              (0.13, 0.31, 15, GREEN, 0.17), (0.47, -0.28, -35, ORANGE, 0.19), (0.86, 0.29, 205, LEAF, 0.18))
    for leaf in leaves:
        marks += _leaf_marks(*leaf)
    cork = kit.rrect(-1.2, 1.2, -0.6, 0.6, 0.012, seg=1)
    kit.painted(p, TAN, cork, marks, lambda u, v: (u, face, v), FRONT, depth=(0, 0.022, 0))
    return p


def _leg(p, colour, foot, head, radius):
    """A round leg with both ends cut level, so it stands flat on the floor."""
    rings = [[(x + radius * cos(pi * k / 4), y + radius * sin(pi * k / 4), z) for k in range(8)] for x, y, z in (foot, head)]
    lib.skin(p, colour, rings)


def _easel_y(z):
    """Where the middle of the easel's front legs is at height z."""
    return -0.2 + 0.25 * z / 1.5


@piece("EaselSign01")
def easel_sign():
    """An easel sign (0.65 x 0.6 x 1.5): three legs under a cap, a ledge, and a leaning poster board with a sun and an arrow."""
    p = Prop("SL_EaselSign_01")
    wood = OAK
    for s in (-1, 1):
        _leg(p, wood, (s * 0.31, -0.2, 0.0), (s * 0.04, 0.05, 1.5), 0.018)
    _leg(p, wood, (0.0, 0.39, 0.0), (0.0, 0.06, 1.47), 0.018)
    kit.block(p, WALNUT, (-0.07, 0.015, 1.455), (0.07, 0.085, 1.515), r=0.012, bev=0.006)
    ledge_y = _easel_y(0.55)
    kit.block(p, WALNUT, (-0.32, ledge_y - 0.065, 0.53), (0.32, ledge_y + 0.012, 0.562), r=0.006, bev=0.003, axis="x")
    outline = kit.rrect(-0.29, 0.29, 0.56, 1.36, 0.015, seg=1)
    marks = [(BLUE, kit.rrect(-0.262, 0.262, 0.588, 1.332, 0.01, seg=1)),
             (WHITE, kit.rrect(-0.235, 0.235, 0.615, 1.305, 0.008, seg=1)),
             (YELLOW, kit.oval(0.0, 1.13, 0.095, 0.095, n=14)),
             (ORANGE, kit.oval(0.0, 1.13, 0.055, 0.055, n=12)),
             (RED, [(-0.18, 0.77), (0.04, 0.77), (0.04, 0.71), (0.18, 0.82), (0.04, 0.93), (0.04, 0.87), (-0.18, 0.87)])]
    kit.painted(p, WALNUT, outline, marks, lambda u, v: (u, _easel_y(v) - 0.034, v), FRONT, depth=(0, 0.022, 0))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "School")
