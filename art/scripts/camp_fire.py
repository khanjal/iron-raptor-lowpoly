"""Campfires: stone rings (laid, burning, embers, ashes, empty), three fire lays, a tripod with a pot, a folding grill, a steel park
ring and marshmallow sticks.

Run:  blender --python art/scripts/camp_fire.py
Sizes and parts are in docs/assets/briefs/camping.md. Front is -Y, everything stands on z = 0. Stones and firewood are the nature
models' shapes; soot, char, glowing cracks and toasting are colours of faces in the surface. Flames are closed solids in the glow
swatches. Every fire carries a light and a sound marker.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camp_cook as cook
import fresh_lib as lib
import nature_lib as nat
import nature_wood as wood
from fresh_lib import Prop, block
from mathutils import Matrix, Vector

ROCK, FUR, GREY, PALE, RUST = "rock", "fur_grey", "wood_grey", "hair_grey", "rust_dark"
BARK, CUT, RING = "bark", "wood_light", "teddy"
CHAR, BURNT, SOOT, SMUDGE = "black", "rubber", "rubber", "dead_wood"
RED, AMBER, ORANGE = "glow_red", "glow_amber", "food_orange"
STONES = (ROCK, FUR, "concrete", ROCK, GREY)
STEEL, IRON, ROPE, HINGE = "metal_galv", "metal_dark", "tan", "hinge"
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


# ---- markers -----------------------------------------------------------------------------------------------------------------------

def markers(p, height, reach, loudness=0.2, working=True):
    """The light and crackle of a fire; a fire with nothing to burn has them switched off for good."""
    state = {} if working else {"working": False}
    p.emit("light", "Fire", pos=(0, 0, height), colour="flame", range=reach, intensity=1.0, flicker=True, when="on", shape="point",
           **state)
    p.emit("sound", "Crackle", pos=(0, 0, 0.1), event="fire_crackle", loop=True, loudness=loudness, when="on", **state)
    p.trait("noisy")


# ---- stones ------------------------------------------------------------------------------------------------------------------------

def _facing(shell, loop, middle):
    """The outward unit normal of a face of a convex shell."""
    pts = [shell.verts[i] for i in loop]
    normal = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector())
    if normal.dot(sum(pts, Vector()) / len(pts) - middle) < 0:
        normal = -normal
    return normal.normalized()


def _sooted(p, points, base):
    """One ring stone: sooty on the faces that look into the fire, pale on top."""
    shell = nat.shell_of(nat.weld(points, 0.032), base, flatten=7.0)
    middle = sum(shell.verts, Vector()) / len(shell.verts)
    inward = -Vector((middle.x, middle.y, 0)).normalized()
    for face in shell.faces:
        normal = _facing(shell, face[0], middle)
        heat = normal.dot(inward)
        if heat > 0.72:
            face[1] = SOOT
        elif heat > 0.4:
            face[1] = SMUDGE
        elif normal.z > 0.75:
            face[1] = PALE if base == ROCK else ROCK
    shell.commit(p)


def _placed(points, angle, radius):
    """A stone's points turned so its width runs round the ring, at `angle` on a circle of `radius`."""
    turn = Matrix.Rotation(angle + pi / 2, 3, "Z")
    spot = Vector((cos(angle) * radius, sin(angle) * radius, 0))
    return [turn @ pt + spot for pt in points]


def _touch_angle(first, second, radius):
    """The angle between two stones on the ring at which they just meet."""
    anchor = _placed(first, 0.0, radius)
    near, far = 0.0, 1.6
    for _ in range(20):
        mid = (near + far) / 2
        if nat.overlaps(anchor, _placed(second, mid, radius)):
            near = mid
        else:
            far = mid
    return near


def _stone(rng, i, seed, planes):
    """The corner points of stone `i` of a ring."""
    width = rng.uniform(0.22, 0.32) * (0.82 if i % 4 == 2 else 1.0)
    size = (width, rng.uniform(0.13, 0.18), rng.uniform(0.1, 0.17) * (1.15 if i % 5 == 0 else 1.0))
    big = [((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 1), rng.uniform(0.7, 0.85))]
    return nat.rock_points(size, seed * 31 + i, planes, depth=(0.88, 1.0), big=big, sink=0.34)


def ring_stones(p, seed, count=11, planes=12):
    """A ring of stones about 1 m across, each nestled a finger's width into the next, their feet a little into the ground."""
    rng = Random(seed)
    stones = [_stone(rng, i, seed, planes) for i in range(count)]
    radius = 0.42
    for _ in range(5):
        steps = [_touch_angle(a, b, radius) - 0.024 / radius for a, b in zip(stones, stones[1:] + stones[:1])]
        radius *= sum(steps) / (2 * pi)
    steps = [_touch_angle(a, b, radius) - 0.024 / radius for a, b in zip(stones, stones[1:] + stones[:1])]
    spare = (2 * pi - sum(steps)) / max(1, count)
    angle = rng.uniform(0, 1)
    for i, (points, step) in enumerate(zip(stones, steps)):
        _sooted(p, _placed(points, angle, radius), STONES[i % len(STONES)])
        angle += step + spare


