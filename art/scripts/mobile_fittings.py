"""What is fitted to a mobile home (mobile_building.py): its doors and windows, the lamps, the air conditioner, the meter and the awnings.

Parts (size in m, what each sits on):
  room leaf     0.022 thick, two raised panels, in the doorway
  metal leaf    0.045 thick, a square pane at eye height, a thin edge frame
  plain frame   0.06 round an outside doorway, without a cap, on the wall
  slider        flat frame 0.05, one upright, two panes one behind the other, in the reveal
  louver        frame 0.05, six glass slats on thin level bars, in the reveal
  coach lamp    0.14 x 0.14 x 0.28 on a back plate, 1.9 over the floor, beside each outside door
  conditioner   0.60 x 0.40, 0.35 out and 0.12 in, in the lower half of a window, a filler beside it, two brackets to the wall
  meter         0.30 x 0.45 with a pipe on two straps up to a weatherhead with three wire ends, on an end wall
  door awning   1.9 x 1.2, a sheet with a rolled edge on two braces, under the roof's edge
  patio awning  5.5 x 2.8, ribbed, scalloped, from 3.44 at the wall to 3.05, on three thin posts on pads, none before a window or the steps
"""

import big_parts as bp
import house_caps as hc
import house_parts as hp

LEAF_T = 0.022               # a room's door
FRAME = 0.05                 # a window's frame
PLAIN = 0.06                 # a plain frame round a door
AC_W, AC_H = 0.6, 0.4
AC_OUT, AC_IN = 0.35, 0.32
K_DOOR, K_SASH, K_GLASS, K_HARDWARE, K_TRIM, K_PIPE, K_VENT = "door", "sash", "glass", "hardware", "trim", "pipe", "vent"


EDGE = 0.018                 # from a metal leaf's edge to its thin frame


def _handle(leaf, loc, faces, colours):
    loc.box(leaf, (loc.width - 0.165, loc.width - 0.045), (faces[0] - 0.035, faces[1] + 0.035), (1.0, 1.035), colours[K_HARDWARE])


def room_leaf(leaf, loc, colours):
    """A thin hollow door with two raised panels on both faces."""
    a = (bp.GAP, bp.GAP + loc.width)
    b = (-bp.KNUCKLE - LEAF_T, -bp.KNUCKLE)
    loc.box(leaf, a, b, (bp.UNDER, bp.UNDER + loc.height), colours[K_DOOR])
    for face in ((b[1] - hp.SINK, b[1] + 0.004), (b[0] - 0.004, b[0] + hp.SINK)):
        for z in ((0.25, 0.85), (1.15, loc.height - 0.15)):
            loc.box(leaf, (a[0] + 0.13, a[1] - 0.13), face, z, colours[K_DOOR])
    _handle(leaf, loc, b, colours)


def metal_leaf(leaf, loc, colours):
    """A flat metal door with a small square pane at eye height and a thin edge frame."""
    a = (bp.GAP, bp.GAP + loc.width)
    b = (-bp.KNUCKLE - bp.LEAF_T, -bp.KNUCKLE)
    low, high = bp.UNDER, bp.UNDER + loc.height
    middle = sum(a) / 2
    pane = (middle - 0.14, middle + 0.14, 1.52, 1.8)
    paint = colours["front_door"]
    loc.ring(leaf, (a[0], a[1], low, high), pane, b, paint)
    mid = sum(b) / 2
    loc.box(leaf, (pane[0] - 0.008, pane[1] + 0.008), (mid - 0.004, mid + 0.004), (pane[2] - 0.008, pane[3] + 0.008), colours[K_GLASS])
    for face in ((b[1] - hp.SINK, b[1] + 0.006), (b[0] - 0.006, b[0] + hp.SINK)):
        # in from the edge: clear of the hinges on one face and of the frame's stop on the other
        loc.ring(leaf, (a[0] + EDGE, a[1] - EDGE, low + EDGE, high - EDGE), (a[0] + 0.05, a[1] - 0.05, low + 0.05, high - 0.05), face,
                 colours[K_SASH])
        glazed = (pane[0] + 0.004, pane[1] - 0.004, pane[2] + 0.004, pane[3] - 0.004)
        loc.ring(leaf, (pane[0] - 0.03, pane[1] + 0.03, pane[2] - 0.03, pane[3] + 0.03), glazed, face, colours[K_SASH])
    _handle(leaf, loc, b, colours)


bp.LEAVES["hollow"] = room_leaf
bp.LEAVES["metal"] = metal_leaf


def threshold(body, loc, half, inside, colour):
    """A metal strip over the sill of an outside door, from the room's floor to just past the wall's face, under the shut leaf."""
    loc.box(body, (-half, half), (-inside, 0.02), (-0.02, 0.002), colour)


