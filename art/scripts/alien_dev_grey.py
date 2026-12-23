"""Grey devices (AD_Grey*): smooth many-sided eggs and lenses on thin stems and three thin legs, dark seams, black almond screens and
green light. They stand low: a Grey is 1.2 m.

Run:  blender --python art/scripts/alien_dev_grey.py
Sizes and parts are in docs/assets/briefs/alien-devices.md. Front is -Y, floor pieces stand on z = 0.
"""

import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grey_slate
import scifi_kit as kit
from mathutils import Vector

SHELL, SEAM, PAD, EYE, GLOW = "alien_grey", "office_dark", "siding_grey", "black", "glow_green"
SLEEPER, GLASS = "shadow", "clear_white"
LAMP_COLOUR = "green"          # as the light beside each lamp
X = Vector((1, 0, 0))

PIECES, piece = kit.lib.registry()


# ---- shapes the family shares ------------------------------------------------------------------------------------------------------

def egg(p, colour, centre, half_x, half_y, half_z, n=16):
    """A smooth egg, a little narrower above than below."""
    heights = (-1.0, -0.86, -0.5, 0.0, 0.5, 0.86, 1.0)
    profile = [(h * half_z, max(sqrt(1.0 - h * h) * (1.0 - 0.1 * h), 0.14) * half_x) for h in heights]
    kit.turned(p, profile, colour, origin=centre, n=n, squash=half_y / half_x)


def almond(p, colour, centre, u, v, length, width, high):
    """A raised almond lens on a surface: `centre` on it, `u` along the almond, u x v out of it. Its sides go `high` back into it."""
    u, v = Vector(u).normalized(), Vector(v).normalized()
    out = u.cross(v)
    half = [(x - length / 2, y) for x, y in kit.leaf_outline(length, width, steps=3)]
    steps = ((1.0, -2.5 * high), (1.0, 0.3 * high), (0.66, high))
    rings = [[Vector(centre) + u * (x * size) + v * (y * size) + out * lift for x, y in half] for size, lift in steps]
    kit.loft(p, rings, colour, caps=(colour, colour))


def toe(p, hub, foot, thick):
    """One thin leg bowing out from `hub` to a flat pad on the floor at `foot` (x, y)."""
    hub = Vector(hub)
    end = Vector((foot[0], foot[1], thick * 0.62))
    knee = hub.lerp(end, 0.45) + Vector((0.0, 0.0, hub.z * 0.16))
    ankle = hub.lerp(end, 0.85) + Vector((0.0, 0.0, hub.z * 0.05))
    kit.sweep(p, SEAM, [hub, knee, ankle, end], (thick, thick * 0.74, thick * 0.54, thick * 0.6), n=6)
    pad = thick * 1.5
    profile = [(0.0, pad), (pad * 0.3, pad * 0.92), (pad * 0.62, pad * 0.5)]
    kit.turned(p, profile, PAD, origin=(end.x, end.y, 0.0), n=10, caps=(SEAM, PAD))


def _toes(p, hub, reach, thick, angles, stretch=1.0):
    """Toes toward `angles` degrees from the upright axis through `hub`; `stretch` lengthens them along Y."""
    for angle in angles:
        a = radians(angle)
        toe(p, hub, (hub[0] + cos(a) * reach, hub[1] + sin(a) * reach * stretch), thick)


# ---- examination table -------------------------------------------------------------------------------------------------------------

BED_HALF = (0.34, 0.95)
ARM_PIVOT = Vector((0.385, 0.1, 0.66))


def _oval(z, share_x, share_y, n=24):
    """A ring of the bed's outline: a long oval with full shoulders."""
    def full(c):
        return (1.0 if c >= 0 else -1.0) * abs(c) ** 0.78

    turns = [2 * pi * k / n for k in range(n)]
    return [Vector((full(cos(a)) * BED_HALF[0] * share_x, full(sin(a)) * BED_HALF[1] * share_y, z)) for a in turns]


