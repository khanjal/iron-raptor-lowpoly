"""The one place for what road, sidewalk and rail pieces share, so that they join by construction (docs/assets/briefs/containers-street.md,
group G): widths and heights, line and joint positions, the sidewalk cross-section, the rail section and the shapes swept with them.

A road runs along Y with its top at z 0; asphalt to 2.7 m from the middle, then a gutter to 3.0 m, slab down to z -0.15. A sidewalk is
1.5 m: `d` runs from the curb face (0) to its back (1.5), `s` along it. Curves are polygons with fixed stations, and a piece that lies
along a curve takes its points from the same polygon.
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
from mathutils import Vector

ASPHALT, CONCRETE, CURB, SEAM, WHITE, YELLOW = "shingle", "concrete", "office_grey", "grey_suit", "paint_white", "paint_yellow"
RUBBER, IRON, BLACK = "rubber", "metal_dark", "black"
GUTTER_COLOUR = "rock"          # a shade darker than the paving, and a swatch of its own: the two are painted apart
RAIL_SIDE, RAIL_TOP_COLOUR = "rust_dark", "metal_galv"

SLAB = 0.15                     # thickness of the road and depth of a sidewalk below the road's top
ROAD_HALF, ASPHALT_HALF = 3.0, 2.7
GUTTER = ROAD_HALF - ASPHALT_HALF
WALK_WIDTH, WALK_TOP = 1.5, 0.15
CURB_WIDTH, CHAMFER, LIP = 0.15, 0.02, 0.13     # the curb, its rounded nose and the height of the nose's foot
JOINT = 0.012                   # width of a sidewalk joint; a piece's end carries half of it
DASH_WIDTH, DASH_LENGTH = 0.10, 3.0
STOP_WIDTH = 0.3
ARC_STEPS, RETURN_STEPS = 16, 8  # straight pieces of a quarter turn: of the road corner, of a curb return
RETURN_RADIUS = 1.5

# the sidewalk's stations across: the curb face, the nose, the curb, the joint behind it, the back
WALK_STATIONS = (0.0, CHAMFER, CURB_WIDTH, CURB_WIDTH + JOINT, WALK_WIDTH)


def walk_height(d):
    return LIP if d < CHAMFER / 2 else WALK_TOP


def walk_colour(d):
    if d < CURB_WIDTH:
        return CURB
    return SEAM if d < CURB_WIDTH + JOINT else CONCRETE


# ===== Repeatable variation =====================================================================================
class Scatter:
    """Numbers that look scattered and are the same in every build (a linear congruential sequence): for stones and ragged edges."""

    def __init__(self, seed):
        self.state = seed

    def uniform(self, low, high):
        self.state = (self.state * 1664525 + 1013904223) % 2 ** 32
        return low + (high - low) * self.state / 2 ** 32

    def below(self, count):
        """A whole number from 0 to count - 1."""
        return int(self.uniform(0, count))

    def choice(self, options):
        return options[self.below(len(options))]


# ===== Road lines and slab ======================================================================================
def gutters(length):
    """The two gutter strips of a straight road along Y."""
    return [(GUTTER_COLOUR, inlay.rect(side * ASPHALT_HALF if side > 0 else -ROAD_HALF, -length / 2,
                                       ROAD_HALF if side > 0 else -ASPHALT_HALF, length / 2)) for side in (-1, 1)]


def dash(y0=-DASH_LENGTH / 2, y1=DASH_LENGTH / 2, x=0.0):
    return (YELLOW, inlay.rect(x - DASH_WIDTH / 2, y0, x + DASH_WIDTH / 2, y1))


def road(p, outline, marks=(), holes=()):
    """A road slab over a plan outline: markings in its top, down to -SLAB."""
    inlay.slab(p, ASPHALT, outline, lambda x, y: Vector((x, y, 0.0)), SLAB, marks=marks, holes=holes)


def arc(centre, radius, a0, a1, steps):
    """Points of an arc from angle a0 to a1 (degrees) as a polygon of `steps` straight pieces."""
    return [(centre[0] + radius * cos(radians(a0 + (a1 - a0) * k / steps)), centre[1] + radius * sin(radians(a0 + (a1 - a0) * k / steps)))
            for k in range(steps + 1)]


# ===== Sweeping a cross-section =================================================================================
def straight_path(origin, across, along):
    """pos(d, s) of a straight sidewalk: origin + across*d + along*s."""
    def pos(d, s):
        return (origin[0] + across[0] * d + along[0] * s, origin[1] + across[1] * d + along[1] * s)
    return pos


def arc_path(centre, curb_radius, inward, a0, a1, steps):
    """pos(d, s) along a curb on an arc: s runs 0..1 along it, d goes `inward` (+1 towards the centre, -1 away from it). A point between
    two stations lies on the straight line between them, as the road's edge does."""
    def pos(d, s):
        r = curb_radius - inward * d
        k = min(int(s * steps), steps - 1)
        ends = [(radians(a0 + (a1 - a0) * j / steps)) for j in (k, k + 1)]
        a, b = [(centre[0] + r * cos(t), centre[1] + r * sin(t)) for t in ends]
        f = s * steps - k
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    return pos


