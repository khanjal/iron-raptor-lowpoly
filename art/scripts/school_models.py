"""Science room models: the skeleton on its stand, the torso with lift-out organs, two planet models, hamster cages and a fish tank.

Run:  blender --python art/scripts/school_models.py
Sizes are in docs/assets/briefs/school.md. Front is -Y; the skeleton's left is +X.

Skeleton_01 (0.59 x 0.56 x 1.89): a skeleton 1.68 from heel to crown, hung over a rolling stand.
  stand       four spokes on small casters, a hub, a pole behind, a hook into the crown, a clamp to the sacrum
  Head        cranium, face with open eye sockets and nose, cheek arches, upper teeth, jaw with lower teeth     turns on the neck
  spine       19 vertebrae with their spines, on a cord of discs                                                 sacrum to skull
  chest       10 pairs of ribs with cartilage, sternum, collar bones, shoulder blades                            on the spine
  pelvis      two curved hip bones, sacrum, sitting bones, hip sockets                                          on the spine
  ArmL, ArmR  upper arm, two forearm bones, wrist, five fingers                                                 hinge at the shoulder
  legs        thigh angling in to the knee, knee cap, shin and calf bone, ankle, heel, five toes                under the pelvis

Torso_01 (0.52 x 0.34 x 0.84)       open in front, upper-arm stumps; Lungs, Heart, Liver, Stomach, Intestines lift out toward -Y; half the head cut to the brain
SolarSystem_01 (0.83 x 0.83 x 0.46) orrery: brass gear drum and eight arms, each a part that turns round the middle (Mercury ... Neptune)
SolarSystem_02 (1.90 wide)          paper planets hanging by strings from a bar; hangs from z = 0
HamsterCage_01 (0.82 x 0.46 x 0.38) tray and wire bars, Door, Wheel (0.22 across) on its axle, bottle, house, bedding
HamsterCage_02 (0.62 x 0.40 x 0.36) clear plastic tank with a vented lid, Wheel, house, tube
ClassTank_01 (0.84 x 0.38 x 0.50)   aquarium: gravel, plants, two fish, filter, hood lamp
"""

import sys
from math import asin, cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as school
from mathutils import Matrix, Vector

HORN = "horn_cream"
IRON = "metal_dark"
CLAY = "terracotta"
YELLOW = "paint_yellow"
BLACK = "black"
RED = "cloth_red"
BLUE = "truck_blue"
LIVER = "leather_brown"
ORANGE = "food_orange"
EARTH = "Earth"
SATURN = "Saturn"
OAK = "wood_light"
LEAF = "plant_green"
BUTTER = "golden"
CREAM = "cream"
BONE, GRIP, TOOTH, DARK = HORN, "tan", "egg_white", "shadow"
STAND, POLE = IRON, "metal_galv"

PIECES, piece = school.registry()

# the spine's depth (y) at its heights: forward at the waist and neck, back at the chest
SPINE = ((0.985, 0.045), (1.07, 0.02), (1.14, 0.002), (1.22, 0.022), (1.33, 0.052), (1.44, 0.047), (1.52, 0.022), (1.61, 0.012))
# the half width of each of the ten ribs, top down
RIBS = (0.064, 0.092, 0.110, 0.122, 0.130, 0.136, 0.138, 0.134, 0.127, 0.116)
STERNUM = ((1.245, 0.011, -0.090), (1.268, 0.019, -0.092), (1.34, 0.017, -0.087), (1.385, 0.022, -0.078),
           (1.415, 0.031, -0.071), (1.432, 0.022, -0.067))


def _along(table, t):
    """The value at t in a table of (position, value), straight between its rows."""
    if t <= table[0][0]:
        return table[0][1]
    for (a, va), (b, vb) in zip(table, table[1:]):
        if t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return table[-1][1]


def _bone(p, points, radii, n=5, colour=BONE):
    school.lib.sweep(p, colour, points, list(radii), n=n)


def _knob(p, centre, radius, colour=BONE, height=1.0):
    """A rounded end of a bone: six sides, pointed a little at top and bottom."""
    x, y, z = centre
    h = radius * height
    school.lib.lathe(p, colour, [(z - h, radius * 0.55), (z, radius * 1.08), (z + h, radius * 0.55)], centre=(x, y), n=5)


# ---- the head -------------------------------------------------------------------------------------------------------------------

def _face_y(x):
    """The face curves back toward the temples."""
    return -0.087 + 2.3 * x * x


def _cranium(p):
    # (height, half width, front, back, squareness): square where it closes the face plate behind
    levels = ((1.592, 0.034, -0.045, 0.040, 2.2), (1.632, 0.056, -0.060, 0.088, 3.5),
              (1.665, 0.068, -0.060, 0.104, 4.0), (1.700, 0.072, -0.062, 0.110, 3.5), (1.718, 0.074, -0.083, 0.110, 2.6),
              (1.744, 0.069, -0.077, 0.100, 2.2), (1.772, 0.040, -0.048, 0.066, 2.0))
    rings = [school.kit.ring("z", z, school.kit.oval(0.0, (front + back) / 2, half, (back - front) / 2, n=12, p=square))
             for z, half, front, back, square in levels]
    school.lib.skin(p, BONE, rings)


def _mirrored(half):
    """A face outline from its right half, listed from the bottom middle up to the top middle."""
    return half + [(-x, z) for x, z in half[::-1] if abs(x) > 1e-4]


def _face(p):
    outline = _mirrored([(0.030, 1.606), (0.036, 1.625), (0.050, 1.633), (0.068, 1.648), (0.063, 1.672), (0.064, 1.698),
                         (0.058, 1.716), (0.030, 1.725), (0.0, 1.723)])
    socket = [(0.011, 1.678), (0.022, 1.692), (0.045, 1.694), (0.056, 1.681), (0.051, 1.657), (0.031, 1.652), (0.015, 1.662)]
    nose = [(0.0, 1.658), (0.007, 1.652), (0.015, 1.631), (0.006, 1.627), (0.0, 1.633), (-0.006, 1.627), (-0.015, 1.631),
            (-0.007, 1.652)]
    holes = [(None, socket), (None, [(-x, z) for x, z in socket[::-1]]), (None, nose)]
    school.kit.painted(p, BONE, outline, holes, lambda u, v: (u, _face_y(u), v), (0, -1, 0), depth=(0, 0.04, 0))
    # the dark floor of the eye sockets and the nose, set inside the holes
    school.block(p, DARK, (-0.058, -0.064, 1.622), (0.058, -0.050, 1.697))
    for s in (-1, 1):
        brow = [(s * x, _face_y(x) + 0.002, z) for x, z in ((0.008, 1.690), (0.027, 1.699), (0.047, 1.699), (0.062, 1.686))]
        _bone(p, brow, (0.0045, 0.006, 0.0055, 0.0045), n=3)
        cheek = [(s * 0.056, -0.076, 1.648), (s * 0.075, -0.045, 1.649), (s * 0.076, -0.005, 1.656), (s * 0.066, 0.014, 1.664)]
        _bone(p, cheek, (0.009, 0.0065, 0.0055, 0.007), n=4)


