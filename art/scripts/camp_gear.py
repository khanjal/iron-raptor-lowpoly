"""Camp light and gear: lanterns, headlamp, hatchet, folding saw, canteens, compass, maps, binoculars, poles, a bear canister, a
clothesline, a carabiner and tent pegs.

Run:  blender --python art/scripts/camp_gear.py
Sizes and parts are in docs/assets/briefs/camping.md. Front is -Y; hand tools lie flat on z = 0 with their profile up. Dials, map
colours and lens glints are colour in the surface; there is no text.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camp_cook as cook
import camp_lib as cloth
import fresh_inlay as inlay
import fresh_lib as lib
import nature_lib as nat
import nature_wood as wood
from fresh_lib import Prop, block, prism
from mathutils import Vector

IRON, STEEL, DARK, RUBBER = "metal_dark", "metal_galv", "black", "rubber"
GREEN, BLUE, RED, WHITE = "tractor_green", "truck_blue", "label_red", "paint_white"
GLASS, LIT, LENS = "clear_glass", "glow_amber", "glass"
DRUM = "alien_dark"
WOOD, LOG, LEATHER, ORANGE = "wood_light", "log", "dark_brown", "basket_orange"
PAPER, WATER, FOREST, PATH, HILL = "paper", "water_blue", "fabric_green", "barn_red", "tan"
HINGE = "hinge"
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


def glow(p, at, reach, shape="point"):
    """A lamp's light marker."""
    p.emit("light", "Lamp", pos=at, colour="warm", range=reach, intensity=1.0, flicker=False, when="on", shape=shape)


def lamp_switch(p, at):
    """The button that turns the lamp on and off."""
    p.emit("switch", "Switch", pos=at, controls=["Lamp"], action="toggle", by=["human", "alien"])


def _face_up(z):
    return inlay.plane((0, 0, z), (1, 0, 0), (0, 1, 0))


def _flat(p, colour, outline, z0, z1, bevel=0.0):
    prism(p, colour, outline, z0, z1, bevel=bevel)


# ---- lanterns ----------------------------------------------------------------------------------------------------------------------

@piece("LanternGas01")
def lantern_gas():
    """A pressure lantern: green tank, pump and valve, a glass globe round the mantle, cage wires, a vented cap and a bail."""
    p = Prop("CP_LanternGas_01")
    cook.turned(p, [(0.0, 0.07), (0.012, 0.083), (0.05, 0.085), (0.068, 0.076), (0.076, 0.045)], [IRON, GREEN, GREEN, GREEN], n=14,
                caps=(IRON, GREEN))
    cook.tube(p, IRON, [(0.07, 0.0, 0.035), (0.102, 0.0, 0.035)], 0.011, n=8)
    cook.tube(p, DARK, [(0.099, 0.0, 0.035), (0.115, 0.0, 0.035)], 0.017, n=8)
    cook.turned(p, [(0.066, 0.015), (0.085, 0.015), (0.09, 0.01)], STEEL, n=8, centre=(-0.052, 0.0))
    cook.tube(p, IRON, [(0.0, -0.078, 0.038), (0.0, -0.098, 0.038)], 0.007, n=6)
    cook.tube(p, RED, [(0.0, -0.096, 0.038), (0.0, -0.112, 0.038)], 0.017, n=8)
    cook.turned(p, [(0.072, 0.05), (0.09, 0.066), (0.098, 0.064)], IRON, n=14)
    cook.turned(p, [(0.094, 0.009), (0.142, 0.008)], STEEL, n=6)
    cook.turned(p, [(0.139, 0.01), (0.152, 0.024), (0.17, 0.023), (0.187, 0.009)], LIT, n=8)
    cook.pipe(p, GLASS, [(0.0, 0.0, 0.095), (0.0, 0.0, 0.212)], 0.062, 0.059, n=14)
    for k in range(4):
        a = pi / 4 + pi / 2 * k
        x, y = 0.068 * cos(a), 0.068 * sin(a)
        cook.tube(p, STEEL, [(x, y, 0.062), (x, y, 0.218)], 0.0035, n=4)
    cook.torus(p, STEEL, (0.0, 0.0, 0.152), 0.069, 0.0028, n=14, m=4)
    cook.turned(p, [(0.208, 0.066), (0.214, 0.096), (0.222, 0.096), (0.25, 0.052), (0.254, 0.04), (0.272, 0.038), (0.28, 0.045),
                    (0.29, 0.02)], [IRON, GREEN, GREEN, IRON, DARK, IRON, GREEN], n=14, caps=(IRON, GREEN))
    cook.turned(p, [(0.287, 0.01), (0.302, 0.012), (0.308, 0.006)], STEEL, n=8)
    cook.bail(p, 0.09, 0.218, 0.13, steps=10)
    glow(p, (0, 0, 0.162), 6)
    return p


