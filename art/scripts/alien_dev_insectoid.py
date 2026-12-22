"""Insectoid devices (AD_Insectoid*): overlapping shell plates, six-sided cells, legs with a knee above the body, hooks, amber resin.

Run:  blender --python art/scripts/alien_dev_insectoid.py
Sizes and parts are in docs/assets/briefs/alien-devices.md. Front is -Y, floor pieces stand on z = 0.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

SHELL, DARK, HORN, AMBER, RESIN = "beetle_green", "leaf_dark", "horn_cream", "glow_amber", "clear_brown"
GRUB = "cream"                  # the larva: a swatch apart from the claws
MID = -0.115                    # m: the cradle's axis, ahead of the origin so the three feet sit round it
UP = Vector((0, 0, 1))
EGG = [(0.25, 0.085), (0.31, 0.17), (0.43, 0.24), (0.59, 0.262), (0.75, 0.238), (0.88, 0.175), (0.97, 0.09), (1.0, 0.022)]

PIECES, piece = kit.lib.registry()


def _at(way, out, z):
    """A point `out` from the cradle's axis toward `way`, at height z."""
    return Vector((0.0, MID, z)) + way * out


def _hub(p):
    """The six-sided stem the egg stands on, with a lit cell in every side."""
    profile = [(0.1, 0.1), (0.15, 0.2), (0.22, 0.215), (0.272, 0.16)]
    kit.turned(p, profile, [DARK, SHELL, DARK], origin=(0, MID, 0), n=6, caps=(DARK, HORN))
    for k in range(6):
        a = pi / 6 + k * pi / 3
        way = Vector((cos(a), sin(a), 0))
        kit.disc(p, AMBER, _at(way, 0.18, 0.185), 0.036, 0.022, axis=way, n=6)


# ---- shapes the family shares ------------------------------------------------------------------------------------------------------

def _plate(p, base, along, side, length, width, depth=0.016):
    """One shell plate: a pointed leaf with a darker keel, its face turned along `along` x `side`."""
    outline = kit.leaf_outline(length, width, steps=3)
    keel = [(length * 0.14 + x * 0.66, y * 0.42) for x, y in outline]
    kit.slab(p, SHELL, base, along, side, outline, [(DARK, keel)], depth=depth)


def _leg_shape(p, hip, knee, foot, thick, via=None, toes=True):
    """A kneed leg: thigh from `hip` up to the knee, jointed shin down to `foot` (on the floor), a pad and two claws pointing away
    from the hip. `thick` is the thigh's radius; `via` bends the thigh; a leg too small for them has no `toes`, and no knee boss."""
    hip, knee, foot = Vector(hip), Vector(knee), Vector(foot)
    way = Vector((foot.x - hip.x, foot.y - hip.y, 0.0)).normalized()
    side = UP.cross(way)
    k = thick / 0.075
    thigh = [hip, Vector(via) if via else hip.lerp(knee, 0.5), knee]
    kit.sweep(p, DARK, thigh, (thick, thick * 0.93, thick * 0.67), n=6)
    shin = [knee, knee.lerp(foot, 0.35), knee.lerp(foot, 0.39), foot + UP * 0.03 * k]
    kit.sweep(p, SHELL, shin, (thick * 0.85, thick * 0.58, thick * 0.88, thick * 0.3), n=6)
    if not toes:
        return
    kit.disc(p, HORN, foot + UP * 0.016 * k, 0.048 * k, 0.032 * k, n=6)
    for turn in (-1, 1):
        claw = [foot + way * 0.01 * k + UP * 0.022 * k,
                foot + way * 0.05 * k + side * turn * 0.035 * k + UP * 0.018 * k,
                foot + way * 0.065 * k + side * turn * 0.05 * k + UP * 0.008 * k]
        kit.sweep(p, HORN, claw, (0.016 * k, 0.01 * k, 0.005 * k), n=4)
    if thick > 0.03:
        kit.ball(p, HORN, knee, 0.056 * k, n=6)


def _cell(p, centre, normal, radius, face, rim=HORN, depth=0.014):
    """A six-sided cell standing on a surface: a rim with its face sunk in it, lit when `face` is the amber."""
    kit.turned(p, [(-depth, radius), (depth, radius * 0.9), (depth * 0.35, radius * 0.66)], [DARK, rim], origin=centre, axis=normal,
               n=6, phase=pi / 2, caps=(DARK, face))


