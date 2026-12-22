"""Coiled shells (moon snail, top shell, auger, nautilus): one generating curve, the outline of the opening, turns about an axis and grows by the
same factor each turn, so every whorl lies on the one before with no free tube between them. The covered part of a whorl stays inside the next.

Local frame: the apex at the origin with the axis up (+Z), the whorls running down it; the opening ends up at +X, facing -Y."""

from dataclasses import dataclass
from math import cos, pi, sin

from mathutils import Matrix

import sea_forms as F
import sea_shapes as S

V, TAU = S.V, 2 * pi

WALL = .86                                        # the mouth's inner outline, as a share of the outer one
ON_BODY = .55                                     # where the lip stands on the body, how far in from the edge its own colour starts
BACK_STEPS = 5                                    # sections of the hollow behind the mouth


@dataclass(frozen=True)
class Whorl:
    """curve: (distance from the axis, depth below the apex) round the last opening; grow: the factor per turn; thick: the curve's points at
    which the lip is thicker; back: how far in, in turns, the hollow goes. floor: the depth the whorls stop at, so that the last turn runs
    level and the base is flat; mouth: (share, r, d), the opening as the curve shrunk to that share towards (r, d); inner: the opening's own
    outline instead, a point for each of the curve's, so the lip between the two is as wide as drawn; roll: the angle by which the middle of the
    lip stands forward, which rounds it (`thick` then names the points where the lip stands on the body, so that only its part by the opening
    is lip coloured); settle: the last turns that no longer grow; sweep: how far round, in radians, the middle of the opening's edge
    bulges forward."""""

    curve: tuple
    grow: float
    turns: float
    steps: int
    thick: tuple = ()
    back: float = .4
    floor: float = 0.0
    mouth: tuple = ()
    inner: tuple = ()
    roll: float = 0.0
    settle: float = 0.0
    sweep: float = 0.0

    def point(self, t, k, shrink=1.0):
        """Point k of the curve at the angle t (0 at the opening, negative towards the apex), drawn towards the curve's middle by `shrink`."""
        n = len(self.curve)
        mid = [sum(p[axis] for p in self.curve) / n for axis in (0, 1)]
        r, d = (mid[axis] + (self.curve[k][axis] - mid[axis]) * shrink for axis in (0, 1))
        return self.place(t, r, d)

    def place(self, t, r, d):
        """The point of the shell that lies (r, d) on the curve's plane at the angle t."""
        size = self.grow ** (min(t, -self.settle * TAU) / TAU)
        widest = max(p[0] for p in self.curve)
        turn = t + self.sweep * max(0.0, 1 + t / (TAU / 4)) * sin(pi * min(r / widest, 1.0))
        here = V((r * cos(-turn), r * sin(-turn), -d)) * size
        if self.floor and here.z < -self.floor:
            here *= self.floor / -here.z                  # drawn up along its line to the apex, so the rim stays on the cone
        return here

    def ring(self, t, shrink=1.0):
        return [self.point(t, k, shrink * (.82 if k in self.thick and shrink < 1 else 1.0)) for k in range(len(self.curve))]

    def _outline(self):
        """The opening on the curve's plane: its own outline, or the curve shrunk towards the mouth's point."""
        if self.inner:
            return self.inner
        scale, r0, d0 = self.mouth
        deepest = self.floor * .95 if self.floor else float("inf")           # clear of the flat base
        return [(r0 + (r - r0) * scale, min(d0 + (d - d0) * scale, deepest)) for r, d in self.curve]

    def rim(self):
        """The ring that rounds the lip, between the edge and the opening and a little forward; none where the lip is flat."""
        if not self.roll:
            return []
        shares = [ON_BODY if k in self.thick else .5 for k in range(len(self.curve))]
        return [[self.place(self.roll, r + (a - r) * q, d + (b - d) * q) for (r, d), (a, b), q in zip(self.curve, self.inner, shares)]]

    def hollow(self, t, share):
        """A section of the inside: the wall's share of the curve, or of the mouth's outline."""
        if not (self.mouth or self.inner):
            return self.ring(t, WALL * share)
        lip = [self.place(t, r, d) for r, d in self._outline()]
        mid = sum(lip, V()) / len(lip)
        return [mid + (p - mid) * share for p in lip]


def _signed_volume(faces):
    total = 0.0
    for _, pts in faces:
        for b, c in zip(pts[1:], pts[2:]):
            total += pts[0].dot(b.cross(c))
    return total


def _split(poly, side):
    """A convex polygon of (u, v) cut where side() changes sign, side() being straight over it: (the part below, the part above)."""
    low, high = [], []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = side(p), side(q)
        if a <= 0:
            low.append(p)
        if a >= 0:
            high.append(p)
        if a * b < 0:
            t = a / (a - b)
            cut = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            low.append(cut)
            high.append(cut)
    return low, high


def _area(poly):
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2


def _cut_cell(i, k, bands):
    """The cell from section i to i + 1 and curve point k to k + 1, cut along the edges of the bands that cross it: [(inside a band, its (u, v))]."""
    rest, marked = [[(i + 1, k), (i + 1, k + 1), (i, k + 1), (i, k)]], []
    for band in bands:
        if k not in band or k + 1 not in band:
            continue
        (a0, b0), (a1, b1) = band[k], band[k + 1]
        pieces, rest = rest, []
        for poly in pieces:
            before, onward = _split(poly, lambda p: p[0] - a0 - (a1 - a0) * (p[1] - k))
            within, after = _split(onward, lambda p: p[0] - b0 - (b1 - b0) * (p[1] - k))
            rest += [part for part in (before, after) if _area(part) > 1e-6]
            if _area(within) > 1e-6:
                marked.append(within)
    return [(False, poly) for poly in rest] + [(True, poly) for poly in marked]


