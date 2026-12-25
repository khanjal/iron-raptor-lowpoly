"""What the US ambulances and fire engines share (rescue_vehicles.py): lettering, walls with openings, compartments, cabs, noses, lamps.

-Y is forward, +X the driver's side (role names keep L for +X). Sizes are in docs/assets/briefs/fire-ems.md.
"""

import math

from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon

from functools import partial

import engines
import fresh_vehicles as fv
import vehicle_lamps as lamp

# What differs by country, in one place: another country's set is another row here.
COUNTRIES = {
    "us": {
        "words": {"ambulance": "AMBULANCE", "fire": "FIRE"},
        "lamps": {"main": ("cloth_red", "red"), "front_centre": ("label_white", "cool"), "rear_centre": ("orange_cat", "amber")},
        "ambulance_paint": {"red": ("paint_white", "label_red", "label_red")},        # body, stripes, word; other liveries are paints
        "fire_paint": {"red": ("label_red", "paint_white", "gold")},         # body, stripe, lettering
    },
}
US = COUNTRIES["us"]

LIP = fv.BLK
HEAD_LENS = "label_white"
BRASS = "golden"                      # fittings, apart from the lettering's "gold"
SHINE = 0.8                           # a lit warning lamp stays its own color: brighter, a red lens turns white
GLOW = 0.01                           # its light, weak for the same reason
OFF_FACE = 0.15                       # m: how far the light stands off its lens
ARCH_GAP = 0.075                      # between a tyre and its arch
WALL = 0.05
SKIN = 0.04                           # a flush door's thickness
FILM = 0.004                          # a stripe's depth in a wall: the face inside stays plain


# ----- lettering -------------------------------------------------------------------------------------------------------------------
# block letters as outlines and their counters, 1 high: cut into the panel they stand on, so they are its surface
T = 0.17
GLYPHS = {
    "A": (0.8, [(0, 0), (.18, 0), (.235, .24), (.565, .24), (.62, 0), (.8, 0), (.52, 1), (.28, 1)],
          [[(.28, .41), (.52, .41), (.43, .76), (.37, .76)]]),
    "M": (0.9, [(0, 0), (T, 0), (T, .64), (.45, .28), (.9 - T, .64), (.9 - T, 0), (.9, 0), (.9, 1), (.73, 1), (.45, .58), (T, 1), (0, 1)], []),
    "B": (0.7, [(0, 0), (.55, 0), (.7, .15), (.7, .39), (.6, .5), (.7, .61), (.7, .85), (.55, 1), (0, 1)],
          [[(T, T), (.53, T), (.53, .41), (T, .41)], [(T, .59), (.53, .59), (.53, .83), (T, .83)]]),
    "U": (0.7, [(0, 1), (0, .2), (.2, 0), (.5, 0), (.7, .2), (.7, 1), (.53, 1), (.53, .26), (.43, T), (.27, T), (T, .26), (T, 1)], []),
    "L": (0.6, [(0, 0), (.6, 0), (.6, T), (T, T), (T, 1), (0, 1)], []),
    "N": (0.7, [(0, 0), (T, 0), (T, .68), (.52, 0), (.7, 0), (.7, 1), (.53, 1), (.53, .32), (.18, 1), (0, 1)], []),
    "C": (0.7, [(.2, 0), (.5, 0), (.7, .2), (.7, .32), (.53, .32), (.53, .25), (.45, T), (.25, T), (T, .25), (T, .75), (.25, .83),
                (.45, .83), (.53, .75), (.53, .68), (.7, .68), (.7, .8), (.5, 1), (.2, 1), (0, .8), (0, .2)], []),
    "E": (0.6, [(0, 0), (.6, 0), (.6, T), (T, T), (T, .42), (.5, .42), (.5, .58), (T, .58), (T, .83), (.6, .83), (.6, 1), (0, 1)], []),
    "F": (0.6, [(0, 0), (T, 0), (T, .42), (.5, .42), (.5, .58), (T, .58), (T, .83), (.6, .83), (.6, 1), (0, 1)], []),
    "I": (T, [(0, 0), (T, 0), (T, 1), (0, 1)], []),
    "R": (0.72, [(0, 0), (T, 0), (T, .42), (.33, .42), (.52, 0), (.72, 0), (.51, .44), (.68, .58), (.68, .85), (.53, 1), (0, 1)],
          [[(T, .59), (.51, .59), (.51, .83), (T, .83)]]),
}
SPACE = 0.14


def word_width(text, h):
    return (sum(GLYPHS[c][0] for c in text) + SPACE * (len(text) - 1)) * h