def _bed(p):
    """The bed: a seamless dish with a rounded belly, a dark seam below the rim and a sunk pad with a headrest."""
    shares = ((0.55, 0.3, 0.45), (0.585, 0.7, 0.78), (0.63, 0.94, 0.96), (0.665, 1.0, 1.0), (0.683, 1.0, 1.0), (0.715, 0.985, 0.992),
              (0.732, 0.93, 0.965), (0.728, 0.85, 0.93), (0.706, 0.8, 0.91))
    colours = [SHELL, SHELL, SHELL, SEAM, SHELL, SHELL, SHELL, SEAM]
    kit.loft(p, [_oval(*row) for row in shares], colours, caps=(SEAM, PAD))
    egg(p, SHELL, (0.0, 0.68, 0.715), 0.14, 0.1, 0.036)
    for side in (-1, 1):
        almond(p, EYE, (side * 0.075, -0.942, 0.674), (1, 0, side * 0.34), (-side * 0.34, 0, 1), 0.11, 0.046, 0.008)


def _table_stem(p):
    """One waisted stem on three toes, with a ring of light under the bed."""
    profile = [(0.1, 0.075), (0.16, 0.085), (0.26, 0.05), (0.44, 0.048), (0.53, 0.1), (0.575, 0.15)]
    kit.turned(p, profile, [SEAM, SHELL, SHELL, SHELL, SEAM], n=16, caps=(SEAM, SEAM))
    kit.torus(p, GLOW, (0.0, 0.0, 0.3), 0.052, 0.014, n=16, m=4)
    _toes(p, (0.0, 0.0, 0.15), 0.4, 0.036, (90, 210, 330), stretch=1.5)
    for y in (0.052, 0.148):
        kit.chip(p, SEAM, (0.3, y - 0.012, 0.63), (0.405, y + 0.012, 0.69), 0.01, plane="y")


def _lamp_head(p, at):
    """The lamp over the bed: a flat egg with a lit lens under it, two almond eyes in front and three slim tools hanging."""
    egg(p, SHELL, at, 0.17, 0.15, 0.068)
    kit.turned(p, [(-0.008, 0.166), (0.008, 0.166)], SEAM, origin=(at.x, at.y, at.z - 0.004), n=18, squash=0.88)
    kit.turned(p, [(-0.082, 0.05), (-0.068, 0.092), (-0.04, 0.1)], GLOW, origin=at, n=16, caps=(GLOW, SEAM))
    for side in (-1, 1):
        almond(p, EYE, at + Vector((side * 0.062, -0.143, 0.022)), (1, 0, side * 0.36), (-side * 0.36, -0.35, 1), 0.084, 0.036, 0.007)
    top = at.z - 0.04
    for dx, dy in ((-0.11, 0.0), (0.11, 0.0), (0.0, -0.1)):
        kit.sweep(p, SEAM, [(at.x + dx, at.y + dy, top), (at.x + dx, at.y + dy, at.z - 0.3)], 0.007, n=6)
    kit.turned(p, [(-0.4, 0.004), (-0.34, 0.012), (-0.295, 0.009)], PAD, origin=(at.x - 0.11, at.y, at.z), n=8)
    kit.torus(p, PAD, (at.x + 0.11, at.y, at.z - 0.326), 0.028, 0.006, axis=(0, 1, 0), n=10, m=4)
    for side in (-1, 1):
        tip = [(at.x, at.y - 0.1, at.z - 0.29), (at.x + side * 0.022, at.y - 0.1, at.z - 0.33), (at.x + side * 0.008, at.y - 0.1,
                                                                                                at.z - 0.385)]
        kit.sweep(p, PAD, tip, (0.007, 0.006, 0.0025), n=6)


def _table_arm(p):
    """The arched arm from the knuckle on the bed's side to the lamp over its middle."""
    kit.disc(p, PAD, ARM_PIVOT, 0.034, 0.07, axis=(0, 1, 0), n=12, bevel=0.006)
    path = [ARM_PIVOT, (0.45, 0.1, 0.84), (0.47, 0.1, 1.1), (0.43, 0.1, 1.36), (0.3, 0.1, 1.52), (0.12, 0.1, 1.55)]
    kit.sweep(p, SHELL, path, (0.03, 0.028, 0.025, 0.023, 0.022, 0.024), n=10)
    _lamp_head(p, Vector((0.0, 0.1, 1.52)))


