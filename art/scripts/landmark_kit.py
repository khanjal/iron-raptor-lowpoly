"""Walls for tall buildings that follow real ones, at about 2 triangles a window (ny_squares.py, ny_park_midtown.py); built on facade_kit.

Two kinds: `striped`, a wall of piers with a sunk strip between them that holds panes one above the other, and `dotted`, a flat wall with its panes
a hand's breadth in front. A pane may stand for two or three floors on a tower seen from far away. `gap` is how far a pane stands off what is
behind it, or the two flicker in the distance: NEAR as a rule, FAR on the walls of towers that are seen across a city.
"""

from math import acos, cos, pi, sin

import facade_kit as kit
import fresh_inlay as inlay
import fresh_lib as lib
from facade_kit import BLACK, DARK, WARM, Block, bays, rect
from mathutils import Vector

NEAR, FAR = 0.15, 0.2


def even(low, high, n, share=0.6):
    """n rows of panes from low to high, each in the middle of its share of the height."""
    return bays(low, high, n, (high - low) / n * share)


def striped(side, colours, up, n, rows, share=0.5, depth=0.5, gap=NEAR, edge=0.8, ends=(0.5, 0.8)):
    """Piers in the wall's colour and n sunk strips in the spandrels' colour, with panes in them. `ends` is how much of the wall is left whole
    at the foot and at the head; `edge` the width of the corners."""
    wall, spandrel = colours
    low, high = up
    cols = bays(edge, side.wide - edge, n, (side.wide - 2 * edge) / n * share)
    side.grid(wall, up, cols, [(low + ends[0], high - ends[1])], depth, fill=lambda i, j: (spandrel,))
    for across in cols:
        for row in rows:
            side.pane(across, row, gap - depth)


def dotted(side, wall, up, cols, rows, gap=NEAR, doors=()):
    """A flat wall with a pane at every meeting of cols and rows, except where one of `doors` = (middle, width, height) covers it."""
    side.wall(wall, *up)
    for across in cols:
        for row in rows:
            if not any(across[0] < u + wide / 2 and across[1] > u - wide / 2 and row[0] < high for u, wide, high in doors):
                side.pane(across, row, gap)


def columns(side, n, share=0.5, edge=0.8):
    """n columns of panes across a wall."""
    return bays(edge, side.wide - edge, n, (side.wide - 2 * edge) / n * share)


def tier(p, plan, up, counts, paint, rows, **how):
    """One step of a stepped building: striped walls with `counts` strips a side (0 is a plain wall), and a flat roof with a low coping."""
    block = Block(p, plan)
    for side, n in zip(block.sides, counts):
        if n:
            striped(side, paint, up, n, rows, **how)
        else:
            side.wall(paint[0], *up)
    return block


def cap(block, colour, z, tall=0.9, roof=kit.ROOF, out=0.25):
    """The coping of a flat roof at z: a band that stands out, and the roof sunk at most 0.72 behind it, so that what stands on it at z - 0.9
    or z - 0.8 goes into it."""
    floor = z - min(tall, 0.9) * 0.8
    block.ring(colour, [(0.0, z - tall), (out, z - tall), (out, z), (-0.5, z), (-0.5, floor)])
    block.lid(roof, floor, -0.5)


def disc(side, colour, u, v, r, out, n=16):
    side.face(colour, [(u + r * cos(2 * pi * (k + 0.5) / n), v + r * sin(2 * pi * (k + 0.5) / n), out) for k in range(n)])


def dial(side, u, v, r, gap=NEAR, face=WARM, rim=DARK, marks=12, out=0.0):
    """A clock on a wall: rim, dial, marks and hands at ten past ten, each `gap` in front of the last, from `out` off the wall."""
    disc(side, rim, u, v, r * 1.14, out + gap)
    disc(side, face, u, v, r, out + gap * 2)

    def stroke(angle, near, far, half, level):
        du, dv = sin(angle), cos(angle)
        side.face(BLACK, [(u + du * q + dv * w, v + dv * q - du * w, out + gap * level) for q, w in ((near, -half), (near, half), (far, half), (far, -half))])
    for k in range(marks):
        stroke(2 * pi * k / marks, r * 0.76, r * 0.94, r * 0.045, 3)
    stroke(2 * pi * 10.17 / 12, -r * 0.1, r * 0.5, r * 0.06, 3.5)
    stroke(2 * pi * 10 / 60, -r * 0.1, r * 0.8, r * 0.045, 4)


