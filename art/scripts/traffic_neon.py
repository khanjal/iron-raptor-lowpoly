"""More traffic of a neon future: a bubble for two, a taxi, a low racer, a six-sided off-roader, a pickup, a van, a bus and a truck on the ground, a
flying van and a flying single-seater, near and far (docs/assets/briefs/street-traffic.md).

Run through tools/build_site_assets.py, group "traffic_neon". Own designs, from no film or game. The front faces -Y. What flies stands on its skids at
the origin's height.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_neon as neon
import era_shapes as era
import fresh_lib as lib
from traffic_kit import (AMBER, BLACK, CHROME, END, LAMP, PILLAR, REAR, SCREEN, SIDES, STEEL, TYRE, WHITE, WINDOW, Plan, block, body_wall, cabin_wall, frame_rails,
                         leaning, pair, panes, picture, rod, strip, vehicle)

PIECES, _piece = lib.registry()
SHELL, PANE, CYAN, VIOLET, GREEN_LIGHT = "alien_dark", "screen", "glow_cyan", "glow_violet", "glow_green"
ORANGE, BLUE, YELLOW, TEAL, SAND, RED, GREY, PURPLE, LIME = "basket_orange", "label_blue", "paint_yellow", "trailer_teal", "stucco", "label_red", "office_grey", "alien_violet", "alien_green"


def _ring(light):
    """A wheel that is closed but for a ring of light."""
    return ((1.0, 0.82, TYRE), (1.0, 1.0, TYRE), (0.07, 1.0, TYRE), (0.0, 0.88, light), (0.0, 0.78, STEEL), (0.10, 0.30, SHELL))


def _plan(*args, light=CYAN, **more):
    return Plan(*args, glass=PANE, under=SHELL, line=light, wheel=_ring(light), far_hub=(TYRE, SHELL), **more)


def _bars(p, front, back):
    """A bar of light across the front and one across the back: (y, z, width)."""
    for colour, (y, z, w), deep in ((LAMP, front, 0.045), (REAR, back, 0.06)):
        p.box(colour, (0, y, z), (w, 0.07, deep))


@pair(PIECES, "Bubble", "GV_Bubble_Neon")
def bubble(p, far):
    """A bubble for two: nearly all glass, a wheel at each corner."""
    plan = _plan(1.62, 0.20, 0.64, [(-1.36, 0.82, 0.78, 0.08), (-1.22, 0.95, 0.86, 0), (-0.60, 1.0, 0.90, 0), (0.90, 1.0, 0.92, 0), (1.24, 0.95, 0.90, 0), (1.38, 0.84, 0.82, 0.08)],
                 [(-1.20, 0.90, SCREEN), (-0.62, 1.42, SCREEN), (-0.05, 1.62, WINDOW), (0.40, 1.60, PILLAR), (0.54, 1.57, SCREEN), (1.18, 0.95, END)], 0.84, (-0.88, 0.90), 0.27, LIME, WHITE,
                 doors=(-0.42, 0.46), tyre=0.17, lean=0.26, cab_in=0.10)
    vehicle(p, far, plan)
    _bars(p, (-1.37, 0.70, 1.00), (1.39, 0.72, 1.00))
    return p


@pair(PIECES, "NeonTaxi", "GV_Taxi_Neon")
def taxi(p, far):
    """A tall ground taxi: one arc from nose to tail, a lit sign, checks of light under its doors."""
    plan = _plan(1.90, 0.20, 0.74, [(-2.20, 0.82, 0.78, 0.10), (-2.00, 0.95, 0.90, 0.02), (-1.10, 1.0, 0.99, 0), (1.60, 1.0, 1.01, 0), (2.04, 0.96, 1.00, 0.02), (2.20, 0.86, 0.94, 0.10)],
                 [(-1.62, 1.00, SCREEN), (-0.66, 1.60, WINDOW), (0.02, 1.70, PILLAR), (0.14, 1.70, WINDOW), (1.06, 1.66, PILLAR), (1.24, 1.62, SCREEN), (2.02, 1.05, END)], 0.93,
                 (-1.36, 1.34), 0.335, YELLOW, doors=(-1.00, 0.08, 1.04), light=AMBER, lean=0.18)
    vehicle(p, far, plan)
    _bars(p, (-2.21, 0.66, 1.34), (2.21, 0.84, 1.30))
    block(p, AMBER, (-0.42, -0.10, 1.68), (0.42, 0.10, 1.86), cut=0.0 if far else 0.03)
    for k in range(4 if far else 8):
        wide = 0.40 if far else 0.20
        y = -0.82 + k * wide
        low = 0.55 if k % 2 else 0.45
        picture(p, BLACK, body_wall(plan), strip(y, y + wide, low, low + 0.10))
    return p


@pair(PIECES, "Racer", "GV_Racer_Neon")
def racer(p, far):
    """A very low two-seater: a blade of a nose, a canopy, a fin on each rear corner joined by a wing."""
    plan = _plan(2.00, 0.13, 0.70, [(-2.30, 0.70, 0.42, 0.06), (-1.98, 0.90, 0.62, 0), (-1.80, 1.0, 0.82, 0), (-0.90, 1.0, 0.83, 0), (1.50, 1.0, 0.90, 0), (2.10, 0.97, 0.92, 0.06),
                                      (2.24, 0.90, 0.86, 0.14)],
                 [(-1.16, 0.86, SCREEN), (-0.14, 1.12, WINDOW), (0.24, 1.16, PILLAR), (0.44, 1.14, SCREEN), (1.50, 0.935, END)], 0.80, (-1.36, 1.36), 0.33, RED, doors=(-0.74, 0.48),
                 light=VIOLET, tyre=0.24, lean=0.50, cab_in=0.24)
    vehicle(p, far, plan)
    _bars(p, (-2.28, 0.34, 1.10), (2.25, 0.74, 1.50))
    for s in SIDES:
        neon.skin_plate(p, SHELL, s * 0.78, 0.05, [(1.62, 0.88), (2.12, 0.86), (2.30, 1.18), (2.02, 1.18)])
    block(p, SHELL, (-0.90, 2.02, 1.16), (0.90, 2.34, 1.20))
    return p


@pair(PIECES, "Crawler", "GV_Crawler_Neon")
def crawler(p, far):
    """A big off-roader, every side cut flat: large wheels, a rack of lamps over the screen, a box on its roof."""
    plan = _plan(2.10, 0.46, 1.02, [(-2.42, 0.84, 1.10, 0.20), (-2.20, 0.97, 1.24, 0.04), (-1.10, 1.0, 1.30, 0), (2.18, 1.0, 1.32, 0), (2.44, 0.90, 1.24, 0.18)],
                 [(-1.34, 1.34, SCREEN), (-0.68, 1.90, WINDOW), (0.10, 1.96, PILLAR), (0.30, 1.96, WINDOW), (1.18, 1.94, PILLAR), (1.60, 1.86, SCREEN), (2.24, 1.36, END)], 1.27,
                 (-1.50, 1.46), 0.47, SAND, doors=(-0.94, 0.20, 1.00), light=AMBER, tyre=0.30, lean=0.30)
    vehicle(p, far, plan)
    _bars(p, (-2.43, 0.96, 1.50), (2.45, 1.08, 1.40))
    block(p, SHELL, (-0.62, -0.10, 1.93), (0.62, 1.20, 2.10), cut=0.0 if far else 0.04)
    p.box(SHELL, (0, -2.44, 0.76), (1.40, 0.16, 0.20))
    for x in (-0.45, -0.15, 0.15, 0.45):
        p.box(LAMP, (x, -0.62, 1.94), (0.20, 0.12, 0.10))
    return p


@pair(PIECES, "NeonPickup", "GV_Pickup_Neon")
def pickup(p, far):
    """A pickup drawn with a ruler: one slope from nose to roof, a bed with lit rails and two drums in it."""
    plan = _plan(2.00, 0.34, 0.84, [(-2.62, 0.90, 0.80, 0.12), (-2.46, 0.98, 0.96, 0), (-1.50, 1.0, 1.09, 0), (0.52, 1.0, 1.12, 0), (0.53, 1.0, 1.12, 0, 0.90), (2.52, 1.0, 1.14, 0, 0.90),
                                      (2.53, 1.0, 1.14, 0), (2.62, 0.97, 1.12, 0.12)],
                 [(-1.84, 1.10, SCREEN), (-0.56, 1.72, WINDOW), (0.10, 1.78, PILLAR), (0.24, 1.76, SCREEN), (0.44, 1.20, END)], 1.05, (-1.66, 1.62), 0.39, TEAL, doors=(-1.10, 0.16),
                 tyre=0.26, lean=0.26)
    plan.line = ""                    # the sides of the bed stand where the line would be: its light runs along their top
    vehicle(p, far, plan)
    _bars(p, (-2.63, 0.70, 1.64), (2.63, 0.98, 1.70))
    for s in SIDES:
        rod(p, CYAN, (s * 0.962, 0.60, 1.052), (s * 0.962, 2.46, 1.070), 0.026, n=3 if far else 5)
    for x, y in ((-0.36, 1.10), (0.34, 1.30)):
        lib.lathe(p, ORANGE, [(0.89, 0.27), (1.56, 0.27)], centre=(x, y), n=6 if far else 10)
    return p


@pair(PIECES, "NeonVan", "GV_Van_Neon")
def van(p, far):
    """A delivery van in one volume: a tall screen that leans back, closed sides with a lit panel."""
    plan = _plan(2.00, 0.26, 0.92, [(-2.62, 0.86, 1.00, 0.10), (-2.48, 0.97, 1.10, 0), (-1.90, 1.0, 1.15, 0), (2.54, 1.0, 1.15, 0), (2.64, 0.96, 1.13, 0.10)],
                 [(-2.42, 1.16, SCREEN), (-1.46, 2.06, WINDOW), (-0.62, 2.18, PILLAR), (2.20, 2.18, PILLAR), (2.58, 2.06, END)], 1.09, (-1.72, 1.66), 0.36, BLUE, doors=(-1.46, -0.56),
                 light=VIOLET, tyre=0.24, lean=0.08, cab_in=0.08)
    vehicle(p, far, plan)
    _bars(p, (-2.63, 0.84, 1.50), (2.65, 0.98, 1.60))
    block(p, VIOLET, (-0.902, 0.10, 1.38), (0.902, 1.90, 1.44))
    block(p, VIOLET, (-0.868, 0.10, 1.88), (0.868, 1.90, 1.94))
    block(p, SHELL, (-0.50, 0.40, 2.16), (0.50, 1.60, 2.30), cut=0.0 if far else 0.04)
    return p


def _bus_door(p, far, plan, y0, y1):
    """Two leaves: dark panels below the windows, and a frame round the whole and down the middle."""
    low, high, right = body_wall(plan), cabin_wall(plan), (-1,)
    picture(p, SHELL, low, strip(y0, y1, 0.36, 1.13), right)
    picture(p, SHELL, lambda y, z: plan.width / 2 - 0.03 * (z > 1.30), strip(y0, y1, 1.12, 1.31), right, 0.012)
    posts = (y0, y1 - 0.06) if far else (y0, (y0 + y1) / 2 - 0.02, y1 - 0.06)
    for k, y in enumerate(posts):
        picture(p, CYAN if k == 1 and not far else SHELL, high, strip(y, y + (0.04 if k == 1 and not far else 0.06), 1.28, 2.74), right, 0.012)
    picture(p, SHELL, high, strip(y0, y1, 2.70, 2.78), right, 0.018)


@pair(PIECES, "NeonBus", "GV_Bus_Neon")
def bus(p, far):
    """A ground bus: glass from the belt to the roof's edge, a lit route board, two dark doors on the right."""
    side = panes(-4.96, 5.10, 2 if far else 7, 2.92, post=0.20)
    plan = _plan(2.50, 0.28, 1.14, [(-5.80, 0.90, 1.26, 0.12), (-5.62, 0.98, 1.34, 0), (-5.00, 1.0, 1.36, 0), (5.60, 1.0, 1.36, 0), (5.80, 0.94, 1.32, 0.10)],
                 [(-5.60, 1.38, SCREEN), (-5.14, 2.80, WINDOW), *side, (5.30, 2.90, PILLAR), (5.68, 2.80, END)], 1.30, (-3.50, 3.30), 0.48, GREY, tyre=0.30, lean=0.05, cab_in=0.07)
    vehicle(p, far, plan)
    _bars(p, (-5.81, 0.98, 1.90), (5.81, 1.20, 1.90))
    block(p, AMBER, (-0.70, -5.34, 2.66), (0.70, -5.08, 2.90))                  # the route board, lit
    for y0, y1 in ((-4.98, -4.14), (-0.54, 0.68)):                              # doors from the floor to over the windows, on the right
        _bus_door(p, far, plan, y0, y1)
    for y in (-2.60, 3.60):
        block(p, SHELL, (-0.70, y - 0.90, 2.88), (0.70, y + 0.90, 3.08), cut=0.0 if far else 0.06)
    return p