@piece("Table01")
def table():
    """Examination table, 0.85 x 1.90 x 1.60. Seamless bed 0.68 x 1.9 at z 0.55-0.73 with a headrest; a stem and three toes; a knuckle
    on the side; arched arm over the bed with a lamp (z 1.52) and three slim tools down to z 1.12. The arm swings out."""
    p = kit.Prop("AD_GreyTable_01")
    _table_stem(p)
    _bed(p)
    kit.disc(p, PAD, ARM_PIVOT, 0.012, 0.132, axis=(0, 1, 0), n=10)
    for y in (0.038, 0.162):
        kit.disc(p, PAD, (ARM_PIVOT.x, y, ARM_PIVOT.z), 0.019, 0.01, axis=(0, 1, 0), n=10)
    with p.part("Arm", pivot=tuple(ARM_PIVOT), kind="hinge", axis="y", limit=50):
        _table_arm(p)
    kit.lamp(p, "Lamp", (0.0, 0.1, 1.425), LAMP_COLOUR)
    return p


# ---- palm console ------------------------------------------------------------------------------------------------------------------

LEAN = radians(27)
HEAD_AXIS = Vector((0.0, -sin(LEAN), cos(LEAN)))
HEAD_UP = Vector((0.0, cos(LEAN), sin(LEAN)))       # up the slanted face
HEAD_BASE = Vector((0.0, 0.055, 0.6))
HAND_SIZE = 0.93
HAND = [(-0.05, -0.125), (0.04, -0.125), (0.055, -0.09), (0.11, -0.035), (0.098, -0.017), (0.05, -0.05), (0.072, 0.045),
        (0.052, 0.052), (0.026, -0.033), (0.018, 0.07), (-0.004, 0.07), (-0.01, -0.035), (-0.048, 0.052), (-0.07, 0.045),
        (-0.044, -0.05), (-0.064, -0.085)]


def _console_head(p):
    """The egg head, cut slanted on top: a pad with a long-fingered hand in light and a black almond screen above it."""
    profile = [(0.0, 0.05), (0.02, 0.125), (0.07, 0.2), (0.14, 0.238), (0.215, 0.244), (0.232, 0.238), (0.29, 0.222), (0.325, 0.2)]
    colours = [SHELL, SHELL, SHELL, SHELL, SEAM, SHELL, SHELL]
    kit.turned(p, profile, colours, origin=HEAD_BASE, axis=HEAD_AXIS, n=20, squash=0.86, caps=(SEAM, SEAM))
    face = HEAD_BASE + HEAD_AXIS * 0.331
    kit.slab(p, PAD, face, X, HEAD_UP, kit.oval(20, 0.182, 0.154), [(GLOW, [(u * HAND_SIZE, v * HAND_SIZE) for u, v in HAND])], depth=0.012)
    almond(p, EYE, face + HEAD_UP * 0.1, X, HEAD_UP, 0.22, 0.07, 0.01)


@piece("Console01")
def console():
    """Palm console, 0.60 x 0.50 x 1.00. Three toes, a thin stem with a lit bead, an egg head (r 0.26) leaning toward the user with a
    slanted face: hand pad and almond screen. Two almond vents on its back."""
    p = kit.Prop("AD_GreyConsole_01")
    _toes(p, (0.0, 0.01, 0.17), 0.25, 0.03, (90, 210, 330))
    profile = [(0.13, 0.05), (0.19, 0.055), (0.27, 0.03), (0.54, 0.027), (0.6, 0.06), (0.64, 0.08)]
    kit.turned(p, profile, [SEAM, SEAM, SHELL, SEAM, SEAM], origin=(0, 0.03, 0), n=16, caps=(SEAM, SEAM))
    egg(p, GLOW, (0.0, 0.03, 0.4), 0.045, 0.045, 0.062, n=16)
    _console_head(p)
    mid = HEAD_BASE + HEAD_AXIS * 0.16
    for side in (-1, 1):
        back = Vector((side * 0.085, 0.0, 0.0)) + mid + HEAD_UP * 0.198
        almond(p, EYE, back, (-1, 0, -side * 0.32), Vector((side * 0.32, 0, 0)) + HEAD_AXIS * 1.0, 0.15, 0.062, 0.012)
    front = mid - HEAD_UP * 0.208
    almond(p, GLOW, front, X, HEAD_AXIS, 0.12, 0.034, 0.008)
    kit.lamp(p, "Pad", (0.0, -0.107, 0.912), LAMP_COLOUR)
    return p


