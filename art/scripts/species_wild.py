"""Wildlife species for quadruped_builder.py (see species.py for the description format): raccoon, opossum, skunk, red fox, white-tailed deer
(doe, buck, fawn) and black bear. All face -Y, Z up, feet on z = 0, sizes in metres.

The turkey is a bird: biped_bird.py (TURKEY_TOM, TURKEY_HEN).

Eyes and nostrils come from quadruped_builder (`eyes=` picks where: EYES_FRONT for the animals that look ahead, EYES_SIDE for the ones with an eye on each
side of the head); the parts audit (audit_animals.py) lists what each species must have.
"""

import math

import common
import pet_shapes as ps
import species_farm as farm
import species_farm_dog
import species as sp_mod                                           # for tube(): this module is imported at the end of species.py, after tube exists

W, B = "paint_white", "black"
CREAM, DARK = "cream", "dark_brown"
_BACK = "AAAAC"                                                       # a coat row: the coat colour with the pale one underneath


def _hash(x, y, z):
    """A cheap deterministic pseudo-random number in 0..1 for a point (for spots)."""
    return (math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453) % 1.0


def _box(bm, *a, **k):
    common.add_box(bm, *a, **k)


# ===== Raccoon: a chunky cat-sized animal, a black mask and a ringed tail ============================================================
def _raccoon_head(c, n):
    if c.y < -0.505:
        return B                                                       # the nose
    if abs(c.z - 0.335) < 0.024 and -0.47 < c.y < -0.30:
        return B                                                       # the mask across the eyes
    if c.y < -0.375 and c.z < 0.318:
        return W                                                       # the white muzzle and cheeks
    return "fur_grey"


def _raccoon_extras(ctx):
    c = ctx.common

    def ears(bm):
        for s in (-1, 1):
            c.add_box(bm, (s * 0.055, -0.37, 0.41), (0.045, 0.02, 0.05), taper=0.5)
    ctx.make("ears", ears, lambda c_, n: "fur_grey", ["Ear_L", "Ear_R"], sub=0, smooth=False)


RACCOON = {
    "name": "Raccoon", "scale": 0.72, "body_n": 10, "head_n": 8,    # real: 0.23-0.30 m at the shoulder, 0.40-0.70 m long
    "body_keel": [0.15, 0.2, 0.2, 0.15, 0.1],
    "body": [(-0.26, 0.25, 0.09, 0.10), (-0.16, 0.27, 0.13, 0.14), (0.02, 0.27, 0.15, 0.15), (0.18, 0.27, 0.14, 0.14), (0.30, 0.25, 0.10, 0.10)],
    "head": [(-0.20, 0.33, 0.085, 0.10), (-0.28, 0.34, 0.080, 0.095), (-0.34, 0.34, 0.075, 0.09), (-0.38, 0.33, 0.075, 0.085),
          (-0.43, 0.31, 0.062, 0.066), (-0.47, 0.30, 0.050, 0.052), (-0.50, 0.295, 0.038, 0.04), (-0.52, 0.295, 0.028, 0.03)],
    "front": {"x": 0.06, "y": -0.16, "joints": (1, 3),
               "profile": [(0.20, 0.0, 0.04, 0.05), (0.13, 0.0, 0.03, 0.035), (0.08, 0.0, 0.025, 0.03), (0.03, -0.01, 0.028, 0.04), (0.0, -0.02, 0.03, 0.05)]},
    "hind": {"x": 0.07, "y": 0.20, "joints": (1, 3),             # plantigrade: the heel near the ground behind the shin, a long foot forward
              "profile": [(0.22, 0.0, 0.055, 0.07), (0.15, -0.025, 0.042, 0.05), (0.08, 0.0, 0.03, 0.035), (0.035, 0.03, 0.03, 0.04), (0.015, 0.0, 0.03, 0.045), (0.0, -0.035, 0.032, 0.06)]},
    "tail": [(0.25, 0.30, 0.05), (0.21, 0.40, 0.055), (0.16, 0.48, 0.055), (0.11, 0.53, 0.045), (0.07, 0.56, 0.03)],
    "ear_x": 0.055, "ear_y": -0.37, "ear_z": 0.41,
    "coat": lambda c, n: B if c.z < 0.045 else "fur_grey", "head_coat": _raccoon_head,
    "tail_coat": lambda c, n: B if int((c.y - 0.28) / 0.055) % 2 == 1 else "fur_grey",     # the rings
    "eyes": {"gap": 0.12, "inset": 0.55, "up": 0.30, "forward": 0.55, "size": 0.16},
    "extras": _raccoon_extras,
}