def _teeth(p, z0, z1, back):
    """A row of six teeth on the arch of the jaws, `back` behind the face."""
    for k in range(6):
        x = (k - 2.5) * 0.0094
        y = _face_y(x) + back + 1.6 * x * x
        school.block(p, TOOTH, (x - 0.0041, y - 0.001, z0), (x + 0.0041, y + 0.011, z1))


def _jaw(p):
    half = ((0.057, 0.000, 1.581), (0.047, -0.040, 1.570), (0.028, -0.070, 1.567), (0.008, -0.079, 1.567))
    path = [Vector(q) for q in half] + [Vector((-x, y, z)) for x, y, z in half[::-1]]
    rings = []
    for i, here in enumerate(path):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        out = Vector((-way.y, way.x, 0)).normalized() * 0.0065
        tall = 0.014 if 1 < i < len(path) - 2 else 0.012
        rings.append([here + out - Vector((0, 0, tall)), here - out - Vector((0, 0, tall)),
                      here - out + Vector((0, 0, tall)), here + out + Vector((0, 0, tall))])
    school.lib.skin(p, BONE, rings)
    for s in (-1, 1):
        ramus = [(0.012, 1.571), (-0.012, 1.571), (-0.006, 1.625), (0.001, 1.668), (0.024, 1.666), (0.017, 1.640),
                 (0.024, 1.592)]
        x = sorted((s * 0.052, s * 0.064))
        school.lib.prism(p, BONE, ramus, x[0], x[1], plane="x")
    _teeth(p, 1.579, 1.5925, 0.006)


def _head(p):
    _cranium(p)
    _face(p)
    _teeth(p, 1.5945, 1.608, 0.001)
    _jaw(p)


# ---- the trunk ------------------------------------------------------------------------------------------------------------------

def _vertebra(p, z, height, radius):
    y = _along(SPINE, z)
    school.lib.lathe(p, BONE, [(z, radius * 1.1), (z + height, radius)], centre=(0.0, y), n=4, phase=0.7854)
    mid = z + height * 0.55
    _bone(p, [(0.0, y + radius * 0.6, mid), (0.0, y + radius + 0.022, mid - height * 0.55)], (radius * 0.34, radius * 0.16), n=3)


def _spine(p):
    for low, high, count, radius in ((1.066, 1.214, 5, 0.026), (1.214, 1.502, 10, 0.020), (1.502, 1.596, 4, 0.016)):
        pitch = (high - low) / count
        for k in range(count):
            _vertebra(p, low + k * pitch, pitch * 0.74, radius - 0.003 * k / count)
    cord = [(0.0, _along(SPINE, z), z) for z in (1.04, 1.14, 1.23, 1.33, 1.44, 1.52, 1.605)]
    _bone(p, cord, [0.011] * len(cord), n=4, colour=GRIP)


def _sternum_y(z):
    return _along([(a, c) for a, _, c in STERNUM], z)


def _rib(p, s, index):
    z = 1.442 - 0.0262 * index
    wide = RIBS[index]
    back = _along(SPINE, z)
    low = z - 0.055
    front = _sternum_y(low)
    floating = index >= 7
    end_x = wide * (0.62 if floating else 0.36)
    path = [(s * 0.010, back + 0.006, z), (s * wide * 0.66, back + 0.038, z - 0.006), (s * wide, back - 0.022, z - 0.026),
            (s * wide * 0.82, front + 0.030, z - 0.047), (s * end_x, front + (0.014 if floating else 0.004), low)]
    _bone(p, path, [0.0075] * len(path), n=3)
    end = Vector(path[-1])
    if floating:
        _bone(p, [end, (s * (0.052 + 0.006 * (index - 7)), _sternum_y(1.245) + 0.004, 1.243)], (0.0052, 0.0042), n=3, colour=GRIP)
    else:
        meet = max(low + 0.012, 1.254)
        _bone(p, [end, (s * 0.010, _sternum_y(meet), meet)], (0.0055, 0.0055), n=3, colour=GRIP)


def _chest(p):
    for s in (-1, 1):
        for index in range(len(RIBS)):
            _rib(p, s, index)
        costal = [(s * 0.012, _sternum_y(1.255), 1.255), (s * 0.052, _sternum_y(1.245) + 0.004, 1.243),
                  (s * 0.064, _sternum_y(1.23) + 0.006, 1.232)]
        _bone(p, costal, (0.0055, 0.005, 0.004), n=3, colour=GRIP)
    rings = [[Vector((-half, y - 0.007, z)), Vector((half, y - 0.007, z)), Vector((half, y + 0.007, z)),
              Vector((-half, y + 0.007, z))] for z, half, y in STERNUM]
    school.lib.skin(p, BONE, rings)


def _shoulder(p, s):
    collar = [(s * 0.018, -0.068, 1.425), (s * 0.070, -0.072, 1.432), (s * 0.135, -0.018, 1.444), (s * 0.182, 0.026, 1.458)]
    _bone(p, collar, (0.0095, 0.0075, 0.0075, 0.009), n=4)
    blade = [(s * 0.045, 1.430), (s * 0.075, 1.280), (s * 0.168, 1.408), (s * 0.155, 1.446)]
    school.lib.prism(p, BONE, blade, 0.096, 0.107, plane="y")
    ridge = [(s * 0.052, 0.110, 1.405), (s * 0.125, 0.110, 1.430), (s * 0.186, 0.070, 1.458), (s * 0.182, 0.024, 1.458)]
    _bone(p, ridge, (0.005, 0.008, 0.009, 0.008), n=4)
    # the socket the arm hangs from
    _bone(p, [(s * 0.152, 0.101, 1.420), (s * 0.170, 0.050, 1.420), (s * 0.172, 0.030, 1.420)], (0.012, 0.010, 0.016), n=4)


# ---- the pelvis -----------------------------------------------------------------------------------------------------------------

# round the hip bone from the spine to the front: (lower edge, waist, crest)
HIP = (((0.030, 0.056, 0.985), (0.042, 0.072, 1.032), (0.054, 0.072, 1.086)),
       ((0.070, 0.042, 0.958), (0.104, 0.054, 1.018), (0.120, 0.054, 1.110)),
       ((0.086, 0.006, 0.962), (0.116, 0.006, 1.016), (0.146, 0.000, 1.104)),
       ((0.068, -0.036, 0.930), (0.096, -0.044, 0.976), (0.132, -0.050, 1.050)),
       ((0.014, -0.058, 0.892), (0.018, -0.068, 0.918), (0.026, -0.068, 0.946)))


