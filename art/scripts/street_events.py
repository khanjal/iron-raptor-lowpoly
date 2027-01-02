"""Things for days when something happens outside: a parade, a film crew at work, a street festival, a race, fireworks on the river; far pieces.

Run:  blender --python art/scripts/street_events.py
Sizes and parts are in docs/assets/briefs/street-events.md. Front -Y, origin in the middle on the ground (the barge: on the water), one mesh each,
nothing moves. There is no writing anywhere, and nobody on or beside them.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boat_kit as boat
import fresh_inlay as inlay
import fresh_lib as lib
from city_far import BOTTOM, LAMP, REAR, cabin, hull, lamps, section, wheels
from facade_kit import BLACK, DARK, GREY, RED, STEEL, WHITE, WOOD

PIECES, piece = lib.registry()
YELLOW, BLUE, LEAF, PINK, ORANGE, CASE = "paint_yellow", "truck_blue", "plant_green", "pink", "food_orange", "office_dark"
BULB, TEAL, BAG, CANVAS = "glow_warm", "trailer_teal", "fabric_mustard", "label_white"
PETALS = (RED, YELLOW, WHITE, "grape_purple", ORANGE)
SIDES = (-1, 1)


def box(p, colour, across, along, up):
    """A block from three pairs: left and right, front and back, bottom and top."""
    lib.block(p, colour, *zip(across, along, up))


def flower(p, colour, at, size=0.34):
    """One big flower head: a low cone of five sides."""
    x, y, z = at
    lib.lathe(p, colour, [(z - 0.06, size), (z + size * 0.55, size * 0.35)], centre=(x, y), n=5)


def tripod(p, at, reach, high):
    """Three legs that meet in a mast at `high`, with a sandbag over the foot of each."""
    x, y = at
    for k in range(3):
        a = pi * (0.5 + 2 * k / 3)
        foot = (x + reach * cos(a), y + reach * sin(a))
        lib.rod(p, STEEL, (*foot, 0.02), (x, y, high), 0.03, n=3)
        box(p, BAG, (foot[0] - 0.16, foot[0] + 0.16), (foot[1] - 0.12, foot[1] + 0.12), (0.0, 0.14))


# ===== A parade ===================================================================================================

def garlands(p):
    """Cloth hung in bows along both sides of the float's skirt."""
    for s in SIDES:
        for k in range(6):
            y = -4.5 + 1.5 * k
            x = sorted((s * 1.48, s * 1.56))
            lib.skin(p, WHITE if k % 2 else YELLOW, [[(a, y, 0.98), (a, y + 1.5, 0.98), (a, y + 1.1, 0.6), (a, y + 0.4, 0.6)] for a in x])


def rising_sun(p):
    """Rays of a fan in two colors, a half disc before them and a hedge at their foot."""
    at, n = (0.0, 2.55), 9
    for k in range(n):
        a, b = pi * k / n, pi * (k + 1) / n
        reach = 1.75 if k % 2 else 1.5
        fan = [at, *((at[0] + reach * cos(q), at[1] + reach * sin(q)) for q in (a, b))]
        lib.skin(p, YELLOW if k % 2 else ORANGE, [[(x, y, z) for x, z in fan] for y in (3.1, 3.3)])
    disc = [(0.8 * cos(pi * k / 6), 2.55 + 0.8 * sin(pi * k / 6)) for k in range(7)]
    lib.skin(p, RED, [[(x, y, z) for x, z in disc] for y in (2.95, 3.15)])
    box(p, LEAF, (-1.58, 1.58), (3.05, 3.35), (1.18, 2.56))