# ===== Opossum: low, a pale pointed face, big bare ears and a long bald tail =============================================================
def _possum_extras(ctx):
    c = ctx.common

    def ears(bm):
        for s in (-1, 1):
            c.add_box(bm, (s * 0.05, -0.285, 0.275), (0.05, 0.015, 0.055), taper=0.6)
    ctx.make("ears", ears, lambda c_, n: B, ["Ear_L", "Ear_R"], sub=0, smooth=False)


def _opossum_head_coat(c, n):
    if c.y < -0.455:
        return B
    return "pink" if c.y < -0.44 else W


OPOSSUM = {
    "name": "Opossum", "scale": 0.68, "body_n": 10, "head_n": 8,    # real: 0.15-0.25 m at the shoulder, 0.36-0.50 m long
    "body_keel": [0.15, 0.2, 0.2, 0.15, 0.1],
    "body": [(-0.22, 0.19, 0.06, 0.07), (-0.14, 0.21, 0.09, 0.10), (0.00, 0.21, 0.10, 0.11), (0.14, 0.20, 0.09, 0.10), (0.22, 0.18, 0.06, 0.07)],
    "head": [(-0.16, 0.22, 0.055, 0.06), (-0.22, 0.22, 0.052, 0.058), (-0.27, 0.22, 0.050, 0.055), (-0.30, 0.21, 0.050, 0.052),
          (-0.35, 0.19, 0.040, 0.04), (-0.40, 0.17, 0.030, 0.03), (-0.44, 0.16, 0.022, 0.022), (-0.46, 0.155, 0.016, 0.016)],
    "front": {"x": 0.05, "y": -0.12, "joints": (2, 4),
               "profile": [(0.18, 0.0, 0.028, 0.039, -0.017), (0.14, 0.0, 0.03, 0.035), (0.09, 0.0, 0.022, 0.025), (0.05, 0.0, 0.02, 0.022), (0.02, -0.005, 0.022, 0.03), (0.0, -0.01, 0.025, 0.04)]},
    "hind": {"x": 0.055, "y": 0.14, "joints": (1, 3),             # plantigrade: the heel near the ground behind the shin, a long foot forward
              "profile": [(0.15, 0.0, 0.04, 0.05), (0.1, -0.02, 0.03, 0.035), (0.055, 0.0, 0.022, 0.026), (0.025, 0.022, 0.022, 0.028), (0.01, 0.0, 0.022, 0.03), (0.0, -0.025, 0.024, 0.045)]},
    "tail": [(0.18, 0.22, 0.02), (0.14, 0.32, 0.017), (0.08, 0.42, 0.014), (0.03, 0.50, 0.012), (0.0, 0.55, 0.008)],
    "ear_x": 0.05, "ear_y": -0.285, "ear_z": 0.275,
    "coat": lambda c, n: "pink" if c.z < 0.03 else "grey_cat",
    "head_coat": _opossum_head_coat,
    "tail_coat": lambda c, n: "pink",
    "eyes": {"gap": 0.12, "inset": 0.48, "up": 0.30, "forward": 0.6, "size": 0.20},
    "extras": _possum_extras,
}


# ===== Skunk: black with two white stripes, a small face and a big bushy tail carried up ===============================================
def _skunk_coat(c, n):
    if n.z > 0.35 and 0.015 < abs(c.x) < 0.075 and c.z > 0.20:
        return W                                                       # the stripes down the back
    return B


def _skunk_tail(c, n):
    return W if (c.z > 0.31 or abs(c.x) < 0.02) else B