def _collar(p):
    """Overlapping plates cupping the foot of the egg."""
    for k in range(7):
        a = 2 * pi * k / 7 + 0.2
        way = Vector((cos(a), sin(a), 0))
        along = way * 0.55 + UP * 0.84
        _plate(p, _at(way, 0.14 + 0.006 * (k % 2), 0.235), along, way.cross(UP), 0.17 + 0.03 * (k % 2), 0.155)


def _leg(p, angle):
    """A leg from the stem up to a knee beside the egg and down to the floor, with a hook from the knee over the egg."""
    way = Vector((cos(angle), sin(angle), 0))
    knee = _at(way, 0.39, 0.6)
    _leg_shape(p, _at(way, 0.13, 0.19), knee, _at(way, 0.44, 0.0), 0.075, via=_at(way, 0.27, 0.42))
    hook = [knee, _at(way, 0.385, 0.82), _at(way, 0.27, 1.0), _at(way, 0.15, 1.075)]
    kit.sweep(p, SHELL, hook, (0.055, 0.047, 0.036, 0.024), n=6)
    kit.sweep(p, HORN, [hook[-1], _at(way, 0.066, 1.05), _at(way, 0.035, 0.975)], (0.024, 0.016, 0.004), n=6)
    _plate(p, _at(way, 0.16, 0.285), way * 0.73 + UP * 0.68, way.cross(UP), 0.25, 0.14)


def _larva(p):
    """The curled grub in the egg: a ringed body, a head with two eyes, and the cord it hangs by."""
    centre = Vector((0.0, MID, 0.665))
    steps = 12
    path, radii = [], []
    for i in range(steps + 1):
        a = radians(55 + 265 * i / steps)
        path.append(centre + Vector((cos(a) * 0.1, 0.0, sin(a) * 0.11)))
        radii.append((0.05 + 0.022 * sin(pi * i / steps) - 0.03 * (i / steps) ** 2) * (1.0 if i % 2 else 0.84))
    kit.sweep(p, GRUB, path, radii, n=7)
    head = path[0] + Vector((0.012, 0.0, -0.008))
    kit.ball(p, GRUB, head, 0.064, n=8)
    for x in (-0.026, 0.028):
        kit.ball(p, "black", head + Vector((x, -0.052, 0.01)), 0.015, n=6, axis=(0, 1, 0))
    kit.sweep(p, "pink", [(0.0, MID, 0.4), (-0.014, MID, 0.48), (path[9].x, MID, path[9].z)], (0.02, 0.016, 0.02), n=6)


@piece("Cradle01")
def egg_cradle():
    """Egg cradle, 0.90 x 0.90 x 1.10. Six-sided stem r 0.215 (z 0.1-0.27) held off the floor by three legs: knee at r 0.39, z 0.6, foot
    at r 0.44; hooks from the knees close over the egg at z 1.07. Amber egg r 0.262 (z 0.25-1.0) with a resin pool and a curled larva."""
    p = kit.Prop("AD_InsectoidCradle_01")
    _hub(p)
    _collar(p)
    for k in range(3):
        _leg(p, radians(90 + 120 * k))
    kit.glass(p, EGG, wall=0.007, origin=(0, MID, 0), n=12, colour=RESIN)
    kit.turned(p, [(0.24, 0.05), (0.31, 0.04), (0.42, 0.026)], [HORN, HORN], origin=(0, MID, 0), n=8)
    kit.fill(p, AMBER, EGG, 0.007, 0.285, 0.38, origin=(0, MID, 0), n=12)
    _larva(p)
    kit.lamp(p, "Resin", (0.0, MID, 0.36), "warm")
    return p


# ---- console -----------------------------------------------------------------------------------------------------------------------

TILT = radians(34.3)
FACE_U = Vector((1, 0, 0))
FACE_V = Vector((0, cos(TILT), sin(TILT)))            # up the slope
FACE_N = Vector((0, -sin(TILT), cos(TILT)))
FACE_MID = Vector((0.0, -0.12, 0.87))
FLANK = (     # the three plates of a flank, (y, z), front to back
    ((-0.34, 0.66), (-0.31, 0.74), (-0.19, 0.84), (-0.07, 0.89), (-0.03, 0.76), (-0.08, 0.61), (-0.23, 0.55)),
    ((-0.12, 0.57), (-0.14, 0.76), (-0.08, 0.92), (0.05, 0.99), (0.13, 0.89), (0.12, 0.66), (0.02, 0.53)),
    ((0.07, 0.6), (0.06, 0.88), (0.13, 0.99), (0.23, 0.93), (0.3, 0.81), (0.26, 0.66), (0.18, 0.56)),
)
BODY = [(-0.34, 0.72), (0.1, 1.02), (0.21, 1.0), (0.3, 0.82), (0.21, 0.56), (-0.22, 0.51), (-0.36, 0.63)]      # side outline (y, z)