@piece("ParadeFloat")
def parade_float():
    """A parade float covered in flowers: a skirt down to the road that hides the truck under it, three steps of flowers, and a rising sun of colored rays at the back."""
    p = lib.Prop("GV_ParadeFloatFar_01")
    for y in (-2.9, 2.9):                                                     # all that shows of the wheels
        lib.rod(p, DARK, (-1.1, y, 0.4), (1.1, y, 0.4), 0.4, n=6)
    box(p, PINK, (-1.5, 1.5), (-4.6, 4.6), (0.14, 1.1))
    box(p, LEAF, (-1.58, 1.58), (-4.68, 4.68), (0.96, 1.2))
    box(p, DARK, (-0.5, 0.5), (-2.62, -2.5), (1.3, 1.54))                     # the slot in the first step the driver looks out of
    garlands(p)
    for half, y0, top, colour in ((1.25, -2.6, 1.6, TEAL), (1.0, -1.1, 2.0, PINK), (0.75, 0.4, 2.4, TEAL)):
        box(p, colour, (-half, half), (y0, 3.1 - 0.2 * half), (1.18, top))
        for k in range(4):
            flower(p, PETALS[(k + int(top * 5)) % 5], ((k - 1.5) * half * 0.45, y0 + 0.5 + 0.25 * (k % 2), top + 0.05), half * 0.3)
    for s in SIDES:
        for x, y, colour in ((1.1, -4.1, ORANGE), (0.4, -3.6, WHITE), (1.1, -3.1, RED)):
            flower(p, colour, (s * x, y, 1.25))
    rising_sun(p)
    return p


def whale_ring(y, half, mid, n=10):
    """A cross-section of the whale, a little flatter than round, in the order `hull` wants."""
    return [(half * cos(-2 * pi * (k + 0.5) / n), y, mid + 0.9 * half * sin(-2 * pi * (k + 0.5) / n)) for k in range(n)]


def line_cart(p, y):
    """The small work cart a balloon is tied to."""
    for d in (-0.85, 0.85):
        lib.rod(p, DARK, (-0.72, y + d, 0.3), (0.72, y + d, 0.3), 0.3, n=6)
    box(p, YELLOW, (-0.6, 0.6), (y - 1.35, y + 1.35), (0.4, 0.85))
    box(p, DARK, (-0.55, 0.55), (y - 0.3, y), (0.84, 1.35))
    lib.rod(p, STEEL, (0.0, y + 0.8, 0.84), (0.0, y + 0.8, 1.2), 0.08, n=4)


@piece("ParadeWhale")
def parade_whale():
    """A giant helium balloon of a whale, 15 m long, over the street: two lines to two carts that carry it along, and eight more for people to hold."""
    p = lib.Prop("GR_ParadeWhaleFar_01")
    body = ((-7.2, 0.7, 9.6), (-6.5, 2.0, 9.6), (-4.4, 3.2, 9.6), (-1.2, 3.5, 9.7), (2.2, 2.7, 10.0), (4.8, 1.5, 10.6), (6.6, 0.6, 11.3))
    hull(p, [whale_ring(*row) for row in body], lambda band, k: CANVAS if k < 4 else BLUE, (BLUE, BLUE))
    for s in SIDES:
        lib.skin(p, BLUE, [[(0.0, 6.0, 11.1), (0.0, 7.0, 11.4), (0.0, 6.9, 11.8), (0.0, 6.0, 11.5)],
                           [(s * 1.5, 6.8, 11.9), (s * 1.5, 8.0, 12.1), (s * 1.5, 8.0, 12.4), (s * 1.5, 6.8, 12.2)],
                           [(s * 2.5, 7.8, 12.3), (s * 2.5, 8.3, 12.4), (s * 2.5, 8.3, 12.5), (s * 2.5, 7.8, 12.4)]])
        lib.skin(p, BLUE, [[(s * 2.6, -3.0, 8.3), (s * 2.6, -1.2, 8.3), (s * 2.6, -1.2, 8.8), (s * 2.6, -3.0, 8.8)],
                           [(s * 4.9, -1.2, 7.2), (s * 4.9, -0.2, 7.2), (s * 4.9, -0.2, 7.45), (s * 4.9, -1.2, 7.45)]])
        for colour, r, near, out in ((WHITE, 0.36, -0.3, 0.06), (BLACK, 0.19, 0.0, 0.1)):      # eyes that lie on the slant of the head
            lib.rod(p, colour, *((s * (2.61 + 0.88 * d), -5.2 - 0.48 * d, 9.7) for d in (near, out)), r, n=7)
        for y, half, z in ((-4.4, 2.3, 8.2), (-1.2, 2.5, 8.2), (2.2, 1.9, 8.9), (4.8, 1.0, 10.1)):
            lib.rod(p, GREY, (s * half, y, z), (s * (half + 2.4), y, 1.15), 0.025, n=3)
            box(p, RED, sorted((s * (half + 2.3), s * (half + 2.55))), (y - 0.05, y + 0.05), (1.05, 1.15))      # the bone a handler holds
    for y, z in ((-3.9, 6.75), (3.5, 9.0)):
        line_cart(p, y)
        lib.rod(p, GREY, (0.0, y + 0.8, 1.1), (0.0, y + 0.3, z), 0.03, n=3)
    return p


