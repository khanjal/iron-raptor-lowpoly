"""Energy Being: a floating figure of light round a bright core, one twisting tail for legs, shards in orbit, two dark slanted eyes."""

from math import cos, radians, sin

from mathutils import Vector

from alien_rig import SIDES, Body, hovering, wave
from alien_shapes import ball, flow, lens, shard, stack, strand, torus

GLOW, CORE, VEIL, TRAIL, EYES = "glow_cyan", "glow_white", "clear_cyan", "clear_white", "black"


def _eyes(p, centre, r, long=0.42, short=0.2):
    for s in (-1, 1):
        lens(p, EYES, centre, r, (s * 0.4, -0.9, 0.06), long, short, tilt=s * 28)


def _head(body, parent, centre, r):
    with body.bone("Head", parent, (0, 0, centre[2] - r)) as p:
        ball(p, GLOW, centre, r, n=12, rings=7, squash=1.08)
        _eyes(p, centre, r)


def _tongue(body, name, parent, points, fat):
    """One tongue of light: it swells off the root and draws to a point, glowing below, see-through and then pale above."""
    with body.bone(name, parent, points[0]) as p:
        strand(p, (GLOW, VEIL, TRAIL), points, (fat * 0.75, fat, fat * 0.55, 0.004), n=7, steps=3)


def _tail(body, parent, top, low, fat, sway):
    """The twisting tail: three bones, its light thinning and paling downwards, each running on a little into the one below."""
    h = top - low
    a, b, c, d = (Vector((0, 0, top)), Vector((sway, 0.03, top - h * 0.34)), Vector((-sway * 0.8, 0.11, top - h * 0.66)), Vector((sway * 0.2, 0.3, low)))
    with body.bone("Tail1", parent, a) as p:
        strand(p, (GLOW,), (a, a.lerp(b, 0.5) + Vector((sway * 0.25, 0, 0)), b), (fat, fat * 0.82, fat * 0.6), n=9, steps=3)
    with body.bone("Tail2", "Tail1", b) as p:
        strand(p, (VEIL,), (b, b.lerp(c, 0.5), c), (fat * 0.63, fat * 0.5, fat * 0.36), n=9, steps=3)
    with body.bone("Tail3", "Tail2", c) as p:
        strand(p, (TRAIL,), (c, c.lerp(d, 0.5) + Vector((-sway * 0.3, 0, -h * 0.02)), d), (fat * 0.37, fat * 0.2, 0.004), n=7, steps=3)


def _arm(body, s, parent, points, fat):
    side = "L" if s > 0 else "R"
    pts = [Vector((s * x, y, z)) for x, y, z in points]
    with body.bone(f"Arm_{side}", parent, pts[0]) as p:
        strand(p, (GLOW,), pts[:3], (fat * 0.85, fat, fat * 0.72), n=8, steps=3)
    with body.bone(f"Fore_{side}", f"Arm_{side}", pts[2]) as p:
        strand(p, (VEIL, VEIL, TRAIL), pts[2:], (fat * 0.75, fat * 0.66, fat * 0.4, 0.004), n=8, steps=3)


def _core(body, centre, r, high, rings=(1.2, 1.35)):
    """The bright heart: a cut crystal of white light with two bands turning round it."""
    with body.bone("Heart", body.main, centre) as p:
        shard(p, CORE, centre, high * 2, r * 2, thick=r * 1.7)
        ball(p, CORE, centre, r * 0.72, n=10, rings=6)
        torus(p, GLOW, centre, r * rings[0], 0.012, rot=(22, 12, 0), n=20, m=5)
        torus(p, GLOW, centre, r * rings[1], 0.009, rot=(-30, 18, 0), n=20, m=5)


def _shards(body, places):
    """places: (x, y, z, length) of each shard; returns how many."""
    for i, (x, y, z, length) in enumerate(places):
        with body.bone(f"Shard{i + 1}", body.main, (x, y, z)) as p:
            shard(p, GLOW, (x, y, z), length, length * 0.44, rot=(8, 14 - 28 * (i % 2), i * 57))
            shard(p, CORE, (x, y, z), length * 0.45, length * 0.14, rot=(8, 14 - 28 * (i % 2), i * 57), thick=length * 0.2)
    return len(places)


def _ring(count, rx, ry, z, lift, length, start=20.0):
    return [(cos(radians(start + i * 360 / count)) * rx, sin(radians(start + i * 360 / count)) * ry,
             z + lift * sin(radians(start + i * 360 / count) * 1.0 + 0.6), length * (1.0 if i % 2 else 0.72)) for i in range(count)]


# ----------------------------------------------------------------------------------------------------------------------
# Clips
# ----------------------------------------------------------------------------------------------------------------------