# ---- probe -------------------------------------------------------------------------------------------------------------------------

def _probe_rest(p):
    """The open egg cup on three tiny toes."""
    profile = [(0.041, 0.006), (0.043, 0.02), (0.05, 0.038), (0.058, 0.046), (0.058, 0.054), (0.046, 0.056), (0.03, 0.038), (0.018, 0.014)]
    kit.turned(p, profile, [PAD, PAD, PAD, SEAM, SHELL, SHELL, SHELL], origin=(0.0, 0.04, 0.0), n=14, caps=(PAD, SHELL))
    _toes(p, (0.0, 0.04, 0.028), 0.05, 0.007, (90, 210, 330))


@piece("Probe01")
def probe():
    """Probe in its rest, 0.12 x 0.30 x 0.12. Egg cup r 0.056; teardrop handle (r 0.02, y 0.09 to -0.06) lying in it, a dark seam
    and a black almond with a green mark on top; a thin stalk bending up to a lit bead at y -0.19."""
    p = kit.Prop("AD_GreyProbe_01")
    _probe_rest(p)
    z = 0.06
    profile = [(0.0, 0.006), (0.012, 0.016), (0.033, 0.02), (0.062, 0.0198), (0.07, 0.019), (0.11, 0.014), (0.15, 0.007)]
    kit.turned(p, profile, [SHELL, SHELL, SHELL, SEAM, SHELL, SHELL], origin=(0.0, 0.09, z), axis=(0, -1, 0), n=14, caps=(SHELL, SEAM))
    almond(p, EYE, (0.0, 0.032, z + 0.0182), (0, 1, 0), (-1, 0, 0), 0.052, 0.024, 0.004)
    almond(p, GLOW, (0.0, 0.032, z + 0.0219), (0, 1, 0), (-1, 0, 0), 0.026, 0.008, 0.0015)
    stalk = [(0.0, -0.052, z), (0.0, -0.11, z + 0.002), (0.0, -0.15, z + 0.015), (0.0, -0.175, z + 0.036)]
    kit.sweep(p, SEAM, stalk, (0.006, 0.0048, 0.0042, 0.004), n=6)
    egg(p, GLOW, (0.0, -0.18, z + 0.043), 0.0125, 0.0125, 0.0145, n=10)
    kit.lamp(p, "Bead", (0.0, -0.18, z + 0.043), LAMP_COLOUR)
    return p


# ---- sample egg --------------------------------------------------------------------------------------------------------------------

SPLIT = 0.165
CASE_DEEP = 0.78                # depth as a share of width
CASE_HINGE = Vector((0.0, 0.147, SPLIT))
VIALS = ((0.0, 0.004), (-0.092, -0.028), (0.092, -0.028), (-0.054, 0.05), (0.054, 0.05))


def _case_base(p):
    """The lower half: a hollow bowl with a dark seam at its lip, on three nubs."""
    profile = [(0.026, 0.065), (0.042, 0.122), (0.08, 0.164), (0.128, 0.18), (0.152, 0.181), (SPLIT, 0.181), (SPLIT, 0.166),
               (0.126, 0.158), (0.112, 0.15)]
    colours = [SHELL, SHELL, SHELL, SHELL, SEAM, SEAM, PAD, PAD]
    kit.turned(p, profile, colours, n=20, squash=CASE_DEEP, caps=(SEAM, PAD))
    _toes(p, (0.0, 0.0, 0.052), 0.125, 0.015, (90, 210, 330), stretch=CASE_DEEP)
    for x in (-0.064, 0.064):
        almond(p, EYE, (x, -0.1343, 0.108), (0.9, x * 2.4, 0), (0, -0.3, 1), 0.075, 0.032, 0.006)
    egg(p, GLOW, (0.0, -0.138, 0.14), 0.014, 0.012, 0.011, n=10)


