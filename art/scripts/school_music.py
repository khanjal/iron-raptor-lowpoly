"""The music room: keyboard, percussion, strings, brass, woodwind, stands, a choir riser and the conductor's podium.

Run:  blender --python art/scripts/school_music.py
Sizes are in docs/assets/briefs/school.md. Front is -Y, the floor is z = 0. Stringed instruments are drawn in their own
(across, along, out of the face) coordinates and placed by a Stage, so one outline serves the violin and the cello.

Piano_01         upright: 52 white and 36 black keys (A to C), KeyLid resting open, music rest, three pedals
PianoStool_01    round Seat that spins on its screw, three splayed legs
PianoBench_01    bench with a hinged Lid over a music box
MusicStand_01    folding tripod stand with a wire desk; _02 orchestra stand with a solid desk on a heavy base
DrumKit_01       bass drum, two rack toms, floor tom, snare, hi-hat, crash and ride cymbals, kick pedal
Timpani_01       copper kettle on a three-legged frame with tuning rods and a pedal
Xylophone_01     two rows of bars over resonators on a wheeled frame, two mallets
Triangle_01      steel triangle open at one corner, its cord and beater, lying flat
Tambourine_01    wooden hoop with slots and jingle pairs round a skin head, lying flat
Violin_01        lies on its back with the bow beside it; Cello_01 and Guitar_01 stand in floor stands
Trumpet_01, Trombone_01  stand bell down on their stands; Tuba_01 rests on a floor cradle; Recorder_01 lies flat
InstrumentCase_01  violin case resting open: a violin on red lining, a bow in the Lid, a front handle
ChoirRiser_01    three carpeted steps with a back rail; risers join edge to edge
Metronome_01     pyramid case, swinging Arm with its weight
ConductorStand_01  podium with a rail, a stand with a score and a baton
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes
import school_lib as school
from school_lib import Prop, block, kit, lib
from mathutils import Vector

GOLD, SILVER, DARK, BLACK, RUBBER = "gold", "metal_galv", "metal_dark", "black", "rubber"
IVORY, WHITE, PAPER, INK = "cream", "paint_white", "paper", "shadow"
WALNUT, OAK, PINE, MAPLE, AMBER = "wood_dark", "dark_brown", "wood_light", "leather_brown", "golden"
RED, BLUE, BURGUNDY, SKIN = "cloth_red", "truck_blue", "barn_red", "linen"
NAVY = "navy"
COPPER = "copper"
UP = Vector((0, 0, 1))

PIECES, piece = school.registry()


# ---- shared -------------------------------------------------------------------------------------------------------------------

class Stage:
    """A flat instrument's own space: `u` across, `v` along it, `w` out of its face; `scale` sizes u and v together."""

    def __init__(self, origin, up=(0, 0, 1), front=(0, -1, 0), scale=1.0):
        self.origin = Vector(origin)
        self.up = Vector(up).normalized()
        self.front = Vector(front).normalized()
        self.right = self.up.cross(self.front)
        self.scale = scale

    def at(self, u, v, w=0.0):
        return self.origin + self.right * (u * self.scale) + self.up * (v * self.scale) + self.front * w


def slab(p, colour, stage, outline, depth, bevel=0.0):
    """An outline [(u, v)] given depth from depth[0] to depth[1] on a stage."""
    w0, w1 = depth
    pts = lib.counter_clockwise(outline)
    levels = [(w0, pts), (w1, pts)]
    if bevel:
        small = lib.inset(pts, bevel)
        levels = [(w0, small), (w0 + bevel, pts), (w1 - bevel, pts), (w1, small)]
    lib.skin(p, colour, [[stage.at(u, v, w) for u, v in ring] for w, ring in levels])


def turned(p, colour, centre, normal, profile, n=12, wrap=False):
    """A solid of revolution round `normal` through `centre`: profile is [(along, radius)]; `wrap` closes it on itself."""
    axis = Vector(normal).normalized()
    ref = UP if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    side = axis.cross(ref).normalized()
    over = axis.cross(side)
    mid = Vector(centre)
    rings = [[mid + axis * t + (side * cos(2 * pi * k / n) + over * sin(2 * pi * k / n)) * r for k in range(n)] for t, r in profile]
    lib.skin(p, colour, rings, cap=not wrap, wrap=wrap)


def hoop(p, colour, centre, normal, radii, span, n=12):
    """A flat ring of square section: radii (inner, outer), span (low, high) along the normal."""
    inner, outer = radii
    low, high = span
    turned(p, colour, centre, normal, [(low, inner), (low, outer), (high, outer), (high, inner)], n=n, wrap=True)


def rod(p, colour, a, b, radius, n=6):
    lib.rod(p, colour, a, b, radius, n=n)


def pipe(p, colour, points, radius, bend=0.03, seg=3):
    """A continuous tube through `points` with round bends."""
    lib.sweep(p, colour, school.round_path(points, bend, seg), radius, n=8)


def tripod(p, colour, at, reach, height, radius=0.01):
    """Three splayed legs from a collar at `height` over `at`, rubber feet on the floor."""
    x, y = at
    for k in range(3):
        a = radians(90 + 120 * k)
        foot = Vector((x + reach * cos(a), y + reach * sin(a), 0.012))
        rod(p, colour, (x, y, height), foot, radius)
        block(p, RUBBER, (foot.x - radius * 1.5, foot.y - radius * 1.5, 0.0), (foot.x + radius * 1.5, foot.y + radius * 1.5, 0.024))
    lib.lathe(p, DARK, [(height - 0.02, radius * 1.8), (height + 0.02, radius * 1.8)], centre=at, n=8)


# ---- keyboard -----------------------------------------------------------------------------------------------------------------

WHITE_W = 0.0235
KEY_Z = 0.70
KEY_FRONT, KEY_BACK = -0.295, -0.150


def _keys(p):
    """52 white keys from A and the black keys between them: groups of 2 and 3."""
    names = [("ABCDEFG")[k % 7] for k in range(52)]
    left = -26 * WHITE_W
    block(p, WALNUT, (-0.6, -0.245, 0.646), (0.6, -0.2, KEY_Z - 0.021))                          # balance rail the keys rest on
    for k, name in enumerate(names):
        x = left + k * WHITE_W
        block(p, IVORY, (x + 0.0007, KEY_FRONT, KEY_Z - 0.022), (x + WHITE_W - 0.0007, KEY_BACK + 0.01, KEY_Z))
        if name in "ACDFG" and k < 51:
            p.box(BLACK, (x + WHITE_W, -0.195, KEY_Z + 0.004), (0.013, 0.09, 0.014), taper=0.8)


def _piano_case(p):
    half = 0.75
    # the two cheeks: one outline seen from the side, with the keyboard shelf standing forward
    side = [(-0.14, 0.0), (0.28, 0.0), (0.28, 1.19), (-0.06, 1.19), (-0.06, 0.80), (-0.31, 0.74), (-0.31, 0.62), (-0.14, 0.60)]
    for s in (-1, 1):
        lib.prism(p, WALNUT, side, *sorted((s * (half - 0.06), s * half)), bevel=0.008, plane="x")
    inner = half - 0.055
    block(p, WALNUT, (-half - 0.012, -0.09, 1.185), (half + 0.012, 0.31, 1.22), cut=0.008)      # top
    block(p, WALNUT, (-inner, 0.24, 0.04), (inner, 0.265, 1.19))                                 # back
    block(p, OAK, (-inner, -0.115, 0.06), (inner, -0.095, 0.60))                                 # lower front panel
    block(p, WALNUT, (-inner, -0.135, 0.0), (inner, 0.25, 0.075))                                # plinth
    block(p, WALNUT, (-inner, -0.30, 0.60), (inner, -0.10, 0.65))                                # keybed
    block(p, OAK, (-inner, -0.305, 0.64), (inner, -0.298, 0.69))                                 # key slip
    block(p, OAK, (-inner - 0.001, -0.052, 0.66), (inner + 0.001, -0.03, 1.19))                                  # upper front panel
    block(p, WALNUT, (-inner + 0.001, -0.12, 0.645), (inner - 0.001, -0.04, 0.70))                               # behind the keys
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.6108, s * (inner + 0.002)))     # against the outermost key, under the lid's end, up to its lip
        block(p, WALNUT, (x0, -0.3058, 0.648), (x1, -0.119, 0.7217))                             # end blocks
    for x in (-0.44, 0.0, 0.44):
        lib.frame(p, WALNUT, kit.rrect(x - 0.18, x + 0.18, 0.14, 0.52, 0.02, seg=1),
                  kit.rrect(x - 0.155, x + 0.155, 0.165, 0.495, 0.012, seg=1), -0.122, -0.11, plane="y")


