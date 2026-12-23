"""The freestanding patio awning and the carport (docs/assets/briefs/trailer-park.md, group 2). Face -Y.

TP_Awning_01
  part         size                                 where                          attaches to
  sheet        3.6 x 2.4 striped, 2.45 to 2.75      over the poles                 four poles
  valance      scalloped, 0.18 deep                 front edge                     sheet
  poles        r 0.02 on foot plates                corners                        ground, sheet
  ropes, pegs  two                                  front corners                  poles, ground

TP_Carport_01
  posts        six, 0.06 square on pads             x +-1.75, y -2.85, 0, 2.85     ground, eave rails
  eave rails   0.08 x 0.10 along y                  top of the posts               posts
  roof         low arch of ribbed sheet 3.6 x 6.0   clear 2.45                     rails
  gable strips arched plates                        both ends                      roof, rails
"""

import sys
from math import pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402,F401
import tp_common as tp  # noqa: E402

HALF_W, DEPTH = 1.8, 2.4
HIGH, LOW = 2.75, 2.45
STRIPE = "fabric_blue"


def _height(v):
    """The awning's underside v metres behind its front edge."""
    return LOW + (HIGH - LOW) * v / DEPTH


def _awning_sheet(p):
    def sheet(u, v, d=0.0):
        return (u, v - DEPTH / 2, _height(v) + d)

    stripes = [(STRIPE, tp.rect(-HALF_W + 0.45 * k, -0.1, -HALF_W + 0.45 * k + 0.225, DEPTH + 0.1)) for k in range(8)]
    tp.plate(p, tp.CREAM, tp.rect(-HALF_W, 0.0, HALF_W, DEPTH), sheet, 0.014, 0.0, marks=stripes, back=tp.CREAM)
    edge = [(-HALF_W, LOW + 0.012), (-HALF_W, LOW - 0.11)]
    for k in range(8):
        u = -HALF_W + 0.45 * k
        edge += [(u + 0.45 * i / 4, LOW - 0.11 - 0.07 * sin(pi * i / 4)) for i in range(1, 5)]
    edge.append((HALF_W, LOW + 0.012))
    tp.plate(p, STRIPE, edge, tp.front_face(-DEPTH / 2), 0.008, -0.004)


def _guy_rope(p, s, x):
    """A rope from the top of the front pole on side s to a peg leaning away from it in the ground."""
    top = (x, -DEPTH / 2 + 0.04, LOW - 0.03)
    head = (s * (HALF_W + 0.85), -DEPTH / 2 - 0.35, 0.17)
    foot = (head[0] - s * 0.07, head[1] + 0.03, 0.012)
    tp.cylinder(p, tp.DARK, top[:2], LOW - 0.055, LOW - 0.01, 0.032, n=8)
    tp.bar(p, "tan_uniform", top, head, 0.012, n=4)
    tp.bar(p, tp.DARK, foot, (head[0] + s * 0.012, head[1] - 0.005, 0.20), 0.022, n=6)
    tp.box(p, "dirt", foot[0] - 0.05, foot[0] + 0.05, foot[1] - 0.05, foot[1] + 0.05, 0.0, 0.018)


def awning_01():
    """Patio awning: striped sheet, scalloped valance, four poles on plates, two ropes with pegs."""
    p = tp.Prop("TP_Awning_01")
    _awning_sheet(p)
    for s in (-1, 1):
        x = s * (HALF_W - 0.05)
        for y, v in ((-DEPTH / 2 + 0.04, 0.04), (DEPTH / 2 - 0.04, DEPTH - 0.04)):
            tp.box(p, tp.GALV, x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.0, 0.015)
            tp.cylinder(p, tp.GALV, (x, y), 0.01, _height(v) + 0.008, 0.02, n=8)
        _guy_rope(p, s, x)
    for y, v in ((-DEPTH / 2 + 0.04, 0.04), (DEPTH / 2 - 0.04, DEPTH - 0.04)):
        tp.bar(p, tp.GALV, (-HALF_W + 0.05, y, _height(v) - 0.012), (HALF_W - 0.05, y, _height(v) - 0.012), 0.018, n=6)
    return p


def _arch(x_half, z_eave, rise, steps=12):
    """The (x, z) points of a low arch from -x_half to x_half."""
    return [(x_half * (2 * k / steps - 1), z_eave + rise * sin(pi * k / steps)) for k in range(steps + 1)]


def _carport_roof(p, z_eave):
    top = _arch(1.80, z_eave, 0.30, steps=24)
    ribbed = [(x, z + (0.025 if k % 2 else 0.0)) for k, (x, z) in enumerate(top)]
    under = [(x, z - 0.025) for x, z in top]
    tp.prism(p, "siding_blue", ribbed + under[::-1], "y", -3.0, 3.0)
    for y in (-2.95, 2.95):
        strip = [(x, z - 0.02) for x, z in top]
        strip += [(x, z_eave - 0.03 + max(0.0, z - z_eave - 0.14)) for x, z in reversed(top)]
        tp.prism(p, tp.WHITE, strip, "y", y - 0.012, y + 0.012)


def carport_01():
    """Metal carport: six posts on pads, two eave rails, a ribbed arched roof and gable strips; clear 2.45."""
    p = tp.Prop("TP_Carport_01")
    z_eave = 2.57
    for s in (-1, 1):
        x = s * 1.72
        for y in (-2.85, 0.0, 2.85):
            tp.box(p, tp.CONCRETE, x - 0.13, x + 0.13, y - 0.13, y + 0.13, 0.0, 0.04)
            tp.box(p, tp.GALV, x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.03, 2.46)
            for way in (-1, 1):
                if abs(y + way * 0.4) < 2.86:
                    tp.bar(p, tp.GALV, (x, y, 2.10), (x, y + way * 0.40, 2.47), 0.015, n=4)
        tp.box(p, tp.WHITE, x - 0.04, x + 0.04, -3.0, 3.0, 2.45, z_eave + 0.01)
    _carport_roof(p, z_eave)
    for y in (-2.85, 0.0, 2.85):
        tp.box(p, tp.GALV, -1.72, 1.72, y - 0.025, y + 0.025, 2.47, 2.52)
        tp.box(p, tp.GALV, -0.025, 0.025, y - 0.02, y + 0.02, 2.50, z_eave + 0.28)
    return p


MODELS = {"TP_Awning_01": awning_01, "TP_Carport_01": carport_01}
