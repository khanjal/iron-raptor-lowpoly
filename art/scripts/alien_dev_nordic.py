"""Nordic devices (AD_Nordic*): slender and sweeping, leaf and harp curves in pairs on a thin foot, a disc or a drop of light.

Run:  blender --python art/scripts/alien_dev_nordic.py
Sizes and parts are in docs/assets/briefs/alien-devices.md. Front is -Y, floor pieces stand on z = 0.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

WHITE, GOLD, BLUE, LIGHT, CYAN = "enamel_white", "alien_gold", "siding_blue", "glow_white", "glow_cyan"

COOL = "cool"            # the lamps beside white and cyan light

PIECES, piece = kit.lib.registry()


# ---- the family's curves and drops ----------------------------------------------------------------------------------------------------

def stem(p, colour, points, start, end, n=6, steps=3):
    """A tapering harp curve through `points`, radius `start` to `end`."""
    path = kit.smooth_path(points, steps)
    last = len(path) - 1
    kit.sweep(p, colour, path, [start + (end - start) * i / last for i in range(len(path))], n=n)


def leaf(p, pairs, normal, thick, face=WHITE, edge=GOLD, rib=BLUE):
    """A leaf blade between two edges: `pairs` are (edge a, edge b) points from stalk to tip, `normal` the way its faces look. Gold
    margins, a midrib and a sharp edge, the same on both faces. `thick` is one number, or one per pair for a leaf with a belly."""
    up = Vector(normal).normalized()
    shares = (0.14, 0.43, 0.57, 0.86)
    swells = (0.8, 1.15, 1.15, 0.8)
    colours = (edge, face, rib, face, edge)
    shell = kit.nat.Shell()
    rings = []
    thicks = thick if isinstance(thick, (list, tuple)) else [thick] * len(pairs)
    for (a, b), here in zip(pairs, thicks):
        a, b = Vector(a), Vector(b)
        front = [a.lerp(b, s) + up * (here * h / 2) for s, h in zip(shares, swells)]
        back = [a.lerp(b, s) - up * (here * h / 2) for s, h in zip(shares, swells)]
        rings.append([shell.vert(q) for q in [a] + front + [b] + back[::-1]])
    around = colours + colours[::-1]
    for one, two in zip(rings, rings[1:]):
        for k in range(10):
            shell.face((one[k], one[(k + 1) % 10], two[(k + 1) % 10], two[k]), around[k])
    shell.face(rings[0], edge)
    shell.face(rings[-1][::-1], edge)
    shell.commit(p)


def flat_leaf(p, start, end, width, thick, stations=6, **colours):
    """A leaf lying level from `start` to `end`, widest in the middle."""
    a, b = Vector(start), Vector(end)
    side = Vector((0, 0, 1)).cross(b - a).normalized()
    pairs = []
    for i in range(stations + 1):
        share = i / stations
        half = max(width / 2 * sin(pi * share) ** 0.8, width * 0.07)
        mid = a.lerp(b, share)
        pairs.append((mid - side * half, mid + side * half))
    leaf(p, pairs, (0, 0, 1), thick, **colours)


def drop(p, centre, radius, colour=LIGHT, n=8, cap=True):
    """A drop of light about `centre`, pointed upwards, with a gold cap on its tip."""
    profile = [(-1.0, 0.3), (-0.75, 0.75), (-0.25, 1.0), (0.3, 0.86), (0.9, 0.48), (1.55, 0.08)]
    kit.turned(p, [(t * radius, r * radius) for t, r in profile], colour, origin=centre, n=n)
    if cap:
        kit.turned(p, [(1.28 * radius, 0.27 * radius), (1.75 * radius, 0.08 * radius)], GOLD, origin=centre, n=8)


def stone(p, centre, radius, axis=(0, 0, 1), colour=CYAN):
    """A touch stone: a domed light in a gold setting, half sunk at `centre`."""
    kit.disc(p, GOLD, centre, radius * 1.4, radius * 0.7, axis=axis, n=8)
    kit.ball(p, colour, Vector(centre) + Vector(axis).normalized() * radius * 0.3, radius, n=6, squash=0.6, axis=axis)


# ---- harp console --------------------------------------------------------------------------------------------------------------------

DESK_Z = 0.82
YOKE = ((-0.545, 0.1, 1.28), (-0.27, 0.1, 1.37), (0.0, 0.1, 1.33), (0.27, 0.1, 1.37), (0.545, 0.1, 1.28))


def _harp_foot(p):
    """A cross of two leaves on the floor, two stems that draw in and open again under the desk, and the power drop between them."""
    flat_leaf(p, (-0.42, 0.02, 0.014), (0.42, 0.02, 0.014), 0.2, 0.024)
    flat_leaf(p, (0.0, -0.3, 0.019), (0.0, 0.3, 0.019), 0.17, 0.024)
    for side in (-1, 1):
        stem(p, WHITE, [(side * 0.22, 0.02, 0.03), (side * 0.07, 0.02, 0.3), (side * 0.085, 0.02, 0.55), (side * 0.33, 0.02, DESK_Z - 0.01)],
             0.034, 0.028)
        stem(p, GOLD, [(side * 0.02, 0.26, 0.022), (side * 0.035, 0.1, 0.33), (side * 0.085, 0.02, 0.55)], 0.016, 0.012, n=5)
    kit.torus(p, GOLD, (0, 0.02, 0.42), 0.072, 0.014, n=8, m=4)
    drop(p, (0.0, 0.02, 0.56), 0.062, CYAN, cap=False)
    kit.turned(p, [(0.6, 0.02), (DESK_Z - 0.005, 0.03)], GOLD, origin=(0.0, 0.02, 0.0), n=8)


def _desk(p):
    """The leaf-shaped desk with its touch stones and the sun disc."""
    pairs = []
    for i in range(11):
        share = i / 10
        x = -0.6 + 1.2 * share
        bulge = max(sin(pi * share) ** 0.65, 0.05)
        pairs.append(((x, 0.07 - 0.33 * bulge, DESK_Z), (x, 0.07 + 0.11 * bulge, DESK_Z)))
    leaf(p, pairs, (0, 0, 1), 0.045)
    for x, y in ((-0.27, -0.11), (-0.16, -0.15), (0.16, -0.15), (0.27, -0.11)):
        stone(p, (x, y, DESK_Z + 0.022), 0.028)
    kit.disc(p, GOLD, (0, -0.1, DESK_Z + 0.022), 0.085, 0.022, n=12)
    kit.disc(p, BLUE, (0, -0.1, DESK_Z + 0.03), 0.065, 0.014, n=12)
    kit.ball(p, LIGHT, (0, -0.1, DESK_Z + 0.036), 0.036, n=8, squash=0.5)


def _harp(p):
    """Two sweeping arms with leaf tips, the yoke between them and nine strings of light."""
    for side in (-1, 1):
        arm = [(side * 0.44, 0.1, DESK_Z), (side * 0.585, 0.1, 1.04), (side * 0.53, 0.1, 1.28), (side * 0.56, 0.1, 1.42),
               (side * 0.64, 0.1, 1.48)]
        stem(p, WHITE, arm, 0.035, 0.014)
        stem(p, GOLD, [(side * 0.585, 0.1, 1.04), (side * 0.47, 0.1, 1.1), (side * 0.44, 0.1, 1.22), (side * 0.51, 0.1, 1.29)], 0.016,
             0.009, n=4)
        flat = [((side * (0.548 + dx), 0.1, z - dz), (side * (0.548 + dx2), 0.1, z + dz2)) for dx, dx2, z, dz, dz2 in
                ((0.0, 0.0, 1.405, 0.02, 0.02), (0.035, -0.005, 1.45, 0.02, 0.028), (0.074, 0.046, 1.485, 0.016, 0.016))]
        leaf(p, flat, (0, 1, 0), 0.028, face=GOLD, rib=GOLD)
    yoke = kit.smooth_path(YOKE, 3)
    kit.sweep(p, GOLD, yoke, 0.022, n=5)
    for i in range(9):
        x = -0.36 + 0.09 * i
        top = min(yoke, key=lambda q, at=x: abs(q.x - at))
        kit.lib.rod(p, LIGHT, (x, 0.1, DESK_Z), (x, 0.1, top.z), 0.0048, n=4)
    kit.disc(p, GOLD, (0.0, 0.1, DESK_Z + 0.025), 0.022, 0.03, n=8)
    drop(p, (0.0, 0.1, 1.405), 0.055)


@piece("Console01")
def console():
    """Harp console, 1.20 x 0.60 x 1.50. Leaf cross on the floor 0.84 x 0.6; two stems to a leaf desk 1.2 x 0.44 at z 0.82; power drop
    between the stems; four touch stones and a sun disc; harp arms to z 1.48, a yoke at 1.33, nine strings, a drop on the yoke."""
    p = kit.Prop("AD_NordicConsole_01")
    _harp_foot(p)
    _desk(p)
    _harp(p)
    kit.lamp(p, "Strings", (0.0, 0.075, 1.104), COOL)
    p.emit("sound", "Chime", pos=(0.0, 0.1, 1.1), event="harp_chime", loop=False, loudness=0.3, when="trigger")
    return p


# ---- healing bed ---------------------------------------------------------------------------------------------------------------------

def _bed_foot(p):
    """A leaf on the floor, one slim waist and two pairs of curves out under the bed."""
    flat_leaf(p, (0.0, -0.66, 0.018), (0.0, 0.66, 0.018), 0.52, 0.032)
    kit.turned(p, [(0.02, 0.13), (0.07, 0.07), (0.3, 0.048), (0.5, 0.075), (0.57, 0.14)], [GOLD, WHITE, WHITE, GOLD], n=12,
               squash=1.5, caps=(GOLD, GOLD))
    for end in (-1, 1):
        stem(p, GOLD, [(0.0, end * 0.5, 0.028), (0.0, end * 0.14, 0.2), (0.0, end * 0.22, 0.42), (0.0, end * 0.66, 0.575)], 0.028, 0.02)
    drop(p, (0.0, -0.092, 0.3), 0.04, CYAN, n=6, cap=False)


def _mattress(p):
    """The shell, the soft leaf on it, the pillow and the touch stone at the foot end."""
    flat_leaf(p, (0.0, -1.05, 0.6), (0.0, 1.05, 0.6), 0.9, 0.08, stations=12)
    flat_leaf(p, (0.0, -0.82, 0.655), (0.0, 0.9, 0.655), 0.7, 0.07, stations=12, face=BLUE, edge=BLUE, rib=WHITE)
    kit.turned(p, [(-0.2, 0.05), (-0.14, 0.11), (0.0, 0.13), (0.14, 0.11), (0.2, 0.05)], WHITE, origin=(0.0, 0.56, 0.71),
               axis=(1, 0, 0), n=10, squash=0.45)
    stone(p, (0.0, -0.91, 0.64), 0.04)


def _arches(p):
    """Two arches that cross over the sleeper, each a gold harp curve with a pale string inside, and the drop hung at the crossing."""
    for side in (-1, 1):
        stem(p, GOLD, [(side * 0.37, -0.5, 0.6), (side * 0.33, -0.36, 1.1), (0.0, 0.0, 1.47), (-side * 0.33, 0.36, 1.1),
                       (-side * 0.37, 0.5, 0.6)], 0.026, 0.026, steps=6)
        stem(p, WHITE, [(side * 0.34, -0.46, 0.63), (side * 0.22, -0.3, 1.1), (side * 0.035, 0.0, 1.44)], 0.012, 0.012, n=4)
        stem(p, WHITE, [(-side * 0.34, 0.46, 0.63), (-side * 0.22, 0.3, 1.1), (-side * 0.035, 0.0, 1.44)], 0.012, 0.012, n=4)
    kit.ball(p, GOLD, (0, 0, 1.465), 0.05, n=10)
    kit.lib.rod(p, GOLD, (0, 0, 1.46), (0, 0, 1.36), 0.009, n=6)
    drop(p, (0.0, 0.0, 1.265), 0.075)


@piece("Bed01")
def bed():
    """Healing bed, 0.90 x 2.10 x 1.50. Floor leaf 0.52 x 1.32; waist foot to z 0.57; shell leaf 0.9 x 2.1 at z 0.6 with a soft leaf and
    pillow; two arches from the shell's edges crossing at z 1.47; a drop of light hung at 1.27; touch stone at the foot end."""
    p = kit.Prop("AD_NordicBed_01")
    _bed_foot(p)
    _mattress(p)
    _arches(p)
    kit.lamp(p, "Drop", (0.0, 0.0, 1.17), COOL)
    p.emit("sound", "Hum", pos=(0.0, 0.0, 1.2), event="heal_hum", loop=True, loudness=0.2, when="on")
    return p