def _electric(p, lift):
    """An LED lantern whose globe stands `lift` out of its base."""
    cook.turned(p, [(0.0, 0.056), (0.008, 0.062), (0.044, 0.062), (0.054, 0.054)], [DARK, BLUE, BLUE], n=14, caps=(DARK, BLUE))
    block(p, ORANGE, (-0.014, -0.067, 0.018), (0.014, -0.058, 0.034), cut=0.003)
    top = 0.052 + lift
    cook.turned(p, [(0.05, 0.016), (top - lift * 0.3, 0.012), (top - lift * 0.15, 0.006)], LIT, n=8)
    cook.pipe(p, GLASS, [(0.0, 0.0, 0.05), (0.0, 0.0, top + 0.004)], 0.046, 0.043, n=14)
    for k in range(4):
        a = pi / 4 + pi / 2 * k
        x, y = 0.05 * cos(a), 0.05 * sin(a)
        cook.tube(p, IRON, [(x, y, 0.046), (x, y, top + 0.008)], 0.004, n=4)
    cook.turned(p, [(top, 0.055), (top + 0.006, 0.062), (top + 0.022, 0.058), (top + 0.034, 0.036)], [BLUE, BLUE, BLUE], n=14,
                caps=(IRON, IRON))
    return top


@piece("LanternElectric01")
def lantern_electric():
    """An LED lantern standing open, its bail up."""
    p = Prop("CP_LanternElectric_01")
    top = _electric(p, 0.115)
    cook.ears(p, IRON, 0.052, top + 0.016)
    cook.bail(p, 0.055, top + 0.016, 0.075, steps=10)
    glow(p, (0, 0, 0.11), 5)
    lamp_switch(p, (0.0, -0.067, 0.026))
    return p


@piece("LanternElectric02")
def lantern_folded():
    """The LED lantern pushed down into its base, the bail lying over the cap."""
    p = Prop("CP_LanternElectric_02")
    top = _electric(p, 0.028)
    cook.ears(p, IRON, 0.052, top + 0.016)
    z = top + 0.038
    path = [(-0.06, 0.0, top + 0.016), (-0.062, 0.0, z)]
    path += [(-0.06 * cos(pi * i / 8), 0.048 * sin(pi * i / 8), z) for i in range(1, 8)]
    path += [(0.062, 0.0, z), (0.06, 0.0, top + 0.016)]
    cook.tube(p, IRON, path, 0.0045, n=5)
    glow(p, (0, 0, 0.06), 3)
    lamp_switch(p, (0.0, -0.067, 0.026))
    return p


def _band_section(a):
    """The cross section of the headlamp's strap at angle `a` round its loop."""
    x, y = 0.085 * cos(a), 0.1 * sin(a)
    out = Vector((x / 0.085 ** 2, y / 0.1 ** 2, 0)).normalized() * 0.0028
    here = Vector((x, y, 0))
    return [here - out, here + out, here + out + UP * 0.024, here - out + UP * 0.024]


@piece("Headlamp01")
def headlamp():
    """A head torch lying on its elastic band."""
    p = Prop("CP_Headlamp_01")
    n = 20
    rings = [_band_section(2 * pi * i / max(1, n)) for i in range(n)]
    shell = nat.Shell()
    rows = [[shell.vert(pt) for pt in ring] for ring in rings]
    for i, (a, b) in enumerate(zip(rows, rows[1:] + rows[:1])):
        for k in range(4):
            shell.face((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]), ORANGE if k == 1 and i % 5 == 0 else IRON)
    shell.commit(p)
    block(p, RUBBER, (-0.036, -0.128, 0.0), (0.036, -0.096, 0.046), cut=0.008)
    cook.tube(p, STEEL, [(0.0, -0.124, 0.023), (0.0, -0.137, 0.023)], 0.019, n=10)
    inlay.slab(p, LENS, inlay.regular(10, 0.0145), inlay.plane((0, -0.1385, 0.023), (1, 0, 0), (0, 0, 1)), 0.002,
               [(WHITE, [(-0.008, 0.002), (-0.002, 0.008), (0.001, 0.005), (-0.005, -0.001)])])
    block(p, ORANGE, (-0.012, -0.12, 0.043), (0.012, -0.105, 0.052), cut=0.003)
    glow(p, (0, -0.15, 0.023), 8, shape="spot")
    lamp_switch(p, (0.0, -0.1125, 0.052))
    return p


