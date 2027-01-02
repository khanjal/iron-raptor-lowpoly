"""Streets of other cities in the 1950s: a cab, a double-decker and a wooden wagon for London; a taxi, a car with a cloth roof, a corrugated van and a bus with an
open platform for Paris; a taxi, a three-wheeled truck and a hooded bus for Tokyo; a limousine for Las Vegas; near and far (docs/assets/briefs/city-traffic.md).

Run through tools/build_site_assets.py, group "cities_fifties". Own designs, no maker's, no city's emblem. The front faces -Y, the left is +X.
"""

import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_lib as lib
import traffic_kit as kit
from cities_kit import LEFT, RIGHT, arc, back_window, posts, sign, storey, wing, wings
from traffic_kit import (BLACK, CHROME, DARK, END, GLASS, LAMP, PILLAR, PLAIN, REAR, SCREEN, SIDES, STEEL, TYRE, WHITE, WINDOW, Plan, block, half_at, pair, picture,
                         picture_back, picture_front, picture_top, rod, strip, sweep, vehicle)

PIECES, _piece = lib.registry()
CREAM, RED, TEAL, BLUE, GREEN, MAROON, GREY = "enamel_cream", "cloth_red", "trailer_teal", "truck_blue", "roof_green", "barn_red", "siding_grey"
WOOD, CANVAS = "wood_light", "office_dark"
FIFTIES = {"wheel": PLAIN, "far_hub": (TYRE, WHITE), "round_lamps": True}
DULL = {**FIFTIES, "wheel": tuple((deep, share, CREAM if hue == WHITE else hue) for deep, share, hue in PLAIN), "far_hub": (TYRE, CREAM)}
BUS_WHEEL = ((1.0, 0.80, TYRE), (1.0, 1.0, TYRE), (0.06, 1.0, TYRE), (0.0, 0.90, TYRE), (0.04, 0.62, CREAM), (0.30, 0.50, CREAM), (0.05, 0.22, STEEL))


def free_lamps(p, far, spots, y, radius=0.10):
    """Round head lamps that stand free beside a hood: spots = (x, z)."""
    for x, z in spots:
        for s in SIDES:
            if far:
                p.box(LAMP, (s * x, y, z), (radius * 1.9, 0.12, radius * 1.9))
            else:
                era.round_lamp(p, LAMP, (s * x, y, z), radius, 0.14)


def slatted(p, far, at, wide, low, high, colour=BLACK, count=4):
    """An upright radiator in a bright frame at y = at."""
    block(p, CHROME, (-wide / 2, at - 0.03, low), (wide / 2, at + 0.12, high), cut=0.0 if far else 0.03)
    for k in range(1 if far else count):
        w = wide * 0.80 / (1 if far else count)
        x = -wide * 0.40 + w * k
        block(p, colour, (x + 0.01, at - 0.045, low + 0.05), (x + w - 0.01, at - 0.02, high - 0.06))


# ===== London =======================================================================================================
def _platform_side(p, far):
    """The driver's side of a cab that has no seat on its left: a closed half on the right, and on the left an open floor for luggage."""
    block(p, BLACK, (-0.77, -0.86, 0.26), (0.02, -0.06, 1.17))
    block(p, GLASS, (-0.715, -0.66, 1.15), (0.00, -0.06, 1.68))
    picture(p, GLASS, BLACK, strip(-0.67, -0.60, 1.14, 1.69), RIGHT)
    picture(p, GLASS, BLACK, strip(-0.14, -0.05, 1.14, 1.69), RIGHT)
    block(p, STEEL, (0.0, -0.86, 0.30), (0.77, -0.06, 0.38))
    for x, y, w, d, h, hue in ((0.36, -0.30, 0.56, 0.22, 0.42, "leather_brown"), (0.40, -0.55, 0.44, 0.18, 0.32, "tan")):
        block(p, hue, (x - w / 2, y - d / 2, 0.37), (x + w / 2, y + d / 2, 0.37 + h), cut=0.0 if far else 0.03)
        if not far:
            block(p, BLACK, (x - 0.07, y - 0.015, 0.36 + h), (x + 0.07, y + 0.015, 0.40 + h))