@pair(PIECES, "NeonTruck", "GV_Truck_Neon")
def truck(p, far):
    """A hauler: a cab like a helmet before a ribbed container with lit edges."""
    plan = _plan(2.34, 0.48, 1.12, [(-3.80, 0.88, 1.24, 0.14), (-3.62, 0.98, 1.38, 0), (-2.10, 1.0, 1.42, 0), (-1.98, 0.97, 1.40, 0)],
                 [(-3.54, 1.44, SCREEN), (-3.00, 2.44, WINDOW), (-2.44, 2.62, PILLAR), (-2.02, 2.60, END)], 1.36, (-2.90, 2.20), 0.48, PURPLE, rear_roof=1.00, doors=(-3.36, -2.26),
                 rear=((0.90, 0.84, 0.30, 0.10),), tail=3.70, tyre=0.30, lean=0.10, cab_in=0.07)
    vehicle(p, far, plan)
    p.box(LAMP, (0, -3.81, 0.90), (1.70, 0.07, 0.06))
    frame_rails(p, -2.10, 3.66, 1.06, SHELL)
    block(p, GREY, (-1.14, -1.80, 1.04), (1.14, 3.76, 3.00))
    block(p, SHELL, (-1.00, 3.50, 0.72), (1.00, 3.70, 1.06))
    for s in SIDES:
        for z in (1.07, 2.97):
            p.box(CYAN, (s * 1.135, 0.98, z), (0.05, 5.50, 0.05))
        if not far:
            for y in (-1.30, -0.50, 0.30, 1.10, 1.90, 2.70, 3.50):
                p.box(GREY, (s * 1.15, y, 2.02), (0.07, 0.22, 1.76))
            p.box(CHROME, (s * 0.20, 3.77, 2.00), (0.05, 0.06, 1.60))
    return p


