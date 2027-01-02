"""Aircraft of a neon future: an airship, a tiltrotor and a shuttle, near and far (docs/assets/briefs/aircraft.md).

Run through tools/build_site_assets.py, group "aircraft_neon". Own designs, from no film or game, no writing on their lights. The front faces -Y."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_neon as neon
import fresh_inlay as inlay
import fresh_lib as lib
from aircraft_kit import body, door, fin, lamp, lamps, pod, spun, windows, wing
from era_shapes import letter
from traffic_kit import SIDES, block, pair, picture, picture_front, picture_top, rod, strip

PIECES, _piece = lib.registry()
SHELL, TRIM, PANE, WHITE, ORANGE = "alien_dark", "metal_dark", "screen", "enamel_white", "basket_orange"
CYAN, VIOLET, WARM = "glow_cyan", "glow_violet", "glow_warm"


def _fan(p, far, role, at, s):
    """One of the airship's fans, on its arm. s = the side it is on."""
    x, y, z = at
    if far:
        neon.far_pod(p, at, 2.3, 1.3)
    else:
        neon.pod(p, role, at, 2.3, 1.3, 70.0)
    rod(p, TRIM, (x - s * 4.2, y, z + 0.6), (x - s * 2.05, y, z), 0.34, n=4 if far else 6)


@pair(PIECES, "Airship", "GV_Airship_Neon")
def airship(p, far):
    """A wide airship with lit panels along its sides, a deck of lit windows under it, and four fans on arms."""
    z, half = 10.4, 31.0
    share = [(-1.0, 0.10), (-0.95, 0.38), (-0.84, 0.64), (-0.66, 0.86), (-0.40, 0.98), (0.0, 1.0), (0.38, 0.92), (0.68, 0.70), (0.90, 0.40), (1.0, 0.14)]
    body(p, far, [(half * t, 9.0 * r, 6.2 * r, z) for t, r in share], lambda band, rise: TRIM if rise < -50 else SHELL, (CYAN, SHELL), sides=16)
    for y0, y1, hue in ((-18.0, -7.6, VIOLET), (-6.8, 4.6, CYAN), (5.4, 15.0, VIOLET)):   # the lit panels: color in the skin, with a dark line round each
        picture(p, SHELL, hue, strip(y0, y1, z + 0.5, z + 3.1), outer=True)
    picture(p, SHELL, WARM, strip(-24.0, 24.0, z - 1.6, z - 1.25), outer=True)
    for s in SIDES:
        fin(p, far, SHELL, [(z + 1.5, 19.5, 9.0, 0.7), (z + 7.6, 26.0, 4.6, 0.3)], x=s * 2.4, lean=s * 0.55)
        fin(p, far, CYAN, [(z + 7.4, 25.75, 5.10, 0.55), (z + 7.9, 26.2, 4.65, 0.50)], x=s * 5.7, lean=s * 0.55)
    wing(p, far, SHELL, [(1.0, 19.0, z, 9.0, 0.8), (10.5, 25.5, z + 0.4, 4.4, 0.3)])
    rows = [(-16.5, 1.6, 2.5, 4.6), (-15.0, 2.7, 1.1, 4.9), (-12.5, 3.1, 0.35, 5.2), (9.5, 3.1, 0.35, 5.2), (11.5, 2.5, 1.6, 5.2)]
    lib.skin(p, TRIM, [[(-w * 0.72, y, low), (w * 0.72, y, low), (w, y, low + 1.0), (w, y, top), (-w, y, top), (-w, y, low + 1.0)] for y, w, low, top in rows])
    windows(p, far, TRIM, (-11.8, 9.0), (1.60, 2.50), 13, 1.15, WARM)
    windows(p, far, TRIM, (-11.8, 9.0), (3.10, 3.75), 13, 1.15, WARM)
    picture_front(p, TRIM, PANE, [(-1.35, 2.7), (1.35, 2.7), (1.25, 3.9), (-1.25, 3.9)])
    for name, y in (("F", -13.5), ("R", 12.5)):
        for s in SIDES:
            at = (s * 10.2, y, z - 3.2)
            _fan(p, far, f"Pod_{name}{letter(s)}", at, s)
    lamps(p, 10.48, 27.6, z + 0.40, 0.35)
    block(p, "glow_white", (-0.5, half - 0.05, z - 0.25), (0.5, half + 0.12, z + 0.25))
    block(p, TRIM, (-1.0, -6.0, 0.0), (1.0, 4.0, 0.45))
    if far:
        return p
    for x in (-0.62, 0.0, 0.62):
        picture_front(p, PANE, TRIM, strip(x - 0.05, x + 0.05, 2.6, 4.0))
    for s in SIDES:
        rod(p, WHITE, (s * 3.12, -11.8, 2.80), (s * 3.12, 9.0, 2.80), 0.06, n=4)
    door(p, (TRIM,), "office_grey", (-13.9, 1.35), (-12.8, 3.55), 0.07)            # before the first window
    for y in (-10.0, 8.0):
        rod(p, TRIM, (0, y, z + 5.6), (0, y, z + 7.2), 0.09, n=4)
    return p


