"""Sports equipment drawn again from scratch (the balls are another file's work): puck, base, home plate, bats, glove, cone, dumbbell,
frisbee, golf clubs, helmet, hockey stick, skateboard and tennis racket.

Run through tools/build_site_assets.py, group "fresh_sports".
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Vector, Prop, block, chamfered, common, frame, lathe, prism, skin, sweep, tube

WOOD = "wood_light"
STEEL = "metal_galv"
IRON = "metal_dark"
BLACK = "black"
WHITE = "label_white"
BLUE = "truck_blue"
LEATHER = "leather_brown"
SUEDE = "fabric_brown"
ORANGE = "basket_orange"
RED = "cloth_red"

PIECES, piece = lib.registry()


@piece("HockeyPuck")
def hockey_puck():
    p = Prop("GS_HockeyPuck_01")
    lathe(p, BLACK, [(0.0, 0.0345), (0.003, 0.038), (0.0075, 0.038), (0.009, 0.0362), (0.0115, 0.038), (0.014, 0.0362), (0.0165, 0.038),
                     (0.022, 0.038), (0.0254, 0.0345)], n=18)
    return p


@piece("BaseballBase")
def baseball_base():
    """A padded base: a soft square with sloping sides and a stitched top panel."""
    p = Prop("GS_BaseballBase_01")
    prism(p, WHITE, chamfered(0, 0, 0.19, 0.19, 0.025), 0.0, 0.032, bevel=0.006)
    ring = lambda half, cut, z: [(u, v, z) for u, v in chamfered(0, 0, half, half, cut)]
    skin(p, WHITE, [ring(0.175, 0.03, 0.028), ring(0.166, 0.034, 0.066), ring(0.14, 0.04, 0.08)])
    frame(p, WHITE, chamfered(0, 0, 0.125, 0.125, 0.035), chamfered(0, 0, 0.11, 0.11, 0.03), 0.078, 0.0815, bevel=0.001)
    return p


@piece("HomePlate")
def home_plate():
    """The five-sided plate with a wide bevelled edge and a flat white face."""
    p = Prop("GS_HomePlate_01")
    pts = [(-0.216, -0.216), (0.216, -0.216), (0.216, 0.0), (0.0, 0.216), (-0.216, 0.0)]
    skin(p, WHITE, [[(x * s, y * s, z) for x, y in pts] for s, z in ((1.0, 0.0), (1.0, 0.008), (0.9, 0.025))])
    return p


BAT = [(-0.43, 0.022), (-0.422, 0.028), (-0.404, 0.026), (-0.388, 0.0135), (-0.14, 0.0135), (0.06, 0.022), (0.2, 0.031), (0.4, 0.033),
       (0.424, 0.029), (0.43, 0.018)]


def option(p, group, choice, default, order, build):
    """Add one choice of an option group as its own mesh (the viewer shows one at a time): build(p) draws it."""
    role = f"{group}{choice}"
    with p.part(role, kind="option", limit=0):
        build(p)
    p.choices[role] = (group, choice, default, order)


class Chooser(Prop):
    """A prop with option groups: the meshes made by `option` are tagged for common.option_groups and are not moving parts."""

    def __init__(self, name):
        super().__init__(name)
        self.choices = {}

    def finish(self, collection_name=None):
        obj, coll = super().finish(collection_name)
        for o in coll.all_objects:
            tag = self.choices.get(common.plain(o.name))
            if tag:
                o["option_group"], o["option"], o["option_default"], o["option_order"] = tag
        entry = lib.props_lib.INTERACTIONS.get(self.name, {})
        for role in self.choices:
            entry.get("parts", {}).pop(role, None)
        if not any(entry.get(k) for k in ("parts", "slots", "emitters", "traits")):
            lib.props_lib.INTERACTIONS.pop(self.name, None)
        return obj, coll


@piece("BaseballBat")
def baseball_bat():
    """A bat lying along X: flared knob, taped handle, long taper to the barrel; a bright end cap (the wooden bat is a paint preset)."""
    p = Prop("GS_BaseballBat_Metal_01")
    z = 0.0314

    def turned(colour, stations):
        lathe(p, colour, stations, centre=(0, z), axis="x", n=10)
    turned("rubber", BAT[:4] + [(-0.386, 0.0142), (-0.17, 0.0142), (-0.165, 0.012)])
    for k in range(4):                                                          # the spiral of the grip tape
        x = -0.36 + k * 0.05
        turned("rubber", [(x, 0.0138), (x + 0.008, 0.0154), (x + 0.016, 0.0138)])

    turned(BLUE, [(-0.18, 0.0128)] + BAT[4:])
    turned(STEEL, [(0.02, 0.0215), (0.045, 0.0234)])
    turned(BLACK, [(0.424, 0.0295), (0.4305, 0.019)])
    return p


@piece("BaseballGlove")
def baseball_glove():
    """A fielder's glove lying palm up: four thick fingers fanned from a cupped palm, a long thumb, a laced web between them and a
    wrist strap."""
    p = Prop("GS_BaseballGlove_01")
    palm = [(-0.085, -0.14), (0.05, -0.14), (0.094, -0.05), (0.09, 0.09), (-0.07, 0.095), (-0.105, 0.02), (-0.11, -0.07)]
    prism(p, LEATHER, palm, 0.0, 0.03, bevel=0.01)
    prism(p, SUEDE, [(-0.06, -0.085), (0.035, -0.085), (0.06, -0.01), (0.05, 0.055), (-0.04, 0.06), (-0.075, -0.01)], 0.027, 0.035, bevel=0.003)
    fingers = [(0.062, 0.072, 0.228), (0.018, 0.024, 0.282), (-0.028, -0.028, 0.296), (-0.072, -0.078, 0.254)]
    joined = [(-0.092, 0.02), (0.088, 0.02), (0.086, 0.19), (0.028, 0.245), (-0.03, 0.26), (-0.088, 0.22)]     # no gaps between the fingers
    prism(p, LEATHER, joined, 0.008, 0.028, bevel=0.004)
    prism(p, SUEDE, [(-0.075, -0.11), (-0.185, 0.04), (-0.19, 0.15), (-0.14, 0.2), (-0.08, 0.2), (-0.06, 0.03)], 0.012, 0.024, bevel=0.003)
    for x, tip_x, tip_y in fingers:
        mid = ((x + tip_x) / 2, (0.05 + tip_y) / 2 + 0.01, 0.025)
        sweep(p, LEATHER, [(x, 0.04, 0.0232), mid, (tip_x, tip_y - 0.022, 0.033), (tip_x * 0.97, tip_y, 0.047)], [0.025, 0.0245, 0.023, 0.016], n=8)
    for (x0, t0, y0), (x1, t1, y1) in zip(fingers, fingers[1:]):
        y = min(y0, y1) - 0.055
        sweep(p, WOOD, [((x0 + t0) / 2, y, 0.049), ((x1 + t1) / 2, y, 0.049)], 0.0045, n=4)
    sweep(p, LEATHER, [(-0.07, -0.1, 0.0322), (-0.145, -0.04, 0.0312), (-0.19, 0.06, 0.035), (-0.195, 0.14, 0.047)], [0.033, 0.03, 0.025, 0.017], n=8)
    for k in range(4):                                                          # the web: laces from the thumb to the first finger
        y = 0.045 + k * 0.038
        sweep(p, WOOD, [(-0.187, y, 0.04), (-0.085, y + 0.02, 0.033)], 0.005, n=4)
    sweep(p, SUEDE, [(-0.19, 0.04, 0.045), (-0.19, 0.15, 0.052), (-0.14, 0.2, 0.05), (-0.09, 0.21, 0.04)], 0.009, n=4)
    block(p, SUEDE, (-0.09, -0.175, 0.004), (0.055, -0.125, 0.052), cut=0.012)
    block(p, "wood_dark", (-0.05, -0.172, 0.05), (0.015, -0.13, 0.058), cut=0.006)
    return p


@piece("TrainingCone")
def training_cone():
    """A marker cone: a square foot, a hollow cone and two reflective white bands."""
    p = Prop("GS_TrainingCone_01")
    prism(p, ORANGE, chamfered(0, 0, 0.12, 0.12, 0.025), 0.0, 0.02, bevel=0.004)
    lathe(p, ORANGE, [(0.012, 0.085), (0.03, 0.078), (0.3, 0.022), (0.3, 0.014), (0.022, 0.0693)], n=14)
    r = lambda z: 0.078 + (0.022 - 0.078) * (z - 0.03) / 0.27
    for z0, z1 in ((0.12, 0.175), (0.205, 0.235)):
        lathe(p, WHITE, [(z0, r(z0) + 0.0015), (z1, r(z1) + 0.0015), (z1, r(z1) - 0.002), (z0, r(z0) - 0.002)], n=14, wrap=True)
    return p


@piece("Dumbbell")
def dumbbell():
    """A hex dumbbell: two six-sided rubber heads resting on a flat, chrome collars and a grip swelling in the middle."""
    p = Prop("GS_Dumbbell_01")
    z = 0.052
    for side in (-1, 1):
        tube(p, BLACK, "x", [(side * 0.062, 0.05, 0.05, 0, z), (side * 0.072, 0.06, 0.06, 0, z), (side * 0.12, 0.06, 0.06, 0, z),
                             (side * 0.13, 0.05, 0.05, 0, z)], n=6)
        lathe(p, STEEL, [(side * 0.046, 0.022), (side * 0.064, 0.028)], centre=(0, z), axis="x", n=10)
        lathe(p, STEEL, [(side * 0.128, 0.024), (side * 0.134, 0.018)], centre=(0, z), axis="x", n=6)
    lathe(p, IRON, [(-0.05, 0.014), (-0.02, 0.0175), (0.02, 0.0175), (0.05, 0.014)], centre=(0, z), axis="x", n=10)
    return p


@piece("Frisbee")
def frisbee():
    """A flying disc: a domed top with a raised ring, a thick curved rim and a hollow underside."""
    p = Prop("GS_Frisbee_01")
    lathe(p, BLUE, [(0.0215, 0.004), (0.02, 0.092), (0.012, 0.114), (0.0, 0.119), (0.0, 0.125), (0.009, 0.13), (0.02, 0.126), (0.026, 0.112),
                    (0.028, 0.09), (0.0318, 0.084), (0.0285, 0.076), (0.0305, 0.035), (0.031, 0.004)], n=22)
    return p


@piece("GolfClub")
def golf_club():
    """A golf club lying along X: grip, steel shaft and a hosel into a driver head or an angled iron."""
    p = Chooser("GS_GolfClub_01")
    sweep(p, BLACK, [(-0.575, 0, 0.0125), (-0.565, 0, 0.0125), (-0.31, 0, 0.0125)], [0.0125, 0.0115, 0.009], n=8)
    sweep(p, STEEL, [(-0.32, 0, 0.0125), (0.47, 0, 0.016)], [0.0075, 0.006], n=6)

    def driver(q):
        """Lying face up: the hosel at the heel and the head reaching out sideways to the toe."""
        sweep(q, IRON, [(0.455, 0, 0.016), (0.49, 0.0, 0.022)], 0.009, n=6)
        head = [(0.476, -0.014), (0.53, -0.014), (0.545, 0.02), (0.542, 0.078), (0.52, 0.106), (0.49, 0.1), (0.472, 0.066), (0.47, 0.016)]
        prism(q, IRON, head, 0.0, 0.064, bevel=0.014)
        prism(q, STEEL, [(0.488, 0.006), (0.524, 0.006), (0.528, 0.03), (0.524, 0.07), (0.492, 0.074), (0.484, 0.04)], 0.063, 0.066)
        for y in (0.028, 0.04, 0.052):
            sweep(q, IRON, [(0.494, y, 0.066), (0.518, y, 0.066)], 0.0018, n=4)

    def iron(q):
        sweep(q, STEEL, [(0.455, 0, 0.016), (0.51, 0.006, 0.017)], 0.0085, n=6)
        face = [(0.5, -0.006), (0.524, -0.012), (0.56, 0.04), (0.554, 0.075), (0.524, 0.062), (0.5, 0.012)]
        prism(q, STEEL, face, 0.004, 0.024, bevel=0.004)
        for k in range(3):
            y = 0.016 + k * 0.013
            sweep(q, IRON, [(0.515, y, 0.024), (0.546, y, 0.024)], 0.0026, n=4)
    option(p, "Head", "Driver", True, 0, driver)
    option(p, "Head", "Iron", False, 1, iron)
    return p


def helmet_point(azimuth, level, inner):
    """A point on the helmet's shell: `azimuth` in degrees round from the front (-Y), `level` 0 (bottom rim) to 5 (crown)."""
    z, hx, hy = [(0.0, 0.118, 0.122), (0.06, 0.14, 0.141), (0.115, 0.143, 0.147), (0.17, 0.138, 0.14), (0.218, 0.11, 0.112),
                 (0.249, 0.045, 0.05)][level]
    if inner:
        z, hx, hy = min(z, 0.237), hx - 0.012, hy - 0.012
    a = radians(azimuth)
    return (hx * sin(a), 0.0 - hy * cos(a), z)