def lump(p, centre, size, seed, colour, sides=6, hot=None):
    """A small broken lump (charcoal, tinder) with its foot at `centre`: an uneven slice under a broken top. `hot` is (colour,
    how many faces glow, whether the top is one of them)."""
    rng = Random(seed)
    shape = nat.outline(sides, rng, 0.22)
    x, y, z = centre
    rings = [nat.ring(shape, z + size[2] * rise, size[0] / 2 * wide, size[1] / 2 * wide, (x, y))
             for rise, wide in ((0.0, 1.0), (1.0, 0.6))]
    for pt in rings[-1]:
        pt.z += rng.uniform(-0.25, 0.25) * size[2]
    shell = nat.Shell().loft(rings, colour)
    if hot:
        glow, count, top = hot
        faces = [sides + 1] if top else []
        faces += rng.sample(range(sides), count - len(faces))
        for index in faces:
            shell.faces[index][1] = glow
    shell.commit(p)


# ---- firewood ----------------------------------------------------------------------------------------------------------------------

def stick(p, a, b, radius, seed, colour=None, ends=(BARK, CUT), n=8, pieces=2):
    """A round of firewood from a to b, its sawn ends ringed, resting flat where it meets the floor."""
    a, b = Vector(a), Vector(b)
    rng = Random(seed)
    path = [a.lerp(b, i / max(1, pieces)) + Vector((0, 0, 0 if i in (0, pieces) else rng.uniform(-0.15, 0.15) * radius))
            for i in range(pieces + 1)]
    radii = [radius * (1 - 0.08 * i / max(1, pieces)) for i in range(pieces + 1)]
    rings = wood.grounded(wood.wood_rings(path, radii, n, seed, rough=0.06, phase=pi / max(1, n)))
    shade = colour or wood.strips(n, 2, seed)
    shell = nat.Shell().loft(rings, shade, caps=(ends[0], ends[0]))
    last = len(shell.faces) - 2
    for face in (last, last + 1):
        wood.growth_rings(shell, face, ((ends[0], 0.82, n), (ends[1], 0.5, 5)), RING if ends[1] == CUT else ends[1])
    shell.commit(p)


def teepee(p, count, foot, height, radius, seed, turn=0.0, colour=None):
    """Sticks leaning on each other at the top: their upper ends meet side by side on a small circle."""
    rng = Random(seed)
    crown = radius / sin(pi / max(1, count)) * 0.74
    for k in range(count):
        a = 2 * pi * k / max(1, count) + turn
        high = height + rng.uniform(-0.7, 0.7) * radius
        low = Vector((cos(a) * foot, sin(a) * foot, radius * 0.1))
        top = Vector((cos(a) * crown, sin(a) * crown, high))
        stick(p, low, top, radius, seed + k, colour=colour, n=7)


# for the small laid fires, where yellow tinder reads as a flame
BROWN_TINDER = ("fabric_brown", ("fabric_brown", "bark"))


def tinder(p, z, spread, seed, colour="straw", blades=("straw", "hay")):
    """A nest of dry grass and shavings in the middle."""
    lump(p, (0, 0, z), (spread, spread * 0.9, spread * 0.55), seed, colour, sides=8)
    rng = Random(seed + 1)
    for k in range(6):
        a = 2 * pi * k / 6 + rng.uniform(-0.3, 0.3)
        start = Vector((cos(a) * spread * 0.08, sin(a) * spread * 0.08, z + spread * 0.18))
        end = Vector((cos(a) * spread * 0.68, sin(a) * spread * 0.68, z + 0.006))
        cook.tube(p, blades[k % 2], [start, end], (0.008, 0.003), n=4)


def _glows(segment, k, rng):
    """Whether a face of a burning log is a glowing crack: the crack ring or a narrow face, here and there."""
    if segment == 1:
        return rng.random() < 0.55
    return segment < 4 and k % 3 == 0 and rng.random() < 0.65


