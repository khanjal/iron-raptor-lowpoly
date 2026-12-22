"""Watcher: tall, thin and still. A folded robe with a hem and an open front, long arms that hardly move, one great eye or many."""

from math import cos, pi, radians, sin

from mathutils import Vector

from alien_rig import Body, plant, smooth, stand, step, wave
from alien_shapes import ball, eye, flow, path, skin, spike

SKIN, LIGHT, PUPIL = "linen", "glow_amber", "black"
SIDES = (("L", 1), ("R", -1))
FOLDS = 16
CLOSED = 0.004                  # radians of front opening below the waist: none to speak of
HEM = ("HemB_L", "HemB_R")
KNEE = 0.52                     # the height of a Watcher's knee at rest


def _sheet(p, colour, rows, folds=FOLDS, thick=0.022, cols=None):
    """A length of robe: rows of (z, cy, rx, ry, half-width of the front opening in radians, depth of the folds)."""
    grid = []
    for z, cy, rx, ry, gap, deep in rows:
        line = []
        for i in cols or range(folds + 1):
            a = -pi / 2 + gap + (2 * pi - 2 * gap) * i / folds
            k = 1.0 + (deep if i % 2 else -deep)
            line.append((rx * k * cos(a), cy + ry * k * sin(a), z))
        grid.append(line)
    p.quads(colour, grid, thick=thick, away_from=(0, rows[0][1], (rows[0][0] + rows[-1][0]) / 2))


def _robe(body, colour, trim, under, rows, hem=0.09):
    """The skirt: one closed length of folded cloth, with a hem band and a darker under-robe inside. The cloth is shared
    between the body and four hem bones (front and back, left and right), so that it goes with the legs and streams without ever splitting."""
    rows = [(*row[:4], CLOSED, row[5]) for row in rows[:-2]] + rows[-2:]          # a closed skirt: shins never cut through an edge
    low, waist = rows[0], rows[-2]
    edge = (low[0] + hem, low[1], low[2] * 0.93, low[3] * 0.93, low[4] * 0.97, low[5])
    hip, knee = (0, 0.03, 0.96), (0, -0.06, KNEE)
    for name in HEM:
        with body.bone(name, body.main, (0, waist[1], waist[0])):
            pass                                                # empty bones: only the skirt follows them
    for side, x in SIDES:
        with body.bone(f"Drape_{side}", body.main, (x * 0.09, hip[1], hip[2])):
            pass
        with body.bone(f"Fold_{side}", f"Drape_{side}", (x * 0.09, knee[1], knee[2])):
            pass
    with body.bone("Skirt", body.main, (0, waist[1], waist[0])) as p:
        _sheet(p, trim, [low, edge])
        _sheet(p, colour, _finer([edge] + rows[1:-1]))
    body.soft["Skirt"] = _drape(body.main, low[0], waist[0], waist[1])
    _sheet(body.p, colour, rows[-2:])
    top = rows[-1]
    skin(body.p, [((0, waist[1], waist[0] - 0.14), (0, 0, 1), waist[2] * 0.7, waist[3] * 0.7), ((0, waist[1], waist[0]), (0, 0, 1), waist[2] * 0.85, waist[3] * 0.85), ((0, top[1], top[0] + 0.03), (0, 0, 1), top[2] * 0.88, top[3] * 0.88)],
         lambda i, j, d: under, n=10)


def _finer(rows, cuts=3):
    """The same cloth with more rings, so that it can bend over a knee; the folds stay as they are."""
    out = [rows[0]]
    for low, high in zip(rows, rows[1:]):
        out += [tuple(a + (b - a) * k / cuts for a, b in zip(low, high)) for k in range(1, cuts + 1)]
    return out


def _ramp(u):
    return smooth(min(max(u, 0.0), 1.0))


