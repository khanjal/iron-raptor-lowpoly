"""The green shore crab (metres). Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from dataclasses import dataclass
from math import atan2, cos, pi, sin

import sea_rig
import sea_shapes as S

V, TAU = S.V, 2 * pi
SHELL, RELIEF, LEG, JOINT, UNDER, FLAP, SPOT = "fabric_green", "leaf_dark", "mould", "food_orange", "cream", "horn_cream", "horn_cream"
# the left half of the outline from the middle of the front round to the middle of the back: three lobes, the eye notch, five teeth a side
HALF = ((0, -.0315), (.0035, -.0285), (.0072, -.0305), (.0112, -.0262), (.0150, -.0228), (.0188, -.0288), (.0218, -.0238),
        (.0262, -.0266), (.0285, -.0208), (.0335, -.0222), (.0345, -.0158), (.0392, -.0160), (.0378, -.0108), (.0412, -.0098),
        (.0360, .0050), (.0270, .0190), (.0165, .0290), (.0, .0300))
RIM_Z = .0170


def _outline():
    """The whole outline, going round: left side front to back, then the right side back to front."""
    left = [V((x, y, 0)) for x, y in HALF]
    return left + [V((-p.x, p.y, 0)) for p in left[-2:0:-1]]


def _level(p, scale, z):
    centre = V((0, -.002, 0))
    q = centre + (p - centre) * scale
    return V((q.x, q.y, z))


# the raised lobes of the shell: (x, y, rise, reach across, reach along), mirrored in x
LOBES = ((.000, -.0065, .0052, .0095, .0085), (.000, .0130, .0046, .0085, .0080), (.0215, .0040, .0050, .0100, .0120),
         (.0150, -.0170, .0030, .0075, .0065))
ROWS = (.86, .72, .57, .42, .27, .13)              # of the outline, from the margin in towards the crown


def _height(q):
    """The top's rise at a point inside the outline: a low dome, the lobes standing on it and the grooves left between them."""
    x = abs(q.x)
    rise = RIM_Z + .0085 - .0050 * (x / .035) ** 2 - .0020 * max(0.0, (abs(q.y) - .010) / .020)
    lift = 0.0
    for lx, ly, high, wide, deep in LOBES:
        d = ((x - lx) / wide) ** 2 + ((q.y - ly) / deep) ** 2
        lift = max(lift, high * max(0.0, 1 - d) ** .5)
    return rise + lift


def _smoothed(p, scale):
    """The outline's point drawn in to `scale`, losing the teeth on the way: the inner rows run along an oval."""
    angle = atan2(p.x, -(p.y + .002))
    oval = V((.0385 * sin(angle), -.002 - .0300 * cos(angle), 0))
    return _level(p.lerp(oval, min(1.0, (1 - scale) / .28)), scale, 0)


def _shell_faces():
    outline = _outline()
    n = len(outline)
    rim = [_level(p, 1.0, RIM_Z) for p in outline]
    top = [[V((q.x, q.y, _height(q))) if k else V((q.x, q.y, RIM_Z + .0042)) for q in (_smoothed(p, scale) for p in outline)]
           for k, scale in enumerate(ROWS)]
    crown = V((0, -.002, _height(V((0, -.002, 0)))))
    edge = [_level(p, .97, RIM_Z - .0035) for p in outline]
    belly = [_level(p, .62, RIM_Z - .0080) for p in outline]
    keel = V((0, -.002, RIM_Z - .0090))
    rows = (*top[::-1], rim, edge, belly)
    faces = [(SHELL, [crown, rows[0][j], rows[0][(j + 1) % n]]) for j in range(n)]
    faces += [(UNDER, [keel, belly[(j + 1) % n], belly[j]]) for j in range(n)]
    colours = (SHELL,) * len(ROWS) + (RELIEF, UNDER)
    for colour, a, b in zip(colours, rows, rows[1:]):
        for j in range(n):
            k = (j + 1) % n
            faces.append((colour, S._handed([a[j], a[k], b[k], b[j]])))
    return faces, n