def _piano_front(p):
    # music rest: a ledge with a sheet standing on it
    block(p, WALNUT, (-0.36, -0.088, 0.925), (0.36, -0.046, 0.947), cut=0.005)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.002, s * 0.21))
        marks = [(INK, school.line((x0 + 0.02, z), (x1 - 0.02, z), 0.006)) for z in (0.98, 1.02, 1.06, 1.10)]
        kit.painted(p, PAPER, [(x0, 0.945), (x1, 0.945), (x1, 1.13), (x0, 1.13)], marks,
                    lambda u, v: (u, -0.062, v), (0, -1, 0), depth=(0, 0.012, 0))
    for x in (-0.075, 0.0, 0.075):
        rod(p, GOLD, (x, -0.12, 0.10), (x, -0.20, 0.075), 0.011)
        block(p, GOLD, (x - 0.017, -0.235, 0.062), (x + 0.017, -0.19, 0.078), cut=0.006)
    block(p, DARK, (-0.11, -0.125, 0.08), (0.11, -0.11, 0.125))


@piece("Piano01")
def piano():
    p = Prop("SL_Piano_01")
    _piano_case(p)
    _keys(p)
    _piano_front(p)
    hinge_y, hinge_z = -0.122, 0.732
    for x in (-0.45, 0.45):
        kit.disc(p, GOLD, (x, hinge_y, hinge_z - 0.002), 0.007, 0.10, n=8, axis="x")
        block(p, GOLD, (x - 0.045, hinge_y - 0.003, 0.695), (x + 0.045, hinge_y + 0.004, hinge_z - 0.003))
    with p.part("KeyLid", pivot=(0, hinge_y, hinge_z), axis="x", limit=-105, rest=-105):
        lid = [(-0.314, 0.686), (-0.306, 0.686), (-0.306, 0.722), (-0.120, 0.722), (-0.118, 0.740), (-0.290, 0.740), (-0.314, 0.728)]
        lib.prism(p, OAK, lid, -0.617, 0.617, bevel=0.003, plane="x")
    return p


@piece("PianoStool01")
def piano_stool():
    p = Prop("SL_PianoStool_01")
    for k in range(3):
        a = radians(90 + 120 * k)
        out = Vector((cos(a), sin(a), 0))
        pipe(p, WALNUT, [(0, 0, 0.30), out * 0.11 + Vector((0, 0, 0.26)), out * 0.21 + Vector((0, 0, 0.02))], 0.022, bend=0.08)
        school.glide(p, out.x * 0.21, out.y * 0.21, 0.03, 0.026, GOLD)
    lib.lathe(p, WALNUT, [(0.20, 0.02), (0.23, 0.045), (0.34, 0.035), (0.38, 0.055), (0.40, 0.055)], n=10)
    with p.part("Seat", pivot=(0, 0, 0.40), kind="spin", axis="z", limit=360):
        lib.lathe(p, SILVER, [(0.36, 0.016), (0.46, 0.016)], n=8)
        for z in (0.405, 0.423, 0.441):
            lib.lathe(p, DARK, [(z, 0.02), (z + 0.006, 0.02)], n=8)
        lib.lathe(p, WALNUT, [(0.455, 0.13), (0.465, 0.17), (0.49, 0.17)], n=14)
        lib.lathe(p, BURGUNDY, [(0.487, 0.162), (0.51, 0.162), (0.527, 0.125), (0.531, 0.05)], n=14)
    return p


@piece("PianoBench01")
def piano_bench():
    p = Prop("SL_PianoBench_01")
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(WALNUT, (sx * 0.32, sy * 0.13, 0.19), (0.045, 0.045, 0.38), taper=1.35)
            school.glide(p, sx * 0.32, sy * 0.13, 0.02, 0.012)
    outer = kit.rrect(-0.37, 0.37, -0.175, 0.175, 0.012, seg=1)
    lib.frame(p, WALNUT, outer, lib.inset(outer, 0.022), 0.34, 0.46, bevel=0.004)
    block(p, PINE, (-0.355, -0.16, 0.352), (0.355, 0.16, 0.366))
    for k, (colour, dx) in enumerate(((PAPER, -0.06), (BLUE, 0.04), (PAPER, -0.02))):
        block(p, colour, (dx - 0.12, -0.11 + 0.004 * k, 0.365 + k * 0.012), (dx + 0.12, 0.11 + 0.004 * k, 0.378 + k * 0.012))
    for x in (-0.25, 0.25):
        kit.disc(p, GOLD, (x, 0.176, 0.462), 0.007, 0.07, n=8, axis="x")
    with p.part("Lid", pivot=(0, 0.176, 0.462), axis="x", limit=-95):
        block(p, WALNUT, (-0.375, -0.18, 0.461), (0.375, 0.170, 0.48), cut=0.006)
        block(p, BLACK, (-0.35, -0.158, 0.478), (0.35, 0.148, 0.51), cut=0.022)
    return p


# ---- stands -------------------------------------------------------------------------------------------------------------------

def _sheets(p, stage, width=0.19, height=0.27, w=0.0):
    """Two facing pages of music: staves and notes."""
    for s in (-1, 1):
        u0, u1 = sorted((s * 0.003, s * width))
        marks = []
        for k in range(4):
            v = height * (0.2 + 0.19 * k)
            marks.append((INK, school.line((u0 + 0.022, v), (u1 - 0.022, v), 0.007)))
            marks += [(INK, school.dot(u0 + 0.04 + 0.033 * j, v + (0.008 if (j + k) % 3 else -0.008), 0.008, n=5)) for j in range(4)]
        kit.painted(p, PAPER, [(u0, 0.0), (u1, 0.0), (u1, height), (u0, height)], marks,
                    lambda u, v: stage.at(u, v, w), stage.front, depth=-stage.front * 0.004)


@piece("MusicStand01")
def folding_stand():
    p = Prop("SL_MusicStand_01")
    tripod(p, DARK, (0, 0), 0.30, 0.30, 0.009)
    rod(p, SILVER, (0, 0, 0.285), (0, 0, 0.75), 0.014, n=8)
    rod(p, SILVER, (0, 0, 0.73), (0, 0, 1.07), 0.009)
    lib.lathe(p, DARK, [(0.735, 0.022), (0.765, 0.022)], n=8)
    stage = Stage((0, -0.03, 1.02), up=(0, 0.34, 0.94), front=(0, -0.94, 0.34))
    for v in (0.0, 0.16, 0.30):
        rod(p, DARK, stage.at(-0.22, v, -0.006), stage.at(0.22, v, -0.006), 0.007)
    for u in (-0.22, -0.08, 0.08, 0.22):
        rod(p, DARK, stage.at(u, 0.0, -0.006), stage.at(u * 0.92, 0.30, -0.006), 0.006)
    slab(p, DARK, stage, [(-0.23, -0.016), (0.23, -0.016), (0.23, 0.0), (-0.23, 0.0)], (-0.012, 0.038), 0.003)
    rod(p, DARK, (0, 0, 1.06), stage.at(0, 0.09, -0.01), 0.012)
    _sheets(p, stage, w=0.004)
    return p