def _hip_bone(p, s):
    sheet = school.cloth.Cloth()
    sheet.grid([[(s * x, y, z) for x, y, z in row] for row in HIP], BONE)
    sheet.commit(p, thick=0.012, inside=(0.0, 0.0, 1.02))
    crest = [(s * x, y, z) for x, y, z in (row[2] for row in HIP)]
    _bone(p, crest, (0.007, 0.010, 0.010, 0.010, 0.007), n=3)
    seat = [(s * 0.016, -0.060, 0.900), (s * 0.038, -0.030, 0.856), (s * 0.058, 0.022, 0.866), (s * 0.072, 0.040, 0.962)]
    _bone(p, seat, (0.009, 0.010, 0.015, 0.010), n=4)
    school.cloth.hoop(p, BONE, (s * 0.090, -0.004, 0.944), 0.026, 0.008, (s, 0.0, -0.35), n=6)
    _bone(p, [(s * 0.072, 0.040, 0.962), (s * 0.092, 0.010, 0.968)], (0.010, 0.009), n=4)


def _pelvis(p):
    for s in (-1, 1):
        _hip_bone(p, s)
    levels = ((0.945, 0.010, 0.048), (0.99, 0.028, 0.058), (1.04, 0.042, 0.052), (1.072, 0.036, 0.030))
    rings = [[Vector((-half, y - 0.012, z)), Vector((half, y - 0.012, z)), Vector((half, y + 0.012, z)),
              Vector((-half, y + 0.012, z))] for z, half, y in levels]
    school.lib.skin(p, BONE, rings)
    school.block(p, GRIP, (-0.018, -0.074, 0.896), (0.018, -0.056, 0.932), cut=0.005)


# ---- the limbs ------------------------------------------------------------------------------------------------------------------

def _hand(p, s):
    cx = s * 0.246
    school.block(p, BONE, (cx - 0.026, -0.016, 0.828), (cx + 0.026, 0.008, 0.862))
    for k, long in enumerate((0.058, 0.066, 0.062, 0.050)):
        dx = s * (k - 1.5) * 0.0128
        knuckle = (cx + dx * 1.45, -0.008, 0.772)
        _bone(p, [(cx + dx, -0.004, 0.834), knuckle], (0.0058, 0.0052), n=3)
        _bone(p, [(knuckle[0], -0.008, 0.775), (cx + dx * 1.6, -0.017, 0.775 - long)], (0.0056, 0.0036), n=3)
    thumb = (cx + s * 0.042, -0.020, 0.804)
    _bone(p, [(cx + s * 0.018, -0.008, 0.844), thumb], (0.0065, 0.0056), n=3)
    _bone(p, [thumb, (cx + s * 0.048, -0.030, 0.768)], (0.006, 0.0038), n=3)


def _arm(p, s):
    shoulder = (s * 0.188, 0.028, 1.420)
    _knob(p, shoulder, 0.022)
    _bone(p, [shoulder, (s * 0.205, 0.028, 1.385), (s * 0.220, 0.024, 1.140)], (0.019, 0.012, 0.013), n=5)
    school.block(p, BONE, (s * 0.222 - 0.026, 0.010, 1.118), (s * 0.222 + 0.026, 0.040, 1.146))
    _bone(p, [(s * 0.209, 0.030, 1.130), (s * 0.214, 0.016, 1.08), (s * 0.229, 0.000, 0.856)], (0.0125, 0.0085, 0.008), n=4)
    _bone(p, [(s * 0.237, 0.018, 1.122), (s * 0.254, 0.006, 1.00), (s * 0.262, -0.004, 0.856)], (0.008, 0.0075, 0.012), n=4)
    _hand(p, s)


def _foot(p, s):
    cx = s * 0.074
    school.block(p, BONE, (cx - 0.027, -0.030, 0.128), (cx + 0.027, 0.028, 0.172))
    _bone(p, [(cx, 0.010, 0.140), (cx, 0.050, 0.111)], (0.020, 0.021), n=4)
    for k in range(5):
        side = s * (k - 2)
        big = k == 0
        thick = 0.009 if big else 0.0062
        ball = (cx + side * 0.0165, -0.085 - 0.004 * (2 - abs(k - 1)), 0.101)
        _bone(p, [(cx + side * 0.009, -0.020, 0.142), ball], (thick, thick * 0.85), n=3)
        tip = (ball[0] + side * 0.003, ball[1] - (0.042 if big else 0.036 - 0.004 * k), 0.096)
        _bone(p, [ball, tip], (thick, thick * 0.62), n=3)


def _leg(p, s):
    head, great = (s * 0.096, -0.004, 0.942), (s * 0.134, -0.002, 0.912)
    _knob(p, head, 0.023)
    _bone(p, [head, great], (0.014, 0.019), n=5)
    _knob(p, (great[0], great[1], great[2] + 0.004), 0.022)
    _bone(p, [great, (s * 0.122, -0.006, 0.85), (s * 0.062, -0.012, 0.565)], (0.021, 0.0155, 0.017), n=5)
    _knob(p, (s * 0.043, -0.012, 0.556), 0.022)
    _knob(p, (s * 0.077, -0.012, 0.556), 0.022)
    school.kit.disc(p, BONE, (s * 0.060, -0.040, 0.560), 0.019, 0.014, n=6)
    school.block(p, BONE, (s * 0.059 - 0.031, -0.034, 0.512), (s * 0.059 + 0.031, 0.014, 0.538))
    _bone(p, [(s * 0.059, -0.010, 0.515), (s * 0.062, -0.012, 0.45), (s * 0.068, -0.004, 0.168)], (0.024, 0.0145, 0.014), n=5)
    _bone(p, [(s * 0.082, 0.006, 0.518), (s * 0.090, 0.008, 0.35), (s * 0.095, 0.004, 0.150)], (0.0095, 0.0065, 0.011), n=4)
    _foot(p, s)


# ---- the stand ------------------------------------------------------------------------------------------------------------------

def _stand(p):
    hub_y, reach = 0.17, 0.31
    for sx, sy, axis in ((-1, -1, "x"), (1, -1, "y"), (1, 1, "x"), (-1, 1, "y")):
        x, y = sx * reach * 0.74, hub_y + sy * reach * 0.74
        school.bent_tube(p, STAND, [(0.0, hub_y, 0.074), (x, y, 0.074)], 0.016)
        # small plain casters: a fork block and a wheel
        school.block(p, STAND, (x - 0.008, y - 0.008, 0.028), (x + 0.008, y + 0.008, 0.07))
        school.kit.disc(p, "rubber", (x, y, 0.028), 0.028, 0.026, n=8, axis=axis)
    school.lib.lathe(p, STAND, [(0.05, 0.05), (0.078, 0.05), (0.105, 0.026)], centre=(0.0, hub_y), n=8)
    school.bent_tube(p, POLE, [(0.0, hub_y, 0.09), (0.0, hub_y, 1.875), (0.0, 0.020, 1.875)], 0.015, bend=0.07, n=6)
    school.bent_tube(p, POLE, [(0.0, 0.026, 1.875), (0.0, 0.020, 1.765)], 0.006, n=5)
    school.cloth.hoop(p, POLE, (0.0, 0.020, 1.782), 0.012, 0.0045, (1.0, 0.0, 0.0), n=6)
    school.lib.lathe(p, STAND, [(1.005, 0.022), (1.05, 0.022)], centre=(0.0, hub_y), n=8)
    school.bent_tube(p, POLE, [(0.0, hub_y, 1.028), (0.0, 0.056, 1.028)], 0.009)


