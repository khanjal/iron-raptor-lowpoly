"""The gym and the game room of an office: a desk bike, a desk treadmill, a rack of dumbbells, a bench with a barbell, kettlebells,
a table tennis table, a pool table, a rack for cues, a chess table and a photo booth.

Run:  python art/scripts/commons_room.py
Blender axes, metres. Whoever uses a machine or the bench comes from -Y and looks to +Y, as at the desks; the tables are played along X.
Parts, sizes and sources: docs/assets/briefs/commons-room.md.
"""

from math import cos, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from appliance_kit import painted
from cube_lib import Prop, word
from furniture_shapes import extrude, pad, tube

PIECES, piece = lib.registry()
BLACK, DARK, STEEL, WHITE, BOARD = "black", "metal_dark", "metal_galv", "paint_white", "laminate"
ACCENT, WALNUT, RUBBER = "truck_blue", "wood_dark", "rubber"
FOLDER = "Props"
DESK = 1.18                      # the top of the board on the two machines: elbow height on the saddle, and on the belt


def _bar(p, colour, a, b, radius, n=8):
    lib.rod(p, colour, a, b, radius, n=n)


def _disc(p, colour, axis, at, radius, half, n=12, centre=(0.0, 0.0)):
    """A round plate across `axis` from at - half to at + half, its edges broken. centre: its place in the other two axes."""
    edge = min(half * 0.5, 0.008)
    lib.lathe(p, colour, [(at - half, radius - edge), (at - half + edge, radius), (at + half - edge, radius), (at + half, radius - edge)],
              centre=centre, axis=axis, n=n)


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _display(p, x, y, z, w=0.20, h=0.11):
    """A small display that stands on the back edge of the board and looks at the person: bars of a workout drawn into its face."""
    bars = [("glow_cyan", _rect(x - w * 0.40 + k * w * 0.11, z + 0.02, x - w * 0.40 + k * w * 0.11 + w * 0.07, z + 0.02 + h * tall))
            for k, tall in enumerate((0.2, 0.32, 0.45, 0.62, 0.4, 0.55, 0.3))]
    painted(p, BLACK, _rect(x - w / 2, z, x + w / 2, z + h), bars, lambda u, v: (u, y, v), (0, -1, 0), depth=(0, 0.022, 0))


# ===== The machines ===================================================================================================================
CRANK, ARM = (-0.02, 0.33), 0.165                # the crank's axle (y, z), and how long its arms are
AXLE, WHEEL = (0.30, 0.33), 0.205                # the flywheel's
FORWARD = (-1, 0, 0)                             # the axis about which a wheel turns to ride towards +Y; the pedals turn the other way, so they stay level


@piece("DeskBike")
def desk_bike():
    """An exercise bike with a board over the handlebar to work on. The crank turns with its pedals, and the flywheel."""
    p = Prop("GS_DeskBike_01")
    for y in (-0.48, 0.60):
        _bar(p, DARK, (-0.25, y, 0.036), (0.25, y, 0.036), 0.028)
        for s in (-1, 1):
            _disc(p, RUBBER, "x", s * 0.262, 0.036, 0.016, n=8, centre=(y, 0.036))
    lib.block(p, DARK, (-0.035, -0.48, 0.045), (0.035, 0.60, 0.100), cut=0.008)
    # the seat tube, the saddle on its post, and the tube from there to the column
    _bar(p, DARK, (0, 0.00, 0.08), (0, -0.155, 0.66), 0.032)
    _bar(p, STEEL, (0, -0.150, 0.64), (0, -0.205, 0.855), 0.021)
    pad(p, BLACK, (0, -0.245, 0.880), (0.215, 0.215, 0.060), c=0.06, e=0.02)
    pad(p, BLACK, (0, -0.085, 0.882), (0.075, 0.170, 0.050), c=0.022, e=0.014)
    _bar(p, DARK, (0, -0.140, 0.60), (0, 0.560, 0.60), 0.024)
    # the column, the handlebar and the board
    _bar(p, DARK, (0, 0.585, 0.08), (0, 0.520, 1.145), 0.034)
    lib.block(p, DARK, (-0.12, 0.34, DESK - 0.040), (0.12, 0.585, DESK - 0.024), cut=0.004)
    tube(p, BLACK, [(-0.27, 0.10, 1.03), (-0.27, 0.34, 1.03), (-0.16, 0.50, 1.03), (0.16, 0.50, 1.03), (0.27, 0.34, 1.03), (0.27, 0.10, 1.03)], 0.016, n=6)
    pad(p, BOARD, (0, 0.40, DESK - 0.012), (0.66, 0.38, 0.024), c=0.03, e=0.006)
    _display(p, 0, 0.545, DESK)
    # two plates that hold the flywheel and the axle of the crank
    plate = [(-0.085, 0.27), (-0.085, 0.39), (-0.03, 0.435), (0.36, 0.385), (0.36, 0.285), (0.33, 0.09), (0.05, 0.09)]
    for s in (-1, 1):
        lib.prism(p, ACCENT, plate, min(s * 0.030, s * 0.044), max(s * 0.030, s * 0.044), plane="x")
    with p.part("Flywheel", pivot=(0, *AXLE), kind="spin", axis=FORWARD, limit=360):
        _disc(p, STEEL, "x", 0, WHEEL, 0.016, n=20, centre=AXLE)
        for s in (-1, 1):
            for k in range(3):                     # three notches near the rim, so that one sees it turn
                a = 2 * pi * k / 3 + 0.5
                _disc(p, DARK, "x", s * 0.017, 0.022, 0.002, n=6, centre=(AXLE[0] + 0.172 * cos(a), AXLE[1] + 0.172 * sin(a)))
        _bar(p, DARK, (-0.056, *AXLE), (0.056, *AXLE), 0.014)
    with p.part("Crank", pivot=(0, *CRANK), kind="spin", axis=FORWARD, limit=360):
        _bar(p, STEEL, (-0.092, *CRANK), (0.092, *CRANK), 0.018)
        for s in (-1, 1):
            y = CRANK[0] + s * ARM
            lib.block(p, STEEL, (min(s * 0.074, s * 0.092), min(CRANK[0], y) - 0.014, CRANK[1] - 0.014), (max(s * 0.074, s * 0.092), max(CRANK[0], y) + 0.014, CRANK[1] + 0.014), cut=0.004)
    for role, s in (("PedalR", 1), ("PedalL", -1)):
        y = CRANK[0] + s * ARM
        with p.part(role, pivot=(s * 0.092, y, CRANK[1]), kind="spin", axis="x", limit=360, on="Crank"):
            _bar(p, STEEL, (s * 0.090, y, CRANK[1]), (s * 0.110, y, CRANK[1]), 0.009, n=6)
            lib.block(p, RUBBER, (min(s * 0.106, s * 0.204), y - 0.050, CRANK[1] - 0.013), (max(s * 0.106, s * 0.204), y + 0.050, CRANK[1] + 0.013), cut=0.006)
    return p


