"""Engines and motors for any vehicle, one function per type, each made of separate recognisable parts.

Every type is built in its own frame: the crankshaft runs along local Y, the belt drive (and the radiator) face local -Y, the exhaust
leaves on local +X, the intake sits on local -X and local z = 0 is the bottom of the sump. `place(p, kind, at, turn)` puts one on a Prop
with its mounts (the middle of the sump's underside) at `at`; turn=True mounts it across the vehicle (belt drive towards +X, exhaust
towards +Y). SIZES gives each type's (width, length, height) so a vehicle can check that it fits before it takes it. `outlet(kind, at, turn)`
is where the vehicle's exhaust pipe starts. Colours are palette names, chosen so that neighbouring parts tell apart at a glance.
"""

import math

import props_lib

INLINE_FOUR = "inline_four"
DIESEL = "diesel"
ELECTRIC = "electric"
RED = "cloth_red"
BLUE = "truck_blue"
BLOCK = "metal_dark"
HEAD = "metal_galv"
LEAD = "black"
BELT = "rubber"
FAN = "label_blue"
CAP = "glow_amber"
EXHAUST = "rust"
CASTING = "office_grey"
FILTER = "fabric_brown"

SIZES = {INLINE_FOUR: (0.56, 0.54, 0.50), "v8": (0.68, 0.66, 0.53), DIESEL: (0.56, 0.60, 0.62),
         "twin": (0.34, 0.36, 0.46), ELECTRIC: (1.20, 1.10, 0.42)}
OUTLETS = {INLINE_FOUR: (0.20, 0.10, 0.14), "v8": (0.31, 0.22, 0.16), DIESEL: (0.21, 0.10, 0.18),
           "twin": (0.09, -0.19, 0.33), ELECTRIC: (0.0, 0.0, 0.0)}


class Mount:
    """Draws on a Prop in an engine's own coordinates."""

    def __init__(self, p, at, turn=False, scale=(1.0, 1.0, 1.0)):
        self.p, self.at, self.turn, self.scale = p, at, turn, scale

    def pt(self, q):
        x, y, z = (a * k for a, k in zip(q, self.scale))
        if self.turn:
            x, y = -y, x
        return (self.at[0] + x, self.at[1] + y, self.at[2] + z)

    def box(self, colour, centre, size, tilt=0.0):
        """A box; tilt (degrees) leans its top towards local +X."""
        sx, sy, sz = (a * k for a, k in zip(size, self.scale))
        if self.turn:
            self.p.box(colour, self.pt(centre), (sy, sx, sz), rot=(-tilt, 0, 0) if tilt else (0, 0, 0))
        else:
            self.p.box(colour, self.pt(centre), (sx, sy, sz), rot=(0, tilt, 0))

    def cyl(self, colour, centre, radius, height, axis="z", n=8):
        i = "xyz".index(axis)
        radius *= (sum(self.scale) - self.scale[i]) / 2
        height *= self.scale[i]
        if self.turn:
            axis = {"x": "y", "y": "x"}.get(axis, axis)
        self.p.cyl(colour, self.pt(centre), radius, height, n=n, axis=axis)

    def rod(self, colour, a, b, width):
        props_lib.rod(self.p, colour, self.pt(a), self.pt(b), width * sum(self.scale) / 3)

    def chain(self, colour, points, width):
        """A pipe or hose through several points."""
        for a, b in zip(points, points[1:]):
            self.rod(colour, a, b, width)


def _belt_drive(m, y, pulleys):
    """Pulleys (x, z, radius) on the front face at y, with the belt running round them in the order given."""
    for x, z, r in pulleys:
        m.cyl(HEAD, (x, y, z), r, 0.035, axis="y")
    x, z, r = pulleys[0]
    m.cyl(BLOCK, (x, y - 0.022, z), r * 0.4, 0.016, axis="y", n=6)
    for (x0, z0, r0), (x1, z1, r1) in zip(pulleys, pulleys[1:] + pulleys[:1]):
        dx, dz = x1 - x0, z1 - z0
        d = math.hypot(dx, dz)
        nx, nz = dz / d, -dx / d
        m.rod(BELT, (x0 + nx * r0, y - 0.002, z0 + nz * r0), (x1 + nx * r1, y - 0.002, z1 + nz * r1), 0.016)


