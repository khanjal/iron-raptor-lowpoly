"""The common starfish (metres). Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import atan2, cos, pi, radians, sin

import sea_rig
import sea_shapes as S

V, TAU = S.V, 2 * pi
SKIN, KNOB, UNDER, GROOVE, PORE = "food_orange", "straw", "cream", "tan", "horn_cream"
# degrees from the front (-Y) toward the left, and how far the arm bends sideways: mirrored, so no star is quite even
ARMS = ((0, 0.0), (72, .012), (144, -.008), (-144, .008), (-72, -.012))
STATIONS = (.040, .053, .067, .081, .093, .101)         # distance from the middle
WIDTH = (.0196, .0176, .0143, .0103, .0070, .0040)      # half width
HIGH = (.0190, .0167, .0140, .0114, .0092, .0064)       # height of the ridge
LIFT = (0, 0, 0, 0, .0008, .0028)                   # the tips turn up
NOTCH = .0350                                           # the middle of the angle between two arms: the disc
NOTCH_HIGH = .72                                        # of the first station's height
# cross-section: (share of the half width, share of the height) over the rounded back from left to right, then back underneath, a thin groove down
# the middle
TOP = ((1.0, .22), (.90, .55), (.64, .82), (.25, 1.0), (-.25, 1.0), (-.64, .82), (-.90, .55), (-1.0, .22))
BOTTOM = ((-1.0, .0), (-.14, .0), (0, .14), (.14, .0), (1.0, .0))
RIDGE, EDGES = 3, (1, 5)                                # the faces along the top that carry knobs


def _direction(degrees):
    a = radians(degrees)
    return V((sin(a), -cos(a), 0))


def _notches():
    """The shared corner between arm k-1 and arm k, as a point on the floor."""
    out = []
    for k, (deg, _) in enumerate(ARMS):
        before = ARMS[k - 1][0]
        mid = deg - ((deg - before) % 360) / 2
        out.append(_direction(mid) * NOTCH)
    return out


def _station(k, i):
    """The section of arm k at station i: top from the left edge, then underneath."""
    deg, bend = ARMS[k]
    out = _direction(deg)
    left = V((-out.y, out.x, 0))           # towards growing degrees
    far = STATIONS[i] / STATIONS[-1]
    centre = out * STATIONS[i] + left * (bend * far * far)
    return [centre + left * (WIDTH[i] * a) + V((0, 0, HIGH[i] * b + LIFT[i])) for a, b in TOP + BOTTOM]


def _arm_rows(k, notches):
    """The sections of arm k from the root, whose outer corners are the notches it shares with its neighbours, to the tip."""
    rows = [_station(k, i) for i in range(len(STATIONS))]
    left, right = notches[(k + 1) % len(ARMS)], notches[k]
    height = HIGH[0] * NOTCH_HIGH
    out = _direction(ARMS[k][0])
    across = []
    for a, b in TOP:
        base = left.lerp(right, (1 - a) / 2) + out * (.004 * (1 - abs(a)))
        across.append(base + V((0, 0, height * (.55 if abs(a) == 1 else .55 + .45 * b))))
    floor = [right.lerp(left, (1 + a) / 2) + V((0, 0, HIGH[0] * b)) for a, b in BOTTOM]
    return [across + floor] + rows


def _caps(rows):
    """The tip of an arm, and its share of the middle above and below."""
    first, n = rows[0], len(TOP)
    faces = [(SKIN, list(rows[-1]))]
    top = V((0, 0, HIGH[0] * 1.02))
    faces += [(SKIN, [top, first[j], first[j + 1]]) for j in range(n - 1)]
    under = first[n:]
    faces += [(UNDER, [V((0, 0, 0)), under[j], under[j + 1]]) for j in range(len(under) - 1)]
    return faces


def _colour(j):
    n = len(TOP)
    if j < n - 1 or j == n - 1 or j == n + len(BOTTOM) - 1:
        return SKIN
    return GROOVE if j - n in (1, 2) else UNDER


def _star_faces():
    """The faces of the closed star and, for those that carry a knob, (index, size, direction of the arm, colour)."""
    notches, n = _notches(), len(TOP) + len(BOTTOM)
    faces, knobs = [], []
    for k in range(len(ARMS)):
        rows = _arm_rows(k, notches)
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for j in range(n):
                if j == RIDGE and i == 0 and k == 0:
                    knobs.append((len(faces), .42, _direction(ARMS[k][0]), PORE))              # the madreporite
                elif j == RIDGE and 1 <= i <= 5:
                    knobs.append((len(faces), .66, _direction(ARMS[k][0]), KNOB))
                elif j in EDGES and i in (1, 2, 3, 4):
                    knobs.append((len(faces), .48, _direction(ARMS[k][0]), KNOB))
                faces.append((_colour(j), S._handed([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])))
        faces += _caps(rows)
    return faces, knobs


def _star():
    faces, knobs = _star_faces()
    sh = S.make_shell(S.BODY, faces)
    for index, size, along, colour in knobs:
        S.patch(sh, index, colour, size, along)
    return sh


def _bones(sea):
    names = []
    for k, (deg, _) in enumerate(ARMS):
        out = _direction(deg)
        parent = sea_rig.BODY_BONE
        chain = []
        for i, r in enumerate((.036, .062, .083)):
            name = f"Arm{k}_{i}"
            sea.bones.append((name, out * r + V((0, 0, .008)), parent))
            parent = name
            chain.append(name)
        names.append(chain)
    return names


def _skin(names):
    def skin(co):
        r = (co.x * co.x + co.y * co.y) ** .5
        if r < .028:
            return {sea_rig.BODY_BONE: 1.0}
        angle = atan2(co.x, -co.y)
        k = min(range(len(ARMS)), key=lambda i: abs((angle - radians(ARMS[i][0]) + pi) % TAU - pi))
        if r < .042:
            f = (r - .028) / .014
            return {sea_rig.BODY_BONE: 1 - f, names[k][0]: f}
        return sea_rig.between([.049, .072, .094], names[k], r)

    return skin


def _idle(p, t):
    for k, (deg, _) in enumerate(ARMS):
        wave = max(0.0, sin(TAU * (t - k * .2))) ** 2
        axis = _direction(deg).cross(S.Z)
        for i, degrees in enumerate((3, 9, 14)):
            p.turn(f"Arm{k}_{i}", -axis, -degrees * wave)


def starfish(ident):
    sea = S.Sea(ident, .20)
    sea.centred = True
    names = _bones(sea)
    sea.add(_star(), _skin(names))
    sea.clips = [("Idle", _idle, 120, sea_rig.FPS)]
    return sea
