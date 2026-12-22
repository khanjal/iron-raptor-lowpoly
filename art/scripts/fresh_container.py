"""A 20 foot shipping container, sound and rusty: cast corners with their oval holes, rails with fork pockets, corrugated walls and roof, a plank floor and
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
RUST = "rust"
FADED = "fabric_blue"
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
BLADE_Y = (-3.041, -3.031)
LIP_Y = (-3.0235, -3.0165)
DOORS = (("DoorLeft", -1, ("DoorRight",)), ("DoorRight", 1, ()))          # role, side, the doors that lie over it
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


def _rusted_rail(p, side):
    """A lower side rail with its fork pockets and an uneven band of rust along its whole length, in the paint."""
    tops = (0.07, 0.12, 0.085, 0.15, 0.055, 0.1, 0.13, 0.06, 0.145, 0.09, 0.05, 0.115, 0.08, 0.14, 0.065)
    step = 5.704 / (len(tops) - 1)
    band = [(-2.852, 0.0), (2.852, 0.0)] + [(2.852 - step * i, tops[::side][i]) for i in range(len(tops))]
    pockets = [inlay.rect(y0, 0.03, y1, 0.145) for y0, y1 in ((-1.2025, -0.8475), (0.8475, 1.2025))]
    inlay.slab(p, BODY, inlay.rect(-2.852, 0.0, 2.852, 0.16), inlay.plane((side * 1.219, 0, 0), (0, side, 0), (0, 0, 1)), 0.059,
               [(RUST, band)], holes=pockets)


def _rusted_post(p, side):
    """A door end corner post with a rust streak run down its face from under each hinge."""
    u0, u1 = sorted((side * 1.17, side * (HALF_X - 0.001)))
    mid = side * 1.203
    marks = [(RUST, [(mid - 0.015, z - 0.062), (mid + 0.015, z - 0.062), (mid + 0.006, z - 0.062 - long * 0.5),
                     (mid + 0.002, z - 0.062 - long), (mid - 0.006, z - 0.062 - long * 0.45)])
             for z, long in ((0.45, 0.2), (1.0, 0.36), (1.75, 0.45), (2.22, 0.27))]
    inlay.slab(p, BODY, inlay.rect(u0, CAST[2], u1, HEIGHT - CAST[2]), inlay.plane((0, -3.029, 0), (1, 0, 0), (0, 0, 1)), 0.119, marks)


def _corner(p, sx, sy, rusted):
    """The two castings of a corner and the post between them."""
    for top in (False, True):
        _casting(p, sx, sy, top)
    if rusted and sy < 0:
        _rusted_post(p, sx)
        return
    inner = 1.17 if sy < 0 else 1.14
    _box(p, BODY, _span(sx * inner, sx * (HALF_X - 0.001)), _span(sy * 2.91, sy * 3.029), (CAST[2], HEIGHT - CAST[2]))


def _side_rails(p, sx, rusted):
    """The bottom rail with its fork pockets and the top rail of one side."""
    if rusted:
        _rusted_rail(p, sx)
    else:
        pockets = [-2.852, -1.2025, -0.8475, 0.8475, 1.2025, 2.852]
        inlay.lattice(p, BODY, pockets, [0.0, 0.03, 0.145, 0.16], lambda u, v, w: (sx * (1.219 - w * 0.059), u, v),
                      lambda i, j: not (j == 1 and i in (1, 3)))
    _box(p, BODY, _span(sx * 1.16, sx * 1.219), (-2.852, 2.852), (2.5, 2.585))


def _frame_members(p, rusted=False):
    """Castings, corner posts, the side rails with their fork pockets, and the end sills and headers."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            _corner(p, sx, sy, rusted)
        _side_rails(p, sx, rusted)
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


def _back(p):
    """The folded back wall."""
    back = _corrugated(-1.15, 1.15, 0.28, 7, 3.02, 2.984)
    inlay.ribbon(p, BODY, back, [(x, y - 0.004) for x, y in back], 0.15, 2.505, lambda u, v, t: (u, v, t))


def _sheets(p):
    """The two side walls, the back wall and the roof, folded, the same shape inside and out."""
    side = _corrugated(-2.92, 2.92, 0.28, 20, 1.21, 1.174)
    for sx in (-1, 1):
        inner = [(y, x - 0.004) for y, x in side]
        inlay.ribbon(p, BODY, side, inner, 0.15, 2.505, lambda u, v, t, s=sx: (s * v, u, t))
    _back(p)
    roof = _corrugated(-2.92, 2.92, 0.5, 11, 2.575, 2.555)
    inlay.ribbon(p, BODY, roof, [(y, z - 0.004) for y, z in roof], -1.165, 1.165, lambda u, v, t: (t, u, v))


def _floor(p):
    planks = [(SEAM, inlay.rect(x - 0.004, -2.91, x + 0.004, 2.99)) for x in (-0.93, -0.69, -0.45, -0.21, 0.03, 0.27, 0.51, 0.75, 0.99)]
    inlay.slab(p, FLOOR, inlay.rect(-1.175, -2.91, 1.175, 2.99), inlay.plane((0, 0, 0.15), (1, 0, 0), (0, 1, 0)), 0.03, planks)