@pair(PIECES, "BlackCab50s", "GV_BlackCab_Fifties")
def black_cab(p, far):
    """A tall black cab: an upright radiator between free lamps, wings, the driver on the right, an open place for luggage on the left."""
    plan = Plan(1.71, 0.28, 0.90, [(-0.10, 0.90, 1.17, 0), (1.86, 0.90, 1.17, 0), (2.06, 0.84, 1.10, 0.10)],
                [(-0.08, 1.74, PILLAR), (0.02, 1.76, WINDOW), (0.78, 1.77, PILLAR), (0.88, 1.77, WINDOW), (1.34, 1.75, PILLAR), (1.72, 1.66, SCREEN), (1.98, 1.14, END)],
                1.14, (-1.52, 1.29), 0.36, BLACK, cab_in=0.12, lean=0.04, tyre=0.16, doors=(0.86,), handles=((0.72, 1.02),), plates=(0.46, 0.66), **DULL)
    kit._body(p, far, replace(plan, axles=plan.axles[1:]))
    kit._cabin(p, far, plan)
    hood = Plan(1.71, 0.28, 0.90, [(-2.02, 0.40, 1.08, 0.16), (-1.94, 0.44, 1.14, 0.06), (-0.98, 0.58, 1.18, 0), (-0.84, 0.90, 1.17, 0)], [], 1.14, (), 0.36, BLACK)
    kit._body(p, far, hood)
    _platform_side(p, far)
    lib.skin(p, GLASS, [[(-0.71, y, z), (0.71, y, z), (0.71, y + 0.03, z), (-0.71, y + 0.03, z)] for y, z in ((-0.86, 1.15), (-0.66, 1.70))])
    era.screen_frame(p, BLACK, (-0.85, 0.72, 1.15), (-0.65, 0.70, 1.69), 0.030)
    block(p, BLACK, (-0.735, -0.72, 1.665), (0.735, 0.00, 1.765))
    slatted(p, far, -2.04, 0.54, 0.50, 1.12, DARK)
    free_lamps(p, far, ((0.47, 0.86),), -1.90)
    for s in SIDES:
        block(p, BLACK, (s * 0.47 - 0.03, -1.90, 0.70), (s * 0.47 + 0.03, -1.80, 0.86))
        p.box(REAR, (s * 0.60, 2.045, 0.74), (0.10, 0.09, 0.12))
    wings(p, far, BLACK, plan, (0.34, 0.66), 0.34)
    for y, z in ((-2.14, 0.44), (2.14, 0.44)):
        block(p, CHROME, (-0.82, y - 0.04, z - 0.05), (0.82, y + 0.04, z + 0.05))
        block(p, STEEL, (-0.40, min(y, y * 0.9), z - 0.03), (0.40, max(y, y * 0.9), z + 0.03))
    sign(p, far, "glow_amber", -0.50, 1.765, 0.40, 0.12, 0.11)
    kit._wheels(p, far, plan)
    if far:
        return p
    kit._plates(p, replace(plan, plates=(0.62, 0.62)), -2.045, 2.05)
    return p


DECKER = Plan(2.29, 0.42, 1.06, [(-2.72, 0.99, 1.24, 0.60), (-2.50, 0.99, 1.24, 0.60), (-2.43, 0.99, 1.24, 0), (2.90, 0.99, 1.24, 0), (2.92, 0.99, 1.24, 0)], [], 1.22, (-3.02, 1.96), 0.50, RED, tyre=0.28, wheel=BUS_WHEEL, far_hub=(TYRE, CREAM))


def _half_cab(p, far):
    """The driver's cabin on the right, over its wheel, and the hood beside it on the left with a mudguard of its own."""
    for lo, hi in (((-1.12, -3.88, 1.05), (-0.06, -2.70, 1.44)), ((-0.80, -3.88, 0.60), (-0.06, -2.70, 1.06)), ((-1.12, -3.88, 0.60), (-0.79, -3.60, 1.06))):
        block(p, RED, lo, hi)
    block(p, GLASS, (-1.10, -3.86, 1.43), (-0.08, -2.70, 2.10))
    for y0, y1 in ((-3.87, -3.80), (-3.24, -3.16), (-2.80, -2.69)):
        picture(p, GLASS, RED, strip(y0, y1, 1.42, 2.11))
    for x0, x1 in ((-1.11, -1.03), (-0.14, -0.07)):
        picture_front(p, GLASS, RED, [(x0, 1.42), (x1, 1.42), (x1, 2.11), (x0, 2.11)])
    block(p, RED, (-1.12, -3.88, 2.09), (-0.06, -2.70, 2.50))
    block(p, RED, (0.00, -3.84, 0.62), (0.765, -2.70, 1.50), cut=0.0 if far else 0.06)
    block(p, CHROME, (0.08, -3.90, 0.64), (0.70, -3.82, 1.46), cut=0.0 if far else 0.03)
    for k in range(1 if far else 5):
        w = 0.50 / (1 if far else 5)
        block(p, BLACK, (0.14 + w * k + 0.01, -3.915, 0.70), (0.14 + w * (k + 1) - 0.01, -3.89, 1.38))
    path = [*arc(-3.02, 0.50, 0.55, 5, 150, 3 if far else 6), (-2.44, 0.44)]
    wing(p, RED, 0.755, 1.145, path, 0.06, LEFT)


def _rear_platform(p, far):
    """An open corner at the back on the left: a floor one step up, a pole, the stairs winding up behind the back wall on the right."""
    picture_back(p, RED, BLACK, [(-0.36, 0.44), (0.36, 0.44), (0.36, 2.02), (-0.36, 2.02)])
    block(p, STEEL, (-1.12, 2.86, 0.36), (1.12, 3.885, 0.44))
    block(p, RED, (-1.134, 2.91, 0.43), (-1.09, 3.90, 2.50))
    block(p, RED, (-1.134, 3.86, 0.43), (0.26, 3.90, 2.50))
    picture_back(p, RED, GLASS, [(-0.72, 1.24), (0.10, 1.24), (0.10, 2.02), (-0.72, 2.02)])
    picture(p, RED, GLASS, strip(3.10, 3.70, 1.24, 2.02), RIGHT)
    rod(p, WHITE, (1.05, 3.80, 0.42), (1.05, 3.80, 2.50), 0.022, n=3 if far else 6)
    for k in range(3 if far else 7):
        wide, rise = (0.36, 0.60) if far else (0.155, 0.26)
        block(p, STEEL, (-1.09, 3.42, 0.43 + rise * k), (0.06 - wide * k, 3.87, 0.43 + rise * (k + 1)))


