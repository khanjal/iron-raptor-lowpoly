"""Reptilian devices (AD_Reptilian*): heavy stepped blocks, real scale rows, fangs that brace, gold bands, levers and heat.

Run:  blender --python art/scripts/alien_dev_reptilian.py
Sizes and parts are in docs/assets/briefs/alien-devices.md. Front is -Y, floor pieces stand on z = 0.
Every stone is leaf green on a rust foot, scales lie in staggered rows, bone fangs carry what has to be held up and red or
amber shows where the heat is.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

HIDE, DEEP, GOLD, BONE = "leaf_dark", "pine", "alien_gold", "horn_cream"
BASE, AMBER, RED, IRON = "rust_dark", "glow_amber", "glow_red", "black"
SCALE = "fabric_green"

PIECES, piece = kit.lib.registry()


# ---- shapes the family shares ------------------------------------------------------------------------------------------------------

def _step(p, colour, x, y, z, cut=0.035):
    """A heavy chamfered block from (lo, hi) pairs."""
    kit.block(p, colour, (x[0], y[0], z[0]), (x[1], y[1], z[1]), cut=cut)


def _taper(p, colour, low, high, cut=0.03):
    """A block that narrows upward: (z, x half, y half, x middle, y middle) for its foot and its head."""
    rings = []
    for z, hx, hy, cx, cy in (low, high):
        rings.append([Vector((x, y, z)) for x, y in kit.chamfered(cx, cy, hx, hy, cut)])
    kit.loft(p, rings, colour)


def _scale(p, colour, origin, right, down, size, proud=0.016, sink=0.005):
    """One scale: a shield with its root sunk in the face at `origin` and its point hanging along `down`, ridged toward the tip."""
    origin, right, down = Vector(origin), Vector(right).normalized(), Vector(down).normalized()
    out = down.cross(right).normalized()
    wide, tall = size
    shape = ((-0.5, 0.0), (0.5, 0.0), (0.5, 0.55), (0.0, 1.0), (-0.5, 0.55))
    shell = kit.nat.Shell()
    rim = [shell.vert(origin + right * (a * wide) + down * (b * tall) - out * sink) for a, b in shape]
    apex = shell.vert(origin + down * (tall * 0.6) + out * proud)
    for k in range(5):
        shell.face((rim[k], rim[(k + 1) % 5], apex), colour)
    shell.face(rim, colour)
    shell.commit(p)


def _rows(p, middle, right, down, columns, rows, size, proud=0.016):
    """Staggered rows of scales centred on `middle`, the upper row lying over the one below."""
    middle, right, down = Vector(middle), Vector(right).normalized(), Vector(down).normalized()
    wide, tall = size
    for row in range(rows):
        count = columns - (row % 2)
        for k in range(count):
            across = (k - (count - 1) / 2) * wide * 1.06
            spot = middle + right * across + down * ((row - rows / 2) * tall * 0.72)
            odd = GOLD if row == 0 else DEEP
            _scale(p, SCALE if (row + k) % 3 else odd, spot, right, down, size, proud + 0.002 * row, 0.005 + 0.0015 * row)


def _fang(p, points, radius, colour=BONE, n=5):
    """A curved fang along `points`, thick at the root and sharp at the end."""
    last = len(points) - 1
    kit.sweep(p, colour, points, [radius * (1.0 - 0.86 * (i / last) ** 1.3) for i in range(len(points))], n=n)


def _slit_eye(p, centre, width, height, facing=-1):
    """A reptile's eye painted in a gold boss: amber iris with an upright black slit, facing -Y or +Y."""
    outline = kit.chamfered(0.0, 0.0, width / 2, height / 2, height * 0.32)
    iris = kit.chamfered(0.0, 0.0, width * 0.36, height * 0.36, height * 0.22)
    slit = [(0.0, -height * 0.34), (width * 0.07, 0.0), (0.0, height * 0.34), (-width * 0.07, 0.0)]
    kit.slab(p, GOLD, centre, (-facing, 0, 0), (0, 0, 1), outline, [(AMBER, iris), (IRON, slit)], depth=0.05)