OPEN_FACE = (-45.0, -22.5, 0.0, 22.5)


def _close_edges(bm, cells, corners, i, j, vert):
    """Join the outside to the lining along every side of cell (i, j) that has no neighbouring cell (the crown's ring closes itself)."""
    for k, neighbour in enumerate(((i, j - 1), ((i + 1) % 16, j), (i, j + 1), ((i - 1) % 16, j))):
        a, b = corners[k], corners[(k + 1) % 4]
        if neighbour not in cells and neighbour[1] != 5:
            bm.faces.new((vert(*b, False), vert(*a, False), vert(*a, True, bm), vert(*b, True, bm)))


def helmet_shell(p):
    """A thick shell, open underneath and at the face; the same grid inside and out, joined along every open edge."""
    azimuths = [-180 + k * 22.5 for k in range(16)]
    cells = {(i, j) for i in range(16) for j in range(5) if not (j < 3 and azimuths[i] in OPEN_FACE)}
    bm, lining = p._bm(BLUE), p._bm(BLACK)
    made = {}

    def vert(i, j, inner, mesh=None):
        mesh = mesh or (lining if inner else bm)
        key = (i % 16, j, inner, mesh is bm)
        if key not in made:
            made[key] = mesh.verts.new(helmet_point(azimuths[i % 16], j, inner))
        return made[key]
    for i, j in sorted(cells):
        corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        bm.faces.new([vert(a, b, False) for a, b in corners])
        lining.faces.new([vert(a, b, True) for a, b in reversed(corners)])
        _close_edges(bm, cells, corners, i, j, vert)
    for inner in (False, True):
        ring = [vert(i, 5, inner) for i in range(16)]
        (lining if inner else bm).faces.new(ring[::-1] if inner else ring)