def doorway(side, u, wide, high, colour=DARK, leaves=2, out=0.25, foot=0.0, gap=NEAR):
    """A street entrance that stands a little in front of the wall, from `foot` up to `high`, with a pane in each leaf and one over them."""
    a, b = u - wide / 2, u + wide / 2
    side.slab(colour, (a, b), (foot, high), out, 0.0, "lrt")
    for across in bays(a + 0.15, b - 0.15, leaves, (wide - 0.3) / leaves - 0.15):
        side.pane(across, (foot + 0.15, foot + 2.4), out + gap)
    if high - foot > 3.6:
        side.pane((a + 0.25, b - 0.25), (foot + 2.7, high - 0.3), out + gap)


def shop_floor(side, colour, high, shops, doors=(), sill=0.45, head=None, depth=0.3, bars=None):
    """A ground floor of shop windows in `shops`, with a street door in the wall between them at each of `doors`."""
    head = head or high - 0.9
    side.grid(colour, (0.0, high), shops, [(sill, head)], depth, bars=bars)
    for u in doors:
        doorway(side, u, 1.5, min(head, 2.9), DARK, 2, 0.12, gap=kit.GAP)


def back_door(side, u, wide=1.1):
    """A plain steel door to the yard, in two leaves where it is wide."""
    doorway(side, u, wide, 2.45, DARK, 2 if wide > 1.6 else 1, 0.12, gap=kit.GAP)


def arched(side, colour, u, half, up, out, n=6, pane=True):
    """An arched opening painted on a wall in a dark colour, with an upright pane in its straight part."""
    low, spring = up
    points = [(u - half, low), (u + half, low)] + [(u + half * cos(pi * k / n), spring + half * sin(pi * k / n)) for k in range(n + 1)]
    side.face(colour, [(a, b, out) for a, b in points])
    if pane:
        side.pane((u - half * 0.8, u + half * 0.8), (low + 0.5, spring), out + NEAR)


def spire(p, colour, centre, profile, n=4):
    """A pointed or stepped top of n sides; for n = 4 its flats face front and sides, and the radii are to the flats."""
    reach = 1 / cos(pi / n)
    lib.lathe(p, colour, [(z, r * reach) for z, r in profile], centre=centre, n=n, phase=pi / n)


def colonnade(p, colour, centre, z, r, tall, n=8, core=DARK, thick=0.35):
    """A round temple: a dark core, n square columns round it, a plinth and an entablature."""
    x, y = centre
    lib.lathe(p, colour, [(z, r * 1.2), (z + tall * 0.12, r * 1.2)], centre=centre, n=n, phase=pi / n)
    lib.lathe(p, core, [(z + tall * 0.1, r * 0.62), (z + tall * 0.9, r * 0.62)], centre=centre, n=n, phase=pi / n)
    lib.lathe(p, colour, [(z + tall * 0.86, r * 1.15), (z + tall, r * 1.2)], centre=centre, n=n, phase=pi / n)
    for k in range(n):
        a = 2 * pi * k / n
        cx, cy = x + r * cos(a), y + r * sin(a)
        post = Block(p, rect(thick * 2, thick * 2, cx, cy))
        post.ring(colour, [(0.0, z + tall * 0.1), (0.0, z + tall * 0.88)])


def circle(r, n, cx=0.0, cy=0.0, turn=0.0):
    """A footprint of n corners on a circle; for turn 0 a flat looks to the front."""
    return [(cx + r * cos(2 * pi * (k + 0.5) / n - pi / 2 + turn), cy + r * sin(2 * pi * (k + 0.5) / n - pi / 2 + turn)) for k in range(n)]


def tapered(p, wall, plans, up, rows, n, share=0.7, gap=FAR, panes=True):
    """A stage whose walls lean: from the footprint plans[0] at up[0] to plans[1] at up[1], both with the same number of corners, and n upright panes
    a side in each of `rows`, all in the plane of the wall."""
    (foot, head), (low, high) = plans, up
    count = len(foot)
    for k in range(count):
        a, b = (Vector((*foot[j % count], low)) for j in (k, k + 1))
        d, c = (Vector((*head[j % count], high)) for j in (k, k + 1))
        inlay.face(p, wall, [a, b, c, d])
        if not panes:
            continue
        along, out = (b - a).normalized(), (b - a).cross(d - a).normalized() * gap
        for v0, v1 in rows:
            ends = [((a + b) / 2 + ((d + c) / 2 - (a + b) / 2) * ((v - low) / (high - low)), (b - a).length + ((c - d).length - (b - a).length) * ((v - low) / (high - low)))
                    for v in (v0, v1)]
            wide = min(size for _, size in ends)
            for u0, u1 in bays(-wide / 2, wide / 2, n, wide / n * share):
                (m0, _), (m1, _) = ends
                inlay.face(p, kit.PANE, [m0 + along * u0 + out, m0 + along * u1 + out, m1 + along * u1 + out, m1 + along * u0 + out])


