"""A 48 x 40 inch pallet and a stack of six, built from stringers and boards with nail heads in the surface.

Part of group "street_boxes": fresh_boxes.py runs it.
"""

from math import radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import furniture_shapes as shapes
from fresh_lib import Prop, block
from mathutils import Matrix, Vector

NEW = "wood_light"
OLD = "wood_grey"
BEAMS = {NEW: "teddy", OLD: "dead_wood"}
STRINGER_Y = 0.485
NAIL = "metal_dark"
BOARD = 0.016
STRINGER = 0.089
HEIGHT = 2 * BOARD + STRINGER

PIECES, piece = lib.registry()


def _nails(x, half_width):
    """Two nail heads where a top board crosses each of the three stringers."""
    marks = []
    for y in (-STRINGER_Y, 0.0, STRINGER_Y):
        for dx in (-half_width * 0.45, half_width * 0.45):
            marks.append((NAIL, inlay.rect(x + dx - 0.005, y - 0.005, x + dx + 0.005, y + 0.005)))
    return marks


def _board(p, wood, x, width, top, marks=(), outline=None):
    half = width / 2
    outline = outline or inlay.rect(x - half, -0.51, x + half, 0.51)
    inlay.slab(p, wood, outline, inlay.plane((0, 0, top), (1, 0, 0), (0, 1, 0)), BOARD, marks)


def _pallet(p, wood, broken=False, nailed=True):
    """One pallet at the origin: notched stringers, five bottom boards, seven top boards (nail heads where they can be seen)."""
    beam = BEAMS[wood]
    for y in (-STRINGER_Y, 0.0, STRINGER_Y):
        block(p, beam, (-0.604, y - 0.019, BOARD + 0.038), (0.604, y + 0.019, BOARD + STRINGER))
        for x0, x1 in ((-0.604, -0.405), (-0.175, 0.175), (0.405, 0.604)):
            block(p, beam, (x0, y - 0.019, BOARD), (x1, y + 0.019, BOARD + 0.038))
    for x, width in ((-0.54, 0.14), (-0.25, 0.089), (0.0, 0.089), (0.25, 0.089), (0.54, 0.14)):
        _board(p, wood, x, width, BOARD)
    for x, width in ((-0.54, 0.14), (-0.36, 0.089), (-0.18, 0.089), (0.0, 0.089), (0.18, 0.089), (0.36, 0.089), (0.54, 0.14)):
        marks = _nails(x, width / 2) if nailed else []
        if broken and abs(x - 0.18) < 0.01:
            snapped = [(x - width / 2, -0.51), (x + width / 2, -0.51), (x + width / 2, 0.06), (x + 0.015, 0.11), (x + 0.005, 0.07),
                       (x - 0.02, 0.19), (x - 0.03, 0.12), (x - width / 2, 0.16)]
            _board(p, wood, x, width, HEIGHT, [m for m in marks if m[1][0][1] < 0.05], snapped)
        else:
            _board(p, wood, x, width, HEIGHT, marks)


@piece("Pallet")
def pallet():
    """A 48 by 40 inch wooden pallet."""
    p = Prop("GC_Pallet_01")
    _pallet(p, NEW)
    return p


STACK = ((OLD, 0.0, 0.0, 0.0), (NEW, 0.022, -0.018, 2.0), (OLD, -0.018, 0.015, -1.5), (NEW, 0.01, 0.02, 0.8),
         (NEW, -0.022, -0.01, -2.2), (OLD, 0.012, 0.0, 1.6))


@piece("PalletStack")
def pallet_stack():
    """Six pallets, each turned and shifted a little on the one below, new and weathered, one with a snapped top board."""
    p = Prop("GC_PalletStack_01")
    for level, (wood, x, y, turn) in enumerate(STACK):
        before = shapes.snapshot(p)
        top = level == len(STACK) - 1
        _pallet(p, wood, broken=top, nailed=top)
        shapes.move_since(p, before, Matrix.Translation(Vector((x, y, level * HEIGHT))) @ Matrix.Rotation(radians(turn), 4, "Z"))
    return p
