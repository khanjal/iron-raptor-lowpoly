"""Laboratory specimens (ML_): jars, specimen tanks, the tilting table, the electrode helmet, the hand, cages and the biting plant.

Run:  blender --python art/scripts/lab_specimens.py
Sizes and parts are in docs/assets/briefs/mad-lab.md. Front is -Y, everything stands on z = 0.
"""

import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
import nature_lib as nat
from mathutils import Vector

BRASS, OAK, IRON, BLACK, WHITE = "gold", "wood_dark", "metal_dark", "black", "label_white"
BRAIN, FOLD, STEM, LINE = "cloth_red", "barn_red", "horn_cream", "glow_green"
RED, GREEN, COPPER, BLUE = "barn_red", "glow_green", "copper", "label_blue"
LEAD = "label_red"              # the third wire: not the lamp's swatch
FLOOR = 0.095                   # m: the top of the base, where the glass stands
DOME = [(0.09, 0.128), (0.34, 0.128), (0.395, 0.095), (0.428, 0.016)]

PIECES, piece = kit.lib.registry()


def _base(p):
    """The round foot: an iron ring, a wooden drum with a flat front, a brass collar, a dial and three lamps."""
    profile = [(0.0, 0.146), (0.022, 0.15), (0.026, 0.136), (0.072, 0.136), (FLOOR, 0.145)]
    kit.turned(p, profile, [IRON, IRON, OAK, BRASS], n=12, phase=pi / 12, caps=(IRON, BRASS))
    needle = (BLACK, [(-0.006, -0.008), (0.014, 0.012), (0.006, -0.01)])
    kit.slab(p, BRASS, (-0.0, -0.14, 0.05), (1, 0, 0), (0, 0, 1), kit.circle(10, 0.036),
             [kit.dot_mark(WHITE, 0.0, 0.0, 0.028, 10), needle], depth=0.012)
    for x, colour in ((-0.062, GREEN), (0.062, GREEN)):
        kit.turned(p, [(0.108, 0.014), (0.138, 0.012), (0.148, 0.006)], [BRASS, colour], origin=(x, 0, 0.048), axis=(0, -1, 0), n=6,
                   caps=(BRASS, colour))
    kit.disc(p, BRASS, (0.0, -0.132, 0.083), 0.0065, 0.022, axis=(0, 1, 0), n=6)


def _hemisphere(p, side):
    """Half a brain: a smooth lobe with three rounded ridges running front to back, the grooves between them showing the lobe."""
    centre = Vector((side * 0.041, 0.002, 0.27))
    half = Vector((0.046, 0.085, 0.062))

    def on(azimuth, rise, out):
        """A point of the egg: azimuth from its outer side toward the back, rise above its middle (degrees)."""
        a, r = radians(azimuth), radians(rise)
        x = cos(r) * cos(a)
        flat = 0.75 if x < -0.3 else 1.0
        return centre + Vector((side * half.x * x * out * flat, half.y * cos(r) * sin(a) * out, half.z * sin(r) * out))

    rings = [[on(360 * k / 10, rise, 1.0) for k in range(10)] for rise in (-64, -34, 2, 38, 70)]
    kit.loft(p, rings, FOLD)
    for number, rise in enumerate((-20, 18, 56)):
        path = [on(a, rise + 7 * sin(1.3 * i + 2 * number), 1.02) for i, a in enumerate(range(-100, 101, 40))]
        kit.sweep(p, BRAIN, path, [0.008] + [0.0135] * (len(path) - 2) + [0.008], n=3)


def _stem(p):
    """The stem the brain sits on."""
    kit.turned(p, [(FLOOR - 0.004, 0.04), (0.115, 0.026), (0.175, 0.015), (0.215, 0.022), (0.245, 0.03)], [BRASS, STEM, STEM, FOLD], n=6)


def _wires(p):
    """Leads from brass studs on the base to electrodes stuck in the folds."""
    for x, y, colour, end in ((-0.085, -0.03, COPPER, (-0.082, -0.025, 0.29)), (0.085, -0.035, BLUE, (0.08, -0.032, 0.295)),
                              (0.02, 0.095, LEAD, (0.04, 0.072, 0.27))):
        kit.disc(p, BRASS, (x, y, FLOOR + 0.006), 0.011, 0.018, n=6)
        half = (x * 1.14, y * 1.1, 0.19)
        kit.sweep(p, colour, [(x, y, FLOOR + 0.01), (x, y, 0.135), half, end], 0.0045, n=3)
        kit.disc(p, BRASS, end, 0.011, 0.016, axis=(x, y, 0), n=4)


@piece("BrainJar01")
def brain_jar():
    """Brain in a jar, 0.30 x 0.30 x 0.46. Base r 0.15 to z 0.095 with a dial and lamps; glass dome r 0.128 to z 0.428 with a brass knob to
    0.46, a thin fluid line with bubbles at z 0.357; brain 0.2 x 0.18 x 0.13 about z 0.27 on its stem, three wired electrodes."""
    p = kit.Prop("ML_BrainJar_01")
    _base(p)
    for side in (-1, 1):
        _hemisphere(p, side)
    _stem(p)
    _wires(p)
    kit.glass(p, DOME, n=12)
    kit.torus(p, LINE, (0, 0, 0.357), 0.117, 0.0045, n=12, m=3)
    for angle, size in ((228, 0.01), (318, 0.007)):
        kit.ball(p, LINE, (0.116 * cos(radians(angle)), 0.116 * sin(radians(angle)), 0.357), size, n=5)
    kit.turned(p, [(0.422, 0.03), (0.44, 0.02), (0.46, 0.016)], BRASS, n=8)
    kit.lamp(p, "Lamps", (0.062, -0.148, 0.048), "green", True)
    p.emit("sound", "Bubble", pos=(0.0, 0.0, 0.2), event="bubble", loop=True, loudness=0.1, when="on")
    return p


# ---- shared ------------------------------------------------------------------------------------------------------------------------

GLASS, LEATHER, PALE, STEEL = "clear_glass", "leather_brown", "label_white", "metal_galv"
HINGE, SPIN = "hinge", "spin"
RUBBER, CHINA, SPARK = "rubber", "porcelain", "glow_violet"
PAD, HANDWHEEL, LEADS = "fabric_green", "barn_red", "cloth_red"


def _polar(angle, radius, z):
    """The point `radius` from the upright axis at `angle` degrees from +X, at height z."""
    return Vector((radius * cos(radians(angle)), radius * sin(radians(angle)), z))


def _arc_wall(p, colour, radii, angles, lows, highs, closed=False):
    """A curved wall between the (inner, outer) radii through `angles` (degrees), from lows[i] up to highs[i] at each; `closed` joins
    the last angle to the first."""
    inner, outer = radii
    shell = nat.Shell()
    rows = [[shell.vert(_polar(a, r, z)) for r, z in ((inner, lo), (outer, lo), (outer, hi), (inner, hi))]
            for a, lo, hi in zip(angles, lows, highs)]
    pairs = list(zip(rows, rows[1:] + rows[:1] if closed else rows[1:]))
    for a, b in pairs:
        for k in range(4):
            shell.face((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]), colour)
    if not closed:
        shell.face(rows[0], colour)
        shell.face(rows[-1][::-1], colour)
    shell.commit(p)


def _curved(p, colour, radii, span, heights, steps):
    """A curved wall of level top and bottom over the (from, to) angles of `span`."""
    angles = [span[0] + (span[1] - span[0]) * i / steps for i in range(steps + 1)]
    _arc_wall(p, colour, radii, angles, [heights[0]] * len(angles), [heights[1]] * len(angles))


def _eye(p, centre, radius, look, iris, n=8):
    """An eyeball looking along `look`, its iris and pupil colors in the surface."""
    shape = ((-1.0, 0.3), (-0.7, 0.72), (0.0, 1.0), (0.5, 0.87), (0.86, 0.52), (1.0, 0.24))
    kit.turned(p, [(t * radius, r * radius) for t, r in shape], [PALE, PALE, PALE, iris, BLACK], origin=centre, axis=look, n=n,
               caps=(PALE, BLACK))