def _marks(sh, n):
    """A few small pale speckles and the folded tail flap, mirrored: face j of a ring mirrors face n - 1 - j."""
    first = 2 * n
    for stretch, j in ((1, 3), (2, 8), (3, 1), (3, 12), (0, 13)):
        for side in (j, n - 1 - j):
            S.inset(sh, first + stretch * n + side, .28, SPOT)
    for j in (n // 2 - 2, n // 2 + 1):                  # the folded tail flap under the back
        S.inset(sh, first + (len(ROWS) + 1) * n + j, .8, FLAP)


def prism(name, a, b, ra, rb, colour, on, sides=4, joint=None, flat=1.0):
    """A tapered limb segment from a to b, its ends a little past them so it stays sunk in its neighbours; flat thins it, top to bottom on a sideways limb."""
    ahead = (b - a).normalized()
    u = ahead.cross(S.Y if abs(ahead.y) < .8 else S.X).normalized()
    w = ahead.cross(u)
    rings = [[p + u * (r * flat * cos(TAU * (j + .5) / sides)) + w * (r * sin(TAU * (j + .5) / sides)) for j in range(sides)]
             for p, r in ((a - ahead * (ra * .5), ra), (b + ahead * (rb * .4), rb))]

    def paint(i, _j):
        return joint if joint and i == -1 else colour

    return S.loft(name, rings, paint, on=on)


def _knee(hip, foot, a, b, lift):
    """Where the knee goes for a thigh of length a and a shin of length b from hip to foot, bent towards `lift`."""
    to = foot - hip
    d = min(to.length, a + b - 1e-6)
    ahead = to.normalized()
    up = (lift - ahead * ahead.dot(lift)).normalized()
    along = (a * a - b * b + d * d) / (2 * d)
    return hip + ahead * along + up * max(0.0, a * a - along * along) ** .5


# per pair, front to back: (hip y, foot y, reach, hip x) of the shore crab
_SPOTS_OF_LEGS = ((-.0098, -.0270, .083, .0282), (.0019, .0010, .091, .0260), (.0130, .0275, .089, .0252), (.0235, .0510, .073, .0215))


@dataclass
class LegSpec:
    """A walking leg on the left side: its joints, the thicknesses (thigh root, knee, shin end of the upper part, tip end) and its colour."""
    hip: tuple
    knee: tuple
    shin: tuple
    foot: tuple
    radii: tuple = (.0072, .0050, .0044, .0028)
    colour: str = LEG
    flat: tuple = (.45, .65)
    toes: str = ""                                      # the colour of the last joint, when it differs


def _shore_leg(i):
    hip_y, foot_y, reach, hip_x = _SPOTS_OF_LEGS[i]
    last = i == 3                                      # the last pair is a little flattened, as a shore crab's is
    squash = .8 if last else 1.0
    return LegSpec((hip_x, hip_y, .0125), (reach - .030, hip_y + (foot_y - hip_y) * .45, .0250 - .002 * last),
                   (reach - .011, hip_y + (foot_y - hip_y) * .8, .0130), (reach, foot_y, 0.0),
                   (.0072, .0050, .0044, .0034 if last else .0028), LEG, (.45 * squash, .65 * squash))


class Leg:
    def __init__(self, sea, tag, side, i, spec=None):
        self.spec = spec or _shore_leg(i)
        self.tag, self.side, self.i = tag, side, i
        self.hip, self.knee, self.shin, self.foot = (V((side * p[0], p[1], p[2])) for p in
                                                     (self.spec.hip, self.spec.knee, self.spec.shin, self.spec.foot))
        self.names = (f"Leg{tag}{i}a", f"Leg{tag}{i}b")
        sea.bones.append((self.names[0], self.hip, sea_rig.BODY_BONE))
        sea.bones.append((self.names[1], self.knee, self.names[0]))

    def build(self, sea):
        root, knee, shin, tip = self.spec.radii
        colour, tag = self.spec.colour, f"leg{self.tag}{self.i}"
        thigh = prism(f"{tag}_thigh", self.hip, self.knee, root, knee, colour, S.BODY, flat=self.spec.flat[0])
        sea.add(thigh, sea_rig.rigid(self.names[0]))
        lower = sea_rig.rigid(self.names[1])
        sea.add(prism(f"{tag}_shin", self.knee, self.shin, shin, tip, colour, thigh.name, flat=self.spec.flat[1]), lower)
        sea.add(toe(f"{tag}_toe", self.shin, self.foot, tip, f"{tag}_shin", self.spec.toes or colour), lower)

    def pose(self, p, foot, body=None):
        """Turn hip and knee so the foot is at `foot` (the body moved by `body`)."""
        move = body or V((0, 0, 0))
        hip = self.hip + move
        a, b = (self.knee - self.hip).length, (self.foot - self.knee).length
        knee = _knee(hip, foot, a, b, V((0, 0, 1)))
        out = V((self.side, 0, 0))
        down = V((0, 0, -1))
        first = sea_rig.swing(self.knee - self.hip, down, knee - hip, down)
        second = sea_rig.swing(self.foot - self.knee, -out, foot - knee, -out)
        p.rot[self.names[0]] = first
        p.rot[self.names[1]] = first.inverted() @ second


def toe(name, a, tip, r, on, colour=LEG):
    """The pointed last joint: a four-sided spike whose tip is exactly the foot."""
    ahead = (tip - a).normalized()
    u = ahead.cross(S.Y).normalized()
    w = ahead.cross(u)
    base = [a - ahead * (r * .6) + u * (r * cos(TAU * (j + .5) / 4)) + w * (r * sin(TAU * (j + .5) / 4)) for j in range(4)]
    faces = [(colour, base)] + [(colour, [base[j], base[(j + 1) % 4], tip]) for j in range(4)]
    return S.make_shell(name, faces, S.BODY, on)


# the shore crab's right hand line: wrist, the end of the palm and the fingers' tips (the left side mirrored), before the claw's size
WRIST, PALM_END, TIPS = (.0340, -.0385, .0140), (.0170, -.0505, .0150), (.0068, -.0545, .0145)


@dataclass
class ClawSpec:
    """A claw on the left side: the arm's joints, the hand's line, the radii and the colours."""
    shoulder: tuple = (.022, -.019, .0125)
    elbow: tuple = (.0410, -.0285, .0130)
    wrist: tuple = WRIST
    end: tuple = PALM_END
    tips: tuple = TIPS
    arm: tuple = (.0040, .0058, .0050)                  # at the shoulder, the elbow and the wrist
    scale: float = 1.0                                  # of the hand's and fingers' thickness, on the shore crab's
    shell: str = SHELL
    under: str = LEG
    joint: str = JOINT
    tip: str = S.DARK
    wide: float = 1.0                                   # of the hand's width
    level: bool = False                                 # the fingers open sideways, as a lobster's do, not up and down


def claw(sea, tag, side, size, spec=None):
    """Short arm, a deep swollen hand and two curved fingers held a little open, forward in front of the face."""
    spec = spec or ClawSpec()

    def at(p):
        return V((side * p[0], p[1], p[2]))

    shoulder, elbow, wrist = at(spec.shoulder), at(spec.elbow), at(spec.wrist)
    end = wrist + (at(spec.end) - wrist) * size
    tip = wrist + (at(spec.tips) - wrist) * size
    thick = size * spec.scale
    ahead = (end - wrist).normalized()
    wide = S.Z.cross(ahead).normalized()
    gap = S.Z                                                                      # from the fixed finger to the moving one
    if spec.level:
        gap = wide if wide.x * side < 0 else -wide
    hinge = end + gap * (.0048 * thick * spec.wide)
    names = (f"Claw{tag}a", f"Claw{tag}h", f"Claw{tag}f")
    for name, head, parent in ((names[0], shoulder, sea_rig.BODY_BONE), (names[1], wrist, names[0]), (names[2], hinge, names[1])):
        sea.bones.append((name, head, parent))
    arm, hand, finger = (sea_rig.rigid(n) for n in names)
    key = f"claw{tag}"
    at_shoulder, at_elbow, at_wrist = spec.arm
    upper = prism(f"{key}_arm", shoulder, elbow, at_shoulder, at_elbow, spec.shell, S.BODY, sides=6)
    sea.add(upper, arm)
    sea.add(prism(f"{key}_fore", elbow, wrist, at_elbow, at_wrist, spec.shell, upper.name, sides=6, joint=spec.joint), arm)
    rows = [(wrist - ahead * .002 * spec.scale, .0050, .0042), (wrist.lerp(end, .30), .0098, .0062), (wrist.lerp(end, .66), .0108, .0065),
            (end, .0078, .0048)]
    if spec.level:
        rows = [(p, w, h) for p, h, w in rows]
    rings = [[p + S.Z * (h * thick * cos(TAU * j / 8)) + wide * (w * thick * spec.wide * sin(TAU * j / 8)) for j in range(8)] for p, h, w in rows]
    palm = S.loft(f"{key}_hand", rings, lambda i, j: spec.under if i >= 0 and j in (3, 4) else spec.shell, on=f"{key}_fore")
    sea.add(palm, hand)
    low = end - gap * (.0048 * thick * spec.wide)
    fixed = (low, low.lerp(tip, .55) - gap * (.0022 * spec.scale), tip - gap * (.0030 * thick))
    moving = (hinge, hinge.lerp(tip, .55) + gap * (.0030 * spec.scale), tip + gap * (.0030 * thick))
    for name, path, skin in ((f"{key}_fixed", fixed, hand), (f"{key}_move", moving, finger)):
        sea.add(_finger(name, path, thick, palm.name, spec), skin)


def _finger(name, path, size, on, spec):
    ahead = (path[-1] - path[0]).normalized()
    u = S.Z.cross(ahead).normalized()
    start = path[0] - ahead * (.003 * size)
    rings = []
    for p, r, after, before in zip((start, path[1], path[2]), (.0038, .0028, .0006), (path[1], path[2], path[2]), (start, start, path[1])):
        w = (after - before).normalized().cross(u)
        rings.append([p + u * (r * size * cos(TAU * j / 4)) + w * (r * size * sin(TAU * j / 4)) for j in range(4)])
    return S.loft(name, rings, lambda i, j: spec.tip if i >= 1 else spec.under, on=on)


def eyeball(name, a, b, rb, on):
    """The glossy black cap over the whole end of the stalk from a to b: a little wider than the stalk, rounded, with one white glint facet on top."""
    ahead = (b - a).normalized()
    u = ahead.cross(S.Y if abs(ahead.y) < .8 else S.X).normalized()
    w = ahead.cross(u)
    end, r = b + ahead * (rb * .4), rb + .00015
    rings = [[end + ahead * h + u * (q * cos(TAU * (j + .5) / 8)) + w * (q * sin(TAU * (j + .5) / 8)) for j in range(8)]
             for h, q in ((-rb * .6, rb * .7), (0.0, r), (rb * .6, r * .86), (rb, r * .52))]
    top = sum(rings[-1], S.V()) / 8
    faces = [(S.BLACK, rings[0])]
    for low, high in zip(rings, rings[1:]):
        faces += [(S.BLACK, [low[j], low[(j + 1) % 8], high[(j + 1) % 8], high[j]]) for j in range(8)]
    glint = max(range(8), key=lambda j: (rings[-1][j] + rings[-1][(j + 1) % 8]).z)
    faces += [(S.WHITE if j == glint else S.BLACK, [top, rings[-1][j], rings[-1][(j + 1) % 8]]) for j in range(8)]
    return S.make_shell(name, faces, S.EYE, on)


def _face(sea):
    for side, tag in ((1, "L"), (-1, "R")):
        root, top = V((side * .0140, -.0235, .0180)), V((side * .0160, -.0281, .0232))
        sea.bones.append((f"Eye{tag}", root, sea_rig.BODY_BONE))
        skin = sea_rig.rigid(f"Eye{tag}")
        if side > 0:
            stalk = prism("stalk_L", root, top, .0018, .0027, LEG, S.BODY, 8)
            ball = eyeball("eye_L", root, top, .0027, "stalk_L")
            feeler = prism("feeler_L", V((.0055, -.0280, .0150)), V((.0105, -.0425, .0165)), .0012, .0004, LEG, S.BODY, 3)
        sea.add(stalk if side > 0 else S.mirrored(stalk, "stalk_R"), skin)
        other = ball if side > 0 else S.mirrored(ball, "eye_R")
        other.on = f"stalk_{tag}"
        sea.add(other, skin)
        sea.add(feeler if side > 0 else S.mirrored(feeler, "feeler_R"), sea_rig.rigid(sea_rig.BODY_BONE))


def _stride(leg, t):
    """The foot at phase t of the sideways walk: planted for half the cycle, moving at one speed along X, then lifted back."""
    phase = (t + (0 if (leg.i % 2 == 0) == (leg.side > 0) else .5)) % 1.0
    reach = .0075
    if phase < .5:
        return leg.foot + V((reach * (1 - 4 * phase), 0, 0))
    k = (phase - .5) * 2
    return leg.foot + V((reach * (2 * k - 1), 0, .0075 * sin(pi * k)))


def _walk(legs):
    def pose(p, t):
        for leg in legs:
            leg.pose(p, _stride(leg, t))
        for side, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Claw{tag}a", (0, 0, 1), side * 4 * sin(TAU * t))
            p.turn(f"Claw{tag}a", (1, 0, 0), -3 - 2 * sin(TAU * 2 * t))

    return pose


def _idle(legs):
    def pose(p, t):
        w = TAU * t
        bob = V((0, 0, -.0010 * (1 - cos(2 * w)) / 2))
        p.move(sea_rig.BODY_BONE, bob)
        for leg in legs:
            leg.pose(p, leg.foot, bob)
        for side, tag in ((1, "L"), (-1, "R")):
            lag = 0 if side > 0 else 1.9
            p.turn(f"Claw{tag}f", (1, 0, 0), 10 * (1 - cos(2 * w - lag)) / 2)
            p.turn(f"Claw{tag}a", (1, 0, 0), -5 * (1 - cos(w - lag)) / 2)
            p.turn(f"Claw{tag}h", (0, 0, 1), side * 6 * sin(w - lag))
            p.turn(f"Eye{tag}", (0, 1, 0), 14 * sin(w - lag) ** 9)
            p.turn(f"Eye{tag}", (1, 0, 0), 8 * sin(2 * w + lag) ** 5)

    return pose


def crab(ident):
    sea = S.Sea(ident, .11)
    faces, n = _shell_faces()
    body = S.make_shell(S.BODY, faces)
    _marks(body, n)
    sea.add(body, sea_rig.rigid(sea_rig.BODY_BONE))
    legs = [Leg(sea, tag, side, i) for side, tag in ((1, "L"), (-1, "R")) for i in range(4)]
    for leg in legs:
        leg.build(sea)
    claw(sea, "L", 1, 1.12)
    claw(sea, "R", -1, .94)
    _face(sea)
    sea.clips = [("Walk", _walk(legs), 24, sea_rig.FPS), ("Idle", _idle(legs), 72, sea_rig.FPS)]
    return sea