# ===== A film crew ================================================================================================

@piece("FilmTruck")
def film_truck():
    """A film crew's white box truck, parked: the back open on shelves of cases, and the tail lift down on the road with a cart on it."""
    p = lib.Prop("GV_FilmTruckFar_01")
    hull(p, [section(*s) for s in ((-3.62, 0.48, 1.34, 1.00), (-3.45, 0.40, 1.42, 1.04), (-1.80, 0.40, 1.42, 1.04))],
         lambda band, side: DARK if side == BOTTOM else WHITE, (WHITE, WHITE))
    cabin(p, WHITE, ((-3.44, 1.46, 1.01, 1.00, "glass"), (-2.96, 2.30, 1.01, 0.90, "window"), (-2.20, 2.38, 1.01, 0.90, "post"), (-1.80, 2.38, 1.01, 0.90, "post")), 1.42)
    box(p, DARK, (-0.55, 0.55), (-1.9, 3.7), (0.59, 0.92))
    for s in SIDES:
        box(p, WHITE, sorted((s * 1.14, s * 1.22)), (-1.64, 3.76), (0.9, 3.38))
        box(p, CASE, sorted((s * 0.6, s * 1.15)), (-1.5, 2.6), (1.0, 2.7))     # cases stacked down both walls, the last ones each by itself
        for k, colour in enumerate((BLUE, STEEL, YELLOW) if s < 0 else (STEEL, BLACK, BLUE)):
            box(p, colour, sorted((s * 0.63, s * 1.15)), (2.59, 3.4 - 0.12 * k), (1.0 + 0.52 * k, 1.47 + 0.52 * k))
        box(p, YELLOW, sorted((s * 1.0, s * 1.24)), (0.2, 1.4), (0.5, 0.92))   # lockers under the floor
    box(p, WHITE, (-1.15, 1.15), (-1.64, -1.56), (0.9, 3.38))
    box(p, WHITE, (-1.15, 1.15), (-1.6, 3.76), (3.3, 3.38))
    box(p, STEEL, (-1.15, 1.15), (-1.6, 3.74), (0.9, 1.01))
    box(p, GREY, (-1.1, 1.1), (3.78, 5.3), (0.0, 0.07))                       # the tail lift, down
    for s in SIDES:
        lib.rod(p, DARK, (s * 0.5, 3.5, 0.75), (s * 0.5, 3.9, 0.06), 0.05, n=4)
    box(p, CASE, (-0.5, 0.5), (4.3, 5.0), (0.18, 1.0))
    for y in (4.45, 4.85):
        lib.rod(p, BLACK, (-0.46, y, 0.14), (0.46, y, 0.14), 0.075, n=5)
    lib.lathe(p, BLACK, [(0.99, 0.3), (1.12, 0.3)], centre=(0.0, 4.65), n=8)   # a coil of cable
    lib.lathe(p, CASE, [(1.1, 0.14), (1.13, 0.14)], centre=(0.0, 4.65), n=6)
    box(p, GREY, (-1.03, 1.03), (-3.76, -3.6), (0.47, 0.73))
    box(p, BLACK, (-0.55, 0.55), (-3.65, -3.6), (0.87, 1.21))
    lamps(p, LAMP, -3.63, 1.04, 0.80, (0.32, 0.22))
    for s in SIDES:
        box(p, REAR, sorted((s * 1.13, s * 1.21)), (3.75, 3.79), (1.1, 1.4))
    wheels(p, (-2.62, 2.30), 0.45, 1.10, 0.34)
    return p


