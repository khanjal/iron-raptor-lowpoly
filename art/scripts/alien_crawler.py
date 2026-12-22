"""Crawler: low and long, belly near the floor, elbows cocked over its back, splayed long-fingered hands, a wide head with rows of red eyes."""

from math import pi, radians, sin

from mathutils import Euler, Vector

from alien_rig import SIDES, Body, plant, stand, walking, wave
from alien_shapes import ball, flow, path, skin, spike

EYE, MOUTH, TOOTH = "glow_red", "black", "horn_cream"


def _hand(p, at, s, forward, colour, size, fingers=4, claws=True):
    """A splayed hand flat on the floor, its long fingers reaching."""
    x, y, _ = at
    palm = (x + s * 0.02, y - 0.09 * forward * size, 0.05)
    path(p, colour, (at, palm), (0.05 * size, (0.085 * size, 0.045)), n=6)
    spread = ((-0.14, -0.29), (0.02, -0.36), (0.17, -0.26), (0.22, -0.03))[:fingers]
    for dx, dy in spread:
        tip = Vector((x + s * dx * size, y + dy * size * forward, 0.012))
        knuckle = Vector(((x + tip.x) / 2 + s * 0.02, (y + tip.y) / 2, 0.13 * size))
        path(p, colour, (palm, knuckle, tip), (0.032 * size, 0.03 * size, 0.009), n=4)
        if claws:
            spike(p, TOOTH, tip, tip + Vector((s * dx * 0.2, -0.06 * forward, -0.01)), 0.012)


def _limb(body, name, s, parent, root, elbow, wrist, skin_colour, joint, size=1.0, forward=1.0, fingers=4):
    """One limb of three bones: Upper_, Lower_ and Hand_; returns (upper, lower, hand) for the gait."""
    a, b, c = (Vector((s * v[0], v[1], v[2])) for v in (root, elbow, wrist))
    upper, lower, hand = f"Upper{name}", f"Lower{name}", f"Hand{name}"
    fine = size > 0.8                                                # the many short legs are plainer
    sides, rounds = (7, 3) if fine else (5, 2)
    with body.bone(upper, parent, a) as p:
        ball(p, joint, a, 0.095 * size, n=sides - 1, rings=rounds)
        flow(p, skin_colour, (a, a.lerp(b, 0.45), b), (0.08 * size, 0.12 * size, 0.052 * size), n=sides, steps=1)
    with body.bone(lower, upper, b) as p:
        ball(p, joint, b, 0.07 * size, n=sides - 1, rings=rounds)
        flow(p, skin_colour, (b, b.lerp(c, 0.35), c), (0.052 * size, 0.074 * size, 0.036 * size), n=sides, steps=1)
    with body.bone(hand, lower, c) as p:
        ball(p, joint, c, 0.047 * size, n=sides - 1, rings=rounds)
        _hand(p, c, s, forward, skin_colour, size, fingers, claws=fine)
    return upper, lower, hand


def _banded(top, under, base, high, low):
    """A skin() picker: `top` on the faces looking up (above `high`), `under` on those looking down (below `low`), else `base`."""
    def pick(_i, _j, way):
        if way.z > high:
            return top
        return under if way.z < low else base
    return pick


def _trunk(p, rows, skin_colour, stripe, belly, n=12):
    """A trunk of rows (y, z, half width, half height): a dark ridge down the back, a pale belly."""
    skin(p, [((0, y, z), (0, 1, 0), rx, rz) for y, z, rx, rz in rows],
         _banded(stripe, belly, skin_colour, 0.9, -0.55), n=n)


def _spines(p, points, high):
    for y, z in points:
        spike(p, TOOTH, (0, y, z), (0, y + high * 0.9, z + high), high * 0.3, n=5)


def _fangs(p, y, z, half, count, drop, length):
    """A row of teeth along a mouth `half` wide at depth y."""
    for k in range(count):
        x = -half + 2 * half * (k + 0.5) / count
        spike(p, TOOTH, (x, y, z), (x, y - 0.015, z + drop * length), length * 0.3)


