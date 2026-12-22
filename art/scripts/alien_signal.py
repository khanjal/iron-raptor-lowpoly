"""Signal Intelligence: no flesh, a hovering pattern of rings, plates and antennae round one eye of light.

Each moving ring keeps to its own shell round the eye (their radii never overlap), so they pass without touching."""

from math import cos, radians, sin

from mathutils import Euler, Vector

from alien_rig import Body, wave
from alien_shapes import ball, eye, path, slab, spike, torus

FRAME, DARK, LIGHT, PUPIL = "metal_galv", "metal_dark", "glow_amber", "black"


def _eye(body, z, r):
    """The eye in its dark housing: the housing is the main bone, the lit ball turns in it (Iris)."""
    p = body.p
    ball(p, DARK, (0, r * 0.45, z), r * 1.28, n=10, rings=6, deep=0.75)
    torus(p, FRAME, (0, -r * 0.55, z), r * 1.04, r * 0.17, rot=(90, 0, 0), n=18, m=6)
    for k in range(6):
        a = radians(60 * k)
        ball(p, FRAME, (cos(a) * r * 1.24, r * 0.1, z + sin(a) * r * 1.24), r * 0.13, n=6, rings=3)
    with body.bone("Iris", body.main, (0, 0, z)):
        eye(body.p, (0, -r * 0.45, z), r * 0.93, ball_colour=LIGHT, patch=PUPIL, size=0.87, n=16, rings=12, deep=0.75)


def _plate(p, a, reach, z, w, h, colour, y=0.05):
    """A diamond plate pointing out from the eye, with a raised spine of light."""
    ux, uz = cos(a), sin(a)

    def at(out, across, dy):
        return (ux * out - uz * across, y + dy, z + uz * out + ux * across)

    pts = [at(reach + h, 0, 0.03), at(reach, w, 0), at(reach - h * 0.6, 0, -0.02), at(reach, -w, 0)]
    slab(p, colour, pts, (0, 0.035, 0))
    path(p, DARK, (at(reach - h * 0.45, 0, -0.02), at(reach, 0, -0.012), at(reach + h * 0.6, 0, 0.005)), (0.012, 0.018, 0.006), n=5)
    ball(p, LIGHT, at(reach, 0, -0.03), w * 0.2, n=6, rings=3)


# ----------------------------------------------------------------------------------------------------------------------
# Clips
# ----------------------------------------------------------------------------------------------------------------------

def _mover(rings, blades, lean, bob, times, sway, spread):
    def move(pose, t):
        pose.shift("Core", (0, 0, bob * wave(t, times)))
        pose.turn("Core", x=lean + 1.5 * wave(t, 1, 0.3), y=3.0 * wave(t, 1))
        pose.turn("Iris", z=18.0 * wave(t, 1, 0.1) + 6.0 * wave(t, 3), x=7.0 * wave(t, 2, 0.2))
        for k, (name, rock, flat, rise) in enumerate(rings):
            if flat:                                                    # a level ring spins and ripples up and down
                pose.turn(name, z=(360.0 if k % 2 else -360.0) * t)
                pose.shift(name, (0, 0, rise * wave(t, times, k / len(rings))))
            else:                                                       # a tilted ring swings round the upright axis
                pose.turn(name, z=rock * wave(t, times, 0.25 * k))
        for i, name in enumerate(blades):
            pose.turn(name, y=spread * wave(t, times, i / len(blades)) + sway * wave(t, 1))
    return move


def _clips(rings, blades, spread=4.0):
    return [("Idle", _mover(rings, blades, 0.0, 0.035, 1, 3.0, spread), 96),
            ("Hover", _mover(rings, blades, 9.0, 0.05, 2, 5.0, spread * 1.4), 64),
            ("Dash", _mover(rings, blades, 24.0, 0.025, 3, 7.0, spread * 1.8), 36)]


# ----------------------------------------------------------------------------------------------------------------------
# The three
# ----------------------------------------------------------------------------------------------------------------------

def signal_1():
    """The array: two tilted rings, a long mast below with its bars, four plates on a cross, two antennae."""
    b = Body("GA_SignalIntelligence_01", "Core", (0, 0, 1.55))
    z = 1.55
    _eye(b, z, 0.17)
    rings = []
    for name, r, thick, rot, rock in (("Ring1", 0.43, 0.028, (48, 16, 0), 24.0), ("Ring2", 0.6, 0.022, (52, -24, 0), -20.0)):
        with b.bone(name, "Core", (0, 0, z)) as p:
            torus(p, DARK if name == "Ring1" else FRAME, (0, 0, z), r, thick, rot=rot, n=28, m=6)
            for k in range(4):
                a = radians(90 * k + 35)
                m = Euler([radians(v) for v in rot], "XYZ").to_matrix()
                q = m @ Vector((cos(a) * r, sin(a) * r, 0))
                ball(p, LIGHT if name == "Ring1" else DARK, (q.x, q.y, z + q.z), thick * 1.8, n=8, rings=4)
        rings.append((name, rock, False, 0.0))
    blades = []
    for i in range(4):
        a = radians(45 + 90 * i)
        blades.append(f"Plate{i + 1}")
        with b.bone(blades[-1], "Core", (0, 0, z)) as p:
            _plate(p, a, 0.88, z, 0.12, 0.2, FRAME)
    path(b.p, DARK, ((0, 0.07, z - 0.17), (0, 0.07, 0.52)), (0.034, 0.012), n=6)
    for k, half in enumerate((0.2, 0.14, 0.09)):
        path(b.p, FRAME, ((-half, 0.07, 0.78 - k * 0.12), (half, 0.07, 0.78 - k * 0.12)), (0.012, 0.012), n=5)
        for s in (-1, 1):
            ball(b.p, DARK, (s * half, 0.07, 0.78 - k * 0.12), 0.022, n=6, rings=3)
    for s in (-1, 1):
        path(b.p, DARK, ((s * 0.05, 0.06, z + 0.18), (s * 0.13, 0.06, z + 0.92)), (0.022, 0.008), n=5)
        ball(b.p, LIGHT, (s * 0.13, 0.06, z + 0.92), 0.032, n=8, rings=4)
    return b, _clips(rings, blades, 3.0)


