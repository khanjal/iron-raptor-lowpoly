"""Facade pieces a style chooses for a walk-through building: a painted skin (panel joints, ribbon windows, a hospital sign), sliding glass doors, a glass
entrance, a canopy on posts, a plant room and a helipad. Built like big_parts.py, out of closed solids in plan coordinates; callers pass `colours`.
"""

from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import math

import big_parts as bp

FRAME, GLASS, HARDWARE = "frame", "glass", "hardware"
K_OPENING = "opening"
JOINT_W = 0.03
SLIDE_T = (0.008, 0.048)        # a sliding leaf stands this far off the wall's face
PANEL_OVER = 0.05               # how far a shut sliding leaf laps over the wall beside its opening
HEAD = bp.LEAF_H + 0.05         # a sliding leaf's top


def mark_cuts(mark):
    """(cuts along the wall, cuts in z) of a hospital sign, a white H on a blue square: mark = (u, z of its middle, the square's side)."""
    u, z, side = mark
    across = (-side / 2, -side * 0.3, -side * 0.16, side * 0.16, side * 0.3, side / 2)
    up = (-side / 2, -side * 0.36, -side * 0.07, side * 0.07, side * 0.36, side / 2)
    return [u + e for e in across], [z + e for e in up]


def mark_colour(mark, u, z, colours):
    """The colour of the sign at (u, z), or None outside it."""
    mu, mz, side = mark
    du, dz = abs(u - mu), abs(z - mz)
    if du > side / 2 or dz > side / 2:
        return None
    letter = du < side * 0.3 and dz < side * 0.36 and (du > side * 0.16 or dz < side * 0.07)
    return colours["mark" if letter else "mark_field"]


class Skin:
    """What the outer face of one stretch of wall shows. joints: the step between upright joints; dark: [(u0, u1, z0, z1)], the fields in the
    colour of the window frames (the ribbon between a storey's windows, the panels of a glass front); level: the height of a level joint or None;
    marks: hospital signs on this wall; rows: the heights of the level joints of a rusticated base."""

    def __init__(self, colours, step=None, dark=(), level=None, marks=(), rows=()):
        self.colours, self.step, self.dark, self.level, self.marks, self.rows = colours, step, dark, level, marks, rows

    def cuts(self, span, z):
        """(cuts along the wall, cuts in z) that the colours need."""
        along, up = [], []
        if self.step:
            for i in range(math.floor(span[0] / self.step), math.ceil(span[1] / self.step) + 1):
                along += [i * self.step - JOINT_W / 2, i * self.step + JOINT_W / 2]
        for field in self.dark:
            along += field[:2]
            up += field[2:]
        if self.level is not None:
            up += [self.level - JOINT_W / 2, self.level + JOINT_W / 2]
        for row in self.rows:
            up += [row - JOINT_W / 2, row + JOINT_W / 2]
        for mark in self.marks:
            a, b = mark_cuts(mark)
            along += a
            up += b
        return [u for u in along if span[0] < u < span[1]], [h for h in up if z[0] < h < z[1]]

    def colour(self, u, z):
        for mark in self.marks:
            found = mark_colour(mark, u, z, self.colours)
            if found:
                return found
        if any(a < u < b and low < z < high for a, b, low, high in self.dark):
            return self.colours[FRAME]
        if self.level is not None and abs(z - self.level) < JOINT_W / 2:
            return self.colours["joint"]
        if any(abs(z - row) < JOINT_W / 2 for row in self.rows):
            return self.colours["joint"]
        if self.step and abs(u - round(u / self.step) * self.step) < JOINT_W / 2:
            return self.colours["joint"]
        return self.colours["wall"]