def _red_eyes(p, places, r):
    """Each eye a lit bead in a dark socket, standing clear of the hide."""
    for s in (-1, 1):
        for x, y, z, k in places:
            ball(p, MOUTH, (s * x, y + r * 0.35 * k, z), r * k * 1.35, n=8, rings=4, deep=0.6)
            ball(p, EYE, (s * x, y - r * 0.25 * k, z + r * 0.1), r * k, n=8, rings=4, deep=0.8)


def _tail(body, name, parent, pts, fat, colour):
    with body.bone(f"{name}1", parent, pts[0]) as p:
        flow(p, colour, pts[:2], (fat, fat * 0.6), n=6, steps=1)
    with body.bone(f"{name}2", f"{name}1", pts[1]) as p:
        flow(p, colour, pts[1:], (fat * 0.62, fat * 0.3, 0.004), n=6, steps=2)


# ----------------------------------------------------------------------------------------------------------------------
# Clips
# ----------------------------------------------------------------------------------------------------------------------

def _head_moves(pose, t, times, jaws, jaw_open):
    for name, axis, s in jaws:
        a = jaw_open * (0.5 - 0.5 * sin(2 * pi * times * t + 1.4))
        pose.turn(name, x=a * axis[0] * s, z=a * axis[1] * s)


def _tails(pose, t, tails, amp, raised=0.0):
    for k, name in enumerate(tails):
        pose.turn(f"{name}1", z=amp * wave(t, 1, 0.3 * k), x=amp * 0.3 * wave(t, 2, 0.1 * k) + raised)
        pose.turn(f"{name}2", z=amp * 1.5 * wave(t, 1, 0.3 * k + 0.2))


def _idle(legs, tails, jaws, spine, breathe):
    """The head sweeps from side to side while the front claws knead the floor, one and then the other."""
    front = legs[:2]

    def move(pose, t):
        pose.shift("Body", (0.03 * wave(t), 0, -breathe * (1.0 + wave(t, 2))))
        pose.turn("Body", z=3.0 * wave(t))
        for k, name in enumerate(spine):
            pose.turn(name, z=-4.0 * wave(t, 1, 0.1 * k), x=1.5 * wave(t, 2, 0.2 * k))
        pose.turn("Neck", x=3.0 * wave(t, 2), z=6.0 * wave(t, 1, 0.15))
        pose.turn("Head", z=4.0 * wave(t, 1, 0.25), y=6.0 * wave(t, 2, 0.3))
        _head_moves(pose, t, 3, jaws, 9.0)
        _tails(pose, t, tails, 14.0)
        stand(pose, legs[2:])
        for k, (upper, lower, hand, _) in enumerate(front):
            up = max(0.0, wave(t, 3, 0.5 * k)) ** 2
            pose.reach(upper, lower, hand, pose.bones[hand][1] + Vector((0, -0.08 * up, 0.13 * up)))
            pose.aim(hand, Euler((radians(-22.0 * up), 0.0, 0.0), "XYZ").to_quaternion())
    return move


