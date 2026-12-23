"""Laboratory machines (ML_): the ray gun and shrink ray, the time chair, the two transporters, the robot on its gantry, the weather
machine and the mind-swap chairs.

Run:  blender --python art/scripts/lab_machines.py
Sizes and parts are in docs/assets/briefs/mad-lab.md. Front is -Y; every piece stands on z = 0.
"""

import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

OAK, OAK_DARK, BRASS, COPPER, STEEL = "wood_light", "wood_dark", "gold", "copper", "metal_galv"
IRON, DARK, BLACK, RUBBER = "metal_dark", "office_dark", "black", "rubber"
FACE, RED, PORCELAIN, CLEAR, GHOST = "label_white", "label_red", "porcelain", "clear_glass", "clear_cyan"
TEAL, MUSTARD, BLUE, LEATHER, SEAT_CLOTH = "trailer_teal", "fabric_mustard", "truck_blue", "leather_brown", "fabric_green"
CLOUD, WATER = "enamel_white", "water_blue"
VIOLET, CYAN, GREEN, AMBER, FIRE = "glow_violet", "glow_cyan", "glow_green", "glow_amber", "glow_red"

LIGHT, SOUND, SWITCH = "light", "sound", "switch"
POWER, HUM, ZAP, CLUNK = "Power", "Hum", "Zap", "Clunk"
TOGGLE, PULL, HINGE, SPIN = "toggle", "pull", "hinge", "spin"
HUM_EVENT, ZAP_EVENT = "generator_hum", "zap"
ALL_HANDS = ["human", "alien"]

FRONT, BACK_WAY, UP = (0.0, -1.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
ACROSS = (1.0, 0.0, 0.0)

PIECES, piece = kit.lib.registry()


# ---- shared fittings ---------------------------------------------------------------------------------------------------------------

def _bar(p, colour, lo, hi):
    """A plain square bar from corner to corner."""
    p.box(colour, [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)])


def _gauge(p, at, r, angle, out=-1, rim=BRASS):
    """A round dial facing -Y (or +Y with `out` 1), its face at `at`, with ticks, a red mark and a needle at `angle`."""
    x, y, z = at
    loop = [(-0.008, r), (0.03, r), (0.03, r * 0.82), (-0.008, r * 0.82)]
    kit.ring_solid(p, rim, (x, y - out * 0.012, z), (0, out, 0), [(t - 0.006, size) for t, size in loop], n=8)
    marks = [kit.dot_mark(RED, r * 0.5, r * 0.28, r * 0.1, 6)]
    marks += [kit.dot_mark(BLACK, r * 0.62 * cos(pi * (1 - k / 4)), r * 0.62 * sin(pi * (1 - k / 4)), r * 0.07, 4) for k in (0, 2, 4)]
    u, v = (cos(angle), sin(angle)), (-sin(angle), cos(angle))
    marks.append((BLACK, [(v[0] * r * 0.08, v[1] * r * 0.08), (-v[0] * r * 0.08, -v[1] * r * 0.08), (u[0] * r * 0.64, u[1] * r * 0.64)]))
    kit.slab(p, FACE, at, (-out, 0, 0), UP, kit.circle(10, r * 0.86), marks, depth=0.016)


def _gauge_pipe(p, at, r, deep, out=-1):
    """The copper pipe from under a dial down and back into the case that carries it, `deep` behind the face."""
    x, y, z = at
    path = [(x, y - out * 0.004, z - r * 0.85), (x, y - out * 0.004, z - r - 0.035), (x, y - out * deep, z - r - 0.05)]
    kit.sweep(p, COPPER, path, 0.01, n=4)


def _insulator(p, x, y, z0, z1, wide, ribs=2, n=6):
    """A ribbed porcelain insulator standing from z0 to z1."""
    step = (z1 - z0) / ribs
    narrow = wide * 0.6
    profile = [(z0, narrow)]
    for i in range(ribs):
        profile += [(z0 + step * (i + 0.3), wide), (z0 + step * (i + 0.55), wide), (z0 + step * (i + 0.78), narrow)]
    profile.append((z1, narrow))
    kit.turned(p, profile, PORCELAIN, origin=(x, y, 0), n=n)


def _wheel(p, centre, radius, tyre=IRON, spoke=OAK):
    """A spoked cart wheel on an axle along X."""
    c = Vector(centre)
    kit.torus(p, tyre, c, radius - 0.022, 0.022, axis=ACROSS, n=12, m=4)
    for k in range(4):
        way = Vector((0.0, cos(pi * k / 4 + 0.2), sin(pi * k / 4 + 0.2))) * (radius - 0.028)
        kit.sweep(p, spoke, [c - way, c + way], 0.014, n=4)
    kit.disc(p, BRASS, c, 0.042, 0.07, axis=ACROSS, n=6)


def _knob_lever(p, pivot, way, length, knob=RED, stem=STEEL):
    """A lever from `pivot` along `way` with a grip ball at its end."""
    foot, way = Vector(pivot), Vector(way).normalized()
    kit.disc(p, stem, foot, 0.024, 0.034, axis=ACROSS, n=6)
    kit.sweep(p, stem, [foot, foot + way * length], 0.012, n=5)
    kit.turned(p, [(length - 0.085, 0.018), (length - 0.02, 0.021)], RUBBER, origin=foot, axis=way, n=6)
    kit.ball(p, knob, foot + way * (length + 0.01), 0.022, n=6)


# ---- ray gun -----------------------------------------------------------------------------------------------------------------------

TRUN_Z = 1.36


def _tripod(p):
    """Three legs on brass shoes with a tie ring, up to the collar and the column."""
    for angle in (210, 330, 90):
        a = radians(angle)
        foot = Vector((0.46 * cos(a), 0.46 * sin(a), 0.035))
        kit.disc(p, BRASS, (foot.x, foot.y, 0.022), 0.055, 0.044, n=6)
        kit.sweep(p, TEAL, [foot, (0.07 * cos(a), 0.07 * sin(a), 0.9)], 0.034, n=5)
    kit.torus(p, IRON, (0, 0, 0.42), 0.27, 0.017, n=15, m=3)
    for angle in (210, 330, 90):
        a = radians(angle)
        kit.sweep(p, IRON, [(0.27 * cos(a), 0.27 * sin(a), 0.42), (0.0, 0.0, 0.45)], 0.012, n=4)
    kit.turned(p, [(0.82, 0.1), (0.9, 0.11), (0.94, 0.07)], [BRASS, BRASS], n=7)
    kit.turned(p, [(0.4, 0.028), (0.9, 0.045), (1.02 + kit.SEAT, 0.075)], [IRON, IRON], n=6)


def _yoke(p):
    """The turntable, two cheeks with the trunnion caps, the elevating wheel and the lead into the trunnion. Turns on the column."""
    with p.part("Yaw", pivot=(0, 0, 1.02), kind=SPIN, axis="z", limit=360):
        kit.turned(p, [(1.02, 0.16), (1.045, 0.17), (1.08, 0.15)], [BRASS, BRASS], n=10)
        for side in (-1, 1):
            xs = sorted((side * 0.15, side * 0.19))
            outline = [(-0.11, 1.07), (0.11, 1.07), (0.065, 1.42), (-0.065, 1.42)]
            kit.prism(p, TEAL, outline, xs[0], xs[1], plane="x")
            kit.disc(p, BRASS, (side * 0.195, 0, TRUN_Z), 0.052, 0.022, axis=ACROSS, n=7)
        kit.torus(p, IRON, (0.245, 0.0, 1.2), 0.075, 0.013, axis=ACROSS, n=8, m=3)
        for k in range(3):
            way = Vector((0.0, cos(pi * k / 3), sin(pi * k / 3))) * 0.072
            kit.sweep(p, IRON, [Vector((0.245, 0, 1.2)) - way, Vector((0.245, 0, 1.2)) + way], 0.008, n=4)
        kit.disc(p, BRASS, (0.22, 0.0, 1.2), 0.02, 0.07, axis=ACROSS, n=6)
        kit.cable(p, RUBBER, [(-0.11, 0.06, 1.07), (-0.23, 0.07, 1.12), (-0.25, 0.02, 1.26), (-0.2, 0.0, TRUN_Z)], 0.018, n=4)


def _barrel_discs(p):
    """The brass barrel, its three discs growing toward the muzzle with copper windings between, and the ruby."""
    way = FRONT
    kit.turned(p, [(-0.16, 0.09), (0.1, 0.085), (0.72, 0.062), (0.78, 0.075), (0.8, 0.062)], [BRASS] * 4,
               origin=(0, 0, TRUN_Z), axis=way, n=7)
    for at, r in ((0.27, 0.13), (0.46, 0.175), (0.66, 0.225)):
        kit.disc(p, COPPER, (0, -at, TRUN_Z), r, 0.045, axis=way, n=10)
        kit.disc(p, DARK, (0, -at, TRUN_Z), r * 0.6, 0.062, axis=way, n=7)
    for at in (0.365, 0.56):
        kit.torus(p, COPPER, (0, -at, TRUN_Z), 0.076, 0.018, axis=way, n=8, m=3)
    kit.crystal(p, FIRE, (0, -0.77, TRUN_Z), way, 0.055, 0.17, n=5)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        out = Vector((cos(a), 0.0, sin(a)))
        base = Vector((0, -0.77, TRUN_Z)) + out * 0.05
        kit.sweep(p, BRASS, [base, base + out * 0.035 + Vector((0, -0.07, 0)), base + out * 0.005 + Vector((0, -0.14, 0))],
                  [0.014, 0.011, 0.006], n=4)


