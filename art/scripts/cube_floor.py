"""What lies and lounges on the floor of a workspace: five small rugs, a chair mat, a bean bag and a knitted pouf.

Run:  python art/scripts/cube_floor.py
Front is -Y, origin on the floor in the middle. The rugs fit the free floor of a cubicle (1.3 x 1.5 m). A rug's pattern is colour in its top
face. Parts tables: docs/assets/briefs/workspace-decor.md.
"""

from math import cos, pi, sin, sqrt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
from cube_lib import Prop
import fresh_lib as lib
from decor_shapes import flat, oval, turned
from mathutils import Vector

PIECES, piece = lib.registry()

CREAM, UP = "cream", (0, 0, 1)
THICK = 0.016


def _woven(p, colour, outline, w, d, thick=THICK):
    """A flat rug in one colour, and the picture that is woven into its top."""
    flat(p, colour, outline, 0.0, thick)
    return cube.Picture(p, w, d, thick, view=UP)


@piece("RugChecker")
def rug_checker():
    """Checks with a border, 7 by 5 so that the corners match, and a fringe at both short ends."""
    p = Prop("GH_Rug_05")
    w, d, across, deep, fringe = 1.23, 0.90, 7, 5, 0.035
    art = _woven(p, CREAM, turned(0, 0, w, d), w, d)
    side = (w - 0.12) / across
    squares = [turned((i - (across - 1) / 2) * side, (j - (deep - 1) / 2) * side, side, side)
               for i in range(across) for j in range(deep) if (i + j) % 2 == 0]
    art.draw("fabric_green", *squares)
    count = 15
    for s in (-1, 1):
        for k in range(count):
            y = (k - (count - 1) / 2) * d / count
            lib.prism(p, "linen", [(s * (w / 2 - 0.004), y - 0.014), (s * (w / 2 - 0.004), y + 0.014), (s * (w / 2 + fringe), y + 0.019),
                                   (s * (w / 2 + fringe), y - 0.019)], 0.0, 0.006)
    return p


@piece("RugSheepskin")
def rug_sheepskin():
    """A pelt: four stubby legs, a neck and a tail end, deep wool that stands in tufts."""
    p = Prop("GH_Rug_06")
    shape = [(0.0, 0.46), (0.11, 0.45), (0.17, 0.37), (0.30, 0.39), (0.33, 0.29), (0.25, 0.18), (0.235, 0.0), (0.26, -0.16), (0.345, -0.30),
             (0.29, -0.395), (0.17, -0.37), (0.09, -0.44)]
    half = shape + [(0.0, -0.48)]
    outline = half + [(-x, y) for x, y in reversed(shape[1:])]
    count = len(outline)

    def ring(number, k, z, rough):
        """The pelt's outline k times its size, every point a little off its place: wool lies every way."""
        out = []
        for i, (x, y) in enumerate(outline):
            stir = ((i * 7 + number * 5) % 9 - 4) / 4
            out.append(Vector((x * k * (1 + rough * stir), y * k * (1 - rough * stir), z + rough * 0.16 * ((i * 5 + number * 4) % 7 - 3) / 3)))
        return out

    wool = "paint_white"
    rings = [ring(0, 0.95, 0.0, 0.0), ring(1, 1.0, 0.018, 0.03), ring(2, 0.9, 0.046, 0.05), ring(3, 0.68, 0.054, 0.08), ring(4, 0.42, 0.054, 0.09)]
    p.loft_rings(wool, rings, cap=False)
    low, top = rings[0], rings[-1]
    spine = [Vector((0.01, 0.1, 0.066)), Vector((-0.012, -0.1, 0.05))]                         # the middle closes on a line, not on a point
    near = [spine[0] if v.y > 0 else spine[1] for v in top]
    for i in range(count):
        j = (i + 1) % count
        p.poly(wool, (top[i], top[j], near[i]), facing=UP)
        if near[i] is not near[j]:
            p.poly(wool, (near[i], top[j], near[j]), facing=UP)
        p.poly(wool, (low[i], low[j], Vector((0, 0, 0))), facing=(0, 0, -1))
    return p


@piece("RugSunrise")
def rug_sunrise():
    """Half a round: a sun in bands, its flat side towards the sitter."""
    p = Prop("GH_Rug_07")
    low, steps = -0.325, 16
    bands = ((0.65, "terracotta"), (0.56, CREAM), (0.52, "fabric_mustard"), (0.41, CREAM), (0.37, "fabric_pink"), (0.26, CREAM), (0.22, "paint_yellow"))

    def at(r, k, z):
        return Vector((r * cos(pi * k / steps), low + r * sin(pi * k / steps), z))

    inner = [r for r, _ in bands[1:]] + [0.0]
    for (r, colour), small in zip(bands, inner):
        for k in range(steps):
            top = [at(r, k, THICK), at(r, k + 1, THICK), at(small, k + 1, THICK), at(small, k, THICK)]
            p.poly(colour, top if small else top[:3], facing=UP)
        for s in (0, steps):                                                                # the flat side: each band's own edge
            p.poly(colour, [at(r, s, THICK), at(small, s, THICK), at(small, s, 0.0), at(r, s, 0.0)], facing=(0, -1, 0))
    edge, far = bands[0][1], bands[0][0]
    for k in range(steps):
        p.poly(edge, [at(far, k, THICK), at(far, k + 1, THICK), at(far, k + 1, 0.0), at(far, k, 0.0)], away_from=(0, low, THICK / 2))
        p.poly(edge, [at(far, k, 0.0), at(far, k + 1, 0.0), at(0.0, k, 0.0)], facing=(0, 0, -1))
    return p