@pair(PIECES, "Tiltrotor", "GV_Tiltrotor_Neon")
def tiltrotor(p, far):
    """A tiltrotor in level flight: a body like a seed, a wing on top, and at each of its ends a pod that turns up to land, with a rotor of three blades."""
    z = 1.25
    stations = [(-6.6, 0.10, 0.08, z - 0.25), (-6.1, 0.55, 0.45, z - 0.20), (-5.2, 0.92, 0.80, z - 0.08), (-4.2, 1.12, 1.08, z), (-3.0, 1.20, 1.25, z), (2.8, 1.20, 1.25, z), (5.0, 0.72, 0.80, z + 0.38), (6.9, 0.16, 0.20, z + 0.80)]
    body(p, far, stations, lambda band, rise: WHITE if rise > -40 else SHELL, (WHITE, WHITE))
    picture(p, WHITE, CYAN, [(-5.6, z - 0.20), (4.6, z - 0.20), (4.9, z - 0.10), (-5.6, z - 0.10)], outer=True)
    windows(p, far, WHITE, (-2.9, 2.3), (z + 0.15, z + 0.65), 6, 0.62, PANE)
    picture(p, WHITE, PANE, [(-5.05, z + 0.10), (-3.65, z + 0.10), (-3.65, z + 0.66), (-4.35, z + 0.74)], outer=True)
    picture_front(p, WHITE, PANE, [(-0.80, z + 0.12), (0.80, z + 0.12), (0.62, z + 0.86), (-0.62, z + 0.86)], 0.15)
    block(p, ORANGE, (-0.75, -1.5, z + 1.05), (0.75, 1.9, z + 1.50), cut=0.0 if far else 0.2)
    wing(p, far, ORANGE, [(0.0, -1.1, z + 1.38, 2.1, 0.34), (4.55, -0.75, z + 1.50, 1.7, 0.28)])
    fin(p, far, ORANGE, [(z + 0.9, 4.1, 2.7, 0.24), (4.6, 6.0, 1.3, 0.12)])
    wing(p, far, WHITE, [(0.0, 5.9, 4.62, 1.5, 0.14), (2.5, 6.5, 4.62, 0.85, 0.07)])
    for s in SIDES:
        side, x, h = letter(s), s * 5.0, z + 1.50
        hub = (x, -2.62, h)
        if far:
            pod(p, far, SHELL, x, h, [(-2.4, 0.26), (-1.7, 0.50), (0.9, 0.50), (1.6, 0.30)])
            lamp(p, s, x / s + 0.5, 0.0, h, 0.14)
            spun(p, far, f"Rotor_{side}", hub, "y", (3, 3.3, 0.36, TRIM, CYAN, 30, WHITE, 0.24), hand=s)
        else:
            with p.part(f"Pod_{side}", pivot=(x, 0.0, h), kind="hinge", axis="x", limit=-90.0):
                pod(p, far, SHELL, x, h, [(-2.4, 0.26), (-1.7, 0.50), (0.9, 0.50), (1.6, 0.30)])
                pod(p, far, CYAN, x, h, [(1.55, 0.24), (1.66, 0.22)], 8)
                lamp(p, s, x / s + 0.5, 0.0, h, 0.14)
            spun(p, far, f"Rotor_{side}", hub, "y", (3, 3.3, 0.36, TRIM, CYAN, 30, WHITE, 0.24), on=f"Pod_{side}", hand=s)
    block(p, WARM, (-0.16, -6.66, z - 0.33), (0.16, -6.5, z - 0.20))
    if far:
        return p
    door(p, (WHITE, CYAN), TRIM, (-3.58, z - 0.62), (-2.96, z + 0.90), 0.03)
    picture_front(p, PANE, WHITE, strip(-0.04, 0.04, z, z + 0.95), 0.15)
    picture(p, SHELL, TRIM, strip(-0.5, 1.4, 0.0, z - 0.95))                      # the covers over the folded wheels
    return p