def _drape(main, low, waist, middle):
    """Which bones a point of the skirt follows: the body at the waist, lower down the leg of its side (above or below the knee),
    and at the back partly the streaming hem."""
    def weigh(co):
        down = min(max((waist - co.z) / (waist - KNEE - 0.1), 0.0), 1.0) ** 0.5 * (0.55 + 0.45 * _ramp(co.z / 0.45))          # less at the ground, or the hem swings into the floor
        below = _ramp((KNEE + 0.1 - co.z) / 0.2)
        left = _ramp(0.5 + co.x / 0.14)
        stream = 0.45 * _ramp(0.5 + (co.y - middle) / 0.22) * _ramp((waist - co.z) / (waist - low))
        shares = {main: 1.0 - down}
        for side, f in (("L", left), ("R", 1.0 - left)):
            shares[f"Drape_{side}"] = down * f * (1.0 - stream) * (1.0 - below)
            shares[f"Fold_{side}"] = down * f * (1.0 - stream) * below
            shares[f"Hem_{side}"] = down * f * stream
        shares["HemB_L"], shares["HemB_R"] = shares.pop("Hem_L"), shares.pop("Hem_R")
        return shares
    return weigh


def _hem(pose, t, stride, lift, duty, trail, rise, sway):
    """The robe goes with the legs inside it, and `trail` and `rise` stream its back out."""
    for side, offset in (("L", 0.0), ("R", 0.5)):
        by = step(t + offset, stride, lift, duty)[0]
        aside = sway * wave(t, 1, 0.55)
        flutter = wave(t, 2, 0.15 + offset * 0.3)
        pose.shift(f"HemB_{side}", (aside * 1.5, max(by.y, 0.0) + trail * (1.0 + 0.2 * flutter), rise * (1.0 + 0.3 * flutter)))


def _follow(pose):
    """The skirt's leg bones turn as the legs do, but keep their own height: the hips drop inside the robe."""
    for side, _ in SIDES:
        pose.aim(f"Drape_{side}", pose.rot(f"Thigh_{side}"))
        pose.aim(f"Fold_{side}", pose.rot(f"Shin_{side}"))


def _legs(body, stance):
    """Thin shanks and long-toed feet under the hem, seen through the front."""
    for side, s in SIDES:
        hip, knee, ankle = (s * stance, 0.03, 0.96), (s * stance, -0.06, 0.52), (s * stance, 0.03, 0.09)
        with body.bone(f"Thigh_{side}", body.main, hip) as p:
            path(p, SKIN, (hip, knee), (0.045, 0.032), n=6)
        with body.bone(f"Shin_{side}", f"Thigh_{side}", knee) as p:
            ball(p, SKIN, knee, 0.038, n=6, rings=3)
            path(p, SKIN, (knee, ankle), (0.032, 0.027), n=6)
        with body.bone(f"Foot_{side}", f"Shin_{side}", ankle) as p:
            ball(p, SKIN, ankle, 0.038, n=6, rings=3)
            for dx in (-0.05, 0.0, 0.05):
                flow(p, SKIN, (ankle, (ankle[0] + dx, ankle[1] - 0.11, 0.03), (ankle[0] + dx * 1.5, ankle[1] - 0.22, 0.008)), (0.026, 0.017, 0.008), n=4, steps=1)