@piece("RugEgg")
def rug_egg():
    """A fried egg: a runny white with a fat round yolk a little off the middle."""
    p = Prop("GH_Rug_08")
    n = 28
    outline = []
    for k in range(n):
        a = 2 * pi * k / n
        r = 0.55 + 0.03 * sin(2 * a + 0.6) + 0.035 * sin(3 * a + 1.9) + 0.05 * sin(5 * a + 0.8)
        outline.append((r * cos(a) * 1.06, r * sin(a) * 0.92))
    mid_x, mid_y = ((min(v) + max(v)) / 2 for v in zip(*outline))
    outline = [(x - mid_x, y - mid_y) for x, y in outline]
    def ring(k, z):
        return [Vector((x * k, y * k, z)) for x, y in outline]
    p.loft_rings("porcelain", [ring(0.985, 0.0), ring(1.0, 0.007), ring(0.965, 0.018), ring(0.5, 0.02)])
    centre = (0.06, 0.03)
    lib.lathe(p, "paint_yellow", [(0.012, 0.222), (0.03, 0.212), (0.044, 0.165), (0.05, 0.08)], centre=centre, n=16)
    art = cube.Picture(p, 1, 1, 0.05, view=UP)
    art.draw("lemon", oval(centre[0] - 0.02, centre[1] + 0.025, 0.035, 0.022, 8))
    return p


@piece("RugHoney")
def rug_honey():
    """Seven six-sided tufted tiles sewn edge to edge, in three colours."""
    p = Prop("GH_Rug_09")
    side = 0.245
    step = side * sqrt(3)
    places = [(0.0, 0.0)] + [(step * cos(pi * k / 3), step * sin(pi * k / 3)) for k in range(6)]
    colours = ("fabric_mustard", "tile_green", CREAM, "tile_green", CREAM, "tile_green", CREAM)
    for (x, y), colour in zip(places, colours):
        def ring(k, z, x=x, y=y):
            return [Vector((x + side * k * cos(pi / 2 + pi * j / 3), y + side * k * sin(pi / 2 + pi * j / 3), z)) for j in range(6)]
        p.loft_rings(colour, [ring(0.985, 0.0), ring(0.999, 0.006), ring(0.95, 0.018)])
    return p


@piece("ChairMat")
def chair_mat():
    """A clear mat for the chair to roll on, with the tongue that goes under the desk."""
    p = Prop("GO_ChairMat_01")
    outline = [(0.60, 0.50), (-0.60, 0.50), (-0.60, -0.22), (-0.36, -0.22), (-0.30, -0.28), (-0.30, -0.50), (0.30, -0.50), (0.30, -0.28), (0.36, -0.22), (0.60, -0.22)]
    lib.prism(p, "clear_glass", outline, 0.0, 0.006, bevel=0.0025)
    return p


@piece("BeanBag")
def bean_bag():
    """A slumped bag: fat at the floor, a dent to sit in, the back standing up behind it to a gathered top with a loop."""
    p = Prop("GH_BeanBag_01")
    n = 14
    cloth = "fabric_blue"
    rows = ((0.0, 0.29, 0.0, 0.0), (0.035, 0.355, 0.0, 0.0), (0.15, 0.392, 0.0, 0.0), (0.27, 0.372, 0.01, 0.0), (0.36, 0.305, 0.05, 0.03),
            (0.455, 0.235, 0.115, 0.06), (0.56, 0.175, 0.165, 0.07), (0.66, 0.11, 0.19, 0.05), (0.725, 0.05, 0.195, 0.02))
    rings = []
    for z, r, back, dent in rows:
        ring = []
        for k in range(n):
            a = 2 * pi * k / n
            seam = 0.975 if k % 2 else 1.0
            front = max(0.0, -sin(a))                                        # how far towards the sitter this point is
            ring.append(Vector((r * seam * cos(a) * (1 + 0.04 * front), back + r * seam * sin(a) * (1 - 0.25 * dent / 0.07 * front), z - dent * 1.1 * front)))
        rings.append(ring)
    lib.skin(p, cloth, rings)
    lib.sweep(p, "fabric_grey", [(-0.03, 0.195, 0.715), (-0.028, 0.2, 0.765), (0.0, 0.2, 0.785), (0.028, 0.2, 0.765), (0.03, 0.195, 0.715)], 0.008, n=4)
    return p


@piece("Pouf")
def pouf():
    """A round leather pouf: twelve panels with sunken seams, and a star of pale stitching sewn on its top."""
    p = Prop("GH_Pouf_01")
    n, hide, thread = 24, "leather_brown", CREAM
    rows = ((0.0, 0.215), (0.03, 0.25), (0.11, 0.272), (0.23, 0.272), (0.305, 0.252), (0.335, 0.212))
    rings = []
    for z, r in rows:
        rings.append([Vector((cos(2 * pi * j / n) * r * k, sin(2 * pi * j / n) * r * k, z)) for j, k in ((j, 0.965 if j % 2 else 1.0) for j in range(n))])
    lib.skin(p, hide, rings)
    top = cube.Picture(p, 0.5, 0.5, rows[-1][0], view=UP)
    points = [(0.18 * cos(pi * k / 8), 0.18 * sin(pi * k / 8)) for k in range(16)]              # eight points
    for inset, colour in ((1.0, thread), (0.87, "terracotta")):
        star = [(x * inset * k, y * inset * k) for i, (x, y) in enumerate(points) for k in ((1.0 if i % 2 else 0.62),)]
        top.draw(colour, star)
    top.draw(thread, oval(0, 0, 0.045, 0.045, 10))
    top.draw(hide, oval(0, 0, 0.03, 0.03, 10))
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, "Decor")
