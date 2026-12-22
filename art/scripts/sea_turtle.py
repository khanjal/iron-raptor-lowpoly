"""The green turtle. The shell is 1 m long (u runs from its front, 0, to its back, 1) with real plates: each a seam ring round a light middle."""

from math import cos, pi, sin

import sea_rig
import sea_shapes as S

SHELL_L = 1.0
HALF = [(0, .10), (.05, .22), (.15, .33), (.30, .395), (.45, .40), (.60, .37), (.75, .30), (.88, .19), (.96, .09), (1.0, .03)]
CROWN = [(0, .03), (.15, .15), (.35, .24), (.50, .25), (.70, .20), (.88, .10), (1.0, .02)]
SEAMS = [.05, .22, .41, .60, .78, .95]
RIM = .83                            # of the half width, where the rim plates begin
RIM_PLATES = 11
EDGE = .025                          # the thickness of the rim's edge
NECK, HEAD, HEAD_SHELL = "Neck", "Head", "head"
SKIN, SEAM, PLASTRON = S.BROWN, "linen", S.CREAM   # each area has a swatch of its own, so it can be painted apart
RIM_COLOUR = "wood_dark"
UNDER_SEAM = "tan"


def _interp(table, u):
    for (a, x), (b, y) in zip(table, table[1:]):
        if u <= b:
            return x + (y - x) * max(0.0, (u - a) / (b - a))
    return table[-1][1]


def _height(x, u):
    """The shell's top over the rim: a flattened arch, flaring at the rim."""
    a = min(1.0, abs(x) / _interp(HALF, u))
    crown = _interp(CROWN, u)
    if a <= RIM:
        return crown * (.30 + .70 * max(0.0, 1 - (a / RIM) ** 2) ** .62)
    return crown * .30 * (1 - a) / (1 - RIM)


def _outline():
    """RIM_PLATES * 2 + 1 points evenly along the left edge from the front centre to the back centre, as (x, u)."""
    line = [(0.0, 0.0)] + [(w, u) for u, w in HALF] + [(0.0, 1.0)]
    lengths = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(line, line[1:])]
    total, out = sum(lengths), []
    count = RIM_PLATES * 2
    for i in range(count + 1):
        want, k = total * i / count, 0
        while k < len(lengths) - 1 and want > lengths[k]:
            want -= lengths[k]
            k += 1
        t = min(1.0, want / lengths[k])
        out.append(tuple(line[k][j] + (line[k + 1][j] - line[k][j]) * t for j in range(2)))
    out[0], out[-1] = (0.0, 0.0), (0.0, 1.0)
    return out


def _inner(point):
    x, u = point
    return (x * RIM, u + (.5 - u) * .065)


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


LONG = .09                           # an edge longer than this gets a point in its middle


def _split(poly, closed=True):
    """The polygon with a middle added to every long edge, so it follows the dome and neighbours share the same points."""
    out = []
    for a, b in zip(poly, poly[1:] + (poly[:1] if closed else [])):
        out.append(a)
        if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 > LONG ** 2:
            out.append(_mid(a, b))
    return out if closed else out + [poly[-1]]


def _mirror(poly):
    return [(-x, u) for x, u in poly]


def _centre_half(u, nominal):
    return min(nominal, .72 * RIM * _interp(HALF, u))


def _nearest(knots, u):
    return min(range(len(knots)), key=lambda i: abs(knots[i][1] - u))


def _centre_plates(knots, front, back, mids):
    """The five centre hexagons; the first and last reach the rim."""
    plates = []
    for k in range(5):
        a, b = SEAMS[k], SEAMS[k + 1]
        hip = (_centre_half(mids[k], .17), mids[k])
        start = knots[front] if k == 0 else (_centre_half(a, .11), a)
        end = knots[back] if k == 4 else (_centre_half(b, .11), b)
        left = [start, hip, end]
        ring = left + (knots[back + 1:] + _mirror(knots[back + 1:-1][::-1]) if k == 4 else []) + _mirror(left[::-1])
        if k == 0:
            ring += _mirror(knots[1:front][::-1]) + knots[:front]
        plates.append(_dedupe(ring))
    return plates


def _dedupe(poly):
    out = []
    for p in poly:
        if not out or (abs(p[0] - out[-1][0]) > 1e-6 or abs(p[1] - out[-1][1]) > 1e-6):
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-6 and abs(out[0][1] - out[-1][1]) < 1e-6:
        out.pop()
    return out