# ---- jar of eyes -------------------------------------------------------------------------------------------------------------------

EYE = 0.029
EYES = (
    # ring radius, angle, height, where it looks
    (0.049, 270, 0.048, (0.1, -1.0, 0.35)), (0.049, 342, 0.048, (1.0, -0.4, 0.0)), (0.049, 54, 0.048, (0.5, 1.0, 0.3)),
    (0.049, 126, 0.048, (-0.7, 0.8, -0.1)), (0.049, 198, 0.048, (-1.0, -0.5, 0.15)),
    (0.033, 230, 0.092, (-0.4, -1.0, 0.1)), (0.033, 350, 0.092, (0.8, -0.7, 0.5)), (0.033, 110, 0.092, (-0.3, 1.0, 0.6)),
    (0.004, 0, 0.137, (0.15, -1.0, -0.2)),
)
LOW_IRIS, MID_IRIS, TOP_IRIS = "truck_blue", "tractor_green", "food_orange"


@piece("EyesJar01")
def eyes_jar():
    """Jar of eyes, 0.18 x 0.18 x 0.28. Wood foot r 0.09 to z 0.022; glass r 0.082 to z 0.232 with a brass collar; nine eyes r 0.029 piled
    five, three, one; a lid on a back hinge with a knob."""
    p = kit.Prop("ML_EyesJar_01")
    kit.turned(p, [(0.0, 0.086), (0.008, 0.092), (0.022, 0.088)], [OAK, OAK], n=12)
    for i, (ring, angle, z, look) in enumerate(EYES):
        iris = LOW_IRIS if i < 5 else (MID_IRIS if i < 8 else TOP_IRIS)
        _eye(p, _polar(angle, ring, z), EYE, look, iris, n=7)
    kit.glass(p, [(0.02, 0.083), (0.19, 0.083), (0.215, 0.064), (0.232, 0.064)], n=12)
    kit.ring_solid(p, BRASS, (0, 0, 0), (0, 0, 1), [(0.222, 0.060), (0.222, 0.071), (0.237, 0.071), (0.237, 0.060)], n=12)
    pivot = (0.0, 0.077, 0.241)
    kit.sweep(p, IRON, [(-0.022, pivot[1], pivot[2]), (0.022, pivot[1], pivot[2])], 0.006, n=6)
    kit.block(p, IRON, (-0.012, 0.062, 0.226), (0.012, 0.078, 0.24))
    with p.part("Lid", pivot=pivot, kind=HINGE, axis="x", limit=-100):
        kit.turned(p, [(0.237 - kit.SEAT, 0.069), (0.248, 0.072), (0.258, 0.05)], [BRASS, BRASS], n=12)
        kit.turned(p, [(0.256, 0.014), (0.264, 0.011), (0.269, 0.019), (0.28, 0.01)], [IRON, IRON, IRON], n=8)
        kit.block(p, BRASS, (-0.008, 0.052, 0.239), (0.008, 0.08, 0.247))
    return p


# ---- specimen tanks ----------------------------------------------------------------------------------------------------------------

WALL, FOOT, ROOF = 0.46, 0.45, 2.045        # m: the glass radius, the top of the base and the underside of the cap


def _tank_base(p):
    """The iron foot: an octagon-like drum with brass bands, a gauge and two knobs in front and vent panels on the sides."""
    profile = [(0.0, 0.56), (0.09, 0.56), (0.13, 0.50), (0.38, 0.50), (0.41, 0.55), (FOOT, 0.55)]
    kit.turned(p, profile, [IRON, BRASS, IRON, BRASS, BRASS], n=12, phase=pi / 12, caps=(IRON, IRON))
    face = 0.50 * cos(pi / 12)
    needle = (BLACK, [(-0.008, -0.012), (0.04, 0.045), (0.012, -0.01)])
    kit.slab(p, BRASS, (-0.0, -face - 0.016, 0.255), (1, 0, 0), (0, 0, 1), kit.circle(10, 0.095),
             [kit.dot_mark(PALE, 0.0, 0.0, 0.075, 10), needle], depth=0.03)
    for x, colour in ((-0.11, RED), (0.11, GREEN)):
        kit.disc(p, colour, (x, -face - 0.008, 0.21), 0.022, 0.03, axis=(0, 1, 0), n=8)
    for side in (-1, 1):
        kit.slab(p, BLACK, (side * (face + 0.006), 0.0, 0.255), (0, side, 0), (0, 0, 1), kit.oblong(BLACK, 0, 0, 0.2, 0.17, 0.02)[1],
                 kit.bar_marks(STEEL, 0.0, 0.0, 0.15, 0.13, 3), depth=0.02)


def _tank_cap(p):
    """The cap: a brass rim, a domed iron lid and a hand wheel on a stub."""
    profile = [(2.035, 0.55), (2.10, 0.55), (2.13, 0.49), (2.25, 0.33), (2.30, 0.30), (2.33, 0.09), (2.36, 0.08)]
    kit.turned(p, profile, [BRASS, BRASS, IRON, IRON, BRASS, IRON], n=12, phase=pi / 12, caps=(IRON, IRON))
    kit.disc(p, BRASS, (0, 0, 2.368), 0.025, 0.03, n=8)
    kit.torus(p, RED, (0, 0, 2.385), 0.10, 0.015, n=10, m=4)
    for a, z in ((0, 2.385), (90, 2.383)):
        kit.sweep(p, RED, [_polar(a, 0.1, z), _polar(a + 180, 0.1, z)], 0.01, n=4)


def _tank_frame(p, posts):
    """Base, cap, the posts between them at `posts` (angles) and the two pipes that run up the back from base to cap."""
    _tank_base(p)
    _tank_cap(p)
    for angle in posts:
        kit.sweep(p, IRON, [_polar(angle, 0.505, 0.43), _polar(angle, 0.505, 2.05)], 0.022, n=4)
    for x in (-0.14, 0.14):
        path = [(x, 0.45, 0.26), (x, 0.55, 0.32), (x, 0.55, 2.0), (x, 0.50, 2.10), (x, 0.38, 2.18)]
        kit.sweep(p, COPPER, path, 0.03, n=6)
        kit.disc(p, BRASS, path[0], 0.044, 0.04, axis=(0, 1, 0), n=6)
        kit.block(p, IRON, (x - 0.045, 0.42, 1.2), (x + 0.045, 0.565, 1.26))


def _floor_light(p):
    """The lit ring in the tank's floor."""
    kit.ring_solid(p, GREEN, (0, 0, 0), (0, 0, 1), [(0.44, 0.30), (0.44, 0.40), (0.466, 0.39), (0.466, 0.31)], n=10)


def _fluid_line(p, span, height=1.95, spots=()):
    """The surface line round the inside of the glass, with bubbles clinging to the wall at (angle, height, size) `spots`."""
    radii = (WALL - 0.016, WALL - 0.004)
    if span[1] - span[0] >= 360:
        angles = [30.0 * i for i in range(12)]
        _arc_wall(p, GREEN, radii, angles, [height] * 12, [height + 0.014] * 12, closed=True)
    else:
        _curved(p, GREEN, radii, span, (height, height + 0.014), max(int((span[1] - span[0]) / 24), 1))
    for angle, z, size in spots:
        kit.ball(p, PALE, _polar(angle, WALL - 0.004, z), size, n=5)


def _grown(p, build, wide, tall, middle):
    """Run build(p), then grow everything it added: `wide` across, and `tall` in height about z = middle."""
    before = {colour: len(bm.verts) for colour, bm in p.parts.items()}
    build(p)
    for colour, bm in p.parts.items():
        bm.verts.ensure_lookup_table()
        for vert in bm.verts[before.get(colour, 0):]:
            vert.co = (vert.co.x * wide, vert.co.y * wide, middle + (vert.co.z - middle) * tall)


def _swimmer(p):
    """The whole creature, as drawn: body, head and arms."""
    _swimmer_body(p)
    _swimmer_head(p)
    _swimmer_arms(p)


