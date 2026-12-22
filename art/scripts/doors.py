"""The doors that open: every building's entrance is a moving part of its own with visible hinges or guides.

A door is built shut; a damaged one that still hangs is exported a little ajar, with a corner of its leaf broken away.
"""

import props_lib
from shapes import HINGE, METAL_DARK, METAL_GALV, hinge_barrel, hull

rod = props_lib.rod
DOOR = "Door"
PIN = 0.012                                     # the radius of a hinge's knuckles
AJAR = 22.0                                     # how far a damaged door hangs open
LEAF = 0.05                                     # the thickness of a leaf


def threshold(p, at, size, off, w, floor, thick, colour):
    """The sill of the doorway, through the wall's thickness and level with the floor inside."""
    if floor > 0.0 and thick > 0.0:
        p.box(colour, at(off + w / 2, 0.0, floor / 2 + 0.001), size(w - 0.002, thick - 0.004, floor + 0.002))


def leaf_body(p, at, size, colour, off, w, z0, z1, t, broken):
    """The slab of the leaf, flush with the wall's inside face; a broken one has lost its outer top corner."""
    u0, u1 = off + 0.003, off + w - 0.003
    if not broken:
        p.box(colour, at((u0 + u1) / 2, -t + LEAF / 2, (z0 + z1) / 2), size(u1 - u0, LEAF, z1 - z0))
        return
    outline = ((u0, z0), (u1, z0), (u1, z1 - 0.55), (u1 - 0.18, z1 - 0.42), (u1 - 0.3, z1 - 0.12), (u1 - 0.55, z1), (u0, z1))
    hull(p, colour, [at(u, out, z) for u, z in outline for out in (-t, -t + LEAF)])


def panels(p, at, size, colour, off, w, z0, z1, t):
    """Two raised panels and a knob on each side."""
    mid, high = off + w / 2, z1 - z0
    for z, tall in ((0.27, 0.36), (0.68, 0.3)):
        p.box(colour, at(mid, -t + LEAF + 0.008, z0 + high * z), size(w * 0.62, 0.02, high * tall))
    for out in (-t + LEAF + 0.023, -t - 0.022):
        p.box(METAL_GALV, at(off + w * 0.86, out, z0 + high * 0.47), size(0.07, 0.048, 0.07))


def braces(p, at, size, colour, off, w, z0, z1, t):
    """The Z brace and latch of a plank door."""
    out = -t + LEAF + 0.014
    for z in (z0 + 0.34, z1 - 0.34):
        p.box(colour, at(off + w / 2, out, z), size(w - 0.12, 0.03, 0.14))
    rod(p, colour, at(off + 0.12, out - 0.003, z0 + 0.41), at(off + w - 0.12, out - 0.003, z1 - 0.41), 0.11, 0.024)
    p.box(METAL_DARK, at(off + w * 0.88, -t + LEAF + 0.02, (z0 + z1) / 2), size(0.05, 0.045, 0.16))


def swing_door(p, at, size, opening, floor, thick, colour, trim, detail=None, plank=False, broken=False):
    """A door hinged on the left of its opening that swings into the building on a piano hinge down the inside of the jamb.

    at/size are the wall's (see bldg_parts.face), opening its (offset, width, sill, height), floor the height of the floor inside above the
    foot of the wall and `detail` the colour of a plank door's braces."""
    off, w, _, h = opening
    t = thick / 2
    z0, z1 = floor + 0.006, h - 0.006
    threshold(p, at, size, off, w, floor, thick, trim)
    ends = (at(off + 0.0015, -t - PIN, z0 + 0.02), at(off + 0.0015, -t - PIN, z1 - 0.02))
    hinge_barrel(p, METAL_DARK, ends[0], ends[1], PIN, False)
    with p.part(DOOR, pivot=at(off + 0.0015, -t - PIN, 0.0), kind=HINGE, axis="z", limit=100.0, rest=AJAR if broken else 0.0):
        hinge_barrel(p, METAL_DARK, ends[0], ends[1], PIN, True)
        leaf_body(p, at, size, colour, off, w, z0, z1, t, broken)
        straps = (z0 + 0.34, z1 - 0.34) if plank else (z0 + 0.22, z0 + (z1 - z0) * 0.72)
        for z in straps:
            p.box(METAL_DARK, at(off + 0.17, -t + LEAF + (0.034 if plank else 0.005), z), size(0.3, 0.012, 0.05))
        if plank:
            braces(p, at, size, detail or trim, off, w, z0, z1, t)
        else:
            panels(p, at, size, colour, off, w, z0, z1, t)


def slide_door(p, role, centre, travel, leaf):
    """A part that slides along x; `leaf` builds it."""
    with p.part(role, pivot=centre, kind="slide", axis="x", limit=travel):
        leaf()