@piece("MusicStand02")
def orchestra_stand():
    p = Prop("SL_MusicStand_02")
    lib.lathe(p, DARK, [(0.0, 0.20), (0.02, 0.20), (0.04, 0.05)], n=14)
    lib.lathe(p, SILVER, [(0.03, 0.02), (0.68, 0.02)], n=10)
    lib.lathe(p, BLACK, [(0.66, 0.028), (0.71, 0.028)], n=10)
    rod(p, SILVER, (0, 0, 0.69), (0, 0, 1.02), 0.013, n=8)
    stage = Stage((0, -0.02, 0.98), up=(0, 0.3, 0.954), front=(0, -0.954, 0.3))
    desk = [(-0.25, 0.0), (0.25, 0.0), (0.25, 0.30), (0.18, 0.34), (-0.18, 0.34), (-0.25, 0.30)]
    slab(p, BLACK, stage, desk, (-0.016, -0.001), 0.004)
    slab(p, BLACK, stage, [(-0.25, -0.02), (0.25, -0.02), (0.25, 0.004), (-0.25, 0.004)], (-0.012, 0.055), 0.004)
    rod(p, DARK, (0, 0, 1.01), stage.at(0, 0.08, -0.012), 0.016)
    _sheets(p, stage, width=0.215, height=0.28, w=0.004)
    return p


# ---- percussion ---------------------------------------------------------------------------------------------------------------

def _drum(p, shell, centre, normal, radius, depth, lugs=5, n=12):
    """Shell with a head at each end set just inside its hoop, hoops and lugs."""
    axis = Vector(normal).normalized()
    half = depth / 2
    side = axis.cross(UP if abs(axis.z) < 0.9 else Vector((1, 0, 0))).normalized()
    over = axis.cross(side)
    mid = Vector(centre)
    rings = [[mid + axis * t + (side * cos(2 * pi * k / n) + over * sin(2 * pi * k / n)) * r for k in range(n)]
             for t, r in ((-half - 0.003, radius - 0.01), (-half, radius), (half, radius), (half + 0.003, radius - 0.01))]
    kit.skin(p, rings, [SKIN, shell, SKIN, SKIN, SKIN])
    for s in (-1, 1):
        turned(p, SILVER, centre, axis * s, [(half - 0.014, radius - 0.002), (half - 0.003, radius + 0.011),
                                             (half + 0.008, radius - 0.008)], n=n, wrap=True)
    for k in range(lugs):
        a = 2 * pi * (k + 0.5) / lugs
        out = (side * cos(a) + over * sin(a)) * (radius + 0.004)
        rod(p, SILVER, mid + out - axis * (half - 0.008), mid + out + axis * (half - 0.008), 0.006, n=4)


def _cymbal(p, centre, radius, lean=(0, 0, 1)):
    turned(p, GOLD, centre, lean, [(-0.004, radius), (0.028, radius * 0.18), (0.022, radius * 0.17), (-0.007, radius)], n=12)


def _cymbal_stand(p, at, height, radius, lean):
    tripod(p, DARK, at, 0.22, 0.30, 0.008)
    rod(p, SILVER, (*at, 0.285), (*at, height + 0.05), 0.009)
    _cymbal(p, (*at, height), radius, lean)


def _kick(p):
    _drum(p, RED, (0.0, 0.0, 0.29), (0, 1, 0), 0.275, 0.38, lugs=6, n=14)
    hoop(p, BLACK, (0, -0.194, 0.29), (0, -1, 0), (0.10, 0.115), (-0.004, 0.003), n=12)
    for s in (-1, 1):
        rod(p, SILVER, (s * 0.22, -0.12, 0.15), (s * 0.36, -0.17, 0.014), 0.011)
        school.glide(p, s * 0.36, -0.17, 0.018, 0.024)
    block(p, DARK, (-0.05, 0.19, 0.0), (0.05, 0.40, 0.022), cut=0.006)          # kick pedal
    rod(p, SILVER, (0, 0.235, 0.01), (0, 0.215, 0.24), 0.007)
    turned(p, WHITE, (0, 0.212, 0.25), (0, 1, 0), [(-0.02, 0.028), (0.02, 0.028)], n=8)


def _rack_toms(p):
    for s, radius, depth in ((-1, 0.125, 0.18), (1, 0.14, 0.20)):
        centre = Vector((s * 0.17, -0.01, 0.71))
        _drum(p, RED, centre, (0, 0.34, 0.94), radius, depth, lugs=4, n=10)
        rod(p, SILVER, (0, 0.0, 0.66), centre + Vector((-s * (radius - 0.02), 0, -0.02)), 0.012)
    rod(p, SILVER, (0, 0.0, 0.55), (0, 0.0, 0.67), 0.016)


@piece("DrumKit01")
def drum_kit():
    p = Prop("SL_DrumKit_01")
    _kick(p)
    _rack_toms(p)
    _drum(p, RED, (-0.52, 0.22, 0.45), (0, 0, 1), 0.20, 0.34, lugs=6)                  # floor tom
    for k in range(3):
        a = radians(60 + 120 * k)
        foot = (-0.52 + 0.245 * cos(a), 0.22 + 0.245 * sin(a), 0.012)
        rod(p, SILVER, (-0.52 + 0.203 * cos(a), 0.22 + 0.203 * sin(a), 0.45), foot, 0.008)
        school.glide(p, foot[0], foot[1], 0.014, 0.022)
    tripod(p, DARK, (0.36, 0.34), 0.20, 0.30, 0.009)                                  # snare
    rod(p, SILVER, (0.36, 0.34, 0.285), (0.36, 0.34, 0.55), 0.011)
    _drum(p, SILVER, (0.36, 0.34, 0.60), (0, 0.1, 1), 0.17, 0.13, lugs=6)
    _cymbal_stand(p, (0.66, 0.20), 0.82, 0.17, (0, 0, 1))                             # hi-hat
    _cymbal(p, (0.66, 0.20, 0.795), 0.17, (0, 0, -1))
    _cymbal_stand(p, (-0.56, -0.22), 1.18, 0.22, (-0.1, 0.22, 0.97))                  # crash
    _cymbal_stand(p, (0.55, -0.20), 1.02, 0.25, (0.14, 0.2, 0.97))                    # ride
    return p


@piece("Timpani01")
def timpani():
    p = Prop("SL_Timpani_01")
    lib.lathe(p, COPPER, [(0.33, 0.06), (0.37, 0.19), (0.46, 0.29), (0.60, 0.34), (0.80, 0.355)], n=18)
    lib.lathe(p, SKIN, [(0.795, 0.348), (0.812, 0.345)], n=18)
    hoop(p, SILVER, (0, 0, 0.81), (0, 0, 1), (0.338, 0.375), (-0.018, 0.012), n=18)
    for k in range(6):
        a = radians(30 + 60 * k)
        c, s = cos(a), sin(a)
        rod(p, SILVER, (0.366 * c, 0.366 * s, 0.825), (0.362 * c, 0.362 * s, 0.70), 0.007)
        rod(p, DARK, (0.362 * c, 0.362 * s, 0.71), (0.335 * c, 0.335 * s, 0.66), 0.012)
        rod(p, SILVER, (0.366 * c + 0.022 * s, 0.366 * s - 0.022 * c, 0.828),
            (0.366 * c - 0.022 * s, 0.366 * s + 0.022 * c, 0.828), 0.006)
    for k in range(3):
        a = radians(90 + 120 * k)
        c, s = cos(a), sin(a)
        pipe(p, DARK, [(0.30 * c, 0.30 * s, 0.50), (0.37 * c, 0.37 * s, 0.30), (0.40 * c, 0.40 * s, 0.03)], 0.018, bend=0.1)
        school.glide(p, 0.40 * c, 0.40 * s, 0.035, 0.035)
        rod(p, DARK, (0, 0, 0.11), (0.385 * c, 0.385 * s, 0.11), 0.016)
    lib.lathe(p, DARK, [(0.085, 0.09), (0.34, 0.035)], n=10)
    rod(p, DARK, (0, -0.02, 0.09), (0, -0.33, 0.05), 0.016)
    block(p, SILVER, (-0.055, -0.45, 0.035), (0.055, -0.31, 0.06), cut=0.01)
    block(p, RUBBER, (-0.04, -0.43, 0.058), (0.04, -0.33, 0.068))
    block(p, RUBBER, (-0.03, -0.44, 0.0), (0.03, -0.41, 0.038))
    return p