def _side_plates(knots, front, back, mids):
    """The four pairs of side plates, whose seams start at the hexagons' middles, and the small ones ahead of and behind them."""
    cut = [_nearest(knots, m) for m in mids]
    hips = [(_centre_half(m, .17), m) for m in mids]
    seams = [(_centre_half(u, .11), u) for u in SEAMS]
    plates = []
    for k in range(4):
        plates.append([hips[k], seams[k + 1], hips[k + 1]] + knots[cut[k]:cut[k + 1] + 1][::-1])
    plates.append([hips[0]] + knots[front:cut[0] + 1][::-1])
    plates.append([hips[4]] + knots[cut[4]:back + 1])
    return plates + [_mirror(p[::-1]) for p in plates]


def _rim_plates(outline, knots):
    plates = []
    for j in range(RIM_PLATES):
        i = 2 * j
        plates.append(outline[i:i + 3] + knots[i:i + 3][::-1])
    return plates + [_mirror(p[::-1]) for p in plates]


class _Dome:
    def __init__(self, sea, edge_points):
        self.sea = sea
        self.flat = {self._key(p) for p in edge_points}

    @staticmethod
    def _key(p):
        return (round(abs(p[0]), 5), round(p[1], 5))

    def point(self, p, drop=0.0):
        z = 0.0 if self._key(p) in self.flat else _height(*p)
        return self.sea.pt(p[0], p[1], z - drop)

    def plate(self, poly, middle, seam=S.DARK, scale=.80):
        """A seam ring and a light middle of a few facets."""
        ring = _split(poly)
        cx = sum(p[0] for p in ring) / len(ring)
        cu = sum(p[1] for p in ring) / len(ring)
        inner = [(cx + (x - cx) * scale, cu + (u - cu) * scale) for x, u in ring]
        centre = self.sea.pt(cx, cu, _height(cx, cu) + .006)
        faces = []
        for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            k = (i + 1) % len(ring)
            faces.append((seam, [self.point(a), self.point(b), self.point(inner[k]), self.point(inner[i])]))
            faces.append((middle, [self.point(inner[i]), self.point(inner[k]), centre]))
        return faces


def _cross_seam(k, j, colour, quad):
    """One underside face; every fifth row is split along its length, its front half a seam. The two outer columns only take the new point."""
    a, b, c, d = quad
    if k % 5 != 3:
        return [(colour, [a, b, c, d])]
    left, right = a.lerp(d, .5), b.lerp(c, .5)
    if j == 0:
        return [(colour, [a, b, right, c, d])]
    if j == 4:
        return [(colour, [a, b, c, d, left])]
    return [(UNDER_SEAM, [a, b, right, left]), (colour, [left, right, c, d])]


def _underside(dome, left):
    """The flat pale underside, a narrow seam down its middle, and the rim's edge."""
    faces = []
    right = _mirror(left)
    for side in (left, right):
        for a, b in zip(side, side[1:]):
            faces.append((RIM_COLOUR, [dome.point(a), dome.point(b), dome.point(b, EDGE), dome.point(a, EDGE)]))
    sea = dome.sea

    def row(p):
        x, u = p
        inner = (x * .55, u + (.5 - u) * .12)
        seam = min(.004, inner[0] * .5)
        deep = -EDGE - .025
        xs = (inner[0], seam, -seam, -inner[0])
        return [dome.point((x, u), EDGE)] + [sea.pt(v, inner[1], deep) for v in xs] + [dome.point((-x, u), EDGE)]

    rows = [row(p) for p in left[1:-1]]
    colours = (PLASTRON, PLASTRON, UNDER_SEAM, PLASTRON, PLASTRON)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        for j, colour in enumerate(colours):
            faces.extend(_cross_seam(k, j, colour, (a[j], a[j + 1], b[j + 1], b[j])))
    for end, row_ in ((left[0], rows[0]), (left[-1], rows[-1])):
        tip = dome.point(end, EDGE)
        for j in range(5):
            faces.append((PLASTRON, [tip, row_[j], row_[j + 1]]))
    return faces