def _console_body(p):
    """A humped case with a flat sloping front, narrower at its flanks."""
    mid = Vector((0.0, -0.02, 0.77))
    rings = []
    for x, share in ((-0.39, 0.72), (-0.31, 1.0), (0.31, 1.0), (0.39, 0.72)):
        rings.append([Vector((x, mid.y + (y - mid.y) * share, mid.z + (z - mid.z) * share)) for y, z in BODY])
    kit.loft(p, rings, [DARK, SHELL, DARK])


def _console_cells(p):
    """A dark tray on the slope with nineteen cells in a six-sided comb, lit in a mirrored pattern."""
    tray = [(-0.29, -0.14), (-0.16, -0.255), (0.16, -0.255), (0.29, -0.14), (0.29, 0.14), (0.16, 0.255), (-0.16, 0.255), (-0.29, 0.14)]
    kit.slab(p, DARK, FACE_MID + FACE_N * 0.008, FACE_U, FACE_V, tray, depth=0.02)
    pitch = 0.0565
    lit = {(0, 0), (4, 0), (1, 1), (2, 2)}                  # (half steps from the middle, rows from the middle)
    for row in range(-2, 3):
        count = 5 - abs(row)
        for i in range(count):
            halves = 2 * i - (count - 1)
            face = AMBER if (abs(halves), abs(row)) in lit else DARK
            at = FACE_MID + FACE_U * (halves * pitch * 0.866) + FACE_V * (row * pitch * 1.5) + FACE_N * 0.012
            _cell(p, at, FACE_N, pitch * 0.95, face)


def _flank_plate(p, side, outline, out):
    """One domed plate of a flank: its (y, z) outline, sunk into the body and reaching `out` from the middle, with a dark rim."""
    cy = sum(y for y, _ in outline) / len(outline)
    cz = sum(z for _, z in outline) / len(outline)
    steps = ((0.3, 1.0), (out, 1.0), (out + 0.022, 0.84))
    rings = [[Vector((side * x, cy + (y - cy) * share, cz + (z - cz) * share)) for y, z in outline] for x, share in steps]
    kit.loft(p, rings, [SHELL, DARK], caps=(SHELL, SHELL))


def _console_shell(p):
    """Plates lapping down the back, three lapping plates on each flank (the front one outermost) and two feelers that hook over
    the top."""
    for y, z, length, width in ((0.05, 1.07, 0.27, 0.42), (0.16, 0.99, 0.29, 0.52), (0.26, 0.86, 0.3, 0.46)):
        _plate(p, (0.0, y, z), Vector((0.0, 0.55, -0.83)), Vector((-1, 0, 0)), length, width, depth=0.04)
    for side in (-1, 1):
        for outline, out in zip(FLANK, (0.43, 0.41, 0.39)):
            _flank_plate(p, side, outline, out)
        horn = [(side * 0.22, 0.13, 0.98), (side * 0.29, 0.14, 1.12), (side * 0.3, 0.07, 1.185), (side * 0.27, -0.04, 1.18)]
        kit.sweep(p, SHELL, horn, (0.045, 0.032, 0.024, 0.017), n=6)
        kit.sweep(p, HORN, [horn[-1], (side * 0.245, -0.11, 1.14), (side * 0.235, -0.125, 1.1)], (0.017, 0.012, 0.004), n=6)


def _console_sac(p):
    """The small ribbed amber sac under the belly that feeds the cells, with its two feed tubes."""
    profile = [(0.385, 0.014), (0.41, 0.058), (0.46, 0.083), (0.515, 0.068), (0.548, 0.045)]
    kit.turned(p, profile, [AMBER, AMBER, AMBER, DARK], origin=(0, 0.03, 0), n=12, caps=(HORN, DARK))
    for k in range(6):
        way = Vector((cos(k * pi / 3), sin(k * pi / 3), 0.0))
        rib = [Vector((0.0, 0.03, z)) + way * r for z, r in profile]
        kit.sweep(p, HORN, rib, 0.0065, n=4)
    for side in (-1, 1):
        tube = [(side * 0.06, 0.05, 0.46), (side * 0.17, 0.19, 0.45), (side * 0.19, 0.25, 0.6), (side * 0.15, 0.22, 0.74)]
        kit.cable(p, HORN, tube, 0.018, n=6)