def _bar_row(p, keys, row_y, top_z, colour):
    """Bars at (x, length) across the frame, each with a resonator under it that shortens with the pitch."""
    for x, length in keys:
        block(p, colour, (x - 0.026, row_y - length / 2, top_z - 0.022), (x + 0.026, row_y + length / 2, top_z))
        lib.lathe(p, SILVER, [(top_z - 0.02 - length * 0.9, 0.019), (top_z - 0.018, 0.019)], centre=(x, row_y), n=6)
    for s in (-1, 1):
        ends = [(x, row_y + s * length * 0.28, top_z) for x, length in (keys[0], keys[-1])]
        rod(p, BLACK, *ends, 0.003, n=4)


def _xylo_keys():
    """(naturals, accidentals) as (x, length): 15 naturals from C with the sharps in groups of 2 and 3, evenly shorter."""
    pitch, naturals, sharps = 0.072, [], []
    for k in range(15):
        x = (k - 7) * pitch
        naturals.append((x, 0.36 - 0.011 * k))
        if k % 7 in (0, 1, 3, 4, 5) and k < 14:
            sharps.append((x + pitch / 2, 0.29 - 0.009 * k))
    return naturals, sharps


def _xylo_frame(p):
    ends = (-0.60, 0.60)
    for side in (-1, 1):
        # a rail under each end of each row, converging with the bars
        rod(p, OAK, (ends[0], -0.13 + side * 0.101, 0.766), (ends[1], -0.13 + side * 0.062, 0.766), 0.017, n=4)
        rod(p, OAK, (ends[0], 0.17 + side * 0.081, 0.811), (ends[1], 0.17 + side * 0.050, 0.811), 0.017, n=4)
    for x, reach in ((ends[0], 0.27), (ends[1], 0.23)):
        block(p, WALNUT, (x - 0.025, -reach, 0.70), (x + 0.025, reach + 0.02, 0.755), cut=0.008)
        block(p, WALNUT, (x - 0.02, 0.06, 0.745), (x + 0.02, 0.26, 0.80))
        for y in (-reach + 0.03, reach - 0.01):
            rod(p, DARK, (x, y, 0.72), (x, y, 0.09), 0.017)
            rod(p, RUBBER, (x - 0.016, y, 0.037), (x + 0.016, y, 0.037), 0.04, n=8)
            block(p, SILVER, (x - 0.022, y - 0.012, 0.038), (x + 0.022, y + 0.012, 0.10))
        rod(p, DARK, (x, -reach + 0.03, 0.22), (x, reach - 0.01, 0.22), 0.012)
    rod(p, DARK, (ends[0], 0.0, 0.22), (ends[1], 0.0, 0.22), 0.012)


@piece("Xylophone01")
def xylophone():
    p = Prop("SL_Xylophone_01")
    naturals, sharps = _xylo_keys()
    _bar_row(p, naturals, -0.13, 0.80, MAPLE)
    _bar_row(p, sharps, 0.17, 0.845, BURGUNDY)
    _xylo_frame(p)
    for dx, colour in ((-0.05, BLUE), (0.06, RED)):
        rod(p, PINE, (dx - 0.01, -0.24, 0.812), (dx + 0.09, 0.02, 0.806), 0.006)
        lib.lathe(p, colour, [(0.797, 0.012), (0.808, 0.024), (0.828, 0.024), (0.838, 0.012)], centre=(dx - 0.01, -0.24), n=8)
    return p


@piece("Triangle01")
def triangle():
    p = Prop("SL_Triangle_01")
    z, r = 0.009, 0.009
    pipe(p, SILVER, [(0.050, -0.070, z), (0.110, -0.070, z), (0.0, 0.120, z), (-0.110, -0.070, z), (0.012, -0.070, z)], r, bend=0.022)
    loop = [(0.0, 0.110, z), (-0.03, 0.17, 0.004), (0.0, 0.205, 0.004), (0.03, 0.17, 0.004)]
    lib.sweep(p, RED, loop, 0.004, n=5, closed=True)
    rod(p, SILVER, (0.150, -0.085, 0.006), (0.130, 0.095, 0.006), 0.0065, n=8)
    rod(p, BLACK, (0.1315, 0.0815, 0.009), (0.124, 0.149, 0.009), 0.0095, n=8)
    return p


def _post(p, angle, radius):
    """The wood between two slots: a curved block from hoop to hoop, its faces just inside the hoops' own."""
    half = radians(7.5)
    edge = cos(half)                                    # the hoops have 24 sides: halfway along one is nearer the middle
    spots = [(angle - half, edge), (angle, 1.0), (angle + half, edge)]
    outline = [(cos(a) * (radius - 0.0006) * f, sin(a) * (radius - 0.0006) * f) for a, f in spots]
    outline += [(cos(a) * (radius - 0.0134) * f, sin(a) * (radius - 0.0134) * f) for a, f in reversed(spots)]
    lib.prism(p, PINE, outline, 0.014, 0.044)


@piece("Tambourine01")
def tambourine():
    p = Prop("SL_Tambourine_01")
    radius, count = 0.135, 12
    for span in ((0.0, 0.015), (0.043, 0.058)):
        hoop(p, PINE, (0, 0, 0), UP, (radius - 0.014, radius), span, n=24)
    turned(p, SKIN, (0, 0, 0), UP, [(0.047, radius - 0.01), (0.053, radius - 0.01)], n=24)
    for k in range(count):
        a = 2 * pi * k / count
        c, s = cos(a), sin(a)
        mid = Vector(((radius - 0.007) * c, (radius - 0.007) * s, 0))
        if k % 2:
            # an open slot: a pin through it carries two jingles
            rod(p, DARK, mid + Vector((0, 0, 0.012)), mid + Vector((0, 0, 0.046)), 0.003, n=4)
            for z in (0.022, 0.034):
                turned(p, GOLD, mid + Vector((0, 0, z)), (c * 0.12, s * 0.12, 1), [(-0.002, 0.028), (0.004, 0.002), (0.001, 0.027)], n=10)
        else:
            _post(p, a, radius)
    return p


# ---- strings ------------------------------------------------------------------------------------------------------------------

# the right half of the violin's outline from the bottom to the top (metres): lower bout, corner, waist, corner, upper bout
VIOLIN = ((0.048, 0.004), (0.085, 0.025), (0.103, 0.062), (0.102, 0.100), (0.084, 0.134), (0.082, 0.146), (0.059, 0.148),
          (0.053, 0.172), (0.055, 0.196), (0.066, 0.213), (0.081, 0.218), (0.073, 0.232), (0.084, 0.262), (0.083, 0.297),
          (0.069, 0.331), (0.042, 0.350))
GUITAR = ((0.095, 0.008), (0.155, 0.045), (0.184, 0.11), (0.178, 0.18), (0.135, 0.25), (0.120, 0.29), (0.128, 0.33),
          (0.143, 0.38), (0.136, 0.44), (0.102, 0.485), (0.050, 0.498))