@piece("Skeleton01")
def skeleton():
    p = school.Prop("SL_Skeleton_01")
    _stand(p)
    _spine(p)
    _chest(p)
    _pelvis(p)
    with p.part("Head", pivot=(0.0, 0.020, 1.60), axis="z", limit=60):      # turns under the hook
        _head(p)
    for s, role in ((1, "ArmL"), (-1, "ArmR")):
        _shoulder(p, s)
        with p.part(role, pivot=(s * 0.188, 0.028, 1.420), axis="x", limit=-90):
            _arm(p, s)
        _leg(p, s)
    return p


# ---- the torso ------------------------------------------------------------------------------------------------------------------

SKIN, FLESH, BASE = "skin", CLAY, "dark_brown"
# (height, half width, half depth) of the open trunk, hips to armpits
TRUNK = ((0.05, 0.140, 0.095), (0.14, 0.128, 0.090), (0.24, 0.140, 0.096), (0.36, 0.158, 0.106), (0.44, 0.174, 0.108),
         (0.49, 0.173, 0.100))
# the closed shoulders over it: (height, half width, half depth, how far forward they may reach)
SHOULDERS = ((0.489, 0.172, 0.099, -0.025), (0.522, 0.160, 0.085, -0.036), (0.548, 0.120, 0.070, -0.046),
             (0.568, 0.078, 0.056, -0.050), (0.584, 0.050, 0.048, -0.050))
CUT, WALL = -0.025, 0.018                   # the plane the front is cut on, and the thickness of the shell
ARM = ((0.120, 0.495, 0.052), (0.170, 0.494, 0.054), (0.204, 0.470, 0.047), (0.236, 0.442, 0.039))    # (x, z, radius)


def _side(wide, deep):
    """How far from the middle the cut plane meets an ellipse of these half axes."""
    return wide * (1 - (CUT / deep) ** 2) ** 0.5


def _u_ring(z, wide, deep):
    """The trunk seen from above at height z: round the back and sides, both lips on the cut plane."""
    def arc(w, d):
        start = asin(CUT / d)
        return [Vector((w * cos(a), d * sin(a), z)) for a in (start + (pi - 2 * start) * k / 8 for k in range(9))]

    return arc(wide, deep) + arc(wide - WALL, deep - WALL)[::-1]


def _cut_edge(p):
    """The even cut face round the chest opening, one flat frame on the cut plane."""
    def outline(rows):
        right = [(_side(w, d), z) for z, w, d in rows]
        return right + [(-x, z) for x, z in right[::-1]]

    outer = outline(TRUNK[:-1] + ((0.487, 0.172, 0.100),))
    hole = outline([(0.105, 0.116, 0.074)] + [(z, w - WALL, d - WALL) for z, w, d in TRUNK[1:-2]] + [(0.462, 0.147, 0.088)])
    school.kit.painted(p, CLAY, outer, [(None, hole)], lambda u, v: (u, CUT - 0.0025, v), (0, -1, 0), depth=(0, 0.005, 0))


def _upper_arm(p, side):
    """A shoulder rounding over into a short stump of the upper arm, cut clean across with the bone showing."""
    path = [Vector((side * x, 0.012, z)) for x, z, _ in ARM]
    school.lib.sweep(p, SKIN, path, [r for _, _, r in ARM], n=10)
    path[-1].y -= 0.02                                          # the cut face turns a little to the front
    way = (path[-1] - path[-2]).normalized()
    end = path[-1]
    school.lib.sweep(p, CREAM, [end - way * 0.002, end + way * 0.003], 0.033, n=10)
    school.lib.sweep(p, HORN, [end + way * 0.001, end + way * 0.006], 0.011, n=8)


def _torso_shell(p):
    school.lib.lathe(p, BASE, [(0.0, 0.17), (0.018, 0.17), (0.035, 0.15)], n=12)
    school.lib.skin(p, SKIN, [_u_ring(z - 0.02 * (z < 0.1), w, d) for z, w, d in TRUNK])
    # the floor of the cavity, cut on the same plane
    school.lib.skin(p, CLAY, [[Vector((q.x, max(q.y, CUT + 0.002), q.z)) for q in _u_ring(z, 0.128, 0.086)[:9]] for z in (0.033, 0.106)])
    shoulders = [[Vector((q.x, max(q.y, front), z)) for q in (Vector((u, v)) for u, v in school.lib.oval(16, w, d))]
                 for z, w, d, front in SHOULDERS]
    school.lib.skin(p, SKIN, shoulders)
    _cut_edge(p)
    for side in (-1, 1):
        _upper_arm(p, side)
    # the inner back wall the organs rest on, with the spine down it
    school.kit.block(p, CLAY, (-0.080, 0.030, 0.095), (0.080, 0.060, 0.50), r=0.02, bev=0.004)
    for k in range(9):
        school.block(p, BONE, (-0.017, 0.022, 0.11 + k * 0.044), (0.017, 0.034, 0.138 + k * 0.044), cut=0.004)


def _neck_and_head(p):
    school.lib.lathe(p, SKIN, [(0.575, 0.047), (0.66, 0.043)], n=10)
    levels = ((0.645, 0.035, 0.050), (0.675, 0.066, 0.072), (0.73, 0.082, 0.088), (0.785, 0.078, 0.086), (0.825, 0.056, 0.062),
              (0.842, 0.022, 0.026))
    turns = [(-0.5 + k / 8) * pi for k in range(9)]
    rings = [[Vector((w * cos(a), d * sin(a), z)) for a in turns] for z, w, d in levels]
    school.lib.skin(p, SKIN, rings)
    _cut_side(p)
    school.block(p, "egg_white", (0.020, -0.090, 0.743), (0.042, -0.076, 0.757), cut=0.003)
    school.block(p, BLACK, (0.028, -0.093, 0.745), (0.036, -0.088, 0.755))
    school.lib.sweep(p, SKIN, [(0.004, -0.082, 0.752), (0.006, -0.104, 0.716), (0.004, -0.085, 0.708)], 0.009, n=4)
    school.block(p, RED, (0.0015, -0.082, 0.690), (0.027, -0.068, 0.697), cut=0.003)
    school.kit.disc(p, SKIN, (0.083, 0.004, 0.73), 0.022, 0.014, n=8, axis="x")


