"""Laboratory controls and furniture (ML_): desks, the reel computer, scopes, the periscope, chalkboard, workbench, skull and door.

Run:  blender --python art/scripts/lab_control.py
Sizes and parts are in docs/assets/briefs/mad-lab.md. Front is -Y, everything stands on z = 0.

Each piece's parts are listed in its docstring as size, place and what they touch. Faces that lie on one another are kept at least
1 mm apart; a joint crosses its neighbor by a few mm.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

OAK, OAK_DARK, BRASS, COPPER, IRON, STEEL = "wood_light", "wood_dark", "gold", "copper", "metal_dark", "metal_galv"
DARK, BLACK, RUBBER, RED, CREAM, FACE = "office_dark", "black", "rubber", "barn_red", "enamel_cream", "label_white"
AMBER, GREEN, MARK = "glow_amber", "glow_green", "label_red"
SCOPE, KHAKI, SCREEN, GRID, SLATE, STONE = "truck_blue", "leaf_dark", "screen", "fabric_green", "shingle", "rock"
TAPE, BONE, PAPER, WAX, COVER = "leather_brown", "horn_cream", "paper", "cloth_red", "book_green"
BOOKS = ("book_red", "book_blue", "book_green", "fabric_brown")

SOUND, SWITCH = "sound", "switch"
POWER, HUM, CLUNK, SCREEN_LAMP, READY, LAMPS = "Power", "Hum", "Clunk", "Screen", "Ready", "Lamps"
SOCKET, STAIN = "shadow", "dark_brown"
CANDLE_FLAME = (AMBER, AMBER, AMBER)          # one swatch, so that the Unlit preset puts the whole flame out
TOGGLE, PULL, HINGE, SLIDE, SPIN = "toggle", "pull", "hinge", "slide", "spin"
ALL_HANDS = ["human", "alien"]

ACROSS, UPWARD, BACKWARD, FRONT = (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, -1, 0)
SIDES = (-1, 1)

PIECES, piece = kit.lib.registry()


# ---- shared fittings ---------------------------------------------------------------------------------------------------------------

def _bar(p, colour, lo, hi):
    """A plain square bar from corner to corner."""
    p.box(colour, [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)])


def _front(p, colour, centre, width, height, marks=(), cut=0.01, depth=0.014):
    """A painted plate facing the front, its face at centre's y."""
    kit.slab(p, colour, centre, ACROSS, UPWARD, kit.oblong(colour, 0, 0, width, height, cut)[1], list(marks), depth=depth)


def _side(p, colour, centre, way, width, height, marks=(), cut=0.01, depth=0.016):
    """A painted plate facing -X (way -1) or +X (way 1)."""
    kit.slab(p, colour, centre, (0, way, 0), UPWARD, kit.oblong(colour, 0, 0, width, height, cut)[1], list(marks), depth=depth)


def _rear(p, colour, centre, width, height, marks=(), cut=0.01, depth=0.014):
    """A painted plate facing the back."""
    kit.slab(p, colour, centre, (-1, 0, 0), UPWARD, kit.oblong(colour, 0, 0, width, height, cut)[1], list(marks), depth=depth)


def _stroke(colour, start, end, thick):
    """A mark: a straight band from start to end (2D points)."""
    a, b = Vector(start), Vector(end)
    way = (b - a).normalized()
    off = Vector((-way.y, way.x)) * (thick / 2)
    return colour, [tuple(a - off), tuple(b - off), tuple(b + off), tuple(a + off)]


def _needle(radius, angle, colour=BLACK):
    """A mark: a dial's needle at `angle` from the right."""
    u, v = (cos(angle), sin(angle)), (-sin(angle), cos(angle))
    reach, half = radius * 0.64, radius * 0.08
    return colour, [(v[0] * half, v[1] * half), (-v[0] * half, -v[1] * half), (u[0] * reach, u[1] * reach)]


class Slope:
    """A slanted face running up and back from `low` to `high`, both (y, z); its own surface lies `lift` above that line."""

    def __init__(self, low, high, lift=0.0):
        run = Vector((0.0, high[0] - low[0], high[1] - low[1]))
        self.along = run.normalized()
        self.normal = Vector((0.0, -self.along.z, self.along.y))
        self.origin = Vector((0.0, low[0], low[1])) + self.normal * lift

    def at(self, x, v, h=0.0):
        """The point x across, v up the slope and h out of it."""
        return self.origin + Vector((x, 0.0, 0.0)) + self.along * v + self.normal * h

    def plate(self, p, colour, spot, outline, marks=(), depth=0.014):
        """A painted plate lying on the slope, its middle at `spot` (x, v, h)."""
        kit.slab(p, colour, self.at(*spot), ACROSS, self.along, outline, list(marks), depth=depth)


def _switch_toggle(p, face, x, v, tip):
    """A fixed toggle switch on a slope: its collar, stick and knob."""
    kit.turned(p, [(-0.006, 0.022), (0.012, 0.018)], BRASS, origin=face.at(x, v), axis=face.normal, n=6)
    top = face.at(x, v + 0.022, 0.052)
    kit.lib.rod(p, BRASS, face.at(x, v, 0.006), top, 0.007, n=4)
    kit.turned(p, [(-0.012, 0.009), (0.012, 0.014)], tip, origin=top, axis=top - face.at(x, v), n=6)


# ---- control desk ------------------------------------------------------------------------------------------------------------------

LEVERS = (-0.19, 0.0, 0.19)
SMALL_DIALS = (0.24, 0.39, 0.54, 0.69)
BULBS = (0.31, 0.465, 0.62)


def _desk_pedestal(p, side):
    """One cabinet, 0.36 x 0.70 to z 0.79 on an iron plinth, with its front panel and knob and a vent panel on the outer side."""
    xs = sorted((side * 0.50, side * 0.86))
    _bar(p, IRON, (min(side * 0.48, side * 0.88), -0.345, 0.0), (max(side * 0.48, side * 0.88), 0.395, 0.08))
    _bar(p, OAK, (xs[0], -0.32, 0.06), (xs[1], 0.38, 0.79))
    _front(p, IRON, (side * 0.68, -0.328, 0.43), 0.26, 0.58, cut=0.025)
    kit.disc(p, BRASS, (side * 0.595, -0.338, 0.55), 0.022, 0.026, axis=BACKWARD, n=6)
    _side(p, IRON, (side * 0.868, 0.03, 0.43), side, 0.46, 0.5, kit.bar_marks(BLACK, 0.0, 0.0, 0.3, 0.28, 4), cut=0.03)


def _desk_body(p):
    """The top with its sloped front (x +-0.90, y +-0.40, z 0.76-1.00), the back board for the dials (to z 1.337) and its iron cap,
    the brass rail on three brackets, the foot bar between the pedestals and the knee board."""
    profile = [(-0.4, 0.76), (0.4, 0.76), (0.4, 1.0), (0.08, 1.0), (-0.4, 0.84)]
    kit.prism(p, OAK, profile, -0.9, 0.9, bevel=0.008, plane="x")
    _bar(p, OAK, (-0.8, 0.2, 0.96), (0.8, 0.36, 1.337))
    kit.chip(p, IRON, (-0.83, 0.18, 1.32), (0.83, 0.385, 1.35), 0.012)
    kit.disc(p, BRASS, (0.0, -0.432, 0.8), 0.016, 1.6, axis=ACROSS, n=6)
    for x in (-0.7, 0.0, 0.7):
        _bar(p, BRASS, (x - 0.012, -0.432, 0.79), (x + 0.012, -0.395, 0.81))
    kit.disc(p, BRASS, (0.0, -0.15, 0.16), 0.018, 1.04, axis=ACROSS, n=6)
    _bar(p, IRON, (-0.52, 0.3, 0.3), (0.52, 0.335, 0.78))


def _desk_back(p):
    """The vented hatch on the back of the dial board and the cable from it down into the right pedestal."""
    _rear(p, IRON, (0.0, 0.368, 1.15), 0.9, 0.24, kit.bar_marks(BLACK, 0.0, 0.0, 0.6, 0.12, 5, upright=True), cut=0.03)
    path = [(0.6, 0.35, 1.1), (0.6, 0.418, 1.04), (0.6, 0.418, 0.5), (0.6, 0.414, 0.2), (0.6, 0.37, 0.16)]
    kit.cable(p, RUBBER, path, 0.016)


def _big_dial(p):
    """The center dial r 0.15 at z 1.158: a brass rim on the board and its painted face inside it."""
    centre = (0.0, 0.2, 1.158)
    kit.ring_solid(p, BRASS, centre, FRONT, [(-0.006, 0.15), (0.02, 0.15), (0.02, 0.122), (-0.006, 0.122)], n=12)
    marks = [_stroke(BLACK, (0.092 * cos(a), 0.092 * sin(a)), (0.116 * cos(a), 0.116 * sin(a)), 0.012)
             for a in (radians(d) for d in (200, 90, -20))]
    marks += [_needle(0.135, radians(115)), kit.dot_mark(BLACK, 0.0, 0.0, 0.016, 8)]
    kit.slab(p, FACE, (0.0, 0.191, 1.158), ACROSS, UPWARD, kit.circle(12, 0.136), marks, depth=0.013)


