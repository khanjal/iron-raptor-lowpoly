"""The octopus and the moon jellyfish. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from dataclasses import dataclass
from math import atan2, cos, pi, radians, sin

from mathutils import Quaternion

import sea_rig
import sea_shapes as S
import sea_whales

V, TAU = S.V, 2 * pi

# ----------------------------------------------------------------------------------------------------------------------
# Common octopus (metres)
# ----------------------------------------------------------------------------------------------------------------------
SKIN, UNDER, BLOTCH, SUCKER = "terracotta", "pink", "rust", "cream"
# the head, front to back: (y, z, half width, half height); then the bag of the mantle along an axis tipped up 30 degrees: (distance, half width, half height)
HEAD_RINGS = ((-.074, .066, .018, .014), (-.058, .078, .046, .034), (-.026, .092, .062, .046), (.006, .097, .052, .044), (.028, .102, .040, .038))
MANTLE_FOOT = V((0, .036, .108))
MANTLE_AXIS = V((0, cos(radians(30)), sin(radians(30))))
MANTLE_RINGS = ((.022, .056, .052), (.058, .078, .072), (.102, .083, .076), (.142, .080, .073), (.176, .065, .060), (.198, .042, .039),
                (.209, .014, .013))
BODY_N = 12
BLOTCHES = ((5, 1), (6, 3), (7, 1), (8, 2), (9, 0), (6, 0), (2, 2), (8, 4))        # (stretch, band)
UNEVEN = (1.15, .75, 1.0, .85, 1.1, .7)
MANTLE = "Mantle"
ARM_LENGTH = .60
ARM_U = (0, .08, .16, .24, .33, .42, .51, .60, .68, .755, .825, .89, .95, 1)
ARM_JOINTS = (0, .09, .19, .30, .43, ARM_LENGTH)
ROOT_GIRTH, ROOT_END = .84, .096                   # the share of its girth an arm keeps at the root, and how far out it has all of it
SUCKERS = range(8, 12)                              # stretches with suckers, on the pairs whose tips turn up
# per pair, front to back: (degrees from the front, how far the last quarter curls, how high the tip lifts, how far the underside turns out)
ARMS = ((22.5, 340, .060, 165), (67.5, 310, 0.0, 0), (112.5, 345, .050, 165), (157.5, 310, 0.0, 0))
# the Swim clip (degrees): the axis below level, the arms' angle off it shut and open, the body's and mantle's turn; the share of the loop spent opening
# and each outer bone's delay, in loops
AXIS_TILT, OPEN, BODY_PITCH, MANTLE_BEND = 10, 60, -75, 45
CLOSED = (58, 34, 21, 14, 13)          # per bone: the arm roots stand wider, so that the eight thick ends do not run into one another
SECTORS = (157.5, 112.5, 67.5, 22.5) # per pair, degrees round the axis from below, the front pair on top as its roots are, so none cross
OPENING, LAG = .65, .05
WEB_S = ((.060, .94), (.130, .85), (.200, .76))      # (distance along the arms, how far out the web between two of them reaches)


def _smooth(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def _radius(s):
    """The arm's half width at s; a little drawn in at the root, inside the web, so that eight of them fit round the shut bundle."""
    neck = ROOT_GIRTH + (1 - ROOT_GIRTH) * _smooth((s - ROOT_END / 2) / (ROOT_END / 2))
    return (.0050 + .0230 * max(0.0, 1 - s / ARM_LENGTH) ** .8) * neck


