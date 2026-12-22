"""Repair drones (SG_).

Run:  blender --python art/scripts/gadget_drones.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

ORANGE, TRIM, GREY, LIME, RUBBER = "basket_orange", "office_dark", "metal_galv", "hi_vis", "rubber"
CYAN, GREEN, AMBER, BLACK, COPPER = "glow_cyan", "glow_green", "glow_amber", "black", "copper"
GOLD_PIN = "gold"
FAN = 0.2                       # m: a duct's centre from the middle, along x and along y
FAN_Z = 0.238

PIECES, piece = kit.lib.registry()


def _body(p):
    """The twelve-sided shell with its one eye in front, a cell window behind, vents at the sides and a beacon on top."""
    profile = [(0.148, 0.068), (0.19, 0.137), (0.232, 0.137), (0.262, 0.104), (0.284, 0.052)]
    kit.turned(p, profile, [TRIM, ORANGE, ORANGE, LIME], n=12, phase=pi / 12, caps=(TRIM, TRIM))
    kit.turned(p, [(0.28, 0.036), (0.294, 0.03)], TRIM, n=6)
    kit.ball(p, AMBER, (0, 0, 0.303), 0.017, n=6)
    eye = [(0.0, 0.06), (0.042, 0.06), (0.052, 0.052), (0.052, 0.04), (0.046, 0.036), (0.056, 0.022), (0.059, 0.01)]
    kit.turned(p, eye, [TRIM, RUBBER, LIME, BLACK, CYAN, CYAN], origin=(0, -0.104, 0.214), axis=(0, -1, 0), n=12, caps=(TRIM, BLACK))
    cells = kit.bar_marks(GREEN, 0.0, 0.0, 0.056, 0.03, 3, share=0.65, upright=True)
    kit.slab(p, TRIM, (0, 0.14, 0.211), (-1, 0, 0), (0, 0, 1), kit.oblong(TRIM, 0, 0, 0.076, 0.046, 0.009)[1], cells, depth=0.014)
    for side in (-1, 1):
        kit.slab(p, GREY, (side * 0.14, 0, 0.211), (0, side, 0), (0, 0, 1), kit.oblong(GREY, 0, 0, 0.062, 0.034, 0.006)[1],
                 kit.bar_marks(BLACK, 0.0, 0.0, 0.05, 0.026, 3, upright=True), depth=0.014)


def _duct(p, number, x, y):
    """One ducted fan on its arm: the duct ring, two struts, the motor and the rotor, which spins."""
    out = Vector((x, y, 0)).normalized()
    across = Vector((-out.y, out.x, 0))
    centre = Vector((x, y, FAN_Z))
    section = [(-0.028, 0.092), (-0.022, 0.108), (0.02, 0.108), (0.029, 0.096)]
    kit.ring_solid(p, [TRIM, ORANGE, RUBBER, GREY], centre, (0, 0, 1), section, n=12)
    for way, z in ((out, -0.02), (across, -0.022)):
        kit.sweep(p, TRIM, [centre - way * 0.096 + Vector((0, 0, z)), centre + way * 0.096 + Vector((0, 0, z))], 0.008, n=4)
    kit.disc(p, RUBBER, (x, y, FAN_Z - 0.01), 0.023, 0.024, n=8)
    kit.sweep(p, TRIM, [out * 0.11 + Vector((0, 0, 0.221)), out * 0.186 + Vector((0, 0, 0.224))], 0.025, n=4)
    foot = FAN_Z + 0.002 - kit.SEAT
    with p.part(f"Fan{number}", pivot=(x, y, FAN_Z + 0.008), kind="spin", axis="z", limit=360):
        kit.turned(p, [(foot, 0.016), (FAN_Z + 0.014, 0.016), (FAN_Z + 0.022, 0.007)], [LIME, LIME], origin=(x, y, 0), n=6)
        for k in range(3):
            a = 2 * pi * k / 3 + number
            u, v = Vector((cos(a), sin(a))), Vector((-sin(a), cos(a)))
            blade = [u * 0.012 - v * 0.007, u * 0.055 - v * 0.019, u * 0.083 - v * 0.009, u * 0.08 + v * 0.009, u * 0.012 + v * 0.007]
            kit.prism(p, GREY, [(x + q.x, y + q.y) for q in blade], FAN_Z + 0.005, FAN_Z + 0.01)


def _skids(p):
    for side in (-1, 1):
        kit.chip(p, RUBBER, (side * 0.104 - 0.013, -0.135, 0.0), (side * 0.104 + 0.013, 0.135, 0.022), 0.009, plane="y")
        for end in (-1, 1):
            kit.sweep(p, TRIM, [(side * 0.064, end * 0.048, 0.166), (side * 0.104, end * 0.078, 0.014)], 0.013, n=4)


def _welder(p, x):
    kit.turned(p, [(0.0, 0.016), (0.022, 0.016), (0.04, 0.008)], [GREY, COPPER], origin=(x, -0.027, 0.064), axis=(0, -1, 0), n=8)
    kit.ball(p, AMBER, (x, -0.069, 0.064), 0.008, n=6, axis=(0, 1, 0))


def _pincer(p, x):
    kit.disc(p, GREY, (x, -0.039, 0.064), 0.015, 0.02, axis=(0, 1, 0), n=8)
    for side in (-1, 1):
        jaw = [(x + side * 0.007, -0.048, 0.064), (x + side * 0.021, -0.066, 0.064), (x + side * 0.006, -0.088, 0.064)]
        kit.sweep(p, LIME, jaw, (0.0095, 0.008, 0.004), n=4)


def _tool_arm(p, role, side, tool):
    """A two-bone arm folded back under the body, hinged in a yoke at its shoulder."""
    x = side * 0.045
    shoulder, elbow, wrist = (x, -0.035, 0.142), (x, 0.055, 0.086), (x, -0.032, 0.064)
    kit.block(p, TRIM, (x - 0.013, -0.047, 0.136), (x + 0.013, -0.023, 0.156))
    with p.part(role, pivot=shoulder, kind="hinge", axis="x", limit=-35):
        kit.disc(p, GREY, shoulder, 0.011, 0.034, axis=(1, 0, 0), n=8)
        kit.sweep(p, ORANGE, [shoulder, elbow], 0.019, n=4)
        kit.disc(p, TRIM, elbow, 0.014, 0.032, axis=(1, 0, 0), n=8)
        kit.sweep(p, GREY, [elbow, wrist], 0.015, n=4)
        tool(p, x)


@piece("RepairDrone01")
def hover_drone():
    """Hover repair drone, 0.62 x 0.62 x 0.32. Skids 0.27 long at x +-0.104 on the floor; twelve-sided body r 0.137 (z 0.148-0.284) with
    an eye r 0.06 in front; four ducts r 0.108 at (+-0.2, +-0.2) on arms, each with a three-bladed rotor; two tool arms (welder, pincer)
    folded under, hinged at the shoulders."""
    p = kit.Prop("SG_RepairDrone_01")
    _body(p)
    for number, (x, y) in enumerate(((-FAN, -FAN), (FAN, -FAN), (FAN, FAN), (-FAN, FAN)), 1):
        _duct(p, number, x, y)
    _skids(p)
    _tool_arm(p, "ArmLeft", -1, _welder)
    _tool_arm(p, "ArmRight", 1, _pincer)
    p.emit("light", "Beacon", pos=(0.0, 0.0, 0.303), colour="warm", range=1.0, intensity=0.6, flicker=True, when="on", shape="point")
    p.emit("sound", "Rotors", pos=(0.0, 0.0, 0.24), event="drone_hum", loop=True, loudness=0.35, when="on")
    return p


# ---- walking repair drone -----------------------------------------------------------------------------------------------------------

YELLOW = "paint_yellow"
# the six feet (x, y), front pair first
FEET = ((-0.17, -0.2), (0.17, -0.2), (-0.232, 0.0), (0.232, 0.0), (-0.17, 0.205), (0.17, 0.205))
SNOUT = (0.0, -0.136, 0.163)


def _walker_shell(p):
    """The round shell, the visor with its three eyes in front, the cell window behind and the snout's lugs."""
    profile = [(0.122, 0.072), (0.152, 0.125), (0.19, 0.133), (0.204, 0.133), (0.245, 0.112), (0.276, 0.07), (0.287, 0.03)]
    kit.turned(p, profile, [TRIM, TRIM, LIME, YELLOW, YELLOW, TRIM], n=14, caps=(TRIM, TRIM))
    kit.chip(p, TRIM, (-0.062, -0.149, 0.186), (0.062, -0.11, 0.234), 0.012, plane="y")
    eyes = [kit.dot_mark(CYAN, 0.0, 0.0, 0.015, 10), kit.dot_mark(BLACK, 0.0, 0.0, 0.006, 8),
            kit.dot_mark(CYAN, -0.036, 0.0, 0.009, 8), kit.dot_mark(CYAN, 0.036, 0.0, 0.009, 8)]
    kit.slab(p, BLACK, (0.0, -0.151, 0.21), (1, 0, 0), (0, 0, 1), kit.oblong(BLACK, 0, 0, 0.108, 0.036, 0.01)[1], eyes,
             depth=0.004)
    kit.chip(p, TRIM, (-0.052, 0.11, 0.17), (0.052, 0.145, 0.228), 0.012, plane="y")
    cells = kit.bar_marks(GREEN, 0.0, 0.0, 0.066, 0.034, 3, share=0.65, upright=True)
    kit.slab(p, BLACK, (0.0, 0.147, 0.199), (-1, 0, 0), (0, 0, 1), kit.oblong(BLACK, 0, 0, 0.08, 0.044, 0.008)[1], cells,
             depth=0.004)
    for side in (-1, 1):
        kit.chip(p, TRIM, (side * 0.021 - 0.005, -0.146, 0.15), (side * 0.021 + 0.005, -0.11, 0.176), 0.005, plane="x")


