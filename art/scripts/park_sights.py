"""Things people stop at in a city park, far pieces: a carousel that turns, in the open and in a hall of glass, a bandstand, a fountain, a pond for toy boats, a rowing boat and its landing, a gate.

Run:  blender --python art/scripts/park_sights.py
Sizes and parts are in docs/assets/briefs/park.md. Front -Y, origin in the middle on the ground (rowing boat and landing: on the water). Only the
carousels move: their part Platform turns about the middle. Nobody is on them, and there is no writing.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from park_kit import BLUE, GREY, IRON, RED, SIDES, STONE, TEAL, WATER, WHITE, WOOD, YELLOW, bench, box, fence, pair

PIECES, piece = lib.registry()
CREAM, GOLD, BULB, DARK, POST, SEAT, CLEAR = "cream", "gold", "glow_warm", "metal_dark", "dark_brown", "label_red", "clear_glass"

# ===== A carousel =================================================================================================

HORSE = ((0.62, 0.86), (0.46, 0.5), (0.34, 0.52), (0.36, 0.8), (-0.3, 0.8), (-0.52, 0.5), (-0.62, 0.56), (-0.46, 0.92),
         (-0.72, 1.34), (-0.92, 1.24), (-0.95, 1.36), (-0.66, 1.62), (-0.52, 1.56), (-0.28, 1.12), (0.5, 1.12))       # a jumping horse from the side: back, up


def around(a, r):
    """A placement at angle a and r from the middle: (to the back of a rider, to the outside, up), the front going round to the right as seen from the street."""
    return lambda back, out, z: ((r + out) * cos(a) + back * sin(a), (r + out) * sin(a) - back * cos(a), z)


def horse(p, colour, saddle, at, high):
    """A wooden horse on its pole."""
    lib.skin(p, colour, [[at(b, d, z + high) for b, z in HORSE] for d in (-0.12, 0.12)])
    lib.skin(p, saddle, [[at(b, d, z + high) for b, z in ((-0.1, 0.95), (0.3, 0.95), (0.34, 1.2), (-0.14, 1.2))] for d in (-0.16, 0.16)])
    lib.rod(p, GOLD, at(0.1, 0.0, 0.44), at(0.1, 0.0, 4.0), 0.025, n=3)


def chariot(p, at):
    """A bench with high sides for those who do not ride."""
    for d in SIDES:
        lib.skin(p, SEAT, [[at(b, d * e, z) for b, z in ((0.7, 0.44), (-0.8, 0.44), (-0.95, 0.9), (0.2, 1.0), (0.75, 1.5))] for e in (0.42, 0.48)])
    for b0, b1, z0, z1 in ((0.15, 0.62, 0.75, 0.85), (0.56, 0.64, 0.84, 1.35)):
        lib.skin(p, CREAM, [[at(b, d, z) for b, z in ((b0, z0), (b1, z0), (b1, z1), (b0, z1))] for d in (-0.43, 0.43)])


def merry_go_round(p, flag):
    """A carousel on its step: all but the step is the part Platform, which turns."""
    n = 16
    lib.lathe(p, STONE, [(0.0, 5.3), (0.16, 5.3)], n=n)
    with p.part("Platform", pivot=(0.0, 0.0, 0.0), kind="spin", axis="z", limit=360.0):
        lib.lathe(p, WOOD, [(0.2, 5.0), (0.45, 5.0)], n=n)
        lib.lathe(p, DARK, [(0.15, 1.2), (0.22, 1.2)], n=8)
        inlay.shell(p, [inlay.ring(8, 1.5, z) for z in (0.44, 1.0, 3.3, 4.01)], lambda band, k: (RED, "glass" if k % 2 else CREAM, GOLD)[band])
        rings = [inlay.ring(n, r, z) for r, z in ((5.15, 3.98), (5.5, 3.72), (5.5, 4.35), (3.2, 5.6), (0.5, 6.7))]
        inlay.shell(p, rings, lambda band, k: GOLD if band == 0 else ((RED, CREAM)[(k + (band == 1)) % 2]), (CREAM, RED))
        lib.lathe(p, GOLD, [(6.68, 0.14), (7.0, 0.22), (7.2, 0.04)], n=6)
        if flag:
            lib.rod(p, GOLD, (0.0, 0.0, 7.15), (0.0, 0.0, 7.9), 0.03, n=3)
            lib.skin(p, RED, [[(0.0, d, 7.85), (0.0, d, 7.45), (0.8, d, 7.65)] for d in (-0.01, 0.01)])
        for k in range(n):
            a = 2 * pi * k / n
            x, y = 5.49 * cos(a), 5.49 * sin(a)
            box(p, BULB, (x - 0.07, x + 0.07), (y - 0.07, y + 0.07), (4.28, 4.44))
        coats = (WHITE, "brown_coat", CREAM, "fur_grey")
        for k in range(8):
            horse(p, coats[k % 4], (TEAL, SEAT, BLUE, YELLOW)[(k + k // 4) % 4], around(2 * pi * (k + 0.5) / 8, 4.25), 0.12 + 0.3 * (k % 2))
        for k in range(6):
            at = around(pi * k / 3 + 0.2, 2.75)
            if k % 3:
                horse(p, coats[(k + 1) % 4], (SEAT, YELLOW)[k % 2], at, 0.3 - 0.2 * (k % 2))
            else:
                chariot(p, at)


@piece("Carousel")
def carousel():
    """A carousel 11 m across under a striped pointed roof with a ring of bulbs: eight horses outside, four inside, two chariots. All but the step turns."""
    p = lib.Prop("GR_CarouselFar_01")
    merry_go_round(p, True)
    return p


def folded_leaves(p, at, s):
    """Two leaves of glass folded back, square to the wall."""
    half, low, high = 11.0, 0.1, 7.6
    for k in range(2):
        u = s * (half - 0.15 - 21.7 / 4 - 0.12 - 0.16 * k)
        box(p, CLEAR, *at((u - 0.02, u + 0.02), (half - 2.68, half - 0.1)), (low, high))
        for edge in (half - 2.7, half - 0.1):
            box(p, DARK, *at((u - 0.04, u + 0.04), (edge - 0.03, edge + 0.05)), (low - 0.02, high + 0.02))


def glass_wall(p, at, doors):
    """One side of the glass hall, 22 m long, in eight panes between thin posts; with `doors` the middle four are folded back, two and two."""
    half, low, high = 11.0, 0.1, 7.6
    for k in range(9):
        u, wide = -half + 0.15 + 21.7 * k / 8, 0.15 if k in (0, 8) else 0.06
        if not (doors and k in (3, 4, 5)):
            box(p, DARK, *at((u - wide, u + wide), (half - 0.3, half)), (low - 0.02, high + 0.02))
    for k in range(8):
        a, b = -half + 0.15 + 21.7 * k / 8, -half + 0.15 + 21.7 * (k + 1) / 8
        if not (doors and 2 <= k <= 5):
            box(p, CLEAR, *at((a + 0.06, b - 0.06), (half - 0.17, half - 0.13)), (low, high))
    if doors:
        for s in SIDES:
            folded_leaves(p, at, s)


def glass_roof(p, half):
    """A white frame with two beams each way, glass between them, and lamps below that burn all night."""
    inner, out = 9.5, half + 0.4
    lib.frame(p, WHITE, [(-out, -out), (out, -out), (out, out), (-out, out)], [(-inner, -inner), (inner, -inner), (inner, inner), (-inner, inner)], 7.6, 8.1)
    for s in SIDES:
        box(p, WHITE, pair(s, 2.95, 3.25), (-inner - 0.02, inner + 0.02), (7.65, 8.05))
        box(p, WHITE, (-inner - 0.02, inner + 0.02), pair(s, 2.95, 3.25), (7.67, 8.03))
        box(p, BULB, pair(s, 3.0, 3.2), (-9.3, 9.3), (7.56, 7.68))
        box(p, BULB, pair(s, 9.9, 10.1), (-9.6, 9.6), (7.5, 7.62))
    spans = ((-inner - 0.02, -3.2), (-3.0, 3.0), (3.2, inner + 0.02))
    for x0, x1 in spans:
        for y0, y1 in spans:
            box(p, CLEAR, (x0, x1), (y0, y1), (7.82, 7.87))


@piece("CarouselHall")
def carousel_hall():
    """A hall of clear glass 22 m square by the water with an old carousel in it: thin dark posts, a roof of glass in a white frame with rows of lights under it, and two sides whose middle folds open. The carousel turns."""
    p = lib.Prop("GR_CarouselHallFar_01")
    half = 11.0
    box(p, GREY, (-half - 0.6, half + 0.6), (-half - 0.6, half + 0.6), (0.0, 0.1))
    for doors, turned in ((True, False), (False, True)):
        for s in SIDES:
            def at(along, deep, s=s, turned=turned):
                away = pair(s, *deep)
                return (away, along) if turned else (along, away)
            glass_wall(p, at, doors)
    glass_roof(p, half)
    for x in (-8.3, 8.3):
        bench(p, (x, 5.0), along=False, way=1 if x > 0 else -1, foot=0.1)
        bench(p, (x, -5.0), along=False, way=1 if x > 0 else -1, foot=0.1)
    merry_go_round(p, False)
    return p


# ===== A bandstand, a fountain, a pond ============================================================================

def eight(r, z):
    """An eight-sided ring with a flat side to the front; r is to the corners."""
    return inlay.ring(8, r, z, turn=22.5)


@piece("Bandstand")
def bandstand():
    """A bandstand with eight sides: a stone base with steps to the front, eight slim white columns with a railing between them, and a green roof with a lantern on top."""
    p = lib.Prop("GR_BandstandFar_01")
    deck, r = 0.9, 4.06
    inlay.shell(p, [eight(r + d, z) for d, z in ((0.1, 0.0), (0.1, 0.12), (0.0, 0.14), (0.0, deck))], lambda band, k: STONE, (STONE, WOOD))
    front = r * cos(pi / 8)
    for k in range(5):
        y = -front - 0.3 * (k + 1)
        box(p, GREY, (-1.2, 1.2), (y, y + 0.34), (0.0, deck - 0.15 * (k + 1)))
    spots = eight(r - 0.25, deck)
    for x, y, z in spots:
        lib.lathe(p, WHITE, [(z - 0.02, 0.15), (z + 0.5, 0.15), (z + 0.55, 0.07), (z + 3.0, 0.06), (z + 3.24, 0.2)], centre=(x, y), n=5)
    for (x0, y0, _), (x1, y1, _) in zip(spots, spots[1:] + spots[:1]):
        if max(y0, y1) < -3.0:                                                # the way in, above the steps
            continue
        for z in (0.15, 0.95):
            lib.rod(p, WHITE, (x0, y0, deck + z), (x1, y1, deck + z), 0.035, n=3)
        for k in range(1, 6):
            x, y = x0 + (x1 - x0) * k / 6, y0 + (y1 - y0) * k / 6
            lib.rod(p, WHITE, (x, y, deck + 0.14), (x, y, deck + 0.96), 0.02, n=3)
    roof = [eight(q, z) for q, z in ((4.45, 4.1), (4.5, 4.3), (2.9, 5.0), (1.15, 5.9), (0.95, 5.92), (0.95, 6.5), (1.15, 6.52), (0.1, 7.2))]
    inlay.shell(p, roof, lambda band, k: {0: WHITE, 4: WHITE}.get(band, "roof_green"), (CREAM, "roof_green"))
    lib.rod(p, GOLD, (0.0, 0.0, 7.1), (0.0, 0.0, 7.8), 0.05, n=4)
    lib.lathe(p, BULB, [(3.86, 0.05), (3.96, 0.2), (4.11, 0.2)], n=6)
    return p


@piece("ParkFountain")
def park_fountain():
    """A round fountain 8 m across: a low stone wall to sit on, two bowls on a stem, water that runs over from bowl to bowl, and eight jets from the edge."""
    p = lib.Prop("GR_ParkFountainFar_01")
    n = 16
    lib.lathe(p, STONE, [(0.0, 4.0), (0.5, 4.0), (0.5, 3.55), (0.0, 3.55)], n=n, wrap=True)
    lib.lathe(p, WATER, [(0.0, 3.6), (0.36, 3.6)], n=n)
    lib.lathe(p, STONE, [(0.3, 0.7), (0.6, 0.6), (0.75, 0.28), (1.45, 0.24), (1.7, 1.45), (1.84, 1.5), (1.8, 1.3), (1.79, 0.2), (2.6, 0.16), (2.78, 0.75), (2.88, 0.78), (2.84, 0.62), (2.83, 0.1)], n=8)
    lib.lathe(p, WATER, [(1.7, 1.3), (1.82, 1.32)], n=8)
    lib.lathe(p, WATER, [(2.75, 0.6), (2.86, 0.64)], n=8)
    lib.lathe(p, WHITE, [(2.82, 0.14), (3.5, 0.1), (3.9, 0.2), (4.05, 0.05)], n=5)
    for k in range(8):
        a = 2 * pi * (k + 0.5) / 8

        def spot(r, z, a=a):
            return (r * cos(a), r * sin(a), z)
        lib.sweep(p, WHITE, [spot(3.45, 0.32), spot(3.2, 1.0), spot(2.85, 1.35), spot(2.45, 1.3), spot(2.1, 0.95), spot(1.85, 0.33)], [0.03, 0.035, 0.045, 0.05, 0.06, 0.07], n=3)
        for r, top, low in ((1.38, 1.8, 0.33), (0.68, 2.85, 1.79)):
            lib.sweep(p, WHITE, [spot(r, top), spot(r + 0.17, top - 0.05), spot(r + 0.24, low)], [0.05, 0.06, 0.04], n=3)
    return p


def toy_boat(p, colour, at, turn):
    """A model sailing boat, 1.1 m long."""
    x, y, low = at

    def spot(u, v, z):
        return (x + u * cos(turn) - v * sin(turn), y + u * sin(turn) + v * cos(turn), low + z)
    lib.skin(p, colour, [[spot(u * f, v * f, z) for u, v in ((-0.5, -0.12), (0.1, -0.16), (0.6, 0.0), (0.1, 0.16), (-0.5, 0.12))] for f, z in ((0.8, -0.03), (1.0, 0.14))])
    lib.rod(p, WOOD, spot(0.08, 0, 0.12), spot(0.08, 0, 1.5), 0.02, n=3)
    lib.skin(p, WHITE, [[spot(0.07, d, 0.25), spot(0.07, d, 1.42), spot(-0.5, d, 0.3)] for d in (-0.012, 0.012)])
    lib.skin(p, WHITE, [[spot(0.09, d, 1.2), spot(0.09, d, 0.3), spot(0.52, d, 0.25)] for d in (-0.012, 0.012)])


@piece("BoatPond")
def boat_pond():
    """A formal pond 20 m long with a wide stone edge, three model sailing boats on it and four benches round it."""
    p = lib.Prop("GR_BoatPondFar_01")
    n, wide, deep = 24, 10.0, 6.0
    lib.frame(p, STONE, lib.oval(n, wide, deep), lib.oval(n, wide - 0.6, deep - 0.6), 0.0, 0.42)
    lib.prism(p, WATER, lib.oval(n, wide - 0.55, deep - 0.55), 0.0, 0.26)
    for colour, x, y, turn in ((RED, -4.2, 1.2, 0.5), (BLUE, 0.6, -1.8, 0.7), (IRON, 4.6, 1.5, 0.35)):
        toy_boat(p, colour, (x, y, 0.26), turn)
    for s in SIDES:
        bench(p, (s * 3.0, 7.0))
        bench(p, (s * 11.2, 0.0), along=False, way=s)
    return p


# ===== Boats, a gate ==============================================================================================

def plan(rows, share, z):
    """A boat's outline at height z, bow first along its left side and back along its right. rows = (y, half-width); share scales the width."""
    return [(x * share, y, z) for y, x in rows] + [(-x * share, y, z) for y, x in reversed(rows)]


