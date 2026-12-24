"""Six painted eggs and a basket of them in straw (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday_eggs.py
A hen's egg, 57 mm long and 43 mm across, blunter at one end; every pattern is colour in the shell. An egg lies on its side and the
basket stands on z = 0.
"""

from math import cos, pi, sin, sqrt
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
from fresh_lib import Prop
from mathutils import Matrix, Vector

PIECES, piece = lib.registry()

HALF, WIDE = 0.0285, 0.0215


class Pattern:
    """Where the colour changes along an egg (-1 the small end, 1 the blunt one) and what each band is painted."""

    def __init__(self, levels, colours, wave=None, dots=None):
        self.levels, self.colours, self.wave, self.dots = levels, colours, wave, dots

    def level(self, row, column):
        return self.levels[row] + (self.wave(row, column) if self.wave else 0.0)

    def paint(self, row, column):
        colour = self.colours[row % len(self.colours)]
        if self.dots and row in self.dots[1] and (row + column) % 2 == 0:
            return colour, self.dots[0]
        return colour


def _zigzag(rows, size):
    def offset(row, column):
        if row not in rows:
            return 0.0
        return size if column % 2 else -size

    return offset


def _waves(rows, size):
    return lambda row, column: size * sin(pi / 2 * column) if row in rows else 0.0


def _diamonds(row, column):
    """Two zigzags that meet at every other corner: a string of diamonds between them."""
    if row in (3, 4):
        reach = 0.0 if column % 2 else 0.30
        return reach if row == 4 else -reach
    return 0.0


def _painted(shell, other, third):
    """The six patterns in three colours."""
    even = (-0.93, -0.72, -0.48, -0.24, 0.0, 0.24, 0.48, 0.72, 0.93)
    return (
        Pattern(even, (shell, other, shell, third, shell, third, shell, other, shell)),
        Pattern(even, (shell, shell, other, shell, third, shell, other, shell), wave=_zigzag(range(1, 8), 0.09)),
        Pattern(even, (shell,) * 8, dots=(other, (1, 2, 3, 4, 5, 6))),
        Pattern((-0.93, -0.70, -0.46, -0.36, -0.24, 0.24, 0.36, 0.46, 0.70, 0.93),
                (shell, shell, other, shell, third, shell, other, shell, shell)),
        Pattern(even, (shell, other, third, shell, other, third, shell, shell), wave=_waves(range(1, 8), 0.10)),
        Pattern((-0.93, -0.70, -0.47, -0.04, 0.04, 0.47, 0.70, 0.93), (shell, third, shell, other, shell, third, shell),
                wave=_diamonds),
    )


COLOURS = (("tile_blue", "paint_white", "navy"), ("fabric_pink", "berry_red", "paint_white"), ("lamp_shade", "label_blue", "berry_red"),
           ("tile_green", "paint_white", "grape_purple"), ("paint_white", "water_blue", "food_orange"),
           ("fabric_mustard", "grape_purple", "paint_white"))
PATTERNS = tuple(_painted(*tones)[number] for number, tones in enumerate(COLOURS))


def _radius(t):
    return WIDE * sqrt(max(0.0, 1.0 - t * t)) * (1.0 + 0.09 * t)


def egg(p, pattern, place, n=16):
    """An egg round its X axis, put where place(point) says."""
    rows = []
    for row in range(len(pattern.levels)):
        ring = []
        for k in range(n):
            t = pattern.level(row, k)
            turn = 2 * pi * k / n - pi / 2
            ring.append(place(Vector((HALF * t, _radius(t) * cos(turn), _radius(t) * sin(turn)))))
        rows.append(ring)
    hol.surface(p, rows, pattern.paint)
    first, last = pattern.colours[0], pattern.colours[(len(pattern.levels) - 2) % len(pattern.colours)]
    hol.fan(p, last, rows[-1], place(Vector((HALF, 0, 0))))
    hol.fan(p, first, rows[0], place(Vector((-HALF, 0, 0))), flip=True)


def _single(number):
    def build():
        p = Prop(f"GD_Egg_{number + 1:02d}")
        rest = max(_radius(t / 50) for t in range(-50, 51))
        egg(p, PATTERNS[number], lambda v: v + Vector((0, 0, rest)))
        return p
    return build


for _number in range(len(PATTERNS)):
    piece(f"Egg{_number + 1}")(_single(_number))


# ---- the basket ----------------------------------------------------------------------------------------------------------------------

def _weave(p):
    outside = ((0.0, 0.070), (0.022, 0.092), (0.048, 0.104), (0.078, 0.110))
    inside = ((0.078, 0.099), (0.048, 0.093), (0.024, 0.081), (0.012, 0.062))
    rows = [hol.ring(r, z, 16) for z, r in outside + inside]
    hol.surface(p, rows, lambda i, j: "wood_light" if (i + j) % 2 or i == 3 else "tan")
    hol.fan(p, "tan", rows[0], Vector((0, 0, 0.0)), flip=True)
    hol.fan(p, "tan", rows[-1], Vector((0, 0, 0.012)))
    lib.sweep(p, "wood_dark", hol.ring(0.1045, 0.079, 16), 0.008, n=5, closed=True)
    arch = [(0.104 * cos(pi * k / 8), 0, 0.078 + 0.135 * sin(pi * k / 8)) for k in range(9)]
    lib.sweep(p, "wood_dark", arch, 0.0065, n=5)


def _straw(p):
    rng = Random(6)
    rows = [hol.ring(r, z, 12) for z, r in ((0.014, 0.064), (0.040, 0.087), (0.052, 0.062))]
    hol.surface(p, rows, lambda _i, _j: "hay")
    hol.fan(p, "hay", rows[0], Vector((0, 0, 0.014)), flip=True)
    hol.fan(p, "hay", rows[-1], Vector((0, 0, 0.056)))
    for k in range(22):
        turn = 2 * pi * k / 22 + rng.uniform(-0.1, 0.1)
        inner = rng.uniform(0.035, 0.07)
        root = Vector((inner * cos(turn), inner * sin(turn), 0.047))
        aim = turn + rng.uniform(-0.9, 0.9)
        reach = rng.uniform(0.070, 0.088)                        # short of the weave, which is 0.093 across inside
        tip = Vector((reach * cos(aim), reach * sin(aim), rng.uniform(0.060, 0.090)))
        lib.sweep(p, "straw", [root, tip], [0.0035, 0.0006], n=3)


@piece("EggBasket")
def basket():
    p = Prop("GD_EggBasket_01")
    _weave(p)
    _straw(p)
    lie = ((0, 0.0, 0.0, 0.077, 25, -8), (1, 0.052, 0.012, 0.070, 100, 6), (2, -0.050, 0.016, 0.071, -60, -10),
           (4, -0.010, -0.052, 0.069, 172, 4), (5, 0.016, 0.054, 0.069, -10, 8))
    for number, x, y, z, turn, tip in lie:
        matrix = Matrix.Rotation(turn * pi / 180, 3, "Z") @ Matrix.Rotation(tip * pi / 180, 3, "Y")
        egg(p, PATTERNS[number], lambda v, m=matrix, at=Vector((x, y, z)): at + m @ v, n=10)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
