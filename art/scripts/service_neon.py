"""Service vehicles of a neon future: a fire truck, an ambulance, a police car, a noodle truck and a street sweeper, near and far
(docs/assets/briefs/service-vehicles.md).

Run through tools/build_site_assets.py, group "service_neon". Own designs, from no film or game. The front faces -Y.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from service_kit import RIGHT, awning, counter, hatch, ladder, light_bar, shield
from traffic_kit import AMBER, BLACK, END, LAMP, PILLAR, SCREEN, SIDES, STEEL, WHITE, WINDOW, block, frame_rails, pair, picture, picture_back, rod, strip, sweep, vehicle
from traffic_neon import CYAN, GREEN_LIGHT, GREY, LIME, ORANGE, RED, SHELL, VIOLET, bars, neon_plan

PIECES, _piece = lib.registry()


@pair(PIECES, "NeonFire", "GV_FireTruck_Neon")
def fire_truck(p, far):
    """A fire truck: a cab like a visor, a closed body with lit edges, a water cannon on its roof and a ladder along each side."""
    plan = neon_plan(2.40, 0.44, 1.10, [(-3.90, 0.86, 1.20, 0.14), (-3.72, 0.98, 1.34, 0), (-3.00, 1.0, 1.40, 0), (3.78, 1.0, 1.40, 0), (3.90, 0.96, 1.36, 0.10)],
                     [(-3.66, 1.42, SCREEN), (-3.02, 2.38, WINDOW), (-1.96, 2.54, PILLAR), (3.60, 2.54, PILLAR), (3.82, 2.44, END)], 1.34, (-2.66, 2.30), 0.50, RED, doors=(-3.12, -1.96), light=AMBER,
                     tyre=0.32, lean=0.06, cab_in=0.07)
    vehicle(p, far, plan)
    bars(p, (-3.91, 0.92, 1.70), (3.91, 1.20, 1.80))
    picture(p, RED, WHITE, strip(-1.80, 3.50, 1.58, 1.74))
    light_bar(p, (CYAN, CYAN), -2.50, 2.50, 0.80)
    lib.lathe(p, SHELL, [(2.52, 0.36), (2.66, 0.36), (2.78, 0.20)], centre=(0.0, -1.00), n=6 if far else 10)
    rod(p, STEEL, (0.0, -0.70, 2.72), (0.0, -2.06, 2.98), 0.07, n=4 if far else 7)
    for s in SIDES:
        ladder(p, far, GREY, s * 1.165, (-0.20, 3.20), (1.94, 2.26), 9)
        for y in (0.20, 2.80):
            rod(p, STEEL, (s * 1.02, y, 1.94), (s * 1.18, y, 1.94), 0.022, n=3 if far else 4)
            rod(p, STEEL, (s * 1.02, y, 2.26), (s * 1.18, y, 2.26), 0.022, n=3 if far else 4)
    if far:
        return p
    for y in (0.60, 1.40, 2.20):
        block(p, SHELL, (-0.62, y, 2.52), (0.62, y + 0.50, 2.60))
    lib.lathe(p, CYAN, [(-2.10, 0.085), (-2.04, 0.085)], centre=(0.0, 2.985), axis="y", n=7)
    return p


@pair(PIECES, "NeonAmbulance", "GV_Ambulance_Neon")
def ambulance(p, far):
    """An ambulance in one volume: a green plus on its sides, lamps round the top edge."""
    plan = neon_plan(2.08, 0.26, 0.94, [(-2.80, 0.86, 1.02, 0.10), (-2.66, 0.97, 1.12, 0), (-2.06, 1.0, 1.18, 0), (2.70, 1.0, 1.18, 0), (2.80, 0.96, 1.15, 0.10)],
                     [(-2.58, 1.19, SCREEN), (-1.56, 2.22, WINDOW), (-0.74, 2.36, PILLAR), (2.50, 2.36, PILLAR), (2.74, 2.26, END)], 1.12, (-1.84, 1.78), 0.37, WHITE, doors=(-1.56, -0.68),
                     light=GREEN_LIGHT, tyre=0.24, lean=0.07, cab_in=0.07)
    vehicle(p, far, plan)
    bars(p, (-2.81, 0.86, 1.56), (2.81, 1.00, 1.66))
    for outline in (strip(0.79, 1.01, 1.36, 2.08), strip(0.54, 0.79, 1.61, 1.83), strip(1.01, 1.26, 1.61, 1.83)):
        picture(p, WHITE, GREEN_LIGHT, outline)
    picture(p, WHITE, ORANGE, strip(-0.56, 2.58, 1.22, 1.30))
    light_bar(p, (CYAN, CYAN), -1.10, 2.32, 0.66)
    block(p, SHELL, (-0.44, 0.60, 2.34), (0.44, 1.80, 2.46), cut=0.0 if far else 0.04)
    if far:
        return p
    for s in SIDES:
        p.box(CYAN, (s * 0.76, 2.42, 2.34), (0.20, 0.16, 0.08))
        p.box(GREY, (s * 0.10, 2.765, 1.60), (0.04, 0.09, 0.40))
    picture_back(p, WHITE, BLACK, strip(-0.01, 0.01, 1.24, 2.24))               # where the doors meet
    return p


@pair(PIECES, "NeonPolice", "GV_Police_Neon")
def police(p, far):
    """A police car: low and dark, a white flank with a badge, two colors of light over the roof."""
    plan = neon_plan(1.98, 0.18, 0.74, [(-2.44, 0.80, 0.62, 0.08), (-2.20, 0.94, 0.78, 0), (-1.20, 1.0, 0.92, 0), (1.80, 1.0, 0.98, 0), (2.26, 0.96, 0.96, 0.03), (2.42, 0.86, 0.90, 0.12)],
                     [(-1.52, 0.94, SCREEN), (-0.44, 1.38, WINDOW), (0.16, 1.47, PILLAR), (0.27, 1.47, WINDOW), (1.04, 1.42, PILLAR), (1.20, 1.38, SCREEN), (2.06, 1.00, END)], 0.89, (-1.52, 1.50), 0.35,
                     BLACK, doors=(-0.96, 0.21, 1.10), light=CYAN, tyre=0.24, lean=0.26)
    vehicle(p, far, plan)
    bars(p, (-2.44, 0.52, 1.40), (2.43, 0.80, 1.50))
    picture(p, BLACK, WHITE, strip(-0.94, 1.09, 0.28, 0.70))
    picture(p, WHITE, VIOLET, shield(-0.36, 0.50, 0.11))
    light_bar(p, (CYAN, VIOLET), 0.20, 1.45, 0.58)
    p.box(SHELL, (0, -2.44, 0.34), (1.10, 0.14, 0.18))
    return p


@pair(PIECES, "NeonNoodles", "GV_NoodleTruck_Neon")
def noodle_truck(p, far):
    """A noodle truck: a lit hatch under an awning, paper lanterns, and a giant bowl with chopsticks on the roof."""
    plan = neon_plan(2.14, 0.32, 0.96, [(-3.00, 0.86, 1.06, 0.10), (-2.84, 0.97, 1.16, 0), (-2.20, 1.0, 1.22, 0), (2.92, 1.0, 1.22, 0), (3.00, 0.97, 1.20, 0.08)],
                     [(-2.74, 1.24, SCREEN), (-1.94, 2.28, WINDOW), (-1.16, 2.44, PILLAR), (2.76, 2.44, PILLAR), (2.92, 2.36, END)], 1.16, (-1.98, 1.80), 0.38, ORANGE, doors=(-1.92, -1.10), light=VIOLET,
                     tyre=0.26, lean=0.05, cab_in=0.06)
    vehicle(p, far, plan)
    bars(p, (-3.01, 0.88, 1.60), (3.01, 1.04, 1.70))
    hatch(p, ORANGE, AMBER, (-0.70, 1.50), (1.44, 2.06), SHELL)
    counter(p, 1.01, (-0.78, 1.58), 1.40)
    awning(p, far, RED, 0.96, (-0.84, 1.64), 2.26)
    picture(p, ORANGE, SHELL, strip(-0.60, 2.20, 1.44, 2.06), (1,))             # a lit bowl as a sign on the other side
    picture(p, SHELL, CYAN, [(0.30, 1.78), (1.30, 1.78), (1.08, 1.54), (0.52, 1.54)], (1,))
    lib.lathe(p, WHITE, [(2.42, 0.26), (2.52, 0.34), (2.78, 0.62), (2.94, 0.70)], centre=(0.0, 0.50), n=7 if far else 12)
    lib.lathe(p, "cheese_cut", [(2.93, 0.58), (3.02, 0.44), (3.06, 0.10)], centre=(0.0, 0.50), n=6 if far else 10)
    for x in (-0.10, 0.10):
        rod(p, RED, (x, 0.60, 2.98), (x * 2.4, 1.70, 3.50), 0.03, n=3 if far else 5)
    if far:
        return p
    for y in (-0.80, 1.60):
        rod(p, STEEL, (-1.54, y, 2.06), (-1.54, y, 1.96), 0.012, n=3)
        lib.lathe(p, AMBER, [(1.72, 0.06), (1.76, 0.11), (1.90, 0.11), (1.97, 0.05)], centre=(-1.54, y), n=7)
    for k in range(3):
        picture(p, SHELL, WHITE, strip(0.56 + 0.20 * k, 0.60 + 0.20 * k, 1.84, 1.98), (1,))                            # steam over it
        lib.lathe(p, WHITE, [(1.39, 0.06), (1.48, 0.10)], centre=(-1.16, -0.40 + 0.40 * k), n=7)
    return p


@pair(PIECES, "NeonSweeper", "GV_Sweeper_Neon")
def sweeper(p, far):
    """A street sweeper for one: a glass cab on a rounded tank, two round brushes ahead of its front wheels."""
    plan = neon_plan(1.60, 0.30, 0.90, [(-1.50, 0.84, 1.04, 0.10), (-1.36, 0.96, 1.12, 0), (0.10, 1.0, 1.16, 0), (1.44, 1.0, 1.18, 0), (1.60, 0.90, 1.10, 0.12)],
                     [(-1.34, 1.14, SCREEN), (-0.96, 1.86, WINDOW), (-0.30, 1.98, PILLAR), (0.02, 1.96, END)], 1.08, (-0.78, 1.02), 0.30, LIME, doors=(-0.96, -0.24), light=CYAN, tyre=0.20, lean=0.10, cab_in=0.08)
    vehicle(p, far, plan)
    bars(p, (-1.51, 0.80, 1.00), (1.60, 0.98, 1.10))
    lib.prism(p, LIME, [(0.06, 1.10), (0.06, 1.74), (0.20, 1.86), (1.10, 1.86), (1.48, 1.56), (1.48, 1.10)], -0.70, 0.70, plane="x")
    for s in SIDES:
        lib.lathe(p, SHELL, [(0.0, 0.38), (0.09, 0.33), (0.18, 0.16)], centre=(s * 0.56, -1.66), n=8 if far else 12)
        sweep(p, STEEL, [(s * 0.56, -1.66, 0.14), (s * 0.56, -1.62, 0.56), (s * 0.50, -1.36, 0.66)], 0.04, n=4)
    block(p, SHELL, (-0.40, -1.34, 0.05), (0.40, -1.20, 0.40))                   # the nozzle between the brushes, under the tank
    lib.lathe(p, AMBER, [(1.95, 0.09), (2.05, 0.08), (2.10, 0.04)], centre=(0.0, -0.20), n=5 if far else 8)
    if far:
        return p
    for s in SIDES:
        lib.lathe(p, CYAN, [(0.175, 0.15), (0.195, 0.13)], centre=(s * 0.56, -1.66), n=8)
        p.box(SHELL, (s * 0.70, 0.66, 1.52), (0.04, 0.62, 0.20))
    block(p, SHELL, (-0.30, 0.40, 1.84), (0.30, 0.92, 1.91))                     # the lid of the tank
    p.box(LAMP, (0.0, -0.98, 1.90), (0.50, 0.10, 0.07))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Service")