@piece("Console01")
def cell_console():
    """Cell console, 1.20 x 0.80 x 1.20. Humped case 0.78 wide (z 0.51-1.02) with a 34 degree face of nineteen cells, on four kneed
    legs (knee r 0.6 out at z 0.93); plates down the back, three lapping plates a flank, two feelers to z 1.2, a small ribbed sac and tubes under the belly."""
    p = kit.Prop("AD_InsectoidConsole_01")
    _console_body(p)
    _console_cells(p)
    _console_shell(p)
    _console_sac(p)
    for side in (-1, 1):
        for end in (-1, 1):
            _leg_shape(p, (side * 0.3, end * 0.17, 0.62), (side * 0.51, end * 0.29, 0.94), (side * 0.53, end * 0.34, 0.0), 0.066)
    kit.lamp(p, "Cells", (0.0, -0.141, 0.901), "warm")
    return p


# ---- resin jar ---------------------------------------------------------------------------------------------------------------------

DROP = [(0.066, 0.034), (0.09, 0.07), (0.13, 0.086), (0.175, 0.078), (0.22, 0.055), (0.262, 0.035)]
JAR_HINGE = Vector((0.0, 0.052, 0.282))


def _jar_foot(p):
    """The six-sided cup the drop sits in, a lit cell in each side, on three hooked legs."""
    kit.turned(p, [(0.038, 0.035), (0.055, 0.062), (0.082, 0.064), (0.094, 0.055)], [DARK, SHELL, HORN], n=6, caps=(DARK, DARK))
    for k in range(3):
        a = pi / 2 + 2 * pi * k / 3
        way = Vector((cos(a), sin(a), 0))
        _leg_shape(p, way * 0.04 + UP * 0.066, way * 0.104 + UP * 0.118, way * 0.108, 0.019)
        front = a + pi / 3
        out = Vector((cos(front), sin(front), 0))
        _cell(p, out * 0.054 + UP * 0.069, out, 0.02, AMBER, depth=0.006)


def _jar_pod(p):
    """The seed pod standing in amber resin: a ridged spindle with a sprout."""
    profile = [(0.068, 0.012), (0.1, 0.034), (0.125, 0.026), (0.148, 0.04), (0.172, 0.03), (0.196, 0.035), (0.228, 0.006)]
    kit.turned(p, profile, [SHELL, AMBER, SHELL, AMBER, SHELL, HORN], n=6)
    kit.fill(p, AMBER, DROP, 0.004, 0.074, 0.112, n=10)


def _jar_cap(p):
    """A plated lid: a domed six-sided cap with a lit cell on top, three plates and a lifting hook in front."""
    kit.turned(p, [(0.2817, 0.05), (0.3, 0.047), (0.318, 0.028)], [SHELL, DARK], n=6, phase=pi / 2, caps=(DARK, DARK))
    _cell(p, (0.0, 0.0, 0.321), (0, 0, 1), 0.019, AMBER, depth=0.008)
    for a in (pi / 6, 5 * pi / 6):
        way = Vector((cos(a), sin(a), 0))
        _plate(p, way * 0.014 + UP * 0.327, way * 0.84 - UP * 0.54, way.cross(UP) * -1, 0.056, 0.044, depth=0.008)
    hook = [(0.0, -0.044, 0.295), (0.0, -0.072, 0.312), (0.0, -0.072, 0.338)]
    kit.sweep(p, HORN, hook, (0.008, 0.006, 0.0025), n=4)
    kit.chip(p, HORN, (-0.012, 0.03, 0.283), (0.012, 0.058, 0.291), 0.003)


