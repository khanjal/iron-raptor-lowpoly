"""Desks that go up to work at on your feet: a straight one, a corner one for a cubicle and a white corner one for an office.

Run:  python art/scripts/standing_desks.py
Each top has the size, shape and height of a desk that is here already, so whatever stands on that one stands on this one too. The top, the thin
columns and the switch are one part ("Lift") that slides up out of the thick columns. Blender axes: the person sits at -Y, metres.
Sizes and sources: docs/assets/briefs/standing-desks.md.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from cube_lib import Prop
from furniture_shapes import BLACK, DARK, IRON, WHITE, extrude, pad, tube

PIECES, piece = lib.registry()
LAMINATE, STEEL, PALE = "laminate", "metal_dark", "metal_galv"
TRAVEL = 0.45                                                # how far the top goes up
OUTER, INNER = 0.045, 0.034                                  # half the width of the thick and the thin column
RAIL = 0.05                                                  # how wide a beam of the frame is
SLEEVE = 0.60                                                # the top of the thick column


def _foot(p, x, y, length, along):
    """A flat foot with a thick column on it. along: "x" or "y", the way the foot lies."""
    size = (length, 0.104, 0.028) if along == "x" else (0.104, length, 0.028)
    pad(p, STEEL, (x, y, 0.022), size, c=0.014, e=0.006)
    for s in (-1, 1):
        dx, dy = (s * (length / 2 - 0.045), 0) if along == "x" else (0, s * (length / 2 - 0.045))
        p.box(BLACK, (x + dx, y + dy, 0.005), (0.045, 0.045, 0.010))
    p.box(STEEL, (x, y, (0.034 + SLEEVE) / 2), (OUTER * 2, OUTER * 2, SLEEVE - 0.034))
    p.box(BLACK, (x, y, SLEEVE + 0.003), (OUTER * 2 - 0.006, OUTER * 2 - 0.006, 0.008))


def _rise(p, x, y, under):
    """The thin column, from inside the thick one up to the frame under the top, and the plate it is bolted on with."""
    p.box(PALE, (x, y, (0.10 + under) / 2), (INNER * 2, INNER * 2, under - 0.10))
    p.box(STEEL, (x, y, under - 0.006), (0.15, 0.15, 0.012))


def _rail(p, a, b, under):
    """A beam of the frame under the top, from one column to the next. One that runs front to back ends at the side of the one across."""
    across = a[1] == b[1]
    back = a[1] if across else a[1] - RAIL / 2
    size = (b[0] - a[0], RAIL, 0.034) if across else (RAIL, back - b[1], 0.034)
    p.box(STEEL, ((a[0] + b[0]) / 2, (back + b[1]) / 2, under - 0.016), size)


def _switch(p, x, y, under, drop=0.0):
    """The switch under the front edge: a small case with an up and a down button that look at the person. y: the front of the top; drop: how far
    the buttons are lower than they need to be, to clear an edge band."""
    p.box(BLACK, (x, y + 0.020, under - 0.012 - drop / 2), (0.110, 0.050, 0.026 + drop))
    for s, colour in ((-1, PALE), (1, WHITE)):
        p.box(colour, (x + s * 0.026, y - 0.006, under - 0.012 - drop), (0.030, 0.006, 0.012))


def _base(p, legs):
    for x, y, length, along in legs:
        _foot(p, x, y, length, along)


def _frame(p, legs, rails, under):
    for x, y, *_ in legs:
        _rise(p, x, y, under)
    for a, b in rails:
        _rail(p, legs[a][:2], legs[b][:2], under)


def _lift(p):
    return p.part("Lift", pivot=(0, 0, 0), kind="slide", axis="z", limit=TRAVEL)


@piece("DeskLift")
def desk_lift():
    """A straight desk on two columns with feet like a T. The top is the wooden desk's (GO_Desk_Wood_01)."""
    p = Prop("GO_Desk_Lift_01")
    legs = ((-0.60, 0.02, 0.66, "y"), (0.60, 0.02, 0.66, "y"))
    _base(p, legs)
    with _lift(p):
        pad(p, LAMINATE, (0, 0, 0.721), (1.60, 0.75, 0.04), c=0.03, e=0.008)
        _frame(p, legs, ((0, 1),), 0.702)
        _switch(p, 0.52, -0.375, 0.702)
    return p


@piece("DeskLiftCorner")
def desk_lift_corner():
    """A corner desk on three columns. The top is the cubicle's (GO_Cubicle_Worksurface_01), its dark edge band too."""
    p = Prop("GO_Desk_Lift_Corner_01")
    top = [(-0.75, -0.85), (-0.10, -0.85), (-0.10, -0.07), (0.04, 0.07), (0.75, 0.07), (0.75, 0.70), (-0.75, 0.70)]
    legs = ((-0.44, 0.40, 0.54, "y"), (0.665, 0.40, 0.54, "y"), (-0.44, -0.72, 0.54, "x"))
    _base(p, legs)
    with _lift(p):
        extrude(p, LAMINATE, top, "z", 0.722, 0.751, bevel=0.006)
        for a, b in zip(top[:5], top[1:5]):
            tube(p, DARK, [(a[0], a[1], 0.714), (b[0], b[1], 0.714)], 0.012, n=4)
        _frame(p, legs, ((0, 1), (0, 2)), 0.724)
        _switch(p, 0.56, 0.07, 0.722, drop=0.018)
    return p


@piece("DeskLiftOffice")
def desk_lift_office():
    """A white corner desk on three dark gray columns. The top is the office corner desk's (GO_Desk_L_01), with a board behind the knees."""
    p = Prop("GO_Desk_Lift_L_01")
    top = [(-0.80, -0.95), (-0.20, -0.95), (-0.20, -0.36), (-0.09, -0.25), (0.80, -0.25), (0.80, 0.35), (-0.80, 0.35)]
    legs = ((-0.50, 0.05, 0.54, "y"), (0.70, 0.05, 0.54, "y"), (-0.50, -0.82, 0.54, "x"))
    _base(p, legs)
    with _lift(p):
        extrude(p, WHITE, top, "z", 0.700, 0.738, bevel=0.008)
        _frame(p, legs, ((0, 1), (0, 2)), 0.702)
        pad(p, WHITE, (0.10, 0.315, 0.545), (1.30, 0.018, 0.28), c=0.004, e=0)
        for x in (-0.40, 0.60):
            p.box(IRON, (x, 0.298, 0.64), (0.03, 0.020, 0.124))
        _switch(p, 0.58, -0.25, 0.702)
    return p


if __name__ == "__main__":
    lib.run(PIECES, hol.FOLDER)