def panel(p, colour, face, at, a0, a1, z0, z1, deep=WALL, **writing):
    """A flat slab whose outer face may carry a word as its own colour. face "+x", "-x", "-y" or "+y"; `at` the face's coordinate,
    a0..a1 along it, `deep` back from it. writing: text, ink, h (letter height), foot, middle, mirrored."""
    axis, out = face[1], 1 if face[0] == "+" else -1
    way = {"+x": 1, "-x": -1, "-y": 1, "+y": -1}[face]             # the direction the word reads along the face

    def pt(a, z, back=0.0):
        d = at - out * back
        return (d, a, z) if axis == "x" else (a, d, z)

    normal = (out, 0, 0) if axis == "x" else (0, out, 0)
    rect = [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]
    centre = pt((a0 + a1) / 2, (z0 + z1) / 2, deep / 2)
    p.poly(colour, [pt(a, z, deep) for a, z in rect], facing=tuple(-c for c in normal))
    for i in range(4):
        (a, za), (b, zb) = rect[i], rect[(i + 1) % 4]
        p.poly(colour, [pt(a, za), pt(b, zb), pt(b, zb, deep), pt(a, za, deep)], away_from=centre)
    turn = way * (-1 if writing.get("mirrored") else 1)
    lettered(p, colour, pt, normal, rect, writing.get("middle", (a0 + a1) / 2), turn, writing.get("text"), writing.get("h", 0.0),
             writing.get("foot"), writing.get("ink"))


def lettered(p, colour, pt, normal, rect, middle, turn, text, h, foot, ink):
    """The flat face `rect`, its word cut into it and coloured. pt(along, up) places a point; turn: the way the word reads."""
    outlines, counters = [], []
    if text:
        u = -word_width(text, h) / 2
        for letter in text:
            w, outline, holes = GLYPHS[letter]

            def place(q, u0=u):
                return (middle + turn * (u0 + q[0] * h), foot + q[1] * h)

            outlines.append(([place(q) for q in outline], [[place(q) for q in hole] for hole in holes]))
            u += (w + SPACE) * h
    _fill(p, colour, pt, normal, [rect] + [o for o, _ in outlines])
    for outline, holes in outlines:
        _fill(p, ink, pt, normal, [outline] + holes)
        counters += holes
    for hole in counters:
        _fill(p, colour, pt, normal, [hole])


def _fill(p, colour, pt, normal, loops):
    flat = [q for loop in loops for q in loop]
    for tri in tessellate_polygon([[V((a, z, 0.0)) for a, z in loop] for loop in loops]):
        p.poly(colour, [pt(*flat[i]) for i in tri], facing=normal)


# ----- walls, doors and compartments ----------------------------------------------------------------------------------------------
def bands(z0, z1, stripes, base):
    """(low, high, colour) from z0 to z1 with the stripes (low, high, colour) in them."""
    cuts = sorted({z0, z1} | {z for lo, hi, _ in stripes for z in (lo, hi) if z0 < z < z1})
    return [(lo, hi, next((c for a, b, c in stripes if a < (lo + hi) / 2 < b), base)) for lo, hi in zip(cuts, cuts[1:])]


def faced(p, colour, base, x, y, z):
    """A piece of wall from x[0], y[0] to x[1], y[1], the second of its thin axis the outer side. In a colour that is not the body's (a
    stripe) only its outer FILM takes it: inside it is the body's colour."""
    box = [list(x), list(y), list(z)]
    if colour != base:
        thin = 0 if abs(x[1] - x[0]) < abs(y[1] - y[0]) else 1
        inner, outer = box[thin]
        skin = outer - math.copysign(FILM, outer - inner)
        box[thin] = [inner, skin]
        fv.span(p, base, *box[0], *box[1], *box[2])
        box[thin] = [skin, outer]
    fv.span(p, colour, *box[0], *box[1], *box[2])


def _strip(p, s, hw, y0, y1, za, zb, colour, base, holes):
    """One level strip of a wall, broken at the openings it crosses."""
    at = y0
    for a, b in sorted((a, b) for a, b, c, d in holes if c < (za + zb) / 2 < d):
        if a > at:
            faced(p, colour, base, (s * (hw - WALL), s * hw), (at, a), (za, zb))
        at = max(at, b)
    if at < y1:
        faced(p, colour, base, (s * (hw - WALL), s * hw), (at, y1), (za, zb))