def _small_dials(p):
    """Eight dials r 0.062 at z 1.10, four each side of the big one, and six lamps in a row above them at z 1.25."""
    for side in SIDES:
        for i, x in enumerate(SMALL_DIALS):
            marks = [kit.dot_mark(FACE, 0.0, 0.0, 0.048, 6), _needle(0.054, radians(140 - 35 * i * side))]
            kit.slab(p, BRASS, (side * x, 0.188, 1.1), ACROSS, UPWARD, kit.circle(6, 0.066), marks, depth=0.016)
        for x in BULBS:
            kit.disc(p, BRASS, (side * x, 0.196, 1.25), 0.031, 0.016, axis=BACKWARD, n=6)
            kit.turned(p, [(-0.004, 0.022), (0.024, 0.01)], AMBER, origin=(side * x, 0.19, 1.25), axis=FRONT, n=6)


def _lever_mount(p, face, x):
    """The two cheeks the lever's hub sits between, standing on its slot in the plate, and the pin head on the outer one."""
    cheek = [(-0.022, -0.006), (0.022, -0.006), (0.014, 0.055), (-0.014, 0.055)]
    for outer in (x - 0.011 + kit.SEAT, x + 0.022):
        kit.slab(p, IRON, face.at(outer, 0.24), face.along, face.normal, cheek, depth=0.011 + kit.SEAT)
    kit.disc(p, BRASS, face.at(x + 0.023, 0.24, 0.036), 0.009, 0.008, axis=ACROSS, n=6)


def _lever(p, face, number, x):
    """A lever leaning back 20 degrees: hub 0.022 wide between the cheeks, rod and a 32 mm grip 0.20 from the pivot."""
    pivot = face.at(x, 0.24, 0.036)
    way = face.normal * cos(radians(20)) + face.along * sin(radians(20))
    with p.part(f"Lever{number}", pivot=pivot, kind=HINGE, axis="x", limit=40):
        kit.disc(p, BRASS, pivot, 0.016, 0.022, axis=ACROSS, n=8)
        kit.lib.rod(p, STEEL, pivot + way * 0.008, pivot + way * 0.125, 0.008, n=4)
        kit.turned(p, [(0.11, 0.01), (0.126, 0.016), (0.19, 0.016), (0.205, 0.009)], RED, origin=pivot, axis=way, n=6)


def _desk_keys(p, face):
    """Six push buttons on the left of the slope and three toggles on the right."""
    for i, x in enumerate((-0.72, -0.56, -0.4)):
        for j, v in enumerate((0.15, 0.31)):
            cap = RED if (i + j) % 2 else FACE
            kit.turned(p, [(-0.004, 0.03), (0.01, 0.028), (0.026, 0.018)], [BRASS, cap], origin=face.at(x, v), axis=face.normal, n=5)
    for x in (0.42, 0.57, 0.72):
        _switch_toggle(p, face, x, 0.22, RED)