def _vial(p, x, y):
    """A sealed vial standing in the bowl: what is in it, its glass and its cap."""
    kit.turned(p, [(0.106, 0.015), (0.182, 0.015), (0.19, 0.009)], GLOW, origin=(x, y, 0.0), n=8)
    kit.glass(p, [(0.11, 0.0205), (0.212, 0.0205)], origin=(x, y, 0.0), n=8, colour=GLASS)
    kit.turned(p, [(0.208, 0.023), (0.228, 0.023), (0.237, 0.013)], SEAM, origin=(x, y, 0.0), n=8)


def _band(p, colours, loop, n=20):
    """A closed section of (height, radius) pairs run round the egg's oval, a colour per side of the section."""
    shell = kit.nat.Shell()
    turns = [2 * pi * k / n for k in range(n)]
    rows = [[shell.vert((r * cos(a), r * CASE_DEEP * sin(a), z)) for a in turns] for z, r in loop]
    for i, (low, high) in enumerate(zip(rows, rows[1:] + rows[:1])):
        for k in range(n):
            shell.face((low[k], low[(k + 1) % n], high[(k + 1) % n], high[k]), colours[i])
    shell.commit(p)


def _case_lid(p):
    """The upper half: a seam ring, a glass dome the vials show through, and a shell crown with two almonds."""
    ring = [(SPLIT + 0.0004, 0.166), (SPLIT + 0.0004, 0.181), (0.183, 0.18), (0.183, 0.165)]
    _band(p, [SEAM, SEAM, SEAM, PAD], ring)
    dome = [(0.18, 0.168), (0.232, 0.155), (0.29, 0.11), (0.294, 0.105), (0.286, 0.103), (0.229, 0.148), (0.18, 0.162)]
    _band(p, [GLASS] * len(dome), dome)
    crown = [(0.282, 0.11), (0.292, 0.117), (0.318, 0.086), (0.336, 0.045), (0.342, 0.008)]
    kit.turned(p, crown, [SEAM, SHELL, SHELL, SHELL], n=20, squash=CASE_DEEP, caps=(SEAM, SHELL))
    kit.disc(p, SEAM, CASE_HINGE, 0.01, 0.07, axis=(1, 0, 0), n=10)
    kit.chip(p, SEAM, (-0.022, 0.133, SPLIT + 0.001), (0.022, 0.15, SPLIT + 0.016), 0.005)


@piece("Case01")
def sample_egg():
    """Sample egg, 0.36 x 0.28 x 0.34. A hollow lower half on three nubs (to z 0.165), five sealed vials standing in it (to z 0.237),
    and a lid of a seam ring, a glass dome and a shell crown that hinges at the back."""
    p = kit.Prop("AD_GreyCase_01")
    _case_base(p)
    for x, y in VIALS:
        _vial(p, x, y)
    for x in (-0.042, 0.042):
        kit.chip(p, SEAM, (x - 0.008, 0.128, 0.145), (x + 0.008, 0.155, 0.1645), 0.004)
    with p.part("Lid", pivot=tuple(CASE_HINGE), kind="hinge", axis="x", limit=-105):
        _case_lid(p)
    return p


# ---- sleeping egg ------------------------------------------------------------------------------------------------------------------

TILT = radians(17)
POD_AXIS = Vector((0.0, sin(TILT), cos(TILT)))
POD_BACK = Vector((0.0, cos(TILT), -sin(TILT)))     # across the egg, toward its back
POD_BASE = Vector((0.0, -0.17, 0.3))
POD = ((0.0, 0.14), (0.1, 0.29), (0.34, 0.43), (0.64, 0.47), (0.94, 0.445), (1.22, 0.37), (1.42, 0.26), (1.55, 0.13), (1.6, 0.04))
POD_DEEP = 0.92
LOW, HIGH = 0.34, 1.34          # where the see-through front starts and ends along the egg
TOP = POD[-1][0]
BACK_ARC = [22.5 * k for k in range(9)]
FRONT_ARC = [181.0] + [180 + 22.5 * k for k in range(1, 8)] + [359.0]


def _girth(t):
    """The half width of the sleeping egg at t along its axis."""
    for (t0, r0), (t1, r1) in zip(POD, POD[1:]):
        if t <= t1:
            return r0 + (r1 - r0) * max(t - t0, 0.0) / (t1 - t0)
    return POD[-1][1]