@pair(PIECES, "DoubleDecker50s", "GV_DoubleDecker_Fifties")
def double_decker(p, far):
    """A red two-deck bus: the driver alone in a half cabin beside the hood, an open platform with a pole at the back on the left."""
    kit._body(p, far, replace(DECKER, axles=DECKER.axles[1:]))
    storey(p, RED, GLASS, posts(-2.72, 2.92, 2 if far else 4), 1.22, 2.02, 2.50, 1.126, screen=False, nose=1.0)
    for s in SIDES:                                                               # a wall as high as the roof between the decks
        x = sorted((s * 1.134, s * 0.96))
        block(p, RED, (x[0], -2.72, 2.07), (x[1], 2.92, 2.50))
    _rear_platform(p, far)
    _half_cab(p, far)
    block(p, CREAM, (-1.145, -3.90, 2.49), (1.145, 3.91, 2.58))
    block(p, RED, (-1.135, -3.89, 2.57), (1.135, 3.90, 2.96))
    storey(p, RED, GLASS, [(-3.90, PILLAR), *posts(-3.78, 3.90, 2 if far else 5)], 2.94, 3.70, 4.24, 1.127, nose=0.97)
    back_window(p, RED, GLASS, 0.66, 2.99, 3.66)
    block(p, RED, (-0.94, -3.66, 4.20), (0.94, 3.68, 4.38), cut=0.0 if far else 0.16)
    block(p, BLACK, (-0.62, -3.915, 2.63), (0.62, -3.88, 2.88))
    block(p, CREAM, (-0.56, -3.93, 2.67), (0.56, -3.90, 2.84))
    for x, y, z, r in ((0.94, -3.44, 1.03, 0.085), (-0.94, -3.90, 0.84, 0.10)):
        if far:
            p.box(LAMP, (x, y, z), (2 * r, 0.12, 2 * r))
        else:
            era.round_lamp(p, LAMP, (x, y, z), r, 0.12)
    block(p, STEEL, (0.74, -3.42, 1.00), (0.96, -3.34, 1.06))
    for x in (-1.0, 0.16):
        p.box(REAR, (x, 3.905, 0.80), (0.11, 0.05, 0.14))
    kit._wheels(p, far, DECKER)
    if far:
        return p
    block(p, WHITE, (-0.76, -3.90, 0.64), (-0.44, -3.87, 0.78))
    block(p, WHITE, (-0.55, 3.89, 0.62), (-0.22, 3.92, 0.76))
    return p


@pair(PIECES, "WoodWagon50s", "GV_WoodWagon_Fifties")
def wood_wagon(p, far):
    """A small wagon whose back is a wooden frame with cream panels, behind a round green front."""
    plan = Plan(1.55, 0.24, 0.66, [(-1.84, 0.72, 0.74, 0.14), (-1.70, 0.90, 0.88, 0.04), (-0.86, 1.0, 0.95, 0), (1.72, 1.0, 0.96, 0), (1.84, 0.96, 0.94, 0.08)],
                [(-0.90, 0.97, SCREEN), (-0.46, 1.38, WINDOW), (0.20, 1.48, PILLAR), (0.30, 1.48, WINDOW), (0.94, 1.48, PILLAR), (1.02, 1.48, WINDOW), (1.60, 1.46, PILLAR), (1.80, 1.44, END)],
                0.92, (-1.16, 1.03), 0.29, GREEN, doors=(-0.66, 0.24), handles=((0.10, 0.84),), front=((0.50, 0.68, 0.18, 0.17),), rear=((0.66, 0.66, 0.08, 0.12),),
                grille=(0.56, 0.60, 0.22, CHROME), bumper=(0.38, 0.38, 0.10, CHROME), mirror=(-0.58, 0.95), plates=(0.38, 0.54), tyre=0.14, lean=0.13, cab_in=0.08, **FIFTIES)
    vehicle(p, far, plan)
    picture(p, GREEN, CREAM, strip(0.28, 1.72, 0.62, 0.97))
    for a, b, c, d in ((0.28, 0.35, 0.60, 0.98), (0.95, 1.02, 0.60, 0.98), (1.64, 1.72, 0.60, 0.98), (0.28, 1.72, 0.60, 0.67), (0.28, 1.72, 0.90, 0.98)):
        picture(p, CREAM, WOOD, strip(a, b, c, d))
    picture(p, GREEN, WOOD, strip(0.90, 1.06, 0.97, 1.385))
    picture(p, GREEN, WOOD, strip(1.56, 1.84, 0.97, 1.385))
    picture(p, GREEN, WOOD, strip(0.18, 0.32, 0.97, 1.385))
    block(p, WOOD, (-0.60, 1.79, 0.56), (0.60, 1.855, 1.38))                                    # two doors with a window each
    for s in SIDES:
        x = sorted((s * 0.05, s * 0.53))
        picture_back(p, WOOD, CREAM, [(x[0], 0.62), (x[1], 0.62), (x[1], 0.88), (x[0], 0.88)])
        picture_back(p, WOOD, GLASS, [(x[0], 0.96), (x[1], 0.96), (x[1], 1.30), (x[0], 1.30)])
    return p