# ---- war console -------------------------------------------------------------------------------------------------------------------

DESK_FRONT, DESK_BACK = (-0.4, 0.8), (0.12, 1.04)     # (y, z) of the sloping face's two edges
LEVER_X, LEVER_Y, LEVER_Z = 0.55, 0.0, 1.032


def _plinth(p):
    """Two steps, four claw feet and the waist that carries the desk."""
    _step(p, BASE, (-0.76, 0.76), (-0.43, 0.43), (0.0, 0.14), 0.05)
    _step(p, HIDE, (-0.68, 0.68), (-0.37, 0.39), (0.135, 0.3), 0.04)
    kit.chip(p, GOLD, (-0.64, -0.35, 0.295), (0.64, 0.37, 0.335), 0.03)
    _taper(p, HIDE, (0.33, 0.5, 0.27, 0.0, 0.04), (0.8, 0.58, 0.3, 0.0, 0.04), 0.06)
    for side in (-1, 1):
        for y in (-0.33, 0.33):
            _fang(p, [(side * 0.72, y, 0.12), (side * 0.785, y, 0.07), (side * 0.8, y, 0.004)], 0.05)


def _desk(p):
    """The wedge desk with its red war map, and the stepped crest behind."""
    front, back = Vector((0.0, *DESK_FRONT)), Vector((0.0, *DESK_BACK))
    profile = [(front.y, 0.74), (front.y, front.z), (back.y, back.z), (0.36, 1.04), (0.36, 0.74)]
    kit.prism(p, HIDE, profile, -0.72, 0.72, bevel=0.025, plane="x")
    up = (back - front).normalized()
    middle = front.lerp(back, 0.5) + Vector((1, 0, 0)).cross(up) * 0.01
    land = [(-0.3, -0.12), (-0.12, -0.17), (0.02, -0.05), (-0.06, 0.08), (-0.24, 0.13), (-0.33, 0.03)]
    isle = [(0.09, -0.02), (0.22, -0.13), (0.32, -0.04), (0.28, 0.14), (0.13, 0.12)]
    marks = [(RED, land), (RED, isle)] + [kit.dot_mark(AMBER, x, y, 0.028, 6) for x, y in ((-0.2, -0.04), (0.2, 0.04), (0.03, 0.11))]
    marks.append(("glow_amber", [(-0.02, -0.165), (0.04, -0.165), (0.04, -0.09), (-0.02, -0.09)]))
    kit.slab(p, IRON, middle, (1, 0, 0), up, kit.chamfered(0.0, 0.0, 0.4, 0.215, 0.05), marks, depth=0.03)
    lip = [front + Vector((x, -0.005, 0.0)) for x in (-0.7, 0.7)]
    kit.sweep(p, GOLD, lip, 0.028, n=6)
    _step(p, HIDE, (-0.66, 0.66), (0.16, 0.39), (1.0, 1.15), 0.035)
    kit.chip(p, GOLD, (-0.5, 0.18, 1.145), (0.5, 0.38, 1.19), 0.02)
    _taper(p, HIDE, (1.185, 0.4, 0.09, 0.0, 0.28), (1.3, 0.24, 0.07, 0.0, 0.28), 0.03)
    _slit_eye(p, (0.0, 0.17, 1.08), 0.2, 0.11)
    for side in (-1, 1):
        _fang(p, [(side * 0.56, 0.27, 1.1), (side * 0.65, 0.25, 1.23), (side * 0.7, 0.19, 1.3)], 0.05)


def _desk_fangs(p):
    """Four fangs from the plinth that bite under the desk's front and back."""
    for side in (-1, 1):
        for x in (0.64, 0.4):
            tip = 0.83 if x > 0.5 else 0.78
            _fang(p, [(side * x, -0.33, 0.27), (side * (x + 0.04), -0.47, 0.5), (side * (x + 0.02), -0.445, 0.72),
                      (side * x, -0.39, tip)], 0.06 if x > 0.5 else 0.045)