def helmet_stripe(p, half=0.012, proud=0.0027):
    """A white band lying on the shell's middle ridge, facet by facet, from the top of the face opening over to the back rim."""
    ridge = [(0, level) for level in (3, 4, 5)] + [(180, level) for level in (5, 4, 3, 2, 1, 0)]
    mids = [Vector(helmet_point(a, level, False)) for a, level in ridge]
    rings = []
    for i, ((azimuth, level), mid) in enumerate(zip(ridge, mids)):
        ahead = mids[min(i + 1, len(mids) - 1)] - mids[max(i - 1, 0)]
        out = Vector((0, -ahead.z, ahead.y)).normalized()           # square to the ridge, away from the head
        sides = []
        for turn in (-22.5, 22.5):                                  # a point `half` to each side, on the facet there
            other = Vector(helmet_point(azimuth + turn, level, False))
            sides.append(mid.lerp(other, half / abs(other.x)))
        across = sorted(sides + [mid], key=lambda q: q.x)
        ring = [q + out * proud for q in across] + [q - out * 0.001 for q in reversed(across)]
        rings.append([Vector((q.x, q.y, max(q.z, 0.0))) for q in ring])                    # nothing under the rim the helmet stands on
    skin(p, WHITE, rings)


@piece("FootballHelmet")
def football_helmet():
    """A hollow football helmet sized to the people's heads: a round blue shell, a white crown stripe, ear holes and a bar face mask."""
    p = Prop("GS_FootballHelmet_01")
    helmet_shell(p)
    helmet_stripe(p)
    for side in (-1, 1):
        lathe(p, BLACK, [(side * 0.135, 0.028), (side * 0.148, 0.024)], centre=(0.01, 0.09), axis="x", n=10)
        lathe(p, STEEL, [(side * 0.148, 0.008), (side * 0.156, 0.006)], centre=(0.01, 0.09), axis="x", n=6)
        sweep(p, STEEL, [(side * 0.128, -0.06, 0.115), (side * 0.105, -0.145, 0.098), (side * 0.06, -0.171, 0.094), (0, -0.173, 0.093)],
              0.006, n=5)
        sweep(p, STEEL, [(side * 0.115, -0.07, 0.045), (side * 0.092, -0.14, 0.046), (side * 0.052, -0.168, 0.046), (0, -0.171, 0.046)],
              0.006, n=5)
        sweep(p, STEEL, [(side * 0.055, -0.168, 0.045), (side * 0.062, -0.17, 0.095)], 0.0055, n=5)
    sweep(p, STEEL, [(0, -0.171, 0.043), (0, -0.173, 0.096)], 0.0055, n=5)
    return p