def _pod_at(t, angle, shrink=0.0):
    """A point of the egg: t along its axis, `angle` degrees from +X through the back (90) and round to the front (270)."""
    a = radians(angle)
    r = _girth(t) - shrink
    return POD_BASE + POD_AXIS * t + X * (r * cos(a)) + POD_BACK * (r * POD_DEEP * sin(a))


def _stations(low, high):
    return [low] + [t for t, _ in POD if low + 0.03 < t < high - 0.03] + [high]


def _whole(p, low, high, caps):
    """A closed slice of the whole egg from `low` to `high`."""
    rings = [[_pod_at(t, 22.5 * k) for k in range(16)] for t in _stations(low, high)]
    kit.loft(p, rings, SHELL, caps=caps)


def _half(p, colour, low, high, angles, outer, inner):
    """A curved wall round part of the egg: through `angles`, its faces `outer` and `inner` inside the egg's surface."""
    rings = [[_pod_at(t, a, outer) for a in angles] + [_pod_at(t, a, inner) for a in angles[::-1]] for t in _stations(low, high)]
    kit.loft(p, rings, colour, caps=(colour, colour))


def _crown(p, angles):
    """One half of the crown, flat where it meets the other."""
    rings = [[_pod_at(t, a) for a in angles] for t in _stations(HIGH, TOP)]
    kit.loft(p, rings, SHELL, caps=(SEAM, SEAM))


def _pod_shell(p):
    """The bowl at the foot, the back of the egg, its half of the crown, and the seams that run round the back."""
    _whole(p, 0.0, LOW, (SEAM, SEAM))
    _half(p, SHELL, LOW - 0.03, HIGH + 0.03, [1.0, *BACK_ARC[1:-1], 179.0], 0.006, 0.045)
    _crown(p, BACK_ARC)
    for t in (LOW - 0.017, HIGH + 0.017):
        kit.sweep(p, SEAM, [_pod_at(t, a) for a in BACK_ARC], 0.017, n=4)
    kit.sweep(p, SEAM, [_pod_at(t, 90, 0.004) for t in _stations(LOW, HIGH)], 0.014, n=4)
    for side in (-1, 1):
        at = _pod_at(0.92, 90 - side * 36, 0.012)
        out = Vector((side * 0.6, 0.0, 0.0)) + POD_BACK * 0.8
        along = POD_AXIS * 1.0 + X * (side * 0.3)
        almond(p, EYE, at, along, out.cross(along), 0.34, 0.1, 0.02)


def _pod_bed(p):
    """The padded bed up the back wall."""
    rows = []
    for t, wide in ((0.33, 0.17), (0.55, 0.26), (1.05, 0.24), (1.33, 0.15)):
        mid = POD_BASE + POD_AXIS * t + POD_BACK * (_girth(t) * POD_DEEP - 0.07)
        rows.append([mid + X * (wide * cos(2 * pi * k / 12)) + POD_BACK * (0.042 * sin(2 * pi * k / 12)) for k in range(12)])
    kit.loft(p, rows, PAD)


def _on_bed(t, x, off=0.0):
    """A point in front of the bed's face: t along the egg, x across, `off` forward of it."""
    return POD_BASE + POD_AXIS * t + X * x + POD_BACK * (_girth(t) * POD_DEEP - 0.115 - off)


def _sleeper(p):
    """A sleeper on the bed as a plain dark shape, with no face: a great head, a thin neck, a slight body and long limbs."""
    head = _on_bed(1.1, 0.0, 0.02)
    kit.turned(p, [(-0.14, 0.035), (-0.1, 0.075), (-0.03, 0.12), (0.05, 0.128), (0.11, 0.095), (0.14, 0.04)], SLEEPER, origin=head,
               axis=POD_AXIS, n=12, squash=0.7)
    kit.sweep(p, SLEEPER, [_on_bed(0.99, 0.0), _on_bed(0.9, 0.0)], 0.03, n=8)
    kit.sweep(p, SLEEPER, [_on_bed(0.93, 0.0), _on_bed(0.8, 0.0), _on_bed(0.63, 0.0)], (0.078, 0.06, 0.055), n=10)
    for side in (-1, 1):
        arm = [_on_bed(0.89, side * 0.04), _on_bed(0.79, side * 0.135), _on_bed(0.55, side * 0.15, 0.01)]
        kit.sweep(p, SLEEPER, arm, (0.028, 0.02, 0.019), n=6)
        leg = [_on_bed(0.65, side * 0.035), _on_bed(0.5, side * 0.07, 0.012), _on_bed(0.34, side * 0.075)]
        kit.sweep(p, SLEEPER, leg, (0.038, 0.027, 0.024), n=6)