# ---- leaf lamp -----------------------------------------------------------------------------------------------------------------------

LAMP_LINE = ((0.0, 0.1), (0.14, 0.055), (0.45, 0.03), (0.75, 0.05), (0.98, 0.1), (1.16, 0.165), (1.34, 0.18), (1.48, 0.15),
             (1.6, 0.08))
LAMP_TWIST = radians(250)


def _lamp_point(z, phase):
    """Where the stem that starts at `phase` is at height z: its radius from LAMP_LINE, turning as it climbs."""
    for (z0, r0), (z1, r1) in zip(LAMP_LINE, LAMP_LINE[1:]):
        if z <= z1:
            break
    reach = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    angle = phase + LAMP_TWIST * min(z, 1.2) / 1.6
    return Vector((reach * cos(angle), reach * sin(angle), z))


def _lamp_stem(p, phase):
    """One stem from the foot, ending in a leaf that curls round the drop."""
    path = [_lamp_point(0.02 + i * 0.0625, phase) for i in range(19)]
    kit.sweep(p, WHITE, path, [0.022 - 0.0005 * i for i in range(19)], n=6)
    pairs = []
    for i in range(9):
        share = i / 8
        mid = _lamp_point(1.12 + 0.48 * share, phase)
        out = Vector((mid.x, mid.y, 0.0)).normalized()
        across = Vector((-out.y, out.x, 0.0))
        half = max(0.095 * sin(pi * share) ** 0.8, 0.005)
        pairs.append((mid - across * half, mid + across * half))
    leaf(p, pairs, (cos(phase + LAMP_TWIST * 0.75), sin(phase + LAMP_TWIST * 0.75), 0.0), 0.026)