@piece("ResinJar01")
def resin_jar():
    """Resin sample jar, 0.22 x 0.22 x 0.34. Three hooked legs, a six-sided cup (z 0.04-0.09), a see-through drop r 0.086
    (z 0.07-0.26) with a seed pod in amber, a horn neck with the hinge pin and a plated cap that tips back."""
    p = kit.Prop("AD_InsectoidResinJar_01")
    _jar_foot(p)
    kit.glass(p, DROP, wall=0.004, n=10, colour=RESIN)
    _jar_pod(p)
    kit.turned(p, [(0.252, 0.04), (0.266, 0.046), (0.282, 0.042)], [HORN, HORN], n=8, caps=(HORN, DARK))
    kit.disc(p, DARK, JAR_HINGE, 0.0065, 0.04, axis=(1, 0, 0), n=6)
    for x in (-0.018, 0.018):
        kit.chip(p, DARK, (x - 0.004, 0.032, 0.26), (x + 0.004, 0.058, 0.281), 0.002)
    with p.part("Cap", pivot=tuple(JAR_HINGE), kind="hinge", axis="x", limit=-105):
        _jar_cap(p)
    kit.lamp(p, "Resin", (0.0, 0.0, 0.1), "warm")
    return p


# ---- stinger -----------------------------------------------------------------------------------------------------------------------

def _stinger_body(p):
    """Four lapping segments, each flaring over the one behind, on a horn core that runs into the sting."""
    spine = [(0.0, 0.16, 0.112), (0.0, 0.06, 0.128), (0.0, -0.04, 0.128), (0.0, -0.085, 0.118)]
    kit.sweep(p, DARK, spine, (0.022, 0.03, 0.028, 0.02), n=8)
    for y, z, length, wide in ((-0.085, 0.118, 0.06, 0.033), (-0.04, 0.127, 0.066, 0.042), (0.01, 0.129, 0.072, 0.047),
                               (0.066, 0.124, 0.07, 0.042)):
        profile = [(0.0, wide * 0.68), (length * 0.55, wide * 0.92), (length, wide), (length + 0.004, wide * 0.55)]
        kit.turned(p, profile, [SHELL, SHELL, DARK], origin=(0, y, z), axis=(0, 1, -0.05), n=8, squash=0.9, caps=(HORN, DARK))
    for turn in (-1, 1):
        kit.sweep(p, HORN, [(turn * 0.022, -0.072, 0.11), (turn * 0.04, -0.118, 0.108), (turn * 0.022, -0.15, 0.104)],
                  (0.009, 0.007, 0.003), n=4)
    _plate(p, (0.0, 0.148, 0.13), Vector((0.0, 0.92, 0.4)), Vector((-1, 0, 0)), 0.078, 0.064, depth=0.014)


def _stinger_point(p):
    """The long curved sting with a swollen root and a bead of amber near the tip."""
    path = [(0.0, -0.08, 0.118), (0.0, -0.125, 0.138), (0.0, -0.175, 0.134), (0.0, -0.215, 0.104), (0.0, -0.235, 0.062)]
    kit.sweep(p, HORN, path, (0.019, 0.014, 0.01, 0.007, 0.0015), n=6)
    kit.ball(p, AMBER, (0.0, -0.213, 0.105), 0.011, n=6)


def _stinger_sac(p):
    """The sac of amber on the back, held by two horn hoops and a feed tube to the sting."""
    centre = Vector((0.0, 0.035, 0.172))
    kit.ball(p, AMBER, centre, 0.031, n=8, squash=1.4, axis=(0, 1, 0.1))
    for y in (-0.017, 0.017):
        kit.torus(p, HORN, centre + Vector((0, y, y * 0.1)), 0.027, 0.005, axis=(0, 1, 0.1), n=8, m=4)
    kit.sweep(p, AMBER, [(0.0, 0.0, 0.174), (0.0, -0.035, 0.166), (0.0, -0.06, 0.138)], 0.006, n=4)


def _stinger_loop(p):
    """The claw loop: a grip 0.034 thick down and back, a floor bar and a hooked claw closing back up to the body."""
    grip = [(0.0, 0.055, 0.11), (0.0, 0.078, 0.07), (0.0, 0.098, 0.016)]
    kit.sweep(p, DARK, grip, (0.019, 0.017, 0.019), n=8)
    kit.torus(p, HORN, (0.0, 0.074, 0.074), 0.0175, 0.004, axis=(0, -0.42, 0.91), n=8, m=4)
    claw = [(0.0, 0.102, 0.014), (0.0, 0.045, 0.011), (0.0, -0.002, 0.028), (0.0, -0.012, 0.07), (0.0, -0.005, 0.11)]
    kit.sweep(p, HORN, claw, (0.012, 0.011, 0.01, 0.009, 0.011), n=6)
    kit.sweep(p, HORN, [(0.0, 0.092, 0.014), (0.0, 0.125, 0.01), (0.0, 0.15, 0.03)], (0.012, 0.008, 0.003), n=4)