def _pod_foot(p):
    """Three toes under the bowl and the screen on its front: a black almond with a green trace."""
    hub = POD_BASE + POD_AXIS * 0.08
    for angle, reach in ((90, 0.6), (215, 0.53), (325, 0.53)):
        a = radians(angle)
        toe(p, tuple(hub), (cos(a) * reach, -0.06 + sin(a) * reach * 0.92), 0.05)
    at = _pod_at(0.19, 270, 0.012)
    out = -POD_BACK - POD_AXIS * 0.5
    out.normalize()
    up = X.cross(out) * -1.0
    almond(p, EYE, at, X, up, 0.34, 0.13, 0.022)
    almond(p, GLOW, at + out * 0.022, X, up, 0.17, 0.052, 0.007)


def _pod_front(p, hinge):
    """The front: a see-through half with a dark rim and a lit latch, its half of the crown, and the tongue up to the hinge."""
    _half(p, GLASS, LOW + 0.0004, HIGH + 0.004, FRONT_ARC, 0.008, 0.022)
    _crown(p, FRONT_ARC)
    heights = _stations(LOW + 0.012, HIGH)
    rim = [_pod_at(t, 180.8, 0.012) for t in heights] + [_pod_at(heights[-1], a, 0.006) for a in FRONT_ARC[1:-1]]
    rim += [_pod_at(t, 359.2, 0.012) for t in heights[::-1]] + [_pod_at(heights[0], a, 0.012) for a in FRONT_ARC[-2:0:-1]]
    kit.sweep(p, SEAM, rim, 0.016, n=4, closed=True)
    kit.disc(p, SEAM, hinge, 0.022, 0.046, axis=(1, 0, 0), n=10)
    kit.sweep(p, SEAM, [hinge, _pod_at(TOP - 0.06, 270, 0.012)], 0.015, n=6)
    almond(p, GLOW, _pod_at(LOW + 0.04, 270, 0.0), X, POD_AXIS, 0.11, 0.05, 0.01)


@piece("Pod01")
def sleeping_egg():
    """Sleeping egg, 1.00 x 1.10 x 1.90. An egg 0.94 wide leaning back 17 degrees on three toes: bowl, back shell and crown with
    seams; padded bed and dark sleeper inside; a screen on the foot; the front half, see-through, lifts on a hinge at the tip."""
    p = kit.Prop("AD_GreyPod_01")
    _pod_shell(p)
    _pod_bed(p)
    _sleeper(p)
    _pod_foot(p)
    hinge = POD_BASE + POD_AXIS * (TOP + 0.024)
    kit.disc(p, PAD, hinge, 0.009, 0.1, axis=(1, 0, 0), n=8)
    for x in (-0.04, 0.04):
        kit.sweep(p, SEAM, [_pod_at(TOP - 0.05, 90, 0.02) + X * x, hinge + X * x], 0.011, n=6)
    with p.part("Front", pivot=tuple(hinge), kind="hinge", axis="x", limit=-55):
        _pod_front(p, hinge)
    kit.lamp(p, "Bed", tuple(_pod_at(1.0, 270, 0.04)), LAMP_COLOUR)
    p.emit("sound", "Hum", pos=(0.0, 0.0, 0.5), event="pod_hum", loop=True, loudness=0.2, when="on")
    return p


# ---- slate -------------------------------------------------------------------------------------------------------------------------

@piece("Slate01")
def slate():
    """Handheld slate, 0.44 x 0.28 x 0.03 (grey_slate.py): twelve-sided with broad bevels, a bowed screen (0.36 x 0.22) in a lit rim,
    a light in each side bevel, a notch at the top, an almond on the back and two grip markers."""
    return grey_slate.build(almond)


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