# ===== In the air ===================================================================================================
def _lift(p, far, spots, size):
    """A lift pod on a short arm at each (letter, x, y, z)."""
    for role, x, y, z in spots:
        for s in SIDES:
            at = (s * x, y, z)
            if far:
                neon.far_pod(p, at, *size[:2])
            else:
                neon.pod(p, f"Pod_{role}{era.letter(s)}", at, *size)
            rod(p, STEEL, (s * (x - size[0] - 0.34), y, z), (s * (x - size[0] + 0.05), y, z), 0.06, n=4 if far else 6)


#               y     low   w     waist w, z    deck w, z     middle
FREIGHT = [(-2.60, 0.66, 0.74, 0.90, 1.00, 0.74, 1.20, 1.22), (-2.30, 0.50, 0.86, 1.02, 1.02, 0.86, 1.30, 1.32), (2.40, 0.50, 0.86, 1.02, 1.02, 0.86, 1.34, 1.35),
           (2.62, 0.64, 0.76, 0.92, 1.02, 0.78, 1.28, 1.29)]
FREIGHT_TOP = [(-2.26, 1.31, 0.84, 1.325, 0.80, 0.86, SCREEN), (-1.50, 1.96, 0.80, 2.10, 0.66, 0.90, WINDOW), (-0.72, 2.00, 0.80, 2.16, 0.66, 0.90, PILLAR),
               (2.20, 2.00, 0.80, 2.16, 0.66, 0.90, PILLAR), (2.50, 1.90, 0.78, 2.04, 0.64, 0.88, END)]