def _skunk_extras(ctx):
    c = ctx.common

    def ears(bm):
        for s in (-1, 1):
            c.add_box(bm, (s * 0.04, -0.20, 0.245), (0.03, 0.015, 0.03), taper=0.6)
    ctx.make("ears", ears, lambda c_, n: B, ["Ear_L", "Ear_R"], sub=0, smooth=False)

    def blaze(bm):                                                     # the white stripe up the face
        c.add_box(bm, (0, -0.19, 0.228), (0.022, 0.12, 0.012))
    ctx.make("blaze", blaze, lambda c_, n: W, ["Head"], sub=0, smooth=False)


SKUNK = {
    "name": "Skunk", "scale": 0.80, "body_n": 10, "head_n": 8,    # real: 0.14-0.24 m at the shoulder, 0.33-0.46 m long
    "body_keel": [0.15, 0.2, 0.2, 0.15, 0.1],
    "body": [(-0.18, 0.17, 0.06, 0.07), (-0.10, 0.18, 0.09, 0.10), (0.02, 0.18, 0.10, 0.105), (0.14, 0.18, 0.09, 0.095), (0.22, 0.17, 0.06, 0.07)],
    "head": [(-0.12, 0.20, 0.055, 0.06), (-0.17, 0.21, 0.050, 0.058), (-0.21, 0.21, 0.048, 0.055), (-0.24, 0.20, 0.048, 0.052),
          (-0.27, 0.19, 0.040, 0.04), (-0.30, 0.185, 0.030, 0.03), (-0.32, 0.18, 0.025, 0.025), (-0.335, 0.18, 0.020, 0.02)],
    "front": {"x": 0.045, "y": -0.09, "joints": (1, 3),
               "profile": [(0.12, 0.0, 0.03, 0.035), (0.08, 0.0, 0.022, 0.025), (0.05, 0.0, 0.02, 0.022), (0.02, -0.005, 0.022, 0.03), (0.0, -0.01, 0.024, 0.034)]},
    "hind": {"x": 0.05, "y": 0.11, "joints": (1, 3),             # plantigrade: the heel near the ground behind the shin, a long foot forward
              "profile": [(0.13, 0.0, 0.04, 0.05), (0.09, -0.018, 0.03, 0.034), (0.045, 0.0, 0.022, 0.026), (0.02, 0.02, 0.022, 0.028), (0.008, 0.0, 0.022, 0.03), (0.0, -0.022, 0.024, 0.042)]},
    "tail": [(0.19, 0.22, 0.035), (0.26, 0.28, 0.06), (0.34, 0.33, 0.08), (0.42, 0.36, 0.075), (0.48, 0.37, 0.04)],
    "ear_x": 0.04, "ear_y": -0.20, "ear_z": 0.245,
    "coat": _skunk_coat, "head_coat": lambda c, n: B, "tail_coat": _skunk_tail,
    "eyes": {"gap": 0.12, "inset": 0.40, "up": 0.28, "forward": 0.6, "size": 0.20},
    "extras": _skunk_extras,
}


# ===== Red fox: slim, long black legs, big ears, a white chest and a big bushy tail with a white tip ====================================
# drawn as the dogs are (species_farm_dog._dog_drawing): finer legs, a narrow muzzle under a broad brow, tall black-backed ears and the brush
_FOX_COAT = species_farm_dog._coat(
    {"A": "orange_cat", "B": W, "S": B, "E": "paint_yellow"},
    ["AABBB", "AABBB", "AAABB", "AAAAB", "AAAAA", "AAAAA", "AAAAA"], ["AABBB", "AABBB"], ["A", "AAABB", "AABBB", "AABBB"], "AAASSS", "AAASSSS",
    ["A", "A", "A", "B", "B"], ["ASAA", "SSSS"], body_caps="BA", head_caps="AB")
FOX = species_farm_dog._dog("Fox", species_farm_dog._dog_drawing(
    width=0.92, neck=(10.0, 13.0), neck_w=1.02, ruff=1.16, skull=(8.2, 12.6), muzzle=(9.8, 3.1, 5.8), stop=4.6, cheek=1.10, ears="up", ear_k=1.05, ear_inner=("B", 0.60), tail="brush",
    thick=0.84, eye=0.92, iris=True, mane=(1.06, 6.0)), 0.80, _FOX_COAT["colours"], _FOX_COAT["table"])