# ===== Paris ========================================================================================================
@pair(PIECES, "TaxiParis50s", "GV_TaxiParis_Fifties")
def paris_taxi(p, far):
    """A long low taxi: a hood as long as its cabin between two sweeping wings, maroon with a black top and wings."""
    plan = Plan(1.70, 0.26, 0.74, [(-1.98, 0.42, 0.84, 0.10), (-1.86, 0.48, 0.92, 0.02), (-0.90, 0.70, 0.99, 0), (-0.72, 0.84, 1.00, 0), (1.40, 0.84, 1.00, 0), (1.86, 0.76, 0.92, 0.02),
                                      (2.14, 0.64, 0.66, 0.10)],
                [(-0.74, 1.01, SCREEN), (-0.50, 1.44, WINDOW), (0.24, 1.52, PILLAR), (0.33, 1.52, WINDOW), (0.98, 1.50, PILLAR), (1.22, 1.45, SCREEN), (1.62, 1.00, END)], 0.97, (-1.55, 1.36),
                0.345, MAROON, BLACK, doors=(-0.58, 0.28, 1.02), handles=((-0.42, 0.90), (0.42, 0.90)), cab_in=0.17, lean=0.10, tyre=0.15, plates=(0.44, 0.58), **DULL)
    kit._body(p, far, plan)
    kit._cabin(p, far, plan)
    slatted(p, far, -2.00, 0.60, 0.40, 0.86)
    free_lamps(p, far, ((0.48, 0.76),), -1.78)
    for s in SIDES:
        block(p, CHROME, (s * 0.44 - 0.10, -1.77, 0.73), (s * 0.44 + 0.04, -1.71, 0.79))
        p.box(REAR, (s * 0.44, 2.13, 0.62), (0.11, 0.08, 0.10))
    wings(p, far, BLACK, plan, (0.36, 0.60), 0.33)
    for y, way in ((-2.16, -1), (2.20, 1)):
        block(p, CHROME, (-0.84, y - 0.035, 0.40), (0.84, y + 0.035, 0.50))
        block(p, STEEL, (-0.36, min(y, y - way * 0.26), 0.42), (0.36, max(y, y - way * 0.26), 0.48))
    sign(p, far, WHITE, -0.22, 1.48, 0.34, 0.14, 0.14)
    kit._wheels(p, far, plan)
    if not far:
        kit._plates(p, replace(plan, plates=(0.45, 0.66)), -2.17, 2.11)
        kit._mirrors(p, replace(plan, mirror=(-0.56, 1.02), width=1.52))
    return p


@pair(PIECES, "ClothTop50s", "GV_ClothTop_Fifties")
def cloth_top(p, far):
    """A very plain small car: one round arch of a roof, rolled from cloth, free lamps on a bar and wings like shells."""
    plan = Plan(1.48, 0.27, 0.68, [(-1.74, 0.42, 0.66, 0.12), (-1.56, 0.58, 0.84, 0.02), (-0.74, 0.80, 0.97, 0), (-0.66, 0.86, 0.97, 0), (1.20, 0.86, 0.95, 0), (1.66, 0.80, 0.76, 0.06), (1.80, 0.72, 0.58, 0.14)],
                [(-0.70, 0.99, SCREEN), (-0.50, 1.36, WINDOW), (-0.10, 1.53, WINDOW), (0.14, 1.57, PILLAR), (0.22, 1.58, WINDOW), (0.70, 1.52, PILLAR), (0.80, 1.49, WINDOW), (1.06, 1.36, PILLAR),
                 (1.14, 1.31, SCREEN), (1.40, 0.945, END)], 0.92, (-1.22, 1.18), 0.31, GREY, CANVAS, doors=(-0.58, 0.18, 0.76), handles=((0.06, 0.84), (0.30, 0.84)), cab_in=0.13, lean=0.10,
                tyre=0.13, plates=(0.40, 0.50), **DULL)
    kit._body(p, far, plan)
    kit._cabin(p, far, plan)
    block(p, GREY, (-0.30, -1.77, 0.42), (0.30, -1.66, 0.74), cut=0.0 if far else 0.03)
    for k in range(1 if far else 4):
        block(p, BLACK, (-0.24, -1.785, 0.46 + 0.065 * k), (0.24, -1.76, (0.68 if far else 0.495) + 0.065 * k))
    rod(p, STEEL, (-0.50, -1.44, 0.84), (0.50, -1.44, 0.84), 0.022, n=3 if far else 5)
    free_lamps(p, far, ((0.50, 0.90),), -1.48, 0.085)
    wings(p, far, GREY, plan, (0.34, 0.56), 0.33)
    for s in SIDES:
        p.box(REAR, (s * 0.42, 1.755, 0.62), (0.08, 0.10, 0.08))
    for y, way in ((-1.90, -1), (1.90, 1)):
        rod(p, GREY, (-0.66, y, 0.40), (0.66, y, 0.40), 0.035, n=4)
        block(p, STEEL, (-0.28, min(y, y - way * 0.26), 0.38), (0.28, max(y, y - way * 0.26), 0.42))
    kit._wheels(p, far, plan)
    if not far:
        kit._plates(p, replace(plan, plates=(0.34, 0.48)), -1.87, 1.83)
        for y in (-0.12, 0.66):                                                               # seams across the cloth, painted into it
            picture_top(p, CANVAS, BLACK, [(-0.40, y - 0.012), (0.40, y - 0.012), (0.40, y + 0.012), (-0.40, y + 0.012)])
    return p


def _stripes(p):
    """The corrugation of the van from far off: a few ribs along its sides, in its own color."""
    for s in SIDES:
        for z, x in ((0.90, 0.965), (1.16, 0.955), (1.50, 0.915), (1.80, 0.905)):
            block(p, GREY, (min(s * x, s * (x + 0.03)), -0.30, z), (max(s * x, s * (x + 0.03)), 1.94, z + 0.05))