BELT, TREAD = 0.150, 0.20                         # the top of the belt, and how far apart its marks are


@piece("DeskTreadmill")
def desk_treadmill():
    """A treadmill for walking, with a board to work on over its front. The marks on the belt slide by their own distance, so they can run on forever."""
    p = Prop("GS_DeskTreadmill_01")
    for s in (-1, 1):
        lib.block(p, DARK, (min(s * 0.275, s * 0.365), -0.86, 0.030), (max(s * 0.275, s * 0.365), 0.60, 0.172), cut=0.014)
        lib.block(p, RUBBER, (min(s * 0.290, s * 0.350), -0.80, 0.170), (max(s * 0.290, s * 0.350), 0.54, 0.176), cut=0.002)
        for y in (-0.74, 0.62):
            _disc(p, RUBBER, "z", 0.016, 0.034, 0.016, n=8, centre=(s * 0.32, y))
    p.box(RUBBER, (0, -0.10, BELT - 0.030), (0.560, 1.42, 0.060))
    _bar(p, RUBBER, (-0.280, -0.805, BELT - 0.045), (0.280, -0.805, BELT - 0.045), 0.045, n=12)
    cover = [(0.50, 0.04), (0.50, 0.172), (0.56, 0.235), (0.84, 0.205), (0.87, 0.17), (0.87, 0.04)]
    extrude(p, DARK, cover, "x", -0.365, 0.365, bevel=0.01)
    slope = (0.205 - 0.235) / (0.84 - 0.56)
    strip = [(y, 0.235 + (y - 0.56) * slope + up) for y, up in ((0.60, -0.002), (0.63, -0.002), (0.63, 0.002), (0.60, 0.002))]
    extrude(p, ACCENT, strip, "x", -0.28, 0.28)
    with p.part("Belt", pivot=(0, 0, BELT), kind="slide", axis="y", limit=-TREAD):
        for k in range(7):
            p.box(DARK, (0, -0.610 + k * TREAD, BELT), (0.500, 0.012, 0.003))
    for s in (-1, 1):
        lib.block(p, DARK, (min(s * 0.325, s * 0.375), 0.56, 0.17), (max(s * 0.325, s * 0.375), 0.65, DESK + 0.125), cut=0.008)
        tube(p, BLACK, [(s * 0.350, 0.60, 1.00), (s * 0.350, 0.14, 1.00), (s * 0.350, 0.06, 0.96), (s * 0.350, 0.06, 0.90)], 0.019, n=6)
        lib.block(p, STEEL, (min(s * 0.318, s * 0.332), 0.34, DESK - 0.075), (max(s * 0.318, s * 0.332), 0.60, DESK - 0.022), cut=0.003)
    pad(p, BOARD, (0, 0.445, DESK - 0.012), (0.652, 0.39, 0.024), c=0.02, e=0.006)
    lib.block(p, DARK, (-0.330, 0.585, DESK + 0.085), (0.330, 0.625, DESK + 0.125), cut=0.006)
    _display(p, 0, 0.570, DESK, h=0.115)
    return p


# ===== Weights ========================================================================================================================
def _dumbbell(p, x, y, z, size):
    """A hex dumbbell that lies along Y with a flat side down. size: half the width of its heads. z: what it lies on."""
    at = (x, z + size * cos(pi / 6))
    for s in (-1, 1):
        a = y + s * 0.065
        b = a + s * size * 1.35
        lib.tube(p, BLACK, "y", [(t, r, r, *at) for t, r in ((a, size * 0.86), (a + s * 0.010, size), (b - s * 0.010, size), (b, size * 0.86))], n=6)
        _bar(p, ACCENT, (x, b - s * 0.004, at[1]), (x, b + s * 0.002, at[1]), size * 0.45, n=6)
    _bar(p, STEEL, (x, y - 0.070, at[1]), (x, y + 0.070, at[1]), 0.016, n=8)