def _cut_side(p):
    """The half of the head cut away: the face of the cut, the mouth and throat on it, and the brain standing in the skull."""
    outline = [(-0.050, 0.646), (-0.070, 0.676), (-0.086, 0.73), (-0.084, 0.787), (-0.060, 0.826), (-0.024, 0.841),
               (0.024, 0.841), (0.060, 0.826), (0.084, 0.787), (0.086, 0.73), (0.070, 0.676), (0.050, 0.646)]
    mouth = [(-0.072, 0.690), (-0.020, 0.690), (0.012, 0.684), (0.012, 0.652), (-0.002, 0.652), (-0.010, 0.681), (-0.070, 0.682)]
    bone = school.kit.oval(0.0, 0.762, 0.078, 0.067, n=12)
    school.kit.painted(p, SKIN, outline, [(BONE, bone), (FLESH, mouth)], lambda u, v: (-0.0006, u, v), (-1, 0, 0))
    lumps = [school.kit.ring("x", x, school.kit.oval(0.004, 0.766, ry, rz, n=12))
             for x, ry, rz in ((0.004, 0.068, 0.057), (-0.016, 0.066, 0.055), (-0.030, 0.050, 0.040))]
    school.lib.skin(p, "fabric_pink", lumps)
    for path in (((-0.045, 0.775), (-0.020, 0.797), (0.000, 0.770), (0.025, 0.798), (0.048, 0.780)),
                 ((-0.040, 0.745), (-0.012, 0.758), (0.012, 0.740), (0.040, 0.757))):
        school.lib.sweep(p, "pink", [(-0.0305, y, z) for y, z in path], 0.0045, n=4)


def _organ(p, colour, rows, n=10):
    """A soft organ from (height, centre x, half width, half depth, centre y) rows."""
    school.lib.skin(p, colour, [school.kit.ring("z", z, school.kit.oval(x, y, w, d, n=n)) for z, x, w, d, y in rows])


def _lungs(p):
    for s in (-1, 1):
        _organ(p, "fabric_pink", ((0.335, s * 0.066, 0.038, 0.038, -0.012), (0.37, s * 0.066, 0.052, 0.056, -0.012),
                                  (0.44, s * 0.058, 0.048, 0.054, -0.014), (0.505, s * 0.042, 0.022, 0.030, -0.008)))
    school.lib.sweep(p, BONE, [(0.0, -0.005, 0.515), (0.0, -0.005, 0.44)], 0.011, n=6)
    for s in (-1, 1):
        school.lib.sweep(p, BONE, [(0.0, -0.005, 0.445), (s * 0.04, -0.008, 0.415)], 0.008, n=5)
    school.lib.sweep(p, BONE, [(0.040, 0.0, 0.40), (0.040, 0.034, 0.40)], 0.008, n=5)        # the peg into the back wall


def _heart(p):
    _organ(p, RED, ((0.325, 0.028, 0.008, 0.008, -0.072), (0.36, 0.016, 0.036, 0.028, -0.072),
                            (0.392, 0.006, 0.040, 0.030, -0.070), (0.41, 0.0, 0.022, 0.020, -0.068)), n=8)
    school.lib.sweep(p, BLUE, [(-0.018, -0.07, 0.395), (-0.024, -0.068, 0.445)], 0.008, n=5)
    school.lib.sweep(p, RED, [(0.006, -0.07, 0.40), (0.006, -0.068, 0.44), (0.030, -0.06, 0.446)], 0.010, n=5)
    school.lib.sweep(p, RED, [(0.0, -0.06, 0.38), (0.0, 0.032, 0.38)], 0.007, n=4)


def _liver(p):
    _organ(p, LIVER, ((0.265, -0.048, 0.030, 0.030, -0.035), (0.29, -0.045, 0.063, 0.052, -0.030),
                                (0.325, -0.040, 0.070, 0.054, -0.028), (0.338, -0.040, 0.050, 0.038, -0.028)))
    school.lib.sweep(p, LIVER, [(-0.05, 0.0, 0.30), (-0.05, 0.033, 0.30)], 0.009, n=4)


def _stomach(p):
    path = [(0.030, -0.035, 0.338), (0.064, -0.038, 0.322), (0.068, -0.042, 0.285), (0.050, -0.046, 0.256), (0.018, -0.046, 0.250)]
    school.lib.sweep(p, ORANGE, path, (0.012, 0.038, 0.043, 0.028, 0.012), n=8)
    school.lib.sweep(p, ORANGE, [(0.072, -0.03, 0.30), (0.072, 0.033, 0.30)], 0.008, n=4)


def _intestines(p):
    frame = [(-0.078, -0.040, 0.135), (-0.080, -0.042, 0.228), (0.0, -0.046, 0.232), (0.080, -0.042, 0.224),
             (0.078, -0.040, 0.150), (0.030, -0.040, 0.125)]
    school.bent_tube(p, "pink", frame, 0.022, bend=0.04, n=7)
    coil = [(-0.056, 0.200), (0.052, 0.198), (0.056, 0.174), (-0.052, 0.172), (-0.056, 0.146), (0.040, 0.146), (0.0, 0.122)]
    school.bent_tube(p, FLESH, [(x, -0.040, z) for x, z in coil], 0.0155, bend=0.02, n=6)
    school.lib.sweep(p, FLESH, [(0.0, -0.04, 0.172), (0.0, 0.033, 0.172)], 0.009, n=4)


@piece("Torso01")
def torso():
    p = school.Prop("SL_Torso_01")
    _torso_shell(p)
    _neck_and_head(p)
    organs = (("Lungs", _lungs, 0.43), ("Heart", _heart, 0.37), ("Liver", _liver, 0.30), ("Stomach", _stomach, 0.29),
              ("Intestines", _intestines, 0.17))
    for role, build, z in organs:
        with p.part(role, pivot=(0.0, -0.04, z), kind="slide", axis="y", limit=-0.20):
            build(p)
    return p


# ---- the planets ----------------------------------------------------------------------------------------------------------------

def _ball(p, centre, radius, colours, n=10):
    """A planet: five bands from pole to pole, in one colour or one colour per band."""
    x, y, z = centre
    steps = (-1.45, -0.9, -0.3, 0.3, 0.9, 1.45)
    rings = [school.kit.ring("z", z + radius * sin(a), school.kit.oval(x, y, radius * cos(a), radius * cos(a), n=n))
             for a in steps]
    bands = [colours] * 5 if isinstance(colours, str) else list(colours)
    school.kit.skin(p, rings, bands + [bands[0], bands[-1]])


