"""A 20 foot shipping container: cast corners with their oval holes, rails with fork pockets, corrugated walls and roof, a plank floor and
two doors with locking bars on the front end (docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_container".
"""

from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, frame, lathe

BODY = "barn_red"
GASKET = "black"
BARS = "metal_galv"
FLOOR = "wood_dark"
SEAM = "black"

PIECES, piece = lib.registry()

HALF_X = 1.22
HALF_Y = 3.03
HEIGHT = 2.59
CAST = (0.162, 0.178, 0.118)
PIVOT_X = 1.232
PIVOT_Y = -3.0335
DOOR_Z = (0.165, 2.44)
FRONT = -3.029
_HOLE_ANGLES = (-35, 35, 55, 125, 145, 215, 235, 305)


def _span(a, b):
    return (min(a, b), max(a, b))


def _box(p, colour, x, y, z):
    block(p, colour, (min(x), min(y), min(z)), (max(x), max(y), max(z)))


def _holed(p, cu, cv, hu, hv, t0, t1, plane):
    """A casting face: a plate with an oval hole."""
    cut = 0.012
    outer = [(cu + hu, cv - hv + cut), (cu + hu, cv + hv - cut), (cu + hu - cut, cv + hv), (cu - hu + cut, cv + hv),
             (cu - hu, cv + hv - cut), (cu - hu, cv - hv + cut), (cu - hu + cut, cv - hv), (cu + hu - cut, cv - hv)]
    hole = [(cu + hu * 0.5 * cos(radians(a)), cv + hv * 0.5 * sin(radians(a))) for a in _HOLE_ANGLES]
    frame(p, BODY, outer, hole, *_span(t0, t1), plane=plane)


def _casting(p, sx, sy, top):
    """One hollow corner casting: holes in the outer side and end (and the top of the upper ones), plain plates inside."""
    wx, wy, wz = CAST
    x0, y0 = sx * (HALF_X - wx), sy * (HALF_Y - wy)
    x1, y1 = sx * HALF_X, sy * HALF_Y
    z0, z1 = (HEIGHT - wz, HEIGHT) if top else (0.0, wz)
    t = 0.012
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    _holed(p, cy, cz, wy / 2, wz / 2, x1, x1 - sx * t, "x")
    _holed(p, cx, cz, wx / 2, wz / 2, y1, y1 - sy * t, "y")
    if top:
        _holed(p, cx, cy, wx / 2, wy / 2, z1, z1 - t, "z")
    else:
        _box(p, BODY, _span(x0, x1), _span(y0, y1), (z0, z0 + t))
    _box(p, BODY, _span(x0, x0 + sx * t), _span(y0, y1), (z0, z1))
    _box(p, BODY, _span(x0, x1), _span(y0, y0 + sy * t), (z0, z1))
    if top:
        _box(p, BODY, _span(x0, x1), _span(y0, y1), (z0, z0 + t))