def _arm(body, s, side, shoulder, elbow, hand, sleeve, trim, fingers):
    a, b, c = (Vector((s * v[0], v[1], v[2])) for v in (shoulder, elbow, hand))
    with body.bone(f"Arm_{side}", "Torso", a) as p:
        ball(p, sleeve, a, 0.095, n=6, rings=3)
        flow(p, sleeve, (a, a.lerp(b, 0.5), b), (0.088, 0.072, 0.064), n=6, steps=1)
    with body.bone(f"Fore_{side}", f"Arm_{side}", b) as p:
        ball(p, sleeve, b, 0.066, n=6, rings=3)
        cuff = b.lerp(c, 0.5)
        path(p, sleeve, (b, b.lerp(c, 0.3), cuff), (0.064, 0.07, 0.11), n=8)
        path(p, trim, (b.lerp(c, 0.45), b.lerp(c, 0.53)), (0.108, 0.12), n=8)
        path(p, SKIN, (b.lerp(c, 0.4), c), (0.032, 0.026), n=6)
    with body.bone(f"Hand_{side}", f"Fore_{side}", c) as p:
        ball(p, SKIN, c, 0.042, n=6, rings=3)
        for dx, long in ((-0.05, 0.82), (-0.017, 1.0), (0.017, 0.96), (0.05, 0.78)):
            flow(p, SKIN, (c, c + Vector((dx, -0.035, -fingers * long * 0.5)), c + Vector((dx * 1.5, -0.07, -fingers * long))), (0.018, 0.013, 0.004), n=4, steps=1)


def _great_eye(body, name, parent, at, r, lids=True):
    """One eye on its own bone: it turns in its socket to follow."""
    with body.bone(name, parent, at) as p:
        eye(p, at, r, ball_colour=LIGHT, patch=PUPIL, size=0.85, n=14 if lids else 8, rings=10 if lids else 5, deep=0.62, squash=1.0)


# ----------------------------------------------------------------------------------------------------------------------
# Clips
# ----------------------------------------------------------------------------------------------------------------------

LEGS = (("Thigh_L", "Shin_L", "Foot_L", 0.0), ("Thigh_R", "Shin_R", "Foot_R", 0.5))


def _look(pose, t, eyes):
    for k, name in enumerate(eyes):
        pose.turn(name, z=13.0 * wave(t, 1, 0.13 * k) + 5.0 * wave(t, 2, 0.31 * k), x=5.0 * wave(t, 2, 0.21 * k))


def _idle(eyes, hang):
    def move(pose, t):
        pose.turn("Torso", x=1.2 * wave(t))
        pose.turn("Head", z=16.0 * wave(t, 1, 0.1), x=1.5 * wave(t, 2))
        for side, _ in SIDES:
            pose.shift(f"HemB_{side}", (0, 0.02 * (1.0 + wave(t, 1, 0.2)), 0))
        _look(pose, t, eyes)
        for side, s in SIDES:
            pose.turn(f"Arm_{side}", x=1.0 * wave(t, 1, 0.1 * s), y=-s * hang)
            pose.turn(f"Hand_{side}", x=6.0 * wave(t, 2, 0.2 * s))
        stand(pose, LEGS)
        _follow(pose)
    return move


def _crouch(pose, by):
    """Drop the hips inside the robe, which stays where it is: the legs need the slack to stride."""
    for name in ("Thigh_L", "Thigh_R"):
        pose.shift(name, (0, 0, -by))


def _walk(eyes, hang):
    """A slow glide: the robe sways, the arms hang still."""
    def move(pose, t):
        pose.shift("Body", (0.05 * wave(t), 0, 0.008 * (1.0 + wave(t, 2, 0.25))))
        _crouch(pose, 0.03)
        pose.turn("Body", y=2.0 * wave(t, 1, 0.05), z=3.5 * wave(t, 1, 0.3))
        pose.turn("Torso", x=2.0, y=-1.5 * wave(t, 1, 0.05), z=-3.0 * wave(t, 1, 0.3))
        _hem(pose, t, 0.36, 0.06, 0.68, 0.04, 0.01, 0.03)
        pose.turn("Head", x=-2.0, z=-2.0 * wave(t))
        _look(pose, t, eyes)
        for side, s in SIDES:
            pose.turn(f"Arm_{side}", y=-s * hang)
        plant(pose, LEGS, t, 0.36, 0.085, 0.68, toe=9.0)
        _follow(pose)
    return move


