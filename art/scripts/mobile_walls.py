"""The faces of a mobile home's walls (mobile_building.py): upright ribs over two colours, level laps with rust streaks, corner strips and
the grooves of dark paneling inside.

Parts (size in m):
  lower panel  0.015 proud, FLOOR - 0.25 to the stripe, in the second colour (ribbed walls)
  stripe       0.06 high, 0.03 proud (ribbed walls)
  ribs         0.03 wide, 0.012 proud, 0.20 apart, open against the face, broken at openings
  laps         0.15 high on the lower colour, 0.30 on the upper
  rust         streaks of their own swatch in the upper laps' faces: no thickness of their own
  grooves      0.012 wide, 0.40 apart, a colour in the face of the inside walls
"""

import math

from mathutils import Vector

import big_parts as bp
import house_parts as hp

HALF = 0.1
CORNER = 0.08                # a corner strip's width; the laps end at it
SIDES = ("front", "back", "west", "east")
ENDS = ("west", "east")
RIBBED, LAPS = "ribs", "laps"
SPLIT_RIBS = 0.76            # the stripe's foot over the floor
SPLIT_LAPS = 0.70            # the upper colour's foot over the floor
BOARDS = (0.15, 0.3)         # a lap of the lower colour, of the upper
RIB_SPACE = 0.2
RIB_END = 0.025              # a rib has no top of its own: the roof's ribs reach down this far over the cut
PANEL_SPACE = 0.4
GROOVE = 0.012
TIP = 0.008                  # a streak's width at its foot
K_PLINTH, K_WALL, K_TRIM, K_STRIPE, K_RUST, K_WINDOW = "plinth", "wall", "trim", "stripe", "rust", "window"


def storey(home, soup, top):
    """The faces from under the floor up to `top`, the ceiling's underside."""
    siding = home.plan.get("siding")
    if siding == RIBBED:
        _ribbed(home, soup, top)
    elif siding == LAPS:
        _lapped(home, soup, top)
    if siding:
        _corners(home, soup, (home.plan["ground"] - 0.25, top))


def band(home, soup, low, profile):
    """The faces of the end walls over the ceiling, up to the arched roof; profile(y) = the roof's underside."""
    siding = home.plan.get("siding")
    if not siding:
        return
    for side in ENDS:
        if siding == RIBBED:
            for a in _rib_places(home, side):
                _rib(home, soup, side, a, (low - RIB_END, profile(a) - 0.03), 0.0)
        else:
            def span(height, side=side):
                inside = [y for y in _marks(home.length(side)) if profile(y) - 0.05 >= height]
                return (min(inside), max(inside)) if inside else None
            hp.clapboards(soup, home.face(side), (low, profile(home.length(side) / 2) - 0.03), low, span, [], home.colours[K_WALL], BOARDS[1])
    _corners(home, soup, (low, profile(-0.02) - 0.02))


def _marks(length):
    return [-HALF + 0.04 + i * (length + 2 * HALF - 0.08) / 100 for i in range(101)]


def _corners(home, soup, z):
    trim = home.colours[K_TRIM]
    for x, way in ((-HALF, 1), (home.width + HALF, -1)):
        for y, turn in ((-HALF, 1), (home.depth + HALF, -1)):
            out_x, out_y = x - way * 0.035, y - turn * 0.035
            soup.box(tuple(sorted((out_x, x + way * CORNER))), tuple(sorted((out_y, y))), z, trim)
            soup.box(tuple(sorted((out_x, x))), tuple(sorted((y, y + turn * CORNER))), z, trim)


# ----- ribbed metal -----------------------------------------------------------------------------------------------------
def _ribbed(home, soup, top):
    floor = home.plan["ground"]
    split = floor + SPLIT_RIBS
    for side in SIDES:
        doors = [(u0, u1) for u0, u1, z0, _ in home.holes(side) if z0 <= floor + 0.01]
        for b, z, colour in (((-hp.SINK, 0.015), (floor - 0.25, split), K_PLINTH), ((-hp.SINK, 0.03), (split, split + 0.06), K_STRIPE)):
            end = b[1] if side in ("front", "back") else -hp.SINK
            if z[0] < floor:                                            # below the floor it runs on under the doors
                _strip(home, soup, side, b, (z[0], floor - 0.001), (end, []), home.colours[colour])
            _strip(home, soup, side, b, (max(z[0], floor - 0.001), z[1]), (end, doors), home.colours[colour])
        for a in _rib_places(home, side):
            _rib(home, soup, side, a, (floor - 0.25, split), 0.015)
            _rib(home, soup, side, a, (split + 0.06, top - RIB_END), 0.0)