def _distinct(points):
    out = []
    for q in points:
        if not out or (q - out[-1]).length > 1e-6:
            out.append(q)
    if len(out) > 1 and (out[0] - out[-1]).length <= 1e-6:
        out.pop()
    return out


def _face(p, colour, points, direction):
    pts = _distinct(points)
    if len(pts) > 2:
        inlay.face_towards(p, colour, pts, direction)


def _outward(wall, cell):
    mid = sum(wall, Vector()) / len(wall)
    centre = sum(cell, Vector()) / len(cell)
    return (mid.x - centre.x, mid.y - centre.y, 0.0)


class Sweep:
    """A closed solid over a grid of cells (ds across, ss along): pos(d, s) places a point in plan, height(d, s) is its top and
    colour(d, s) paints the cell whose middle that is. `marks(d0, s0)` gives markings (colour, points in (d, s)) strictly inside the
    cell that starts there; `ends` says whether the two ends along s are closed by a wall."""

    def __init__(self, pos, ds, ss, height=None, colour=None, bottom=-SLAB, marks=None, ends=(True, True), wall=CONCRETE):
        self.pos, self.ds, self.ss, self.bottom, self.marks, self.ends, self.wall = pos, ds, ss, bottom, marks, ends, wall
        self.height = height or (lambda d, s: walk_height(d))
        self.colour = colour or (lambda d, s: walk_colour(d))

    def at(self, d, s, z=None):
        x, y = self.pos(d, s)
        return Vector((x, y, self.height(d, s) if z is None else z))

    def build(self, p):
        for d0, d1 in zip(self.ds, self.ds[1:]):
            for s0, s1 in zip(self.ss, self.ss[1:]):
                cell = [(d0, s0), (d1, s0), (d1, s1), (d0, s1)]
                self._top(p, cell)
                _face(p, self.wall, [self.at(d, s, self.bottom) for d, s in cell], (0, 0, -1))
                self._walls(p, cell)

    def _top(self, p, cell):
        (d0, s0), (d1, _), (_, s1) = cell[0], cell[1], cell[2]
        colour = self.colour((d0 + d1) / 2, (s0 + s1) / 2)
        marks = self.marks(d0, s0) if self.marks else []
        if marks:
            points, tris = inlay.triangulate(cell, marks)
            for i, j, k, mid in tris:
                _face(p, inlay.paint_at(mid, colour, marks), [self.at(*points[n]) for n in (i, j, k)], (0, 0, 1))
            return
        a, b, c, d = [self.at(*q) for q in cell]
        normal = (b - a).cross(c - a)
        if normal.length > 1e-9 and abs(normal.normalized().dot(d - a)) < 1e-6:
            _face(p, colour, [a, b, c, d], (0, 0, 1))
            return
        # a bent cell is split from its near-s, far-d corner to the other (the diagonal of a flared side)
        flip = s0 + s1 < 0
        halves = ((a, b, c), (a, c, d)) if flip else ((a, b, d), (b, c, d))
        for half in halves:
            _face(p, colour, list(half), (0, 0, 1))

    def _walls(self, p, cell):
        (d0, s0), (d1, _), (_, s1) = cell[0], cell[1], cell[2]
        sides = []
        if s0 == self.ss[0] and self.ends[0]:
            sides.append(((d0, s0), (d1, s0)))
        if s1 == self.ss[-1] and self.ends[1]:
            sides.append(((d1, s1), (d0, s1)))
        if d0 == self.ds[0]:
            sides.append(((d0, s1), (d0, s0)))
        if d1 == self.ds[-1]:
            sides.append(((d1, s0), (d1, s1)))
        corners = [self.at(*q) for q in cell]
        for a, b in sides:
            wall = [self.at(*a), self.at(*b), self.at(*b, self.bottom), self.at(*a, self.bottom)]
            _face(p, self.wall, wall, _outward(wall, corners))