# ---- hand tools --------------------------------------------------------------------------------------------------------------------

@piece("Hatchet01")
def hatchet():
    """A hatchet lying on its side: a flared head with a ground edge on a curved handle with a wrapped grip."""
    p = Prop("CP_Hatchet_01")
    head = [(-0.022, 0.036), (0.026, 0.036), (0.026, 0.02), (0.021, -0.022), (0.03, -0.055), (0.05, -0.094), (0.02, -0.108),
            (-0.018, -0.113), (-0.055, -0.1), (-0.034, -0.062), (-0.02, -0.024), (-0.022, 0.02)]
    edge = [(0.05, -0.094), (0.02, -0.108), (-0.018, -0.113), (-0.055, -0.1), (-0.044, -0.082), (-0.016, -0.091), (0.014, -0.087),
            (0.041, -0.075)]
    inlay.slab(p, IRON, head, _face_up(0.03), 0.03, [(STEEL, edge)])
    handle = [(-0.017, -0.017), (0.015, -0.015), (0.14, -0.012), (0.25, -0.02), (0.32, -0.03), (0.372, -0.036), (0.376, 0.008),
              (0.34, 0.001), (0.3, 0.007), (0.2, 0.016), (0.05, 0.013), (-0.017, 0.017)]
    _flat(p, WOOD, handle, 0.004, 0.027, bevel=0.006)
    grip = [(0.262, -0.0235), (0.32, -0.0325), (0.374, -0.0385), (0.378, 0.0105), (0.34, 0.0035), (0.3, 0.0095), (0.262, 0.0125)]
    _flat(p, LEATHER, grip, 0.0, 0.031, bevel=0.006)
    cook.tube(p, IRON, [(-0.017, 0.0, 0.0155), (-0.022, 0.0, 0.0155)], 0.009, n=6)
    return p


@piece("FoldingSaw01")
def folding_saw():
    """A folding saw lying open: an orange pistol grip in two plates, and a toothed blade that swings into the slot between them."""
    p = Prop("CP_FoldingSaw_01")
    grip = [(0.022, 0.022), (-0.2, 0.022), (-0.245, 0.012), (-0.258, -0.036), (-0.228, -0.046), (-0.198, -0.024), (-0.05, -0.021),
            (0.022, -0.022)]
    _flat(p, ORANGE, grip, 0.0, 0.007, bevel=0.002)
    _flat(p, ORANGE, grip, 0.018, 0.025, bevel=0.002)
    block(p, DARK, (-0.2, 0.018, 0.005), (0.018, 0.0215, 0.02))
    butt = [(-0.214, 0.018), (-0.243, 0.01), (-0.254, -0.034), (-0.23, -0.042), (-0.214, -0.018)]
    _flat(p, DARK, butt, 0.005, 0.02)
    cook.tube(p, IRON, [(0.0, 0.0, 0.0), (0.0, 0.0, 0.027)], 0.007, n=8)
    with p.part("Blade", pivot=(0, 0, 0.0125), kind=HINGE, axis="z", limit=-180):
        teeth = []
        for i in range(9):
            x = 0.03 + i * 0.019
            teeth += [(x, -0.012), (x + 0.015, -0.017)]
        outline = [(-0.012, -0.012)] + teeth + [(0.212, -0.008), (0.204, 0.01), (0.1, 0.017), (-0.012, 0.012)]
        _flat(p, STEEL, outline, 0.0105, 0.0145)
    return p


def _round_outline(radius, z, floor_cut, n=20):
    """The (x, z) outline of a flask: a circle about height z, flat where it stands."""
    return [(radius * cos(2 * pi * k / max(1, n) + pi / max(1, n) - pi / 2), max(floor_cut, z + radius * sin(2 * pi * k / max(1, n) + pi / max(1, n) - pi / 2)))
            for k in range(n)]