def _lever(p, side, role, rest):
    """A lever in its clevis on the desk: the clevis is fixed, the arm and its gold grip turn about the pin."""
    x, pivot = side * LEVER_X, Vector((side * LEVER_X, LEVER_Y, LEVER_Z))
    for cheek in (-1, 1):
        _step(p, BASE, sorted((x + cheek * 0.036, x + cheek * 0.066)), (-0.06, 0.06), (0.93, 1.05), 0.012)
    for cheek in (-1, 1):
        kit.disc(p, GOLD, pivot + Vector((cheek * (0.051 - kit.SEAT / 2), 0.0, 0.0)), 0.022, 0.042 + kit.SEAT, axis=(1, 0, 0), n=8)
    with p.part(role, pivot=tuple(pivot), kind="hinge", axis="x", limit=40, rest=rest):
        kit.lib.rod(p, IRON, pivot, pivot + Vector((0, 0, 0.25)), 0.022, n=6)
        kit.disc(p, GOLD, pivot, 0.035, 0.06, axis=(1, 0, 0), n=10)
        kit.turned(p, [(0.21, 0.026), (0.225, 0.04), (0.34, 0.036), (0.365, 0.018)], [GOLD, RED, GOLD], origin=pivot, n=8)


@piece("Console01")
def war_console():
    """War console, 1.60 x 0.90 x 1.30. Stepped plinth on four claw feet; waist block with scale rows on front, sides and a furnace grate
    behind; wedge desk 1.44 wide sloping 0.80 to 1.04 with a red map; four fangs under its front; gold lip; stepped crest with a slit eye
    and two horns to z 1.3; two levers in clevises at x +-0.55."""
    p = kit.Prop("AD_ReptilianConsole_01")
    _plinth(p)
    _desk(p)
    _desk_fangs(p)
    _rows(p, (0.0, -0.243, 0.57), (1, 0, 0), (0, 0.11, -1), 5, 4, (0.13, 0.12), 0.022)
    for side in (-1, 1):
        _rows(p, (side * 0.537, 0.04, 0.57), (0, -side, 0), (side * -0.17, 0, -1), 3, 4, (0.13, 0.12))
        _lever(p, side, "LeverLeft" if side < 0 else "LeverRight", 0 if side < 0 else 14)
    grate = kit.chamfered(0.0, 0.0, 0.34, 0.14, 0.05)
    kit.slab(p, BASE, (0.0, 0.352, 0.56), (-1, 0, 0), (0, 0, 1), grate, kit.bar_marks(AMBER, 0.0, 0.0, 0.56, 0.2, 5, upright=True),
             depth=0.08)
    kit.slab(p, BASE, (0.0, 0.392, 0.88), (-1, 0, 0), (0, 0, 1), kit.chamfered(0.0, 0.0, 0.5, 0.075, 0.03),
             kit.bar_marks(IRON, 0.0, 0.0, 0.8, 0.09, 3), depth=0.04)
    kit.lamp(p, "Map", (-0.008, -0.156, 0.945), "red")
    return p


# ---- signal brazier ----------------------------------------------------------------------------------------------------------------

def _brazier_foot(p):
    """Three broad steps and the square pillar with a row of scales up each face."""
    _step(p, BASE, (-0.4, 0.4), (-0.4, 0.4), (0.0, 0.11), 0.07)
    _step(p, HIDE, (-0.31, 0.31), (-0.31, 0.31), (0.105, 0.22), 0.055)
    _step(p, DEEP, (-0.22, 0.22), (-0.22, 0.22), (0.215, 0.32), 0.04)
    _taper(p, HIDE, (0.31, 0.16, 0.16, 0.0, 0.0), (0.9, 0.115, 0.115, 0.0, 0.0), 0.028)
    lean = 0.045 / 0.59
    for k in range(4):
        a = pi / 2 * k
        out, right = Vector((sin(a), -cos(a), 0.0)), Vector((cos(a), sin(a), 0.0))
        down = Vector((out.x * lean, out.y * lean, -1.0))
        _rows(p, out * 0.14 + Vector((0, 0, 0.6)), right, down, 2, 5, (0.095, 0.11))
    kit.chip(p, GOLD, (-0.14, -0.14, 0.88), (0.14, 0.14, 0.94), 0.03)