def _outline(half, top):
    return [(0.0, 0.0), *half, (0.0, top), *[(-u, v) for u, v in reversed(half)]]


def _scroll(p, st, v, w, size):
    """The curl at the end of a violin's pegbox."""
    pts = []
    for k in range(17):
        a = -pi / 2 + k * pi / 6
        r = size * (1 - k / 21)
        pts.append(st.at(0, v + r * cos(a) / st.scale, w - size * 0.9 - r * sin(a)))
    lib.sweep(p, WALNUT, pts, 0.008 * st.scale ** 0.6, n=6)


def _f_hole(p, st, s, top):
    """A slim f-shaped opening in the belly."""
    pts = [(s * 0.030, 0.118), (s * 0.038, 0.124), (s * 0.036, 0.140), (s * 0.030, 0.165), (s * 0.027, 0.185), (s * 0.033, 0.192)]
    lib.sweep(p, BLACK, [st.at(u, v, top - 0.0012 * st.scale) for u, v in pts], 0.0025 * st.scale, n=6)


def _taper(p, colour, st, ends):
    """A bar of rectangular section from one end to the other: ends are (v, half width, w low, w high)."""
    rings = [[st.at(-h, v, low), st.at(h, v, low), st.at(h, v, high), st.at(-h, v, high)] for v, h, low, high in ends]
    lib.skin(p, colour, rings)


def _bowed(p, st, depth, body):
    """A violin or a cello on a stage: its back at w = 0. `depth` is the body's thickness."""
    outline = _outline(VIOLIN, 0.356)
    k = st.scale
    plate = 0.006 * k
    slab(p, body, st, outline, (0.0, plate), 0.002 * k)
    slab(p, MAPLE, st, lib.inset(outline, 0.005), (plate - 0.001, depth - plate + 0.001))
    slab(p, body, st, outline, (depth - plate, depth), 0.003 * k)
    for s in (-1, 1):
        _f_hole(p, st, s, depth)
    # neck, fingerboard, pegbox and scroll
    slab(p, body, st, [(-0.012, 0.345), (0.012, 0.345), (0.009, 0.478), (-0.009, 0.478)],
         (depth - 0.016 * k, depth + 0.006 * k), 0.003)
    nut_w, lift = depth + 0.015 * k, depth + 0.022 * k
    _taper(p, BLACK, st, [(0.215, 0.022, lift - 0.006 * k, lift), (0.478, 0.012, nut_w - 0.006 * k, nut_w)])
    slab(p, body, st, [(-0.011, 0.473), (0.011, 0.473), (0.008, 0.540), (-0.008, 0.540)],
         (depth - 0.014 * k, depth + 0.009 * k), 0.002)
    for j, v in enumerate((0.490, 0.502, 0.515, 0.527)):
        s = 1 if j % 2 else -1
        rod(p, BLACK, st.at(-s * 0.010, v, depth), st.at(s * 0.030, v, depth), 0.0035 * k ** 0.7)
        rod(p, BLACK, st.at(s * 0.027, v, depth), st.at(s * 0.038, v, depth), 0.007 * k ** 0.7)
    _scroll(p, st, 0.548, depth, 0.018 * k)
    _bowed_fittings(p, st, depth, nut_w)


def _bowed_fittings(p, st, top, nut_w):
    """Bridge, tailpiece, end button and the four strings."""
    k = st.scale
    bridge_w = top + 0.034 * k
    lib.skin(p, PINE, [[st.at(-0.024, v, top - 0.002), st.at(0.024, v, top - 0.002), st.at(0.017, v, bridge_w),
                        st.at(-0.017, v, bridge_w)] for v in (0.151, 0.157)])
    tail_w = top + 0.016 * k
    _taper(p, BLACK, st, [(0.030, 0.008, top - 0.002, tail_w - 0.004 * k), (0.105, 0.020, tail_w - 0.006 * k, tail_w)])
    rod(p, BLACK, st.at(0, -0.004, top - 0.008 * k), st.at(0, 0.035, top + 0.006 * k), 0.006 * k ** 0.7)
    for j in range(4):
        x = j - 1.5
        peg = st.at(x * 0.003, 0.490 + 0.012 * j, top + 0.008 * k)
        lib.sweep(p, SILVER, [st.at(x * 0.008, 0.102, tail_w), st.at(x * 0.0085, 0.154, bridge_w + 0.001 * k),
                              st.at(x * 0.0055, 0.477, nut_w + 0.001 * k), peg], 0.0011 * k ** 0.6, n=3)


def _bow(p, a, b, size=1.0):
    """A bow from its frog at `a` to its tip at `b`: stick, hair beside it, frog and tip joining them."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    over = way.cross(UP).normalized()
    if over.length < 0.5:
        over = Vector((1, 0, 0))
    gap = over * 0.016 * size
    mid = a.lerp(b, 0.5) + gap * 0.55
    lib.sweep(p, BURGUNDY, [a + gap, mid, b + gap], 0.0045 * size, n=6)
    rod(p, IVORY, a + way * 0.03, b - way * 0.004, 0.0035 * size, n=4)
    rod(p, BLACK, a + way * 0.035 - over * 0.004, a + way * 0.035 + gap * 1.15, 0.009 * size, n=4)
    rod(p, IVORY, b - way * 0.004 - over * 0.003, b - way * 0.004 + gap * 1.1, 0.006 * size, n=4)
    rod(p, SILVER, a + gap, a + gap - way * 0.022, 0.0065 * size)


@piece("Violin01")
def violin():
    p = Prop("SL_Violin_01")
    st = Stage((0, -0.30, 0.0), up=(0, 1, 0), front=(0, 0, 1))
    _bowed(p, st, 0.048, AMBER)
    _bow(p, (0.165, -0.30, 0.0064), (0.165, 0.38, 0.0064))
    return p


def _floor_stand(p, st, depth, rest, neck):
    """A floor stand behind an upright instrument: a tripod post, two padded arms under its bottom and a yoke round the neck.
    `rest` is (u, v) on the bottom's edge and `neck` is (v, half width), in stage units."""
    back = st.at(0, rest[1], -0.09)
    tripod(p, DARK, (back.x, back.y), 0.28, 0.07, 0.012)
    neck_v, neck_half = neck
    top = st.at(0, neck_v, -0.075)
    rod(p, DARK, (back.x, back.y, 0.06), top, 0.014, n=8)
    for s in (-1, 1):
        under = st.at(s * rest[0], rest[1], 0.0)
        under.z -= 0.018
        tip = under + st.front * (depth + 0.035)
        pipe(p, DARK, [(back.x, back.y, under.z - 0.02), under - st.front * 0.02, tip, tip + Vector((0, 0, 0.05))], 0.012, bend=0.025)
        rod(p, RUBBER, under, under + st.front * depth, 0.018, n=8)
        yoke = [top, st.at(s * neck_half, neck_v, -0.05), st.at(s * neck_half, neck_v, depth * 0.9)]
        pipe(p, RUBBER, yoke, 0.011, bend=0.02)


@piece("Cello01")
def cello():
    p = Prop("SL_Cello_01")
    st = Stage((0, 0, 0.20), up=(0, 0.10, 0.995), front=(0, -0.995, 0.10), scale=2.14)
    _bowed(p, st, 0.12, MAPLE)
    foot = st.at(0, 0.006, 0.05)
    rod(p, SILVER, foot, (0, foot.y - 0.03, 0.002), 0.008)
    _floor_stand(p, st, 0.12, (0.05, 0.006), (0.415, 0.0145))
    return p