def lid(p, colour, ring, way):
    """Closes such an outline with flat strips, seen from above (way 1) or below (-1)."""
    n = len(ring)
    for k in range(n // 2 - 1):
        inlay.face(p, colour, [ring[k], ring[k + 1], ring[n - 2 - k], ring[n - 1 - k]][::way])


@piece("Rowboat")
def rowboat():
    """A wooden rowing boat for hire, 4.3 m long: three seats across, a pin on each side for the oars, and the two oars laid in along the middle."""
    p = lib.Prop("GV_RowboatFar_01")
    rim = 0.46
    rows = [(-2.15, 0.06), (-1.5, 0.46), (-0.5, 0.68), (0.8, 0.66), (2.1, 0.44)]
    inner = [(-2.03, 0.05), *rows[1:-1], (2.03, 0.45)]
    rings = [plan(rows, 0.74, 0.0), plan(rows, 0.82, 0.08), plan(rows, 1.0, rim), plan(inner, 0.9, rim), plan(inner, 0.72, 0.12)]
    inlay.shell(p, rings, lambda band, k: POST if band == 0 else BLUE)
    lid(p, POST, rings[0], -1)
    lid(p, WOOD, rings[-1], 1)
    for y, half in ((-1.15, 0.45), (0.05, 0.57), (1.45, 0.42)):
        box(p, "straw", (-half, half), (y - 0.13, y + 0.13), (0.28, 0.34))
    for s in SIDES:
        lib.rod(p, CREAM, (s * 0.16, 1.55, 0.37), (s * 0.16, -0.5, 0.37), 0.03, n=4)
        box(p, WHITE, pair(s, 0.09, 0.23), (-1.1, -0.45), (0.33, 0.37))
        lib.rod(p, DARK, (s * 0.63, 0.4, 0.44), (s * 0.63, 0.4, 0.56), 0.03, n=4)     # what the oar turns in
    return p


@piece("BoatLanding")
def boat_landing():
    """A wooden landing for rowing boats: a jetty from the bank at the back to a wide head, a railing on both sides of it, posts to tie up to, and a life ring."""
    p = lib.Prop("GR_BoatLandingFar_01")
    top, wide = 0.55, 1.1
    box(p, WOOD, (-wide, wide), (-2.6, 5.0), (top - 0.12, top))
    box(p, WOOD, (-5.0, 5.0), (-5.0, -2.6), (top - 0.12, top))
    for y in (-0.6, 2.0, 4.6):
        for s in SIDES:
            lib.rod(p, POST, (s * (wide - 0.15), y, 0.0), (s * (wide - 0.15), y, top - 0.1), 0.1, n=5)
    for x in (-4.7, -1.6, 1.6, 4.7):
        for y, high in ((-4.9, 1.0), (-2.75, top - 0.1)):
            lib.rod(p, POST, (x, y, 0.0), (x, y, high), 0.11, n=5)
    for s in SIDES:
        fence(p, WOOD, [(s * (wide - 0.06), 4.9), (s * (wide - 0.06), -2.6)], 1.0, 1.9, rails=(0.5, 1.0), wires=False, foot=top - 0.02)
        box(p, GREY, pair(s, 1.9, 2.2), (-5.1, -4.96), (0.0, top + 0.02))      # a buffer where a boat lies alongside
    lib.rod(p, WHITE, (4.6, -2.9, top - 0.02), (4.6, -2.9, top + 1.5), 0.05, n=4)
    lib.lathe(p, RED, [(-3.02, 0.36), (-2.92, 0.36), (-2.92, 0.2), (-3.02, 0.2)], centre=(4.6, top + 1.2), axis="y", n=8, wrap=True)
    bench(p, (-3.2, -3.1), foot=top - 0.01)
    return p


@piece("ParkGate")
def park_gate():
    """The way into a park: two stone piers with a ball on top, both iron leaves of the gate open to the inside, and a low wall with a railing on each side."""
    p = lib.Prop("GR_ParkGateFar_01")
    for s in SIDES:
        box(p, STONE, pair(s, 2.1, 2.9), (-0.4, 0.4), (0.0, 3.0))
        box(p, STONE, pair(s, 2.0, 3.0), (-0.5, 0.5), (0.0, 0.3))
        box(p, STONE, pair(s, 1.98, 3.02), (-0.52, 0.52), (2.9, 3.15))
        lib.lathe(p, STONE, [(3.13, 0.15), (3.3, 0.32), (3.55, 0.36), (3.8, 0.2), (3.86, 0.05)], centre=(s * 2.5, 0.0), n=7)
        box(p, STONE, pair(s, 2.85, 6.0), (-0.2, 0.2), (0.0, 0.7))
        box(p, STONE, pair(s, 5.7, 6.2), (-0.28, 0.28), (0.0, 2.1))
        for z in (0.85, 1.75):
            lib.rod(p, IRON, (s * 2.88, 0.0, z), (s * 5.72, 0.0, z), 0.03, n=3)
        for k in range(9):
            x = s * (3.15 + 0.3 * k)
            lib.rod(p, IRON, (x, 0.0, 0.68), (x, 0.0, 1.95), 0.022, n=3)
        x = s * 2.04                                                          # an open leaf, along the way in
        for y in (0.57, 2.58):
            lib.rod(p, IRON, (x, y, 0.08), (x, y, 2.7 if y < 1 else 2.2), 0.045, n=4)
        for low, high in ((0.15, 0.15), (1.15, 1.15), (2.55, 2.1)):
            lib.rod(p, IRON, (x, 0.57, low), (x, 2.58, high), 0.035, n=3)
        for k in range(1, 6):
            y = 0.57 + 2.01 * k / 6
            lib.rod(p, IRON, (x, y, 0.14), (x, y, 2.75 - 0.45 * k / 6), 0.022, n=3)
        box(p, IRON, pair(s, 2.0, 2.15), (0.36, 0.6), (0.5, 0.6))              # its hinges
        box(p, IRON, pair(s, 2.0, 2.15), (0.36, 0.6), (2.2, 2.3))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
