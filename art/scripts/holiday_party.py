"""Bunting, paper hearts, party hats and a paper crown (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday_party.py
Front is -Y. The bunting hangs from the same line as the string lights and joins them end to end; a garland's origin is on its hanging
line, a single heart's at the top of its loop, the heart on a stick stands on the stick's foot, and the hats are worn: their origin is
the middle of the rim. Paper and card have a thickness and are closed all round.
"""

from math import cos, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday
import holiday_lib as hol
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()

CORD, THREAD, HEART, STICK, ELASTIC, LINING = "linen", "metal_dark", "cloth_red", "wood_light", "paint_white", "paper"
FLAGS = ("cloth_red", "paint_white", "truck_blue")


# ---- bunting -------------------------------------------------------------------------------------------------------------------------

@piece("Bunting")
def bunting():
    """Nine flags on a cord that hangs as the string lights do: ends at x = -1 and 1, sagging 0.14 m."""
    p = Prop("GD_Bunting_01")
    cord = holiday._cord((-0.96, 0, 0), (0.96, 0, 0), 0.14, 20)
    lib.sweep(p, CORD, cord, 0.005, n=4)
    for number in range(9):
        left, middle, right = cord[1 + 2 * number: 4 + 2 * number]
        top = [(v.x, v.z + 0.002) for v in (left, middle, right)]
        point = (middle.x, middle.z - 0.215)
        hol.sheet(p, FLAGS[number % 3], [[point, *top[::-1]]])
    holiday._coupler(p, (-1.0, 0, 0), (-1, 0, 0), False)
    holiday._coupler(p, (1.0, 0, 0), (1, 0, 0), True)
    return p


# ---- paper hearts --------------------------------------------------------------------------------------------------------------------

def _half_heart(width, steps):
    """The right half of a heart, from the dip between the lobes round to the point; the dip is at (0, 0)."""
    s = width / 32.0
    out = []
    for k in range(steps + 1):
        t = pi * k / steps
        x = 16 * sin(t) ** 3
        z = 13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t) - 5
        out.append((0.0 if k in (0, steps) else x * s, z * s))
    return out


def heart(p, width, at=(0.0, 0.0, 0.0), steps=24, thick=0.002, fold=0.28):
    """A heart creased down its middle, its dip at `at`."""
    right = _half_heart(width, steps)
    left = [(-x, z) for x, z in right]
    hol.sheet(p, HEART, [right, left], thick=thick, lift=lambda x: -abs(x) * fold, place=lambda v: v + Vector(at))


def _loop(p, at, radius=0.012):
    x, z = at
    lib.sweep(p, THREAD, [(x + radius * sin(2 * pi * k / 8), 0, z + radius * cos(2 * pi * k / 8)) for k in range(8)], 0.0012, n=3,
              closed=True)


@piece("Heart")
def heart_single():
    p = Prop("GD_PaperHeart_01")
    _loop(p, (0, -0.012))
    lib.rod(p, THREAD, (0, 0, -0.023), (0, 0, -0.07), 0.0012, n=3)
    heart(p, 0.15, at=(0, 0, -0.064))
    return p


@piece("HeartGarland")
def heart_garland():
    p = Prop("GD_PaperHeart_02")
    cord = holiday._cord((-0.6, 0, 0), (0.6, 0, 0), 0.1, 16)
    lib.sweep(p, THREAD, cord, 0.0028, n=4)
    for end in (-0.6, 0.6):
        _loop(p, (end + (0.01 if end > 0 else -0.01), 0), 0.011)
    for number in range(7):
        here = cord[2 + 2 * number]
        heart(p, 0.12 if number % 2 == 0 else 0.095, at=(here.x, 0, here.z - 0.006), steps=14)
    return p