# ===== White-tailed deer: long legs, a long neck, a small head, big ears and a white flag of a tail (doe, buck with antlers, spotted fawn) =====
def _deer_coat(c, n):
    if c.z < 0.06:
        return B                                                       # hooves
    if n.z < -0.35 and c.z < 0.9:
        return CREAM                                                 # the pale belly
    return "tan"


def _deer_head(c, n):
    if c.y < -1.225:
        return B                                                       # the nose (the last ring's faces; their centres are at y -1.215)
    if c.y < -1.06 and c.z < 1.40:
        return CREAM
    return "tan"


def _deer_ears(ctx):
    c = ctx.common

    def ears(bm):
        for s in (-1, 1):
            c.add_box(bm, (s * 0.095, -0.815, 1.635), (0.115, 0.022, 0.20), taper=0.6, rot_deg=(0, s * 32, 0))      # big ears, held out to the sides behind the antlers' bases
    ctx.make("ears", ears, lambda c_, n: "tan", ["Ear_L", "Ear_R"], sub=0, smooth=False)


def _deer_extras(ctx):
    _deer_ears(ctx)


# The buck's antlers: a main beam sweeping up and forward from each side, a brow tine low on the beam and tines rising from it. Every set is a choice of the
# "Antlers" option (quadruped_builder Context.make): a mesh of its own on the Head bone, so the browser shows one and a game shows one (or none, shed).
# Points are counted a side, as hunters do (a "10-point" buck has five a side: the beam's tip, the brow tine and three more).
_BEAM = [(0.06, -0.84, 1.55), (0.09, -0.84, 1.69), (0.13, -0.89, 1.82), (0.15, -0.97, 1.90), (0.15, -1.05, 1.93)]      # x for the left side; mirrored for the right
_BEAM_R = [0.022, 0.02, 0.017, 0.014, 0.008]
_BROW = ((0.06, -0.84, 1.55), (0.05, -0.95, 1.61))                     # the brow tine, forward over the eye
_TINES = [((0.09, -0.84, 1.69), (0.11, -0.81, 1.85)), ((0.13, -0.89, 1.82), (0.15, -0.87, 1.99)), ((0.15, -0.97, 1.90), (0.15, -0.97, 2.05))]
_TINE_R = [0.013, 0.011, 0.005]
# (choice, points a side, part name); the 10-point is the buck's default (the antlers it always had)
ANTLER_SETS = [("Spike", 1, "Antlers_Spike"), ("Forkhorn", 2, "Antlers_Fork"), ("6-point", 3, "Antlers_6pt"), ("8-point", 4, "Antlers_8pt"), ("10-point", 5, "Antlers_10pt")]
ANTLER_DEFAULT = "10-point"


def _shrunk(points, k):
    """The points pulled towards the beam's base by k (a young buck's smaller rack on the same base)."""
    bx, by, bz = _BEAM[0]
    return [(bx + (x - bx) * k, by + (y - by) * k, bz + (z - bz) * k) for x, y, z in points]


def antler_tubes(points):
    """The tubes of one side's antlers with this many points (left side, x > 0): [(centre line, radii)]. 5 points is the set the buck always had;
    4 and 3 drop the top tines, 2 is a short beam that forks once, 1 a short straight spike."""
    if points <= 1:
        return [([_BEAM[0], (0.07, -0.845, 1.66), (0.08, -0.86, 1.77)], [0.018, 0.014, 0.006])]      # a near-straight spike, clear of the ears
    if points == 2:
        beam = _shrunk(_BEAM, 0.7)
        fork = _shrunk(list(_TINES[1]), 0.7)
        return [(beam, _BEAM_R), (_tine(*fork), _TINE_R)]
    tines = _TINES[:points - 2] + [_BROW]                              # the order the buck's antlers were always built in
    return [(list(_BEAM), _BEAM_R)] + [(_tine(*t), _TINE_R) for t in tines]


