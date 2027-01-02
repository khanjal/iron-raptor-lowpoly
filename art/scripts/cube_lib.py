"""Shapes shared by the workspace decor scripts (cube_chairs.py, cube_floor.py, cube_storage.py, cube_posters.py, cube_wall.py, cube_lights.py,
cube_season.py; docs/assets/briefs/workspace-decor.md): pictures cut into a flat face, block letters, star bases on casters, hung cords.

Front is -Y, metres. A wall piece has its back at y = 0 and everything else in front of it (y below 0).
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import bmesh
from decor_shapes import oval, prism, star, turned
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

SPAN = 1.4                       # from hook to hook of everything that hangs along a wall: it fits a 1.5 m partition
GROUND = 0.0002                  # how near a face lies to a painted plane to be part of it


# ---- pictures: colour cut into a flat face ------------------------------------------------------------------------------------------

class Prop(lib.Prop):
    """A prop that remembers the pictures drawn on its flat faces and cuts them in, all at once, when it is finished."""

    def __init__(self, name):
        super().__init__(name)
        self.planes = {}                        # (the part, axis, where the plane is) -> [(colour, outline, the picture's corners)], lowest first; axis -2: seen from below

    def finish(self, collection_name=None):
        for (role, axis, at), marks in self.planes.items():
            keep, self._cur = self._cur, self.groups.get(role)
            self._inlay(axis, at, marks)
            self._cur = keep
        return super().finish(collection_name)

    def _inlay(self, axis, at, marks):
        """Lay the outlines over the faces in one plane, later over earlier, and make those faces anew, each in the color that is on top."""
        facing = Vector((0, -1, 0)) if axis == 1 else Vector((0, 0, 1 if axis > 0 else -1))
        axis = abs(axis)
        sides = (0, 2) if axis == 1 else (0, 1)
        shapes = self._take_plane(axis, at, sides, facing)        # (colour, which outline bounds it, outline)
        ground = len(shapes)
        bounds = {}
        for colour, outline, corners in marks:
            if corners not in bounds:
                bounds[corners] = len(shapes)
                shapes.append((None, None, list(corners)))
            shapes.append((colour, bounds[corners], outline))
        corners, cells = _cells(shapes, ground)
        kept = {tuple(round(v, 5) for v in spot) for _, _, outline in shapes[:ground] for spot in outline}
        for colour, flat in _merged(corners, cells, kept):
            spots = []
            for corner in flat:
                spot = [0.0, 0.0, 0.0]
                spot[axis], spot[sides[0]], spot[sides[1]] = at, *corner
                spots.append(Vector(spot))
            self.poly(colour, spots, facing=facing)

    def _take_plane(self, axis, at, sides, facing):
        """Take the faces that lie in a plane out of the model: [(colour, None, outline)]."""
        shapes = []
        bodies = self._cur["parts"] if self._cur is not None else self.parts
        for colour, bm in bodies.items():
            bm.normal_update()
            flat = [f for f in bm.faces if f.normal.dot(facing) > 0.999 and all(abs(v.co[axis] - at) < GROUND for v in f.verts)]
            shapes += [(colour, None, [tuple(v.co[i] for i in sides) for v in f.verts]) for f in flat]
            bmesh.ops.delete(bm, geom=flat, context="FACES")
        return shapes


def _cells(shapes, ground):
    """Cut the plane along every outline: the corners, and [(colour on top, corner numbers)] for what lies on one of the first `ground` shapes."""
    points, loops = [], []
    for _, _, outline in shapes:
        loops.append(list(range(len(points), len(points) + len(outline))))
        points += [Vector(q) for q in lib.counter_clockwise([tuple(q) for q in outline])]
    corners, _, faces, _, _, covers = delaunay_2d_cdt(points, [], loops, 1, 1e-5, True)
    cells = []
    for face, over in zip(faces, covers):
        over = set(over)
        if min(over, default=ground) < ground:
            top = max(k for k in over if shapes[k][0] and (shapes[k][1] is None or shapes[k][1] in over))
            cells.append((shapes[top][0], face))
    return corners, cells


def _borders(cells):
    """The edges that have another colour, or nothing, on their other side: for each corner, the corners it is joined to."""
    colour_at = {(a, b): colour for colour, face in cells for a, b in zip(face, face[1:] + face[:1])}
    joined = {}
    for (a, b), colour in colour_at.items():
        if colour_at.get((b, a)) != colour:
            joined.setdefault(a, set()).add(b)
            joined.setdefault(b, set()).add(a)
    return joined


def _straighten(corners, joined, kept):
    """Take out every corner that only lies along a straight border, except those in `kept` (a neighbouring face has a corner there)."""
    for k in sorted(joined):
        if len(joined[k]) != 2 or tuple(round(v, 5) for v in corners[k]) in kept:
            continue
        a, b = joined[k]
        way = corners[b] - corners[a]
        if b in joined[a] or abs(way.cross(corners[k] - corners[a])) > 2e-6 * way.length:
            continue
        joined[a] = joined[a] - {k} | {b}
        joined[b] = joined[b] - {k} | {a}
        del joined[k]


def _holds(corners, face, spot):
    """Whether a counter-clockwise triangle holds a point."""
    return all((corners[b] - corners[a]).cross(spot - corners[a]) >= -1e-12 for a, b in zip(face, face[1:] + face[:1]))


def _merged(corners, cells, kept):
    """The same picture from as few triangles as its borders allow: [(colour, three corners)]."""
    joined = _borders(cells)
    _straighten(corners, joined, kept)
    number = {k: i for i, k in enumerate(joined)}
    edges = [(number[a], number[b]) for a, ends in joined.items() for b in ends if a < b]
    spots, _, faces, *_ = delaunay_2d_cdt([corners[k] for k in joined], edges, [], 0, 1e-6, False)
    out = []
    for face in faces:
        flat = [spots[k] for k in face]
        middle = sum(flat, Vector((0.0, 0.0))) / len(flat)
        colour = next((c for c, cell in cells if _holds(corners, cell, middle)), None)
        if colour:
            out.append((colour, flat))
    return out


class Picture:
    """A w x h picture in the plane y = face (or z = face, seen from above or from below, with view=(0, 0, 1) or (0, 0, -1)), centred on `centre`: what is drawn past
    its edge is cut off there. Shapes are in metres from the picture's middle, later ones over earlier ones, to the right as its viewer has it."""

    def __init__(self, p, w, h, face, centre=(0.0, 0.0), view=(0, -1, 0)):
        self.w, self.h, self.centre = w, h, centre
        self.corners = tuple((x + centre[0], z + centre[1]) for x, z in turned(0, 0, w, h))
        role = next((name for name, group in p.groups.items() if group is p._cur), None)
        level = 2 if view[2] > 0 else -2
        self.way = 1 if abs(view[1]) > 0.5 or view[2] > 0 else -1            # who looks from below has the model's left on the right
        self.marks = p.planes.setdefault((role, 1 if abs(view[1]) > 0.5 else level, face), [])

    def draw(self, colour, *shapes):
        """Fill each outline (it may be concave) with a colour."""
        cx, cz = self.centre
        self.marks += [(colour, [(self.way * x + cx, z + cz) for x, z in shape], self.corners) for shape in shapes]

    def fill(self, colour):
        self.draw(colour, turned(0, 0, self.w, self.h))

    def disc(self, colour, x, z, r, n=18):
        self.draw(colour, oval(x, z, r, r, n))

    def line(self, colour, points, wide):
        """A bent line: a straight bar for each stretch, each a little longer than it, so that the corners are filled."""
        self.draw(colour, *(bar(a, b, wide) for a, b in zip(points, points[1:])))

    def word(self, colour, text, x, z, height, weight=0.62):
        """A word in block capitals centred on (x, z)."""
        self.draw(colour, *word(text, x, z, height, weight))


