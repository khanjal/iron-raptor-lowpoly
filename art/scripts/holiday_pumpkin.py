"""Carved and uncarved pumpkins, a pumpkin head for the field scarecrow and the scarecrow wearing it (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday_pumpkin.py
Front is -Y. The pumpkins stand on z = 0 and have the ribs of FD_Pumpkin_01. A carved one is a hollow shell: the face is cut through a
wall 18 mm thick, the lid is a part of its own that slides straight up, and a candle stands inside. The pumpkin head's origin is the
middle of its bottom opening: on FM_Scarecrow_01 it goes at HEAD_AT.
"""

from bisect import bisect_right
from contextlib import nullcontext
from math import cos, hypot, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import yard_props
from fresh_lib import Prop
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

PIECES, piece = lib.registry()

SKIN, FLESH, INSIDE, STEM = "food_orange", "dough", "glow_amber", "leaf_dark"
WAX, FLAME, SHADE = "cream", "glow_warm", "shadow"
GLOW = "Glow"
RIBS = 8
RIB = (0.86, 0.97, 1.0, 0.97)  # one rib from groove to groove: a pumpkin is eight of these round
HEAD_RIB = (0.88, 1.0)         # the pumpkin head has two steps to a rib, to stay light on the scarecrow
ARC = 0.14                     # m: the radius at which a face drawing's x is measured
# the outline of FD_Pumpkin_01, drawn a little taller, as (z, radius)
BODY = ((0.026, 0.035), (0.0, 0.085), (0.046, 0.135), (0.124, 0.150), (0.201, 0.132), (0.228, 0.108))
LID = ((0.228, 0.108), (0.244, 0.085), (0.247, 0.036), (0.230, 0.008))
WALL = 0.018
FLOOR_FADE = 0.046             # m: up to this height the inside is raised off the base
LID_GAP = 0.0001               # m: the lid's cut face sits this far above the body's
HEAD = ((0.0, 0.135), (0.035, 0.185), (0.095, 0.215), (0.165, 0.215), (0.23, 0.195), (0.262, 0.165), (0.285, 0.108), (0.315, 0.072))
HEAD_WALL = 0.022
HEAD_AT = (0.0, 0.0, 1.57)     # where the pumpkin head's origin goes on FM_Scarecrow_01


def _mirrored(outline):
    return [(-x, z) for x, z in outline]


_EYE = [(-0.076, 0.140), (-0.028, 0.140), (-0.052, 0.184)]
_NOSE = [(-0.016, 0.108), (0.016, 0.108), (0.0, 0.134)]
FRIENDLY = (
    _EYE, _mirrored(_EYE), _NOSE,
    [(-0.090, 0.100), (-0.050, 0.083), (-0.024, 0.080), (-0.024, 0.065), (-0.004, 0.065), (-0.004, 0.079), (0.048, 0.083),
     (0.090, 0.100), (0.064, 0.064), (0.036, 0.047), (0.028, 0.045), (0.028, 0.060), (0.008, 0.060), (0.008, 0.041), (-0.036, 0.047),
     (-0.064, 0.064)])
_SLANT = [(-0.090, 0.188), (-0.022, 0.150), (-0.040, 0.136), (-0.078, 0.148)]
SCARY = (
    _SLANT, _mirrored(_SLANT), [(-0.020, 0.128), (-0.006, 0.108), (-0.006, 0.128)], [(0.006, 0.128), (0.006, 0.108), (0.020, 0.128)],
    [(-0.104, 0.108), (-0.070, 0.078), (-0.052, 0.094), (-0.034, 0.070), (-0.016, 0.092), (0.0, 0.068), (0.016, 0.092),
     (0.034, 0.070), (0.052, 0.094), (0.070, 0.078), (0.104, 0.108), (0.072, 0.044), (0.052, 0.060), (0.034, 0.036), (0.016, 0.056),
     (0.0, 0.034), (-0.016, 0.056), (-0.034, 0.036), (-0.052, 0.060), (-0.072, 0.044)])