def _frame_members(p):
    """Castings, corner posts, the side rails with their fork pockets, and the end sills and headers."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            for top in (False, True):
                _casting(p, sx, sy, top)
            inner = 1.17 if sy < 0 else 1.14
            _box(p, BODY, _span(sx * inner, sx * (HALF_X - 0.001)), _span(sy * 2.91, sy * 3.029), (CAST[2], HEIGHT - CAST[2]))
        pockets = [-2.852, -1.2025, -0.8475, 0.8475, 1.2025, 2.852]
        inlay.lattice(p, BODY, pockets, [0.0, 0.03, 0.145, 0.16], lambda u, v, w, s=sx: (s * (1.219 - w * 0.059), u, v),
                      lambda i, j: not (j == 1 and i in (1, 3)))
        _box(p, BODY, _span(sx * 1.16, sx * 1.219), (-2.852, 2.852), (2.5, 2.585))
    for y in (-1.2075, -0.8425, 0.8425, 1.2075):
        _box(p, BODY, (-1.165, 1.165), (y - 0.006, y + 0.006), (0.03, 0.125))
    for y in (-2.35, -1.7, -0.45, 0.0, 0.45, 1.7, 2.35):
        _box(p, BODY, (-1.165, 1.165), (y - 0.025, y + 0.025), (0.04, 0.125))
    for sy in (-1, 1):
        y = _span(sy * 2.91, sy * 3.029)
        _box(p, BODY, (-1.058, 1.058), y, (0.0, CAST[2]))
        _box(p, BODY, (-1.17, 1.17), y, (CAST[2], 0.158))
        _box(p, BODY, (-1.17, 1.17), y, (2.45, HEIGHT - CAST[2]))
        _box(p, BODY, (-1.058, 1.058), y, (HEIGHT - CAST[2], 2.588))


def _corrugated(start, end, pitch, count, near, far):
    """The fold line of a corrugated sheet: (run, depth) points, flat at both ends."""
    flat = (end - start - count * pitch) / 2
    pts = [(start, near), (start + flat, near)]
    for k in range(count):
        a = start + flat + k * pitch
        slope = pitch / 7
        half = (pitch - 2 * slope) / 2
        pts += [(a + slope, far), (a + slope + half, far), (a + 2 * slope + half, near), (a + pitch, near)]
    return pts + [(end, near)]


def _sheets(p):
    """The two side walls, the back wall and the roof, folded, the same shape inside and out."""
    side = _corrugated(-2.92, 2.92, 0.28, 20, 1.21, 1.174)
    for sx in (-1, 1):
        inner = [(y, x - 0.004) for y, x in side]
        inlay.ribbon(p, BODY, side, inner, 0.15, 2.505, lambda u, v, t, s=sx: (s * v, u, t))
    back = _corrugated(-1.15, 1.15, 0.28, 7, 3.02, 2.984)
    inlay.ribbon(p, BODY, back, [(x, y - 0.004) for x, y in back], 0.15, 2.505, lambda u, v, t: (u, v, t))
    roof = _corrugated(-2.92, 2.92, 0.5, 11, 2.575, 2.555)
    inlay.ribbon(p, BODY, roof, [(y, z - 0.004) for y, z in roof], -1.165, 1.165, lambda u, v, t: (t, u, v))


def _floor(p):
    planks = [(SEAM, inlay.rect(x - 0.004, -2.91, x + 0.004, 2.99)) for x in (-0.93, -0.69, -0.45, -0.21, 0.03, 0.27, 0.51, 0.75, 0.99)]
    inlay.slab(p, FLOOR, inlay.rect(-1.175, -2.91, 1.175, 2.99), inlay.plane((0, 0, 0.15), (1, 0, 0), (0, 1, 0)), 0.03, planks)


def _leaf(p, s):
    """One door leaf in the shut pose: gasket, framed sunk panels, two locking bars with cams, guides, handles and hinge blades."""
    z0, z1 = DOOR_Z
    x0, x1 = _span(s * 0.0015, s * 1.168)
    outline = inlay.rect(x0, z0, x1, z1)
    inner = inlay.rect(x0 + 0.015, z0 + 0.015, x1 - 0.015, z1 - 0.015)
    frame(p, GASKET, outline, inner, -3.016, -2.988, plane="y")
    frame(p, BODY, inner, inlay.rect(x0 + 0.09, z0 + 0.09, x1 - 0.09, z1 - 0.09), -3.018, -3.0, bevel=0.003, plane="y")
    _box(p, BODY, (x0 + 0.016, x1 - 0.016), (-3.004, -2.99), (z0 + 0.016, z1 - 0.016))
    for z in (0.93, 1.68):
        _box(p, BODY, (x0 + 0.089, x1 - 0.089), (-3.018, -3.003), (z - 0.035, z + 0.035))
    for reach, grip in ((0.3, 1.1), (0.87, 1.22)):
        x = s * reach
        lathe(p, BARS, [(0.185, 0.017), (2.418, 0.017)], centre=(x, -3.027), n=6)
        for z in (0.35, 1.45, 2.3):
            _box(p, BARS, (x - 0.035, x + 0.035), (-3.036, -3.002), (z - 0.025, z + 0.025))
        for za, zb in ((0.167, 0.2), (2.405, 2.437)):
            _box(p, BARS, (x - 0.035, x + 0.035), (-3.044, -3.012), (za, zb))
        away = s if reach < 0.5 else -s
        _box(p, BARS, _span(x, x + away * 0.3), (-3.044, -3.032), (grip - 0.018, grip + 0.018))
        _box(p, BARS, _span(x + away * 0.24, x + away * 0.29), (-3.036, -3.003), (grip - 0.035, grip + 0.035))
    for z in (0.45, 1.0, 1.75, 2.22):
        _box(p, BODY, _span(s * 0.99, s * (PIVOT_X - 0.002)), (-3.036, -3.015), (z + 0.012, z + 0.05))
        lathe(p, BODY, [(z + 0.002, 0.0115), (z + 0.062, 0.0115)], centre=(s * PIVOT_X, PIVOT_Y), n=8)


def _fittings(p, s):
    """What a door leaf hangs on and catches: the body's half of each hinge, and the cam keepers on the sill and header."""
    for z in (0.45, 1.0, 1.75, 2.22):
        _box(p, BODY, _span(s * 1.17, s * PIVOT_X), (PIVOT_Y - 0.0075, FRONT + 0.002), (z - 0.05, z - 0.01))
        lathe(p, BODY, [(z - 0.06, 0.0115), (z - 0.002, 0.0115)], centre=(s * PIVOT_X, PIVOT_Y), n=8)
    for reach in (0.3, 0.87):
        for za, zb in ((0.12, 0.163), (2.447, 2.49)):
            _box(p, BARS, (s * reach - 0.045, s * reach + 0.045), (-3.042, FRONT + 0.002), (za, zb))


@piece("Container")
def shipping_container():
    """A 20 foot shipping container with doors that swing back along its sides."""
    p = Prop("GC_ShippingContainer_01")
    _frame_members(p)
    _sheets(p)
    _floor(p)
    for role, s in (("DoorLeft", -1), ("DoorRight", 1)):
        _fittings(p, s)
        with p.part(role, pivot=(s * PIVOT_X, PIVOT_Y, 0), kind="hinge", axis="z", limit=s * 260):
            _leaf(p, s)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