def bar(a, b, wide, longer=0.5):
    """The corners of a straight stroke from a to b, its ends `longer` widths past them."""
    way = Vector((b[0] - a[0], b[1] - a[1])).normalized() * wide
    side = Vector((-way.y, way.x)) / 2
    start, end = Vector(a) - way * longer, Vector(b) + way * longer
    return [tuple(v) for v in (start + side, start - side, end - side, end + side)]


# each letter as strokes on a grid 2 wide and 4 high: x0, z0, x1, z1
_BOWL_TOP = ((0, 4, 1.7, 4), (2, 3.7, 2, 2.3), (1.7, 2, 0, 2))
FONT = {
    "A": ((0, 0, 0, 3.6), (0.3, 4, 1.7, 4), (2, 3.6, 2, 0), (0, 1.8, 2, 1.8)),
    "B": ((0, 0, 0, 4), *_BOWL_TOP, (2, 1.7, 2, 0.3), (1.7, 0, 0, 0)),
    "C": ((2, 4, 0, 4), (0, 4, 0, 0), (0, 0, 2, 0)),
    "D": ((0, 0, 0, 4), (0, 4, 1.5, 4), (2, 3.5, 2, 0.5), (1.5, 0, 0, 0), (1.5, 4, 2, 3.5), (1.5, 0, 2, 0.5)),
    "E": ((0, 0, 0, 4), (0, 4, 2, 4), (0, 2, 1.5, 2), (0, 0, 2, 0)),
    "F": ((0, 0, 0, 4), (0, 4, 2, 4), (0, 2, 1.5, 2)),
    "H": ((0, 0, 0, 4), (2, 0, 2, 4), (0, 2, 2, 2)),
    "I": ((1, 0, 1, 4),),
    "K": ((0, 0, 0, 4), (0.2, 1.8, 2, 4), (0.7, 2.3, 2, 0)),
    "M": ((0, 0, 0, 4), (0, 4, 1, 1.8), (1, 1.8, 2, 4), (2, 4, 2, 0)),
    "N": ((0, 0, 0, 4), (0, 4, 2, 0), (2, 0, 2, 4)),
    "O": ((0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 0), (2, 0, 0, 0)),
    "P": ((0, 0, 0, 4), *_BOWL_TOP),
    "R": ((0, 0, 0, 4), *_BOWL_TOP, (1, 2, 2, 0)),
    "S": ((2, 4, 0, 4), (0, 4, 0, 2), (0, 2, 2, 2), (2, 2, 2, 0), (2, 0, 0, 0)),
    "T": ((1, 0, 1, 4), (0, 4, 2, 4)),
    "U": ((0, 4, 0, 0), (0, 0, 2, 0), (2, 0, 2, 4)),
    "W": ((0, 4, 0, 0), (0, 0, 1, 2.2), (1, 2.2, 2, 0), (2, 0, 2, 4)),
    "Y": ((0, 4, 1, 2), (2, 4, 1, 2), (1, 2, 1, 0)),
    "5": ((2, 4, 0, 4), (0, 4, 0, 2.2), (0, 2.2, 2, 2.2), (2, 2.2, 2, 0), (2, 0, 0, 0)),
    " ": (),
}


