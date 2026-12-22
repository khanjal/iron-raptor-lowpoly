"""What the campground buildings share: log walls, poles, irregular stonework and a sign with its lettering in the surface.

Built in plan coordinates out of closed solids, like house_parts.py; callers pass colours.
"""

import math

from mathutils import Vector

import big_parts as bp
import fresh_inlay as inlay
import house_parts as hp

ROW = 0.24                   # a log course
# (out of the wall, up in its row): sunk a little into the wall core, the gap left between rows is the chinking
LOG = ((-0.01, 0.015), (0.045, 0.045), (0.07, 0.12), (0.045, 0.195), (-0.01, 0.225))
COURSE_HIGH = (0.19, 0.25, 0.16, 0.22, 0.27, 0.17, 0.21)          # the heights of the stone courses, over and over
JOINT = 0.018                # the mortar between two stones
PROUD = 0.025                # how far a corner stone stands out
# letters as lines through a unit box, and how wide each is for a height of 1
STROKES = {
    "A": (0.62, [[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]]),
    "E": (0.52, [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .52), (.75, .52)]]),
    "G": (0.6, [[(1, .8), (.7, 1), (.3, 1), (0, .72), (0, .28), (.3, 0), (.7, 0), (1, .25), (1, .48), (.55, .48)]]),
    "I": (0.08, [[(.5, 0), (.5, 1)]]),
    "N": (0.6, [[(0, 0), (0, 1), (1, 0), (1, 1)]]),
    "O": (0.62, [[(.3, 0), (0, .25), (0, .75), (.3, 1), (.7, 1), (1, .75), (1, .25), (.7, 0), (.3, 0)]]),
    "R": (0.56, [[(0, 0), (0, 1), (.8, 1), (1, .82), (1, .66), (.8, .5), (0, .5)], [(.45, .5), (1, 0)]]),
    "S": (0.54, [[(1, .82), (.72, 1), (.25, 1), (0, .76), (.22, .57), (.78, .44), (1, .24), (.75, 0), (.28, 0), (0, .18)]]),
    "T": (0.56, [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]]),
    " ": (0.3, []),
}


def _cut(shape, level, above):
    """The part of a (b, z) outline above (or below) the height `level`."""
    out = []
    for p, q in zip(shape, shape[1:] + shape[:1]):
        inside, other = ((z >= level) if above else (z <= level) for z in (p[1], q[1]))
        if inside:
            out.append(p)
        if inside != other:
            t = (level - p[1]) / (q[1] - p[1])
            out.append((p[0] + (q[0] - p[0]) * t, level))
    return out


def _log(soup, face, stretch, wall, shape, colour):
    """One log over stretch = (u0, u1); an end that is the wall's own end follows the wall's span(height), so that a gable's logs end under the
    slope: wall = (its ends at the middle of the log, span)."""
    ends, span = wall
    rings = [[], []]
    for b, z in shape:
        here = span(z)
        for side, u in enumerate(stretch):
            rings[side].append(face.at(here[side] if abs(u - ends[side]) < 1e-6 else u, b, z))
    soup.closed_loft(rings, colour)


def logs(soup, face, z, base, span, holes, colour):
    """Courses of round logs on a wall's outer face over the heights z = (low, high), as house_parts.clapboards: rows count from `base`,
    span(height) is the (u0, u1) the wall has there, holes: [(u0, u1, z0, z1)] left bare."""
    k = int((z[0] - base) // ROW)
    while base + k * ROW < z[1] - 1e-4:
        foot = base + k * ROW
        k += 1
        low, high = max(foot, z[0]), min(foot + ROW, z[1])
        cuts = sorted({low, high, *[h for hole in holes for h in hole[2:] if low < h < high]})
        for a, b in zip(cuts, cuts[1:]):
            shape = _cut(_cut([(out, foot + up) for out, up in LOG], a, True), b, False)
            if len(shape) < 3 or max(p[1] for p in shape) - min(p[1] for p in shape) < 0.02:
                continue
            ends = span((a + b) / 2)
            gaps = [hole[:2] for hole in holes if hole[2] < b - 1e-6 and hole[3] > a + 1e-6]
            for u0, u1 in bp.stretches(*ends, gaps):
                if u1 - u0 > 0.02:
                    _log(soup, face, (u0, u1), (ends, span), shape, colour)


def pole(soup, ends, radius, colour, cut=None, n=8):
    """A round log from ends[0] to ends[1]; cut: the colour of its sawn ends."""
    a, b = (Vector(p) for p in ends)
    way = (b - a).normalized()
    side = way.orthogonal().normalized()
    up = way.cross(side)
    turns = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[tuple(p + (side * math.cos(t) + up * math.sin(t)) * radius) for t in turns] for p in (a, b)]

    def paint(normal):
        return cut if cut and abs(normal.dot(way)) > 0.9 else colour
    hp.solid(soup, rings, paint)