def _strip(home, soup, side, b, z, ends, colour):
    end, gaps = ends
    for u0, u1 in bp.stretches(-HALF - end, home.length(side) + HALF + end, gaps):
        home.face(side).box(soup, (u0, u1), b, z, colour)


def _rib_places(home, side):
    span = home.length(side) + 2 * HALF - 0.24
    count = max(1, round(span / RIB_SPACE))
    return [-HALF + 0.12 + i * span / count for i in range(count + 1)]


def _rib(home, soup, side, a, z, base):
    """One rib at a over z = (low, high) on a face that stands `base` out, broken where an opening is: two faces that meet in a ridge."""
    floor = home.plan["ground"]
    colour = home.colours[K_PLINTH if z[0] < floor + SPLIT_RIBS else K_WALL]
    gaps = [(z0, z1) for u0, u1, z0, z1 in home.holes(side) if u0 - 0.015 < a < u1 + 0.015]
    face = home.face(side)
    flipped = _mirrored(face)
    for low, high in bp.stretches(z[0], z[1], gaps):
        if high - low < 0.02:
            continue
        start = len(soup.verts)
        soup.verts.extend(face.at(a + u, b, h) for h in (low, high) for u, b in ((-0.015, base - hp.SINK), (0.0, base + 0.012),
                                                                                 (0.015, base - hp.SINK)))
        for quad in ((0, 1, 4, 3), (1, 2, 5, 4)):
            soup.faces.append(tuple(start + i for i in (quad[::-1] if flipped else quad)))
            soup.colours.append(colour)


def _mirrored(face):
    """Whether a face's a, b, z are left handed, so that faces wound for the front have to be turned."""
    return face.du[1] * face.dv[0] - face.du[0] * face.dv[1] < 0


# ----- level laps and rust ----------------------------------------------------------------------------------------------
def _lapped(home, soup, top):
    floor = home.plan["ground"]
    split = floor + SPLIT_LAPS
    for side in SIDES:
        face, length = home.face(side), home.length(side)

        def span(_height, length=length):
            return CORNER - HALF, length + HALF - CORNER

        holes = home.holes(side)
        hp.clapboards(soup, face, (floor - 0.25, split), split - 7 * BOARDS[0], span, holes, home.colours[K_PLINTH], BOARDS[0])
        streaks = _streaks(home, side, (split, top))
        row = split
        while row < top - 0.02:
            _lap_row(home, soup, side, (row, min(row + BOARDS[1], top)), (row, row + BOARDS[1]), (span(0), holes, streaks))
            row += BOARDS[1]


def _streaks(home, side, z):
    """[(u, head, foot, width)] of the rust on one side: under the roof rail where the plan says, and under the windows' lower corners."""
    low, top = z
    out = [(u, top, top - length, 0.05 + 0.02 * (i % 3)) for i, (u, length) in enumerate(home.plan["rust"].get(side, []))]
    floor = home.plan["ground"]
    for o in home.openings_on(side):
        if o[0] != K_WINDOW:
            continue
        u, width, sill = o[1:4]
        head = floor + sill - 0.07
        for i, x in enumerate((u - width / 2 - 0.04, u + width / 2 + 0.04)):
            out.append((x, head, max(low + 0.01, head - 0.27 - 0.2 * i), 0.04))
    return out


def _lap_row(home, soup, side, z, row, content):
    """One row of the upper laps, in slices where a hole or a streak begins or ends."""
    span, holes, streaks = content
    cuts = {z[0], z[1], *[h for hole in holes for h in hole[2:] if z[0] < h < z[1]]}
    cuts |= {h for streak in streaks for h in streak[1:3] if z[0] < h < z[1]}
    ordered = sorted(cuts)
    for low, high in zip(ordered, ordered[1:]):
        gaps = [hole[:2] for hole in holes if hole[2] < high - 1e-6 and hole[3] > low + 1e-6]
        here = [s for s in streaks if s[1] >= high - 1e-6 and s[2] <= low + 1e-6]
        for u0, u1 in bp.stretches(*span, gaps):
            if u1 - u0 > 0.02:
                _lap(home, soup, home.face(side), (u0, u1, low, high, row), here)


def _streak_edges(streak, z):
    """(left, right) of a streak at height z: tapering downwards and wandering a little."""
    u, head, foot, width = streak
    share = (z - foot) / (head - foot)
    middle = u + 0.012 * math.sin(9 * (head - z) + 5 * u)
    half = (TIP + (width - TIP) * share) / 2
    return middle - half, middle + half


