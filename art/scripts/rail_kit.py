"""Trains and trams for three times: what their bodies are made of (rails_fifties.py, rails_today.py, rails_neon.py; docs/assets/briefs/trains.md).

A body is one half outline, from the sill up to the roof, pulled along Y through rows; a row can be narrower and lower, which makes a nose. Each face
of the outline has its own color, so stripes and window bands lie in the surface. Front -Y, origin on top of the rail (a tram's is on the street).
"""

import sys
from dataclasses import dataclass
from math import pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from elevated import collared
from facade_kit import AMBER, BLACK, CREAM, DARK, GLOW_RED, PANE, STEEL, WARM, WHITE, Side, bays

SIDES = (-1, 1)                                                              # right and left: a vehicle looks along -Y
GAUGE = 0.72                                                                 # half the distance between a pair of wheels
WIRE = 5.5                                                                   # the height of the wire over a tram's street


@dataclass
class Row:
    """A place along the body: how wide and how high it is there, as shares of the whole outline."""
    y: float
    wide: float = 1.0
    tall: float = 1.0


@dataclass
class Body:
    """half = (x, z) from the sill up; colours = one for each face between two points, then the roof's middle."""
    half: tuple
    colours: tuple
    rows: tuple
    under: str = DARK
    ends: tuple = (None, None)                                               # the front and the back wall: one color, or one for each face as in colours; None = the sides' colors go on across it

    @property
    def wide(self):
        return max(x for x, _ in self.half)

    def height(self, z, tall):
        low = self.half[0][1]
        return low + (z - low) * tall

    def ring(self, row):
        half = [(x * row.wide, self.height(z, row.tall)) for x, z in self.half]
        return [(x, row.y, z) for x, z in half] + [(-x, row.y, z) for x, z in half[::-1]]


def hull(p, body, patch=None):
    """The body's skin. patch(row, face) may give another color for a face between two rows: a windshield, a dark nose. Face -1 is the underside."""
    top, last = len(body.half) - 1, 2 * len(body.half) - 1

    def paint(band, k):
        k = (last - 1 - k) % (last + 1)
        face = -1 if k == last else min(k, 2 * top - k)
        return (patch and patch(band, face)) or (body.under if face < 0 else body.colours[face])
    inlay.shell(p, [body.ring(r)[::-1] for r in body.rows], paint)
    for row, colour, turn in ((body.rows[0], body.ends[0], 1), (body.rows[-1], body.ends[1], -1)):
        ring = body.ring(row)
        bands = (colour,) * top if isinstance(colour, str) else colour or body.colours
        for k in range(top):
            inlay.face(p, bands[k], [ring[last - k], ring[k], ring[k + 1], ring[last - k - 1]][::turn])


def mirrored(rows):
    """The rows of a front, and the same again for a back that looks like it."""
    return (*rows, *(Row(-r.y, r.wide, r.tall) for r in rows[::-1]))


class Flank:
    """A long side of a body, measured along Y."""

    def __init__(self, p, body, way, long):
        x = body.wide * way
        self.body, self.way, self.long = body, way, long
        self.side = Side(p, (x, -long * way), (x, long * way))

    def across(self, a, b):
        return tuple(sorted((self.long + self.way * a, self.long + self.way * b)))

    def window(self, a, b, up):
        collared(self.side, self.across(a, b), up, 0.024, 0.0)

    def windows(self, a, b, count, post, up):
        for u0, u1 in bays(a, b, count, (b - a) / count - post):
            self.window(u0, u1, up)

    def panel(self, colour, a, b, up, out=0.014):
        self.side.slab(colour, self.across(a, b), up, out)

    def box(self, colour, a, b, up, out, back=-0.1):
        self.side.box(colour, self.across(a, b), up, out, back)

    def outline(self, low, high):
        """Where the side is between two heights, as (height, how far out from the widest place)."""
        half, wide = self.body.half, self.body.wide
        inner = [(z, x - wide) for x, z in half if low < z < high]
        return [(low, _at(half, low) - wide), *inner, (high, _at(half, high) - wide)]

    def leaf(self, colour, a, b, up, out, back):
        """A plate that follows the side from up[0] to up[1]."""
        (a, b), line, face = self.across(a, b), self.outline(*up), self.side.face
        for (v0, o0), (v1, o1) in zip(line, line[1:]):
            face(colour, [(a, v0, o0 + out), (b, v0, o0 + out), (b, v1, o1 + out), (a, v1, o1 + out)])
            face(colour, [(a, v1, o1 + out), (a, v1, o1 + back), (a, v0, o0 + back), (a, v0, o0 + out)])
            face(colour, [(b, v0, o0 + out), (b, v0, o0 + back), (b, v1, o1 + back), (b, v1, o1 + out)])
        for (v, o), turn in ((line[0], -1), (line[-1], 1)):
            face(colour, [(a, v, o + out), (b, v, o + out), (b, v, o + back), (a, v, o + back)][::turn])

    def rim(self, colour, y, wide, up, thick=0.045):
        """A line of light round a door's frame, over it and down both sides."""
        half = wide / 2 + 0.05
        for a, b in ((-half - thick, -half), (half, half + thick)):
            self.leaf(colour, y + a, y + b, (up[0], up[1] + 0.05 + thick), 0.014, 0.0)
        self.leaf(colour, y - half, y + half, (up[1] + 0.05, up[1] + 0.05 + thick), 0.014, 0.0)

    def door(self, colour, y, wide, up, pane, leaves=2):
        """A door of one or two leaves in a dark frame, a pane in each."""
        self.leaf(BLACK, y - wide / 2 - 0.05, y + wide / 2 + 0.05, (up[0], up[1] + 0.05), 0.012, 0.0)
        for a, b in bays(y - wide / 2, y + wide / 2, leaves, wide / leaves - 0.03):
            self.leaf(colour, a, b, up, 0.026, 0.012)
            collared(self.side, self.across(a + 0.09, b - 0.09), pane, 0.042, 0.026)