def _alternator(m, x, y, z, side):
    m.cyl(CASTING, (x, y, z), 0.062, 0.11, axis="y")
    m.cyl(LEAD, (x, y + 0.062, z), 0.035, 0.016, axis="y", n=6)
    m.rod(BLOCK, (x, y, z), (side, y, z - 0.07), 0.03)


def _inline_four(m):
    """Petrol four in line: sump, block, head, red valve cover with plug leads to a coil, intake and air filter, manifold, belt."""
    m.box(LEAD, (0, 0, 0.05), (0.24, 0.40, 0.10))
    m.box(BLOCK, (0, 0, 0.20), (0.28, 0.44, 0.22))
    m.box(HEAD, (0, 0, 0.345), (0.26, 0.45, 0.08))
    m.box(RED, (0, 0, 0.41), (0.20, 0.42, 0.06))
    m.cyl(CAP, (0.04, -0.15, 0.45), 0.035, 0.03)
    m.box(LEAD, (0.0, 0.17, 0.46), (0.09, 0.07, 0.045))
    for y in (-0.09, -0.02, 0.05, 0.12):
        m.cyl(LEAD, (-0.055, y, 0.45), 0.018, 0.035, n=6)
        m.rod(CAP, (-0.055, y, 0.465), (-0.01, 0.16, 0.478), 0.012)
    m.cyl(CASTING, (-0.23, 0.0, 0.37), 0.045, 0.40, axis="y")
    for y in (-0.15, -0.05, 0.05, 0.15):
        m.chain(CASTING, [(-0.12, y, 0.335), (-0.17, y, 0.39), (-0.22, y, 0.38)], 0.04)
        m.chain(EXHAUST, [(0.12, y, 0.33), (0.19, y, 0.30), (0.20, 0.10, 0.20)], 0.038)
    m.rod(EXHAUST, (0.20, 0.10, 0.22), (0.20, 0.10, 0.12), 0.06)
    m.cyl(FILTER, (-0.05, -0.11, 0.472), 0.125, 0.065, n=10)
    m.cyl(HEAD, (-0.05, -0.11, 0.5135), 0.13, 0.018, n=10)     # the lid sits on the filter
    m.chain(LEAD, [(-0.14, -0.08, 0.45), (-0.23, -0.02, 0.40)], 0.05)
    _belt_drive(m, -0.245, [(0.0, 0.12, 0.07), (0.02, 0.31, 0.052), (-0.19, 0.29, 0.04)])
    _alternator(m, -0.19, -0.176, 0.29, -0.13)


def _v8_bank(m, s):
    """One bank of the V: leaning block, cover, plug leads and manifold, on side s."""
    sin, cos = math.sin(math.radians(40)), math.cos(math.radians(40))

    def up(d, y):
        return (s * (0.09 + d * sin), y, 0.22 + d * cos)
    m.box(BLOCK, up(0.07, 0), (0.17, 0.52, 0.16), tilt=40 * s)
    m.box(HEAD, up(0.17, 0), (0.18, 0.53, 0.05), tilt=40 * s)
    m.box(BLUE, up(0.22, 0), (0.13, 0.50, 0.06), tilt=40 * s)
    for y in (-0.18, -0.06, 0.06, 0.18):
        m.rod(CAP, (s * 0.26, y, 0.415), (0.0, 0.22, 0.485), 0.012)
        m.rod(EXHAUST, (s * 0.22, y, 0.27), (s * 0.31, y, 0.17), 0.038)
    m.rod(EXHAUST, (s * 0.31, -0.19, 0.175), (s * 0.31, 0.24, 0.165), 0.05)