def _orbit(pose, t, shards, turns=1):
    """Every shard goes round the core's upright axis (an ellipse stays an ellipse: x and y are squeezed back)."""
    lean = pose.rot(pose.main)
    for i in range(shards):
        name = f"Shard{i + 1}"
        rest = pose.bones[name][1]
        rx, ry = pose.orbit
        a = 2 * 3.141592653589793 * turns * t
        u, v = rest.x / rx, rest.y / ry
        new = Vector(((u * cos(a) - v * sin(a)) * rx, (u * sin(a) + v * cos(a)) * ry, rest.z + 0.05 * wave(t, 2, i / shards)))
        pose.shift(name, lean @ (new - rest))
        pose.turn(name, z=360.0 * turns * t)


def _flames(pose, t, names, sweep, flick, times):
    for i, name in enumerate(names):
        pose.turn(name, x=sweep + flick * wave(t, times, i * 0.37), y=flick * 0.7 * wave(t, times + 1, i * 0.21))


def _mover(shards, orbit, flames, lean, arms_back, tail_back, bob, times, flick, turns=1):
    def move(pose, t):
        pose.main, pose.orbit = "Core", orbit
        pose.shift("Core", (0, 0, bob * wave(t, times)))
        pose.turn("Core", x=lean + 2.0 * wave(t, 1, 0.2), z=3.0 * wave(t, 1))
        pose.turn("Head", x=-lean * 0.6 + 3.0 * wave(t, times, 0.3), z=6.0 * wave(t, 1, 0.1))
        if "Heart" in pose.bones:
            pose.turn("Heart", z=360.0 * t)
        for i, name in enumerate(("Tail1", "Tail2", "Tail3")):
            pose.turn(name, x=tail_back + (5.0 + i * 4.0) * wave(t, times, 0.12 * i + 0.1), y=(6.0 + i * 5.0) * wave(t, times, 0.18 * i))
        for side, s in SIDES:
            other = 0.5 if times > 1 else 0.15
            lag = 0.0 if s > 0 else other
            pose.turn(f"Arm_{side}", x=arms_back + 7.0 * wave(t, times, lag), y=-s * 7.0 * wave(t, times, lag + 0.2))
            pose.turn(f"Fore_{side}", x=arms_back * 0.4 + 9.0 * wave(t, times, lag + 0.3), y=-s * 8.0 * wave(t, times, lag + 0.45))
        _flames(pose, t, flames, lean * 0.4, flick, times + 1)
        _orbit(pose, t, shards, turns)
    return move


def _clips(shards, orbit, flames):
    return hovering((_mover(shards, orbit, flames, 0.0, 0.0, 0.0, 0.05, 1, 7.0), 96),
                    (_mover(shards, orbit, flames, 12.0, 14.0, 12.0, 0.07, 2, 10.0), 64),
                    (_mover(shards, orbit, flames, 38.0, 32.0, 24.0, 0.03, 3, 13.0), 40))


# ----------------------------------------------------------------------------------------------------------------------
# The three
# ----------------------------------------------------------------------------------------------------------------------

def _torso(body, rows, n=12):
    """The see-through body round the core: rows of (z, half width, half depth)."""
    stack(body.p, VEIL, [(z, 0, 0, rx, ry) for z, rx, ry in rows], n=n)


def energy_1():
    b = Body("GA_EnergyBeing_01", "Core", (0, 0, 1.24))
    _torso(b, [(0.9, 0.07, 0.06), (0.98, 0.15, 0.13), (1.1, 0.25, 0.21), (1.26, 0.3, 0.24), (1.42, 0.34, 0.23), (1.53, 0.24, 0.17), (1.6, 0.09, 0.08)])
    _core(b, (0, 0, 1.25), 0.17, 0.3)
    flow(b.p, GLOW, ((0, 0, 1.52), (0, 0, 1.68)), (0.07, 0.055), n=8)
    _head(b, "Core", (0, -0.02, 1.78), 0.17)
    flames = []
    for i, (pts, fat) in enumerate((
            (((0.0, 0.02, 1.88), (0.025, 0.05, 2.06), (-0.035, 0.11, 2.22), (0.02, 0.2, 2.42)), 0.115),
            (((0.09, 0.0, 1.87), (0.17, 0.02, 1.98), (0.18, 0.06, 2.1), (0.25, 0.12, 2.24)), 0.07),
            (((-0.09, 0.01, 1.86), (-0.18, 0.04, 1.94), (-0.21, 0.08, 2.03), (-0.29, 0.15, 2.11)), 0.062),
            (((0.02, 0.1, 1.82), (-0.02, 0.21, 1.9), (0.03, 0.31, 1.95), (-0.01, 0.44, 2.05)), 0.072),
            (((-0.05, -0.03, 1.91), (-0.09, -0.03, 2.01), (-0.08, -0.01, 2.08), (-0.11, 0.02, 2.17)), 0.045))):
        flames.append(f"Flame{i + 1}")
        _tongue(b, flames[-1], "Head", pts, fat)
    for s in (-1, 1):
        _arm(b, s, "Core", ((0.22, 0, 1.46), (0.46, 0, 1.54), (0.64, -0.03, 1.38), (0.7, -0.08, 1.14), (0.57, -0.13, 0.93), (0.63, -0.16, 0.76)), 0.09)
    _tail(b, "Core", 0.98, 0.18, 0.13, 0.09)
    n = _shards(b, _ring(6, 1.02, 0.8, 1.35, 0.28, 0.34))
    return b, _clips(n, (1.02, 0.8), flames)


