"""Shells and corals, static (no rig; metres). Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

import random
from dataclasses import dataclass
from math import atan2, cos, pi, radians, sin

from mathutils import Matrix

import sea_shapes as S

V, TAU = S.V, 2 * pi
PALE, ROSE, BROWN, SAND, DARK, WHITE = "horn_cream", "terracotta", "fabric_brown", "tan", "dark_brown", "cream"
PINK_LIP, VIOLET = "pink", "alien_violet"


def _quad(a, b, k, j):
    return S._handed([a[j], a[k], b[k], b[j]])


def _tube_rings(path, radii, n):
    rings = []
    for i, (p, r) in enumerate(zip(path, radii)):
        ahead = (path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]).normalized()
        a = ahead.cross(S.X if abs(ahead.x) < .8 else S.Y).normalized()
        b = ahead.cross(a)
        rings.append([p + a * (r * cos(TAU * j / n)) + b * (r * sin(TAU * j / n)) for j in range(n)])
    return rings


def _tube_faces(path, radii, colours, n):
    """The faces of a tube along the path, capped, a colour a stretch."""
    rings = _tube_rings(path, radii, n)
    faces = [(colours[0], rings[0]), (colours[-1], rings[-1])]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        faces += [(colours[min(i, len(colours) - 1)], _quad(a, b, (j + 1) % n, j)) for j in range(n)]
    return faces


def _tube(name, path, radii, colours, n, on, kind=S.BODY):
    return S.make_shell(name, _tube_faces(path, radii, colours, n), kind, on)


# ----------------------------------------------------------------------------------------------------------------------
# Scallop: one valve, lying on its domed outside with the hollow inside up, hinge to +Y
# ----------------------------------------------------------------------------------------------------------------------
RIBS = 11
SPAN = radians(62)
RADII = (.10, .27, .45, .62, .78, .90, 1.0)
BANDS = (ROSE, ROSE, PALE, ROSE, PALE, ROSE)
SCALLOP_R, SCALLOP_DOME, THICK = .050, .0175, .0015
HINGE_Y = .024
RIB_WAVE = (0.0, 1.0, 1.0)                          # furrow, the two shoulders of the rounded rib
SAMPLES_ACROSS = 3 * RIBS + 1
EAR_ROWS = 2                                        # rows of the fan's side edge that the ears take up
HINGE_BACK = .001
EAR_HINGE = ((.0110, .0010), (.0210, -.0016))       # half width and height of the ridge and of the ear's tip
TIP_UP = 16.0                                       # degrees the hinge stands above the front edge, so that the inside faces the viewer


def _scallop_point(i, row, inner):
    """Sample i across the fan (three to a rib); row along the radius."""
    a = -SPAN + 2 * SPAN * i / (SAMPLES_ACROSS - 1)
    wave = RIB_WAVE[i % 3]
    q = RADII[row]
    side = (a / SPAN) ** 2
    reach = SCALLOP_R * q * (1.0 - .08 * side) * (1.0 + .045 * q ** 3 * (wave - .6))
    height = SCALLOP_DOME * sin(pi * (.10 + .90 * q)) ** .8 * (1 - .35 * side) + .0034 * q ** .5 * wave
    return V((reach * sin(a), HINGE_Y - reach * cos(a), height - (THICK if inner else 0.0)))


def _scallop_grid(inner):
    return [[_scallop_point(i, r, inner) for i in range(SAMPLES_ACROSS)] for r in range(len(RADII))]


def _rows_apart(outer, inner):
    """The edges of the valve: down both sides of the fan beyond the ears and round the front rim. The hinge end is closed by the ears."""
    faces = []
    for r in range(EAR_ROWS, len(RADII) - 1):
        faces += [(ROSE, [outer[r][i], outer[r + 1][i], inner[r + 1][i], inner[r][i]]) for i in (0, SAMPLES_ACROSS - 1)]
    return faces + [(PALE, [outer[-1][i], outer[-1][i + 1], inner[-1][i + 1], inner[-1][i]]) for i in range(SAMPLES_ACROSS - 1)]


def _ears(outer, inner):
    """The hinge end as part of the valve's own skin: a straight hinge line half the shell's width, and an ear each side of the umbo folded
    into two low ridges."""
    z = outer[0][0].z
    mid = V((0, HINGE_Y + HINGE_BACK, z + .0004))
    low = V((0, 0, THICK))
    faces = []
    for skin, hinge, colour in ((outer, mid, ROSE), (inner, mid - low, WHITE)):
        faces += [(colour, [hinge, skin[0][i], skin[0][i + 1]]) for i in range(SAMPLES_ACROSS - 1)]
    for side, i in ((-1, 0), (1, SAMPLES_ACROSS - 1)):
        ridge, tip = (V((side * x, HINGE_Y + HINGE_BACK, z + h)) for x, h in EAR_HINGE)
        edge = []
        for skin, drop, colours in ((outer, V((0, 0, 0)), (ROSE, ROSE, PALE, ROSE)), (inner, low, (WHITE,) * 4)):
            e0, e1, e2 = (skin[r][i] for r in range(EAR_ROWS + 1))
            hinge, fold, end = mid - drop, ridge - drop, tip - drop
            tris = ((hinge, e0, fold), (fold, e0, e1), (fold, e1, end), (end, e1, e2))
            faces += [(colours[n], list(t)) for n, t in enumerate(tris)]
            edge.append((e2, end, fold, hinge))
        faces += [(PALE, [a, b, d, c]) for a, b, c, d in zip(edge[0], edge[0][1:], edge[1], edge[1][1:])]
    return faces


def _scallop_faces():
    outer, inner = _scallop_grid(False), _scallop_grid(True)
    faces = []
    for r in range(len(RADII) - 1):
        faces += [(BANDS[r], _quad(outer[r], outer[r + 1], i + 1, i)) for i in range(SAMPLES_ACROSS - 1)]
        faces += [(WHITE, _quad(inner[r], inner[r + 1], i + 1, i)) for i in range(SAMPLES_ACROSS - 1)]
    return faces + _rows_apart(outer, inner) + _ears(outer, inner)


def _tipped(faces, degrees):
    m = Matrix.Rotation(radians(degrees), 3, "X")
    return [(c, [m @ p for p in pts]) for c, pts in faces]


def scallop(ident):
    sea = S.Sea(ident, .08)
    cup = [(c, [V((p.x, p.y, -p.z)) for p in pts]) for c, pts in _scallop_faces()]          # the dome is underneath
    sea.add(S.make_shell(S.BODY, _tipped(cup, TIP_UP)))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Cockle: two closed domed valves, hinge and beaks to +Y, resting on one of them
# ----------------------------------------------------------------------------------------------------------------------
COCKLE_RIBS = 16
FAN = radians(132)                                 # either side of the front, the ribbed part of the outline
HINGE_SAMPLES = 5
COCKLE_Q = (.20, .40, .58, .74, .87, .95, 1.0)     # from the umbo to the rim
UMBO = V((0, .0070, 0))
COCKLE_H = .0180


def _outline_point(a):
    """The rim at angle a from the front (-Y): rounded in front, short and straight behind at the hinge."""
    return V((.0262 * sin(a), -(.0265 if cos(a) > 0 else .0120) * cos(a), 0))


def _cockle_angles():
    fan = [-FAN + 2 * FAN * i / (2 * COCKLE_RIBS) for i in range(2 * COCKLE_RIBS + 1)]
    back = [FAN + (TAU - 2 * FAN) * (i + 1) / (HINGE_SAMPLES + 1) for i in range(HINGE_SAMPLES)]
    return fan + back


def _cockle_point(i, a, q, side):
    """The point on rib sample i at share q from the umbo to the rim, on the upper (side 1) or lower valve. The umbo swells back over the hinge, so
    that the two valves make a heart seen from the end."""
    ridge = 0.0
    if i <= 2 * COCKLE_RIBS:
        ridge = 1.0 if i % 2 else -1.0
    rim = _outline_point(a) * (1 + .030 * ridge)
    p = UMBO.lerp(rim, q)
    backwards = max(0.0, -cos(a)) ** .6
    swell = max(0.0, 1 - q ** 2.0) ** .65 * (1 - .28 * max(0.0, cos(a)) * q)
    p.y += .0095 * backwards * sin(pi * min(1.0, q * .9 + .05))
    z = side * COCKLE_H * swell * (1 + .045 * ridge)
    if q >= 1.0:
        z = .0009 * ridge                                                        # the two edges lock in a zigzag
    return V((p.x, p.y, z))


def _valve_rows(side):
    angles = _cockle_angles()
    return [[_cockle_point(i, a, q, side) for i, a in enumerate(angles)] for q in COCKLE_Q]


def _cockle_band(r):
    """Tan with two darker growth bands."""
    return BROWN if r in (2, len(COCKLE_Q) - 2) else SAND


def _cockle_faces():
    up, down = _valve_rows(1), _valve_rows(-1)
    down[-1] = up[-1]
    n = len(up[0])
    faces = []
    for rows, side in ((up, 1), (down, -1)):
        top = UMBO + V((0, .0045, side * COCKLE_H * .99))           # the beak, leaning back over the hinge
        faces += [(SAND, [top, rows[0][i], rows[0][(i + 1) % n]]) for i in range(n)]
        for r, (a, b) in enumerate(zip(rows, rows[1:])):
            faces += [(_cockle_band(r), _quad(a, b, (i + 1) % n, i)) for i in range(n)]
    return faces


def cockle(ident):
    sea = S.Sea(ident, .05)
    sea.centred = True
    m = Matrix.Rotation(radians(-9), 3, "X")
    sea.add(S.make_shell(S.BODY, [(c, [m @ p for p in pts]) for c, pts in _cockle_faces()]))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Spiral shells lying on their side: the axis along Y, apex to +Y, the canal to -Y
# ----------------------------------------------------------------------------------------------------------------------
RING = 10
ACROSS_R, ALONG_R = .98, 1.05                       # the tube's section, in shares of its distance from the axis
MOUTH_ANGLE = radians(-40)                          # where the tube ends round the axis: low on +X, opening up and outwards


@dataclass
class Spiral:
    """The numbers of one spiral shell: whorls, the turn the tube starts at, sections a turn, growth a turn, the fall along the axis in shares of the
    distance from it, the canal's length, shoulder knobs, the lip's flare and wing, and the colours."""
    turns: float
    start: float
    steps: int
    grow: float
    fall: float
    canal: float
    knob: float
    flare: float
    wing: float
    base: str
    band: str
    bands: tuple
    lip: str
    inside: str


WHELK = Spiral(turns=6.0, start=1.5, steps=12, grow=1.55, fall=4.3, canal=1.35, knob=0.0, flare=1.08, wing=.10,
               base=SAND, band=BROWN, bands=(0, 8), lip=PALE, inside=DARK)
CONCH = Spiral(turns=5.5, start=1.5, steps=14, grow=1.65, fall=2.7, canal=1.3, knob=.42, flare=1.06, wing=1.0,
               base=PALE, band=SAND, bands=(0, 8), lip=PINK_LIP, inside="fabric_pink")


def _section(spec, t, j, scale=1.0, knob=0.0):
    """Vertex j of the tube's section at turn t."""
    size = spec.grow ** (t - spec.turns)
    a = TAU * (t - spec.turns) + MOUTH_ANGLE
    th = TAU * j / RING
    radial = size * (1 + ACROSS_R * scale * cos(th))
    y = -spec.fall * size + ALONG_R * size * scale * sin(th)
    end = max(0.0, min(1.0, (t - spec.turns + .55) / .55)) ** 1.6
    front = max(0.0, -sin(th)) ** 3
    y -= spec.canal * end * front * size
    radial += (size * .45 - radial) * end * front * .65
    if j == 1:
        radial += knob * size
        y += knob * size * .45
    return V((radial * cos(a), y, radial * sin(a)))


