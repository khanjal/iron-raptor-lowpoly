"""Laboratory electrics (ML_): coils, the ladder and globes, switches and boards, the dynamo, cells, valves and the mast.

Run:  blender --python art/scripts/lab_electric.py
Sizes and parts are in docs/assets/briefs/mad-lab.md. Front is -Y. Floor pieces stand on z = 0; a wall piece has its back on y = 0 and
its origin at the middle of the mount.
"""

import sys
from math import acos, atan2, cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
import nature_lib as nat
from mathutils import Vector

OAK, OAK_DARK, BRASS, COPPER, RIBS = "wood_light", "wood_dark", "gold", "copper", "leather_brown"
PORCELAIN, IRON, STEEL, SLATE, BLACK = "porcelain", "metal_dark", "metal_galv", "shingle", "black"
TOROID = "office_grey"          # a near twin of the posts' steel, so that it paints apart
RUBBER, WARN, SPARK = "rubber", "paint_yellow", "glow_violet"
RED = "barn_red"
FACE, WARN_RED, KNOB, LEAD, ROPE = "label_white", "label_red", RED, "cloth_red", "straw"
FOIL, TIPS, CASE, SOOT = STEEL, "glow_cyan", "tractor_green", "shadow"
ARC_BLUE = TIPS
VDG_CASE, VDG_GLOBE, BELT, PANEL, WHEEL = "trailer_teal", STEEL, LEAD, "fabric_green", RED
QUADRANT, GRIP, LIT, DARK_LAMP, LEATHER = BRASS, RED, "glow_amber", "glass_brown", "leather_brown"
BED, FLYRIM, SPOKE, RACK, MAST = IRON, RED, RED, "office_dark", TOROID
ACID, PLATE_A, PLATE_B, LEAD_BAR, CABLE_RED = "water_blue", IRON, "rust", STEEL, WARN_RED

LIGHT, SOUND, SWITCH = "light", "sound", "switch"
POWER, ZAP, SPARKS, CLUNK, HUM = "Power", "Zap", "Spark", "Clunk", "Hum"
TOGGLE, PULL, HINGE, SPIN = "toggle", "pull", "hinge", "spin"
COOL, POINT, WALL_POWER = "cool", "point", "power"
VIOLET = "violet"

ALL_HANDS = ["human", "alien"]

PIECES, piece = kit.lib.registry()


# ---- Tesla coil --------------------------------------------------------------------------------------------------------------------

def _vent_panel(p, origin, u, warn):
    """A raised panel on a side of the box: vent slots, and on the front a blank warning triangle."""
    marks = kit.bar_marks(BLACK, -0.14 if warn else 0.0, 0.0, 0.32, 0.18, 4 if warn else 3, upright=True)
    if warn:
        marks += [kit.oblong(IRON, 0.19, 0.0, 0.22, 0.22, 0.03), kit.triangle_mark(WARN, 0.19, 0.008, 0.16, 0.14),
                  kit.oblong(BLACK, 0.19, -0.015, 0.018, 0.055)]
    kit.slab(p, OAK_DARK, origin, u, (0, 0, 1), kit.oblong(OAK_DARK, 0, 0, 0.7, 0.28, 0.04 if warn else 0.0)[1], marks, depth=0.016)


def _box(p):
    """The oak box: plinth, body, top board, panels, brass corners and the two front terminals."""
    kit.chip(p, OAK_DARK, (-0.55, -0.55, 0.0), (0.55, 0.55, 0.09), 0.05)
    kit.block(p, OAK, (-0.5, -0.5, 0.07), (0.5, 0.5, 0.5), cut=0.045)
    kit.block(p, OAK_DARK, (-0.54, -0.54, 0.48), (0.54, 0.54, 0.555), cut=0.05)
    _vent_panel(p, (0.0, -0.508, 0.285), (1, 0, 0), True)
    _vent_panel(p, (-0.508, 0.0, 0.285), (0, -1, 0), False)
    _vent_panel(p, (0.508, 0.0, 0.285), (0, 1, 0), False)
    for x in (-0.19, 0.19):
        kit.turned(p, [(0.54, 0.042), (0.59, 0.034), (0.6, 0.018), (0.66, 0.024)], [PORCELAIN, BRASS, BRASS], origin=(x, -0.46, 0), n=6)


def _primary(p):
    """The flat copper spiral of five turns on four porcelain spacers."""
    for k in range(4):
        a = 2 * pi * k / 4 + pi / 4
        kit.sweep(p, PORCELAIN, [(0.14 * cos(a), 0.14 * sin(a), 0.566), (0.385 * cos(a), 0.385 * sin(a), 0.566)], 0.023, n=4)
    kit.coil(p, COPPER, (0, 0), (0.185, 0.365), (0.592, 0.592), 5, 0.02, per_turn=8)


def _secondary(p):
    """The tall ribbed winding on its insulator, the toroid and the ball over it."""
    kit.turned(p, [(0.54, 0.165), (0.6, 0.165), (0.62, 0.125), (0.66, 0.15)], [PORCELAIN, PORCELAIN, BRASS], n=10)
    bands = 14
    profile = [(0.65 + (1.87 - 0.65) * i / bands, 0.12) for i in range(bands + 1)]
    kit.turned(p, profile, [RIBS if i % 2 else COPPER for i in range(bands)], n=12, caps=(COPPER, RIBS))
    kit.turned(p, [(1.855, 0.135), (1.89, 0.135), (1.93, 0.06), (1.99, 0.06)], [BRASS, BRASS, PORCELAIN], n=10)
    kit.disc(p, IRON, (0, 0, 2.0), 0.21, 0.035, n=12)
    kit.torus(p, TOROID, (0, 0, 2.0), 0.29, 0.11, n=18, m=7)
    kit.turned(p, [(2.0, 0.055), (2.05, 0.02), (2.23, 0.016)], [BRASS, BRASS], n=6)
    kit.ball(p, BRASS, (0, 0, 2.25), 0.05, n=8)


def _post(p, x, y):
    """A discharge post on a corner: ribbed insulator, rod and brass ball."""
    stack = [(0.54, 0.062), (0.6, 0.036), (0.64, 0.054), (0.71, 0.03)]
    kit.turned(p, stack, PORCELAIN, origin=(x, y, 0), n=8)
    kit.turned(p, [(0.69, 0.018), (1.14, 0.014)], STEEL, origin=(x, y, 0), n=6)
    kit.ball(p, BRASS, (x, y, 1.175), 0.055, n=6)


@piece("TeslaCoil01")
def tesla_coil():
    """Tesla coil, 1.10 x 1.10 x 2.30. Oak box 1.1 square to z 0.555 with vent panels and two terminals; five-turn spiral r 0.185-0.365
    on spacers; winding r 0.12 from z 0.65 to 1.87 in 14 bands; toroid r 0.4 at z 2.0 with a ball to 2.3; three posts at the corners to z 1.23, a
    spark from the toroid to each."""
    p = kit.Prop("ML_TeslaCoil_01")
    _box(p)
    _primary(p)
    _secondary(p)
    for seed, (x, y) in enumerate(((-0.45, -0.45), (0.45, -0.45), (0.0, 0.47)), 4):
        _post(p, x, y)
        away = Vector((x, y, 0)).normalized() * 0.385
        kit.spark(p, (away.x, away.y, 1.985), (x, y, 1.2), seed, SPARK, radius=0.013, kinks=5, jitter=0.075)
    p.emit(LIGHT, SPARKS, pos=(0.0, 0.385, 1.985), colour=VIOLET, range=5.0, intensity=1.4, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, ZAP, pos=(0.0, 0.0, 1.6), event="zap", loop=True, loudness=0.6, when="on")
    p.emit(SWITCH, POWER, pos=(0.19, -0.46, 0.66), controls=[SPARKS, ZAP], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- knife switch --------------------------------------------------------------------------------------------------------------------

BLADE_Y = -0.095                # m: the plane of the blades, out from the wall
LOW, HIGH = -0.125, 0.12        # m: the hinge jaws and the far jaws
BLADES_X = 0.09


def _panel(p):
    """The oak backing board, the slate slab with its screws and the blank warning plate at its head."""
    kit.prism(p, OAK_DARK, kit.chamfered(0.0, 0.0, 0.225, 0.325, 0.035), -0.028, 0.0, bevel=0.008, plane="y")
    kit.prism(p, SLATE, kit.chamfered(0.0, 0.0, 0.195, 0.295, 0.025), -0.062, -0.022, bevel=0.008, plane="y")
    screws = [(x, -0.062, z) for x in (-0.165, 0.165) for z in (-0.265, 0.265)]
    kit.bolts(p, BRASS, screws, 0.016, 0.012, axis=(0, 1, 0))
    kit.slab(p, IRON, (0.0, -0.067, 0.238), (1, 0, 0), (0, 0, 1), kit.oblong(IRON, 0, 0, 0.2, 0.072, 0.012)[1],
             [kit.triangle_mark(WARN, -0.05, 0.002, 0.058, 0.05), kit.oblong(BLACK, -0.05, -0.006, 0.007, 0.02),
              *kit.bar_marks(WARN, 0.035, 0.0, 0.09, 0.034, 2)], depth=0.008)


def _jaw(p, x, z):
    """A clip: a porcelain seat, a copper back and the two cheeks a blade sits between."""
    kit.disc(p, PORCELAIN, (x, -0.069, z), 0.033, 0.022, axis=(0, 1, 0), n=8)
    for side in (-1, 1):
        xs = sorted((x + side * (0.007 - kit.SEAT), x + side * 0.019))
        kit.block(p, COPPER, (xs[0], -0.114, z - 0.017), (xs[1], -0.072, z + 0.017))


def _fuse(p, x):
    """A porcelain cartridge fuse with brass ends, in two clips."""
    kit.disc(p, PORCELAIN, (x, -0.085, -0.215), 0.024, 0.07, n=8)
    for z in (-0.256, -0.174):
        kit.disc(p, BRASS, (x, -0.085, z), 0.028, 0.022, n=8)
        kit.block(p, COPPER, (x - 0.012, -0.075, z - 0.008), (x + 0.012, -0.055, z + 0.008))


def _blades(p):
    """The two copper blades, the cross bar and the wooden handle, hinged on the lower jaws."""
    for x in (-BLADES_X, BLADES_X):
        kit.prism(p, COPPER, [(BLADE_Y - 0.015, LOW - 0.012), (BLADE_Y + 0.015, LOW - 0.012), (BLADE_Y + 0.015, 0.165),
                              (BLADE_Y, 0.184), (BLADE_Y - 0.015, 0.165)], x - 0.007, x + 0.007, plane="x")
    kit.block(p, PORCELAIN, (-0.12, BLADE_Y - 0.020, 0.148), (0.12, BLADE_Y + 0.012, 0.174), cut=0.005)
    kit.turned(p, [(0.012, 0.022), (0.026, 0.022), (0.031, 0.013), (0.045, 0.015), (0.075, 0.024), (0.094, 0.021), (0.102, 0.01)],
               [BRASS, BRASS, OAK, OAK, OAK, OAK], origin=(0, BLADE_Y, 0.161), axis=(0, -1, 0), n=10)


@piece("KnifeSwitch01")
def knife_switch():
    """Big knife switch, 0.45 x 0.37 x 0.68 with the blades open, on the wall. Oak board 0.45 x 0.65 on y 0, slate 0.39 x 0.59 on it; lower jaws at z -0.125,
    upper at 0.12, x +-0.09; blades 0.3 long with a porcelain cross bar and wooden handle; two fuses under them, a cable out below."""
    p = kit.Prop("ML_KnifeSwitch_01")
    _panel(p)
    for x in (-BLADES_X, BLADES_X):
        _jaw(p, x, LOW)
        _jaw(p, x, HIGH)
        _fuse(p, x)
        kit.sweep(p, COPPER, [(x, -0.058, LOW), (x, -0.066, -0.16), (x, -0.066, -0.175)], 0.006, n=4)
    kit.disc(p, BRASS, (0, BLADE_Y, LOW), 0.008, 2 * BLADES_X + 0.066, axis=(1, 0, 0), n=8)
    kit.cable(p, RUBBER, [(-BLADES_X, -0.062, -0.262), (-0.07, -0.072, -0.292), (0.0, -0.072, -0.3), (0.07, -0.072, -0.292),
                          (BLADES_X, -0.062, -0.262)], 0.011, n=6)
    kit.cable(p, RUBBER, [(0.0, -0.07, -0.3), (0.0, -0.047, -0.335), (0.0, -0.017, -0.335)], 0.014, n=6)
    kit.disc(p, BRASS, (0.0, -0.008, -0.33), 0.03, 0.016, axis=(0, 1, 0), n=10)
    ajar = 50                     # it rests open; shut, the blades stand between the upper jaws
    with p.part("Blades", pivot=(0.0, BLADE_Y, LOW), kind=HINGE, axis="x", limit=70, rest=ajar):
        _blades(p)
    p.emit(SWITCH, "Main", pos=(0.0, -0.2, 0.16), controls=[WALL_POWER, CLUNK], action=PULL, by=ALL_HANDS)
    p.emit(SOUND, CLUNK, pos=(0.0, -0.08, 0.0), event="breaker", loop=False, loudness=0.3, when="trigger")
    return p


# ---- shared fittings ---------------------------------------------------------------------------------------------------------------

FRONT = (0.0, -1.0, 0.0)
ACROSS, UPWARD = (1, 0, 0), (0, 0, 1)


def _bar(p, colour, lo, hi):
    """A plain square bar from corner to corner."""
    p.box(colour, [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)])