def _tilted_ring(p, centre, inner, outer, colour, lean=0.45, n=14):
    """Saturn's ring: a thin flat band round a planet, tipped about X."""
    turn = Matrix.Rotation(lean, 3, "X")
    ring = []
    for radius, z in ((inner, -0.0015), (outer, -0.0015), (outer, 0.0015), (inner, 0.0015)):
        ring.append([Vector(centre) + turn @ Vector((radius * cos(2 * pi * k / n), radius * sin(2 * pi * k / n), z))
                     for k in range(n)])
    school.kit.skin(p, ring, colour, loop=True)


BRASS = "gold"
# name, orbit radius, arm height, angle, planet radius, band colours
PLANETS = (
    ("Mercury", 0.076, 0.300, 2.6, 0.012, "office_grey"),
    ("Venus", 0.108, 0.278, 0.5, 0.018, "fabric_mustard"),
    (EARTH, 0.146, 0.256, 4.2, 0.020, ("paint_white", "water_blue", LEAF, "water_blue", "paint_white")),
    ("Mars", 0.182, 0.234, 1.5, 0.016, "rust"),
    ("Jupiter", 0.235, 0.212, 5.4, 0.044, ("tan", LIVER, CREAM, CLAY, "tan")),
    (SATURN, 0.305, 0.190, 3.3, 0.036, (BUTTER, CREAM, BUTTER, HORN, BUTTER)),
    ("Uranus", 0.362, 0.168, 0.9, 0.027, "tile_blue"),
    ("Neptune", 0.405, 0.146, 4.9, 0.026, BLUE))
SUN_HEIGHT = 0.40


def _orrery_base(p):
    wood = "wood_dark"
    school.lib.lathe(p, wood, [(0.0, 0.135), (0.018, 0.135), (0.032, 0.105), (0.05, 0.04)], n=14)
    school.lib.lathe(p, BRASS, [(0.045, 0.062), (0.052, 0.072), (0.098, 0.072), (0.106, 0.05), (0.115, 0.02)], n=14)
    for z, radius, teeth in ((0.062, 0.096, 16), (0.086, 0.084, 14)):
        cog = [((radius if k % 4 < 2 else radius * 0.88) * cos(pi * k / (2 * teeth)),
                (radius if k % 4 < 2 else radius * 0.88) * sin(pi * k / (2 * teeth))) for k in range(4 * teeth)]
        school.lib.prism(p, "copper", cog, z, z + 0.008)
    school.lib.lathe(p, BRASS, [(0.11, 0.008), (SUN_HEIGHT - 0.04, 0.008)], n=8)
    _ball(p, (0.0, 0.0, SUN_HEIGHT), 0.050, YELLOW, n=12)


def _planet_arm(p, name, orbit, height, angle, radius, colours):
    way = Vector((cos(angle), sin(angle), 0.0))
    end = way * orbit
    school.lib.lathe(p, BRASS, [(height - 0.008, 0.015), (height + 0.008, 0.015)], n=8)
    school.bent_tube(p, BRASS, [(way.x * 0.008, way.y * 0.008, height), (end.x, end.y, height),
                                (end.x, end.y, SUN_HEIGHT - radius * 0.8)], 0.0035, bend=0.015, n=5)
    centre = (end.x, end.y, SUN_HEIGHT)
    _ball(p, centre, radius, colours, n=8 if radius < 0.025 else 10)
    if name == SATURN:
        _tilted_ring(p, centre, radius * 0.95, radius * 1.75, HORN)
    if name == EARTH:
        side = Vector((-way.y, way.x, 0.0))
        moon = Vector(centre) + side * 0.030 + Vector((0, 0, 0.026))
        school.lib.sweep(p, BRASS, [Vector(centre), moon], 0.0018, n=4)
        _ball(p, moon, 0.007, "office_grey", n=6)


@piece("SolarSystem01")
def orrery():
    p = school.Prop("SL_SolarSystem_01")
    _orrery_base(p)
    for name, orbit, height, angle, radius, colours in PLANETS:
        with p.part(name, pivot=(0.0, 0.0, height), kind="spin", axis="z", limit=360):
            _planet_arm(p, name, orbit, height, angle, radius, colours)
    return p


@piece("SolarSystem02")
def hanging_planets():
    p = school.Prop("SL_SolarSystem_02")
    school.lib.sweep(p, OAK, [(-0.95, 0.0, -0.10), (0.95, 0.0, -0.10)], 0.012, n=8)
    for x in (-0.80, 0.80):
        school.lib.lathe(p, IRON, [(-0.012, 0.03), (0.0, 0.03)], centre=(x, 0.0), n=8)
        school.lib.sweep(p, IRON, [(x, 0.0, -0.008), (x, 0.0, -0.095)], 0.004, n=4)
    # name, x, how low, radius
    hung = (("Sun", -0.83, 0.34, 0.11), ("Mercury", -0.64, 0.45, 0.025), ("Venus", -0.52, 0.36, 0.038),
            (EARTH, -0.37, 0.52, 0.042), ("Mars", -0.22, 0.40, 0.032), ("Jupiter", 0.02, 0.56, 0.11),
            (SATURN, 0.34, 0.44, 0.085), ("Uranus", 0.64, 0.54, 0.058), ("Neptune", 0.85, 0.38, 0.056))
    paint = {row[0]: row[5] for row in PLANETS}
    paint["Sun"] = YELLOW
    for name, x, low, radius in hung:
        school.lib.sweep(p, "paper", [(x, 0.0, -0.10), (x, 0.0, -low + radius * 0.9)], 0.002, n=3)
        _ball(p, (x, 0.0, -low), radius, paint[name], n=10)
        if name == SATURN:
            _tilted_ring(p, (x, 0.0, -low), radius * 0.95, radius * 1.7, HORN, lean=0.35)
    return p


# ---- hamster cages --------------------------------------------------------------------------------------------------------------

WIRE, STRAW = "metal_galv", "straw"


def _tray(p, colour, lo, hi, wall=0.012):
    def ring(inset, z):
        outline = school.kit.rrect(lo[0] + inset, hi[0] - inset, lo[1] + inset, hi[1] - inset, max(0.04 - inset, 0.004), seg=2)
        return school.kit.ring("z", z, outline)

    school.kit.skin(p, [ring(0.012, lo[2]), ring(0, hi[2]), ring(wall, hi[2]), ring(wall + 0.01, lo[2] + wall)], colour)


def _wire(p, a, b, radius=0.0025):
    school.lib.sweep(p, WIRE, [a, b], radius, n=3)