@piece("Lamp01")
def lamp():
    """Leaf lamp, 0.40 x 0.40 x 1.60. Three floor leaves to r 0.2; three stems twisting 190 degrees up from r 0.1 through a waist r 0.03,
    opening into leaves r 0.18 at z 1.34; a drop r 0.09 at z 1.32 on a gold stalk; a touch stone on a floor leaf."""
    p = kit.Prop("AD_NordicLamp_01")
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 2
        flat_leaf(p, (0.0, 0.0, 0.012 + 0.002 * k), (0.215 * cos(a), 0.215 * sin(a), 0.012 + 0.002 * k), 0.13, 0.022, stations=6)
        _lamp_stem(p, a + pi / 3)
    kit.turned(p, [(0.0, 0.06), (0.03, 0.05), (0.07, 0.02)], GOLD, n=10)
    kit.turned(p, [(0.06, 0.012), (0.45, 0.016), (1.25, 0.012)], GOLD, n=6)
    kit.torus(p, GOLD, (0, 0, 0.45), 0.033, 0.016, n=12, m=6)
    drop(p, (0.0, 0.0, 1.31), 0.09, n=12, cap=False)
    stone(p, (0.0, -0.125, 0.026), 0.02)
    kit.lamp(p, "Drop", (0.061, 0.057, 1.36), COOL)
    return p


