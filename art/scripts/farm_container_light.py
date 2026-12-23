"""The rusty 20 foot container again, for placing many of them out in the open: the same size, colours and rust, doors shut and fixed,
under 2,000 triangles (the detailed one, fresh_container.py, opens).

Run:  blender --python art/scripts/farm_container_light.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import nature_lib as nat
from fresh_container import (BARS, FADED, FLOOR, GASKET, HALF_X, HALF_Y, HEIGHT, CAST, PIVOT_X, RUST, _corrugated)
from fresh_lib import Prop, block, lathe

PIECES, piece = lib.registry()
_SILL = 0.158                   # m: the top of the lower end sills
_WALL = (0.15, 2.505)           # m: the walls run between these heights
_FOLDS = 9
_RUSTED = (0.2, 0.22, 0.46, 0.26, 0.17, 0.18, 0.36, 0.64, 0.4, 0.19, 0.2, 0.3, 0.18)          # the height the rust has climbed, fold by fold


def _wall(p, path, place):
    """A folded wall 4 mm thick as one closed solid, its outside rusted up from the foot. `path` is the fold line as (run, depth) and
    place(run, depth, z) puts it in the model."""
    z0, z1 = _WALL
    shell = nat.Shell()
    columns = []
    for i, (run, depth) in enumerate(path):
        high = z0 + _RUSTED[i % len(_RUSTED)]
        columns.append([shell.vert(place(run, depth, z)) for z in (z0, high, z1)]
                       + [shell.vert(place(run, depth - 0.004, z)) for z in (z1, z0)])
    for a, b in zip(columns, columns[1:]):
        for k, colour in enumerate((RUST, FADED, FADED, FADED, RUST)):
            shell.face((a[k], b[k], b[(k + 1) % 5], a[(k + 1) % 5]), colour)
    shell.face(columns[0], FADED)
    shell.face(columns[-1][::-1], FADED)
    shell.commit(p)


def _box(p, colour, xs, ys, zs):
    block(p, colour, (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)))


def _frame(p):
    """Corner castings, posts, side rails with their rust band and the end sills and headers."""
    wx, wy, wz = CAST
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z0 in (0.0, HEIGHT - wz):
                _box(p, FADED, (sx * (HALF_X - wx), sx * HALF_X), (sy * (HALF_Y - wy), sy * HALF_Y), (z0, z0 + wz))
            _box(p, RUST if sy < 0 else FADED, (sx * 1.14, sx * (HALF_X - 0.001)), (sy * 2.91, sy * 3.029), (wz, HEIGHT - wz))
        _box(p, RUST, (sx * 1.16, sx * 1.219), (-2.852, 2.852), (0.0, 0.07))
        _box(p, FADED, (sx * 1.161, sx * 1.218), (-2.851, 2.851), (0.069, 0.16))       # let into the one below: no shared face
        _box(p, FADED, (sx * 1.16, sx * 1.219), (-2.852, 2.852), (2.5, 2.585))
    for sy in (-1, 1):
        y = (sy * 2.91, sy * 3.029)
        _box(p, FADED, (-1.14, 1.14), y, (0.002, _SILL))
        _box(p, FADED, (-1.14, 1.14), y, (2.45, HEIGHT - 0.002))


def _doors(p):
    """The two shut leaves with their gasket, ribs, locking bars, handles and rust."""
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.004, s * 1.14))
        inlay.slab(p, FADED, inlay.rect(x0, 0.165, x1, 2.44), inlay.plane((0, -3.016, 0), (1, 0, 0), (0, 0, 1)), 0.026,
                   [(RUST, [(x0 + 0.08, 0.17), (x1 - 0.06, 0.17), (x1 - 0.1, 0.34), (x0 + 0.62, 0.27), (x0 + 0.36, 0.47),
                            (x0 + 0.12, 0.3)])])
        for z in (0.93, 1.68):
            _box(p, FADED, (s * 0.09, s * 1.06), (-3.022, -3.014), (z - 0.035, z + 0.035))
        for reach, grip in ((0.3, 1.1), (0.87, 1.22)):
            x = s * reach
            lathe(p, BARS, [(_SILL - 0.02, 0.017), (2.46, 0.017)], centre=(x, -3.027), n=6)
            away = s if reach < 0.5 else -s
            _box(p, BARS, (x, x + away * 0.3), (-3.046, -3.036), (grip - 0.018, grip + 0.018))
        for z in (0.45, 1.0, 1.75, 2.22):
            _box(p, FADED, (s * 1.08, s * (PIVOT_X - 0.002)), (-3.036, -3.012), (z + 0.012, z + 0.05))
    _box(p, GASKET, (-0.012, 0.012), (-3.012, -2.998), (0.165, 2.44))


def _roof(p):
    path = _corrugated(-2.92, 2.92, 0.72, 8, 2.575, 2.555)
    pools = [(RUST, [(-0.7, -1.2), (0.5, -1.0), (0.3, -0.45), (-0.4, -0.6)]),
             (RUST, [(-0.2, 1.1), (0.9, 1.25), (0.75, 1.8), (0.05, 1.65)])]
    inlay.ribbon(p, FADED, path, [(y, z - 0.004) for y, z in path], -1.165, 1.165, lambda u, v, t: (t, u, v))
    for colour, corners in pools:
        inlay.slab(p, colour, corners, inlay.plane((0, 0, 2.577), (1, 0, 0), (0, 1, 0)), 0.01)


@piece("ContainerRustyLight")
def light_container():
    p = Prop("GC_ShippingContainer_RustyLight_01")
    _frame(p)
    side = _corrugated(-2.92, 2.92, 0.62, _FOLDS, 1.21, 1.174)
    for sx in (-1, 1):
        _wall(p, side, lambda run, depth, z, s=sx: (s * depth, run, z))
    _wall(p, _corrugated(-1.15, 1.15, 0.4, 5, 3.02, 2.984), lambda run, depth, z: (run, depth, z))
    _roof(p)
    _box(p, FLOOR, (-1.175, 1.175), (-2.91, 2.99), (0.12, 0.149))
    _doors(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