def _chamber(p):
    """The glass charge chamber behind the trunnion, its lit core, end caps, sight and the two hand grips."""
    kit.disc(p, BRASS, (0, 0.19, TRUN_Z), 0.135, 0.06, axis=BACK_WAY, n=8)
    kit.disc(p, BRASS, (0, 0.47, TRUN_Z), 0.135, 0.06, axis=BACK_WAY, n=8)
    kit.disc(p, CLEAR, (0, 0.33, TRUN_Z), 0.115, 0.25, axis=BACK_WAY, n=8)
    kit.crystal(p, FIRE, (0, 0.2, TRUN_Z), BACK_WAY, 0.052, 0.26, n=5, waist=0.3, tip=0.3)
    for at in (0.29, 0.38):
        kit.torus(p, COPPER, (0, at, TRUN_Z), 0.06, 0.011, axis=BACK_WAY, n=7, m=3)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        x, z = 0.122 * cos(a), TRUN_Z + 0.122 * sin(a)
        kit.sweep(p, STEEL, [(x, 0.19, z), (x, 0.47, z)], 0.01, n=4)
    for side in (-1, 1):
        kit.sweep(p, IRON, [(side * 0.08, 0.49, TRUN_Z - 0.05), (side * 0.11, 0.62, TRUN_Z - 0.05)], 0.017, n=5)
        kit.turned(p, [(-0.11, 0.018), (-0.09, 0.022), (0.04, 0.022), (0.06, 0.018)], [BRASS, OAK_DARK, BRASS],
                   origin=(side * 0.11, 0.635, TRUN_Z), n=6)
    for y in (-0.08, 0.08):
        _bar(p, IRON, (-0.012, y - 0.012, TRUN_Z + 0.06), (0.012, y + 0.012, TRUN_Z + 0.16))
    kit.disc(p, BRASS, (0, 0.0, TRUN_Z + 0.172), 0.027, 0.26, axis=BACK_WAY, n=6)
    kit.disc(p, "clear_brown", (0, -0.14, TRUN_Z + 0.172), 0.03, 0.022, axis=BACK_WAY, n=6)


def _power_pack(p):
    """The accumulator case on the floor with vents, a gauge and two terminals, and its heavy lead up to the collar."""
    kit.block(p, IRON, (0.13, 0.19, 0.0), (0.47, 0.55, 0.045), cut=0.012)
    kit.block(p, TEAL, (0.15, 0.21, 0.035), (0.45, 0.53, 0.35), cut=0.025)
    kit.block(p, IRON, (0.14, 0.2, 0.34), (0.46, 0.54, 0.375), cut=0.014)
    vents = kit.bar_marks(BLACK, 0.0, -0.06, 0.2, 0.09, 4, upright=True)
    kit.slab(p, IRON, (0.3, 0.202, 0.185), ACROSS, UP, kit.oblong(IRON, 0, 0, 0.24, 0.24, 0.02)[1], vents, depth=0.014)
    _gauge(p, (0.3, 0.186, 0.235), 0.055, 1.1)
    _gauge_pipe(p, (0.3, 0.186, 0.235), 0.055, 0.035)
    kit.slab(p, IRON, (0.453, 0.37, 0.19), BACK_WAY, UP, kit.oblong(IRON, 0, 0, 0.22, 0.18, 0.02)[1],
             kit.bar_marks(BLACK, 0.0, 0.0, 0.17, 0.12, 4), depth=0.012)
    for x in (0.22, 0.37):
        _insulator(p, x, 0.45, 0.365, 0.45, 0.03)
        kit.ball(p, BRASS, (x, 0.45, 0.455), 0.022, n=5)
    kit.cable(p, RUBBER, [(0.22, 0.45, 0.455), (0.17, 0.36, 0.6), (0.08, 0.2, 0.74), (0.04, 0.07, 0.87)], 0.022, n=5)
    kit.cable(p, RUBBER, [(0.37, 0.45, 0.455), (0.4, 0.37, 0.5), (0.3, 0.22, 0.36), (0.1, 0.1, 0.45), (0.02, 0.03, 0.62)], 0.018, n=4)