def word(text, x, z, height, weight=0.62):
    """The strokes of a word centred on (x, z), each a four-cornered outline. weight: a stroke's width in quarters of the height."""
    unit = height / (4 + weight)
    pitch = unit * 3.5
    left = x - (pitch * (len(text) - 1) + unit * 2) / 2
    low = z - unit * 2
    strokes = []
    for i, letter in enumerate(text):
        for ax, az, bx, bz in FONT[letter]:
            at = left + i * pitch
            strokes.append(bar((at + ax * unit, low + az * unit), (at + bx * unit, low + bz * unit), unit * weight))
    return strokes


def sheet(p, colour, w, h, thick=0.002, back=0.0):
    """A sheet of paper or card flat on the wall; returns the plane its face lies in."""
    prism(p, colour, turned(0, 0, w, h), back - thick, back)
    return back - thick


def framed(p, w, h, frame, board, border=0.018, depth=0.022, sunk=0.008, glaze=None):
    """A square-edged frame round a board; returns the plane of the board's face. w and h are the outside of the frame."""
    outer, inner = turned(0, 0, w, h), turned(0, 0, w - 2 * border, h - 2 * border)
    lib.frame(p, frame, outer, inner, -depth, 0.0, bevel=min(0.002, border / 5), plane="y")
    face = sunk - depth
    prism(p, board, turned(0, 0, w - 2 * border + 0.004, h - 2 * border + 0.004), face, -0.001)
    if glaze:
        prism(p, glaze, turned(0, 0, w - 2 * border + 0.002, h - 2 * border + 0.002), face - 0.0045, face - 0.003)
    return face