@piece("DumbbellRack")
def dumbbell_rack():
    """A steel rack with two shelves of dumbbells, light ones above and heavy ones below."""
    p = Prop("GS_DumbbellRack_01")
    for s in (-1, 1):
        x = s * 0.66
        lib.block(p, DARK, (x - 0.03, -0.27, 0), (x + 0.03, 0.27, 0.05), cut=0.008)
        lib.block(p, DARK, (x - 0.025, 0.12, 0.045), (x + 0.025, 0.18, 0.84), cut=0.008)
        for z in (0.30, 0.72):
            lib.block(p, DARK, (x - 0.02, -0.19, z - 0.055), (x + 0.02, 0.125, z - 0.012), cut=0.006)
    for z in (0.30, 0.72):
        for y in (-0.14, 0.06):
            lib.block(p, STEEL, (-0.66, y - 0.032, z - 0.016), (0.66, y + 0.032, z), cut=0.004)
    for k in range(6):
        _dumbbell(p, -0.54 + k * 0.216, -0.04, 0.72, 0.040 + k * 0.0035)
        _dumbbell(p, -0.54 + k * 0.216, -0.04, 0.30, 0.064 + k * 0.0045)
    return p


@piece("WeightBench")
def weight_bench():
    """A flat bench with two posts at its head that hold a barbell. One sits at the free end and lies back under the bar."""
    p = Prop("GS_WeightBench_01")
    for y, half in ((-0.46, 0.20), (0.50, 0.52)):
        lib.block(p, DARK, (-half, y - 0.032, 0), (half, y + 0.032, 0.055), cut=0.008)
        for s in (-1, 1):
            lib.block(p, RUBBER, (s * half - 0.018, y - 0.036, 0), (s * half + 0.018, y + 0.036, 0.060), cut=0.006)
    lib.block(p, DARK, (-0.030, -0.46, 0.30), (0.030, 0.50, 0.340), cut=0.008)
    lib.block(p, DARK, (-0.030, -0.490, 0.05), (0.030, -0.430, 0.362), cut=0.008)
    for y in (-0.30, 0.38):
        lib.block(p, DARK, (-0.09, y - 0.03, 0.335), (0.09, y + 0.03, 0.362), cut=0.004)
    pad(p, BLACK, (0, -0.06, 0.400), (0.285, 1.16, 0.080), c=0.05, e=0.022)
    for s in (-1, 1):
        x = s * 0.44
        lib.block(p, DARK, (x - 0.030, 0.470, 0.05), (x + 0.030, 0.530, 0.985), cut=0.008)
        lib.block(p, DARK, (x - 0.025, 0.405, 0.932), (x + 0.025, 0.475, 0.957), cut=0.004)          # the hook: a floor and a lip for the bar
        lib.block(p, DARK, (x - 0.025, 0.397, 0.930), (x + 0.025, 0.411, 1.000), cut=0.004)
    lib.block(p, DARK, (-0.415, 0.478, 0.285), (0.415, 0.522, 0.345), cut=0.006)
    bar = (0.440, 0.970)
    _bar(p, STEEL, (-0.66, *bar), (0.66, *bar), 0.0145)
    for s in (-1, 1):
        _bar(p, STEEL, (s * 0.655, *bar), (s * 0.960, *bar), 0.025)
        _disc(p, DARK, "x", s * 0.662, 0.040, 0.010, n=10, centre=bar)
        _disc(p, ACCENT, "x", s * 0.694, 0.190, 0.022, n=18, centre=bar)
        _disc(p, BLACK, "x", s * 0.733, 0.145, 0.017, n=16, centre=bar)
        _disc(p, STEEL, "x", s * 0.764, 0.042, 0.014, n=10, centre=bar)
    return p


@piece("Kettlebells")
def kettlebells():
    """Three kettlebells in a row, from light to heavy, each with a band of its own color round the handle's feet."""
    p = Prop("GS_Kettlebells_01")
    for x, r, colour in ((-0.27, 0.082, "paint_yellow"), (-0.02, 0.098, "truck_blue"), (0.27, 0.114, "cloth_red")):
        rings = [(0.0, r * 0.62), (r * 0.18, r * 0.84), (r * 0.62, r), (r * 1.10, r * 0.94), (r * 1.55, r * 0.70), (r * 1.78, r * 0.44)]
        lib.lathe(p, BLACK, rings, centre=(x, 0), n=12)
        low, high, w = r * 1.50, r * 2.75, r * 0.62
        path = [(x - w * 0.80, 0, low), (x - w * 1.08, 0, low + (high - low) * 0.55), (x - w * 0.72, 0, high), (x + w * 0.72, 0, high),
                (x + w * 1.08, 0, low + (high - low) * 0.55), (x + w * 0.80, 0, low)]
        tube(p, STEEL, path, r * 0.165, n=6)
        for s in (-1, 1):
            a = (x + s * w * 0.87, 0, low + (high - low) * 0.14)
            b = (x + s * w * 1.00, 0, low + (high - low) * 0.38)
            _bar(p, colour, a, b, r * 0.20, n=6)
    return p


# ===== Table tennis ===================================================================================================================
LONG, WIDE, TOP = 2.74, 1.525, 0.76
PADDLES = (("PaddleL", -1.02, -0.38, "cloth_red"), ("PaddleR", 1.02, 0.38, BLACK))