SHUTTLE = [(-11.5, 0.30, 0.95, 1.10, 1.22, 0.10), (-10.0, 1.05, 0.70, 1.10, 1.75, 0.40), (-7.0, 1.85, 0.35, 1.10, 2.75, 0.85), (-3.0, 2.60, 0.10, 1.15, 3.40, 1.30), (6.0, 3.30, 0.0, 1.25, 3.55, 1.60), (10.0, 3.20, 0.25, 1.35, 3.25, 1.60)]


@pair(PIECES, "Shuttle", "GV_Shuttle_Neon")
def shuttle(p, far):
    """A shuttle that flies to orbit: a flat-bellied body, dark below and light on top, swept wings with fins at their ends, three lit engines."""
    half = [[(w, mid), (w * 0.94, mid + (top - mid) * 0.50), (deck, top)] for _, w, _, mid, top, deck in SHUTTLE]
    rings = [[(-x, y, h) for x, h in side] + [(x, y, h) for x, h in side[::-1]] + [(w * 0.80, y, low), (-w * 0.80, y, low)] for side, (y, w, low, *_) in zip(half, SHUTTLE)]
    inlay.shell(p, rings, lambda band, k: WHITE if k < 5 else SHELL, (WHITE, TRIM))
    picture(p, WHITE, CYAN, [(-9.0, 1.42), (9.6, 1.55), (9.6, 1.70), (-9.0, 1.50)])
    windows(p, far, WHITE, (-3.4, 6.0), (1.95, 2.32), 9, 0.52, PANE)
    picture(p, WHITE, PANE, [(-8.1, 1.90), (-6.5, 1.95), (-6.1, 2.45), (-6.9, 2.40)])
    for s in SIDES:
        x = sorted((s * 0.05, s * 0.66))
        lib.skin(p, PANE, [[(x[0], y, z + d), (x[1], y, z + d)] + [(x[1], y + 1.25, z + 0.415 + d), (x[0], y + 1.25, z + 0.415 + d)] for y, z, d in ((-8.9, 2.117, 0.02), (-8.9, 2.117, -0.06))])
    wing(p, far, WHITE, [(1.6, -4.2, 1.02, 13.0, 0.60), (3.6, 1.2, 1.06, 8.2, 0.44), (7.6, 6.6, 1.20, 3.6, 0.22)])
    for s in SIDES:
        fin(p, far, ORANGE, [(1.10, 6.5, 3.9, 0.24), (4.1, 9.2, 2.1, 0.12)], x=s * 7.6, lean=s * 0.28)
        fin(p, far, CYAN, [(4.05, 9.15, 2.15, 0.15), (4.22, 9.3, 2.0, 0.14)], x=s * 8.43, lean=s * 0.28)
    block(p, TRIM, (-2.7, 9.7, 0.75), (2.7, 10.25, 2.75))
    for x, h in ((-1.65, 1.55), (1.65, 1.55), (0.0, 1.95)):
        pod(p, far, TRIM, x, h, [(10.1, 0.50), (10.9, 0.72)])
        pod(p, far, CYAN, x, h, [(10.6, 0.50), (10.93, 0.58)])
    lamps(p, 8.14, 9.20, 2.60, 0.14)
    for y0 in (-1.4, 2.4):                                                      # the doors of the cargo bay
        for x0, x1 in ((-1.1, -0.05), (0.05, 1.1)):
            picture_top(p, WHITE, TRIM, [(x0, y0), (x1, y0), (x1, y0 + 3.5), (x0, y0 + 3.5)])
    block(p, WARM, (-0.20, -11.56, 1.04), (0.20, -11.40, 1.18))
    if far:
        return p
    door(p, (WHITE,), TRIM, (-4.55, 1.56), (-3.72, 2.80), 0.04)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Air")
