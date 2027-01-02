"""The 1950s on rails: an elevated city car, a streetcar, a diesel engine with a round nose and the steel coach behind it.

Run:  blender --python art/scripts/rails_fifties.py
Sizes and parts are in docs/assets/briefs/trains.md; the shapes come from rail_kit.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rail_kit as kit
from rail_kit import AMBER, BLACK, CREAM, DARK, GLOW_RED, SIDES, STEEL, WARM, WIRE, Body, Row, lib

PIECES, piece = lib.registry()
GREEN, ORANGE, ROOF = "fabric_green", "basket_orange", "fabric_grey"
RED, MAROON = "barn_red", "book_red"


# ===== The elevated car ===========================================================================================

def city_front(p, half, y, way):
    """An end of the city car: a door with a pane between two windows; in front lamps and a lit sign, behind two red lamps."""
    wall = (kit.front if way < 0 else kit.back)(p, half, y)
    wall.slab(GREEN, (half - 0.34, half + 0.34), (1.0, 2.8), 0.03)
    for a, b, v in ((half - 0.22, half + 0.22, 1.95), (half - 0.93, half - 0.44, 2.0), (half + 0.44, half + 0.93, 2.0)):
        kit.collared(wall, (a, b), (v, 2.68), 0.045, 0.03 if v < 2.0 else 0.0)
    wall.slab(BLACK, (half - 0.5, half + 0.5), (2.9, 3.12), 0.03)
    wall.slab(AMBER, (half - 0.44, half + 0.44), (2.94, 3.08), 0.042, 0.03)
    for side in SIDES:
        kit.round_lamp(p, y, side * 0.68, 1.5, 0.11, way, WARM if way < 0 else GLOW_RED)


@piece("ElevatedCarFifties")
def elevated_car():
    """A green and cream elevated car with a cab in front, folding doors at the quarter points and pairs of sash windows."""
    p = lib.Prop("GV_ElevatedCar_Fifties_01")
    half = ((1.3, 0.98), (1.32, 1.1), (1.42, 1.84), (1.42, 1.93), (1.42, 2.84), (1.3, 3.24), (0.9, 3.48), (0.3, 3.55))
    rows = kit.mirrored((Row(-7.3, 0.74), Row(-7.12, 0.9), Row(-6.7, 1.0)))
    body = Body(half, (GREEN, GREEN, ORANGE, CREAM, CREAM, ROOF, ROOF, ROOF), rows)

    def lower(band, face):
        return GREEN if band in (0, 4) and face == 2 else None
    kit.hull(p, body, lower)
    for flank in kit.flanks(p, body, 7.3):
        for y in (-3.66, 3.66):
            flank.door(GREEN, y, 1.24, (1.1, 2.82), (1.98, 2.66))
            flank.box(WARM, y - 0.1, y + 0.1, (2.88, 2.94), 0.03)
        flank.windows(-2.9, 2.9, 5, 0.22, (2.02, 2.7))
        for a, b in ((-6.62, -4.42), (4.42, 6.62)):
            flank.windows(a, b, 2, 0.22, (2.02, 2.7))
    for way in SIDES:
        city_front(p, 1.42 * 0.74, way * 7.3, way)
        kit.coupler(p, way * 7.3, way, 0.7, floor=0.98)
        kit.bogie(p, way * 5.13, 1.98, 0.33, 0.99)
        for y in (1.1, 3.3, 5.5):                                            # ventilators
            lib.block(p, ROOF, (-0.24, way * y - 0.3, 3.5), (0.24, way * y + 0.3, 3.68), 0.06)
    lib.block(p, DARK, (-1.0, -2.9, 0.45), (1.0, 2.9, 0.99))
    return p


# ===== The streetcar ==============================================================================================

def trolley_pole(p):
    """A pole that leans back from its swivel on the roof up to the wire, a wheel at its end."""
    lib.block(p, DARK, (-0.3, 0.1, 2.95), (0.3, 1.5, 3.1))
    lib.pin(p, DARK, (0.0, 0.8), 0.14, 3.05, 3.24)
    lib.rod(p, DARK, (0.0, 0.8, 3.18), (0.0, 5.9, WIRE - 0.04), 0.03, n=4)
    lib.block(p, STEEL, (-0.03, 5.78, WIRE - 0.09), (0.03, 6.0, WIRE))


def street_front(p, y, way):
    """The round ends of the streetcar: a divided windshield or a back window, one lamp in front, two red ones behind."""
    half = 1.27 * 0.62
    wall = (kit.front if way < 0 else kit.back)(p, half, y)
    for a, b in ((0.04, half - 0.03), (half + 0.03, 2 * half - 0.04)) if way < 0 else ((0.1, 2 * half - 0.1),):
        kit.collared(wall, (a, b), (1.46, 2.22), 0.02, 0.0)
    if way < 0:
        wall.slab(AMBER, (half - 0.5, half + 0.5), (2.36, 2.56), 0.03)
        kit.round_lamp(p, y, 0.0, 0.98, 0.14, way)
    for side in SIDES:
        x = sorted((side * 0.52, side * 0.68))
        lib.block(p, WARM if way < 0 else GLOW_RED, (x[0], min(y, y + way * 0.04), 0.86), (x[1], max(y, y + way * 0.04), 0.98))
    lib.block(p, STEEL, (-0.72, min(y - way * 0.1, y + way * 0.1), 0.42), (0.72, max(y - way * 0.1, y + way * 0.1), 0.56))


@piece("StreetcarFifties")
def streetcar():
    """A streamlined red and cream streetcar: round ends, a row of small windows over the large ones, two doors on the right, a pole to the wire."""
    p = lib.Prop("GV_Streetcar_Fifties_01")
    half = ((1.2, 0.34), (1.27, 0.5), (1.27, 1.26), (1.27, 1.38), (1.27, 2.27), (1.27, 2.62), (1.05, 2.9), (0.4, 3.02))
    rows = kit.mirrored((Row(-7.07, 0.62), Row(-6.88, 0.8), Row(-6.35, 0.96), Row(-5.9, 1.0)))
    body = Body(half, (RED, RED, CREAM, CREAM, CREAM, CREAM, ROOF, ROOF), rows)
    last = len(rows) - 2

    def glazed(band, face):
        if face == 3 and band in (0, 1, last - 1, last):
            return BLACK
        return None
    kit.hull(p, body, glazed)
    right, left = kit.flanks(p, body, 7.07)[::-1]
    for y in (-5.2, 0.55):
        right.door(RED, y, 1.1, (0.42, 2.27), (1.0, 2.1))
    for flank, runs in ((right, ((-4.5, -0.15, 5), (1.25, 5.85, 5))), (left, ((-5.8, 5.8, 13),))):
        for a, b, count in runs:
            flank.windows(a, b, count, 0.12, (1.48, 2.18))
            flank.windows(a, b, count, 0.2, (2.34, 2.54))
    for way in SIDES:
        street_front(p, way * 7.07, way)
        kit.bogie(p, way * 3.45, 1.83, 0.33, 0.5, frame=False)
    trolley_pole(p)
    return p


# ===== The long-distance train ====================================================================================

NOSE = (Row(-7.62, 0.6, 0.42), Row(-7.42, 0.82, 0.5), Row(-7.0, 0.95, 0.535), Row(-6.2, 1.0, 0.545), Row(-5.95, 1.0, 0.70), Row(-5.5, 0.985, 0.93), Row(-5.2, 1.0, 1.0))
SHIELD = 4                                                                   # the band of the nose that is the windshield


def engine_sides(p, body):
    """Cab windows and door, portholes, air openings and the bright grille along the top."""
    for flank in kit.flanks(p, body, 7.62):
        flank.window(-5.1, -4.45, (2.72, 3.3))
        flank.door(MAROON, -3.95, 0.62, (1.0, 3.3), (2.6, 3.15), leaves=1)
        flank.panel(STEEL, -3.3, 6.3, (3.04, 3.33), 0.02)
        for k in range(4):
            flank.panel(BLACK, -1.95 + k * 1.05, -1.1 + k * 1.05, (2.3, 2.86))
        for y in (-2.7, 2.75, 4.6):
            x = sorted((flank.way * 1.5, flank.way * 1.59))
            lib.lathe(p, STEEL, [(x[0], 0.31), (x[1], 0.31)], centre=(y, 2.58), axis="x", n=12)
            x = sorted((flank.way * 1.55, flank.way * 1.605))
            lib.lathe(p, BLACK, [(x[0], 0.24), (x[1], 0.24)], centre=(y, 2.58), axis="x", n=12)
        flank.door(MAROON, 6.75, 0.6, (1.0, 3.3), (2.6, 3.15), leaves=1)
        for y in (-3.95, 6.75):                                              # steps under the doors, and the rails beside them
            for z in (0.42, 0.68):
                x = sorted((flank.way * 1.2, flank.way * 1.54))
                lib.block(p, STEEL, (x[0], y - 0.26, z), (x[1], y + 0.26, z + 0.05))
            for d in (-0.3, 0.26):
                x = sorted((flank.way * 1.3, flank.way * 1.35))
                lib.block(p, DARK, (x[0], y + d, 0.42), (x[1], y + d + 0.04, 0.85))


def windshield_posts(p, body):
    """Three posts that divide the windshield into four panes."""
    low, high = (body.height(4.27, NOSE[SHIELD + k].tall) for k in (0, 1))
    lib.rod(p, MAROON, (0.0, NOSE[SHIELD].y, low), (0.0, NOSE[SHIELD + 1].y, high), 0.05, n=4)
    for side in SIDES:
        x = [body.half[6][0] * side * NOSE[SHIELD + k].wide * 1.3 for k in (0, 1)]
        low, high = (body.height(4.09, NOSE[SHIELD + k].tall) for k in (0, 1))
        lib.rod(p, MAROON, (x[0], NOSE[SHIELD].y, low), (x[1], NOSE[SHIELD + 1].y, high), 0.05, n=4)


def roof_gear(p):
    """Fans, exhausts and two horns."""
    for k in range(4):
        kit.fan(p, 1.0 + 1.25 * k, 4.26, 0.5)
    for y in (-2.2, -0.6):
        lib.block(p, DARK, (-0.2, y - 0.32, 4.2), (0.2, y + 0.32, 4.4))
    for x in (-0.55, 0.55):
        lib.lathe(p, STEEL, [(-5.05, 0.11), (-4.75, 0.05), (-4.4, 0.05)], centre=(x, 4.36), axis="y", n=6)
        lib.block(p, STEEL, (x - 0.04, -4.7, 4.1), (x + 0.04, -4.6, 4.36))


@piece("StreamlinerFifties")
def engine():
    """A diesel engine with a round nose, a divided windshield, portholes and four fans on the roof."""
    p = lib.Prop("GV_Streamliner_Fifties_01")
    half = ((1.5, 0.8), (1.56, 0.95), (1.56, 1.72), (1.56, 2.06), (1.56, 3.36), (1.36, 3.84), (0.8, 4.18), (0.3, 4.27))
    body = Body(half, (MAROON, MAROON, CREAM, MAROON, MAROON, ROOF, ROOF, ROOF), (*NOSE, Row(7.5), Row(7.62, 0.96, 0.98)), ends=((MAROON, MAROON, CREAM, *(MAROON,) * 5), MAROON))

    def nose(band, face):
        if band == SHIELD and face > 3:
            return BLACK
        return MAROON if band <= SHIELD + 1 and face > 3 else None
    kit.hull(p, body, nose)
    windshield_posts(p, body)
    kit.round_lamp(p, -7.66, 0.0, 1.72, 0.17)
    kit.round_lamp(p, -5.42, 0.0, 4.08, 0.13)
    engine_sides(p, body)
    lib.block(p, DARK, (-1.15, -7.72, 0.24), (1.15, -7.3, 0.86))             # the plate that pushes things off the track
    for way in SIDES:
        kit.coupler(p, way * 7.66, way, 0.75)
        kit.bogie(p, way * 4.57, 2.74, 0.51, 0.82)
    kit.gangway(p, 7.62, 1, 0.5, 1.0, 3.2)
    for side in SIDES:
        x = sorted((side * 1.08, side * 1.22))
        lib.block(p, GLOW_RED, (x[0], 7.6, 2.9), (x[1], 7.67, 3.04))
    lib.block(p, DARK, (-1.25, -2.5, 0.3), (1.25, 2.5, 0.82), 0.08)
    roof_gear(p)
    return p


@piece("StreamlinerCoachFifties")
def coach():
    """A stainless-steel coach with ribs along its lower sides, wide windows and a red band over them."""
    p = lib.Prop("GV_StreamlinerCoach_Fifties_01")
    ribs = tuple(q for k in range(5) for q in ((1.5, 1.24 + 0.14 * k), (1.475, 1.31 + 0.14 * k)))
    half = ((1.42, 1.0), (1.5, 1.14), *ribs, (1.5, 1.94), (1.5, 2.86), (1.5, 3.12), (1.3, 3.6), (0.75, 3.9), (0.25, 3.98))
    n = len(ribs)
    colours = (STEEL,) * (n + 3) + (MAROON,) + (STEEL,) * 4
    body = Body(half, colours, (Row(-12.8, 0.97), Row(-12.7), Row(12.7), Row(12.8, 0.97)))
    kit.hull(p, body)
    for flank in kit.flanks(p, body, 12.8):
        flank.windows(-10.9, 9.9, 11, 0.42, (2.05, 2.78))
        flank.door(STEEL, 11.6, 0.8, (1.06, 3.06), (2.1, 2.9), leaves=1)
        for z in (0.45, 0.72):
            x = sorted((flank.way * 1.1, flank.way * 1.46))
            lib.block(p, DARK, (x[0], 11.25, z), (x[1], 11.95, z + 0.05))
        for y in (11.25, 11.89):
            x = sorted((flank.way * 1.15, flank.way * 1.2))
            lib.block(p, DARK, (x[0], y, 0.45), (x[1], y + 0.06, 1.05))
    for way in SIDES:
        kit.gangway(p, way * 12.8, way, 0.62, 1.05, 3.4, 0.15)
        kit.coupler(p, way * 12.75, way, 0.75, floor=1.0)
        kit.bogie(p, way * 9.07, 2.6, 0.46, 1.02)
        for side in SIDES:
            x = sorted((side * 1.16, side * 1.3))
            lib.block(p, GLOW_RED, (x[0], min(way * 12.75, way * 12.84), 2.9), (x[1], max(way * 12.75, way * 12.84), 3.04))
    for a, b, low in ((-5.6, -2.2, 0.5), (-1.2, 1.4, 0.4), (2.6, 5.4, 0.55)):
        lib.block(p, DARK, (-1.2, a, low), (1.2, b, 1.02))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