def _harness(p, belt_z, reach):
    """A leather belt of radius `reach` at belt_z, buckled in front, on two straps that hang from the cap."""
    kit.torus(p, LEATHER, (0, 0, belt_z), reach, 0.032, n=12, m=4)
    kit.block(p, BRASS, (-0.05, -reach - 0.05, belt_z - 0.04), (0.05, -reach - 0.012, belt_z + 0.04), cut=0.01)
    for side in (-1, 1):
        path = [(side * reach, 0.0, belt_z), (side * 0.35, 0.13, belt_z + 0.3), (side * 0.35, 0.13, 1.86), (side * 0.2, 0.06, 2.05)]
        kit.sweep(p, LEATHER, path, 0.025, n=4)
        kit.disc(p, BRASS, (side * 0.2, 0.06, 2.036), 0.035, 0.022, n=8)


SKIN, BELLY, FRILL = "food_orange", "horn_cream", "cloth_red"
BODY = (
    # height, half width, half depth
    (0.96, 0.05, 0.045), (1.05, 0.10, 0.09), (1.17, 0.135, 0.12), (1.31, 0.12, 0.105), (1.41, 0.135, 0.12), (1.52, 0.19, 0.155),
    (1.66, 0.19, 0.16), (1.76, 0.13, 0.11), (1.81, 0.045, 0.04),
)


def _swimmer_body(p):
    """The body from hips to crown, its belly paler; a tail that curls forward with a fin, and a crest."""
    shell = nat.Shell()
    n = 10
    rows = [[shell.vert((w * cos(2 * pi * k / n), d * sin(2 * pi * k / n), z)) for k in range(n)] for z, w, d in BODY]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            colour = BELLY if i < 4 and k in (6, 7, 8) else SKIN
            shell.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), colour)
    shell.face(rows[0], SKIN)
    shell.face(rows[-1][::-1], SKIN)
    shell.commit(p)
    tail = [(0, 0.0, 1.02), (0, 0.07, 0.90), (0, 0.06, 0.77), (0, -0.05, 0.69), (0, -0.16, 0.73), (0, -0.18, 0.82)]
    kit.sweep(p, SKIN, tail, [0.07, 0.058, 0.046, 0.034, 0.025, 0.014], n=6)
    fin = [(-0.19, 0.79), (-0.28, 0.84), (-0.27, 0.94), (-0.22, 0.90), (-0.19, 0.97), (-0.15, 0.87), (-0.16, 0.80)]
    kit.prism(p, FRILL, fin, -0.011, 0.011, plane="x")
    crest = [(-0.06, 1.77), (-0.04, 1.90), (0.02, 1.84), (0.07, 1.89), (0.09, 1.80), (0.14, 1.78), (0.13, 1.68), (0.08, 1.74)]
    kit.prism(p, FRILL, crest, -0.012, 0.012, plane="x")


def _swimmer_head(p):
    """Two big eyes, one smiling mouth line and three ragged gill plumes on each side."""
    for side in (-1, 1):
        _eye(p, (side * 0.09, -0.135, 1.64), 0.062, (side * 0.25, -1.0, 0.05), TOP_IRIS, n=8)
        for root, angle, length in ((1.70, 40, 0.22), (1.60, 6, 0.24), (1.50, -28, 0.20)):
            _plume(p, side, root, angle, length)
    mouth = [(x, -0.156 * sqrt(1.0 - (x / 0.19) ** 2), 1.535 + 2.4 * x * x) for x in (-0.11, -0.055, 0.0, 0.055, 0.11)]
    kit.sweep(p, BLACK, mouth, [0.006, 0.01, 0.01, 0.01, 0.006], n=3)


def _plume(p, side, z, angle, length):
    """A flat gill with a ragged edge, from the side of the head at z, rising `angle` degrees."""
    a = radians(angle)
    shape = ((0.0, -0.03), (0.45, -0.068), (0.6, -0.028), (0.75, -0.058), (1.0, 0.0), (0.72, 0.058), (0.56, 0.028), (0.4, 0.066),
             (0.0, 0.03))
    outline = [(side * (0.165 + u * length * cos(a) - v * sin(a)), z + u * length * sin(a) + v * cos(a)) for u, v in shape]
    kit.prism(p, FRILL, outline, 0.0, 0.028, plane="y")


def _swimmer_arms(p):
    """Arms folded across the belly, one over the other, each with three fingers."""
    for side, low in ((-1, 0.07), (1, 0.0)):
        path = [(side * 0.11, -0.01, 1.37), (side * 0.2, -0.1, 1.17 + low), (side * 0.04, -0.19, 1.17 + low),
                (-side * 0.09, -0.155, 1.19 + low)]
        kit.sweep(p, SKIN, path, [0.046, 0.04, 0.033, 0.028], n=6)
        for spread in (-0.035, 0.0, 0.035):
            tip = (-side * 0.165, -0.135, 1.2 + low + spread)
            kit.sweep(p, BELLY, [path[-1], tip], [0.019, 0.011], n=4)


@piece("SpecimenTank01")
def tank_creature():
    """Specimen tank with a creature, 1.10 x 1.10 x 2.40. Base to z 0.45; glass r 0.46 to z 2.045; cap to 2.40; four posts and two pipes. A
    frilled swimmer (z 0.65-1.95) with big eyes, gill plumes, folded arms and a curled tail, in a belt hung from the cap."""
    p = kit.Prop("ML_SpecimenTank_01")
    _tank_frame(p, (40, 140, 200, 340))
    _floor_light(p)
    _grown(p, _swimmer, 1.22, 1.08, 1.25)
    _harness(p, 1.04, 0.14)
    _fluid_line(p, (0, 360), spots=((250, 0.62, 0.03), (262, 0.78, 0.022), (232, 1.72, 0.024)))
    kit.glass(p, [(0.44, WALL), (ROOF, WALL)], n=16)
    kit.lamp(p, "Glow", (0.0, -0.35, 0.47), "green")
    p.emit("sound", "Bubble", pos=(0.0, 0.0, 1.0), event="bubble", loop=True, loudness=0.25, when="on")
    return p


def _grille(p):
    """The open tank's floor: a round grating, its slots in the surface."""
    slots = [kit.oblong(BLACK, x, 0.0, 0.035, 2.0 * sqrt(0.4 ** 2 - x * x) - 0.06) for x in (-0.28, -0.17, -0.055, 0.055, 0.17, 0.28)]
    kit.slab(p, STEEL, (0, 0, 0.468), (1, 0, 0), (0, 1, 0), kit.circle(16, 0.42), slots, depth=0.025)


HINGE_AT, DOOR_SPAN = 230, (230, 310)
BANDS = (230.15, 309.85)                      # the door's bands stop short of the rim's ends: no two faces in one plane
STILES = ((230.2, 239.8), (300.2, 309.8))     # the upright sides of the door and of its rim
STEPS = 8                                     # the same for the door and its rim, so that their faces run side by side
RIM_AT = 0.495                                  # m: the outside of the rim, which the shut door lies on


def _door_rim(p):
    """The fixed frame round the opening: a sill, a head and two jambs from the glass out to the back of the door."""
    for z0, z1 in ((0.44, 0.56), (1.925, ROOF + 0.001)):
        _curved(p, BRASS, (WALL - 0.008, RIM_AT), DOOR_SPAN, (z0, z1), STEPS)
    for span in STILES:
        _curved(p, BRASS, (WALL - 0.0085, RIM_AT - 0.0009), span, (0.441, ROOF), 1)


def _tank_door(p):
    """The curved door: a frame of bands and two stiles round a pane, a handle, and knuckles round the hinge rod."""
    radii, low, high = (RIM_AT - kit.SEAT, 0.512), 0.47, 2.015
    for z0, z1 in ((low, low + 0.088), (1.2, 1.25), (high - 0.092, high)):
        _curved(p, BRASS, radii, BANDS, (z0, z1), STEPS)
    for span in STILES:
        _curved(p, BRASS, (RIM_AT, 0.5131), (span[0] + 0.3, span[1] - 0.3), (low + 0.001, high - 0.001), 1)
    _curved(p, GLASS, (0.501, 0.507), (DOOR_SPAN[0] + 3, DOOR_SPAN[1] - 3), (low + 0.05, high - 0.05), STEPS)
    for z in (0.62, 1.22, 1.9):
        kit.disc(p, IRON, _polar(HINGE_AT, 0.525, z), 0.026, 0.09, n=8)
    ends = [_polar(303, 0.508, z) for z in (1.1, 1.36)]
    grips = [_polar(303, 0.56, z) for z in (1.14, 1.32)]
    kit.sweep(p, IRON, [ends[0], grips[0], grips[1], ends[1]], 0.016, n=6)