def plain_frame(body, loc, half, height, colour):
    """A flat frame outside a door's opening, without a cap. loc: a from the opening's middle, z from the floor."""
    for side in (-1, 1):
        loc.box(body, tuple(sorted((side * half, side * (half + PLAIN)))), (-hp.SINK, 0.032), (0.0, height), colour)
    loc.box(body, (-half - PLAIN, half + PLAIN), (-hp.SINK, 0.032), (height, height + PLAIN), colour)


def slider(body, loc, size, depth, colours):
    """A sliding window: called as house_parts.sash_window."""
    width, height = size
    frame, f = colours[K_SASH], FRAME
    mid = -depth - f / 2
    loc.ring(body, (0.0, width, 0.0, height), (f, width - f, f, height - f), (-depth - f, -depth), frame)
    loc.box(body, (width / 2 - 0.022, width / 2 + 0.022), (mid - 0.022, mid + 0.022), (f - 0.005, height - f + 0.005), frame)
    for a, b in (((f - 0.015, width / 2), mid + 0.01), ((width / 2, width - f + 0.015), mid - 0.01)):
        loc.box(body, a, (b - 0.004, b + 0.004), (f - 0.015, height - f + 0.015), colours[K_GLASS])


def louver(body, loc, size, depth, colours):
    """Six glass slats on thin level bars: called as house_parts.sash_window."""
    width, height = size
    frame, f = colours[K_SASH], FRAME
    mid = -depth - f / 2
    loc.ring(body, (0.0, width, 0.0, height), (f, width - f, f, height - f), (-depth - f, -depth), frame)
    step = (height - 2 * f) / 6
    for k in range(6):
        z = f + k * step
        section = [(mid - 0.022, z + step - 0.006), (mid + 0.022, z - 0.008), (mid + 0.022, z), (mid - 0.022, z + step + 0.002)]
        hp.solid(body, [[loc.at(a, b, h) for b, h in section] for a in (f - 0.01, width - f + 0.01)], colours[K_GLASS])
        loc.box(body, (f - 0.005, width - f + 0.005), (mid + 0.017, mid + 0.029), (z - 0.014, z), frame)


def coach_lamp(body, face, at, colours):
    """A wall lamp with its middle at at = (u, z). Returns the plan point of its light."""
    u, z = at
    loc = bp.Local(face.point(u, 0.0), face.du, face.dv, z)
    iron = colours["iron"]
    loc.box(body, (-0.045, 0.045), (-hp.SINK, 0.022), (-0.1, 0.1), iron)
    loc.box(body, (-0.055, 0.055), (0.02, 0.13), (-0.08, 0.075), colours["lamp"])
    for a in (-0.058, 0.058):
        for b in (0.022, 0.128):
            loc.box(body, (a - 0.008, a + 0.008), (b - 0.008, b + 0.008), (-0.082, 0.077), iron)
    loc.box(body, (-0.07, 0.07), (0.005, 0.145), (-0.105, -0.078), iron)
    loc.box(body, (-0.075, 0.075), (0.0, 0.15), (0.072, 0.115), iron)
    loc.box(body, (-0.035, 0.035), (0.04, 0.11), (0.112, 0.17), iron)
    return loc.at(0.0, 0.075, 0.0)


def raised_sash(body, loc, size, depth, colours, bars):
    """The window an air conditioner stands in: its frame, and glass only over the unit, with `bars` upright bars. Called as slider."""
    width, height = size
    frame, f = colours[K_SASH], FRAME
    mid = -depth - f / 2
    foot = f - 0.01 + AC_H + 0.03
    loc.ring(body, (0.0, width, 0.0, height), (f, width - f, f, height - f), (-depth - f, -depth), frame)
    loc.box(body, (f - 0.015, width - f + 0.015), (mid - 0.004, mid + 0.004), (foot - 0.01, height - f + 0.015), colours[K_GLASS])
    for k in range(1, bars + 1):
        a = width * k / (bars + 1)
        loc.box(body, (a - 0.013, a + 0.013), (mid - 0.014, mid + 0.014), (foot - 0.004, height - f + 0.005), frame)


def conditioner(body, loc, width, depth, colours):
    """An air conditioner in the lower half of a window `width` wide, loc as for the window."""
    f, mid = FRAME, -depth - FRAME / 2
    a0, a1 = f - 0.006, f - 0.006 + AC_W
    low, high = f - 0.01, f - 0.01 + AC_H
    loc.box(body, (a0, a1), (-AC_IN, AC_OUT), (low, high), colours["ac"])
    loc.box(body, (a1 - 0.005, width - f + 0.005), (mid - 0.017, mid + 0.017), (f - 0.008, high + 0.005), colours[K_TRIM])
    loc.box(body, (f - 0.008, width - f + 0.008), (mid - 0.024, mid + 0.024), (high - 0.004, high + 0.036), colours[K_SASH])
    for k in range(5):
        z = low + 0.06 + k * 0.065
        for a in ((a0 - 0.006, a0 + 0.002), (a1 - 0.002, a1 + 0.006)):
            loc.box(body, a, (0.06, AC_OUT - 0.05), (z, z + 0.022), colours[K_VENT])
        loc.box(body, (a0 + 0.04, a1 - 0.04), (AC_OUT - 0.002, AC_OUT + 0.006), (z, z + 0.022), colours[K_VENT])
    section = [(-hp.SINK, -0.32), (-hp.SINK, -0.26), (0.27, low + 0.004), (0.33, low + 0.004)]
    for a in (a0 + 0.06, a1 - 0.06):
        hp.solid(body, [[loc.at(a + s, b, z) for b, z in section] for s in (-0.015, 0.015)], colours[K_PIPE])