def wall(p, s, hw, y0, y1, z0, z1, base, holes=(), stripes=()):
    """A side wall at x = s * hw with the openings `holes` (y0, y1, z0, z1) left in it and a dark lip behind each, so that a shut door
    in it shows no daylight."""
    for lo, hi, colour in bands(z0, z1, stripes, base):
        cuts = sorted({lo, hi} | {z for _, _, a, b in holes for z in (a, b) if lo < z < hi})
        for za, zb in zip(cuts, cuts[1:]):
            _strip(p, s, hw, y0, y1, za, zb, colour, base, holes)
    for a, b, c, d in holes:
        for ya, yb, za, zb in ((a - 0.02, a + 0.022, c, d), (b - 0.022, b + 0.02, c, d), (a, b, c - 0.02, c + 0.022),
                               (a, b, d - 0.022, d + 0.02)):
            fv.span(p, LIP, s * (hw - SKIN - 0.012), s * (hw - SKIN - 0.002), ya, yb, za, zb)


def skirt(p, s, hw, y0, y1, zb, top, base, arches=()):
    """The wall under the floor line with a round arch over each wheel: arches (y, tyre radius)."""
    ends = [y0] + [(a[0] + b[0]) / 2 for a, b in zip(arches, arches[1:])] + [y1]
    for k, (ya, yb) in enumerate(zip(ends, ends[1:])):
        if k < len(arches):
            y, r = arches[k]
            if r + r + ARCH_GAP > top - 0.005:
                raise ValueError(f"the arch at y={y} is higher than its panel ({top}): the panel would shatter")
            low = fv.arch_points(y, r, r + ARCH_GAP, zb, ya, yb)
        else:
            low = [(ya, zb), (yb, zb)]
        fv.prism(p, base, low + [(yb, top), (ya, top)], s * (hw - WALL), s * hw)


def arch_trim(p, s, hw, x_in, y, r, zb):
    """The lip round an arch and a closed well round the tyre: solid, so that it shows from the road and from inside the body."""
    radius = r + ARCH_GAP
    pts = fv.arch_points(y, r, radius, zb, y - radius - 0.1, y + radius + 0.1)[1:-1]
    x = s * (hw + 0.012)
    outer = [(y + (a - y) * (radius + 0.045) / radius, r + (b - r) * (radius + 0.045) / radius) for a, b in pts]
    for i in range(len(pts) - 1):
        fv.hexa(p, LIP, [(x, *pts[i]), (x, *pts[i + 1]), (x, *outer[i + 1]), (x, *outer[i])],
                [(s * (hw - 0.02), *pts[i]), (s * (hw - 0.02), *pts[i + 1]), (s * (hw - 0.02), *outer[i + 1]), (s * (hw - 0.02), *outer[i])])
    wheel_well(p, s, x_in, hw - 0.04, y, r, radius + 0.02, zb)


def wheel_well(p, s, x_in, x_out, yc, zc, r, zb):
    """A back wall at x = s * x_in and a thick lining under the arch out to s * x_out: the wheel's own box, closed to the body."""
    pts = fv.arch_points(yc, zc, r, zb, yc - r - 0.1, yc + r + 0.1)[1:-1]
    fv.prism(p, fv.BLK, pts, s * (x_in - 0.02), s * x_in)
    grown = [(yc + (y - yc) * (r + 0.015) / r, zc + (z - zc) * (r + 0.015) / r) for y, z in pts]
    for i in range(len(pts) - 1):
        ends = (pts[i], pts[i + 1], grown[i + 1], grown[i])
        fv.hexa(p, fv.BLK, [(s * (x_in - 0.001), *q) for q in ends], [(s * x_out, *q) for q in ends])


def flush_door(p, role, s, hw, y0, y1, z0, z1, base, stripes=(), **opts):
    """A flat door flush in a side wall, hinged upright at its front edge and swinging out.
    opts: window (z_low, z_high), hinge_at, limit, trim, proud."""
    window, hinge_at, limit = opts.get("window"), opts.get("hinge_at"), opts.get("limit", 110.0)
    trim, proud = opts.get("trim", True), opts.get("proud", 0.012)
    pivot = (s * (hw + proud), y0 if hinge_at is None else hinge_at, (z0 + z1) / 2)
    with p.part(role, pivot=pivot, kind=fv.HINGE, axis="z", limit=-limit * s):
        fv.hinge(p, role, "z", pivot, 0.012, z1 - z0 - 0.08, (-(z1 - z0) / 2 + 0.16, (z1 - z0) / 2 - 0.16), base, sides=6)
        ya, yb = y0 + fv.GAP, y1 - fv.GAP
        for lo, hi, colour in bands(z0 + fv.GAP, z1 - fv.GAP, stripes, base):
            parts = [(lo, hi)]
            if window:
                parts = [(a, b) for a, b in ((lo, min(hi, window[0])), (max(lo, window[1]), hi)) if b > a]
            for a, b in parts:
                faced(p, colour, base, (s * (hw - SKIN), s * hw), (ya, yb), (a, b))
        if window:
            for a, b in ((ya, ya + 0.09), (yb - 0.09, yb)):
                fv.span(p, base, s * (hw - SKIN), s * hw, a, b, window[0], window[1])
            quad = [(s * (hw - 0.012), y, z) for y, z in ((ya + 0.09, window[0]), (yb - 0.09, window[0]),
                                                           (yb - 0.09, window[1]), (ya + 0.09, window[1]))]
            fv.frame(p, fv.BLK, quad, 0.03)
            p.poly(fv.GLASS, quad, facing=(s, 0, 0))
        if trim:
            zh = min(z0 + 0.95, z1 - 0.2)
            fv.span(p, fv.TRIM, s * (hw - 0.004), s * (hw + 0.022), yb - 0.17, yb - 0.05, zh, zh + 0.035)