def _black_colour(segment, k, glowing):
    """The colour of a face that does not glow."""
    if not glowing and segment == 1:
        return "grey_suit"
    return CHAR if (segment + k // 3) % 3 else BURNT


def _char_colour(angles, rng, glowing, outer_bark):
    """The colour of face k of a charred log's segment; `angles` are its corners, so only faces that look up glow."""
    def colour(segment, k):
        if segment == 4 and outer_bark:
            return BARK if k % 3 else "log"
        if glowing and sin(angles[k] + radians(12)) > -0.35 and _glows(segment, k, rng):
            return AMBER if rng.random() < 0.35 else RED
        return _black_colour(segment, k, glowing)
    return colour


def charred(p, inner, outer, radius, seed, glowing=True, outer_bark=True):
    """A half-burnt log from its inner end to its outer: black and checked toward the fire, the cracks glowing, bark at the far end."""
    inner, outer = Vector(inner), Vector(outer)
    rng = Random(seed)
    way = (outer - inner).normalized()
    side = UP.cross(way).normalized()
    over = way.cross(side)
    # nine corners, every third face a narrow crack; two rings close together make a crack round the log
    angles = []
    for k in range(3):
        start = 2 * pi * k / 3 + rng.uniform(-0.12, 0.12)
        angles += [start, start + radians(12), start + radians(66)]
    stations = (0.0, 0.3, 0.355, 0.54, 0.72, 1.0)
    def ring(i, t):
        swell = radius * (1 + rng.uniform(-0.07, 0.07)) * (0.82 if i == 0 else 1.0)
        centre = inner.lerp(outer, t)
        jag = 0.0 if i in (0, len(stations) - 1) else 0.004
        return [centre + (side * cos(a) + over * sin(a)) * swell + way * rng.uniform(-jag, jag) for a in angles]

    rings = [ring(i, t) for i, t in enumerate(stations)]
    wood.grounded(rings)

    shell = nat.Shell().loft(rings, _char_colour(angles, rng, glowing, outer_bark), caps=(CHAR, BARK if outer_bark else CHAR))
    last = len(shell.faces) - 2
    wood.growth_rings(shell, last, ((CHAR, 0.7, 6),), AMBER if glowing else "grey_suit")
    if outer_bark:
        wood.growth_rings(shell, last + 1, ((BARK, 0.82, 9), (CUT, 0.5, 5)), RING)
    shell.commit(p)


def heap(p, stations, seed, bands, n=13, rough=0.14):
    """A low irregular mound of embers or ash from (z, radius) rings. `bands` has the colours of each ring of faces, from the skirt
    in; a patch takes two faces side by side, so it reads as a shape and not as speckle."""
    rng = Random(seed)
    shape = nat.outline(n, rng, rough)
    def ring(i, z, r):
        lift = 0.0 if i == 0 else 0.22 * z
        return [Vector((u * r * (1 + rng.uniform(-0.09, 0.09)), v * r * (1 + rng.uniform(-0.09, 0.09)),
                        z + rng.uniform(-lift, lift))) for u, v in shape]

    rings = [ring(i, z, r) for i, (z, r) in enumerate(stations)]
    picks = {}
    for s, band in enumerate(bands):
        start = rng.randrange(n)
        for k in range(0, n, 2):
            colour = rng.choice(band)
            picks[(s, (start + k) % max(1, n))] = picks[(s, (start + k + 1) % max(1, n))] = colour
    nat.Shell().loft(rings, lambda s, k: picks[(s, k)], caps=(bands[0][0], bands[-1][0])).commit(p)


# ---- flames ------------------------------------------------------------------------------------------------------------------------

# (share of the height, share of the half width): a narrow foot, widest a quarter of the way up, drawn out to a tip
FLAME = ((0.0, 0.34), (0.12, 0.78), (0.28, 1.0), (0.46, 0.8), (0.63, 0.52), (0.79, 0.29), (0.91, 0.12))
# the first segment that is orange and the first that is red, by where the tongue stands
HEAT = {"core": (4, 6), "mid": (3, 5), "outer": (2, 3)}


def _flame_colour(heat, segment, k):
    """Yellow low down, orange in the middle, red at the tip; every other face changes one segment early, so no band runs round."""
    orange, red = HEAT[heat]
    level = segment + k % 2
    if level < orange:
        return AMBER
    return ORANGE if level < red else RED


def tongue(p, base, height, radius, lean, bend, twist, heat, n=5):
    """One tongue of flame: a twisted drop that leans as it climbs and whose tip turns aside."""
    base, lean, bend = Vector(base), Vector((lean[0], lean[1], 0)), Vector((bend[0], bend[1], 0))
    shell = nat.Shell()
    rows = []
    for t, wide in FLAME:
        centre = base + UP * height * t + lean * t + bend * t ** 3
        turns = [2 * pi * k / max(1, n) + radians(twist) * t for k in range(n)]
        rows += [[shell.vert(centre + Vector((cos(a) * radius * wide, sin(a) * radius * wide, 0))) for a in turns]]
    tip = shell.vert(base + UP * height + lean + bend)
    for segment, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            shell.face((a[k], a[(k + 1) % max(1, n)], b[(k + 1) % max(1, n)], b[k]), _flame_colour(heat, segment, k))
    for k in range(n):
        shell.face((rows[-1][k], rows[-1][(k + 1) % max(1, n)], tip), _flame_colour(heat, len(rows), k))
    shell.face(rows[0][::-1], AMBER)
    shell.commit(p)


# x, y, height, half width, lean, bend of the tip, twist, heat, sides
FLAMES = (
    (0.005, 0.005, 0.5, 0.105, (0.05, 0.0), (0.09, 0.015), 110, "core", 5),
    (-0.045, 0.028, 0.41, 0.092, (0.03, 0.01), (-0.08, 0.035), -90, "core", 5),
    (0.042, 0.03, 0.35, 0.084, (0.05, 0.01), (0.07, -0.05), 85, "mid", 5),
    (0.0, -0.042, 0.29, 0.085, (0.03, -0.015), (-0.065, -0.035), 110, "core", 5),
    (-0.062, -0.022, 0.24, 0.058, (-0.02, -0.01), (-0.05, 0.005), -80, "mid", 5),
    (0.068, -0.032, 0.21, 0.054, (0.025, -0.01), (0.048, -0.012), 90, "mid", 5),
    (-0.015, 0.082, 0.23, 0.052, (0.01, 0.025), (-0.035, 0.04), -100, "outer", 4),
    (-0.07, -0.085, 0.16, 0.036, (-0.03, -0.025), (0.02, -0.035), 90, "outer", 4),
    (0.09, 0.075, 0.12, 0.032, (0.03, 0.02), (0.03, -0.01), -90, "outer", 3),
)


# ---- the rings ---------------------------------------------------------------------------------------------------------------------

@piece("FireRing01")
def ring_laid():
    """A stone ring with a fire laid ready: tinder under a small teepee of split sticks."""
    p = Prop("CP_FireRing_01")
    ring_stones(p, 3)
    tinder(p, 0.0, 0.16, 41, *BROWN_TINDER)
    teepee(p, 7, 0.22, 0.3, 0.022, 400, turn=0.3)
    markers(p, 0.3, 6, working=True)
    return p


def _cabin_logs(p, seed):
    """Four logs crossed in a square: two on the ground front to back, two across on top of them."""
    r, at, half = 0.043, 0.13, 0.245
    low = r * 0.92
    high = low + 2 * r - 0.007
    def shade(segment, k):
        if segment != 1 and (k + segment) % 3:
            return BARK
        return "dark_brown" if segment != 1 or k == 2 else (CHAR, BURNT)[k % 3 == 0]
    for i, x in enumerate((-at, at)):
        lean = 0.012 if i else -0.012
        stick(p, (x, -half, low), (x + lean, half, low), r, seed + i, colour=shade, ends=(CHAR, CUT), n=7, pieces=3)
    for i, y in enumerate((-at, at)):
        lean = 0.01 if i else -0.01
        stick(p, (-half, y + lean, high), (half, y, high), r * 0.95, seed + 7 + i, colour=shade, ends=(CHAR, CUT), n=7, pieces=3)


@piece("FireRing02")
def ring_burning():
    """A burning campfire: flames rising from a glowing bed between four crossed logs, inside a stone ring."""
    p = Prop("CP_FireRing_02")
    ring_stones(p, 5, planes=10)
    heap(p, ((0.0, 0.26), (0.016, 0.2), (0.026, 0.09)), 52, ((BURNT, CHAR, SMUDGE), (CHAR, BURNT)))
    _cabin_logs(p, 420)
    spots = ((0.0, -0.2), (-0.2, 0.03), (-0.19, -0.06), (0.2, 0.02), (0.05, 0.19), (-0.06, 0.18), (0.03, -0.07))
    for k, (x, y) in enumerate(spots):
        lump(p, (x, y, 0.008), (0.062 - 0.002 * k, 0.05, 0.036), 425 + k, CHAR, sides=5,
             hot=(AMBER if k % 4 == 0 else RED, 1 + k % 2, k % 3 == 0))
    for x, y, height, radius, lean, bend, twist, heat, sides in FLAMES:
        tongue(p, (x, y, 0.018), height, radius, lean, bend, twist, heat, n=sides)
    markers(p, 0.3, 8, loudness=0.3)
    return p


EMBER_MOUND = ((0.0, 0.3), (0.022, 0.24), (0.052, 0.15), (0.075, 0.05))


def _mound_height(reach):
    """The height of the ember mound at `reach` from its middle."""
    for (z0, outer), (z1, inner) in zip(EMBER_MOUND, EMBER_MOUND[1:]):
        if reach >= inner:
            return z0 + (z1 - z0) * min(1.0, (outer - reach) / (outer - inner))
    return EMBER_MOUND[-1][0]


def ember_lumps(p, count, spread, seed):
    """Coals heaped over the mound, each with a glowing face or two, the middle ones the brightest."""
    rng = Random(seed)
    for i in range(count):
        reach = spread * ((i + 0.5) / max(1, count)) ** 0.5 * rng.uniform(0.88, 1.12)
        a = i * 2.39996 + rng.uniform(-0.35, 0.35)
        size = rng.uniform(0.06, 0.08) * (1.08 if reach < 0.1 else 1.0)
        dims = (size, size * rng.uniform(0.7, 0.95), size * rng.uniform(0.55, 0.8))
        z = _mound_height(reach) - 0.014
        if reach < 0.09:
            hot = (AMBER, 3, True)
        elif reach < 0.17:
            hot = (RED if i % 3 else AMBER, 1 + i % 2, i % 2 == 0)
        else:
            hot = (RED, 1, False)
        lump(p, (cos(a) * reach, sin(a) * reach, z), dims, seed + 1 + i, CHAR if i % 3 else BURNT, sides=5 if reach < 0.09 else 4, hot=hot)


@piece("FireRing03")
def ring_embers():
    """A fire burnt down: a low heap of glowing coals in grey ash, the ends of a few logs lying where they fell."""
    p = Prop("CP_FireRing_03")
    ring_stones(p, 7, planes=11)
    heap(p, EMBER_MOUND, 71, ((FUR, GREY), (PALE, FUR), (SMUDGE, FUR)))
    ember_lumps(p, 34, 0.215, 440)
    stubs = (((-0.035, 0.125), (-0.27, 0.07)), ((0.085, -0.075), (0.235, -0.17)), ((-0.04, -0.13), (-0.14, -0.245)))
    for k, (inner, outer) in enumerate(stubs):
        charred(p, (inner[0], inner[1], 0.095 - 0.008 * k), (outer[0], outer[1], 0.042), 0.037 - 0.002 * k, 430 + k,
                outer_bark=k != 1)
    markers(p, 0.12, 3, loudness=0.1)
    return p


@piece("FireRing04")
def ring_cold():
    """A dead fire: a low mound of grey ash with charred stubs in it."""
    p = Prop("CP_FireRing_04")
    ring_stones(p, 9)
    heap(p, ((0.0, 0.29), (0.022, 0.24), (0.055, 0.15), (0.078, 0.07), (0.086, 0.02)), 91,
         ((FUR, GREY), (PALE, PALE, FUR), (PALE,), (FUR, PALE)), rough=0.2)
    for k, (turn, start, reach) in enumerate(((25, 0.1, 0.29), (118, 0.13, 0.3), (205, 0.09, 0.27), (310, 0.12, 0.31))):
        way = Vector((cos(radians(turn)), sin(radians(turn)), 0))
        charred(p, way * start + UP * 0.062, way * reach + UP * 0.031, 0.034, 450 + k, glowing=False, outer_bark=k % 2 == 0)
    spots = ((0.02, 0.05, 0.062), (-0.05, -0.1, 0.044), (0.09, -0.06, 0.046), (-0.13, 0.04, 0.038), (0.14, 0.11, 0.026),
             (-0.04, 0.17, 0.028), (0.02, -0.19, 0.022), (-0.18, -0.1, 0.012))
    for k, (x, y, z) in enumerate(spots):
        lump(p, (x, y, z), (0.052 - 0.003 * k, 0.04, 0.028), 460 + k, (CHAR, BURNT, GREY)[k % 3])
    markers(p, 0.1, 2, loudness=0.0, working=False)
    return p


@piece("FireRing05")
def ring_empty():
    """A ring of blackened stones, swept out."""
    p = Prop("CP_FireRing_05")
    ring_stones(p, 11, count=12, planes=20)
    markers(p, 0.1, 4, working=False)
    return p


# ---- fire lays ---------------------------------------------------------------------------------------------------------------------

@piece("FireLay01")
def lay_teepee():
    """A teepee lay: tinder, a small cone of twigs and a larger one of split wood round it."""
    p = Prop("CP_FireLay_01")
    tinder(p, 0.0, 0.14, 61, *BROWN_TINDER)
    teepee(p, 5, 0.14, 0.27, 0.01, 470, turn=0.55, colour="log")
    teepee(p, 8, 0.29, 0.46, 0.028, 480, turn=0.15)
    markers(p, 0.3, 6)
    return p


@piece("FireLay02")
def lay_cabin():
    """A log cabin lay: four courses of sticks crossed in a square round a small teepee of kindling."""
    p = Prop("CP_FireLay_02")
    tinder(p, 0.0, 0.12, 62)
    teepee(p, 6, 0.11, 0.2, 0.009, 490, colour="log")
    r, half = 0.033, 0.27
    rng = Random(63)
    for course in range(4):
        at = 0.2 - course * 0.014
        z = r * 0.92 + course * (2 * r - 0.009)
        for i, side in enumerate((-1, 1)):
            a, b = rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012)
            ends = ((side * at + a, -half, z), (side * at + b, half, z))
            if course % 2:
                ends = ((-half, side * at + a, z), (half, side * at + b, z))
            stick(p, ends[0], ends[1], r, 500 + course * 2 + i)
    markers(p, 0.26, 6)
    return p


