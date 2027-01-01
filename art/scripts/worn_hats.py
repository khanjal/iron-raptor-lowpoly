"""Hats (docs/assets/briefs/worn.md). Each is built round the head's room in worn_forms.py; its origin is the middle of the head at the hat's line.

Run:  python art/scripts/worn_hats.py
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()


def peak(p, colour, under, reach, half=5, drop=.030, start=(1.05, -.006), rise=0.0):
    """A cap's peak: from the rim's front columns out over the eyes, its sides bent down."""
    rim = worn.ring(start[0], start[1])
    columns = [rim[k % 16] for k in range(-half + 1, half)]
    wide = max(abs(q.x) for q in columns)
    rows = []
    for share in (1.0, .62, .25, -.06):
        row = []
        for q in columns:
            side = q.x / wide
            out = reach * share * (1 - abs(side) ** 2.6) ** .5 if share > 0 else reach * share
            row.append(Vector((q.x * (1 - .05 * max(share, 0)), q.y - out, q.z - drop * side * side * max(share, 0) + rise * max(share, 0) * (1 - side * side))))
        rows.append(row)
    worn.plate(p, rows, colour, under, (0, 0, .005))


@piece("BaseballCap")
def baseball_cap():
    p = Prop("GW_BaseballCap_01")
    rows = [worn.ring(s, z) for s, z in ((1.045, -.016), (1.055, .030), (1.035, .072), (.90, .112), (.62, .142), (.24, .158))]
    worn.shell(p, rows, lambda i, j: "paint_white" if j in (14, 15, 0, 1) and i < 3 else "label_blue", "linen", top=(0, 0, .162))
    lib.lathe(p, "navy", [(.156, .010), (.164, .009), (.168, .004)], n=8)
    peak(p, "navy", "navy", .088)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