def _run(eyes, hang):
    """Leaning into it, the robe streaming out behind and the long hands reaching ahead."""
    def move(pose, t):
        pose.shift("Body", (0.02 * wave(t), 0, 0.022 * (1.0 + wave(t, 2, 0.25))))
        _crouch(pose, 0.07)
        pose.turn("Torso", x=22.0 + 3.0 * wave(t, 2), z=4.0 * wave(t))
        pose.turn("Neck", x=-8.0)
        pose.turn("Head", x=-12.0, z=-3.0 * wave(t))
        _hem(pose, t, 0.66, 0.16, 0.45, 0.22, 0.12, 0.03)
        _look(pose, t, eyes)
        for side, s in SIDES:
            pose.turn(f"Arm_{side}", x=-62.0 + 9.0 * s * wave(t), y=-s * hang)
            pose.turn(f"Fore_{side}", x=-24.0 + 7.0 * wave(t, 2, 0.2 * s))
            pose.turn(f"Hand_{side}", x=-10.0 + 14.0 * wave(t, 2, 0.35 + 0.1 * s))
        plant(pose, LEGS, t, 0.66, 0.16, 0.45, toe=16.0)
        _follow(pose)
    return move


def _clips(eyes, hang=0.0):
    return [("Idle", _idle(eyes, hang), 120), ("Walk", _walk(eyes, hang), 80), ("Run", _run(eyes, hang), 26)]


# ----------------------------------------------------------------------------------------------------------------------
# The three
# ----------------------------------------------------------------------------------------------------------------------

def watcher_1():
    """One great eye: a round pale face over a tall gold collar."""
    b = Body("GA_Watcher_01", "Body", (0, 0, 0.96))
    robe, trim, under = "navy", "alien_gold", "fabric_blue"
    _robe(b, robe, trim, under, [(0.13, 0, 0.46, 0.38, 0.5, 0.1), (0.45, 0, 0.3, 0.25, 0.4, 0.13), (0.95, 0, 0.19, 0.16, 0.24, 0.12), (1.36, 0, 0.15, 0.12, 0.1, 0.06)])
    with b.bone("Torso", "Body", (0, 0, 1.32)) as p:
        _sheet(p, robe, [(1.3, 0, 0.165, 0.135, 0.1, 0.05), (1.7, 0, 0.21, 0.14, 0.12, 0.06), (2.0, 0, 0.31, 0.18, 0.18, 0.07), (2.18, 0, 0.27, 0.16, 0.25, 0.05), (2.3, 0, 0.11, 0.09, 0.5, 0.0)])
        skin(p, [((0, 0, z), (0, 0, 1), rx, ry) for z, rx, ry in ((1.28, 0.13, 0.1), (1.7, 0.17, 0.11), (2.0, 0.25, 0.14), (2.24, 0.14, 0.09))], lambda i, j, d: under, n=10)
        path(p, trim, ((0, -0.135, 1.31), (0, -0.14, 1.72), (0, -0.175, 1.98)), (0.024, 0.02, 0.026), n=6)
        collar = [[(sin(a) * w, 0.03 + cos(a) * d, z) for a in (radians(v) for v in range(-120, 121, 20))] for z, w, d in ((2.14, 0.17, 0.11), (2.4, 0.27, 0.14), (2.68, 0.37, 0.13))]
        p.quads(trim, collar, thick=0.022, away_from=(0, -0.3, 2.4))
    with b.bone("Neck", "Torso", (0, -0.01, 2.26)) as p:
        flow(p, SKIN, ((0, -0.01, 2.22), (0, -0.04, 2.4), (0, -0.03, 2.56)), (0.066, 0.048, 0.055), n=8, steps=2)
    with b.bone("Head", "Neck", (0, -0.03, 2.54)) as p:
        ball(p, SKIN, (0, 0.0, 2.73), 0.26, n=12, rings=8, deep=0.66)
        for k, (w, z) in enumerate(((0.22, 2.9), (0.22, 2.56))):
            flow(p, SKIN, ((-w, -0.09, 2.73), (-w * 0.6, -0.16, z), (0, -0.185, z + (0.03 if k == 0 else -0.03)), (w * 0.6, -0.16, z), (w, -0.09, 2.73)),
                 (0.028, 0.045, 0.05, 0.045, 0.028), n=6, steps=2)
    _great_eye(b, "Eye", "Head", (0, -0.1, 2.73), 0.17)
    _legs(b, 0.09)
    for side, s in SIDES:
        _arm(b, s, side, (0.28, 0, 2.08), (0.53, 0.02, 1.52), (0.52, -0.08, 0.94), robe, trim, 0.4)
    return b, _clips(("Eye",))