CROOKED = (
    [(-0.082, 0.156), (-0.066, 0.134), (-0.038, 0.136), (-0.024, 0.160), (-0.040, 0.184), (-0.068, 0.180)],
    [(0.036, 0.166), (0.058, 0.158), (0.066, 0.180), (0.044, 0.188)],
    [(-0.004, 0.110), (0.018, 0.120), (0.010, 0.140), (-0.012, 0.128)],
    [(-0.086, 0.062), (-0.052, 0.076), (-0.026, 0.066), (0.010, 0.088), (0.030, 0.076), (0.058, 0.102), (0.094, 0.108),
     (0.072, 0.074), (0.048, 0.076), (0.038, 0.054), (0.018, 0.060), (0.002, 0.042), (-0.018, 0.045), (-0.030, 0.038),
     (-0.064, 0.046)])
_HEAD_EYE = [(-0.100, 0.156), (-0.036, 0.150), (-0.064, 0.196)]
GRIN = (
    _HEAD_EYE, _mirrored(_HEAD_EYE), [(-0.018, 0.118), (0.018, 0.118), (0.0, 0.142)],
    [(-0.122, 0.116), (-0.072, 0.092), (-0.050, 0.104), (-0.030, 0.086), (0.0, 0.090), (0.014, 0.070), (0.034, 0.088),
     (0.072, 0.092), (0.122, 0.116), (0.090, 0.066), (0.050, 0.050), (0.030, 0.064), (0.012, 0.046), (-0.040, 0.048),
     (-0.052, 0.066), (-0.090, 0.062)])