def _walker_leg(p, x, y):
    """One leg: hip knuckle in the shell, thigh up and out to the knee, shin down to a round rubber foot."""
    foot = Vector((x, y, 0.0))
    out = foot.normalized()
    pin = Vector((-out.y, out.x, 0.0))
    hip = out * 0.112 + Vector((0, 0, 0.163))
    knee = foot * 0.74 + Vector((0, 0, 0.228))
    kit.disc(p, GREY, hip, 0.024, 0.036, axis=pin, n=6)
    kit.sweep(p, YELLOW, [hip, knee], (0.018, 0.021), n=4)
    kit.disc(p, TRIM, knee, 0.025, 0.04, axis=pin, n=8)
    kit.disc(p, GREY, knee, 0.01, 0.048, axis=pin, n=6)
    kit.sweep(p, TRIM, [knee, foot + Vector((0, 0, 0.012))], (0.02, 0.012), n=4)
    kit.turned(p, [(0.0, 0.022), (0.009, 0.022), (0.019, 0.012)], RUBBER, origin=foot, n=6)


def _walker_rack(p):
    """The tool rack on its back: a tray holding a wrench, a screwdriver and a spool of welding wire."""
    kit.chip(p, TRIM, (-0.075, 0.028, 0.252), (0.075, 0.1, 0.29), 0.012, plane="x")
    wrench = [(-0.052, 0.28), (-0.038, 0.28), (-0.038, 0.33), (-0.024, 0.342), (-0.027, 0.36), (-0.038, 0.36), (-0.039, 0.346),
              (-0.051, 0.346), (-0.052, 0.36), (-0.063, 0.36), (-0.066, 0.342), (-0.052, 0.33)]
    kit.prism(p, GREY, wrench, 0.06, 0.072, bevel=0.0015, plane="y")
    at = (-0.004, 0.066, 0.0)
    kit.turned(p, [(0.285, 0.011), (0.292, 0.015), (0.325, 0.015), (0.332, 0.008)], LIME, origin=at, n=8)
    kit.turned(p, [(0.33, 0.0055), (0.36, 0.0045)], GREY, origin=at, n=6)
    for dx in (0.024, 0.064):
        kit.chip(p, GREY, (dx - 0.0035, 0.052, 0.284), (dx + 0.0035, 0.08, 0.324), 0.006, plane="x")
    centre = (0.044, 0.066, 0.318)
    kit.disc(p, GREY, centre, 0.006, 0.048, axis=(1, 0, 0), n=6)
    kit.disc(p, COPPER, centre, 0.022, 0.028, axis=(1, 0, 0), n=10)
    for dx in (-0.015, 0.015):
        kit.disc(p, TRIM, (0.044 + dx, 0.066, 0.318), 0.029, 0.005, axis=(1, 0, 0), n=10)


