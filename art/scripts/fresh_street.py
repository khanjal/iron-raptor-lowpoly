"""Street furniture: a lantern post, a traffic light, a parking meter and a park bench (docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_furniture".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, skin
from mathutils import Vector

BLACK, IRON, GALV, PANE, BULB = "black", "metal_dark", "metal_galv", "clear_glass", "glow_amber"
HEAD, POLE, VISOR = "paint_yellow", "office_dark", "black"
RED_LIT, AMBER_DARK, GREEN_DARK = "label_red", "copper", "book_green"
DIAL, WOOD = "paper", "wood_light"

PIECES, piece = lib.registry()


def _bolts(p, colour, at, z, radius=0.014):
    for x, y in at:
        lathe(p, colour, [(z - 0.002, radius), (z + 0.012, radius)], centre=(x, y), n=6)


def _lamp_base(p):
    """An eight-sided stepped foot with a flat face to the front and the outline of its access door painted there."""
    def ring(radius, z):
        return inlay.ring(8, radius, z, turn=22.5)

    profile = ((0.0, 0.225), (0.08, 0.225), (0.08, 0.19), (0.5, 0.17), (0.5, 0.19), (0.56, 0.19), (0.56, 0.11))
    rings = [ring(r, z) for z, r in profile]
    near = cos(pi / 8)
    for band, (low, high) in enumerate(zip(rings, rings[1:])):
        for k in range(8):
            if band == 2 and k == 5:
                continue
            inlay.face(p, BLACK, [low[k], low[(k + 1) % 8], high[(k + 1) % 8], high[k]])
    inlay.face(p, BLACK, rings[-1])
    inlay.face(p, BLACK, rings[0][::-1])
    half0, half1 = 0.19 * sin(pi / 8), 0.17 * sin(pi / 8)
    outline = [(-half0, 0.08), (half0, 0.08), (half1, 0.5), (-half1, 0.5)]

    def front(x, z):
        return Vector((x, -near * (0.19 - 0.02 * (z - 0.08) / 0.42), z))

    marks = [(IRON, inlay.rect(-0.05, 0.13, 0.05, 0.44)), (BLACK, inlay.rect(-0.038, 0.142, 0.038, 0.428)),
             (IRON, inlay.rect(0.012, 0.27, 0.028, 0.295))]
    inlay.inlay(p, BLACK, outline, front, marks)


def _square(half, z):
    return [(half, -half, z), (half, half, z), (-half, half, z), (-half, -half, z)]


def _lantern(p):
    """Four panes in a frame, narrow at the foot and wide at the shoulder, the bulb inside, a hipped cap and finial."""
    block(p, BLACK, (-0.11, -0.11, 3.0), (0.11, 0.11, 3.035))
    for sx in (-1, 1):
        for sy in (-1, 1):
            inlay.bar(p, BLACK, [(sx * 0.092, sy * 0.092, 3.03), (sx * 0.172, sy * 0.172, 3.455)], 0.015)
    low, high = 0.09, 0.168
    for turn in range(4):
        a = turn * pi / 2

        def spin(x, y, z):
            return (x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z)

        outer = [spin(-low, -low, 3.03), spin(low, -low, 3.03), spin(high, -high, 3.45), spin(-high, -high, 3.45)]
        inner = [spin(-low + 0.006, -low + 0.006, 3.03), spin(low - 0.006, -low + 0.006, 3.03),
                 spin(high - 0.006, -high + 0.006, 3.45), spin(-high + 0.006, -high + 0.006, 3.45)]
        skin(p, PANE, [outer, inner])
    frame(p, BLACK, chamfered(0, 0, 0.2, 0.2, 0.012), chamfered(0, 0, 0.158, 0.158, 0.01), 3.445, 3.475)
    skin(p, BLACK, [_square(0.215, 3.47), _square(0.215, 3.49), _square(0.085, 3.61), _square(0.05, 3.67)])
    lathe(p, BLACK, [(3.665, 0.022), (3.705, 0.036), (3.74, 0.016), (3.80, 0.005)], n=8)
    lathe(p, IRON, [(3.033, 0.03), (3.14, 0.022)], n=8)
    lathe(p, BULB, [(3.135, 0.02), (3.17, 0.046), (3.22, 0.05), (3.265, 0.032), (3.285, 0.008)], n=10)


@piece("StreetLamp")
def street_lamp():
    """A cast iron lamp post: stepped foot, fluted shaft, ladder bar and a four-sided lantern."""
    p = Prop("GR_StreetLamp_01")
    _lamp_base(p)
    lib.tube(p, BLACK, "z", [(0.55, 0.078, 0.078, 0, 0), (2.93, 0.048, 0.048, 0, 0)], n=16, flute=0.86)
    for z0, z1, radius in ((0.555, 0.62, 0.103), (1.18, 1.23, 0.09), (2.7, 2.74, 0.064), (2.9, 2.96, 0.074)):
        lathe(p, BLACK, [(z0, radius * 0.86), (z0 + 0.012, radius), (z1 - 0.012, radius), (z1, radius * 0.86)], n=12)
    lathe(p, BLACK, [(2.955, 0.045), (3.005, 0.055)], n=8)
    lib.tube(p, BLACK, "x", [(-0.22, 0.012, 0.012, 0, 2.72), (0.22, 0.012, 0.012, 0, 2.72)], n=8)
    for end in (-0.22, 0.22):
        lib.tube(p, BLACK, "x", [(end - 0.018, 0.022, 0.022, 0, 2.72), (end + 0.018, 0.022, 0.022, 0, 2.72)], n=8)
    _lantern(p)
    return p


def _visor(p, z):
    """An open tunnel over a lens: the top three quarters of a thin tube."""
    angles = [radians(-35 + 250 * k / 10) for k in range(11)]
    outer = [(0.128 * cos(a), z + 0.128 * sin(a)) for a in angles]
    inner = [(0.118 * cos(a), z + 0.118 * sin(a)) for a in angles]
    inlay.ribbon(p, VISOR, outer, inner, -0.497, -0.274, lambda x, up, y: Vector((x, y, up)))


def signal_head(p, base):
    """The three lamps in their boxes, the lowest at height `base`, facing front with its back at y -0.095."""
    for i, lens in enumerate((GREEN_DARK, AMBER_DARK, RED_LIT)):
        z0 = base + i * 0.3435
        block(p, HEAD, (-0.17, -0.275, z0), (0.17, -0.095, z0 + 0.3455), cut=0.014)
        mid = z0 + 0.168
        lathe(p, VISOR, [(-0.282, 0.122), (-0.273, 0.122)], centre=(0.0, mid), axis="y", n=14)
        lathe(p, lens, [(-0.296, 0.085), (-0.29, 0.103), (-0.28, 0.103)], centre=(0.0, mid), axis="y", n=14)
        _visor(p, mid)


@piece("TrafficLight")
def traffic_light():
    """A three-lamp signal on a post: red over amber over green, each lens under its visor, the head carried by two brackets."""
    p = Prop("GR_TrafficLight_01")
    skin(p, POLE, [_square(0.18, 0.0), _square(0.18, 0.05), _square(0.135, 0.06), _square(0.085, 0.36)])
    _bolts(p, GALV, [(x, y) for x in (-0.155, 0.155) for y in (-0.155, 0.155)], 0.05)
    lathe(p, POLE, [(0.35, 0.068), (0.42, 0.068)], n=12)
    lathe(p, POLE, [(0.41, 0.057), (4.035, 0.057)], n=12)
    lathe(p, POLE, [(4.03, 0.065), (4.05, 0.065)], n=12)
    for z0, z1 in ((2.955, 2.995), (4.005, 4.045)):
        block(p, POLE, (-0.05, -0.16, z0), (0.05, 0.0, z1), cut=0.006)
        lathe(p, POLE, [(z0 - 0.004, 0.067), (z1 + 0.004, 0.067)], n=12)
    signal_head(p, 2.99)
    block(p, HEAD, (-0.055, -0.108, 0.98), (0.055, -0.045, 1.14), cut=0.008)
    lathe(p, GALV, [(-0.122, 0.024), (-0.104, 0.024)], centre=(0.0, 1.04), axis="y", n=10)
    return p


def _meter_outline():
    arch = [(0.086 * cos(radians(a)), 1.38 + 0.1 * sin(radians(a))) for a in (0, 30, 60, 90, 120, 150, 180)]
    return [(-0.086, 1.17), (0.086, 1.17)] + arch


def _meter_face(p):
    """The front plate: the dial window with its scale and needle, the coin slot plate and the outline of the coin door."""
    window = [(-0.058, 1.345)] + [(-0.058 * cos(radians(a)), 1.365 + 0.07 * sin(radians(a))) for a in (0, 30, 60, 90, 120, 150, 180)]
    window += [(0.058, 1.345)]
    marks = [(BLACK, inlay.rect(-0.066, 1.337, 0.066, 1.343)), (DIAL, window)]
    for x, z in ((-0.04, 1.385), (-0.018, 1.408), (0.018, 1.408), (0.04, 1.385)):
        marks.append((BLACK, inlay.rect(x - 0.004, z - 0.004, x + 0.004, z + 0.004)))
    marks.append(("label_red", [(-0.006, 1.353), (0.006, 1.353), (0.03, 1.403), (0.024, 1.406)]))
    marks += [(GALV, inlay.rect(-0.045, 1.275, 0.045, 1.318)), (BLACK, inlay.rect(-0.006, 1.282, 0.006, 1.311)),
              (BLACK, inlay.rect(-0.052, 1.19, 0.052, 1.255)), ("@", inlay.rect(-0.046, 1.196, 0.046, 1.249)),
              (GALV, inlay.rect(-0.008, 1.214, 0.008, 1.231))]
    marks = [(IRON if colour == "@" else colour, poly) for colour, poly in marks]
    inlay.slab(p, IRON, _meter_outline(), inlay.plane((0, -0.07, 0), (1, 0, 0), (0, 0, 1)), 0.016, marks)


def meter_head(p):
    """One meter head, its foot at height 1.17: the case, the face and the winding knob."""
    prism(p, IRON, _meter_outline(), -0.056, 0.07, plane="y")
    _meter_face(p)
    lathe(p, GALV, [(0.084, 0.012), (0.096, 0.012)], centre=(0.0, 1.265), axis="x", n=8)
    lathe(p, GALV, [(0.095, 0.026), (0.108, 0.026)], centre=(0.0, 1.265), axis="x", n=8)


@piece("ParkingMeter")
def parking_meter():
    """A single-space parking meter on its post, dial and coin slot facing the front, a winding knob on the side."""
    p = Prop("GR_ParkingMeter_01")
    lathe(p, IRON, [(0.0, 0.07), (0.018, 0.07)], n=12)
    _bolts(p, GALV, [(0.048 * cos(a), 0.048 * sin(a)) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)], 0.018, 0.009)
    lathe(p, IRON, [(0.015, 0.03), (1.13, 0.03)], n=10)
    lathe(p, IRON, [(1.11, 0.034), (1.135, 0.052), (1.165, 0.052), (1.18, 0.04)], n=10)
    meter_head(p)
    return p


def _post_y(z):
    """The front face of the bench's back post at height z (it leans 12 degrees)."""
    return 0.17 + (z - 0.40) * 0.214 - 0.021


