"""A 1.5 m Christmas tree on a wooden cross stand: decorated, and bare under snow (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday_tree.py
Tiers of drooping branches, each with tufts of flat needles; baubles hang on threads under the branches. Front is -Y, stands on z = 0.
"""

from math import cos, pi, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import bmesh
import holiday_lib as hol
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()

WOOD, BARK, SNOW = "wood_dark", "bark", "enamel_white"
TIERS = ((0.34, 0.50, 6), (0.46, 0.46, 6), (0.58, 0.41, 5), (0.70, 0.36, 5), (0.82, 0.31, 5), (0.94, 0.25, 4), (1.06, 0.20, 4),
         (1.17, 0.15, 3), (1.27, 0.11, 2))
# (share of the way from the trunk to the tip, blades) of a branch's tufts
TUFTS = ((0.16, 5), (0.40, 5), (0.66, 5), (0.94, 5))
BAUBLES = ("cloth_red", "gold", "truck_blue", "metal_galv")
LIGHTS = ("glow_amber", "glow_red", "glow_green", "glow_cyan")
GLOWS = (("Lights_Low", (0.06, -0.05, 0.55)), ("Lights_Middle", (-0.06, 0.03, 0.80)), ("Lights_High", (0.0, -0.02, 0.92)))


def _stand(p):
    for half_x, half_y in ((0.27, 0.035), (0.035, 0.27)):
        lib.block(p, WOOD, (-half_x, -half_y, 0.0), (half_x, half_y, 0.05 if half_x > half_y else 0.049), cut=0.012)
    lib.lathe(p, WOOD, [(0.04, 0.07), (0.12, 0.058)], n=8)
    lib.lathe(p, BARK, [(0.03, 0.042), (0.7, 0.03), (1.40, 0.008)], n=6)


def _branches(rng):
    """Every branch as (root, middle, tip)."""
    out = []
    for tier, (height, reach, count) in enumerate(TIERS):
        for k in range(count):
            turn = 2 * pi * k / count + rng.uniform(-0.15, 0.15) + tier * 2.4
            way = Vector((cos(turn), sin(turn), 0))
            long = reach * rng.uniform(0.9, 1.06)
            out.append((Vector((0, 0, height + 0.11)), way * long * 0.55 + Vector((0, 0, height + 0.03)),
                        way * long + Vector((0, 0, height - 0.045 + rng.uniform(-0.012, 0.012)))))
    return out


def _on(branch, share):
    """The point a share of the way along a branch's stick, which runs straight from the trunk to the tip."""
    return branch[0].lerp(branch[2], share)


def _foliage(p, branches, rng):
    for branch in branches:
        root, middle, tip = branch
        lib.sweep(p, BARK, [root, tip], [0.012, 0.004], n=3)                      # to the tip: every tuft sits on it
        out = (tip - middle).normalized()
        size = min(0.15, 0.075 + tip.to_2d().length * 0.18)
        for share, count in TUFTS:
            hol.needles(p, _on(branch, share), out + Vector((0, 0, -0.25)), rng, (size, size * 0.42), count=count, spread=1.15, flat=0.45)
    for k in range(24):                                         # close round the trunk, so that it does not show through
        turn = k * 2.4
        way = Vector((cos(turn), sin(turn), -0.45))
        hol.needles(p, (0, 0, 0.40 + 0.036 * k), way, rng, (0.14 - 0.002 * k, 0.062), count=4, spread=0.95, flat=0.5)
    for k in range(3):                                          # the leader
        hol.needles(p, (0, 0, 1.25 + k * 0.055), (0, 0, 1), rng, (0.13 - k * 0.015, 0.045), count=5, spread=0.8)


def _bauble(p, hang, number):
    centre = hang - Vector((0, 0, 0.1))
    lib.sweep(p, "metal_dark", [hang, centre + Vector((0, 0, 0.024))], 0.003, n=3)
    hol.ball(p, BAUBLES[number % len(BAUBLES)], centre, 0.043, n=4)