def _ring(spec, t, scale=1.0, knob=0.0):
    return [_section(spec, t, j, scale, knob) for j in range(RING)]


def _knobbed(spec, i, steps):
    """Blunt knobs on every other section of the last turn and a half."""
    late = i > steps - 1.5 * spec.steps and i < steps
    if not late:
        return 0.0
    return spec.knob * (1.0 if i % 2 == 0 else .12)


def _lip(spec, t, scale, wing):
    """The mouth's edge: the section flared, its outer side drawn out into a wing with a wavy edge."""
    pts = _ring(spec, t, scale)
    size = spec.grow ** (t - spec.turns)
    a = TAU * (t - spec.turns) + MOUTH_ANGLE
    out = V((cos(a), 0, sin(a)))
    for j in range(RING):
        th = TAU * j / RING
        k = max(0.0, cos(th - radians(30))) * wing * (1.0 if j % 2 else .82)
        pts[j] = pts[j] + (out + V((0, .55, 0))) * (size * k)
    return pts


def _spire(spec):
    """The faces of the tube from the apex to the mouth, then the lip and the hollow of the opening."""
    steps = int((spec.turns - spec.start) * spec.steps)
    rings = [_ring(spec, spec.start + (spec.turns - spec.start) * i / steps, knob=_knobbed(spec, i, steps)) for i in range(steps + 1)]
    first = spec.grow ** (spec.start - spec.turns)
    apex = V((0, -spec.fall * first + 1.1 * first, 0))
    faces = [(spec.base, [apex, rings[0][(j + 1) % RING], rings[0][j]]) for j in range(RING)]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(RING):
            colour = spec.band if j in spec.bands else spec.base
            faces.append((colour, _quad(a, b, (j + 1) % RING, j)))
    return faces + _mouth(rings[-1], spec)


