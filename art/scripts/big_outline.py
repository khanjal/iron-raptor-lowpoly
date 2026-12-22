"""Footprints of the walk-through buildings: a footprint is a list of rectangles (x0, x1, y0, y1) on wall centre lines whose union is the storey,
so L shapes, courtyards and set-backs are all the same thing. Standard library only.
"""

from typing import NamedTuple


class Seg(NamedTuple):
    """One straight stretch of an outline: it lies on `axis` ("x" or "y") at `line`, from a to b, its outside towards `out` (+1 or -1)."""
    axis: str
    line: float
    a: float
    b: float
    out: int


def _grid(rects, extra=()):
    every = [*rects, *extra]
    xs = sorted({v for r in every for v in r[:2]})
    ys = sorted({v for r in every for v in r[2:]})
    return xs, ys


def inside(rects, x, y):
    """Whether (x, y) lies strictly in the union (a point on a seam between two of its rectangles counts)."""
    e = 1e-6
    return all(any(x0 < x + dx < x1 and y0 < y + dy < y1 for x0, x1, y0, y1 in rects) for dx in (-e, e) for dy in (-e, e))


def _filled(rects, xs, ys):
    return {(i, j) for i in range(len(xs) - 1) for j in range(len(ys) - 1) if inside(rects, (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)}


def _line_segments(axis, line, marks, sides):
    """The segments on one grid line; sides(i) = (filled on the low side, filled on the high side) of the stretch marks[i]..marks[i+1]."""
    out = []
    for i in range(len(marks) - 1):
        low, high = sides(i)
        if low == high:
            continue
        way = 1 if low else -1
        if out and out[-1].out == way and abs(out[-1].b - marks[i]) < 1e-9:
            out[-1] = out[-1]._replace(b=marks[i + 1])
        else:
            out.append(Seg(axis, line, marks[i], marks[i + 1], way))
    return out


def boundary(rects):
    """The outline as segments: those along x (by line, then place), then those along y."""
    if not rects:
        return []
    xs, ys = _grid(rects)
    cells = _filled(rects, xs, ys)
    out = []
    for j, y in enumerate(ys):
        out += _line_segments("x", y, xs, lambda i, j=j: ((i, j - 1) in cells, (i, j) in cells))
    for i, x in enumerate(xs):
        out += _line_segments("y", x, ys, lambda j, i=i: ((i - 1, j) in cells, (i, j) in cells))
    return out


def concave(seg, segs, end):
    """Whether the stretch along x ends at `end` in an inside corner: a wall along y goes on from there to the side its face looks to."""
    return any(s.axis == "y" and abs(s.line - end) < 1e-9 and abs((s.a if seg.out > 0 else s.b) - seg.line) < 1e-9 for s in segs)


def covered(seg, segs):
    """Whether a segment lies wholly in one of the others."""
    return any(s.axis == seg.axis and abs(s.line - seg.line) < 1e-9 and s.a <= seg.a + 1e-9 and s.b >= seg.b - 1e-9 for s in segs)


def span(seg, segs, half):
    """The stretch a wall of half-thickness `half` on this segment takes: walls along x run over the corners, walls along y stop at their faces."""
    if seg.axis == "y":
        return seg.a + half, seg.b - half

    def passes(x):
        return any(s.axis == "y" and abs(s.line - x) < 1e-9 and s.a + 1e-9 < seg.line < s.b - 1e-9 for s in segs)
    return (seg.a + half if passes(seg.a) else seg.a - half), (seg.b - half if passes(seg.b) else seg.b + half)


def _rows(cells, xs, ys):
    """The cells as strips along x, one for each unbroken run in a row."""
    rows = []
    for j in range(len(ys) - 1):
        run = None
        for i in range(len(xs) - 1):
            if (i, j) not in cells:
                run = None
            elif run is None:
                run = [xs[i], xs[i + 1], ys[j], ys[j + 1]]
                rows.append(run)
            else:
                run[1] = xs[i + 1]
    return rows


def difference(rects, without):
    """The part of one footprint that is not in another, as rectangles that do not overlap."""
    if not rects:
        return []
    xs, ys = _grid(rects, without)
    cells = _filled(rects, xs, ys) - (_filled(without, xs, ys) if without else set())
    rows = _rows(cells, xs, ys)
    out = []
    for x0, x1, y0, y1 in rows:
        below = next((r for r in out if r[0] == x0 and r[1] == x1 and r[3] == y0), None)
        if below:
            below[3] = y1
        else:
            out.append([x0, x1, y0, y1])
    return [tuple(r) for r in out]


def shrink(rect, region, half):
    """A rectangle pulled in by `half` on every side that is on the edge of the region it lies in."""
    x0, x1, y0, y1 = rect
    cx, cy, e = (x0 + x1) / 2, (y0 + y1) / 2, 1e-4
    return ((x0 if inside(region, x0 - e, cy) else x0 + half, x1 if inside(region, x1 + e, cy) else x1 - half),
            (y0 if inside(region, cx, y0 - e) else y0 + half, y1 if inside(region, cx, y1 + e) else y1 - half))