@piece("Canteen01")
def canteen():
    """A round water canteen in a cloth cover, a webbing strap round its edge and a screw cap."""
    p = Prop("CP_Canteen_01")
    radius, centre = 0.09, 0.086
    prism(p, FOREST, _round_outline(radius, centre, 0.0), -0.032, 0.032, bevel=0.016, plane="y")
    turns = [radians(115 + 310 * k / 14) for k in range(15)]
    band = [(radius * cos(a), 0.0, max(0.0112, centre + radius * sin(a))) for a in turns]
    cook.tube(p, LEATHER, band, 0.006, n=5, flat=1.8)
    cook.turned(p, [(centre + radius - 0.006, 0.019), (centre + radius + 0.012, 0.016), (centre + radius + 0.018, 0.015)], STEEL,
                n=10)
    cook.turned(p, [(centre + radius + 0.015, 0.02), (centre + radius + 0.035, 0.02), (centre + radius + 0.039, 0.015)], DARK,
                n=10)
    cook.turned(p, [(0.012, 0.007), (0.016, 0.006)], HILL, n=6)
    prism(p, HILL, inlay.rect(-0.018, centre + 0.028, 0.018, centre + 0.064), -0.035, -0.029, plane="y")
    cook.tube(p, STEEL, [(0.0, -0.033, centre + 0.038), (0.0, -0.0385, centre + 0.038)], 0.007, n=8)
    return p


@piece("Canteen02")
def bottle():
    """A metal drinking bottle with a painted body and a loop on its cap."""
    p = Prop("CP_Canteen_02")
    profile = [(0.0, 0.033), (0.007, 0.038), (0.07, 0.038), (0.12, 0.038), (0.196, 0.038), (0.214, 0.03), (0.226, 0.018),
               (0.236, 0.017)]
    cook.turned(p, profile, [STEEL, RED, WHITE, RED, RED, STEEL, STEEL], n=16, caps=(STEEL, STEEL))
    cook.turned(p, [(0.233, 0.022), (0.258, 0.022), (0.263, 0.016)], DARK, n=12)
    cook.torus(p, DARK, (0.0, 0.0, 0.273), 0.013, 0.0045, n=10, m=5, across=(1, 0, 0), along=(0, 0, 1))
    return p


@piece("Compass01")
def compass():
    """A pocket compass, its lid open: a dial with cardinal ticks and a red and white needle."""
    p = Prop("CP_Compass_01")
    cook.turned(p, [(0.0, 0.03), (0.003, 0.034), (0.016, 0.034), (0.016, 0.029), (0.011, 0.029)], [FOREST, FOREST, STEEL, IRON],
                n=16, caps=(FOREST, IRON))
    marks = [(DARK, [(-0.0015, 0.021), (0.0015, 0.021), (0.0015, 0.027), (-0.0015, 0.027)]),
             (DARK, [(-0.0015, -0.027), (0.0015, -0.027), (0.0015, -0.021), (-0.0015, -0.021)]),
             (DARK, [(0.021, -0.0015), (0.027, -0.0015), (0.027, 0.0015), (0.021, 0.0015)]),
             (DARK, [(-0.027, -0.0015), (-0.021, -0.0015), (-0.021, 0.0015), (-0.027, 0.0015)]),
             (RED, [(-0.005, 0.0), (0.005, 0.0), (0.0, 0.019)]),
             (IRON, [(-0.005, 0.0), (0.0, -0.019), (0.005, 0.0)])]
    inlay.slab(p, PAPER, inlay.regular(16, 0.0295), _face_up(0.0138), 0.0035, marks)
    cook.turned(p, [(0.013, 0.003), (0.0155, 0.002)], "gold", n=6)
    hinge = (0.0, 0.036, 0.016)
    cook.tube(p, STEEL, [(-0.012, hinge[1], hinge[2]), (-0.004, hinge[1], hinge[2])], 0.0035, n=6)
    cook.torus(p, STEEL, (0.0, -0.044, 0.003), 0.01, 0.0028, n=10, m=4)
    with p.part("Lid", pivot=hinge, kind=HINGE, axis="x", limit=-120, rest=-120):
        cook.turned(p, [(0.0165, 0.032), (0.019, 0.034), (0.024, 0.029)], [FOREST, FOREST], n=16, caps=(STEEL, FOREST))
        cook.tube(p, STEEL, [(-0.0035, hinge[1], hinge[2]), (0.012, hinge[1], hinge[2])], 0.0038, n=6)
        block(p, FOREST, (-0.004, 0.028, 0.0172), (0.01, 0.037, 0.0198))
    return p


# ---- maps --------------------------------------------------------------------------------------------------------------------------