def signal_2():
    """The fan: seven long blades spread over the eye like a dish, two trailing leads."""
    b = Body("GA_SignalIntelligence_02", "Core", (0, 0, 1.35))
    z = 1.35
    _eye(b, z, 0.19)
    torus(b.p, DARK, (0, 0.1, z), 0.34, 0.026, rot=(90, 0, 0), n=28, m=6)
    for k in range(4):
        a = radians(45 + 90 * k)
        path(b.p, DARK, ((cos(a) * 0.18, 0.1, z + sin(a) * 0.18), (cos(a) * 0.34, 0.1, z + sin(a) * 0.34)), (0.018, 0.018), n=5)
    blades = []
    for i in range(7):
        a = radians(i * 36 - 18)
        blades.append(f"Blade{i + 1}")
        with b.bone(blades[-1], "Core", (0, 0, z)) as p:
            long = i % 2
            _plate(p, a, 0.68, z, 0.1, 0.36 if long else 0.25, FRAME if long else DARK, y=0.08)
            path(p, DARK, ((cos(a) * 0.34, 0.1, z + sin(a) * 0.34), (cos(a) * 0.6, 0.09, z + sin(a) * 0.6)), (0.017, 0.013), n=5)
    for s in (-1, 1):
        side = "L" if s > 0 else "R"
        with b.bone(f"Lead_{side}", "Core", (s * 0.1, 0.12, z - 0.2)) as p:
            path(p, DARK, ((s * 0.1, 0.12, z - 0.2), (s * 0.29, 0.14, z - 0.55), (s * 0.22, 0.2, z - 0.95)), (0.026, 0.018, 0.006), n=6)
            ball(p, LIGHT, (s * 0.22, 0.2, z - 0.95), 0.03, n=8, rings=4)
    move = _clips([], blades, 4.0)

    def leads(inner):
        def run(pose, t):
            inner(pose, t)
            for side, s in (("L", 1), ("R", -1)):
                pose.turn(f"Lead_{side}", x=12.0 * wave(t, 2, 0.1 * s) + 8.0, y=s * 6.0 * wave(t))
        return run
    return b, [(n, leads(f), k) for n, f, k in move]


def signal_3():
    """The stack: level rings one over another round the eye, long whiskers to the sides."""
    b = Body("GA_SignalIntelligence_03", "Core", (0, 0, 1.45))
    z = 1.45
    _eye(b, z, 0.16)
    rings = []
    for i, (dz, r) in enumerate(((0.76, 0.14), (0.52, 0.3), (0.28, 0.44), (-0.28, 0.44), (-0.52, 0.29), (-0.76, 0.13))):
        name = f"Ring{i + 1}"
        with b.bone(name, "Core", (0, 0, z + dz)) as p:
            colour = FRAME if abs(dz) > 0.3 else DARK
            torus(p, colour, (0, 0, z + dz), r, 0.032, n=20, m=4)
            for k in range(3):
                a = radians(120 * k + 20 * i)
                path(p, DARK, ((0, 0, z + dz), (cos(a) * r, sin(a) * r, z + dz)), (0.011, 0.011), n=4)
                ball(p, LIGHT, (cos(a) * r, sin(a) * r, z + dz), 0.035, n=5, rings=2)
        rings.append((name, 0.0, True, 0.035))
    path(b.p, DARK, ((0, 0, z + 0.18), (0, 0, z + 0.98)), (0.022, 0.01), n=6)
    path(b.p, DARK, ((0, 0, z - 0.16), (0, 0, z - 0.95)), (0.022, 0.008), n=6)
    ball(b.p, LIGHT, (0, 0, z + 0.98), 0.035, n=8, rings=4)
    whiskers = []
    for s in (-1, 1):
        side = "L" if s > 0 else "R"
        whiskers.append(f"Whisker_{side}")
        with b.bone(whiskers[-1], "Core", (s * 0.17, 0.05, z)) as p:
            for dz, reach, lift in ((0.05, 0.98, 0.1), (-0.07, 0.78, -0.12)):
                path(p, DARK, ((s * 0.16, 0.05, z + dz), (s * reach, 0.07, z + dz + lift)), (0.022, 0.004), n=5)
                ball(p, FRAME, (s * reach * 0.62, 0.062, z + dz + lift * 0.55), 0.025, n=5, rings=2)
    return b, _clips(rings, whiskers, 2.5)


MODELS = {"signal_1": signal_1, "signal_2": signal_2, "signal_3": signal_3}