def _bench_end(p, x):
    """A cast end drawn as bars: front leg with the curled arm, back leg with the back post, seat bearer and stretcher."""
    inlay.bar(p, BLACK, [(x, -0.26, 0.018), (x, -0.243, 0.40), (x, -0.255, 0.60), (x, -0.29, 0.625), (x, -0.285, 0.665),
                         (x, -0.235, 0.678), (x, 0.215, 0.645)], 0.03)
    inlay.bar(p, BLACK, [(x, 0.29, 0.018), (x, 0.17, 0.40), (x, 0.265, 0.82)], 0.03)
    inlay.bar(p, BLACK, [(x, -0.243, 0.38), (x, 0.17, 0.38)], 0.028)
    inlay.bar(p, BLACK, [(x, -0.252, 0.2), (x, 0.233, 0.2)], 0.016)
    for y in (-0.26, 0.29):
        block(p, BLACK, (x - 0.035, y - 0.04, 0.0), (x + 0.035, y + 0.04, 0.025), cut=0.006)


@piece("ParkBench")
def park_bench():
    """A park bench: two cast ends and a middle support, four seat slats at 0.43 and four leaning back slats, a tie rod."""
    p = Prop("GR_ParkBench_01")
    for x in (-0.70, 0.0, 0.70):
        _bench_end(p, x)
    for y in (-0.235, -0.14, -0.045, 0.05):
        block(p, WOOD, (-0.76, y, 0.398), (0.76, y + 0.08, 0.43), cut=0.006)
    for z0 in (0.50, 0.582, 0.664, 0.746):
        z1 = z0 + 0.066
        outline = [(_post_y(z0) - 0.028, z0), (_post_y(z0) + 0.003, z0), (_post_y(z1) + 0.003, z1), (_post_y(z1) - 0.028, z1)]
        prism(p, WOOD, outline, -0.76, 0.76, plane="x")
    lib.tube(p, IRON, "x", [(-0.70, 0.01, 0.01, 0, 0.2), (0.70, 0.01, 0.01, 0, 0.2)], n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