# the open map: woods, hill, river and road as outlines in the sheet's own plane, so they run on across its folds
WOODS = (
    [(-0.262, 0.118), (-0.236, 0.172), (-0.176, 0.185), (-0.118, 0.158), (-0.11, 0.108), (-0.148, 0.074), (-0.22, 0.078)],
    [(0.118, -0.07), (0.158, -0.028), (0.226, -0.034), (0.262, -0.086), (0.236, -0.14), (0.17, -0.138), (0.128, -0.116)],
)
HILL_SHAPE = [(0.018, 0.112), (0.046, 0.162), (0.098, 0.172), (0.142, 0.138), (0.134, 0.096), (0.082, 0.076), (0.038, 0.082)]
RIVER = ((-0.33, 0.04), (-0.2, -0.004), (-0.095, -0.082), (0.03, -0.104), (0.112, -0.17), (0.14, -0.24))
ROAD = ((-0.232, -0.24), (-0.128, -0.104), (-0.066, 0.016), (0.072, 0.036), (0.19, 0.096), (0.33, 0.15))
# the folds: their places across and up the sheet, and how high each stands
FOLDS_X = ((-0.3, 0.0), (-0.152, 0.016), (0.004, 0.002), (0.149, 0.018), (0.3, 0.004))
FOLDS_Y = ((-0.21, 0.0), (0.003, 0.007), (0.21, 0.0))


def _band(path, width):
    """A bent line of even width as one four-cornered piece for each straight, neighbours meeting in a mitre."""
    pts = [Vector(q) for q in path]
    ways = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    normals = [Vector((-way.y, way.x)) for way in [ways[0]] + ways + [ways[-1]]]
    sides = [(one + two) * (width / 2 / (1 + one.dot(two))) for one, two in zip(normals, normals[1:])]
    return [[tuple(a - u), tuple(b - v), tuple(b + v), tuple(a + u)]
            for a, b, u, v in zip(pts, pts[1:], sides, sides[1:])]


def _rounded(shape):
    """A polygon with every corner cut off a quarter of the way along its sides."""
    out = []
    for (ax, ay), (bx, by) in zip(shape, shape[1:] + shape[:1]):
        out += [(ax + (bx - ax) * t, ay + (by - ay) * t) for t in (0.25, 0.75)]
    return out


def _chart():
    marks = [(FOREST, _rounded(wood_shape)) for wood_shape in WOODS] + [(HILL, _rounded(HILL_SHAPE))]
    marks += [(WATER, part) for part in _band(RIVER, 0.03)]
    return marks + [(PATH, part) for part in _band(ROAD, 0.011)]


def _key(u, v):
    return round(u, 5), round(v, 5)


def _panel(p, across, up, marks, thick):
    """One flat leaf between two folds each way: the printed face and the plain back. Returns its edges as {(from, to): points}."""
    (u0, a), (u1, b) = across
    (v0, c), (v1, d) = up

    def place(u, v, drop=0.0):
        return Vector((u, v, thick - drop + a + (b - a) * (u - u0) / (u1 - u0) + c + (d - c) * (v - v0) / (v1 - v0)))

    cut = [(colour, inlay.clip(poly, (u0, v0), (u1, v1))) for colour, poly in marks]
    cut = [(colour, poly) for colour, poly in cut if len(poly) > 2 and abs(lib.area(poly)) > 1e-7]
    points, tris = inlay.inlay(p, PAPER, inlay.rect(u0, v0, u1, v1), place, cut)
    edges = {}
    for i, j, k, _ in tris:
        for m, n in ((i, j), (j, k), (k, i)):
            edges[_key(*points[m]), _key(*points[n])] = points[m], points[n]
    rim = {start: points_ for (start, end), points_ in edges.items() if (end, start) not in edges}
    loop = [next(iter(rim))]
    while len(loop) < len(rim):
        loop.append(_key(*rim[loop[-1]][1]))
    back, under = inlay.triangulate([rim[key][0] for key in loop])
    for i, j, k, _ in under:
        inlay.face(p, PAPER, [place(*back[n], thick) for n in (k, j, i)])
    return {(start, _key(*end[1])): (place(*end[0]), place(*end[1])) for start, end in rim.items()}


@piece("Map01")
def map_open():
    """A walking map spread out, its old folds standing as soft ridges."""
    p = Prop("CP_Map_01")
    thick, marks, edges = 0.002, _chart(), {}
    for across in zip(FOLDS_X, FOLDS_X[1:]):
        for up in zip(FOLDS_Y, FOLDS_Y[1:]):
            edges.update(_panel(p, across, up, marks, thick))
    drop = Vector((0, 0, thick))
    for (start, end), (a, b) in edges.items():
        if (end, start) not in edges:
            inlay.face(p, PAPER, [b, a, a - drop, b - drop])
    return p