def _ribs(p, plan):
    """Nine ribs along each side, the lowest only behind the wheel."""
    body, top = half_at(plan, 0.5) - 0.004, 0.93
    lines = [(0.66, body, 1.50), *((z, body, -0.30) for z in (0.84, 1.02, 1.20)), *((z, top - 0.04 * (z - 1.26), -0.30) for z in (1.42, 1.60, 1.78, 1.96, 2.12))]
    for s in SIDES:
        for z, x, start in lines:
            sweep(p, GREY, [(s * x, start, z), (s * x, 1.96, z)], 0.022, n=4)


@pair(PIECES, "RibbedVan50s", "GV_RibbedVan_Fifties")
def ribbed_van(p, far):
    """A tall gray van of corrugated sheet: a snub nose, a screen in two halves, a low floor and three doors at the back."""
    plan = Plan(2.00, 0.24, 0.80, [(-2.08, 0.50, 1.10, 0.14), (-1.94, 0.62, 1.24, 0.04), (-1.28, 0.96, 1.30, 0), (2.02, 0.98, 1.30, 0), (2.10, 0.96, 1.28, 0.06)],
                [(-1.34, 1.31, SCREEN), (-1.14, 2.02, WINDOW), (-0.42, 2.20, PILLAR), (-0.24, 2.24, PILLAR), (1.96, 2.32, PILLAR), (2.07, 2.28, END)], 1.26, (-1.42, 1.08), 0.34, GREY,
                doors=(-1.10, -0.36), handles=((-1.02, 1.08),), front=((0.52, 0.86, 0.20, 0.19),), rear=((0.84, 0.66, 0.09, 0.12),), cab_in=0.07, lean=0.04, tyre=0.17,
                plates=(0.55, 0.52), mirror=(-1.16, 1.50), **DULL)
    vehicle(p, far, replace(plan, front=()))
    p.box(STEEL, (0, -2.05, 0.66), (0.62, 0.12, 0.50))
    for k in range(1 if far else 4):
        block(p, GREY, (-0.27, -2.13, 0.47 + 0.12 * k), (0.27, -2.10, (0.85 if far else 0.53) + 0.12 * k))
    free_lamps(p, far, ((0.66, 0.90),), -1.92)
    sweep(p, GREY, [(0, -1.345, 1.28), (0, -1.145, 2.10)], 0.024, n=4)
    for s in SIDES:
        block(p, GREY, (s * 0.62 - 0.07, -1.91, 0.82), (s * 0.62 + 0.07, -1.68, 0.98))
    path = [*arc(-1.42, 0.34, 0.39, 0, 135, 3 if far else 6), (-0.96, 0.34)]
    wing(p, GREY, 0.56, 1.0, path)
    block(p, GREY, (-0.94, -2.16, 0.36), (0.94, -2.08, 0.48))
    block(p, STEEL, (-0.40, -2.10, 0.38), (0.40, -1.96, 0.46))
    if far:
        _stripes(p)
        back_window(p, GREY, BLACK, 0.34, 1.60, 1.96)
        return p
    _ribs(p, plan)
    block(p, GREY, (-0.72, 2.06, 0.44), (0.72, 2.13, 2.16))                                    # the tail: a flap over two low doors
    back_window(p, GREY, BLACK, 0.34, 1.60, 1.96)
    for lo, hi in (((-0.71, 2.11, 1.28), (0.71, 2.138, 1.30)), ((-0.01, 2.12, 0.62), (0.01, 2.136, 1.285))):
        block(p, BLACK, lo, hi)
    return p


PLATFORM = Plan(2.35, 0.44, 1.10, [(-4.52, 0.44, 1.20, 0.16), (-4.38, 0.52, 1.34, 0.02), (-3.34, 0.62, 1.42, 0), (-3.24, 1.0, 1.42, 0), (3.10, 1.0, 1.42, 0), (3.12, 1.0, 1.42, 0)], [], 1.40,
                (-3.62, 1.76), 0.47, GREEN, tyre=0.27, wheel=BUS_WHEEL, far_hub=(TYRE, CREAM))


def _open_deck(p, far):
    """The platform at the back: floor, a low wall on three sides with a way in at the rear, slim posts up to the roof, a chain."""
    picture_back(p, GREEN, BLACK, [(-0.34, 0.56), (0.34, 0.56), (0.34, 1.42), (-0.34, 1.42)])
    picture_back(p, CREAM, BLACK, [(-0.34, 1.40), (0.34, 1.40), (0.34, 2.36), (-0.34, 2.36)])
    block(p, STEEL, (-1.16, 3.06, 0.46), (1.16, 4.635, 0.56))
    for s in SIDES:
        x = sorted((s * 1.175, s * 1.125))
        block(p, GREEN, (x[0], 3.11, 0.50), (x[1], 4.66, 1.36))
        x = sorted((s * 1.175, s * 0.42))
        block(p, GREEN, (x[0], 4.61, 0.50), (x[1], 4.66, 1.36))
        for at in (((s * 1.15, 4.635), (s * 0.445, 4.635)) if far else ((s * 1.15, 4.635), (s * 0.445, 4.635), (s * 1.15, 3.88))):
            rod(p, CREAM, (*at, 1.34), (*at, 2.64), 0.024, n=3 if far else 5)
        p.box(REAR, (s * 1.02, 4.665, 0.78), (0.12, 0.05, 0.14))
    if not far:
        sweep(p, CHROME, [(-0.44, 4.635, 1.26), (-0.20, 4.635, 1.15), (0.20, 4.635, 1.15), (0.44, 4.635, 1.26)], 0.012, n=4)
        block(p, STEEL, (-0.40, 4.64, 0.26), (0.40, 4.90, 0.31))                                                       # a step
        for s in SIDES:
            block(p, STEEL, (s * 0.36 - 0.02, 4.60, 0.26), (s * 0.36 + 0.02, 4.68, 0.50))