@piece("SpecimenTank02")
def tank_empty():
    """Specimen tank, empty, 1.10 x 1.10 x 2.40. The same frame; glass open over 80 degrees in front, its curved door hinged on a rod at the
    left; a grating floor; the belt hangs empty."""
    p = kit.Prop("ML_SpecimenTank_02")
    _tank_frame(p, (40, 140, 314))
    kit.sweep(p, IRON, [_polar(HINGE_AT, 0.525, 0.42), _polar(HINGE_AT, 0.525, 2.06)], 0.015, n=6)
    _grille(p)
    _door_rim(p)
    _harness(p, 0.98, 0.14)
    _fluid_line(p, (312, 588), height=0.62)
    _curved(p, GLASS, (WALL - 0.008, WALL), (DOOR_SPAN[1] - 0.3, DOOR_SPAN[0] + 360.3), (0.44, ROOF), 14)   # ends buried in the rim
    with p.part("Door", pivot=tuple(_polar(HINGE_AT, 0.525, 0.47)), kind=HINGE, axis="z", limit=-100):
        _tank_door(p)
    kit.lamp(p, "Line", (0.0, 0.448, 0.627), "green")
    return p


# the break, drawn by hand: a height at every step round the drum, starting on the right
STUBS = (1.1, 1.6, 1.15, 1.75, 1.3, 1.7, 1.05, 1.55, 0.85, 1.25, 0.6, 1.02, 0.55, 0.85, 0.52, 0.92, 0.55, 0.8, 0.52, 0.98, 0.65, 1.1)
HANGING = (1.65, 1.98, 1.78, 2.0, 1.72, 1.99, 1.82, 2.0, 1.6, 1.97, 1.45, 1.96, 1.68, 1.99, 1.42, 1.92, 1.7, 2.0, 1.55, 1.98, 1.45, 1.95)


def _broken_glass(p):
    """The jagged stump of the wall on the base and the teeth left under the cap."""
    angles = [360 * i / len(STUBS) for i in range(len(STUBS))]
    radii = (WALL - 0.008, WALL)
    _arc_wall(p, GLASS, radii, angles, [0.44] * len(angles), STUBS, closed=True)
    _arc_wall(p, GLASS, radii, angles, HANGING, [ROOF] * len(angles), closed=True)


def _spill(p):
    """The pool in front of the base and the pieces of glass lying in it."""
    reach = (0.62, 0.70, 0.60, 0.69, 0.56, 0.64, 0.50, 0.48, 0.52, 0.47, 0.55, 0.70, 0.61, 0.68, 0.63, 0.72)
    outline = [(r * cos(2 * pi * i / 16), r * sin(2 * pi * i / 16) - 0.08) for i, r in enumerate(reach)]
    kit.prism(p, GREEN, outline, 0.003, 0.011)
    for i, (angle, dist, size) in enumerate(((245, 0.66, 0.13), (268, 0.72, 0.08), (290, 0.62, 0.11), (322, 0.66, 0.09),
                                             (212, 0.5, 0.1), (355, 0.62, 0.07), (188, 0.5, 0.08))):
        mid = _polar(angle, dist, 0)
        corners = [mid + _polar(angle * 3 + turn, size * 1.3 * share, 0) for turn, share in ((0, 1.0), (130, 0.5), (215, 0.75))]
        kit.prism(p, GLASS, [(c.x, c.y) for c in corners], 0.001, 0.022 + 0.002 * i)


def _torn(p):
    """The hose that came loose from the cap and lies on the floor, and what is left of the belt on one strap."""
    path = [(0.2, -0.1, 2.06), (0.22, -0.22, 1.6), (0.18, -0.38, 1.12), (0.27, -0.56, 0.72), (0.38, -0.66, 0.18), (0.48, -0.62, 0.05),
            (0.6, -0.48, 0.05)]
    kit.cable(p, RUBBER, path, 0.032, plug=BRASS, plug_radius=0.045)
    strap = [(-0.2, 0.06, 2.05), (-0.27, 0.1, 1.5), (-0.2, 0.05, 1.08), (-0.07, 0.0, 0.96)]
    kit.sweep(p, LEATHER, strap, 0.025, n=4)
    kit.block(p, BRASS, (-0.1, -0.035, 0.92), (-0.04, 0.025, 0.975), cut=0.01)
    stub = [(0.2, 0.06, 2.05), (0.27, 0.1, 1.72), (0.25, 0.09, 1.55)]
    kit.sweep(p, LEATHER, stub, [0.025, 0.025, 0.008], n=4)



@piece("SpecimenTank03")
def tank_broken():
    """Specimen tank, broken, 1.40 x 1.40 x 2.40. The same frame; jagged glass on the base and under the cap; a pool and seven pieces on the
    floor; a hose torn from the cap; a parted harness."""
    p = kit.Prop("ML_SpecimenTank_03")
    _tank_frame(p, (40, 140, 318))
    _floor_light(p)
    _broken_glass(p)
    _spill(p)
    _torn(p)
    p.emit("sound", "Drip", pos=(0.0, -0.5, 0.2), event="drip", loop=True, loudness=0.15, when="on")
    kit.lamp(p, "Glow", (0.0, -0.35, 0.47), "green")
    return p


# ---- tilting table -----------------------------------------------------------------------------------------------------------------

PIVOT_Z = 0.74
CRANK_Z = 0.362
BEARING = 0.168                             # m: the face of the crank's bearing, out from the column


def _column(p):
    """The iron foot, the column, two cheeks with the trunnion rod through them, and bolts."""
    kit.block(p, IRON, (-0.3, -0.48, 0.0), (0.3, 0.48, 0.075), cut=0.06)
    for x in (-0.23, 0.23):
        for y in (-0.4, 0.4):
            kit.bolts(p, BRASS, [(x, y, 0.078)], 0.028, 0.02)
    kit.turned(p, [(0.07, 0.21), (0.14, 0.14), (0.56, 0.12), (0.62, 0.16), (0.665, 0.16)], [IRON, IRON, BRASS, IRON], n=10,
               squash=0.75)
    for side in (-1, 1):
        cheek = [(-0.08, 0.65), (0.08, 0.65), (0.048, PIVOT_Z + 0.02), (0.02, PIVOT_Z + 0.045), (-0.02, PIVOT_Z + 0.045),
                 (-0.048, PIVOT_Z + 0.02)]
        xs = sorted((side * 0.095, side * 0.135))
        kit.prism(p, IRON, cheek, xs[0], xs[1], plane="x")
        kit.disc(p, BRASS, (side * 0.146, 0, PIVOT_Z), 0.033, 0.026, axis=(1, 0, 0), n=10)
    kit.sweep(p, STEEL, [(-0.15, 0, PIVOT_Z), (0.235, 0, PIVOT_Z)], 0.016, n=8)
    kit.turned(p, [(0.06, 0.055), (BEARING, 0.036)], IRON, origin=(0, 0, CRANK_Z), axis=(1, 0, 0), n=10)


def _quadrant(p):
    """The toothed sector under the top, hung about the trunnion."""
    points = [(0.0, PIVOT_Z + 0.03)]
    for i in range(29):
        angle = radians(-145 + 110 * i / 28)
        radius = 0.325 if i % 4 in (1, 2) else 0.295
        points.append((radius * cos(angle), PIVOT_Z + radius * sin(angle)))
    kit.prism(p, BRASS, points, 0.19, 0.218, plane="x")
    kit.block(p, IRON, (0.16, -0.27, 0.775), (0.25, 0.27, 0.83), cut=0.012)