def meter(body, face, u, z, colours):
    """The meter box with its dial, its foot at z[0], and the pipe from it on two straps up to a weatherhead under z[1]: a hood bent out from the
    wall, with the ends of three wires hanging from its mouth."""
    low, top = z
    face.box(body, (u - 0.15, u + 0.15), (-hp.SINK, 0.11), (low, low + 0.45), colours["meter"])
    face.box(body, (u - 0.08, u + 0.08), (0.108, 0.135), (low + 0.2, low + 0.36), colours[K_HARDWARE])
    face.box(body, (u - 0.025, u + 0.025), (0.03, 0.08), (low + 0.448, top - 0.2), colours[K_PIPE])
    for strap in (low + 0.75, top - 0.4):
        face.box(body, (u - 0.055, u + 0.055), (-hp.SINK, 0.086), (strap, strap + 0.03), colours[K_HARDWARE])
    hood = [(0.015, top - 0.22), (0.1, top - 0.22), (0.2, top - 0.17), (0.2, top - 0.12), (0.11, top - 0.06), (0.03, top - 0.06), (0.015, top - 0.09)]
    hp.solid(body, [[face.at(u + a, b, h) for b, h in hood] for a in (-0.055, 0.055)], colours[K_HARDWARE])
    for a in (-0.03, 0.0, 0.03):
        hc.bar(body, face.at(u + a, 0.165, top - 0.17), face.at(u + a, 0.2, top - 0.3), colours["tyre"], 0.012)


def door_awning(body, face, u, floor, colours):
    """The small awning over the metal steps."""
    section = [(-hp.SINK, floor + 2.48), (1.2, floor + 2.3), (1.2, floor + 2.33), (-hp.SINK, floor + 2.51)]
    hp.solid(body, [[face.at(u + a, b, z) for b, z in section] for a in (-0.95, 0.95)], colours["roof"])
    hc.bar(body, face.at(u - 0.96, 1.2, floor + 2.31), face.at(u + 0.96, 1.2, floor + 2.31), colours[K_TRIM], 0.06)
    for a in (u - 0.91, u + 0.91):
        hc.bar(body, face.at(a, 0.0, floor + 1.85), face.at(a, 0.95, floor + 2.345), colours[K_PIPE], 0.035)


def patio_awning(body, root, face, span, posts, colours):
    """The long awning along the front over span = (x0, x1), with its posts on pads."""
    x0, x1 = span
    reach, high, edge = 2.8, 3.44, 3.05

    def under(b):
        return high - 0.025 - (high - edge) * b / reach

    section = [(-hp.SINK, under(0.0)), (reach, under(reach)), (reach, under(reach) + 0.025), (-hp.SINK, under(0.0) + 0.025)]
    hp.solid(body, [[face.at(a, b, z) for b, z in section] for a in (x0, x1)], colours["roof"])
    count = round((x1 - x0) / 0.3)
    for i in range(count + 1):
        a = x0 + 0.02 + i * (x1 - x0 - 0.04) / count
        hc.bar(body, face.at(a, 0.02, under(0.02) + 0.03), face.at(a, reach - 0.02, under(reach - 0.02) + 0.03), colours["roof"], 0.025)
    tab = (x1 - x0) / round((x1 - x0) / 0.25)
    for i in range(round((x1 - x0) / tab)):
        a, z = x0 + i * tab, under(reach) + 0.02
        outline = [(a, z), (a + tab, z), (a + tab - 0.02, z - 0.07), (a + tab / 2, z - 0.12), (a + 0.02, z - 0.07)]
        hp.solid(body, [[face.at(u, b, h) for u, h in outline] for b in (reach - 0.008, reach + 0.008)], colours[K_TRIM])
    for a in posts:
        face.box(root, (a - 0.025, a + 0.025), (reach - 0.09, reach - 0.04), (0.03, under(reach - 0.065) + 0.004), colours[K_TRIM])
        face.box(root, (a - 0.12, a + 0.12), (reach - 0.185, reach + 0.055), (-0.01, 0.04), colours["pier"])