def _bowl(p):
    """The eight-sided bowl with its gold band, heaped with coals."""
    profile = [(0.93, 0.11), (0.99, 0.23), (1.12, 0.31), (1.17, 0.315), (1.2, 0.3), (1.2, 0.262), (1.1, 0.235), (1.07, 0.11)]
    kit.turned(p, profile, [BASE, HIDE, GOLD, GOLD, IRON, IRON, IRON], n=8, phase=radians(22.5), caps=(BASE, IRON))
    coals = [(0.0, 0.0, 1.12, 0.09, AMBER), (0.13, 0.03, 1.12, 0.075, RED), (-0.12, 0.06, 1.12, 0.07, IRON),
             (-0.08, -0.11, 1.12, 0.08, RED), (0.08, -0.11, 1.12, 0.065, IRON), (0.04, 0.13, 1.12, 0.07, AMBER),
             (-0.16, -0.03, 1.13, 0.05, AMBER), (0.16, -0.06, 1.13, 0.045, AMBER)]
    for x, y, z, r, colour in coals:
        kit.ball(p, colour, (x, y, z), r, n=6, squash=0.8)


@piece("Brazier01")
def brazier():
    """Signal brazier, 0.80 x 0.80 x 1.60. Stepped foot 0.8 to z 0.32; scaled square pillar to 0.9; gold collar; eight-sided bowl r 0.31 at
    z 0.93-1.2 with coals; four fangs from the pillar round and over the rim; flame tongues to z 1.6."""
    p = kit.Prop("AD_ReptilianBrazier_01")
    _brazier_foot(p)
    _bowl(p)
    for k in range(4):
        a = pi / 2 * k + pi / 4
        out = Vector((cos(a), sin(a), 0.0))
        path = [out * r + Vector((0, 0, z)) for r, z in ((0.12, 0.72), (0.31, 0.88), (0.37, 1.1), (0.34, 1.28), (0.255, 1.38))]
        _fang(p, path, 0.065, n=6)
        kit.disc(p, GOLD, out * 0.305 + Vector((0, 0, 0.875)), 0.064, 0.05, axis=(out.x, out.y, 1.2), n=8)
    kit.flame(p, (0.0, 0.01, 1.14), 0.46, 0.115, lean=(0.03, 0.0))
    for x, y, h, r, turn in ((-0.13, 0.04, 0.3, 0.07, -0.06), (0.12, -0.04, 0.34, 0.075, 0.07), (0.01, -0.13, 0.22, 0.055, 0.0),
                             (0.03, 0.14, 0.26, 0.055, -0.02)):
        kit.flame(p, (x, y, 1.14), h, r, lean=(turn, 0.0), twist=-90.0)
    kit.lamp(p, "Fire", (0.0, -0.07, 1.3), "flame", flicker=True)
    p.emit("sound", "Crackle", pos=(0.0, 0.0, 1.2), event="fire_crackle", loop=True, loudness=0.35, when="on")
    return p


# ---- egg warmer --------------------------------------------------------------------------------------------------------------------

HOOD_PIVOT = (0.0, 0.36, 0.5)
RIM_TOP = 0.5