def _hamster_wheel(p, centre, radius=0.11, width=0.07):
    """A running wheel open to the front: two hoops, rungs round them and a spoked back; it spins on its axle."""
    x, y, z = centre
    school.lib.sweep(p, IRON, [(x, y + width / 2 + 0.035, z), (x, y - 0.005, z)], 0.006, n=6)
    with p.part("Wheel", pivot=centre, kind="spin", axis="y", limit=360):
        for dy in (-width / 2, width / 2):
            school.cloth.hoop(p, ORANGE, (x, y + dy, z), radius, 0.006, (0.0, 1.0, 0.0), n=16)
        for k in range(16):
            a = 2 * pi * k / 16
            at = Vector((x + radius * cos(a), y, z + radius * sin(a)))
            school.lib.sweep(p, ORANGE, [at - Vector((0, width / 2, 0)), at + Vector((0, width / 2, 0))], 0.0045, n=3)
        for k in range(4):
            a = pi * k / 2 + 0.4
            way = Vector((cos(a), 0.0, sin(a)))
            hub = Vector((x, y + width / 2, z))
            school.lib.sweep(p, ORANGE, [hub + way * 0.015, hub + way * radius], 0.006, n=4)
        school.kit.disc(p, ORANGE, (x, y + width / 2, z), 0.018, 0.012, n=8)


def _wheel_stand(p, centre, floor):
    x, y, z = centre
    back = y + 0.07
    school.bent_tube(p, IRON, [(x, back, floor + 0.01), (x, back, z), (x, back - 0.008, z)], 0.008, n=6)
    school.block(p, IRON, (x - 0.06, back - 0.025, floor - 0.002), (x + 0.06, back + 0.02, floor + 0.012), cut=0.004)


def _hut(p, x0, x1, y0, y1, floor):
    """A little wooden house with a pitched roof and a round door."""
    z1 = floor + 0.075
    school.kit.block(p, OAK, (x0, y0, floor - 0.002), (x1, y1, z1), r=0.008, bev=0.003)
    mid = (x0 + x1) / 2
    door = school.kit.oval(mid, floor + 0.026, 0.028, 0.03, n=10)
    school.kit.painted(p, "shadow", door, [], lambda u, v: (u, y0 - 0.0008, v), (0, -1, 0))
    for side, end in ((x0 - 0.012, mid + 0.004), (x1 + 0.012, mid - 0.004)):
        slope = [(side, z1 - 0.004), (side, z1 + 0.008), (end, z1 + 0.058), (end, z1 + 0.044)]
        over = 0.012 if side < mid else 0.0132                  # the two ends must not lie in one plane at the ridge
        school.lib.prism(p, "barn_red", slope, y0 - over, y1 + over, plane="y")
    school.lib.prism(p, OAK, [(x0 + 0.004, z1 - 0.003), (x1 - 0.004, z1 - 0.003), (mid, z1 + 0.046)],
                     y0 + 0.002, y1 - 0.002, plane="y")


def _bedding(p, x, y, floor, wide):
    school.lib.lathe(p, STRAW, [(floor - 0.003, wide), (floor + 0.018, wide * 0.8), (floor + 0.034, wide * 0.35)],
                     centre=(x, y), n=9)
    for k in range(9):
        a = 2.4 * k
        at = Vector((x + wide * 0.6 * cos(a), y + wide * 0.6 * sin(a), floor + 0.004))
        school.lib.sweep(p, "hay", [at, at + Vector((0.035 * cos(a * 2), 0.035 * sin(a * 2), 0.018))], 0.004, n=3)


def _bars(p, z0, z1):
    """The wire sides and top of the big cage, with the doorway left open in front."""
    for k in range(22):
        x = -0.357 + k * 0.034
        _wire(p, (x, 0.207, z0), (x, 0.207, z1))
        low = 0.262 if -0.11 < x < 0.08 else z0
        _wire(p, (x, -0.207, low), (x, -0.207, z1))
        if k % 2 == 0 and k:
            _wire(p, (x, -0.207, z1), (x, 0.207, z1))
    for k in range(1, 12):
        y = -0.207 + k * 0.0345
        for x in (-0.357, 0.357):
            _wire(p, (x, y, z0), (x, y, z1))
    for z in (0.262, z1):
        school.cloth.tube(p, WIRE, [(-0.357, -0.207, z), (0.357, -0.207, z)], 0.0045, n=4)
        school.cloth.tube(p, WIRE, [(-0.357, 0.207, z), (0.357, 0.207, z)], 0.0045, n=4)
        for x in (-0.357, 0.357):
            school.cloth.tube(p, WIRE, [(x, -0.207, z), (x, 0.207, z)], 0.0045, n=4)


def _cage_door(p, z0):
    with p.part("Door", pivot=(-0.11, -0.213, z0), axis="x", limit=100):
        for x in (-0.108, -0.079, -0.047, -0.015, 0.017, 0.049, 0.078):
            _wire(p, (x, -0.214, z0), (x, -0.214, 0.266), 0.003)
        for z in (z0, 0.266):
            school.lib.sweep(p, ORANGE, [(-0.112, -0.214, z), (0.082, -0.214, z)], 0.006, n=6)
        school.block(p, ORANGE, (-0.03, -0.228, 0.256), (0.0, -0.212, 0.272), cut=0.004)


def _bottle_on_side(p):
    x = 0.384
    school.lib.lathe(p, "clear_water", [(0.125, 0.012), (0.14, 0.027), (0.255, 0.027), (0.268, 0.012)], centre=(x, -0.07), n=8)
    school.lib.lathe(p, BLUE, [(0.108, 0.014), (0.127, 0.016)], centre=(x, -0.07), n=8)
    school.bent_tube(p, WIRE, [(x, -0.07, 0.112), (x, -0.07, 0.085), (0.31, -0.07, 0.065)], 0.0055, bend=0.02, n=6)
    for z in (0.155, 0.235):
        school.cloth.tube(p, IRON, [(0.357, -0.07, z), (x - 0.02, -0.07, z)], 0.006, n=4)


@piece("HamsterCage01")
def hamster_cage():
    p = school.Prop("SL_HamsterCage_01")
    _tray(p, BLUE, (-0.375, -0.225, 0.0), (0.375, 0.225, 0.09))
    floor = 0.012
    _bars(p, 0.084, 0.37)
    _cage_door(p, 0.096)
    wheel = (0.19, 0.08, floor + 0.135)
    _wheel_stand(p, wheel, floor)
    _hamster_wheel(p, wheel)
    _bottle_on_side(p)
    _hut(p, -0.30, -0.16, 0.04, 0.16, floor)
    _bedding(p, -0.23, -0.09, floor, 0.085)
    school.lib.lathe(p, CLAY, [(floor - 0.002, 0.032), (floor + 0.026, 0.045), (floor + 0.026, 0.035),
                                       (floor + 0.012, 0.026)], centre=(0.03, -0.12), n=10)
    school.lib.lathe(p, "corn_cob", [(floor + 0.008, 0.026), (floor + 0.022, 0.012)], centre=(0.03, -0.12), n=8)
    return p