# ---- medallion in its case -----------------------------------------------------------------------------------------------------------

CASE = ((0.09, 0.0), (0.046, 0.04), (0.022, 0.056), (-0.022, 0.056), (-0.046, 0.04), (-0.09, 0.0), (-0.045, -0.047), (0.0, -0.063),
        (0.045, -0.047))
HINGE_Y, RIM_Z = 0.056, 0.042
LID_OPEN = -100.0             # built shut; `rest` stands it open


def _inner(share):
    return [(x * share, y * share) for x, y in CASE]


def _lid(p):
    """The leaf-shaped lid: a domed white shell with a gold margin and midrib, blue lining inside."""
    shell = kit.nat.Shell()

    def ring(share, z):
        return [shell.vert((x, y, z)) for x, y in _inner(share)]

    vein = [shell.vert((x * 0.62, y * 0.07, RIM_Z + 0.004)) for x, y in CASE]
    bands = [(vein, BLUE), (ring(0.7, RIM_Z + 0.004), BLUE), (ring(0.86, RIM_Z + 0.0007), GOLD), (ring(1.0, RIM_Z + 0.0007), GOLD),
             (ring(1.0, RIM_Z + 0.009), GOLD), (ring(0.84, RIM_Z + 0.015), WHITE), (ring(0.35, RIM_Z + 0.022), GOLD)]
    n = len(CASE)
    for (one, colour), (two, _) in zip(bands, bands[1:]):
        for k in range(n):
            shell.face((one[k], one[(k + 1) % n], two[(k + 1) % n], two[k]), colour)
    shell.face(vein, GOLD)
    shell.face(bands[-1][0], GOLD)
    shell.commit(p)