@pair(PIECES, "FlyingVan", "GV_FlyingVan")
def flying_van(p, far):
    """A flying delivery van: closed sides, four large pods, doors at the back."""
    neon.hull(p, far, FREIGHT, ORANGE, CYAN)
    era.cabin(p, FREIGHT_TOP, 1.27, (ORANGE, ORANGE, PANE))
    _lift(p, far, (("F", 1.48, -1.60, 0.84), ("R", 1.48, 1.64, 0.84)), (0.44, 0.24, 70.0))
    _bars(p, (-2.61, 1.10, 1.30), (2.63, 1.14, 1.30))
    picture(p, WHITE, lambda y, z: leaning(FREIGHT_TOP, 1.27, y, z), strip(-0.40, 1.90, 1.52, 1.80))
    neon.skids(p, far, 0.74, -1.50, 1.50, 0.54)
    if far:
        return p
    era.screen_frame(p, ORANGE, (-2.26, 0.81, 1.315), (-1.50, 0.67, 2.085), 0.020)
    block(p, BLACK, (-0.006, 2.46, 1.40), (0.006, 2.53, 1.96))
    return p


NEEDLE = [(-1.96, 0.52, 0.18, 0.28, 0.60, 0.18, 0.68, 0.69), (-1.20, 0.38, 0.40, 0.54, 0.66, 0.42, 0.84, 0.86), (0.70, 0.36, 0.46, 0.62, 0.70, 0.48, 0.96, 0.98),
          (1.70, 0.48, 0.38, 0.50, 0.74, 0.38, 0.94, 0.95)]