def _trough(p):
    """Two block feet, the floor and four stepped walls, with scales outside and a gold rim."""
    for side in (-1, 1):
        _step(p, BASE, sorted((side * 0.32, side * 0.6)), (-0.43, 0.43), (0.0, 0.13), 0.045)
        _taper(p, HIDE, (0.12, 0.11, 0.33, side * 0.45, 0.0), (0.24, 0.09, 0.28, side * 0.43, 0.0))
        for y in (-0.29, 0.29):
            _fang(p, [(side * 0.53, y, 0.11), (side * 0.6, y * 1.25, 0.21), (side * 0.56, y * 1.2, 0.36)], 0.04)
    _step(p, DEEP, (-0.54, 0.54), (-0.34, 0.3), (0.21, 0.29), 0.04)
    for y in ((-0.37, -0.29), (0.25, 0.33)):
        _step(p, HIDE, (-0.56, 0.56), y, (0.27, 0.47), 0.025)
        kit.chip(p, GOLD, (-0.575, y[0] - 0.012, 0.465), (0.575, y[1] + 0.012, 0.5), 0.018)
    for x in ((-0.57, -0.47), (0.47, 0.57)):
        _step(p, HIDE, x, (-0.31, 0.27), (0.27, 0.485), 0.025)
        kit.chip(p, GOLD, (x[0] - 0.005, -0.278, 0.47), (x[1] + 0.005, 0.238, RIM_TOP), 0.012)
    _rows(p, (0.0, -0.37, 0.37), (1, 0, 0), (0, 0, -1), 6, 2, (0.16, 0.105), 0.022)
    for side in (-1, 1):
        _rows(p, (side * 0.57, -0.02, 0.37), (0, -side, 0), (0, 0, -1), 4, 2, (0.125, 0.105))


def _clutch(p):
    """Warm stones on the floor of the trough and three speckled eggs bedded among them."""
    spots = ((-0.39, -0.17), (-0.39, 0.13), (-0.14, 0.18), (0.16, 0.17), (0.39, 0.1), (0.2, -0.2))
    for i, (x, y) in enumerate(spots):
        colour = (RED, BASE, AMBER, IRON, BASE)[i % 5]
        kit.ball(p, colour, (x, y, 0.31), 0.08 - 0.006 * (i % 3), n=6, squash=0.65)
    for x, y, tilt, size in ((-0.24, -0.02, -0.25, 1.0), (0.02, 0.0, 0.08, 1.14), (0.27, -0.03, 0.3, 0.96)):
        shape = ((-0.14, 0.035), (-0.11, 0.08), (-0.04, 0.105), (0.04, 0.095), (0.1, 0.065), (0.135, 0.025))
        kit.turned(p, [(t * size, r * size) for t, r in shape], ["egg_brown", "cream", "cream", "egg_brown", "cream"],
                   origin=(x, y, 0.41), axis=(tilt, 0.1, 1.0), n=8)


def _hood(p):
    """The heat hood: a walled lid that shuts on the trough's rim, with a ridged, scaled roof and glowing bars under it."""
    pivot = Vector(HOOD_PIVOT)
    low, high = RIM_TOP + 0.0004, 0.605
    with p.part("Hood", pivot=HOOD_PIVOT, kind="hinge", axis="x", limit=-85, rest=-30):
        outer, inner = kit.chamfered(0.0, -0.02, 0.565, 0.355, 0.04), kit.chamfered(0.0, -0.02, 0.48, 0.28, 0.035)
        kit.lib.frame(p, HIDE, outer, inner, low, high, bevel=0.012)
        _taper(p, DEEP, (high - 0.006, 0.54, 0.335, 0.0, -0.02), (0.69, 0.38, 0.17, 0.0, -0.02), 0.04)
        kit.chip(p, GOLD, (-0.4, -0.06, 0.685), (0.4, 0.02, 0.72), 0.014)
        for x in (-0.28, 0.0, 0.28):
            kit.slab(p, AMBER, (x, -0.02, high - 0.012), (1, 0, 0), (0, -1, 0), kit.chamfered(0.0, 0.0, 0.09, 0.16, 0.03),
                     depth=0.02)
        for i, x in enumerate((-0.18, 0.0, 0.18)):
            _scale(p, SCALE if i % 2 else GOLD, (x, -0.19, 0.69), (1, 0, 0), (0, -0.17, -0.09), (0.13, 0.17), 0.028)
        for side in (-1, 1):
            kit.chip(p, GOLD, (side * 0.3 - 0.035, 0.31, 0.502), (side * 0.3 + 0.035, pivot.y + 0.01, 0.53), 0.008)
            _fang(p, [(side * 0.34, -0.36, 0.585), (side * 0.36, -0.42, 0.57), (side * 0.36, -0.43, 0.515)], 0.028)