def _trimmings(p, branches):
    """Baubles and lights."""
    for number, branch in enumerate(branches[1:33:2]):
        _bauble(p, _on(branch, 0.97), number)
    for number, branch in enumerate(branches[0:32:2]):
        at = _on(branch, 0.9)                                   # its foot in the stick
        with p.part("Lights", pivot=(0, 0, 0), kind="lamp", limit=0):
            lib.sweep(p, LIGHTS[number % len(LIGHTS)], [at, at + Vector((0, 0, 0.022)), at + Vector((0, 0, 0.044))],
                      [0.012, 0.018, 0.003], n=3)


def _star(p):
    points = [((0.085 if k % 2 == 0 else 0.036) * sin(pi * k / 5), 1.475 + (0.085 if k % 2 == 0 else 0.036) * cos(pi * k / 5))
              for k in range(10)]
    lib.prism(p, "glow_amber", points, -0.014, 0.014, plane="y")
    lib.lathe(p, "gold", [(1.34, 0.012), (1.45, 0.010)], n=6)


def _cap(p, at, way, radius, rng):
    """A lump of snow lying on a tuft: thick in the middle, a thin uneven rim that droops over the needles."""
    way = Vector((way.x, way.y, 0)).normalized()
    side = way.cross(Vector((0, 0, 1)))
    bm = p._bm(SNOW)
    rim, shoulder = [], []
    for k in range(6):
        turn = 2 * pi * (k + rng.uniform(-0.25, 0.25)) / 6
        flat = way * cos(turn) * 1.25 + side * sin(turn) * 0.9
        flat *= radius * rng.uniform(0.85, 1.55)
        rim.append(bm.verts.new(at + flat + Vector((0, 0, -radius * rng.uniform(0.15, 0.65)))))
        shoulder.append(bm.verts.new(at + flat * 0.55 + Vector((0, 0, radius * rng.uniform(0.2, 0.34)))))
    top = bm.verts.new(at + Vector((0, 0, radius * rng.uniform(0.38, 0.5))))
    faces = []
    foot = bm.verts.new(at + Vector((0, 0, -radius * 0.08)))
    for k in range(6):
        j = (k + 1) % 6
        for corners in ((rim[k], rim[j], shoulder[j], shoulder[k]), (shoulder[k], shoulder[j], top), (rim[j], rim[k], foot)):
            faces.append(bm.faces.new(corners))
    bmesh.ops.recalc_face_normals(bm, faces=faces)              # a closed lump, every face outward


@piece("Tree")
def tree():
    p = Prop("GD_ChristmasTree_01")
    rng = Random(3)
    branches = _branches(rng)
    _stand(p)
    _foliage(p, branches, rng)
    _trimmings(p, branches)
    _star(p)
    p.emit("light", "Star", pos=(0, 0, 1.475), colour="warm", range=0.8, intensity=0.02, flicker=False, when="on", shape="point")
    for name, at in GLOWS:                                      # small ones deep in the tree, so that no needle in front turns yellow
        p.emit("light", name, pos=at, colour="warm", range=1.2, intensity=0.02, flicker=False, when="on", shape="point", part="Lights",
               shine=hol.SHINE)
    p.trait("power", "blackout")
    return p


@piece("TreeSnowy")
def tree_snowy():
    p = Prop("GD_ChristmasTree_02")
    rng = Random(8)
    branches = _branches(rng)
    _stand(p)
    _foliage(p, branches, rng)
    for number, branch in enumerate(branches):
        if number % 4 != 3:                                     # every fourth branch is bare
            share = rng.choice((0.66, 0.78, 0.9))
            reach = branch[2].to_2d().length
            _cap(p, _on(branch, share) + Vector((0, 0, 0.004)), branch[2] - branch[1], 0.028 + reach * 0.1 * rng.uniform(0.8, 1.2), rng)
    _cap(p, Vector((0, 0, 1.4)), Vector((1, 0, 0)), 0.038, rng)
    return p


if __name__ == "__main__":
    lib.run(PIECES, hol.FOLDER)