def joint_stations(start, end, cuts, half):
    """Stations along a sidewalk with a joint strip of 2*half at each cut and a half strip at both ends: (stations, is_joint(s))."""
    strips = [(start, start + half), (end - half, end)] + [(c - half, c + half) for c in cuts]
    stations = sorted({v for strip in strips for v in strip})

    def is_joint(s):
        return any(a < s < b for a, b in strips)
    return stations, is_joint


def jointed(is_joint):
    """The sidewalk's colour with joint strips across it."""
    def colour(d, s):
        return SEAM if is_joint(s) else walk_colour(d)
    return colour


def straight_walk(p, x, length, cuts, extra=(), **options):
    """A straight sidewalk along Y with its curb face at x (towards -X); `cuts` are the joints, `extra` more stations along it."""
    stations, is_joint = joint_stations(-length / 2, length / 2, cuts, JOINT / 2)
    options.setdefault("colour", jointed(is_joint))
    ds = options.pop("ds", WALK_STATIONS)
    Sweep(straight_path((x, 0.0), (1.0, 0.0), (0.0, 1.0)), ds, sorted(set(stations) | set(extra)), **options).build(p)


def curved_walk(p, centre, curb_radius, inward, a0, a1, slabs):
    """A quarter-turn sidewalk ring with `slabs` slabs, their joints on the radius; its stations are those of the road corner."""
    middle = curb_radius - inward * WALK_WIDTH / 2
    half = JOINT / 2 / (middle * pi / 2)
    stations, is_joint = joint_stations(0.0, 1.0, [k / slabs for k in range(1, slabs)], half)
    ss = sorted(set(stations) | {k / ARC_STEPS for k in range(ARC_STEPS + 1)})
    Sweep(arc_path(centre, curb_radius, inward, a0, a1, ARC_STEPS), WALK_STATIONS, ss, colour=jointed(is_joint)).build(p)


# ===== Rail =====================================================================================================
GAUGE = 1.435
RAIL_HEIGHT, HEAD_HALF, FOOT_HALF, WEB_HALF = 0.15, 0.035, 0.065, 0.01
FOOT_EDGE, FOOT_TOP, HEAD_FOOT, HEAD_EDGE = 0.012, 0.028, 0.105, 0.115     # heights in the rail's section
RAIL_CENTRE = GAUGE / 2 + HEAD_HALF
# counter-clockwise, (across, up) from the middle of the foot
RAIL_SECTION = ((-FOOT_HALF, 0.0), (FOOT_HALF, 0.0), (FOOT_HALF, FOOT_EDGE), (WEB_HALF, FOOT_TOP), (WEB_HALF, HEAD_FOOT),
                (HEAD_HALF, HEAD_EDGE), (HEAD_HALF, RAIL_HEIGHT), (-HEAD_HALF, RAIL_HEIGHT), (-HEAD_HALF, HEAD_EDGE),
                (-WEB_HALF, HEAD_FOOT), (-WEB_HALF, FOOT_TOP), (-FOOT_HALF, FOOT_EDGE))


def rail_colour(_band, edge):
    return RAIL_TOP_COLOUR if edge == 6 else RAIL_SIDE


def extrude(p, rings, paint):
    """A closed solid through rings (equal length, matching corners): paint(band, edge) colours each side face, the ends are capped."""
    n = len(rings[0])
    centres = [sum((Vector(q) for q in ring), Vector()) / n for ring in rings]
    first = [Vector(q) for q in rings[0]]
    normal = sum((first[i].cross(first[(i + 1) % n]) for i in range(n)), Vector())
    forward = normal.dot(centres[1] - centres[0]) > 0          # which way round the ring goes, seen along the sweep
    step = 1 if forward else -1
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            inlay.face(p, paint(i, k), [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]][::step])
    inlay.face(p, paint(0, -1), list(rings[0])[::-step])
    inlay.face(p, paint(len(rings) - 2, -1), list(rings[-1])[::step])


def along_x(profile, xs):
    """Rings of a (y, z) profile at each x."""
    return [[(x, u, v) for u, v in profile] for x in xs]


def along_y(profile, ys):
    """Rings of an (x, z) profile at each y."""
    return [[(u, y, v) for u, v in profile] for y in ys]


def straight_rail(p, axis, centre, base, length):
    """A rail of `length` along axis "x" or "y", its foot at height `base`, its middle `centre` off the track's middle."""
    profile = [(centre + u, base + v) for u, v in RAIL_SECTION]
    rings = (along_x if axis == "x" else along_y)(profile, (-length / 2, length / 2))
    extrude(p, rings, rail_colour)