def watcher_2():
    """Many eyes: a wide low crescent of a head with stalked eyes along it, a violet robe, long arms held wide."""
    b = Body("GA_Watcher_02", "Body", (0, 0, 0.96))
    robe, trim, under = "alien_violet", "tile_green", "fabric_grey"
    _robe(b, robe, trim, under, [(0.13, 0, 0.55, 0.44, 0.55, 0.11), (0.4, 0, 0.36, 0.3, 0.42, 0.15), (0.95, 0, 0.21, 0.17, 0.26, 0.13), (1.36, 0, 0.17, 0.13, 0.12, 0.06)])
    with b.bone("Torso", "Body", (0, 0, 1.32)) as p:
        _sheet(p, robe, [(1.3, 0, 0.185, 0.145, 0.12, 0.05), (1.65, 0, 0.23, 0.15, 0.14, 0.08), (1.95, 0, 0.42, 0.21, 0.2, 0.09), (2.08, 0, 0.36, 0.18, 0.3, 0.07), (2.18, 0, 0.12, 0.1, 0.5, 0.0)])
        skin(p, [((0, 0, z), (0, 0, 1), rx, ry) for z, rx, ry in ((1.28, 0.15, 0.11), (1.65, 0.18, 0.12), (1.95, 0.34, 0.16), (2.12, 0.13, 0.08))], lambda i, j, d: under, n=10)
        for s in (-1, 1):
            flow(p, trim, ((s * 0.42, -0.06, 1.98), (s * 0.19, -0.17, 1.86), (s * 0.035, -0.15, 1.55), (s * 0.025, -0.14, 1.33)), (0.03, 0.03, 0.024, 0.022), n=6, steps=2)
    with b.bone("Neck", "Torso", (0, 0, 2.14)) as p:
        flow(p, SKIN, ((0, 0, 2.1), (0, -0.03, 2.24), (0, -0.03, 2.36)), (0.08, 0.06, 0.075), n=8, steps=2)
    eyes = []
    with b.bone("Head", "Neck", (0, -0.02, 2.34)) as p:
        arc = [(-0.72, 2.74), (-0.58, 2.53), (-0.34, 2.42), (0.0, 2.39), (0.34, 2.42), (0.58, 2.53), (0.72, 2.74)]
        flow(p, SKIN, [(x, -0.02, z) for x, z in arc], (0.008, 0.07, 0.12, 0.14, 0.12, 0.07, 0.008), n=8, steps=2)
        flow(p, under, [(x * 0.94, 0.07, z + 0.04) for x, z in arc], (0.006, 0.05, 0.08, 0.095, 0.08, 0.05, 0.006), n=8, steps=2)
    for k, (x, foot, top, r) in enumerate(((0.0, 2.5, 2.66, 0.085), (-0.25, 2.5, 2.74, 0.066), (0.25, 2.5, 2.74, 0.066), (-0.47, 2.55, 2.76, 0.052), (0.47, 2.55, 2.76, 0.052))):
        name = f"Eye{k + 1}"
        with b.bone("Head", "", (0, 0, 0)) as p:
            flow(p, SKIN, ((x, -0.03, foot - 0.06), (x * 1.04, -0.07, (foot + top) / 2), (x * 1.08, -0.08, top)), (0.038, 0.026, 0.03), n=6, steps=2)
        _great_eye(b, name, "Head", (x * 1.08, -0.102, top), r, lids=False)
        eyes.append(name)
    _legs(b, 0.1)
    for side, s in SIDES:
        _arm(b, s, side, (0.37, 0, 1.96), (0.74, 0.02, 1.42), (0.8, -0.1, 0.96), robe, trim, 0.52)
    return b, _clips(tuple(eyes))


