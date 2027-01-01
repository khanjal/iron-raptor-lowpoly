"""What is worn on the neck, the chest, the back and the wrist (docs/assets/briefs/worn.md).

Run:  python art/scripts/worn_body.py
Origins: the middle of the neck at the collar (bow ties, scarves, and all that hangs from the neck); the surface of the left breast; the surface of the upper
back at the collar's height; the middle of the left wrist, whose arm runs along X.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()


# ---- neck ----------------------------------------------------------------------------------------------------------------------------

@piece("BowTie")
def bow_tie():
    p = Prop("GW_BowTie_01")
    y, z = -forms.NECK_Y - .008, -.016
    for side in (1, -1):
        rings = [[(side * x, y - d - bulge, z - h), (side * x, y - d - bulge, z + h), (side * x, y + d, z + h), (side * x, y + d, z - h)]
                 for x, h, d, bulge in ((.006, .010, .006, 0), (.022, .017, .008, .004), (.044, .027, .007, .002), (.058, .029, .004, 0))]
        lib.skin(p, "berry_red", rings)
    lib.block(p, "book_red", (-.010, y - .012, z - .013), (.010, y + .008, z + .013), cut=.004)
    return p


# ---- hanging from the neck -----------------------------------------------------------------------------------------------------------

def strands(p, colour, width=.014, thick=.0025):
    """Both strands of a lanyard, from the nape to where they meet; returns that point."""
    ways = forms.away(forms.STRAND, (0.0, -.02, -.12))
    worn.ribbon(p, colour, forms.STRAND, ways, width, thick)
    worn.ribbon(p, colour, worn.mirror(forms.STRAND), worn.mirror(ways), width, thick)
    return Vector(forms.STRAND[-1])


@piece("Lanyard")
def lanyard():
    p = Prop("GW_Lanyard_01")
    x, y, z = strands(p, "truck_blue")
    lib.block(p, "metal_galv", (x - .008, y - .006, z - .024), (x + .008, y + .001, z + .008), cut=.003)
    top, front = z - .020, y - .004
    worn.flat(p, "label_white", lib.chamfered(x, top - .050, .037, .050, .006), front + .002, .004)
    for colour, low, high, half in (("teddy", -.072, -.030, .020), ("metal_dark", -.082, -.077, .026), ("fabric_grey", -.090, -.086, .020)):
        worn.flat(p, colour, [(x - half, top + low), (x + half, top + low), (x + half, top + high), (x - half, top + high)], front - .0015, .0012)
    worn.flat(p, "berry_red", lib.chamfered(x, top - .014, .034, .008, .002), front - .0015, .0012)
    return p


# ---- chest ---------------------------------------------------------------------------------------------------------------------------

@piece("NameTag")
def name_tag():
    p = Prop("GW_NameTag_01")
    worn.flat(p, "cloth_red", lib.chamfered(0, 0, .037, .024, .006), .003, .008)
    worn.flat(p, "label_white", [(-.032, -.018), (.032, -.018), (.032, .007), (-.032, .007)], -.0045, .0015)
    lib.sweep(p, "metal_dark", [(-.026, -.0065, -.008), (-.017, -.0065, .000), (-.008, -.0065, -.010), (.002, -.0065, -.001), (.012, -.0065, -.009), (.026, -.0065, -.004)],
              .0016, n=4)
    return p


# ---- back ----------------------------------------------------------------------------------------------------------------------------

def straps(p, colour, width=.042, thick=.008):
    """Both shoulder straps of a pack."""
    ways = forms.away(forms.STRAP, forms.STRAP_MIDDLE)
    worn.ribbon(p, colour, forms.STRAP, ways, width, thick)
    worn.ribbon(p, colour, worn.mirror(forms.STRAP), worn.mirror(ways), width, thick)


@piece("Backpack")
def backpack():
    p = Prop("GW_Backpack_01")
    straps(p, "navy")
    half, low, high = .150, -.410, -.030

    def level(z, wide, near, far, cut=.030):
        return [(x, y, z) for x, y in lib.chamfered(0, (near + far) / 2, wide, (far - near) / 2, cut)]

    lib.skin(p, "food_orange", [level(low, half * .90, .006, .100), level(low + .025, half, .002, .118), level(-.160, half, .002, .118), level(-.085, half * .96, .002, .104),
                                level(-.045, half * .80, .006, .076), level(high, half * .55, .014, .050, .014)])
    lib.skin(p, "basket_orange", [level(low + .030, half * .74, .108, .142, .012), level(low + .045, half * .80, .108, .152, .014), level(-.255, half * .80, .108, .150, .014),
                                  level(-.235, half * .70, .108, .136, .010)])
    worn.flat(p, "navy", lib.chamfered(0, -.262, half * .66, .005, .002), .1535, .004)
    lib.sweep(p, "navy", [(-.034, .030, high - .006), (-.026, .030, high + .022), (.026, .030, high + .022), (.034, .030, high - .006)], .007, n=5)
    for side in (1, -1):
        lib.block(p, "navy", (min(side * half * .62, side * (half * .62 + .018)), .100, -.205), (max(side * half * .62, side * (half * .62 + .018)), .122, -.120))
    return p


# ---- wrist ---------------------------------------------------------------------------------------------------------------------------

def wristband(p, colour, width=.022, thick=.005):
    """A strap round the wrist, whose arm runs along X."""
    r = forms.WRIST
    lib.lathe(p, colour, [(-width / 2, r), (-width / 2, r + thick), (width / 2, r + thick), (width / 2, r)], axis="x", n=14, wrap=True, phase=pi / 14)


@piece("Smartwatch")
def smartwatch():
    p = Prop("GW_Smartwatch_01")
    wristband(p, "fabric_pink")
    top = forms.WRIST + .004
    lib.prism(p, "metal_dark", lib.chamfered(0, 0, .021, .024, .006), top, top + .011, bevel=.003)
    lib.prism(p, "screen", lib.chamfered(0, 0, .0165, .0195, .004), top + .009, top + .0118)
    for k, colour in enumerate(("glow_red", "glow_green", "glow_cyan")):
        lib.prism(p, colour, [(-.011, -.012 + k * .009), (.011 - k * .005, -.012 + k * .009), (.011 - k * .005, -.007 + k * .009), (-.011, -.007 + k * .009)], top + .0110, top + .0126)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