def _case_base(p):
    """The open half: foot, floor, white walls, gold rim, blue cushion and the two hinge knuckles."""
    kit.prism(p, GOLD, _inner(0.62), 0.0, 0.008)
    kit.prism(p, WHITE, _inner(0.96), 0.006, 0.016)
    kit.lib.frame(p, WHITE, _inner(0.985), _inner(0.84), 0.01, 0.036)
    kit.lib.frame(p, GOLD, _inner(1.0), _inner(0.82), 0.033, RIM_Z, bevel=0.0015)
    kit.prism(p, BLUE, _inner(0.845), 0.012, 0.031, bevel=0.004)
    for x in (-0.022, 0.022):
        kit.disc(p, GOLD, (x, HINGE_Y + 0.003, RIM_Z), 0.0038, 0.014, axis=(1, 0, 0), n=8)


def _sun_disc(p):
    """The sun disc leaning on the cushion, its rays in the face, and the chain lying round it."""
    tilt = radians(10)
    up = Vector((0.0, cos(tilt), sin(tilt)))
    face = Vector((0.0, -sin(tilt), cos(tilt)))
    mid = Vector((-0.012, -0.008, 0.0345))
    rays = [((0.029 if i % 2 == 0 else 0.015) * cos(pi * i / 8), (0.029 if i % 2 == 0 else 0.015) * sin(pi * i / 8)) for i in range(16)]
    kit.slab(p, GOLD, mid, (1, 0, 0), up, kit.circle(16, 0.035), [(WHITE, rays), kit.dot_mark(CYAN, 0.0, 0.0, 0.011, n=8)], depth=0.014)
    kit.ball(p, LIGHT, mid, 0.008, n=8, squash=0.7, axis=face)
    chain = kit.smooth_path([(0.018, 0.004, 0.035), (0.04, 0.016, 0.0335), (0.052, -0.002, 0.0335), (0.04, -0.022, 0.0335)], 2)
    for i, (a, b) in enumerate(zip(chain, chain[1:])):
        way = (b - a).normalized()
        axis = (0, 0, 1) if i % 2 == 0 else Vector((-way.y, way.x, 0.35))
        kit.torus(p, GOLD, (a + b) / 2, 0.0058, 0.0019, axis=axis, n=6, m=4)


@piece("Medallion01")
def medallion():
    """Medallion in a case, 0.18 x 0.16 x 0.16 open. Leaf tray 0.18 x 0.12 x 0.042 with a cushion; sun disc r 0.035 leaning 10 degrees,
    a chain of rings beside it; lid hinged along the back edge, standing open 100 degrees."""
    p = kit.Prop("AD_NordicMedallion_01")
    _case_base(p)
    _sun_disc(p)
    pin = HINGE_Y + 0.003
    with p.part("Lid", pivot=(0.0, pin, RIM_Z), kind="hinge", axis="x", limit=LID_OPEN, rest=LID_OPEN):
        _lid(p)
        kit.chip(p, GOLD, (-0.012, HINGE_Y - 0.004, RIM_Z + 0.001), (0.012, pin, RIM_Z + 0.006), 0.0012, plane="x")
        kit.disc(p, GOLD, (0.0, pin, RIM_Z), 0.003 + kit.SEAT, 0.03 + 2 * kit.SEAT, axis=(1, 0, 0), n=12)
    kit.lamp(p, "Disc", (-0.012, -0.008, 0.045), COOL)
    return p