def _walker_snout(p):
    """The welding snout: boom, gas lead, copper nozzle and its arc tip. It tips up."""
    pivot = Vector(SNOUT)
    way = Vector((0.0, -0.82, -0.57)).normalized()
    with p.part("Snout", pivot=SNOUT, kind="hinge", axis="x", limit=-15):
        kit.disc(p, GREY, SNOUT, 0.0125, 0.032, axis=(1, 0, 0), n=8)
        neck = pivot + Vector((0.0, -0.038, -0.006))
        kit.sweep(p, GREY, [pivot, neck], 0.012, n=6)
        kit.turned(p, [(-0.006, 0.014), (0.004, 0.022), (0.03, 0.022), (0.036, 0.017)], [TRIM, YELLOW, TRIM], origin=neck,
                   axis=way, n=8)
        kit.turned(p, [(0.034, 0.016), (0.062, 0.0105), (0.068, 0.0125)], [COPPER, COPPER], origin=neck, axis=way, n=8,
                   caps=(COPPER, BLACK))
        kit.ball(p, AMBER, neck + way * 0.073, 0.009, n=6, axis=way)
        lead = [pivot + Vector((0, -0.006, 0.008)), neck + Vector((0, -0.002, 0.03)), neck + way * 0.045 + Vector((0, 0, 0.008))]
        kit.sweep(p, RUBBER, lead, 0.0048, n=5)


