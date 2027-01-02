"""Farm, dock and boat-ramp vehicles of a neon future, none with a driver: a field robot that sows, a harvester on tracks, a flat container carrier
and a boat on a hovering trailer (docs/assets/briefs/work-vehicles.md).

Run through tools/build_site_assets.py, group "work_neon". Own designs. The front faces -Y.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import work_kit as kit
from work_kit import BLACK, CHROME, LAMP, REAR, SIDES, STEEL, WHITE, block, field_wheel, lib, picture, rod, strip, sweep, wheel

PIECES, piece = lib.registry()
CYAN, VIOLET, DARK, ORANGE, TEAL, NAVY = "glow_cyan", "glow_violet", "office_dark", "basket_orange", "trailer_teal", "navy"


def _eye(p, x, y, z):
    """What a machine without a driver sees with: a short post with a dark drum and a ring of light."""
    rod(p, STEEL, (x, y, z), (x, y, z + 0.16), 0.040, n=6)
    lib.lathe(p, BLACK, [(z + 0.14, 0.09), (z + 0.17, 0.12), (z + 0.30, 0.12), (z + 0.34, 0.06)], centre=(x, y), n=10)
    lib.lathe(p, CYAN, [(z + 0.215, 0.126), (z + 0.245, 0.126)], centre=(x, y), n=10)


def _shell(p, colour, rows):
    """A body with broad chamfers. rows = (y, half-width, low, high, chamfer)."""
    lib.skin(p, colour, [[(-w + c, y, lo), (w - c, y, lo), (w, y, lo + c), (w, y, hi - c), (w - c, y, hi), (-w + c, y, hi), (-w, y, hi - c), (-w, y, lo + c)] for y, w, lo, hi, c in rows])


def _line(p, colour, x, rows, size=0.030):
    """A line of light along both sides through (y, z) points, half sunk in the body."""
    for s in SIDES:
        sweep(p, colour, [(s * x, y, z) for y, z in rows], size, n=4)


# ===== Field robot ==================================================================================================
@piece("NeonFieldRobot")
def field_robot():
    """A tractor with no cab at all: four equal wheels, a low battery body, and a machine behind it that sows eight rows."""
    p = lib.Prop("GV_FieldRobot_Neon_01")
    _shell(p, ORANGE, [(-1.95, 0.36, 0.86, 1.24, 0.08), (-1.72, 0.52, 0.72, 1.46, 0.12), (-0.50, 0.56, 0.66, 1.66, 0.14), (0.90, 0.56, 0.66, 1.66, 0.14), (1.50, 0.50, 0.74, 1.50, 0.12)])
    picture(p, ORANGE, BLACK, strip(-0.45, 0.95, 0.98, 1.30))
    _line(p, CYAN, 0.565, [(-0.48, 1.42), (0.92, 1.42)], 0.024)
    block(p, CYAN, (-0.28, -1.97, 1.10), (0.28, -1.92, 1.14))
    _eye(p, 0.0, -0.10, 1.64)
    for y in (-1.10, 0.90):
        rod(p, STEEL, (-0.95, y, 0.66), (0.95, y, 0.66), 0.10, n=8)
        block(p, STEEL, (-0.22, y - 0.20, 0.52), (0.22, y + 0.20, 0.80), cut=0.03)
        for s in SIDES:
            field_wheel(p, (s * 1.02, y, 0.66), 0.66, 0.42, WHITE, lugs=11)
    for s in SIDES:
        p.box(LAMP, (s * 0.24, -1.955, 0.98), (0.16, 0.05, 0.07))
        rod(p, STEEL, (s * 0.34, 1.40, 0.90), (s * 0.50, 2.24, 0.72), 0.045, n=5)
    rod(p, STEEL, (0.0, 1.42, 1.34), (0.0, 2.24, 1.06), 0.040, n=5)
    block(p, STEEL, (-1.90, 2.18, 0.62), (1.90, 2.34, 0.78))                       # the sowing machine
    block(p, STEEL, (-0.10, 2.18, 0.70), (0.10, 2.30, 1.14))
    lib.prism(p, ORANGE, [(2.30, 0.96), (2.16, 1.52), (2.86, 1.52), (2.66, 0.96)], -1.80, 1.80, bevel=0.03, plane="x")
    block(p, DARK, (-1.76, 2.20, 1.50), (1.76, 2.82, 1.56), cut=0.03)
    block(p, CYAN, (-1.60, 2.79, 1.33), (1.60, 2.83, 1.36))
    for s in SIDES:
        block(p, STEEL, (s * 1.20 - 0.05, 2.24, 0.70), (s * 1.20 + 0.05, 2.50, 1.02))
        p.box(REAR, (s * 1.66, 2.765, 1.22), (0.18, 0.07, 0.07))
    for k in range(8):
        x = -1.75 + 0.50 * k
        rod(p, STEEL, (x, 2.28, 0.66), (x, 2.56, 0.20), 0.030, n=4)
        lib.lathe(p, CHROME, [(x - 0.012, 0.17), (x + 0.012, 0.17)], centre=(2.56, 0.185), axis="x", n=10)
        rod(p, BLACK, (x + 0.05, 2.46, 0.98), (x + 0.05, 2.56, 0.20), 0.022, n=4)
    return p


# ===== Harvester ====================================================================================================
def _pod(p, x, y, long, tall, width):
    """A track: a belt with lugs around three rollers, as a flat-footed triangle, with its rollers on both sides."""
    foot = [(-long, 0.16), (-long + 0.16, 0.0), (long - 0.16, 0.0), (long, 0.16), (long - 0.06, 0.34), (0.26, tall), (-0.26, tall), (-long + 0.06, 0.34)]
    lib.prism(p, BLACK, [(y + a, b) for a, b in foot], x - width / 2, x + width / 2, bevel=0.03, plane="x")
    lib.prism(p, DARK, [(y - long + 0.22, 0.10), (y + long - 0.22, 0.10), (y + long - 0.20, 0.34), (y + 0.20, tall - 0.10), (y - 0.20, tall - 0.10), (y - long + 0.20, 0.34)], x - width / 2 - 0.008, x + width / 2 + 0.008, plane="x")
    for a, b, r in ((-long + 0.24, 0.25, 0.17), (long - 0.24, 0.25, 0.17), (0.0, tall - 0.30, 0.22), (0.0, 0.20, 0.12)):
        lib.lathe(p, STEEL, [(x - width / 2 - 0.03, r * 0.6), (x - width / 2 - 0.01, r), (x + width / 2 + 0.01, r), (x + width / 2 + 0.03, r * 0.6)], centre=(y + a, b), axis="x", n=10)
    for k in range(int(long * 7)):
        v = -long + 0.22 + 2 * (long - 0.22) * k / (int(long * 7) - 1)
        block(p, BLACK, (x - width / 2 + 0.02, y + v - 0.03, 0.0), (x + width / 2 - 0.02, y + v + 0.03, 0.05))


@piece("NeonHarvester")
def harvester():
    """A harvester without a cab, on four tracks, its head lit by a line of light, grain in an open tank."""
    p = lib.Prop("GV_Harvester_Neon_01")
    _shell(p, WHITE, [(-2.30, 0.80, 1.30, 2.10, 0.14), (-1.80, 1.22, 1.20, 2.54, 0.22), (2.60, 1.34, 1.20, 2.74, 0.24), (3.50, 1.20, 1.30, 2.50, 0.22), (3.90, 0.84, 1.44, 2.10, 0.16)])
    picture(p, WHITE, TEAL, [(-1.60, 1.60), (-1.30, 1.90), (3.00, 1.90), (2.70, 1.60)])
    _line(p, CYAN, 1.30, [(-1.00, 2.12), (2.40, 2.12)], 0.060)
    block(p, CYAN, (-0.62, -2.33, 1.78), (0.62, -2.27, 1.83))
    for x, y, long, tall, width in ((1.34, -0.75, 1.02, 1.17, 0.62), (1.22, 2.55, 0.78, 1.10, 0.50)):
        for s in SIDES:
            _pod(p, s * x, y, long, tall, width)
        rod(p, STEEL, (-x, y, tall - 0.30), (x, y, tall - 0.30), 0.12, n=8)
        block(p, STEEL, (-0.55, y - 0.30, tall - 0.48), (0.55, y + 0.30, 1.36), cut=0.04)
    kit.tank(p, WHITE, 0.92, (-1.00, 1.50), (2.60, 3.14), 0.16, 0.18)
    _eye(p, 0.0, -1.55, 2.50)
    _eye(p, 0.0, 3.10, 2.52)
    lib.skin(p, DARK, [[(-0.62, y, lo), (0.62, y, lo), (0.62, y, hi), (-0.62, y, hi)] for y, lo, hi in ((-2.00, 1.24, 1.86), (-3.42, 0.34, 0.90))])
    sweep(p, WHITE, [(1.10, 2.20, 2.50), (1.34, 2.20, 2.90), (1.38, 1.80, 3.02), (1.38, -1.60, 3.02)], 0.14, n=8)
    rod(p, STEEL, (1.10, -0.80, 2.44), (1.38, -0.80, 2.94), 0.045, n=5)
    kit.header(p, DARK, 4.30, -3.36, deep=1.15, tall=1.02)
    block(p, CYAN, (-4.20, -3.40, 1.00), (4.20, -3.33, 1.06))
    kit.reel(p, 4.18, (-4.52, 1.12), 0.50, STEEL, WHITE, (-3.44, 0.94), bats=5)
    for s in SIDES:
        p.box(LAMP, (s * 0.60, -2.29, 1.60), (0.22, 0.08, 0.10))
        p.box(REAR, (s * 0.62, 3.89, 1.84), (0.26, 0.06, 0.10))
    return p


# ===== Container carrier ============================================================================================
@piece("NeonContainerCarrier")
def container_carrier():
    """A flat carrier that drives containers about a port by itself, the same at both ends, with a long container on it."""
    p = lib.Prop("GV_ContainerCarrier_Neon_01")
    lib.prism(p, DARK, [(-7.40, 0.62), (-7.20, 0.98), (-6.55, 1.24), (6.55, 1.24), (7.20, 0.98), (7.40, 0.62), (7.30, 0.42), (-7.30, 0.42)], -1.02, 1.02, bevel=0.05, plane="x")
    block(p, DARK, (-1.40, -6.60, 1.03), (1.40, 6.60, 1.235))                      # the deck over the wheels, and a nose at each end
    for end in SIDES:
        lib.prism(p, DARK, [(end * 6.46, 0.43), (end * 7.28, 0.43), (end * 7.385, 0.62), (end * 7.19, 0.97), (end * 6.55, 1.23), (end * 6.46, 1.23)], -1.40, 1.40, bevel=0.04, plane="x")
    for s in SIDES:
        block(p, DARK, (s * 1.25 - 0.25, -3.70, 0.44), (s * 1.25 + 0.25, 3.70, 1.20), cut=0.03)                       # boxes between the wheels
        sweep(p, CYAN, [(s * 1.51, -3.45, 0.86), (s * 1.51, 3.45, 0.86)], 0.030, n=4)
        for y in (-5.90, -4.30, 4.30, 5.90):
            wheel(p, (s * 1.28, y, 0.50), 0.50, 0.44, STEEL, n=16)
            rod(p, CYAN, (s * 1.45, y, 0.50), (s * 1.515, y, 0.50), 0.085, n=8)
        for end in (-1, 1):
            _eye(p, s * 1.18, end * 6.90, 1.06)
            block(p, ORANGE, (s * 1.20 - 0.13, end * 6.02 - 0.15, 1.22), (s * 1.20 + 0.13, end * 6.02 + 0.15, 1.27))
            p.box(LAMP if end < 0 else REAR, (s * 0.90, end * 7.37, 0.66), (0.40, 0.08, 0.08))
    for y in (-5.90, -4.30, 4.30, 5.90):
        rod(p, STEEL, (-1.28, y, 0.50), (1.28, y, 0.50), 0.10, n=6)
    for end in SIDES:
        block(p, ORANGE, (-1.20, end * 7.42 - 0.07, 0.44), (1.20, end * 7.42 + 0.07, 0.58), cut=0.03)                  # bumpers
    kit.container(p, TEAL, (0.0, 0.0, 1.26), (6.095, 1.22), 2.59, ribs=16)
    return p


# ===== Boat on a hovering trailer ===================================================================================
def _pads(p):
    """The trailer: a frame like one with wheels, and a lift pad on a short arm where each wheel would be."""
    for s in SIDES:
        sweep(p, DARK, [(s * 0.05, -3.10, 0.52), (s * 0.62, -1.70, 0.52), (s * 0.62, 2.45, 0.52)], 0.070, n=4)
        rod(p, "fabric_grey", (s * 0.40, -1.30, 0.70), (s * 0.40, 2.30, 0.70), 0.060, n=4)
        for y in (-0.90, 1.80):
            rod(p, DARK, (s * 0.60, y, 0.52), (s * 1.16, y, 0.46), 0.060, n=5)
            rod(p, DARK, (s * 0.40, y, 0.50), (s * 0.40, y, 0.70), 0.035, n=4)
            lib.lathe(p, DARK, [(0.24, 0.20), (0.28, 0.36), (0.46, 0.36), (0.54, 0.22)], centre=(s * 1.16, y), n=14)
            lib.lathe(p, VIOLET, [(0.20, 0.15), (0.25, 0.30)], centre=(s * 1.16, y), n=14)
        p.box(REAR, (s * 0.86, 2.53, 0.54), (0.34, 0.05, 0.08))
    for y in (-1.70, -0.90, 1.80):
        rod(p, DARK, (-0.62, y, 0.52), (0.62, y, 0.52), 0.050, n=4)
    block(p, DARK, (-1.06, 2.42, 0.46), (1.06, 2.52, 0.62))
    block(p, CHROME, (-0.07, -3.36, 0.47), (0.07, -3.00, 0.58), cut=0.02)
    rod(p, DARK, (0.0, -2.62, 0.54), (0.0, -2.46, 1.00), 0.045, n=4)
    rod(p, DARK, (-0.26, -2.58, 0.52), (0.26, -2.58, 0.52), 0.045, n=4)
    rod(p, DARK, (0.0, -3.00, 0.52), (0.0, -3.00, 0.04), 0.030, n=5)
    block(p, DARK, (-0.11, -3.11, 0.0), (0.11, -2.89, 0.05))


@piece("NeonBoatTrailer")
def boat_trailer():
    """A narrow fast boat on a trailer with four lift pads in place of wheels."""
    p = lib.Prop("GV_BoatTrailer_Neon_01")
    _pads(p)
    rows = [(-2.45, 0.05, 1.18, 1.06, 0.98), (-1.70, 0.46, 1.26, 0.96, 0.78), (-0.70, 0.78, 1.30, 0.86, 0.69), (0.60, 0.88, 1.30, 0.82, 0.68), (2.00, 0.84, 1.28, 0.80, 0.68), (2.40, 0.80, 1.26, 0.80, 0.68)]
    kit.boat(p, (DARK, NAVY, DARK), rows, 0.84)
    kit.foredeck(p, NAVY, [(-2.36, 0.10, 1.18), *(r[:3] for r in rows[1:3]), (-0.20, 0.82, 1.30)])
    kit.foredeck(p, NAVY, [(1.55, 0.855, 1.285), *(r[:3] for r in rows[4:])])
    for s in SIDES:
        sweep(p, CYAN, [(s * (x + 0.004), y, z - 0.10) for y, x, z, *_ in rows], 0.022, n=4)
    lib.skin(p, "clear_white", [[(x, y + d, z) for x, y, z in ((-0.74, -0.26, 1.29), (0.0, -0.66, 1.33), (0.74, -0.26, 1.29), (0.58, 0.20, 1.60), (0.0, -0.06, 1.64), (-0.58, 0.20, 1.60))] for d in (0.0, 0.03)])
    for y in (0.56, 1.24):
        for s in SIDES:
            block(p, WHITE, (s * 0.38 - 0.25, y - 0.22, 0.82), (s * 0.38 + 0.25, y + 0.20, 1.04), cut=0.04)
            block(p, WHITE, (s * 0.38 - 0.25, y + 0.12, 1.00), (s * 0.38 + 0.25, y + 0.24, 1.46), cut=0.04)
    block(p, BLACK, (-0.60, -0.14, 1.06), (-0.16, -0.06, 1.24), cut=0.02)
    rod(p, STEEL, (-0.38, -0.10, 0.84), (-0.38, -0.10, 1.10), 0.030, n=5)
    for s in SIDES:                                                             # two water jets in the stern
        rod(p, STEEL, (s * 0.34, 2.34, 0.98), (s * 0.34, 2.60, 0.98), 0.13, n=10)
        rod(p, VIOLET, (s * 0.34, 2.59, 0.98), (s * 0.34, 2.62, 0.98), 0.09, n=10)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "vehicles")