def _paddle(p, x, y, z, side, colour):
    """A bat that lies with its handle to the nearer end of the table. side: -1 at the left end, 1 at the right."""
    blade = [(x - side * 0.118 + 0.079 * cos(2 * pi * k / 14), y + 0.075 * sin(2 * pi * k / 14)) for k in range(14)]
    lib.prism(p, "wood_light", blade, z + 0.0021, z + 0.0089)
    lib.prism(p, colour, blade, z + 0.0089, z + 0.0110)
    lib.prism(p, "cloth_red" if colour == BLACK else BLACK, blade, z, z + 0.0021)
    lib.block(p, "wood_light", (min(x - side * 0.060, x + side * 0.052), y - 0.0135, z + 0.0001), (max(x - side * 0.060, x + side * 0.052), y + 0.0135, z + 0.0225), cut=0.004)


def _half_table(p, s):
    """One half of the top with its lines, a steel band under its edge and the bars across. s: 1 for the half at +X."""
    x0, x1 = (0.002, LONG / 2) if s > 0 else (-LONG / 2, -0.002)
    end = (x1 - 0.02, x1) if s > 0 else (x0, x0 + 0.02)
    inner = (x0, x1 - 0.02) if s > 0 else (x0 + 0.02, x1)
    lines = [(WHITE, _rect(end[0], -WIDE / 2, end[1], WIDE / 2)), (WHITE, _rect(inner[0], -0.004, inner[1], 0.004))]
    lines += [(WHITE, _rect(inner[0], t * WIDE / 2 - (0.02 if t > 0 else 0), inner[1], t * WIDE / 2 + (0 if t > 0 else 0.02))) for t in (-1, 1)]
    painted(p, ACCENT, _rect(x0, -WIDE / 2, x1, WIDE / 2), lines, lambda u, v: (u, v, TOP), (0, 0, 1), depth=(0, 0, -0.022))
    # a steel band under the edge, and a frame with two legs near the end and two near the net
    for t in (-1, 1):
        lib.block(p, DARK, (x0 + 0.03, min(t * 0.705, t * 0.735), TOP - 0.062), (x1 - 0.03, max(t * 0.705, t * 0.735), TOP - 0.021), cut=0.004)
    for x in (s * 0.135, s * 1.10, s * 1.325):
        lib.block(p, DARK, (x - 0.015, -0.706, TOP - 0.062), (x + 0.015, 0.706, TOP - 0.021), cut=0.004)


def _table_legs(p, s):
    """The frame under one half: two legs near the end, and two with casters near the net."""
    for t in (-1, 1):
        _bar(p, DARK, (s * 1.10, t * 0.58, 0.02), (s * 1.10, t * 0.58, TOP - 0.03), 0.019)
        _disc(p, RUBBER, "z", 0.013, 0.027, 0.013, n=8, centre=(s * 1.10, t * 0.58))
        _bar(p, DARK, (s * 0.135, t * 0.58, 0.095), (s * 0.135, t * 0.58, TOP - 0.03), 0.019)
    _bar(p, DARK, (s * 1.10, -0.58, 0.30), (s * 1.10, 0.58, 0.30), 0.014)
    _bar(p, DARK, (s * 0.135, -0.58, 0.40), (s * 0.135, 0.58, 0.40), 0.014)
    _bar(p, STEEL, (s * 0.135, 0, 0.40), (s * 1.10, 0, 0.30), 0.011, n=6)
    for t in (-1, 1):
        lib.block(p, STEEL, (s * 0.135 - 0.018, t * 0.58 - 0.030, 0.075), (s * 0.135 + 0.018, t * 0.58 + 0.030, 0.105), cut=0.004)
        for k in (-1, 1):
            _disc(p, RUBBER, "y", t * 0.58 + k * 0.024, 0.048, 0.010, n=12, centre=(s * 0.135, 0.048))
        _bar(p, STEEL, (s * 0.135, t * 0.58 - 0.036, 0.048), (s * 0.135, t * 0.58 + 0.036, 0.048), 0.008, n=6)
        lib.block(p, STEEL, (s * 0.135 - 0.010, t * 0.58 - 0.012, 0.045), (s * 0.135 + 0.010, t * 0.58 + 0.012, 0.085), cut=0.003)


def _net(p):
    """A dark sheet under a white tape, and a post with a clamp at each side."""
    post = WIDE / 2 + 0.135
    p.box(DARK, (0, 0, TOP + 0.071), (0.0030, post * 2, 0.138))
    p.box(WHITE, (0, 0, TOP + 0.145), (0.0120, post * 2, 0.0150))
    for t in (-1, 1):
        _bar(p, DARK, (0, t * (post + 0.008), TOP - 0.045), (0, t * (post + 0.008), TOP + 0.158), 0.011)
        lib.block(p, DARK, (-0.022, min(t * 0.700, t * (post + 0.016)), TOP - 0.045), (0.022, max(t * 0.700, t * (post + 0.016)), TOP - 0.022), cut=0.004)


@piece("PingPong")
def ping_pong():
    """A blue table in two halves on folding frames with casters, a net, two bats and a ball. It is played along X."""
    p = Prop("GH_PingPong_01")
    for s in (-1, 1):
        _half_table(p, s)
        _table_legs(p, s)
    _net(p)
    for role, x, y, colour in PADDLES:
        with p.part(role, pivot=(x, y, TOP + 0.0112), kind="slide", axis="x", limit=0.1):
            _paddle(p, x, y, TOP, -1 if x < 0 else 1, colour)
    with p.part("Ball", pivot=(-0.62, -0.10, TOP + 0.020), kind="slide", axis="x", limit=0.1):
        _ball(p, "enamel_white", (-0.62, -0.10, TOP + 0.020), 0.020)
    for k, s in enumerate((-1, 1)):
        p.slot(f"Player_{k + 1}", (s * 1.75, 0.0, 0.0), (0.5, 0.6, 1.8))
    return p