@piece("HamsterCage02")
def hamster_tank():
    p = school.Prop("SL_HamsterCage_02")
    base, floor = "tractor_green", 0.012
    _tray(p, base, (-0.31, -0.20, 0.0), (0.31, 0.20, 0.07))
    for out, y in ((-1, -0.19), (1, 0.19)):
        school.kit.pane(p, "y", y, school.kit.rrect(-0.29, 0.29, 0.066, 0.30, 0.004, seg=1), out)
    for out, x in ((-1, -0.299), (1, 0.299)):
        school.kit.pane(p, "x", x, school.kit.rrect(-0.182, 0.182, 0.066, 0.30, 0.004, seg=1), out)
    for x in (-0.296, 0.296):
        for y in (-0.187, 0.187):
            school.block(p, base, (x - 0.008, y - 0.008, 0.06), (x + 0.008, y + 0.008, 0.30))
    slots = [(None, school.kit.rrect(-0.20 + k * 0.06, -0.17 + k * 0.06, -0.13, 0.13, 0.01, seg=1)) for k in range(7)]
    lid = school.kit.rrect(-0.31, 0.31, -0.20, 0.20, 0.03, seg=2)
    school.kit.painted(p, base, lid, slots, lambda u, v: (u, v, 0.325), (0, 0, 1), depth=(0, 0, -0.028))
    wheel = (0.14, 0.06, floor + 0.135)
    _wheel_stand(p, wheel, floor)
    _hamster_wheel(p, wheel)
    _hut(p, -0.25, -0.11, 0.0, 0.11, floor)
    _bedding(p, -0.07, -0.08, floor, 0.07)
    pipe = [(-0.24, 0.028), (-0.23, 0.034), (-0.11, 0.034), (-0.10, 0.028), (-0.11, 0.025), (-0.23, 0.025)]
    school.lib.lathe(p, ORANGE, pipe, centre=(-0.12, floor + 0.032), axis="x", n=10, wrap=True)
    return p


# ---- the fish tank --------------------------------------------------------------------------------------------------------------

def _fish(p, at, colour, way):
    """A small fish 7 cm long, nose toward `way` (+1 or -1 along X)."""
    x, y, z = at
    rows = ((-0.030, 0.004, 0.006), (-0.012, 0.009, 0.017), (0.008, 0.012, 0.022), (0.028, 0.008, 0.013), (0.038, 0.002, 0.004))
    rings = [[Vector((x + way * u, y + v, z + w)) for v, w in school.lib.oval(8, a, b)] for u, a, b in rows]
    school.lib.skin(p, colour, rings)
    tail = [(x - way * 0.026, z), (x - way * 0.052, z + 0.020), (x - way * 0.044, z), (x - way * 0.052, z - 0.020)]
    school.lib.prism(p, colour, tail, y - 0.0015, y + 0.0015, plane="y")
    for side in (-1, 1):
        school.block(p, BLACK, (x + way * 0.022 - 0.003, y + side * 0.0085 - 0.0025, z + 0.002),
                     (x + way * 0.022 + 0.003, y + side * 0.0085 + 0.0025, z + 0.008))


def _plant(p, x, y, z0, tall, colour):
    for k in range(5):
        a = 2 * pi * k / 5 + x * 9
        lean = Vector((cos(a) * 0.035, sin(a) * 0.022, 0.0))
        top = tall * (1.0 - 0.09 * k)
        path = [Vector((x, y, z0)), Vector((x, y, z0 + top * 0.55)) + lean * 0.5, Vector((x, y, z0 + top)) + lean]
        school.lib.sweep(p, colour, path, (0.006, 0.008, 0.002), n=3)


def _tank_glass(p):
    for out, y in ((-1, -0.175), (1, 0.175)):
        school.kit.pane(p, "y", y, school.kit.rrect(-0.402, 0.402, 0.045, 0.425, 0.003, seg=1), out)
    for out, x in ((-1, -0.405), (1, 0.405)):
        school.kit.pane(p, "x", x, school.kit.rrect(-0.172, 0.172, 0.045, 0.425, 0.003, seg=1), out)
    for x in (-0.405, 0.405):
        for y in (-0.175, 0.175):
            school.block(p, BLACK, (x - 0.007, y - 0.007, 0.04), (x + 0.007, y + 0.007, 0.43))
    # the water line, a sheet from glass to glass
    surface = school.kit.rrect(-0.404, 0.404, -0.174, 0.174, 0.004, seg=1)
    school.kit.facet(p, "clear_water", school.kit.ring("z", 0.385, surface), (0, 0, 1))


def _gravel(p):
    school.kit.block(p, "tan", (-0.40, -0.17, 0.035), (0.40, 0.17, 0.075), r=0.01, bev=0.006, axis="z")
    for k in range(40):
        x = -0.37 + (k * 0.137) % 0.74
        y = -0.15 + (k * 0.071) % 0.30
        school.lib.lathe(p, ("tan_b", "rock", HORN)[k % 3], [(0.070, 0.014), (0.084, 0.008)], centre=(x, y), n=5)


@piece("ClassTank01")
def fish_tank():
    p = school.Prop("SL_ClassTank_01")
    for z0, z1 in ((0.0, 0.048), (0.418, 0.445)):
        outer = school.kit.rrect(-0.42, 0.42, -0.19, 0.19, 0.012, seg=1)
        hole = school.kit.rrect(-0.385, 0.385, -0.155, 0.155, 0.006, seg=1)
        school.kit.frame(p, BLACK, outer, hole, "z", z0, z1, bev=0.004)
    school.block(p, BLACK, (-0.39, -0.16, 0.012), (0.39, 0.16, 0.040))
    _tank_glass(p)
    _gravel(p)
    for x, y, tall, colour in ((-0.27, 0.07, 0.25, LEAF), (0.10, 0.09, 0.19, "leaf_dark"),
                               (0.24, -0.02, 0.15, LEAF)):
        _plant(p, x, y, 0.07, tall, colour)
    # each fish is at a plant's leaves, so that it rests against them
    _fish(p, (-0.215, 0.07, 0.262), ORANGE, 1)
    _fish(p, (0.272, -0.012, 0.19), YELLOW, -1)
    school.lib.lathe(p, "rock", [(0.065, 0.075), (0.11, 0.05), (0.135, 0.02)], centre=(-0.07, 0.02), n=7)
    school.kit.block(p, IRON, (0.27, 0.11, 0.24), (0.37, 0.172, 0.425), r=0.012, bev=0.004)
    school.bent_tube(p, IRON, [(0.32, 0.13, 0.25), (0.32, 0.13, 0.11)], 0.011, n=6)
    # the hood with its lamp
    school.kit.block(p, BLACK, (-0.42, -0.19, 0.443), (0.42, 0.19, 0.50), r=0.03, bev=0.012)
    school.block(p, "glow_white", (-0.30, -0.05, 0.437), (0.30, 0.05, 0.445))
    p.emit("light", "Lamp", pos=(0.0, 0.0, 0.42), colour="white", range=0.8, intensity=0.8, flicker=False, when="on",
           shape="point")
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
