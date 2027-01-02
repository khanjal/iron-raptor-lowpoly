"""A neon future on rails: an elevated car, a fast train that glides over its track, and a street tram without a wire.

Run:  blender --python art/scripts/rails_neon.py
Sizes and parts are in docs/assets/briefs/trains.md; the shapes come from rail_kit.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rail_kit as kit
from rail_kit import AMBER, BLACK, DARK, GLOW_RED, SIDES, WARM, WHITE, Body, Row, lib

PIECES, piece = lib.registry()
CYAN, VIOLET, SHELL, SKIRT = "glow_cyan", "glow_violet", "office_dark", "metal_dark"


def light_bar(p, y, half, z, way, colour=WARM):
    """One line of light across an end."""
    lib.block(p, colour, (-half, min(y - way * 0.2, y + way * 0.025), z - 0.035), (half, max(y - way * 0.2, y + way * 0.025), z + 0.035))


def car_visor(band, face):
    """The dark glass round the front of the elevated car."""
    if band < 2:
        return BLACK if band == 1 and face > 4 else SHELL if face > 2 else None
    return BLACK if band == 2 and face in (4, 5) else None


@piece("ElevatedCarNeon")
def elevated_car():
    """A dark elevated car with a glass visor in front, one band of windows and a line of light round its doors."""
    p = lib.Prop("GV_ElevatedCar_Neon_01")
    half = ((1.2, 0.42), (1.36, 0.95), (1.42, 1.66), (1.42, 1.72), (1.42, 1.85), (1.42, 2.84), (1.3, 3.2), (1.24, 3.26), (0.8, 3.5), (0.3, 3.56))
    rows = (Row(-7.3, 0.66, 0.42), Row(-7.1, 0.82, 0.56), Row(-6.45, 0.95, 0.86), Row(-5.9, 1.0, 1.0), Row(7.1), Row(7.3, 0.94, 0.99))
    body = Body(half, (SKIRT, SHELL, CYAN, SHELL, BLACK, SHELL, VIOLET, SHELL, SHELL, SHELL), rows, under=SKIRT, ends=(SHELL, None))
    kit.hull(p, body, car_visor)
    light_bar(p, -7.3, 0.8, 1.32, -1)
    light_bar(p, 7.3, 1.1, 1.4, 1, GLOW_RED)
    for flank in kit.flanks(p, body, 7.3):
        for y in (-3.05, 3.05):
            flank.leaf(CYAN, y - 0.79, y + 0.79, (1.05, 2.84), 0.008, 0.0)
            flank.door(SHELL, y, 1.4, (1.1, 2.76), (1.9, 2.64))
        for a, b, count in ((-5.8, -4.0, 1), (-2.1, 2.1, 2), (4.0, 6.9, 1)):
            flank.windows(a, b, count, 0.12, (1.95, 2.74))
    for way in SIDES:
        kit.bogie(p, way * 5.13, 1.98, 0.33, 0.5)
        kit.coupler(p, way * 7.3, way, 0.7)
    for y in (-3.2, 3.2):
        lib.block(p, SKIRT, (-0.7, y - 1.5, 3.4), (0.7, y + 1.5, 3.72), 0.1)
    return p


# ===== The gliding train ==========================================================================================

LONG = 12.0
GLIDE = ((1.15, 0.14), (1.55, 0.36), (1.65, 0.95), (1.65, 1.02), (1.65, 1.85), (1.65, 2.62), (1.38, 3.2), (0.6, 3.5))
GLIDE_PAINT = (SKIRT, WHITE, CYAN, WHITE, BLACK, WHITE, WHITE, WHITE)
REAR = (Row(LONG - 0.15), Row(LONG, 0.96, 0.985))


def magnets(p, y0, y1):
    """What carries it: two rails of magnets under the floor, lit along their inner edges."""
    for side in SIDES:
        x = sorted((side * 0.58, side * 0.9))
        lib.block(p, DARK, (x[0], y0, 0.05), (x[1], y1, 0.16))
        x = sorted((side * 0.5, side * 0.58))
        lib.block(p, CYAN, (x[0], y0 + 0.1, 0.08), (x[1], y1 - 0.1, 0.16))


@piece("GliderNeon")
def glider():
    """The first car of a fast white train: a long low nose with the windshield in it, small windows, a line of light."""
    p = lib.Prop("GV_Glider_Neon_01")
    rows = (Row(-LONG, 0.3, 0.12), Row(-11.75, 0.5, 0.2), Row(-10.9, 0.74, 0.34), Row(-9.6, 0.9, 0.52), Row(-8.3, 0.97, 0.74), Row(-6.8, 1.0, 0.93), Row(-5.4, 1.0, 1.0), *REAR)
    body = Body(GLIDE, GLIDE_PAINT, rows, under=SKIRT, ends=(WHITE, WHITE))

    def nose(band, face):
        if band == 3 and face > 3:
            return BLACK
        return WHITE if band < 4 and face == 4 else None
    kit.hull(p, body, nose)
    light_bar(p, -LONG, 0.4, 0.38, -1)
    magnets(p, -9.0, LONG - 0.2)
    for flank in kit.flanks(p, body, LONG):
        flank.windows(-4.9, 9.3, 9, 0.5, (1.98, 2.5))
        flank.door(WHITE, 10.3, 1.0, (0.45, 2.6), (1.5, 2.45), leaves=1)
    kit.gangway(p, LONG, 1, 0.7, 0.5, 2.9, 0.14)
    for side in SIDES:
        x = sorted((side * 1.0, side * 1.45))
        lib.block(p, GLOW_RED, (x[0], LONG - 0.1, 1.15), (x[1], LONG + 0.03, 1.22))
    return p


@piece("GliderCoachNeon")
def glider_coach():
    """The car in the middle of the same train."""
    p = lib.Prop("GV_Glider_Neon_02")
    body = Body(GLIDE, GLIDE_PAINT, (Row(-LONG, 0.96, 0.985), Row(0.15 - LONG), *REAR), under=SKIRT, ends=(WHITE, WHITE))
    kit.hull(p, body)
    magnets(p, 0.2 - LONG, LONG - 0.2)
    for flank in kit.flanks(p, body, LONG):
        flank.windows(-9.3, 9.3, 12, 0.5, (1.98, 2.5))
        for y in (-10.3, 10.3):
            flank.door(WHITE, y, 1.0, (0.45, 2.6), (1.5, 2.45), leaves=1)
    for way in SIDES:
        kit.gangway(p, way * LONG, way, 0.7, 0.5, 2.9, 0.14)
    return p


# ===== The street tram ============================================================================================

@piece("TramNeon")
def tram():
    """A short dark street tram with glass all round, doors on both sides and light along its edges; it needs no wire."""
    p = lib.Prop("GV_Tram_Neon_01")
    half = ((1.1, 0.16), (1.22, 0.32), (1.25, 0.72), (1.25, 0.78), (1.25, 0.95), (1.25, 2.5), (1.15, 2.74), (1.08, 2.8), (0.5, 2.98))
    nose = (Row(-6.5, 0.62, 0.24), Row(-6.38, 0.76, 0.33), Row(-5.75, 0.95, 0.88), Row(-5.3, 1.0, 1.0))
    body = Body(half, (SKIRT, SHELL, CYAN, SHELL, BLACK, SHELL, VIOLET, SHELL, SHELL), kit.mirrored(nose), under=SKIRT, ends=(SHELL, SHELL))

    def visor(band, face):
        band = min(band, 6 - band)
        if band == 1 and face > 3:
            return BLACK
        return SHELL if band == 0 and face > 1 else None
    kit.hull(p, body, visor)
    for way, colour in ((-1, WARM), (1, GLOW_RED)):
        light_bar(p, way * 6.48, 0.7, 0.72, way, colour)
        kit.bogie(p, way * 3.9, 1.7, 0.29, 0.34, frame=False)
        lib.block(p, AMBER, (-0.5, min(way * 5.45, way * 5.62), 2.62), (0.5, max(way * 5.45, way * 5.62), 2.84))
    for flank in kit.flanks(p, body, 6.5):
        for y in (-2.1, 2.1):
            flank.leaf(CYAN, y - 0.74, y + 0.74, (0.3, 2.5), 0.008, 0.0)
            flank.door(SHELL, y, 1.3, (0.36, 2.44), (0.95, 2.32))
        flank.window(-1.25, 1.25, (1.05, 2.4))
        for a, b in ((-5.2, -2.95), (2.95, 5.2)):
            flank.window(a, b, (1.05, 2.4))
    lib.block(p, SKIRT, (-0.7, -2.4, 2.85), (0.7, 2.4, 3.14), 0.1)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