@piece("HockeyStick")
def hockey_stick():
    """A stick lying on its side: taped butt end, long shaft, a heel and a curved blade with tape round it."""
    p = Prop("GS_HockeyStick_01")
    block(p, WOOD, (-0.76, -0.012, 0.002), (0.55, 0.018, 0.027), cut=0.004)
    block(p, BLACK, (-0.55, -0.0126, 0.0015), (0.35, 0.0186, 0.0275), cut=0.0042)
    block(p, WHITE, (-0.762, -0.015, 0.0), (-0.68, 0.021, 0.029), cut=0.006)
    blade = [(0.54, 0.018), (0.54, -0.012), (0.584, -0.03), (0.596, -0.067), (0.675, -0.138), (0.777, -0.22), (0.815, -0.222), (0.822, -0.172),
             (0.722, -0.085), (0.635, -0.022), (0.6, 0.018)]
    prism(p, WOOD, blade, 0.004, 0.025, bevel=0.003)
    for k in range(5):                                                          # tape wound round the blade, across it
        x, y = 0.662 + k * 0.026, -0.078 - k * 0.023
        band = [(x - 0.023, y - 0.026), (x - 0.0142, y - 0.0339), (x + 0.0262, y + 0.0211), (x + 0.0174, y + 0.029)]
        prism(p, WHITE, band, 0.0246, 0.0262)
    return p


