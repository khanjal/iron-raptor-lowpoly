"""Roadside furniture: a traffic cone, a folding barricade, a concrete barrier, a pipe bollard and a fire hydrant
(docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_roadside".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, chamfered, lathe, prism, skin, sweep
from mathutils import Vector

ORANGE, WHITE, BLACK = "basket_orange", "paint_white", "black"
RUBBER, GALV, IRON, RUST = "rubber", "metal_galv", "metal_dark", "rust"
CONCRETE, YELLOW, AMBER = "concrete", "paint_yellow", "glow_amber"
RED, CAP = "cloth_red", "fabric_red"

PIECES, piece = lib.registry()


def _bolt(p, colour, x, y, z, radius=0.012, height=0.012):
    """A hex head standing on a flange at height z (sunk 2 mm)."""
    lathe(p, colour, [(z - 0.002, radius), (z + height, radius)], centre=(x, y), n=6)


def _bolt_circle(p, colour, count, ring, z, radius=0.012):
    for k in range(count):
        a = 2 * pi * (k + 0.5) / count
        _bolt(p, colour, ring * cos(a), ring * sin(a), z, radius)


def _cone_radius(z):
    return 0.135 + (0.03 - 0.135) * (z - 0.045) / 0.865


@piece("Cone")
def cone():
    """A road cone: a heavy rubber base, a hollow tip and two white collars painted in the surface."""
    p = Prop("GR_TrafficCone_01")
    prism(p, RUBBER, chamfered(0.0, 0.0, 0.18, 0.18, 0.06), 0.0, 0.045, bevel=0.008)
    heights = (0.04, 0.52, 0.62, 0.67, 0.82, 0.91)
    rings = [inlay.ring(16, _cone_radius(z), z) for z in heights]
    rings += [inlay.ring(16, _cone_radius(z) - 0.006, z) for z in (0.91, 0.76)]
    collars = (1, 3)
    inlay.shell(p, rings, lambda band, side: WHITE if band in collars else ORANGE, caps=(None, ORANGE))
    return p


def _lean(z):
    """The y of the middle of the front frame's leg at height z; the back frame is its mirror."""
    return -0.28 + (0.262 * z / 0.97)


def _leg(p, x, side):
    outline = [(side * (_lean(0.0) - 0.022), 0.0), (side * (_lean(0.0) + 0.022), 0.0), (side * (_lean(0.97) + 0.022), 0.97),
               (side * (_lean(0.97) - 0.022), 0.97)]
    prism(p, IRON, outline, x - 0.02, x + 0.02, plane="x")


def _rail(p, side, z0, z1):
    """A striped plank on the outer face of a frame's legs, leaning with them; the stripes lean the same way seen from its front."""
    depth, slope = 0.02, 0.262 / 0.97
    front = side * (_lean(0.0) - 0.022 - depth + 0.003)

    def place(u, v):
        return Vector((side * u, front + side * slope * v, v))

    lo, hi = (-0.455, z0), (0.455, z1)
    marks = [(WHITE, poly) for poly in inlay.stripes(lo, hi, 0.15)]
    inlay.slab(p, ORANGE, inlay.rect(*lo, *hi), place, depth, marks)


