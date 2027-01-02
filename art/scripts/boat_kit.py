"""What the boats of three eras share (boats_fifties.py, boats_today.py, boats_neon.py; docs/assets/briefs/boats.md): a hull cut off at the waterline,
deck houses with windows in the surface, railings, funnels.

The front faces -Y. The waterline is at the origin's height, and nothing is under it."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import block, rod
from traffic_kit import SIDES, picture, picture_back, picture_front, strip

GLASS = "glass"


def _around(rows, share, z):
    """The outline at one height, bow first along +X and back along -X. rows = (y, half-width, deck height); share scales its width."""
    return [(x * share, y, z(h)) for y, x, h in rows] + [(-x * share, y, z(h)) for y, x, h in reversed(rows)]


def _sheet(p, colour, ring, way):
    """Closes an outline of `_around` with a strip of quads, facing up (way 1) or down (-1)."""
    n = len(ring)
    for k in range(n // 2 - 1):
        inlay.face(p, colour, [ring[k], ring[k + 1], ring[n - 2 - k], ring[n - 1 - k]][::way])


def hull(p, colours, rows, flare=0.14, boot=0.30, rail=0.0, wall=0.14):
    """A hull: bottom paint, sides, a deck and round it a rail, `rail` m high and `wall` thick. rows = (y, half-width, deck height), bow first.
    colours = (bottom paint, sides, deck)."""
    line, side, deck = colours
    low = _around(rows, 1 - flare, lambda h: 0.0)
    rings = [low, _around(rows, 1 - flare * 0.75, lambda h: boot), _around(rows, 1.0, lambda h: h + rail)]
    hues = [line, side]
    if rail:
        inner = [(y, max(x - wall, 0.02), h) for y, x, h in rows]
        inner[0], inner[-1] = (rows[0][0] + wall, *inner[0][1:]), (rows[-1][0] - wall, *inner[-1][1:])
        rings += [_around(inner, 1.0, lambda h: h + rail), _around(inner, 1.0, lambda h: h)]
        hues += [side, side]
    inlay.shell(p, rings, lambda band, k: hues[band])
    _sheet(p, line, low, -1)
    _sheet(p, deck, rings[-1], 1)


def spread(y0, y1, count, gap):
    """`count` equal spans between y0 and y1 with `gap` between them."""
    wide = (y1 - y0 - gap * (count - 1)) / count
    return [(y0 + k * (wide + gap), y0 + k * (wide + gap) + wide) for k in range(count)]


def side_windows(p, far, wall, ys, zs, count, gap=0.25, glass=GLASS):
    """Windows in both side walls; one long band for far off."""
    for y0, y1 in spread(*ys, 1 if far else count, gap):
        picture(p, wall, glass, strip(y0, y1, *zs), outer=True)


def end_windows(p, far, wall, half, zs, count, ends="fb", gap=0.15, glass=GLASS, door=False):
    """The same in the front (f) and back (b) walls. door = leave out the middle one of an odd count: a door goes there."""
    panes = spread(-half, half, 1 if far else count, gap)
    if door and not far:
        del panes[count // 2]
    for x0, x1 in panes:
        if "f" in ends:
            picture_front(p, wall, glass, strip(x0, x1, *zs))
        if "b" in ends:
            picture_back(p, wall, glass, strip(x0, x1, *zs))


def slanted_pane(p, low, high, glass="screen"):
    """A front window on a slanted wall. low, high = (half-width, y, z) of its edges, on the wall: it stands 2 cm out of it."""
    (w0, y0, z0), (w1, y1, z1) = low, high
    long = ((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
    out = ((z0 - z1) / long, (y1 - y0) / long)                                  # away from the wall: forward and up
    lib.skin(p, glass, [[(x, y + d * out[0], z + d * out[1]) for x, y, z in ((-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1))] for d in (0.02, -0.05)])


def house(p, colour, half, ys, zs, roof=None, over=0.12):
    """A deck house, and its roof in another color standing out a little."""
    block(p, colour, (-half, ys[0], zs[0]), (half, ys[1], zs[1]))
    if roof:
        block(p, roof, (-half - over, ys[0] - over, zs[1] - 0.02), (half + over, ys[1] + over, zs[1] + 0.10))


def funnel(p, far, colour, at, radius, zs, band=None, top="black"):
    """A round funnel with a dark top and a band of color."""
    x, y = at
    low, high = zs
    tall = high - low
    bands = [(low, radius, colour), (low + tall * 0.55, radius * 0.96, band or colour), (low + tall * 0.75, radius * 0.94, top), (high, radius * 0.92, top)]
    n = 6 if far else 10
    rings = [inlay.ring(n, r, z, x, y) for z, r, _ in bands]
    inlay.shell(p, rings, lambda k, _: bands[k][2], (colour, "rubber"))


def railing(p, far, colour, points, tall, step=2.0):
    """A railing along a path of (x, y, z) on a deck: a top bar, a middle bar near by, and posts."""
    for share in (1.0,) if far else (1.0, 0.5):
        lib.sweep(p, colour, [(x, y, z + tall * share) for x, y, z in points], 0.028, n=3)
    for (x0, y0, z0), (x1, y1, z1) in zip(points, points[1:]):
        long = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        count = 1 if far else max(1, round(long / step))
        for k in range(count + 1):
            t = k / count
            x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
            rod(p, colour, (x, y, z - 0.03), (x, y, z + tall), 0.025, n=3)


def both_sides(path):
    """A path given for the right side, run round the boat's front to the other side: mirrored and joined."""
    return [(-x, y, z) for x, y, z in reversed(path)] + list(path)


def hoop(p, colour, at, radius, thick):
    """A ring that hangs flat against a side: a tire, a life ring."""
    x, y, z = at
    lib.sweep(p, colour, [(x, y + b, z + c) for b, c in disc(7, radius - thick, (0.0, 0.0))], thick, n=3, closed=True)


def tires(p, far, x, ys, z, radius=0.42):
    """Old tires hung along both sides as fenders."""
    for s in SIDES:
        for y in ys[::2] if far else ys:
            if far:
                lib.lathe(p, "rubber", [(s * x - 0.13, radius), (s * x + 0.13, radius)], centre=(y, z), axis="x", n=6)
            else:
                hoop(p, "rubber", (s * x, y, z), radius, 0.15)


def door(p, colour, low, high):
    """A door that stands 4 cm out of a wall on both of its faces. low, high = two corners; the wall is where they are the same."""
    flat = [0.04 if abs(a - b) < 1e-6 else 0.0 for a, b in zip(low, high)]
    block(p, colour, tuple(a - d for a, d in zip(low, flat)), tuple(b + d for b, d in zip(high, flat)))


def lamps_of_way(p, x, y, z, size=0.16):
    """The lamps every boat carries: green on the right, red on the left."""
    p.box("glow_green", (-x, y, z), (size, size, size))
    p.box("label_red", (x, y, z), (size, size, size))


def dome(p, far, colour, at, radius):
    """A round radar dome."""
    x, y, z = at
    lib.lathe(p, colour, [(z - 0.03, radius * 0.8), (z + radius * 0.5, radius), (z + radius * 1.0, radius * 0.8), (z + radius * 1.3, radius * 0.3)], centre=(x, y), n=6 if far else 8)


def disc(n, radius, at):
    """Corners (y, z) of a round picture, for `picture`."""
    return [(at[0] + radius * cos(2 * pi * k / n), at[1] + radius * sin(2 * pi * k / n)) for k in range(n)]