@piece("FireLay03")
def lay_star():
    """A star lay: six logs pushed in toward a small cone of kindling."""
    p = Prop("CP_FireLay_03")
    tinder(p, 0.0, 0.12, 64)
    teepee(p, 6, 0.09, 0.2, 0.01, 510, colour="log")
    r = 0.05
    for k in range(6):
        a = radians(60 * k + 12)
        way = Vector((cos(a), sin(a), 0))
        stick(p, way * 0.093 + UP * r * 0.92, way * (0.62 + 0.03 * (k % 3)) + UP * r * 0.92, r, 520 + k, ends=(BARK, CUT))
    markers(p, 0.25, 6)
    return p


# ---- tripod ------------------------------------------------------------------------------------------------------------------------

def _closest(p0, p1, q0, q1, steps=200):
    """The distance between two segments, close enough for poles."""
    way = q1 - q0
    best = 9.0
    for i in range(steps + 1):
        pt = p0.lerp(p1, i / max(1, steps))
        t = max(0.0, min(1.0, (pt - q0).dot(way) / way.length_squared))
        best = min(best, (pt - q0 - way * t).length)
    return best


def tripod_poles(foot, lash, radius, extra=0.16):
    """The axes of three poles that cross at height `lash`, passing each other side by side, just touching."""
    def axes(offset):
        def pole(a):
            low = Vector((cos(a) * foot, sin(a) * foot, 0))
            cross = Vector((cos(a + pi / 2) * offset, sin(a + pi / 2) * offset, lash))
            return low, low.lerp(cross, 1 + extra)

        return [pole(radians(90 + 120 * k)) for k in range(3)]
    near, far = 0.0, 0.15
    for _ in range(30):
        mid = (near + far) / 2
        first, second = axes(mid)[:2]
        if _closest(*first, *second) < 2 * radius - 0.002:
            near = mid
        else:
            far = mid
    return axes(far)