# ===== Pool ===========================================================================================================================
def _ball(p, colour, at, radius, stripe=None, n=10):
    """A ball in bands from the bottom up; with `stripe` the middle has that color and the two ends `colour`."""
    steps = [-pi / 2 + pi * (k + 0.5) / 6 for k in range(6)]
    rings = [(at[2] + radius * sin(a), radius * cos(a)) for a in steps]
    if not stripe:
        lib.lathe(p, colour, rings, centre=at[:2], n=n)
        return
    lib.lathe(p, stripe, rings[1:5], centre=at[:2], n=n)
    for ends in (rings[:2], rings[4:]):
        lib.lathe(p, colour, ends, centre=at[:2], n=n)


BED, FIELD = 0.765, (1.118, 0.559)                # the height of the cloth, and half the length and width between the cushions
RAIL, NOSE, LEVEL = 0.135, 0.045, 0.806           # how wide the rails are with their cushions, the cushion's part of that, and the top of the wood
POCKET = 0.062
BALL = 0.0286
BALLS = ("paint_yellow", "truck_blue", "cloth_red", "grape_purple", "orange_cat", "pine", "barn_red", BLACK)


def _spots():
    """Where the sixteen balls lie: the white one alone, the others in a triangle that points at it, the black one in its middle."""
    order = [1, 9, 2, 10, 8, 3, 11, 7, 14, 4, 5, 13, 15, 6, 12]
    spots = {0: (-0.56, 0.0)}
    step = BALL * 2 + 0.0006
    for row in range(5):
        for k in range(row + 1):
            spots[order.pop(0)] = (0.56 + row * step * cos(pi / 6), (k - row / 2) * step)
    return spots


def _cushions(p):
    """Six cushions between the pockets, their noses a little over the cloth, each cut back at its ends."""
    a, b = FIELD
    low, high = BED - 0.0005, LEVEL
    gap, mid = 0.078, 0.076

    def strip(start, end, across, out):
        """Along X when across is "y". out: the side the wood is on."""
        nose, back = (b, b + NOSE) if across == "y" else (a, a + NOSE)
        rows = []
        for far, z in ((nose + 0.012, low), (nose, BED + 0.036), (nose + 0.004, high), (back, high), (back, low)):
            slope = (far - nose) * 0.3
            pair = [(start - slope, out * far, z), (end + slope, out * far, z)]
            rows.append([q if across == "y" else (q[1], q[0], q[2]) for q in pair])
        lib.skin(p, "tractor_green", [[row[0] for row in rows], [row[1] for row in rows]])

    for out in (-1, 1):
        strip(-a + gap, -mid, "y", out)
        strip(mid, a - gap, "y", out)
        strip(-b + gap, b - gap, "x", out)


def _holes():
    """The six pockets: (x, y, the direction away from the table's middle)."""
    for s in (-1, 1):
        for t in (-1, 1):
            yield s * (FIELD[0] + 0.016), t * (FIELD[1] + 0.016), (pi / 4 if s > 0 else 3 * pi / 4) * t
        yield 0.0, s * (FIELD[1] + 0.034), s * pi / 2


def _cut(x, y):
    """A mark that cuts a pocket's hole (painted() leaves a hole where the color is None)."""
    return None, [(x + POCKET * cos(2 * pi * k / 16), y + POCKET * sin(2 * pi * k / 16)) for k in range(16)]


def _rails(p):
    """Four boards round the cushions, with diamonds let into them and a piece cut out at every pocket."""
    a, b = FIELD[0] + NOSE, FIELD[1] + NOSE
    far, side = FIELD[0] + RAIL, FIELD[1] + RAIL
    holes = [_cut(x, y) for x, y, _ in _holes()]
    for s in (-1, 1):
        marks = [(WHITE, _diamond(FIELD[0] / 4 * k, s * (b + side) / 2)) for k in (-3, -2, -1, 1, 2, 3)]
        painted(p, WALNUT, _rect(-far, min(s * b, s * side), far, max(s * b, s * side)), marks + holes, lambda u, v: (u, v, LEVEL), (0, 0, 1), depth=(0, 0, -0.095))
        marks = [(WHITE, _diamond(s * (a + far) / 2, FIELD[1] / 2 * k)) for k in (-1, 0, 1)]
        painted(p, WALNUT, _rect(min(s * a, s * far), -b, max(s * a, s * far), b), marks + holes, lambda u, v: (u, v, LEVEL), (0, 0, 1), depth=(0, 0, -0.095))


def _diamond(x, y, r=0.011):
    return [(x + r, y), (x, y + r), (x - r, y), (x, y - r)]


CUP = 0.10                                        # how deep a pocket is, from the cloth