NEEDLE_TOP = [(-0.92, 0.87, 0.38, 0.88, 0.34, 0.40, SCREEN), (-0.26, 1.20, 0.34, 1.30, 0.24, 0.42, WINDOW), (0.20, 1.22, 0.34, 1.32, 0.24, 0.43, PILLAR), (0.34, 1.21, 0.33, 1.30, 0.24, 0.43, SCREEN),
              (1.10, 0.975, 0.30, 0.985, 0.26, 0.38, END)]


@pair(PIECES, "FlyingSolo", "GV_FlyingCar_Solo")
def flying_solo(p, far):
    """A flying single-seater: a needle between two big pods ahead and two small ones at the tail, one tall fin."""
    neon.hull(p, far, NEEDLE, PURPLE, VIOLET)
    era.cabin(p, NEEDLE_TOP, 0.84, (PURPLE, PURPLE, PANE))
    _lift(p, far, (("F", 1.10, -0.50, 0.66),), (0.46, 0.20, 70.0))
    _lift(p, far, (("R", 0.94, 1.36, 0.74),), (0.28, 0.18, 70.0))
    neon.skin_plate(p, PURPLE, 0.0, 0.06, [(1.00, 0.94), (1.66, 0.90), (1.98, 1.56), (1.68, 1.56)])
    _bars(p, (-1.97, 0.63, 0.34), (1.71, 0.84, 0.60))
    neon.skids(p, far, 0.52, -0.95, 0.95, 0.40)
    if not far:
        era.screen_frame(p, PURPLE, (-0.92, 0.35, 0.87), (-0.26, 0.25, 1.285), 0.016)
        lib.lathe(p, STEEL, [(1.66, 0.13), (1.82, 0.10)], centre=(0, 0.66), axis="y", n=8)
        lib.lathe(p, GREEN_LIGHT, [(1.78, 0.08), (1.83, 0.07)], centre=(0, 0.66), axis="y", n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Traffic")