def _frets(p, st, nut, board_w):
    """Frets by the real rule: each a 17.8th of the rest of the string nearer."""
    bridge, v = 0.165, nut
    for _ in range(12):
        v -= (v - bridge) / 17.8
        rod(p, SILVER, st.at(-0.027, v, board_w), st.at(0.027, v, board_w), 0.0018, n=4)


def _guitar_body(p, st, depth):
    outline = _outline(GUITAR, 0.50)
    inner = lib.inset(outline, 0.007)
    slab(p, WALNUT, st, outline, (0.0, 0.007), 0.002)
    lib.skin(p, WALNUT, [[st.at(u, v, w) for u, v in ring] for w, ring in
                         ((0.006, outline), (depth - 0.005, outline), (depth - 0.005, inner), (0.006, inner))], cap=False, wrap=True)
    hole = school.dot(0.0, 0.315, 0.048, n=14)
    rose = school.dot(0.0, 0.315, 0.062, n=14)
    guard = [(0.05, 0.19), (0.11, 0.21), (0.115, 0.27), (0.07, 0.29), (0.062, 0.25)]
    kit.painted(p, PINE, outline, [(OAK, rose), (BLACK, guard), (None, hole)], lambda u, v: st.at(u, v, depth), st.front,
                depth=-st.front * 0.006)


def _guitar_strings(p, st, depth):
    """Six strings from the bridge over saddle and nut to their pegs, three a side."""
    for j in range(6):
        x = j - 2.5
        s = -1 if j < 3 else 1
        v = 0.84 + 0.04 * (j % 3 if j < 3 else 5 - j)
        post = st.at(s * 0.022, v, depth + 0.012)
        lib.sweep(p, SILVER, [st.at(x * 0.0115, 0.155, depth + 0.011), st.at(x * 0.0115, 0.166, depth + 0.020),
                              st.at(x * 0.0075, 0.787, depth + 0.019), post], 0.001, n=3)
        rod(p, SILVER, st.at(s * 0.022, v, depth - 0.003), post, 0.0045)
        rod(p, SILVER, st.at(s * 0.036, v, depth - 0.010), st.at(s * 0.058, v, depth - 0.010), 0.005)
        rod(p, IVORY, st.at(s * 0.054, v, depth - 0.010), st.at(s * 0.068, v, depth - 0.010), 0.010, n=4)


@piece("Guitar01")
def guitar():
    p = Prop("SL_Guitar_01")
    st = Stage((0, 0, 0.14), up=(0, 0.17, 0.985), front=(0, -0.985, 0.17))
    depth = 0.10
    _guitar_body(p, st, depth)
    slab(p, WALNUT, st, [(-0.028, 0.48), (0.028, 0.48), (0.022, 0.79), (-0.022, 0.79)], (0.07, depth + 0.006), 0.004)
    slab(p, BLACK, st, [(-0.030, 0.37), (0.030, 0.37), (0.023, 0.79), (-0.023, 0.79)], (depth + 0.004, depth + 0.012))
    _frets(p, st, 0.785, depth + 0.012)
    slab(p, WALNUT, st, [(-0.024, 0.785), (0.024, 0.785), (0.040, 0.82), (0.040, 0.95), (-0.040, 0.95), (-0.040, 0.82)],
         (depth - 0.020, depth), 0.004)
    slab(p, BLACK, st, [(-0.055, 0.148), (0.055, 0.148), (0.055, 0.178), (-0.055, 0.178)], (depth - 0.001, depth + 0.010), 0.003)
    slab(p, IVORY, st, [(-0.036, 0.163), (0.036, 0.163), (0.036, 0.169), (-0.036, 0.169)], (depth + 0.009, depth + 0.019))
    slab(p, IVORY, st, [(-0.024, 0.784), (0.024, 0.784), (0.024, 0.791), (-0.024, 0.791)], (depth + 0.004, depth + 0.018))
    _guitar_strings(p, st, depth)
    _floor_stand(p, st, depth, (0.07, 0.006), (0.71, 0.042))
    return p


# ---- brass and woodwind -------------------------------------------------------------------------------------------------------

def _bell(p, centre, normal, length, throat, mouth, n=16):
    """A hollow flared bell from its throat along `normal` to a rolled rim."""
    wall = 0.004
    shape = ((0.0, 0.0), (0.45, 0.10), (0.72, 0.28), (0.88, 0.55), (1.0, 1.0))
    outer = [(length * t, throat + (mouth - throat) * f) for t, f in shape]
    inner = [(t, r - wall) for t, r in reversed(outer)]
    turned(p, GOLD, centre, normal, outer + inner, n=n, wrap=True)
    hoop(p, GOLD, centre, normal, (mouth - 0.006, mouth + 0.004), (length - 0.005, length + 0.004), n=n)


def _bell_stand(p, top_z, cone, reach):
    """The peg stand under a bell: legs, a post and a velvet cone that fits up into the bell."""
    tripod(p, DARK, (0, 0), reach, 0.07, 0.01)
    rod(p, DARK, (0, 0, 0.055), (0, 0, top_z), 0.012)
    lib.lathe(p, BLACK, [(top_z - 0.01, cone), (top_z + 0.11, cone * 0.35)], n=10)


@piece("Trumpet01")
def trumpet():
    p = Prop("SL_Trumpet_01")
    top, mouth_z = 0.62, 0.13
    r = 0.0075
    # bell section: the flare below, up to the bow by the mouthpiece and down into the first valve
    _bell(p, (0, 0, mouth_z + 0.17), (0, 0, -1), 0.17, r, 0.062)
    pipe(p, GOLD, [(0, 0, mouth_z + 0.165), (0, 0, 0.555), (0.052, 0, 0.555), (0.052, 0, 0.40)], r, bend=0.026, seg=4)
    # lead pipe: mouthpiece down to the tuning slide and back up into the third valve
    pipe(p, GOLD, [(0.085, 0, top), (0.085, 0, 0.19), (0.052, 0, 0.19), (0.052, 0, 0.34)], r, bend=0.016)
    for z in (0.315, 0.358, 0.401):
        rod(p, GOLD, (-0.020, 0, z), (0.098, 0, z), 0.0145, n=10)
        rod(p, SILVER, (0.094, 0, z), (0.108, 0, z), 0.017, n=10)
        rod(p, SILVER, (0.105, 0, z), (0.135, 0, z), 0.005)
        rod(p, IVORY, (0.133, 0, z), (0.142, 0, z), 0.012, n=10)
        rod(p, SILVER, (-0.030, 0, z), (-0.016, 0, z), 0.017, n=10)
    for z in (0.47, 0.245):
        rod(p, GOLD, (0, 0, z), (0.085, 0, z), 0.004)
    lib.lathe(p, SILVER, [(top - 0.012, 0.008), (top + 0.02, 0.006), (top + 0.05, 0.009), (top + 0.065, 0.017)],
              centre=(0.085, 0), n=10)
    _bell_stand(p, mouth_z - 0.015, 0.042, 0.17)
    return p


@piece("Trombone01")
def trombone():
    p = Prop("SL_Trombone_01")
    mouth_z, r = 0.16, 0.010
    _bell(p, (0, 0, mouth_z + 0.30), (0, 0, -1), 0.30, r + 0.004, 0.11)
    # bell pipe up and over the tuning bow and down to the hand grip
    pipe(p, GOLD, [(0, 0, mouth_z + 0.29), (0, 0, 0.82), (-0.13, 0, 0.82), (-0.13, 0, 0.44)], r + 0.002, bend=0.06, seg=5)
    # the slide: two long parallel legs and its crook at the top
    pipe(p, SILVER, [(-0.13, 0, 0.46), (-0.13, 0, 1.40), (0.085, 0, 1.40), (0.085, 0, 0.50)], r, bend=0.075, seg=5)
    for x in (-0.13, 0.085):
        rod(p, GOLD, (x, 0, 0.90), (x, 0, 1.16), r + 0.003, n=8)
    for z, x in ((0.70, 0.0), (0.555, 0.085), (0.98, 0.085)):
        rod(p, GOLD, (-0.13, 0, z), (x, 0, z), 0.0065)
    rod(p, BLACK, (-0.05, 0, 0.98), (0.01, 0, 0.98), 0.009)
    rod(p, GOLD, (-0.13, 0, 0.45), (0, 0, 0.45), 0.0065)
    lib.lathe(p, SILVER, [(0.40, 0.024), (0.43, 0.012), (0.505, 0.009)], centre=(0.085, 0), n=10)
    _bell_stand(p, mouth_z - 0.02, 0.1, 0.26)
    return p