def _pockets(p):
    """In every hole a black cup under the cloth, and a collar round the half of it that lies in the wood, with a lip on top."""
    for x, y, out in _holes():
        r = POCKET - 0.0015
        lib.lathe(p, BLACK, [(BED - CUP, 0.035), (BED - CUP + 0.03, r), (BED - 0.0015, r), (BED - 0.0015, r - 0.006), (BED - CUP + 0.032, r - 0.006), (BED - CUP + 0.006, 0.030)],
                  centre=(x, y), n=16)
        arc = [(x + cos(out + pi * k / 8), y + sin(out + pi * k / 8)) for k in range(-4, 5)]
        ring = [[(x + (q[0] - x) * d, y + (q[1] - y) * d, z) for q in arc] for d, z in ((r - 0.006, BED - 0.004), (r - 0.006, LEVEL + 0.004), (r + 0.008, LEVEL + 0.004),
                                                                                         (r + 0.008, LEVEL - 0.0005), (r, LEVEL - 0.0005), (r, BED - 0.004))]
        lib.skin(p, BLACK, [[row[k] for row in ring] for k in range(len(arc))])


@piece("PoolTable")
def pool_table():
    """An eight-foot pool table: green cloth, walnut rails with diamonds, six pockets, sixteen balls set up for a game and a cue on the rail."""
    p = Prop("GH_PoolTable_01")
    a, b = FIELD[0] + NOSE, FIELD[1] + NOSE
    for colour, top, deep in (("tractor_green", BED, 0.004), (WALNUT, BED - 0.004, 0.026)):      # the cloth, and the board it is stretched over
        painted(p, colour, _rect(-a, -b, a, b), [_cut(x, y) for x, y, _ in _holes()], lambda u, v, z=top: (u, v, z), (0, 0, 1), depth=(0, 0, -deep))
    _cushions(p)
    _rails(p)
    _pockets(p)
    far, side = FIELD[0] + RAIL - 0.03, FIELD[1] + RAIL - 0.03
    _skirt(p, far, side)
    for s in (-1, 1):
        for t in (-1, 1):
            x, y = s * (far - 0.258), t * (side - 0.219)
            lib.block(p, WALNUT, (x - 0.085, y - 0.085, 0.09), (x + 0.085, y + 0.085, BED - 0.029), cut=0.016)
            lib.block(p, BLACK, (x - 0.095, y - 0.095, 0), (x + 0.095, y + 0.095, 0.092), cut=0.016)
    for n, (x, y) in sorted(_spots().items()):
        with p.part(f"Ball{n}", pivot=(x, y, BED + BALL), kind="slide", axis="x" if n == 0 else "z", limit=0.1):      # the white one rolls, the others lift out of their triangle
            colour = WHITE if n in (0,) or n > 8 else BALLS[n - 1]
            _ball(p, colour, (x, y, BED + BALL), BALL, stripe=BALLS[n - 9] if n > 8 else None)
    y, z = -(FIELD[1] + 0.119), LEVEL + 0.0145
    with p.part("Cue", pivot=(-0.72, y, z), kind="slide", axis="x", limit=0.2):
        _cue(p, (-0.72, y, z), (1, 0, -0.009 / 1.45))       # it tapers, so its thin end lies lower
    return p