# ===== Sliding doors ====================================================================================================
def sliding_doors(body, leaves, loc, width, colours):
    """Two glass leaves that slide apart over a wall's face. loc: a from the opening's middle, b outwards from the face they run on, z from the
    floor. `leaves` are two soups, the first on the -a side. Returns [(the leaf's middle (a, b), how far it slides along a)] for both."""
    frame = colours[FRAME]
    b = SLIDE_T
    mid = (b[0] + b[1]) / 2
    out = []
    for soup, end in zip(leaves, (-1, 1)):
        a = sorted((end * 0.0005, end * (width / 2 + PANEL_OVER)))
        loc.ring(soup, (a[0], a[1], bp.UNDER, HEAD), (a[0] + 0.06, a[1] - 0.06, 0.2, HEAD - 0.07), b, frame)
        loc.box(soup, (a[0] + 0.05, a[1] - 0.05), (mid - 0.005, mid + 0.005), (0.19, HEAD - 0.06), colours[GLASS])
        handle = sorted((end * 0.02, end * 0.05))
        loc.box(soup, handle, (b[1] - 0.004, b[1] + 0.02), (0.95, 1.25), colours[HARDWARE])
        out.append((((a[0] + a[1]) / 2, mid), end * width / 2))
    loc.box(body, (-width - 0.08, width + 0.08), (0.0, b[1] + 0.025), (HEAD + 0.002, HEAD + 0.12), colours[HARDWARE])
    return out


def glass_front(body, loc, spec, colours):
    """The fixed glazing of a glass entrance in an opening spec[K_OPENING] wide and spec["height"] high, round a doorway spec["door"] wide: bays
    between posts spec["post"] wide at spec["posts"] (from the opening's middle), lights about spec["light"] wide, a sill rail 0.1 high and a
    row of lights over the door head. loc: a from the opening's middle, b outwards from the wall's outer face, z from the floor."""
    half, door, top = spec[K_OPENING] / 2, spec["door"] / 2, spec["height"]
    wall, post = spec["wall"], spec["post"] / 2
    plane = (-0.08, -0.02)                                                      # as near the face as the windows stand
    pane = (-0.056, -0.044)
    over = bp.LEAF_H + bp.HEAD_GAP
    posts = [-half, *spec["posts"], half]
    for left, right in zip(posts, posts[1:]):
        a, b = left + post, right - post
        n = max(1, round((b - a) / spec["light"]))
        step = (b - a) / n
        for i in range(n):
            x = (a + i * step, a + (i + 1) * step)
            if x[0] < -door - 0.01 or x[1] > door + 0.01:                       # not the doorway
                _light(body, loc, x, (0.0, over), (0.1, plane, pane), colours)
            _light(body, loc, x, (over, top), (0.04, plane, pane), colours)
    for u in posts:
        a = (max(-half, u - post), min(half, u + post))
        loc.box(body, a, plane, (over if abs(u) < door else 0.0, top), colours[FRAME])
    for end in (-1, 1):                                                         # the doorway's lining, back to the leaves
        loc.box(body, tuple(sorted((end * door, end * (door + 0.04)))), (-wall, plane[0]), (0.0, over + 0.04), colours[FRAME])
    loc.box(body, (-door, door), (-wall, plane[0]), (over, over + 0.04), colours[FRAME])


def _light(body, loc, x, z, how, colours):
    """One fixed light over x and z: how = (its bottom rail's height, the frame's depth range, the pane's)."""
    rail, plane, pane = how
    loc.ring(body, (x[0], x[1], z[0], z[1]), (x[0] + 0.03, x[1] - 0.03, z[0] + rail, z[1] - 0.04), plane, colours[FRAME])
    loc.box(body, (x[0] + 0.02, x[1] - 0.02), pane, (z[0] + rail - 0.01, z[1] - 0.03), colours[GLASS])


