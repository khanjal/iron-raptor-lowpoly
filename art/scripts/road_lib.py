"""Shapes shared by the roadside theme (road_*.py): hoses, chrome edges, figures cut into a face, posts, tufted cushions, globes.

Every solid is closed and built on the appliance_kit and fresh_lib helpers. Brief: docs/assets/briefs/roadside.md.
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: F401  before mathutils and bmesh: the venv build only has them once bpy is in
import bmesh
from mathutils import Vector

import appliance_kit as kit
import fresh_lib as lib

CHROME = "metal_galv"
DARK = "metal_dark"
BLACK = "black"
FRONT = (0, -1, 0)

# which strokes each digit has: a top, b upper right, c lower right, d bottom, e lower left, f upper left, g middle
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgecd", "7": "abc",
            "8": "abcdefg", "9": "abfgcd"}


def face_front(y):
    """A placement for painted() on a face looking towards -Y: (u, v) is (x, z)."""
    return lambda u, v: (u, y, v)


def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def circle(cu, cv, r, n=16):
    return [(cu + r * cos(tau * k / n), cv + r * sin(tau * k / n)) for k in range(n)]


def card(p, colour, outline, marks, place, _facing, depth):
    """A closed plate whose front carries `marks` (as kit.painted) and whose back is one plain face, `depth` behind (a vector). Marks must
    stay inside the outline."""
    points, triangles = kit._tiles(outline, marks)
    colours = [colour] + [c for c, _ in marks]
    bm = bmesh.new()
    front = [bm.verts.new(Vector(place(u, v))) for u, v in points]
    faces = [(bm.faces.new([front[i] for i in tri]), colours[top]) for tri, top in triangles]
    rim = front[:len(outline)]
    back = [bm.verts.new(v.co + Vector(depth)) for v in rim]
    faces.append((bm.faces.new(back), colour))
    faces += [(bm.faces.new((rim[i], rim[i - 1], back[i - 1], back[i])), colour) for i in range(len(rim))]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def bezier(a, b, c, d, n=16):
    """n + 1 points of a cubic curve."""
    a, b, c, d = (Vector(q) for q in (a, b, c, d))
    out = []
    for i in range(n + 1):
        t = i / n
        s = 1 - t
        out.append(a * s ** 3 + b * (3 * s * s * t) + c * (3 * s * t * t) + d * t ** 3)
    return out


def hose(p, colour, controls, radius, n=8, segments=16):
    """A thick round hose along the curve through the four control points, ending at the first and last."""
    lib.sweep(p, colour, bezier(*controls, n=segments), radius, n=n)


def coil(p, colour, start, end, radius, wire, turns=8, per_turn=6):
    """A coiled lead from start to end, its loops across the way it runs."""
    a, b = Vector(start), Vector(end)
    way = (b - a).normalized()
    side = way.orthogonal().normalized()
    other = way.cross(side)
    count = turns * per_turn
    points = [a]
    for i in range(1, count):
        t = i / count
        angle = tau * i / per_turn
        points.append(a.lerp(b, t) + (side * cos(angle) + other * sin(angle)) * radius * sin(pi / 2 * min(1, t * 6, (1 - t) * 6)))
    points.append(b)
    lib.sweep(p, colour, points, wire, n=4)


def ribbed_band(p, colour, outline, z0, z1, depth=0.004, ribs=2):
    """A solid band of the (x, y) outline from z0 to z1 whose sides are ribbed: ridges with grooves `depth` deep between."""
    small = kit.inset(outline, depth)
    step = (z1 - z0) / (2 * ribs + 1)
    rings = [kit.ring("z", z0, small)]
    for i in range(ribs + 1):
        low = z0 + 2 * i * step
        rings += [kit.ring("z", low + 0.2 * step, outline), kit.ring("z", low + 0.8 * step, outline)]
        if i < ribs:
            rings += [kit.ring("z", low + step * 1.2, small), kit.ring("z", low + step * 1.8, small)]
    rings.append(kit.ring("z", z1, small))
    kit.skin(p, rings, colour)


def post(p, colour, x, y, z0, z1, radius, base=None, n=12, bolts=True):
    """A round post from z0 to z1 on a base plate (radius `base`) with four bolts."""
    base = base or radius * 2.2
    plate = max(radius * 0.25, 0.012)
    lib.lathe(p, colour, [(z0, base), (z0 + plate * 0.6, base), (z0 + plate, base * 0.85)], centre=(x, y), n=n)
    lib.lathe(p, colour, [(z0 + plate * 0.9, radius), (z1, radius)], centre=(x, y), n=n)
    if bolts:
        for k in range(4):
            a = tau * (k + 0.5) / 4
            lib.lathe(p, DARK, [(z0 + plate * 0.8, base * 0.09), (z0 + plate * 1.5, base * 0.09)],
                      centre=(x + 0.67 * base * cos(a), y + 0.67 * base * sin(a)), n=6)


def rounded_slab(p, colour, outline, axis, a, b, bev, steps=2):
    """appliance_kit.slab with its two edges rounded in `steps` instead of chamfered once."""
    rings = []
    for i in range(steps + 1):
        t = pi / 2 * i / steps
        rings.append((a + (1 - cos(t)) * bev * (1 if b > a else -1), bev * (1 - sin(t))))
    rings += [(b - (at - a), by) for at, by in reversed(rings)]
    kit.skin(p, [kit.ring(axis, at, kit.inset(outline, by) if by > 1e-6 else outline) for at, by in rings], colour)


def channel_edge(u0, u1, v, dip, channels, per=4):
    """Points from u1 back to u0 along a scalloped edge: `channels` puffs that stand out at v and pinch in by `dip` between."""
    wide = (u1 - u0) / channels
    points = []
    for c in range(channels):
        for i in range(per):
            s = i / per
            points.append((u1 - wide * (c + s), v + dip * (1 - sin(pi * (0.12 + 0.76 * s)) ** 0.55)))
    points.append((u0, v + dip * (1 - sin(pi * 0.12) ** 0.55)))
    return points


def cushion_back(p, colour, x0, x1, z_levels, dip, channels):
    """A backrest of upright tufted channels. z_levels: (z, y_front, y_back) from the foot to the top; its front faces -Y."""
    rings = []
    for z, yf, yb in z_levels:
        edge = channel_edge(x0, x1, yf, min(dip, (yb - yf) * 0.4), channels)
        outline = [(x0, yb), (x1, yb)] + edge
        rings.append(kit.ring("z", z, outline))
    kit.skin(p, rings, colour)


def cushion_seat(p, colour, x0, x1, y_levels, dip, channels):
    """A seat of channels running front to back. y_levels: (y, z_foot, z_top) from the front to the back."""
    rings = []
    for y, z0, z1 in y_levels:
        edge = channel_edge(x0, x1, z1, -min(dip, (z1 - z0) * 0.4), channels)
        outline = [(x0, z0), (x1, z0)] + edge
        rings.append(kit.ring("y", y, outline))
    kit.skin(p, rings, colour)


def globe(p, face, rim, centre, radius, depth, n=24):
    """A lit pump globe: two round white faces in a thick colored rim, seen front and back."""
    cx, cy, cz = centre
    lib.lathe(p, rim, [(cy - depth * 0.32, radius * 0.9), (cy - depth * 0.22, radius), (cy + depth * 0.22, radius),
                       (cy + depth * 0.32, radius * 0.9)], centre=(cx, cz), axis="y", n=n)
    for side in (-1, 1):
        ys = [cy + side * depth * f for f in (0.26, 0.4, 0.47, 0.5)]
        radii = [radius * 0.82, radius * 0.77, radius * 0.6, radius * 0.3]
        lib.lathe(p, face, sorted(zip(ys, radii)), centre=(cx, cz), axis="y", n=n)


def pill(p, colour, a, b, radius, n=8):
    """A round bar from a to b with rounded-off ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized() * radius * 0.6
    lib.sweep(p, colour, [a, a + d, b - d, b], [radius * 0.6, radius, radius, radius * 0.6], n=n)


