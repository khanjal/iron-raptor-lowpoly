"""The shared pieces of the walk-through buildings: solids, doors, windows, stairs, rails and the facade pieces.

Everything is built in plan coordinates (x east, y north from the plan's corner, z up, metres) out of closed solids with flat palette colours.
Nothing here names a colour: callers pass the `colours` of a style (role -> palette name). Facade pieces a style chooses by name are in
WINDOWS, ENTRANCES and ROOFS.
"""

import itertools
import math

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from shapes import hinge_barrel

GAP = 0.003                  # m: between a shut leaf and its frame
UNDER = 0.004                # m: between a leaf and the floor
LEAF_W = 0.915
LEAF_H = 2.13
LEAF_T = 0.045
LINING = 0.04                # the steel frame's width round a door opening
KNUCKLE = 0.012              # radius of a hinge knuckle; the hinge axis stands this far proud of the wall face
STOP = 0.012                 # how far the stop behind a shut leaf reaches over its edge
STOP_NEAR = 0.001            # the stop stands this far behind the leaf
STOP_DEEP = 0.016
HEAD_GAP = 0.007             # the frame's head over the floor, less the leaf's height
SWING = 95.0                 # degrees a hinged leaf opens
SUNK = 0.008                 # how far what stands on the ground beside the plinth reaches into it, so that no two bottoms lie in one plane

LIGHT_SIZE = (1.2, 0.6)
LIGHT_EDGE = 0.05

HARDWARE = "hardware"
FRAME = "frame"
GLASS = "glass"
TRIM = "trim"
RAIL = "rail"

BASE_AXES = ((0, 1, 2), (1, 2, 0), (2, 0, 1))        # (normal axis, the two axes that run across the face, counter-clockwise seen from outside +normal)