class Shape:
    """A ribbed round form: the point at a turn (0 = the front, -Y) and a distance up its outline."""

    def __init__(self, outline, wall=0.0, lift=0.0, under=0.0, rib=RIB):
        self.rib, self.count = rib, RIBS * len(rib)
        self.points = list(outline)
        self.along = [0.0]
        for (z0, r0), (z1, r1) in zip(self.points, self.points[1:]):
            self.along.append(self.along[-1] + hypot(z1 - z0, r1 - r0))
        self.wall, self.lift, self.under = wall, lift, under

    def at(self, turn, v):
        """The point `v` metres up the outline. With a wall, the matching point of the inner face."""
        i = max(0, min(bisect_right(self.along, v) - 1, len(self.points) - 2))
        t = (v - self.along[i]) / (self.along[i + 1] - self.along[i])
        (z0, r0), (z1, r1) = self.points[i], self.points[i + 1]
        step = turn * self.count / (2 * pi) + self.count / 2
        k = int(step // 1)
        per = len(self.rib)
        first = k + per // 2 - self.count // 2
        rib = self.rib[first % per] * (1 - step + k) + self.rib[(first + 1) % per] * (step - k)
        radius = (r0 + (r1 - r0) * t) * rib - self.wall
        z = z0 + (z1 - z0) * t
        low = self.lift * max(0.0, 1.0 - z / FLOOR_FADE)           # the floor inside stays a wall's thickness above the base
        z = z + low - self.under * (v / self.along[-1]) ** 4
        return Vector((radius * sin(turn), -radius * cos(turn), z))

    def up(self, z):
        """The distance up the outline of a height on the part that only rises."""
        for i in range(1 if self.points[1][0] < self.points[0][0] else 0, len(self.points) - 1):
            z0, z1 = self.points[i][0], self.points[i + 1][0]
            if z0 <= z <= z1:
                return self.along[i] + (self.along[i + 1] - self.along[i]) * (z - z0) / (z1 - z0)
        return self.along[-1]


def _inside(point, outline):
    x, y = point
    hit = False
    for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            hit = not hit
    return hit


def _split(outline, step=0.02):
    """The outline with no side longer than `step`, so that a cut follows the curve of the skin."""
    out = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        a, b = Vector(a), Vector(b)
        parts = max(1, int((b - a).length / step + 0.999))
        out += [tuple(a.lerp(b, k / parts)) for k in range(parts)]
    return out


def _flat_mesh(shape, holes):
    """The unrolled skin (x round at ARC, y up the outline) as triangles that leave the holes open."""
    half = pi * ARC
    cuts = [_split([(x, shape.up(z)) for x, z in hole]) for hole in holes]
    steps = shape.count
    xs = [-half + 2 * half * k / steps for k in range(steps + 1)]
    verts = [Vector((x, v)) for v in shape.along for x in xs]
    wide = steps + 1
    edges = [(j * wide + i, j * wide + i + 1) for j in range(len(shape.along)) for i in range(steps)]
    edges += [(j * wide + i, (j + 1) * wide + i) for j in range(len(shape.along) - 1) for i in range(wide)]
    for cut in cuts:
        first = len(verts)
        verts += [Vector(q) for q in cut]
        edges += [(first + k, first + (k + 1) % len(cut)) for k in range(len(cut))]
    points, _, tris = delaunay_2d_cdt(verts, edges, [], 0, 1e-6)[:3]

    def kept(tri):
        middle = sum((points[i] for i in tri), Vector((0, 0))) / 3
        return not any(_inside(tuple(middle), cut) for cut in cuts)

    return points, [tri for tri in tris if kept(tri)]


def shell(p, outer, inner, holes, colours, lining_part=nullcontext):
    """A hollow wall between two shapes with the holes cut right through it. colours: (skin, inside, cut face). The top and bottom
    edges of the outline are left open with a cut face across the wall; close them with a cap where the real one is closed.
    lining_part() is a context the inside faces are added in, for a part of their own."""
    skin, lining, cut = colours
    points, tris = _flat_mesh(outer, holes)
    out = [outer.at(x / ARC, v) for x, v in points]
    ins = [inner.at(x / ARC, _matching(outer, inner, v)) for x, v in points]
    sides = set()
    for a, b, c in tris:
        hol.facet(p, skin, (out[a], out[b], out[c]))
        with lining_part():
            hol.facet(p, lining, (ins[c], ins[b], ins[a]))
        sides.update(((a, b), (b, c), (c, a)))
    seam = pi * ARC - 1e-5
    for a, b in sides:
        if (b, a) not in sides and not (abs(points[a].x) > seam and abs(points[b].x) > seam and points[a].x * points[b].x > 0):
            hol.facet(p, cut, (out[b], out[a], ins[a], ins[b]))


def _matching(outer, inner, v):
    """The distance up the inner outline that matches `v` on the outer one: the same segment, the same share of it."""
    i = max(0, min(bisect_right(outer.along, v + 1e-7) - 1, len(outer.along) - 2))
    t = (v - outer.along[i]) / (outer.along[i + 1] - outer.along[i])
    return min(inner.along[i] + (inner.along[i + 1] - inner.along[i]) * t, inner.along[-1])


def _loop(shape, v):
    return [shape.at(2 * pi * k / shape.count - pi, v) for k in range(shape.count)]


def _closed(p, colour, shape, top_centre=None, bottom_centre=None):
    """The whole skin of a shape, capped where a centre is given."""
    rows = [_loop(shape, v) for v in shape.along]
    hol.surface(p, rows, lambda _i, _j: colour)
    if top_centre is not None:
        hol.fan(p, colour, rows[-1], Vector((0, 0, top_centre)))
    if bottom_centre is not None:
        hol.fan(p, colour, rows[0], Vector((0, 0, bottom_centre)), flip=True)


def _stem(p, z, size=1.0):
    path = [(0, 0, z - 0.012), (0, 0, z + 0.022 * size), (0.016 * size, 0.004, z + 0.047 * size),
            (0.042 * size, 0.008, z + 0.052 * size)]
    lib.sweep(p, STEM, path, [0.028 * size, 0.018 * size, 0.015 * size, 0.014 * size], n=6)


def _lid(p):
    outer = Shape(LID)
    under = Shape([(z - 0.022 if z > 0.228 else z, r) for z, r in LID], wall=WALL)
    with p.part("Lid", pivot=(0, 0, LID[0][0]), kind="slide", axis="z", limit=0.2):
        low = [v + Vector((0, 0, LID_GAP)) for v in _loop(outer, 0.0)]
        rows = [low] + [_loop(outer, v) for v in outer.along[1:]]
        hol.surface(p, rows, lambda _i, _j: SKIN)
        hol.fan(p, SKIN, rows[-1], Vector((0, 0, LID[-1][0] - 0.004)))
        # the radius of the lid's underside is that of the body's inner edge, so the two cut faces meet
        below = [_loop(under, v) for v in under.along[:2]]
        below[0] = [Vector((v.x, v.y, low[j].z)) for j, v in enumerate(below[0])]
        hol.surface(p, below, lambda _i, _j: FLESH, flip=True)
        hol.fan(p, FLESH, below[-1], Vector((0, 0, 0.222)), flip=True)
        for j in range(outer.count):
            k = (j + 1) % outer.count
            hol.facet(p, FLESH, (low[k], low[j], below[0][j], below[0][k]))
        _stem(p, LID[-1][0] - 0.002)


def _glowing(p):
    """The part the viewer lights up: the inside of the wall and the flame."""
    return p.part(GLOW, pivot=(0, 0, 0), kind="lamp", limit=0)


def _candle(p, floor):
    lib.pin(p, WAX, (0, 0), 0.022, floor - 0.004, floor + 0.05)
    with _glowing(p):
        lib.tube(p, FLAME, "z", [(floor + 0.048, 0.003, 0.003, 0, 0), (floor + 0.062, 0.009, 0.009, 0, 0),
                                 (floor + 0.094, 0.001, 0.001, 0, 0)], n=6)
    p.emit("light", "Candle", pos=(0, 0, floor + 0.066), colour="warm", range=1.6, intensity=0.03, flicker=True, when="on",
           shape="point", part=GLOW, shine=hol.SHINE)


def _carved(name, face):
    p = Prop(name)
    outer, inner = Shape(BODY), Shape(BODY, wall=WALL, lift=0.018)
    shell(p, outer, inner, face, (SKIN, INSIDE, FLESH), lambda: _glowing(p))
    hol.fan(p, SKIN, _loop(outer, 0.0), Vector((0, 0, BODY[0][0])), flip=True)
    floor = inner.at(0, 0).z
    with _glowing(p):
        hol.fan(p, INSIDE, _loop(inner, 0.0), Vector((0, 0, floor)))
    _candle(p, floor)
    _lid(p)
    return p


@piece("PumpkinFriendly")
def friendly():
    return _carved("GD_Pumpkin_01", FRIENDLY)


@piece("PumpkinScary")
def scary():
    return _carved("GD_Pumpkin_02", SCARY)


@piece("PumpkinCrooked")
def crooked():
    return _carved("GD_Pumpkin_03", CROOKED)


@piece("PumpkinPlain")
def plain():
    p = Prop("GD_Pumpkin_04")
    _closed(p, SKIN, Shape(BODY + LID[1:]), top_centre=LID[-1][0] - 0.004, bottom_centre=BODY[0][0])
    _stem(p, LID[-1][0] - 0.002)
    return p


def pumpkin_head(p, at=(0.0, 0.0, 0.0)):
    """The head pulled over a sack head: a hollow shell open below, a dark sleeve inside so that the cut face shows black."""
    outer = Shape(HEAD, rib=HEAD_RIB)
    inner = Shape(HEAD, wall=HEAD_WALL, under=0.015, rib=HEAD_RIB)
    holder = Prop(p.name)
    shell(holder, outer, inner, GRIN, (SKIN, SHADE, FLESH))
    top = _loop(outer, outer.along[-1])
    hol.fan(holder, SKIN, top, Vector((0, 0, HEAD[-1][0] + 0.006)))
    hol.fan(holder, SHADE, _loop(inner, inner.along[-1]), Vector((0, 0, HEAD[-1][0] - 0.012)), flip=True)
    lib.lathe(holder, SHADE, ((0.04, 0.148), (0.17, 0.165), (0.25, 0.130), (0.25, 0.124), (0.17, 0.159), (0.04, 0.143)), n=12,
              wrap=True)
    _stem(holder, HEAD[-1][0] + 0.004, size=0.8)
    for colour, bm in holder.parts.items():
        for vert in bm.verts:
            vert.co += Vector(at)
        _take(p, colour, bm)


def _take(p, colour, bm):
    """Copy the faces of another Prop's mesh into p."""
    for face in bm.faces:
        hol.facet(p, colour, [v.co.copy() for v in face.verts])


@piece("PumpkinHead")
def head():
    p = Prop("GD_PumpkinHead_01")
    pumpkin_head(p)
    return p


@piece("ScarecrowPumpkin")
def scarecrow():
    p = yard_props.scarecrow()
    p.name = "FM_Scarecrow_02"
    p.slots.clear()
    pumpkin_head(p, HEAD_AT)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
