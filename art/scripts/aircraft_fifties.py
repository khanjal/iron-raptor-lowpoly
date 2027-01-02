"""Aircraft of the 1950s: a propeller airliner, a biplane, the same one towing a plain banner, and a blimp, near and far (docs/assets/briefs/aircraft.md).

Run through tools/build_site_assets.py, group "aircraft_fifties". Own designs, no line's colors, no writing. The front faces -Y."""

import sys
from math import pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from aircraft_kit import GLASS, bars, body, door, fin, lamps, line, pod, spun, wheel, windows, wing
from traffic_kit import SIDES, pair, picture, picture_front, rod, strip

PIECES, _piece = lib.registry()
RED, WHITE, METAL, DARK, BLACK, CREAM, BLUE = "label_red", "enamel_white", "metal_galv", "metal_dark", "black", "enamel_cream", "truck_blue"


def _liner_details(p, z):
    """What only the near airliner has: doors, exhausts, an aerial. z = the middle of its body."""
    for y in (-12.15, 9.25):                                                    # the passenger doors
        door(p, (WHITE, RED, METAL), DARK, (y, z - 0.50), (y + 0.85, z + 1.22), 0.05)
    for s in SIDES:
        for x, front, h in ((5.1, -7.3, 1.06), (10.0, -6.5, 1.40)):             # exhausts, along the pods
            rod(p, DARK, (s * (x + 0.66), front + 1.3, h - 0.26), (s * (x + 0.45), front + 3.5, h - 0.17), 0.09, n=5)
    rod(p, METAL, (0, -9.0, z + 1.6), (0, -8.8, z + 2.3), 0.03, n=3)
    rod(p, METAL, (0, -8.8, z + 2.28), (0, 13.6, z + 4.0), 0.012, n=3)            # the aerial wire to the fin


@pair(PIECES, "PropLiner", "GV_PropLiner_Fifties")
def prop_liner(p, far):
    """A four-engined propeller airliner in flight: bare metal below, white on top, a colored line through its square windows."""
    z = 1.72
    stations = [(-16.4, 0.22, 0.20, z - 0.35), (-15.9, 0.72, 0.68, z - 0.28), (-14.9, 1.15, 1.12, z - 0.16), (-13.9, 1.40, 1.38, z - 0.06), (-12.9, 1.55, 1.58, z), (-11.2, 1.66, 1.70, z),
                (7.5, 1.66, 1.70, z), (12.0, 1.15, 1.25, z + 0.35), (15.6, 0.50, 0.62, z + 0.80), (16.8, 0.12, 0.16, z + 1.05)]
    body(p, far, stations, lambda band, rise: WHITE if rise > -10 else METAL, (WHITE, WHITE))
    line(p, WHITE, RED, [(-15.6, z - 0.02, z + 0.22), (-12.6, z + 0.02, z + 0.60), (10.5, z + 0.02, z + 0.60), (15.4, z + 0.66, z + 0.86)])
    windows(p, far, RED, (-10.6, 8.6), (z + 0.14, z + 0.50), 17, 0.46)
    for a, b in ((-14.62, -14.02), (-13.94, -13.30)):                            # the flight deck
        picture(p, WHITE, GLASS, strip(a, b, z + 0.66, z + 1.06), outer=True)
    picture_front(p, WHITE, GLASS, strip(-0.72, -0.04, z + 0.64, z + 1.08), 0.15)
    picture_front(p, WHITE, GLASS, strip(0.04, 0.72, z + 0.64, z + 1.08), 0.15)
    wing(p, far, METAL, [(0.8, -4.8, 0.72, 5.3, 0.86), (5.0, -4.3, 1.02, 4.4, 0.66), (17.6, -2.2, 1.86, 1.9, 0.26), (18.3, -1.5, 1.90, 0.8, 0.10)])
    wing(p, far, METAL, [(0.3, 12.3, z + 0.85, 2.7, 0.30), (6.2, 13.3, z + 1.15, 1.2, 0.12)])
    fin(p, far, RED, [(z + 0.6, 10.6, 5.4, 0.40), (z + 2.0, 12.6, 3.6, 0.30), (8.9, 14.7, 2.0, 0.16), (9.2, 15.3, 1.2, 0.10)])
    lamps(p, 18.25, -1.05, 1.90, 0.16)
    for name, x, front, h in (("In", 5.1, -7.3, 1.06), ("Out", 10.0, -6.5, 1.40)):
        for s in SIDES:
            pod(p, far, METAL, s * x, h, [(front, 0.62), (front + 1.6, 0.74), (front + 6.0, 0.10)] if far else [(front, 0.50), (front + 0.25, 0.76), (front + 1.6, 0.74), (front + 4.2, 0.34), (front + 6.3, 0.06)])
            pod(p, far, BLACK, s * x, h, [(front - 0.02, 0.44), (front + 0.3, 0.44)])
            spun(p, far, f"Prop_{name}{'L' if s > 0 else 'R'}", (s * x, front - 0.22, h), "y", (4, 2.05, 0.30, DARK, "paint_yellow", 45, METAL, 0.24))
    if far:
        return p
    _liner_details(p, z)
    return p