def _tuba_body(p):
    """The wide conical tube: from the leadpipe end round the bottom bow and up into the bell."""
    main = [(-0.05, 0.02, 0.62), (-0.17, 0.02, 0.62), (-0.17, 0.02, 0.17), (0.13, 0.02, 0.17), (0.13, 0.02, 0.64)]
    path = school.round_path(main, 0.14, 5)
    count = len(path)
    radii = [0.032 + 0.040 * (i / (count - 1)) for i in range(count)]
    lib.sweep(p, GOLD, path, radii, n=8)
    _bell(p, (0.13, 0.02, 0.62), (0, 0, 1), 0.36, 0.070, 0.225, n=16)


def _tuba_valves(p):
    for k, x in enumerate((-0.085, -0.035, 0.015)):
        lib.lathe(p, GOLD, [(0.42, 0.022), (0.66, 0.022)], centre=(x, -0.065), n=10)
        lib.lathe(p, SILVER, [(0.655, 0.0245), (0.68, 0.0245)], centre=(x, -0.065), n=10)
        lib.lathe(p, SILVER, [(0.675, 0.006), (0.715, 0.006)], centre=(x, -0.065), n=6)
        lib.lathe(p, IVORY, [(0.712, 0.018), (0.722, 0.018)], centre=(x, -0.065), n=10)
        pipe(p, GOLD, [(x, -0.06, 0.45 + 0.03 * k), (x, -0.008, 0.45 + 0.03 * k)], 0.012)
    rod(p, GOLD, (-0.10, -0.065, 0.52), (0.03, -0.065, 0.52), 0.010)
    pipe(p, SILVER, [(0.015, -0.065, 0.63), (0.07, -0.09, 0.66), (0.07, -0.12, 0.78), (-0.06, -0.14, 0.78)], 0.009, bend=0.04)
    turned(p, SILVER, (-0.06, -0.14, 0.78), (-1, -0.15, 0), [(-0.005, 0.009), (0.025, 0.010), (0.04, 0.022)], n=10)


@piece("Tuba01")
def tuba():
    p = Prop("SL_Tuba_01")
    _tuba_body(p)
    # the inner coil in front of the body
    pipe(p, GOLD, [(-0.06, -0.012, 0.62), (-0.11, -0.012, 0.62), (-0.11, -0.012, 0.24), (0.06, -0.012, 0.24),
                   (0.06, -0.012, 0.55), (-0.02, -0.012, 0.55)], 0.018, bend=0.065, seg=4)
    _tuba_valves(p)
    for z in (0.32, 0.56):
        rod(p, GOLD, (-0.17, 0.02, z), (0.13, 0.02, z), 0.008)
    for x in (-0.13, 0.09):
        block(p, DARK, (x - 0.03, -0.14, 0.0), (x + 0.03, 0.18, 0.025), cut=0.006)
        block(p, RUBBER, (x - 0.025, -0.045, 0.022), (x + 0.025, 0.085, 0.135), cut=0.008)
    rod(p, DARK, (-0.13, 0.15, 0.014), (0.09, 0.15, 0.014), 0.012)
    return p


@piece("Recorder01")
def recorder():
    p = Prop("SL_Recorder_01")
    r, z = 0.016, 0.019
    lib.lathe(p, IVORY, [(-0.165, 0.007), (-0.150, 0.010), (-0.095, r)], axis="x", centre=(0, z), n=12)
    lib.lathe(p, BURGUNDY, [(-0.097, r), (0.135, r * 0.86), (0.165, r)], axis="x", centre=(0, z), n=12)
    for x, radius in ((-0.095, r + 0.002), (0.095, r + 0.001)):
        lib.lathe(p, IVORY, [(x - 0.006, radius), (x + 0.006, radius)], axis="x", centre=(0, z), n=12)
    holes = [(BLACK, school.dot(x, 0.0, 0.0045, n=8)) for x in (-0.040, -0.016, 0.008, 0.032, 0.056, 0.078, 0.114)]
    window = (BLACK, kit.rrect(-0.082, -0.070, -0.0045, 0.0045, 0.001, seg=1))
    decor_shapes.paint(p, BURGUNDY, [window, *holes], view=(0, 0, 1))
    block(p, IVORY, (-0.168, -0.006, z - 0.002), (-0.160, 0.006, z + 0.004))
    return p


# ---- case, riser, metronome, podium -------------------------------------------------------------------------------------------

# the violin case from above: (x, half depth) along its length, wide at the lower bout end
CASE = ((-0.40, 0.075), (-0.37, 0.125), (-0.24, 0.140), (-0.08, 0.130), (0.08, 0.105), (0.24, 0.095), (0.37, 0.085), (0.40, 0.055))


def _case_outline():
    return [(x, -h) for x, h in CASE] + [(x, h) for x, h in reversed(CASE)]


def _case_lid(p, outline):
    lib.frame(p, NAVY, lib.inset(outline, 0.001), lib.inset(outline, 0.016), 0.086, 0.11)
    lib.prism(p, NAVY, outline, 0.108, 0.13, bevel=0.007)
    lib.prism(p, RED, lib.inset(outline, 0.014), 0.10, 0.109)
    _bow(p, (-0.33, 0.0, 0.092), (0.34, 0.0, 0.092), 0.85)
    for x in (-0.22, 0.25):
        block(p, BLACK, (x - 0.008, -0.03, 0.082), (x + 0.008, 0.012, 0.102))


def _cased_violin(p):
    """A simple violin lying on the lining, its neck toward +x, low enough for the lid to shut over it."""
    st = Stage((-0.355, 0.0, 0.033), up=(1, 0, 0), front=(0, 0, 1))
    slab(p, AMBER, st, _outline(VIOLIN, 0.356), (0.0, 0.034), 0.006)
    for s in (-1, 1):
        _f_hole(p, st, s, 0.0348)
    slab(p, AMBER, st, [(-0.011, 0.345), (0.011, 0.345), (0.009, 0.540), (-0.009, 0.540)], (0.020, 0.036), 0.003)
    _taper(p, BLACK, st, [(0.215, 0.021, 0.038, 0.043), (0.478, 0.011, 0.035, 0.040)])
    _taper(p, BLACK, st, [(0.030, 0.008, 0.033, 0.036), (0.105, 0.019, 0.035, 0.040)])
    slab(p, SKIN, st, [(-0.022, 0.151), (0.022, 0.151), (0.022, 0.157), (-0.022, 0.157)], (0.033, 0.046))
    for u in (-0.012, -0.004, 0.004, 0.012):
        lib.sweep(p, SILVER, [st.at(u * 0.8, 0.102, 0.040), st.at(u, 0.154, 0.0465), st.at(u * 0.5, 0.478, 0.0405)], 0.0009, n=3)
    for v in (0.495, 0.522):
        rod(p, BLACK, st.at(-0.026, v, 0.028), st.at(0.026, v, 0.028), 0.0045)
    kit.disc(p, AMBER, st.at(0, 0.548, 0.028), 0.014, 0.018, n=10, axis="y")