@piece("Map02")
def map_folded():
    """The map folded up: three leaves of paper and a cover with a lake, a wood and a path on it."""
    p = Prop("CP_Map_02")
    _flat(p, PAPER, inlay.rect(-0.06, -0.105, 0.06, 0.105), 0.0, 0.0045)
    _flat(p, PAPER, [(-0.057, -0.107), (0.062, -0.103), (0.058, 0.107), (-0.061, 0.103)], 0.004, 0.0085)
    cover = [(-0.059, -0.103), (0.059, -0.106), (0.061, 0.103), (-0.057, 0.106)]
    marks = [(WATER, [(-0.048, -0.07), (-0.01, -0.082), (0.008, -0.045), (-0.02, -0.02), (-0.046, -0.038)]),
             (FOREST, [(0.0, 0.02), (0.045, 0.012), (0.05, 0.06), (0.018, 0.075)]),
             (PATH, [(-0.048, 0.085), (-0.038, 0.09), (0.0, 0.0), (0.04, -0.075), (0.03, -0.08), (-0.01, -0.006)]),
             (BLUE, [(-0.046, 0.045), (-0.012, 0.045), (-0.012, 0.062), (-0.046, 0.062)])]
    inlay.slab(p, HILL, cover, _face_up(0.0135), 0.0055, marks)
    return p


# ---- binoculars --------------------------------------------------------------------------------------------------------------------

@piece("Binoculars01")
def binoculars():
    """A pair of binoculars lying on their barrels: broad objectives, prism bodies, narrow eyepieces and a focus wheel."""
    p = Prop("CP_Binoculars_01")
    for side in (-1, 1):
        x = 0.046 * side
        lib.lathe(p, DARK, [(-0.095, 0.029), (-0.092, 0.033), (-0.07, 0.033), (-0.04, 0.028)], centre=(x, 0.033), axis="y", n=14)
        prism(p, FOREST, lib.chamfered(x, 0.033, 0.033, 0.029, 0.012), -0.045, 0.034, bevel=0.007, plane="y")
        lib.lathe(p, DARK, [(0.03, 0.02), (0.06, 0.016), (0.066, 0.016)], centre=(x * 0.82, 0.04), axis="y", n=10)
        lib.lathe(p, RUBBER, [(0.062, 0.02), (0.066, 0.023), (0.088, 0.023)], centre=(x * 0.82, 0.04), axis="y", n=10)
        inlay.slab(p, LENS, inlay.regular(14, 0.025), inlay.plane((x, -0.0958, 0.033), (1, 0, 0), (0, 0, 1)), 0.0025,
                   [(WHITE, [(-0.015, 0.003), (-0.004, 0.015), (0.002, 0.012), (-0.01, -0.001)])])
    block(p, IRON, (-0.018, -0.03, 0.032), (0.018, 0.044, 0.05), cut=0.004)
    cook.tube(p, RUBBER, [(-0.013, 0.028, 0.057), (0.013, 0.028, 0.057)], 0.014, n=12)
    return p


# ---- poles and canister ------------------------------------------------------------------------------------------------------------

def _pole(p, y, turn):
    """One trekking pole lying along x, resting on its grip and its basket."""
    def at(x):
        return (x, y, 0.017 + 0.019 * (x + 0.6) / 1.08)

    cook.tube(p, RUBBER, [at(-0.6), at(-0.585), at(-0.5), at(-0.47)], (0.017, 0.015, 0.0145, 0.011), n=8)
    cook.tube(p, ORANGE, [at(-0.475), at(-0.1)], 0.0095, n=8)
    cook.tube(p, IRON, [at(-0.125), at(-0.09)], 0.0115, n=8)
    cook.tube(p, STEEL, [at(-0.1), at(0.54)], 0.0075, n=8)
    x, _, z = at(0.48)
    cook.tube(p, DARK, [(x - 0.004, y, z), (x + 0.005, y, z)], (0.036, 0.034), n=10)
    cook.tube(p, DARK, [at(0.535), at(0.58)], (0.006, 0.0025), n=6)
    cook.torus(p, DARK, (-0.628, y + 0.012 * turn, 0.0045), 0.032, 0.0045, n=12, m=4, stretch=1.2)