def _at(half, z):
    """How wide the outline is at a height."""
    for (x0, z0), (x1, z1) in zip(half, half[1:]):
        if z0 <= z <= z1 and z1 > z0:
            return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return half[0][0] if z < half[0][1] else half[-1][0]


def flanks(p, body, long):
    """The right side, then the left one, as somebody sees them who looks ahead."""
    return [Flank(p, body, way, long) for way in SIDES]


def front(p, half, y):
    """The wall at the front, measured from its left end as you look at it."""
    return Side(p, (-half, y), (half, y))


def back(p, half, y):
    return Side(p, (half, y), (-half, y))


def round_lamp(p, y, x, z, radius, way=-1, colour=WARM, rim=STEEL):
    """A lamp in a bright rim on a wall at `y` that looks `way` along Y."""
    lib.lathe(p, rim, sorted([(y - way * 0.12, radius * 1.25), (y + way * 0.05, radius * 1.25)]), centre=(x, z), axis="y", n=8)
    lib.lathe(p, colour, sorted([(y, radius), (y + way * 0.07, radius)]), centre=(x, z), axis="y", n=8)


def bogie(p, y, base, radius, top, frame=True):
    """A truck of four wheels: axles, a beam under the floor and a frame outside the wheels."""
    lib.block(p, DARK, (-0.9, y - 0.28, radius), (0.9, y + 0.28, top))
    for side in SIDES:
        if frame:
            x = sorted((side * (GAUGE + 0.16), side * (GAUGE + 0.3)))
            low = radius - 0.05
            lib.block(p, DARK, (x[0], y - base / 2 - 0.3, low), (x[1], y + base / 2 + 0.3, max(low + 0.2, top - 0.25)))
        for d in (-base / 2, base / 2):
            lib.lathe(p, "metal_dark", [(side * GAUGE - 0.065, radius), (side * GAUGE + 0.065, radius)], centre=(y + d, radius), axis="x", n=10, phase=pi / 10)
    for d in (-base / 2, base / 2):
        reach = GAUGE + (0.2 if frame else 0.0)
        lib.sweep(p, DARK, [(x, y + d, radius) for x in (-reach, reach)], 0.07)


def coupler(p, y, way, z=0.75, inside=0.5, floor=0.0):
    """The hook to the next car, on a hanger where the floor is higher."""
    if floor:
        lib.block(p, DARK, (-0.2, min(y - way * 0.45, y - way * 0.2), z), (0.2, max(y - way * 0.45, y - way * 0.2), floor + 0.02))
    lib.block(p, BLACK, (-0.13, min(y - way * inside, y + way * 0.2), z - 0.14), (0.13, max(y - way * inside, y + way * 0.2), z + 0.14))


def gangway(p, y, way, half, low, high, deep=0.16):
    """The dark folds around the way through to the next car."""
    lib.block(p, BLACK, (-half, min(y - way * 0.05, y + way * deep), low), (half, max(y - way * 0.05, y + way * deep), high))


def door_steps(p, way, y, heights, rails, colour=STEEL, half=0.26):
    """Steps under a door on the side `way`, between two rails that hang from the floor. rails = (x, lowest, highest)."""
    x, low, high = rails
    for z in heights:
        a = sorted((way * (x - 0.15), way * (x + 0.19)))
        lib.block(p, colour, (a[0], y - half, z), (a[1], y + half, z + 0.05))
    for d in (-half - 0.04, half):
        a = sorted((way * x, way * (x + 0.05)))
        lib.block(p, DARK, (a[0], y + d, low), (a[1], y + d + 0.04, high))


def fan(p, y, z, radius, x=0.0):
    """A round fan under a guard, let into the roof."""
    lib.lathe(p, DARK, [(z - 0.25, radius), (z + 0.06, radius), (z + 0.06, radius * 0.45), (z + 0.1, radius * 0.4)], centre=(x, y), n=10)


__all__ = ["AMBER", "BLACK", "CREAM", "DARK", "GLOW_RED", "PANE", "SIDES", "STEEL", "WARM", "WHITE", "WIRE", "Body", "Flank", "Row", "back", "bays", "bogie", "collared", "coupler", "door_steps", "fan", "flanks",
           "front", "gangway", "hull", "lib", "mirrored", "round_lamp"]