def _leaf(p, s, bent=0.0):
    """One door leaf in the shut pose: gasket, framed sunk panels, two locking bars with cams, guides, handles and hinge blades. `bent` bows
    the outer bar that far out at handle height."""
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
        if bent and reach < 0.5:
            inlay.bar(p, BARS, [(x, -3.027, 0.185), (x, -3.027, 0.9), (x, -3.027 - bent, 1.2), (x, -3.027, 1.6), (x, -3.027, 2.418)],
                      0.017, n=6)
        else:
            lathe(p, BARS, [(0.185, 0.017), (2.418, 0.017)], centre=(x, -3.027), n=6)
        for z in (0.35, 1.45, 2.3):
            _box(p, BARS, (x - 0.035, x + 0.035), (-3.036, -3.002), (z - 0.025, z + 0.025))
        for za, zb in ((0.167, 0.2), (2.405, 2.437)):
            _box(p, BARS, (x - 0.035, x + 0.035), (-3.044, -3.012), (za, zb))
        away = s if reach < 0.5 else -s
        _box(p, BARS, _span(x, x + away * 0.3), (-3.044, -3.032), (grip - 0.018, grip + 0.018))
        _box(p, BARS, _span(x + away * 0.24, x + away * 0.29), (-3.036, -3.003), (grip - 0.035, grip + 0.035))
    for z in (0.45, 1.0, 1.75, 2.22):
        # the blade: deep on the door, and only its front half over the post, so that it swings clear of the post's face
        _box(p, BODY, _span(s * 0.99, s * 1.166), (BLADE_Y[0], -3.015), (z + 0.012, z + 0.05))
        _box(p, BODY, _span(s * 1.16, s * (PIVOT_X - 0.002)), BLADE_Y, (z + 0.012, z + 0.05))
        lathe(p, BODY, [(z + 0.002, 0.0115), (z + 0.062, 0.0115)], centre=(s * PIVOT_X, PIVOT_Y), n=8)
    if s > 0:
        # the lip that covers the slit between the doors: fixed to this one, a hair in front of the other, so this one opens first
        _box(p, BODY, (0.017, 0.045), LIP_Y, (z0 + 0.02, z1 - 0.02))
        _box(p, BODY, (-0.03, 0.02), (LIP_Y[0], -3.0186), (z0 + 0.02, z1 - 0.02))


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
    for role, s, over in DOORS:
        _fittings(p, s)
        with p.part(role, pivot=(s * PIVOT_X, PIVOT_Y, 0), kind="hinge", axis="z", limit=s * 260, under=over):
            _leaf(p, s)
    return p


SIDE_SPAN = (-2.92, 2.92)
WALL_Z = (0.15, 2.505)
# dents of the side walls: (side, run, height, run reach, height reach, depth)
_DENTS = ((-1, -1.6, 1.15, 0.45, 0.35, 0.1), (-1, 0.9, 1.75, 0.3, 0.28, 0.07), (1, 0.4, 0.95, 0.55, 0.4, 0.11),
          (1, -2.0, 1.8, 0.28, 0.3, 0.065))
# streaks from the top rail: (run, half width, length) per side
_STREAKS = {-1: ((-2.5, 0.055, 0.9), (-1.05, 0.035, 0.45), (-0.35, 0.065, 1.35), (1.65, 0.045, 0.7), (2.45, 0.035, 0.4)),
            1: ((-2.62, 0.04, 0.5), (-1.25, 0.06, 1.15), (1.3, 0.035, 0.55), (2.1, 0.065, 1.4))}


def _dome(t):
    """1 at the middle of a dent, 0 at its reach and beyond."""
    return max(0.0, 1.0 - t * t)


def _fold_at(path, run):
    """The depth of a fold line at a place along it."""
    for (a, da), (b, db) in zip(path, path[1:]):
        if a <= run <= b:
            return da + (db - da) * ((run - a) / (b - a) if b > a else 0.0)
    return path[-1][1]


def _dent_depth(side, run, z):
    return sum(depth * _dome((run - y) / wide) * _dome((z - h) / tall) for s, y, h, wide, tall, depth in _DENTS if s == side)


def _wall_cells(side, runs):
    """One cell per strip of the wall, cut in height only where a dent reaches it."""
    cells = []
    for a, b in zip(runs, runs[1:]):
        levels = set(WALL_Z)
        for s, y, h, wide, tall, _ in _DENTS:
            if s == side and b > y - wide and a < y + wide:
                levels.update(h + tall * k / 2 for k in range(-2, 3))
        heights = sorted(levels)
        cells += [(BODY, inlay.rect(a, z0, b, z1)) for z0, z1 in zip(heights, heights[1:]) if b - a > 1e-6]
    return cells