def canopy_on_posts(body, loc, size, height, colours, edge=None):
    """A flat canopy size = (width, depth) against a wall on posts at its outer corners. loc: a from its middle, b outwards from the wall's face,
    z from the floor, which stands loc.floor over the ground."""
    half, deep = size[0] / 2, size[1]
    loc.box(body, (-half, half), (0.0, deep), (height, height + 0.18), colours["trim"])
    loc.box(body, (-half - 0.03, half + 0.03), (deep - 0.03, deep + 0.03), (height + 0.03, height + 0.21), colours[edge or FRAME])
    for a in (-half + 0.2, half - 0.2):
        loc.box(body, (a - 0.07, a + 0.07), (deep - 0.27, deep - 0.13), (-loc.floor - bp.SUNK, height), colours[FRAME])


# ===== Roof =============================================================================================================
def plant_room(body, x, y, deck, height, mark, colours):
    """A lift motor and plant room on the roof: louvres high on every face, the sign on the front, a cap."""
    u, up = mark_cuts(mark) if mark else ([], [])
    rows = [deck + height - 0.9 + 0.1 * i for i in range(7)]

    def paint(normal, centre):
        h = centre[2] - deck
        if mark and normal[1] < -0.5:
            found = mark_colour(mark, centre[0], centre[2], colours)
            if found:
                return found
        if abs(normal[2]) < 0.5 and height - 0.9 < h < height - 0.3 and int((h - height + 0.9) / 0.1) % 2 == 0:
            return colours[FRAME]
        return colours["wall"]

    body.box(x, y, (deck, deck + height), paint, cuts=(u, (), sorted([*rows, *up])))
    body.box((x[0] - 0.12, x[1] + 0.12), (y[0] - 0.12, y[1] + 0.12), (deck + height, deck + height + 0.12), colours["trim"])


def _letter_h(cx, cy, r):
    """The outline of an H, counter-clockwise."""
    w, h, t, bar = r * 0.36, r * 0.46, r * 0.09, r * 0.075
    pts = [(-w, -h), (-w + 2 * t, -h), (-w + 2 * t, -bar), (w - 2 * t, -bar), (w - 2 * t, -h), (w, -h),
           (w, h), (w - 2 * t, h), (w - 2 * t, bar), (-w + 2 * t, bar), (-w + 2 * t, h), (-w, h)]
    return [(cx + a, cy + b) for a, b in pts]


def _rings(body, rings, paints, sides):
    """The faces between each ring of vertices and the next, sector by sector."""
    for k in range(sides):
        m = (k + 1) % sides
        for one, two, paint in zip(rings, rings[1:], paints):
            body._face((one + k, one + m, two + m, two + k), paint)


def _circle(middle, radius, sides):
    x, y, z = middle
    return [(x + radius * math.cos(2 * math.pi * k / sides), y + radius * math.sin(2 * math.pi * k / sides), z) for k in range(sides)]


def _fill(body, loops, paint):
    """A level face over the first loop of vertices, round the others."""
    flat = [v for loop in loops for v in loop]
    for tri in tessellate_polygon([[Vector(body.verts[v]) for v in loop] for loop in loops]):
        _face_up(body, [flat[t] for t in tri], paint)


def helipad(body, x, y, r, deck, colours, sides=32):
    """A round landing pad standing 0.14 m on the roof: a ring round the edge and an H, all colour in its top face."""
    z = deck + 0.14

    low, edge, outer, inner = (body._verts(_circle((x, y, height), radius, sides)) for radius, height in
                               ((r, deck), (r, z), (r * 0.86, z), (r * 0.76, z)))
    _rings(body, (low, edge, outer, inner), [colours[c] for c in ("pad_side", "pad", "pad_ring")], sides)
    body._face(range(low + sides - 1, low - 1, -1), colours["pad_side"])
    letter = body._verts([(a, b, z) for a, b in _letter_h(x, y, r)])
    h = list(range(letter, letter + 12))
    loops = [list(range(inner, inner + sides)), h]
    _fill(body, loops, colours["pad"])
    _fill(body, [h], colours["pad_mark"])


def _face_up(body, tri, colour):
    a, b, c = (body.verts[v] for v in tri)
    if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0:
        tri = [tri[0], tri[2], tri[1]]
    body._face(tri, colour)