def compartment(p, role, s, hw, y0, y1, z0, z1, base, cargo, stripes=(), depth=0.36):
    """An empty steel locker behind a door in the wall, with a shelf half way up and a marker for what is put in it."""
    back = hw - depth
    fv.span(p, fv.DARK, s * back, s * (back + 0.02), y0 - 0.02, y1 + 0.02, z0 - 0.02, z1 + 0.02)
    for ya, yb in ((y0 - 0.02, y0), (y1, y1 + 0.02)):
        fv.span(p, fv.TRIM, s * (back + 0.019), s * (hw - WALL + 0.001), ya, yb, z0 - 0.02, z1 + 0.02)
    shelf = z0 + (z1 - z0) * 0.52
    for za, zb in ((z0 - 0.02, z0), (z1, z1 + 0.02), (shelf, shelf + 0.015)):
        fv.span(p, fv.TRIM, s * (back + 0.019), s * (hw - WALL - 0.001), y0 - 0.001, y1 + 0.001, za, zb)
    flush_door(p, role, s, hw, y0, y1, z0, z1, base, stripes)
    fv.mark(p, fv.CARGO, cargo, (s * (back + hw - WALL) / 2, (y0 + y1) / 2, z0), (depth - 0.08, y1 - y0 - 0.06, shelf - z0 - 0.02))


def roof(p, colour, rings):
    """A roof with bevelled edges and a little crown, lofted along the vehicle. rings: (y, half width, underside z, edge top z)."""
    loops = []
    for y, hw, low, top in rings:
        ch = min(0.07, top - low - 0.01)
        loops.append([V(q) for q in ((-hw, y, low), (hw, y, low), (hw, y, top - ch), (hw - ch, y, top), (0.0, y, top + 0.025),
                                     (-hw + ch, y, top), (-hw, y, top - ch))])
    p.loft_rings(colour, loops)


# ----- wheels and running gear ----------------------------------------------------------------------------------------------------
def wheels(p, axles, width, dual=(), n=12):
    """axles: (y, radius, body half width). The tyres' outer faces are flush with the body's side."""
    for k, (y, r, hw) in enumerate(axles):
        for s, side in ((1, "L"), (-1, "R")):
            role = f"Wheel_{'F' if k == 0 else 'R'}{side}{'' if k < 2 else k}"
            x = s * (hw - 0.012 - width / 2)
            fv.wheel(p, role, x, y, r, width, n=n)
            if k in dual:
                with p.part(role, pivot=(x, y, r), kind="spin", axis="x", limit=360.0):
                    p.loft_rings(fv.TYRE, fv._tyre_rings(x - s * (width + 0.03), y, r, r, width, 8))
        p.cyl(fv.BLK, (0, y, r), 0.07, 2 * (hw - 0.012) - width, n=8, axis="x")


def frame_rails(p, y0, y1, z0, z1, half=0.44):
    for s in (-1, 1):
        fv.span(p, fv.BLK, s * (half - 0.11), s * half, y0, y1, z0, z1)
    for k in range(5):
        y = y0 + (y1 - y0 - 0.1) * k / 4
        fv.span(p, fv.BLK, -half + 0.05, half - 0.05, y, y + 0.08, z0 + 0.02, z1 - 0.02)


def tank(p, s, x, y0, y1, z, r, frame_x=0.42):
    """A fuel tank hung off the frame on two straps."""
    fv._barrel(p, fv.TRIM, (s * x, (y0 + y1) / 2, z), r, y1 - y0, "y", n=14)
    for y in (y0 + 0.12, y1 - 0.12):
        fv._barrel(p, fv.BLK, (s * x, y, z), r + 0.012, 0.05, "y", n=14)
        fv.span(p, fv.BLK, s * frame_x, s * x, y - 0.03, y + 0.03, z + r * 0.5, z + r * 0.75)
    p.cyl(fv.BLK, (s * (x + r), y0 + 0.2, z), 0.045, 0.04, n=10, axis="x")