def _plate(p, colour, x, y, z, width, height, marks=(), cut=0.01, depth=0.012):
    """A painted plate facing the front, its face at y."""
    kit.slab(p, colour, (x, y, z), ACROSS, UPWARD, kit.oblong(colour, 0, 0, width, height, cut)[1], list(marks), depth=depth)


def _warning(p, x, y, z, size):
    """A small iron plate with a blank warning triangle."""
    marks = [kit.triangle_mark(WARN, 0.0, 0.0, size * 0.72, size * 0.62), kit.oblong(BLACK, 0.0, -size * 0.07, size * 0.08, size * 0.22)]
    _plate(p, IRON, x, y, z, size, size * 0.82, marks)


def _needle(r, angle):
    """A mark: a dial's needle of length 0.7 r at `angle` from the right."""
    u, v = (cos(angle), sin(angle)), (-sin(angle), cos(angle))
    reach, half = r * 0.68, r * 0.07
    return BLACK, [(v[0] * half, v[1] * half), (-v[0] * half, -v[1] * half), (u[0] * reach, u[1] * reach)]


def _dial(p, x, y, z, r, angle, rim=BRASS, ticks=5, n=12):
    """A gauge facing the front, its rim's front at y - 0.012 and its back at y + 0.02."""
    loop = [(-0.02, r), (0.012, r), (0.012, r * 0.84), (-0.02, r * 0.84)]
    kit.ring_solid(p, rim, (x, y, z), FRONT, loop, n=n)
    marks = [kit.oblong(WARN_RED, r * 0.55 * cos(0.5), r * 0.55 * sin(0.5), r * 0.16, r * 0.16)]
    for k in range(ticks):
        a = pi * (1.0 - k / (ticks - 1))
        marks.append(kit.oblong(BLACK, r * 0.64 * cos(a), r * 0.64 * sin(a), r * 0.08, r * 0.13))
    marks.append(_needle(r, angle))
    marks.append(kit.dot_mark(BLACK, 0.0, 0.0, r * 0.1, 6))
    kit.slab(p, FACE, (x, y, z), ACROSS, UPWARD, kit.circle(n, r * 0.87), marks, depth=0.012)


def _insulator(p, x, y, z0, z1, wide, narrow, ribs=3, n=10):
    """A ribbed porcelain insulator standing from z0 to z1."""
    step = (z1 - z0) / ribs
    profile = [(z0, narrow)]
    for i in range(ribs):
        profile += [(z0 + step * (i + 0.3), wide), (z0 + step * (i + 0.55), wide), (z0 + step * (i + 0.75), narrow)]
    profile.append((z1, narrow))
    kit.turned(p, profile, PORCELAIN, origin=(x, y, 0), n=n)


# ---- table coil --------------------------------------------------------------------------------------------------------------------

def _bench_board(p):
    """The board on four rubber feet, with a raised front label and two supply terminals at the back."""
    for x in (-0.175, 0.175):
        for y in (-0.125, 0.125):
            _bar(p, RUBBER, (x - 0.02, y - 0.02, 0.0), (x + 0.02, y + 0.02, 0.018))
    kit.block(p, OAK_DARK, (-0.21, -0.16, 0.015), (0.21, 0.16, 0.05), cut=0.01)
    for x in (-0.19, -0.13):
        _bar(p, BRASS, (x - 0.011, 0.124, 0.048), (x + 0.011, 0.146, 0.078))
    _plate(p, WARN, 0.08, -0.163, 0.032, 0.1, 0.02, cut=0.004, depth=0.008)


def _small_winding(p):
    """The winding on its foot, the primary spiral round it and the ball on top."""
    x = 0.07
    kit.turned(p, [(0.048, 0.058), (0.09, 0.05)], PORCELAIN, origin=(x, 0, 0), n=10)
    bands = 8
    profile = [(0.088 + 0.39 * i / bands, 0.04 if i % 2 else 0.044) for i in range(bands + 1)]
    kit.turned(p, profile, COPPER, origin=(x, 0, 0), n=8)
    kit.coil(p, COPPER, (x, 0), (0.064, 0.096), (0.058, 0.058), 3, 0.011, per_turn=7, n=3)
    kit.turned(p, [(0.474, 0.052), (0.492, 0.052), (0.515, 0.02)], [BRASS, BRASS], origin=(x, 0, 0), n=8)
    kit.ball(p, BRASS, (x, 0, 0.56), 0.058, n=8)


def _leyden_jar(p, x, y):
    """A bottle capacitor: a glass jar with a tin foil sleeve, a stopper and a rod with a knob."""
    outline = [(0.048, 0.052), (0.2, 0.052), (0.23, 0.028), (0.245, 0.028)]
    kit.turned(p, [(0.046, 0.0545), (0.162, 0.0545)], FOIL, origin=(x, y, 0), n=10)
    kit.glass(p, outline, origin=(x, y, 0), n=10)
    kit.turned(p, [(0.24, 0.033), (0.262, 0.03)], RUBBER, origin=(x, y, 0), n=8)
    kit.turned(p, [(0.16, 0.007), (0.3, 0.007)], BRASS, origin=(x, y, 0), n=6)
    p.box(BRASS, (x, y, 0.31), (0.032, 0.032, 0.032), rot=(45, 35, 0))


def _spark_gap(p, y):
    """Two posts with rods, balls facing each other across the gap and black knobs outside."""
    for x, side in ((-0.165, -1), (-0.045, 1)):
        kit.turned(p, [(0.046, 0.024), (0.064, 0.012), (0.122, 0.012)], PORCELAIN, origin=(x, y, 0), n=6)
        kit.ball(p, BRASS, (x, y, 0.13), 0.015, n=6)
        kit.disc(p, BRASS, (x - side * 0.014, y, 0.13), 0.005, 0.035, axis=(1, 0, 0), n=4)
        p.box(BRASS, (x - side * 0.033, y, 0.13), (0.024, 0.024, 0.024), rot=(45, 0, 0))
        kit.disc(p, RUBBER, (x + side * 0.022, y, 0.13), 0.011, 0.022, axis=(1, 0, 0), n=6)
    kit.spark(p, (-0.127, y, 0.13), (-0.083, y, 0.13), 3, SPARK, radius=0.006, kinks=3, jitter=0.012)