def _strap(p, y, half):
    """A buckled strap arched across the pad at y, its ends turned down over the board's edges."""
    path = [(-half - 0.012, y, 0.83), (-half - 0.006, y, 0.905), (-half * 0.55, y, 0.955), (0.0, y, 0.968), (half * 0.55, y, 0.955),
            (half + 0.006, y, 0.905), (half + 0.012, y, 0.83)]
    shell = nat.Shell()
    rows = [[shell.vert((x + dx, yy + dy, z + dz)) for dx, dy, dz in ((0, -0.035, -0.008), (0, 0.035, -0.008), (0, 0.035, 0.008),
                                                                      (0, -0.035, 0.008))] for x, yy, z in path]
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            shell.face((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]), LEATHER)
    shell.face(rows[0], LEATHER)
    shell.face(rows[-1][::-1], LEATHER)
    shell.commit(p)
    kit.block(p, BRASS, (0.07, y - 0.048, 0.95), (0.15, y + 0.048, 0.978), cut=0.012)
    kit.block(p, IRON, (0.097, y - 0.016, 0.97), (0.123, y + 0.016, 0.986))


def _table_top(p):
    """The board on its steel rails, the padded top, the head rest, the foot ledge and four straps."""
    for x in (-0.22, 0.22):
        kit.block(p, STEEL, (x - 0.035, -0.98, 0.80), (x + 0.035, 0.98, 0.84))
    for side in (-1, 1):
        xs = sorted((side * 0.042, side * 0.092))
        kit.chip(p, IRON, (xs[0], -0.045, PIVOT_Z - 0.022), (xs[1], 0.045, 0.83), 0.018, plane="x")
    kit.block(p, OAK, (-0.36, -1.04, 0.825), (0.36, 1.04, 0.875), cut=0.04)
    kit.block(p, PAD, (-0.31, -0.98, 0.862), (0.31, 0.98, 0.935), cut=0.05)
    kit.block(p, PAD, (-0.17, 0.68, 0.92), (0.17, 0.95, 1.02), cut=0.045)
    kit.block(p, OAK, (-0.3, -1.05, 0.85), (0.3, -0.985, 1.02), cut=0.022)
    for y, half in ((-0.74, 0.31), (-0.3, 0.31), (0.12, 0.31), (0.5, 0.31)):
        _strap(p, y, half)


def _hand_wheel(p):
    """The shaft through the column with its pinion, and the spoked hand wheel with a knob."""
    teeth = []
    for i in range(24):
        angle = 2 * pi * i / 24
        radius = 0.043 if i % 4 in (1, 2) else 0.03
        teeth.append((radius * cos(angle), CRANK_Z + radius * sin(angle)))
    kit.prism(p, STEEL, teeth, 0.186, 0.222, plane="x")
    kit.sweep(p, STEEL, [(BEARING - kit.SEAT, 0, CRANK_Z), (0.43, 0, CRANK_Z)], 0.018, n=8)
    kit.torus(p, HANDWHEEL, (0.415, 0, CRANK_Z), 0.15, 0.02, axis=(1, 0, 0), n=16, m=6)
    for i in range(3):
        a = pi * i / 3 + pi / 2
        end = Vector((0.0, 0.15 * cos(a), 0.15 * sin(a)))
        hub = Vector((0.415, 0, CRANK_Z))
        kit.sweep(p, HANDWHEEL, [hub + end, hub - end], 0.012, n=4)
    kit.disc(p, BRASS, (0.42, 0, CRANK_Z), 0.038, 0.045, axis=(1, 0, 0), n=10)
    kit.sweep(p, BRASS, [(0.41, 0, CRANK_Z + 0.15), (0.475, 0, CRANK_Z + 0.15)], 0.017, n=8)


@piece("OperatingTable01")
def operating_table():
    """Tilting table, 0.90 x 2.10 x 1.10. Iron foot and column; a padded top 0.72 x 2.1 with head rest, foot ledge and four buckled straps,
    on a trunnion at z 0.74 with a toothed quadrant; a shaft with a pinion and a hand wheel on the right."""
    p = kit.Prop("ML_OperatingTable_01")
    _column(p)
    with p.part("Top", pivot=(0.0, 0.0, PIVOT_Z), kind=HINGE, axis="x", limit=35, rest=8):
        _table_top(p)
        _quadrant(p)
    with p.part("Wheel", pivot=(0.415, 0.0, CRANK_Z), kind=SPIN, axis="x", limit=360):
        _hand_wheel(p)
    return p


# ---- electrode helmet --------------------------------------------------------------------------------------------------------------

CROWN = Vector((0.0, 0.0, 0.285))
WOOD, COIL, BOWL = "tan", "rust", "copper"


def _head_stand(p):
    """The foot, the post and the plain wooden head with a nose."""
    kit.block(p, OAK, (-0.14, -0.14, 0.0), (0.14, 0.14, 0.038), cut=0.03)
    kit.turned(p, [(0.032, 0.055), (0.05, 0.028), (0.12, 0.028)], [BRASS, BRASS], n=6)
    profile = [(0.11, 0.045), (0.165, 0.042), (0.185, 0.07), (0.22, 0.09), (0.28, 0.098), (0.33, 0.082), (0.362, 0.035)]
    kit.turned(p, profile, WOOD, n=8, squash=0.92, phase=pi / 8)
    kit.loft(p, [[(-0.02, -0.075, 0.215), (0.02, -0.075, 0.215), (0.0, -0.075, 0.262)],
                 [(-0.009, -0.112, 0.218), (0.009, -0.112, 0.218), (0.0, -0.096, 0.236)]], WOOD)


def _bowl(p):
    """The copper bowl with its brass rim and the lamp on the crown."""
    kit.turned(p, [(0.255, 0.126), (0.277, 0.126), (0.31, 0.115), (0.35, 0.088), (0.375, 0.05), (0.386, 0.018)],
               [BRASS, BOWL, BOWL, BOWL, BOWL], n=10, caps=(BRASS, BOWL))
    kit.turned(p, [(0.38, 0.028), (0.4, 0.018), (0.418, 0.018)], [BRASS, BRASS], n=8)
    kit.ball(p, "glow_cyan", (0, 0, 0.434), 0.027, n=5)


def _electrodes(p):
    """Six electrodes out of the bowl on porcelain collars, each with a lead that runs back to the gathering ring."""
    for angle in (0, 60, 120, 180, 240, 300):
        way = (_polar(angle, cos(radians(40)), sin(radians(40)))).normalized()
        kit.turned(p, [(0.09, 0.022), (0.128, 0.017)], CHINA, origin=CROWN, axis=way, n=6)
        kit.turned(p, [(0.12, 0.007), (0.17, 0.007)], BRASS, origin=CROWN, axis=way, n=4)
        kit.turned(p, [(0.16, 0.007), (0.176, 0.017), (0.19, 0.006)], "glow_cyan", origin=CROWN, axis=way, n=5)
        foot = CROWN + way * 0.134
        over = [Vector((foot.x * 0.65, 0.03, 0.42))] if foot.y < -0.02 else []
        kit.sweep(p, LEADS, [foot, *over, Vector((foot.x * 0.6, 0.125, 0.33)), Vector((0.0, 0.14, 0.23))], 0.0042, n=3)


def _coils(p):
    """A coil on each side, on a bracket from the rim."""
    for side in (-1, 1):
        x = side * 0.158
        kit.sweep(p, IRON, [(side * 0.115, 0, 0.265), (x, 0, 0.243)], 0.009, n=4)
        profile = [(0.232, 0.026), (0.246, 0.026), (0.246, 0.019), (0.318, 0.019), (0.318, 0.026), (0.332, 0.026)]
        kit.turned(p, profile, [BRASS, BRASS, COIL, BRASS, BRASS], origin=(x, 0, 0), n=6)