class Solids:
    """Vertices and coloured faces of one mesh. Each call adds one closed solid; solids touch or overlap, they share no vertex."""

    def __init__(self):
        self.verts = []
        self.faces = []
        self.colours = []

    def _verts(self, points):
        base = len(self.verts)
        self.verts.extend(tuple(p) for p in points)
        return base

    def _face(self, indices, colour):
        self.faces.append(tuple(indices))
        self.colours.append(colour)

    def box(self, x, y, z, paint, cuts=((), (), ())):
        """A box over the ranges x, y, z. paint is a colour or a function (normal, centre) -> colour; `cuts` are extra planes on each axis
        (inside the range) where the faces are split, so that one face can take two colours."""
        spans = [sorted({lo, hi, *[c for c in cut if lo + 1e-4 < c < hi - 1e-4]}) for (lo, hi), cut in zip((x, y, z), cuts)]
        if any(s[-1] - s[0] < 1e-4 for s in spans):
            return
        index = {}
        for axis, i, j in BASE_AXES:
            for side in (0, 1):
                self._box_side(spans, index, (axis, i, j, side), paint)

    def _corner(self, spans, index, key):
        """The index of the box vertex at `key` = a position in each axis's spans, made once."""
        if key not in index:
            index[key] = self._verts([[spans[n][key[n]] for n in range(3)]])
        return index[key]

    def _box_side(self, spans, index, which, paint):
        axis, i, j, side = which
        key = [0, 0, 0]
        key[axis] = len(spans[axis]) - 1 if side else 0
        normal = tuple((1 if side else -1) if n == axis else 0 for n in range(3))
        for a, b in itertools.product(range(len(spans[i]) - 1), range(len(spans[j]) - 1)):
            quad = []
            for key[i], key[j] in ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)):
                quad.append(self._corner(spans, index, tuple(key)))
            quad = quad[::1 if side else -1]
            self._face(quad, self._shade(paint, normal, quad))

    def _shade(self, paint, normal, quad):
        if not callable(paint):
            return paint
        return paint(normal, tuple(sum(self.verts[v][n] for v in quad) / len(quad) for n in range(3)))

    def _adder(self, axis, across, paint):
        """A function that adds a face of a faced_box, from corners (along, side, height) and a normal in (along, across, up)."""
        index = {}

        def vert(corner):
            if corner not in index:
                u, side, h = corner
                index[corner] = self._verts([(u, across[side], h) if axis == "x" else (across[side], u, h)])
            return index[corner]

        def add(corners, normal):
            quad = [vert(c) for c in corners]
            if axis == "y":                                     # (along, across, z) is left-handed then
                normal = (normal[1], normal[0], normal[2])
            a, b, c = (Vector(self.verts[v]) for v in quad[:3])
            if (b - a).cross(c - a).dot(Vector(normal)) < 0:
                quad = quad[::-1]
            self._face(quad, self._shade(paint, normal, quad))

        return add

    def faced_box(self, axis, along, across, z, paint, faces, split=None):
        """A box whose two long faces are cut each in its own way, so that a painted skin outside costs nothing inside. It runs along `axis`
        ("x" or "y") over `along`, `across` thick; faces = ((cuts along, cuts in z) of the low face, the same of the high face). The top, the
        bottom and the ends are zipped between the two, so the box stays closed. split: (a place across, the face that is the room's) where those
        are cut in two, so that each half takes its own colour (a window's reveal inside and outside its frame)."""
        spans = [[sorted({lo, hi, *[c for c in cut if lo + 1e-4 < c < hi - 1e-4]}) for (lo, hi), cut in zip((along, z), cuts)] for cuts in faces]
        lines, places = spans, (across[0], across[1])
        if split is not None and across[0] + 1e-4 < split[0] < across[1] - 1e-4:
            # cut like the room's face, so that the colours of the room's half change level and not aslant; the outer half is one colour
            lines, places = [spans[0], spans[split[1]], spans[1]], (across[0], split[0], across[1])
        add = self._adder(axis, places, paint)
        self._long_faces(lines, add)
        self._edge_faces(lines, (along, z), add)

    @staticmethod
    def _long_faces(lines, add):
        """The two cut faces of a faced_box; add takes corners (along, side, height) and a normal in (along, across, up)."""
        for side, sign in ((0, -1), (len(lines) - 1, 1)):
            us, hs = lines[side]
            for a, b in zip(us, us[1:]):
                for low, high in zip(hs, hs[1:]):
                    add([(a, side, low), (b, side, low), (b, side, high), (a, side, high)], (0, sign, 0))

    @staticmethod
    def _edge_faces(lines, extent, add):
        """Its top and bottom, then its ends, each zipped from one line along the box to the next."""
        along, z = extent
        for low, (one, two) in enumerate(zip(lines, lines[1:])):
            for (end, h), tri in itertools.product(enumerate(z), list(_zip(one[0], two[0]))):
                add([(u, low + side, h) for u, side in tri], (0, 0, 2 * end - 1))
            for (end, u), tri in itertools.product(enumerate(along), list(_zip(one[1], two[1]))):
                add([(u, low + side, h) for h, side in tri], (2 * end - 1, 0, 0))

    def extrude_x(self, outline, x0, x1, paint):
        """An outline of (y, z) points, counter-clockwise seen from +x (it may be hollow-sided, like a stair's), pushed from x0 to x1."""
        n = len(outline)
        lo = self._verts([(x0, y, z) for y, z in outline])
        hi = self._verts([(x1, y, z) for y, z in outline])
        self._face(range(hi, hi + n), paint)
        self._face(range(lo + n - 1, lo - 1, -1), paint)
        for k in range(n):
            m = (k + 1) % n
            self._face((lo + k, lo + m, hi + m, hi + k), paint)

    def loft_rings(self, colour, rings, cap=True, loop=False):
        """Rings of equal length joined side by side (what shapes.tube and shapes.hinge_barrel call on a Prop)."""
        n = len(rings[0])
        starts = [self._verts(ring) for ring in rings]
        for a, b in zip(starts, starts[1:] + starts[:1] if loop else starts[1:]):
            for k in range(n):
                m = (k + 1) % n
                self._face((a + k, a + m, b + m, b + k), colour)
        if cap:
            self._face(range(starts[0] + n - 1, starts[0] - 1, -1), colour)
            self._face(range(starts[-1], starts[-1] + n), colour)

    def closed_loft(self, rings, colour, loop=False):
        """A solid through the rings (equal length), turned outward whichever way round they were given; `loop` joins the last ring to the first
        (a frame) instead of capping the ends."""
        first = len(self.faces)
        self.loft_rings(colour, rings, cap=not loop, loop=loop)
        volume = 0.0
        for face in self.faces[first:]:
            a = Vector(self.verts[face[0]])
            for i in range(1, len(face) - 1):
                volume += a.dot(Vector(self.verts[face[i]]).cross(Vector(self.verts[face[i + 1]])))
        if volume < 0:
            self.faces[first:] = [face[::-1] for face in self.faces[first:]]

    def cell(self, x, y, z, top, side, lights=(), colours=None):
        """A slab whose underside is the ceiling below, with `lights` (x, y centres) as flat panels with a thin border coloured in that face."""
        x0, x1 = x
        y0, y1 = y
        z0, z1 = z
        low = self._verts([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)])
        high = self._verts([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        self._face(range(high, high + 4), top)
        for k in range(4):
            m = (k + 1) % 4
            self._face((low + k, low + m, high + m, high + k), side)
        holes = [self._light(cx, cy, z0, colours) for cx, cy in lights]
        if not holes:
            self._face((low + 3, low + 2, low + 1, low), side)
            return
        loops = [list(range(low, low + 4))] + holes
        flat = [v for loop in loops for v in loop]
        shapes = [[Vector(self.verts[v]) for v in loop] for loop in loops]
        for tri in tessellate_polygon(shapes):
            a, b, c = (flat[t] for t in tri)
            pa, pb, pc = (self.verts[v] for v in (a, b, c))
            if (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0]) > 0:
                b, c = c, b                                           # turned to face down
            self._face((a, b, c), side)

    def _light(self, cx, cy, z, colours):
        """A light panel and its border in the plane z, facing down; returns the outer ring's vertices (the hole in the ceiling)."""
        def ring(w, d):
            return self._verts([(cx - w, cy - d, z), (cx + w, cy - d, z), (cx + w, cy + d, z), (cx - w, cy + d, z)])
        w, d = LIGHT_SIZE[0] / 2, LIGHT_SIZE[1] / 2
        outer = ring(w, d)
        inner = ring(w - LIGHT_EDGE, d - LIGHT_EDGE)
        for k in range(4):
            m = (k + 1) % 4
            self._face((outer + k, inner + k, inner + m, outer + m), colours[HARDWARE])
        self._face((inner + 3, inner + 2, inner + 1, inner), colours["lamp"])
        return list(range(outer, outer + 4))


def _zip(low, high):
    """Triangles [(place, side)] that fill the strip between the places cut along one long edge and those along the other."""
    i = j = 0
    while i < len(low) - 1 or j < len(high) - 1:
        if j >= len(high) - 1 or (i < len(low) - 1 and low[i + 1] <= high[j + 1]):
            yield (low[i], 0), (low[i + 1], 0), (high[j], 1)
            i += 1
        else:
            yield (low[i], 0), (high[j + 1], 1), (high[j], 1)
            j += 1


class Local:
    """A door's or window's own axes: a runs along it, b out of its wall (towards where it opens), z up from `floor`."""

    def __init__(self, origin, du, dv, floor=0.0, width=LEAF_W, height=LEAF_H):
        self.origin, self.du, self.dv, self.floor, self.width, self.height = origin, du, dv, floor, width, height

    def point(self, a, b):
        return (self.origin[0] + self.du[0] * a + self.dv[0] * b, self.origin[1] + self.du[1] * a + self.dv[1] * b)

    def box(self, solids, a, b, z, colour, faces=None):
        """A box in local ranges. `faces` colours the two faces across b (the ones a person sees) differently."""
        (x0, y0), (x1, y1) = self.point(a[0], b[0]), self.point(a[1], b[1])
        paint = colour
        if faces is not None:
            def paint(n, _centre):
                return faces if abs(n[0] * self.dv[0] + n[1] * self.dv[1]) > 0.5 else colour
        solids.box(tuple(sorted((x0, x1))), tuple(sorted((y0, y1))), (self.floor + z[0], self.floor + z[1]), paint)

    def at(self, a, b, z):
        return (*self.point(a, b), self.floor + z)

    def ring(self, solids, outer, hole, b, colour):
        """A flat frame (one closed solid): the rectangle outer = (a0, a1, z0, z1) with the hole (a0, a1, z0, z1) through it, over b."""
        def corners(rect, depth):
            a0, a1, z0, z1 = rect
            return [self.at(a0, depth, z0), self.at(a1, depth, z0), self.at(a1, depth, z1), self.at(a0, depth, z1)]
        sides = [corners(outer, b[0]), corners(outer, b[1]), corners(hole, b[1]), corners(hole, b[0])]
        solids.closed_loft(sides, colour, loop=True)


# ===== Hinged doors =====================================================================================================
def hinges(body, leaf, loc, colours):
    """Two barrel hinges on the axis (a=0, b=0): a knuckle on the frame and one on the leaf, end to end."""
    x, y = loc.point(0.0, 0.0)
    for z in (0.25, 1.75):
        ends = (x, y, loc.floor + z), (x, y, loc.floor + z + 0.12)
        hinge_barrel(body, colours[HARDWARE], *ends, KNUCKLE, False, knuckles=2, n=3)
        hinge_barrel(leaf, colours[HARDWARE], *ends, KNUCKLE, True, knuckles=2, n=3)


def door_frame(body, loc, clear, wall_t, colours, lining=LINING):
    """A pressed steel frame round an opening `clear` wide: it lines the wall's whole thickness and its stop stands behind the shut leaf."""
    face = -KNUCKLE
    back, lip = face - wall_t, face - LEAF_T - STOP_NEAR
    head = loc.height + HEAD_GAP
    section = ((lining, back), (lining, face), (0.0, face), (0.0, lip), (-STOP, lip), (-STOP, back))     # (out from the opening, b)
    rings = [[loc.at(a(n), b, z(n)) for n, b in section] for a, z in (
        (lambda n: -n, lambda n: 0.0), (lambda n: -n, lambda n: head + n),
        (lambda n: clear + n, lambda n: head + n), (lambda n: clear + n, lambda n: 0.0))]
    body.closed_loft(rings, colours[FRAME])


def _span(loc):
    """The leaf in its own axes: (a range, b range, z range)."""
    return (GAP, GAP + loc.width), (-KNUCKLE - LEAF_T, -KNUCKLE), (UNDER, UNDER + loc.height)


def button_plate(body, loc, a, b, z, front, colours):
    """A metal call plate over a x b x z in the local axes of `loc`, with two dark buttons one over the other as colour in the face that looks
    along `front`, a unit vector of the plan."""
    (x0, y0), (x1, y1) = loc.point(a[0], b[0]), loc.point(a[1], b[1])
    x, y, high = tuple(sorted((x0, x1))), tuple(sorted((y0, y1))), (loc.floor + z[0], loc.floor + z[1])
    wide = 1 if front[0] else 0                                                 # the plan axis that runs across the face
    middle = sum((x, y)[wide]) / 2
    buttons = [(high[0] + (high[1] - high[0]) * f - 0.02, high[0] + (high[1] - high[0]) * f + 0.02) for f in (0.33, 0.67)]

    def paint(normal, centre):
        seen = normal[0] * front[0] + normal[1] * front[1] > 0.5
        if seen and abs(centre[wide] - middle) < 0.02 and any(low < centre[2] < top for low, top in buttons):
            return colours[FRAME]
        return colours[HARDWARE]

    cuts = [(), (), [h for pair in buttons for h in pair]]
    cuts[wide] = (middle - 0.02, middle + 0.02)
    body.box(x, y, high, paint, cuts=cuts)


def lever(leaf, loc, colours):
    """A handle through the leaf near the latch side, standing out on both faces."""
    _, (back, front), _ = _span(loc)
    loc.box(leaf, (loc.width - 0.165, loc.width - 0.045), (back - 0.05, front + 0.05), (1.0, 1.035), colours[HARDWARE])


def _pane_leaf(leaf, loc, colour, pane, colours):
    """A leaf round a pane (a0, a1, z0, z1): a kick plate of another colour, the leaf above it with a hole, a closed pane lapped into it."""
    a, b, z = _span(loc)
    a0, a1, z0, z1 = pane
    loc.box(leaf, a, b, (z[0], 0.25), colour, faces=colours[HARDWARE])
    loc.ring(leaf, (a[0], a[1], 0.25, z[1]), pane, b, colour)
    mid = (b[0] + b[1]) / 2
    loc.box(leaf, (a0 - 0.008, a1 + 0.008), (mid - 0.004, mid + 0.004), (z0 - 0.008, z1 + 0.008), colours[GLASS])
    return mid


def room_leaf(leaf, loc, colours):
    """A wood door with a narrow upright pane beside the latch."""
    _pane_leaf(leaf, loc, colours["door"], (loc.width - 0.315, loc.width - 0.195, 1.05, 1.90), colours)
    lever(leaf, loc, colours)


def solid_leaf(leaf, loc, colours):
    """A plain wood door (toilets, cupboards)."""
    a, b, z = _span(loc)
    loc.box(leaf, a, b, (z[0], 0.25), colours["door"], faces=colours[HARDWARE])
    loc.box(leaf, a, b, (0.25, z[1]), colours["door"])
    lever(leaf, loc, colours)


def narrow_leaf(leaf, loc, colours):
    """The narrow second leaf of a wide doorway, held by a flush bolt. Its meeting edge is rebated: a short leaf's far corner swings out past
    its own width."""
    a, (back, front), z = _span(loc)
    middle = (back + front) / 2
    for b, reach in (((back, middle), a[1] - 0.004), ((middle, front), a[1])):
        loc.box(leaf, (a[0], reach), b, (z[0], 0.25), colours["door"], faces=colours[HARDWARE])
        loc.box(leaf, (a[0], reach), b, (0.25, z[1]), colours["door"])
    loc.box(leaf, (a[1] - 0.055, a[1] - 0.025), (back - 0.004, front + 0.004), (1.7, 1.9), colours[HARDWARE])


def stair_leaf(leaf, loc, colours):
    """A steel fire door with a wired pane: thin wires across the glass."""
    mid = _pane_leaf(leaf, loc, colours["steel_door"], (0.30, 0.62, 1.05, 1.85), colours)
    loc.box(leaf, (0.298, 0.622), (mid - 0.006, mid + 0.006), (1.45, 1.456), colours[FRAME])
    loc.box(leaf, (0.457, 0.463), (mid - 0.0075, mid + 0.0075), (1.048, 1.852), colours[FRAME])
    lever(leaf, loc, colours)


def exit_leaf(leaf, loc, colours):
    """A steel exit door: a narrow pane, a push bar inside and a pull outside."""
    _pane_leaf(leaf, loc, colours["exit_door"], (0.62, 0.74, 1.15, 1.85), colours)
    _, (back, front), _ = _span(loc)
    loc.box(leaf, (0.10, 0.82), (back - 0.052, back - 0.028), (0.98, 1.05), colours[HARDWARE])
    for a in (0.12, 0.76):
        loc.box(leaf, (a, a + 0.04), (back - 0.028, back), (0.99, 1.04), colours[HARDWARE])
    loc.box(leaf, (0.80, 0.84), (front, front + 0.045), (0.92, 1.18), colours[HARDWARE])


def glass_leaf(leaf, loc, colours):
    """An entrance door: a metal frame round one tall pane, a bar handle on both faces."""
    a, b, z = _span(loc)
    loc.ring(leaf, (a[0], a[1], z[0], z[1]), (a[0] + 0.09, a[1] - 0.09, 0.26, z[1] - 0.09), b, colours[FRAME])
    mid = (b[0] + b[1]) / 2
    loc.box(leaf, (a[0] + 0.08, a[1] - 0.08), (mid - 0.005, mid + 0.005), (0.25, z[1] - 0.08), colours[GLASS])
    for face, way in ((b[1], 1), (b[0], -1)):
        loc.box(leaf, (0.80, 0.835), sorted((face + way * 0.035, face + way * 0.06)), (0.85, 1.35), colours[HARDWARE])
        loc.box(leaf, (0.805, 0.83), sorted((face, face + way * 0.035)), (1.08, 1.12), colours[HARDWARE])


LEAVES = {"narrow": narrow_leaf, "room": room_leaf, "solid": solid_leaf, "stair": stair_leaf, "exit": exit_leaf, "glass": glass_leaf}


# ===== Windows ==========================================================================================================
def grid_window(body, loc, size, depth, colours, spec):
    """A closed window filling an opening size = (width, height), from a=0 and z=0 of `loc`; b=0 is the wall's outer face, negative inwards,
    and the frame stands `depth` in: a metal frame, upright mullions, a transom bar and a thin pane lapped into them."""
    width, height = size
    f = spec["frame"]
    b = (-depth - f, -depth)
    frame = colours[FRAME]
    loc.ring(body, (0.0, width, 0.0, height), (f, width - f, f, height - f), b, frame)
    mid = -depth - f / 2
    loc.box(body, (f - 0.015, width - f + 0.015), (mid - 0.004, mid + 0.004), (f - 0.015, height - f + 0.015), colours[GLASS])
    lights = max(1, round(width / spec["light"]))
    for k in range(1, lights):
        a = width * k / lights
        loc.box(body, (a - f / 2.4, a + f / 2.4), (mid - 0.022, mid + 0.022), (f - 0.005, height - f + 0.005), frame)
    if height > spec["transom_over"] and width > spec["transom_wider"]:
        z = height * spec["transom"]
        loc.box(body, (f - 0.005, width - f + 0.005), (mid - 0.019, mid + 0.019), (z, z + f * 0.7), frame)


def window_sill(body, loc, width, reach, colours):
    """The stone under an outside window, standing proud of the wall face (b=0)."""
    loc.box(body, (-0.06, width + 0.06), (-reach, 0.07), (-0.07, 0.012), colours[TRIM])


WINDOWS = {"grid": grid_window}


# ===== Entrance =========================================================================================================
def portal_entrance(body, upper, leaves, loc, spec, colours):
    """Glass double doors with side lights and a transom in a projecting portal with a flat canopy.

    loc: a runs along the wall from the opening's middle, b outwards from the wall's outer face, z from the floor. `body` takes what is under the
    ceiling, `upper` (None when there is no storey above) what is over it; `leaves` are the two soups of the door leaves, the first hinged at -a.
    Returns the hinge pivots as (local axes, sense of turn) for the two leaves."""
    half = spec["opening"] / 2
    wall_t, top = spec["wall"], spec["height"]
    clear = 2 * LEAF_W + 3 * GAP
    door = clear / 2
    frame = colours[FRAME]
    pivots = []
    for k, way in enumerate((1, -1)):
        pivot = Local(loc.point(-way * door, KNUCKLE), (way * loc.du[0], way * loc.du[1]), loc.dv, loc.floor)
        glass_leaf(leaves[k], pivot, colours)
        hinges(body, leaves[k], pivot, colours)
        _side_light(body, loc, (-half, -door - 0.06) if way > 0 else (door + 0.06, half), wall_t, colours)
        pivots.append(pivot)
    over = LEAF_H + HEAD_GAP
    door_frame(body, Local(loc.point(-door, KNUCKLE), loc.du, loc.dv, loc.floor), clear, wall_t, colours, lining=0.06)
    for a in ((-half, -half + 0.05), (half - 0.05, half)):
        loc.box(body, a, (-wall_t, 0.0), (over + 0.06, top), frame)
    loc.box(body, (-half + 0.05, half - 0.05), (-wall_t, 0.0), (top - 0.05, top), frame)
    for a in (-door - 0.03, 0.0, door + 0.03):
        loc.box(body, (a - 0.025, a + 0.025), (-wall_t / 2 - 0.035, -wall_t / 2 + 0.035), (over + 0.06, top - 0.05), frame)
    loc.box(body, (-half + 0.04, half - 0.04), (-wall_t / 2 - 0.005, -wall_t / 2 + 0.005), (over + 0.05, top - 0.04), colours[GLASS])
    _portal_frame(body, upper, loc, spec, colours)
    return pivots


def _side_light(body, loc, side, wall_t, colours):
    """A fixed pane beside the doors, from the wall's opening to the door post: a jamb against the brick, a low panel, the glass."""
    a0, a1 = side
    b = (-wall_t / 2 - 0.032, -wall_t / 2 + 0.032)          # a little inside the faces of the door posts it laps into
    loc.box(body, (a0, a0 + 0.05) if a0 < 0 else (a1 - 0.05, a1), (-wall_t, 0.0), (0.0, LEAF_H + HEAD_GAP + 0.06), colours[FRAME])
    a = (a0 + 0.05, a1) if a0 < 0 else (a0, a1 - 0.05)          # from the jamb to the door frame
    loc.box(body, a, b, (0.0, 0.3), colours[FRAME])
    loc.box(body, (a[0] - 0.01, a[1] + 0.01), (-wall_t / 2 - 0.005, -wall_t / 2 + 0.005), (0.29, LEAF_H + 0.01), colours[GLASS])
    loc.box(body, a, b, (LEAF_H + HEAD_GAP, LEAF_H + HEAD_GAP + 0.06), colours[FRAME])


def _portal_frame(body, upper, loc, spec, colours):
    """The pale surround and the canopy: two piers and a head, cut at the ceiling like the walls."""
    half, pier, reach = spec["opening"] / 2, spec["pier"], spec["reach"]
    trim = colours[TRIM]
    cut = spec["ceiling"]
    for a in ((-half - pier, -half), (half, half + pier)):
        loc.box(body, a, (0.0, reach), (-loc.floor - SUNK, spec["canopy"][0]), trim)  # the canopy sits on them, up to the cut
    c0, c1 = spec["canopy"]
    out = spec["canopy_reach"]
    loc.box(body, (-half - pier - 0.15, half + pier + 0.15), (0.0, out), (c0, c1), trim)
    loc.box(body, (-half - pier - 0.17, half + pier + 0.17), (out - 0.02, out + 0.02), (c0 + 0.03, c1 + 0.02), colours[FRAME])
    if upper is None:
        return
    top = spec["top"]
    loc.box(upper, (-half - pier, half + pier), (0.0, reach), (cut, top), trim)          # one block: the name stone, closed up to its cap
    loc.box(upper, (-half - pier - 0.07, half + pier + 0.07), (0.0, reach + 0.07), (top, top + 0.12), trim)


ENTRANCES = {"portal": portal_entrance}


# ===== Stairs ===========================================================================================================
RISER = 0.165
TREAD = 0.28
RISERS = 12                  # a flight
WAIST = 0.232                # the underside's depth below the inner corners of the steps, measured upright
LANDING_T = 0.397
STEP_SIZE = (RISER, TREAD)
SLOPE = RISER / TREAD
RUN = (RISERS - 1) * TREAD
RAIL_H = 0.92
GUARD_H = 1.07
BAR = 0.045
BALUSTER = 0.016
SPACING = 0.124              # between the middles of balusters: openings under 0.11
LOW_RAIL = 0.06              # the bottom rail's top over the floor or the nosing line
EXTEND = 0.3                 # a wall rail runs on level this far past a flight


def run_of(risers, tread=TREAD):
    """The length of a flight from its first riser to its last."""
    return (risers - 1) * tread


def flight_outline(y0, z0, way, risers=RISERS, step=STEP_SIZE):
    """The (y, z) outline of a flight: it starts at y0 on the floor z0 and climbs towards +y (way 1) or -y (way -1)."""
    riser, tread = step
    run, slope = run_of(risers, tread), riser / tread
    steps = [(0.0, 0.0)]
    for k in range(risers - 1):
        steps += [(k * tread, (k + 1) * riser), ((k + 1) * tread, (k + 1) * riser)]
    steps += [(run, run * slope - WAIST), (WAIST / slope, 0.0)]          # the last riser is the face of the landing or floor it reaches
    pts = [(y0 + way * d, z0 + h) for d, h in steps]
    return pts[::-1] if way > 0 else pts


def sloped_bar(solids, x, y0, z0, way, height, colour, run=RUN, step=STEP_SIZE):
    """A square bar along a flight's nosing line, `height` above it, from the first nosing to the last."""
    def nosing(d):
        return z0 + step[0] + d * step[0] / step[1] + height
    pts = [(y0, nosing(0.0) - BAR), (y0 + way * run, nosing(run) - BAR), (y0 + way * run, nosing(run)), (y0, nosing(0.0))]
    solids.extrude_x(pts if way > 0 else pts[::-1], x - BAR / 2, x + BAR / 2, colour)


def _spread(a, b, step):
    """Places from a to b, ends included, no further apart than `step`."""
    n = max(1, math.ceil((b - a) / step))
    return [a + (b - a) * k / n for k in range(n + 1)]


def _upright(solids, x, y, z, colour, size=BALUSTER):
    solids.box((x - size / 2, x + size / 2), (y - size / 2, y + size / 2), z, colour)


def wall_rail(solids, x_wall, inward, flight, colours, run=RUN, step=STEP_SIZE):
    """One handrail on a wall: along the flight, level for EXTEND past both its ends, on brackets with a plate on the wall."""
    y0, z0, way = flight
    rail = colours[RAIL]
    riser, slope = step[0], step[0] / step[1]
    low, high = z0 + riser + RAIL_H, z0 + riser + run * slope + RAIL_H
    pts = [(-EXTEND, low - BAR), (0.0, low - BAR), (run, high - BAR), (run + EXTEND, high - BAR),
           (run + EXTEND, high), (run, high), (0.0, low), (-EXTEND, low)]
    pts = [(y0 + way * d, z) for d, z in pts]
    wx = x_wall + inward * 0.075
    solids.extrude_x(pts if way > 0 else pts[::-1], wx - BAR / 2, wx + BAR / 2, rail)
    for d in (0.15 - EXTEND, run / 3, 2 * run / 3, run + EXTEND - 0.15):
        z = low + min(max(d, 0.0), run) * slope - BAR
        y = y0 + way * d
        solids.box(tuple(sorted((x_wall, x_wall + inward * 0.012))), (y - 0.04, y + 0.04), (z - 0.11, z - 0.01), rail)
        solids.box(tuple(sorted((x_wall + inward * 0.012, wx + inward * 0.012))), (y - 0.014, y + 0.014), (z - 0.07, z + 0.004), rail)


def stair_rails(solids, x_wall, x_well, inward, flight, colours, risers=RISERS, step=STEP_SIZE):
    """One flight's rails: a handrail on the wall, and at the well a guard (bottom rail, balusters, top rail, posts) with a handrail on it.
    inward is +1 when the flight's middle is towards +x of the wall; flight is (y0, z0, way)."""
    y0, z0, way = flight
    riser, tread = step
    rail, run = colours[RAIL], run_of(risers, tread)
    wall_rail(solids, x_wall, inward, flight, colours, run, step)
    sx = x_well - inward * 0.04
    hand = sx - inward * 0.055
    sloped_bar(solids, hand, y0, z0, way, RAIL_H, rail, run, step)
    for height in (LOW_RAIL, GUARD_H):
        sloped_bar(solids, sx, y0, z0, way, height, rail, run, step)
    for d in _spread(0.02, run - 0.02, SPACING):
        line = z0 + riser + d * riser / tread
        _upright(solids, sx, y0 + way * d, (line + LOW_RAIL - 0.03, line + GUARD_H - 0.027), rail)
    for d in (0.14, run / 2, run - 0.14):
        line = z0 + riser + d * riser / tread
        y = y0 + way * d
        _upright(solids, sx, y, (z0 + min(int(d / tread) + 1, risers - 1) * riser, line + GUARD_H - 0.02), rail, 0.03)
        solids.box(tuple(sorted((sx, hand))), (y - 0.012, y + 0.012), (line + RAIL_H - BAR - 0.02, line + RAIL_H - 0.02), rail)


def level_guard(solids, x0, x1, y, z, colours):
    """A guard along y from x0 to x1 on the floor z: bottom rail, balusters, top rail."""
    rail = colours[RAIL]
    for height in (LOW_RAIL, GUARD_H):
        solids.box((x0, x1), (y - 0.02, y + 0.02), (z + height - BAR, z + height), rail)
    for x in _spread(x0 + 0.05, x1 - 0.05, SPACING) if x1 - x0 > 0.2 else ((x0 + x1) / 2,):
        _upright(solids, x, y, (z + LOW_RAIL - 0.02, z + GUARD_H - 0.027), rail)


def panel_guard(solids, x_wall, x_well, inward, flight, colours, risers=RISERS, step=STEP_SIZE):
    """One flight's rails with a solid panel at the well instead of balusters: a fire stair's, and far fewer faces. As stair_rails."""
    y0, z0, way = flight
    run = run_of(risers, step[1])
    wall_rail(solids, x_wall, inward, flight, colours, run, step)
    sx = x_well - inward * 0.04

    def nosing(d, height):
        return z0 + step[0] + d * step[0] / step[1] + height

    pts = [(y0, nosing(0.0, -0.1)), (y0 + way * run, nosing(run, -0.1)), (y0 + way * run, nosing(run, GUARD_H)), (y0, nosing(0.0, GUARD_H))]
    solids.extrude_x(pts if way > 0 else pts[::-1], sx - 0.02, sx + 0.02, colours["stair_guard"])


def panel_level(solids, x0, x1, y, z, colours):
    """A solid level guard along y from x0 to x1 on the floor z."""
    solids.box((x0, x1), (y - 0.02, y + 0.02), (z, z + GUARD_H), colours["stair_guard"])


def stair(solids, upper, x0, x1, y0, z0, back, width, colours, risers=RISERS, solid=False, step=STEP_SIZE):
    """A half-turn stair in the hall x0..x1: flight A up towards `back` from y0 on the floor z0, a half landing against the back wall and flight B
    back to y0, one storey up. Flight B and its rails go into `upper`, the soups of the storey it arrives at, so that they are hidden with it."""
    paint = colours["stair"]
    half = z0 + risers * step[0]
    run = run_of(risers, step[1])
    a1, b0 = x0 + width, x1 - width
    low, high = len(solids.faces), len(upper.faces)
    solids.extrude_x(flight_outline(y0, z0, 1, risers, step), x0, a1, paint)
    solids.box((x0, x1), (y0 + run, back), (half - LANDING_T, half), paint)
    upper.extrude_x(flight_outline(y0 + run, half, -1, risers, step), b0, x1, paint)
    riser = colours.get("stair_riser")
    if riser:                       # a style may set the risers and the side boards off from the treads
        _upright_faces(solids, low, riser)
        _upright_faces(upper, high, riser)
    rails = panel_guard if solid else stair_rails
    rails(solids, x0, a1, 1, (y0, z0, 1), colours, risers, step)
    rails(upper, x1, b0, -1, (y0 + run, half, -1), colours, risers, step)
    edge = y0 + run + 0.042
    (panel_level if solid else level_guard)(solids, a1 - 0.06, b0 + 0.06, edge, half, colours)
    for x in () if solid else (a1 - 0.04, b0 + 0.04):
        _upright(solids, x, edge, (half, half + GUARD_H - 0.02), colours[RAIL], 0.03)


def _upright_faces(solids, first, colour):
    """Paint the upright faces of what was added from face `first` on."""
    for i in range(first, len(solids.faces)):
        pts = [solids.verts[v] for v in solids.faces[i]]
        flat = sum((a[0] - b[0]) * (a[1] + b[1]) for a, b in zip(pts, pts[1:] + pts[:1]))      # twice the area seen from above
        total = [sum((a[j] - b[j]) * (a[k] + b[k]) for a, b in zip(pts, pts[1:] + pts[:1])) for j, k in ((1, 2), (2, 0))]
        if abs(flat) < 0.2 * (total[0] ** 2 + total[1] ** 2 + flat ** 2) ** 0.5:
            solids.colours[i] = colour


def guard(solids, x0, x1, y, z, colours, solid=False):
    """A guard across an open floor edge at y (the floor is at -y of it): a level guard between posts."""
    y -= 0.035
    if solid:
        panel_level(solids, x0 + 0.002, x1 - 0.002, y, z, colours)
        return
    level_guard(solids, x0 + 0.002, x1 - 0.002, y, z, colours)
    for x in _spread(x0 + 0.024, x1 - 0.024, 1.6):                   # inside the guard's ends by half a post: not into the wall
        _upright(solids, x, y, (z, z + GUARD_H - 0.02), colours[RAIL], 0.046)


# ===== Roof =============================================================================================================
def parapet_roof(roof, edges, deck, spec, colours):
    """A flat roof's parapet with its cap. edges: [(axis, line, (start, end), gaps)], the walls' centre lines that bound the roof; walls along x
    run over the corners, walls along y stop at their faces; `gaps` are stretches taken by something else (a stair house, a taller storey)."""
    half = spec["wall"] / 2
    top = deck + spec["height"]
    for axis, line, (a0, a1), gaps in edges:
        along_x = axis == "x"
        for a, b in stretches(a0, a1, gaps):
            _lay(roof, along_x, (a, b), (line - half, line + half), (deck, top), colours["wall"])
            out = spec["cap_out"]
            turn = 1 if along_x else -1                   # front and back run over the corners; the sides stop short of their caps
            ends = (a - turn * out if a == a0 else a, b + turn * out if b == a1 else b)
            _lay(roof, along_x, ends, (line - half - out, line + half + out), (top, top + 0.1), colours[TRIM])


def _lay(solids, along_x, along, across, z, colour):
    """A box whose length runs along x or y."""
    x, y = (along, across) if along_x else (across, along)
    solids.box(x, y, z, colour)


def stretches(lo, hi, gaps):
    """lo..hi with the gaps cut out."""
    out, at = [], lo
    for a, b in sorted(gaps):
        if a > at:
            out.append((at, min(a, hi)))
        at = max(at, b)
    if hi > at:
        out.append((at, hi))
    return out


ROOFS = {"parapet": parapet_roof}


def roof_unit(solids, x, y, deck, colours):
    """An air handling unit on a kerb: casing with louvres in its front face, two fan cowls on top and a duct down into the roof."""
    steel, dark = colours["unit"], colours[FRAME]
    solids.box((x - 1.1, x + 1.1), (y - 0.7, y + 0.7), (deck, deck + 0.25), colours["plinth"])

    def louvred(n, c):
        h = c[2] - deck
        return dark if n[1] < -0.5 and 0.45 < h < 1.05 and int((h - 0.45) / 0.1) % 2 == 0 else steel

    solids.box((x - 1.0, x + 1.0), (y - 0.6, y + 0.6), (deck + 0.25, deck + 1.25), louvred, cuts=((), (), [deck + 0.45 + 0.1 * k for k in range(7)]))
    for cx in (x - 0.5, x + 0.35):
        solids.box((cx - 0.3, cx + 0.3), (y - 0.3, y + 0.3), (deck + 1.25, deck + 1.33), dark)
    solids.box((x + 1.0, x + 1.3), (y - 0.25, y + 0.25), (deck + 0.55, deck + 1.05), steel)
    solids.box((x + 1.18, x + 1.5), (y - 0.24, y + 0.24), (deck, deck + 0.7), steel)
