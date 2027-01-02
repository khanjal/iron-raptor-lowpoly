"""Shapes that both explorer scripts use (worn_explorer.py, desk_explorer.py): an anchor and a snowshoe."""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib


def anchor(p, colour, tall, place, thick):
    """An anchor about its middle, `tall` high, from round bars. place(x, z) gives the spot on the surface it lies on."""
    half, r = tall / 2, thick / 2
    lib.sweep(p, colour, [place(0, -half), place(0, half * .62)], r, n=6)
    lib.sweep(p, colour, [place(half * .20 * sin(2 * pi * k / 8), half * .80 + half * .20 * cos(2 * pi * k / 8)) for k in range(8)], r * .8, n=5, closed=True)
    lib.sweep(p, colour, [place(-half * .46, half * .42), place(half * .46, half * .42)], r, n=6)
    arc = [(half * .76 * sin(a), -half * .18 - half * .80 * cos(a)) for a in (pi * (k / 8 - .5) * .92 for k in range(9))]
    lib.sweep(p, colour, [place(*q) for q in arc], [r * s for s in (.5, .9, 1, 1, 1, 1, 1, .9, .5)], n=6)
    for side in (1, -1):
        lib.sweep(p, colour, [place(side * half * .74, -half * .30), place(side * half * .80, half * .06)], [r * 1.9, r * .4], n=5)


def snowshoe(p, wood, web, leather, place, long):
    """A wooden snowshoe: a bent frame that ends in a tail, two bars, a web and a strap for the boot. place(across, along, out) puts it somewhere; along runs from tail to toe."""
    half, wide = long / 2, long * .185
    side = [(0, -half), (.06, -half * .78), (.45, -half * .42), (.90, 0), (1, half * .34), (.90, half * .66), (.55, half * .92), (0, half)]

    def width(along):
        for (w0, a), (w1, b) in zip(side, side[1:]):
            if a <= along <= b:
                return wide * (w0 + (w1 - w0) * (along - a) / (b - a))
        return 0.0
    loop = [(wide * w, a) for w, a in side] + [(-wide * w, a) for w, a in side[-2:0:-1]]
    lib.sweep(p, wood, [place(x, a, 0) for x, a in loop], .0070, n=4, closed=True)
    for along in (half * .58, -half * .16):
        reach = width(along)
        lib.sweep(p, wood, [place(-reach, along, 0), place(reach, along, 0)], .0060, n=4)
    for k in range(-3, 5):
        for lean in (1, -1):
            a, b = half * (.16 * k + .04 - .15 * lean), half * (.16 * k + .04 + .15 * lean)
            lib.sweep(p, web, [place(-width(a), a, .0012 * lean), place(width(b), b, .0012 * lean)], .0021, n=3)
    reach = width(half * .22) * .55
    lib.sweep(p, leather, [place(-reach, half * .22, 0), place(-reach * .5, half * .22, .018), place(reach * .5, half * .22, .018), place(reach, half * .22, 0)], [.006, .011, .011, .006], n=4)
    lib.sweep(p, leather, [place(-reach, half * .22, .002), place(reach, half * .22, .002)], .0045, n=4)