def _hinge(p):
    """The static half of the hood's hinge on the back of the trough."""
    pivot = Vector(HOOD_PIVOT)
    for side in (-1, 1):
        kit.disc(p, GOLD, pivot + Vector((side * 0.3, 0.0, 0.0)), 0.012, 0.11, axis=(1, 0, 0), n=10)
        _step(p, BASE, (side * 0.3 - 0.06, side * 0.3 + 0.06), (0.31, 0.385), (0.43, 0.49), 0.008)


@piece("Incubator01")
def incubator():
    """Egg warmer, 1.20 x 0.90 x 0.90. Two block feet with fangs up the walls; trough 1.14 x 0.70 from z 0.21 to 0.5 with scale rows and a
    gold rim; warm stones and three eggs; a power block at the back with its cable into the trough; the heat hood, a walled lid with glow
    bars under its roof, hinged along the back, standing open 30 degrees."""
    p = kit.Prop("AD_ReptilianIncubator_01")
    _trough(p)
    _clutch(p)
    _step(p, BASE, (-0.17, 0.17), (0.29, 0.45), (0.0, 0.2), 0.03)
    _taper(p, HIDE, (0.19, 0.11, 0.065, 0.0, 0.37), (0.34, 0.075, 0.055, 0.0, 0.35), 0.02)
    kit.slab(p, BASE, (0.0, 0.452, 0.11), (-1, 0, 0), (0, 0, 1), kit.chamfered(0.0, 0.0, 0.12, 0.06, 0.02),
             kit.bar_marks(AMBER, 0.0, 0.0, 0.18, 0.08, 3), depth=0.012)
    kit.cable(p, IRON, [(0.11, 0.42, 0.1), (0.2, 0.42, 0.14), (0.18, 0.39, 0.28), (0.14, 0.31, 0.36)], 0.022, plug=GOLD, n=6)
    _hinge(p)
    _hood(p)
    kit.lamp(p, "Stones", (-0.14, 0.18, 0.37), "warm")
    return p


# ---- claw-guard blaster ------------------------------------------------------------------------------------------------------------

def _blaster_stand(p):
    """A two-step block with a fang cradle before and behind."""
    _step(p, BASE, (-0.07, 0.07), (-0.22, 0.2), (0.0, 0.018), 0.012)
    _step(p, DEEP, (-0.048, 0.048), (-0.165, 0.155), (0.016, 0.03), 0.008)
    for side in (-1, 1):
        _fang(p, [(side * 0.043, -0.13, 0.022), (side * 0.055, -0.13, 0.09), (side * 0.031, -0.13, 0.15),
                  (side * 0.022, -0.13, 0.178)], 0.014, colour=GOLD)


def _blaster_body(p):
    """The wedge body, its scale plates, power cells, muzzle jaws and fangs."""
    profile = [(-0.24, 0.163), (-0.24, 0.206), (-0.08, 0.218), (-0.03, 0.236), (0.16, 0.236), (0.215, 0.214), (0.215, 0.16),
               (0.06, 0.145), (-0.08, 0.145)]
    kit.prism(p, HIDE, profile, -0.032, 0.032, bevel=0.01, plane="x")
    for i, y in enumerate((-0.01, 0.045, 0.1, 0.155)):
        _scale(p, (SCALE, DEEP)[i % 2], (0.0, y, 0.236), (-1, 0, 0), (0, 1, 0.02), (0.052, 0.062), 0.02)
    for side in (-1, 1):
        cell = kit.chamfered(0.0, 0.0, 0.065, 0.022, 0.01)
        kit.slab(p, GOLD, (side * 0.035, 0.09, 0.19), (0, side, 0), (0, 0, 1), cell,
                 kit.bar_marks(AMBER, 0.0, 0.0, 0.08, 0.026, 3, upright=True), depth=0.008)
    kit.chip(p, GOLD, (-0.039, -0.062, 0.144), (0.039, -0.035, 0.222), 0.008, plane="y")
    kit.disc(p, AMBER, (0.0, -0.245, 0.184), 0.017, 0.03, axis=(0, 1, 0), n=8, bevel=0.004)
    for z, tip in ((0.208, 0.19), (0.162, 0.178)):
        kit.chip(p, GOLD, (-0.03, -0.265, z - 0.009), (0.03, -0.225, z + 0.009), 0.006)
        for side in (-1, 1):
            _fang(p, [(side * 0.02, -0.253, z), (side * 0.02, -0.282, z), (side * 0.018, -0.288, tip)], 0.0085)