@piece("Barricade")
def barricade():
    """A folding A-frame barricade: two leaning frames on a hinge pin, two striped planks on each, a stay at each side and a lamp."""
    p = Prop("GR_Barricade_01")
    for side, x in ((1, 0.40), (-1, 0.36)):
        for sx in (-x, x):
            _leg(p, sx, side)
        _rail(p, side, 0.22, 0.42)
        _rail(p, side, 0.60, 0.90)
    lib.tube(p, GALV, "x", [(-0.43, 0.012, 0.012, 0.0, 0.952), (0.43, 0.012, 0.012, 0.0, 0.952)], n=8)
    for sx in (-0.38, 0.38):
        inlay.bar(p, GALV, [(sx, _lean(0.5), 0.5), (sx, -_lean(0.5), 0.5)], 0.011)
        lib.tube(p, IRON, "x", [(sx - 0.016, 0.016, 0.016, 0.0, 0.5), (sx + 0.016, 0.016, 0.016, 0.0, 0.5)], n=8)
    block(p, IRON, (0.28, -0.014, 0.944), (0.32, 0.014, 0.978))
    lathe(p, BLACK, [(-0.028, 0.049), (0.028, 0.049)], centre=(0.30, 1.0), axis="y", n=12)
    for y0, y1 in ((-0.036, -0.026), (0.026, 0.036)):
        lathe(p, AMBER, [(y0, 0.038), (y1, 0.038)], centre=(0.30, 1.0), axis="y", n=12)
    return p


_BARRIER = ((0.295, 0.09), (0.127, 0.33), (0.076, 0.81), (-0.076, 0.81), (-0.127, 0.33), (-0.295, 0.09))
_FOOT = ((-0.305, 0.0), (0.305, 0.0), (0.305, 0.076), (0.295, 0.09), (-0.295, 0.09), (-0.305, 0.076))


def _barrier_ring(x, chips=()):
    """The barrier's section above the fork slots at x; `chips` = (corner number, dy, dz) knocks a corner in."""
    ring = [[x, y, z] for y, z in _BARRIER]
    for corner, dy, dz in chips:
        ring[corner][1] += dy
        ring[corner][2] += dz
    return ring


def _pin_loop(p, end, z):
    """A steel loop standing out of one end of the barrier."""
    x0, x1 = end * 1.505, end * 1.595
    inlay.bar(p, RUST, [(x0, -0.05, z), (x1, -0.05, z), (x1, 0.05, z), (x0, 0.05, z)], 0.013)


@piece("JerseyBarrier")
def jersey_barrier():
    """A concrete road barrier: the flared foot with two fork slots through it, pinning loops at each end and a few knocked corners."""
    p = Prop("GR_JerseyBarrier_01")
    for x0, x1 in ((-1.525, -0.9), (-0.6, 0.6), (0.9, 1.525)):
        prism(p, CONCRETE, list(_FOOT), x0, x1, plane="x")
    skin(p, CONCRETE, [_barrier_ring(-1.525, [(3, 0.014, -0.05)]), _barrier_ring(-1.45), _barrier_ring(1.44),
                       _barrier_ring(1.525, [(2, -0.016, -0.035), (1, -0.03, 0.0)])])
    for end, heights in ((1, (0.34, 0.62)), (-1, (0.42, 0.70))):
        for z in heights:
            _pin_loop(p, end, z)
    return p


@piece("Bollard")
def bollard():
    """A steel pipe bollard on a bolted base plate, filled with domed concrete, with two painted bands."""
    p = Prop("GR_Bollard_01")
    block(p, IRON, (-0.13, -0.13, 0.0), (0.13, 0.13, 0.016))
    for sx in (-0.1, 0.1):
        for sy in (-0.1, 0.1):
            _bolt(p, GALV, sx, sy, 0.016, 0.014)
    heights = (0.012, 0.72, 0.82, 0.86, 0.96, 1.0)
    inlay.shell(p, [inlay.ring(16, 0.084, z) for z in heights], lambda band, side: BLACK if band in (1, 3) else YELLOW,
                caps=(None, YELLOW))
    lathe(p, CONCRETE, [(0.995, 0.078), (1.035, 0.062), (1.06, 0.034), (1.07, 0.006)], n=16)
    return p


def _nut(p, colour, axis, centre, radius, a, b):
    """A five-sided hydrant nut from a to b along `axis`."""
    lathe(p, colour, [(a, radius), (b, radius)], centre=centre, axis=axis, n=5, phase=radians(18))