def step(p, s, hw, y0, y1, z, frame_x=0.42):
    """A tread-plate step with a box face under it, on irons off the frame."""
    fv.span(p, fv.TRIM, s * (hw - 0.3), s * (hw + 0.02), y0, y1, z - 0.035, z)
    fv.span(p, fv.DARK, s * (hw - 0.07), s * (hw - 0.01), y0 + 0.02, y1 - 0.02, z - 0.11, z - 0.034)
    for k in range(4):
        y = y0 + (y1 - y0) * (k + 0.5) / 4
        fv.span(p, fv.DARK, s * (hw - 0.24), s * (hw - 0.02), y - 0.012, y + 0.012, z - 0.001, z + 0.004)
    for y in (y0 + 0.08, y1 - 0.08):
        fv.span(p, fv.DARK, s * frame_x, s * (hw - 0.05), y - 0.025, y + 0.025, z - 0.07, z - 0.033)


def rear_step(p, hw, y_body, frame_y, z0, z1, deep=0.28, bars=9):
    """The rear bumper step, tied to the frame's ends."""
    fv.span(p, fv.TRIM, -hw, hw, y_body - 0.01, y_body + deep, z1 - 0.045, z1)
    fv.span(p, fv.DARK, -hw, hw, y_body + deep - 0.05, y_body + deep + 0.01, z0, z1 - 0.044)
    for k in range(bars):
        x = -hw + 0.12 + (2 * hw - 0.24) * k / (bars - 1)
        fv.span(p, fv.DARK, x - 0.015, x + 0.015, y_body + 0.04, y_body + deep - 0.06, z1 - 0.001, z1 + 0.004)
    for s in (-1, 1):
        fv.span(p, fv.DARK, s * 0.34, s * 0.42, frame_y - 0.1, y_body + deep - 0.03, z0 + 0.02, z1 - 0.044)


# ----- lamps ----------------------------------------------------------------------------------------------------------------------
NODES = {"main": ("L", "R"), "front_centre": ("C", "C"), "rear_centre": ("Rear_C", "Rear_C")}


def _way(at, thin, rear):
    """Which way along its thin axis a lamp faces."""
    if thin == 0:
        return 1 if at >= 0 else -1
    if thin == 1:
        return 1 if rear else -1
    return -1


def lamp_box(p, role, pos, size, rear=False):
    """One warning lamp: a lens in the node of its side, with its light marker. A flat lamp on a face has a chrome rim behind it; one on a
    roof (thinnest up and down) stands on a chrome base, so that its lens shows from every side."""
    colour, glow = US["lamps"][role]
    x, y, z = pos
    side = NODES[role][0 if x >= 0 else 1]
    if role == "main" and rear:
        side = f"Rear_{side}"
    thin = min(range(3), key=lambda i: size[i])
    way = _way(pos[thin], thin, rear) if thin < 2 else 1
    if thin < 2:
        back = list(pos)
        back[thin] -= way * 0.012
        p.box(fv.TRIM, tuple(back), tuple(size[i] + (0.035 if i != thin else -0.014) for i in range(3)))
    else:
        p.box(fv.TRIM, (x, y, z - size[2] / 2 - 0.008), (size[0] + 0.035, size[1] + 0.035, 0.024))
    with lamp.node(p, side, (0.0, y, z)):
        p.box(colour, pos, size)
    at = [pos[0], pos[1], pos[2]]
    at[thin] += way * (size[thin] / 2 + OFF_FACE)
    lamp.marker(p, f"Lamp{len(p.emitters) + 1}", side, tuple(round(c, 3) for c in at), glow, 1.0, GLOW, shine=SHINE)


def headlamps(p, x, y, z, w, h):
    """A white headlamp each side of the face at y, on a chrome backing, lit with the other lamps and throwing light ahead."""
    for s, side in ((1, "Head_L"), (-1, "Head_R")):
        fv.span(p, fv.TRIM, s * (x - w / 2 - 0.02), s * (x + w / 2 + 0.02), y - 0.006, y + 0.02, z - h / 2 - 0.02, z + h / 2 + 0.02)
        with lamp.node(p, side, (s * x, y, z)):
            fv.span(p, HEAD_LENS, s * (x - w / 2), s * (x + w / 2), y - 0.018, y - 0.004, z - h / 2, z + h / 2)
        head_marker(p, side, (s * x, y - 0.12, z))


def head_marker(p, side, at):
    lamp.marker(p, "Head", side, tuple(round(c, 3) for c in at), "cool", 8.0, 0.15, aim=(0.0, -1.0, -0.15), angle=0.6, shine=SHINE)