def _v8(m):
    """V8: two leaning banks with blue covers, intake in the valley under a round air filter, a distributor, two manifolds."""
    m.box(LEAD, (0, 0, 0.05), (0.24, 0.46, 0.10))
    m.box(BLOCK, (0, 0, 0.19), (0.30, 0.54, 0.20))
    for s in (-1, 1):
        _v8_bank(m, s)
    m.box(CASTING, (0, -0.02, 0.37), (0.15, 0.44, 0.12))
    m.cyl(FILTER, (0, -0.06, 0.465), 0.155, 0.07, n=10)
    m.cyl(HEAD, (0, -0.06, 0.508), 0.16, 0.022, n=10)
    m.cyl(LEAD, (0, 0.22, 0.45), 0.045, 0.08)
    m.cyl(LEAD, (0.19, -0.22, 0.44), 0.018, 0.06, n=6)          # the filler neck under its cap
    m.cyl(CAP, (0.19, -0.22, 0.485), 0.035, 0.04)
    _belt_drive(m, -0.29, [(0.0, 0.12, 0.08), (0.17, 0.33, 0.045), (0.0, 0.34, 0.052), (-0.19, 0.40, 0.042)])
    _alternator(m, -0.19, -0.216, 0.40, -0.10)


def _diesel(m):
    """Inline diesel: a tall block, green rocker cover, injector pump with four copper lines, a turbo and its pipe."""
    m.box(LEAD, (0, 0, 0.06), (0.24, 0.44, 0.12))
    m.box(BLOCK, (0, 0, 0.27), (0.27, 0.50, 0.32))
    m.box(HEAD, (0, 0, 0.47), (0.25, 0.51, 0.09))
    m.box("fabric_green", (0, 0, 0.55), (0.18, 0.46, 0.08))
    m.cyl(CAP, (0, -0.15, 0.605), 0.035, 0.035)
    m.box(HEAD, (-0.20, 0.06, 0.29), (0.12, 0.24, 0.11))
    for y in (-0.15, -0.05, 0.05, 0.15):
        m.cyl(HEAD, (-0.07, y, 0.60), 0.018, 0.04, n=6)
        m.chain("copper", [(-0.19, 0.06 + y / 3, 0.34), (-0.22, y, 0.54), (-0.07, y, 0.605)], 0.015)
        m.rod(EXHAUST, (0.12, y, 0.45), (0.21, 0.02, 0.41), 0.042)
    m.cyl(CASTING, (0.21, 0.04, 0.40), 0.085, 0.09, axis="y", n=10)
    m.cyl(BLOCK, (0.21, -0.03, 0.40), 0.045, 0.07, axis="y")
    m.cyl(LEAD, (0.21, -0.07, 0.40), 0.03, 0.02, axis="y")
    m.chain(CASTING, [(0.21, 0.05, 0.47), (0.18, 0.05, 0.57), (0.05, 0.20, 0.59)], 0.055)
    m.rod(EXHAUST, (0.21, 0.10, 0.37), (0.21, 0.10, 0.18), 0.07)
    _belt_drive(m, -0.27, [(0.0, 0.14, 0.085), (0.02, 0.40, 0.055), (-0.18, 0.44, 0.042)])
    _alternator(m, -0.18, -0.196, 0.44, -0.12)


def _twin_barrel(m, s):
    """One finned cylinder of the parallel twin with its head, plug, carburettor and curved header."""
    x = s * 0.075
    m.cyl(BLOCK, (x, -0.02, 0.27), 0.05, 0.24)
    for z in (0.20, 0.245, 0.29, 0.335):
        m.box(HEAD, (x, -0.02, z), (0.135, 0.17, 0.018))
    m.box(BLOCK, (x, -0.02, 0.40), (0.12, 0.14, 0.07))
    m.cyl(CASTING, (x, -0.02, 0.445), 0.05, 0.03)
    m.cyl("porcelain", (x + s * 0.075, -0.05, 0.40), 0.016, 0.03, axis="x", n=6)
    m.box(CASTING, (x, 0.09, 0.38), (0.065, 0.08, 0.075))
    m.cyl(FILTER, (x, 0.15, 0.38), 0.038, 0.05, axis="y")
    m.chain("porcelain", [(x, -0.08, 0.40), (x * 1.4, -0.17, 0.36), (x * 1.7, -0.19, 0.22), (x * 2.1, -0.12, 0.08),
                          (x * 2.2, 0.10, 0.05)], 0.042)


def _twin(m):
    """Parallel twin, air cooled: a rounded crankcase with side covers, two finned barrels, two carburettors, two chrome headers."""
    m.cyl(BLOCK, (0, 0.02, 0.09), 0.09, 0.20, axis="x", n=10)
    for s in (-1, 1):
        m.cyl(HEAD, (s * 0.11, 0.02, 0.09), 0.072, 0.03, axis="x", n=10)
        m.cyl(BLOCK, (s * 0.128, 0.02, 0.09), 0.024, 0.012, axis="x", n=6)
        _twin_barrel(m, s)
    m.box(BLOCK, (0, 0.11, 0.11), (0.15, 0.12, 0.11))