@piece("ElectrodeHelmet01")
def electrode_helmet():
    """Electrode helmet, 0.36 x 0.34 x 0.46. A wooden head on a post and foot; copper bowl r 0.126 from z 0.255; six electrodes, two side
    coils, a crown lamp, a chin strap; leads gathered behind into one cable to a plug on the foot."""
    p = kit.Prop("ML_ElectrodeHelmet_01")
    _head_stand(p)
    _bowl(p)
    _electrodes(p)
    _coils(p)
    strap = [(-0.116, -0.01, 0.268), (-0.094, -0.045, 0.19), (0.0, -0.086, 0.156), (0.094, -0.045, 0.19),
             (0.116, -0.01, 0.268)]
    kit.sweep(p, LEATHER, strap, 0.009, n=4)
    kit.block(p, BRASS, (-0.02, -0.096, 0.146), (0.02, -0.078, 0.172), cut=0.005)
    kit.disc(p, IRON, (0.0, 0.14, 0.23), 0.022, 0.03, n=6)
    kit.cable(p, RUBBER, [(0, 0.14, 0.22), (0.02, 0.17, 0.14), (0.05, 0.16, 0.07), (0.05, 0.11, 0.055)], 0.012, n=4)
    kit.chip(p, RUBBER, (0.025, 0.075, 0.032), (0.075, 0.125, 0.072), 0.012)
    kit.lamp(p, "Crown", (0.0, -0.027, 0.434), "cool", True)
    p.emit("sound", "Hum", pos=(0.0, 0.0, 0.3), event="hum", loop=True, loudness=0.15, when="on")
    return p


# ---- hand under a dome -------------------------------------------------------------------------------------------------------------

FLESH, STITCH = "tractor_green", "black"


def _hand(p):
    """A green hand standing on its stitched wrist: a flat palm with stitches in both faces, four bent fingers and a thumb."""
    kit.turned(p, [(0.034, 0.026), (0.052, 0.024), (0.057, 0.0245), (0.098, 0.022)], [FLESH, STITCH, FLESH], n=10, squash=0.75)
    outline = [(-0.024, 0.09), (0.024, 0.09), (0.04, 0.12), (0.04, 0.158), (-0.038, 0.158), (-0.038, 0.12)]
    cross = [(STITCH, [(x - 0.008, z + 0.005), (x - 0.005, z + 0.008), (x + 0.008, z - 0.005), (x + 0.005, z - 0.008)])
             for x, z in ((-0.011, 0.113), (0.001, 0.124), (0.013, 0.135))]
    seam = [(STITCH, [(-0.022, 0.106), (-0.018, 0.102), (0.022, 0.138), (0.018, 0.142)])]
    seam += cross
    for y, u in ((-0.015, (1, 0, 0)), (0.015, (-1, 0, 0))):
        kit.slab(p, FLESH, (0, y, 0), u, (0, 0, 1), outline, seam, depth=0.016)
    for x, height, lean in ((-0.028, 0.214, -0.028), (-0.009, 0.238, -0.004), (0.01, 0.232, -0.016), (0.029, 0.202, -0.04)):
        path = [(x, 0.0, 0.15), (x * 1.18, 0.0, 0.19), (x * 1.3, lean * 0.4, height - 0.014), (x * 1.34, lean, height)]
        kit.sweep(p, FLESH, path, [0.0105, 0.01, 0.0092, 0.0075], n=6)
        kit.disc(p, STITCH, (x * 1.18, 0.0, 0.188), 0.0108, 0.004, axis=(x * 0.18, 0.0, 0.04), n=6)
    kit.sweep(p, FLESH, [(0.025, 0.0, 0.11), (0.056, -0.008, 0.132), (0.066, -0.016, 0.168)], [0.015, 0.012, 0.0085], n=6)


@piece("HandDome01")
def hand_dome():
    """Hand under a dome, 0.20 x 0.20 x 0.32. Wooden foot r 0.10 with a brass ring; glass dome r 0.09 to z 0.30 with a knob; a stitched green
    hand on its wrist; two electrodes with a spark each to the wrist."""
    p = kit.Prop("ML_HandDome_01")
    kit.turned(p, [(0.0, 0.098), (0.012, 0.102), (0.024, 0.094), (0.036, 0.096)], [OAK, OAK, BRASS], n=14, caps=(OAK, BRASS))
    _hand(p)
    for seed, side in enumerate((-1, 1), 3):
        x = side * 0.066
        kit.turned(p, [(0.034, 0.012), (0.05, 0.008)], CHINA, origin=(x, -0.012, 0), n=6)
        kit.sweep(p, BRASS, [(x, -0.012, 0.045), (x, -0.012, 0.096)], 0.0045, n=4)
        kit.ball(p, BRASS, (x, -0.012, 0.102), 0.011, n=6)
        kit.spark(p, (x, -0.012, 0.102), (side * 0.018, -0.006, 0.085), seed, SPARK, radius=0.0035, kinks=4, jitter=0.008)
    kit.glass(p, [(0.033, 0.09), (0.215, 0.09), (0.265, 0.068), (0.29, 0.035), (0.298, 0.014)], n=14)
    kit.turned(p, [(0.293, 0.02), (0.303, 0.01), (0.308, 0.016), (0.32, 0.008)], [BRASS, BRASS, BRASS], n=8)
    kit.lamp(p, "Sparks", (0.04, -0.012, 0.095), "violet", True)
    p.emit("sound", "Zap", pos=(0.0, 0.0, 0.1), event="zap", loop=True, loudness=0.1, when="on")
    return p


# ---- cages -------------------------------------------------------------------------------------------------------------------------

WIRE, TRAY, LATCH = "metal_dark", "barn_red", "gold"


def _bar(p, colour, a, b, radius):
    """A square wire of a cage from a to b."""
    kit.sweep(p, colour, [a, b], radius, n=4)