def energy_2():
    """The elder: a tall forked crown of flame, long reaching arms, a trailing train, three great shards."""
    b = Body("GA_EnergyBeing_02", "Core", (0, 0, 1.35))
    _torso(b, [(0.9, 0.06, 0.05), (1.04, 0.12, 0.11), (1.3, 0.21, 0.18), (1.55, 0.27, 0.19), (1.7, 0.31, 0.18), (1.8, 0.2, 0.13), (1.86, 0.08, 0.07)])
    _core(b, (0, -0.01, 1.38), 0.13, 0.36, rings=(0.95, 1.05))
    flow(b.p, GLOW, ((0, 0, 1.78), (0, 0, 1.92)), (0.065, 0.05), n=8)
    _head(b, "Core", (0, -0.02, 2.03), 0.16)
    flames = []
    for s in (-1, 1):
        side = "L" if s > 0 else "R"
        flames += [f"Horn_{side}", f"Wisp_{side}", f"Train_{side}"]
        _tongue(b, f"Horn_{side}", "Head", [(s * x, y, z) for x, y, z in ((0.08, 0.02, 2.14), (0.3, 0.05, 2.28), (0.45, 0.08, 2.5), (0.34, 0.1, 2.78))], 0.085)
        _tongue(b, f"Wisp_{side}", "Head", [(s * x, y, z) for x, y, z in ((0.04, 0.08, 2.15), (0.12, 0.17, 2.3), (0.07, 0.24, 2.42), (0.14, 0.34, 2.55))], 0.06)
        with b.bone(f"Train_{side}", "Core", (s * 0.15, 0.14, 1.62)) as p:
            flow(p, VEIL, ((s * 0.15, 0.14, 1.62), (s * 0.38, 0.24, 1.08), (s * 0.34, 0.34, 0.66)), (0.09, 0.075, 0.045), n=8, steps=4)
            flow(p, TRAIL, ((s * 0.34, 0.34, 0.66), (s * 0.52, 0.45, 0.28)), (0.048, 0.004), n=7)
        _arm(b, s, "Core", ((0.2, 0, 1.68), (0.52, 0.02, 1.88), (0.84, 0.02, 1.97), (1.05, 0.0, 1.86), (1.12, -0.02, 1.64), (1.3, -0.04, 1.54)), 0.085)
    _tail(b, "Core", 1.02, 0.17, 0.11, 0.06)
    n = _shards(b, [(-1.3, 0.28, 1.02, 0.66), (1.35, 0.22, 1.1, 0.66), (0.0, 0.96, 2.45, 0.6)])
    return b, _clips(n, (1.4, 1.08), flames)


def energy_3():
    """The young one: a drop of light that is nearly all face and core, a curl on top, many motes."""
    b = Body("GA_EnergyBeing_03", "Core", (0, 0, 1.0))
    _torso(b, [(0.68, 0.12, 0.12), (0.76, 0.24, 0.23), (0.88, 0.33, 0.31), (1.02, 0.36, 0.34), (1.18, 0.33, 0.31), (1.32, 0.25, 0.24), (1.43, 0.15, 0.14), (1.5, 0.08, 0.08)], n=14)
    _core(b, (0, 0.13, 0.88), 0.11, 0.17, rings=(0.9, 0.96))
    _head(b, "Core", (0, -0.14, 1.12), 0.22)
    flames = ["Flame1", "Flame2", "Flame3"]
    _tongue(b, "Flame1", "Core", ((0, 0.02, 1.46), (0.02, 0.06, 1.66), (0.15, 0.1, 1.77), (0.29, 0.1, 1.7)), 0.11)
    _tongue(b, "Flame2", "Core", ((-0.14, 0.02, 1.4), (-0.27, 0.05, 1.5), (-0.33, 0.08, 1.63), (-0.3, 0.12, 1.75)), 0.065)
    _tongue(b, "Flame3", "Core", ((0.06, 0.16, 1.36), (0.02, 0.34, 1.42), (0.1, 0.42, 1.55), (0.06, 0.54, 1.6)), 0.075)
    for s in (-1, 1):
        _arm(b, s, "Core", ((0.3, -0.04, 0.98), (0.4, -0.06, 0.96), (0.47, -0.1, 0.9), (0.5, -0.14, 0.84), (0.5, -0.17, 0.77), (0.54, -0.19, 0.7)), 0.06)
    _tail(b, "Core", 0.73, 0.2, 0.11, 0.07)
    n = _shards(b, _ring(10, 0.66, 0.54, 1.08, 0.34, 0.18, start=0.0))
    return b, _clips(n, (0.66, 0.54), flames)


MODELS = {"energy_1": energy_1, "energy_2": energy_2, "energy_3": energy_3}