def _lap(home, soup, face, piece, streaks):
    """One board's slice from u0 to u1 and low to high, its front cut into the board's own colour and the streaks'."""
    u0, u1, low, high, row = piece
    lines = [(u0, u0)]
    for streak in sorted(streaks):
        (a0, b0), (a1, b1) = _streak_edges(streak, low), _streak_edges(streak, high)
        if u0 + 0.002 < min(a0, a1) and max(b0, b1) < u1 - 0.002 and min(a0, a1) > max(lines[-1]) + 0.002:
            lines += [(a0, a1), (b0, b1)]
    lines.append((u1, u1))
    lips = [max(hp.LIP * (row[1] - z) / (row[1] - row[0]), hp.MIN_LIP) for z in (low, high)]
    count, start = len(lines), len(soup.verts)
    soup.verts.extend(face.at(line[0], lips[0], low) for line in lines)
    soup.verts.extend(face.at(line[1], lips[1], high) for line in lines)
    soup.verts.extend(face.at(u, 0.0, z) for z in (low, high) for u in (u0, u1))
    front0, front1 = list(range(count)), list(range(count, 2 * count))
    b00, b10, b01, b11 = range(2 * count, 2 * count + 4)
    colour = home.colours[K_WALL]
    faces = [((i, i + 1, count + i + 1, count + i), home.colours[K_RUST] if i % 2 else colour) for i in range(count - 1)]
    faces += [(loop, colour) for loop in ((b00, b10, *front0[::-1]), (*front1, b11, b01), (b00, front0[0], front1[0], b01),
                                          (front0[-1], b10, b11, front1[-1]), (b10, b00, b01, b11))]
    flipped = _mirrored(face)
    for loop, paint in faces:
        soup.faces.append(tuple(start + i for i in (loop[::-1] if flipped else loop)))
        soup.colours.append(paint)


# ----- paneling inside --------------------------------------------------------------------------------------------------
def groove(soup, inside, dark):
    """Cut the upright faces of the colour `inside` at every groove and paint the grooves `dark`."""
    for index in range(len(soup.faces)):
        if soup.colours[index] == inside:
            _groove_face(soup, index, dark)


def _runs_along(points):
    """The axis (0 or 1) an upright face of the plan's axes runs along, or None for any other face."""
    normal = (points[1] - points[0]).cross(points[2] - points[0])
    if normal.length < 1e-9:
        return None
    normal.normalize()
    if abs(normal.z) > 0.1 or max(abs(normal.x), abs(normal.y)) < 0.9:
        return None
    return 1 if abs(normal.x) > 0.5 else 0


def _groove_cuts(low, high):
    """Both edges of every groove between low and high; none in a reveal."""
    if high - low < 0.2:
        return []
    middles = [k * PANEL_SPACE + PANEL_SPACE / 2 for k in range(int(low / PANEL_SPACE), int(high / PANEL_SPACE) + 1)]
    return [m + side * GROOVE / 2 for m in middles if low + 0.02 < m < high - 0.02 for side in (-1, 1)]


def _groove_face(soup, index, dark):
    points = [Vector(soup.verts[v]) for v in soup.faces[index]]
    along = _runs_along(points)
    if along is None:
        return
    low, high = min(p[along] for p in points), max(p[along] for p in points)
    cuts = _groove_cuts(low, high)
    if not cuts:
        return
    stops = [low, *cuts, high]
    colour = soup.colours[index]
    for n, (a, b) in enumerate(zip(stops, stops[1:])):
        piece = _clip(_clip(points, along, a, 1), along, b, -1)
        if len(piece) < 3:
            continue
        start = len(soup.verts)
        soup.verts.extend(tuple(p) for p in piece)
        face = tuple(range(start, start + len(piece)))
        if n:
            soup.faces.append(face)
            soup.colours.append(dark if n % 2 else colour)
        else:
            soup.faces[index] = face


def _clip(points, axis, bound, way):
    """The part of a convex polygon on one side of points[axis] = bound: above it for way 1, below for -1."""
    out = []
    for i, q in enumerate(points):
        p = points[i - 1]
        here, before = (q[axis] - bound) * way >= -1e-9, (p[axis] - bound) * way >= -1e-9
        if here != before:
            out.append(p.lerp(q, (bound - p[axis]) / (q[axis] - p[axis])))
        if here:
            out.append(q)
    return out
