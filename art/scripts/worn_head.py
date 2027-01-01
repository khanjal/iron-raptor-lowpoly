"""What is worn on the ears and the face: headphones, glasses and the like (docs/assets/briefs/worn.md).

Run:  python art/scripts/worn_head.py
The ears' origin is the middle of the head between the ears; the face's is on the skin between the eyes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
import worn_lib as worn
from fresh_lib import Prop

PIECES, piece = lib.registry()
EYE_X, LENS_Y, HINGE_X = .052, -.018, .094


# ---- over the ears -------------------------------------------------------------------------------------------------------------------

def band(p, colour, pad, width=.032, thick=.012, low=.10):
    """A headband over the hair: a cushioned strip under a sprung one."""
    inside = forms.arch(low=low)
    hol.band(p, pad, [(x * 1.03, 0, z * 1.025) for x, _y, z in inside[3:-3]], width * .8, .010)
    hol.band(p, colour, [(x * 1.09, 0, z * 1.07) for x, _y, z in inside], width, thick)


def cup(p, side, colours, radius=.043):
    """An ear cup: a soft pad, a shell and a disc let into its outside. The axis runs out from the ear."""
    pad, shell, face = colours
    near = forms.EAR_X

    def turned(colour, rows):
        lib.lathe(p, colour, [(side * x, r) for x, r in rows], axis="x", n=12)

    turned(pad, ((near, radius * .80), (near + .006, radius), (near + .016, radius), (near + .021, radius * .86)))
    turned(shell, ((near + .018, radius * .92), (near + .024, radius * .98), (near + .038, radius * .90), (near + .046, radius * .66)))
    turned(face, ((near + .044, radius * .50), (near + .0485, radius * .46)))


@piece("Headphones")
def headphones():
    p = Prop("GW_Headphones_01")
    band(p, "trailer_teal", "rubber")
    for side in (1, -1):
        cup(p, side, ("rubber", "trailer_teal", "paint_white"))
        lib.sweep(p, "metal_galv", [(side * .1480, 0, .118), (side * .1490, 0, .034)], .007, n=6)
    return p


# ---- glasses -------------------------------------------------------------------------------------------------------------------------

def temples(p, colour, height=.006, thick=.0032):
    """The arms: a hinge at the frame's corner, straight back past the temple, and down behind the ear."""
    for side in (1, -1):
        lib.sweep(p, colour, [(side * (HINGE_X - .006), LENS_Y, height), (side * (HINGE_X + .010), LENS_Y + .008, height), (side * .125, .055, height),
                              (side * .131, .140, height - .004), (side * .129, .168, height - .030)], thick, n=4)


def rims(p, frame, lens, outline, thick=.0036, bridge=.012):
    """Two lenses in their frames, each an outline (x from the lens's middle towards the temple, z), and the bridge over the nose."""
    for side in (1, -1):
        loop = [(side * (EYE_X + x), LENS_Y, z) for x, z in outline]
        lib.sweep(p, frame, loop, thick, n=4, closed=True)
        worn.flat(p, lens, [(x, z) for x, _y, z in loop], LENS_Y + .001, .002)
    inner = EYE_X + min(x for x, _z in outline)
    lib.sweep(p, frame, [(-inner, LENS_Y, bridge - .003), (-inner * .4, LENS_Y - .003, bridge), (inner * .4, LENS_Y - .003, bridge), (inner, LENS_Y, bridge - .003)],
              thick, n=4)


@piece("GlassesRound")
def glasses_round():
    p = Prop("GW_GlassesRound_01")
    rims(p, "gold", "clear_glass", lib.oval(14, .036, .036), thick=.0032)
    temples(p, "gold", thick=.0028)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