def _on_grid(outer, count, uv):
    """The point of the skin at (u, v): u sections back from the opening, v points round the curve, straight between them."""
    u, v = uv
    i, k = min(int(u), count - 1), int(v)
    n = len(outer[0])
    a, b = outer[count - i], outer[count - i - 1]
    near = a[k % n].lerp(a[(k + 1) % n], v - k)
    return near.lerp(b[k % n].lerp(b[(k + 1) % n], v - k), u - i)


def _lines(p, n):
    """The grid lines a (u, v) point lies on, each with the point's place along it: [(line, place)]."""
    u, v = p
    out = []
    if abs(v - round(v)) < 1e-7:
        out.append((("v", round(v) % n), u))
    if abs(u - round(u)) < 1e-7:
        out.append((("u", round(u)), v))
    return out


def _stitched(poly, on_line, n):
    """The polygon with every cut point of its neighbours that lies on one of its sides, so that the skin stays closed."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        out.append(p)
        ends = dict(_lines(q, n))
        for line, start in _lines(p, n):
            if line in ends:
                stop = ends[line]
                low, high = min(start, stop) + 1e-6, max(start, stop) - 1e-6
                between = sorted((t for t in on_line.get(line, ()) if low < t < high), reverse=start > stop)
                out += [(t, p[1]) if line[0] == "v" else (p[0], t) for t in between]
    return out


def _cells(faces, count, n, ground, bands):
    """[(the outside's face, its curve point, its pieces cut by the bands)] section by section, as F.skin_faces lays them after the apex."""
    out = []
    for q in range(count):
        for k in range(n):
            was = faces[n + q * n + k]
            out.append((was, k, _cut_cell(count - q - 1, k, bands if was[0] == ground else ())))
    return out


def _cut_points(cells, n):
    """{grid line: the places along it where a piece has a corner}."""
    found = {}
    for _, _, pieces in cells:
        for p in (p for _, poly in pieces for p in poly):
            for line, place in _lines(p, n):
                found.setdefault(line, set()).add(round(place, 9))
    return found


def _mark(faces, outer, count, marks):
    """Cut the marking's outline into the outside's faces. marks: (its colour, the ground it may cover, its bands). A band is {v: (a, b)}: it
    covers u from a to b at the curve point v, straight between the points; where a == b it ends in a point. a and b within a hair of a section
    are put on it, so that no sliver is cut off."""
    if not marks:
        return faces
    colour, ground, bands = marks
    bands = [{v: tuple(round(u) if abs(u - round(u)) < .12 else u for u in ends) for v, ends in band.items()} for band in bands]
    n = len(outer[0])
    cells = _cells(faces, count, n, ground, bands)
    on_line = _cut_points(cells, n)
    out = faces[:n]
    for was, _, pieces in cells:
        stitched = [(inside, _stitched(poly, on_line, n)) for inside, poly in pieces]
        if len(stitched) == 1 and len(stitched[0][1]) == 4 and not stitched[0][0]:
            out.append(was)
        else:
            out += [(colour if inside else was[0], [_on_grid(outer, count, uv) for uv in poly]) for inside, poly in stitched]
    return out + faces[n + count * n:]


def coil(spec, paint, lip, inside, marks=None):
    """The faces of a coiled shell. paint(i, k) colours the outside between points k and k + 1 of section i (counted back from the opening, 0 the
    last one); lip(k) colours the rim of the opening; inside is the hollow's colour; marks: see _mark."""
    count = int(round(spec.turns * spec.steps))
    outer = [spec.ring(TAU * (i - count) / spec.steps) for i in range(count + 1)]
    inner = [spec.hollow(-TAU * spec.back * i / BACK_STEPS, 1 - .5 * i / BACK_STEPS) for i in range(BACK_STEPS + 1)]

    rim = spec.rim()

    def colour(band, k):
        if band == 0:
            return paint(count, 0)
        if band <= count:
            return paint(count - band, k)
        if rim and band == count + 1 and k in spec.thick:
            return paint(0, k)
        return lip(k) if band <= count + 1 + len(rim) else inside

    top = 0.0 if spec.floor else min(d for _, d in spec.curve) * spec.grow ** -spec.turns * .93
    apex = V((0, 0, -top))                      # a flat-based cone runs to its true point
    deep = sum(inner[-1], V()) / len(inner[-1])
    faces = F.skin_faces(apex, outer + rim + inner, deep, colour)
    faces = _mark(faces, outer, count, marks)
    if _signed_volume(faces) < 0:
        faces = [(c, pts[::-1]) for c, pts in faces]
    return faces


def shell(ident, length, spec, size, lie, colours):
    """One coiled shell as a model: `size` metres to a unit of the curve, `lie` the rotation it rests in, colours (paint, lip, inside and any marks)."""
    sea = S.Sea(ident, length)
    sea.centred = True
    faces = F.placed(coil(spec, *colours), lie.to_4x4() @ Matrix.Scale(size, 4))
    sea.add(S.make_shell(S.BODY, faces, S.BODY, ""))
    return sea