def _tine(base, tip):
    return [base, tuple((a + b) / 2 for a, b in zip(base, tip)), tip]


def _buck_extras(ctx):
    _deer_ears(ctx)
    for choice, points, part in ANTLER_SETS:
        def antlers(bm, points=points):
            for s in (-1, 1):
                for line, radii in antler_tubes(points):
                    sp_mod.tube(bm, [(s * x, y, z) for x, y, z in line], radii, n=5 if len(line) == len(_BEAM) else 4)
        ctx.make(part, antlers, lambda c_, n: "horn_cream", ["Head"], sub=0, smooth=False, option=("Antlers", choice, choice == ANTLER_DEFAULT, "None (shed)"))


def _fawn_coat(c, n):
    base = _deer_coat(c, n)
    if base == "tan" and c.z > 0.5 and _hash(round(c.x * 18), round(c.y * 18), round(c.z * 18)) > 0.82:
        return W                                                       # the spots
    return base


_DEER_TUBE = {                        # the swept-tube deer the buck and the fawn are still built from
    "name": "DeerDoe", "scale": 0.82, "body_n": 10, "head_n": 8,      # real: 0.80-1.00 m at the shoulder, a trunk about as long as it is tall (docs/assets/briefs/animals.md)
    "body_keel": [0.25, 0.35, 0.35, 0.25, 0.15, 0.1, 0.1],
    "body": [(-0.66, 0.96, 0.13, 0.20), (-0.50, 0.99, 0.17, 0.27), (-0.25, 0.99, 0.19, 0.275), (0.05, 0.99, 0.18, 0.24), (0.35, 1.00, 0.18, 0.23),
             (0.55, 0.99, 0.16, 0.21), (0.66, 0.97, 0.11, 0.16)],
    # a long neck that carries the head well above the back, a long narrow muzzle
    "head": [(-0.56, 1.10, 0.11, 0.16), (-0.70, 1.28, 0.09, 0.14), (-0.80, 1.45, 0.08, 0.12), (-0.86, 1.52, 0.08, 0.11),
             (-0.98, 1.48, 0.07, 0.09), (-1.10, 1.41, 0.058, 0.068), (-1.19, 1.37, 0.05, 0.055), (-1.24, 1.35, 0.043, 0.046)],
    "front": {"x": 0.10, "y": -0.48, "joints": (2, 4),
               "profile": [(0.909, 0.0, 0.067, 0.099, -0.035), (0.8, 0.0, 0.07, 0.09), (0.5, 0.0, 0.045, 0.055), (0.28, 0.0, 0.032, 0.036), (0.1, 0.0, 0.032, 0.036), (0.0, -0.01, 0.035, 0.05)]},
    "hind": {"x": 0.11, "y": 0.48, "joints": (3, 5),
              "profile": [(0.928, 0.0, 0.081, 0.132, -0.038), (0.86, 0.0, 0.085, 0.12), (0.6, -0.089, 0.05, 0.07), (0.4, 0.1, 0.034, 0.04), (0.22, 0.063, 0.03, 0.034), (0.08, 0.02, 0.032, 0.036), (0.0, 0.0, 0.035, 0.05)]},
    "tail": [(1.05, 0.64, 0.035), (0.99, 0.71, 0.05), (0.90, 0.75, 0.05), (0.83, 0.76, 0.03)],
    "ear_x": 0.10, "ear_y": -0.86, "ear_z": 1.62,
    "coat": _deer_coat, "head_coat": _deer_head, "tail_coat": lambda c, n: W if n.z < 0.2 else "tan",
    "eyes": {"gap": 0.13, "inset": 0.55, "up": 0.30, "forward": 0.2, "size": 0.14},
    "extras": _deer_extras,
}


