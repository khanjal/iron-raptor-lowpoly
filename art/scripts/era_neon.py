"""The street of a neon future: two flying cars, a flying bus, a ground car, a street lamp with a strip of light and a noodle stand, near and far
(docs/assets/briefs/era-street.md).

Run through tools/build_site_assets.py, group "era_neon". Own designs, from no film or game. The front faces -Y. What flies stands on its skids
at the origin's height; its lift pods lie flat to hover and tip forward to fly (`Pod_FL`...).
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_inlay as inlay
import fresh_lib as lib
from era_shapes import AMBER, BLACK, BOTTOM, CHROME, DECK, END, MIDDLE, PILLAR, SCREEN, SIDES, WINDOW, letter
from fresh_lib import Prop, block, lathe, rod, sweep

SHELL, TRIM, PANE = "alien_dark", "metal_dark", "screen"
CYAN, VIOLET, WARM, RED_LIGHT, WHITE_LIGHT = "glow_cyan", "glow_violet", "glow_warm", "glow_red", "glow_white"
BLUE, ORANGE, RED, GREY = "label_blue", "basket_orange", "cloth_red", "office_grey"
LINE = 0.035                          # m, how high the line of light along a side is

PIECES, piece = lib.registry()


def pair(name, aid):
    """Register a model and its far version from one builder."""
    def deco(fn):
        PIECES[name] = lambda: fn(Prop(f"{aid}_01"), False)
        PIECES[f"{name}Far"] = lambda: fn(Prop(f"{aid}Far_01"), True)
        return fn
    return deco


def lit(stations):
    """Sections (y, low, half-width there, waist half-width and height, deck half-width and height, middle height) with a band for the line
    of light over the waist."""
    return [(y, low, w0, w1, z1, w1 - 0.004, z1 + LINE, w2, z2, z3) for y, low, w0, w1, z1, w2, z2, z3 in stations]


def hull(p, far, stations, colour, line, top=None, under=SHELL):
    """A body with a line of light along both sides; `top` colors what lies over the line, where that differs."""
    def paint(y, k):
        if k == BOTTOM:
            return under
        if k in MIDDLE:
            return line
        return top if top and k in (*DECK, *era.UPPER) else colour
    (era.far_body if far else era.body)(p, lit(stations), paint, (colour, colour))


def far_pod(p, at, radius, deep):
    """A lift pod for far off: a six-sided drum, lit below."""
    x, y, z = at
    low, high = (inlay.ring(6, radius * r, z + h, x, y) for r, h in ((0.96, -deep / 2), (0.90, deep / 2)))
    inlay.shell(p, [low, high], lambda band, k: TRIM)
    inlay.face(p, CYAN, low[::-1])
    inlay.face(p, SHELL, high)


def pod(p, role, at, radius, deep, limit):
    """A round lift pod: a ring with its fan lit from below, that tips forward about the axle it hangs on."""
    x, y, z = at
    half, inner = deep / 2, radius * 0.72
    profile = [(radius * 0.70, z - half + 0.03), (inner, z - half), (radius * 0.96, z - half), (radius, z + half * 0.3), (radius * 0.80, z + half),
               (radius * 0.70, z + half * 0.4)]
    with p.part(role, pivot=at, kind="hinge", axis="x", limit=limit):
        inlay.shell(p, [inlay.ring(12, r, h, x, y, 15) for r, h in profile], lambda band, k: TRIM, (CYAN, SHELL))
        for k in range(3):
            across, along = inner * cos(pi * k / 3), inner * sin(pi * k / 3)
            rod(p, CHROME, (x - across, y - along, z + half * 0.55), (x + across, y + along, z + half * 0.55), 0.014, n=3)


def _pod(p, far, role, at, size):
    """Either of the two; size = (radius, depth, limit)."""
    if far:
        far_pod(p, at, *size[:2])
    else:
        pod(p, role, at, *size)


def skids(p, far, x, y0, y1, top, radius=0.035):
    """Two runners on struts, as a helicopter has."""
    for s in SIDES:
        if far:
            bar = radius * 1.3
            sweep(p, TRIM, [(s * x, y0, bar * cos(pi / 6)), (s * x, y1, bar * cos(pi / 6))], bar, n=3)
            for y in (y0 + 0.22, y1 - 0.22):
                sweep(p, TRIM, [(s * x, y, bar * cos(pi / 6)), (s * x * 0.72, y, top + 0.02)], bar, n=3)
            continue
        low = radius * cos(pi / 10)   # the lowest corners of a five-sided bar are on the ground
        path = [(s * x, y0 - 0.12, radius * 2.6), (s * x, y0, low), (s * x, y1, low)]
        sweep(p, TRIM, path, radius, n=5)
        for y in (y0 + 0.22, y1 - 0.22):
            rod(p, TRIM, (s * x, y, radius), (s * x * 0.72, y, top), radius * 0.9, n=5)


# ===== Flying cars ==================================================================================================
#        y     low   w     waist w, z    deck w, z     middle
COUPE = [(-2.28, 0.50, 0.46, 0.62, 0.60, 0.46, 0.68, 0.69), (-1.90, 0.40, 0.66, 0.84, 0.64, 0.62, 0.77, 0.79), (-0.70, 0.36, 0.72, 0.93, 0.70, 0.74, 0.90, 0.93),
         (1.10, 0.36, 0.72, 0.95, 0.74, 0.76, 0.99, 1.02), (1.95, 0.44, 0.64, 0.84, 0.77, 0.66, 0.98, 1.00), (2.24, 0.56, 0.52, 0.70, 0.78, 0.56, 0.93, 0.94)]
CANOPY = [(-1.10, 0.885, 0.66, 0.895, 0.62, 0.68, SCREEN), (-0.10, 1.26, 0.58, 1.36, 0.44, 0.70, WINDOW), (0.62, 1.27, 0.57, 1.38, 0.43, 0.70, SCREEN),
          (1.52, 0.985, 0.50, 0.995, 0.46, 0.56, END)]


@pair("FlyingCoupe", "GV_FlyingCar_Coupe")
def coupe(p, far):
    """A low two-seater: a wedge under a glass canopy, four lift pods on short arms, two tail fins."""
    hull(p, far, COUPE, BLUE, CYAN)
    era.cabin(p, CANOPY, 0.86, (BLUE, BLUE, PANE))
    for role, y in (("F", -1.42), ("R", 1.48)):
        for s in SIDES:
            at = (s * 1.28, y, 0.66)
            _pod(p, far, f"Pod_{role}{letter(s)}", at, (0.34, 0.20, 70.0))
            rod(p, TRIM, (s * 0.70, y, 0.66), (s * 0.98, y, 0.66), 0.06, n=4 if far else 6)
    for s in SIDES:
        fin = [(1.45, 0.96), (2.16, 0.90), (2.42, 1.36), (2.16, 1.36)]
        skin_plate(p, BLUE, s * 0.60, 0.05, fin, lean=s * 0.14)
        p.box(WHITE_LIGHT, (s * 0.40, -2.285, 0.655), (0.26, 0.05, 0.035))
        p.box(RED_LIGHT, (s * 0.38, 2.245, 0.86), (0.30, 0.05, 0.040))
    skids(p, far, 0.66, -1.05, 1.05, 0.40)
    if far:
        return p
    block(p, BLACK, (-0.30, -2.26, 0.535), (0.30, -2.19, 0.60))
    era.screen_frame(p, BLUE, (-1.10, 0.63, 0.885), (-0.10, 0.45, 1.345), 0.018)
    for y in (1.62, 1.76, 1.90):                                            # cooling slats behind the canopy
        p.box(BLACK, (0, y, 1.005), (0.62, 0.07, 0.05))
    lathe(p, TRIM, [(2.20, 0.13), (2.34, 0.10)], centre=(0, 0.70), axis="y", n=8)
    lathe(p, VIOLET, [(2.30, 0.08), (2.35, 0.075)], centre=(0, 0.70), axis="y", n=8)
    return p


def skin_plate(p, colour, x, thick, outline, lean=0.0):
    """An upright plate from an outline (y, z), its top leaning out by `lean`."""
    low = min(z for _, z in outline)
    high = max(z for _, z in outline)
    rows = [[(x + side * thick / 2 + lean * (z - low) / (high - low), y, z) for y, z in lib.counter_clockwise(outline)] for side in (-1, 1)]
    lib.skin(p, colour, rows)


CAB = [(-2.20, 0.52, 0.66, 0.80, 0.78, 0.66, 0.96, 0.98), (-1.85, 0.42, 0.78, 0.95, 0.82, 0.80, 1.08, 1.11), (1.85, 0.42, 0.78, 0.97, 0.82, 0.84, 1.14, 1.15),
       (2.20, 0.54, 0.66, 0.82, 0.80, 0.72, 1.08, 1.09)]
CAB_TOP = [(-1.86, 1.075, 0.74, 1.085, 0.70, 0.76, SCREEN), (-1.05, 1.66, 0.72, 1.80, 0.60, 0.80, WINDOW), (-0.16, 1.68, 0.73, 1.84, 0.62, 0.81, PILLAR),
           (-0.04, 1.68, 0.73, 1.84, 0.62, 0.81, WINDOW), (1.05, 1.67, 0.73, 1.83, 0.61, 0.81, PILLAR), (1.50, 1.64, 0.72, 1.78, 0.60, 0.80, SCREEN),
           (2.02, 1.10, 0.68, 1.11, 0.64, 0.72, END)]


@pair("FlyingCab", "GV_FlyingCar_Cab")
def cab(p, far):
    """A tall flying taxi: a glazed cabin between two long side tanks, each with a pod at both ends, and a lit sign on the roof."""
    hull(p, far, CAB, ORANGE, VIOLET)
    era.cabin(p, CAB_TOP, 1.05, (ORANGE, ORANGE, PANE))
    for s in SIDES:
        x = s * 1.14
        tank = [(-1.22, 0.07), (-1.06, 0.15), (1.06, 0.15), (1.22, 0.07)]
        lathe(p, SHELL, tank, centre=(x, 0.66), axis="y", n=6 if far else 8)
        rod(p, TRIM, (s * 0.80, 0.0, 0.66), (s * 1.06, 0.0, 0.66), 0.10, n=4 if far else 6)
        for role, y in (("F", -1.64), ("R", 1.64)):
            _pod(p, far, f"Pod_{role}{letter(s)}", (s * 1.34, y, 0.66), (0.35, 0.22, 70.0))
            rod(p, TRIM, (s * 0.80, y, 0.66), (s * 1.03, y, 0.66), 0.06, n=4 if far else 6)
        p.box(WHITE_LIGHT, (s * 0.52, -2.205, 0.90), (0.26, 0.05, 0.06))
        p.box(RED_LIGHT, (s * 0.58, 2.205, 0.96), (0.22, 0.05, 0.12))
    block(p, AMBER, (-0.34, -0.30, 1.83), (0.34, -0.12, 2.00), cut=0.0 if far else 0.03)
    skids(p, far, 0.72, -1.20, 1.20, 0.46)
    if far:
        return p
    era.screen_frame(p, ORANGE, (-1.86, 0.71, 1.075), (-1.05, 0.61, 1.785), 0.020)
    block(p, BLACK, (-0.42, -2.22, 0.66), (0.42, -2.15, 0.76))
    for s in SIDES:
        p.box(CHROME, (s * 0.872, -0.20, 1.02), (0.05, 0.16, 0.025))
        p.box(CHROME, (s * 0.874, 0.10, 1.02), (0.05, 0.16, 0.025))
        rod(p, TRIM, (s * 0.30, 1.30, 1.78), (s * 0.34, 1.46, 2.10), 0.010, n=3)
    return p


# ===== Flying bus ===================================================================================================
#      y     low   w     belt w, z   window w, z   roof w, z
LINER = [(-5.20, 0.96, 0.70, 0.84, 1.42, 0.78, 2.14, 0.52, 2.44), (-4.70, 0.72, 0.98, 1.20, 1.42, 1.13, 2.30, 0.80, 2.74), (4.70, 0.72, 0.98, 1.20, 1.42, 1.13, 2.30, 0.80, 2.74),
         (5.20, 0.94, 0.74, 0.90, 1.42, 0.84, 2.18, 0.58, 2.50)]
LINER_DOOR = (-4.62, -3.72)           # on the right, ahead of the beam and the pods
LINER_PANES = [(-3.56 + 1.04 * k, -2.66 + 1.04 * k) for k in range(8)]
LINER_FAR = [(-3.56, 0.44), (0.64, 4.62)]


def _liner_ring(s):
    y, low, w_low, w_belt, belt, w_win, win, w_roof, roof = s
    line = 0.05
    half = [(w_low, low), (w_belt, belt), (w_belt - 0.004, belt + line), (w_win, win), (w_roof, roof)]
    return [(w_low, y, low), *((-x, y, z) for x, z in half), *((x, y, z) for x, z in half[:0:-1])]


def _liner_paint(panes):
    """The color of a face: lit windows, the door on the right from floor to roof, a line of light under the windows."""
    def paint(y, k):
        door = LINER_DOOR[0] < y < LINER_DOOR[1]
        if door and k in (1, 3):
            return PANE
        if k in (3, 7) and any(a < y < b for a, b in panes):
            return WARM
        if k in (2, 8):
            return VIOLET
        return GREY if k in (1, 3, 7, 9) else SHELL
    return paint


def _liner_end(p, s, way, marks):
    """One end of the flying bus, `way` 1 at the front and -1 at the back, with its windows in the surface."""
    outline = [(way * x, z) for x, _, z in _liner_ring(s)]
    inlay.inlay(p, GREY, lib.counter_clockwise(outline), inlay.plane((0, s[0], 0), (way, 0, 0), (0, 0, 1)), marks)


def _liner_side(p, far, s):
    """The beam on one side with its three pods, and the lamps."""
    x = s * 1.62
    block(p, SHELL, (x - 0.10, -3.20, 1.02), (x + 0.10, 3.20, 1.20), cut=0.0 if far else 0.03)
    for y in (-1.75, 1.75):
        rod(p, TRIM, (s * 1.00, y, 1.11), (s * 1.54, y, 1.11), 0.09, n=3 if far else 6)
    for role, y in (("F", -2.90), ("M", 0.0), ("R", 2.90)):
        if not far:
            rod(p, TRIM, (s * 1.68, y, 1.11), (s * 1.86, y, 1.11), 0.08, n=6)
        _pod(p, far, f"Pod_{role}{letter(s)}", (s * (2.28 if far else 2.40), y, 1.11), (0.62, 0.32, 65.0))
    p.box(WHITE_LIGHT, (s * 0.52, -5.205, 1.22), (0.34, 0.05, 0.09))
    p.box(RED_LIGHT, (s * 0.60, 5.205, 1.25), (0.30, 0.05, 0.13))


@pair("FlyingBus", "GV_FlyingBus")
def flying_bus(p, far):
    """A flying city bus: a long cabin with lit windows, three pods a side on a beam, a lit route board and a door on the right."""
    panes = LINER_FAR if far else LINER_PANES
    stations = era.with_cuts(LINER, [*LINER_DOOR, *(y for pane in panes for y in pane)])
    paint = _liner_paint(panes)
    inlay.shell(p, [_liner_ring(s) for s in stations], lambda band, k: paint((stations[band][0] + stations[band + 1][0]) / 2, k))
    _liner_end(p, stations[0], 1, [(PANE, [(-0.68, 1.52), (0.68, 1.52), (0.62, 2.04), (-0.62, 2.04)]), (CYAN, [(-0.46, 2.14), (0.46, 2.14), (0.42, 2.34), (-0.42, 2.34)])])
    _liner_end(p, stations[-1], -1, [(PANE, [(-0.60, 1.62), (0.60, 1.62), (0.56, 2.08), (-0.56, 2.08)])])
    for s in SIDES:
        _liner_side(p, far, s)
    skids(p, far, 0.92, -2.60, 2.60, 0.76, radius=0.06)
    if far:
        return p
    for y in (-2.6, 0.2, 3.0):                                              # cooling units on the roof
        block(p, TRIM, (-0.45, y - 0.55, 2.72), (0.45, y + 0.55, 2.88), cut=0.05)
    y = sum(LINER_DOOR) / 2                                                 # the edge where the door's two leaves meet, and the step under it
    sweep(p, CHROME, [(-0.99, y, 0.73), (-1.205, y, 1.42), (-1.135, y, 2.28)], 0.014, n=3)
    block(p, TRIM, (-1.30, LINER_DOOR[0] + 0.05, 0.66), (-0.90, LINER_DOOR[1] - 0.05, 0.73))
    block(p, TRIM, (-1.58, LINER_DOOR[0] + 0.05, 0.33), (-1.28, LINER_DOOR[1] - 0.05, 0.39))             # a lower step on two hangers
    for y in (LINER_DOOR[0] + 0.10, LINER_DOOR[1] - 0.10):
        rod(p, TRIM, (-1.24, y, 0.68), (-1.40, y, 0.36), 0.022, n=4)
    return p


# ===== Ground car ===================================================================================================
WEDGE = [(-2.20, 0.32, 0.74, 0.82, 0.50, 0.66, 0.60, 0.61), (-1.86, 0.22, 0.86, 0.95, 0.665, 0.76, 0.77, 0.78), (-0.90, 0.16, 0.88, 0.97, 0.69, 0.78, 0.86, 0.88),
         (1.40, 0.16, 0.88, 0.97, 0.72, 0.80, 0.94, 0.95), (2.05, 0.24, 0.86, 0.94, 0.74, 0.78, 0.96, 0.97), (2.20, 0.34, 0.78, 0.86, 0.74, 0.72, 0.92, 0.93)]
WEDGE_TOP = [(-1.10, 0.855, 0.68, 0.865, 0.64, 0.72, SCREEN), (-0.20, 1.17, 0.62, 1.27, 0.50, 0.74, WINDOW), (0.66, 1.18, 0.62, 1.29, 0.50, 0.75, PILLAR),
             (0.80, 1.18, 0.62, 1.29, 0.50, 0.75, SCREEN), (1.96, 0.965, 0.62, 0.975, 0.58, 0.68, END)]


@pair("NeonCar", "GV_GroundCar_Neon")
def ground_car(p, far):
    """A ground car of the same time: a low wedge, closed wheels with a ring of light, a bar of light across front and back."""
    if far:
        hull(p, far, WEDGE, RED, CYAN)
    else:
        _arched(p)
    era.cabin(p, WEDGE_TOP, 0.80, (RED, SHELL, PANE))
    if far:
        era.far_wheels(p, (-1.38, 1.36), 0.33, 0.985, 0.20, (era.TYRE, SHELL))
    else:
        profile = [(0.20, 0.27, era.TYRE), (0.20, 0.33, era.TYRE), (0.015, 0.33, era.TYRE), (0.0, 0.29, CYAN), (0.0, 0.255, TRIM), (0.02, 0.10, SHELL)]
        era.wheels(p, (-1.38, 1.36), 0.33, 0.96, 0.20, (0.655, 0.655), profile)
    p.box(WHITE_LIGHT, (0, -2.205, 0.545), (1.30, 0.05, 0.035))
    p.box(RED_LIGHT, (0, 2.205, 0.82), (1.34, 0.05, 0.045))
    if far:
        return p
    era.screen_frame(p, RED, (-1.10, 0.65, 0.855), (-0.20, 0.51, 1.255), 0.018)
    block(p, BLACK, (-0.50, -2.22, 0.355), (0.50, -2.10, 0.44))
    for s in SIDES:
        skin_plate(p, SHELL, s * 0.66, 0.04, [(1.72, 0.95), (2.10, 0.93), (2.20, 1.14), (1.98, 1.14)])
        p.box(BLACK, (s * 0.81, -0.62, 0.89), (0.26, 0.05, 0.03))
        p.box(SHELL, (s * 0.93, -0.64, 0.915), (0.13, 0.07, 0.09))
    p.box(SHELL, (0, 2.10, 1.15), (1.44, 0.22, 0.035))
    block(p, BLACK, (-0.55, 2.10, 0.30), (0.55, 2.19, 0.44))
    return p


def _arched(p):
    stations = era.with_arches(lit(WEDGE), (-1.38, 1.36), 0.33, 0.655)
    seams = [y + d for y in (-0.70, 0.72) for d in (-0.006, 0.006)]

    def paint(y, k):
        if k == BOTTOM:
            return SHELL
        if k in MIDDLE:
            return CYAN
        return BLACK if k in era.LOWER and min(abs(y + 0.70), abs(y - 0.72)) < 0.006 else RED
    era.body(p, era.with_cuts(stations, seams), paint, (RED, RED))


# ===== Street furniture =============================================================================================
@pair("NeonLamp", "GR_StreetLamp_Neon")
def street_lamp(p, far):
    """A dark blade of a post, bent over the road, with one unbroken strip of light up its face and along its arm. The foot is at the origin."""
    path = [(0.0, 0.0), (0.0, 5.60), (-0.55, 6.55), (-2.30, 6.90)]           # y, z of the back's line
    widths = [0.15, 0.11, 0.10, 0.06]
    deep = [0.26, 0.18, 0.16, 0.08]
    rows = []
    normals = [(-1.0, 0.0), (-0.966, -0.26), (-0.55, -0.835), (-0.19, -0.98)]
    for (y, z), w, d, (ny, nz) in zip(path, widths, deep, normals):
        front = (y + ny * d / 2, z + nz * d / 2)
        back = (y - ny * d / 2, z - nz * d / 2)
        rows.append([(-w, *front), (-w * 0.32, *front), (w * 0.32, *front), (w, *front), (w * 0.5, *back), (-w * 0.5, *back)])

    block(p, TRIM, (-0.26, -0.26, 0.0), (0.26, 0.26, 0.10), cut=0.0 if far else 0.02)
    rows[0] = [(x, y, 0.08) for x, y, _ in rows[0]]
    lib.skin(p, SHELL, rows)
    strip = [[(x, y + ny * lift, z + nz * lift) for (x, y, z), lift in ((row[1], -0.006), (row[2], -0.006), (row[2], 0.012), (row[1], 0.012))]
             for row, (ny, nz) in zip(rows, normals)]
    strip[0] = [(x, y, 0.90) for x, y, _ in strip[0]]
    strip[-1] = [(x, y + 0.03, z - 0.006) for x, y, z in strip[-1]]            # ends short of the blade's tip

    def lamp():
        lib.skin(p, CYAN, strip)
    if far:
        lamp()
        return p
    with p.part("Light", pivot=(0, 0, 0), kind="lamp", limit=0):
        lamp()
    era.light(p, "Light", (0, -1.50, 6.55), "cool", 12.0, 1.0)
    block(p, TRIM, (-0.07, 0.10, 0.50), (0.07, 0.16, 0.85))
    return p


STALL = (1.30, 0.85)                  # half the width and half the depth of the noodle stand's box


def _stall_sign(p, far):
    """A bowl with noodles and two sticks in neon, over the counter. A picture, so that it needs no writing."""
    y, z = -1.02, 2.86
    block(p, BLACK, (-0.62, y, z - 0.34), (0.62, y + 0.07, z + 0.36), cut=0.0)
    bowl = [(0.34 * cos(pi + pi * k / 6), 0.02 + 0.26 * sin(pi + pi * k / 6)) for k in range(7)]
    lines = [(RED_LIGHT, bowl, True), (AMBER, [(-0.26, 0.09), (-0.13, 0.15), (0.0, 0.09), (0.13, 0.15), (0.26, 0.09)], False), (CYAN, [(0.06, 0.12), (0.40, 0.29)], False),
             (CYAN, [(0.14, 0.10), (0.46, 0.22)], False)]
    for k, (colour, path, closed) in enumerate(lines[:3] if far else lines):
        sweep(p, colour, [(x, y - 0.008 - 0.005 * k, z + up) for x, up in path], 0.022 if not far else 0.03, n=3 if far else 4, closed=closed)


def _stall_box(p):
    """Floor, walls, counter, roof, awning and the lit menu board."""
    w, d = STALL
    block(p, TRIM, (-w - 0.03, -d + 0.18, 0.0), (w + 0.03, d + 0.03, 0.12))
    block(p, SHELL, (-w, d - 0.08, 0.10), (w, d, 2.50))
    for s in SIDES:
        x = sorted((s * w, s * (w - 0.08)))
        block(p, SHELL, (x[0], -d + 0.30, 0.10), (x[1], d - 0.07, 2.50))
    block(p, RED, (-w - 0.02, -d + 0.20, 0.10), (w + 0.02, -d + 0.34, 1.00))
    block(p, "wood_dark", (-w - 0.06, -d - 0.16, 1.00), (w + 0.06, -d + 0.42, 1.06))
    block(p, SHELL, (-w - 0.05, -d + 0.24, 2.48), (w + 0.05, d + 0.05, 2.58))
    awning = [(-d - 0.52, 2.24), (-d + 0.32, 2.50), (-d + 0.32, 2.56), (-d - 0.52, 2.30)]
    lib.prism(p, RED, awning, -w - 0.03, w + 0.03, plane="x")
    p.box(VIOLET, (0, -d - 0.535, 2.27), (2 * w + 0.02, 0.04, 0.05))
    p.box(WARM, (0, d - 0.095, 1.95), (2.20, 0.05, 0.30))                    # the lit menu board at the back


def _stall_front(p, far):
    """Two lanterns and four stools."""
    for s in SIDES:
        x = s * 1.06
        lathe(p, RED_LIGHT, [(1.86, 0.07), (1.94, 0.14), (2.06, 0.14), (2.14, 0.07)], centre=(x, -1.20), n=5 if far else 8)
        rod(p, BLACK, (x, -1.20, 2.12), (x, -1.20, 2.34), 0.012, n=3)
    stools = (-0.90, -0.30, 0.30, 0.90)
    for x in stools:
        lathe(p, ORANGE, [(0.62, 0.17), (0.69, 0.18)] if far else [(0.61, 0.13), (0.63, 0.18), (0.69, 0.18), (0.71, 0.15)], centre=(x, -1.38), n=5 if far else 8)
        lathe(p, TRIM, [(0.0, 0.16), (0.63, 0.035)] if far else [(0.0, 0.17), (0.03, 0.17), (0.05, 0.035), (0.62, 0.035)], centre=(x, -1.38), n=3 if far else 8)


def _stall_kitchen(p):
    """What only shows from near: the stove with its pots, bowls, the door at the back, the vent."""
    d = STALL[1]
    block(p, CHROME, (-1.10, 0.22, 0.12), (0.20, 0.72, 0.92))                 # the stove, with two pots and a ladle
    for x, r, h in ((-0.62, 0.20, 0.34), (-0.10, 0.20, 0.34)):
        lathe(p, TRIM, [(0.91, r), (0.91 + h, r), (0.91 + h, r - 0.02), (0.91 + h - 0.05, r - 0.02)], centre=(x, 0.46), n=10)
        for s in SIDES:
            p.box(BLACK, (x + s * (r + 0.02), 0.46, 0.91 + h - 0.06), (0.06, 0.08, 0.02))
    rod(p, CHROME, (-0.02, 0.44, 1.10), (0.10, 0.36, 1.52), 0.010, n=4)
    block(p, "wood_light", (0.28, -0.68, 1.05), (0.92, -0.46, 1.085))         # bowls ready to go out
    for x in (0.40, 0.60, 0.80):
        _bowl(p, x, -0.57, 1.083)
    for x in (-0.60, 0.60):
        _bowl(p, x, -0.86, 1.06)
        for k in SIDES:
            rod(p, "wood_light", (x + 0.14, -0.90, 1.063), (x + 0.20 + 0.01 * k, -0.68, 1.063), 0.006, n=3)
    lathe(p, "food_orange", [(1.05, 0.030), (1.16, 0.030), (1.20, 0.012)], centre=(0.0, -0.78), n=6)
    block(p, TRIM, (0.30, d - 0.01, 0.12), (1.05, d + 0.02, 2.08))             # the cook's door at the back
    p.box(CHROME, (0.40, d + 0.035, 1.05), (0.04, 0.05, 0.16))
    block(p, TRIM, (0.30, 0.10, 2.56), (0.90, 0.60, 2.80))
    lathe(p, CHROME, [(2.56, 0.10), (3.05, 0.10), (3.06, 0.15), (3.12, 0.15)], centre=(-0.36, 0.52), n=8)


@pair("NoodleStand", "GR_NoodleStand")
def noodle_stand(p, far):
    """A noodle stand: a dark box with a lit kitchen, a counter with stools in front, a slanted awning, a neon bowl, two lanterns."""
    _stall_box(p)
    _stall_sign(p, far)
    _stall_front(p, far)
    for s in SIDES:
        rod(p, TRIM, (s * 0.50, -1.00, 2.40), (s * 0.50, -0.98, 2.56), 0.025, n=3 if far else 4)
    if far:
        return p
    for s in SIDES:
        rod(p, TRIM, (s * 0.50, -0.96, 3.05), (s * 0.50, -0.30, 2.56), 0.018, n=4)
    _stall_kitchen(p)
    return p


def _bowl(p, x, y, z):
    """A bowl of noodles."""
    lathe(p, "label_white", [(z, 0.04), (z + 0.015, 0.05), (z + 0.065, 0.085)], centre=(x, y), n=8)
    lathe(p, "straw", [(z + 0.055, 0.07), (z + 0.072, 0.055)], centre=(x, y), n=6)


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Neon")