@piece("TeslaCoil02")
def table_coil():
    """Table Tesla coil, 0.42 x 0.32 x 0.62. Board on feet; winding r 0.044 with a three-turn spiral and a ball to 0.62; a Leyden jar at the
    back left; a spark gap with two balls at the front left; a rod on the right that the top ball sparks to; leads from the supply
    terminals to the jar, the gap and the spiral."""
    p = kit.Prop("ML_TeslaCoil_02")
    _bench_board(p)
    _small_winding(p)
    _leyden_jar(p, -0.12, 0.05)
    _spark_gap(p, -0.095)
    kit.turned(p, [(0.046, 0.024), (0.07, 0.012), (0.44, 0.006)], [PORCELAIN, BRASS], origin=(0.192, -0.06, 0), n=6)
    p.box(BRASS, (0.192, -0.06, 0.448), (0.026, 0.026, 0.026), rot=(45, 35, 0))
    kit.spark(p, (0.113, -0.022, 0.545), (0.188, -0.058, 0.455), 7, SPARK, radius=0.005, kinks=5, jitter=0.02)
    kit.cable(p, RUBBER, [(-0.12, 0.05, 0.305), (-0.19, 0.0, 0.24), (-0.198, -0.095, 0.13)], 0.006, n=4)
    kit.cable(p, RUBBER, [(-0.012, -0.095, 0.13), (0.02, -0.096, 0.09), (0.07, -0.095, 0.058)], 0.006, n=4)
    kit.cable(p, RUBBER, [(-0.19, 0.135, 0.07), (-0.19, 0.09, 0.056), (-0.15, 0.06, 0.056)], 0.006, n=4)
    kit.cable(p, RUBBER, [(-0.13, 0.135, 0.07), (-0.03, 0.12, 0.056), (0.064, 0.064, 0.056)], 0.006, n=4)
    p.emit(LIGHT, SPARKS, pos=(0.11, -0.03, 0.52), colour=VIOLET, range=2.0, intensity=0.8, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, ZAP, pos=(0.0, 0.0, 0.3), event="zap", loop=True, loudness=0.35, when="on")
    p.emit(SWITCH, POWER, pos=(-0.16, 0.135, 0.08), controls=[SPARKS, ZAP], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- Jacob's ladder ----------------------------------------------------------------------------------------------------------------

def _transformer(p):
    """The finned transformer case on two iron feet, its front plate, knob and the mains lead out of the back."""
    for x in (-0.1, 0.1):
        kit.chip(p, IRON, (x - 0.035, -0.15, 0.0), (x + 0.035, 0.15, 0.035), 0.012)
    kit.block(p, CASE, (-0.135, -0.12, 0.03), (0.135, 0.12, 0.27), cut=0.022)
    kit.block(p, IRON, (-0.15, -0.135, 0.265), (0.15, 0.135, 0.295), cut=0.014)
    for side in (-1, 1):
        for i in range(5):
            y = -0.076 + 0.038 * i
            _bar(p, CASE, (side * 0.155 - 0.028, y - 0.008, 0.065), (side * 0.155 + 0.028, y + 0.008, 0.235))
    _warning(p, -0.045, -0.126, 0.165, 0.09)
    kit.disc(p, BRASS, (0.065, -0.124, 0.165), 0.033, 0.016, axis=(0, 1, 0), n=10)
    _bar(p, RUBBER, (0.057, -0.152, 0.137), (0.073, -0.126, 0.193))
    kit.bolts(p, BRASS, [(x, -0.12, z) for x in (-0.1, 0.1) for z in (0.07, 0.23)], 0.011, 0.012, axis=(0, 1, 0))
    kit.disc(p, BRASS, (0.05, 0.122, 0.09), 0.022, 0.014, axis=(0, 1, 0), n=8)
    kit.cable(p, RUBBER, [(0.05, 0.12, 0.09), (0.06, 0.15, 0.06), (0.09, 0.155, 0.014), (0.14, 0.14, 0.012)], 0.011, n=4)


def _rail_x(z):
    """Where the right rod is at height z: 8 mm out at the foot of the V, 80 mm at its head."""
    return 0.012 + 0.072 * (z - 0.44) / 0.53


@piece("JacobsLadder01")
def jacobs_ladder():
    """Jacob's ladder, 0.36 x 0.30 x 1.00. Finned transformer to z 0.29, two porcelain insulators on it, two rods that start 24 mm apart at z
    0.44 and open to 0.17 at z 0.97 with balls on top, three arcs bowing up between them, the lowest smallest."""
    p = kit.Prop("ML_JacobsLadder_01")
    _transformer(p)
    for side in (-1, 1):
        _insulator(p, side * 0.075, 0.0, 0.29, 0.4, 0.034, 0.018, ribs=2, n=8)
        kit.disc(p, BRASS, (side * 0.075, 0, 0.405), 0.022, 0.02, n=8)
        kit.sweep(p, STEEL, [(side * 0.075, 0, 0.41), (side * 0.04, 0, 0.42), (side * _rail_x(0.44), 0, 0.44),
                             (side * _rail_x(0.97), 0, 0.97)], 0.011, n=6)
        kit.ball(p, BRASS, (side * _rail_x(0.98), 0, 0.985), 0.018, n=8)
    for seed, (z, bow) in enumerate(((0.5, 0.025), (0.67, 0.05), (0.85, 0.075)), 2):
        a, b = (-_rail_x(z), 0.0, z), (_rail_x(z), 0.0, z)
        top = (0.0, 0.0, z + bow)
        kit.spark(p, a, top, seed, SPARK, radius=0.012, kinks=3, jitter=0.012)
        kit.spark(p, top, b, seed + 10, SPARK, radius=0.012, kinks=3, jitter=0.012)
    p.emit(LIGHT, "Arc", pos=(0.0, 0.0, 0.75), colour=VIOLET, range=3.0, intensity=1.0, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, "Buzz", pos=(0.0, 0.0, 0.6), event="zap", loop=True, loudness=0.45, when="on")
    p.emit(SWITCH, POWER, pos=(0.065, -0.15, 0.165), controls=["Arc", "Buzz"], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- plasma globe ------------------------------------------------------------------------------------------------------------------

GLOBE_Z, GLOBE_R = 0.235, 0.137


def _on_globe(azimuth, elevation, r=GLOBE_R - 0.004):
    ce = cos(elevation)
    return Vector((r * ce * cos(azimuth), r * ce * sin(azimuth), GLOBE_Z + r * sin(elevation)))


def _threads(p):
    """Seven threads from the electrode to the glass, each forking once, with a bright spot where it lands."""
    ways = ((-1.7, 0.25), (-0.75, 0.75), (0.1, -0.1), (1.0, 0.5), (2.0, 0.05), (2.9, 0.8), (-2.6, -0.2))
    for i, (az, el) in enumerate(ways):
        end = _on_globe(az, el)
        start = Vector((0, 0, GLOBE_Z)) + (end - Vector((0, 0, GLOBE_Z))).normalized() * 0.022
        kit.spark(p, start, end, 20 + i, SPARK, radius=0.0055, kinks=4, jitter=0.012)
        fork = start.lerp(end, 0.5)
        mid = start.lerp(end, 2 / 4)
        kit.spark(p, mid, _on_globe(az + 0.4, el + (0.3 if i % 2 else -0.3)), 40 + i, SPARK, radius=0.004, kinks=3,
                  jitter=(fork - end).length * 0.1)
        p.box(TIPS, end, (0.012, 0.012, 0.012), rot=(45, 35, 0))


@piece("PlasmaGlobe01")
def plasma_globe():
    """Plasma globe, 0.28 x 0.28 x 0.38. Turned wooden foot r 0.14 to z 0.095 with a brass collar, a red knob in front and a lead behind; glass
    ball r 0.137 at z 0.235 with a cap on top; a brass electrode on a stem and seven forking threads to the glass."""
    p = kit.Prop("ML_PlasmaGlobe_01")
    foot = [(0.0, 0.13), (0.012, 0.14), (0.032, 0.14), (0.055, 0.092), (0.09, 0.082)]
    kit.turned(p, foot, OAK_DARK, n=14)
    kit.turned(p, [(0.088, 0.09), (0.108, 0.088), (0.118, 0.052)], [BRASS, BRASS], n=12)
    kit.disc(p, BRASS, (0, -0.098, 0.05), 0.027, 0.04, axis=(0, 1, 0), n=10)
    kit.turned(p, [(0.112, 0.019), (0.132, 0.019), (0.135, 0.015)], KNOB, origin=(0, 0, 0.05), axis=FRONT, n=10)
    kit.cable(p, RUBBER, [(0.0, 0.075, 0.062), (0.0, 0.134, 0.047), (0.03, 0.15, 0.009), (0.085, 0.14, 0.009)], 0.008, n=4)
    kit.turned(p, [(0.11, 0.013), (GLOBE_Z - 0.02, 0.008)], BRASS, n=6)
    kit.ball(p, BRASS, (0, 0, GLOBE_Z), 0.028, n=10)
    _threads(p)
    angles = [-pi / 2 + 0.72] + [-pi / 2 + 0.72 + (pi - 0.72 - 0.22) * i / 6 for i in range(1, 7)] + [pi / 2 - 0.22]
    profile = [(GLOBE_Z + GLOBE_R * sin(a), GLOBE_R * cos(a)) for a in dict.fromkeys(angles)]
    kit.glass(p, profile, n=14)
    kit.turned(p, [(profile[-1][0] - 0.004, 0.034), (profile[-1][0] + 0.01, 0.02)], BRASS, n=10)
    p.emit(LIGHT, "Glow", pos=(0.0, 0.0, GLOBE_Z), colour=VIOLET, range=2.0, intensity=0.8, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, HUM, pos=(0.0, 0.0, GLOBE_Z), event="zap", loop=True, loudness=0.2, when="on")
    p.emit(SWITCH, POWER, pos=(0.0, -0.14, 0.05), controls=["Glow", HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- Van de Graaff -----------------------------------------------------------------------------------------------------------------

VX = -0.11


def _vdg_base(p):
    """The case with the motor lying beside the column, its drive belt into the foot collar, and the dial plate in front."""
    for x in (-0.27, 0.04):
        for y in (-0.095, 0.095):
            _bar(p, RUBBER, (x - 0.02, y - 0.02, 0.0), (x + 0.02, y + 0.02, 0.02))
    kit.block(p, VDG_CASE, (-0.3, -0.12, 0.016), (0.07, 0.12, 0.135), cut=0.016)
    for y in (-0.05, 0.05):
        _bar(p, IRON, (-0.265, y - 0.012, 0.13), (-0.215, y + 0.012, 0.16))
    kit.disc(p, IRON, (-0.24, 0, 0.183), 0.042, 0.14, axis=(0, 1, 0), n=8)
    kit.disc(p, BRASS, (-0.24, -0.08, 0.183), 0.015, 0.03, axis=(0, 1, 0), n=6)
    kit.sweep(p, RUBBER, [(-0.24, -0.082, 0.196), (VX - 0.04, -0.06, 0.18), (VX - 0.02, -0.052, 0.17)], 0.006, n=4)
    kit.sweep(p, RUBBER, [(-0.24, -0.082, 0.17), (VX - 0.04, -0.06, 0.15), (VX - 0.02, -0.052, 0.145)], 0.006, n=4)
    _plate(p, WARN, 0.015, -0.126, 0.075, 0.06, 0.04, depth=0.01)


def _crank(p):
    """The crank on the front of the case."""
    centre = Vector((-0.19, -0.12, 0.076))
    kit.disc(p, BRASS, (centre.x, -0.124, centre.z), 0.03, 0.01, axis=(0, 1, 0), n=8)
    with p.part("Crank", pivot=(centre.x, -0.133, centre.z), kind=SPIN, axis="y", limit=360):
        kit.disc(p, IRON, (centre.x, -0.136 + kit.SEAT, centre.z), 0.016, 0.014, axis=(0, 1, 0), n=8)
        kit.sweep(p, IRON, [(centre.x, -0.137, centre.z), (centre.x + 0.045, -0.137, centre.z + 0.022)], 0.008, n=6)
        kit.disc(p, OAK, (centre.x + 0.045, -0.158, centre.z + 0.022), 0.012, 0.042, axis=(0, 1, 0), n=6)


def _column(p):
    """The clear column with its belt running over a lower and an upper roller, the lower brush comb and the two collars."""
    for y in (-0.036, 0.036):
        _bar(p, IRON, (VX - 0.009, y - 0.006, 0.13), (VX + 0.009, y + 0.006, 0.21))
    for z in (0.2, 0.49):
        kit.disc(p, PORCELAIN, (VX, 0, z), 0.026, 0.052, axis=(0, 1, 0), n=8)
        kit.disc(p, BRASS, (VX, 0, z), 0.007, 0.085, axis=(0, 1, 0), n=6)
    for x in (-0.027, 0.027):
        _bar(p, BELT, (VX + x - 0.0045, -0.022, 0.198), (VX + x + 0.0045, 0.022, 0.492))
    for k in range(2):
        kit.sweep(p, BRASS, [(VX + 0.056, -0.012 + 0.024 * k, 0.205), (VX + 0.03, -0.012 + 0.024 * k, 0.2)], 0.004, n=3)
    kit.turned(p, [(0.13, 0.085), (0.165, 0.066)], BRASS, origin=(VX, 0, 0), n=12)
    kit.glass(p, [(0.16, 0.056), (0.46, 0.056)], origin=(VX, 0, 0), n=12)
    kit.turned(p, [(0.45, 0.062), (0.458, 0.08), (0.48, 0.074)], [BRASS, BRASS], origin=(VX, 0, 0), n=12)


@piece("VanDeGraaff01")
def van_de_graaff():
    """Van de Graaff generator, 0.60 x 0.30 x 0.72. Case with a motor and a front crank; clear column r 0.056 with a red belt on two rollers;
    globe r 0.13 at z 0.58 on a collar; a small globe r 0.062 on a stem to the right, earthed to the case, a spark between the two."""
    p = kit.Prop("ML_VanDeGraaff_01")
    _vdg_base(p)
    _crank(p)
    _column(p)
    kit.ball(p, VDG_GLOBE, (VX, 0, 0.583), 0.128, n=12)
    kit.ring_solid(p, BRASS, (VX, 0, 0.583), UPWARD, [(-0.012, 0.123), (-0.012, 0.133), (0.012, 0.133), (0.012, 0.123)], n=12)
    kit.ball(p, BRASS, (VX, 0, 0.714), 0.016, n=6)
    x = 0.23
    kit.turned(p, [(0.0, 0.065), (0.022, 0.065), (0.045, 0.022)], [IRON, BRASS], origin=(x, 0, 0), n=8)
    _insulator(p, x, 0.0, 0.04, 0.16, 0.024, 0.012, ribs=1, n=6)
    kit.turned(p, [(0.155, 0.01), (0.48, 0.009)], BRASS, origin=(x, 0, 0), n=6)
    kit.ball(p, VDG_GLOBE, (x, 0, 0.525), 0.062, n=8)
    kit.spark(p, (VX + 0.127, 0, 0.57), (x - 0.058, 0, 0.53), 5, ARC_BLUE, radius=0.007, kinks=4, jitter=0.022)
    kit.cable(p, RUBBER, [(x - 0.05, 0.02, 0.014), (0.13, 0.085, 0.01), (0.065, 0.06, 0.05)], 0.008, n=4)
    p.emit(LIGHT, SPARKS, pos=(0.1, 0.0, 0.56), colour=COOL, range=2.0, intensity=0.8, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, ZAP, pos=(0.0, 0.0, 0.5), event="zap", loop=True, loudness=0.4, when="on")
    p.emit(SWITCH, POWER, pos=(-0.19, -0.16, 0.08), controls=[SPARKS, ZAP], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- switch board ------------------------------------------------------------------------------------------------------------------

POLES = (-0.34, 0.0, 0.34)
FOOT_Z, HEAD_Z, POLE_Y = -0.17, 0.055, -0.098


def _board_frame(p):
    """The slate slab in its bolted iron frame."""
    kit.block(p, SLATE, (-0.56, -0.055, -0.41), (0.56, 0.0, 0.41))
    for z in (-0.43, 0.43):
        kit.block(p, IRON, (-0.6, -0.078, z - 0.03), (0.6, 0.0, z + 0.03), cut=0.008)
    for x in (-0.575, 0.575):
        kit.block(p, IRON, (x - 0.028, -0.072, -0.415), (x + 0.028, -0.002, 0.415), cut=0.008)
    spots = [(x, -0.078, z) for x in (-0.57, -0.19, 0.19, 0.57) for z in (-0.43, 0.43)]
    kit.bolts(p, BRASS, spots, 0.016, 0.014, axis=(0, 1, 0))


def _pole_jaw(p, x, z):
    kit.disc(p, PORCELAIN, (x, -0.061, z), 0.045, 0.022, axis=(0, 1, 0), n=10)
    for side in (-1, 1):
        xs = sorted((x + side * (0.009 - kit.SEAT), x + side * 0.026))
        kit.block(p, COPPER, (xs[0], POLE_Y - 0.024, z - 0.022), (xs[1], -0.07, z + 0.022))


def _pole(p, x, number, lit, rest):
    """One switch: its two jaws, the strap down to the bus bar, the lamp above and the hinged blade."""
    _pole_jaw(p, x, FOOT_Z)
    _pole_jaw(p, x, HEAD_Z)
    kit.block(p, COPPER, (x - 0.016, -0.07, -0.3), (x + 0.016, -0.052, FOOT_Z))
    kit.block(p, COPPER, (x - 0.012, -0.066, HEAD_Z), (x + 0.012, -0.05, 0.21))
    kit.turned(p, [(0.05, 0.062), (0.075, 0.056), (0.092, 0.044)], [BRASS, BRASS], origin=(x, 0, 0.245), axis=FRONT, n=12)
    lamp = LIT if lit else DARK_LAMP
    kit.turned(p, [(0.088, 0.04), (0.112, 0.036), (0.132, 0.022), (0.14, 0.008)], lamp, origin=(x, 0, 0.245), axis=FRONT, n=12)
    _plate(p, BRASS, x, -0.062, 0.345, 0.14, 0.038, kit.bar_marks(BLACK, 0.0, 0.0, 0.1, 0.016, number, upright=True), depth=0.012)
    kit.disc(p, BRASS, (x, POLE_Y, FOOT_Z), 0.01, 0.072, axis=(1, 0, 0), n=8)
    with p.part(f"Blade{number}", pivot=(x, POLE_Y, FOOT_Z), kind=HINGE, axis="x", limit=60, rest=rest):
        kit.prism(p, COPPER, [(POLE_Y - 0.018, FOOT_Z - 0.016), (POLE_Y + 0.018, FOOT_Z - 0.016), (POLE_Y + 0.018, HEAD_Z + 0.04),
                              (POLE_Y, HEAD_Z + 0.062), (POLE_Y - 0.018, HEAD_Z + 0.04)], x - 0.009, x + 0.009, plane="x")
        grip_z = HEAD_Z + 0.04
        kit.turned(p, [(0.012, 0.016), (0.026, 0.016), (0.036, 0.02), (0.056, 0.029), (0.072, 0.025), (0.079, 0.012)],
                   [PORCELAIN, PORCELAIN, GRIP, GRIP, GRIP], origin=(x, POLE_Y, grip_z), axis=FRONT, n=10)


@piece("KnifeSwitch02")
def switch_board():
    """Switch board, 1.20 x 0.26 x 0.90, on the wall. Slate in a bolted iron frame; three single copper blades on lower jaws with red knobs,
    the middle one shut and its lamp lit, the others 26 degrees open; a copper bus bar across the foot with two cables off its ends."""
    p = kit.Prop("ML_KnifeSwitch_02")
    _board_frame(p)
    for number, (x, lit, rest) in enumerate(zip(POLES, (False, True, False), (26, 0, 26)), 1):
        _pole(p, x, number, lit, rest)
    kit.block(p, COPPER, (-0.45, -0.092, -0.305), (0.45, -0.052, -0.262), cut=0.008)
    kit.bolts(p, BRASS, [(x, -0.092, -0.283) for x in (*POLES, -0.43, 0.43)], 0.015, 0.014, axis=(0, 1, 0))
    for side in (-1, 1):
        kit.cable(p, RUBBER, [(side * 0.43, -0.08, -0.29), (side * 0.5, -0.094, -0.33), (side * 0.5, -0.09, -0.4)], 0.016, n=6)
        kit.disc(p, BRASS, (side * 0.5, -0.082, -0.41), 0.03, 0.04, n=8)
    _warning(p, 0.17, -0.062, -0.07, 0.085)
    _warning(p, -0.17, -0.062, -0.07, 0.085)
    p.emit(LIGHT, "Lamp", pos=(0.0, -0.17, 0.245), colour="warm", range=1.5, intensity=0.6, flicker=False, when="on", shape=POINT)
    p.emit(SWITCH, "Main", pos=(0.0, -0.2, 0.1), controls=[WALL_POWER, "Lamp", CLUNK], action=PULL, by=ALL_HANDS)
    p.emit(SOUND, CLUNK, pos=(0.0, -0.1, 0.0), event="breaker", loop=False, loudness=0.3, when="trigger")
    return p


# ---- wall lever --------------------------------------------------------------------------------------------------------------------

AXLE_Y, AXLE_Z = -0.068, 0.0


def _arc_point(angle, radius):
    """A point of the quadrant: `angle` above straight out from the axle."""
    return (AXLE_Y - radius * cos(angle), AXLE_Z + radius * sin(angle))


def _quadrant(p):
    """Two arched rails with the slot between them, a stop across each end and a strut from each end back to the plate."""
    span, steps = 0.92, 10
    angles = [-span + 2 * span * i / steps for i in range(steps + 1)]
    outline = [_arc_point(a, 0.19) for a in angles] + [_arc_point(a, 0.155) for a in reversed(angles)]
    for side in (-1, 1):
        xs = sorted((side * 0.017, side * 0.033))
        kit.prism(p, QUADRANT, outline, xs[0], xs[1], plane="x")
    for end in (-span, span):
        y, z = _arc_point(end, 0.174)
        kit.disc(p, IRON, (0, y, z), 0.01, 0.085, axis=(1, 0, 0), n=8)
        for x in (-0.025, 0.025):
            kit.sweep(p, IRON, [(x, y, z), (x, -0.02, z * 1.25)], 0.01, n=4)


@piece("WallLever01")
def wall_lever():
    """Wall lever, 0.24 x 0.30 x 0.60. Iron plate with four bolts; a brass quadrant of two arched rails with a stop at each end; a steel lever on an
    axle between two cheeks, with a grip and a red ball knob, up when off; a conduit out of the foot."""
    p = kit.Prop("ML_WallLever_01")
    kit.prism(p, IRON, kit.chamfered(0.0, 0.0, 0.12, 0.3, 0.035), -0.026, 0.0, bevel=0.007, plane="y")
    kit.bolts(p, BRASS, [(x, -0.026, z) for x in (-0.085, 0.085) for z in (-0.255, 0.255)], 0.015, 0.014, axis=(0, 1, 0))
    for side in (-1, 1):
        xs = sorted((side * 0.019, side * 0.048))
        kit.prism(p, IRON, [(-0.02, -0.06), (-0.02, 0.06), (AXLE_Y - 0.012, 0.028), (AXLE_Y - 0.012, -0.028)], xs[0], xs[1], plane="x")
    kit.disc(p, BRASS, (0, AXLE_Y, AXLE_Z), 0.015, 0.12, axis=(1, 0, 0), n=8)
    _quadrant(p)
    _plate(p, WARN, 0.075, -0.031, 0.19, 0.06, 0.05, [kit.triangle_mark(BLACK, 0.0, 0.0, 0.036, 0.03)], depth=0.008)
    _plate(p, FACE, 0.075, -0.031, -0.19, 0.06, 0.05, [kit.dot_mark(BLACK, 0.0, 0.0, 0.014)], depth=0.008)
    kit.disc(p, BRASS, (0, -0.029, -0.29), 0.028, 0.035, n=8)
    kit.cable(p, RUBBER, [(0, -0.026, -0.28), (0, -0.028, -0.34)], 0.018, n=6)
    with p.part("Lever", pivot=(0, AXLE_Y, AXLE_Z), kind=HINGE, axis="x", limit=80, rest=0):
        up = 0.7
        way = Vector((0.0, -cos(up), sin(up)))
        foot = Vector((0.0, AXLE_Y, AXLE_Z))
        kit.disc(p, STEEL, foot, 0.026, 0.036 - 2 * kit.SEAT, axis=(1, 0, 0), n=10)
        kit.sweep(p, STEEL, [foot, foot + way * 0.25], 0.012, n=6)
        kit.turned(p, [(0.2, 0.017), (0.215, 0.022), (0.262, 0.018)], [BRASS, RUBBER], origin=foot, axis=way, n=8)
        kit.ball(p, KNOB, foot + way * 0.285, 0.036, n=10)
    p.emit(SWITCH, POWER, pos=(0.0, -0.3, 0.19), controls=[WALL_POWER, CLUNK], action=PULL, by=ALL_HANDS)
    p.emit(SOUND, CLUNK, pos=(0.0, -0.08, 0.0), event="breaker", loop=False, loudness=0.3, when="trigger")
    return p


# ---- fuse board --------------------------------------------------------------------------------------------------------------------

FUSE_X = (-0.2, 0.0, 0.2)
FUSE_Z = (0.04, -0.19)


def _fuse_holder(p, x, z, blown):
    """A porcelain holder with brass clips and a glass cartridge: a whole wire in it, or soot and two stubs."""
    kit.block(p, PORCELAIN, (x - 0.062, -0.075, z - 0.092), (x + 0.062, -0.03, z + 0.092), cut=0.014)
    for end in (-1, 1):
        _bar(p, BRASS, (x - 0.035, -0.125, z + end * 0.055 - 0.018), (x + 0.035, -0.07, z + end * 0.055 + 0.018))
    y = -0.11
    if blown:
        for end in (-1, 1):
            kit.sweep(p, BLACK, [(x, y, z + end * 0.042), (x + end * 0.008, y, z + end * 0.012)], 0.006, n=4)
        kit.turned(p, [(-0.04, 0.026), (-0.02, 0.022)], BLACK, origin=(x, y, z), n=8)
        kit.turned(p, [(0.018, 0.022), (0.04, 0.026)], BLACK, origin=(x, y, z), n=8)
    else:
        kit.sweep(p, COPPER, [(x, y, z - 0.042), (x + 0.008, y, z), (x, y, z + 0.042)], 0.006, n=4)
    kit.glass(p, [(-0.042, 0.027), (0.042, 0.027)], origin=(x, y, z), n=8)


def _scorch(p, x, z):
    """The soot a blown fuse has left on the board round its holder."""
    spread = ((0.092, 0.02), (0.068, 0.05), (0.082, 0.108), (0.044, 0.094), (0.018, 0.12), (-0.03, 0.1), (-0.072, 0.11),
              (-0.066, 0.064), (-0.09, 0.02), (-0.072, -0.03), (-0.084, -0.082), (-0.04, -0.1), (0.008, -0.108), (0.05, -0.098),
              (0.08, -0.106), (0.07, -0.052))
    kit.slab(p, "dark_brown", (x, -0.035, z), ACROSS, UPWARD, kit.counter_clockwise(list(spread)), depth=0.006)


def _fuse_wires(p):
    """Cloth-covered leads pinned from the meter to the top row, on to the bottom row and down to the bus."""
    for i, x in enumerate(FUSE_X):
        kit.sweep(p, LEAD, [(i * 0.035 - 0.035, -0.04, 0.215), (i * 0.035 - 0.035, -0.04, 0.185), (x, -0.042, 0.155),
                            (x, -0.05, 0.12)], 0.009, n=4)
        kit.sweep(p, LEAD, [(x, -0.05, -0.05), (x + 0.045, -0.038, -0.075), (x + 0.045, -0.038, -0.105), (x, -0.05, -0.11)],
                  0.009, n=4)
        kit.sweep(p, LEAD, [(x, -0.05, -0.27), (x, -0.038, -0.3), (x * 0.7, -0.038, -0.325)], 0.009, n=4)


@piece("FuseBoard01")
def fuse_board():
    """Fuse board, 0.70 x 0.18 x 0.80, on the wall. Oak board with a molding; six porcelain holders with glass cartridges in two rows, the middle
    bottom one blown and scorched; a meter at the head; red leads; a bus bar at the foot; a shelf with two spare cartridges."""
    p = kit.Prop("ML_FuseBoard_01")
    kit.block(p, OAK, (-0.33, -0.032, -0.38), (0.33, 0.0, 0.38))
    for z in (-0.385, 0.385):
        kit.block(p, OAK_DARK, (-0.35, -0.045, z - 0.02), (0.35, 0.0, z + 0.02), cut=0.008)
    for x in (-0.33, 0.33):
        kit.block(p, OAK_DARK, (x - 0.02, -0.042, -0.37), (x + 0.02, -0.002, 0.37), cut=0.008)
    for i, x in enumerate(FUSE_X):
        for row, z in enumerate(FUSE_Z):
            _fuse_holder(p, x, z, (i, row) == (1, 1))
    _scorch(p, 0.0, FUSE_Z[1])
    _dial(p, 0.0, -0.062, 0.275, 0.088, 1.9)
    kit.disc(p, IRON, (0.0, -0.038, 0.275), 0.08, 0.03, axis=(0, 1, 0), n=14)
    _warning(p, -0.21, -0.038, 0.27, 0.1)
    _plate(p, BRASS, 0.21, -0.038, 0.27, 0.11, 0.07, kit.bar_marks(BLACK, 0.0, 0.0, 0.08, 0.04, 2), depth=0.01)
    _fuse_wires(p)
    kit.block(p, COPPER, (-0.17, -0.06, -0.345), (0.17, -0.025, -0.312), cut=0.006)
    kit.bolts(p, BRASS, [(x, -0.06, -0.328) for x in (-0.14, 0.0, 0.14)], 0.012, 0.012, axis=(0, 1, 0))
    kit.block(p, OAK_DARK, (0.19, -0.16, -0.362), (0.34, -0.02, -0.338), cut=0.006)
    for x in (0.23, 0.29):
        kit.disc(p, PORCELAIN, (x, -0.11, -0.318), 0.022, 0.07, axis=(0, 1, 0), n=6)
        for y in (-0.145, -0.075):
            kit.disc(p, BRASS, (x, y, -0.318), 0.025, 0.018, axis=(0, 1, 0), n=6)
    kit.cable(p, RUBBER, [(-0.15, -0.045, -0.33), (-0.24, -0.052, -0.34), (-0.26, -0.03, -0.38)], 0.014, n=6, plug=BRASS)
    p.emit(SWITCH, "Fuse", pos=(0.0, -0.13, FUSE_Z[1]), controls=[WALL_POWER], action=PULL, by=ALL_HANDS)
    return p


# ---- gauge panel -------------------------------------------------------------------------------------------------------------------

PIPE_Y, PIPE_Z = -0.075, -0.235


def _valve(p, number, x):
    """A valve body on the pipe with its stem and a spoked hand wheel that spins."""
    kit.disc(p, BRASS, (x, PIPE_Y, PIPE_Z), 0.04, 0.075, axis=(1, 0, 0), n=10, bevel=0.008)
    kit.disc(p, BRASS, (x, -0.122, PIPE_Z), 0.022, 0.035, axis=(0, 1, 0), n=8)
    kit.disc(p, STEEL, (x, -0.148, PIPE_Z), 0.008, 0.026 + 2 * kit.SEAT, axis=(0, 1, 0), n=6)
    y = -0.172
    with p.part(f"Valve{number}", pivot=(x, y, PIPE_Z), kind=SPIN, axis="y", limit=360):
        kit.torus(p, WHEEL, (x, y, PIPE_Z), 0.064, 0.012, axis=(0, 1, 0), n=12, m=5)
        for k in range(3):
            a = pi * k / 3 + pi / 2
            reach = Vector((cos(a), 0.0, sin(a))) * 0.06
            mid = Vector((x, y, PIPE_Z))
            kit.sweep(p, WHEEL, [mid - reach, mid + reach], 0.007, n=4)
        kit.disc(p, BRASS, (x, y, PIPE_Z), 0.016, 0.022, axis=(0, 1, 0), n=8)


@piece("GaugePanel01")
def gauge_panel():
    """Gauge panel, 0.90 x 0.20 x 0.70, on the wall. Painted iron plate with a rim; one large, two middle and two small brass dials, each
    piped down to a copper main that runs along the foot from a flange at either side, through two valves with red wheels."""
    p = kit.Prop("ML_GaugePanel_01")
    kit.prism(p, PANEL, kit.chamfered(0.0, 0.0, 0.42, 0.32, 0.05), -0.035, 0.0, bevel=0.008, plane="y")
    for z in (-0.335, 0.335):
        kit.block(p, IRON, (-0.39, -0.048, z - 0.015), (0.39, 0.0, z + 0.015), cut=0.006)
    kit.bolts(p, BRASS, [(x, -0.035, z) for x in (-0.37, 0.37) for z in (-0.288, 0.288)], 0.016, 0.014, axis=(0, 1, 0))
    dials = ((-0.215, 0.105, 0.145, 2.2), (0.09, 0.165, 0.095, 0.75), (0.31, 0.135, 0.075, 1.6), (0.07, -0.06, 0.072, 2.6),
             (0.27, -0.065, 0.085, 1.2))
    for x, z, r, angle in dials:
        _dial(p, x, -0.053, z, r, angle, ticks=5 if r > 0.09 else 3, n=12 if r > 0.09 else 10)
        kit.sweep(p, COPPER, [(x, -0.04, z - r * 0.9), (x, -0.05, PIPE_Z + 0.04), (x, PIPE_Y, PIPE_Z)], 0.009, n=4)
    kit.disc(p, COPPER, (0, PIPE_Y, PIPE_Z), 0.022, 0.88, axis=(1, 0, 0), n=10)
    for side in (-1, 1):
        kit.disc(p, BRASS, (side * 0.437, PIPE_Y, PIPE_Z), 0.042, 0.024, axis=(1, 0, 0), n=10)
        kit.sweep(p, COPPER, [(side * 0.41, PIPE_Y, PIPE_Z), (side * 0.41, -0.02, PIPE_Z)], 0.02, n=8)
    for number, x in enumerate((-0.3, -0.07), 1):
        _valve(p, number, x)
    _warning(p, 0.255, -0.042, 0.263, 0.08)
    p.emit(SOUND, "Hiss", pos=(0.0, -0.08, PIPE_Z), event="steam_hiss", loop=True, loudness=0.25, when="on")
    p.emit(SWITCH, "Wheel", pos=(-0.3, -0.19, PIPE_Z), controls=["Hiss"], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- dynamo ------------------------------------------------------------------------------------------------------------------------

WHEEL_X, WHEEL_Z, WHEEL_R = 0.29, 0.72, 0.56
DYN_X, DYN_Z = -0.575, 0.42
BELT_Y, DRIVE_R, DRIVEN_R = 0.235, 0.17, 0.095


def _belt(p):
    """The flat belt round the two pulleys: a closed band along their outer tangents."""
    a, b = Vector((WHEEL_X, WHEEL_Z)), Vector((DYN_X, DYN_Z))
    way = b - a
    lean = atan2(way.y, way.x)
    spread = acos((DRIVE_R - DRIVEN_R) / way.length)
    loops = []
    for big_grow, grow in ((0.004, -0.002), (0.022, 0.016)):
        big = [a + Vector((cos(t), sin(t))) * (DRIVE_R + big_grow) for t in _sweep_angles(lean + spread, lean - spread + 2 * pi, 9)]
        small = [b + Vector((cos(t), sin(t))) * (DRIVEN_R + grow) for t in _sweep_angles(lean - spread, lean + spread, 5)]
        loops.append(big + small)
    shell = nat.Shell()
    made = [[[shell.vert(Vector((pt.x, y, pt.y))) for pt in loop] for loop in loops] for y in (BELT_Y - 0.03, BELT_Y + 0.03)]
    count = len(loops[0])
    for k in range(count):
        j = (k + 1) % count
        for first, second in ((made[0][0], made[1][0]), (made[0][1], made[1][1]), (made[0][0], made[0][1]), (made[1][0], made[1][1])):
            shell.face((first[k], first[j], second[j], second[k]), LEATHER)
    shell.commit(p)


def _sweep_angles(start, end, steps):
    return [start + (end - start) * i / steps for i in range(steps + 1)]


def _flywheel(p):
    """The spoked flywheel, its shaft, the drive pulley and the hand crank, all turning as one."""
    hub = Vector((WHEEL_X, 0.0, WHEEL_Z))
    with p.part("Flywheel", pivot=hub, kind=SPIN, axis="y", limit=360):
        rim = [(-0.055, WHEEL_R - 0.085), (-0.055, WHEEL_R - 0.015), (-0.03, WHEEL_R), (0.03, WHEEL_R), (0.055, WHEEL_R - 0.015),
               (0.055, WHEEL_R - 0.085)]
        kit.ring_solid(p, FLYRIM, hub, (0, 1, 0), rim, n=20)
        for k in range(6):
            a = pi * k / 3 + 0.3
            way = Vector((cos(a), 0.0, sin(a)))
            kit.sweep(p, SPOKE, [hub + way * 0.06, hub + way * (WHEEL_R - 0.07)], [0.04, 0.028], n=5)
        kit.disc(p, SPOKE, hub, 0.11, 0.15, axis=(0, 1, 0), n=12)
        for near, far in ((-0.155, -0.06), (0.19, 0.21), (-0.36, -0.265)):
            y0, y1 = (near - kit.SEAT, far) if near > -0.3 else (near, far + kit.SEAT)
            kit.disc(p, STEEL, (WHEEL_X, (y0 + y1) / 2, WHEEL_Z), 0.034, y1 - y0, axis=(0, 1, 0), n=8)
        kit.disc(p, SPOKE, (WHEEL_X, BELT_Y, WHEEL_Z), DRIVE_R, 0.075, axis=(0, 1, 0), n=20)
        kit.disc(p, BRASS, (WHEEL_X, -0.355, WHEEL_Z), 0.052, 0.04, axis=(0, 1, 0), n=10)
        pin = Vector((WHEEL_X + 0.15, -0.36, WHEEL_Z - 0.09))
        kit.sweep(p, BRASS, [(WHEEL_X, -0.36, WHEEL_Z), pin], 0.024, n=6)
        kit.disc(p, OAK, (pin.x, -0.412, pin.z), 0.025, 0.11, axis=(0, 1, 0), n=10)


def _bearings(p):
    """The two A-frame bearing stands of the shaft."""
    for y in (-0.21, 0.135):
        outline = [(WHEEL_X - 0.22, 0.09), (WHEEL_X + 0.22, 0.09), (WHEEL_X + 0.07, WHEEL_Z + 0.02), (WHEEL_X - 0.07, WHEEL_Z + 0.02)]
        kit.prism(p, BED, outline, y - 0.035, y + 0.035, plane="y")
        kit.disc(p, BED, (WHEEL_X, y, WHEEL_Z), 0.082, 0.09, axis=(0, 1, 0), n=10)
        kit.disc(p, BRASS, (WHEEL_X, y, WHEEL_Z), 0.05, 0.11, axis=(0, 1, 0), n=8)


def _field(p):
    """The two upright field coils on their pole shoes, joined by the yoke over them."""
    for side in (-1, 1):
        x = DYN_X + side * 0.175
        xs = sorted((DYN_X + side * 0.125, DYN_X + side * 0.265))
        kit.block(p, BED, (xs[0], -0.13, 0.09), (xs[1], 0.11, 0.55), cut=0.018)
        kit.turned(p, [(0.54, 0.105), (0.575, 0.105)], BED, origin=(x + side * 0.02, -0.01, 0), n=10)
        kit.turned(p, [(0.57, 0.09), (0.73, 0.1), (0.88, 0.09)], COPPER, origin=(x + side * 0.02, -0.01, 0), n=10)
        kit.turned(p, [(0.875, 0.105), (0.91, 0.105)], BED, origin=(x + side * 0.02, -0.01, 0), n=10)
    kit.block(p, BED, (DYN_X - 0.27, -0.12, 0.9), (DYN_X + 0.27, 0.1, 1.0), cut=0.03)
    kit.ball(p, BRASS, (DYN_X, -0.01, 1.02), 0.035, n=6)


def _armature(p):
    """The armature between the pole shoes, its commutator, brushes and pulley, and the leads to the terminal board."""
    axle = (DYN_X, -0.01, DYN_Z)
    kit.disc(p, COPPER, axle, 0.11, 0.2, axis=(0, 1, 0), n=12)
    for y in (-0.075, 0.055):
        kit.disc(p, IRON, (DYN_X, y, DYN_Z), 0.119, 0.03, axis=(0, 1, 0), n=12)
    kit.sweep(p, STEEL, [(DYN_X, -0.3, DYN_Z), (DYN_X, 0.27, DYN_Z)], 0.024, n=8)
    kit.disc(p, BRASS, (DYN_X, -0.2, DYN_Z), 0.065, 0.1, axis=(0, 1, 0), n=10)
    kit.disc(p, BED, (DYN_X, 0.15, DYN_Z), 0.045, 0.06, axis=(0, 1, 0), n=10)
    kit.disc(p, SPOKE, (DYN_X, BELT_Y, DYN_Z), DRIVEN_R, 0.075, axis=(0, 1, 0), n=16)
    for side in (-1, 1):
        x = DYN_X + side * 0.078
        kit.block(p, BLACK, (x - 0.022, -0.225, DYN_Z - 0.02), (x + 0.022, -0.18, DYN_Z + 0.02), cut=0.006)
        kit.sweep(p, BRASS, [(x, -0.2, DYN_Z), (DYN_X + side * 0.14, -0.2, DYN_Z - 0.04), (DYN_X + side * 0.17, -0.12, DYN_Z - 0.07)],
                  0.012, n=4)
        post = (DYN_X + side * 0.11, -0.33)
        _insulator(p, post[0], post[1], 0.09, 0.19, 0.035, 0.022, ribs=1, n=6)
        kit.ball(p, BRASS, (post[0], post[1], 0.2), 0.024, n=6)
        kit.cable(p, RUBBER, [(x, -0.215, DYN_Z - 0.01), (DYN_X + side * 0.15, -0.3, 0.33), (post[0], post[1], 0.2)], 0.014, n=4)
    kit.cable(p, RUBBER, [(DYN_X - 0.11, -0.33, 0.2), (DYN_X - 0.22, -0.36, 0.13), (-0.84, -0.3, 0.11), (-0.855, -0.16, 0.12)], 0.018,
              n=4)


@piece("Generator01")
def dynamo():
    """Dynamo with flywheel, 1.70 x 0.90 x 1.30. Bed plate on two timbers; spoked flywheel 1.12 across on two bearing stands with a hand crank;
    a flat belt from its pulley to the armature's; armature between two upright field coils under a yoke; brushes wired to two terminals."""
    p = kit.Prop("ML_Generator_01")
    for y in (-0.3, 0.3):
        kit.block(p, OAK_DARK, (-0.85, y - 0.085, 0.0), (0.85, y + 0.085, 0.06), cut=0.015)
    kit.block(p, BED, (-0.82, -0.42, 0.05), (0.8, 0.36, 0.11), cut=0.02)
    kit.bolts(p, BRASS, [(x, y, 0.113) for x in (-0.76, 0.74) for y in (-0.36, 0.3)], 0.028, 0.022)
    _bearings(p)
    _flywheel(p)
    _field(p)
    _armature(p)
    _belt(p)
    _warning(p, DYN_X + 0.175, -0.136, 0.33, 0.085)
    kit.spark(p, (DYN_X - 0.085, -0.21, DYN_Z + 0.018), (DYN_X - 0.02, -0.21, DYN_Z + 0.06), 31, SPARK, radius=0.007, kinks=3,
              jitter=0.012)
    p.emit(LIGHT, SPARKS, pos=(DYN_X - 0.055, -0.21, DYN_Z + 0.045), colour=VIOLET, range=1.0, intensity=0.4, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, HUM, pos=(DYN_X, 0.0, 0.5), event="generator_hum", loop=True, loudness=0.6, when="on")
    p.emit(SWITCH, "Crank", pos=(WHEEL_X + 0.15, -0.45, WHEEL_Z - 0.09), controls=[SPARKS, HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- battery bank ------------------------------------------------------------------------------------------------------------------

CELL_X = (-0.375, -0.125, 0.125, 0.375)
SHELVES = (0.16, 0.57)
POST_H = 0.33


def _battery_rack(p):
    """Four legs, two shelves with a front lip and a rail at the top."""
    for x in (-0.53, 0.53):
        for y in (-0.19, 0.19):
            _bar(p, OAK, (x - 0.025, y - 0.025, 0.0), (x + 0.025, y + 0.025, 0.95))
        for z in (0.33, 0.74, 0.92):
            _bar(p, OAK, (x - 0.015, -0.18, z - 0.02), (x + 0.015, 0.18, z + 0.02))
    for z in SHELVES:
        _bar(p, OAK, (-0.53, -0.2, z - 0.04), (0.53, 0.2, z))
        _bar(p, OAK_DARK, (-0.515, -0.224, z - 0.045), (0.515, -0.196, z + 0.012))
    _bar(p, OAK, (-0.52, 0.175, 0.89), (0.52, 0.205, 0.93))


def _cell(p, x, z):
    """A glass jar with acid, its plates showing at the front, a lid and two posts."""
    glass_top = z + 0.255
    _bar(p, ACID, (x - 0.092, -0.124, z), (x + 0.092, 0.11, z + 0.185))
    for i in range(4):
        px = x - 0.06 + 0.04 * i
        _bar(p, PLATE_A if i % 2 else PLATE_B, (px - 0.008, -0.127, z + 0.018), (px + 0.008, 0.08, z + 0.235))
    kit.block(p, "clear_glass", (x - 0.102, -0.133, z - 0.002), (x + 0.102, 0.12, glass_top), cut=0.01)
    kit.block(p, RUBBER, (x - 0.108, -0.14, glass_top - 0.008), (x + 0.108, 0.127, glass_top + 0.022), cut=0.01)
    for side, colour in ((-1, BLACK), (1, KNOB)):
        px = x + side * 0.064
        _bar(p, colour, (px - 0.023, -0.073, glass_top + 0.018), (px + 0.023, -0.027, glass_top + 0.036))
        kit.turned(p, [(glass_top + 0.03, 0.012), (z + POST_H + 0.006, 0.012)], BRASS, origin=(px, -0.05, 0), n=5)


def _strap(p, x0, x1, z):
    _bar(p, LEAD_BAR, (x0 - 0.018, -0.07, z - 0.022), (x1 + 0.018, -0.03, z))


@piece("BatteryBank01")
def battery_bank():
    """Battery bank, 1.10 x 0.45 x 0.95. Two-shelf oak rack; eight glass jars of acid with plates, each with a black and a red post; lead straps
    from post to post in series, a heavy lead up the right end and two cables off the left end to a terminal board on the floor."""
    p = kit.Prop("ML_BatteryBank_01")
    _battery_rack(p)
    for z in SHELVES:
        for x in CELL_X:
            _cell(p, x, z)
        for a, b in zip(CELL_X, CELL_X[1:]):
            _strap(p, a + 0.064, b - 0.064, z + POST_H)
    low, high = SHELVES[0] + POST_H, SHELVES[1] + POST_H
    right, left = CELL_X[-1] + 0.064, CELL_X[0] - 0.064
    kit.cable(p, RUBBER, [(right, -0.05, low - 0.008), (0.5, -0.14, low + 0.02), (0.5, -0.17, 0.7), (right, -0.05, high - 0.008)],
              0.016, n=6)
    kit.block(p, OAK_DARK, (-0.5, -0.235, 0.0), (-0.24, -0.12, 0.045), cut=0.008)
    for x in (-0.44, -0.3):
        kit.turned(p, [(0.04, 0.03), (0.075, 0.018), (0.1, 0.026)], [BRASS, BRASS], origin=(x, -0.185, 0), n=8)
    kit.cable(p, RUBBER, [(left, -0.05, high - 0.008), (-0.505, -0.16, high), (-0.505, -0.23, 0.5), (-0.44, -0.185, 0.09)], 0.016, n=6)
    kit.cable(p, CABLE_RED, [(left, -0.05, low - 0.008), (-0.4, -0.2, low), (-0.3, -0.24, 0.3), (-0.3, -0.185, 0.09)], 0.016, n=6)
    p.emit(SOUND, HUM, pos=(0.0, 0.0, 0.5), event="generator_hum", loop=True, loudness=0.15, when="on")
    p.emit(SWITCH, POWER, pos=(-0.37, -0.19, 0.11), controls=[WALL_POWER, HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- valve rack --------------------------------------------------------------------------------------------------------------------

def _valve_tube(p, x, z, r, h, seed):
    """A glass valve on its socket: a dark base, the envelope with a pip, a grid post and a glowing filament."""
    kit.turned(p, [(z - 0.004, r * 0.75), (z + 0.02, r * 0.75), (z + 0.052, r * 0.66)], [BRASS, RUBBER], origin=(x, -0.02, 0), n=6)
    foot = z + 0.048
    outline = [(foot, r * 0.62), (foot + h * 0.45, r), (foot + h * 0.8, r * 0.8), (foot + h * 1.04, r * 0.16)]
    zig = [(x - r * 0.45, foot - 0.004), (x - r * 0.3, foot + h * (0.66 + 0.04 * seed)), (x, foot + h * 0.3),
           (x + r * 0.3, foot + h * 0.7), (x + r * 0.45, foot - 0.004)]
    kit.sweep(p, LIT, [(a, -0.02, b) for a, b in zig], 0.007, n=3)
    kit.sweep(p, STEEL, [(x, -0.02 + r * 0.3, foot - 0.004), (x, -0.02 + r * 0.3, foot + h * 0.72)], 0.008, n=3)
    kit.glass(p, outline, origin=(x, -0.02, 0), n=8)


def _rack_frame(p):
    """Four iron posts on two skids, the shelves, the back braces and a handle on each side."""
    for x in (-0.31, 0.31):
        kit.block(p, IRON, (x - 0.04, -0.2, 0.0), (x + 0.04, 0.2, 0.04), cut=0.012)
        for y in (-0.14, 0.14):
            _bar(p, RACK, (x - 0.02, y - 0.02, 0.03), (x + 0.02, y + 0.02, 1.53))
        side = 1 if x > 0 else -1
        kit.sweep(p, BRASS, [(x, -0.07, 0.99), (x + side * 0.05, -0.07, 1.0), (x + side * 0.05, -0.07, 1.14), (x, -0.07, 1.15)],
                  0.014, n=4)
        for z in (0.99, 1.15):
            _bar(p, RACK, (x - 0.014, -0.14, z - 0.016), (x + 0.014, 0.14, z + 0.016))
    kit.sweep(p, RACK, [(-0.31, 0.145, 0.36), (0.31, 0.145, 1.38)], 0.012, n=4)
    kit.sweep(p, RACK, [(0.31, 0.155, 0.36), (-0.31, 0.155, 1.38)], 0.012, n=4)


def _supply(p):
    """The power box at the foot: vents, a switch and the lead out."""
    kit.block(p, RACK, (-0.3, -0.16, 0.08), (0.3, 0.16, 0.3), cut=0.025)
    vents = kit.bar_marks(BLACK, -0.08, 0.0, 0.26, 0.12, 4, upright=True)
    _plate(p, IRON, -0.02, -0.167, 0.19, 0.48, 0.15, vents, cut=0.02)
    kit.disc(p, BRASS, (0.16, -0.17, 0.19), 0.042, 0.02, axis=(0, 1, 0), n=10)
    kit.block(p, KNOB, (0.146, -0.2, 0.155), (0.174, -0.175, 0.225), cut=0.006)
    kit.cable(p, RUBBER, [(0.1, 0.155, 0.15), (0.14, 0.19, 0.1), (0.2, 0.19, 0.018), (0.27, 0.18, 0.018)], 0.016, n=4)


@piece("ValveRack01")
def valve_rack():
    """Rack of glowing valves, 0.70 x 0.40 x 1.60. Open iron rack with brass side handles; a vented power box at the foot; three shelves of
    glass valves with lit filaments (three large, three small, three tall); a head panel with two meters; leads down the back."""
    p = kit.Prop("ML_ValveRack_01")
    _rack_frame(p)
    _supply(p)
    rows = ((0.42, (-0.19, 0.0, 0.19), 0.082, 0.22), (0.78, (-0.2, 0.0, 0.2), 0.056, 0.17),
            (1.08, (-0.17, 0.0, 0.17), 0.066, 0.25))
    for row, (z, spots, r, h) in enumerate(rows):
        _bar(p, OAK_DARK, (-0.305, -0.13, z - 0.03), (0.305, 0.13, z))
        _bar(p, BRASS, (-0.1, -0.138, z - 0.024), (0.1, -0.126, z - 0.006))
        for i, x in enumerate(spots):
            _valve_tube(p, x, z, r, h, (i + row) % 3)
        kit.cable(p, LEAD, [(spots[0], 0.0, z - 0.02), (spots[0], 0.13, z - 0.06), (spots[-1] * 0.4, 0.15, z - 0.22),
                            (0.12, 0.13, 0.29)], 0.01, n=3)
    kit.block(p, RACK, (-0.34, -0.17, 1.4), (0.34, 0.17, 1.6), cut=0.03)
    for x, angle in ((-0.15, 2.0), (0.15, 1.1)):
        _dial(p, x, -0.184, 1.5, 0.08, angle, ticks=3, n=10)
    for side in (-1, 1):
        kit.slab(p, IRON, (side * 0.345, 0.0, 1.5), (0, side, 0), UPWARD, kit.oblong(IRON, 0, 0, 0.22, 0.12, 0.02)[1],
                 kit.bar_marks(BLACK, 0.0, 0.0, 0.17, 0.08, 2), depth=0.012)
    p.emit(LIGHT, "Valves", pos=(0.0, -0.06, 0.88), colour="warm", range=2.5, intensity=0.8, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, HUM, pos=(0.0, 0.0, 0.8), event="generator_hum", loop=True, loudness=0.25, when="on")
    p.emit(SWITCH, POWER, pos=(0.16, -0.21, 0.19), controls=["Valves", HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- lightning mast ----------------------------------------------------------------------------------------------------------------

def _mast_foot(p):
    """Four splayed legs on pads, tied by a ring of braces, up to the mast's socket."""
    feet = [(x, y) for x, y in ((-0.44, -0.44), (0.44, -0.44), (0.44, 0.44), (-0.44, 0.44))]
    for x, y in feet:
        kit.block(p, IRON, (x - 0.06, y - 0.06, 0.0), (x + 0.06, y + 0.06, 0.04), cut=0.012)
        kit.sweep(p, MAST, [(x, y, 0.036), (x * 0.08, y * 0.08, 0.66)], 0.036, n=6)
        kit.bolts(p, BRASS, [(x + 0.035, y + 0.035, 0.042)], 0.014, 0.014)
    ties = [(x * 0.545, y * 0.545, 0.3) for x, y in feet]
    for i, (a, b) in enumerate(zip(ties, ties[1:] + ties[:1])):
        lift = Vector((0, 0, 0.009 * (i % 2)))                # two ties meet at each leg: their faces must not lie in one plane
        kit.sweep(p, IRON, [Vector(a) + lift, Vector(b) + lift], 0.018, n=4)
    kit.turned(p, [(0.5, 0.09), (0.6, 0.1), (0.7, 0.07)], [IRON, IRON], n=10)


def _mast(p):
    """The pole with insulator discs, the collar and the three-pronged tip."""
    kit.turned(p, [(0.6, 0.074), (1.9, 0.062), (2.62, 0.052)], MAST, n=10)
    for z0, z1 in ((0.7, 0.86), (2.28, 2.56)):
        _insulator(p, 0.0, 0.0, z0, z1, 0.14, 0.066, ribs=3, n=12)
    kit.turned(p, [(2.6, 0.07), (2.68, 0.075), (2.72, 0.045), (2.78, 0.035)], [BRASS, BRASS, BRASS], n=12)
    kit.ball(p, BRASS, (0, 0, 2.82), 0.075, n=10)
    kit.turned(p, [(2.86, 0.026), (3.2, 0.004)], BRASS, n=6)
    for side in (-1, 1):
        kit.sweep(p, BRASS, [(0, 0, 2.82), (side * 0.19, 0, 2.93), (side * 0.22, 0, 3.12)], [0.022, 0.017, 0.004], n=6)
    kit.disc(p, IRON, (0, -0.09, 2.18), 0.012, 0.19, axis=(0, 1, 0), n=6)
    kit.disc(p, IRON, (0, -0.18, 2.18), 0.012, 0.075, axis=(1, 0, 0), n=6)
    kit.disc(p, BRASS, (0, -0.18, 2.18), 0.058, 0.03, axis=(1, 0, 0), n=12)


def _winch(p):
    """The winch on the front of the mast: two cheeks, a drum with rope that spins with its crank, and the rope up to the sheave."""
    axle = Vector((0.0, -0.18, 1.12))
    for x in (-0.11, 0.11):
        kit.prism(p, IRON, [(-0.02, 1.02), (-0.02, 1.22), (-0.2, 1.155), (-0.2, 1.085)], x - 0.012, x + 0.012, plane="x")
    for z in (1.04, 1.2):
        kit.block(p, IRON, (-0.11, -0.06, z - 0.015), (0.11, -0.025, z + 0.015))
    for x in (-0.09, 0.09):
        kit.disc(p, IRON, (x * 1.0, axle.y, axle.z), 0.012, 0.008, axis=(1, 0, 0), n=6)
    with p.part("Winch", pivot=axle, kind=SPIN, axis="x", limit=360):
        inner = 0.098 + kit.SEAT
        kit.disc(p, ROPE, axle, 0.055, 0.17, axis=(1, 0, 0), n=14)
        for side in (-1, 1):
            xs = sorted((side * 0.082, side * inner))
            kit.disc(p, BRASS, ((xs[0] + xs[1]) / 2, axle.y, axle.z), 0.07, xs[1] - xs[0], axis=(1, 0, 0), n=14)
        out = 0.122 - kit.SEAT
        kit.disc(p, STEEL, ((out + 0.185) / 2, axle.y, axle.z), 0.018, 0.185 - out, axis=(1, 0, 0), n=8)
        hand = Vector((0.175, axle.y - 0.1, axle.z - 0.09))
        kit.sweep(p, BRASS, [(0.175, axle.y, axle.z), hand], 0.017, n=6)
        kit.disc(p, KNOB, (hand.x + 0.055, hand.y, hand.z), 0.024, 0.12, axis=(1, 0, 0), n=10, bevel=0.005)
    back = 2 * axle.y + 0.247
    kit.sweep(p, ROPE, [(0.0, -0.247, 1.12), (0.0, -0.247, 2.18), (0.0, -0.228, 2.227), (0.0, -0.18, 2.247), (0.0, -0.132, 2.227),
                        (0.0, back, 2.18), (0.0, back, 1.9)], 0.011, n=4)
    kit.turned(p, [(1.8, 0.018), (1.84, 0.038), (1.9, 0.012)], [BRASS, BRASS], origin=(0, back, 0), n=8)


@piece("LightningRod01")
def lightning_mast():
    """Lightning mast with winch, 1.00 x 1.00 x 3.20. Four-legged iron foot; mast with two stacks of insulator discs; brass ball with three
    prongs to 3.2; a winch at z 1.12 with its rope over a sheave; a heavy cable from under the tip down the back to a terminal post."""
    p = kit.Prop("ML_LightningRod_01")
    _mast_foot(p)
    _mast(p)
    _winch(p)
    for side in (-1, 1):
        kit.spark(p, (0.0, 0.0, 3.1), (side * 0.214, 0.0, 3.07), 33 + side, SPARK, radius=0.009, kinks=5, jitter=0.028)
    kit.cable(p, RUBBER, [(0.0, 0.05, 2.66), (0.0, 0.2, 2.56), (0.0, 0.2, 2.25), (0.0, 0.14, 1.6), (0.06, 0.17, 0.95),
                          (0.2, 0.34, 0.55), (0.24, 0.4, 0.3)], 0.022, n=6)
    for z, reach in ((1.6, 0.14), (2.02, 0.17)):
        kit.sweep(p, IRON, [(0, 0.02, z), (0, reach - 0.02, z)], 0.012, n=4)
        kit.disc(p, PORCELAIN, (0, reach, z), 0.036, 0.05, n=8)
    kit.block(p, OAK_DARK, (0.14, 0.32, 0.0), (0.34, 0.48, 0.06), cut=0.012)
    _insulator(p, 0.24, 0.4, 0.055, 0.29, 0.062, 0.034, ribs=3, n=10)
    kit.ball(p, BRASS, (0.24, 0.4, 0.305), 0.036, n=8)
    p.emit(LIGHT, "Strike", pos=(0.11, 0.0, 3.085), colour=VIOLET, range=8.0, intensity=1.5, flicker=True, when="on", shape=POINT)
    p.emit(SOUND, ZAP, pos=(0.0, 0.0, 2.6), event="zap", loop=True, loudness=0.7, when="on")
    p.emit(SWITCH, "Winch", pos=(0.23, -0.28, 1.03), controls=["Strike", ZAP], action=TOGGLE, by=ALL_HANDS)
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