# ===== The doe, drawn again in centimetres on pet_shapes' planes (0.92 m at the withers): a thin upright neck, a fine long face, huge ears =====
def _doe():
    d = {
        "body": farm._trunk([(-46, 76, 56, 8, 0.45, 0.66, 0.34), (-36, 92, 51, 11, 0.30, 0.66, 0.34), (-22, 93, 50, 14.5, 0.28, 0.62, 0.34), (-4, 94, 53, 16, 0.34, 0.62, 0.34),
                             (16, 96, 59, 14, 0.36, 0.66, 0.34), (34, 96, 66, 14.5, 0.36, 0.68, 0.32), (50, 82, 70, 6, 0.45, 0.66, 0.34)]),
        "hide": [((-49, 119), (-56, 107), 4.4, 0.5, 0.68, 0.32), ((-44, 112.5), (-55.5, 99), 5.0, 0.45, 0.66, 0.34), ((-40, 103), (-54, 87), 5.9, 0.40, 0.66, 0.34),
                 ((-36, 95), (-52.5, 75), 7.8, 0.34, 0.64, 0.36), ((-31, 92.5), (-46, 60), 11, 0.28, 0.62, 0.36), ((-23, 93), (-31, 50), 14.5, 0.28, 0.60, 0.34),
                 ((-11, 93), (-12, 51), 16, 0.34, 0.62, 0.34), ((3, 94), (4, 53), 16, 0.36, 0.62, 0.34), ((18, 96), (18, 59), 14.5, 0.36, 0.66, 0.34),
                 ((34, 96), (32, 63), 14.5, 0.34, 0.68, 0.32), ((45, 91), (43, 68), 11.5, 0.38, 0.68, 0.30), ((50.5, 82), (48.5, 72), 4.5, 0.45, 0.66, 0.34)],
        "muscles": ((20, 66, 6, 10, -1.5),),
        "neck": [(-39, 76, 9, 16, 40), (-47, 96, 5.0, 8, 62), (-50, 111, 4.0, 6.5, 60)],
        "head": farm._skull([(-45, 119, 105, 4.8), (-50, 123.5, 103.5, 6.7), (-56, 121.5, 102, 7.0), (-63, 114.5, 100, 4.9), (-68.5, 110.5, 98.5, 3.9), (-74, 108, 97, 4.0), (-77, 106, 98.5, 3.1)]),
        "ears": [((4.8, -49.5, 119.5), (1.7, 1.2, -1.6), (-0.6, 0.8, 0)), ((8.1, -48.1, 124), (2.5, 1.9, -2.3), (-0.48, 0.64, 0)), ((11.4, -46.7, 128.5), (2.7, 2, -2.5), (-0.36, 0.48, 0)),
                 ((14.4, -45.5, 132.7), (1.9, 1.4, -1.8), (-0.24, 0.33, 0)), ((17, -44.4, 136.2), (0.3, 0.2, -0.2), (-0.15, 0.2, 0))],
        "ear_inner": ("P", 0.62),
        "tail": [(46, 88, 2.6), (51.5, 86, 4.2), (54.5, 78, 4.8), (55.5, 70, 3.8), (55, 63, 1.2)],
        "eyes": farm._side_eyes(8, -56.5, 115.5, 2.3, rim=0.55, rim_c="C", out=60),
        "nose": (3.2, 3.4, 0.9, "K"), "feet": "cloven", "mouth": "own", "gait_leg": 55.0,
        "more": [farm._chin(2.7, 99.3, 2.0, -74.5, -65, 1.8, "C")],
        **farm._legs(8, -25, [(72, 4, 2.5, 6, -4), (64, 1, 3.6, 8.5, 3.2), (55, -1, 4.6, 8, 2.4), (48, 0, 4.5, 6, 0.8), (40, 0.6, 3.2, 3.9), (29, 0.2, 2.4, 2.9), (18, 0, 1.8, 2.1), (9, -0.2, 2.2, 2.6), (5, -1.2, 2.1, 2.5), (0, -2, 2.7, 3.4)],
                     7.5, 37, [(86, 0, 2.5, 7, -2), (76, -2, 4.6, 12, 3.8), (66, -6, 5.5, 12, 2.4), (56, -9, 5, 8.5, 0.8), (46, -2, 3.6, 5.8), (38, 7, 2.5, 3.8), (26, 4.5, 1.9, 2.3), (10, 0.5, 2.2, 2.7), (5, -0.6, 2.1, 2.5), (0, -1.6, 2.7, 3.3)], roots=(1, 1)),
    }
    head = [_BACK, _BACK, _BACK, "DAACC", "CCCCC", "KCCCC"]                     # a dark bridge, a white band behind the black nose and a white throat
    coat = {"hide": [_BACK] * 2 + ["AAAAA"] * 3 + [_BACK] * 4 + ["AACCC"] * 2, "body": [_BACK] * 6, "neck": [_BACK] * 2, "head": head, "head_caps": "AC",
            "front": ["A"] * 8 + ["F"], "hind": ["A"] * 8 + ["F"], "tail": ["AAWWWW"] * 4, "ears": ["AAAA"] * 3 + ["DDDD"]}
    return ps.pet("DeerDoe", {"A": "tan", "C": CREAM, "D": "brown_coat", "F": DARK, "K": "rubber", "P": CREAM, "W": W, "H": "enamel_white"}, d, coat)