@piece("ControlDesk01")
def control_desk():
    """Control desk, 1.80 x 0.85 x 1.35. Two pedestals x +-0.50..0.86 with knee space between; the oak top x +-0.90 with a front slope
    from (y -0.40, z 0.84) to (0.08, 1.00) carrying an iron plate, three levers, six buttons and three toggles; the dial board on its
    back with a big dial, eight small and six lamps; iron cap at 1.35; brass rail in front; hatch and cable behind."""
    p = kit.Prop("ML_ControlDesk_01")
    for side in SIDES:
        _desk_pedestal(p, side)
    _desk_body(p)
    _desk_back(p)
    face = Slope((-0.4, 0.84), (0.08, 1.0), lift=0.008)
    labels = [kit.oblong(BRASS, x, -0.17, 0.09, 0.024) for x in LEVERS]
    slots = [kit.oblong(BLACK, x, -0.015, 0.05, 0.22, 0.01) for x in LEVERS]
    face.plate(p, IRON, (0.0, 0.255, 0.0), kit.oblong(IRON, 0, 0, 1.72, 0.47, 0.03)[1], labels + slots, depth=0.016)
    _big_dial(p)
    _small_dials(p)
    for number, x in enumerate(LEVERS, 1):
        _lever_mount(p, face, x)
        _lever(p, face, number, x)
    _desk_keys(p, face)
    kit.lamp(p, LAMPS, (-0.296, 0.19, 1.252), colour="warm")
    p.emit(SOUND, HUM, pos=(0.0, 0.0, 0.9), event="generator_hum", loop=True, loudness=0.3, when="on")
    p.emit(SWITCH, POWER, pos=(0.65, -0.2, 0.98), controls=[LAMPS, HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- corner control stand ----------------------------------------------------------------------------------------------------------

WHEEL_AT = Vector((0.0, -0.09, 0.62))


def _stand_body(p):
    """The iron foot 0.60 x 0.56, the turned column at y 0.08 and the head with its slanted front, bolted to the floor."""
    kit.chip(p, IRON, (-0.3, -0.26, 0.0), (0.3, 0.3, 0.05), 0.12)
    kit.bolts(p, BRASS, [(x, y, 0.05) for x in (-0.22, 0.22) for y in (-0.17, 0.21)], 0.022, 0.018)
    kit.turned(p, [(0.04, 0.13), (0.13, 0.095), (0.85, 0.085), (0.94, 0.13)], IRON, origin=(0.0, 0.08, 0.0), n=10)
    head = [(-0.2, 0.92), (0.28, 0.92), (0.28, 1.14), (0.14, 1.14), (-0.2, 1.0)]
    kit.prism(p, IRON, head, -0.31, 0.31, bevel=0.01, plane="x")


def _stand_gauge(p, face, x, angle):
    """A gauge r 0.095 on the slant plate: brass rim and painted face."""
    centre = face.at(x, 0.19)
    kit.ring_solid(p, BRASS, centre, face.normal, [(-0.006, 0.095), (0.022, 0.095), (0.022, 0.078), (-0.006, 0.078)], n=12)
    marks = [kit.oblong(MARK, 0.045, 0.03, 0.018, 0.018), _needle(0.085, angle), kit.dot_mark(BLACK, 0.0, 0.0, 0.01, 6)]
    face.plate(p, FACE, (x, 0.19, 0.009), kit.circle(12, 0.083), marks, depth=0.012)


def _speaking_tube(p):
    """A brass tube r 0.018 out of the head's right side, bent up and forward to an open funnel at z 1.20."""
    path = [(0.24, 0.17, 1.04), (0.35, 0.17, 1.05), (0.375, 0.12, 1.12), (0.37, 0.02, 1.185), (0.345, -0.05, 1.195)]
    kit.sweep(p, BRASS, path, 0.018, n=6)
    funnel = [(-0.02, 0.024), (0.07, 0.055), (0.07, 0.046), (-0.02, 0.008)]
    kit.ring_solid(p, BRASS, path[-1], FRONT, funnel, n=10)


def _stand_back(p):
    """The vent plate on the head's back and a pipe from under the head down into the foot."""
    _rear(p, BRASS, (0.0, 0.288, 1.03), 0.3, 0.12, kit.bar_marks(BLACK, 0.0, 0.0, 0.2, 0.07, 5, upright=True))
    kit.cable(p, BRASS, [(0.11, 0.21, 0.93), (0.11, 0.225, 0.75), (0.11, 0.225, 0.2), (0.11, 0.21, 0.045)], 0.018,
              plug=BRASS, plug_radius=0.03)


def _great_wheel(p):
    """The wheel r 0.25 on a stub from the column: rim 36 mm thick, four spokes, hub and a 34 mm knob at the upper right."""
    back = WHEEL_AT.y + 0.025
    kit.disc(p, BRASS, (0.0, (back - kit.SEAT + 0.02) / 2, WHEEL_AT.z), 0.018, 0.02 - back + kit.SEAT, axis=BACKWARD, n=8)
    kit.disc(p, BRASS, (0.0, -0.006, WHEEL_AT.z), 0.045, 0.024, axis=BACKWARD, n=10)
    with p.part("Wheel", pivot=WHEEL_AT, kind=SPIN, axis="y", limit=360):
        kit.torus(p, RED, WHEEL_AT, 0.25, 0.018, axis=BACKWARD, n=20, m=6)
        for a in (pi / 4, 3 * pi / 4):
            reach = Vector((cos(a), 0.0, sin(a))) * 0.25
            kit.lib.rod(p, RED, WHEEL_AT - reach, WHEEL_AT + reach, 0.012, n=4)
        kit.disc(p, BRASS, WHEEL_AT, 0.045, 0.05, axis=BACKWARD, n=10, bevel=0.008)
        rim = WHEEL_AT + Vector((cos(pi / 4), 0.0, sin(pi / 4))) * 0.25
        kit.turned(p, [(0.008, 0.011), (0.028, 0.017), (0.095, 0.017), (0.108, 0.01)], OAK_DARK, origin=rim, axis=FRONT, n=8)


@piece("ControlDesk02")
def corner_stand():
    """Corner control stand, 0.71 x 0.56 x 1.25. Iron foot and column; head x +-0.31 with a slope from (y -0.20, z 1.00) to (0.14,
    1.14) carrying a copper plate, two gauges and a lamp; a great wheel on the column's front under it; speaking tube on the right;
    pipe and vent behind."""
    p = kit.Prop("ML_ControlDesk_02")
    _stand_body(p)
    face = Slope((-0.2, 1.0), (0.14, 1.14), lift=0.008)
    face.plate(p, COPPER, (0.0, 0.185, 0.0), kit.oblong(COPPER, 0, 0, 0.56, 0.33, 0.02)[1], depth=0.016)
    for x, angle in ((-0.14, radians(130)), (0.14, radians(60))):
        _stand_gauge(p, face, x, angle)
    kit.turned(p, [(-0.004, 0.028), (0.014, 0.026)], BRASS, origin=face.at(0.0, 0.305), axis=face.normal, n=8)
    kit.turned(p, [(0.01, 0.019), (0.03, 0.015), (0.04, 0.007)], GREEN, origin=face.at(0.0, 0.305), axis=face.normal, n=6)
    _speaking_tube(p)
    _stand_back(p)
    _great_wheel(p)
    kit.lamp(p, READY, face.at(0.0, 0.305, 0.06), colour="green")
    p.emit(SWITCH, "Wheel", pos=(0.18, -0.2, 0.8), controls=[READY], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- reel computer -----------------------------------------------------------------------------------------------------------------

REEL_X, REEL_Z, ROLLER_X, ROLLER_Z = 0.18, 1.56, 0.277, 1.33


def _computer_case(p):
    """Plinth, lower body to 0.80, the switch ledge sloping out to y -0.35, upper body to 1.82 and the crown to 1.85."""
    kit.chip(p, IRON, (-0.41, -0.3, 0.0), (0.41, 0.31, 0.08), 0.02)
    kit.block(p, CREAM, (-0.4, -0.28, 0.07), (0.4, 0.3, 0.8), cut=0.02)
    ledge = [(-0.35, 0.78), (0.28, 0.78), (0.28, 0.94), (-0.22, 0.94), (-0.35, 0.86)]
    kit.prism(p, CREAM, ledge, -0.42, 0.42, bevel=0.008, plane="x")
    kit.block(p, CREAM, (-0.38, -0.22, 0.93), (0.38, 0.3, 1.82), cut=0.02)
    kit.chip(p, IRON, (-0.4, -0.245, 1.81), (0.4, 0.315, 1.85), 0.02)


def _computer_front(p):
    """The paper slot with its tongue, the vent panel low down, and the seven toggles on the ledge."""
    _front(p, BRASS, (0.0, -0.29, 0.62), 0.22, 0.05, [kit.oblong(BLACK, 0.0, 0.0, 0.16, 0.014)], depth=0.018)
    _bar(p, FACE, (-0.07, -0.335, 0.6), (0.07, -0.283, 0.605))
    _front(p, DARK, (0.0, -0.288, 0.33), 0.56, 0.32, kit.bar_marks(BLACK, 0.0, 0.0, 0.42, 0.2, 5), cut=0.03, depth=0.016)
    face = Slope((-0.35, 0.86), (-0.22, 0.94))
    for i in range(7):
        _switch_toggle(p, face, -0.3 + 0.1 * i, 0.07, BLACK)


def _lamp_grid(p):
    """The black lamp panel under the reels, 6 by 3 lamps, every fifth a dead red one."""
    spots = kit.key_marks(AMBER, 0.0, 0.0, 0.54, 0.12, 6, 3, share=0.45)
    marks = [(MARK if i % 5 == 2 else colour, outline) for i, (colour, outline) in enumerate(spots)]
    _front(p, BLACK, (0.0, -0.228, 1.115), 0.62, 0.16, marks, cut=0.02, depth=0.016)


def _tape_path(p):
    """Two guide rollers, the reading head between them and the tape from reel to reel under all three."""
    for side in SIDES:
        kit.disc(p, BRASS, (side * ROLLER_X, -0.248, ROLLER_Z), 0.022, 0.048, axis=BACKWARD, n=10)
    kit.chip(p, BRASS, (-0.045, -0.272, 1.268), (0.045, -0.22, 1.306), 0.01, plane="y")
    left = [(-0.301, 1.565), (-0.301, 1.33), (-0.293, 1.313), (-0.277, 1.308)]
    path = [(x, -0.26, z) for x, z in left] + [(-x, -0.26, z) for x, z in left[::-1]]
    kit.sweep(p, TAPE, path, 0.01, n=4)


def _reel(p, number, x):
    """A reel r 0.15 spinning on a spindle: wound tape between two flanges, the front one with three holes."""
    pivot = (x, -0.26, REEL_Z)
    start = -0.238 - kit.SEAT
    kit.disc(p, BRASS, (x, (start - 0.222) / 2, REEL_Z), 0.012, -0.222 - start, axis=BACKWARD, n=8)
    holes = []
    for k in range(3):
        mid = pi / 2 + 2 * pi * k / 3
        outer = [(0.122 * cos(mid + d), 0.122 * sin(mid + d)) for d in (-0.65, -0.22, 0.22, 0.65)]
        inner = [(0.052 * cos(mid + d), 0.052 * sin(mid + d)) for d in (0.4, -0.4)]
        holes.append((TAPE, outer + inner))
    with p.part(f"Reel{number}", pivot=pivot, kind=SPIN, axis="y", limit=360):
        kit.disc(p, TAPE, pivot, 0.11, 0.028, axis=BACKWARD, n=16)
        kit.slab(p, STEEL, (x, -0.282, REEL_Z), ACROSS, UPWARD, kit.circle(16, 0.15), holes, depth=0.012)
        kit.disc(p, STEEL, (x, -0.244, REEL_Z), 0.15, 0.012, axis=BACKWARD, n=16)
        kit.disc(p, BRASS, (x, -0.286, REEL_Z), 0.028, 0.014, axis=BACKWARD, n=8)


def _computer_sides(p):
    """Vent panels on both sides, the back hatch with its latch and the mains cable to the floor."""
    for side in SIDES:
        _side(p, DARK, (side * 0.408, 0.02, 0.43), side, 0.38, 0.42, kit.bar_marks(BLACK, 0.0, 0.0, 0.26, 0.24, 5), cut=0.03)
    _rear(p, DARK, (0.0, 0.308, 1.38), 0.56, 0.66, kit.bar_marks(BLACK, 0.0, 0.12, 0.4, 0.24, 5), cut=0.03)
    _bar(p, BRASS, (0.21, 0.3, 1.19), (0.25, 0.322, 1.29))
    kit.cable(p, RUBBER, [(0.2, 0.29, 0.3), (0.2, 0.325, 0.25), (0.2, 0.33, 0.02), (0.36, 0.32, 0.02)], 0.015,
              plug=BRASS, plug_radius=0.022)


@piece("ReelComputer01")
def reel_computer():
    """Reel computer cabinet, 0.84 x 0.68 x 1.85. Cream case on an iron plinth; a dark plate at z 1.22-1.78 carrying two spinning
    reels, rollers, head and tape; lamp grid below; ledge with seven switches; paper slot and vents; hatch and cable behind."""
    p = kit.Prop("ML_ReelComputer_01")
    _computer_case(p)
    _computer_front(p)
    _front(p, DARK, (0.0, -0.228, 1.5), 0.7, 0.56, cut=0.04, depth=0.02)
    _lamp_grid(p)
    _tape_path(p)
    for number, side in enumerate(SIDES, 1):
        _reel(p, number, side * REEL_X)
    _computer_sides(p)
    kit.lamp(p, LAMPS, (0.0, -0.24, 1.115), colour="warm", flicker=True)
    p.emit(SOUND, HUM, pos=(0.0, -0.25, 1.45), event="generator_hum", loop=True, loudness=0.3, when="on")
    p.emit(SWITCH, POWER, pos=(-0.3, -0.33, 0.92), controls=[LAMPS, HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- oscilloscope ------------------------------------------------------------------------------------------------------------------

def _scope_case(p):
    """Four rubber feet, the case 0.29 x 0.38 to z 0.295, the cream front, vented sides and the tube's bulge at the back."""
    for x in (-0.11, 0.11):
        for y in (-0.14, 0.16):
            kit.disc(p, RUBBER, (x, y, 0.016), 0.022, 0.032, n=6)
    kit.block(p, SCOPE, (-0.145, -0.18, 0.028), (0.145, 0.2, 0.295), cut=0.02)
    _front(p, CREAM, (0.0, -0.19, 0.16), 0.262, 0.245, cut=0.02)
    for side in SIDES:
        _side(p, SCOPE, (side * 0.151, 0.02, 0.165), side, 0.22, 0.15, kit.bar_marks(BLACK, 0.0, 0.0, 0.14, 0.09, 4), depth=0.01)
    kit.turned(p, [(0.0, 0.1), (0.028, 0.085), (0.04, 0.055)], SCOPE, origin=(0.0, 0.195, 0.17), axis=BACKWARD, n=10)


def _scope_screen(p):
    """The brass bezel r 0.093 at z 0.20 and the screen in it: a grid and a wave in its surface."""
    loop = [(-0.006, 0.093), (0.022, 0.093), (0.022, 0.076), (-0.006, 0.076)]
    kit.ring_solid(p, BRASS, (0.0, -0.19, 0.2), FRONT, loop, n=16)
    line = [(-0.064 + 0.016 * i, 0.028 * sin(pi * i / 2.7)) for i in range(9)]
    wave = GREEN, [(a, b - 0.004) for a, b in line] + [(a, b + 0.004) for a, b in line[::-1]]
    grid = [kit.oblong(GRID, 0.0, v, 0.11, 0.003) for v in (-0.045, 0.045)]
    grid += [kit.oblong(GRID, u, 0.0, 0.003, 0.074) for u in (-0.036, 0.036)]
    kit.slab(p, SCREEN, (0.0, -0.199, 0.2), ACROSS, UPWARD, kit.circle(16, 0.081), grid + [wave], depth=0.012)


def _scope_handle(p):
    """Two brass posts on the top and a 32 mm wooden grip between them."""
    for y in (-0.07, 0.09):
        _bar(p, BRASS, (-0.009, y - 0.009, 0.29), (0.009, y + 0.009, 0.352))
    kit.disc(p, OAK_DARK, (0.0, 0.01, 0.352), 0.016, 0.19, axis=BACKWARD, n=8)


def _scope_probe(p):
    """A lead from a terminal on the right side to a probe lying on the table in front."""
    kit.disc(p, BRASS, (0.147, -0.1, 0.07), 0.016, 0.022, axis=ACROSS, n=8)
    tail = Vector((0.155, -0.21, 0.012))
    kit.sweep(p, RUBBER, [(0.153, -0.1, 0.07), (0.17, -0.12, 0.045), (0.17, -0.18, 0.012), tail], 0.006, n=4)
    way = Vector((-0.96, -0.27, 0.0))
    kit.turned(p, [(-0.008, 0.008), (0.01, 0.011), (0.065, 0.01)], RED, origin=tail, axis=way, n=6)
    kit.turned(p, [(0.062, 0.006), (0.095, 0.002)], BRASS, origin=tail, axis=way, n=6)


@piece("Oscilloscope01")
def oscilloscope():
    """Oscilloscope, 0.33 x 0.46 x 0.37. Case on four feet; bezel and screen on the upper front; four knobs under it; wooden handle on
    top; vents on the sides; tube bulge behind; probe lead on the right."""
    p = kit.Prop("ML_Oscilloscope_01")
    _scope_case(p)
    _scope_screen(p)
    for x in (-0.099, -0.033, 0.033, 0.099):
        kit.turned(p, [(-0.004, 0.023), (0.012, 0.022), (0.032, 0.015)], BLACK, origin=(x, -0.19, 0.068), axis=FRONT, n=8)
    _scope_handle(p)
    _scope_probe(p)
    kit.lamp(p, SCREEN_LAMP, (0.0, -0.22, 0.2), colour="green")
    p.emit(SWITCH, POWER, pos=(-0.099, -0.23, 0.068), controls=[SCREEN_LAMP], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- radar set ---------------------------------------------------------------------------------------------------------------------

RADAR_TILT, RADAR_PIVOT = radians(18), 0.9

def _radar_stand(p):
    """The bolted foot r 0.29 and the pedestal that carries the drum."""
    kit.turned(p, [(0.0, 0.29), (0.04, 0.29), (0.07, 0.2)], IRON, n=12)
    kit.bolts(p, BRASS, [(0.24 * cos(a), 0.24 * sin(a), 0.052) for a in (pi / 4 + pi / 2 * k for k in range(4))], 0.02, 0.022)
    kit.turned(p, [(0.06, 0.16), (0.13, 0.12), (0.72, 0.11), (0.82, 0.2)], IRON, n=10)


def _tipped(x, y, z):
    """A point of the radar's head, tipped RADAR_TILT toward the front about the line y 0, z RADAR_PIVOT."""
    up = z - RADAR_PIVOT
    return Vector((x, y * cos(RADAR_TILT) - up * sin(RADAR_TILT), RADAR_PIVOT + y * sin(RADAR_TILT) + up * cos(RADAR_TILT)))


RADAR_UP = (0.0, -sin(RADAR_TILT), cos(RADAR_TILT))
RADAR_BACK = (0.0, cos(RADAR_TILT), sin(RADAR_TILT))
RADAR_FRONT = (0.0, -cos(RADAR_TILT), -sin(RADAR_TILT))


def _radar_screen(p):
    """The drum, the brass bezel and the screen: two range rings, the sweep and three marks in its surface."""
    profile = [(0.8, 0.22), (0.86, 0.29), (0.98, 0.3), (1.0, 0.27)]
    kit.turned(p, [(z - RADAR_PIVOT, r) for z, r in profile], KHAKI, origin=(0.0, 0.0, RADAR_PIVOT), axis=RADAR_UP, n=16,
               phase=pi / 16)
    loop = [(-0.008, 0.255), (0.025, 0.25), (0.025, 0.215), (-0.008, 0.215)]
    kit.ring_solid(p, BRASS, _tipped(0.0, 0.0, 1.0), RADAR_UP, loop, n=16, phase=pi / 16)
    marks = kit.ring_marks(GRID, SCREEN, 0.0, 0.0, 0.17, 0.01, n=12) + kit.ring_marks(GRID, SCREEN, 0.0, 0.0, 0.09, 0.01, n=12)
    marks.append((GREEN, [(0.0, 0.0)] + [(0.2 * cos(radians(d)), 0.2 * sin(radians(d))) for d in (35, 52, 70)]))
    marks += [kit.dot_mark(GREEN, a, b, 0.017, 6) for a, b in ((-0.11, 0.07), (-0.05, -0.135), (0.125, -0.04))]
    kit.slab(p, SCREEN, _tipped(0.0, 0.0, 1.006), ACROSS, RADAR_BACK, kit.circle(16, 0.224), marks, depth=0.012)


def _radar_hood(p):
    """A shade round the back of the screen, highest behind it and open above."""
    steps = 10
    rings = []
    for i in range(steps + 1):
        share = i / steps
        angle = radians(15 + 150 * share)
        top = 1.025 + 0.12 * sin(pi * share)
        section = ((0.272, 0.985), (0.252, top), (0.236, top - 0.004), (0.258, 0.985))
        rings.append([_tipped(r * cos(angle), r * sin(angle), z) for r, z in section])
    kit.loft(p, rings, KHAKI)


def _radar_wheel(p):
    """The fixed hand wheel on the front of the pedestal: a 30 mm rim on three spokes and a stub."""
    hub = Vector((0.0, -0.175, 0.55))
    kit.disc(p, BRASS, (0.0, -0.135, hub.z), 0.022, 0.08, axis=BACKWARD, n=8)
    kit.torus(p, BRASS, hub, 0.1, 0.015, axis=BACKWARD, n=16, m=6)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        kit.lib.rod(p, BRASS, hub, hub + Vector((cos(a), 0.0, sin(a))) * 0.1, 0.008, n=4)
    kit.disc(p, BRASS, hub, 0.028, 0.03, axis=BACKWARD, n=8)


def _radar_fittings(p):
    """The control plate with two knobs and a lamp on the drum's front, and the cable from the pedestal back into the foot."""
    kit.slab(p, IRON, _tipped(0.0, -0.302, 0.92), ACROSS, RADAR_UP, kit.oblong(IRON, 0, 0, 0.2, 0.075, 0.01)[1], depth=0.028)
    for x in (-0.055, 0.015):
        kit.turned(p, [(-0.004, 0.022), (0.026, 0.017)], BLACK, origin=_tipped(x, -0.302, 0.92), axis=RADAR_FRONT, n=8)
    kit.turned(p, [(-0.004, 0.018), (0.008, 0.016), (0.018, 0.008)], GREEN, origin=_tipped(0.07, -0.302, 0.92), axis=RADAR_FRONT,
               n=6)
    kit.cable(p, RUBBER, [(0.0, 0.1, 0.4), (0.0, 0.19, 0.34), (0.0, 0.22, 0.14), (0.0, 0.2, 0.05)], 0.016,
              plug=BRASS, plug_radius=0.028)


@piece("RadarScope01")
def radar_scope():
    """Radar set, 0.60 x 0.62 x 1.20. Foot, pedestal and drum; screen r 0.22 facing up in a bezel; hood round its back; hand wheel on
    the pedestal; knobs and lamp on the drum; cable behind."""
    p = kit.Prop("ML_RadarScope_01")
    _radar_stand(p)
    _radar_screen(p)
    _radar_hood(p)
    _radar_wheel(p)
    _radar_fittings(p)
    kit.lamp(p, SCREEN_LAMP, _tipped(0.0, 0.0, 1.03), colour="green")
    p.emit(SOUND, HUM, pos=(0.0, 0.0, 0.9), event="gate_hum", loop=True, loudness=0.2, when="on")
    p.emit(SWITCH, POWER, pos=_tipped(-0.055, -0.33, 0.92), controls=[SCREEN_LAMP, HUM], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- periscope ---------------------------------------------------------------------------------------------------------------------

TUBE_Y, POLE_Y, HANDLE_X, HANDLE_Z = -0.02, 0.16, 0.21, 1.48


def _periscope_pole(p):
    """The floor foot r 0.17, the guide pole to the collar and two sliding clamps holding the tube to it."""
    kit.turned(p, [(0.0, 0.17), (0.035, 0.17), (0.08, 0.06)], IRON, origin=(0.0, 0.13, 0.0), n=12)
    kit.bolts(p, BRASS, [(x, y, 0.038) for x in (-0.11, 0.11) for y in (0.05, 0.21)], 0.018, 0.018)
    kit.disc(p, IRON, (0.0, POLE_Y, 1.26), 0.035, 2.42, n=8)
    for z in (1.95, 2.28):
        _bar(p, IRON, (-0.028, 0.06, z - 0.025), (0.028, POLE_Y, z + 0.025))
        kit.torus(p, IRON, (0.0, TUBE_Y, z), 0.108, 0.018, n=12, m=4)
        kit.torus(p, BRASS, (0.0, POLE_Y, z), 0.04, 0.013, n=10, m=4)
    _bar(p, IRON, (-0.035, 0.065, 1.5), (0.035, POLE_Y, 1.56))


def _periscope_tube(p):
    """The brass tube r 0.075 from below the eyepiece box to the ceiling collar, with its bands and end cap."""
    kit.turned(p, [(1.26, 0.07), (1.3, 0.115), (1.4, 0.105), (2.46, 0.105)], BRASS, origin=(0.0, TUBE_Y, 0.0), n=12)
    kit.torus(p, IRON, (0.0, TUBE_Y, 1.76), 0.108, 0.016, n=12, m=4)
    kit.disc(p, IRON, (0.0, 0.03, 2.465), 0.17, 0.07, n=16, bevel=0.014)
    kit.bolts(p, BRASS, [(0.14 * cos(a), 0.03 + 0.14 * sin(a), 2.43) for a in (pi / 4 + pi / 2 * k for k in range(4))],
              0.02, 0.022)


def _eyepiece(p, x):
    """A rubber eyecup open down to a lens in the box's front."""
    face = (x, -0.16, 1.56)
    cup = [(-0.01, 0.034), (0.055, 0.038), (0.09, 0.055), (0.09, 0.045), (0.045, 0.027), (-0.01, 0.024)]
    kit.ring_solid(p, RUBBER, face, FRONT, cup, n=10)
    kit.disc(p, "water_blue", (x, -0.162, 1.56), 0.027, 0.008, axis=BACKWARD, n=10)


def _periscope_head(p):
    """The eyepiece box 0.34 x 0.26 x 0.31, two big eyepieces, a range dial and a small lamp under them."""
    kit.block(p, DARK, (-0.17, -0.16, 1.36), (0.17, 0.1, 1.67), cut=0.03)
    for x in (-0.062, 0.062):
        _eyepiece(p, x)
    marks = [kit.dot_mark(FACE, 0.0, 0.0, 0.036, 10), _needle(0.044, radians(60))]
    kit.slab(p, BRASS, (-0.07, -0.168, 1.435), ACROSS, UPWARD, kit.circle(10, 0.046), marks, depth=0.014)
    kit.turned(p, [(-0.006, 0.024), (0.008, 0.022)], BRASS, origin=(0.08, -0.16, 1.43), axis=FRONT, n=8)
    kit.turned(p, [(0.004, 0.016), (0.022, 0.01)], AMBER, origin=(0.08, -0.16, 1.43), axis=FRONT, n=6)


def _handle_lugs(p, side):
    """Two plates from the box side with a bolt head on each: the handle's hub turns between them."""
    xs = sorted((side * 0.16, side * (HANDLE_X + 0.02)))
    for low, high in ((-0.028, -0.014 + kit.SEAT), (0.014 - kit.SEAT, 0.028)):
        _bar(p, IRON, (xs[0], low, HANDLE_Z - 0.02), (xs[1], high, HANDLE_Z + 0.02))
    for y in (-0.03, 0.03):
        kit.disc(p, BRASS, (side * HANDLE_X, y, HANDLE_Z), 0.01, 0.008, axis=BACKWARD, n=6)


def _periscope_handle(p, number, side):
    """A handle standing out sideways that folds down: hub, steel arm and a 42 mm grip 0.11 long."""
    pivot = (side * HANDLE_X, 0.0, HANDLE_Z)
    with p.part(f"Handle{number}", pivot=pivot, kind=HINGE, axis="y", limit=90 * side):
        kit.disc(p, BRASS, pivot, 0.018, 0.028, axis=BACKWARD, n=8)
        kit.lib.rod(p, STEEL, pivot, (side * (HANDLE_X + 0.04), 0.0, HANDLE_Z), 0.012, n=6)
        profile = [(0.03, 0.014), (0.044, 0.021), (0.126, 0.021), (0.14, 0.014)]
        kit.turned(p, profile, OAK_DARK, origin=pivot, axis=(side, 0, 0), n=8)


@piece("Periscope01")
def periscope():
    """Periscope, 0.70 x 0.52 x 2.50. Foot and guide pole behind; brass tube from the ceiling collar at z 2.50 down to 1.30; eyepiece
    box at z 1.38-1.66 with two hollow eyecups; a fold-down handle on lugs at each side, out to x +-0.35."""
    p = kit.Prop("ML_Periscope_01")
    _periscope_pole(p)
    _periscope_tube(p)
    _periscope_head(p)
    for number, side in enumerate(SIDES, 1):
        _handle_lugs(p, side)
        _periscope_handle(p, number, side)
    kit.lamp(p, READY, (0.08, -0.2, 1.43), colour="warm")
    p.emit(SWITCH, "Handle", pos=(0.31, 0.0, HANDLE_Z), controls=[READY], action=TOGGLE, by=ALL_HANDS)
    return p


# ---- chalkboard --------------------------------------------------------------------------------------------------------------------

BOARD_Z = 1.3
CHALK_GRID = 0.004
GLYPHS = (((0.5, 0.0, 0.5, 1.0),), ((0.0, 0.32, 1.0, 0.32), (0.0, 0.68, 1.0, 0.68)), ((0.0, 0.05, 1.0, 0.95),),
          ((0.0, 0.1, 0.4, 0.95), (0.65, 0.95, 1.0, 0.1)), ((0.0, 0.95, 1.0, 0.95), (0.5, 0.0, 0.5, 0.68)),
          ((0.08, 0.0, 0.08, 1.0), (0.38, 0.5, 1.0, 0.5)))


def _formula(rng, left, base, count):
    """A line of made-up signs from `left` on the line `base`: straight chalk strokes, no letters."""
    out = []
    for i in range(count):
        x = left + 0.066 * i
        for u0, v0, u1, v1 in rng.choice(GLYPHS):
            out.append(_stroke(FACE, (x + 0.038 * u0, base + 0.062 * v0), (x + 0.038 * u1, base + 0.062 * v1), 0.009))
    return out


def _sketch():
    """A machine drawn in chalk: a big and a small wheel with a belt, a box, and an arrow."""
    out = kit.ring_marks(FACE, SLATE, 0.36, 0.14, 0.14, 0.01, n=14)
    out += [kit.dot_mark(FACE, 0.36, 0.14, 0.022, 8)]
    out += kit.ring_marks(FACE, SLATE, 0.57, -0.18, 0.075, 0.01, n=12)
    lines = (((0.53, 0.14), (0.67, -0.15)), ((0.27, 0.01), (0.47, -0.23)), ((0.06, -0.14), (0.24, -0.14)),
             ((0.06, -0.3), (0.24, -0.3)), ((0.06, -0.28), (0.06, -0.16)), ((0.24, -0.28), (0.24, -0.16)),
             ((0.27, -0.33), (0.47, -0.33)), ((0.44, -0.3), (0.49, -0.325)))
    return out + [_stroke(FACE, a, b, 0.01) for a, b in lines]


def _chalk_marks():
    rng = Random(13)                                      # NOSONAR: seeded modeling variation, not security
    marks = _formula(rng, -0.66, 0.29, 9) + _formula(rng, -0.66, 0.14, 7)
    marks += [_stroke(FACE, (-0.66, 0.09), (-0.24, 0.09), 0.009)]
    marks += _formula(rng, -0.6, -0.02, 5) + _formula(rng, -0.66, -0.19, 8) + _formula(rng, -0.55, -0.34, 4)
    return [(colour, [(_grid(u), _grid(v)) for u, v in outline]) for colour, outline in marks + _sketch()]


def _grid(value):
    """`value` on a 4 mm grid."""
    return round(value / CHALK_GRID) * CHALK_GRID


def _rectangle(half_x, half_z):
    return [(-half_x, BOARD_Z - half_z), (half_x, BOARD_Z - half_z), (half_x, BOARD_Z + half_z), (-half_x, BOARD_Z + half_z)]


def _board_part(p):
    """The board 1.60 x 1.04 that turns over: an oak frame, a slate face with the chalk in it and a plain slate back."""
    with p.part("Board", pivot=(0.0, 0.0, BOARD_Z), kind=HINGE, axis="x", limit=180):
        kit.lib.frame(p, OAK, _rectangle(0.8, 0.52), _rectangle(0.75, 0.47), -0.025, 0.025, bevel=0.006, plane="y")
        kit.slab(p, SLATE, (0.0, -0.014, BOARD_Z), ACROSS, UPWARD, kit.oblong(SLATE, 0, 0, 1.52, 0.96)[1], _chalk_marks(),
                 depth=0.018)
        _rear(p, SLATE, (0.0, 0.014, BOARD_Z), 1.514, 0.954, cut=0.0, depth=0.018)


def _board_post(p, side):
    """One end of the frame: post with a knob, skid on two casters, and the pin and wing nut the board turns on."""
    _bar(p, OAK_DARK, (min(side * 0.83, side * 0.89), -0.035, 0.1), (max(side * 0.83, side * 0.89), 0.035, 1.86))
    kit.ball(p, BRASS, (side * 0.86, 0.0, 1.866), 0.035, n=8)
    kit.chip(p, OAK_DARK, (min(side * 0.82, side * 0.9), -0.28, 0.085), (max(side * 0.82, side * 0.9), 0.28, 0.14), 0.02, plane="x")
    for y in (-0.25, 0.25):
        kit.disc(p, RUBBER, (side * 0.86, y, 0.05), 0.05, 0.03, axis=ACROSS, n=10)
        for dx in (-0.019, 0.019):
            _bar(p, BRASS, (side * 0.86 + dx - 0.005, y - 0.016, 0.04), (side * 0.86 + dx + 0.005, y + 0.016, 0.095))
    start = 0.8 - kit.SEAT
    kit.disc(p, BRASS, (side * (start + 0.845) / 2, 0.0, BOARD_Z), 0.022, 0.845 - start, axis=ACROSS, n=8)
    kit.disc(p, BRASS, (side * 0.9, 0.0, BOARD_Z), 0.04, 0.03, axis=ACROSS, n=8, bevel=0.006)


def _chalk_ledge(p):
    """The ledge under the board, its lip, three sticks of chalk and a duster."""
    _bar(p, OAK, (-0.85, -0.11, 0.665), (0.85, 0.01, 0.695))
    _bar(p, OAK, (-0.845, -0.122, 0.678), (0.845, -0.105, 0.714))
    for x, colour in ((-0.45, FACE), (-0.34, "paint_yellow"), (-0.23, MARK)):
        kit.disc(p, colour, (x, -0.06, 0.702), 0.009, 0.07, axis=ACROSS, n=6)
    _bar(p, "straw", (0.34, -0.095, 0.693), (0.5, -0.025, 0.715))
    _bar(p, OAK_DARK, (0.35, -0.09, 0.713), (0.49, -0.03, 0.745))


@piece("Chalkboard01")
def chalkboard():
    """Chalkboard, 1.83 x 0.60 x 1.90. Two posts x +-0.86 on skids with casters, a stretcher at z 0.25, the board pivoting at z 1.30
    between them (z 0.78-1.82), and a chalk ledge at 0.70, below its swing."""
    p = kit.Prop("ML_Chalkboard_01")
    for side in SIDES:
        _board_post(p, side)
    _bar(p, OAK_DARK, (-0.85, -0.02, 0.22), (0.85, 0.02, 0.27))
    _chalk_ledge(p)
    _board_part(p)
    return p


# ---- workbench ---------------------------------------------------------------------------------------------------------------------

def _bench_frame(p):
    """The top 1.80 x 0.66 with its scarred face at z 0.904, four legs, the shelf at 0.22 and the rails under the top."""
    _bar(p, OAK, (-0.9, -0.3, 0.83), (0.9, 0.36, 0.9))
    scars = (((-0.3, -0.12), (-0.06, -0.05)), ((-0.18, 0.05), (-0.02, -0.02)), ((0.34, 0.1), (0.62, 0.17)),
             ((0.48, -0.2), (0.6, -0.08)), ((-0.72, 0.1), (-0.52, 0.19)), ((0.02, 0.17), (0.2, 0.14)))
    marks = [_stroke(OAK_DARK, a, b, 0.007) for a, b in scars]
    marks.append((STAIN, [(0.08, -0.14), (0.14, -0.17), (0.2, -0.13), (0.18, -0.07), (0.11, -0.06)]))
    kit.slab(p, OAK, (0.0, 0.03, 0.904), ACROSS, BACKWARD, kit.oblong(OAK, 0, 0, 1.78, 0.64)[1], marks, depth=0.012)
    for x in (-0.82, 0.82):
        for y in (-0.22, 0.28):
            _bar(p, OAK_DARK, (x - 0.04, y - 0.04, 0.0), (x + 0.04, y + 0.04, 0.84))
        _bar(p, OAK_DARK, (x - 0.02, -0.2, 0.74), (x + 0.02, 0.26, 0.838))
    _bar(p, OAK_DARK, (-0.8, 0.265, 0.74), (0.8, 0.295, 0.836))
    _bar(p, OAK, (-0.83, -0.23, 0.18), (0.83, 0.29, 0.22))


def _drawer_case(p):
    """The carcass the two drawers sit in: three uprights, the board they run on, a top rail and the back."""
    for x in (-0.23, 0.26, 0.74):
        _bar(p, OAK_DARK, (x - 0.01, -0.26, 0.662), (x + 0.01, 0.215, 0.84))
    _bar(p, OAK_DARK, (-0.245, -0.259, 0.655), (0.755, 0.225, 0.675))
    _bar(p, OAK_DARK, (-0.236, -0.259, 0.812), (0.746, -0.232, 0.835))
    _bar(p, OAK_DARK, (-0.236, 0.195, 0.668), (0.746, 0.21, 0.832))


def _drawer(p, number, front, inside):
    """One drawer: the front over its opening (x `front`), the box (x `inside`) on two runners and a 26 mm brass pull."""
    mid = sum(front) / 2
    low, high = inside
    with p.part(f"Drawer{number}", pivot=(mid, -0.27, 0.745), kind=SLIDE, axis="y", limit=-0.26):
        kit.chip(p, OAK_DARK, (front[0], -0.285, 0.667), (front[1], -0.26 + kit.SEAT, 0.822), 0.01, plane="y")
        _bar(p, OAK, (low, -0.262, 0.688), (high, 0.17, 0.7))
        for x in (low, high - 0.012):
            _bar(p, OAK, (x + 0.001, -0.261, 0.696), (x + 0.011, 0.169, 0.775))
        _bar(p, OAK, (low + 0.006, 0.155, 0.694), (high - 0.006, 0.167, 0.766))
        for x in (low + 0.02, high - 0.04):
            _bar(p, STEEL, (x, -0.261, 0.675 - kit.SEAT), (x + 0.02, 0.165, 0.692))
        kit.disc(p, BRASS, (mid, -0.315, 0.745), 0.013, 0.13, axis=ACROSS, n=8)
        for x in (mid - 0.045, mid + 0.045):
            _bar(p, BRASS, (x - 0.008, -0.315, 0.737), (x + 0.008, -0.282, 0.753))


def _vise(p):
    """A face vise at the left: the fixed jaw on the top's edge, a guide block under the top, and the jaw that slides out on two
    bars and a screw with its cross handle."""
    kit.chip(p, IRON, (-0.775, -0.325, 0.8), (-0.465, -0.288, 0.898), 0.012, plane="y")
    _bar(p, IRON, (-0.77, -0.29, 0.766 - kit.SEAT), (-0.47, -0.22, 0.84))
    with p.part("Vise", pivot=(-0.62, -0.345, 0.755), kind=SLIDE, axis="y", limit=-0.08):
        kit.chip(p, IRON, (-0.78, -0.365, 0.72), (-0.46, -0.325 + kit.SEAT, 0.897), 0.012, plane="y")
        for x in (-0.74, -0.5):
            _bar(p, STEEL, (x - 0.011, -0.35, 0.744), (x + 0.011, -0.2, 0.766))
        kit.disc(p, STEEL, (-0.62, -0.25, 0.755), 0.01, 0.2, axis=BACKWARD, n=8)
        kit.disc(p, BRASS, (-0.62, -0.376, 0.755), 0.025, 0.028, axis=BACKWARD, n=8)
        kit.disc(p, STEEL, (-0.62, -0.382, 0.755), 0.013, 0.2, axis=ACROSS, n=8)
        for x in (-0.72, -0.52):
            kit.ball(p, BRASS, (x, -0.382, 0.755), 0.019, n=6)


def _gas_tap(p):
    """The gas pipe up from the floor behind, the brass cock on the top with its spout and red lever."""
    kit.cable(p, COPPER, [(0.62, 0.22, 0.86), (0.62, 0.34, 0.8), (0.62, 0.34, 0.015)], 0.016, plug=BRASS, plug_radius=0.028)
    kit.turned(p, [(0.89, 0.034), (0.912, 0.03), (0.918, 0.018), (0.96, 0.018)], BRASS, origin=(0.62, 0.22, 0.0), n=8)
    kit.disc(p, BRASS, (0.62, 0.22, 0.965), 0.022, 0.075, axis=ACROSS, n=8, bevel=0.005)
    kit.turned(p, [(0.0, 0.013), (0.05, 0.011), (0.066, 0.007)], BRASS, origin=(0.6, 0.22, 0.965), axis=FRONT, n=8)
    kit.lib.rod(p, RED, (0.652, 0.22, 0.965), (0.67, 0.15, 0.992), 0.009, n=6)


def _bench_things(p):
    """An anvil block on the top; on the shelf two coils of copper wire and a banded box."""
    _bar(p, IRON, (0.2, 0.12, 0.902), (0.32, 0.22, 0.922))
    _bar(p, IRON, (0.23, 0.14, 0.918), (0.29, 0.2, 0.95))
    kit.chip(p, IRON, (0.16, 0.13, 0.945), (0.36, 0.21, 0.975), 0.025)
    for z in (0.233, 0.261):
        kit.torus(p, COPPER, (-0.42, 0.02, z), 0.12, 0.018, n=14, m=6)
    kit.block(p, OAK, (0.18, -0.12, 0.215), (0.58, 0.16, 0.39), cut=0.01)
    for x in (0.25, 0.51):
        _bar(p, IRON, (x - 0.018, -0.124, 0.212), (x + 0.018, 0.164, 0.394))


@piece("Workbench01")
def workbench():
    """Lab workbench, 1.80 x 0.76 x 0.99. Scarred top at z 0.90 on four legs with a shelf; two drawers in a carcass under the right
    half; a sliding vise at the left front; gas tap at the back right; anvil on top, wire and a box on the shelf."""
    p = kit.Prop("ML_Workbench_01")
    _bench_frame(p)
    _drawer_case(p)
    _drawer(p, 1, (-0.232, 0.258), (-0.216, 0.246))
    _drawer(p, 2, (0.262, 0.742), (0.274, 0.726))
    _vise(p)
    _gas_tap(p)
    _bench_things(p)
    return p


# ---- skull with a candle -----------------------------------------------------------------------------------------------------------

def _skull_book(p):
    """A book 0.175 x 0.21 x 0.048: two boards, the pages inset, the spine and four brass corners."""
    _bar(p, COVER, (-0.083, -0.105, 0.0), (0.085, 0.105, 0.01))
    _bar(p, PAPER, (-0.082, -0.099, 0.008), (0.079, 0.099, 0.04))
    _bar(p, COVER, (-0.083, -0.105, 0.038), (0.085, 0.105, 0.048))
    _bar(p, COVER, (-0.09, -0.103, 0.001), (-0.078, 0.103, 0.047))
    for y in (-0.092, 0.092):
        _bar(p, BRASS, (0.069, y - 0.015, 0.036), (0.087, y + 0.015, 0.05))
        _bar(p, BRASS, (0.069, y - 0.015, -0.0), (0.087, y + 0.015, 0.012))


def _skull_head(p):
    """The skull from z 0.046 to 0.188, flat in front, with a mask plate for the round eyes and nose and a jaw plate for teeth."""
    shape = ((0.046, 0.034, 0.03, -0.022), (0.068, 0.038, 0.036, -0.02), (0.082, 0.05, 0.05, -0.008), (0.1, 0.064, 0.068, 0.006),
             (0.13, 0.072, 0.078, 0.012), (0.16, 0.064, 0.07, 0.014), (0.179, 0.044, 0.05, 0.016), (0.188, 0.022, 0.024, 0.016))
    rings = []
    for z, half_x, half_y, mid in shape:
        flat = -0.048 if z < 0.09 else -0.052
        turns = [2 * pi * k / 10 + pi / 2 for k in range(10)]
        rings.append([(half_x * cos(a), max(mid + half_y * sin(a), flat), z) for a in turns])
    kit.loft(p, rings, BONE)
    mask = [(-0.055, 0.106), (-0.048, 0.086), (-0.03, 0.075), (0.03, 0.075), (0.048, 0.086), (0.055, 0.106), (0.05, 0.136),
            (0.022, 0.147), (-0.022, 0.147), (-0.05, 0.136)]
    face = [kit.dot_mark(SOCKET, x, 0.111, 0.0185, 10) for x in (-0.025, 0.025)]
    face.append((SOCKET, [(-0.008, 0.083), (0.008, 0.083), (0.0, 0.096)]))
    kit.slab(p, BONE, (0.0, -0.064, 0.0), ACROSS, UPWARD, mask, face, depth=0.016)
    teeth = kit.bar_marks(SOCKET, 0.0, 0.062, 0.05, 0.016, 4, share=0.18, upright=True)
    kit.slab(p, BONE, (0.0, -0.06, 0.0), ACROSS, UPWARD, kit.oblong(BONE, 0.0, 0.063, 0.064, 0.028, 0.008)[1], teeth,
             depth=0.016)


def _skull_candle(p):
    """The wax puddle on the crown, the candle to z 0.255, wick, flame to 0.30 and three short drips of wax on the skull."""
    centre = (0.0, 0.016, 0.0)
    kit.turned(p, [(0.178, 0.034), (0.189, 0.038), (0.197, 0.022)], WAX, origin=centre, n=10)
    kit.turned(p, [(0.188, 0.019), (0.25, 0.018), (0.255, 0.012)], WAX, origin=centre, n=10)
    kit.disc(p, BLACK, (0.0, 0.016, 0.26), 0.003, 0.014, n=4)
    runs = (((0.026, 0.016, 0.19), (0.045, 0.016, 0.18), (0.052, 0.016, 0.172)),
            ((-0.024, 0.008, 0.19), (-0.043, -0.004, 0.179), (-0.056, -0.012, 0.163)),
            ((0.006, 0.042, 0.19), (0.01, 0.062, 0.179), (0.012, 0.074, 0.166)))
    for run in runs:
        kit.sweep(p, WAX, run, [0.009, 0.006, 0.005][:len(run)], n=4)
        kit.ball(p, WAX, run[-1], 0.0085, n=6)
    kit.flame(p, (0.0, 0.016, 0.262), 0.038, 0.011, colours=CANDLE_FLAME)


@piece("SkullCandle01")
def skull_candle():
    """Skull with a candle, 0.18 x 0.21 x 0.30. A closed book; a plain skull on it, sunk 2 mm; candle, wax runs and flame on the
    crown."""
    p = kit.Prop("ML_SkullCandle_01")
    _skull_book(p)
    _skull_head(p)
    _skull_candle(p)
    kit.lamp(p, "Flame", (0.0, -0.01, 0.285), colour="flame", flicker=True)
    return p


# ---- secret door -------------------------------------------------------------------------------------------------------------------

HINGE_X, HINGE_Y = -0.495, -0.072
ARM = Vector((0.55, -0.145, 1.35))


def _stone_frame(p):
    """Five blocks each side, three over the top, the sill, and the stops the shut bookcase rests against from behind."""
    for i in range(5):
        z0, z1 = max(i * 0.4 - 0.003, 0.0), (i + 1) * 0.4
        front, back, wide = (-0.12, 0.2, 0.0) if i % 2 else (-0.112, 0.192, 0.006)
        kit.chip(p, STONE, (-0.61 + wide, front, z0), (-0.51, back, z1), 0.02, plane="y")
        kit.chip(p, STONE, (0.5, front, z0), (0.6 - wide, back, z1), 0.02, plane="y")
    for x0, x1, front, back in ((-0.61, -0.205, -0.122, 0.202), (-0.208, 0.208, -0.108, 0.188), (0.205, 0.6, -0.117, 0.197)):
        kit.chip(p, STONE, (x0, front, 1.998), (x1, back, 2.2), 0.02, plane="y")
    kit.chip(p, STONE, (-0.515, -0.1, 0.0), (0.505, 0.178, 0.04), 0.015)
    for x0, x1 in ((-0.52, -0.47), (0.455, 0.51)):
        _bar(p, STONE, (x0, 0.1605, 0.069), (x1, 0.185, 1.966))
    for z0, z1 in ((0.02, 0.075), (1.96, 2.01)):
        _bar(p, STONE, (-0.515, 0.161, z0), (0.505, 0.183, z1))


def _plan(right_front, right_back, left, front, back):
    """A board seen from above, narrower at the back right so that it swings clear of the jamb."""
    return [(left, front), (right_front, front), (right_back, back), (left, back)]


def _case_boards(p):
    """Sides, plinth, two shelves, crown and back: 0.99 x 0.22 x 1.95 from z 0.045."""
    _bar(p, OAK_DARK, (-0.495, -0.06, 0.045), (-0.46, 0.16, 1.995))
    kit.prism(p, OAK_DARK, [(0.455, -0.06), (0.495, -0.06), (0.472, 0.16), (0.432, 0.16)], 0.045, 1.995)
    for z0, z1 in ((0.047, 0.268), (1.93, 1.993)):
        kit.prism(p, OAK_DARK, _plan(0.492, 0.4715, -0.492, -0.063, 0.158), z0, z1)
    for top in (0.868, 1.438):
        kit.prism(p, OAK_DARK, _plan(0.475, 0.455, -0.48, -0.058, 0.14), top - 0.035, top)
    _bar(p, OAK_DARK, (-0.47, 0.12, 0.06), (0.44, 0.155, 1.98))
    studs = [kit.dot_mark(BRASS, x, 0.0, 0.016, 8) for x in (-0.3, 0.3)]
    _front(p, STAIN, (0.0, -0.07, 0.155), 0.8, 0.13, studs, cut=0.02)


def _case_back(p):
    """Two iron straps and a brace across the back, and the pull handle on the hidden side."""
    for z in (0.5, 1.55):
        _bar(p, IRON, (-0.46, 0.152, z - 0.035), (0.42, 0.159, z + 0.035))
    kit.lib.rod(p, IRON, (-0.43, 0.154, 0.53), (0.39, 0.154, 1.52), 0.005, n=4)


def _book(p, rng, number, x, top, width):
    """A closed book standing on the shelf whose top is `top`, its spine a band of gold."""
    height = rng.uniform(0.34, 0.45)
    front = -0.045 if number % 2 else -0.036
    band = [kit.oblong(BRASS, 0.0, height * 0.8, width * 0.7, 0.022)]
    outline = kit.oblong(BOOKS[0], 0.0, height / 2, width, height)[1]
    kit.slab(p, rng.choice(BOOKS), (x + width / 2, front, top - 0.002), ACROSS, UPWARD, outline, band, depth=0.125 - front)


def _shelf_books(p, rng, top, gap):
    """A row of books from the left side to x 0.42, with a gap of 0.17 at `gap` holding one that leans."""
    x, number = -0.458, 0
    while x < 0.37:
        width = min(rng.uniform(0.045, 0.075), 0.42 - x)
        if x < gap <= x + width:
            _leaning_book(p, x, top)
            x += 0.17
            continue
        _book(p, rng, number, x, top, width)
        x += width + 0.001
        number += 1


def _leaning_book(p, x, top):
    """A book tipped 18 degrees, resting on its lower corner and against the book to its left."""
    tip = radians(18)
    u, v = (cos(tip), 0.0, sin(tip)), (-sin(tip), 0.0, cos(tip))
    outline = kit.oblong(BOOKS[0], 0.0, 0.17, 0.048, 0.34)[1]
    foot = (x + 0.34 * sin(tip) + 0.022, -0.04, top + 0.005)
    kit.slab(p, BOOKS[0], foot, u, v, outline, [kit.oblong(BRASS, 0.0, 0.27, 0.034, 0.022)], depth=0.165)


def _bookcase_part(p):
    """The whole bookcase on its hinge at the front left, with three shelves of books and the two moving knuckles."""
    rng = Random(7)                                       # NOSONAR: seeded modeling variation, not security
    with p.part("Bookcase", pivot=(HINGE_X, HINGE_Y, 1.0), kind=HINGE, axis="z", limit=-90):
        _case_boards(p)
        _case_back(p)
        for top, gap in ((0.268, 0.12), (0.868, -0.2), (1.438, 0.2)):
            _shelf_books(p, rng, top, gap)
        for z in (0.35, 1.65):
            kit.disc(p, BRASS, (HINGE_X, HINGE_Y, z), 0.011, 0.1, n=8)
            _bar(p, BRASS, (-0.493, -0.068, z - 0.035), (-0.4, -0.057, z + 0.015))


def _hinge_pins(p):
    """A bracket from the left jamb and its pin over each knuckle."""
    for z in (0.35, 1.65):
        _bar(p, BRASS, (-0.53, HINGE_Y - 0.008, z + 0.052), (HINGE_X, HINGE_Y + 0.008, z + 0.072))
        kit.disc(p, BRASS, (HINGE_X, HINGE_Y, z + 0.06 - kit.SEAT / 2), 0.01, 0.02 + kit.SEAT, n=8)


def _candle_mount(p):
    """The brass back plate and the two cheeks on the right jamb that the candle arm turns between."""
    _bar(p, BRASS, (0.525, -0.128, 1.29), (0.575, -0.115, 1.41))
    for x0, x1 in ((0.528, 0.537 + kit.SEAT), (0.563 - kit.SEAT, 0.572)):
        _bar(p, BRASS, (x0, -0.158, 1.33), (x1, -0.124, 1.37))
    for side in SIDES:
        kit.disc(p, IRON, (ARM.x + side * 0.023, ARM.y, ARM.z), 0.009, 0.008, axis=ACROSS, n=6)


def _candle_arm(p):
    """The arm that tips forward to open the door: hub, bent rod, drip pan, a 34 mm candle and its flame."""
    with p.part("CandleArm", pivot=ARM, kind=HINGE, axis="x", limit=35):
        kit.disc(p, BRASS, ARM, 0.016, 0.026, axis=ACROSS, n=8)
        path = [ARM, (0.55, -0.212, 1.36), (0.55, -0.236, 1.395), (0.55, -0.24, 1.44)]
        kit.sweep(p, BRASS, path, 0.008, n=6)
        kit.turned(p, [(1.43, 0.018), (1.445, 0.047), (1.457, 0.047)], BRASS, origin=(0.55, -0.24, 0.0), n=10)
        kit.turned(p, [(1.452, 0.017), (1.555, 0.017), (1.562, 0.01)], CREAM, origin=(0.55, -0.24, 0.0), n=8)
        kit.disc(p, BLACK, (0.55, -0.24, 1.566), 0.003, 0.014, n=4)
        kit.flame(p, (0.55, -0.24, 1.57), 0.055, 0.014, colours=CANDLE_FLAME)


@piece("SecretDoor01")
def secret_door():
    """Bookcase door, 1.21 x 0.49 x 2.20. Stone frame (jambs outside x -0.51 and 0.50, lintel at z 2.00-2.20, sill, rear stops); the
    bookcase x +-0.495, y -0.06..0.16 hinged at the front left; a candle arm on a pivot on the right jamb's face."""
    p = kit.Prop("ML_SecretDoor_01")
    _stone_frame(p)
    _bookcase_part(p)
    _hinge_pins(p)
    _candle_mount(p)
    _candle_arm(p)
    kit.lamp(p, "Candle", (0.55, -0.27, 1.6), colour="flame", flicker=True)
    p.emit(SOUND, CLUNK, pos=(0.0, 0.0, 1.0), event="breaker", loop=False, loudness=0.35, when="trigger")
    p.emit(SWITCH, "Arm", pos=(0.55, -0.24, 1.5), controls=[CLUNK], action=PULL, by=ALL_HANDS)
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