def seated_pole(soup, ends, radius, colour, cut, top, n=6):
    """A pole lying on a level surface at `top`: its lowest corners 2 mm into it, however its facets are turned."""
    first = len(soup.verts)
    pole(soup, ends, radius, colour, cut, n)
    drop = min(v[2] for v in soup.verts[first:]) - (top - 0.002)
    soup.verts[first:] = [(x, y, z - drop) for x, y, z in soup.verts[first:]]


def _noise(*keys):
    """A number from 0 to 1 that is always the same for the same keys."""
    return (math.sin(sum(k * f for k, f in zip(keys, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0


def courses(low=-0.3, high=7.0):
    """(number, foot, head) of the stone courses, the same for every block so that they run round corners."""
    z, k = low, 0
    while z < high:
        yield k, z, z + COURSE_HIGH[k % len(COURSE_HIGH)]
        z += COURSE_HIGH[k % len(COURSE_HIGH)]
        k += 1


def _joint_lines(length, key):
    """[(u at the foot, u at the head)] of the joints of one course, its two ends included; most of them lean."""
    lines, u, n = [(0.0, 0.0)], 0.0, 0
    while True:
        u += 0.2 + 0.26 * _noise(key, n, 1)
        n += 1
        if u > length - 0.14:
            return [*lines, (length, length)]
        lean = 0.09 * (_noise(key, n, 2) - 0.5)
        lines.append((u - lean / 2, u + lean / 2))


def _sheet(soup, corners, colour):
    first = soup._verts(corners)
    soup._face(range(first, first + len(corners)), colour)


def _course_face(soup, place, spans, lines, colours, key):
    """One course on one face: spans = (its foot, its head, the part (low, high) of it that this block shows)."""
    foot, head, (low, high) = spans
    mortar, tones = colours
    bed = head - JOINT

    def at(line, v):
        return line[0] + (line[1] - line[0]) * (v - foot) / (head - foot)

    def quad(left, right, v0, v1, colour):
        a, b = max(v0, low), min(v1, high)
        if b - a > 0.004:
            _sheet(soup, [place(at(left[0], a) + left[1], a), place(at(right[0], a) + right[1], a),
                          place(at(right[0], b) + right[1], b), place(at(left[0], b) + left[1], b)], colour)

    half, last = JOINT / 2, len(lines) - 1
    for i, (one, two) in enumerate(zip(lines, lines[1:])):
        left, right = (one, half if i else 0.0), (two, -half if i + 1 < last else 0.0)
        tone = int(_noise(key, i, 3) * 97)
        if _noise(key, i, 4) < 0.22:                                        # a stone split into two thinner ones
            middle = (foot + bed) / 2 + 0.02 * (_noise(key, i, 5) - 0.5)
            quad(left, right, foot, middle - half, tones[tone % len(tones)])
            quad(left, right, middle - half, middle + half, mortar)
            quad(left, right, middle + half, bed, tones[(tone + 1) % len(tones)])
        else:
            quad(left, right, foot, bed, tones[tone % len(tones)])
        if i + 1 < last:
            quad((two, -half), (two, half), foot, bed, mortar)
    quad((lines[0], 0.0), (lines[-1], 0.0), bed, head, mortar)


def stone_face(soup, corner, along, z, colours, seed):
    """Irregular coursed stone over one upright face: from corner = (x, y) along = (dx, dy, length), looking to the right of that way, over the
    heights z; colours = (mortar, the stones' tones)."""
    dx, dy, length = along

    def place(u, v):
        return (corner[0] + dx * u, corner[1] + dy * u, v)
    for k, foot, head in courses():
        low, high = max(foot, z[0]), min(head, z[1])
        if high - low > 0.004:
            _course_face(soup, place, (foot, head, (low, high)), _joint_lines(length, seed * 100 + k), colours, seed * 100 + k)


def stone_block(soup, x, y, z, colours, faces):
    """A block of stonework over x, y, z. faces: {"-x", "+x", "-y", "+y": None for stonework, or a plain colour}; a face left out is not seen and
    takes the mortar's colour, as do the top and the bottom unless "top" or "bottom" name one."""
    (x0, x1), (y0, y1), (z0, z1) = x, y, z
    sides = {"-x": ((x0, y1), (0, -1, y1 - y0)), "+x": ((x1, y0), (0, 1, y1 - y0)),
             "-y": ((x0, y0), (1, 0, x1 - x0)), "+y": ((x1, y1), (-1, 0, x1 - x0))}
    for seed, (name, (corner, along)) in enumerate(sides.items(), 1):
        if name in faces and faces[name] is None:
            stone_face(soup, corner, along, z, colours, seed)
            continue
        (cx, cy), (dx, dy, length) = corner, along
        ex, ey = cx + dx * length, cy + dy * length
        _sheet(soup, [(cx, cy, z0), (ex, ey, z0), (ex, ey, z1), (cx, cy, z1)], faces.get(name, colours[0]))
    level = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    _sheet(soup, [(px, py, z1) for px, py in level], faces.get("top", colours[0]))
    _sheet(soup, [(px, py, z0) for px, py in level[::-1]], faces.get("bottom", colours[0]))


def corner_stones(soup, corner, ways, z, tones):
    """Every third course has a stone standing proud round the upright corner = (x, y); ways = (+-1, +-1) point from it into the block."""
    (cx, cy), (wx, wy) = corner, ways
    for k, foot, head in courses():
        if k % 3 != 1 or foot < z[0] or head > z[1]:
            continue
        deep, wide = (0.2, 0.12) if k % 2 else (0.12, 0.2)
        soup.box(tuple(sorted((cx - wx * PROUD, cx + wx * deep))), tuple(sorted((cy - wy * PROUD, cy + wy * wide))),
                 (foot + 0.004, head - JOINT - 0.004), tones[k % len(tones)])


def _lines(text, height, gap, width):
    """The strokes of `text` as polygons on (u, v), centred on u = 0 with their feet at v = 0, and how wide the whole is."""
    wide = sum(STROKES[c][0] * height for c in text) + gap * (len(text) - 1)
    u, out = -wide / 2, []
    for letter in text:
        w, paths = STROKES[letter][0] * height, STROKES[letter][1]
        for path in paths:
            for (au, av), (bu, bv) in zip(path, path[1:]):
                a, b = Vector((u + au * w, av * height)), Vector((u + bu * w, bv * height))
                way = (b - a).normalized() * width / 2
                side = Vector((-way.y, way.x))
                out.append([tuple(p) for p in (a - way - side, b + way - side, b + way + side, a - way + side)])
        u += w + gap
    return out


def sign_board(soup, x, y, z, text, colours):
    """A board over x, y, z whose front (-Y) carries a pale border and `text` in the surface: colours = (board, letters)."""
    (x0, x1), (y0, y1), (z0, z1) = x, y, z
    board, pale = colours
    mid, half, high = (x0 + x1) / 2, (x1 - x0) / 2, z1 - z0
    letter = high - 0.16
    marks = [(pale, inlay.rect(-half + 0.022, 0.022, half - 0.022, high - 0.022)),
             (board, inlay.rect(-half + 0.045, 0.045, half - 0.045, high - 0.045))]
    marks += [(pale, [(u, v + 0.08) for u, v in poly]) for poly in _lines(text, letter, 0.036, 0.03)]
    points, triangles = inlay.triangulate(inlay.rect(-half, 0.0, half, high), marks)
    for i, j, k, centre in triangles:
        _sheet(soup, [(mid + points[n][0], y0, z0 + points[n][1]) for n in (i, j, k)], inlay.paint_at(centre, board, marks))
    ring = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    _sheet(soup, [(px, y1, pz) for px, pz in ring[::-1]], board)
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        _sheet(soup, [(ax, y1, az), (bx, y1, bz), (bx, y0, bz), (ax, y0, az)], board)