@pair(PIECES, "PlatformBus50s", "GV_PlatformBus_Fifties")
def platform_bus(p, far):
    """A green and cream bus with a long hood, a row of tall windows and an open platform to ride on at the back."""
    kit._body(p, far, PLATFORM)
    storey(p, CREAM, GLASS, posts(-3.22, 3.105, 2 if far else 6), 1.40, 2.34, 2.70, 1.155, nose=0.98)
    _open_deck(p, far)
    block(p, CREAM, (-1.17, -3.26, 2.62), (1.17, 4.68, 2.72))
    block(p, WHITE, (-1.00, -3.10, 2.70), (1.00, 4.52, 2.86), cut=0.0 if far else 0.14)
    slatted(p, far, -4.54, 0.74, 0.56, 1.24, count=6)
    free_lamps(p, far, ((0.80, 0.98),), -4.24, 0.11)
    for s in SIDES:
        block(p, BLACK, (s * 0.64 - 0.18, -4.20, 0.94), (s * 0.64 + 0.18, -4.12, 1.02))
    path = [*arc(PLATFORM.axles[0], 0.47, 0.53, 0, 90, 3 if far else 5), (-3.22, 1.0)]
    wing(p, BLACK, 0.56, 1.17, path)
    block(p, GREEN, (-0.96, -4.70, 0.48), (0.96, -4.60, 0.62))
    block(p, STEEL, (-0.44, -4.64, 0.50), (0.44, -4.36, 0.60))
    block(p, BLACK, (-0.52, -3.30, 2.42), (0.52, -3.16, 2.68))
    block(p, CREAM, (-0.47, -3.315, 2.46), (0.47, -3.20, 2.64))
    kit._wheels(p, far, PLATFORM)
    if not far:
        block(p, WHITE, (-0.15, -4.63, 0.66), (0.15, -4.575, 0.79))
        block(p, WHITE, (0.62, 4.65, 0.72), (0.92, 4.685, 0.85))
    return p


# ===== Tokyo ========================================================================================================
@pair(PIECES, "TaxiTokyo50s", "GV_TaxiTokyo_Fifties")
def tokyo_taxi(p, far):
    """A narrow upright small sedan with a short trunk, pale blue under a cream roof, mirrors far forward on its fenders."""
    plan = Plan(1.47, 0.24, 0.66, [(-1.88, 0.82, 0.76, 0.12), (-1.74, 0.94, 0.90, 0.03), (-0.84, 1.0, 0.96, 0), (1.16, 1.0, 0.96, 0), (1.74, 0.95, 0.92, 0.03), (1.88, 0.86, 0.82, 0.12)],
                [(-0.86, 0.98, SCREEN), (-0.54, 1.41, WINDOW), (0.10, 1.50, PILLAR), (0.19, 1.50, WINDOW), (0.78, 1.48, PILLAR), (0.92, 1.45, SCREEN), (1.22, 0.98, END)], 0.93, (-1.14, 1.08),
                0.29, "siding_blue", CREAM, doors=(-0.68, 0.14, 0.84), handles=((0.02, 0.84), (0.72, 0.84)), front=((0.54, 0.70, 0.17, 0.16),), rear=((0.56, 0.72, 0.10, 0.12),),
                grille=(0.66, 0.66, 0.20, CHROME), bumper=(0.40, 0.40, 0.10, CHROME), plates=(0.40, 0.58), tyre=0.14, lean=0.16, cab_in=0.08, **FIFTIES)
    vehicle(p, far, plan)
    picture(p, "siding_blue", CREAM, strip(-1.60, 1.60, 0.56, 0.67))
    sign(p, far, WHITE, -0.10, 1.485, 0.36, 0.14, 0.13)
    if not far:
        for s in SIDES:
            rod(p, CHROME, (s * 0.60, -1.30, 0.88), (s * 0.66, -1.34, 1.06), 0.010, n=4)
            p.box(CHROME, (s * 0.665, -1.34, 1.09), (0.12, 0.05, 0.09))
    return p


TRIKE = Plan(1.68, 0.42, 0.84, [(-2.08, 0.34, 0.92, 0.18), (-1.94, 0.50, 1.10, 0.02), (-1.30, 0.80, 1.18, 0), (-0.92, 0.94, 1.18, 0), (-0.14, 0.94, 1.18, 0), (-0.06, 0.92, 1.16, 0.04)],
              [(-1.16, 1.20, SCREEN), (-0.86, 1.78, WINDOW), (-0.34, 1.88, PILLAR), (-0.10, 1.84, END)], 1.15, (-1.50, 1.36), 0.33, TEAL, doors=(-0.94, -0.28), handles=((-0.40, 1.04),), cab_in=0.11,
              lean=0.10, tyre=0.19, rear_roof=0.84, plates=(0.52, 0.60), **DULL)


