"""The doors that open: every building's entrance is a moving part of its own with visible hinges or guides.

A door is built shut; a damaged one that still hangs is exported a little ajar, with a corner of its leaf broken away.
"""

from collections import namedtuple

import props_lib
from shapes import CLEAR_GLASS, HINGE, METAL_DARK, METAL_GALV, hinge_barrel, hull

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


# The front doors, each drawn on the leaf in fractions of its width and height: rows of (bottom, top, cells), a cell being (left, right, fill).
# A "panel" is sunk 18 mm on both faces with a bevelled field standing in it (the slopes are what the light catches), "glass" and "wired" are see-through panes.
Design = namedtuple("Design", "rows handle")
DESIGNS = {
    "farmhouse": Design(((0.08, 0.38, ((0.13, 0.45, "panel"), (0.55, 0.87, "panel"))), (0.46, 0.70, ((0.13, 0.45, "panel"), (0.55, 0.87, "panel"))),
                         (0.77, 0.91, ((0.2, 0.8, "glass"),))), "knob"),
    "craftsman": Design(((0.09, 0.62, ((0.13, 0.46, "panel"), (0.54, 0.87, "panel"))),
                         (0.73, 0.90, ((0.13, 0.35, "glass"), (0.39, 0.61, "glass"), (0.65, 0.87, "glass")))), "knob"),
    "diner": Design(((0.10, 0.93, ((0.12, 0.88, "glass"),)),), "bar"),
    "workshop": Design(((0.22, 0.50, ((0.16, 0.84, "panel"),)), (0.62, 0.87, ((0.24, 0.76, "wired"),))), "lever"),
    "trailer": Design(((0.10, 0.40, ((0.16, 0.84, "panel"),)), (0.66, 0.86, ((0.24, 0.76, "glass"),))), "lever"),
}
SUNK = 0.018
Leaf = namedtuple("Leaf", "p at size colour u0 u1 z0 z1 t")


def block(leaf, us, zs, depth, colour=None, out=None):
    """A box on the leaf from us[0] to us[1] and zs[0] to zs[1], `depth` thick, centred on the leaf unless `out` says otherwise."""
    at = leaf.at((us[0] + us[1]) / 2, -leaf.t + LEAF / 2 if out is None else out, (zs[0] + zs[1]) / 2)
    leaf.p.box(colour or leaf.colour, at, leaf.size(us[1] - us[0], depth, zs[1] - zs[0]))


def shard(leaf, us, zs, corners, depth, colour):
    """A convex piece of a broken pane or panel, its corners in fractions of the opening."""
    pts = [(us[0] + (us[1] - us[0]) * a, zs[0] + (zs[1] - zs[0]) * b) for a, b in corners]
    mid = -leaf.t + LEAF / 2
    hull(leaf.p, colour, [leaf.at(u, out, z) for u, z in pts for out in (mid - depth / 2, mid + depth / 2)])


def fill(leaf, us, zs, kind, broken):
    """What sits in one opening of the leaf; it laps into the frame round it so no light shows between them."""
    wide, high = (us[0] - 0.004, us[1] + 0.004), (zs[0] - 0.004, zs[1] + 0.004)
    if kind in ("glass", "wired"):
        if broken:                                                         # cracked right across, a wedge of it gone
            shard(leaf, wide, high, ((0, 0), (0.5, 0), (0.3, 1), (0, 1)), 0.008, CLEAR_GLASS)
            shard(leaf, wide, high, ((0.54, 0), (1, 0), (1, 0.55), (0.42, 1), (0.33, 1)), 0.008, CLEAR_GLASS)
        else:
            block(leaf, wide, high, 0.008, CLEAR_GLASS)
        if kind == "wired":
            for f in (0.25, 0.5, 0.75):
                u, z = us[0] + (us[1] - us[0]) * f, zs[0] + (zs[1] - zs[0]) * f
                block(leaf, (u - 0.004, u + 0.004), (zs[0] - 0.002, zs[1] + 0.002), 0.017, METAL_DARK)
                block(leaf, (us[0] - 0.002, us[1] + 0.002), (z - 0.004, z + 0.004), 0.013, METAL_DARK)
        return
    thin = LEAF - 2 * SUNK
    if broken:                                                             # the panel is split from top to bottom
        shard(leaf, wide, high, ((0, 0), (0.62, 0), (0.34, 1), (0, 1)), thin, leaf.colour)
        shard(leaf, wide, high, ((0.74, 0), (1, 0), (1, 1), (0.48, 1)), thin, leaf.colour)
        return
    block(leaf, wide, high, thin)
    for way in (1, -1):
        field(leaf, us, zs, way)


def field(leaf, us, zs, way):
    """The bevelled field standing in a sunk panel, on the face `way` points to (1 outward, -1 into the room)."""
    mid = -leaf.t + LEAF / 2
    levels = ((0.022, mid + way * (LEAF / 2 - SUNK - 0.001)), (0.038, mid + way * (LEAF / 2 - 0.003)))
    hull(leaf.p, leaf.colour, [leaf.at(u, out, z) for inset, out in levels for u in (us[0] + inset, us[1] - inset) for z in (zs[0] + inset, zs[1] - inset)])