@piece("TrekkingPoles01")
def poles():
    """A pair of trekking poles lying side by side."""
    p = Prop("CP_TrekkingPoles_01")
    for y, turn in ((-0.05, -1), (0.05, 1)):
        _pole(p, y, turn)
    return p


@piece("WalkingStick01")
def walking_stick():
    """A peeled walking stick with a knob, a leather wrist loop and a steel ferrule."""
    p = Prop("CP_WalkingStick_01")
    path = [(-0.66, 0.0, 0.026), (-0.4, 0.014, 0.021), (-0.1, -0.012, 0.019), (0.25, 0.01, 0.017), (0.66, -0.004, 0.014)]
    rings = wood.grounded(wood.wood_rings(path, (0.022, 0.019, 0.018, 0.016, 0.013), 8, 610, rough=0.09))
    nat.Shell().loft(rings, wood.strips(8, 4, 5, base=LOG, other=WOOD), caps=(LOG, WOOD)).commit(p)
    cook.tube(p, LOG, [(-0.69, -0.001, 0.028), (-0.668, 0.0, 0.031), (-0.63, 0.002, 0.025)], (0.022, 0.031, 0.02), n=8)
    cook.tube(p, LEATHER, [(-0.56, 0.005, 0.024), (-0.48, 0.01, 0.023)], 0.023, n=8)
    loop = [(-0.53, 0.026, 0.02), (-0.55, 0.07, 0.006), (-0.51, 0.1, 0.005), (-0.47, 0.07, 0.006), (-0.5, 0.028, 0.02)]
    cook.tube(p, LEATHER, loop, 0.005, n=5)
    cook.tube(p, STEEL, [(0.63, -0.003, 0.015), (0.69, -0.006, 0.014)], (0.0145, 0.008), n=8)
    return p


@piece("BearCanister01")
def bear_canister():
    """A bear-proof food barrel: a smooth dark drum, a screw lid with three coin locks and a label."""
    p = Prop("CP_BearCanister_01")
    profile = [(0.0, 0.095), (0.02, 0.112), (0.09, 0.116), (0.16, 0.116), (0.245, 0.112), (0.268, 0.1)]
    cook.turned(p, profile, [DARK, DRUM, WHITE, DRUM, DRUM], n=18, caps=(DARK, DARK))
    cook.turned(p, [(0.264, 0.106), (0.29, 0.106), (0.298, 0.098)], [DARK, IRON], n=18, caps=(DARK, DARK))
    turns = [radians(90 + 120 * k) for k in range(3)]
    marks = [mark for x, y in ((0.066 * cos(a), 0.066 * sin(a)) for a in turns)
             for mark in ((STEEL, inlay.regular(8, 0.018, x, y)),
                          (DARK, inlay.rect(x - 0.011, y - 0.0028, x + 0.011, y + 0.0028)))]
    inlay.slab(p, IRON, inlay.regular(18, 0.09), _face_up(0.3015), 0.0045, marks)
    return p


# ---- clothesline, carabiner, pegs ------------------------------------------------------------------------------------------------

def _cord_height(x):
    return 1.44 - 0.11 * (1 - (x / 1.2) ** 2)


def _fold_point(x, j, y, drop):
    """A point of a towel's fold `j` across, `drop` under the cord and `y` from it."""
    wave = 0.008 * sin(pi * j) if drop < 0.1 else 0.012 * (-1) ** j
    return x, y + wave, _cord_height(x) - drop


def _towel(p, x0, x1, front, back, colour, stripe):
    """A towel folded over the cord between x0 and x1, hanging `front` in front and `back` behind."""
    cols = 4
    rows = []
    for y, drop in ((0.03, back), (0.022, back * 0.55), (0.014, 0.05), (0.0, -0.0125), (-0.014, 0.05), (-0.022, front * 0.55),
                    (-0.03, front)):
        rows += [[_fold_point(x0 + (x1 - x0) * j / max(1, cols), j, y, drop) for j in range(cols + 1)]]
    sheet = cloth.Cloth()
    sheet.grid(rows, lambda i, j: stripe if i in (0, 5) else colour)
    mid = (x0 + x1) / 2
    sheet.commit(p, thick=0.007, inside=(mid, 0.0, _cord_height(mid) - 0.2))


def _peg(p, x):
    z = _cord_height(x)
    block(p, WOOD, (x - 0.007, -0.022, z - 0.026), (x + 0.007, -0.006, z + 0.036), cut=0.003)
    block(p, WOOD, (x - 0.007, 0.006, z - 0.026), (x + 0.007, 0.022, z + 0.036), cut=0.003)
    block(p, STEEL, (x - 0.0085, -0.012, z + 0.012), (x + 0.0085, 0.012, z + 0.022))