def _thickened(spec, lip):
    """A ring a little in from the given one and ahead of it, so that the lip has thickness."""
    a = TAU * .02 + MOUTH_ANGLE
    size = spec.grow ** .02
    ahead = V((-sin(a), 0, cos(a))) * (size * .10)
    middle = sum(lip, V()) / len(lip)
    return [p.lerp(middle, .09) + ahead for p in lip]


def _mouth(last, spec):
    end = spec.turns
    lip = _lip(spec, end + .02, spec.flare, spec.wing)
    rim = _thickened(spec, lip)
    lining = _thickened(spec, last)                                             # runs ahead of the outer side, so that it cannot show through
    throat = _ring(spec, end - .02, .80)
    deep = _ring(spec, end - .18, .55)
    faces = []
    for a, b, colour in ((last, lip, spec.base), (lip, rim, spec.lip), (rim, lining, spec.lip), (lining, throat, spec.lip), (throat, deep, spec.inside)):
        faces += [(colour, _quad(a, b, (j + 1) % RING, j)) for j in range(RING)]
    faces.append((spec.inside, deep))
    return faces


def _rest(points):
    """The tilt about X that lays the spire and the last whorl on the floor together."""
    back = max(p.y for p in points)
    front = min(p.y for p in points)
    split = front + (back - front) * .62
    best = None
    for i in range(0, 50):
        m = Matrix.Rotation(radians(-i * .5), 3, "X")
        turned = [(p.y > split, (m @ p).z) for p in points]
        gap = min(z for rear, z in turned if rear) - min(z for rear, z in turned if not rear)
        if best is None or abs(gap) < best[0]:
            best = (abs(gap), m)
    return best[1]