def turn_lamps(p, x, y, z, w, h):
    """The amber lamp outboard of each headlamp."""
    for s in (-1, 1):
        fv.span(p, fv.AMBER, s * (x + w / 2 + 0.03), s * (x + w / 2 + 0.09), y - 0.01, y + 0.02, z - h / 2, z + h / 2)


# ----- cabs -----------------------------------------------------------------------------------------------------------------------
def stripe_inlay(p, s, x_out, y0, y1, stripes):
    """All a panel's stripes in one go: the panel's face is cut once."""
    marks = [(fv.rect(y0 + 0.004, y1 - 0.004, lo, hi), colour) for lo, hi, colour in stripes]
    if marks:
        fv.inlay(p, s, x_out, *[(mark, [(colour, mark, [])]) for mark, colour in marks])


def nose(p, body, hw, y0, y1, z_front, z_cowl, z_bay, wheel_y, r, zb, stripes=(), **extra):
    """A bonneted truck's front: wings with round arches, a hood that opens on the diesel, grille, lamps and a bumper on irons."""
    word, ink, size = extra.get("word"), extra.get("ink"), extra.get("size", (1.30, 1.05, 1.15))
    belt = [(y0, z_front), (y1, z_cowl)]
    lid = hw - 0.25
    for s in (-1, 1):
        fv.side_body(p, body, s * hw, y0, y1, zb, belt, arch=(wheel_y, r, r + ARCH_GAP), drop=0.13)
        stripe_inlay(p, s, hw, y0, y1, stripes)
        arch_trim(p, s, hw, 0.62, wheel_y, r, zb)
        fv.slope(p, body, s * (lid + 0.006), s * (hw - 0.04), (y0 + 0.006, z_front - 0.002), (y1, z_cowl - 0.012), 0.045)
        fv.span(p, body, s * lid, s * (hw - 0.05), y0, y0 + 0.06, zb + 0.2, z_front - 0.03)
    fv._hood_cowl(p, body, y1 - 0.015, interp_top(belt, y1 - 0.015), lid - 0.01)
    pivot = (0, y1 - 0.015, interp_top(belt, y1 - 0.015) - fv.LID_R)
    for s in (-1, 1):
        fv.hinge_bracket(p, s * (lid - 0.035), s * (lid - 0.008), pivot, top=0.024)
    with p.part("Hood", pivot=pivot, kind=fv.HINGE, axis="x", limit=-55.0):
        fv.hinge(p, "Hood", "x", pivot, fv.LID_R, 2 * lid - 0.1, (-lid * 0.66, lid * 0.66), body)
        fv.under_frame(p, lid - 0.07, [(y0, z_front), (y1 - 0.015, z_cowl)], 0.016, ends=(0.09, 0.2))
        a, b = (y0, z_front), (y1 - 0.015, z_cowl)
        for s in (-1, 1):
            fv.hinge_arm(p, s * (lid - 0.036), pivot, y1 - 0.22, interp_top(belt, y1 - 0.22) - 0.035, drop=0.032)
            rings = [[(0.0, y, z + 0.035 * up), (s * lid * 0.55, y, z + 0.028 * up), (s * lid, y, z), (s * lid, y, z - 0.03),
                      (0.0, y, z - 0.012)] for (y, z), up in ((a, 1), (b, 0.4))]
            fv.hexa(p, body, rings[0], rings[1])
    face_top = z_front - 0.035
    z_word = face_top - 0.14
    panel(p, body, "-y", y0, -lid - 0.004, lid + 0.004, zb + 0.2, face_top, deep=0.055, text=word, ink=ink, h=0.095,
          foot=z_word + 0.02, mirrored=True)
    grille_top = z_word - 0.02
    fv.span(p, fv.TRIM, -0.46, 0.46, y0 - 0.018, y0 + 0.002, zb + 0.27, grille_top)
    fv.grille(p, 0.41, y0 - 0.022, zb + 0.30, grille_top - 0.03, bars=5)
    for x in (-0.2, 0.0, 0.2):
        fv.span(p, fv.TRIM, x - 0.012, x + 0.012, y0 - 0.04, y0 - 0.028, zb + 0.30, grille_top - 0.03)
    headlamps(p, hw - 0.27, y0 - 0.004, zb + 0.40, 0.2, 0.13)
    turn_lamps(p, hw - 0.27, y0 - 0.004, zb + 0.40, 0.2, 0.13)
    fv.span(p, fv.TRIM, -hw - 0.01, hw + 0.01, y0 - 0.2, y0 - 0.06, zb + 0.02, zb + 0.2)
    for s in (-1, 1):
        fv.span(p, fv.TRIM, s * (hw - 0.14), s * (hw + 0.01), y0 - 0.14, y0 + 0.03, zb + 0.02, zb + 0.2)
        fv.span(p, fv.DARK, s * 0.34, s * 0.44, y0 - 0.1, y0 + 0.3, zb + 0.06, zb + 0.16)
        p.cyl(fv.BLK, (s * 0.62, y0 - 0.2, zb + 0.11), 0.05, 0.03, n=10, axis="y")
    at, engine = (0.0, (y0 + y1) / 2 + 0.05, z_bay - 0.07), extra.get("engine") or engines.DIESEL
    bay_y = y1 - 0.01
    fv.engine_bay(p, body, lid - 0.01, y0 + 0.055, bay_y, z_bay, belt)
    with fv.tag(p, fv.ENGINE):
        engines.place(p, engine, at, scale=size)
        fv.bay_fittings(p, lid - 0.01, y0 + 0.18, bay_y, z_bay, interp_top(belt, (y0 + y1) / 2))
        engines.radiator(p, (0, y0 + 0.12, z_bay - 0.002), 0.9, 0.52)
        engines.battery(p, (0.52, y0 + 0.3, z_bay + 0.18))
        fv.span(p, fv.DARK, 0.36, lid - 0.01, y0 + 0.18, y0 + 0.42, z_bay + 0.15, z_bay + 0.182)
        engines.hose(p, [(-0.28, y0 + 0.14, z_bay + 0.52), (-0.15, y0 + 0.22, z_bay + 0.56), (0.0, y0 + 0.26, z_bay + 0.5)])
    fv.exhaust_run(p, engines.outlet(engine, at, scale=size), z_bay - 0.2, y1 + 1.1, 0.6)


