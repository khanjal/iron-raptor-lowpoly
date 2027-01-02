"""Today on rails: a passenger engine with a sloping front, the coach behind it, and a low-floor city tram in three parts.

Run:  blender --python art/scripts/rails_today.py
Sizes and parts are in docs/assets/briefs/trains.md; the shapes come from rail_kit.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rail_kit as kit
from rail_kit import AMBER, BLACK, DARK, GLOW_RED, SIDES, STEEL, WARM, WHITE, WIRE, Body, Row, lib

PIECES, piece = lib.registry()
TEAL, ROOF, YELLOW = "trailer_teal", "fabric_grey", "paint_yellow"


def flat_lamps(p, y, x, z, size, way=-1, colour=WARM):
    """A flat lamp on each side of a front."""
    for side in SIDES:
        a = sorted((side * (x - size[0] / 2), side * (x + size[0] / 2)))
        lib.block(p, colour, (a[0], min(y - way * 0.25, y + way * 0.02), z - size[1] / 2), (a[1], max(y - way * 0.25, y + way * 0.02), z + size[1] / 2))


# ===== The engine and its coach ===================================================================================

FACE = (Row(-10.9, 0.76, 0.4), Row(-10.65, 0.9, 0.5), Row(-10.1, 0.98, 0.58), Row(-9.95, 0.985, 0.63), Row(-8.95, 1.0, 0.93), Row(-8.5, 1.0, 1.0))
SHIELD = 3


def engine_sides(p, body):
    """Cab window, doors with steps and rails, and the louvers."""
    for flank in kit.flanks(p, body, 10.9):
        flank.window(-8.4, -7.7, (2.62, 3.3))
        flank.door(WHITE, -6.22, 0.66, (0.8, 3.35), (2.6, 3.2), leaves=1)
        flank.door(WHITE, 9.6, 0.66, (0.8, 3.35), (2.6, 3.2), leaves=1)
        for a, b in ((-5.3, -3.6), (-3.2, -1.5), (3.1, 5.1), (5.5, 7.5)):
            flank.panel(DARK, a, b, (2.1, 3.3), 0.02)
            for z in (2.35, 2.65, 2.95):
                flank.box(STEEL, a + 0.1, b - 0.1, (z, z + 0.07), 0.04, 0.0)
        for y in (-6.22, 9.6):                                               # the front one between two wheels
            kit.door_steps(p, flank.way, y, (0.3, 0.5), (1.3, 0.3, 0.7))


@piece("TrainEngine")
def engine():
    """A white and teal passenger engine: one sloping windshield, a cab door on each side, louvers and fans."""
    p = lib.Prop("GV_TrainEngine_01")
    half = ((1.45, 0.6), (1.52, 0.78), (1.52, 1.5), (1.52, 1.82), (1.52, 3.5), (1.2, 4.0), (0.4, 4.14))
    body = Body(half, (TEAL, TEAL, WHITE, WHITE, ROOF, ROOF, ROOF), (*FACE, Row(10.7), Row(10.9, 0.96, 0.98)), ends=((TEAL, TEAL, *(WHITE,) * 5), WHITE))

    def nose(band, face):
        if band == SHIELD and face > 3:
            return BLACK
        return WHITE if band <= SHIELD + 1 and face > 3 else None
    kit.hull(p, body, nose)
    flat_lamps(p, -10.9, 0.78, 1.62, (0.42, 0.15))
    flat_lamps(p, -10.9, 0.9, 1.36, (0.2, 0.1), colour=GLOW_RED)
    lib.block(p, WARM, (-0.3, -8.74, 3.98), (0.3, -8.55, 4.12))
    engine_sides(p, body)
    lib.block(p, DARK, (-1.2, -10.95, 0.2), (1.2, -10.55, 0.72))
    for way in SIDES:
        kit.coupler(p, way * 10.9, way, 0.75)
        kit.bogie(p, way * 6.22, 3.0, 0.58, 0.66)
    flat_lamps(p, 10.9, 1.15, 3.1, (0.16, 0.16), 1, GLOW_RED)
    kit.gangway(p, 10.9, 1, 0.5, 0.95, 3.2)
    lib.block(p, DARK, (-1.25, -3.9, 0.3), (1.25, 3.9, 0.62), 0.08)
    for y in (4.2, 5.5, 6.8):
        kit.fan(p, y, 4.12, 0.55)
    for a, b in ((-6.6, -4.0), (-3.4, 0.2), (1.0, 2.9)):
        lib.block(p, ROOF, (-0.75, a, 3.95), (0.75, b, 4.3), 0.1)
    return p


@piece("TrainCoach")
def coach():
    """A smooth white coach with a dark band of windows, a teal stripe and a wide door near each end."""
    p = lib.Prop("GV_TrainCoach_01")
    half = ((1.42, 0.85), (1.5, 1.0), (1.5, 1.4), (1.5, 1.9), (1.5, 2.95), (1.48, 3.2), (1.15, 3.75), (0.35, 3.95))
    body = Body(half, (TEAL, TEAL, WHITE, BLACK, WHITE, WHITE, ROOF, ROOF), (Row(-12.8, 0.97), Row(-12.7), Row(12.7), Row(12.8, 0.97)), ends=(WHITE, WHITE))
    kit.hull(p, body, lambda band, face: WHITE if band != 1 and face == 3 else None)
    for flank in kit.flanks(p, body, 12.8):
        flank.windows(-9.9, 9.9, 9, 0.3, (2.02, 2.83))
        for y in (-11.2, 11.2):
            flank.door(TEAL, y, 1.2, (0.96, 3.02), (1.95, 2.85))
            flank.panel(WHITE, y - 0.65 - (0.85 if y < 0 else 0.65), y - 0.65, (1.9, 2.95))
            flank.panel(WHITE, y + 0.65, y + 0.65 + (0.85 if y > 0 else 0.65), (1.9, 2.95))
            kit.door_steps(p, flank.way, y, (0.36, 0.62), (1.27, 0.36, 0.9), DARK, 0.32)
        flank.leaf(AMBER, -10.4, -10.0, (3.0, 3.12), 0.014, -0.01)
    for way in SIDES:
        kit.gangway(p, way * 12.8, way, 0.66, 0.95, 3.4, 0.15)
        kit.coupler(p, way * 12.75, way, 0.72)
        kit.bogie(p, way * 9.07, 2.6, 0.46, 0.87)
        flat_lamps(p, way * 12.8, 1.15, 3.0, (0.16, 0.16), way, GLOW_RED)
    for a, b, low in ((-6.2, -2.4, 0.4), (-1.6, 2.2, 0.45), (3.0, 6.2, 0.4)):
        lib.block(p, DARK, (-1.25, a, low), (1.25, b, 0.87))
    for y in (-8.4, 8.4):
        lib.block(p, ROOF, (-0.9, y - 1.9, 3.72), (0.9, y + 1.9, 4.08), 0.12)
    return p


# ===== The tram ===================================================================================================

def pantograph(p, y):
    """An arm with one elbow that lifts a bar to the wire."""
    lib.block(p, DARK, (-0.5, y - 0.4, 3.28), (0.5, y + 0.4, 3.38))
    for x in (-0.3, 0.3):
        lib.rod(p, DARK, (x, y + 0.3, 3.35), (x * 0.6, y - 0.95, 4.35), 0.035, n=4)
        lib.rod(p, DARK, (x * 0.6, y - 0.95, 4.35), (x, y + 0.2, WIRE - 0.05), 0.03, n=4)
    lib.rod(p, DARK, (-0.24, y - 0.95, 4.35), (0.24, y - 0.95, 4.35), 0.04, n=4)
    for d in (0.08, 0.32):
        lib.block(p, STEEL, (-0.8, y + d - 0.03, WIRE - 0.07), (0.8, y + d + 0.03, WIRE))
    for x in (-0.3, 0.3):
        lib.block(p, STEEL, (x - 0.03, y + 0.05, WIRE - 0.1), (x + 0.03, y + 0.35, WIRE - 0.06))


def tram_sides(p, body):
    """Doors level with the curb, and windows between them."""
    for flank in kit.flanks(p, body, 10.06):
        for y in (-1.55, 1.55):
            flank.door(YELLOW, y, 1.3, (0.35, 2.48), (1.0, 2.35))
        flank.window(-0.72, 0.72, (1.2, 2.38))
        for way in SIDES:
            ahead = way * flank.way > 0                                      # each cab has its own door on the right
            if ahead:
                flank.door(YELLOW, way * 8.35, 0.75, (0.35, 2.48), (1.0, 2.35), leaves=1)
            flank.windows(*sorted((way * 3.65, way * (7.85 if ahead else 9.0))), 3 if ahead else 4, 0.1, (1.2, 2.38))


def tram_ends(p):
    """For each end part: the folds to the middle one, lamps, sign, wheels and the box on the roof."""
    for way in SIDES:
        lib.block(p, DARK, (-1.1, min(way * 3.0, way * 3.5), 0.3), (1.1, max(way * 3.0, way * 3.5), 2.8))
        flat_lamps(p, way * 10.06, 0.66, 0.56, (0.32, 0.12), way, WARM if way < 0 else GLOW_RED)
        kit.bogie(p, way * 6.3, 1.88, 0.3, 0.4, frame=False)
        lib.block(p, AMBER, (-0.55, min(way * 9.3, way * 9.5), 2.72), (0.55, max(way * 9.3, way * 9.5), 2.92))
        lib.block(p, ROOF, (-0.8, min(way * 4.2, way * 7.6), 2.9), (0.8, max(way * 4.2, way * 7.6), 3.3), 0.1)


@piece("Tram")
def tram():
    """A yellow low-floor tram: two cabs, three parts joined by folds, wide doors level with the curb, an arm to the wire."""
    p = lib.Prop("GV_Tram_01")
    half = ((1.16, 0.18), (1.23, 0.34), (1.23, 0.95), (1.23, 1.1), (1.23, 2.5), (1.12, 2.9), (0.4, 3.02))
    colours = (YELLOW, YELLOW, WHITE, BLACK, YELLOW, ROOF, ROOF)
    cab = (Row(-10.06, 0.74, 0.2), Row(-9.98, 0.82, 0.3), Row(-9.5, 0.96, 0.9), Row(-9.15, 1.0, 1.0))

    def nose(band, face):
        if band == 1 and face > 2:
            return BLACK
        return YELLOW if band in (0, 1, 2) and face > 1 else None
    first = Body(half, colours, (*cab, Row(-3.45)), ends=(YELLOW, DARK))
    kit.hull(p, first, nose)
    last = Body(half, colours, tuple(Row(-r.y, r.wide, r.tall) for r in first.rows[::-1]), ends=(DARK, YELLOW))
    kit.hull(p, last, lambda band, face: nose(3 - band, face))
    kit.hull(p, Body(half, colours, (Row(-3.05), Row(3.05)), ends=(DARK, DARK)))
    tram_ends(p)
    tram_sides(p, first)
    lib.block(p, ROOF, (-0.8, -2.6, 2.9), (0.8, 2.6, 3.3), 0.1)
    pantograph(p, 0.4)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
