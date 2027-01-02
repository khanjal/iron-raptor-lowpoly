"""Aircraft of today: a business jet, a helicopter and a small plane, near and far (docs/assets/briefs/aircraft.md).

Run through tools/build_site_assets.py, group "aircraft_today". Own designs, no firm's colors or name. The front faces -Y."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from aircraft_kit import GLASS, bars, body, fin, lamps, line, pod, spun, wheel, windows, wing
from traffic_kit import SIDES, block, pair, picture, picture_front, rod, strip, sweep

PIECES, _piece = lib.registry()
WHITE, METAL, DARK, BLACK, BLUE, RED, ORANGE = "enamel_white", "metal_galv", "metal_dark", "black", "truck_blue", "barn_red", "basket_orange"


@pair(PIECES, "BusinessJet", "GV_BusinessJet")
def business_jet(p, far):
    """A business jet in flight: swept wings with tips turned up, two engines at the rear, the tailplane on top of the fin."""
    z = 0.94
    stations = [(-8.6, 0.06, 0.05, z - 0.20), (-8.1, 0.34, 0.28, z - 0.16), (-7.2, 0.62, 0.56, z - 0.08), (-6.5, 0.76, 0.76, z - 0.02), (-5.7, 0.86, 0.90, z), (-4.6, 0.90, 0.94, z),
                (3.2, 0.90, 0.94, z), (5.6, 0.62, 0.70, z + 0.20), (7.9, 0.14, 0.18, z + 0.50)]
    body(p, far, stations, lambda band, rise: WHITE if rise > -35 else BLUE, (WHITE, METAL))
    line(p, WHITE, BLUE, [(-7.6, z - 0.17, z - 0.11), (-5.0, z - 0.12, z), (3.6, z - 0.12, z), (7.4, z + 0.42, z + 0.50)])
    windows(p, far, WHITE, (-4.2, 2.3), (z + 0.16, z + 0.50), 8, 0.36)
    picture(p, WHITE, GLASS, [(-6.60, z + 0.20), (-5.75, z + 0.20), (-5.60, z + 0.56), (-6.10, z + 0.60)], outer=True)
    picture_front(p, WHITE, GLASS, [(-0.56, z + 0.26), (-0.03, z + 0.30), (-0.03, z + 0.66), (-0.44, z + 0.60)], 0.15)
    picture_front(p, WHITE, GLASS, [(0.56, z + 0.26), (0.03, z + 0.30), (0.03, z + 0.66), (0.44, z + 0.60)], 0.15)
    wing(p, far, METAL, [(0.4, -1.5, 0.30, 3.7, 0.36), (2.2, -0.3, 0.38, 2.5, 0.26), (6.9, 1.7, 0.60, 1.15, 0.12), (7.2, 2.1, 0.78, 0.85, 0.08), (7.35, 2.65, 1.55, 0.45, 0.05)])
    fin(p, far, BLUE, [(z + 0.55, 4.0, 3.7, 0.24), (3.95, 6.9, 1.7, 0.16)])
    wing(p, far, WHITE, [(0.0, 6.75, 3.98, 1.65, 0.14), (2.45, 7.65, 3.98, 0.75, 0.07)])
    for s in SIDES:
        pod(p, far, WHITE, s * 1.42, z + 0.52, [(3.0, 0.36), (3.25, 0.45), (4.6, 0.43), (5.7, 0.30)])
        pod(p, far, BLACK, s * 1.42, z + 0.52, [(2.98, 0.32), (3.3, 0.32)])
        pod(p, far, DARK, s * 1.42, z + 0.52, [(5.6, 0.25), (5.95, 0.20)], 8)
        lib.skin(p, WHITE, [[(s * x, y, h + d) for y, d in ((3.5, 0.0), (4.1, 0.08), (5.2, 0.0), (4.1, -0.08))] for x, h in ((0.45, z + 0.44), (1.2, z + 0.52))])
    lamps(p, 7.19, 2.02, 0.74, 0.07)
    if far:
        return p
    picture(p, WHITE, METAL, strip(-5.35, -5.32, z - 0.05, z + 0.70), outer=True)   # the door behind the flight deck
    picture(p, WHITE, METAL, strip(-4.62, -4.59, z - 0.05, z + 0.70), outer=True)
    for s in SIDES:
        rod(p, DARK, (s * 6.6, 2.75, 0.58), (s * 6.6, 3.05, 0.57), 0.012, n=3)
    p.box("label_red", (0, 0.4, z + 0.93), (0.10, 0.22, 0.08))
    return p


@pair(PIECES, "Helicopter", "GV_Helicopter")
def helicopter(p, far):
    """A light helicopter: a round glass front, a thin tail with its small rotor on the left, skids."""
    stations = [(-2.95, 0.16, 0.14, 1.10), (-2.70, 0.46, 0.42, 1.12), (-2.15, 0.70, 0.66, 1.22), (-1.35, 0.80, 0.80, 1.32), (0.2, 0.80, 0.82, 1.36), (1.0, 0.62, 0.66, 1.46), (1.9, 0.20, 0.24, 1.68), (5.6, 0.11, 0.12, 1.86)]
    body(p, far, stations, lambda band, rise: GLASS if band in (1, 2) and rise > -20 else RED, (RED, RED))
    for y0, y1 in ((-1.26, -0.52), (-0.38, 0.18)):                              # the doors' windows
        picture(p, RED, GLASS, [(y0, 1.34), (y1, 1.34), (y1, 1.92), (y0 + 0.06, 1.92)], outer=True)
    line(p, RED, WHITE, [(-1.34, 1.00, 1.20), (0.6, 1.04, 1.22), (1.9, 1.60, 1.70), (5.4, 1.82, 1.87)])
    block(p, RED, (-0.34, -0.75, 2.02), (0.34, 0.95, 2.42), cut=0.0 if far else 0.14)
    lib.lathe(p, DARK, [(2.38, 0.14), (2.98, 0.07)], centre=(0, 0.0), n=6)
    spun(p, far, "Rotor", (0, 0.0, 3.02), "z", (2, 5.05, 0.26, DARK, WHITE, 62, METAL, 0.13))
    fin(p, far, RED, [(1.10, 5.20, 0.45, 0.05), (1.86, 4.75, 0.75, 0.08), (2.72, 5.30, 0.42, 0.05)])
    wing(p, far, RED, [(0.0, 4.10, 1.80, 0.42, 0.05), (0.72, 4.20, 1.80, 0.30, 0.03)])
    rod(p, DARK, (0.05, 5.52, 1.86), (0.27, 5.52, 1.86), 0.05, n=5)
    spun(p, far, "RotorTail", (0.30, 5.52, 1.86), "x", (2, 0.74, 0.12, DARK, WHITE, 40, METAL, 0.06))
    for s in SIDES:
        sweep(p, DARK, [(s * 0.98, -2.15, 0.24), (s * 0.98, -1.85, 0.045), (s * 0.98, 1.35, 0.045)], 0.045, n=4)
        for y in (-1.15, 0.65):
            sweep(p, DARK, [(s * 0.34, y, 0.76), (s * 0.80, y, 0.46), (s * 0.98, y, 0.06)], 0.04, n=4)
        x = sorted((s * 0.90, s * 1.06))
        if not far:
            block(p, METAL, (x[0], -0.95, 0.07), (x[1], -0.45, 0.11))
    lamps(p, 0.71, 4.28, 1.80, 0.05)
    if far:
        return p
    for s in SIDES:                                                             # the frame between the front panes, and the doors' edges
        sweep(p, RED, [(0.03 * s, y, z) for y, z in ((-2.96, 1.24), (-2.70, 1.545), (-2.15, 1.885), (-1.35, 2.125))], 0.03, n=3)
    for y in (-0.47, 0.50):
        picture(p, RED, DARK, strip(y, y + 0.02, 0.84, 1.96), outer=True)
    p.box("label_red", (0, 1.15, 2.09), (0.08, 0.10, 0.10))
    rod(p, METAL, (0, 2.9, 1.60), (0, 2.9, 1.25), 0.012, n=3)
    return p


@pair(PIECES, "SmallPlane", "GV_SmallPlane")
def small_plane(p, far):
    """A four-seat plane with its wing on top, a strut on each side, three fixed wheels."""
    stations = [(-3.35, 0.36, 0.30, 1.20), (-2.9, 0.48, 0.40, 1.20), (-1.75, 0.54, 0.48, 1.24), (-1.05, 0.56, 0.66, 1.44), (-0.55, 0.56, 0.74, 1.52), (0.75, 0.56, 0.74, 1.52), (1.75, 0.38, 0.48, 1.50), (4.35, 0.06, 0.14, 1.56)]
    body(p, far, stations, lambda band, rise: GLASS if band == 2 and rise > 15 else WHITE, (DARK, WHITE), sides=8)
    line(p, WHITE, ORANGE, [(-3.34, 1.06, 1.26), (0.9, 1.10, 1.32), (4.2, 1.52, 1.60)])
    for a, b, c in ((-0.98, -0.02, -0.72), (0.08, 0.72, 0.08), (0.82, 1.42, 0.82)):
        picture(p, WHITE, GLASS, [(a, 1.48), (b, 1.48), (b - (0.20 if a > 0.5 else 0.0), 1.96), (c, 1.96)], outer=True)
    wing(p, far, WHITE, [(0.0, -0.95, 2.30, 1.62, 0.22), (2.6, -0.95, 2.33, 1.62, 0.20), (5.2, -0.72, 2.41, 1.12, 0.12), (5.48, -0.52, 2.42, 0.72, 0.06)])
    bars(p, WHITE, [((0.50, -0.50, 0.98), (2.55, -0.30, 2.28))], 0.05, far)
    wing(p, far, WHITE, [(0.0, 3.15, 1.62, 1.15, 0.10), (1.72, 3.40, 1.62, 0.80, 0.06)])
    fin(p, far, ORANGE, [(1.56, 2.35, 1.95, 0.10), (1.90, 3.10, 1.30, 0.10), (2.70, 3.72, 0.78, 0.06)])
    spun(p, far, "Prop", (0, -3.50, 1.20), "y", (2, 0.95, 0.16, DARK, WHITE, 70, WHITE, 0.17))
    for s in SIDES:
        rod(p, WHITE, (s * 0.30, 0.28, 1.05), (s * 1.15, 0.34, 0.24), 0.05, n=4)
        wheel(p, far, s * 1.20, 0.34, 0.22, 0.14)
    rod(p, METAL, (0, -2.6, 0.86), (0, -2.66, 0.20), 0.045, n=4)
    wheel(p, far, 0.0, -2.66, 0.19, 0.13)
    lamps(p, 5.48, -0.25, 2.42, 0.06)
    if far:
        return p
    for s in SIDES:                                                             # covers over the main wheels
        lib.skin(p, WHITE, [[(s * 1.20 + w * k, y, z) for k, z in ((-1, 0.24), (1, 0.24), (0.7, 0.24 + h), (-0.7, 0.24 + h))] for y, w, h in ((-0.10, 0.03, 0.05), (0.12, 0.11, 0.20), (0.50, 0.11, 0.20), (0.92, 0.02, 0.04))])
        p.cyl(BLACK, (s * 0.20, -3.37, 1.26), 0.09, 0.06, n=6, axis="y")
    for y in (-0.99, 0.02):
        picture(p, WHITE, METAL, strip(y, y + 0.02, 0.98, 1.47), outer=True)
    p.box("label_red", (0, 4.02, 2.735), (0.05, 0.09, 0.08))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Air")