def _spiral_shell(ident, length, spec, roll, yaw):
    """The shell given its real length along the axis, rolled about it, laid down and turned so that its side shows."""
    sea = S.Sea(ident, length)
    faces = _spire(spec)
    ys = [p.y for _, pts in faces for p in pts]
    scale = length / (max(ys) - min(ys))
    faces = [(c, [Matrix.Rotation(radians(roll), 3, "Y") @ p * scale for p in pts]) for c, pts in faces]
    down = _rest([p for _, pts in faces for p in pts])
    turn = Matrix.Rotation(radians(yaw), 3, "Z") @ down
    sea.centred = True
    sea.add(S.make_shell(S.BODY, [(c, [turn @ p for p in pts]) for c, pts in faces]))
    return sea


def whelk(ident):
    return _spiral_shell(ident, .10, WHELK, 0, -38)


def conch(ident):
    return _spiral_shell(ident, .20, CONCH, -8, -38)


# ----------------------------------------------------------------------------------------------------------------------
# Corals
# ----------------------------------------------------------------------------------------------------------------------
class _Branches:
    """A staghorn grown by forking: every branch starts inside the end of its parent."""

    def __init__(self, sea, rng):
        self.sea, self.rng, self.count = sea, rng, 0

    def grow(self, foot, heading, radius, length, depth, parent):
        rng = self.rng
        bend = V((rng.uniform(-.3, .3), rng.uniform(-.3, .3), rng.uniform(.1, .35)))
        mid = foot + heading * (length * .5)
        end = mid + (heading + bend).normalized() * (length * .5)
        self.count += 1
        name = f"branch{self.count}"
        tip = depth == 0
        radii = (radius, radius * .84, radius * (.36 if tip else .70))
        self.sea.add(_tube(name, (foot, mid, end), radii, (ROSE, PALE if tip else ROSE), 5 if depth else 4, parent))
        if tip:
            return
        side = heading.cross(V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))).normalized()
        onward = (end - mid).normalized()
        deeper = depth - 1 if depth > 1 or self.count % 3 else 0
        for sign, next_depth in ((1, depth - 1), (-1, deeper)):
            turned = (onward * .8 + side * (sign * rng.uniform(.40, .65)) + V((0, 0, .30))).normalized()
            self.grow(end - onward * (radius * .5), turned, radius * .70, length * .82, next_depth, name)