def _small_walls(p):
    """Upright wires on the back and sides, and in front beside the door; a rail round the middle and the top."""
    for i in range(9):
        x = -0.232 + 0.058 * i
        _bar(p, WIRE, (x, 0.185, 0.045), (x, 0.185, 0.372), 0.0055)
        if abs(x) > 0.13:
            _bar(p, WIRE, (x, -0.185, 0.045), (x, -0.185, 0.372), 0.0055)
    for side in (-1, 1):
        for i in range(1, 6):
            y = -0.185 + 0.37 * i / 6
            _bar(p, WIRE, (side * 0.232, y, 0.045), (side * 0.232, y, 0.372), 0.0055)
        for y in (-0.185, 0.185):
            _bar(p, TRAY, (side * 0.232, y, 0.04), (side * 0.232, y, 0.375), 0.011)
        _bar(p, WIRE, (side * 0.122, -0.185, 0.045), (side * 0.122, -0.185, 0.372), 0.009)
    corners = [(-0.232, -0.185), (0.232, -0.185), (0.232, 0.185), (-0.232, 0.185)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        _bar(p, TRAY, (a[0], a[1], 0.368), (b[0], b[1], 0.368), 0.01)
    for z in (0.052, 0.318):
        _bar(p, WIRE, (-0.122, -0.185, z), (0.122, -0.185, z), 0.0085)


def _small_roof(p):
    """The arched top: five hoops front to back under a ridge rod, and the carrying ring."""
    for i in range(5):
        y = -0.185 + 0.37 * i / 4
        arch = [(0.232 * cos(pi * k / 8), y, 0.37 + 0.095 * sin(pi * k / 8)) for k in range(9) if k not in (3, 5)]
        kit.sweep(p, WIRE, arch, 0.0058, n=4)
    _bar(p, TRAY, (0, -0.192, 0.465), (0, 0.192, 0.465), 0.01)
    kit.turned(p, [(0.462, 0.022), (0.49, 0.012)], LATCH, n=8)
    kit.torus(p, LATCH, (0, 0, 0.515), 0.028, 0.0075, axis=(0, 1, 0), n=10, m=4)


DOOR_Y = -0.197
PIN = (-0.127, DOOR_Y)


def _small_door(p):
    """The front door: a frame with three wires that lies on the posts and rails round its opening, two knuckles and a latch hook."""
    y = DOOR_Y
    for x in (-0.1165, 0.1165):
        _bar(p, TRAY, (x, y, 0.053), (x, y, 0.317), 0.0085)
    for z in (0.0575, 0.18, 0.3125):
        _bar(p, TRAY, (-0.116, y + 0.0001, z), (0.116, y + 0.0001, z), 0.0084)
    for x in (-0.055, 0.0, 0.055):
        _bar(p, WIRE, (x, y, 0.058), (x, y, 0.312), 0.0048)
    for z in (0.1, 0.27):
        kit.disc(p, LATCH, (PIN[0], y, z), 0.012, 0.034, n=8)
    kit.block(p, LATCH, (0.085, -0.213, 0.168), (0.136, -0.201, 0.192))
    kit.disc(p, LATCH, (0.092, -0.216, 0.18), 0.012, 0.012, axis=(0, 1, 0), n=6)


@piece("Cage01")
def small_cage():
    """Small cage, 0.50 x 0.40 x 0.55. Tray to z 0.05; wire walls with corner posts to 0.37; arched top to 0.47 with a ring to 0.55; a front
    door on two knuckles with a latch; a dish inside."""
    p = kit.Prop("ML_Cage_01")
    kit.block(p, TRAY, (-0.25, -0.2, 0.0), (0.25, 0.2, 0.048), cut=0.015)
    kit.slab(p, STEEL, (0, 0, 0.052), (1, 0, 0), (0, 1, 0), kit.oblong(STEEL, 0, 0, 0.43, 0.34, 0.012)[1], depth=0.012)
    kit.ring_solid(p, LATCH, (0.11, 0.07, 0), (0, 0, 1), [(0.05, 0.05), (0.075, 0.058), (0.075, 0.046), (0.058, 0.034)], n=8)
    _small_walls(p)
    _small_roof(p)
    _bar(p, WIRE, (*PIN, 0.06), (*PIN, 0.31), 0.0055)
    for z in (0.064, 0.306):
        _bar(p, WIRE, (-0.122, -0.185, z), (*PIN, z), 0.0055)
    with p.part("Door", pivot=(*PIN, 0.05), kind=HINGE, axis="z", limit=-105):
        _small_door(p)
    return p


BAND, PLANK = "rust", "wood_light"


def _flat(p, colour, x, y, z0, z1, along_x):
    """A flat iron bar standing at (x, y), its broad face along X or along Y."""
    w, t = (0.028, 0.007) if along_x else (0.007, 0.028)
    p.box(colour, (x, y, (z0 + z1) / 2), (2 * w, 2 * t, z1 - z0))


def _large_floor(p):
    """An iron sill round a floor of six planks."""
    for i in range(6):
        x0 = -0.57 + 0.19 * i
        kit.block(p, PLANK if i % 2 else "wood_dark", (x0 + 0.004, -0.57, 0.02), (x0 + 0.186, 0.57, 0.11 + 0.002 * (i % 2)))
    for y in (-0.575, 0.575):
        kit.block(p, WIRE, (-0.6, y - 0.028, 0.0), (0.6, y + 0.028, 0.125))
    for x in (-0.575, 0.575):
        kit.block(p, WIRE, (x - 0.027, -0.548, 0.001), (x + 0.027, 0.548, 0.123))


def _large_walls(p):
    """Flat bars on the back and sides, and in front beside the door, riveted to three bands; corner posts and the roof."""
    for x in (-0.36, -0.12, 0.12, 0.36):
        _flat(p, WIRE, x, 0.56, 0.1, 2.06, True)
    for y in (-0.33, -0.11, 0.11, 0.33):
        for x in (-0.56, 0.56):
            _flat(p, WIRE, x, y, 0.1, 2.06, False)
    for x in (-0.445, 0.445):
        _flat(p, WIRE, x, -0.56, 0.1, 2.06, True)
    for x in (-0.56, 0.56):
        for y in (-0.56, 0.56):
            kit.chip(p, WIRE, (x - 0.035, y - 0.035, 0.1), (x + 0.035, y + 0.035, 2.14), 0.012)
            kit.turned(p, [(2.13, 0.05), (2.17, 0.035), (2.2, 0.012)], [BAND, BAND], origin=(x, y, 0), n=8)


def _large_bands(p):
    """Three bands round the cage (the front one of the lower two stops at the door posts) with their rivets."""
    for z in (0.5, 1.2, 2.04):
        kit.block(p, BAND, (-0.59, 0.555, z - 0.04), (0.59, 0.585, z + 0.04))
        for x in (-0.575, 0.575):
            kit.block(p, BAND, (x - 0.015, -0.55, z - 0.038), (x + 0.015, 0.565, z + 0.038))
        fronts = [(-0.59, 0.59)] if z > 2 else [(-0.59, -0.35), (0.35, 0.59)]
        for x0, x1 in fronts:
            kit.block(p, BAND, (x0, -0.584, z - 0.039), (x1, -0.555, z + 0.039))
        kit.bolts(p, STEEL, [(x, -0.586, z) for x in (-0.445, 0.445)], 0.022, 0.018, axis=(0, 1, 0))
        kit.bolts(p, STEEL, [(x, 0.587, z) for x in (-0.36, 0.12, -0.12, 0.36)], 0.022, 0.018, axis=(0, 1, 0))
        kit.bolts(p, STEEL, [(x, y, z) for x in (-0.592, 0.592) for y in (-0.33, 0.33)], 0.022, 0.018, axis=(1, 0, 0))
    for x in (-0.19, 0.19):
        kit.block(p, WIRE, (x - 0.025, -0.555, 2.045), (x + 0.025, 0.56, 2.075))
    for y in (-0.19, 0.19):
        kit.block(p, WIRE, (-0.555, y - 0.025, 2.055), (0.555, y + 0.025, 2.085))
    kit.torus(p, BAND, (0, 0, 2.13), 0.07, 0.018, axis=(0, 1, 0), n=12, m=5)
    kit.block(p, WIRE, (-0.04, -0.21, 2.05), (0.04, 0.21, 2.08))


HINGE_X, HINGE_Y = -0.33, -0.6
STOP = -0.5865                              # m: the face of the rim the shut door lies on


def _large_door(p):
    """The door: a frame of flat iron with three bars and two rails, a lock box with a keyhole, a pull and hinge knuckles."""
    y = -0.598
    for x in (-0.29, 0.29):
        kit.block(p, BAND, (x - 0.028, y - 0.012, 0.15), (x + 0.028, y + 0.012, 1.95))
    for z in (0.18, 1.0, 1.92):
        kit.block(p, BAND, (-0.315, y - 0.0118, z - 0.032), (0.315, y + 0.0118, z + 0.032))
    for x in (-0.16, 0.0, 0.16):
        _flat(p, WIRE, x, y, 0.19, 1.91, True)
    for z in (0.4, 1.7):
        kit.disc(p, STEEL, (HINGE_X, HINGE_Y, z), 0.019, 0.13, n=8)
    kit.block(p, WIRE, (0.13, -0.645, 0.9), (0.31, -0.6, 1.11), cut=0.02)
    keyhole = [(BLACK, [(-0.014, -0.05), (0.014, -0.05), (0.008, -0.005), (-0.008, -0.005)]), kit.dot_mark(BLACK, 0.0, 0.008, 0.019, 8)]
    kit.slab(p, LATCH, (0.215, -0.652, 1.005), (1, 0, 0), (0, 0, 1), kit.oblong(LATCH, 0, 0, 0.09, 0.14, 0.02)[1], keyhole, depth=0.012)
    kit.sweep(p, STEEL, [(0.285, -0.6, 1.3), (0.285, -0.655, 1.33), (0.285, -0.655, 1.47), (0.285, -0.6, 1.5)], 0.014, n=6)


def _large_rim(p):
    """The fixed frame of the doorway: two jambs, a head and a sill."""
    for x in (-0.33, 0.33):
        kit.block(p, BAND, (x - 0.028, STOP, 0.1), (x + 0.028, -0.557, 2.03))
    for z0, z1 in ((0.115, 0.215), (1.885, 1.965)):
        kit.block(p, BAND, (-0.31, STOP + 0.0004, z0), (0.31, -0.558, z1))


@piece("Cage02")
def large_cage():
    """Large cage, 1.20 x 1.20 x 2.20. Iron sill and plank floor to z 0.11; flat bars riveted to three bands; corner posts to 2.2; flat roof
    bars with a ring; a front door hinged on the left with a lock box."""
    p = kit.Prop("ML_Cage_02")
    _large_floor(p)
    _large_walls(p)
    _large_bands(p)
    _large_rim(p)
    kit.sweep(p, STEEL, [(HINGE_X, HINGE_Y, 0.3), (HINGE_X, HINGE_Y, 1.8)], 0.01, n=6)
    for z in (0.31, 1.79):
        kit.block(p, BAND, (-0.385, -0.607, z - 0.02), (HINGE_X + 0.006, -0.56, z + 0.02))
    with p.part("Door", pivot=(HINGE_X, HINGE_Y, 0.15), kind=HINGE, axis="z", limit=-105):
        _large_door(p)
    return p


# ---- biting plant ------------------------------------------------------------------------------------------------------------------

POT, SOIL, STALK, LEAF, HEAD, MOUTH, TOOTH = ("terracotta", "dirt", "plant_green", "leaf_dark", "corn_leaf", "berry_red",
                                              "horn_cream")


def _pot(p):
    """The clay pot with its rim and soil; a crack runs down the front face, colored in the surface, from a chip in the rim."""
    n = 10
    low = [_polar(360 * k / n + 252, 0.17, 0.0) for k in range(n)]
    high = [_polar(360 * k / n + 252, 0.225, 0.29) for k in range(n)]
    shell = nat.Shell()
    a, b = [shell.vert(v) for v in low], [shell.vert(v) for v in high]
    for k in range(1, n):
        shell.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), POT)
    shell.face(a, POT)
    shell.face(b[::-1], POT)
    shell.commit(p)
    across, up = high[1] - high[0], (high[0] + high[1]) / 2 - (low[0] + low[1]) / 2
    base = (low[0] + low[1]) / 2
    right, rise = across.normalized(), up.normalized()
    face = [(-(low[1] - low[0]).length / 2, 0.0), ((low[1] - low[0]).length / 2, 0.0), (across.length / 2, up.length),
            (-across.length / 2, up.length)]
    crack = (BLACK, [(-0.014, up.length - 0.014), (0.03, up.length - 0.014), (0.004, 0.22), (0.028, 0.18), (-0.012, 0.12),
                     (0.008, 0.06), (-0.004, 0.11), (-0.03, 0.17), (-0.01, 0.22)])
    kit.appliance_kit.painted(p, POT, face, [crack], lambda u, v: base + right * u + rise * v, right.cross(rise))
    kit.ring_solid(p, POT, (0, 0, 0), (0, 0, 1), [(0.27, 0.20), (0.27, 0.245), (0.335, 0.252), (0.335, 0.205)], n=10)
    kit.turned(p, [(0.275, 0.21), (0.315, 0.205), (0.33, 0.08)], [SOIL, SOIL], n=10)