def _handle(p):
    """The carrying handle on the front side, its ends sunk in the shell (the front runs in toward the neck end)."""
    def front(x):
        return -(0.130 - (x + 0.08) * 0.025 / 0.16)

    ends = [(x, front(x) + 0.004, 0.05) for x in (-0.07, 0.07)]
    bow = [(x, front(x) - 0.026, 0.05) for x in (-0.05, 0.05)]
    pipe(p, MAPLE, [ends[0], bow[0], bow[1], ends[1]], 0.009, bend=0.02)
    for x, y, z in ends:
        block(p, GOLD, (x - 0.014, y - 0.009, z - 0.014), (x + 0.014, y, z + 0.014))


@piece("InstrumentCase01")
def violin_case():
    p = Prop("SL_InstrumentCase_01")
    outline = _case_outline()
    inner = lib.inset(outline, 0.016)
    lib.prism(p, NAVY, outline, 0.0, 0.018, bevel=0.006)
    lib.frame(p, NAVY, outline, inner, 0.016, 0.085)
    lib.frame(p, RED, lib.inset(outline, 0.014), lib.inset(outline, 0.028), 0.0165, 0.078)
    lib.prism(p, RED, lib.inset(outline, 0.022), 0.017, 0.034)
    _cased_violin(p)
    block(p, RED, (0.11, -0.05, 0.033), (0.14, 0.05, 0.05), cut=0.006)            # the neck's cradle
    block(p, COPPER, (0.28, -0.04, 0.033), (0.33, 0.02, 0.056), cut=0.01)         # rosin
    _handle(p)
    for x, y in ((-0.22, 0.132), (0.22, 0.10)):
        kit.disc(p, GOLD, (x, y, 0.085), 0.008, 0.05, n=8, axis="x")
        block(p, GOLD, (x - 0.018, -y - 0.01, 0.06), (x + 0.018, -y + 0.004, 0.083))
    with p.part("Lid", pivot=(0, 0.132, 0.085), axis="x", limit=-105, rest=-100):
        _case_lid(p, outline)
    return p


def _riser_step(p, k, start):
    half, run, rise = 0.90, 0.45, 0.20
    y0, z = start + k * run, rise * (k + 1)
    block(p, SILVER, (-half, y0, z - 0.045), (half, y0 + run + 0.004, z - 0.004), cut=0.006)
    block(p, BLUE, (-half + 0.012, y0 + 0.014, z - 0.008), (half - 0.012, y0 + run - 0.008, z + 0.006))
    block(p, WHITE, (-half + 0.012, y0 - 0.004, z - 0.028), (half - 0.012, y0 + 0.012, z - 0.012))
    for x in (-half + 0.03, 0.0, half - 0.03):
        for y in (y0 + 0.03, y0 + run - 0.03):
            rod(p, DARK, (x, y, 0.01), (x, y, z - 0.03), 0.018)
            school.glide(p, x, y, 0.026, 0.02)
        rod(p, DARK, (x, y0 + 0.03, 0.05), (x, y0 + run - 0.03, z - 0.05), 0.012)
    rod(p, DARK, (-half + 0.03, y0 + 0.03, z - 0.09), (half - 0.03, y0 + 0.03, z - 0.09), 0.012)


@piece("ChoirRiser01")
def choir_riser():
    p = Prop("SL_ChoirRiser_01")
    half, start = 0.90, -0.675
    for k in range(3):
        _riser_step(p, k, start)
    back = start + 3 * 0.45 - 0.03
    for x in (-half + 0.03, 0.0, half - 0.03):
        rod(p, SILVER, (x, back, 0.56), (x, back, 1.52), 0.018, n=8)
    for z in (1.52, 1.12):
        rod(p, SILVER, (-half + 0.012, back, z), (half - 0.012, back, z), 0.017, n=8)
    return p


def _face_y(z):
    """The front of the metronome's case at height z."""
    return -0.045 + 0.031 * (z - 0.02) / 0.20


@piece("Metronome01")
def metronome():
    p = Prop("SL_Metronome_01")
    block(p, OAK, (-0.062, -0.062, 0.0), (0.062, 0.062, 0.022), cut=0.008)
    p.box(WALNUT, (0, 0.005, 0.12), (0.11, 0.10, 0.20), taper=0.38)
    lib.lathe(p, OAK, [(0.217, 0.028), (0.24, 0.004)], centre=(0, 0.005), n=4, phase=pi / 4)
    scale = [(-0.020, 0.045), (0.020, 0.045), (0.011, 0.195), (-0.011, 0.195)]
    ticks = [(INK, school.line((-0.009, z), (0.009, z), 0.003)) for z in (0.07, 0.09, 0.11, 0.13, 0.15, 0.17)]
    kit.painted(p, IVORY, scale, ticks, lambda u, v: (u, _face_y(v) - 0.002, v), (0, -1, 0), depth=(0, 0.006, 0))
    kit.disc(p, GOLD, (0.052, 0.0, 0.07), 0.012, 0.035, n=8, axis="x")
    block(p, GOLD, (0.068, -0.016, 0.064), (0.078, 0.016, 0.076))
    out = 0.009                                    # the arm lies this far in front of the sloping face, parallel to it
    pivot = (0, _face_y(0.05) - out, 0.05)
    with p.part("Arm", pivot=pivot, axis="y", limit=30):
        rod(p, SILVER, (0, _face_y(0.038) - out, 0.038), (0, _face_y(0.215) - out, 0.215), 0.0028)
        p.box(GOLD, (0, _face_y(0.18) - out, 0.18), (0.024, 0.009, 0.022), taper=1.4)
        kit.disc(p, SILVER, (0, _face_y(0.05) - 0.006, 0.05), 0.008, 0.022, n=10)
    return p


def _score_desk(p):
    stage = Stage((0, -0.27, 0.93), up=(0, -0.45, 0.89), front=(0, 0.89, 0.45))
    slab(p, WALNUT, stage, [(-0.32, 0.0), (0.32, 0.0), (0.32, 0.36), (-0.32, 0.36)], (-0.028, -0.001), 0.006)
    slab(p, WALNUT, stage, [(-0.33, -0.025), (0.33, -0.025), (0.33, 0.004), (-0.33, 0.004)], (-0.02, 0.05), 0.004)
    _sheets(p, stage, width=0.23, height=0.30, w=0.004)
    rod(p, IVORY, stage.at(-0.16, 0.008, 0.030), stage.at(0.20, 0.008, 0.030), 0.004)
    rod(p, PINE, stage.at(-0.23, 0.008, 0.030), stage.at(-0.155, 0.008, 0.030), 0.011, n=8)


@piece("ConductorStand01")
def conductor_stand():
    p = Prop("SL_ConductorStand_01")
    block(p, OAK, (-0.55, -0.50, 0.0), (0.55, 0.50, 0.20), cut=0.02)
    block(p, BURGUNDY, (-0.50, -0.45, 0.196), (0.50, 0.45, 0.212), cut=0.01)
    block(p, GOLD, (-0.52, -0.508, 0.17), (0.52, -0.495, 0.19))
    # the safety rail behind the conductor
    pipe(p, DARK, [(-0.44, 0.42, 0.20), (-0.44, 0.42, 1.18), (0.44, 0.42, 1.18), (0.44, 0.42, 0.20)], 0.02, bend=0.10, seg=4)
    rod(p, DARK, (-0.44, 0.42, 0.72), (0.44, 0.42, 0.72), 0.015)
    for s in (-1, 1):
        rod(p, DARK, (s * 0.20, -0.25, 0.20), (s * 0.20, -0.25, 0.95), 0.022, n=8)
        block(p, DARK, (s * 0.20 - 0.04, -0.36, 0.205), (s * 0.20 + 0.04, -0.14, 0.235), cut=0.008)
    _score_desk(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "School")