# ===== Track level with the road ================================================================================
PANEL = 1.2                                     # outer edge of the rubber panels from the track's middle
FLANGE, FLANGE_DEPTH = 0.06, 0.05
RAIL_BASE = -RAIL_HEIGHT


def _fit(side):
    """The side of the rail below its head as (off the rail's middle, z), from just under the head down to the panel's foot."""
    points = [(WEB_HALF, RAIL_BASE + FOOT_TOP), (FOOT_HALF, RAIL_BASE + FOOT_EDGE), (FOOT_HALF, RAIL_BASE)]
    return [(side * u, z) for u, z in points]


def _outer_panel(sign):
    """The panel beside a rail, on the field side: against the head and the web, down to the foot."""
    c = RAIL_CENTRE
    chamfer = [(HEAD_HALF, 0.0), (HEAD_HALF, RAIL_BASE + HEAD_EDGE), (WEB_HALF, RAIL_BASE + HEAD_FOOT)]
    profile = [(c + u, z) for u, z in chamfer + _fit(1)] + [(PANEL, RAIL_BASE), (PANEL, 0.0)]
    return [(sign * u, z) for u, z in profile]


def _inner_panel():
    """The panel between the rails, short of each by the flangeway, its lips running under the flangeways to the webs."""
    c = RAIL_CENTRE
    edge = c - HEAD_HALF - FLANGE
    half = [(edge, 0.0), (edge, -FLANGE_DEPTH)] + [(c + u, z) for u, z in [(-WEB_HALF, -FLANGE_DEPTH)] + _fit(-1)]
    return half + [(-u, z) for u, z in reversed(half)]


def _panel(p, profile, length, joints):
    """A row of rubber panels along the track, the joints between them as colour."""
    xs = [-length / 2, *(v for k in joints for v in (k - 0.01, k + 0.01)), length / 2]
    extrude(p, along_x(profile, xs), lambda i, k: BLACK if i % 2 else RUBBER)


def level_crossing(p, length, joints):
    """A length of track along X with its rail heads at z 0, and the rubber panels between and beside the rails."""
    for side in (-1, 1):
        _panel(p, _outer_panel(side), length, joints)
        straight_rail(p, "x", side * RAIL_CENTRE, RAIL_BASE, length)
    _panel(p, _inner_panel(), length, joints)


# ===== Manhole cover ============================================================================================
COVER_TAPER = 0.008                             # how much smaller the cover's edge is underneath; the frame's seat matches
COVER_FRAME, COVER_RING = "fabric_grey", "fur_grey"
def circle(n, radius, cx=0.0, cy=0.0):
    return inlay.regular(n, radius, cx, cy)


def cover_disc(p, centre, radius, z0, z1, colour=IRON, ring=COVER_RING):
    """A cast cover: its edge tapered COVER_TAPER inwards underneath, rings of raised pattern as colour and two pick holes through to a
    black bottom half way down."""
    cx, cy = centre
    middle = (z0 + z1) / 2
    edge = [inlay.ring(24, radius - COVER_TAPER, z0, cx, cy), inlay.ring(24, radius, z1, cx, cy)]
    inlay.shell(p, edge, lambda i, k: colour, caps=(colour, None))
    marks = [(ring if k % 2 == 0 else colour, circle(24, radius * f, cx, cy)) for k, f in enumerate((0.9, 0.78, 0.55, 0.43, 0.2))]
    holes = [inlay.rect(cx - 0.035, cy + side * 0.66 * radius - 0.012, cx + 0.035, cy + side * 0.66 * radius + 0.012) for side in (-1, 1)]
    inlay.inlay(p, colour, circle(24, radius, cx, cy), lambda x, y: Vector((x, y, z1)), marks=marks, holes=holes)
    for hole in holes:
        _pit(p, hole, middle, z1, colour)


def _pit(p, outline, foot, top, colour):
    """The walls and black floor of a small rectangular hole."""
    mid = Vector((sum(x for x, _ in outline) / 4, sum(y for _, y in outline) / 4, 0.0))
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        wall = [Vector((ax, ay, top)), Vector((bx, by, top)), Vector((bx, by, foot)), Vector((ax, ay, foot))]
        inward = mid - (wall[0] + wall[1]) / 2
        inlay.face_towards(p, colour, wall, (inward.x, inward.y, 0.0))
    inlay.face_towards(p, BLACK, [Vector((x, y, foot)) for x, y in outline], (0, 0, 1))