CLOTH = [(0.0, 0.0), (0.25, 0.05), (1.6, 0.16), (3.2, -0.14), (4.8, 0.18), (6.4, -0.18), (8.0, 0.16), (9.2, -0.06)]


def _banner(p, far, hook):
    """A plain banner on its line: a pole with a weight at its lower end, the cloth in two colors, and the line to the hook."""
    y0, low, tall = 11.0, 0.10, 2.0
    spots = [CLOTH[k] for k in (0, 2, 3, 5, 7)] if far else CLOTH
    for colour, a, b in ((RED, 0.0, 0.22), (CREAM, 0.22, 0.78), (RED, 0.78, 1.0)):
        lib.skin(p, colour, [[(x - 0.02, y0 + y, low + tall * a), (x + 0.02, y0 + y, low + tall * a), (x + 0.02, y0 + y, low + tall * b), (x - 0.02, y0 + y, low + tall * b)] for y, x in spots])
    rod(p, "wood_light", (0, y0, low - 0.06), (0, y0, low + tall + 0.06), 0.045, n=3 if far else 5)
    p.cyl(DARK, (0, y0, low + 0.06), 0.09, 0.32, n=6)
    knot = (0, y0 - 1.5, low + tall / 2 + 0.1)
    rod(p, DARK, hook, knot, 0.014, n=3)
    for z in (low + 0.05, low + tall - 0.05):
        rod(p, DARK, knot, (0, y0, z), 0.012, n=3)