def frame(leaf, design, broken):
    """Stiles and rails round the openings, and what fills them; a broken door has its first pane and first panel damaged."""
    wide, high = leaf.u1 - leaf.u0, leaf.z1 - leaf.z0
    z, hurt = leaf.z0, set()
    for bottom, top, cells in design.rows:
        row = (leaf.z0 + high * bottom, leaf.z0 + high * top)
        block(leaf, (leaf.u0, leaf.u1), (z, row[0]), LEAF)
        u = leaf.u0
        for left, right, kind in cells:
            us = (leaf.u0 + wide * left, leaf.u0 + wide * right)
            block(leaf, (u, us[0]), row, LEAF)
            sort = "pane" if kind in ("glass", "wired") else "panel"
            fill(leaf, us, row, kind, broken and sort not in hurt)
            hurt.add(sort)
            u = us[1]
        block(leaf, (u, leaf.u1), row, LEAF)
        z = row[1]
    block(leaf, (leaf.u0, leaf.u1), (z, leaf.z1), LEAF)


def push_bar(leaf, u, face, way, z):
    """A bar across the door on two stubs; the stub at the latch end reaches inwards."""
    ends = (leaf.u0 + 0.09, leaf.u1 - 0.09)
    block(leaf, ends, (z - 0.022, z + 0.022), 0.024, METAL_DARK, face + way * 0.048)
    for e in ends:
        inwards = e > u - 0.1
        stub = (e - 0.02, e) if inwards else (e, e + 0.02)
        block(leaf, stub, (z - 0.018, z + 0.018), 0.037, METAL_DARK, face + way * 0.018)


def handle(leaf, kind, z):
    """A knob, a lever or a push bar, on both faces at height z."""
    u = leaf.u1 - 0.075
    for face, way in ((-leaf.t + LEAF, 1), (-leaf.t, -1)):
        if kind == "bar":
            push_bar(leaf, u, face, way, z)
            continue
        block(leaf, (u - 0.015, u + 0.015), (z - 0.015, z + 0.015), 0.036, METAL_GALV, face + way * 0.018)
        if kind == "knob":
            leaf.p.cyl(METAL_GALV, leaf.at(u, face + way * 0.052, z), 0.033, 0.036, n=8, axis="y")
        else:
            block(leaf, (u - 0.12, u + 0.02), (z - 0.016, z + 0.016), 0.022, METAL_GALV, face + way * 0.045)


def dressing(leaf, name):
    """The trim each kind of door carries on its faces."""
    wide, high = leaf.u1 - leaf.u0, leaf.z1 - leaf.z0
    if name == "craftsman":                                                # the little shelf under the three panes
        z = leaf.z0 + high * 0.68
        block(leaf, (leaf.u0 + wide * 0.08, leaf.u1 - wide * 0.08), (z, z + 0.035), 0.018, out=-leaf.t + LEAF + 0.008)
    if name == "workshop":                                                 # the kick plate
        for out in (-leaf.t + LEAF + 0.002, -leaf.t - 0.002):
            block(leaf, (leaf.u0 + 0.04, leaf.u1 - 0.04), (leaf.z0 + 0.04, leaf.z0 + high * 0.17), 0.004, METAL_GALV, out)


def braces(p, at, size, colour, off, w, z0, z1, t):
    """The Z brace and latch of a plank door."""
    out = -t + LEAF + 0.014
    for z in (z0 + 0.34, z1 - 0.34):
        p.box(colour, at(off + w / 2, out, z), size(w - 0.12, 0.03, 0.14))
    rod(p, colour, at(off + 0.12, out - 0.003, z0 + 0.41), at(off + w - 0.12, out - 0.003, z1 - 0.41), 0.11, 0.024)
    p.box(METAL_DARK, at(off + w * 0.88, -t + LEAF + 0.02, (z0 + z1) / 2), size(0.05, 0.045, 0.16))


def swing_door(p, at, size, opening, floor, thick, colour, trim, detail=None, design=None, broken=False):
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
        if design is None:                                                 # a plank door
            leaf_body(p, at, size, colour, off, w, z0, z1, t, broken)
            for z in (z0 + 0.34, z1 - 0.34):
                p.box(METAL_DARK, at(off + 0.17, -t + LEAF + 0.034, z), size(0.3, 0.012, 0.05))
            braces(p, at, size, detail or trim, off, w, z0, z1, t)
            return
        leaf = Leaf(p, at, size, colour, off + 0.003, off + w - 0.003, z0, z1, t)
        frame(leaf, DESIGNS[design], broken)
        handle(leaf, DESIGNS[design].handle, floor + 1.0)
        dressing(leaf, design)


def slide_door(p, role, centre, travel, leaf):
    """A part that slides along x; `leaf` builds it."""
    with p.part(role, pivot=centre, kind="slide", axis="x", limit=travel):
        leaf()
