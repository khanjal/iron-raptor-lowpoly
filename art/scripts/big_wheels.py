"""Big observation wheels for the view from a window: a wheel that turns as a part of its own, on two plain frames, over a small boarding house.

Run:  blender --python art/scripts/big_wheels.py
The part is called Wheel_Front and turns about the axle, which runs front to back. Briefs: las-vegas-corners.md and london-corners.md
in docs/assets/briefs.
"""

import sys
from dataclasses import dataclass
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import CONCRETE, DARK, STEEL, Block, rect
from landmark_kit import cap, columns, doorway, dotted

PIECES, piece = lib.registry()
WHITE = "enamel_white"


@dataclass
class Wheel:
    """Sizes of a wheel in metres: height of the axle, radius of the rim, number of cabins and their radius and length, and how far the legs stand apart."""
    axle: float
    rim: float
    cabins: int
    cabin: float
    long: float
    spread: float
    glow: str
    steel: str = WHITE


def spot(w, k, r):
    """A point on the wheel, seen from the front, at cabin k and r from the axle."""
    a = 2 * pi * k / w.cabins
    return r * cos(a), w.axle + r * sin(a)


def turning(p, w):
    """The rim of two rings with struts between them, a lit band on both, the cables, the hub and the cabins."""
    half, n = w.long * 0.28, w.cabins
    with p.part("Wheel_Front", pivot=(0.0, 0.0, w.axle), kind="spin", axis="y", limit=360.0):
        for s in (-1, 1):
            y = s * half
            lib.lathe(p, w.steel, [(y - 0.5, w.rim - 1.0), (y - 0.5, w.rim), (y + 0.5, w.rim), (y + 0.5, w.rim - 1.0)], centre=(0.0, w.axle), axis="y", n=n, wrap=True)
            lib.lathe(p, w.glow, [(y + s * 0.45, w.rim - 0.7), (y + s * 0.45, w.rim - 0.3), (y + s * 0.7, w.rim - 0.3), (y + s * 0.7, w.rim - 0.7)][::s],
                      centre=(0.0, w.axle), axis="y", n=n, wrap=True)
            lib.lathe(p, w.steel, [(y * 1.6 - 0.35, w.cabin * 0.9), (y * 1.6 + 0.35, w.cabin * 0.9)], centre=(0.0, w.axle), axis="y", n=12)
        lib.lathe(p, w.steel, [(-half * 1.7, w.cabin * 0.55), (half * 1.7, w.cabin * 0.55)], centre=(0.0, w.axle), axis="y", n=10)
        for k in range(n):
            s = 1 if k % 2 else -1
            (x0, z0), (x1, z1) = spot(w, k, w.cabin * 0.8), spot(w, k, w.rim - 0.6)
            lib.rod(p, w.steel, (x0, s * half * 1.6, z0), (x1, s * half, z1), 0.16, n=3)
            x, z = spot(w, k, w.rim - 0.5)
            lib.rod(p, w.steel, (x, -half, z), (x, half, z), 0.4, n=4)
            cabin(p, w, spot(w, k, w.rim + w.cabin * 0.8))


def cabin(p, w, at):
    """A round cabin: a dark drum with white ends. It looks the same any way up, so it does not have to be kept level."""
    r, half = w.cabin, w.long / 2
    lib.lathe(p, "screen", [(-half * 0.8, r * 0.92), (half * 0.8, r * 0.92)], centre=at, axis="y", n=8, phase=pi / 8)
    for s in (-1, 1):
        ends = sorted((s * half, s * half * 0.72))
        radii = (r * 0.62, r) if s < 0 else (r, r * 0.62)
        lib.lathe(p, WHITE, list(zip(ends, radii)), centre=at, axis="y", n=8, phase=pi / 8)


def standing(p, w, out):
    """What does not turn: the axle, a pair of legs in front and behind with a tie between them, and the boarding house under the wheel."""
    lib.lathe(p, DARK, [(-out - 0.6, w.cabin * 0.3), (out + 0.6, w.cabin * 0.3)], centre=(0.0, w.axle), axis="y", n=8)
    for t in (-1, 1):
        lib.lathe(p, w.steel, [(t * out - 0.7, w.cabin * 0.6), (t * out + 0.7, w.cabin * 0.6)], centre=(0.0, w.axle), axis="y", n=10)
        for s in (-1, 1):
            lib.rod(p, w.steel, (s * w.spread, t * out * 2.6, 0.9), (s * 0.6, t * out, w.axle), 1.25, n=6)
            lib.block(p, CONCRETE, (s * w.spread - 3.0, t * out * 2.6 - 3.0, 0.0), (s * w.spread + 3.0, t * out * 2.6 + 3.0, 1.6))
        high = 0.45
        x = w.spread * (1 - high)
        y = out * (2.6 - 1.6 * high)
        lib.rod(p, w.steel, (-x, t * y, w.axle * high), (x, t * y, w.axle * high), 0.7, n=5)


def boarding_house(p, size, high, glass_rows):
    """A flat glazed house under the wheel with doors to the front; its roof is the platform."""
    house = Block(p, rect(*size))
    middle = size[0] / 2
    for side in house.sides:
        doors = [(middle, 4.4, 3.4)] if side is house.sides[0] else []
        dotted(side, WHITE, (0.0, high), columns(side, max(3, round(side.wide / 5)), 0.78, 0.6), glass_rows, 0.06, doors)
    doorway(house.sides[0], middle, 4.4, 3.4, STEEL, 3, 0.25, gap=0.06)
    cap(house, WHITE, high + 0.6, 0.6)
    for s in (-1, 1):                                                        # people come up to the roof, where the cabins pass
        x = s * (size[0] / 2 - 2.6)
        kit.hut(p, WHITE, (x - 1.6, -2.0, high), (x + 1.6, 2.0, high + 2.6), DARK)


@piece("DesertWheel")
def desert_wheel():
    """A very large wheel behind the casinos: 28 round cabins on a white rim with a violet line of light, on four straight legs."""
    p = lib.Prop("GB_DesertWheel_01")
    w = Wheel(axle=87.0, rim=73.2, cabins=28, cabin=3.5, long=7.0, spread=36.0, glow="glow_violet")
    turning(p, w)
    standing(p, w, 6.5)
    boarding_house(p, (44.0, 12.0), 6.2, [(0.5, 5.0)])
    return p


@piece("RiverWheel")
def river_wheel():
    """A slim white wheel on a river bank: 24 small cabins outside a thin rim with a cyan line of light, on four straight legs, over a boarding house three
    floors high."""
    p = lib.Prop("GB_RiverWheel_01")
    w = Wheel(axle=75.0, rim=55.0, cabins=24, cabin=2.55, long=6.6, spread=27.0, glow="glow_cyan")
    turning(p, w)
    standing(p, w, 6.0)
    boarding_house(p, (44.0, 11.0), 14.2, [(0.5, 4.0), (5.4, 8.6), (9.8, 13.0)])
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
