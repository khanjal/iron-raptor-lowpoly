"""A sleigh and two pairs of reindeer in full gallop, for seeing far away against a night sky (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday_sleigh.py
One mesh. The team flies towards -Y; the runners' lowest point is z = 0 and the origin is under the middle of the whole team.
The lead pairs fly a little higher, and the near and far animal of a pair are out of step, so that from the side every leg,
antler and head shows. Sizes: 1.1 m at a reindeer's shoulder.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()

COAT, PALE, ANTLER, DARK = "brown_coat", "cream", "horn_cream", "dark_brown"
RED, TRIM, GOLD, WOOD = "cloth_red", "paint_white", "gold", "wood_dark"
# a leg as (hip or shoulder, knee or hock, hoof) in (y, z): front, then hind
STRIDES = {
    "reach": (((-0.38, 0.80), (-0.78, 0.68), (-1.10, 0.46)), ((0.40, 0.82), (0.80, 0.60), (1.12, 0.36))),
    "gather": (((-0.38, 0.80), (-0.62, 0.42), (-0.30, 0.28)), ((0.40, 0.82), (0.45, 0.40), (0.80, 0.14))),
}


def _legs(p, at, stride, side):
    for hind, leg in enumerate(STRIDES[stride]):
        x = side * (0.13 if hind else 0.12)
        points = [at(x, y, z) for y, z in leg]
        lib.sweep(p, COAT, points, [0.10 if hind else 0.09, 0.062, 0.05], n=3)
        hoof = points[2] + (points[2] - points[1]).normalized() * 0.09
        lib.sweep(p, DARK, [points[2], hoof], [0.055, 0.065], n=3)


def _antler(p, at, side):
    beam = [at(side * 0.06, -0.80, 1.50), at(side * 0.2, -0.58, 1.78), at(side * 0.26, -0.68, 2.10)]
    lib.sweep(p, ANTLER, beam, [0.052, 0.042, 0.026], n=3)
    lib.sweep(p, ANTLER, [at(side * 0.06, -0.80, 1.50), at(side * 0.1, -1.08, 1.76)], [0.042, 0.024], n=3)
    lib.sweep(p, ANTLER, [beam[1], at(side * 0.28, -0.30, 1.98)], [0.038, 0.022], n=3)


def _reindeer(p, where, stride, side):
    base = Vector(where)

    def at(x, y, z):
        return base + Vector((x, y, z))

    lib.tube(p, COAT, "y", [(base.y + y, rx, rz, base.x, base.z + z) for y, rx, rz, z in (
        (-0.64, 0.07, 0.09, 0.93), (-0.34, 0.24, 0.32, 0.85), (0.44, 0.20, 0.25, 0.95),
        (0.70, 0.06, 0.07, 1.00))], n=5)
    lib.sweep(p, PALE, [at(0, 0.62, 0.98), at(0, 0.80, 1.14)], [0.09, 0.025], n=3)          # the pale tail
    lib.sweep(p, PALE, [at(0, -0.40, 0.92), at(0, -0.63, 1.18), at(0, -0.80, 1.40)], [0.19, 0.14, 0.11], n=4)
    lib.sweep(p, COAT, [at(0, -0.71, 1.46), at(0, -0.90, 1.41), at(0, -1.14, 1.29)], [0.12, 0.11, 0.065], n=4)
    for s in (-1, 1):
        _antler(p, at, s)
    _legs(p, at, stride, side)


def _team(p):
    """Two pairs, the leaders higher, each joined by a yoke to the trace that runs back to the sleigh."""
    trace = [Vector((0, 0.72, 0.92))]
    for row, (y, lift) in enumerate(((-1.05, 0.12), (-3.35, 0.46))):
        for side in (-1, 1):
            stride = "reach" if (side < 0) == (row == 0) else "gather"
            _reindeer(p, (side * 0.48, y + (0.0 if side < 0 else -0.46), lift + (0.0 if side < 0 else 0.20)), stride, side)
        near = Vector((-0.48, y - 0.52, lift + 1.06))
        far = Vector((0.48, y - 0.98, lift + 1.26))
        lib.sweep(p, WOOD, [near, far], 0.035, n=3)
        trace.append((near + far) / 2)
    lib.sweep(p, WOOD, trace, 0.03, n=3)
    return trace[1]


def _runner(p, x):
    path = [(2.55, 0.16), (2.25, 0.035), (1.0, 0.035), (0.75, 0.10), (0.50, 0.30), (0.42, 0.55), (0.55, 0.70), (0.72, 0.62), (0.70, 0.50)]
    lib.sweep(p, GOLD, [(x, y, z) for y, z in path], [0.045, 0.048, 0.048, 0.048, 0.046, 0.044, 0.042, 0.038, 0.032], n=3)
    for foot, head in ((1.02, 1.12), (2.05, 1.95)):
        lib.sweep(p, GOLD, [(x, foot, 0.04), (x * 0.9, head, 0.46)], 0.042, n=3)


def _body(p):
    side = [(0.82, 0.40), (2.22, 0.40), (2.55, 0.80), (2.68, 1.38), (2.52, 1.46), (2.30, 1.10), (2.05, 0.88), (1.30, 0.80),
            (1.06, 1.14), (0.78, 1.18), (0.66, 0.98), (0.80, 0.90)]
    for x0, x1 in ((-0.54, -0.46), (0.46, 0.54)):
        lib.prism(p, RED, side, x0, x1, plane="x")
        lib.sweep(p, GOLD, [((x0 + x1) / 2, y, z) for y, z in side[3:11]], 0.042, n=3)
    lib.block(p, WOOD, (-0.465, 0.82, 0.41), (0.465, 2.22, 0.49))        # a little above the sides' lower edge
    lib.prism(p, RED, [(0.80, 0.42), (0.92, 0.42), (0.80, 1.00), (0.68, 1.00)], -0.475, 0.475, plane="x")
    lib.prism(p, RED, [(2.18, 0.42), (2.30, 0.42), (2.72, 1.36), (2.56, 1.40)], -0.47, 0.47, plane="x")
    lib.block(p, DARK, (-0.47, 1.55, 0.48), (0.47, 1.85, 0.82))


def _driver(p, rein_end):
    """rein_end: where the reins leave the trace, at the hindmost yoke; they pass over the dash to the hands."""
    lib.sweep(p, RED, [(0, 1.72, 0.80), (0, 1.68, 1.15), (0, 1.62, 1.45)], [0.24, 0.27, 0.17], n=5)
    lib.sweep(p, TRIM, [(0, 1.62, 1.04), (0, 1.62, 1.11)], 0.285, n=5)
    hol.ball(p, "skin", (0, 1.57, 1.62), 0.15, n=5)
    lib.sweep(p, TRIM, [(0, 1.46, 1.60), (0, 1.42, 1.38), (0, 1.50, 1.24)], [0.10, 0.09, 0.02], n=4)
    lib.sweep(p, RED, [(0, 1.57, 1.72), (0, 1.66, 2.02), (0, 1.92, 2.08), (0, 2.16, 1.90)], [0.17, 0.10, 0.065, 0.045], n=4)
    hol.ball(p, TRIM, (0, 2.19, 1.85), 0.10, n=4)
    for x in (-0.22, 0.22):
        hand = Vector((x * 0.55, 1.10, 1.24))
        lib.sweep(p, RED, [(x, 1.64, 1.36), (x * 1.1, 1.36, 1.14), tuple(hand)], [0.09, 0.075, 0.06], n=3)
        lib.sweep(p, "black", [tuple(hand), (x * 0.5, 1.02, 1.22)], 0.065, n=3)
        lib.sweep(p, WOOD, [(x * 0.5, 1.05, 1.23), tuple(rein_end)], 0.022, n=3)
    for x in (-0.2, 0.2):
        lib.sweep(p, DARK, [(x, 1.62, 0.70), (x, 1.20, 0.74), (x, 1.05, 0.48)], [0.11, 0.09, 0.08], n=3)


def _sack(p):
    lib.tube(p, "tan", "z", [(0.47, 0.26, 0.22, 0, 2.08), (0.80, 0.42, 0.34, 0, 2.12), (1.30, 0.40, 0.31, 0, 2.20),
                             (1.62, 0.16, 0.14, 0, 2.26), (1.72, 0.06, 0.06, 0, 2.27)], n=6)
    lib.sweep(p, WOOD, [(0, 2.27, 1.66), (0, 2.28, 1.73)], 0.09, n=5)
    lib.tube(p, "tan", "z", [(1.72, 0.06, 0.06, 0, 2.28), (1.86, 0.15, 0.13, 0.02, 2.32)], n=5)


@piece("Sleigh")
def sleigh():
    p = Prop("GD_Sleigh_01")
    front = _team(p)
    for x in (-0.55, 0.55):
        _runner(p, x)
    for y in (1.12, 1.95):
        lib.rod(p, GOLD, (-0.5, y, 0.45), (0.5, y, 0.45), 0.035, n=3)
    _body(p)
    _driver(p, front)
    lib.rod(p, WOOD, (-0.5, 0.74, 0.92), (0.5, 0.74, 0.92), 0.035, n=3)
    _sack(p)
    shift = 1.2                                                # the middle of the team over the origin

    def centre(obj):
        for v in obj.data.vertices:
            v.co.y += shift

    p.post = centre
    return p


if __name__ == "__main__":
    lib.run(PIECES, hol.FOLDER)