def _lumpy_base(rng):
    """An encrusting foot: rings with knobbly radii."""
    rows = ((0.0, .058), (.010, .056), (.022, .040), (.031, .018))
    rings = []
    for z, r in rows:
        rings.append([V((r * f * sin(TAU * j / 11), r * f * cos(TAU * j / 11), z * (f if z else 1)))
                      for j, f in ((j, rng.uniform(.75, 1.25)) for j in range(11))])
    return S.loft(S.BODY, rings, lambda i, j: BROWN, on="")


def branch_coral(ident):
    sea = S.Sea(ident, .35)
    rng = random.Random(5)
    sea.add(_lumpy_base(rng))
    tree = _Branches(sea, rng)
    for k in range(5):
        a = TAU * k / 5 + .4
        lean = .28 + .30 * (k % 2)
        heading = V((sin(a) * lean, cos(a) * lean, 1)).normalized()
        tree.grow(V((.024 * sin(a), .024 * cos(a), .012)), heading, .0180 - .0006 * k, .126 - .007 * k, 3, S.BODY)
    return sea


# the brain coral is a grid laid over the dome whose rows are the pattern: a narrow groove, then a wide ridge in two halves, and so on; bending the
# grid winds them, and short cuts and cross links make them fork and turn back
BRAIN_COLUMNS, BRAIN_PERIODS = 40, 11
BRAIN_ROWS = (.40, .30, .30)        # of a period: the groove, and the two halves of the ridge
BRAIN_SEED = 7
RIDGE_LIFT = .045                   # how far the crests stand out from the grooves, as a share of the radius
GROOVE_COLOUR, RIDGE_COLOUR = SAND, "leaf_dark"


def _dome_point(x, y):
    """The point of the dome over (x, y) of the unit disc, whose edge lies on the floor; a gentle lump keeps it from being a perfect dome."""
    r, a = min(1.0, (x * x + y * y) ** .5), atan2(y, x)
    up = radians(90 * (1 - r))
    lump = 1.0 + .06 * sin(3 * a + 1) * cos(up) * sin(up) * 2
    reach = .200 * cos(up) ** .7 * lump
    return V((reach * cos(a), reach * sin(a) * .9, .165 * sin(up) * lump))


def _wind(u, v):
    """(u, v) of the square grid bent into winding rows; its four edges stay where they are."""
    bent_v = v + (1 - v * v) * (.10 * sin(8.5 * u + 3.1 * v) + .045 * sin(15 * u - 5 * v + 2))
    bent_u = u + (1 - u * u) * .12 * sin(7 * v + 1)
    return bent_u, bent_v


def _brain_lines():
    """The heights v of the rows' edges, from -1 to 1, and each row's part of its period."""
    edges, parts = [-1.0], []
    for _ in range(BRAIN_PERIODS):
        for part, share in enumerate(BRAIN_ROWS):
            edges.append(edges[-1] + share * 2 / BRAIN_PERIODS)
            parts.append(part)
    edges[-1] = 1.0
    return edges, parts


def _brain_grooves(parts):
    """The cells (column, row) that are groove: the groove rows, cut here and there, with links across a ridge to the next groove."""
    rng = random.Random(BRAIN_SEED)
    rows = [j for j, part in enumerate(parts) if part == 0][1:]      # the first row is the ridge round the foot
    grooves = {(i, j) for i in range(BRAIN_COLUMNS) for j in rows}
    for low, high in zip(rows, rows[1:]):
        i = rng.randrange(2, 8)
        while i < BRAIN_COLUMNS - 2:
            grooves.update((i, j) for j in range(low, high))          # a link
            grooves.discard((i + 1, low if rng.random() < .5 else high))
            i += rng.randrange(7, 12)
    return grooves