def interp_top(belt, y):
    return fv.interp(belt, y)


def _cab_paint(p, s, x_out, y0, y1, *, stripes, hw, door0, z_belt):
    """The stripes and the mirror's arms on a cab door."""
    stripe_inlay(p, s, abs(x_out), y0, y1, stripes)
    for y in (door0 + 0.11, door0 + 0.19):                                   # the mirror's arms off the door
        fv._rod(p, fv.BLK, (s * (hw - 0.02), y, z_belt - 0.15), (s * (hw + 0.14), door0 + 0.1, z_belt - 0.09), 0.022)


def _cab_side(p, s, side, body, stripes, c):
    """One side of the cab: wing post, door, screen pillar, the post behind the door and the rails."""
    hw, y_cowl, y_back, floor, z_belt, z_roof = c["hw"], c["y_cowl"], c["y_back"], c["floor"], c["z_belt"], c["z_roof"]
    belt, screen, wide, win, door0, door1 = c["belt"], c["screen"], c["wide"], c["win"], c["door0"], c["door1"]
    zb, top, post, rail = c["zb"], c["top"], c["post"], c["rail"]
    fv.side_body(p, body, s * hw, y_cowl, door0 - fv.DOOR_R - fv.GAP, zb - 0.1, belt, drop=0.14)
    window = (win[0], win[1], top, (door0 + 0.12, door0 + 0.38, door1 - 0.06, door1 - 0.06))

    fv.door(p, f"{fv.FRONT_DOOR}{side}", s, body, (s * (hw - fv.DOOR_R), door0, (zb + z_belt) / 2), [(door0, zb), (door1, zb)], belt,
            window, limit=70.0, mirror_at=(fv.BLK, hw + 0.11, door0 + 0.1, z_belt - 0.14), extra=partial(_cab_paint, stripes=stripes, hw=hw, door0=door0, z_belt=z_belt), sides=8)
    fv.screen_pillar(p, body, s, screen, wide, ((win[0], door0 + 0.12, z_belt), (win[1], door0 + 0.38, top)), 0.06)
    for lo, hi, colour in bands(zb - 0.1, z_roof - 0.02, stripes, body):         # the post behind the door
        faced(p, colour, body, (s * (hw - 0.09 if lo > z_belt - 0.2 else hw - 0.07), s * hw), (door1 + 0.003, y_back), (lo, min(hi, z_belt)))
    fv.span(p, body, s * (win[1] - 0.04), s * post, door1 - 0.05, y_back, z_belt - 0.01, z_roof - 0.001)
    fv.span(p, body, s * (win[1] - 0.05), s * rail, y_cowl + 0.3, y_back, top + 0.022, z_roof + 0.001)
    fv.span(p, body, s * (hw - 0.075), s * (hw - 0.005), y_cowl - 0.001, door1 + 0.01, zb - 0.1, zb - 0.0004)
    fv.belt_strap(p, s, (hw - 0.09, door1 - 0.02, floor + 0.15), (hw - 0.14, door1 - 0.02, z_roof - 0.3))