def fat_star(p, colour, at, far, near, deep):
    """An upright five-pointed star: two low pyramids back to back, `deep` to each side of its outline."""
    points = star(at[0], at[2], far, near, 5, pi / 2)
    for s in (-1, 1):
        tip = Vector((at[0], at[1] + s * deep, at[2]))
        for a, b in zip(points, points[1:] + points[:1]):
            p.poly(colour, [Vector((a[0], at[1], a[1])), Vector((b[0], at[1], b[1])), tip], facing=(0, s, 0))


# ---- chairs on casters --------------------------------------------------------------------------------------------------------------

def caster(p, at, out, tyre, body, radius=0.030):
    """Two wheels side by side on an axle under a stem, trailing outwards along `out`; the tip it hangs from is at `at`."""
    way = Vector((out[0], out[1], 0))
    side = Vector((-way.y, way.x, 0))
    axle = Vector((at[0], at[1], radius))
    lib.sweep(p, body, [axle + Vector((0, 0, -0.004)), Vector(at)], 0.012, n=4)
    for s in (-1, 1):
        rim = []
        for off in (0.005, 0.024):
            middle = axle + side * s * off
            rim.append([middle + way * (radius * cos(pi * k / 4)) + Vector((0, 0, radius * sin(pi * k / 4))) for k in range(8)])
        lib.skin(p, tyre, rim)


def star_base(p, colour, tyre, hub, reach, arms=5, hub_z=0.13, tip_z=0.082, thick=0.026, first=-90.0):
    """A star of tapered arms round a hub, each tip on a caster."""
    for k in range(arms):
        a = radians(first + 360 / arms * k)
        out = (cos(a), sin(a))
        tip = (hub[0] + out[0] * reach, hub[1] + out[1] * reach, tip_z)
        middle = (hub[0] + out[0] * reach * 0.55, hub[1] + out[1] * reach * 0.55, hub_z * 0.45 + tip_z * 0.55 + 0.012)
        lib.sweep(p, colour, [(hub[0], hub[1], hub_z), middle, tip], [thick * 1.5, thick * 1.15, thick * 0.8], n=4)
        caster(p, (tip[0] - out[0] * 0.014, tip[1] - out[1] * 0.014, tip_z), out, tyre, colour)
    lib.pin(p, colour, hub, thick * 1.95, hub_z - 0.035, hub_z + 0.034, n=10)


def gas_lift(p, dark, bright, hub, z0, z1):
    """The telescope column: a dark sleeve and a bright rod up to the seat plate."""
    middle = z0 + (z1 - z0) * 0.55
    lib.pin(p, dark, hub, 0.027, z0, middle, n=10)
    lib.pin(p, bright, hub, 0.016, middle - 0.005, z1, n=8)


# ---- what hangs ---------------------------------------------------------------------------------------------------------------------

def hung(a, b, sag, steps):
    """Points of a cord hung from a to b, `sag` low in the middle."""
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / steps) - Vector((0, 0, sag * 4 * (i / steps) * (1 - i / steps))) for i in range(steps + 1)]


def along(points, t):
    """The point a share t along a cord of equal steps."""
    i = min(int(t * (len(points) - 1)), len(points) - 2)
    return points[i].lerp(points[i + 1], t * (len(points) - 1) - i)


def hook(p, colour, x, z=0.0, reach=0.02):
    """A wall hook: a round plate on the wall and a peg with a turned-up end, which the cord is tied round at y = -reach."""
    lib.lathe(p, colour, [(-0.004, 0.011), (0.0, 0.011)], centre=(x, z), axis="y", n=8)
    lib.sweep(p, colour, [(x, -0.002, z), (x, -reach - 0.004, z), (x, -reach - 0.008, z + 0.012)], 0.0032, n=5)