def _claw_guard(p):
    """Three claws curving from under the body round the hand: one before the trigger, one down each side."""
    _fang(p, [(0.0, -0.062, 0.154), (0.0, -0.09, 0.105), (0.0, -0.06, 0.066), (0.0, 0.005, 0.056), (0.0, 0.1, 0.06)], 0.015)
    for side in (-1, 1):
        _fang(p, [(side * 0.022, -0.056, 0.158), (side * 0.054, -0.045, 0.12), (side * 0.06, 0.0, 0.086),
                  (side * 0.045, 0.045, 0.072), (side * 0.008, 0.083, 0.078)], 0.014)


@piece("Blaster01")
def blaster():
    """Claw-guard blaster, 0.14 x 0.52 x 0.26. Stand 0.14 x 0.39 with two gold fang cradles; wedge body y -0.19..0.17 at z 0.145-0.236 with
    four scales, side power cells, fanged muzzle jaws; grip down to z 0.03 with a trigger that slides; guard of three claws."""
    p = kit.Prop("AD_ReptilianBlaster_01")
    _blaster_stand(p)
    _blaster_body(p)
    kit.grip(p, BASE, (0.0, 0.055, 0.155), (0.0, 0.105, 0.04), 0.032, 0.038)
    kit.chip(p, GOLD, (-0.024, 0.077, 0.026), (0.024, 0.137, 0.048), 0.008)
    with p.part("Trigger", pivot=(0.0, 0.0, 0.12), kind="slide", axis="y", limit=0.012):
        kit.sweep(p, GOLD, [(0.0, 0.002, 0.145 + kit.SEAT), (0.0, 0.002, 0.136), (0.0, -0.004, 0.118), (0.0, -0.016, 0.098)], (0.009, 0.009, 0.0072, 0.004), n=4)
    _claw_guard(p)
    kit.lamp(p, "Muzzle", (0.0, -0.28, 0.185), "warm")
    return p


# ---- stepped gateway ---------------------------------------------------------------------------------------------------------------

TIERS = ((0.0, 0.62, 0.7, 1.5, 0.47), (0.62, 1.22, 0.66, 1.37, 0.4), (1.22, 1.84, 0.62, 1.24, 0.33), (1.84, 2.4, 0.58, 1.12, 0.27))


