"""How wide the rim round an iris shows, seen as the eye looks: from each point of the iris' outline outwards until something not of the rim's colour is in front."""
import math
import statistics
from pathlib import Path

from tests import glbrig
from tests.test_paw_slide import Skin, path_of
from tests.test_profile_and_stripes import swatches
from tools import paints

STEP = 0.0001                   # m
FAR = 0.02
WIDE = 0.003                    # m: wider than any rim; past this a black face is being measured


def _sub(a, b):
    return [p - q for p, q in zip(a, b)]


def _dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def _unit(a):
    return [p / math.sqrt(_dot(a, a)) for p in a]


def _hull(points):
    """The convex outline of flat points, anticlockwise."""
    def half(run):
        out = []
        for p in run:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) <= (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]):
                out.pop()
            out.append(p)
        return out[:-1]
    ordered = sorted(set(points))
    return half(ordered) + half(ordered[::-1])


def _facing(iris, middle):
    """The way an iris looks: that of its broadest flat part (the face of a disc, not its sides or back)."""
    faces = []
    for a, b, c in iris:
        u, v = _sub(b, a), _sub(c, a)
        across = [u[(k + 1) % 3] * v[(k + 2) % 3] - u[(k + 2) % 3] * v[(k + 1) % 3] for k in range(3)]
        if _dot(across, across) > 0 and _dot(across, _sub(a, middle)) > 0:
            faces.append((math.sqrt(_dot(across, across)), _unit(across)))
    return max(faces, key=lambda f: sum(area for area, n in faces if _dot(n, f[1]) > 0.996))[1]


class _Eye:
    """One iris, with the flat frame it is looked at in and the triangles round it."""

    def __init__(self, iris, around, middle):
        self.normal = _facing(iris, middle)
        self.side = _unit([self.normal[2], 0.0, -self.normal[0]])                  # y is up
        self.up = [self.normal[(k + 1) % 3] * self.side[(k + 2) % 3] - self.normal[(k + 2) % 3] * self.side[(k + 1) % 3] for k in range(3)]
        points = [p for t in iris for p in t]
        self.at = [sum(p[k] for p in points) / len(points) for k in range(3)]
        flat = [(_dot(_sub(p, self.at), self.side), _dot(_sub(p, self.at), self.up)) for p in points]
        self.outline = _hull(flat)
        reach = max(math.hypot(*q) for q in flat) + FAR
        self.around = [(t, ink) for t, ink in around if min(math.dist(p, self.at) for p in t) < reach]

    def rim_at(self, x, y):
        origin = [self.at[k] + self.side[k] * x + self.up[k] * y + self.normal[k] * 0.05 for k in range(3)]
        back = [-v for v in self.normal]
        hits = [(h, ink) for t, ink in self.around if (h := glbrig.hit(origin, back, t)) is not None]
        return bool(hits) and min(hits, key=lambda x: x[0])[1]

    def widths(self, per_side=5, above=True):
        out = []
        for a, b in zip(self.outline, self.outline[1:] + self.outline[:1]):
            length = math.dist(a, b)
            if length < 1e-4:
                continue
            nx, ny = (b[1] - a[1]) / length, (a[0] - b[0]) / length           # outwards: the outline runs anticlockwise
            for i in range(per_side):
                x, y = (a[k] + (b[k] - a[k]) * (i + 0.5) / per_side for k in (0, 1))
                if y > 0 and not above:
                    continue
                wide = 0
                while wide * STEP < WIDE and self.rim_at(x + nx * (wide + 0.5) * STEP, y + ny * (wide + 0.5) * STEP):
                    wide += 1
                out.append(wide * STEP)
        return out


def rims(name, iris, above=True, rim=("rubber", "black")):
    """{side: [rim widths round the outline]} for the two eyes of an animal whose iris is that palette colour. above=False leaves out the half under an eyelid;
    rim: the colours that count as the rim."""
    path = Path(path_of(name))
    names = [n for n, _ in paints.palette_entries()]
    skin = Skin(path)
    triangles = [([skin.vertices[i][0] for i in t], names[sw], skin.bone_of(skin.vertices[t[0]])) for t, sw in zip(skin.triangles, swatches(path))]
    head = [(t, colour in rim) for t, colour, bone in triangles if bone == "Head"]
    points = [p for t, _ in head for p in t]
    middle = [sum(p[k] for p in points) / len(points) for k in range(3)]
    out = {}
    for side in (1, -1):
        eye = _Eye([t for t, colour, bone in triangles if bone == "Head" and colour == iris and side * t[0][0] > 0], head, middle)
        out[side] = eye.widths(above=above)
    return out


def narrowest(widths):
    """(the narrowest width, the usual one)."""
    return min(widths), statistics.median(widths)