def _gait(legs, tails, jaws, spine, pace, flare=(0.0, 0.0)):
    """`flare` = degrees the front and the hind elbows swing out, clear of the body.
    `pace` = stride, lift, duty, drop, bob, weave (side to side), pitch (nose up and down), flex (the back arching)."""
    stride, lift, duty, drop, bob, weave, pitch, flex = pace

    def move(pose, t):
        pose.shift("Body", (0.035 * wave(t), 0, -drop + bob * wave(t, 2, 0.1)))
        pose.turn("Body", z=weave * wave(t), y=2.5 * wave(t, 1, 0.25), x=pitch * wave(t, 1, 0.2))
        for k, name in enumerate(spine):
            pose.turn(name, z=-weave * 1.6 * wave(t, 1, 0.2 * (k + 1)), x=-pitch * wave(t, 1, 0.2) + flex * wave(t, 1, 0.45 + 0.5 * k))
        pose.turn("Neck", z=-weave * 1.3 * wave(t), x=-2.0 * pitch * wave(t, 1, 0.2) + 3.0 * wave(t, 2, 0.2) - abs(pitch) * 0.6)
        pose.turn("Head", z=-weave * 0.5 * wave(t, 1, 0.1))
        _head_moves(pose, t, 2, jaws, 12.0)
        _tails(pose, t, tails, 18.0, 0.9 * abs(pitch) + 0.6 * flex)
        plant(pose, legs, t, stride, lift, duty, toe=5.0)
        for n, (upper, lower, hand, _) in enumerate(legs):
            pose.flare(upper, lower, hand, flare[2 * n // len(legs)] * (1.0 if upper.endswith("L") else -1.0))
    return move


def _clips(legs, tails, jaws, spine, walk, run, run_order, breathe=0.014, run_flare=(0.0, 0.0), walk_flare=(0.0, 0.0)):
    """`run_order`: the phase of each leg when running (walking uses the phases in `legs`)."""
    fast = [(u, low, hand, o) for (u, low, hand, _), o in zip(legs, run_order)]
    return walking((_idle(legs, tails, jaws, spine, breathe), 96), (_gait(legs, tails, jaws, spine, walk, walk_flare), 36),
                   (_gait(fast, tails, jaws, spine, run, run_flare), 20))


def _legs(limbs, offsets):
    return [(u, l, h, o) for (u, l, h), o in zip(limbs, offsets)]


# ----------------------------------------------------------------------------------------------------------------------
# The three
# ----------------------------------------------------------------------------------------------------------------------

def crawler_1():
    """The hunter: four muscled limbs, a wide hammer of a head held just off the floor, a split tail."""
    b = Body("GA_Crawler_01", "Body", (0, 0.2, 0.36))
    hide, joint, ridge, belly = "grey_suit", "rubber", "shadow", "fur_grey"
    _trunk(b.p, [(-0.55, 0.36, 0.15, 0.12), (-0.3, 0.42, 0.34, 0.22), (0.12, 0.32, 0.19, 0.14)], hide, ridge, belly)
    _spines(b.p, [(-0.42, 0.55), (-0.25, 0.61), (-0.05, 0.5)], 0.18)
    with b.bone("Haunch", "Body", (0, 0.12, 0.32)) as p:
        ball(p, hide, (0, 0.12, 0.32), 0.135, n=8, rings=4)
        _trunk(p, [(0.12, 0.32, 0.19, 0.14), (0.52, 0.37, 0.28, 0.19), (0.85, 0.33, 0.11, 0.1)], hide, ridge, belly)
        _spines(p, [(0.45, 0.53), (0.66, 0.47)], 0.18)
    with b.bone("Neck", "Body", (0, -0.5, 0.36)) as p:
        flow(p, hide, ((0, -0.48, 0.36), (0, -0.68, 0.28), (0, -0.86, 0.3)), (0.14, 0.11, 0.11), n=10, steps=2)
    with b.bone("Head", "Neck", (0, -0.82, 0.3)) as p:
        skin(p, [((0, y, z), (0, -1, 0), rx, rz) for y, z, rx, rz in ((-0.76, 0.3, 0.13, 0.1), (-0.93, 0.33, 0.42, 0.14), (-1.07, 0.34, 0.5, 0.11), (-1.17, 0.33, 0.42, 0.055))],
             _banded(ridge, MOUTH, hide, 0.92, -0.7), n=14)
        _red_eyes(p, [(0.13, -1.15, 0.385, 1.15), (0.26, -1.145, 0.375, 0.95), (0.37, -1.12, 0.36, 0.75)], 0.043)
        _fangs(p, -1.165, 0.305, 0.34, 9, -1, 0.09)
    with b.bone("Jaw", "Head", (0, -0.85, 0.24)) as p:
        flow(p, MOUTH, ((0, -0.86, 0.225), (0, -1.0, 0.17), (0, -1.15, 0.13)), ((0.1, 0.035), (0.38, 0.03), (0.32, 0.012)), n=10, steps=1)
        _fangs(p, -1.145, 0.13, 0.28, 8, 1, 0.085)
    limbs = [_limb(b, f"F_{side}", s, "Body", (0.26, -0.3, 0.44), (0.7, -0.02, 0.8), (0.72, -0.6, 0.13), hide, joint, 1.15) for side, s in SIDES]
    limbs += [_limb(b, f"H_{side}", s, "Haunch", (0.2, 0.55, 0.39), (0.58, 0.95, 0.72), (0.62, 0.55, 0.12), hide, joint) for side, s in SIDES]
    for side, s in SIDES:
        _tail(b, f"Tail_{side}", "Haunch", ((s * 0.05, 0.8, 0.33), (s * 0.2, 1.2, 0.31), (s * 0.34, 1.45, 0.26), (s * 0.52, 1.64, 0.2)), 0.09, hide)
    legs = _legs(limbs, (0.0, 0.5, 0.5, 0.0))
    return b, _clips(legs, ("Tail_L", "Tail_R"), [("Jaw", (0.8, 0), 1)], ("Haunch",), (0.64, 0.26, 0.62, 0.04, 0.035, 5.0, 3.0, 6.0),
                     (0.82, 0.4, 0.36, -0.13, 0.085, 3.0, 7.0, 14.0), (0.0, 0.1, 0.46, 0.56), run_flare=(15.0, 0.0))


def _long_neck(b, hide, ridge, belly):
    """The second crawler's ringed neck in two bones and its head under a broad shield."""
    with b.bone("Neck", "Body", (0, -0.42, 0.34)) as p:
        for k in range(2):
            _trunk(p, [(-0.45 - 0.17 * k, 0.35 + 0.07 * k, 0.09, 0.08), (-0.55 - 0.17 * k, 0.385 + 0.07 * k, 0.155, 0.13), (-0.65 - 0.17 * k, 0.42 + 0.07 * k, 0.09, 0.08)], hide, ridge, belly, n=8)
    with b.bone("Neck2", "Neck", (0, -0.79, 0.49)) as p:
        for k in range(2):
            _trunk(p, [(-0.77 - 0.16 * k, 0.49 - 0.02 * k, 0.09, 0.08), (-0.86 - 0.16 * k, 0.49 - 0.02 * k, 0.145, 0.12), (-0.96 - 0.16 * k, 0.47 - 0.02 * k, 0.08, 0.075)], hide, ridge, belly, n=8)
    with b.bone("Head", "Neck2", (0, -1.08, 0.47)) as p:
        # the shield: a broad crescent plate, scalloped at the back, the face under its front edge
        skin(p, [((0, y, z), (0, -1, 0.25), rx, rz) for y, z, rx, rz in ((-0.98, 0.66, 0.34, 0.035), (-1.1, 0.64, 0.66, 0.07), (-1.28, 0.55, 0.58, 0.1), (-1.44, 0.46, 0.3, 0.075), (-1.5, 0.43, 0.08, 0.04))],
             lambda i, j, d: ridge if d.z > 0.75 or abs(d.x) > 0.93 else hide, n=14)
        for s in (-1, 1):
            for x, y, length in ((0.18, -1.0, 0.22), (0.37, -1.07, 0.3), (0.52, -1.14, 0.3)):
                spike(p, TOOTH, (s * x, y, 0.66), (s * x * 1.2, y + length, 0.7), 0.045, n=5)
        flow(p, hide, ((0, -1.02, 0.47), (0, -1.14, 0.46), (0, -1.26, 0.43)), (0.085, 0.095, 0.1), n=8, steps=1)
        ball(p, hide, (0, -1.28, 0.42), 0.17, n=10, rings=5, squash=0.85)
        _red_eyes(p, [(0.1, -1.475, 0.47, 1.0), (0.26, -1.45, 0.49, 0.8)], 0.055)
        ball(p, MOUTH, (0, -1.41, 0.34), 0.1, n=10, rings=5, squash=0.7)


def _side_jaws(b, hide):
    """Two jaws closing from the sides: [(bone, turn axis, side)] for the clips."""
    jaws = []
    for side, s in SIDES:
        root = (s * 0.11, -1.36, 0.34)
        with b.bone(f"Jaw_{side}", "Head", root) as p:
            flow(p, hide, (root, (s * 0.24, -1.52, 0.27), (s * 0.15, -1.65, 0.22), (s * 0.015, -1.66, 0.22)), (0.065, 0.055, 0.035, 0.005), n=6, steps=2)
            for x, y, z in ((0.215, -1.53, 0.262), (0.13, -1.645, 0.228)):
                spike(p, TOOTH, (s * x, y, z), (s * (x - 0.1), y - 0.01, z), 0.022)
        jaws.append((f"Jaw_{side}", (0, 1.0), s))
    return jaws


def crawler_2():
    """The long adult: a broad head shield, a long ringed neck, a low body on many short legs."""
    b = Body("GA_Crawler_02", "Body", (0, 0.35, 0.34))
    hide, joint, ridge, belly = "dead_wood", "dark_brown", "fabric_brown", "wood_grey"
    rows = []
    for k, y in enumerate((-0.35, -0.02, 0.31, 0.64, 0.97, 1.3)):
        w = (0.3, 0.34, 0.33, 0.3, 0.26, 0.2)[k]
        rows += [(y - 0.13, 0.32, w * 0.62, 0.11), (y + 0.05, 0.36, w, 0.17)]
    rows.append((1.55, 0.3, 0.08, 0.07))
    spines = [(-0.3, 0.5), (0.03, 0.51), (0.36, 0.51), (0.69, 0.5), (1.02, 0.49), (1.35, 0.47)]
    _trunk(b.p, rows[:6], hide, ridge, belly)
    _spines(b.p, spines[:2], 0.11)
    for name, parent, part, ridges in (("Mid", "Body", rows[5:10], spines[2:4]), ("Rear", "Mid", rows[9:], spines[4:])):
        y, z, w, _ = part[0]
        with b.bone(name, parent, (0, y, z)) as p:
            ball(p, hide, (0, y, z), min(w * 0.75, 0.14), n=7, rings=4)
            _trunk(p, part, hide, ridge, belly)
            _spines(p, ridges, 0.11)
    _long_neck(b, hide, ridge, belly)
    jaws = _side_jaws(b, hide)
    limbs = []
    offsets = []
    for k, y in enumerate((-0.28, 0.18, 0.66, 1.16)):
        for side, s in SIDES:
            limbs.append(_limb(b, f"{k + 1}_{side}", s, ("Body", "Body", "Mid", "Rear")[k], (0.17 if k == 3 else 0.24, y, 0.34), (0.52, y + 0.1, 0.5), (0.58, y - 0.04, 0.09), hide, joint, 0.76, fingers=3))
            offsets.append((k * 0.12 + (0.0 if s > 0 else 0.5)) % 1.0)
    _tail(b, "Tail", "Rear", ((0, 1.5, 0.3), (0, 1.85, 0.22), (0, 2.05, 0.24), (0, 2.2, 0.36)), 0.1, hide)
    legs = _legs(limbs, offsets)
    run_order = [(k * 0.1 + (0.0 if s > 0 else 0.5)) % 1.0 for k in range(4) for _, s in SIDES]
    return b, _clips(legs, ("Tail",), jaws, ("Mid", "Rear"), (0.36, 0.24, 0.64, 0.01, 0.028, 6.0, 1.5, 4.0),
                     (0.52, 0.26, 0.4, -0.06, 0.07, 9.0, 3.0, 13.0), run_order, breathe=0.01,
                     run_flare=(15.0, 21.0), walk_flare=(0.0, 15.0))


def crawler_3():
    """The dragger: two huge arms haul a heavy front and a tapering body; no hind legs."""
    b = Body("GA_Crawler_03", "Body", (0, 0.2, 0.3))
    hide, joint, ridge, belly = "fur_grey", "grey_suit", "metal_dark", "office_grey"
    _trunk(b.p, [(-0.5, 0.44, 0.2, 0.16), (-0.2, 0.54, 0.44, 0.28), (0.22, 0.33, 0.28, 0.19)], hide, ridge, belly)
    _spines(b.p, [(-0.38, 0.72), (-0.16, 0.79), (0.08, 0.6)], 0.2)
    with b.bone("Haunch", "Body", (0, 0.22, 0.33)) as p:
        ball(p, hide, (0, 0.22, 0.33), 0.18, n=8, rings=4)
        _trunk(p, [(0.22, 0.33, 0.28, 0.19), (0.62, 0.2, 0.19, 0.14), (0.95, 0.19, 0.12, 0.1)], hide, ridge, belly)
        _spines(p, [(0.34, 0.4), (0.6, 0.3)], 0.2)
        for side, s in SIDES:
            for y, out in ((0.45, 0.5), (0.8, 0.4)):
                flow(p, hide, ((s * 0.1, y, 0.15), (s * out * 0.7, y + 0.13, 0.11), (s * out, y + 0.27, 0.05)), (0.07, 0.045, 0.006), n=6, steps=1)
    with b.bone("Neck", "Body", (0, -0.44, 0.44)) as p:
        flow(p, hide, ((0, -0.42, 0.45), (0, -0.58, 0.42), (0, -0.68, 0.42)), (0.19, 0.17, 0.18), n=10, steps=1)
    with b.bone("Head", "Neck", (0, -0.62, 0.42)) as p:
        skin(p, [((0, y, z), (0, -1, 0), rx, rz) for y, z, rx, rz in ((-0.55, 0.43, 0.16, 0.14), (-0.7, 0.45, 0.33, 0.23), (-0.86, 0.45, 0.31, 0.22), (-0.95, 0.44, 0.19, 0.16))],
             lambda i, j, d: ridge if d.z > 0.9 else hide, n=14)
        ball(p, MOUTH, (0, -0.95, 0.38), 0.15, n=12, rings=6, squash=1.05, deep=0.35)
        _fangs(p, -1.0, 0.525, 0.11, 5, -1, 0.09)
        _red_eyes(p, [(0.17, -0.93, 0.6, 1.0), (0.29, -0.87, 0.53, 0.75)], 0.055)
    with b.bone("Jaw", "Head", (0, -0.82, 0.28)) as p:
        flow(p, hide, ((0, -0.8, 0.27), (0, -0.93, 0.22), (0, -1.02, 0.22)), ((0.14, 0.05), (0.16, 0.045), (0.09, 0.02)), n=10, steps=1)
        _fangs(p, -1.0, 0.24, 0.11, 5, 1, 0.085)
    limbs = [_limb(b, f"F_{side}", s, "Body", (0.34, -0.22, 0.58), (0.94, 0.14, 0.98), (0.92, -0.7, 0.19), hide, joint, 1.6) for side, s in SIDES]
    _tail(b, "Tail", "Haunch", ((0, 0.92, 0.19), (0, 1.25, 0.15), (0, 1.45, 0.14), (0, 1.72, 0.14)), 0.11, hide)
    legs = _legs(limbs, (0.0, 0.5))
    return b, _clips(legs, ("Tail",), [("Jaw", (0.8, 0), 1)], ("Haunch",), (0.7, 0.3, 0.6, -0.03, 0.035, 4.0, -3.0, 1.0),
                     (1.0, 0.42, 0.55, -0.06, 0.05, 2.0, -8.0, 2.0), (0.0, 0.45))


MODELS = {"crawler_1": crawler_1, "crawler_2": crawler_2, "crawler_3": crawler_3}