@piece("HeartStick")
def heart_stick():
    p = Prop("GD_PaperHeart_03")
    lib.sweep(p, STICK, [(0, 0, 0), (0, 0, 0.36)], 0.0042, n=6)          # up the back of the heart, to just under its dip
    heart(p, 0.13, at=(0, -0.004, 0.375), thick=0.0015, fold=0.0)        # one paper's thickness, the stick's front sunk 0.4 mm into it
    return p


# ---- party hats ----------------------------------------------------------------------------------------------------------------------

BASE, TALL, ROUND = 0.062, 0.17, 20


def _cone_ring(share, turn_of=None, inset=0.0):
    """The ring `share` of the way up the cone; turn_of(column) moves a corner up or down it."""
    out = []
    for k in range(ROUND):
        high = share + (turn_of(k) if turn_of else 0.0)
        radius = BASE * (1 - high * 0.94) - inset
        turn = 2 * pi * k / ROUND - pi / 2
        out.append(Vector((radius * cos(turn), radius * sin(turn), TALL * high)))
    return out


def _party_hat(name, levels, paint_of, pompom, wave=None):
    p = Prop(name)
    rows = [_cone_ring(share, (lambda k, i=i: wave(i, k)) if wave else None) for i, share in enumerate(levels)]
    hol.surface(p, rows, paint_of)
    hol.fan(p, paint_of(len(levels) - 2, 0) if not wave else pompom, rows[-1], Vector((0, 0, TALL)))
    lining = _cone_ring(0.0, inset=0.0018)
    hol.surface(p, [lining, rows[0]], lambda _i, _j: LINING)
    hol.fan(p, LINING, lining, Vector((0, 0, TALL - 0.008)), flip=True)
    hol.ball(p, pompom, (0, 0, TALL + 0.01), 0.019, n=8)
    elastic = [(-(BASE - 0.004) * cos(pi * k / 10), 0, 0.004 - 0.125 * sin(pi * k / 10)) for k in range(11)]
    lib.sweep(p, ELASTIC, elastic, 0.0012, n=3)
    return p


EVEN = tuple(k / 8 for k in range(8))


@piece("HatStripes")
def hat_stripes():
    return _party_hat("GD_PartyHat_01", EVEN, lambda i, _j: ("label_blue", "lamp_shade")[i % 2], "berry_red")


@piece("HatDots")
def hat_dots():
    def paint_of(row, column):
        if row % 2 == 0 and row < 6 and (column + row // 2) % 2 == 0:
            return "berry_red", "paint_white"
        return "berry_red"

    return _party_hat("GD_PartyHat_02", EVEN, paint_of, "paint_white")


@piece("HatZigzag")
def hat_zigzag():
    def wave(row, column):
        if row in (0, 7):
            return 0.0
        return 0.04 if column % 2 else -0.04

    return _party_hat("GD_PartyHat_03", EVEN, lambda i, _j: ("grape_purple", "tile_green", "fabric_mustard")[i % 3], "fabric_mustard",
                      wave=wave)


# ---- the crown -----------------------------------------------------------------------------------------------------------------------

@piece("Crown")
def crown():
    p = Prop("GD_PaperCrown_01")
    tops = (0.092, 0.064, 0.048, 0.064)

    def band(radius):
        turns = [2 * pi * k / 20 - pi / 2 for k in range(20)]
        low = [Vector((radius * cos(t), radius * sin(t), 0.0)) for t in turns]
        mid = [Vector((radius * cos(t), radius * sin(t), 0.034)) for t in turns]
        high = [Vector((radius * cos(t), radius * sin(t), tops[k % 4])) for k, t in enumerate(turns)]
        return [low, mid, high]

    outer, inner = band(0.092), band(0.0902)

    def paint_of(row, column):
        if row == 0 and column % 4 in (0, 3):
            pair = (column + 1) // 4 % 5                        # 0 the front pair, then round: mirrored pairs share a colour
            jewel = "label_blue" if min(pair, 5 - pair) == 1 else "berry_red"
            return "gold", jewel
        return "gold"

    hol.surface(p, outer + inner[::-1] + [outer[0]], paint_of)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