@piece("FilmLight")
def film_light():
    """A big film lamp on a stand 4.5 m high, its round face to the front and tipped down, with four flaps and a sandbag on each leg."""
    p = lib.Prop("GR_FilmLightFar_01")
    tripod(p, (0.0, -0.18), 0.85, 1.5)
    for low, high, r in ((1.2, 2.6, 0.045), (2.5, 4.05, 0.03)):
        lib.rod(p, GREY, (0.0, -0.18, low), (0.0, -0.18, high), r, n=5)
    for s in SIDES:
        lib.rod(p, STEEL, (0.0, -0.18, 4.03), (s * 0.5, -0.18, 4.2), 0.025, n=3)
        lib.rod(p, STEEL, (s * 0.5, -0.18, 4.18), (s * 0.5, -0.18, 4.6), 0.025, n=3)
        lib.rod(p, STEEL, (s * 0.4, -0.18, 4.5), (s * 0.54, -0.18, 4.5), 0.05, n=4)     # the knob it turns on
    tip = 0.35                                                                # radians it looks down

    def at(x, out, up):
        """A point of the lamp: `out` along the way it looks, `up` across that."""
        return (x, -0.18 - out * cos(tip) - up * sin(tip), 4.5 - out * sin(tip) + up * cos(tip))

    def ring(out, r):
        return [at(r * cos(2 * pi * k / 8), out, r * sin(2 * pi * k / 8)) for k in range(8)]
    lib.skin(p, DARK, [ring(-0.45, 0.28), ring(-0.1, 0.46), ring(0.3, 0.46)])
    lib.skin(p, BULB, [ring(0.28, 0.4), ring(0.33, 0.4)])
    for s in SIDES:                                                           # the flaps that shape the beam
        lib.skin(p, BLACK, [[at(-0.36, 0.28, s * (0.42 + d)), at(0.36, 0.28, s * (0.42 + d)), at(0.44, 0.8, s * (0.72 + d)), at(-0.44, 0.8, s * (0.72 + d))] for d in (0.0, 0.03)])
        lib.skin(p, BLACK, [[at(s * (0.42 + d), 0.28, -0.36), at(s * (0.42 + d), 0.28, 0.36), at(s * (0.72 + d), 0.8, 0.44), at(s * (0.72 + d), 0.8, -0.44)] for d in (0.0, 0.03)])
    return p