@piece("Stinger01")
def stinger():
    """Stinger injector, 0.14 x 0.46 x 0.20. Segmented body along Y (z 0.13), curved sting to y -0.235, amber sac on the back,
    claw loop with its grip under the rear, two small kneed legs under the front that it rests on with the loop."""
    p = kit.Prop("AD_InsectoidStinger_01")
    _stinger_body(p)
    _stinger_point(p)
    _stinger_sac(p)
    _stinger_loop(p)
    for side in (-1, 1):
        _leg_shape(p, (side * 0.014, -0.034, 0.108), (side * 0.056, -0.046, 0.142), (side * 0.055, -0.062, 0.0), 0.012, toes=False)
    return p


# ---- beacon ------------------------------------------------------------------------------------------------------------------------

def _beacon_stalk(p):
    """A ringed stalk from the hub to the comb."""
    profile = [(0.2, 0.07)]
    colours = []
    for i in range(6):
        z = 0.3 + i * 0.125
        wide = 0.09 - i * 0.005
        profile += [(z, wide * 0.72), (z + 0.022, wide), (z + 0.105, wide * 0.78)]
        colours += [DARK, HORN, SHELL]
    profile.append((1.06, 0.05))
    colours.append(DARK)
    kit.turned(p, profile, colours, n=8, caps=(DARK, DARK))


def _beacon_comb(p):
    """The lit comb: an eight-sided core studded with cells on the four faces that look out between the wings."""
    profile = [(1.05, 0.07), (1.14, 0.135), (1.43, 0.135), (1.5, 0.08)]
    kit.turned(p, profile, [DARK, DARK, DARK], n=4, phase=pi / 4, caps=(DARK, HORN))
    for k in range(4):
        way = Vector((cos(k * pi / 2), sin(k * pi / 2), 0))
        side = UP.cross(way)
        for x, z in ((0.0, 1.38), (-0.041, 1.309), (0.041, 1.309), (0.0, 1.238)):
            _cell(p, way * 0.098 + side * x + UP * z, way, 0.047, AMBER, depth=0.012)
    kit.ball(p, AMBER, (0, 0, 1.52), 0.038, n=8)


def _beacon_wings(p):
    """Four blades rising from the collar on the diagonals, each with a horn tip that hooks in over the comb."""
    for k in range(4):
        a = pi / 4 + k * pi / 2
        way = Vector((cos(a), sin(a), 0))
        root = way * 0.075 + UP * 1.04
        along = way * 0.36 + UP * 0.93
        _plate(p, root, along, way.cross(UP), 0.66, 0.2, depth=0.022)
        tip = root + along.normalized() * 0.64 - (way * 0.93 - UP * 0.36) * 0.011
        kit.sweep(p, HORN, [tip, tip + way * 0.02 + UP * 0.055, tip - way * 0.04 + UP * 0.08], (0.016, 0.01, 0.003), n=6)
        _plate(p, way * 0.05 + UP * 1.0, way * 0.9 + UP * 0.44, way.cross(UP), 0.2, 0.15)


@piece("Beacon01")
def hive_beacon():
    """Hive beacon, 0.70 x 0.70 x 1.70. Six-sided hub (z 0.16-0.28) on four kneed legs (feet r 0.33), ringed stalk to z 1.06, lit
    square comb (z 1.05-1.52), four wing blades from z 1.04 to 1.70."""
    p = kit.Prop("AD_InsectoidBeacon_01")
    kit.turned(p, [(0.15, 0.07), (0.2, 0.125), (0.26, 0.12), (0.31, 0.06)], [DARK, SHELL, DARK], n=8, caps=(HORN, DARK))
    for k in range(4):
        a = pi / 4 + k * pi / 2
        way = Vector((cos(a), sin(a), 0))
        _leg_shape(p, way * 0.08 + UP * 0.21, way * 0.3 + UP * 0.45, way * 0.385, 0.052)
        out = Vector((cos(a + pi / 4), sin(a + pi / 4), 0))
        _cell(p, out * 0.11 + UP * 0.232, out, 0.033, AMBER, depth=0.012)
    _beacon_stalk(p)
    _beacon_comb(p)
    _beacon_wings(p)
    kit.lamp(p, "Comb", (-0.014, -0.122, 1.299), "warm")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")