@dataclass
class Arm:
    tag: str
    path: list                 # centre points, finely spaced
    lengths: list              # arclength at each
    out: V
    twist: float

    def at(self, s):
        for i in range(1, len(self.path)):
            if s <= self.lengths[i]:
                k = (s - self.lengths[i - 1]) / (self.lengths[i] - self.lengths[i - 1])
                return self.path[i - 1].lerp(self.path[i], k)
        return self.path[-1]

    def along(self, co):
        """The arclength of the centre line's point nearest to co."""
        best = min(range(len(self.path)), key=lambda i: (self.path[i] - co).length_squared)
        return self.lengths[best]

    def bones(self):
        return [f"Arm{self.tag}{i}" for i in range(len(ARM_JOINTS) - 1)]

    def skin(self, co):
        s = self.along(co)
        names = self.bones()
        if s < .06:
            k = s / .06
            return {sea_rig.BODY_BONE: 1 - k, names[0]: k}
        return sea_rig.between([(a + b) / 2 for a, b in zip(ARM_JOINTS, ARM_JOINTS[1:])], names, s)


def _heading(s, curl):
    """How far the arm's heading has swung at s, in degrees: out to one side, back past it, then the spiral of the last quarter."""
    u = s / ARM_LENGTH
    swing = 25 * _smooth((u - .12) / .26) - 35 * _smooth((u - .42) / .32)
    return swing - curl * (max(0.0, u - .68) / .32) ** 1.4


def _arm_path(degrees, curl, lift, side):
    a = radians(degrees)
    point = V((side * sin(a) * .020, -cos(a) * .020, .070))
    path, lengths, steps = [point], [0.0], 200
    ds = ARM_LENGTH / steps
    for i in range(1, steps + 1):
        s = i * ds
        yaw = a + radians(_heading(s, curl))
        z = .070 + (_radius(s) + .0005 - .070) * _smooth(s / (.45 * ARM_LENGTH)) + lift * _smooth((s / ARM_LENGTH - .74) / .24)
        flat = (ds * ds - min(ds * ds, (z - point.z) ** 2)) ** .5
        point = V((point.x + side * sin(yaw) * flat, point.y - cos(yaw) * flat, z))
        path.append(point)
        lengths.append(s)
    return V((side * sin(a), -cos(a), 0)), path, lengths


def _arm_ring(arm, i):
    """Eight corners: seven sides with a midpoint under, so the underside is two flat strips for the suckers. Towards a lifted tip the arm
    rolls so that its underside shows."""
    s = ARM_U[i] * ARM_LENGTH
    centre = arm.at(s)
    ahead = (arm.at(min(ARM_LENGTH, s + .006)) - arm.at(max(0, s - .006))).normalized()
    down = V((0, 0, -1))
    down = (down - ahead * ahead.dot(down)).normalized()
    roll = arm.twist * _smooth((ARM_U[i] - .42) / .30)
    down = Quaternion(ahead, radians(roll)) @ down
    side = ahead.cross(down)
    pts = []
    for j in range(7):
        t = TAU * (j + .5) / 7
        pts.append(centre + down * (_radius(s) * cos(t)) + side * (_radius(s) * sin(t)))
    pts.insert(0, (pts[0] + pts[-1]) / 2)
    return pts


def _arm_colour(i, j):
    return UNDER if j in (0, 7) and i >= 0 else SKIN          # the two halves of the flat underside


def _arm(sea, arm):
    rings = [_arm_ring(arm, i) for i in range(len(ARM_U))]
    sh = S.loft(f"arm_{arm.tag}", rings, _arm_colour, on="web")
    if arm.twist:
        for i in SUCKERS:
            for j in (0, 7):
                along = (rings[i + 1][0] - rings[i][0]).normalized()
                S.patch(sh, 2 + i * 8 + j, SUCKER, .80, along)
    sea.add(sh, arm.skin)


def _arms(sea):
    arms = []
    for n, (degrees, curl, lift, twist) in enumerate(ARMS):
        for side, tag in ((1, f"L{n}"), (-1, f"R{n}")):
            out, path, lengths = _arm_path(degrees, curl, lift, side)
            arm = Arm(tag, path, lengths, out, side * twist)
            parent = sea_rig.BODY_BONE
            for bone, s in zip(arm.bones(), ARM_JOINTS):
                sea.bones.append((bone, arm.at(s), parent))
                parent = bone
            arms.append(arm)
    return sorted(arms, key=lambda a: atan2(a.out.x, -a.out.y) % TAU)          # round the crown from the front