@piece("FilmScreen")
def film_screen():
    """A white cloth 3.7 m square in a metal frame that softens the sun for the camera, held up and tipped between two stands."""
    p = lib.Prop("GR_FilmScreenFar_01")
    half, tip = 1.83, 0.5

    def at(x, v):
        return (x, -v * sin(tip), 3.1 + v * cos(tip))
    corners = [at(-half, -half), at(half, -half), at(half, half), at(-half, half)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        lib.rod(p, GREY, a, b, 0.045, n=4)
    lib.skin(p, WHITE, [[(x, y + d, z) for x, y, z in corners] for d in (-0.012, 0.012)])
    for s in SIDES:
        tripod(p, (s * 2.15, 0.0), 0.7, 1.2)
        lib.rod(p, GREY, (s * 2.15, 0.0, 1.0), (s * 2.15, 0.0, 3.2), 0.035, n=4)
        lib.rod(p, STEEL, (s * 1.8, 0.0, 3.1), (s * 2.2, 0.0, 3.1), 0.05, n=4)
    return p


@piece("CameraCrane")
def camera_crane():
    """A camera on the end of a long arm, balanced by weights, on a cart that rolls along four meters of track."""
    p = lib.Prop("GR_CameraCraneFar_01")
    for y in (-0.45, 0.45):
        lib.rod(p, GREY, (-2.2, y, 0.09), (2.2, y, 0.09), 0.03, n=4)
    for k in range(5):
        x = -2.0 + k
        box(p, WOOD, (x - 0.07, x + 0.07), (-0.6, 0.6), (0.0, 0.07))
    for s in SIDES:
        for y in (-0.45, 0.45):
            lib.rod(p, BLACK, (s * 0.5, y - 0.05, 0.2), (s * 0.5, y + 0.05, 0.2), 0.1, n=6)
    box(p, DARK, (-0.75, 0.75), (-0.56, 0.56), (0.26, 0.36))
    lib.rod(p, STEEL, (0.0, 0.0, 0.34), (0.0, 0.0, 1.5), 0.07, n=5)
    box(p, DARK, (-0.1, 0.1), (-0.12, 0.12), (1.42, 1.66))

    def arm(y):
        return 1.55 - y * 0.42
    for z in (-0.06, 0.1):                                                    # two bars, so that the camera stays level
        lib.rod(p, GREY, (0.0, -3.1, arm(-3.1) + z), (0.0, 1.5, arm(1.5) + z), 0.05, n=4)
    box(p, BLACK, (-0.16, 0.16), (1.35, 1.7), (arm(1.5) - 0.25, arm(1.5) + 0.2))
    box(p, CASE, (-0.05, 0.05), (-3.2, -3.0), (2.35, 3.05))
    box(p, BLACK, (-0.13, 0.13), (-3.45, -2.85), (2.1, 2.4))
    lib.lathe(p, STEEL, [(-3.7, 0.1), (-3.44, 0.08)], centre=(0.0, 2.25), axis="y", n=6)
    box(p, BLACK, (-0.2, 0.2), (0.95, 1.0), (arm(1.0) + 0.1, arm(1.0) + 0.42))    # the operator's screen, which looks back
    return p


def folding_chair(p, x, y, colour):
    """A tall canvas chair whose sitter looks to the front."""
    for s in SIDES:
        box(p, WOOD, sorted((x + s * 0.24, x + s * 0.28)), (y - 0.2, y - 0.15), (0.0, 0.75))
        box(p, WOOD, sorted((x + s * 0.24, x + s * 0.28)), (y + 0.18, y + 0.23), (0.0, 1.08))
    box(p, colour, (x - 0.25, x + 0.25), (y - 0.17, y + 0.19), (0.48, 0.52))
    box(p, colour, (x - 0.25, x + 0.25), (y + 0.19, y + 0.22), (0.82, 1.06))


@piece("CrewTent")
def crew_tent():
    """A pop-up tent 3 m square where the crew watches what the camera sees: a table with two screens, and three canvas chairs behind it."""
    p = lib.Prop("GR_CrewTentFar_01")
    half = 1.5
    for x in SIDES:
        for y in SIDES:
            lib.rod(p, GREY, (x * (half - 0.05), y * (half - 0.05), 0.0), (x * (half - 0.05), y * (half - 0.05), 2.15), 0.03, n=4)
    eave = [(half * a, half * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    inlay.shell(p, [[(x, y, 2.0) for x, y in eave], [(x, y, 2.25) for x, y in eave], [(x * 0.02, y * 0.02, 3.2) for x, y in eave]], lambda band, k: BLUE, (BLUE, BLUE))
    box(p, DARK, (-0.9, 0.9), (-0.95, -0.35), (0.72, 0.77))
    for s in SIDES:
        box(p, STEEL, sorted((s * 0.8, s * 0.84)), (-0.9, -0.4), (0.0, 0.73))
        box(p, BLACK, sorted((s * 0.08, s * 0.72)), (-0.75, -0.69), (0.84, 1.22))
        box(p, "glow_cyan", sorted((s * 0.11, s * 0.69)), (-0.7, -0.675), (0.87, 1.19))
        box(p, BLACK, sorted((s * 0.3, s * 0.5)), (-0.8, -0.62), (0.76, 0.86))
    for k in (-1, 0, 1):
        folding_chair(p, 0.8 * k, 0.55, BLACK)
    return p


# ===== A festival, a race =========================================================================================

@piece("StreetStage")
def street_stage():
    """A small stage for a street festival: a deck at chest height under a roof on four masts, loudspeakers hung at both sides, colored lamps, a drum kit and steps at the back."""
    p = lib.Prop("GR_StreetStageFar_01")
    half, deep, deck, roof = 3.65, 3.05, 1.1, 4.9
    box(p, DARK, (-half, half), (-deep, deep), (0.0, deck))
    box(p, CASE, (-half - 0.03, half + 0.03), (-deep - 0.03, deep + 0.03), (deck - 0.1, deck + 0.02))
    for s in SIDES:
        for y in (-deep + 0.2, deep - 0.2):
            box(p, GREY, sorted((s * (half - 0.05), s * (half - 0.33))), (y - 0.14, y + 0.14), (deck, roof + 0.02))
        x = sorted((s * (half + 0.12), s * (half + 0.72)))                     # loudspeakers, one under the other
        for k in range(4):
            box(p, BLACK, x, (-deep - 0.1 + 0.05 * k, -deep + 0.5), (4.28 - 0.42 * k, 4.67 - 0.42 * k))
        box(p, STEEL, (x[0] + 0.25, x[1] - 0.25), (-deep + 0.3, -deep + 0.4), (3.0, roof + 0.02))
        box(p, BLACK, sorted((s * 0.9, s * 1.5)), (-deep + 0.15, -deep + 0.55), (deck, deck + 0.3))      # a monitor for the players
        box(p, BLACK, sorted((s * 1.9, s * 2.7)), (1.3, 1.8), (deck, deck + 1.05))                        # an amplifier
    lib.skin(p, WHITE, [[(x, -deep - 0.25, roof), (x, deep + 0.2, roof), (x, deep + 0.2, roof + 0.3), (x, 0.0, roof + 0.95), (x, -deep - 0.25, roof + 0.6)] for x in (-half - 0.85, half + 0.85)])
    box(p, BLACK, (-2.25, 2.25), (deep - 0.12, deep - 0.06), (deck, roof + 0.01))             # the back cloth
    for k in range(6):
        x = -2.5 + k
        box(p, DARK, (x - 0.13, x + 0.13), (-2.5, -2.2), (roof - 0.4, roof + 0.01))
        box(p, ("glow_red", "glow_amber", "glow_cyan")[k % 3], (x - 0.1, x + 0.1), (-2.48, -2.22), (roof - 0.43, roof - 0.38))
    box(p, CASE, (-1.1, 1.1), (1.0, 2.7), (deck, deck + 0.3))
    lib.lathe(p, RED, [(1.35, 0.3), (1.8, 0.3)], centre=(0.0, deck + 0.6), axis="y", n=8)                 # drums
    for s in SIDES:
        lib.lathe(p, RED, [(deck + 0.28, 0.2), (deck + 0.9, 0.2)], centre=(s * 0.55, 1.7), n=6)
        lib.rod(p, GREY, (s * 0.85, 1.5, deck + 0.28), (s * 0.85, 1.5, deck + 1.35), 0.02, n=3)
        lib.lathe(p, "gold", [(deck + 1.33, 0.26), (deck + 1.38, 0.05)], centre=(s * 0.85, 1.5), n=6)
    lib.rod(p, BLACK, (0.0, -2.1, deck + 0.01), (0.0, -2.1, deck + 1.5), 0.025, n=3)
    lib.rod(p, DARK, (0.0, -2.2, deck + 1.46), (0.0, -2.0, deck + 1.56), 0.05, n=4)
    lib.lathe(p, BLACK, [(deck, 0.16), (deck + 0.04, 0.16)], centre=(0.0, -2.1), n=6)
    for k in range(5):                                                                                    # steps at the back, on the left of the players
        box(p, STEEL, (2.35, 3.25), (deep + 0.02 + 0.28 * k, deep + 0.3 + 0.28 * k), (0.0, deck - 0.18 * (k + 1)))
    return p


@piece("FestivalLights")
def festival_lights():
    """A string of bulbs and one of small flags across a street 14 m wide, between two masts in heavy feet."""
    p = lib.Prop("GR_FestivalLightsFar_01")
    half = 7.2

    def sag(x, top, drop):
        return top - drop * (1 - (x / half) ** 2)
    for s in SIDES:
        box(p, "concrete", sorted((s * (half - 0.4), s * (half + 0.4))), (-0.4, 0.4), (0.0, 0.45))
        lib.rod(p, GREY, (s * half, 0.0, 0.44), (s * half, 0.0, 6.4), 0.06, n=5)
    count = 13
    for top, drop, r in ((6.3, 0.9, 0.018), (5.75, 0.8, 0.014)):
        xs = [-half + 2 * half * k / 6 for k in range(7)]
        lib.sweep(p, BLACK, [(x, 0.0, sag(x, top, drop)) for x in xs], r, n=3)
    for k in range(count):
        x = -6.6 + 13.2 * k / (count - 1)
        i = int((x + half) / (half / 3))                                      # on the straight piece of cord it hangs from
        a, b = -half + half / 3 * i, -half + half / 3 * (i + 1)
        t = (x - a) / (b - a)
        z = sag(a, 6.3, 0.9) * (1 - t) + sag(b, 6.3, 0.9) * t
        lib.lathe(p, BULB, [(z - 0.22, 0.03), (z - 0.13, 0.09), (z + 0.01, 0.03)], centre=(x, 0.0), n=4)
        z = sag(a, 5.75, 0.8) * (1 - t) + sag(b, 5.75, 0.8) * t
        lib.skin(p, (RED, YELLOW, BLUE, LEAF)[k % 4], [[(x - 0.2, y, z + 0.01), (x + 0.2, y, z + 0.01), (x, y, z - 0.5)] for y in (-0.008, 0.008)])
    return p


@piece("RaceArch")
def race_arch():
    """An inflatable arch over the finish of a street race: a tube a meter thick with slanted corners, a blank white board on it, two timing mats, and a blower."""
    p = lib.Prop("GR_RaceArchFar_01")
    half, top, cut = 4.6, 4.5, 1.3
    path = [(-half, 0.0), (-half, top - cut), (cut - half, top), (half - cut, top), (half, top - cut), (half, 0.0)]
    lib.sweep(p, BLUE, [(x, 0.0, z) for x, z in path], 0.5, n=8)
    for y in (-0.56, 0.56):
        box(p, WHITE, (-2.9, 2.9), (min(y, y * 0.55), max(y, y * 0.55)), (top - 0.33, top + 0.33))
    for s in SIDES:
        box(p, BAG, sorted((s * (half - 0.9), s * (half - 0.42))), (-0.3, 0.3), (0.0, 0.22))
        box(p, BAG, sorted((s * (half + 0.42), s * (half + 0.9))), (-0.3, 0.3), (0.0, 0.22))
    for y in (-0.5, 0.35):
        box(p, BLACK, (-half + 1.0, half - 1.0), (y, y + 0.3), (0.0, 0.035))
    box(p, ORANGE, (half - 0.25, half + 0.25), (0.75, 1.25), (0.0, 0.55))
    lib.rod(p, BLUE, (half, 0.3, 0.3), (half, 0.8, 0.3), 0.14, n=6)
    return p


# ===== Fireworks ==================================================================================================

def tube_rack(p, at, size, up):
    """A wooden rack with groups of tubes in it, whose dark mouths are painted into its top. It stands on a deck, so it has no underside."""
    (x, y), (wide, deep), (low, high) = at, size, up
    a, b, left, right = y - deep / 2, y + deep / 2, x - wide / 2, x + wide / 2
    for q, r in (((left, a), (right, a)), ((right, a), (right, b)), ((right, b), (left, b)), ((left, b), (left, a))):
        inlay.face(p, WOOD, [(*q, low), (*r, low), (*r, high), (*q, high)])
    cuts = [left]
    for k in range(3):
        cuts += [left + 0.1 + k * 0.73, left + 0.74 + k * 0.73]
    for k, (c, d) in enumerate(zip(cuts, [*cuts[1:], right])):
        inlay.face(p, BLACK if k % 2 else WOOD, [(c, a, high), (d, a, high), (d, b, high), (c, b, high)])


@piece("FireworksBarge")
def fireworks_barge():
    """A flat barge set out for fireworks: racks of tubes in rows, three big mortars in boxes of sand, and a closed hut for the crew at the back. A tug moves it."""
    p = lib.Prop("GV_FireworksBargeFar_01")
    boat.hull(p, (RED, BLUE, GREY), [(-18.0, 4.3, 1.9), (-16.6, 5.0, 1.75), (16.6, 5.0, 1.75), (18.0, 4.3, 1.9)], flare=0.06)
    for row in range(5):
        y = -12.4 + 3.3 * row
        for x in (-3.1, 0.0, 3.1):
            tube_rack(p, (x, y), (2.3, 0.7), (1.72, 2.6))
    for x in (-3.0, 0.0, 3.0):
        box(p, "straw", (x - 0.9, x + 0.9), (4.4, 6.2), (1.72, 2.5))
        lib.lathe(p, DARK, [(2.48, 0.4), (3.4, 0.4)], centre=(x, 5.3), n=6)
    boat.house(p, WHITE, 1.6, (10.4, 13.6), (1.72, 4.2), RED, 0.2)
    for s in SIDES:
        boat.railing(p, True, YELLOW, [(s * 4.7, 8.6, 1.75), (s * 4.7, 16.2, 1.75)], 1.0)
        for y in (-15.6, 15.2):
            lib.rod(p, BLACK, (s * 3.9, y, 1.7), (s * 3.9, y, 2.3), 0.2, n=4)
    boat.lamps_of_way(p, 4.6, -15.0, 1.86, 0.24)
    box(p, DARK, (-0.5, 0.5), (10.34, 10.5), (1.74, 3.8))                     # its door, and a window on each side of it
    for s in SIDES:
        box(p, DARK, sorted((s * 0.75, s * 1.35)), (10.36, 10.5), (2.9, 3.6))
    lib.rod(p, GREY, (1.0, 12.6, 4.2), (1.0, 12.6, 6.4), 0.07, n=4)
    box(p, "glow_white", (0.86, 1.14), (12.46, 12.74), (6.38, 6.64))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