def _link(p, at, along, across, length=0.034, width=0.02):
    """One oval chain link."""
    turns = [2 * pi * k / 6 for k in range(6)]
    pts = [at + along * (length / 2 * cos(a)) + across * (width / 2 * sin(a)) for a in turns]
    sweep(p, IRON, pts, 0.0035, n=3, closed=True)


def _chain(p, start, sag, end, links):
    """A chain hanging in a curve from start to end, its links turned a quarter each."""
    a, b, c = Vector(start), Vector(sag), Vector(end)

    def point(t):
        return a * (1 - t) ** 2 + b * (2 * t * (1 - t)) + c * t ** 2

    for i in range(links):
        t = i / (links - 1)
        along = (point(min(t + 0.02, 1.0)) - point(max(t - 0.02, 0.0))).normalized()
        side = along.cross(Vector((0, 1, 0)) if abs(along.y) < 0.8 else Vector((1, 0, 0))).normalized()
        _link(p, point(t), along, side if i % 2 else along.cross(side).normalized())


def _barrel(p):
    lathe(p, RED, [(0.0, 0.16), (0.026, 0.16)], n=16)
    _bolt_circle(p, IRON, 8, 0.137, 0.026)
    lathe(p, RED, [(0.022, 0.11), (0.07, 0.11)], n=16)
    lathe(p, RED, [(0.068, 0.138), (0.084, 0.138)], n=16)
    lathe(p, RED, [(0.084, 0.132), (0.1, 0.132)], n=16)
    _bolt_circle(p, IRON, 8, 0.116, 0.1)
    lathe(p, RED, [(0.098, 0.1), (0.382, 0.1)], n=16)
    lathe(p, RED, [(0.378, 0.108), (0.395, 0.12), (0.565, 0.12), (0.578, 0.108)], n=16)
    lathe(p, RED, [(0.574, 0.142), (0.602, 0.142)], n=16)
    _bolt_circle(p, IRON, 8, 0.124, 0.602, 0.011)
    lathe(p, RED, [(0.598, 0.118), (0.655, 0.102), (0.698, 0.066), (0.718, 0.035)], n=16)
    _nut(p, CAP, "z", (0.0, 0.0), 0.036, 0.712, 0.76)


@piece("Hydrant")
def hydrant():
    """A fire hydrant: bolted flanges, a large front nozzle and two hose nozzles with five-sided caps, each cap on a chain."""
    p = Prop("GR_FireHydrant_01")
    _barrel(p)
    lathe(p, RED, [(-0.172, 0.07), (-0.105, 0.07)], centre=(0.0, 0.475), axis="y", n=14)
    lathe(p, CAP, [(-0.208, 0.074), (-0.198, 0.083), (-0.178, 0.083), (-0.168, 0.074)], centre=(0.0, 0.475), axis="y", n=14)
    _nut(p, CAP, "y", (0.0, 0.475), 0.032, -0.234, -0.204)
    for side in (-1, 1):
        lathe(p, RED, [(side * 0.105, 0.05), (side * 0.175, 0.05)], centre=(0.0, 0.48), axis="x", n=12)
        lathe(p, CAP, [(side * 0.17, 0.055), (side * 0.18, 0.062), (side * 0.2, 0.062), (side * 0.21, 0.055)], centre=(0.0, 0.48),
              axis="x", n=12)
        _nut(p, CAP, "x", (0.0, 0.48), 0.026, side * 0.206, side * 0.236)
        _chain(p, (side * 0.19, -0.012, 0.418), (side * 0.19, -0.05, 0.26), (side * 0.101, -0.028, 0.32), 9)
    _chain(p, (0.03, -0.188, 0.394), (0.07, -0.19, 0.24), (0.042, -0.094, 0.30), 9)
    for x, y, z in ((-0.1, -0.028, 0.32), (0.1, -0.028, 0.32), (0.042, -0.094, 0.30)):
        block(p, IRON, (x - 0.009, y - 0.009, z - 0.009), (x + 0.009, y + 0.009, z + 0.009), cut=0.003)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
