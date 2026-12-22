"""Synthetic Biologic: grown and built at once. Muscle in strands, pale bone showing, tubes that go into the flesh, grown shell plates,
a low head with a jaw, one arm unlike the other, flat broad feet."""

from math import pi, sin

from mathutils import Vector

from alien_rig import SIDES, Body, plant, stand, walking, wave
from alien_shapes import ball, flow, path, skin, slab, spike, stack, strand, torus

MUSCLE, DEEP, BONE, SKIN, TUBE, LIGHT, DARK = "meat_red", "fabric_red", "horn_cream", "pink", "rubber", "glow_green", "black"


def _muscle(p, a, b, fat, spread=1.0, n=5):
    """A limb of muscle: a belly of dark flesh with three lighter strands wound along it and pale sinew at both ends."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = way.cross(Vector((0, 0, 1)) if abs(way.z) < 0.9 else Vector((0, 1, 0))).normalized()
    other = way.cross(side)
    mid = a.lerp(b, 0.45)
    path(p, DEEP, (a, mid, b), (fat * 0.55, fat * 0.78, fat * 0.4), n=n)
    for k in range(3):
        ang = 2 * pi * k / 3 + 0.5
        out = side * sin(ang) + other * sin(ang + pi / 2)
        out2 = side * sin(ang + 1.0) + other * sin(ang + 1.0 + pi / 2)
        flow(p, MUSCLE, (a + out * fat * 0.28, mid + out2 * fat * 0.62 * spread, b + out2 * fat * 0.18), (fat * 0.22, fat * 0.48, fat * 0.12), n=4, steps=1)
    for end, toward in ((a, mid), (b, mid)):
        cap = end - (toward - end).normalized() * 0.008          # proud of the flesh, so the two ends are not one face
        path(p, BONE, (cap, end.lerp(toward, 0.22)), (fat * 0.55, fat * 0.3), n=n)


def _knob(p, at, r, colour=BONE):
    ball(p, colour, at, r, n=5, rings=2)


def _tube(p, points, r=0.038):
    """A feed tube: it starts and ends in a puckered collar of skin."""
    flow(p, TUBE, points, [r] * len(points), n=5, steps=1)
    for end, nxt in ((points[0], points[1]), (points[-1], points[-2])):
        a, b = Vector(end), Vector(nxt)
        d = (b - a).normalized()
        path(p, SKIN, (a - d * 0.03, a + d * 0.025, a + d * 0.055), (r * 2.1, r * 1.8, r * 1.15), n=4)


def _foot(p, ankle, size):
    """A flat broad foot: a pad on the floor, two bone toes forward and one heel spur."""
    x, y, _ = ankle
    stack(p, SKIN, [(0.0, x, y - 0.06, 0.12 * size, 0.17 * size), (0.055, x, y - 0.05, 0.11 * size, 0.155 * size), (0.13, x, y, 0.055 * size, 0.06 * size)], n=8)
    path(p, DEEP, (ankle, (x, y, 0.1)), (0.06 * size, 0.07 * size), n=6)
    for dx in (-0.065, 0.065):
        flow(p, BONE, ((x + dx * size, y - 0.17 * size, 0.052 * size), (x + dx * 1.45 * size, y - 0.29 * size, 0.05 * size), (x + dx * 1.6 * size, y - 0.36 * size, 0.022 * size)), (0.045 * size, 0.03 * size, 0.006), n=4, steps=1)
    spike(p, BONE, (x, y + 0.08 * size, 0.055 * size), (x, y + 0.22 * size, 0.03 * size), 0.035 * size, n=5)


def _legs(body, thick, spread):
    for side, s in SIDES:
        hip, knee, ankle = (s * 0.2, 0.12, 1.02), (s * spread, -0.22, 0.66), (s * spread, 0.22, 0.34)
        with body.bone(f"Thigh_{side}", "Hips", hip) as p:
            _knob(p, hip, 0.11 * thick, DEEP)
            _muscle(p, hip, knee, 0.17 * thick)
        with body.bone(f"Shin_{side}", f"Thigh_{side}", knee) as p:
            _knob(p, knee, 0.085 * thick)
            path(p, BONE, (knee, ankle), (0.045 * thick, 0.038 * thick), n=6)
            flow(p, MUSCLE, ((s * spread, -0.14, 0.64), (s * spread, 0.1, 0.58), ankle), (0.05 * thick, 0.075 * thick, 0.02 * thick), n=6, steps=1)
            slab(p, BONE, ((s * spread - 0.075, -0.3, 0.63), (s * spread + 0.075, -0.3, 0.63), (s * spread + 0.035, -0.22, 0.86), (s * spread - 0.035, -0.22, 0.86)), (0, 0.09, 0))
        with body.bone(f"Foot_{side}", f"Shin_{side}", ankle) as p:
            _knob(p, ankle, 0.07 * thick)
            _foot(p, ankle, thick)


def _chest_colour(i, j, way):
    """Skin over the back and the top, muscle strands elsewhere."""
    if way.y > 0.5 or i == 3:
        return SKIN
    return DEEP if j % 2 else MUSCLE


def _trunk(body):
    """Hips (main bone), a waist of bare bone and tube, and the chest on the Spine: flesh with bone ribs and grown skin."""
    p = body.p
    skin(p, [((0, 0.12, z), (0, 0, 1), rx, ry) for z, rx, ry in ((0.9, 0.09, 0.08), (0.97, 0.22, 0.17), (1.08, 0.2, 0.15), (1.14, 0.1, 0.09))],
         lambda i, j, d: DEEP if i == 1 else SKIN, n=10)
    with body.bone("Spine", "Hips", (0, 0.11, 1.1)) as p:
        for z in (1.11, 1.19, 1.27):
            stack(p, BONE, [(z - 0.045, 0, 0.11, 0.07, 0.065), (z, 0, 0.11, 0.1, 0.09), (z + 0.045, 0, 0.11, 0.065, 0.06)], n=8)
        for s in (-1, 1):
            _tube(p, ((s * 0.13, 0.14, 1.06), (s * 0.18, 0.13, 1.2), (s * 0.2, 0.08, 1.33)), 0.032)
        skin(p, [((0, y, z), (0, 0, 1), rx, ry) for z, y, rx, ry in ((1.28, 0.07, 0.17, 0.14), (1.45, 0.0, 0.36, 0.25), (1.66, 0.05, 0.43, 0.28), (1.82, 0.13, 0.28, 0.19), (1.9, 0.16, 0.08, 0.06))],
             _chest_colour, n=14)
        for z, y, w in ((1.4, -0.245, 0.24), (1.52, -0.27, 0.3), (1.64, -0.275, 0.33)):
            for s in (-1, 1):
                flow(p, BONE, ((s * 0.02, y, z - 0.03), (s * w * 0.6, y + 0.01, z), (s * w, y + 0.13, z + 0.06)), (0.026, 0.03, 0.012), n=4, steps=1)
        path(p, BONE, ((0, -0.255, 1.36), (0, -0.275, 1.52), (0, -0.265, 1.7)), (0.035, 0.045, 0.03), n=6)


def _head(body, z, crest=False):
    """A low head thrust forward: a skull cap of bone over skin, small lit eyes deep under it, a hanging jaw with teeth."""
    neck = (0, -0.14, z)
    with body.bone("Head", "Spine", neck) as p:
        flow(p, MUSCLE, ((0, -0.05, z + 0.02), (0, -0.2, z + 0.03), (0, -0.3, z)), (0.12, 0.09, 0.08), n=7, steps=1)
        ball(p, SKIN, (0, -0.36, z - 0.01), 0.125, n=8, rings=4, deep=1.1)
        skin(p, [((0, y, h), (0, -1, -0.15), rx, rz) for y, h, rx, rz in ((-0.22, z + 0.07, 0.08, 0.035), (-0.34, z + 0.1, 0.155, 0.065), (-0.47, z + 0.075, 0.125, 0.04), (-0.53, z + 0.05, 0.045, 0.018))],
             lambda i, j, d: BONE, n=9, spin=pi / 2)
        for s in (-1, 1):
            ball(p, DARK, (s * 0.06, -0.47, z + 0.015), 0.04, n=5, rings=2, deep=0.6)
            ball(p, LIGHT, (s * 0.06, -0.492, z + 0.015), 0.023, n=5, rings=2)
            _tube(p, ((s * 0.1, -0.34, z - 0.06), (s * 0.2, -0.22, z - 0.11), (s * 0.19, -0.03, z - 0.08)), 0.02)
        for k in range(5):
            x = -0.07 + 0.035 * k
            spike(p, BONE, (x * 0.85, -0.45, z - 0.025), (x * 0.85, -0.485, z - 0.092), 0.014)
        if crest:
            for s in (-1, 1):
                flow(p, BONE, ((s * 0.08, -0.3, z + 0.13), (s * 0.19, -0.2, z + 0.3), (s * 0.23, -0.02, z + 0.43)), (0.05, 0.032, 0.004), n=6, steps=1)
    with body.bone("Jaw", "Head", (0, -0.31, z - 0.07)) as p:
        flow(p, SKIN, ((0, -0.3, z - 0.085), (0, -0.4, z - 0.145), (0, -0.475, z - 0.14)), ((0.075, 0.03), (0.095, 0.032), (0.055, 0.018)), n=8, steps=1)
        for k in range(4):
            x = -0.042 + 0.028 * k
            spike(p, BONE, (x, -0.455, z - 0.14), (x, -0.48, z - 0.08), 0.012)


def _upper(body, side, sh, el, fat):
    with body.bone(f"UpperArm_{side}", "Spine", sh) as p:
        _knob(p, sh, fat * 0.85, DEEP)
        _muscle(p, sh, el, fat)


def _pauldron(p, centre, r):
    """A grown shoulder: overlapping bone plates."""
    x, y, z = centre
    for k in range(3):
        stack(p, BONE, [(z - 0.04 - k * 0.09, x + (1 if x > 0 else -1) * k * 0.04, y, r * (0.95 - k * 0.1), r * (0.85 - k * 0.08)),
                        (z + 0.05 - k * 0.09, x, y, r * (0.7 - k * 0.08), r * (0.6 - k * 0.06)), (z + 0.09 - k * 0.09, x, y, r * 0.25, r * 0.2)], n=8)


def _claws(p, at, size, count=3):
    x, y, z = at
    for dx, dz in ((-0.09, 0.0), (0.09, 0.0), (0.0, -0.11))[:count]:
        flow(p, BONE, (at, (x + dx * size, y - 0.13 * size, z + dz * size - 0.02), (x + dx * 0.45 * size, y - 0.25 * size, z + dz * 0.4 * size - 0.08)), (0.035 * size, 0.028 * size, 0.004), n=4, steps=1)


# ----------------------------------------------------------------------------------------------------------------------
# Clips
# ----------------------------------------------------------------------------------------------------------------------

LEGS = (("Thigh_L", "Shin_L", "Foot_L", 0.0), ("Thigh_R", "Shin_R", "Foot_R", 0.5))


def _arms(pose, t, times, swing, lift, sides_):
    for side, s in SIDES:
        a, b = sides_[side]
        pose.turn(f"UpperArm_{side}", x=lift * a - swing * a * s * wave(t, times))
        pose.turn(f"Fore_{side}", x=-swing * b * 0.6 * s * wave(t, times, 0.12) + lift * b * 0.3)


def _idle(weights):
    def move(pose, t):
        breath = wave(t, 2)
        pose.shift("Hips", (0.018 * wave(t), 0, -0.02 - 0.012 * breath))
        pose.turn("Spine", x=2.0 * breath, z=-2.0 * wave(t))
        pose.turn("Head", x=3.0 * wave(t, 1, 0.2), z=10.0 * wave(t, 1, 0.08), y=3.0 * wave(t, 3))
        pose.shift("Head", (0, -0.012, 0))          # its hoses and jaw clear of the collar
        pose.turn("Jaw", x=10.0 * (0.5 - 0.5 * sin(2 * pi * 3 * t + 1.3)))
        _arms(pose, t, 2, 3.0 * 1.0, 0.0, weights)
        stand(pose, LEGS)
    return move


def _gait(weights, stride, lift, duty, lean, drop, bob, swing, raised, out):
    def move(pose, t):
        pose.shift("Hips", (0.03 * wave(t), 0, -drop + bob * wave(t, 2, 0.25)))
        pose.turn("Hips", z=-5.0 * wave(t))
        pose.turn("Spine", x=lean + 2.0 * wave(t, 2), z=7.0 * wave(t))
        pose.turn("Head", x=-lean * 0.8, z=-4.0 * wave(t))
        pose.turn("Jaw", x=12.0 * (0.5 - 0.5 * sin(2 * pi * 2 * t + 1.3)))
        _arms(pose, t, 1, swing, raised, weights)
        pose.turn("UpperArm_R", y=out)          # a wide load is carried clear of the knees
        plant(pose, LEGS, t, stride, lift, duty, toe=8.0)
    return move


def _clips(weights, walk, run, out=0.0):
    return walking((_idle(weights), 96), (_gait(weights, *walk, out), 36), (_gait(weights, *run, out), 20))


# ----------------------------------------------------------------------------------------------------------------------
# The three
# ----------------------------------------------------------------------------------------------------------------------

WALK = (0.54, 0.13, 0.64, 4.0, 0.07, 0.025, 14.0, 0.0)
RUN = (0.78, 0.24, 0.42, 13.0, 0.11, 0.045, 26.0, -26.0)


def synth_1():
    """The brute: a huge piston fist on its right arm, a thin frame arm of bone with three grips on its left."""
    b = Body("GA_SyntheticBiologic_01", "Hips", (0, 0.12, 1.02))
    _trunk(b)
    _legs(b, 1.0, 0.3)
    _head(b, 1.72)
    with b.bone("Spine", "", (0, 0, 0)) as p:
        _pauldron(p, (-0.54, 0.02, 1.8), 0.3)
        for s, far in ((-1, 0.62), (1, 0.46)):
            _tube(p, ((s * 0.14, 0.26, 1.42), (s * 0.3, 0.52, 1.66), (s * far, 0.26, 1.9), (s * far, 0.04, 1.74)), 0.045)
    _upper(b, "R", (-0.52, 0.02, 1.68), (-0.86, 0.04, 1.24), 0.2)
    with b.bone("Fore_R", "UpperArm_R", (-0.86, 0.04, 1.24)) as p:
        _knob(p, (-0.86, 0.04, 1.24), 0.15)
        _muscle(p, (-0.86, 0.04, 1.24), (-0.86, -0.2, 0.76), 0.25, spread=1.1, n=8)
        stack(p, BONE, [(0.52, -0.86, -0.27, 0.17, 0.17), (0.66, -0.86, -0.24, 0.22, 0.21), (0.84, -0.86, -0.17, 0.17, 0.16)], n=8)
        stack(p, SKIN, [(0.24, -0.86, -0.32, 0.17, 0.15), (0.34, -0.86, -0.32, 0.25, 0.22), (0.54, -0.86, -0.27, 0.2, 0.18)], n=8)
        for k in range(4):
            x = -1.02 + 0.107 * k
            flow(p, BONE, ((x, -0.42, 0.45), (x, -0.56, 0.4), (x, -0.55, 0.27)), (0.05, 0.042, 0.012), n=6, steps=1)
        _tube(p, ((-0.98, -0.02, 1.16), (-1.12, -0.12, 0.92), (-1.0, -0.22, 0.72)), 0.032)
    with b.bone("UpperArm_L", "Spine", (0.44, 0.04, 1.64)) as p:
        _knob(p, (0.44, 0.04, 1.64), 0.13, DEEP)
        path(p, BONE, ((0.44, 0.04, 1.64), (0.68, 0.06, 1.3)), (0.05, 0.042), n=6)
        _muscle(p, (0.46, 0.0, 1.66), (0.67, 0.02, 1.34), 0.075)
    with b.bone("Fore_L", "UpperArm_L", (0.68, 0.06, 1.3)) as p:
        _knob(p, (0.68, 0.06, 1.3), 0.075)
        for off in (-0.035, 0.035):
            path(p, BONE, ((0.68 + off, 0.06, 1.3), (0.64 + off, -0.24, 1.02)), (0.028, 0.026), n=5)
        _tube(p, ((0.68, 0.11, 1.28), (0.72, -0.02, 1.06), (0.64, -0.2, 1.03)), 0.016)
        _knob(p, (0.64, -0.25, 1.01), 0.065, SKIN)
        _claws(p, (0.64, -0.27, 1.01), 1.0)
    return b, _clips({"L": (1.0, 1.0), "R": (0.45, 0.35)}, WALK, RUN, out=6.0)


def synth_2():
    """The lancer: the left arm grown into a long ram of bone, a small gripping hand on the right, fins of bone down the back."""
    b = Body("GA_SyntheticBiologic_02", "Hips", (0, 0.12, 1.02))
    _trunk(b)
    _legs(b, 1.15, 0.36)
    _head(b, 1.68)
    with b.bone("Spine", "", (0, 0, 0)) as p:
        for k in range(3):
            y, z = 0.18 + k * 0.045, 1.86 - k * 0.17
            slab(p, BONE, ((-0.035, y - 0.05, z), (-0.035, y + 0.14, z - 0.12), (-0.035, y + 0.46 - k * 0.06, z + 0.36 - k * 0.12)), (0.07, 0, 0))
        _pauldron(p, (0.54, 0.02, 1.8), 0.25)
        _tube(p, ((0.16, 0.26, 1.44), (0.46, 0.46, 1.7), (0.74, 0.3, 1.72), (0.74, 0.14, 1.5)), 0.045)
    _upper(b, "L", (0.52, 0.02, 1.68), (0.76, 0.2, 1.36), 0.18)
    with b.bone("Fore_L", "UpperArm_L", (0.76, 0.2, 1.36)) as p:
        _knob(p, (0.76, 0.2, 1.36), 0.14)
        _muscle(p, (0.76, 0.2, 1.36), (0.7, -0.4, 1.12), 0.23, spread=1.1, n=8)
        stack(p, SKIN, [(0.96, 0.7, -0.46, 0.08, 0.08), (1.1, 0.7, -0.44, 0.19, 0.17), (1.24, 0.7, -0.4, 0.08, 0.08)], n=8)
        strand(p, (BONE,), ((0.7, -0.44, 1.11), (0.7, -0.78, 1.02), (0.7, -1.15, 0.9), (0.7, -1.5, 0.74)), (0.14, 0.11, 0.065, 0.004), n=7, steps=3)
        for k in range(3):
            y, z = -0.64 - 0.22 * k, 1.1 - 0.075 * k
            spike(p, BONE, (0.7, y, z), (0.7, y + 0.11, z + 0.19 - 0.03 * k), 0.045, n=5)
    with b.bone("UpperArm_R", "Spine", (-0.46, 0.02, 1.62)) as p:
        _knob(p, (-0.46, 0.02, 1.62), 0.13, DEEP)
        _muscle(p, (-0.46, 0.02, 1.62), (-0.68, -0.02, 1.32), 0.11)
    with b.bone("Fore_R", "UpperArm_R", (-0.68, -0.02, 1.32)) as p:
        _knob(p, (-0.68, -0.02, 1.32), 0.08)
        _muscle(p, (-0.68, -0.02, 1.32), (-0.54, -0.28, 1.18), 0.09)
        _knob(p, (-0.53, -0.3, 1.17), 0.07, SKIN)
        _claws(p, (-0.53, -0.32, 1.17), 0.85)
    return b, _clips({"L": (0.25, 0.2), "R": (1.0, 1.0)}, WALK, RUN, out=6.0)


def synth_3():
    """The bulwark: a tall shield of shell grown on the right arm, two sacs on its back, a crested head."""
    b = Body("GA_SyntheticBiologic_03", "Hips", (0, 0.12, 1.02))
    _trunk(b)
    _legs(b, 1.2, 0.34)
    _head(b, 1.72, crest=True)
    with b.bone("Spine", "", (0, 0, 0)) as p:
        for s in (-1, 1):
            ball(p, SKIN, (s * 0.2, 0.34, 1.82), 0.17, n=8, rings=4, squash=1.45)
            ball(p, LIGHT, (s * 0.2, 0.4, 2.04), 0.085, n=6, rings=2, squash=0.8)
            for z in (1.7, 1.86, 2.0):
                torus(p, BONE, (s * 0.2, 0.345, z), 0.165 if z < 1.95 else 0.11, 0.022, n=8, m=3)
            _tube(p, ((s * 0.14, 0.2, 1.36), (s * 0.34, 0.4, 1.5), (s * 0.28, 0.42, 1.68)), 0.035)
        _pauldron(p, (0.5, 0.02, 1.78), 0.23)
    _upper(b, "R", (-0.46, 0.0, 1.66), (-0.74, 0.0, 1.32), 0.17)
    with b.bone("Fore_R", "UpperArm_R", (-0.74, 0.0, 1.32)) as p:
        _knob(p, (-0.74, 0.0, 1.32), 0.13)
        _muscle(p, (-0.74, 0.0, 1.32), (-0.76, -0.36, 1.1), 0.17)
        outline = ((-1.14, 0.44), (-0.84, 0.24), (-0.48, 0.44), (-0.4, 1.64), (-0.78, 1.94), (-1.2, 1.64))
        slab(p, SKIN, [(x, -0.46, z) for x, z in outline], (0, 0.1, 0))
        for z in (0.52, 0.78, 1.04, 1.3):
            flow(p, BONE, ((-1.16, -0.47, z + 0.1), (-0.8, -0.55, z), (-0.44, -0.47, z + 0.1)), (0.035, 0.065, 0.035), n=6, steps=1)
        flow(p, BONE, ((-0.8, -0.5, 0.26), (-0.8, -0.55, 1.1), (-0.78, -0.5, 1.92)), (0.04, 0.06, 0.035), n=6, steps=1)
    with b.bone("UpperArm_L", "Spine", (0.46, 0.02, 1.64)) as p:
        _knob(p, (0.46, 0.02, 1.64), 0.13, DEEP)
        _muscle(p, (0.46, 0.02, 1.64), (0.7, 0.0, 1.24), 0.15)
    with b.bone("Fore_L", "UpperArm_L", (0.7, 0.0, 1.24)) as p:
        _knob(p, (0.7, 0.0, 1.24), 0.1)
        _muscle(p, (0.7, 0.0, 1.24), (0.66, -0.24, 0.88), 0.14)
        _knob(p, (0.66, -0.26, 0.84), 0.11, SKIN)
        _claws(p, (0.66, -0.3, 0.83), 1.0)
    return b, _clips({"L": (1.0, 1.0), "R": (0.3, 0.2)}, WALK, (0.7, 0.2, 0.46, 9.0, 0.11, 0.035, 18.0, -5.0), out=11.0)


MODELS = {"synth_1": synth_1, "synth_2": synth_2, "synth_3": synth_3}