def _at_height(axis, z):
    low, high = axis
    return low.lerp(high, z / high.z)


def _hull_2d(points):
    """The convex outline of points in the (x, y) plane, counter-clockwise."""
    points = sorted(set(points))

    def half(pts):
        out = []
        for pt in pts:
            while len(out) > 1 and ((out[-1][0] - out[-2][0]) * (pt[1] - out[-2][1])
                                    - (out[-1][1] - out[-2][1]) * (pt[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(pt)
        return out[:-1]
    return half(points) + half(points[::-1])


def _lashing(p, axes, z, pole, rope):
    """One turn of rope round the three poles at height z; returns its path."""
    reach = pole + rope - 0.004
    points = []
    for axis in axes:
        c = _at_height(axis, z)
        points += [(c.x + cos(2 * pi * i / 6) * reach, c.y + sin(2 * pi * i / 6) * reach) for i in range(6)]
    path = [Vector((x, y, z)) for x, y in _hull_2d(points)]
    sides = [(path[(i + 1) % len(path)] - path[i - 1]).normalized().cross(UP) for i in range(len(path))]
    rings = [[pt + (side * cos(pi * k / 2) + UP * sin(pi * k / 2)) * rope for k in range(4)] for pt, side in zip(path, sides)]
    cook.looped(p, ROPE, rings)
    return path


@piece("FireTripod01")
def tripod():
    """Three poles lashed together with a chain and a black pot hanging free over the middle."""
    p = Prop("CP_FireTripod_01")
    pole, lash, rope = 0.02, 1.2, 0.009
    axes = tripod_poles(0.52, lash, pole)
    for k, (low, high) in enumerate(axes):
        path = [low, low.lerp(high, 0.5), high]
        rings = wood.grounded(wood.wood_rings(path, (pole * 1.08, pole, pole * 0.92), 7, 530 + k, rough=0.04))
        for corner in rings[0]:
            corner.z = 0.0
        shell = nat.Shell().loft(rings, "log", caps=("log", CUT))
        shell.commit(p)
    turns = [_lashing(p, axes, lash + dz, pole, rope) for dz in (-0.016, 0.0, 0.016)]
    under = turns[0]
    left = min(under, key=lambda v: v.x)
    right = max(under, key=lambda v: v.x)
    hang = Vector((0, 0, lash - 0.065))
    cook.tube(p, ROPE, [left, left.lerp(hang, 0.6) + Vector((0, 0, -0.008)), hang, right.lerp(hang, 0.6) + Vector((0, 0, -0.008)), right],
              0.006, n=5)
    big, small, stretch, step = 0.016, 0.0038, 1.65, 0.047
    first = hang.z - big * stretch - 0.007
    links = 9
    for i in range(links):
        across = (1, 0, 0) if i % 2 else (0, 1, 0)
        cook.torus(p, IRON, (0, 0, first - step * i), big, small, n=8, m=4, across=(0, 0, 1), along=across, stretch=stretch)
    grip = first - step * (links - 1) - big * stretch + 0.0065
    radius, height, rise = 0.125, 0.15, 0.15
    base = grip - rise - (height - 0.028)
    profile = [(base, radius * 0.72), (base + 0.012, radius * 0.9), (base + 0.05, radius), (base + height - 0.02, radius * 0.97),
               (base + height - 0.006, radius + 0.006), (base + height, radius + 0.004), (base + height, radius - 0.009),
               (base + 0.02, radius - 0.016)]
    cook.turned(p, profile, [CHAR, CHAR, IRON, CHAR, IRON, IRON, BURNT], n=16, caps=(CHAR, BURNT))
    cook.ears(p, IRON, radius - 0.004, base + height - 0.028)
    cook.bail(p, radius - 0.003, base + height - 0.028, rise, steps=10)
    return p


# ---- grill and park ring -----------------------------------------------------------------------------------------------------------

def _rect_frame(p, colour, hx, y0, y1, z, radius, n=8):
    """A mitred rectangle of round bar."""
    corners = [(Vector((x, y, z)), Vector((1 if x > 0 else -1, 1 if y == y1 else -1, 0)) * radius)
               for x, y in ((-hx, y0), (hx, y0), (hx, y1), (-hx, y1))]
    rings = [[at + out * cos(2 * pi * k / max(1, n)) + UP * sin(2 * pi * k / max(1, n)) * radius for k in range(n)] for at, out in corners]
    cook.looped(p, colour, rings)


@piece("FireGrate01")
def grill():
    """A folding camp grill: a framed wire grate on two U-shaped legs that fold in under it."""
    p = Prop("CP_FireGrate_01")
    hx, hy, z = 0.3, 0.19, 0.23
    _rect_frame(p, IRON, hx, -hy, hy, z, 0.009)
    for i in range(13):
        x = -0.252 + 0.042 * i
        cook.tube(p, STEEL, [(x, -hy, z + 0.003), (x, hy, z + 0.003)], 0.0042, n=6)
    for side, name in ((-1, "LegLeft"), (1, "LegRight")):
        x, top = side * 0.278, z - 0.0125
        for y in (-hy, hy):
            block(p, IRON, (x - 0.011, y - 0.007, top - 0.009), (x + 0.011, y + 0.007, z - 0.004), cut=0.002)
        with p.part(name, pivot=(x, 0, top), kind=HINGE, axis="y", limit=90 * side):
            cook.tube(p, IRON, [(x, -hy, top), (x, hy, top)], 0.0058, n=8)
            for y in (-0.165, 0.165):
                cook.tube(p, IRON, [(x, y, top), (x, y, 0.008)], 0.0065, n=8)
                block(p, IRON, (x - 0.012, y - 0.012, 0.0), (x + 0.012, y + 0.012, 0.01), cut=0.003)
            cook.tube(p, IRON, [(x, -0.165, 0.055), (x, 0.165, 0.055)], 0.0048, n=6)
    return p


def _pit_wall(p, inner, outer, top, n=20):
    """The steel ring of a park fire pit: a wall with a rolled lip and dark draught slots near the foot."""
    profile = ((outer, 0.0), (outer, 0.07), (outer, 0.14), (outer, top - 0.014), (outer + 0.014, top - 0.01),
               (outer + 0.014, top), (inner, top), (inner, 0.0))
    shell = nat.Shell()
    rows = [[shell.vert((r * cos(2 * pi * k / max(1, n)), r * sin(2 * pi * k / max(1, n)), z)) for k in range(n)] for r, z in profile]
    colours = (IRON, IRON, IRON, RUST, RUST, RUST, CHAR, IRON)
    slots = []
    for s, (a, b) in enumerate(zip(rows, rows[1:] + rows[:1])):
        for k in range(n):
            face = shell.face((a[k], a[(k + 1) % max(1, n)], b[(k + 1) % max(1, n)], b[k]), colours[s])
            if s == 1 and k % 4 == 1:
                slots.append(face)
    for face in slots:
        shell.split_face(face, 0.55, CHAR)
    shell.commit(p)


def _pit_ash(p, radius, seed, n=20):
    """Ash filling the park ring: its skirt follows the wall's own sides, a little into them; the middle is heaped."""
    rng = Random(seed)
    def heaped(z, r):
        ring = [Vector((pt.x, pt.y, z + rng.uniform(-0.008, 0.008))) for pt in cook.circle(n, r, 0.0)]
        for pt in ring:
            pt.x *= 1 + rng.uniform(-0.12, 0.12)
            pt.y *= 1 + rng.uniform(-0.12, 0.12)
        return ring

    rings = [cook.circle(n, radius, 0.0), cook.circle(n, radius, 0.018)]
    rings += [heaped(z, r) for z, r in ((0.033, 0.28), (0.056, 0.12))]
    bands = ((FUR, GREY), (FUR, GREY), (PALE, FUR))
    picks = {(seg, k): rng.choice(band) for seg, band in enumerate(bands) for k in range(0, n, 2)}
    nat.Shell().loft(rings, lambda seg, k: picks[(seg, k - k % 2)], caps=(FUR, FUR)).commit(p)


@piece("FirePit01")
def park_ring():
    """A steel park fire ring on anchor tabs, ash and charcoal inside, its cooking grate on a post so it swings off the fire."""
    p = Prop("CP_FirePit_01")
    inner, outer, top = 0.42, 0.435, 0.29
    _pit_wall(p, inner, outer, top)
    for k in range(4):
        turn = Matrix.Rotation(radians(45 + 90 * k), 3, "Z")
        pts = ((outer - 0.006, -0.04), (outer + 0.06, -0.035), (outer + 0.06, 0.035), (outer - 0.006, 0.04))
        rings = [[turn @ Vector((x, y, z)) for x, y in pts] for z in (0.0, 0.012)]
        nat.Shell().loft(rings, IRON).commit(p)
        bolt = turn @ Vector((outer + 0.035, 0, 0))
        cook.turned(p, [(0.01, 0.012), (0.022, 0.01)], STEEL, n=8, centre=(bolt.x, bolt.y))
    _pit_ash(p, inner + 0.006, 95)
    for k, (x, y, z) in enumerate(((0.0, 0.0, 0.045), (0.12, -0.1, 0.03), (-0.14, -0.05, 0.03), (-0.04, 0.14, 0.033),
                                   (0.16, 0.1, 0.028))):
        lump(p, (x, y, z), (0.08, 0.06, 0.045), 540 + k, CHAR if k % 2 else BURNT)
    post_y, post, level = outer + 0.04, 0.018, top + 0.04
    cook.turned(p, [(0.0, post), (level - 0.016, post), (level - 0.016, 0.028), (level - 0.009, 0.028), (level - 0.009, post),
                    (level + 0.04, post), (level + 0.05, 0.01)], IRON, n=10, centre=(0.0, post_y))
    for z in (0.06, 0.22):
        block(p, IRON, (-0.022, outer - 0.006, z), (0.022, post_y - 0.008, z + 0.03), cut=0.004)
    with p.part("Grate", pivot=(0.0, post_y, level), kind=HINGE, axis="z", limit=110):
        cook.pipe(p, IRON, [(0.0, post_y, level - 0.0092), (0.0, post_y, level + 0.022)], 0.03, post - 0.0008, n=10)
        hx, y0, y1 = 0.27, -0.12, 0.35
        _rect_frame(p, IRON, hx, y0, y1, level, 0.011)
        cook.tube(p, IRON, [(0.0, y1, level), (0.0, post_y - 0.0282, level)], 0.012, n=8)
        for i in range(9):
            x = -0.216 + 0.054 * i
            cook.tube(p, STEEL, [(x, y0, level + 0.004), (x, y1, level + 0.004)], 0.006, n=6)
        cook.tube(p, STEEL, [(-0.05, y0, level), (-0.04, y0 - 0.075, level), (0.04, y0 - 0.075, level), (0.05, y0, level)], 0.007, n=6)
    markers(p, 0.2, 5, working=True)
    return p


# ---- marshmallow sticks ------------------------------------------------------------------------------------------------------------

def _marshmallow(p, at, way, colour, seed):
    """A marshmallow spitted at `at` along `way`: a short fat cylinder with rounded ends; `colour` is a name or (segment, k)."""
    at, way = Vector(at), Vector(way).normalized()
    path = [at + way * d for d in (-0.024, -0.018, -0.007, 0.007, 0.018, 0.024)]
    rng = Random(seed)
    radii = [r * (1 + rng.uniform(-0.03, 0.03)) for r in (0.014, 0.0205, 0.022, 0.022, 0.0205, 0.014)]
    shell = nat.Shell().loft(cook.rings_along(path, radii, 12), colour,
                             caps=(colour(0, 0), colour(4, 0)) if callable(colour) else None)
    shell.commit(p)


@piece("MarshmallowStick01")
def marshmallow_sticks():
    """A pair of peeled green sticks lying side by side, one marshmallow still white and one toasted."""
    p = Prop("CP_MarshmallowStick_01")
    r = 0.022

    def toasted(segment, k):
        if k in (2, 3, 4) and segment in (1, 2, 3):
            return "dark_brown" if (segment + k) % 3 == 0 else "crust"
        if (segment * 5 + k * 3) % 4:
            return "crust"
        return "food_orange" if segment in (0, 4) else "dough"

    for k, (y, lean, colour) in enumerate(((-0.055, 0.02, "enamel_white"), (0.055, -0.025, toasted))):
        butt = Vector((-0.42, y, 0.01))
        bend = Vector((-0.12, y + lean, 0.008))
        neck = Vector((0.2, y - lean * 0.4, 0.012))
        seat = Vector((0.34, y, r))
        tip = seat + (seat - neck).normalized() * 0.042
        cook.tube(p, "log", [butt, bend, neck, seat, tip], (0.009, 0.008, 0.0062, 0.0048, 0.0018), n=7, caps=(CUT, CUT))
        cook.tube(p, "log", [bend, bend + Vector((0.035, 0.022 if k else -0.022, 0.0))], (0.0055, 0.004), n=6, caps=("log", CUT))
        cook.tube(p, CUT, [butt + Vector((0.004, 0, 0)), butt.lerp(bend, 0.3)], 0.0103, n=7)
        _marshmallow(p, seat, seat - neck, colour, 550 + k)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