def ribs(p, colour, plans, up, wide=0.45, out=0.4):
    """A slim upright rib over every corner of a stage of `tapered`, so that no pane is seen from behind past the corner."""
    (foot, head), (low, high) = plans, up
    count = len(foot)
    for k in range(count):
        ends = []
        for plan, z in ((foot, low), (head, high)):
            before, at, after = (Vector((*plan[j % count], z)) for j in (k - 1, k, k + 1))
            if (at - before).cross(after - at).z <= 0.0:                     # an inner corner hides nothing
                break
            a, b = (before - at).normalized(), (after - at).normalized()
            ends.append((at + a * wide, at - (a + b).normalized() * out, at + b * wide))
        if len(ends) < 2:
            continue
        (a0, m0, b0), (a1, m1, b1) = ends
        inlay.face(p, colour, [a0, m0, m1, a1])
        inlay.face(p, colour, [m0, b0, b1, m1])


def turret(p, wall, cap_colour, at, up, r, tall, n=8):
    """A round turret with a pointed cap."""
    low, high = up
    lib.lathe(p, wall, [(low, r), (high, r)], centre=at, n=n, phase=pi / n)
    lib.lathe(p, cap_colour, [(high - 0.05, r * 1.18), (high + 0.35, r * 1.18), (high + tall, 0.0)], centre=at, n=n, phase=pi / n)


def drum(p, colour, at, r, up, n, pane, share=0.5, gap=NEAR, post=0.3):
    """The round wall under a dome: n flat sides with a pane of the height range `pane` in each, and a post on every corner."""
    block = Block(p, circle(r, n, *at))
    for side in block.sides:
        side.wall(colour, *up)
        side.pane((side.wide * (1 - share) / 2, side.wide * (1 + share) / 2), pane, gap)
    if post:
        ribs(p, colour, (block.points, block.points), up, post * 1.2, post)
    return block


def dome(p, colour, at, z, r, tall, n, full=0.6, steps=6, tip=0.12):
    """A dome of n flat sides over radius r; `full` below 1 makes it bulge like an egg, and it ends in a flat of `tip` times r for a lantern."""
    last = acos(tip ** (1 / full))
    rings = [(z + tall * sin(last * k / steps) / sin(last), r * cos(last * k / steps) ** full) for k in range(steps + 1)]
    lib.lathe(p, colour, rings, centre=at, n=n, phase=pi / n)
    return rings


def dome_ribs(p, colour, at, rings, n, wide=0.5, out=0.3):
    """n bands that run up over a dome made by `dome`, on its corners."""
    x, y = at
    for k in range(n):
        a = 2 * pi * (k + 0.5) / n
        ux, uy = cos(a), sin(a)
        strips = []
        for z, r in rings:
            strips.append([(x + ux * (r + e) - uy * s * wide, y + uy * (r + e) + ux * s * wide, z) for s, e in ((-1, -0.2), (-1, out), (1, out), (1, -0.2))])
        lib.skin(p, colour, strips)


def mansard(block, colour, z, rise, run, top=None):
    """A steep roof over a Block with a flat top."""
    block.ring(colour, [(0.0, z), (-run, z + rise)])
    block.lid(top or colour, z + rise, -run)


def arc_lid(block, colour, z, n, out=0.0):
    """The flat roof of a Block whose first n sides are an arc: cut across into n strips, because one face with a hollow edge does not fill well.
    The back is either one straight line or an arc of n strips too; any other back would be cut straight across."""
    loop = [Vector(q) for q in block.loop(out, z)]
    front, rest = loop[:n + 1], loop[n + 1:][::-1]
    if len(rest) != n + 1:                                                   # a straight back: points spread along it
        a, b = rest[0], rest[-1]
        rest = [a + (b - a) * k / n for k in range(n + 1)]
    for k in range(n):
        inlay.face(block.p, colour, [front[k], front[k + 1], rest[k + 1], rest[k]])


def arch_wall(p, colour, half, up, arch, depth, plane="y"):
    """A solid slab from -half to half with a half-round arch cut out of its foot: `arch` = (half width), its spring at up[0]. Pulled through `depth`
    along the axis `plane`."""
    low, high = up
    cut = [(arch * cos(pi * k / 10), low + arch * sin(pi * k / 10)) for k in range(11)]
    lib.prism(p, colour, [(half, low), (half, high), (-half, high), (-half, low), *cut[::-1]], *depth, plane=plane)