@piece("Clothesline01")
def clothesline():
    """A cord between two posts wedged with stones, with two towels pegged over it."""
    p = Prop("CP_Clothesline_01")
    rng = Random(620)
    for side in (-1, 1):
        x = 1.2 * side
        cook.turned(p, [(0.0, 0.032), (0.7, 0.028), (1.48, 0.025), (1.5, 0.018)], [LOG, LOG, WOOD], n=8, centre=(x, 0.0),
                    caps=(LOG, WOOD))
        cook.torus(p, WHITE, (x, 0.0, 1.44), 0.028, 0.006, n=10, m=4)
        for k in range(3):
            a = radians(120 * k + (20 if side > 0 else 80))
            points = nat.rock_points((0.11, 0.09, 0.07), 630 + k + side, 7, sink=0.3)
            spot = Vector((x + cos(a) * 0.065, sin(a) * 0.065, 0))
            nat.shell_of(nat.weld([pt + spot for pt in points], 0.03), ("rock", "fur_grey", "concrete")[rng.randrange(3)]).commit(p)
    xs = [-1.175 + 2.35 * i / 10 for i in range(11)]
    cook.tube(p, WHITE, [(x, 0.0, _cord_height(x)) for x in xs], 0.0055, n=4)
    _towel(p, -0.82, -0.28, 0.6, 0.45, RED, WHITE)
    _towel(p, 0.08, 0.72, 0.42, 0.55, BLUE, "lamp_shade")
    for x in (-0.77, -0.33, 0.13, 0.67, 0.92, 1.0):
        _peg(p, x)
    return p


@piece("Carabiner01")
def carabiner():
    """A snap link lying flat: a red D-shaped frame and a sprung gate."""
    p = Prop("CP_Carabiner_01")
    z = 0.0075
    path = [(0.028, -0.032, z), (0.028, -0.038, z), (0.022, -0.048, z), (0.0, -0.056, z), (-0.024, -0.048, z), (-0.032, -0.03, z), (-0.032, 0.03, z),
            (-0.024, 0.05, z), (0.0, 0.06, z), (0.024, 0.054, z), (0.034, 0.044, z), (0.028, 0.037, z), (0.028, 0.0335, z)]
    cook.tube(p, RED, path, 0.0072, n=8)
    with p.part("Gate", pivot=(0.028, -0.032, z), kind=HINGE, axis="z", limit=30):
        cook.tube(p, STEEL, [(0.028, -0.033, z), (0.028, 0.0333, z)], 0.0052, n=8)
        cook.tube(p, IRON, [(0.028, 0.0, z), (0.028, 0.018, z)], 0.0064, n=8)
    return p


@piece("TentPegs01")
def pegs():
    """Five tent pegs laid side by side and a rubber mallet."""
    p = Prop("CP_TentPegs_01")
    for i in range(5):
        x = -0.16 + 0.034 * i
        shift = 0.012 * (i % 2)
        path = [(x + 0.016, 0.07 + shift, 0.0055), (x + 0.015, 0.098 + shift, 0.0055), (x, 0.102 + shift, 0.0055),
                (x, -0.085 + shift, 0.0055), (x, -0.125 + shift, 0.0055)]
        cook.tube(p, STEEL, path, (0.0055, 0.0055, 0.0058, 0.0055, 0.0012), n=6)
    # a cord band round the five, and the mallet's handle lying against it
    block(p, LEATHER, (-0.167, -0.012, 0.0), (-0.017, 0.008, 0.0128), cut=0.003)
    cx, cy = 0.04, 0.07
    lib.tube(p, RUBBER, "x", [(cx - 0.065, 0.032, 0.032, cy, 0.04), (cx - 0.055, 0.04, 0.04, cy, 0.04),
                             (cx + 0.055, 0.04, 0.04, cy, 0.04), (cx + 0.065, 0.032, 0.032, cy, 0.04)], n=12)
    cook.tube(p, WOOD, [(cx, cy - 0.03, 0.039), (cx - 0.05, -0.14, 0.022)], (0.015, 0.013), n=8)
    cook.tube(p, LEATHER, [(cx - 0.043, -0.128, 0.0235), (cx - 0.08, -0.215, 0.018)], (0.017, 0.018), n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