@piece("RepairDrone02")
def walking_drone():
    """Walking repair drone, 0.50 x 0.45 x 0.36. Fourteen-sided shell r 0.133 (z 0.12-0.29); visor with three eyes in front, cell
    window behind; six jointed legs, knees r 0.025, round feet r 0.022 out to x +-0.232; welding snout on lugs under the visor, which
    tips up; tool rack on the back with wrench, screwdriver and wire spool."""
    p = kit.Prop("SG_RepairDrone_02")
    _walker_shell(p)
    for x, y in FEET:
        _walker_leg(p, x, y)
    _walker_rack(p)
    _walker_snout(p)
    p.emit("light", "Arc", pos=(0.0, -0.23, 0.11), colour="warm", range=0.6, intensity=0.5, flicker=True, when="on", shape="point")
    p.emit("sound", "Steps", pos=(0.0, 0.0, 0.1), event="drone_hum", loop=True, loudness=0.2, when="on")
    return p


# ---- tracked repair drone -----------------------------------------------------------------------------------------------------------

BLUE = "truck_blue"
TRACK_X, TRACK_Z, TRACK_Y = 0.175, 0.086, 0.21
SHOULDER = (0.0, 0.12, 0.43)


def _stadium(radius):
    """The (y, z) outline of a track: two half rounds TRACK_Y each side of the middle."""
    pts = []
    for way, start in ((1, -pi / 2), (-1, pi / 2)):
        for k in range(5):
            a = start + pi * k / 4
            pts.append((way * TRACK_Y + radius * cos(a), TRACK_Z + radius * sin(a)))
    return pts


def _cleat_spots():
    """(y, z, angle) round the outside of a track: along the two straights and round both ends."""
    spots = [(-0.14 + 0.14 * i, z, a) for i in range(3) for z, a in ((0.163, pi / 2), (0.009, -pi / 2))]
    for way in (1, -1):
        a = 0.0 if way > 0 else pi
        spots.append((way * TRACK_Y + 0.078 * cos(a), TRACK_Z, a))
    return spots