def _leaf(p, root, tip, lift, width):
    """A broad pointed leaf from root to tip, arched `lift` high, thick along its midrib."""
    root, tip = Vector(root), Vector(tip)
    across = Vector((0, 0, 1)).cross(tip - root).normalized()
    rings = []
    for share, wide in ((0.0, 0.1), (0.25, 0.75), (0.5, 1.0), (0.75, 0.68), (1.0, 0.06)):
        mid = root.lerp(tip, share) + Vector((0, 0, lift * sin(pi * share)))
        half = across * (width / 2 * wide)
        deep = Vector((0, 0, 0.004 + 0.012 * wide))
        rings.append([mid + half + Vector((0, 0, 0.022 * wide)), mid + deep, mid - half + Vector((0, 0, 0.022 * wide)), mid - deep])
    kit.loft(p, rings, LEAF)


def _jaw(p, hinge, size, up, open_by, teeth):
    """One lobe of a trap head reaching to -Y from `hinge`, tilted `open_by` degrees away from the middle: a domed back, a flat red
    mouth and `teeth` cream spikes a side along the lip. `up` is 1 for the upper lobe, -1 for the lower."""
    length, width, height = size
    hinge = Vector(hinge)
    a = radians(open_by) * up
    ahead = Vector((0.0, -cos(a), sin(a)))
    out = Vector((0.0, sin(a), cos(a))) if up > 0 else Vector((0.0, -sin(a), -cos(a)))
    side = Vector((1.0, 0.0, 0.0))
    stations = ((0.0, 0.45, 0.18), (0.2, 0.75, 0.85), (0.42, 1.0, 1.0), (0.7, 0.92, 0.78), (0.9, 0.66, 0.46), (1.0, 0.3, 0.18))
    shell = nat.Shell()
    rows = []
    for t, wide, tall in stations:
        mid = hinge + ahead * (length * t)
        dome = [mid + side * (width / 2 * wide * cos(pi * k / 6)) + out * (height * tall * sin(pi * k / 6)) for k in range(7)]
        rows.append([shell.vert(v) for v in dome + [mid + out * (height * tall * 0.2)]])
    for a_row, b_row in zip(rows, rows[1:]):
        for k in range(8):
            colour = MOUTH if k >= 6 else HEAD
            shell.face((a_row[k], a_row[(k + 1) % 8], b_row[(k + 1) % 8], b_row[k]), colour)
    shell.face(rows[0], HEAD)
    shell.face(rows[-1][::-1], HEAD)
    shell.commit(p)
    for i in range(teeth):
        t = 0.34 + 0.62 * (i + (0.0 if up > 0 else 0.5)) / teeth
        wide = next(w0 + (w1 - w0) * (t - t0) / (t1 - t0) for (t0, w0, _), (t1, w1, _) in zip(stations, stations[1:]) if t0 <= t <= t1)
        for x in (-1, 1):
            foot = hinge + ahead * (length * t) + side * (x * width / 2 * wide * 0.9) + out * (height * 0.09)
            kit.turned(p, [(-0.008, size[0] * 0.05), (size[0] * 0.14, 0.002)], TOOTH, origin=foot, axis=-out + side * (x * 0.3), n=4)


NECK = Vector((0.0, 0.05, 0.86))


@piece("BitingPlant01")
def biting_plant():
    """Biting plant, 0.60 x 0.60 x 1.10. Cracked clay pot r 0.25 to z 0.335; a thick S-bent stem to a two-lobed toothed head 0.3 long whose
    upper jaw opens; five broad leaves; a small shut head on its own stalk."""
    p = kit.Prop("ML_BitingPlant_01")
    _pot(p)
    stem = [(0.0, 0.02, 0.3), (-0.04, 0.1, 0.46), (-0.02, 0.14, 0.62), (0.01, 0.12, 0.76), NECK]
    kit.sweep(p, STALK, stem, [0.055, 0.047, 0.043, 0.038, 0.016], n=8)
    for angle, reach, lift, high in ((200, 0.31, 0.1, 0.3), (340, 0.3, 0.12, 0.34), (265, 0.29, 0.08, 0.3), (40, 0.3, 0.15, 0.38),
                                     (135, 0.29, 0.14, 0.36)):
        _leaf(p, _polar(angle, 0.04, 0.32), _polar(angle, reach, high), lift, 0.16)
    _jaw(p, NECK, (0.33, 0.27, 0.105), -1, 16, 5)
    kit.disc(p, STALK, NECK, 0.019, 0.15, axis=(1, 0, 0), n=10)
    side = [(0.06, 0.02, 0.31), (0.18, 0.02, 0.45), (0.21, -0.02, 0.56), (0.2, -0.07, 0.6)]
    kit.sweep(p, STALK, side, [0.028, 0.022, 0.02, 0.026], n=6)
    _jaw(p, side[-1], (0.14, 0.12, 0.05), 1, 17, 3)
    _jaw(p, side[-1], (0.14, 0.12, 0.05), -1, 14, 3)
    with p.part("Jaw", pivot=tuple(NECK), kind=HINGE, axis="x", limit=-30, rest=-14):
        _jaw(p, NECK, (0.33, 0.27, 0.105), 1, 17, 5)
    p.emit("sound", "Snap", pos=tuple(NECK), event="snap", loop=False, loudness=0.3, when="trigger")
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