def brain_coral(ident):
    sea = S.Sea(ident, .40)
    edges, parts = _brain_lines()
    grid = []
    for j, v in enumerate(edges):
        line = []
        for i in range(BRAIN_COLUMNS + 1):
            u, w = _wind(2 * i / BRAIN_COLUMNS - 1, v)
            p = _dome_point(u * (1 - w * w / 2) ** .5, w * (1 - u * u / 2) ** .5)
            crest = j < len(parts) and parts[j] == 2                # the edge between a ridge's two halves
            inner = 0 < i < BRAIN_COLUMNS and 0 < j < len(edges) - 1
            line.append(p * (1 + RIDGE_LIFT) if crest and inner else p)
        grid.append(line)
    grooves, faces = _brain_grooves(parts), []
    for j, (low, high) in enumerate(zip(grid, grid[1:])):
        for i in range(BRAIN_COLUMNS):
            colour = GROOVE_COLOUR if (i, j) in grooves else RIDGE_COLOUR
            a, b, c, d = low[i], low[i + 1], high[i + 1], high[i]
            halves = ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))
            faces += [(colour, list(half)) for half in halves]
    rim = grid[0][:-1] + [line[-1] for line in grid[:-1]] + grid[-1][:0:-1] + [line[0] for line in grid[:0:-1]]
    faces += [(SAND, [V((0, 0, 0)), rim[(k + 1) % len(rim)], rim[k]]) for k in range(len(rim))]
    sea.add(S.make_shell(S.BODY, faces))
    return sea


FAN_SLOTS = 32
FAN_HALF = radians(66)
FAN_ROWS = (.038, .084, .128, .172, .214, .256, .298, .338, .378)
FAN_FOOT = .060


def _fan_born(k):
    """The row at which rib k forks off: four ribs from the stem, then the gaps between them halved three times."""
    if k % 8 == 4:
        return 0
    if k % 8 == 0:
        return 2
    return 4 if k % 4 == 2 else 6


def _fan_point(rng, k, row):
    a = -FAN_HALF + 2 * FAN_HALF * (k + .5) / FAN_SLOTS + radians(rng.uniform(-1.2, 1.2))
    reach = FAN_ROWS[row] * (1 - .16 * (a / FAN_HALF) ** 2) * (rng.uniform(.95, 1.05) if row < len(FAN_ROWS) - 1 else rng.uniform(.93, 1.03))
    return V((reach * sin(a), rng.uniform(-.003, .003), FAN_FOOT + reach * cos(a)))


def _ribs(sea, points, violet):
    """The ribs, each forking off the nearest one already grown, thinning outwards."""
    names = {}
    for born in (0, 2, 4, 6):
        for k in [k for k in range(FAN_SLOTS) if _fan_born(k) == born]:
            path, parent = [points[k][r] for r in range(born, len(FAN_ROWS))], "stem"
            if born:
                near = min(names, key=lambda other, k=k: (abs(other - k), other))
                path, parent = [points[near][born - 1]] + path, names[near]
            else:
                path = [V((0, 0, .070))] + path
            radii = [max(.0016, .0062 - .00045 * (born + i)) for i in range(len(path))]
            sea.add(_tube(f"rib{k}", path, radii, violet, 3, parent))
            names[k] = f"rib{k}"


def _links(sea, points, violet):
    """Cross links between neighbouring ribs, staggered, so that the holes stay small."""
    for r in range(1, len(FAN_ROWS)):
        grown = [k for k in range(FAN_SLOTS) if _fan_born(k) <= r]
        for n, (k, j) in enumerate(zip(grown, grown[1:])):
            a, b = points[k][r], points[j][r]
            if (a - b).length < .016 and (n + r) % 2:
                continue
            sea.add(_tube(f"link{k}_{r}", (a, b), (.0018, .0018), violet, 3, f"rib{k}"))


def fan_coral(ident):
    sea = S.Sea(ident, .45)
    rng = random.Random(11)
    violet = (VIOLET,)
    hold = [V((0, 0, z)) for z in (0.0, .010, .022)]
    sea.add(_tube(S.BODY, hold, (.052, .038, .016), violet, 8, ""))
    stem = (V((0, 0, .012)), V((.003, 0, .042)), V((0, 0, .080)))
    sea.add(_tube("stem", stem, (.016, .012, .008), violet, 6, S.BODY))
    points = [[_fan_point(rng, k, r) for r in range(len(FAN_ROWS))] for k in range(FAN_SLOTS)]
    _ribs(sea, points, violet)
    _links(sea, points, violet)
    return sea