DEER_DOE = _doe()

DEER_BUCK = dict(_DEER_TUBE, name="DeerBuck", scale=0.86, extras=_buck_extras,                 # heavier in the chest and neck than the doe
                 body=[(-0.66, 0.97, 0.14, 0.21), (-0.50, 1.00, 0.19, 0.285), (-0.25, 1.00, 0.21, 0.29), (0.05, 0.99, 0.20, 0.25), (0.35, 1.00, 0.19, 0.235),
                       (0.55, 0.99, 0.165, 0.21), (0.66, 0.97, 0.11, 0.16)])
DEER_FAWN = dict(_DEER_TUBE, name="DeerFawn", scale=0.50, coat=_fawn_coat)


# ===== Black bear (0.9 m at the shoulder), drawn in centimetres: heavy, a low hump over the shoulders, a broad skull, a pale muzzle, flat clawed feet =====
_PAWS = (("Front", 15.0, -34.0, 8.0, 11.5), ("Hind", 15.5, 36.0, 8.2, 12.5))    # each pair's foot: the bone, x, y of the sole's middle, half width, half length


def _claw(p, bm, at, front):
    """One claw: a small four-sided hook whose base is sunk in the toe at y = front and whose point reaches the ground ahead of it."""
    from mathutils import Vector
    base = [Vector((at + u, front + 1.8, z)) * ps.CM for u, z in ((-1.0, 3.6), (1.0, 3.6), (0.0, 1.4))]
    vs = [bm.verts.new(q) for q in (*base, Vector((at, front - 3.4, 0.4)) * ps.CM)]
    for face in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)):
        p.face(bm, tuple(vs[i] for i in face), "N")


def _claws(ctx, p, _tree):
    """Three claws a paw, each paw's set a part of its own on that foot's bone, so a step does not drag them towards the other feet."""
    for kind, x, y, hx, hd in _PAWS:
        for s, side in ((1, "L"), (-1, "R")):
            def build(bm, s=s, x=x, y=y, hx=hx, hd=hd):
                p.begin()
                for t in (-0.6, 0.0, 0.6):
                    _claw(p, bm, s * x + t * hx, y - hd * (1.15 if math.isclose(t, 0.0) else 1.0))
                import bmesh
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            ctx.make(f"claws_{kind.lower()}_{side.lower()}", build, p.next, [f"{kind}Foot_{side}"], sub=0, smooth=False)


