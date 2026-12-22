"""The cushion star, the sun star and the brittle star (metres). Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import atan2, cos, pi, sin

import sea_rig
import sea_shapes as S

# strings used three times or more
K_IDLE = "Idle"

V, TAU = S.V, 2 * pi
C_SKIN, C_EDGE, C_KNOB, C_UNDER = "terracotta", "tan", "straw", "horn_cream"
S_SKIN, S_BAND, S_KNOB, S_UNDER = "cloth_red", "cream", "food_orange", C_UNDER
B_DARK, B_PALE, B_DISC, B_UNDER = "dark_brown", "tan", "fabric_brown", C_UNDER


def _direction(a):
    """The unit vector at angle a from the front (-Y) towards the left."""
    return V((sin(a), -cos(a), 0))


def _pillow(n_arms, lobe, levels, colour):
    """A closed star-shaped cushion. lobe: (angle as a share of an arm's sector from its middle, radius) from one notch up to the next;
    levels: (share of the radius, height) from the middle of the underside over the edge to the crown. colour(level, point) paints a stretch."""
    outline = []
    for k in range(n_arms):
        outline += [(TAU * (k + u) / n_arms, r) for u, r in lobe]
    n = len(outline)
    rows = [[_direction(a) * (r * f) + V((0, 0, z)) for a, r in outline] for f, z in levels[1:-1]]
    low, high = V((0, 0, levels[0][1])), V((0, 0, levels[-1][1]))
    faces = [(colour(0, j % len(lobe)), [low, rows[0][(j + 1) % n], rows[0][j]]) for j in range(n)]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        faces += [(colour(i + 1, j % len(lobe)), S._handed([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])) for j in range(n)]
    faces += [(colour(len(levels) - 2, j % len(lobe)), [high, rows[-1][j], rows[-1][(j + 1) % n]]) for j in range(n)]
    return S.make_shell(S.BODY, faces)


def _arm_bones(sea, n_arms, stations, z):
    names = []
    for k in range(n_arms):
        out = _direction(TAU * k / n_arms)
        parent, chain = sea_rig.BODY_BONE, []
        for i, r in enumerate(stations):
            name = f"Arm{k}_{i}"
            sea.bones.append((name, out * r + V((0, 0, z)), parent))
            parent = name
            chain.append(name)
        names.append(chain)
    return names


def _arm_skin(names, start, centres):
    """The middle stays with the body; past `start` a vertex follows the arm whose sector it is in."""
    def skin(co):
        r = (co.x * co.x + co.y * co.y) ** .5
        if r < start:
            return {sea_rig.BODY_BONE: 1.0}
        k = round(atan2(co.x, -co.y) / (TAU / len(names))) % len(names)
        if r < centres[0]:
            f = (r - start) / (centres[0] - start)
            return {sea_rig.BODY_BONE: 1 - f, names[k][0]: f}
        return sea_rig.between(list(centres), names[k], r)

    return skin


def _curl(n_arms, degrees, lag):
    """Each arm in turn lifts its end a little."""
    def pose(p, t):
        for k in range(n_arms):
            wave = max(0.0, sin(TAU * (t - k * lag))) ** 2
            axis = _direction(TAU * k / n_arms).cross(S.Z)
            for i, d in enumerate(degrees):
                p.turn(f"Arm{k}_{i}", -axis, -d * wave)

    return pose


# ----------------------------------------------------------------------------------------------------------------------
# Cushion star
# ----------------------------------------------------------------------------------------------------------------------
CUSHION_LOBE = ((-.5, .0720), (-.36, .0750), (-.22, .0832), (-.08, .0985), (.08, .0985), (.22, .0832), (.36, .0750))
CUSHION_LEVELS = ((0, .002), (.62, .0), (.90, .0015), (.975, .0065), (1.0, .0140), (.975, .0220), (.90, .0295), (.76, .0355), (.56, .0392),
                  (.36, .0410), (.17, .0418), (0, .042))
CUSHION_SPOT = .0026                                # metres, how wide a knob is


def _cushion_colour(level, _point):
    if level < 2:
        return C_UNDER
    return C_EDGE if level in (2, 3) else C_SKIN


def _square_spot(body, index, colour, size):
    """A square knob of `size` metres in the middle of a four-cornered face, without height."""
    S.inset(body, index, .5, colour)
    face = body.faces[index]
    pts = [body.verts[v] for v in face]
    mid = sum(pts, V()) / 4
    along = ((pts[1] - pts[0]) + (pts[2] - pts[3])).normalized()
    across = (pts[3] - pts[0]) + (pts[2] - pts[1])
    across = (across - along * across.dot(along)).normalized()
    for v, (a, b) in zip(face, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
        body.verts[v] = mid + (along * a + across * b) * (size / 2)


def _cushion_spots(body):
    """Small knobs of one size in staggered rows over the top, the same on both sides of every arm."""
    n = 5 * len(CUSHION_LOBE)
    for level in range(4, len(CUSHION_LEVELS) - 2):
        for j in range(level % 2, len(CUSHION_LOBE), 2):
            for k in range(5):
                index = n * (level + 1) + k * len(CUSHION_LOBE) + j
                pts = [body.verts[v] for v in body.faces[index]]
                sides = [(a - b).length for a, b in zip(pts, pts[1:] + pts[:1])]
                if len(pts) == 4 and min(sides) > CUSHION_SPOT * 1.5:
                    _square_spot(body, index, C_KNOB, CUSHION_SPOT)


def cushion_star(ident):
    sea = S.Sea(ident, .19)
    sea.centred = True
    body = _pillow(5, CUSHION_LOBE, CUSHION_LEVELS, _cushion_colour)
    _cushion_spots(body)
    names = _arm_bones(sea, 5, (.040, .072), .012)
    sea.add(body, _arm_skin(names, .032, (.060, .088)))
    sea.clips = [(K_IDLE, _curl(5, (3, 8), .2), 120, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Sun star: eleven arms
# ----------------------------------------------------------------------------------------------------------------------
SUN_LOBE = ((-.5, .068), (-.30, .085), (-.13, .116), (-.05, .132), (.05, .132), (.13, .116), (.30, .085))
SUN_LEVELS = ((0, .002), (.55, .0), (.96, .003), (1.0, .008), (.86, .018), (.66, .026), (.52, .029), (.34, .032), (.16, .034), (0, .035))


def _sun_colour(level, _point):
    if level < 2:
        return S_UNDER
    if level == 5:
        return S_BAND
    if level == 2:
        return S_KNOB
    return S_KNOB if level > 6 else S_SKIN


def sun_star(ident):
    sea = S.Sea(ident, .25)
    sea.centred = True
    body = _pillow(11, SUN_LOBE, SUN_LEVELS, _sun_colour)
    for i, face in enumerate(list(body.faces)):
        pts = [body.verts[j] for j in face]
        mid = sum(pts, V()) / len(pts)
        if len(face) == 4 and mid.z > .006 and body.colours[i] == S_SKIN and .075 < mid.xy.length < .115:
            S.inset(body, i, .38, S_BAND)
    names = _arm_bones(sea, 11, (.070, .098), .006)
    sea.add(body, _arm_skin(names, .060, (.090, .118)))
    sea.clips = [(K_IDLE, _curl(11, (5, 16), 3 / 11), 120, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Brittle star: a small disc and five thin snaky arms
# ----------------------------------------------------------------------------------------------------------------------
JOINTS = (.012, .030, .048, .066, .084, .104)
ARM_POINTS = 27
# per arm: the sideways swings of the snake, one for each arm so no two are bent alike; mirrored arms are opposite
SNAKE = ((0, .000), (1, .0095), (2, -.0080), (-2, .0080), (-1, -.0095))


def _arm_path(k):
    index, bend = next(row for row in SNAKE if row[0] % 5 == k)
    out = _direction(TAU * index / 5)
    across = V((-out.y, out.x, 0))
    pts = []
    for i in range(ARM_POINTS):
        u = i / (ARM_POINTS - 1)
        r = JOINTS[0] + (JOINTS[-1] - JOINTS[0]) * u
        sway = bend * sin(u * 2.4 * pi) * min(1.0, 3 * u)
        pts.append(out * r + across * sway + V((0, 0, .0052 - .0030 * u)))
    return pts, across


def _serrated_arm(sea, k):
    """A flattened arm, its width going in and out for the fringe of side spines, banded dark and pale."""
    path, _ = _arm_path(k)
    rings = []
    for i, p in enumerate(path):
        u = i / (ARM_POINTS - 1)
        ahead = (path[min(ARM_POINTS - 1, i + 1)] - path[max(0, i - 1)]).normalized()
        side = V((-ahead.y, ahead.x, 0)).normalized()
        wide = (.0085 - .0068 * u) * (1.0 if i % 2 else .38)
        high = .0044 - .0032 * u
        back = ahead * (.0045 * (1 - u) if i % 2 else 0.0)
        rings.append([p + V((0, 0, high * .55)), p + side * (high * .55) + V((0, 0, high * .3)), p + side * wide + back,
                      p + V((0, 0, -high * .5)), p - side * wide + back, p - side * (high * .55) + V((0, 0, high * .3))])

    def colour(i, j):
        if j in (2, 3):
            return B_UNDER
        return B_PALE if i % 6 in (3, 4, 5) else B_DARK

    names = [f"Arm{k}_{i}" for i in range(len(JOINTS) - 2)]

    def skin(co):
        r = (co.x * co.x + co.y * co.y) ** .5
        if r < .020:
            return {sea_rig.BODY_BONE: 1.0}
        return sea_rig.between([(a + b) / 2 for a, b in zip(JOINTS[1:-1], JOINTS[2:])], names, r)

    parent = sea_rig.BODY_BONE
    for name, r in zip(names, JOINTS[1:]):
        nearest = min(path, key=lambda p, r=r: abs(p.xy.length - r))
        sea.bones.append((name, nearest.copy(), parent))
        parent = name
    sea.add(S.loft(f"arm{k}", rings, colour, on=S.BODY), skin)


def _disc(sea):
    lobe = ((-.5, .0140), (-.28, .0178), (-.10, .0170), (.10, .0170), (.28, .0178))
    levels = ((0, .002), (.62, .0012), (1.0, .0045), (.94, .0095), (.60, .0122), (.28, .0132), (0, .0136))

    def colour(level, point):
        if level < 2:
            return B_UNDER
        return B_DARK if point in (0, 4) and level > 2 else B_DISC

    body = _pillow(5, lobe, levels, colour)
    for i, face in enumerate(list(body.faces)):
        pts = [body.verts[j] for j in face]
        if len(face) == 4 and sum(pts, V()).z / 4 > .0105 and body.colours[i] == B_DISC:
            S.inset(body, i, .40, B_PALE)
    sea.add(body, sea_rig.rigid(sea_rig.BODY_BONE))


def _row(p, t, size):
    """The arms sweep in the plane of the floor: a wave runs out along each, and the two sides row against each other."""
    for k in range(5):
        index = k if k <= 2 else k - 5
        for i in range(len(JOINTS) - 2):
            _sweep(p, f"Arm{k}_{i}", index, i, size, sin(TAU * t - i * 1.1 - abs(index) * 1.3))


def _sweep(p, bone, index, i, size, wave):
    """One bone of arm `index` (0 the leading one, positive to the left)."""
    if index == 0:                              # the leading arm feels ahead, lifting
        p.turn(bone, (1, 0, 0), -size * .35 * max(0.0, wave))
        return
    side = 1 if index > 0 else -1
    p.turn(bone, (0, 0, 1), side * size * (1.0 if i == 0 else .55) * wave)


def _brittle_walk(p, t):
    p.move(sea_rig.BODY_BONE, (0, -.004 * sin(TAU * t), .0012 * (1 - cos(TAU * t))))
    _row(p, t, 14)


def _brittle_idle(p, t):
    _row(p, t, 5)


def brittle_star(ident):
    sea = S.Sea(ident, .20)
    sea.centred = True
    _disc(sea)
    for k in range(5):
        _serrated_arm(sea, k)
    sea.clips = [("Walk", _brittle_walk, 40, sea_rig.FPS), (K_IDLE, _brittle_idle, 120, sea_rig.FPS)]
    return sea
