"""What the vehicles of cities_fifties.py, cities_today.py and cities_neon.py share (docs/assets/briefs/city-traffic.md): wings over the wheels of an old car,
the glass storey of a bus and the lit sign of a taxi, on the vehicles of traffic_kit.py."""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_lib as lib
from traffic_kit import BLACK, END, PILLAR, SIDES, WINDOW, block, picture_back, picture_front

LEFT, RIGHT = (1,), (-1,)             # sides of the vehicle: +X is its left


def arc(y, z, reach, start, end, steps):
    """Points (y, z) round a wheel: 0 degrees is straight ahead of it, 90 over it, 180 behind."""
    turns = [radians(start + (end - start) * k / steps) for k in range(steps + 1)]
    return [(y - reach * cos(a), z + reach * sin(a)) for a in turns]


def _across(path, k):
    """The way out from a path of (y, z) at its point k: to the left of its direction, which is up where it runs to the back."""
    (y0, z0), (y1, z1) = path[max(0, k - 1)], path[min(len(path) - 1, k + 1)]
    long = ((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
    return -(z1 - z0) / long, (y1 - y0) / long


def wing(p, colour, inner, outer, path, thick=0.07, sides=SIDES):
    """A mudguard on each side, along a path of (y, z) from front to back: a shell with a rounded outer edge, from x = inner to outer."""
    section = ((inner, 0.0), (outer, -0.03), (outer, thick * 0.4), (outer - 0.06, thick), (inner, thick))
    for s in sides:
        rows = []
        for k, (y, z) in enumerate(path):
            dy, dz = _across(path, k)
            rows.append([(s * x, y + dy * up, z + dz * up) for x, up in section])
        lib.skin(p, colour, rows)


def wings(p, far, colour, plan, inner, board, outer=None):
    """Both wings of each side and the running board between them, in one sweep. inner = (x in front, x behind); board = its height."""
    outer, steps = outer or plan.width / 2, 3 if far else 6
    (front, back), reach = plan.axles, plan.radius + 0.05
    wing(p, colour, inner[0], outer, [*arc(front, plan.radius, reach, 0, 135, steps), (front + reach + 0.10, board)])
    wing(p, colour, inner[1], outer, [(back - reach - 0.10, board), *arc(back, plan.radius, reach, 45, 190, steps)])
    for s in SIDES:
        x = sorted((s * inner[1], s * (outer - 0.012)))
        block(p, BLACK, (x[0], front + reach + 0.06, board - 0.03), (x[1], back - reach - 0.06, board + 0.03))


def posts(first, last, count, post=0.10):
    """(y, kind) of a row of windows between two places, a post before, between and after them."""
    step = (last - first - post) / count
    out = []
    for k in range(count):
        out += [(first + step * k, PILLAR), (first + step * k + post, WINDOW)]
    return [*out, (last - post, PILLAR), (last, END)]


def storey(p, colour, glass, rows, belt, top, crown, half, screen=True, nose=0.94):
    """A storey of a bus: windows from `belt` to `top` all along, the roof's edge above them at `crown`. rows = (y, kind). Its ends are upright: glass in a
    frame in front (screen), a window at the back. nose = the width of its front end."""
    wide = [half * nose, *[half] * (len(rows) - 2), half * 0.97]
    stations = [(y, top + 0.06, w, crown, w - 0.14, w, kind) for (y, kind), w in zip(rows, wide)]
    era.cabin(p, stations, belt, (colour, colour, glass))
    edge = wide[0] + 0.01
    if screen:
        for low, high in ((top, crown + 0.01), (belt - 0.01, belt + 0.05)):
            picture_front(p, glass, colour, [(-edge, low), (edge, low), (edge, high), (-edge, high)])
        for a, b in ((-edge, -edge + 0.08), (-0.03, 0.03), (edge - 0.08, edge)):
            picture_front(p, glass, colour, [(a, belt), (b, belt), (b, top), (a, top)])
    else:
        picture_front(p, glass, colour, [(-edge, belt - 0.01), (edge, belt - 0.01), (edge, crown + 0.01), (-edge, crown + 0.01)])
    return stations


def back_window(p, ground, glass, half, low, high):
    picture_back(p, ground, glass, [(-half, low), (half, low), (half, high), (-half, high)])


def sign(p, far, colour, y, z, wide=0.46, deep=0.16, tall=0.14):
    """A blank sign on a taxi's roof at height z, sunk in a little."""
    block(p, colour, (-wide / 2, y - deep / 2, z - 0.03), (wide / 2, y + deep / 2, z + tall), cut=0.0 if far else 0.025)


__all__ = ["LEFT", "RIGHT", "arc", "back_window", "posts", "sign", "storey", "wing", "wings"]