def _track(p, side):
    """One track: the belt with its cleats, two end wheels and two road wheels with hubs."""
    x = side * TRACK_X
    kit.lib.frame(p, RUBBER, _stadium(0.08), _stadium(0.062), x - 0.044, x + 0.044, plane="x")
    for y, z, a in _cleat_spots():
        along = Vector((0.0, -sin(a), cos(a))) * 0.012
        out = Vector((0.0, cos(a), sin(a))) * 0.009
        mid = Vector((0.0, y, z))
        quad = [mid - along - out, mid + along - out, mid + along * 0.7 + out, mid - along * 0.7 + out]
        kit.prism(p, TRIM, [(q.y, q.z) for q in quad], x - 0.047, x + 0.047, plane="x")
    for y, radius in ((-TRACK_Y, 0.0635), (0.0, 0.063), (TRACK_Y, 0.0635)):
        kit.disc(p, GREY, (x, y, TRACK_Z), radius, 0.064, axis=(1, 0, 0), n=8)
        kit.turned(p, [(0.0, 0.032), (0.01, 0.028), (0.016, 0.01)], [BLUE, LIME], origin=(x + side * 0.03, y, TRACK_Z),
                   axis=(side, 0, 0), n=6)


def _crawler_base(p):
    """The chassis between the tracks, the axles and the deck that covers them, with head lamps in front."""
    kit.chip(p, TRIM, (-0.11, -0.235, 0.05), (0.11, 0.235, 0.192), 0.018, plane="x")
    for y in (-TRACK_Y, 0.0, TRACK_Y):
        kit.disc(p, TRIM, (0.0, y, TRACK_Z), 0.016, 2 * TRACK_X, axis=(1, 0, 0), n=4)
    kit.chip(p, BLUE, (-0.222, -0.255, 0.182), (0.222, 0.255, 0.212), 0.012)
    for side in (-1, 1):
        kit.disc(p, AMBER, (side * 0.175, -0.255, 0.197), 0.012, 0.008, axis=(0, 1, 0), n=4)


def _drawer_cabinet(p):
    """The open cabinet on the front half of the deck."""
    kit.block(p, BLUE, (-0.1388, -0.249, 0.209), (0.1388, -0.033, 0.224))
    kit.chip(p, BLUE, (-0.142, -0.252, 0.318), (0.142, -0.028, 0.338), 0.008)
    for side in (-1, 1):
        xs = sorted((side * 0.124, side * 0.14))
        kit.block(p, BLUE, (xs[0], -0.25, 0.218), (xs[1], -0.03, 0.323))
    kit.block(p, BLUE, (-0.128, -0.045, 0.218), (0.128, -0.031, 0.323))
    for side in (-1, 1):
        kit.slab(p, TRIM, (side * 0.1415, -0.14, 0.271), (0, side, 0), (0, 0, 1), kit.oblong(TRIM, 0, 0, 0.13, 0.06, 0.008)[1],
                 kit.bar_marks(BLACK, 0.0, 0.0, 0.1, 0.044, 3, upright=True), depth=0.004)
    vents = kit.bar_marks(BLACK, 0.0, 0.0, 0.18, 0.12, 3)
    kit.slab(p, GREY, (0.0, -0.14, 0.3395), (1, 0, 0), (0, 1, 0), kit.oblong(GREY, 0, 0, 0.22, 0.16)[1], vents, depth=0.004)


def _tool_drawer(p):
    """The drawer with a wrench, a driver and a roll of tape in it."""
    floor = 0.224 - kit.SEAT
    with p.part("Drawer", pivot=(0.0, -0.25, 0.27), kind="slide", axis="y", limit=-0.12):
        kit.block(p, GREY, (-0.1195, -0.256, floor), (0.1195, -0.0495, 0.236))
        for x0, x1 in ((-0.118, -0.108), (0.108, 0.118)):
            kit.block(p, GREY, (x0, -0.256, 0.232), (x1, -0.05, 0.27))
        kit.block(p, GREY, (-0.11, -0.062, 0.232), (0.11, -0.051, 0.269))
        kit.chip(p, TRIM, (-0.122, -0.264, 0.226), (0.122, -0.2495, 0.316), 0.008, plane="y")
        kit.sweep(p, LIME, [(-0.055, -0.262, 0.28), (-0.046, -0.28, 0.28), (0.046, -0.28, 0.28), (0.055, -0.262, 0.28)], 0.0075, n=4)
        kit.block(p, COPPER, (-0.085, -0.23, 0.234), (-0.062, -0.075, 0.248))
        kit.turned(p, [(0.0, 0.014), (0.07, 0.014), (0.072, 0.006), (0.15, 0.005)], [LIME, GREY, GREY], origin=(-0.01, -0.235, 0.248),
                   axis=(0, 1, 0), n=6)
        kit.torus(p, "label_red", (0.064, -0.14, 0.245), 0.028, 0.01, n=6, m=4)


