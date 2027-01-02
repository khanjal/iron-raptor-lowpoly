"""Streets of other cities in a neon future: a cab and a double-decker for London, a garden bus for Paris, a taxi and a tiny van for Tokyo, near and far
(docs/assets/briefs/city-traffic.md).

Run through tools/build_site_assets.py, group "cities_neon". Own designs, from no film or game. The front faces -Y, the left is +X.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import traffic_kit as kit
from cities_kit import LEFT, RIGHT, back_window, posts, sign, storey
from traffic_kit import AMBER, BLACK, END, PILLAR, SCREEN, SIDES, WHITE, WINDOW, block, pair, picture, strip, vehicle
from traffic_neon import CYAN, GREEN_LIGHT, PANE, RED, SHELL, VIOLET, bars, neon_plan

PIECES, _piece = lib.registry()
MINT, CREAM, LEAF, SOIL, NAVY = "tile_green", "enamel_cream", "plant_green", "dark_brown", "navy"


@pair(PIECES, "BlackCabNeon", "GV_BlackCab_Neon")
def black_cab(p, far):
    """The tall black cab, still: an upright nose with two round lamps, a roof high enough for a hat, a line of amber light all round."""
    plan = neon_plan(1.92, 0.20, 0.76, [(-2.30, 0.80, 0.88, 0.12), (-2.14, 0.92, 1.02, 0.02), (-1.20, 1.0, 1.10, 0), (2.10, 1.0, 1.12, 0), (2.30, 0.94, 1.08, 0.10)],
                     [(-1.40, 1.12, SCREEN), (-0.92, 1.76, WINDOW), (-0.24, 1.88, PILLAR), (-0.12, 1.88, WINDOW), (1.10, 1.88, PILLAR), (1.24, 1.87, WINDOW), (1.72, 1.82, PILLAR), (1.82, 1.79, SCREEN),
                      (2.16, 1.14, END)], 1.08, (-1.48, 1.44), 0.36, BLACK, doors=(-1.00, -0.18, 1.16), light=AMBER, lean=0.10, cab_in=0.09)
    plan.front, plan.round_lamps = ((0.62, 0.88, 0.22, 0.22),), True
    vehicle(p, far, plan)
    bars(p, (-2.29, 0.52, 1.00), (2.31, 0.92, 1.40))
    block(p, SHELL, (-0.34, -2.35, 0.62), (0.34, -2.24, 0.98), cut=0.0 if far else 0.03)
    sign(p, far, AMBER, -0.60, 1.82, 0.50, 0.14, 0.15)
    return p


@pair(PIECES, "DoubleDeckerNeon", "GV_DoubleDecker_Neon")
def double_decker(p, far):
    """A red two-deck bus of glass, its front corner all window, a garden of solar panels on its roof and doors on the left."""
    plan = neon_plan(2.50, 0.28, 1.00, [(-5.10, 0.92, 1.14, 0.12), (-4.94, 0.99, 1.20, 0), (4.94, 0.99, 1.20, 0), (5.10, 0.94, 1.18, 0.10)], [], 1.18, (-3.20, 2.90), 0.47, RED, tyre=0.30, light=CYAN)
    kit._body(p, far, plan)
    storey(p, RED, PANE, posts(-5.02, 5.02, 2 if far else 5, 0.16), 1.18, 2.06, 2.52, 1.215, nose=0.95)
    for s in SIDES:
        x = sorted((s * 1.225, s * 1.05))
        block(p, RED, (x[0], -4.84, 2.11), (x[1], 5.00, 2.52))
        block(p, CYAN, (x[0] - 0.008, -4.70, 2.32), (x[1] + 0.008, 4.90, 2.36))
    block(p, RED, (-1.235, -5.06, 2.51), (1.235, 5.06, 2.80))
    storey(p, RED, PANE, posts(-5.05, 5.05, 2 if far else 4, 0.16), 2.78, 3.72, 4.10, 1.225, nose=0.98)
    back_window(p, RED, PANE, 0.80, 2.90, 3.66)
    for y0, y1 in ((-4.66, -3.86), (-0.60, 0.60)):
        for ground in (RED, CYAN, PANE):
            picture(p, ground, SHELL, strip(y0, y1, 0.36, 2.16), LEFT)
        middle = (y0 + y1) / 2
        for a, b in ((y0 + 0.06, middle - 0.03), (middle + 0.03, y1 - 0.06)):
            picture(p, SHELL, PANE, strip(a, b, 1.19, 2.08), LEFT)
    bars(p, (-5.10, 0.86, 1.90), (5.11, 1.04, 1.90))
    block(p, AMBER, (-0.70, -5.10, 2.56), (0.70, -5.02, 2.74))
    for y in (-3.2, -1.05, 1.1, 3.25):
        block(p, NAVY, (-0.92, y - 0.95, 4.08), (0.92, y + 0.95, 4.18))
    kit._wheels(p, far, plan)
    return p


@pair(PIECES, "GardenBus", "GV_GardenBus_Neon")
def garden_bus(p, far):
    """A glass bus in pale green with a bed of shrubs along its roof, round at both ends, its doors on the right."""
    plan = neon_plan(2.50, 0.26, 0.90, [(-4.96, 0.74, 0.96, 0.12), (-4.70, 0.94, 1.00, 0.02), (-4.20, 1.0, 1.02, 0), (4.20, 1.0, 1.02, 0), (4.70, 0.94, 1.00, 0.02), (4.96, 0.74, 0.96, 0.12)],
                     [(-4.82, 1.02, SCREEN), (-4.36, 2.60, WINDOW), *kit.panes(-4.00, 4.10, 3 if far else 6, 2.74, 0.14), (4.12, 2.74, PILLAR), (4.36, 2.60, SCREEN), (4.82, 1.02, END)], 1.00, (-3.00, 3.00), 0.44, MINT,
                     tyre=0.28, lean=0.05, cab_in=0.07, light=GREEN_LIGHT)
    vehicle(p, far, plan)
    bars(p, (-4.95, 0.70, 1.50), (4.95, 0.78, 1.50))
    for y0, y1 in ((-2.16, -1.14), (1.00, 2.02)):
        for ground in (MINT, GREEN_LIGHT, PANE):
            picture(p, ground, SHELL, strip(y0, y1, 0.34, 2.58), RIGHT)
        middle = (y0 + y1) / 2
        for a, b in ((y0 + 0.06, middle - 0.03), (middle + 0.03, y1 - 0.06)):
            picture(p, SHELL, PANE, strip(a, b, 1.01, 2.50), RIGHT)
    block(p, CREAM, (-0.84, -3.70, 2.70), (0.84, 3.70, 2.90), cut=0.0 if far else 0.05)
    block(p, SOIL, (-0.76, -3.60, 2.88), (0.76, 3.60, 2.93))
    spots = ((-0.34, -3.0, 0.40), (0.34, -2.2, 0.32), (-0.30, -1.2, 0.36), (0.32, -0.3, 0.42), (-0.34, 0.7, 0.33), (0.30, 1.6, 0.38), (-0.28, 2.4, 0.42), (0.34, 3.1, 0.30), (-0.38, -2.1, 0.24), (0.40, -1.3, 0.24), (-0.36, 1.6, 0.22), (0.36, 0.7, 0.24))
    for k, (x, y, r) in enumerate(spots):
        lib.lathe(p, LEAF if k % 3 else "corn_green", [(2.91, r * 0.7), (2.91 + r * 0.55, r), (2.91 + r * 1.15, r * 0.45)], centre=(x, y), n=5 if far else 7, phase=k * 0.7)
    block(p, AMBER, (-0.60, -4.44, 2.46), (0.60, -4.24, 2.66))
    return p


@pair(PIECES, "TaxiTokyoNeon", "GV_TaxiTokyo_Neon")
def tokyo_taxi(p, far):
    """A small upright taxi, nearly a cube of glass on a blue tray, with a lantern on its roof and doors that slide."""
    plan = neon_plan(1.60, 0.20, 0.66, [(-1.84, 0.84, 0.82, 0.10), (-1.70, 0.97, 0.92, 0), (-1.10, 1.0, 0.96, 0), (1.66, 1.0, 0.98, 0), (1.84, 0.94, 0.96, 0.10)],
                     [(-1.58, 0.98, SCREEN), (-1.02, 1.66, WINDOW), (-0.36, 1.78, PILLAR), (-0.24, 1.78, WINDOW), (0.70, 1.78, PILLAR), (0.82, 1.78, WINDOW), (1.38, 1.75, PILLAR), (1.50, 1.72, SCREEN),
                      (1.76, 1.00, END)], 0.93, (-1.20, 1.18), 0.30, NAVY, WHITE, doors=(-1.06, -0.30, 0.76), tyre=0.18, lean=0.10, cab_in=0.08, light=VIOLET)
    vehicle(p, far, plan)
    bars(p, (-1.85, 0.60, 1.16), (1.85, 0.80, 1.20))
    lib.lathe(p, AMBER, [(1.74, 0.15), (1.80, 0.20), (1.94, 0.20), (2.00, 0.15)], centre=(0, -0.20), n=6 if far else 10)
    lib.lathe(p, SHELL, [(1.995, 0.13), (2.04, 0.12)], centre=(0, -0.20), n=6 if far else 10)
    return p


@pair(PIECES, "KeiBoxNeon", "GV_KeiVan_Neon")
def kei_van(p, far):
    """A tiny delivery van: a box as tall as it is long, a round-cornered screen, a lit panel on each side and a rack with parcels."""
    plan = neon_plan(1.48, 0.20, 0.74, [(-1.66, 0.88, 0.88, 0.08), (-1.56, 0.98, 0.96, 0), (-1.10, 1.0, 0.98, 0), (1.60, 1.0, 0.98, 0), (1.68, 0.96, 0.97, 0.08)],
                     [(-1.58, 1.00, SCREEN), (-1.22, 1.72, WINDOW), (-0.56, 1.86, PILLAR), (1.44, 1.88, PILLAR), (1.63, 1.82, END)], 0.94, (-1.08, 1.06), 0.28, WHITE, doors=(-1.18, -0.50), tyre=0.17,
                     lean=0.05, cab_in=0.06, light=VIOLET)
    vehicle(p, far, plan)
    bars(p, (-1.67, 0.64, 1.10), (1.69, 0.82, 1.16))
    picture(p, WHITE, VIOLET, strip(-0.30, 1.36, 1.14, 1.20))
    picture(p, WHITE, VIOLET, strip(-0.30, 1.36, 1.62, 1.68))
    back_window(p, WHITE, BLACK, 0.44, 1.24, 1.64)
    if not far:
        block(p, BLACK, (-0.008, 1.55, 0.40), (0.008, 1.69, 0.79))                  # the gap between its two rear doors
        block(p, BLACK, (-0.008, 1.55, 0.97), (0.008, 1.668, 1.20))
    for y in (-0.22, 0.28, 0.62, 1.14):
        block(p, SHELL, (-0.56, y - 0.025, 1.84), (0.56, y + 0.025, 1.92))
    for x, y, w, d, h, hue in ((-0.24, 0.02, 0.50, 0.66, 0.26, "tan"), (0.30, 0.20, 0.42, 0.70, 0.18, "basket_orange"), (0.02, 0.86, 0.78, 0.72, 0.24, "tan")):
        block(p, hue, (x - w / 2, y - d / 2, 1.90), (x + w / 2, y + d / 2, 1.91 + h), cut=0.0 if far else 0.02)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Traffic")