def _biplane(p, far):
    """A two-seat biplane with open cockpits: fabric wings, struts and wires, a round engine with its cylinders in the open."""
    stations = [(-2.55, 0.50, 0.50, 1.55), (-2.1, 0.52, 0.56, 1.55), (-0.9, 0.47, 0.60, 1.56), (1.3, 0.42, 0.54, 1.60), (3.1, 0.24, 0.34, 1.62), (4.55, 0.06, 0.16, 1.66)]
    body(p, far, stations, lambda band, rise: BLUE, (DARK, BLUE), sides=8)
    wing(p, far, CREAM, [(0.0, -2.05, 2.72, 1.50, 0.18), (4.5, -2.05, 2.78, 1.50, 0.17), (4.9, -1.75, 2.79, 0.85, 0.08)])
    wing(p, far, CREAM, [(0.2, -1.35, 1.10, 1.50, 0.18), (4.35, -1.35, 1.26, 1.50, 0.17), (4.72, -1.05, 1.27, 0.85, 0.08)])
    wing(p, far, CREAM, [(0.0, 3.25, 1.78, 1.25, 0.10), (1.5, 3.55, 1.78, 0.95, 0.07), (1.75, 3.85, 1.78, 0.45, 0.05)])
    fin(p, far, CREAM, [(1.66, 3.35, 1.35, 0.10), (2.35, 3.75, 1.10, 0.08), (2.75, 4.05, 0.62, 0.05)])
    posts = [((3.35, -1.72, 2.72), (3.20, -1.02, 1.20)), ((3.35, -0.98, 2.74), (3.20, -0.22, 1.20)), ((0.62, -1.72, 2.68), (0.36, -1.55, 1.76)), ((0.62, -0.92, 2.68), (0.36, -0.72, 1.78))]
    bars(p, DARK, posts, 0.035, far)
    for s in SIDES:
        wheel(p, far, s * 0.98, -1.62, 0.34, 0.17)
        rod(p, BLUE, (s * 0.90, -1.62, 0.34), (s * 0.34, -1.35, 1.22), 0.06, n=4)
        rod(p, BLUE, (s * 0.90, -1.62, 0.34), (s * 0.30, -0.60, 1.14), 0.04, n=4)
    rod(p, DARK, (-0.92, -1.62, 0.34), (0.92, -1.62, 0.34), 0.03, n=4)
    rod(p, DARK, (0, 3.9, 1.58), (0, 4.25, 1.28), 0.035, n=4)                     # the tail wheel's leg
    wheel(p, far, 0.0, 4.28, 0.13, 0.08, z=1.24)
    for y in (-0.35, 0.75):                                                     # the two cockpits: a dark opening with a padded rim, and a screen
        p.cyl(BLACK, (0, y + 0.12, 2.09), 0.29, 0.08, n=6 if far else 10)
        if not far:
            lib.lathe(p, "leather_brown", [(2.05, 0.33), (2.17, 0.32), (2.17, 0.26), (2.05, 0.26)], centre=(0, y + 0.12), n=10, wrap=True)
        lib.skin(p, "clear_glass" if not far else GLASS, [[(-0.24, y - 0.34 + d, 2.07), (0.24, y - 0.34 + d, 2.07), (0.17, y - 0.20 + d, 2.36), (-0.17, y - 0.20 + d, 2.36)] for d in (0.0, 0.02)])
    spun(p, far, "Prop", (0, -2.98, 1.55), "y", (2, 1.30, 0.20, "wood_dark", None, 90, METAL, 0.12))
    lib.lathe(p, DARK, [(-2.90, 0.20), (-2.50, 0.26)], centre=(0, 1.55), axis="y", n=8)
    lamps(p, 4.93, -1.35, 2.79, 0.07)
    if far:
        lib.lathe(p, METAL, [(-2.78, 0.58), (-2.56, 0.58)], centre=(0, 1.55), axis="y", n=7)
        return
    for k in range(7):                                                          # the cylinders round the engine
        a = 2 * pi * k / 7
        x, z = sin(a), sin(a + pi / 2)
        rod(p, METAL, (x * 0.18, -2.68, 1.55 + z * 0.18), (x * 0.60, -2.68, 1.55 + z * 0.60), 0.10, n=6)
    for s in SIDES:                                                             # flying and landing wires
        for a, b in (((0.42, -1.10, 1.14), (3.34, -1.38, 2.70)), ((0.60, -1.35, 2.68), (3.20, -0.66, 1.24))):
            rod(p, METAL, (s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.010, n=3)
    picture(p, BLUE, CREAM, [(-2.0, 1.50), (2.9, 1.60), (2.9, 1.66), (-2.0, 1.68)])


@pair(PIECES, "Biplane", "GV_Biplane_Fifties")
def biplane(p, far):
    """A two-seat biplane."""
    _biplane(p, far)
    return p


@pair(PIECES, "BannerPlane", "GV_BannerPlane_Fifties")
def banner_plane(p, far):
    """The biplane with a plain banner behind it on a line."""
    _biplane(p, far)
    _banner(p, far, (0, 4.52, 1.62))
    return p


@pair(PIECES, "Blimp", "GV_Blimp_Fifties")
def blimp(p, far):
    """A blimp: a silver bag with a colored belt, four fins, a cabin under it with a motor on each side, one wheel to land on."""
    z, half = 9.1, 23.0
    share = [(-1.0, 0.06), (-0.965, 0.30), (-0.88, 0.56), (-0.72, 0.80), (-0.50, 0.95), (-0.22, 1.0), (0.10, 0.96), (0.42, 0.80), (0.70, 0.54), (0.90, 0.26), (1.0, 0.05)]
    stations = [(half * t, 5.9 * r, 5.9 * r, z) for t, r in share]
    body(p, far, stations, lambda band, rise: RED if not far and abs(rise) < 20 and band not in (0, 9) else METAL, (DARK, METAL), sides=16)
    if far:                                                                     # the belt, as high as a side of the near bag
        line(p, METAL, RED, [(half * t, z - 1.15 * r, z + 1.15 * r) for t, r in share[1:-1]])
    for axis in ("across", "up"):
        rows = [(1.2, 14.2, 7.6, 0.34), (4.9, 16.4, 5.6, 0.26), (5.9, 17.4, 4.3, 0.16)]
        if axis == "across":
            wing(p, far, RED, [(out, lead, z, chord, thick) for out, lead, chord, thick in rows])
        else:
            fin(p, far, RED, [(z + h, lead, chord, thick) for h, lead, chord, thick in rows])
            fin(p, far, RED, [(z - h, lead, chord, thick) for h, lead, chord, thick in rows])
    cabin = [(-9.6, 0.55, 2.0, 3.0), (-9.0, 0.95, 1.35, 3.3), (-8.0, 1.10, 1.02, 3.6), (-3.6, 1.10, 1.02, 3.8), (-2.6, 0.80, 1.50, 3.9)]
    lib.skin(p, WHITE, [[(-w * 0.8, y, low), (w * 0.8, y, low), (w, y, low + 0.7), (w, y, top), (-w, y, top), (-w, y, low + 0.7)] for y, w, low, top in cabin])
    windows(p, far, WHITE, (-6.95, -3.9), (2.02, 2.85), 4, 0.66)
    picture_front(p, WHITE, GLASS, strip(-0.50, -0.03, 2.20, 2.95))
    picture_front(p, WHITE, GLASS, strip(0.03, 0.50, 2.20, 2.95))
    for s in SIDES:
        rod(p, METAL, (s * 0.9, -3.6, 2.25), (s * 2.1, -3.5, 2.05), 0.09, n=4)
        rod(p, METAL, (s * 0.9, -3.3, 1.75), (s * 2.1, -3.3, 1.95), 0.06, n=4)
        pod(p, far, METAL, s * 2.25, 2.05, [(-4.4, 0.20), (-4.1, 0.40), (-3.1, 0.40), (-2.6, 0.18)], 8)
        spun(p, far, f"Prop_{'L' if s > 0 else 'R'}", (s * 2.25, -2.50, 2.05), "y", (2, 1.0, 0.17, DARK, None, 90 - 70 * s, METAL, 0.12), hand=s)
    rod(p, DARK, (0, -6.2, 1.2), (0, -6.2, 0.34), 0.09, n=5)
    wheel(p, far, 0.0, -6.2, 0.34, 0.20)
    lamps(p, 1.13, -6.0, 1.95, 0.12)
    if far:
        return p
    for k in range(8):                                                          # the battens that keep the nose in shape
        a = 2 * pi * (k + 0.5) / 8
        lib.sweep(p, WHITE, [(sin(a) * 5.9 * r, half * t - 0.02, z + sin(a + pi / 2) * 5.9 * r) for t, r in share[:4]], 0.07, n=3)
    lib.lathe(p, DARK, [(-half - 0.35, 0.10), (-half + 0.05, 0.22)], centre=(0, z), axis="y", n=6)
    for s in SIDES:
        rod(p, DARK, (s * 1.0, -8.0, 1.10), (s * 1.0, -4.0, 1.10), 0.035, n=3)     # the rail to hold it by, on two posts
        for y in (-8.0, -4.0):
            rod(p, DARK, (s * 1.0, y, 1.10), (s * 0.86, y, 1.35), 0.03, n=3)
    door(p, (WHITE,), DARK, (-7.95, 1.75), (-7.18, 3.40))                         # ahead of the windows
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Air")