def _web_rows(arms, s, reach):
    """The upper and lower points of the web at s along the arms, one pair to each of the sixteen spokes: an even spoke is an arm, an odd one the
    sagging skin between two, which stops short."""
    spokes = []
    for k in range(16):
        p = arms[k // 2].at(s).copy()
        if k % 2:
            p = (p + arms[(k // 2 + 1) % 8].at(s)) / 2
            p = V((p.x * reach, p.y * reach, p.z * reach))
        spokes.append(p)
    lift = .006
    return [[V((p.x, p.y, max(.004, p.z + dz))) for p in spokes] for dz in (lift if reach > .75 else .003, -.001 - lift / 2 if reach > .75 else -.002)]


def _round(low, high, colour):
    """The band of sixteen quads between two rows round the crown."""
    return [(colour, S._handed([low[k], low[(k + 1) % 16], high[(k + 1) % 16], high[k]])) for k in range(16)]


def _web_faces(top, bottom):
    faces = []
    for grid, centre, colour in ((top, V((0, 0, .088)), SKIN), (bottom, V((0, 0, .050)), UNDER)):
        faces += [(colour, [centre, grid[0][k], grid[0][(k + 1) % 16]]) for k in range(16)]
        for low, high in zip(grid, grid[1:]):
            faces += _round(low, high, colour)
    return faces + _round(top[-1], bottom[-1], SKIN)


def _web_skin(arms, place):
    def skin(co):
        k, r = place.get(tuple(round(c, 5) for c in co), (0, 0))
        if r == 0:
            return {sea_rig.BODY_BONE: 1.0}
        ends = [arms[k // 2]] if k % 2 == 0 else [arms[k // 2], arms[(k // 2 + 1) % 8]]
        out = {}
        for arm in ends:
            for bone, w in arm.skin(arm.at(r)).items():
                out[bone] = out.get(bone, 0.0) + w / len(ends)
        return out

    return skin


def _web(sea, arms):
    top, bottom, place = [], [], {}
    for s, reach in WEB_S:
        rows = _web_rows(arms, s, reach)
        top.append(rows[0])
        bottom.append(rows[1])
        place.update({tuple(round(c, 5) for c in q): (k, s) for row in rows for k, q in enumerate(row)})
    sea.add(S.make_shell("web", _web_faces(top, bottom), on=S.BODY), _web_skin(arms, place))


def _body_rings():
    rings = []
    for y, z, wide, high in HEAD_RINGS:
        rings.append([V((wide * sin(TAU * (j + .5) / BODY_N), y, z + high * cos(TAU * (j + .5) / BODY_N))) for j in range(BODY_N)])
    up = V((0, -MANTLE_AXIS.z, MANTLE_AXIS.y))
    for d, wide, high in MANTLE_RINGS:
        c = MANTLE_FOOT + MANTLE_AXIS * d
        rings.append([c + S.X * (wide * sin(TAU * (j + .5) / BODY_N)) + up * (high * cos(TAU * (j + .5) / BODY_N)) for j in range(BODY_N)])
    return rings


def _body(sea):
    rings = _body_rings()

    def colour(i, j):
        return UNDER if i >= 0 and S.band_of(j, BODY_N) >= 5 else SKIN

    sh = S.loft(S.BODY, rings, colour, on="")
    for stretch, band in BLOTCHES:
        for j in range(BODY_N):
            if S.band_of(j, BODY_N) == band:
                S.patch(sh, 2 + stretch * BODY_N + j, BLOTCH, .80, MANTLE_AXIS, UNEVEN[stretch % 3:] + UNEVEN[:stretch % 3])
    sea.bones.append((MANTLE, MANTLE_FOOT.copy(), sea_rig.BODY_BONE))

    def skin(co):
        k = _smooth(((co - MANTLE_FOOT).dot(MANTLE_AXIS) + .010) / .05)
        return {sea_rig.BODY_BONE: 1 - k, MANTLE: k}

    sea.add(sh, skin)


def _bar_eye(name, centre, normal, host):
    """A golden dome with a level black bar, laid on the eye mound with its rim sunk."""
    out = V(normal).normalized()
    u = out.cross(S.Z).normalized()
    v = u.cross(out).normalized()
    if v.z < 0:
        v = -v
    r = .0165

    def ring(a, b, h):
        flat = [centre + u * (a * cos(TAU * (j + .5) / 8)) + v * (b * sin(TAU * (j + .5) / 8)) for j in range(8)]
        return [S._onto((host,), p, out, 3 * r) + out * h for p in flat]

    rings = [ring(r * .8, r * .8, -.006), ring(r, r, -.0012), ring(r * .82, r * .74, .0040), ring(r * .74, r * .26, .0056)]
    faces = [(BLOTCH, rings[0]), (S.BLACK, rings[-1])]
    for a, b, colour in zip(rings, rings[1:], (BLOTCH, S.GOLD, S.GOLD)):
        faces += [(colour, [a[j], a[(j + 1) % 8], b[(j + 1) % 8], b[j]]) for j in range(8)]
    return S.make_shell(name, faces, S.EYE, host.name)


def _eyes(sea):
    skin = sea_rig.rigid(sea_rig.BODY_BONE)
    axis = V((.62, -.16, .77)).normalized()
    foot = V((.036, -.004, .118))
    mound = sea_whales.knob("mound_L", S.BODY, foot, axis, .037, .026, SKIN, 8)
    mound.kind = S.FIN
    look = V((.84, -.36, .40)).normalized()
    eye = _bar_eye("eye_L", foot + axis * .016 + look * .0190, look, mound)
    for shell, name in ((mound, "mound_R"), (eye, "eye_R")):
        sea.add(shell, skin)
        other = S.mirrored(shell, name)
        if name == "eye_R":
            other.on = "mound_R"
        sea.add(other, skin)


def _funnel(sea):
    """The siphon, on one side below the mantle as in life."""
    path = (V((.030, .064, .100)), V((.060, .050, .090)), V((.074, .033, .082)))
    ahead = (path[-1] - path[0]).normalized()
    a = ahead.cross(S.Z).normalized()
    b = a.cross(ahead)
    rings = [[p + a * (r * cos(TAU * j / 6)) + b * (r * sin(TAU * j / 6)) for j in range(6)] for p, r in zip(path, (.022, .014, .009))]
    sh = S.loft("funnel", rings, lambda i, j: S.DARK if i == len(rings) - 1 else SKIN)
    sea.add(sh, sea_rig.rigid(sea_rig.BODY_BONE))


def _idle(arms):
    def pose(p, t):
        w = TAU * t
        p.turn(MANTLE, (1, 0, 0), 4 * sin(w))
        p.move(MANTLE, (0, 0, .004 * (1 - cos(w)) / 2))
        for arm in arms:
            n = int(arm.tag[1])
            side = 1 if arm.tag[0] == "L" else -1
            curl = side * sin(w - n * TAU * 3 / 8)
            for bone, degrees in zip(arm.bones()[2:], (7, 16, 22)):
                p.turn(bone, (0, 0, 1), degrees * curl)

    return pose


def _trail(arm, opening):
    """The direction and the underside of an arm trailing behind, `opening` degrees off the swim axis, which dips a little below level. Each arm keeps
    its own sector round that axis."""
    a = radians(SECTORS[int(arm.tag[1])])
    side = 1 if arm.tag[0] == "L" else -1
    dip = radians(AXIS_TILT)
    line = V((0, -cos(dip), -sin(dip)))
    across = V((0, -sin(dip), cos(dip)))
    radial = V((side * sin(a), 0, 0)) - across * cos(a)
    o = radians(opening)
    return line * cos(o) + radial * sin(o), line * sin(o) - radial * cos(o)


def _opening(t, closed):
    """Degrees off the axis: opening slowly like an umbrella for the first OPENING of the loop, then snapping shut."""
    t %= 1.0
    k = _smooth(t / OPENING) if t < OPENING else 1 - _smooth((t - OPENING) / (1 - OPENING))
    return closed + (OPEN - closed) * k


def _swim(arms):
    """Jet propulsion, mantle first: the outer bones follow the inner ones late, so the arms bow out as they open and stream straight when shut."""
    def pose(p, t):
        p.rot[sea_rig.BODY_BONE] = Quaternion((1, 0, 0), radians(BODY_PITCH))
        surge = .03 * cos(TAU * (t - .05))                   # thrown forward as the arms shut, drifting back while they open
        p.move(sea_rig.BODY_BONE, (0, surge, .13))
        p.turn(MANTLE, (1, 0, 0), MANTLE_BEND - 3 * cos(TAU * (t - .05)))
        for arm in arms:
            before = p.rot[sea_rig.BODY_BONE]
            for i, bone in enumerate(arm.bones()):
                chord = arm.at(ARM_JOINTS[i + 1]) - arm.at(ARM_JOINTS[i])
                now, down = _trail(arm, _opening(t - LAG * i, CLOSED[i]))
                absolute = sea_rig.swing(chord, (0, 0, -1), now, down)
                p.rot[bone] = before.inverted() @ absolute
                before = absolute

    return pose


def octopus(ident):
    sea = S.Sea(ident, .9)
    _body(sea)
    arms = _arms(sea)
    _web(sea, arms)
    for arm in arms:
        _arm(sea, arm)
    _eyes(sea)
    _funnel(sea)
    sea.clips = [("Swim", _swim(arms), 40, sea_rig.FPS), ("Idle", _idle(arms), 96, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Moon jellyfish (metres; z 0 at the rim, the whole lifted to the floor at the end)
# ----------------------------------------------------------------------------------------------------------------------
GLASS, RING_PINK, STOMACH, TENTACLE, ARM_PALE = "clear_water", "fabric_pink", "alien_violet", "cream", "pink"
CUSHION = "stomach"                                  # the shell the rings and arms hang on
BELL_N = 32
# (radius, height) from just below the crown to the rim, then the inner skin back up
OUTER = ((.040, .126), (.078, .111), (.111, .086), (.136, .052), (.148, .020), (.150, 0.0))
INNER = ((.147, .000), (.140, .020), (.126, .048), (.101, .076), (.068, .101), (.030, .116))
APEX, INNER_APEX = .130, .120
RIM_PIVOT = .075


def _bell_ring(radius, z, scallop=0.0):
    pts = []
    for j in range(BELL_N):
        a = TAU * j / BELL_N
        notch = scallop if j % 2 else 0.0
        r = radius * (1 - notch)
        pts.append(V((r * sin(a), r * cos(a), z + .1 * notch)))
    return pts


def _rim_names():
    return [f"Rim{k}" for k in range(8)]


def _direction(k):
    a = TAU * k / 8
    return V((sin(a), cos(a), 0))


def _round_skin(names, angle):
    """Weights of the two of the eight directions either side of `angle`."""
    k = angle / (TAU / 8)
    i = int(k // 1)
    f = k - i
    return {names[i % 8]: 1 - f, names[(i + 1) % 8]: f}


def _rim_skin(co):
    k = _smooth(((co.x * co.x + co.y * co.y) ** .5 - .045) / .09)
    out = {b: w * k for b, w in _round_skin(_rim_names(), atan2(co.x, co.y) % TAU).items()}
    out[sea_rig.BODY_BONE] = 1 - k
    return out


def _bell(sea):
    for k, name in enumerate(_rim_names()):
        sea.bones.append((name, _direction(k) * RIM_PIVOT + V((0, 0, .085)), sea_rig.BODY_BONE))
    order = [_bell_ring(r, z, .05 if i == len(OUTER) - 1 else 0.0) for i, (r, z) in enumerate(OUTER)]
    order += [_bell_ring(r, z, .05 if i == 0 else 0.0) for i, (r, z) in enumerate(INNER)]
    faces = [(GLASS, [V((0, 0, APEX)), order[0][j], order[0][(j + 1) % BELL_N]]) for j in range(BELL_N)]
    faces += [(GLASS, [V((0, 0, INNER_APEX)), order[-1][(j + 1) % BELL_N], order[-1][j]]) for j in range(BELL_N)]
    for a, b in zip(order, order[1:]):
        faces += [(GLASS, S._handed([a[j], a[(j + 1) % BELL_N], b[(j + 1) % BELL_N], b[j]])) for j in range(BELL_N)]
    sea.add(S.make_shell(S.BODY, faces), _rim_skin)


def _tube(name, path, radii, colour, n, on):
    rings = []
    for i, (p, r) in enumerate(zip(path, radii)):
        ahead = (path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]).normalized()
        a = ahead.cross(S.X if abs(ahead.x) < .8 else S.Y).normalized()
        b = ahead.cross(a)
        rings.append([p + a * (r * cos(TAU * j / n)) + b * (r * sin(TAU * j / n)) for j in range(n)])
    return S.loft(name, rings, lambda i, j: colour, on=on)


def _inside(sea):
    skin = sea_rig.rigid(sea_rig.BODY_BONE)
    dome = [V((0, 0, z)) for z in (.090, .100, .112, .123)]
    sea.add(_tube(CUSHION, dome, (.012, .042, .034, .008), STOMACH, 8, S.BODY), skin)
    for front, tag in ((1, "front"), (-1, "back")):
        centre = V((.034, front * .034, .098))
        away = V((1, front, 0)).normalized()
        across = V((-away.y, away.x, 0))
        path = [centre + away * (.023 * cos(a)) + across * (.023 * sin(a)) for a in (radians(-135 + 45 * i) for i in range(7))]
        path = [p - V((0, 0, .004 * max(0.0, (p - centre).dot(away)) / .023)) for p in path]
        loop = _tube(f"ring_{tag}_L", path, [.0062] * 7, RING_PINK, 5, CUSHION)
        sea.add(loop, skin)
        sea.add(S.mirrored(loop, f"ring_{tag}_R"), skin)


def _tentacle_skin(group, angle):
    upper, lower = f"Ten{group}a", f"Ten{group}b"

    def skin(co):
        if co.z > -.012:
            k = _smooth(-co.z / .012)
            out = {b: w * (1 - k) for b, w in _round_skin(_rim_names(), angle).items()}
            out[upper] = k
            return out
        return sea_rig.between([-.020, -.050], [upper, lower], co.z)

    return skin


def _tentacles(sea):
    for k, name in enumerate(_rim_names()):
        out = _direction(k)
        sea.bones.append((f"Ten{k}a", out * .147, name))
        sea.bones.append((f"Ten{k}b", out * .149 + V((0, 0, -.034)), f"Ten{k}a"))
    for i in range(8):
        a = TAU * (i + .5) / 16
        out = V((sin(a), cos(a), 0))
        path = [out * .1410 + V((0, 0, .0065)), out * .148 + V((0, 0, -.022)), out * .149 + V((0, 0, -.046)),
                out * .153 + V((0, 0, -.069))]        # about a quarter of the bell across
        tentacle = _tube(f"tentacle{i}_L", path, (.0036, .0028, .0021, .0007), TENTACLE, 3, S.BODY)
        group = round(a / (TAU / 8)) % 8
        sea.add(tentacle, _tentacle_skin(group, a))
        sea.add(S.mirrored(tentacle, f"tentacle{i}_R"), _tentacle_skin((8 - group) % 8, TAU - a))


ARM_PATH = ((.010, .098), (.020, .075), (.030, .052), (.038, .022), (.042, -.008), (.043, -.040), (.042, -.072), (.042, -.104),
            (.045, -.133), (.052, -.156))
ARM_WIDE = (.007, .016, .014, .017, .013, .014, .010, .009, .005, .001)          # narrow enough that no two arms meet


def _frill_skin(names):
    def skin(co):
        if co.z > .075:
            return {sea_rig.BODY_BONE: 1.0}
        return sea_rig.between([-.11, -.04, .04], names[::-1], co.z)

    return skin


def _frill_bones(sea, n):
    a = TAU * (n + .5) / 4
    out = V((sin(a), cos(a), 0))
    names = [f"Frill{n}_{i}" for i in range(3)]
    parent = sea_rig.BODY_BONE
    for name, z in zip(names, (.075, .000, -.080)):
        sea.bones.append((name, out * .034 + V((0, 0, z)), parent))
        parent = name
    return out, names


def _frills(sea):
    for n in range(2):                                      # the left two; the right are their mirror images
        out, names = _frill_bones(sea, n)
        across = V((out.y, -out.x, 0))
        sections = []
        for i, ((r, z), wide) in enumerate(zip(ARM_PATH, ARM_WIDE)):
            mid = out * r + across * (.006 * sin(i * .62)) + V((0, 0, z))
            wavy = out * (.005 if i % 2 else -.005)
            sections.append([mid + across * wide + wavy, mid + out * .0045, mid - across * wide + wavy, mid - out * .0045])
        frill = S.loft(f"frill{n}_L", sections, lambda i, j: TENTACLE if j in (0, 1) else ARM_PALE, on=CUSHION)
        sea.add(frill, _frill_skin(names))
        _, others = _frill_bones(sea, 3 - n)
        sea.add(S.mirrored(frill, f"frill{n}_R"), _frill_skin(others))


def _pulse(t, lag):
    """How closed the bell is at phase t: a quick close over 35 % of the loop, a slow opening."""
    t = (t - lag) % 1.0
    return _smooth(t / .35) if t < .35 else 1 - _smooth((t - .35) / .65)


def _move_jelly(p, t, size, rise, tilt):
    p.move(sea_rig.BODY_BONE, (0, 0, rise * (.5 - .5 * cos(TAU * (t - .15)))))
    p.turn(sea_rig.BODY_BONE, (1, 0, 0), tilt * sin(TAU * t))
    close = size * _pulse(t, 0)
    for k in range(8):
        axis = _direction(k).cross(-S.Z)
        p.turn(f"Rim{k}", axis, 30 * close)
        p.turn(f"Ten{k}a", axis, -30 * close + 14 * size * (_pulse(t, .12) - .5))
        p.turn(f"Ten{k}b", axis, 22 * size * (_pulse(t, .24) - .5))
    for n in range(4):
        a = TAU * (n + .5) / 4
        axis = V((sin(a), cos(a), 0)).cross(-S.Z)
        for i, degrees in enumerate((7, 10, 14)):
            p.turn(f"Frill{n}_{i}", axis, degrees * size * (_pulse(t, .12 * (i + 1)) - .5))


def _jelly_swim(p, t):
    _move_jelly(p, t, 1.0, .030, 2)


def _jelly_idle(p, t):
    _move_jelly(p, t, .34, .012, 4)


def jellyfish(ident):
    sea = S.Sea(ident, .30)
    _bell(sea)
    _inside(sea)
    _tentacles(sea)
    _frills(sea)
    sea.clips = [("Swim", _jelly_swim, 48, sea_rig.FPS), ("Idle", _jelly_idle, 96, sea_rig.FPS)]
    return sea