# ---- leaf gateway --------------------------------------------------------------------------------------------------------------------

SHEET_HALF = 0.555
SHEET_DROP = 2.8
# (inner x, inner z, outer x, outer z) of the right-hand leaf, from the floor to the tip
WING = ((0.575, 0.012, 0.72, 0.012), (0.57, 0.45, 1.02, 0.42), (0.57, 1.25, 1.29, 1.3), (0.57, 2.0, 1.25, 2.1),
        (0.48, 2.45, 0.99, 2.72), (0.3, 2.85, 0.58, 3.15), (0.035, 3.21, 0.05, 3.38))


# (height, thickness) of a great leaf: its belly is 0.35 deep where it is widest
BELLY = ((0.0, 0.1), (0.45, 0.22), (1.25, 0.31), (2.0, 0.27), (2.45, 0.2), (2.85, 0.13), (3.4, 0.05))


def _belly(z):
    """The thickness of a great leaf at height z."""
    for (z0, t0), (z1, t1) in zip(BELLY, BELLY[1:]):
        if z <= z1:
            return t0 + (t1 - t0) * max(z - z0, 0.0) / (z1 - z0)
    return BELLY[-1][1]


def _wing(p, side):
    """One great leaf of the gateway, its floor leaf and the two thin curves that brace it."""
    inner = kit.smooth_path([(side * a, 0.0, b) for a, b, _, _ in WING], 2)
    outer = kit.smooth_path([(side * c, 0.0, d) for _, _, c, d in WING], 2)
    leaf(p, list(zip(inner, outer)), (0, 1, 0), [_belly(point.z) for point in inner])
    flat_leaf(p, (side * 0.76, -0.35, 0.022), (side * 0.76, 0.35, 0.022), 0.3, 0.04)
    for end in (-1, 1):
        stem(p, GOLD, [(side * 0.76, end * 0.3, 0.03), (side * 0.8, end * 0.18, 0.3), (side * 0.93, end * 0.12, 0.85)], 0.026, 0.014)
        stone(p, (side * 0.93, end * 0.172, 1.2), 0.045, axis=(0, end, 0))


def _sill(p):
    """The threshold: two gold strips with the slot between them that the sheet drops into."""
    for low, high in ((-0.075, -0.005 + kit.SEAT), (0.005 - kit.SEAT, 0.075)):
        kit.chip(p, GOLD, (-0.68, low, 0.001), (0.68, high, 0.035), 0.012, plane="x")


@piece("Gate01")
def gate():
    """Leaf gateway, 2.60 x 0.70 x 3.40, opening 1.14 x 2.60. Two leaves leaning together from x +-0.57 to a gold clasp at z 3.28; floor
    leaves 0.7 long with braces; a drop of light r 0.1 under the clasp; a slotted sill the sheet of light drops into."""
    p = kit.Prop("AD_NordicGate_01")
    for side in (-1, 1):
        _wing(p, side)
    kit.ball(p, GOLD, (0, 0, 3.28), 0.085, n=12)
    kit.lib.rod(p, GOLD, (0, 0, 3.25), (0, 0, 3.05), 0.014, n=6)
    drop(p, (0.0, 0.0, 2.93), 0.1, n=12)
    _sill(p)
    with p.part("Field", pivot=(0.0, 0.0, 1.3), kind="slide", axis="z", limit=-SHEET_DROP):
        half = [(SHEET_HALF, 2.0), (0.46, 2.42), (0.3, 2.68), (0.14, 2.76)]
        outline = [(-SHEET_HALF, 0.004), (SHEET_HALF, 0.004)] + half + [(-x, z) for x, z in half[::-1]]
        kit.light_sheet(p, outline, 0.0)
    kit.lamp(p, "Drop", (0.0, -0.12, 2.9), COOL)
    p.emit("sound", "Hum", pos=(0.0, 0.0, 1.2), event="gate_hum", loop=True, loudness=0.3, when="on")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