def _crane_post(p):
    """The turret, the post and the yoke at the shoulder, with the lead up from the cell."""
    kit.turned(p, [(0.205, 0.072), (0.236, 0.068), (0.25, 0.046)], [TRIM, GREY], origin=(0.0, 0.12, 0.0), n=8)
    kit.turned(p, [(0.24, 0.036), (0.39, 0.028)], BLUE, origin=(0.0, 0.12, 0.0), n=8)
    kit.block(p, TRIM, (-0.046, 0.095, 0.378), (0.046, 0.145, 0.4))
    for side in (-1, 1):
        x = side * 0.038
        kit.chip(p, TRIM, (x - 0.009, 0.098, 0.39), (x + 0.009, 0.142, 0.455), 0.016, plane="x")
        kit.disc(p, LIME, (side * 0.048, 0.12, 0.43), 0.012, 0.008, axis=(1, 0, 0), n=6)
    kit.cable(p, RUBBER, [(-0.075, 0.2, 0.28), (-0.085, 0.17, 0.36), (-0.052, 0.138, 0.39), (-0.022, 0.13, 0.385)], 0.0085,
              n=4)


def _crane_arm(p):
    """The boom, the elbow, the forearm and the pincer."""
    elbow, wrist = Vector((0.0, -0.015, 0.565)), Vector((0.0, -0.185, 0.525))
    with p.part("Arm", pivot=SHOULDER, kind="hinge", axis="x", limit=-30):
        kit.disc(p, GREY, SHOULDER, 0.022, 2 * (0.029 + kit.SEAT), axis=(1, 0, 0), n=8)
        kit.sweep(p, BLUE, [SHOULDER, elbow], (0.026, 0.022), n=4)
        kit.disc(p, TRIM, elbow, 0.03, 0.052, axis=(1, 0, 0), n=8)
        kit.disc(p, LIME, elbow, 0.011, 0.064, axis=(1, 0, 0), n=6)
        kit.sweep(p, GREY, [elbow, wrist], (0.019, 0.016), n=4)
        kit.disc(p, TRIM, wrist, 0.026, 0.05, axis=(1, 0, 0), n=8)
        for way in (-1, 1):
            jaw = [(wrist.y, wrist.z + way * 0.008), (wrist.y - 0.04, wrist.z + way * 0.042), (wrist.y - 0.085, wrist.z + way * 0.038),
                   (wrist.y - 0.104, wrist.z + way * 0.008), (wrist.y - 0.078, wrist.z + way * 0.02),
                   (wrist.y - 0.045, wrist.z + way * 0.019), (wrist.y - 0.012, wrist.z - way * 0.006)]
            kit.prism(p, LIME, jaw, -0.011, 0.011, plane="x")


def _crawler_back(p):
    """The cell box behind the crane and the lamp mast at the back corner."""
    kit.chip(p, BLUE, (-0.13, 0.176, 0.205), (0.07, 0.25, 0.3), 0.014, plane="x")
    bars = kit.bar_marks(GREEN, 0.0, 0.0, 0.11, 0.046, 4, share=0.65, upright=True)
    kit.slab(p, BLACK, (-0.03, 0.2515, 0.254), (-1, 0, 0), (0, 0, 1), kit.oblong(BLACK, 0, 0, 0.14, 0.062, 0.01)[1], bars,
             depth=0.004)
    kit.turned(p, [(0.205, 0.024), (0.232, 0.022), (0.245, 0.0105), (0.652, 0.0085)], [TRIM, TRIM, GREY],
               origin=(0.165, 0.205, 0.0), n=6)
    kit.chip(p, TRIM, (0.13, 0.17, 0.635), (0.2, 0.23, 0.7), 0.014, plane="x")
    lamp = [kit.dot_mark(GREY, 0.0, 0.0, 0.027, 8), kit.dot_mark("glow_white", 0.0, 0.0, 0.02, 8)]
    kit.slab(p, BLACK, (0.165, 0.1685, 0.667), (1, 0, 0), (0, 0, 1), kit.oblong(BLACK, 0, 0, 0.062, 0.056, 0.012)[1], lamp,
             depth=0.004)