def _shell(sea):
    outline = _outline()
    knots = [_inner(p) for p in outline]
    front = next(i for i, p in enumerate(knots) if p[0] >= .10)
    back = len(knots) - 1 - next(i for i, p in enumerate(knots[::-1]) if p[0] >= .07)
    mids = [(a + b) / 2 for a, b in zip(SEAMS, SEAMS[1:])]
    left = _split(outline, closed=False)
    dome = _Dome(sea, left)
    faces = []
    for i, poly in enumerate(_centre_plates(knots, front, back, mids)):
        faces += dome.plate(poly, S.LEAF_DARK if i % 2 else S.OLIVE)
    for i, poly in enumerate(_side_plates(knots, front, back, mids)):
        faces += dome.plate(poly, S.OLIVE if i % 2 else S.LEAF_DARK)
    for poly in _rim_plates(outline, knots):
        faces += dome.plate(poly, RIM_COLOUR, scale=.72)
    return S.make_shell(S.BODY, faces + _underside(dome, left))


def _head(sea):
    """Neck and head in one loft, from inside the shell to the blunt beak (u is negative ahead of the shell)."""
    rows = [(-.245, .020, -.014, .028), (-.232, .046, -.026, .050), (-.200, .072, -.040, .068), (-.150, .086, -.048, .077),
            (-.090, .078, -.046, .068), (-.050, .058, -.042, .052), (-.010, .052, -.040, .052), (.06, .060, -.035, .066),
            (.14, .050, -.030, .060)]
    stations = [S.Station(*r, p=2.3, axis=(r[1] + r[2]) / 2 - .008) for r in rows]

    def coat(u, band):
        if u < -.195 and band >= 3:
            return S.DARK if band == 3 else S.GOLD
        return SEAM if band >= 4 else SKIN

    sh = S.body(sea, stations, coat, 12, name=HEAD_SHELL, kind=S.JAW, on=S.BODY, cap=SKIN)
    scales = [i for i, f in enumerate(sh.faces) if len(f) == 4 and sh.colours[i] == SKIN
              and -.20 < sum(sh.verts[v].y for v in f) / 4 + .5 < -.04]
    for i in scales:
        sh.colours[i] = SEAM
        S.inset(sh, i, .80, SKIN)
    return sh


def _flipper(sea, name, root, direction, length, chords, thick, sweep, droop, bulge):
    """A flipper from `root` along `direction` (x, u), curving back by `sweep` and drooping; chords: [(share of the span, chord)].
    bulge pushes the leading edge forward near the root."""
    dx, du = direction
    norm = (dx * dx + du * du) ** .5
    dx, du = dx / norm, du / norm
    rows = []
    for share, chord in chords:
        far = share * length
        x = root[0] + dx * far
        u = root[1] + du * far + sweep * share * share
        z = root[2] - droop * share
        ahead = chord / 2 + bulge * sin(pi * min(1.0, share / .6))
        lead = sea.pt(x + du * ahead, u - dx * ahead, z)
        trail = sea.pt(x - du * chord / 2, u + dx * chord / 2, z)
        rows.append((lead, trail, thick * (1 - .8 * share)))
    sh = S.blade(name, rows, S.Z, SKIN, PLASTRON)
    for i in sh.tags["top"]:
        sh.colours[i] = SEAM
        S.inset(sh, i, .78, SKIN)
    tip = (root[0] + dx * length, root[1] + du * length + sweep, root[2] - droop)
    return sh, sea.pt(*tip)


FRONT_ROOT = (.268, .19, -.022)
HIND_ROOT = (.14, .84, -.016)
FRONT_CHORDS = [(0, .15), (.16, .19), (.34, .205), (.55, .175), (.74, .130), (.89, .085), (.97, .045), (1.0, .015)]
HIND_CHORDS = [(0, .09), (.3, .125), (.6, .16), (.82, .14), (.95, .08), (1.0, .03)]