def _pylon(p, side):
    """One side: four steps that lean in, each banded, with scale rows front and back."""
    for i, (z0, z1, inner, outer, deep) in enumerate(TIERS):
        foot = [(side * inner, z0), (side * outer, z0), (side * (outer - 0.06), z1), (side * (inner - 0.015), z1)]
        kit.prism(p, BASE if i == 0 else HIDE, foot, -deep, deep, bevel=0.03, plane="y")
        if i < 3:
            band = sorted((side * (inner - 0.03), side * (outer - 0.04)))
            _step(p, GOLD, band, (-deep - 0.012, deep + 0.012), (z1 - 0.028, z1 + 0.028), 0.018)
        if not i:
            continue
        flank = Vector((side * (outer - 0.03), 0.0, (z0 + z1) / 2 + 0.02))
        _rows(p, flank, (0, side, 0), (side * 0.06, 0, -(z1 - z0)), 3 if i < 2 else 2, 2, (deep * 0.55, 0.2), 0.026)
        middle = side * (inner + outer - 0.06) / 2
        columns = 3 if outer - inner > 0.62 else 2
        for face in (-1, 1):
            _rows(p, (middle, face * deep, (z0 + z1) / 2 + 0.02), (-face, 0, 0), (0, 0, -1), columns, 3, (0.17, 0.17), 0.03)
    for face in (-1, 1):
        _fang(p, [(side * 1.3, face * 0.43, 0.58), (side * 1.4, face * 0.5, 0.45), (side * 1.42, face * 0.5, 0.06),
                  (side * 1.41, face * 0.495, 0.004)], 0.07, n=6)
        kit.slab(p, IRON, (side * 0.98, face * 0.472, 0.3), (-face, 0, 0), (0, 0, 1), kit.chamfered(0.0, 0.0, 0.2, 0.14, 0.05),
                 kit.bar_marks(AMBER, 0.0, 0.0, 0.32, 0.2, 4), depth=0.02)


def _lintel(p):
    """The fanged lintel with its gold band, stepped crest and eyes."""
    _step(p, HIDE, (-1.2, 1.2), (-0.33, 0.33), (2.38, 2.66), 0.045)
    _step(p, GOLD, (-1.23, 1.23), (-0.355, 0.355), (2.48, 2.56), 0.025)
    _step(p, DEEP, (-0.92, 0.92), (-0.27, 0.27), (2.65, 2.82), 0.04)
    _step(p, HIDE, (-0.55, 0.55), (-0.23, 0.23), (2.81, 3.0), 0.045)
    for face in (-1, 1):
        _slit_eye(p, (0.0, face * 0.362, 2.66), 0.46, 0.25, face)
        for side in (-1, 1):
            _rows(p, (side * 0.62, face * 0.272, 2.75), (-face, 0, 0), (0, 0, -1), 4, 1, (0.13, 0.13), 0.028)
            for x, long in ((0.46, 0.34), (0.22, 0.2), (0.07, 0.13)):
                _fang(p, [(side * x, face * 0.2, 2.42), (side * x, face * 0.22, 2.42 - long * 0.55),
                          (side * (x - 0.02), face * 0.19, 2.4 - long)], 0.06 if long > 0.25 else 0.045)
    for side in (-1, 1):
        _fang(p, [(side * 1.1, 0.0, 2.62), (side * 1.36, 0.0, 2.8), (side * 1.45, 0.0, 3.0)], 0.1, n=6)


@piece("Gate01")
def gate():
    """Stepped gateway, 3.00 x 1.00 x 3.00, opening 1.16 x 2.38 (fangs hang to 2.06 at the sides). Four leaning steps a side from 0.5 to 0.27
    deep, gold bands between, scale rows front and back, floor fangs; a lintel at 2.38 with fangs, gold band, eyes and crest; a slotted
    sill; the sheet of light drops into the slot."""
    p = kit.Prop("AD_ReptilianGate_01")
    for side in (-1, 1):
        _pylon(p, side)
    _lintel(p)
    for low, high in ((-0.14, -0.005 + kit.SEAT), (0.005 - kit.SEAT, 0.14)):
        kit.chip(p, GOLD, (-0.73, low, 0.001), (0.73, high, 0.045), 0.015, plane="x")
    with p.part("Field", pivot=(0.0, 0.0, 1.2), kind="slide", axis="z", limit=-2.4):
        half, top = 0.5645, 2.38 + kit.SEAT
        outline = [(-half, 0.004), (half, 0.004), (half, top), (-half, top)]
        kit.light_sheet(p, outline, 0.0, colour="clear_green")
    kit.lamp(p, "Field", (0.0, -0.025, 1.3), "green")
    p.emit("sound", "Hum", pos=(0.0, 0.0, 1.2), event="gate_hum", loop=True, loudness=0.3, when="on")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
