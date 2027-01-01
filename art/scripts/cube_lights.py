"""Four lines of lights that fit one cubicle panel: globe bulbs, stars, a curtain of tiny lights, and paper lanterns.

Run:  python art/scripts/cube_lights.py
Front is -Y. The origin is the middle of the line between the two hooks, which are 1.4 m apart over all, on the wall (y = 0). The bulbs are a part
of their own (kind "lamp") with a light marker in one of them. Parts tables: docs/assets/briefs/workspace-decor.md.
"""

from math import cos, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
from cube_lib import Prop
import fresh_lib as lib
import holiday_lib as hol
from mathutils import Vector

PIECES, piece = lib.registry()

BLACK, STEEL, WARM = "black", "metal_galv", "glow_warm"
HALF = cube.SPAN / 2 - 0.012             # from the middle to a hook
OUT = -0.03                              # how far the line hangs in front of the wall


def _line(p, colour, sag, thick, steps=12, out=OUT):
    """A cord tied to two hooks; returns its points."""
    points = cube.hung((-HALF, out, 0), (HALF, out, 0), sag, steps)
    lib.sweep(p, colour, points, thick, n=4)
    for s in (-1, 1):
        cube.hook(p, STEEL, s * HALF, reach=-out)
        lib.sweep(p, colour, [(s * HALF - 0.006, out, 0), (s * HALF + 0.006, out, 0)], thick * 2.2, n=6)
    return points


def _pack(p, colour, cord, out=OUT):
    """The battery box that hangs from the right end, with its switch."""
    lib.sweep(p, colour, [(HALF, out, -0.002), (HALF + 0.001, out * 0.8, -0.06), (HALF - 0.002, -0.018, -0.105)], cord, n=3)
    lib.block(p, colour, (HALF - 0.031, -0.028, -0.185), (HALF + 0.011, -0.002, -0.10), cut=0.004)
    lib.block(p, STEEL, (HALF - 0.016, -0.031, -0.13), (HALF - 0.004, -0.027, -0.12))


def _glow(p, at, reach):
    p.emit("light", "Bulbs", pos=tuple(at), colour="warm", range=reach, intensity=0.05, flicker=False, when="on", shape="point", part="Bulbs", shine=hol.SHINE)
    p.trait("power", "blackout")


@piece("GlobeLights")
def globe_lights():
    """Seven round 40 mm bulbs under black sockets on a black cord."""
    p = Prop("GD_StringLights_04")
    points = _line(p, BLACK, 0.11, 0.004)
    for k in range(7):
        at = cube.along(points, (k + 0.5) / 7)
        lib.lathe(p, BLACK, [(at.z - 0.036, 0.0115), (at.z - 0.01, 0.013), (at.z + 0.006, 0.008)], centre=(at.x, at.y), n=6)
        middle = at.z - 0.056
        with p.part("Bulbs", pivot=(0, 0, 0), kind="lamp", limit=0):
            lib.lathe(p, WARM, [(middle + z, r) for z, r in ((-0.022, 0.007), (-0.008, 0.0205), (0.008, 0.0205), (0.022, 0.0085))], centre=(at.x, at.y), n=7)
        if k == 3:
            _glow(p, (at.x, at.y, middle), 2.0)
    _pack(p, BLACK, 0.003)
    return p


@piece("StarLights")
def star_lights():
    """Nine fat five-pointed stars on a white cord."""
    p = Prop("GD_StringLights_05")
    white = "paint_white"
    points = _line(p, white, 0.10, 0.003)
    for k in range(9):
        at = cube.along(points, (k + 0.5) / 9)
        lib.sweep(p, white, [at + Vector((0, 0, 0.003)), at - Vector((0, 0, 0.024))], 0.005, n=4)
        middle = at.z - 0.052
        with p.part("Bulbs", pivot=(0, 0, 0), kind="lamp", limit=0):
            cube.fat_star(p, WARM, (at.x, at.y, middle), 0.034, 0.0165, 0.013)
        if k == 4:
            _glow(p, (at.x, at.y, middle), 1.6)
    _pack(p, white, 0.0025)
    return p


@piece("CurtainLights")
def curtain_lights():
    """Ten strands hanging from one cord, tiny bulbs down each, the strands uneven at the foot."""
    p = Prop("GD_StringLights_06")
    wire, strands = "copper", 10
    points = _line(p, wire, 0.02, 0.0025, steps=6)
    for k in range(strands):
        at = cube.along(points, (k + 0.5) / strands)
        count = 7 if k % 2 else 6
        pitch = 0.088
        low = pitch * count + 0.03
        lib.sweep(p, wire, [at, at - Vector((0, 0, low))], 0.0016, n=3)
        for j in range(count):
            here = at - Vector((0, 0, 0.06 + pitch * j + (0.03 if k % 2 else 0.045)))
            r = 0.0085
            with p.part("Bulbs", pivot=(0, 0, 0), kind="lamp", limit=0):
                ends = (here + Vector((0, 0, r * 1.5)), here - Vector((0, 0, r * 1.5)))
                belt = [here + Vector((r * cos(pi / 2 * q), r * sin(pi / 2 * q), 0)) for q in range(4)]
                for q in range(4):
                    hol.facet(p, WARM, (belt[q], belt[(q + 1) % 4], ends[0]))
                    hol.facet(p, WARM, (belt[(q + 1) % 4], belt[q], ends[1]))
            if (k, j) == (5, 3):
                _glow(p, here, 2.0)
    _pack(p, "paint_white", 0.002)
    return p


@piece("LanternLights")
def lantern_lights():
    """Five round paper lanterns between black rings, the light showing in the opening below each."""
    p = Prop("GD_StringLights_07")
    points = _line(p, "paint_white", 0.08, 0.003, steps=5, out=-0.08)
    n = 8
    for k, colour in enumerate(("cloth_red", "paint_yellow", "trailer_teal", "food_orange", "fabric_pink")):
        at = cube.along(points, (k + 0.5) / 5)
        middle = at.z - 0.09
        lib.lathe(p, colour, [(middle + z, r) for z, r in ((-0.060, 0.031), (-0.038, 0.058), (0.0, 0.071), (0.038, 0.058), (0.060, 0.031))], centre=(at.x, at.y), n=n)
        lib.lathe(p, BLACK, [(middle + 0.058, 0.034), (middle + 0.065, 0.034)], centre=(at.x, at.y), n=6)
        lib.lathe(p, BLACK, [(middle - 0.065, 0.034), (middle - 0.058, 0.034)], centre=(at.x, at.y), n=6)
        lib.sweep(p, BLACK, [at + Vector((0, 0, 0.003)), Vector((at.x, at.y, middle + 0.062))], 0.0045, n=3)
        with p.part("Bulbs", pivot=(0, 0, 0), kind="lamp", limit=0):
            lib.lathe(p, WARM, [(middle - 0.068, 0.022), (middle - 0.063, 0.027)], centre=(at.x, at.y), n=6)
        if k == 2:
            _glow(p, (at.x, at.y, middle - 0.066), 1.8)
    _pack(p, "paint_white", 0.0025, out=-0.08)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