DECK_HALF, DECK_END = 0.113, 0.376
ROUND_FROM = DECK_END - DECK_HALF                                   # where the half circle of the nose and tail starts
KICK_FROM = 0.255


def deck_stations():
    """(y, half width) from tail to nose: straight sides between two half circles, with a station where each kick starts."""
    end = [(ROUND_FROM + DECK_HALF * sin(radians(a)), DECK_HALF * cos(radians(a))) for a in (0, 18, 34, 48, 60, 70, 77, 82)]
    nose = [(KICK_FROM, DECK_HALF)] + end                     # the concave is gone by y = 0.34
    return [(-y, half) for y, half in reversed(nose)] + nose


def deck_z(y):
    """The height of the deck's middle: flat between the trucks, then kicked up to the nose and the tail."""
    return 0.072 + 0.3 * max(0.0, abs(y) - KICK_FROM)


def deck_half(y, stations):
    for (y0, h0), (y1, h1) in zip(stations, stations[1:]):
        if y0 <= y <= y1:
            return h0 + (h1 - h0) * (y - y0) / (y1 - y0)
    return 0.0


def deck_cup(y):
    """How far the edges stand above the middle: the concave of the deck, flattening out before the tips."""
    return 0.008 * min(1.0, max(0.0, (0.34 - abs(y)) / (0.34 - KICK_FROM)))


def deck_ring(y, half):
    z, cup = deck_z(y), deck_cup(y)
    return [(u, y, z + v) for u, v in ((-half, cup - 0.006), (-half * 0.6, -0.006), (half * 0.6, -0.006), (half, cup - 0.006), (half, cup + 0.003),
                                       (half * 0.6, 0.003), (-half * 0.6, 0.003), (-half, cup + 0.003))]


