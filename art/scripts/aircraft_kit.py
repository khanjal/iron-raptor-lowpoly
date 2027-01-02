"""What the aircraft of three eras share (aircraft_fifties.py, aircraft_today.py, aircraft_neon.py; docs/assets/briefs/aircraft.md): round bodies
painted by height, wings, fins, propellers and rotors that spin, wheels, lamps of way.

The front faces -Y. Aircraft are as they fly: wheels that fold are up, and the lowest point is at the origin's height."""

import sys
from math import asin, cos, degrees, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import lathe, rod
from traffic_kit import SIDES, picture, strip

GLASS = "glass"
NEAR_SIDES, FAR_SIDES = 12, 8


def body(p, far, stations, paint, caps, sides=NEAR_SIDES):
    """A body through oval sections (y, half-width, half-height, height of the middle), front to back. paint(band, rise) gives a color: rise is
    how far a face looks up, from -90 (down) over 0 (a side wall) to 90 (up). caps = colors of the front and the rear end."""
    n = FAR_SIDES if far else sides
    turns = [2 * pi * k / n + pi / n for k in range(n)]
    rings = [[(-w * cos(a), y, z + h * sin(a)) for a in turns] for y, w, h, z in stations]
    rises = [degrees(asin(max(-1.0, min(1.0, sin(2 * pi * (k + 1) / n))))) for k in range(n)]
    inlay.shell(p, rings, lambda band, k: paint(band, rises[k]), caps)


def _foil(chord, thick, fine):
    """A wing's section as (along, across) from its leading edge round."""
    if fine:
        return [(0, 0), (chord * 0.08, thick * 0.34), (chord * 0.33, thick * 0.5), (chord, 0.012), (chord, -0.012), (chord * 0.33, -thick * 0.5), (chord * 0.08, -thick * 0.34)]
    return [(0, 0), (chord * 0.33, thick * 0.5), (chord, 0), (chord * 0.33, -thick * 0.5)]


def wing(p, far, colour, stations, sides=SIDES):
    """A wing on each side. stations = (distance out, leading edge, height, chord, thickness), root to tip."""
    for s in sides:
        lib.skin(p, colour, [[(s * out, lead + a, z + b) for a, b in _foil(chord, thick, not far)] for out, lead, z, chord, thick in stations])


def fin(p, far, colour, stations, x=0.0, lean=0.0):
    """An upright fin. stations = (height, leading edge, chord, thickness), low to high; lean = how far it leans out per meter."""
    low = stations[0][0]
    lib.skin(p, colour, [[(x + b + lean * (z - low), lead + a, z) for a, b in _foil(chord, thick, not far)] for z, lead, chord, thick in stations])


def spun(p, far, role, at, axis, blades, on=None, hand=1):
    """A propeller or rotor that spins about `axis` through `at`. blades = (count, radius, chord, color, color of the tips or None, turn of the
    first one in degrees, color and radius of the hub). Far off it has plain blades on a small block."""
    count, radius, chord, colour, tip, turn, hub, core = blades
    with p.part(role, pivot=at, kind="spin", axis=axis, limit=360.0, on=on):
        t = "xyz".index(axis)
        if far:
            tip = None
            p.box(hub, at, tuple(core * (3.0 if i == t else 1.6) for i in range(3)))
        else:
            lathe(p, hub, [(at[t] - core * 1.1, core * 0.35), (at[t] - core * 0.4, core), (at[t] + core * 1.3, core)], centre=tuple(v for i, v in enumerate(at) if i != t), axis=axis, n=6)
        for k in range(count):
            a = radians(turn) + 2 * pi * k / count
            _blade(p, colour, at, t, a, (core * 0.6, radius * (0.86 if tip else 1.0)), chord, hand)
            if tip:
                _blade(p, tip, at, t, a, (radius * 0.86, radius), chord, hand)


def _blade(p, colour, at, t, angle, reach, chord, hand):
    """One flat blade, a little pitched. t = index of the axis it turns about; hand = 1 or -1, the way it is pitched."""
    u, v = [i for i in range(3) if i != t]
    rings = []
    for r in reach:
        ring = []
        for along, across in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
            w, d = along * chord, across * chord * 0.16 + along * chord * 0.30 * hand
            point = list(at)
            point[u] += r * cos(angle) - w * sin(angle)
            point[v] += r * sin(angle) + w * cos(angle)
            point[t] += d
            ring.append(tuple(point))
        rings.append(ring)
    lib.skin(p, colour, rings)


def pod(p, far, colour, x, z, profile, near=10):
    """A round engine pod along the body: profile = (y, radius)."""
    lathe(p, colour, profile, centre=(x, z), axis="y", n=6 if far else near)


def wheel(p, far, x, y, radius, wide=0.16, z=None, hub="metal_galv"):
    """A wheel standing on the ground (or with its middle at z)."""
    z = radius if z is None else z
    lathe(p, "rubber", [(x - wide / 2, radius * 0.86), (x - wide / 4, radius), (x + wide / 4, radius), (x + wide / 2, radius * 0.86)] if not far else [(x - wide / 2, radius), (x + wide / 2, radius)],
          centre=(y, z), axis="x", n=6 if far else 10)
    if not far:
        lathe(p, hub, [(x - wide / 2 - 0.015, radius * 0.45), (x + wide / 2 + 0.015, radius * 0.45)], centre=(y, z), axis="x", n=6)


def lamps(p, x, y, z, size=0.14):
    """The lamps of way: green on the right, red on the left."""
    for s in SIDES:
        lamp(p, s, x, y, z, size)


def lamp(p, s, x, y, z, size=0.14):
    """One of them: s = 1 for the left."""
    p.box("glow_red" if s > 0 else "glow_green", (s * x, y, z), (size, size * 2, size))


def door(p, walls, colour, low, high, wide=0.035):
    """The outline of a door on both sides, in the surface. walls = the colors it runs over; low, high = its corners (y, z)."""
    (y0, z0), (y1, z1) = low, high
    for box in ((y0, y0 + wide, z0, z1), (y1 - wide, y1, z0, z1), (y0, y1, z0, z0 + wide), (y0, y1, z1 - wide, z1)):
        for wall in walls:
            picture(p, wall, colour, strip(*box), outer=True)


def windows(p, far, wall, ys, zs, count, wide, glass=GLASS):
    """A row of cabin windows on both sides; one band for far off."""
    y0, y1 = ys
    if far:
        picture(p, wall, glass, [(y0, zs[0]), (y1, zs[0]), (y1, zs[1]), (y0, zs[1])], outer=True)
        return
    step = (y1 - y0 - wide) / (count - 1)
    for k in range(count):
        picture(p, wall, glass, [(y0 + k * step, zs[0]), (y0 + k * step + wide, zs[0]), (y0 + k * step + wide, zs[1]), (y0 + k * step, zs[1])], outer=True)


def line(p, ground, colour, points):
    """A band of color along both sides of a body, which may bend: points = (y, low, high), front to back."""
    for (y0, a0, b0), (y1, a1, b1) in zip(points, points[1:]):
        picture(p, ground, colour, [(y0, a0), (y1, a1), (y1, b1), (y0, b0)], outer=True)


def bars(p, colour, pairs, radius, far=False):
    """Struts: rods from a to b, on both sides. pairs = ((x, y, z), (x, y, z)) for the left."""
    for a, b in pairs:
        for s in SIDES:
            rod(p, colour, (s * a[0], *a[1:]), (s * b[0], *b[1:]), radius, n=3 if far else 5)