def _three_wheels(p, far):
    """One wheel in the nose, two under the bed."""
    front, back = TRIKE.axles
    r, half = TRIKE.radius, TRIKE.tyre / 2
    if far:
        for s in SIDES:
            era.plain_wheel(p, s, (s * half, front, r), r, half * 1.2, TYRE, CREAM)
            era.plain_wheel(p, s, (s * 0.84, back, r), r, TRIKE.tyre, TYRE, CREAM)
        p.box(STEEL, (0, back, 0.36), (1.40, 0.14, 0.14))
        for s in SIDES:
            p.box(STEEL, (s * 0.50, back, 0.60), (0.08, 0.60, 0.50))
        return
    side = [(half, r * 0.24, CHROME), (half * 0.9, r * 0.28, CREAM), (half * 0.8, r * 0.62, CREAM), (half, r * 0.90, TYRE), (half * 0.84, r, TYRE)]
    with p.part("Wheel_Front", pivot=(0, front, r), kind="spin", axis="x", limit=360.0):
        profile = [(half + d, q, c) for d, q, c in side] + [(half - d, q, c) for (d, q, _), c in zip(reversed(side), (TYRE, CREAM, CREAM, CHROME, CHROME))]
        era.turned_wheel(p, 1, (half, front, r), profile, 12)
    profile = [(deep * TRIKE.tyre, share * r, colour) for deep, share, colour in TRIKE.wheel]
    for s in SIDES:
        with p.part(f"Wheel_R{era.letter(s)}", pivot=(s * (0.815 - half), back, r), kind="spin", axis="x", limit=360.0):
            era.turned_wheel(p, s, (s * 0.815, back, r), profile, 12)
    lib.lathe(p, STEEL, [(-0.72, 0.045), (0.72, 0.045)], centre=(back, r), axis="x", n=6)
    p.box(STEEL, (0, back, 0.36), (0.36, 0.34, 0.30))
    for s in SIDES:
        block(p, STEEL, (s * 0.50 - 0.04, back - 0.40, r - 0.03), (s * 0.50 + 0.04, back + 0.40, r + 0.09))                    # a leaf spring and its hangers
        for y in (back - 0.38, back + 0.34):
            block(p, STEEL, (s * 0.50 - 0.03, y, r), (s * 0.50 + 0.03, y + 0.05, 0.84))
    lib.lathe(p, STEEL, [(-0.17, 0.03), (0.17, 0.03)], centre=(front, r), axis="x", n=6)
    for s in SIDES:
        rod(p, STEEL, (s * 0.15, front, r), (s * 0.15, front + 0.10, 0.80), 0.030, n=4)


@pair(PIECES, "ThreeWheel50s", "GV_ThreeWheelTruck_Fifties")
def three_wheel_truck(p, far):
    """A light truck on three wheels: a nose like a boat's bow over the one in front, a wooden bed with crates."""
    hull = TRIKE
    if far:                                                                       # a far body has no arches: its nose stands higher instead
        nose = [(-2.08, 0.34, 0.92, 0.24), (-1.94, 0.50, 1.10, 0.20), (-1.30, 0.80, 1.18, 0.24), (-1.10, 0.88, 1.18, 0.20), (-1.02, 0.91, 1.18, 0)]
        hull = replace(TRIKE, rows=[*nose, *TRIKE.rows[4:]])
    kit._body(p, far, replace(hull, axles=TRIKE.axles[:1]))
    kit._cabin(p, far, TRIKE)
    kit.frame_rails(p, -0.30, 2.10, 0.84, half=0.36)
    block(p, WOOD, (-0.82, 0.02, 0.82), (0.82, 2.16, 0.90))
    for s in SIDES:
        x = sorted((s * 0.84, s * 0.79))
        for z in (0.90, 1.07):
            block(p, TEAL, (x[0], 0.03, z), (x[1], 2.17, z + 0.14))
        for y in (0.10, 1.10, 2.08):
            block(p, STEEL, (x[0] - 0.012, y - 0.03, 0.84), (x[1] + 0.012, y + 0.03, 1.24))
    for y in (0.04, 2.14):
        block(p, TEAL, (-0.80, y - 0.025, 0.89), (0.80, y + 0.025, 1.21))
    for x, y, w, d, h, hue in ((-0.38, 0.50, 0.62, 0.66, 0.60, "wood_dark"), (0.38, 0.46, 0.60, 0.60, 0.40, CREAM), (0.34, 1.24, 0.66, 0.70, 0.56, "straw"), (-0.40, 1.34, 0.58, 0.74, 0.36, CREAM)):
        block(p, hue, (x - w / 2, y - d / 2, 0.89), (x + w / 2, y + d / 2, 0.89 + h), cut=0.0 if far else 0.03)
    if far:
        p.box(LAMP, (0.34, -2.00, 0.88), (0.17, 0.14, 0.17))
        p.box(LAMP, (-0.34, -2.00, 0.88), (0.17, 0.14, 0.17))
    else:
        free_lamps(p, far, ((0.36, 0.88),), -1.98, 0.085)
    for s in SIDES:
        block(p, TEAL, (s * 0.36 - 0.05, -1.97, 0.80), (s * 0.36 + 0.05, -1.76, 0.94))
        p.box(REAR, (s * 0.66, 2.165, 0.76), (0.12, 0.05, 0.10))
        block(p, STEEL, (s * 0.66 - 0.03, 2.08, 0.70), (s * 0.66 + 0.03, 2.15, 0.84))
    _three_wheels(p, far)
    if not far:
        block(p, WHITE, (-0.15, 2.09, 0.66), (0.15, 2.12, 0.79))
        kit._mirrors(p, replace(TRIKE, mirror=(-0.84, 1.30)))
        block(p, WHITE, (-0.15, -2.105, 0.68), (0.15, -2.05, 0.81))
    return p