def tape_ring(y, half, margin=0.005):
    """A skin of grip tape on the deck's top at y, `margin` inside its edge."""
    edge, z = half - margin, deck_z(y)
    lift = 0.003 + deck_cup(y) * (edge - half * 0.6) / (half * 0.4)
    top = [(-edge, lift), (-half * 0.6, 0.003), (half * 0.6, 0.003), (edge, lift)]
    return [(u, y, z + v - 0.001) for u, v in top] + [(u, y, z + v + 0.0012) for u, v in reversed(top)]


@piece("Skateboard")
def skateboard():
    """A popsicle deck with half-round, kicked-up nose and tail and a concave middle, black grip tape, bright trucks and turning wheels."""
    p = Prop("GS_Skateboard_01")
    stations = deck_stations()
    skin(p, RED, [deck_ring(y, half) for y, half in stations])
    tip = DECK_END - 0.006
    ys = [-tip] + [y for y, _ in stations if abs(y) < tip] + [tip]
    skin(p, BLACK, [tape_ring(y, deck_half(y, stations)) for y in ys])
    for y, name in ((-0.23, "WheelsFront"), (0.23, "WheelsRear")):
        block(p, STEEL, (-0.028, y - 0.035, 0.056), (0.028, y + 0.035, 0.068), cut=0.006)
        sweep(p, STEEL, [(0, y, 0.062), (0, y, 0.03)], [0.016, 0.01], n=6)
        lathe(p, STEEL, [(-0.092, 0.007), (0.092, 0.007)], centre=(y, 0.029), axis="x", n=6)
        with p.part(name, pivot=(0, y, 0.029), kind="spin", axis="x", limit=360):
            for side in (-1, 1):
                lathe(p, WHITE, [(side * 0.076, 0.022), (side * 0.082, 0.029), (side * 0.106, 0.029), (side * 0.113, 0.02)], centre=(y, 0.029),
                      axis="x", n=8)
                lathe(p, IRON, [(side * 0.111, 0.009), (side * 0.116, 0.007)], centre=(y, 0.029), axis="x", n=6)
    return p


@piece("TennisRacket")
def tennis_racket():
    """A racket lying flat: an oval hoop, a grid of thin strings you can see through, a split throat and a wrapped eight-sided grip."""
    p = Prop("GS_TennisRacket_01")
    hx, hy, cy, z = 0.129, 0.169, 0.17, 0.0135
    hoop = [(hx * cos(2 * pi * k / 20), cy + hy * sin(2 * pi * k / 20), z) for k in range(20)]
    sweep(p, BLUE, hoop, 0.0105, n=4, closed=True)
    sweep(p, BLACK, hoop[2:9], 0.0112, n=4)
    for k in range(-4, 5):
        x = k * 0.024
        half = hy * (1 - (x / hx) ** 2) ** 0.5 * 0.97
        sweep(p, WHITE, [(x, cy - half, z), (x, cy + half, z)], 0.0017, n=3)
    for k in range(-6, 7):
        dy = k * 0.0235
        half = hx * (1 - (dy / hy) ** 2) ** 0.5 * 0.97
        sweep(p, WHITE, [(-half, cy + dy, z + 0.0012), (half, cy + dy, z + 0.0012)], 0.0017, n=3)
    for side in (-1, 1):
        sweep(p, BLUE, [(side * 0.07, 0.028, z), (side * 0.035, -0.04, z), (side * 0.008, -0.11, z)], 0.01, n=4)
    sweep(p, BLUE, [(0, -0.085, z), (0, -0.19, z)], [0.01, 0.0105], n=6)
    tube(p, BLACK, "y", [(-0.385, 0.019, 0.013, 0, z), (-0.19, 0.017, 0.012, 0, z), (-0.17, 0.014, 0.01, 0, z)], n=8)
    for k in range(3):
        y = -0.34 + k * 0.05
        tube(p, BLACK, "y", [(y, 0.0182, 0.013, 0, z), (y + 0.006, 0.02, 0.0135, 0, z), (y + 0.012, 0.0182, 0.013, 0, z)], n=8)
    tube(p, "rubber", "y", [(-0.4, 0.022, 0.0135, 0, z), (-0.382, 0.022, 0.0135, 0, z)], n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Sports")