@piece("RepairDrone03")
def tracked_drone():
    """Tracked repair drone, 0.46 x 0.60 x 0.70. Two tracks 0.094 wide with cleats, three wheels each on axles through the chassis;
    deck over them with head lamps; open cabinet in front with a sliding tool drawer; crane on a turret with a folding arm and pincer,
    hinged at the shoulder; cell box behind; lamp mast at the back right corner."""
    p = kit.Prop("SG_RepairDrone_03")
    for side in (-1, 1):
        _track(p, side)
    _crawler_base(p)
    _drawer_cabinet(p)
    _tool_drawer(p)
    _crane_post(p)
    _crane_arm(p)
    _crawler_back(p)
    p.emit("light", "Mast", pos=(0.165, 0.16, 0.667), colour="cool", range=2.0, intensity=0.8, flicker=False, when="on",
           shape="point")
    p.emit("sound", "Tracks", pos=(0.0, 0.0, 0.1), event="drone_hum", loop=True, loudness=0.3, when="on")
    return p


# ---- drone dock ---------------------------------------------------------------------------------------------------------------------

OLIVE = "fabric_green"
PAD_Z = 0.044                   # m: the landing face
PLUG_Z = PAD_Z + 0.211          # m: the height of SG_RepairDrone_01's cell window when it stands on the pad
ARM_PIVOT = (0.0, 0.345, 0.292)