def _skirt(p, far, side):
    """The body under the rails: four boards in one ring, upright and thin where the pockets hang behind them, then leaning in."""
    rings = [[(s * (far - d), t * (side - d), z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
             for d, z in ((0.0, 0.715), (0.0, 0.665), (0.055, 0.500), (0.085, 0.500), (0.008, 0.660), (0.008, 0.715))]
    lib.skin(p, WALNUT, rings, wrap=True)


def _cue(p, at, way):
    """A cue, 1.45 m long, from its thick end at `at` along `way`."""
    def on(t):
        return tuple(a + w * t for a, w in zip(at, way))
    for colour, a, b, r0, r1 in ((BLACK, 0, 0.03, 0.0145, 0.0145), ("barn_red", 0.03, 0.72, 0.0145, 0.0105), ("wood_light", 0.72, 1.425, 0.0105, 0.0066),
                                 (WHITE, 1.425, 1.44, 0.0066, 0.0064), (ACCENT, 1.44, 1.45, 0.0064, 0.0055)):
        lib.sweep(p, colour, [on(a), on(b)], [r0, r1], n=6)


@piece("CueRack")
def cue_rack():
    """A rack for the wall: four cues on a shelf with a clip above, and the triangle on a peg. Its back is at y = 0."""
    p = Prop("GH_CueRack_01")
    for z, deep in ((-0.72, 0.10), (0.34, 0.04)):
        lib.block(p, WALNUT, (-0.34, -deep, z - 0.014), (0.34, 0, z + 0.014), cut=0.004)
    lib.block(p, WALNUT, (-0.34, -0.020, -0.80), (0.34, 0, 0.46), cut=0.006)
    for k in range(4):
        x = -0.29 + k * 0.07
        _cue(p, (x, -0.055, -0.707), (0, 0, 1))
        for s in (-1, 1):                                  # two fingers of a clip, one on each side of the cue
            lib.block(p, BLACK, (x + s * 0.0125 - 0.004, -0.068, 0.330), (x + s * 0.0125 + 0.004, -0.038, 0.350), cut=0.001)
    _bar(p, STEEL, (0.143, 0, 0.169), (0.143, -0.065, 0.169), 0.008, n=6)
    corners = [(0.143, 0.200), (-0.041, -0.1187), (0.327, -0.1187)]      # five balls fit along each side
    tube(p, BLACK, [(x, -0.040, z) for x, z in corners], 0.012, n=4)
    _bar(p, BLACK, (corners[2][0], -0.040, corners[2][1]), (corners[0][0], -0.040, corners[0][1]), 0.012, n=4)
    return p


CELL, PLAY = 0.055, 0.75                           # a square of the chess board, and the top of its table
OFFICERS = ("Rook1", "Knight1", "Bishop1", "Queen", "King", "Bishop2", "Knight2", "Rook2")
# What is turned on a lathe: (height, radius) up each piece, which stands on a foot that they all share
TURNED = {
    "Pawn": [(0.012, 0.0085), (0.026, 0.0055), (0.029, 0.0095), (0.040, 0.0100), (0.047, 0.0045)],
    "Rook": [(0.012, 0.0115), (0.036, 0.0095), (0.040, 0.0135), (0.053, 0.0135), (0.053, 0.0090), (0.047, 0.0085)],
    "Knight": [(0.012, 0.0130), (0.018, 0.0115)],
    "Bishop": [(0.012, 0.0110), (0.040, 0.0060), (0.044, 0.0105), (0.056, 0.0110), (0.066, 0.0050), (0.071, 0.0042)],
    "Queen": [(0.012, 0.0130), (0.056, 0.0070), (0.060, 0.0125), (0.066, 0.0085), (0.080, 0.0150), (0.081, 0.0080), (0.088, 0.0050)],
    "King": [(0.012, 0.0135), (0.060, 0.0075), (0.064, 0.0135), (0.069, 0.0090), (0.082, 0.0140), (0.086, 0.0060)]}
FOOT = {"Pawn": 0.0145, "Rook": 0.0165, "Knight": 0.0170, "Bishop": 0.0165, "Queen": 0.0185, "King": 0.0190}
# The head of a horse that looks to +Y: (how far ahead, height)
HORSE = [(-0.0105, 0.016), (0.0095, 0.016), (0.0060, 0.032), (0.0165, 0.037), (0.0180, 0.046), (0.0050, 0.058), (0.0010, 0.066), (-0.0035, 0.059), (-0.0115, 0.046)]


def _chessman(p, colour, kind, x, y, ahead):
    """One chessman. ahead: 1 or -1, which way along Y it goes."""
    foot = FOOT[kind]
    lib.lathe(p, colour, [(PLAY + z, r) for z, r in [(0.0, foot), (0.007, foot)] + TURNED[kind]], centre=(x, y), n=8)
    if kind == "Knight":
        outline = [(y + ahead * a, PLAY + z) for a, z in HORSE]
        extrude(p, colour, outline if ahead > 0 else outline[::-1], "x", x - 0.0065, x + 0.0065, bevel=0.002)
    if kind == "King":
        for half, low, high in ((0.0022, 0.085, 0.100), (0.0065, 0.0905, 0.0950)):
            lib.block(p, colour, (x - half, y - 0.0022, PLAY + low), (x + half, y + 0.0022, PLAY + high))


@piece("ChessTable")
def chess_table():
    """A square table with a chess board in its top and the 32 men set up for a game, white at the front. Beside the board is room for what is taken."""
    p = Prop("GH_ChessTable_01")
    half, line = 0.38, CELL * 4 + 0.008
    dark = [(WALNUT, _rect((f - 4) * CELL, (r - 4) * CELL, (f - 3) * CELL, (r - 3) * CELL)) for f in range(8) for r in range(8) if (f + r) % 2 == 0]
    painted(p, WALNUT, _rect(-half, -half, half, half), [("wood_light", _rect(-line, -line, line, line))] + dark, lambda u, v: (u, v, PLAY), (0, 0, 1), depth=(0, 0, -0.028))
    low = PLAY - 0.028
    for s in (-1, 1):
        lib.block(p, WALNUT, (-0.31, s * 0.335 - 0.012, low - 0.065), (0.31, s * 0.335 + 0.012, low))
        lib.block(p, WALNUT, (s * 0.335 - 0.012, -0.31, low - 0.065), (s * 0.335 + 0.012, 0.31, low))
        for t in (-1, 1):
            x, y = s * 0.335, t * 0.335
            lib.lathe(p, WALNUT, [(0.0, 0.016), (0.03, 0.020), (low - 0.09, 0.030), (low, 0.034)], centre=(x, y), n=8)
    for name, colour, ahead in (("White", "horn_cream", 1), ("Black", BLACK, -1)):
        for f, officer in enumerate(OFFICERS):
            for role, kind, back in ((officer, officer.rstrip("12"), 3.5), (f"Pawn{f + 1}", "Pawn", 2.5)):
                x, y = (f - 3.5) * CELL, -ahead * back * CELL
                with p.part(name + role, pivot=(x, y, PLAY), kind="slide", axis="z", limit=0.1):
                    _chessman(p, colour, kind, x, y, ahead)
    return p


BOOTH = (1.0, 0.575, 2.10)                       # half the width and depth of the photo booth, and its height
PANEL, DOORWAY = -0.28, 0.93                     # where its front panel ends and its doorway with it
TEAL, CREAM, SHADE, CUSHION = "trailer_teal", "enamel_cream", "metal_dark", "cloth_red"
LENS = (-0.56, 1.30)                             # the wall with the camera (x), and how high the middle of its screen is


def _strip(x, z, w=0.13):
    """A strip of four small portraits, as outlines for painted(): paper, four backgrounds, a head and shoulders in each."""
    tall = w * 0.86
    marks = [(WHITE, _rect(x - w / 2, z - tall * 2.1, x + w / 2, z + tall * 2.1))]
    for k, (ground, hair, coat) in enumerate((("siding_blue", WALNUT, "barn_red"), ("paint_yellow", BLACK, ACCENT)) * 2):
        low = z + tall * (1.0 - k) + 0.006
        high, side = low + tall - 0.012, w / 2 - 0.008
        head = [(x + 0.019 * cos(a * pi / 4), low + 0.056 + 0.023 * sin(a * pi / 4)) for a in range(8)]
        marks += [(ground, _rect(x - side, low, x + side, high)), (coat, [(x - 0.040, low), (x + 0.040, low), (x + 0.030, low + 0.028), (x - 0.030, low + 0.028)]),
                  (hair, _rect(x - 0.022, low + 0.052, x + 0.022, low + 0.084)), ("skin_tan", head)]
    return marks


def _booth_walls(p):
    """Floor, three walls, the roof, and the panel at the front with a band over the doorway."""
    a, b, top = BOOTH
    lib.block(p, SHADE, (-a, -b, 0.0), (a, b, 0.05))
    lib.block(p, TEAL, (-a, b - 0.04, 0.05), (a, b, top - 0.06))
    lib.block(p, TEAL, (-a, -b + 0.04, 0.05), (-a + 0.04, b - 0.04, top - 0.06))
    lib.block(p, TEAL, (a - 0.04, -b + 0.04, 0.05), (a, b - 0.04, top - 0.06))
    lib.block(p, CREAM, (-a - 0.015, -b - 0.015, top - 0.06), (a + 0.015, b + 0.015, top), cut=0.012)
    marks = [(CREAM, _rect(-0.94, 0.86, PANEL - 0.06, 1.66))] + _strip(-0.79, 1.26) + _strip(-0.64, 1.26) + _strip(-0.49, 1.26)
    painted(p, TEAL, _rect(-a, 0.05, PANEL, top - 0.06), marks, lambda u, v: (u, -b, v), (0, -1, 0), depth=(0, 0.04, 0))
    sign = [(CREAM, outline) for outline in word("PHOTOS", (PANEL + a) / 2, 1.955, 0.11)]
    painted(p, CUSHION, _rect(PANEL, 1.87, a, top - 0.06), sign, lambda u, v: (u, -b, v), (0, -1, 0), depth=(0, 0.04, 0))
    lib.block(p, TEAL, (DOORWAY, -b, 0.05), (a, -b + 0.04, 1.87))
    lib.block(p, SHADE, (-0.70, -b - 0.030, 0.50), (-0.56, -b, 0.74), cut=0.006)          # where the pictures come out
    lib.block(p, WHITE, (-0.655, -b - 0.0335, 0.505), (-0.605, -b - 0.026, 0.66))


def _booth_inside(p):
    """The wall with the camera and its lamps, and the bench across the other end."""
    b = BOOTH[1] - 0.04
    x, z = LENS
    screen = [(BLACK, _rect(-0.27, z - 0.165, 0.27, z + 0.165))]
    lens = [(SHADE, [(0.045 * cos(k * pi / 6), z + 0.235 + 0.045 * sin(k * pi / 6)) for k in range(12)]),
            (BLACK, [(0.026 * cos(k * pi / 4), z + 0.235 + 0.026 * sin(k * pi / 4)) for k in range(8)])]
    lamps = [("glow_warm", _rect(s * 0.40 - 0.045, z - 0.30, s * 0.40 + 0.045, z + 0.33)) for s in (-1, 1)]
    painted(p, CREAM, _rect(-b, 0.05, b, 2.04), screen + lens + lamps, lambda u, v: (x, u, v), (1, 0, 0), depth=(-0.03, 0, 0))
    lib.block(p, SHADE, (x, -0.10, z - 0.30), (x + 0.035, 0.10, z - 0.22), cut=0.006)      # a shelf with the button
    _disc(p, "glow_red", "z", z - 0.216, 0.022, 0.006, n=10, centre=(x + 0.018, 0.0))
    lib.block(p, TEAL, (0.62, -b, 0.05), (0.96, b, 0.40))
    pad(p, CUSHION, (0.785, 0.0, 0.435), (0.35, 2 * b - 0.02, 0.07), c=0.03, e=0.02)
    lib.block(p, "siding_blue", (0.945, -b, 0.47), (0.96, b, 2.04))                           # what is behind you in the picture


def _booth_curtain(p):
    """Three curtains behind each other under one rail, drawn to the right so that the bench can be reached. Slid out to the left they close the doorway."""
    back, deep, n = -BOOTH[1] + 0.04, 0.028, 9
    lib.block(p, STEEL, (LENS[0], back, 1.842), (DOORWAY + 0.015, back + 0.095, 1.885))      # from the wall with the camera along the front panel and the sign
    for k, travel in enumerate((0.0, -0.40, -0.80)):
        y = back + 0.016 + k * deep
        fold = [(0.505 + 0.43 * i / (n - 1), y + (0.010 if i % 2 else -0.010)) for i in range(n)]
        outline = fold + [(u, v + 0.005) for u, v in reversed(fold)]
        if travel:
            with p.part(f"Curtain{k}", pivot=(DOORWAY, y, 1.842), kind="slide", axis="x", limit=travel):
                extrude(p, CUSHION, outline, "z", 0.72, 1.842)
        else:
            extrude(p, CUSHION, outline, "z", 0.72, 1.842)


@piece("PhotoBooth")
def photo_booth():
    """A photo booth for two: one sits on the bench at the right end and looks at the camera at the left, past a curtain in the doorway."""
    p = Prop("GH_PhotoBooth_01")
    _booth_walls(p)
    _booth_inside(p)
    _booth_curtain(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, FOLDER)