def _wall_rust(side):
    """Rust on one side wall, as (colour, outline in (run, height)): streaks from the top rail and a ragged patch under each dent."""
    top = WALL_Z[1]
    marks = [(RUST, [(y - w, top), (y + w, top), (y + w * 0.6, top - long * 0.45), (y + w * 0.15, top - long), (y - w * 0.3, top - long * 0.5)])
             for y, w, long in _STREAKS[side]]
    ragged = ((-0.85, 0.0), (-0.62, 0.08), (-0.4, 0.02), (-0.1, 0.13), (0.15, 0.04), (0.45, 0.1), (0.62, 0.01), (0.85, 0.05),
              (0.66, -0.08), (0.42, -0.03), (0.28, -0.17), (0.05, -0.06), (-0.25, -0.12), (-0.42, -0.05), (-0.68, -0.11))
    marks += [(RUST, [(y + wide * du, h - tall * 0.55 + dz) for du, dz in ragged]) for s, y, h, wide, tall, _ in _DENTS if s == side]
    return marks


def _dented_side(p, side):
    """One side wall with its panels pushed in and rust in the paint; plain inside."""
    path = _corrugated(*SIDE_SPAN, 0.28, 20, 1.21, 1.174)
    cells = _wall_cells(side, [run for run, _ in path])
    outline = inlay.rect(SIDE_SPAN[0], WALL_Z[0], SIDE_SPAN[1], WALL_Z[1])

    def place(run, z, inset):
        return (side * (_fold_at(path, run) - _dent_depth(side, run, z) - inset), run, z)

    for marks, inset, facing in ((_wall_rust(side), 0.0, side), ((), 0.004, -side)):
        points, tris = inlay.triangulate(outline, cells + list(marks))
        for i, j, k, mid in tris:
            corners = [place(*points[n], inset) for n in (i, j, k)]
            inlay.face_towards(p, inlay.paint_at(mid, BODY, marks), corners, (facing, 0, 0))


def _roof_pools():
    """Rust lying in the valleys between two corrugations, longer across the roof than along it."""
    pools = []
    for valley, x0, x1 in ((1, -0.85, 0.35), (4, -0.2, 0.95), (5, -0.7, 0.55), (8, -1.0, -0.15)):
        a = -2.75 + valley * 0.5 + 0.08
        b, long = a + 0.2, x1 - x0
        pools.append((RUST, [(x0, a + 0.06), (x0 + long * 0.2, a), (x0 + long * 0.55, a + 0.05), (x1 - long * 0.1, a + 0.01),
                             (x1, a + 0.1), (x1 - long * 0.25, b), (x0 + long * 0.45, b - 0.05), (x0 + long * 0.12, b - 0.01)]))
    return pools


def _sagging_roof(p):
    """The corrugated roof, sunk in the middle, with rust pooled in its valleys."""
    path = _corrugated(*SIDE_SPAN, 0.5, 11, 2.575, 2.555)
    centre, reach, half = -0.2, 1.1, 1.165
    cells = []
    for (c, _), (d, _) in zip(path, path[1:]):
        parts = 4 if d > centre - reach and c < centre + reach else 1
        across = [half * (2 * i / parts - 1) for i in range(parts + 1)]
        cells += [(BODY, inlay.rect(a, c, b, d)) for a, b in zip(across, across[1:]) if d - c > 1e-6]
    outline = inlay.rect(-half, SIDE_SPAN[0], half, SIDE_SPAN[1])

    def place(x, y, inset):
        sag = 0.07 * _dome(x / half) * _dome((y - centre) / reach)
        return (x, y, _fold_at(path, y) - sag - inset)

    for marks, inset, facing in ((_roof_pools(), 0.0, 1), ((), 0.004, -1)):
        points, tris = inlay.triangulate(outline, cells + list(marks))
        for i, j, k, mid in tris:
            corners = [place(*points[n], inset) for n in (i, j, k)]
            inlay.face_towards(p, inlay.paint_at(mid, BODY, marks), corners, (0, 0, facing))


def _fade(p):
    """The shared members are built in the sound container's red; this one was blue."""
    for parts in (p.parts, *(group["parts"] for group in p.groups.values())):
        if BODY in parts:
            parts[FADED] = parts.pop(BODY)


@piece("ContainerRusty")
def rusty_container():
    """The same container after years outside: dented walls, a sagging roof, rust, one door ajar with a bent locking bar."""
    p = Prop("GC_ShippingContainer_Rusty_01")
    _frame_members(p, rusted=True)
    for side in (-1, 1):
        _dented_side(p, side)
    _back(p)
    _sagging_roof(p)
    _floor(p)
    for (role, s, over), ajar, bent in zip(DOORS, (0, 25), (0.0, 0.035)):
        _fittings(p, s)
        with p.part(role, pivot=(s * PIVOT_X, PIVOT_Y, 0), kind="hinge", axis="z", limit=s * 260, rest=s * ajar, under=over):
            _leaf(p, s, bent)
    _fade(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