def _cab_inside(p, c):
    """Seats, dash, wheel, the windscreen and its wipers."""
    hw, y_cowl, floor, z_belt, z_roof = c["hw"], c["y_cowl"], c["floor"], c["z_belt"], c["z_roof"]
    screen, wide, door1 = c["screen"], c["wide"], c["door1"]
    hip = floor + fv.SEAT_DROP
    x, y_seat = hw - 0.52, min(door1 - 0.36, y_cowl + 0.78)
    with fv.tag(p, fv.CABIN_TAG):
        fv.dashboard(p, hw - 0.087, y_cowl + 0.0, y_cowl + 0.16, hip, -x, screen)
        (ya, za), (yb, zb_) = screen
        glass = ya + (yb - ya) * (hip + 0.53 - za) / (zb_ - za)                      # the screen at the rim's top
        push = max(0.0, glass + 0.04 - (y_cowl + 0.19))                             # a low cab's wheel sits further back
        fv.steering_wheel(p, (x, y_cowl + 0.29 + push, hip + 0.34), 0.19, (x, y_cowl + 0.17, hip + 0.24))
        fv.pedals(p, x, y_cowl + 0.01, floor)
        for s in (-1, 1):
            fv.bucket_seat(p, (s * x, y_seat, hip), floor, 0.58, min(0.95, z_roof - hip - 0.05), width=0.52)
    for n, s in ((1, 1), (2, -1)):
        fv.seat_mark(p, n, (s * x, y_seat, hip))
    fv.pane(p, *wide, *screen, -1)
    for s in (-1, 1):                                                                 # wipers
        fv._rod(p, fv.BLK, (s * 0.25, y_cowl - 0.005, z_belt + 0.03), (s * 0.55, y_cowl + 0.08, z_belt + 0.2), 0.016)


def cab(p, body, hw, y_cowl, y_back, floor, z_belt, z_roof, stripes=(), y_door_back=None, upright=False):
    """The crew's end of a bonneted cab from the cowl to y_back: two doors with windows and mirrors, a curved windscreen, a bevelled roof,
    seats, a dash and a wheel on the left (+X). upright: the sides stay the body's full width up to the roof, as on a van."""
    belt = [(y_cowl - 0.2, z_belt), (y_back, z_belt)]
    screen = ((y_cowl + 0.02, z_belt + 0.005), (y_cowl + 0.36, z_roof - 0.008))
    wide = (hw - 0.085, hw - 0.14)
    door0 = y_cowl + 0.035
    door1 = y_back - 0.09 if y_door_back is None else y_door_back
    zb = floor - 0.07
    win = (hw - 0.024, hw - 0.034) if upright else (hw - 0.045, hw - 0.095)
    post, rail, roof_hw = (hw, hw, hw) if upright else (hw - 0.02, hw - 0.045, hw - 0.075)
    top = z_roof - 0.1
    c = {"hw": hw, "y_cowl": y_cowl, "y_back": y_back, "floor": floor, "z_belt": z_belt, "z_roof": z_roof, "belt": belt, "screen": screen,
         "wide": wide, "win": win, "door0": door0, "door1": door1, "zb": zb, "top": top, "post": post, "rail": rail}
    for s, side in ((1, "L"), (-1, "R")):
        _cab_side(p, s, side, body, stripes, c)
    roof(p, body, [(y_cowl + 0.32, roof_hw - 0.06, z_roof - 0.002, z_roof + 0.04), (y_cowl + 0.55, roof_hw, z_roof - 0.002, z_roof + 0.1),
                   (y_back + 0.01, roof_hw, z_roof - 0.002, z_roof + 0.11)])
    fv.span(p, body, -hw + 0.1, hw - 0.1, y_cowl + 0.33, y_cowl + 0.42, z_roof - 0.03, z_roof + 0.002)
    for lo, hi, colour in ((floor - 0.02, z_belt, body), (z_roof - 0.15, z_roof, body)):
        fv.span(p, colour, -hw + 0.07, hw - 0.07, y_back - 0.045, y_back - 0.002, lo, hi)
    for x0, x1 in ((-hw + 0.069, -0.4), (0.4, hw - 0.069)):
        fv.span(p, body, x0, x1, y_back - 0.043, y_back - 0.004, z_belt - 0.001, z_roof - 0.149)
    p.poly(fv.GLASS, [(-0.4, y_back - 0.024, z_belt), (0.4, y_back - 0.024, z_belt), (0.4, y_back - 0.024, z_roof - 0.15),
                      (-0.4, y_back - 0.024, z_roof - 0.15)], facing=(0, -1, 0))
    fv.span(p, fv.FLOOR, -hw + 0.068, hw - 0.068, y_cowl - 0.02, y_back - 0.01, floor - 0.035, floor)
    _cab_inside(p, c)