def _flippers(sea):
    body = sea_rig.rigid(sea_rig.BODY_BONE)
    specs = [("FlipF", FRONT_ROOT, (.82, .50), .62, FRONT_CHORDS, .040, .09, .030, .050, 3),
             ("FlipH", HIND_ROOT, (.58, .72), .30, HIND_CHORDS, .026, .0, .022, .0, 2)]
    for name, root, direction, length, chords, thick, sweep, droop, bulge, bones in specs:
        sh, tip = _flipper(sea, name, root, direction, length, chords, thick, sweep, droop, bulge)
        start = sea.pt(*root)

        def skin_for(tag, start=start, tip=tip, name=name, bones=bones):
            flip = 1 if tag == "L" else -1
            a, b = (S.V((p.x * flip, p.y, p.z)) for p in (start, tip))
            return sea_rig.limb(sea, f"{name}_{tag}", [a.lerp(b, i / bones) for i in range(bones + 1)], sea_rig.BODY_BONE, body)

        S.pair(sea, sh, skin_for)


def _tail(sea):
    rows = [(.90, .000, -.030, .040), (.98, -.006, -.028, .026), (1.05, -.014, -.026, .012), (1.08, -.019, -.024, .003)]
    return S.body(sea, [S.Station(*r, p=2.0) for r in rows], lambda u, band: SKIN, 8, name="tail", kind=S.FIN, on=S.BODY)


def _bones(sea):
    """Neck and Head chain out of the front; returns the neck-and-head skin."""
    sea.bones.append((NECK, sea.pt(0, .12, .005), sea_rig.BODY_BONE))
    sea.bones.append((HEAD, sea.pt(0, -.06, .006), NECK))
    low, high = sea.pt(0, .06, 0).y, sea.pt(0, -.09, 0).y

    def skin(co):
        k = min(1.0, max(0.0, (low - co.y) / (low - high)))
        if k < .5:
            return {sea_rig.BODY_BONE: 1 - 2 * k, NECK: 2 * k}
        return {NECK: 2 - 2 * k, HEAD: 2 * k - 1}

    return skin


def _flap(p, tag, side, angles, pitch):
    """A flipper's bones take the absolute lift angles of `angles` (up is positive); pitch turns the outer part, leading edge down when positive."""
    before = 0.0
    for i, angle in enumerate(angles):
        name = f"FlipF_{tag}{i}"
        if i:
            p.turn(name, (1, 0, 0), pitch / (len(angles) - 1))
        p.turn(name, (0, 1, 0), -side * (angle - before))
        before = angle


def _swim(p, t):
    w = 2 * pi * t
    p.move(sea_rig.BODY_BONE, (0, 0, -.02 * sin(w)))
    angles = [-2.5 + 37.5 * sin(w - lag) for lag in (0.0, pi / 6, pi / 3)]
    for side, tag in ((1, "L"), (-1, "R")):
        _flap(p, tag, side, [angles[0] * .8, angles[1], angles[2]], -18 * cos(w))
        p.turn(f"FlipH_{tag}0", (0, 1, 0), -side * 8 * sin(w - 1.6))
        p.turn(f"FlipH_{tag}1", (0, 1, 0), -side * 8 * sin(w - 2.4))
    p.turn(NECK, (1, 0, 0), 3 * sin(w))


def _idle(p, t):
    w = 2 * pi * t
    p.move(sea_rig.BODY_BONE, (0, 0, -.006 * sin(w)))
    for side, tag in ((1, "L"), (-1, "R")):
        _flap(p, tag, side, [8 * sin(w), 8 * sin(w - .5) + 2, 8 * sin(w - 1.0) + 3], -5 * cos(w))
        p.turn(f"FlipH_{tag}0", (0, 0, 1), side * 6 * sin(w - 1.0))
        p.turn(f"FlipH_{tag}1", (0, 1, 0), -side * 4 * sin(w - 1.8))
    p.turn(NECK, (0, 0, 1), 6 * sin(w))
    p.turn(HEAD, (0, 0, 1), 8 * sin(w - .5))
    p.turn(HEAD, (1, 0, 0), 3 * sin(2 * w))


def green_turtle(ident):
    sea = S.Sea(ident, SHELL_L)
    sea.centred = True
    body = sea_rig.rigid(sea_rig.BODY_BONE)
    neck = _bones(sea)
    sea.add(_shell(sea), body)
    sea.add(_head(sea), neck)
    S.eyes(sea, HEAD_SHELL, -.155, .030, .026, S.DARK, S.BLACK, sea_rig.rigid(HEAD), rim=S.CREAM)
    _flippers(sea)
    sea.add(_tail(sea), body)
    sea.clips = [("Swim", _swim, 48, sea_rig.FPS), ("Idle", _idle, 72, sea_rig.FPS)]
    return sea