@piece("RayGun01")
def ray_gun():
    """Ray gun on a tripod, 0.90 x 1.60 x 1.60. Teal tripod and column; a turning yoke (Yaw) with an elevating wheel; a brass barrel (Barrel,
    rides on the yoke) with three copper discs growing toward the muzzle, a ruby in brass claws, a glass charge chamber with a lit core
    behind, a sight and two wooden hand grips; an accumulator case on the floor cabled to the collar."""
    p = kit.Prop("ML_RayGun_01")
    _tripod(p)
    _yoke(p)
    with p.part("Barrel", pivot=(0, 0, TRUN_Z), kind=HINGE, axis="x", limit=-20, on="Yaw"):
        kit.disc(p, IRON, (0, 0, TRUN_Z), 0.058, 0.3 + 2 * kit.SEAT, axis=ACROSS, n=7)
        _barrel_discs(p)
        _chamber(p)
    _power_pack(p)
    kit.lamp(p, "Ruby", (0.0, -0.92, TRUN_Z), "red", flicker=True)
    p.emit(SOUND, HUM, pos=(0.3, 0.3, 0.3), event=HUM_EVENT, loop=True, loudness=0.25, when="on")
    p.emit(SWITCH, POWER, pos=(0.3, 0.15, 0.24), controls=["Ruby", HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- shrink ray --------------------------------------------------------------------------------------------------------------------

NECK = (0.0, 0.38, 1.72)
STAGE_Y = -0.58
MOUTH = Vector((0.0, -0.14, 1.66))                    # the centre of the dish's mouth
AIM = Vector((0.0, -0.53, -0.848))                    # 32 degrees forward of straight down, at the stage
APEX = MOUTH - AIM * 0.2


def _cart(p):
    """The wheeled iron frame and its plank deck."""
    for side in (-1, 1):
        _bar(p, IRON, (side * 0.36 - 0.03, -0.72, 0.17), (side * 0.36 + 0.03, 0.66, 0.245))
        for y in (-0.52, 0.48):
            _wheel(p, (side * 0.51, y, 0.19), 0.19)
    for y in (-0.52, 0.48):
        kit.disc(p, STEEL, (0, y, 0.19), 0.022, 1.0, axis=ACROSS, n=6)
    kit.block(p, OAK, (-0.41, -0.76, 0.235), (0.41, 0.7, 0.295), cut=0.035)
    for y in (-0.73, 0.67):
        _bar(p, BRASS, (-0.3, y - 0.012, 0.29), (0.3, y + 0.012, 0.307))
    kit.sweep(p, BRASS, [(-0.3, 0.69, 0.27), (-0.3, 0.77, 0.55), (0.3, 0.77, 0.55), (0.3, 0.69, 0.27)], 0.019, n=5)


def _little_stage(p):
    """The round lit stage and the chair that has already been shrunk."""
    y = STAGE_Y
    kit.turned(p, [(0.29, 0.14), (0.33, 0.09), (0.45, 0.09)], [IRON, IRON], origin=(0, y, 0), n=8)
    kit.turned(p, [(0.44, 0.24), (0.47, 0.28), (0.52, 0.27)], [BRASS, BRASS], origin=(0, y, 0), n=12)
    loop = [(0.515, 0.23), (0.532, 0.215), (0.532, 0.17), (0.515, 0.155)]
    kit.ring_solid(p, GREEN, (0, y, 0), UP, loop, n=12)
    for dx in (-0.038, 0.038):
        for dy in (-0.035, 0.035):
            _bar(p, OAK_DARK, (dx - 0.01, y + dy - 0.01, 0.515), (dx + 0.01, y + dy + 0.01, 0.6))
    _bar(p, "barn_red", (-0.055, y - 0.052, 0.595), (0.055, y + 0.052, 0.62))
    _bar(p, OAK_DARK, (-0.052, y + 0.03, 0.615), (0.052, y + 0.05, 0.74))


def _mast_and_coils(p):
    """The two-sided mast that carries the head, and the tall winding behind it."""
    for side in (-1, 1):
        xs = sorted((side * 0.12, side * 0.17))
        outline = [(0.2, 0.285), (0.56, 0.285), (0.44, 1.78), (0.32, 1.78)]
        kit.prism(p, MUSTARD, outline, xs[0], xs[1], plane="x")
        kit.disc(p, BRASS, (side * 0.18, NECK[1], NECK[2]), 0.06, 0.035, axis=ACROSS, n=7)
    kit.disc(p, STEEL, NECK, 0.018, 0.31, axis=ACROSS, n=6)
    _bar(p, IRON, (-0.13, 0.33, 0.85), (0.13, 0.43, 0.91))
    kit.turned(p, [(0.29, 0.1), (0.34, 0.06), (1.12, 0.055)], [PORCELAIN, PORCELAIN], origin=(0, 0.6, 0), n=6)
    for i in range(5):
        kit.torus(p, COPPER, (0, 0.6, 0.42 + 0.14 * i), 0.074, 0.03, n=8, m=3)
    kit.ball(p, BRASS, (0, 0.6, 1.15), 0.065, n=7)
    kit.cable(p, RUBBER, [(0.0, 0.62, 1.17), (0.05, 0.55, 1.33), (0.145, 0.4, 1.45)], 0.018, n=4)


def _dish_head(p):
    """The boom with its counterweight and the great reflector aimed at the stage, its emitter on three struts in front."""
    kit.disc(p, IRON, NECK, 0.05, 0.24 - 2 * kit.SEAT, axis=ACROSS, n=7)
    kit.sweep(p, IRON, [(0, 0.66, 1.72), NECK, APEX - AIM * 0.03], 0.038, n=5)
    kit.disc(p, DARK, (0, 0.69, 1.72), 0.105, 0.1, axis=BACK_WAY, n=7)
    profile = [(0.0, 0.11), (0.05, 0.27), (0.12, 0.39), (0.2, 0.46), (0.23, 0.45), (0.205, 0.415), (0.17, 0.34), (0.15, 0.31),
               (0.08, 0.2), (0.035, 0.08)]
    colours = [COPPER, COPPER, COPPER, BRASS, BRASS, STEEL, COPPER, STEEL, STEEL]
    kit.turned(p, profile, colours, origin=APEX, axis=AIM, n=12, caps=(COPPER, STEEL))
    kit.turned(p, [(-0.06, 0.05), (-0.03, 0.11), (0.012, 0.12)], [BRASS, BRASS], origin=APEX, axis=AIM, n=6)
    kit.turned(p, [(0.02, 0.05), (0.27, 0.018), (0.3, 0.045), (0.33, 0.03)], [BRASS] * 3, origin=APEX, axis=AIM, n=6)
    tip = APEX + AIM * 0.36
    kit.ball(p, GREEN, tip, 0.055, n=6)
    for point in kit.ring_at(APEX + AIM * 0.205, AIM, 0.435, 3, phase=0.5):
        kit.sweep(p, BRASS, [point, tip - AIM * 0.03], 0.012, n=4)


def _controls(p):
    """The control box at the back corner: gauge, two levers on top and leads to the winding."""
    kit.block(p, MUSTARD, (0.15, 0.47, 0.285), (0.39, 0.67, 0.74), cut=0.022)
    kit.block(p, IRON, (0.135, 0.455, 0.73), (0.405, 0.685, 0.77), cut=0.012)
    _gauge(p, (0.27, 0.455, 0.6), 0.075, 2.0)
    _gauge_pipe(p, (0.27, 0.455, 0.6), 0.075, 0.03)
    kit.slab(p, IRON, (0.392, 0.57, 0.5), BACK_WAY, UP, kit.oblong(IRON, 0, 0, 0.14, 0.2, 0.015)[1],
             kit.bar_marks(BLACK, 0.0, 0.0, 0.1, 0.14, 4), depth=0.012)
    for x in (0.166, 0.374):
        _bar(p, IRON, (x - 0.008, 0.545, 0.76), (x + 0.008, 0.595, 0.826))
    kit.disc(p, BRASS, (0.27, 0.57, 0.81), 0.009, 0.214, axis=ACROSS, n=5)
    with p.part("Lever", pivot=(0.27, 0.57, 0.81), kind=HINGE, axis="x", limit=55):
        for x in (0.21, 0.33):
            _knob_lever(p, (x, 0.57, 0.81), (0.0, 0.25, 1.0), 0.2)
    kit.cable(p, RUBBER, [(0.17, 0.57, 0.45), (0.1, 0.64, 0.36), (0.03, 0.62, 0.33)], 0.022, n=4)


@piece("ShrinkRay01")
def shrink_ray():
    """Shrink ray, 1.10 x 1.60 x 2.00. Iron cart on four spoked wheels with a plank deck and push bar; a lit round stage with a tiny chair on
    it at the front; mustard mast with a tall copper winding behind; a boom (Head) with a counterweight and a copper dish 0.92 across looking
    down, emitter ball in it; a control box with two levers (Lever) at the back corner."""
    p = kit.Prop("ML_ShrinkRay_01")
    _cart(p)
    _little_stage(p)
    _mast_and_coils(p)
    with p.part("Head", pivot=NECK, kind=HINGE, axis="x", limit=-26):
        _dish_head(p)
    _controls(p)
    kit.lamp(p, "Ray", tuple(APEX + AIM * 0.395), "green", flicker=True)
    p.emit(SOUND, HUM, pos=(0.0, 0.6, 0.8), event=HUM_EVENT, loop=True, loudness=0.35, when="on")
    p.emit(SWITCH, POWER, pos=(0.27, 0.57, 0.99), controls=["Ray", HUM], action=PULL, by=ALL_HANDS)
    return p


# ---- time chair --------------------------------------------------------------------------------------------------------------------

HOOP_Z, HOOP_WIDE, HOOP_TALL, HOOP_LEAN = 1.0, 0.82, 0.84, radians(52)
DIAL_X, DIAL_Y, DIAL_Z, DIAL_R = 0.35, -0.37, 0.84, 0.19
DIAL_YAW = radians(35)          # the great dial stands at a front corner, turned toward the seat


def _skids(p):
    """Two oak skids shod with copper, turned up at both ends, and the deck across them."""
    for side in (-1, 1):
        x = side * 0.42
        _bar(p, OAK_DARK, (x - 0.045, -0.64, 0.0), (x + 0.045, 0.64, 0.07))
        for end in (-1, 1):
            kit.sweep(p, COPPER, [(x, end * 0.62, 0.035), (x, end * 0.74, 0.06), (x, end * 0.77, 0.16)], [0.036, 0.03, 0.018], n=5)
    kit.prism(p, OAK, kit.chamfered(0.0, 0.0, 0.54, 0.6, 0.18), 0.06, 0.13)
    kit.prism(p, BRASS, kit.chamfered(0.0, 0.0, 0.47, 0.53, 0.16), 0.12, 0.148)


def _seat(p):
    """The deep buttoned chair: turned legs, cushion, tall winged back with its buttons, rolled arms."""
    for x in (-0.22, 0.22):
        for y in (-0.16, 0.26):
            kit.turned(p, [(0.14, 0.022), (0.2, 0.04), (0.25, 0.024), (0.4, 0.036)], [OAK_DARK] * 3, origin=(x, y, 0), n=6)
    _bar(p, OAK_DARK, (-0.27, -0.22, 0.37), (0.27, 0.33, 0.43))
    kit.block(p, SEAT_CLOTH, (-0.25, -0.24, 0.42), (0.25, 0.3, 0.53), cut=0.05)
    outline = [(-0.25, 0.42), (0.25, 0.42), (0.27, 1.14), (0.17, 1.27), (-0.17, 1.27), (-0.27, 1.14)]
    kit.prism(p, OAK_DARK, outline, 0.3, 0.37, plane="y")
    buttons = [kit.dot_mark(BRASS, x, z, 0.018, 4) for z, xs in ((0.72, (-0.11, 0.0, 0.11)), (0.87, (-0.055, 0.055)),
                                                                (1.02, (-0.11, 0.0, 0.11))) for x in xs]
    pad = [(-0.21, 0.54), (0.21, 0.54), (0.23, 1.12), (0.14, 1.22), (-0.14, 1.22), (-0.23, 1.12)]
    kit.slab(p, SEAT_CLOTH, (0.0, 0.25, 0.0), ACROSS, UP, pad, buttons, depth=0.06)
    for side in (-1, 1):
        kit.sweep(p, OAK_DARK, [(side * 0.27, -0.17, 0.4), (side * 0.27, -0.17, 0.68)], 0.022, n=5)
        kit.disc(p, SEAT_CLOTH, (side * 0.27, 0.07, 0.69), 0.05, 0.54, axis=BACK_WAY, n=6)
        kit.disc(p, BRASS, (side * 0.27, -0.21, 0.69), 0.034, 0.025, axis=BACK_WAY, n=6)


def _hoop_point(side, share):
    """A point of one of the two crossed hoops: `share` of the way round from the top."""
    a = 2 * pi * share
    reach = HOOP_WIDE * sin(a)
    return Vector((reach * sin(side * HOOP_LEAN), reach * cos(side * HOOP_LEAN), HOOP_Z + HOOP_TALL * cos(a)))


def _hoops(p):
    """The two crossed brass hoops with copper windings on their shoulders, their struts to the deck and the crown."""
    for side in (-1, 1):
        ring = [_hoop_point(side, i / 22) for i in range(23)]
        kit.sweep(p, BRASS, ring, 0.026, n=5)
        for share in (0.16, 0.34, 0.66, 0.84):
            path = [_hoop_point(side, share + step) for step in (-0.028, 0.0, 0.028)]
            kit.sweep(p, COPPER, path, 0.047, n=6)
        for share in (0.39, 0.61):
            at = _hoop_point(side, share)
            kit.sweep(p, IRON, [(at.x * 0.8, at.y * 0.8, 0.13), at], 0.022, n=5)
    top = HOOP_Z + HOOP_TALL
    kit.turned(p, [(top - 0.045, 0.06), (top + 0.02, 0.07), (top + 0.04, 0.03)], [BRASS, BRASS], n=7)
    kit.ball(p, AMBER, (0, 0, top + 0.075), 0.055, n=7)


def _great_dial(p):
    """The two-faced dial on its column at the front corner across from the lever, and the three hands that spin on each face."""
    along = Vector((cos(DIAL_YAW), sin(DIAL_YAW), 0.0))
    back = Vector((-along.y, along.x, 0.0))
    hub = Vector((DIAL_X, DIAL_Y, DIAL_Z))
    kit.turned(p, [(0.12, 0.08), (0.19, 0.036), (0.65, 0.03), (0.68, 0.048)], [BRASS, IRON, BRASS], origin=(DIAL_X, DIAL_Y, 0), n=6)
    loop = [(-0.055, DIAL_R), (0.055, DIAL_R), (0.055, DIAL_R - 0.036), (-0.055, DIAL_R - 0.036)]
    kit.ring_solid(p, BRASS, hub, back, loop, n=14)
    for way in (-1, 1):
        marks = [kit.dot_mark(RED if k % 3 == 0 else BLACK, 0.124 * cos(pi * k / 6), 0.124 * sin(pi * k / 6), 0.014, 4)
                 for k in range(12)]
        kit.slab(p, FACE, hub + back * (way * 0.042), along * -way, UP, kit.circle(20, DIAL_R - 0.03), marks, depth=0.04)
    with p.part("Dial", pivot=hub, kind=SPIN, axis=tuple(back), limit=360):
        for way in (-1, 1):
            face = hub + back * (way * 0.042)
            kit.disc(p, IRON, face + back * (way * (0.022 - kit.SEAT)), 0.026, 0.044, axis=back, n=6)
            for angle, length, colour, lift in ((1.6, 0.128, BLACK, 0.016), (0.1, 0.09, BLACK, 0.027), (3.9, 0.112, RED, 0.038)):
                root = face + back * (way * lift)
                tip = root + along * (length * cos(angle)) + Vector((0.0, 0.0, length * sin(angle)))
                kit.sweep(p, colour, [root, tip], [0.01, 0.005], n=4)


def _time_lever(p):
    """The quadrant pedestal at the sitter's hand with its long lever."""
    x = -0.43
    kit.turned(p, [(0.13, 0.08), (0.18, 0.035), (0.45, 0.03)], [IRON, IRON], origin=(x, -0.05, 0), n=6)
    for dx in (-0.034, 0.034):
        outline = [(-0.19, 0.5), (0.09, 0.5), (0.03, 0.59), (-0.13, 0.59)]
        kit.prism(p, BRASS, outline, x + dx - 0.01, x + dx + 0.01, plane="x")
    _bar(p, IRON, (x - 0.045, -0.13, 0.44), (x + 0.045, 0.03, 0.505))
    kit.disc(p, IRON, (x, -0.05, 0.55), 0.009, 0.09, axis=ACROSS, n=5)
    with p.part("Lever", pivot=(x, -0.05, 0.55), kind=HINGE, axis="x", limit=40):
        _knob_lever(p, (x, -0.05, 0.55), (0.0, 0.1, 1.0), 0.38)


def _time_cell(p):
    """The charge cell behind the chair: an amber crystal in glass between brass caps, leads to the chair and both hoops."""
    y = 0.49
    kit.turned(p, [(0.14, 0.11), (0.2, 0.11), (0.23, 0.085)], [BRASS, BRASS], origin=(0, y, 0), n=7)
    kit.glass(p, [(0.22, 0.075), (0.62, 0.075)], origin=(0, y, 0), n=7)
    kit.crystal(p, AMBER, (0, y, 0.22), UP, 0.043, 0.41, n=5, tip=0.25)
    kit.turned(p, [(0.61, 0.09), (0.66, 0.09), (0.7, 0.04)], [BRASS, BRASS], origin=(0, y, 0), n=7)
    kit.cable(p, RUBBER, [(0.0, y, 0.69), (0.0, y - 0.03, 0.8), (0.0, 0.34, 0.86)], 0.022, n=5)
    for side in (-1, 1):
        kit.cable(p, RUBBER, [(side * 0.09, y, 0.18), (side * 0.24, y - 0.02, 0.17), (side * 0.3, 0.36, 0.16), (side * 0.2, 0.16, 0.16)],
                  0.022, n=4)


@piece("TimeChair01")
def time_chair():
    """Time machine chair, 1.40 x 1.55 x 1.90. Two copper-shod skids and a deck; a buttoned green chair; two crossed brass hoops with copper
    windings and an amber crown ball over it; a two-faced dial on a column at the front corner across from the lever with three spinning hands (Dial); a long lever (Lever) at
    the sitter's right hand; an amber crystal cell behind."""
    p = kit.Prop("ML_TimeChair_01")
    _skids(p)
    _seat(p)
    _hoops(p)
    _great_dial(p)
    _time_lever(p)
    _time_cell(p)
    kit.lamp(p, "Crown", (0.03, 0.0, HOOP_Z + HOOP_TALL + 0.065), "warm", flicker=True)
    p.emit(SOUND, HUM, pos=(0.0, 0.45, 0.45), event=HUM_EVENT, loop=True, loudness=0.35, when="on")
    p.emit(SWITCH, POWER, pos=(-0.43, -0.09, 0.94), controls=["Crown", HUM], action=PULL, by=ALL_HANDS)
    return p


# ---- transporters ------------------------------------------------------------------------------------------------------------------

DECK = 0.2
ARM_ANGLES = (90, 210, 330)
RING_Z, RING_R = 2.42, 0.43
POST_XY = (0.57, -0.58)


def _lit_stage(p, body, grid):
    """Two round steps and the grid of lit squares in the top."""
    kit.turned(p, [(0.0, 0.66), (0.075, 0.66), (0.1, 0.63)], [body, BRASS], n=14)
    kit.turned(p, [(0.09, 0.57), (0.175, 0.57), (DECK, 0.54)], [body, BRASS], n=14)
    step = 0.15
    cells = [kit.oblong(grid, i * step, j * step, 0.115, 0.115) for i in range(-3, 4) for j in range(-3, 4)
             if sqrt(i * i + j * j) * step < 0.4]
    kit.slab(p, IRON, (0, 0, DECK + 0.014), ACROSS, (0, 1, 0), kit.circle(20, 0.5), cells, depth=0.026)


def _ring_lamp(p, glow):
    """The ring over the stage with its lit underside and a ball insulator over each arm."""
    kit.torus(p, BRASS, (0, 0, RING_Z), RING_R, 0.058, n=16, m=4)
    loop = [(-0.078, RING_R - 0.03), (-0.04, RING_R - 0.04), (-0.04, RING_R + 0.04), (-0.078, RING_R + 0.03)]
    kit.ring_solid(p, glow, (0, 0, RING_Z), UP, loop, n=16)
    for angle in ARM_ANGLES:
        a = radians(angle)
        x, y = RING_R * cos(a), RING_R * sin(a)
        _insulator(p, x, y, RING_Z + 0.04, RING_Z + 0.14, 0.055)
        kit.ball(p, COPPER, (x, y, RING_Z + 0.158), 0.038, n=6)


def _curved_arms(p, body):
    """Three arms that bow out from the stage and hook in to the ring, each with a winding."""
    path = ((0.6, 0.05), (0.7, 0.4), (0.75, 1.05), (0.72, 1.7), (0.62, 2.18), (0.45, RING_Z))
    for angle in ARM_ANGLES:
        a = radians(angle)
        way = Vector((cos(a), sin(a), 0.0))
        kit.sweep(p, body, [way * r + Vector((0, 0, z)) for r, z in path], [0.06, 0.055, 0.048, 0.045, 0.042, 0.04], n=6)
        kit.disc(p, IRON, way * 0.62 + Vector((0, 0, 0.09)), 0.1, 0.18, n=6)
        for z, r in ((0.84, 0.732), (0.99, 0.745), (1.14, 0.747)):
            kit.torus(p, COPPER, way * r + Vector((0, 0, z)), 0.056, 0.028, n=7, m=3)
        _insulator(p, way.x * 0.75, way.y * 0.75, 1.38, 1.56, 0.085, ribs=3)


def _send_post(p):
    """The control post with its slanted head, gauge and lever, and the coil round its foot, cabled to the stage."""
    x, y = POST_XY
    kit.turned(p, [(0.0, 0.11), (0.05, 0.11), (0.09, 0.05)], [IRON, IRON], origin=(x, y, 0), n=7)
    kit.turned(p, [(0.05, 0.036), (0.88, 0.03)], TEAL, origin=(x, y, 0), n=6)
    for i in range(3):
        kit.torus(p, COPPER, (x, y, 0.13 + 0.09 * i), 0.047, 0.022, n=8, m=3)
    kit.block(p, TEAL, (x - 0.11, y - 0.07, 0.86), (x + 0.11, y + 0.07, 1.07), cut=0.025)
    _gauge(p, (x - 0.02, y - 0.082, 0.965), 0.062, 0.9)
    _gauge_pipe(p, (x - 0.02, y - 0.082, 0.965), 0.062, 0.03)
    _bar(p, IRON, (x + 0.1, y - 0.03, 0.93), (x + 0.135, y + 0.03, 0.99))
    kit.disc(p, BRASS, (x + 0.148, y, 0.96), 0.009, 0.04, axis=ACROSS, n=5)
    with p.part("Lever", pivot=(x + 0.155, y, 0.96), kind=HINGE, axis="x", limit=70):
        _knob_lever(p, (x + 0.155, y, 0.96), (0.0, -0.45, 1.0), 0.2)
    kit.cable(p, RUBBER, [(x - 0.05, y + 0.03, 0.14), (x - 0.12, y + 0.1, 0.05), (0.3, -0.42, 0.05)], 0.022, n=5)


@piece("Transporter01")
def transporter_send():
    """Transporter, sending, 1.45 x 1.50 x 2.60. Two round steps with a grid of lit squares; three arms bowing out and hooking in to a brass
    ring lamp, each with a copper winding and an insulator stack; a control post at the front corner with a gauge, a lever (Lever) and a coil
    round its foot."""
    p = kit.Prop("ML_Transporter_01")
    _lit_stage(p, DARK, CYAN)
    _curved_arms(p, TEAL)
    _ring_lamp(p, CYAN)
    _send_post(p)
    for seed, angle in enumerate(ARM_ANGLES, 3):
        a = radians(angle + 60)
        kit.spark(p, (RING_R * cos(a), RING_R * sin(a), RING_Z - 0.06), (0.22 * cos(a), 0.22 * sin(a), DECK + 0.008), seed, CYAN,
                  radius=0.008, kinks=9, jitter=0.05)
    kit.lamp(p, "Beam", (0.0, RING_R, RING_Z - 0.07), "cool", flicker=True)
    p.emit(SOUND, HUM, pos=(0.0, 0.0, 1.2), event=HUM_EVENT, loop=True, loudness=0.4, when="on")
    p.emit(SWITCH, POWER, pos=(POST_XY[0] + 0.15, POST_XY[1] - 0.1, 1.15), controls=["Beam", HUM], action=PULL, by=ALL_HANDS)
    return p


def _square_arms(p, body):
    """Three square uprights with flat brass collars and braced arms straight in to the ring."""
    for angle in ARM_ANGLES:
        a = radians(angle)
        way = Vector((cos(a), sin(a), 0.0))
        side = Vector((-sin(a), cos(a), 0.0))

        def strut(colour, r0, z0, r1, z1, half, way=way, side=side):
            start, end = way * r0 + Vector((0, 0, z0)), way * r1 + Vector((0, 0, z1))
            along = (end - start).normalized()
            across = side.cross(along)
            rings = [[at + side * (half * i) + across * (half * j) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                     for at in (start, end)]
            kit.loft(p, rings, colour)

        strut(body, 0.7, 0.0, 0.7, RING_Z + 0.045, 0.048)
        strut(body, 0.71, RING_Z, RING_R, RING_Z, 0.04)
        strut(IRON, 0.69, 2.08, 0.5, RING_Z, 0.024)
        strut(IRON, 0.7, 0.0, 0.7, 0.14, 0.09)
        strut(IRON, 0.69, 0.14, 0.56, 0.14, 0.035)
        for z in (0.75, 1.45, 2.05):
            strut(BRASS, 0.7, z, 0.7, z + 0.07, 0.064)


def _screen_post(p):
    """The post with a little screen showing the arrival's trace, two knobs and a cable to the stage."""
    x, y = POST_XY
    kit.turned(p, [(0.0, 0.12), (0.05, 0.12), (0.1, 0.045), (0.92, 0.032)], [IRON, IRON, DARK], origin=(x, y, 0), n=7)
    kit.block(p, MUSTARD, (x - 0.15, y - 0.09, 0.9), (x + 0.15, y + 0.09, 1.2), cut=0.035)
    kit.block(p, IRON, (x - 0.06, y - 0.05, 1.19), (x + 0.06, y + 0.05, 1.23), cut=0.012)
    screen = [kit.wave_mark(GREEN, 0.0, 0.0, 0.18, 0.09, 0.014)]
    kit.slab(p, "shadow", (x, y - 0.098, 1.08), ACROSS, UP, kit.oblong("shadow", 0, 0, 0.22, 0.14, 0.035)[1], screen, depth=0.014)
    for dx in (-0.06, 0.06):
        kit.disc(p, BRASS, (x + dx, y - 0.096, 0.955), 0.026, 0.028, axis=BACK_WAY, n=6)
    kit.cable(p, RUBBER, [(x, y + 0.06, 0.94), (x - 0.02, y + 0.13, 0.6), (x - 0.12, y + 0.12, 0.05), (0.3, -0.42, 0.05)], 0.022, n=5)


def _arrival(p):
    """A see-through figure half arrived: legs, body, arms and head, with lit slices still settling through it."""
    foot = DECK + 0.005
    for side in (-1, 1):
        kit.turned(p, [(foot, 0.078), (foot + 0.08, 0.05), (0.85, 0.075)], GHOST, origin=(side * 0.085, 0, 0), n=6)
        kit.sweep(p, GHOST, [(side * 0.15, 0, 1.42), (side * 0.27, 0, 1.14), (side * 0.3, -0.02, 0.86)], [0.062, 0.048, 0.038], n=5)
    kit.turned(p, [(0.8, 0.16), (1.0, 0.13), (1.36, 0.2), (1.47, 0.16), (1.52, 0.06)], GHOST, n=7, squash=0.66)
    kit.turned(p, [(1.5, 0.05), (1.58, 0.05)], GHOST, n=6)
    kit.ball(p, GHOST, (0, 0, 1.685), 0.12, n=7)
    for z, r, squash in ((0.42, 0.19, 0.6), (0.92, 0.19, 0.75), (1.66, 0.16, 1.0)):
        kit.turned(p, [(z, r), (z + 0.022, r)], GREEN, n=10, squash=squash)


@piece("Transporter02")
def transporter_receive():
    """Transporter, receiving, 1.45 x 1.50 x 2.60. The same round steps with a grid of green squares; three square uprights with braced flat
    arms to the ring; a post with a screen showing a trace; a see-through figure arriving in lit slices, three sparks from the ring to its
    head."""
    p = kit.Prop("ML_Transporter_02")
    _lit_stage(p, DARK, GREEN)
    _square_arms(p, BLUE)
    _ring_lamp(p, GREEN)
    _screen_post(p)
    _arrival(p)
    for seed, angle in enumerate(ARM_ANGLES, 8):
        a = radians(angle + 60)
        kit.spark(p, (RING_R * cos(a), RING_R * sin(a), RING_Z - 0.06), (0.05 * cos(a), 0.05 * sin(a), 1.79), seed, GREEN,
                  radius=0.009, kinks=5, jitter=0.05)
    kit.lamp(p, "Arrival", (0.0, 0.0, 1.81), "green", flicker=True)
    p.emit(SOUND, ZAP, pos=(0.0, 0.0, 1.4), event=ZAP_EVENT, loop=True, loudness=0.35, when="on")
    p.emit(SWITCH, POWER, pos=(POST_XY[0], POST_XY[1] - 0.14, 0.955), controls=["Arrival", ZAP], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- robot being built -------------------------------------------------------------------------------------------------------------

BODY_Y = -0.02
HATCH_Y, HATCH_Z = -0.345, 1.02
DOOR_Y = HATCH_Y + 0.012 - 0.013 + kit.SEAT          # the shut door's middle: its back on the face of the hatch frame


def _gantry(p):
    """The plank base, two iron posts with feet and braces, the top beam, the jib and the chains."""
    kit.block(p, OAK, (-0.46, -0.4, 0.0), (0.46, 0.4, 0.06), cut=0.025)
    for side in (-1, 1):
        x = side * 0.42
        _bar(p, IRON, (x - 0.03, 0.17, 0.05), (x + 0.03, 0.23, 1.88))
        kit.sweep(p, IRON, [(x, -0.14, 0.06), (x, 0.19, 0.55)], 0.024, n=4)
        kit.sweep(p, IRON, [(x, 0.36, 0.06), (x, 0.21, 0.55)], 0.024, n=4)
        kit.sweep(p, IRON, [(x, 0.2, 1.55), (x * 0.55, 0.2, 1.84)], 0.022, n=4)
    _bar(p, IRON, (-0.47, 0.16, 1.82), (0.47, 0.24, 1.9))
    _bar(p, IRON, (0.33, -0.19, 1.84), (0.39, 0.19, 1.885))
    kit.bolts(p, BRASS, [(x, 0.16, 1.86) for x in (-0.42, -0.14, 0.14, 0.42)], 0.018, 0.018, axis=BACK_WAY)


def _chain(p, x, y, top, bottom):
    """A chain of flat links from `top` down to `bottom`, turned a quarter link by link."""
    count = max(int((top - bottom) / 0.085), 1)
    step = (top - bottom) / count
    for i in range(count):
        axis = (1, 0, 0) if i % 2 else (0, 1, 0)
        kit.torus(p, STEEL, (x, y, bottom + step * (i + 0.5)), step * 0.62, 0.008, axis=axis, n=5, m=3)


def _legs(p):
    """Two piston legs on broad iron boots and the hip block."""
    for side in (-1, 1):
        x = side * 0.14
        kit.block(p, IRON, (x - 0.095, -0.24, 0.05), (x + 0.095, 0.09, 0.14), cut=0.04)
        kit.turned(p, [(0.13, 0.075), (0.18, 0.045)], BRASS, origin=(x, BODY_Y, 0), n=7)
        kit.turned(p, [(0.16, 0.055), (0.4, 0.055)], COPPER, origin=(x, BODY_Y, 0), n=7)
        kit.disc(p, BRASS, (x, BODY_Y, 0.42), 0.062, 0.14, axis=ACROSS, n=7)
        kit.turned(p, [(0.44, 0.032), (0.68, 0.032)], STEEL, origin=(x, BODY_Y, 0), n=6)
        kit.turned(p, [(0.43, 0.05), (0.54, 0.042)], DARK, origin=(x, BODY_Y, 0), n=6)
    kit.block(p, DARK, (-0.23, -0.17, 0.64), (0.23, 0.13, 0.74), cut=0.035)


def _boiler_chest(p):
    """The riveted boiler body, its front hatch frame with the cogs inside, the hinge lug and the empty shoulder."""
    profile = [(0.72, 0.2), (0.76, 0.26), (1.3, 0.26), (1.37, 0.21), (1.42, 0.1)]
    kit.turned(p, profile, COPPER, origin=(0, BODY_Y, 0), n=12)
    for z in (0.79, 1.27):
        kit.torus(p, BRASS, (0, BODY_Y, z), 0.262, 0.017, n=12, m=3)
        kit.bolts(p, BRASS, [(0.277 * cos(a), BODY_Y + 0.277 * sin(a), z) for a in (-2.4, -0.75, 0.5, 2.6)],
                  0.016, 0.014, axis=UP)
    loop = [(HATCH_Y + 0.012, 0.19), (-0.23, 0.19), (-0.23, 0.15), (HATCH_Y + 0.012, 0.15)]
    kit.ring_solid(p, BRASS, (0, 0, HATCH_Z), BACK_WAY, loop, n=12)
    kit.disc(p, IRON, (0, -0.27, HATCH_Z), 0.16, 0.05, axis=BACK_WAY, n=12)
    for x, z, r, colour in ((-0.045, 0.05, 0.075, BRASS), (0.064, -0.02, 0.055, STEEL), (-0.01, -0.082, 0.048, COPPER)):
        kit.disc(p, colour, (x, -0.307, HATCH_Z + z), r * 0.8, 0.028, axis=BACK_WAY, n=7)
        for k in range(6):
            a = pi * k / 3
            p.box(colour, (x + r * 0.84 * cos(a), -0.307, HATCH_Z + z + r * 0.84 * sin(a)), (r * 0.26, 0.022, r * 0.26),
                  rot=(0, -a * 180 / pi, 0))
        kit.disc(p, IRON, (x, -0.321, HATCH_Z + z), r * 0.22, 0.018, axis=BACK_WAY, n=5)
    _bar(p, BRASS, (-0.222, -0.34, HATCH_Z - 0.035), (-0.17, -0.3, HATCH_Z + 0.035))
    kit.disc(p, BRASS, (0.25, BODY_Y, 1.23), 0.095, 0.05, axis=ACROSS, n=8)
    kit.disc(p, IRON, (0.262, BODY_Y, 1.23), 0.055, 0.032, axis=ACROSS, n=7)
    for dy, colour in ((-0.025, RED), (0.028, BLACK)):
        kit.cable(p, colour, [(0.25, BODY_Y + dy, 1.23), (0.31, BODY_Y + dy - 0.02, 1.2), (0.31, BODY_Y + dy - 0.03, 1.09)], 0.012, n=4)


def _hatch(p):
    """The round chest door on its hinge, with a little window of rivets and a latch knob."""
    with p.part("ChestDoor", pivot=(-0.2, DOOR_Y - 0.007, HATCH_Z), kind=HINGE, axis="z", limit=-165, rest=-150):
        kit.disc(p, COPPER, (0, DOOR_Y, HATCH_Z), 0.168, 0.026, axis=BACK_WAY, n=12)
        kit.torus(p, BRASS, (0, DOOR_Y - 0.013, HATCH_Z), 0.11, 0.014, axis=BACK_WAY, n=12, m=3)
        _bar(p, BRASS, (-0.202, DOOR_Y - 0.012, HATCH_Z - 0.025), (-0.13, DOOR_Y + 0.004, HATCH_Z + 0.025))
        kit.disc(p, BRASS, (-0.2, DOOR_Y - 0.007, HATCH_Z), 0.016, 0.09, n=6)
        kit.ball(p, IRON, (0.12, DOOR_Y - 0.02, HATCH_Z), 0.021, n=6)


def _arm(p, x, shoulder_z, y):
    """One arm from its shoulder ball down to a three-fingered claw."""
    kit.ball(p, BRASS, (x, y, shoulder_z), 0.072, n=7)
    kit.turned(p, [(shoulder_z - 0.26, 0.042), (shoulder_z - 0.04, 0.052)], COPPER, origin=(x, y, 0), n=7)
    kit.ball(p, DARK, (x, y, shoulder_z - 0.27), 0.052, n=6)
    kit.turned(p, [(shoulder_z - 0.5, 0.062), (shoulder_z - 0.47, 0.06), (shoulder_z - 0.29, 0.038)], [BRASS, COPPER], origin=(x, y, 0),
               n=7)
    wrist = Vector((x, y, shoulder_z - 0.53))
    kit.ball(p, DARK, wrist, 0.048, n=6)
    for a in (pi / 2, pi * 7 / 6, pi * 11 / 6):
        out = Vector((cos(a), sin(a), 0.0))
        kit.sweep(p, IRON, [wrist + out * 0.02, wrist + out * 0.068 + Vector((0, 0, -0.055)), wrist + out * 0.026 + Vector((0, 0, -0.125))],
                  [0.02, 0.017, 0.008], n=4)


def _head(p):
    """The wide low head with two headlamp eyes, a grille mouth, a stovepipe and a lifting eye."""
    kit.turned(p, [(1.39, 0.1), (1.43, 0.075), (1.5, 0.075)], [DARK, DARK], origin=(0, BODY_Y, 0), n=7)
    kit.block(p, DARK, (-0.22, -0.18, 1.48), (0.22, 0.13, 1.71), cut=0.055)
    kit.block(p, COPPER, (-0.18, -0.14, 1.7), (0.18, 0.09, 1.735), cut=0.03)
    for x in (-0.105, 0.105):
        kit.turned(p, [(0.16, 0.08), (0.235, 0.083), (0.235, 0.06), (0.2, 0.058)], [BRASS] * 3, origin=(x, 0, 1.615), axis=FRONT, n=8,
                   caps=(BRASS, BRASS))
        kit.turned(p, [(0.19, 0.062), (0.233, 0.05), (0.25, 0.022)], [AMBER, AMBER], origin=(x, 0, 1.615), axis=FRONT, n=8)
    teeth = kit.bar_marks(BLACK, 0.0, 0.0, 0.17, 0.036, 5, upright=True)
    kit.slab(p, BRASS, (0, -0.186, 1.515), ACROSS, UP, kit.oblong(BRASS, 0, 0, 0.2, 0.048, 0.01)[1], teeth, depth=0.012)
    for x in (-0.23, 0.23):
        kit.disc(p, BRASS, (x, BODY_Y, 1.59), 0.052, 0.045, axis=ACROSS, n=7)
    kit.turned(p, [(1.725, 0.028), (1.8, 0.028), (1.805, 0.045), (1.825, 0.045)], [IRON] * 3, origin=(0.12, 0.04, 0), n=6)
    kit.torus(p, STEEL, (-0.02, BODY_Y, 1.75), 0.024, 0.009, axis=BACK_WAY, n=6, m=3)


@piece("Robot01")
def robot():
    """Robot being built, 0.90 x 0.90 x 1.90. Plank base and iron gantry; a robot with piston legs, a riveted copper boiler chest with its
    round door (ChestDoor) swung open on three cogs, a wide low head with two headlamp eyes; one arm on, the empty socket trailing leads, the
    other arm hanging from a chain on the jib; a chain to the head."""
    p = kit.Prop("ML_Robot_01")
    _gantry(p)
    _legs(p)
    _boiler_chest(p)
    _hatch(p)
    _arm(p, -0.33, 1.23, BODY_Y)
    kit.disc(p, IRON, (-0.27, BODY_Y, 1.23), 0.05, 0.07, axis=ACROSS, n=6)
    _head(p)
    _chain(p, -0.02, BODY_Y, 1.825, 1.77)
    _bar(p, IRON, (-0.05, BODY_Y - 0.03, 1.815), (0.01, 0.2, 1.845))
    _arm(p, 0.36, 1.27, -0.19)
    _chain(p, 0.36, -0.17, 1.85, 1.4)
    kit.sweep(p, STEEL, [(0.36, -0.17, 1.42), (0.36, -0.2, 1.37), (0.36, -0.19, 1.31)], 0.012, n=4)
    _insulator(p, -0.42, 0.2, 1.88, 1.96, 0.045)
    kit.cable(p, RUBBER, [(-0.42, 0.2, 1.95), (-0.34, 0.31, 1.6), (-0.15, 0.3, 1.2), (-0.06, 0.2, 1.05)], 0.02, n=5, plug=BRASS)
    kit.lamp(p, "Eyes", (0.105, -0.27, 1.615), "warm")
    p.emit(SOUND, HUM, pos=(0.0, 0.0, 1.0), event=HUM_EVENT, loop=True, loudness=0.25, when="on")
    p.emit(SWITCH, POWER, pos=(0.12, -0.39, HATCH_Z), controls=["Eyes", HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- weather machine ---------------------------------------------------------------------------------------------------------------

POT_X = -0.08
MAST_X = -0.47
CUP_Z = 2.16


def _boiler(p):
    """The riveted blue boiler on three bowed iron legs, with bands and a dome."""
    for angle in (210, 330, 90):
        a = radians(angle)
        out = Vector((cos(a), sin(a), 0.0))
        at = Vector((POT_X, 0, 0))
        kit.sweep(p, IRON, [at + out * 0.3 + Vector((0, 0, 0.42)), at + out * 0.46 + Vector((0, 0, 0.22)),
                            at + out * 0.47 + Vector((0, 0, 0.03))], 0.038, n=5)
        kit.disc(p, IRON, at + out * 0.47 + Vector((0, 0, 0.022)), 0.065, 0.044, n=6)
    profile = [(0.26, 0.2), (0.34, 0.36), (1.06, 0.36), (1.18, 0.29), (1.26, 0.13)]
    kit.turned(p, profile, BLUE, origin=(POT_X, 0, 0), n=12)
    for z in (0.37, 1.04):
        kit.torus(p, BRASS, (POT_X, 0, z), 0.362, 0.022, n=12, m=3)
        kit.bolts(p, BRASS, [(POT_X + 0.383 * cos(a), 0.383 * sin(a), z) for a in (-2.4, -0.7, 0.6, 2.5)], 0.02, 0.016)


def _firebox_and_gauges(p):
    """The arched firebox door with its glowing slots, hinge straps and handle, two gauges and the side valve."""
    door = [(-0.15, -0.14), (0.15, -0.14), (0.15, 0.06), (0.09, 0.14), (-0.09, 0.14), (-0.15, 0.06)]
    kit.slab(p, IRON, (POT_X, -0.39, 0.56), ACROSS, UP, door, kit.bar_marks(AMBER, 0.0, -0.035, 0.18, 0.11, 4, upright=True),
             depth=0.07)
    for dz in (-0.08, 0.07):
        _bar(p, BRASS, (POT_X - 0.165, -0.402, 0.56 + dz - 0.014), (POT_X - 0.07, -0.38, 0.56 + dz + 0.014))
    kit.disc(p, BRASS, (POT_X + 0.11, -0.4, 0.6), 0.022, 0.04, axis=BACK_WAY, n=6)
    for x, r, angle in ((-0.15, 0.095, 2.3), (0.11, 0.072, 0.8)):
        kit.disc(p, BRASS, (POT_X + x, -0.35, 0.87), r * 0.5, 0.1, axis=BACK_WAY, n=6)
        _gauge(p, (POT_X + x, -0.415, 0.87), r, angle)
        _gauge_pipe(p, (POT_X + x, -0.415, 0.87), r, 0.08)
    hub = Vector((POT_X + 0.43, 0.0, 0.66))
    kit.disc(p, BRASS, (POT_X + 0.388, 0, 0.66), 0.035, 0.094, axis=ACROSS, n=6)
    kit.torus(p, RED, hub, 0.085, 0.016, axis=ACROSS, n=8, m=3)
    for k in range(2):
        way = Vector((0.0, cos(pi * k / 2 + 0.4), sin(pi * k / 2 + 0.4))) * 0.082
        step = Vector((0.004 * k, 0.0, 0.0))
        kit.sweep(p, RED, [hub - way + step, hub + way + step], 0.009, n=4)


def _tank(p):
    """The water tank at the back with its feed pipe into the boiler."""
    kit.turned(p, [(0.0, 0.13), (0.03, 0.16), (0.55, 0.16), (0.62, 0.08)], [IRON, COPPER, COPPER], origin=(0.2, 0.43, 0), n=8)
    for z in (0.12, 0.48):
        kit.torus(p, BRASS, (0.2, 0.43, z), 0.162, 0.013, n=8, m=3)
    kit.cable(p, COPPER, [(0.2, 0.43, 0.6), (0.2, 0.43, 0.78), (0.15, 0.36, 0.84), (0.07, 0.24, 0.84)], 0.03, n=5, plug=BRASS)


def _horn_and_cloud(p):
    """The bent brass horn and the cloud it has made, with rain under it and a bolt to the striker ball."""
    path = [(POT_X, 0, 1.22), (POT_X, 0, 1.45), (0.0, 0, 1.62), (0.14, 0, 1.71), (0.28, 0, 1.75), (0.4, 0, 1.79)]
    kit.sweep(p, BRASS, path, [0.075, 0.066, 0.068, 0.078, 0.1, 0.155], n=7)
    kit.torus(p, COPPER, (POT_X, 0, 1.33), 0.078, 0.022, n=8, m=3)
    puffs = ((0.45, 0.0, 1.86, 0.17), (0.6, 0.02, 1.9, 0.15), (0.52, -0.04, 1.99, 0.15), (0.36, 0.03, 1.95, 0.13),
             (0.66, -0.03, 1.83, 0.09), (0.5, 0.12, 1.87, 0.11), (0.52, -0.12, 1.86, 0.1))
    for x, y, z, r in puffs:
        kit.ball(p, CLOUD, (x, y, z), r, n=7)
    for x, y, top, long in ((0.52, -0.1, 1.79, 0.1), (0.62, 0.02, 1.78, 0.18), (0.46, 0.1, 1.79, 0.14)):
        kit.turned(p, [(top - long - 0.045, 0.008), (top - long - 0.02, 0.028), (top - long + 0.01, 0.016), (top, 0.007)], WATER,
                   origin=(x, y, 0), n=5)
    kit.sweep(p, IRON, [(POT_X + 0.22, 0, 1.12), (0.42, 0, 1.2), (0.46, 0, 1.3)], 0.016, n=4)
    kit.ball(p, BRASS, (0.46, 0, 1.33), 0.05, n=6)
    kit.spark(p, (0.47, -0.02, 1.76), (0.46, 0, 1.36), 4, AMBER, radius=0.016, kinks=4, jitter=0.065)


def _wind_mast(p):
    """The mast on the boiler's side with the weather vane, and the cups that spin on its head."""
    kit.sweep(p, STEEL, [(POT_X - 0.28, 0, 0.7), (MAST_X, 0, 0.85), (MAST_X, 0, CUP_Z - 0.02)], 0.022, n=6)
    kit.disc(p, BRASS, (MAST_X, 0, 1.68), 0.038, 0.07, n=6)
    kit.sweep(p, IRON, [(MAST_X - 0.15, 0, 1.68), (MAST_X + 0.18, 0, 1.68)], 0.011, n=4)
    kit.prism(p, RED, [(MAST_X - 0.21, 1.68), (MAST_X - 0.12, 1.73), (MAST_X - 0.12, 1.63)], -0.012, 0.012, plane="y")
    kit.prism(p, RED, [(MAST_X + 0.11, 1.68), (MAST_X + 0.21, 1.76), (MAST_X + 0.25, 1.6), (MAST_X + 0.16, 1.66)], -0.009, 0.009,
              plane="y")
    hub = Vector((MAST_X, 0, CUP_Z))
    with p.part("Cups", pivot=hub, kind=SPIN, axis="z", limit=360):
        kit.turned(p, [(CUP_Z - 0.02 - kit.SEAT, 0.032), (CUP_Z + 0.025, 0.032), (CUP_Z + 0.045, 0.012)], [BRASS, BRASS],
                   origin=(MAST_X, 0, 0), n=6)
        for k in range(3):
            a = 2 * pi * k / 3 + 0.35
            out, round_way = Vector((cos(a), sin(a), 0.0)), Vector((-sin(a), cos(a), 0.0))
            end = hub + out * 0.16
            kit.sweep(p, IRON, [hub, end], 0.009, n=4)
            kit.turned(p, [(-0.04, 0.012), (-0.025, 0.042), (0.02, 0.056), (0.014, 0.043)], [COPPER] * 3, origin=end, axis=round_way, n=7,
                       caps=(COPPER, BRASS))


@piece("WeatherMachine01")
def weather_machine():
    """Weather machine, 1.30 x 1.10 x 2.20. Blue boiler on three legs with an arched firebox door, two gauges, a red valve wheel and a water
    tank piped in behind; a bent brass horn holding a white cloud with rain, a lightning bolt down to a striker ball; a mast with a red vane
    and three copper cups (Cups) spinning on top."""
    p = kit.Prop("ML_WeatherMachine_01")
    _boiler(p)
    _firebox_and_gauges(p)
    _tank(p)
    _horn_and_cloud(p)
    _wind_mast(p)
    kit.lamp(p, "Fire", (POT_X, -0.405, 0.54), "warm", flicker=True)
    p.emit(SOUND, "Steam", pos=(POT_X, 0.0, 0.9), event="steam_hiss", loop=True, loudness=0.35, when="on")
    p.emit(SWITCH, "Wheel", pos=(POT_X + 0.48, 0.0, 0.66), controls=["Fire", "Steam"], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- mind-swap chairs --------------------------------------------------------------------------------------------------------------

PIVOT_X, PIVOT_Z = 0.23, 1.55
HELM_X = 0.62


def _swap_chair(p, s):
    """One chair on side `s` (-1 left, 1 right): its back against the machine, buttoned seat, arms with straps and a foot board."""
    for x in (0.34, 0.86):
        for y in (-0.22, 0.22):
            kit.turned(p, [(0.0, 0.034), (0.05, 0.022), (0.4, 0.036)], [OAK_DARK] * 2, origin=(s * x, y, 0), n=6)

    def span(a, b):
        return sorted((s * a, s * b))

    lo, hi = span(0.29, 0.91)
    _bar(p, OAK_DARK, (lo, -0.27, 0.37), (hi, 0.27, 0.43))
    lo, hi = span(0.33, 0.93)
    kit.block(p, LEATHER, (lo, -0.24, 0.42), (hi, 0.24, 0.51), cut=0.04)
    kit.prism(p, OAK_DARK, [(-0.262, 0.405), (0.262, 0.405), (0.262, 1.02), (0.16, 1.14), (-0.16, 1.14), (-0.262, 1.02)],
              *span(0.25, 0.33), plane="x")
    lo, hi = span(0.32, 0.385)
    kit.block(p, LEATHER, (lo, -0.2, 0.55), (hi, 0.2, 1.06), cut=0.025)
    for y in (-0.09, 0.09):
        for z in (0.8,):
            kit.disc(p, BRASS, (s * 0.387, y, z), 0.018, 0.014, axis=ACROSS, n=5)
    for y in (-0.27, 0.27):
        kit.sweep(p, OAK_DARK, [(s * 0.82, y, 0.4), (s * 0.82, y, 0.7)], 0.024, n=5)
        lo, hi = span(0.29, 0.9)
        kit.block(p, OAK_DARK, (lo, y - 0.045, 0.69), (hi, y + 0.045, 0.735), cut=0.012)
        lo, hi = span(0.68, 0.76)
        kit.block(p, RED, (lo, y - 0.055, 0.682), (hi, y + 0.055, 0.75), cut=0.012)
    lo, hi = span(0.98, 1.18)
    _bar(p, OAK, (lo, -0.22, 0.1), (hi, 0.22, 0.15))
    for y in (-0.17, 0.17):
        kit.sweep(p, IRON, [(s * 0.86, y, 0.22), (s * 1.06, y, 0.12)], 0.018, n=4)
        _bar(p, IRON, (s * 1.12 - 0.02, y - 0.02, 0.0), (s * 1.12 + 0.02, y + 0.02, 0.11))


def _exchange(p):
    """The middle machine: the case with side vents and front gauges, the glass exchange tube and the two arm posts."""
    kit.block(p, IRON, (-0.29, -0.37, 0.0), (0.29, 0.37, 0.08), cut=0.035)
    kit.block(p, DARK, (-0.26, -0.33, 0.07), (0.26, 0.33, 1.12), cut=0.04)
    kit.block(p, BRASS, (-0.28, -0.35, 1.1), (0.28, 0.35, 1.16), cut=0.03)
    for x, angle in ((-0.12, 2.2), (0.12, 0.9)):
        _gauge(p, (x, -0.343, 0.98), 0.082, angle)
        _gauge_pipe(p, (x, -0.343, 0.98), 0.082, 0.02)
        _gauge(p, (x, 0.343, 0.98), 0.07, pi - angle, out=1)
        _gauge_pipe(p, (x, 0.343, 0.98), 0.07, 0.02, out=1)
    kit.slab(p, IRON, (0, 0.34, 0.5), (-1, 0, 0), UP, kit.oblong(IRON, 0, 0, 0.36, 0.42, 0.04)[1],
             kit.bar_marks(BLACK, 0.0, 0.0, 0.28, 0.3, 5), depth=0.016)
    kit.turned(p, [(1.15, 0.14), (1.2, 0.13)], BRASS, n=8)
    kit.glass(p, [(1.19, 0.11), (1.52, 0.11), (1.58, 0.07)], n=8)
    kit.spark(p, (0, 0, 1.19), (0, 0, 1.57), 6, CYAN, radius=0.026, kinks=6, jitter=0.045)
    kit.turned(p, [(1.565, 0.085), (1.62, 0.07), (1.65, 0.02)], [BRASS, BRASS], n=8)
    kit.ball(p, CYAN, (0, 0, 1.68), 0.038, n=6)
    for s in (-1, 1):
        kit.turned(p, [(1.15, 0.045), (1.2, 0.024), (1.5, 0.022)], [BRASS, IRON], origin=(s * PIVOT_X, 0, 0), n=6)
        for y in (-0.04, 0.04):
            _bar(p, IRON, (s * PIVOT_X - 0.032, y - 0.012, 1.48), (s * PIVOT_X + 0.032, y + 0.012, 1.59))
        kit.disc(p, BRASS, (s * PIVOT_X, 0, PIVOT_Z), 0.015, 0.12, axis=BACK_WAY, n=6)


def _cross_cables(p):
    """The leads that swap over: from each arm post across the front and the back to a socket on the other side."""
    for s, lift, colour in ((-1, 0.0, COPPER), (1, 0.03, RED)):
        kit.cable(p, colour, [(s * 0.23, -0.02, 1.47), (s * 0.2, -0.24 - lift, 1.38), (-s * 0.16, -0.38 - lift, 1.13),
                              (-s * 0.19, -0.325, 0.82)], 0.022, n=5)
        kit.disc(p, BRASS, (-s * 0.19, -0.335, 0.82), 0.042, 0.03, axis=BACK_WAY, n=6)
        kit.cable(p, colour, [(s * 0.23, 0.02, 1.47), (s * 0.2, 0.26 + lift, 1.38), (-s * 0.17, 0.39 + lift, 1.05),
                              (-s * 0.2, 0.325, 0.74)], 0.022, n=5)
        kit.disc(p, BRASS, (-s * 0.2, 0.335, 0.74), 0.042, 0.03, axis=BACK_WAY, n=6)


def _helmet(p, s):
    """A copper bowl with a brass rim, electrodes and a lit tip, on a bent arm that lifts from its post."""
    with p.part("HelmetLeft" if s < 0 else "HelmetRight", pivot=(s * PIVOT_X, 0, PIVOT_Z), kind=HINGE, axis="y", limit=-s * 38):
        kit.disc(p, BRASS, (s * PIVOT_X, 0, PIVOT_Z), 0.033, 0.056 + 2 * kit.SEAT, axis=BACK_WAY, n=7)
        kit.sweep(p, STEEL, [(s * PIVOT_X, 0, PIVOT_Z), (s * 0.45, 0, 1.6), (s * HELM_X, 0, 1.55), (s * HELM_X, 0, 1.44)], 0.022, n=5)
        kit.cable(p, RUBBER, [(s * PIVOT_X, 0.01, PIVOT_Z + 0.02), (s * 0.42, 0.04, 1.66), (s * (HELM_X + 0.05), 0.03, 1.56),
                              (s * (HELM_X + 0.07), 0.02, 1.4)], 0.013, n=4)
        at = (s * HELM_X, 0, 0)
        profile = [(1.26, 0.155), (1.29, 0.155), (1.37, 0.128), (1.43, 0.085), (1.46, 0.03)]
        kit.turned(p, profile, [BRASS, COPPER, COPPER, COPPER], origin=at, n=10, caps=(IRON, COPPER))
        for k in range(4):
            a = 2 * pi * k / 4 + 0.3
            way = Vector((cos(a), sin(a), 0.9)).normalized()
            base = Vector((s * HELM_X + 0.11 * cos(a), 0.11 * sin(a), 1.37))
            kit.sweep(p, BRASS, [base, base + way * 0.07], 0.012, n=4)
            kit.ball(p, CYAN, base + way * 0.082, 0.022, n=5)


def _swap_switch(p):
    """The great throw switch on the machine's front between two brass cheeks."""
    y, z = -0.385, 0.56
    for x in (-0.06, 0.06):
        kit.prism(p, BRASS, [(-0.32, z - 0.07), (-0.32, z + 0.07), (y - 0.02, z + 0.03), (y - 0.02, z - 0.03)], x - 0.014, x + 0.014,
                  plane="x")
    kit.disc(p, IRON, (0, y, z), 0.016, 0.15, axis=ACROSS, n=6)
    with p.part("Switch", pivot=(0, y, z), kind=HINGE, axis="x", limit=85):
        way = Vector((0.0, -0.55, 0.83)).normalized()
        foot = Vector((0, y, z))
        kit.disc(p, COPPER, foot, 0.032, 0.092 - 2 * kit.SEAT, axis=ACROSS, n=7)
        kit.sweep(p, COPPER, [foot, foot + way * 0.21], 0.018, n=5)
        kit.disc(p, RED, foot + way * 0.22, 0.022, 0.2, axis=ACROSS, n=7)


@piece("SwapHelmets01")
def swap_helmets():
    """Mind-swap chairs, 2.36 x 0.90 x 1.70. Two buttoned chairs back to back against a middle machine with gauges, a glass tube with a lit
    arc and leads that cross from each side to the other; a copper electrode helmet over each seat on an arm (HelmetLeft, HelmetRight); a
    great throw switch (Switch) on the front."""
    p = kit.Prop("ML_SwapHelmets_01")
    _exchange(p)
    _cross_cables(p)
    for s in (-1, 1):
        _swap_chair(p, s)
        _helmet(p, s)
    _swap_switch(p)
    kit.lamp(p, "Arc", (0.0, 0.0, 1.38), "cool", flicker=True)
    p.emit(SOUND, ZAP, pos=(0.0, 0.0, 1.3), event=ZAP_EVENT, loop=True, loudness=0.35, when="on")
    p.emit(SOUND, CLUNK, pos=(0.0, -0.4, 0.56), event="breaker", loop=False, loudness=0.3, when="trigger")
    p.emit(SWITCH, POWER, pos=(0.0, -0.52, 0.75), controls=["Arc", ZAP, CLUNK], action=PULL, by=ALL_HANDS)
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