def _electric(m):
    """A motor with a battery pack (lidded modules), an inverter with cooling fins and orange high-voltage cables."""
    m.box(BLOCK, (0, 0.12, 0.06), (1.20, 0.82, 0.12))
    for x in (-0.39, 0.0, 0.39):
        for y in (-0.08, 0.32):
            m.box(CASTING, (x, y, 0.135), (0.34, 0.36, 0.04))
            m.cyl(RED, (x - 0.1, y - 0.1, 0.16), 0.018, 0.02, n=6)
            m.cyl(BLUE, (x + 0.1, y - 0.1, 0.16), 0.018, 0.02, n=6)
    m.cyl(HEAD, (0, -0.42, 0.17), 0.15, 0.34, axis="x", n=12)
    for x in (-0.19, 0.19):
        m.cyl(BLOCK, (x, -0.42, 0.17), 0.165, 0.05, axis="x", n=12)
    m.cyl(HEAD, (0.25, -0.42, 0.17), 0.04, 0.08, axis="x")
    m.box(CASTING, (0, -0.40, 0.34), (0.34, 0.24, 0.09))
    for x in (-0.12, -0.06, 0.0, 0.06, 0.12):
        m.box(BLOCK, (x, -0.40, 0.40), (0.02, 0.22, 0.04))
    for x in (-0.09, 0.0, 0.09):
        m.chain("food_orange", [(x, -0.29, 0.36), (x, -0.22, 0.24), (x, -0.20, 0.11)], 0.032)
    m.rod(BLOCK, (0, -0.42, 0.03), (0, -0.25, 0.06), 0.10)


_BUILDERS = {INLINE_FOUR: _inline_four, "v8": _v8, DIESEL: _diesel, "twin": _twin, ELECTRIC: _electric}


def place(p, kind, at, turn=False, scale=(1.0, 1.0, 1.0)):
    """Build one engine of the given kind with its mounts at `at`, stretched by `scale` along its own x, y and z."""
    _BUILDERS[kind](Mount(p, at, turn, scale))


def outlet(kind, at, turn=False, scale=(1.0, 1.0, 1.0)):
    """Where the exhaust pipe of an engine placed at `at` begins."""
    return Mount(None, at, turn, scale).pt(OUTLETS[kind])


def radiator(p, at, width, height):
    """A radiator across the vehicle, its core's bottom middle at `at`, with tanks, a filler cap and a fan on its rear (+Y) face."""
    x, y, z = at
    p.box(LEAD, (x, y, z + height / 2), (width, 0.035, height - 0.08))
    for zz in (z + 0.025, z + height - 0.025):
        p.box(HEAD, (x, y, zz), (width + 0.02, 0.06, 0.05))
    p.cyl(CAP, (x - width * 0.3, y, z + height + 0.008), 0.03, 0.025, n=8)
    fz, r = z + height * 0.48, min(height * 0.34, 0.16)
    p.cyl(FAN, (x, y + 0.038, fz), 0.05, 0.05, n=8, axis="y")
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p.box(FAN, (x + math.cos(a) * r * 0.55, y + 0.035, fz + math.sin(a) * r * 0.55), (r * 0.8, 0.02, 0.06),
              rot=(0, -45 - 90 * k, 0))


def hose(p, points, width=0.055):
    for a, b in zip(points, points[1:]):
        props_lib.rod(p, BELT, a, b, width)


def battery(p, at, size=(0.24, 0.17, 0.17)):
    """A battery standing with its base at `at`: case, lid and a red and a blue terminal."""
    x, y, z = at
    w, d, h = size
    p.box(LEAD, (x, y, z + h / 2), (w, d, h))
    p.box(CASTING, (x, y, z + h + 0.008), (w - 0.02, d - 0.02, 0.02))
    for s, colour in ((-1, RED), (1, BLUE)):
        p.cyl(colour, (x + s * w * 0.3, y, z + h + 0.033), 0.022, 0.035, n=6)