BONNET = Plan(2.45, 0.40, 1.08, [(-3.84, 0.46, 1.16, 0.18), (-3.70, 0.56, 1.32, 0.04), (-2.66, 0.68, 1.42, 0), (-2.52, 1.0, 1.42, 0), (3.66, 1.0, 1.42, 0), (3.84, 0.95, 1.36, 0.06)], [], 1.40,
              (-2.96, 1.34), 0.45, BLUE, tyre=0.26, wheel=BUS_WHEEL, far_hub=(TYRE, CREAM))


@pair(PIECES, "BonnetBus50s", "GV_BonnetBus_Fifties")
def bonnet_bus(p, far):
    """A bus with a round hood in front, blue below and cream above, a folding door in the middle of its left side."""
    kit._body(p, far, BONNET)
    storey(p, CREAM, GLASS, posts(-2.48, 3.80, 2 if far else 6), 1.40, 2.16, 2.66, 1.205, nose=0.96)
    block(p, CREAM, (-1.00, -2.30, 2.62), (1.00, 3.64, 2.82), cut=0.0 if far else 0.18)
    back_window(p, CREAM, GLASS, 0.74, 1.48, 2.12)
    for ground in (BLUE, CREAM, GLASS):
        picture(p, ground, STEEL, strip(0.02, 0.86, 0.50, 2.20), LEFT)
    for a, b in ((0.09, 0.41), (0.47, 0.79)):
        picture(p, STEEL, GLASS, strip(a, b, 1.47, 2.12), LEFT)
    slatted(p, far, -3.87, 0.72, 0.56, 1.20, count=5)
    free_lamps(p, far, ((0.90, 0.96),), -3.58, 0.11)
    for s in SIDES:
        block(p, BLUE, (s * 0.76 - 0.18, -3.52, 0.90), (s * 0.76 + 0.18, -3.40, 1.02))
        p.box(REAR, (s * 0.92, 3.835, 1.00), (0.13, 0.07, 0.13))
    wing(p, BLUE, 0.56, 1.22, [*arc(BONNET.axles[0], 0.45, 0.51, 0, 90, 3 if far else 5), (-2.50, 0.96)])
    for y, way in ((-4.00, -1), (3.96, 1)):
        block(p, CHROME, (-1.08, y - 0.04, 0.50), (1.08, y + 0.04, 0.64))
        block(p, STEEL, (-0.50, min(y, y - way * 0.30), 0.53), (0.50, max(y, y - way * 0.30), 0.61))
    block(p, BLACK, (-0.56, -2.55, 2.24), (0.56, -2.42, 2.52))
    block(p, CREAM, (-0.51, -2.565, 2.28), (0.51, -2.46, 2.48))
    kit._wheels(p, far, BONNET)
    if not far:
        kit._plates(p, replace(BONNET, plates=(0.74, 0.80)), -3.89, 3.83)
        for y0, y1 in ((-2.44, 0.02), (0.86, 3.60)):
            sweep(p, CREAM, [(1.228, y0, 1.10), (1.228, y1, 1.10)], 0.018, n=3)
        sweep(p, CREAM, [(-1.228, -2.44, 1.10), (-1.228, 3.60, 1.10)], 0.018, n=3)
    return p


# ===== Las Vegas ====================================================================================================
@pair(PIECES, "Limousine50s", "GV_Limousine_Fifties")
def limousine(p, far):
    """A long black limousine: eight windows, fins over its rear lamps, much chrome."""
    plan = Plan(2.02, 0.24, 0.80, [(-2.92, 0.88, 0.94, 0.10), (-2.68, 0.97, 1.05, 0.02), (-1.20, 1.0, 1.08, 0), (2.00, 1.0, 1.06, 0), (2.76, 0.97, 1.06, 0.04), (2.92, 0.90, 1.00, 0.12)],
                [(-1.26, 1.10, SCREEN), (-0.86, 1.48, WINDOW), (-0.24, 1.58, PILLAR), (-0.14, 1.58, WINDOW), (0.62, 1.59, PILLAR), (0.72, 1.59, WINDOW), (1.34, 1.57, PILLAR), (1.52, 1.54, SCREEN),
                 (1.98, 1.09, END)], 1.04, (-2.02, 1.78), 0.37, BLACK, doors=(-1.06, -0.19, 0.67, 1.40), handles=((-0.34, 0.98), (0.80, 0.98)), front=((0.74, 0.82, 0.22, 0.20),),
                rear=((0.80, 0.86, 0.14, 0.20),), grille=(0.72, 1.06, 0.26, CHROME), bumper=(0.48, 0.50, 0.17, CHROME), mirror=(-0.92, 1.07), plates=(0.48, 0.70), lean=0.20, **FIFTIES)
    vehicle(p, far, plan)
    for s in SIDES:
        x = sorted((s * 0.86, s * 0.94))
        lib.prism(p, BLACK, [(1.90, 1.00), (2.86, 1.20), (2.90, 0.98), (2.70, 0.92)], x[0], x[1], plane="x")
    if not far:
        ys = (-2.60, -1.20, 2.00, 2.70)
        for s in SIDES:
            sweep(p, CHROME, [(s * (half_at(plan, y) + 0.004), y, 0.80) for y in ys], 0.018, n=4)
        sweep(p, CHROME, [(0, -2.84, 1.01), (0, -2.60, 1.08), (0, -1.36, 1.105)], [0.014, 0.024, 0.012], n=4)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Traffic")