def _bear():
    d = {
        "body": farm._trunk([(-52, 80, 54, 13, 0.45, 0.66, 0.34), (-38, 86, 40, 20, 0.34, 0.66, 0.34), (-16, 94, 34, 26, 0.30, 0.62, 0.34), (8, 89, 34, 28, 0.36, 0.62, 0.34),
                             (32, 90, 35, 27, 0.40, 0.64, 0.34), (50, 84, 41, 22, 0.40, 0.68, 0.32), (62, 66, 52, 9, 0.50, 0.66, 0.34)]),
        "hide": [((-56, 85), (-62, 58), 13.0, 0.44, 0.68, 0.32), ((-47, 86), (-54, 50), 16.0, 0.42, 0.66, 0.34), ((-37, 88.5), (-47, 43), 19.5, 0.36, 0.64, 0.36),
                 ((-27, 92), (-36, 37), 23, 0.30, 0.62, 0.34), ((-15, 94.5), (-19, 34), 26, 0.30, 0.62, 0.34), ((0, 89.5), (-1, 34), 28, 0.36, 0.62, 0.34),
                 ((16, 88.5), (16, 34.5), 28.5, 0.38, 0.62, 0.34), ((32, 90.5), (32, 35), 27.5, 0.40, 0.64, 0.34), ((46, 86), (46, 39), 25, 0.40, 0.68, 0.32),
                 ((57, 77), (55, 45), 19, 0.42, 0.68, 0.30), ((63, 66), (60, 52), 8, 0.50, 0.66, 0.34)],
        "muscles": ((14, 45, 8, 12, -1.5),),
        "neck": [(-36, 65, 18, 22, 20), (-50, 70, 13, 16, 15), (-58, 72, 10, 13, 10)],
        "head": farm._skull([(-50, 85.5, 57, 13.2), (-57.5, 89, 55, 15.6), (-65.5, 86, 54, 14.8), (-71, 75, 51.5, 8.8), (-76.5, 71.5, 51.5, 7.5), (-84, 68.5, 52, 6.8), (-88.5, 65.5, 54.5, 5.0)]),
        "ears": [((10.4, -56.5, 85), (4.0, 2.4, -1.4), (-1.4, 2.4, 0)), ((12.0, -56, 91), (4.5, 2.7, -1.8), (-1.4, 2.3, 0)), ((13.2, -55.8, 95.5), (3.6, 2.2, -1.4), (-1.2, 2.0, 0)),
                 ((13.8, -55.6, 98.5), (1.4, 0.8, -0.5), (-0.6, 1.0, 0))],
        "ear_inner": ("D", 0.58),
        "tail": [(60, 68, 4.0), (65, 64, 3.6), (67.5, 58, 1.6)],
        "eyes": farm._side_eyes(10, -68, 78.5, 1.7, out=36, glint=0.36, iris="E", rim=0.4, rim_c="K", pupil=(0.7, 0.7)),
        "nose": (4.2, 4.2, 2.4, "K"), "feet": "paw", "mouth": "own", "gait_leg": 50.0,
        "more": [_claws, farm._chin(4.6, 54.6, 3.2, -84.5, -74, 1.0, "C")],
        **farm._legs(15, -30, [(70, 2, 4, 10, -5), (60, 0, 8.6, 15, 1.2), (50, -1, 10, 13.5, 1), (40, 0, 9.4, 11.5), (31, 0, 8.2, 9.6), (22, -0.5, 7.4, 8.4), (14, -1, 7.1, 8.3), (8, -1.5, 7.5, 9), (4, -4, 8.2, 11), (0, -4, 8.0, 11.5)],
                     15.5, 40, [(78, 2, 4, 12, -5), (68, 0, 10, 19, 1.6), (56, -4, 11.6, 18.5, 0.8), (44, -6, 10.4, 14), (32, -2, 8.6, 10.6), (22, 3, 7.3, 8.6), (14, 3, 7.3, 8.8), (8, 0, 7.6, 9.5), (4, -4, 8.2, 12), (0, -4, 8.2, 12.5)], roots=(1, 1)),
    }
    head = ["A", "A", "AAACC", "C", "C", "C"]                                        # the muzzle pale from the stop, a paler brow spot above it
    coat = {"hide": ["A"] * 10, "body": ["A"] * 6, "neck": ["A"] * 2, "head": head, "head_caps": "AC", "front": ["A"] * 9, "hind": ["A"] * 9,
            "tail": ["A"] * 2, "ears": ["A"] * 3}
    return ps.pet("Bear", {"A": "hair_black", "C": "tan", "D": DARK, "K": "rubber", "E": DARK, "N": "horn_cream", "H": "enamel_white"}, d, coat)


BEAR = _bear()


WILD = {"raccoon": RACCOON, "opossum": OPOSSUM, "skunk": SKUNK, "fox": FOX, "deer_doe": DEER_DOE, "deer_buck": DEER_BUCK, "deer_fawn": DEER_FAWN, "bear": BEAR}