def watcher_3():
    """The old one: bent under a wide crest, one eye hung low beneath a hood, a brown robe that trails."""
    b = Body("GA_Watcher_03", "Body", (0, 0.1, 0.96))
    robe, trim, under = "fabric_brown", "copper", "dark_brown"
    _robe(b, robe, trim, under, [(0.13, 0.1, 0.52, 0.54, 0.42, 0.1), (0.45, 0.03, 0.34, 0.34, 0.34, 0.14), (0.95, 0.08, 0.23, 0.2, 0.22, 0.12), (1.34, 0.14, 0.2, 0.17, 0.1, 0.07)])
    with b.bone("Torso", "Body", (0, 0.14, 1.3)) as p:
        _sheet(p, robe, [(1.28, 0.14, 0.215, 0.18, 0.1, 0.06), (1.6, 0.17, 0.28, 0.23, 0.12, 0.08), (1.86, 0.1, 0.34, 0.27, 0.2, 0.08), (2.04, 0.0, 0.3, 0.25, 0.3, 0.05), (2.18, -0.08, 0.14, 0.12, 0.6, 0.0)])
        skin(p, [((0, y, z), (0, 0, 1), rx, ry) for z, y, rx, ry in ((1.26, 0.14, 0.18, 0.15), (1.6, 0.16, 0.23, 0.18), (1.9, 0.08, 0.28, 0.21), (2.12, -0.06, 0.12, 0.09))], lambda i, j, d: under, n=10)
        for s in (-1, 1):
            flow(p, trim, ((s * 0.09, -0.1, 2.12), (s * 0.2, -0.05, 2.3), (s * 0.34, -0.03, 2.52), (s * 0.3, -0.05, 2.66)), (0.032, 0.03, 0.026, 0.02), n=6, steps=2)
        arc = [(cos(a) * 0.62, -0.03 - 0.03 * sin(a), 2.14 + sin(a) * 0.55) for a in (radians(v) for v in range(8, 173, 41))]
        flow(p, trim, arc, (0.008, 0.038, 0.055, 0.038, 0.008), n=7, steps=4)
        for x, _, z in arc[1:-1]:
            spike(p, trim, (x, -0.05, z), (x * 1.22, -0.05, 2.14 + (z - 2.14) * 1.26), 0.035, n=5)
    with b.bone("Neck", "Torso", (0, -0.04, 2.08)) as p:
        flow(p, SKIN, ((0, -0.02, 2.06), (0, -0.2, 2.13), (0, -0.36, 2.04)), (0.085, 0.07, 0.07), n=8, steps=2)
    with b.bone("Head", "Neck", (0, -0.34, 2.05)) as p:
        hood = [[(sin(a) * w, y + 0.02 * cos(a), h + cos(a) * w * 0.95) for a in (radians(v) for v in range(-125, 126, 25))] for y, w, h in ((-0.24, 0.1, 2.06), (-0.4, 0.19, 2.02), (-0.58, 0.2, 1.97))]
        p.quads(robe, hood, thick=0.025, away_from=(0, -0.42, 1.95))
        ball(p, SKIN, (0, -0.42, 1.98), 0.13, n=12, rings=8)
    _great_eye(b, "Eye", "Head", (0, -0.52, 1.97), 0.095)
    _legs(b, 0.1)
    for side, s in SIDES:
        _arm(b, s, side, (0.27, 0.04, 1.88), (0.48, -0.16, 1.32), (0.45, -0.44, 0.82), robe, trim, 0.46)
    return b, _clips(("Eye",))


MODELS = {"watcher_1": watcher_1, "watcher_2": watcher_2, "watcher_3": watcher_3}