def ball(p, colour, centre, radius):
    """A small closed ball of twenty triangles, for heaps of gumballs."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(centre))
    kit._pour(p, [(face, colour) for face in bm.faces])
    bm.free()


# blocky road figures: outlines on a grid 4 wide and 6 high (strokes about 0.17 of the height), with the counters cut out of them
_HOLE = ((1.15, 1.0), (2.85, 1.0), (2.85, 5.0), (1.15, 5.0))
_NINE = (((1, 0), (3, 0), (4, 1), (4, 2.8), (3, 3.8), (1.15, 3.8), (1.15, 4.7), (1.5, 5), (2.7, 5), (2.9, 4.6), (4, 4.6), (4, 5),
          (3, 6), (1, 6), (0, 5), (0, 1)), ((1.15, 1), (2.85, 1), (2.85, 2.8), (1.15, 2.8)))
_GLYPHS = {
    "0": (((1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1)), _HOLE),
    "1": (((1.9, 0), (3.1, 0), (3.1, 6), (1.9, 6), (0.6, 4.9), (0.6, 3.9), (1.9, 4.6)),),
    "2": (((0, 0), (4, 0), (4, 1), (1.6, 1), (4, 3.4), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1.15, 4), (1.5, 5), (2.6, 5),
           (2.85, 4.7), (2.85, 3.8), (0, 1.3)),),
    "3": (((1, 0), (3, 0), (4, 1), (4, 2.4), (3.3, 3), (4, 3.6), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4.3), (1.15, 4.3), (1.5, 5),
           (2.6, 5), (2.85, 4.7), (2.85, 3.8), (2.5, 3.5), (1.3, 3.5), (1.3, 2.5), (2.5, 2.5), (2.85, 2.2), (2.85, 1.3), (2.6, 1),
           (1.4, 1), (1.15, 1.7), (0, 1.7), (0, 1)),),
    "4": (((2.4, 0), (3.5, 0), (3.5, 1.4), (4, 1.4), (4, 2.4), (3.5, 2.4), (3.5, 6), (2.3, 6), (0, 2.4), (0, 1.4), (2.4, 1.4)),
          ((1.2, 2.4), (2.4, 2.4), (2.4, 4.3))),
    "5": (((1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1.15, 4), (1.15, 5), (3.8, 5), (3.8, 6), (0, 6), (0, 3), (2.6, 3), (2.85, 2.7),
           (2.85, 1.3), (2.6, 1), (1.4, 1), (1.15, 1.5), (0, 1.5), (0, 1)),),
    "6": _NINE,
    "7": (((0, 6), (4, 6), (4, 5), (2.2, 0), (0.9, 0), (2.7, 5), (0, 5)),),
    "8": (((1, 0), (3, 0), (4, 1), (4, 2.5), (3.5, 3), (4, 3.5), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3.5), (0.5, 3), (0, 2.5), (0, 1)),
          ((1.15, 1), (2.85, 1), (2.85, 2.5), (1.15, 2.5)), ((1.15, 3.5), (2.85, 3.5), (2.85, 5), (1.15, 5))),
    "9": tuple(tuple((4 - u, 6 - v) for u, v in loop) for loop in _NINE),
    "E": (((0, 0), (4, 0), (4, 1.1), (1.2, 1.1), (1.2, 2.5), (3.4, 2.5), (3.4, 3.5), (1.2, 3.5), (1.2, 4.9), (4, 4.9), (4, 6), (0, 6)),),
    "X": (((0, 0), (1.3, 0), (2, 1.8), (2.7, 0), (4, 0), (2.65, 3), (4, 6), (2.7, 6), (2, 4.2), (1.3, 6), (0, 6), (1.35, 3)),),
    "I": (((1.4, 0), (2.6, 0), (2.6, 6), (1.4, 6)),),
    "T": (((1.4, 0), (2.6, 0), (2.6, 4.9), (4, 4.9), (4, 6), (0, 6), (0, 4.9), (1.4, 4.9)),),
    ".": (((0, 0), (1.3, 0), (1.3, 1.2), (0, 1.2)),),
}


def _advance(ch, h):
    """The width one blocky figure takes at height h, without the gap after it."""
    return (1.3 if ch == "." else 4) * 0.155 * h


def block_width(text, h):
    """How wide block_marks draws `text` at height h."""
    return sum(_advance(ch, h) + 0.16 * h for ch in text) - 0.16 * h


def block_marks(colour, under, text, cu, v, h):
    """Marks writing `text` in blocky figures of height h, centered on cu with their foot at v; counters take the color `under`."""
    u, marks = cu - block_width(text, h) / 2, []
    for ch in text:
        for n, loop in enumerate(_GLYPHS[ch]):
            marks.append((under if n else colour, [(u + a * 0.155 * h, v + b * h / 6) for a, b in loop]))
        u += _advance(ch, h) + 0.16 * h
    return marks


def _digit_shapes(ch, h):
    """The overlapping polygons of a solid digit 0.62h wide whose strokes are 0.2h thick."""
    w, t, mid = 0.62 * h, 0.2 * h, h / 2
    low, high = mid - t / 2, mid + t / 2
    boxes = {"a": (0, h - t, w, h), "d": (0, 0, w, t), "g": (0, low, w, high), "f": (0, low, t, h), "b": (w - t, low, w, h),
             "e": (0, 0, t, high), "c": (w - t, 0, w, high)}
    if ch == "1":
        stem = (w - t) / 2 + 0.06 * h
        return [rect(stem, 0, stem + t, h), rect(0.04 * h, 0, w, t),
                [(0.02 * h, h - 0.34 * h), (stem + 0.01 * h, h - 0.19 * h), (stem + 0.01 * h, h), (0.02 * h, h - 0.19 * h)]]
    if ch == "4":
        return [rect(w - t * 1.25, 0, w - t * 0.25, h), rect(0, 0.22 * h, w, 0.22 * h + t),
                [(0, 0.3 * h), (t * 1.1, 0.3 * h), (w - t * 0.6, h), (w - t * 1.25, h)]]
    if ch == "7":
        return [rect(0, h - t, w, h), [(0.1 * h, 0), (0.1 * h + t, 0), (w, h - t), (w, h - t * 0.5), (w - t, h - t * 0.5)]]
    return [rect(*boxes[s]) for s in SEGMENTS[ch]]


def bold_width(text, h):
    """How wide bold_marks draws `text` at height h."""
    return sum(0.34 * h if ch == "." else 0.78 * h for ch in text) - 0.16 * h


def bold_marks(colour, text, u, v, h):
    """Marks for appliance_kit.painted() that write digits and points from (u, v), the lower left, at height h, in solid joined strokes."""
    marks = []
    for ch in text:
        if ch == ".":
            marks.append((colour, rect(u, v, u + 0.2 * h, v + 0.2 * h)))
            u += 0.34 * h
            continue
        marks += [(colour, [(u + a, v + b) for a, b in shape]) for shape in _digit_shapes(ch, h)]
        u += 0.78 * h
    return marks