def _pad_marks():
    """The landing ring, the two skid bays of SG_RepairDrone_01 (x +-0.104, 0.27 long), a heading arrow and corner chevrons."""
    marks = kit.ring_marks(LIME, TRIM, 0.0, 0.0, 0.335, 0.024, n=20)
    for side in (-1, 1):
        marks.append(kit.oblong("label_white", side * 0.104, 0.0, 0.05, 0.31, 0.012))
        marks.append(kit.oblong(BLACK, side * 0.104, 0.0, 0.03, 0.29, 0.006))
    marks.append((LIME, [(-0.045, -0.2), (0.0, -0.265), (0.045, -0.2), (0.0, -0.218)]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            corner = [(0.355, 0.23), (0.355, 0.355), (0.23, 0.355), (0.23, 0.325), (0.325, 0.325), (0.325, 0.23)]
            pts = [(sx * a, sy * b) for a, b in corner]
            marks.append((LIME, pts if sx == sy else pts[::-1]))
    return marks


def _dock_pad(p):
    """The square pad with its marked face and four corner lamps."""
    kit.block(p, OLIVE, (-0.4, -0.4, 0.0), (0.4, 0.4, 0.04), cut=0.014)
    kit.slab(p, TRIM, (0.0, 0.0, PAD_Z), (1, 0, 0), (0, 1, 0), kit.oblong(TRIM, 0, 0, 0.752, 0.752, 0.05)[1], _pad_marks(),
             depth=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kit.turned(p, [(0.038, 0.022), (0.05, 0.02), (0.062, 0.01)], [GREY, AMBER], origin=(sx * 0.374, sy * 0.374, 0.0), n=8)


def _dock_post(p):
    """The charging post at the back edge with its status window."""
    kit.chip(p, OLIVE, (-0.066, 0.325, 0.035), (0.066, 0.39, 0.14), 0.016)
    bars = kit.bar_marks(GREEN, 0.0, 0.0, 0.07, 0.05, 3, share=0.6)
    kit.slab(p, BLACK, (0.0, 0.3235, 0.092), (1, 0, 0), (0, 0, 1), kit.oblong(BLACK, 0, 0, 0.09, 0.07, 0.008)[1], bars,
             depth=0.004)
    kit.turned(p, [(0.135, 0.032), (0.27, 0.024)], GREY, origin=(0.0, 0.362, 0.0), n=8)
    for side in (-1, 1):
        x = side * 0.028
        kit.chip(p, TRIM, (x - 0.008, 0.328, 0.255), (x + 0.008, 0.384, 0.312), 0.014, plane="x")
        kit.disc(p, LIME, (side * 0.037, ARM_PIVOT[1], ARM_PIVOT[2]), 0.01, 0.007, axis=(1, 0, 0), n=8)
    kit.chip(p, TRIM, (-0.022, 0.367, 0.29), (0.022, 0.386, 0.308), 0.004, plane="x")
    kit.turned(p, [(0.305, 0.011), (0.33, 0.011), (0.35, 0.005)], [TRIM, AMBER], origin=(0.0, 0.372, 0.0), n=8)


def _charge_arm(p):
    """The arm that holds the plug to a landed drone's cell window; it swings up out of the way."""
    elbow = Vector((0.0, 0.25, PLUG_Z + 0.022))
    tip = Vector((0.0, 0.139, PLUG_Z))
    back = tip + Vector((0.0, 0.05, 0.0))
    with p.part("ChargeArm", pivot=ARM_PIVOT, kind="hinge", axis="x", limit=-60):
        kit.disc(p, GREY, ARM_PIVOT, 0.019, 0.042, axis=(1, 0, 0), n=10)
        kit.sweep(p, OLIVE, [ARM_PIVOT, elbow], 0.02, n=4)
        kit.disc(p, TRIM, elbow, 0.022, 0.044, axis=(1, 0, 0), n=8, bevel=0.003)
        kit.sweep(p, GREY, [elbow, back], 0.013, n=6)
        kit.chip(p, LIME, (-0.028, 0.158, PLUG_Z - 0.022), (0.028, 0.196, PLUG_Z + 0.022), 0.008, plane="y")
        for x in (-0.016, 0.016):
            kit.chip(p, GOLD_PIN, (x - 0.005, tip.y, PLUG_Z - 0.008), (x + 0.005, 0.162, PLUG_Z + 0.008), 0.002, plane="x")
        lead = [ARM_PIVOT, Vector((0.0, 0.285, PLUG_Z + 0.075)), Vector((0.0, 0.215, PLUG_Z + 0.055)),
                Vector((0.0, 0.18, PLUG_Z + 0.018))]
        kit.sweep(p, RUBBER, lead, 0.007, n=5)


def _cable_drum(p):
    """The cable drum at the back corner, wound, with its lead to the post."""
    mid = Vector((0.24, 0.325, 0.11))
    for dx in (-0.047, 0.047):
        kit.chip(p, TRIM, (mid.x + dx - 0.007, mid.y - 0.026, 0.038), (mid.x + dx + 0.007, mid.y + 0.026, 0.12), 0.02, plane="x")
    kit.disc(p, GREY, mid, 0.011, 0.122, axis=(1, 0, 0), n=8)
    kit.disc(p, RUBBER, mid, 0.04, 0.07, axis=(1, 0, 0), n=12)
    for dx in (-0.033, 0.033):
        kit.disc(p, OLIVE, mid + Vector((dx, 0, 0)), 0.06, 0.009, axis=(1, 0, 0), n=12, bevel=0.002)
    kit.cable(p, RUBBER, [(0.225, 0.29, 0.092), (0.19, 0.27, 0.05), (0.12, 0.3, 0.05), (0.058, 0.352, 0.065)], 0.009, plug=GREY)


@piece("DroneDock01")
def drone_dock():
    """Drone dock, 0.80 x 0.80 x 0.35. Pad 0.80 square with a landing ring, skid bays at x +-0.104 and corner lamps; charging post at
    the back edge with status bars; hinged charging arm whose plug meets the cell window of SG_RepairDrone_01; wound cable drum."""
    p = kit.Prop("SG_DroneDock_01")
    _dock_pad(p)
    _dock_post(p)
    _charge_arm(p)
    _cable_drum(p)
    p.emit("light", "Status", pos=(0.0, 0.31, 0.095), colour="cool", range=0.8, intensity=0.5, flicker=False, when="on",
           shape="point")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
