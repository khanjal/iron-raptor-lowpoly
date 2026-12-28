"""Wildlife species for quadruped_builder.py (see species.py for the description format): raccoon, opossum, skunk, red fox, white-tailed deer
(doe, buck, fawn) and black bear. All face -Y, Z up, feet on z = 0, sizes in metres.

The turkey is a bird: biped_bird.py (TURKEY_TOM, TURKEY_HEN).

Eyes and nostrils come from quadruped_builder (`eyes=` picks where: EYES_FRONT for the animals that look ahead, EYES_SIDE for the ones with an eye on each
side of the head); the parts audit (audit_animals.py) lists what each species must have.
"""

import math

import pet_shapes as ps
import leg_weld
import species_critters
import species_farm as farm
import species_farm_dog
import species as sp_mod                                           # for tube(): this module is imported at the end of species.py, after tube exists

W, B = "paint_white", "black"
CREAM, DARK = "cream", "dark_brown"
_BACK = "AAAAC"                                                       # a coat row: the coat colour with the pale one underneath


def _nostrils(x, y, z, size):
    return farm._pebbles("nostrils", [((s * x, y, z), (size, size * 1.2, size * 0.8)) for s in (1, -1)], "K", ["Head"])


def _chin(half, top, depth, y0, y1, rise, letter):
    """The lower lip under a dark line: half its width, top its height at the front (y0), rise how much higher it is at the back (y1)."""
    def make(ctx, p, _tree):
        from mathutils import Vector

        def build(bm):
            p.begin()
            for colour, share, high, low in (("K", 1.0, 0.0, 0.7), (letter, 0.93, 0.42, 1.0)):
                rings = []
                for y, narrow, up in ((y1, 0.80, rise), (y0, 1.0, 0.0)):
                    w, a, b = half * share * narrow, top + up - depth * high, top + up - depth * low
                    rings.append([Vector(q) * ps.CM for q in ((w, y, a), (w * 0.8, y, b), (-w * 0.8, y, b), (-w, y, a))])
                p.loft(bm, rings, [colour], colour * 2)
        ctx.make("mouth", build, p.next, ["Head"], sub=0, smooth=False)
    return make


# ===== Red fox: slim, long black legs, big ears, a white chest and a big bushy tail with a white tip ====================================
# drawn as the dogs are (species_farm_dog._dog_drawing): finer legs, a narrow muzzle under a broad brow, tall black-backed ears and the brush
_FOX_COAT = species_farm_dog._coat(
    {"A": "orange_cat", "B": W, "S": B, "E": "paint_yellow"},
    ["AABBB", "AABBB", "AAABB", "AAAAB", "AAAAA", "AAAAA", "AAAAA"], ["AABBB", "AABBB"], ["A", "AAABB", "AABBB", "AABBB"], "AAASSS", "AAASSSS",
    ["A", "A", "A", "B", "B"], ["ASAA", "SSSS"], body_caps="BA", head_caps="AB")
FOX = species_farm_dog._dog("Fox", species_farm_dog._dog_drawing(
    width=0.92, neck=(10.0, 13.0), neck_w=1.02, ruff=1.16, skull=(8.2, 12.6), muzzle=(9.6, 3.1, 5.8), stop=3.4, depth=(0.50, 0.25), cheek=1.10, ears="up", ear_k=1.05, ear_inner=("B", 0.60), tail="brush",
    thick=0.84, eye=0.92, nose=0.75, iris=True, mane=(1.06, 6.0), lids=0.0, lid={"flat": 0.54, "roll": {"deep": 2.6, "turn": 134.0, "back": 3.5, "sunk": 1.0, "out": 1.525, "gap": 0.25, "plain": True}},
    lash=("tash_black", "fur_grey")), 0.80, _FOX_COAT["colours"], _FOX_COAT["table"])
FOX["bib"] = (((-0.15, 0.448), (-0.186, 0.465), (-0.256, 0.525)), "orange_cat", W)          # the white chest's edge over the shoulder goes on in the line of the ruff's
FOX["under_coat"] = 0.0375                                            # the throat is three skins, one in the other: what is hidden takes the colour over it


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


def _antlers(ctx, _p, _tree):
    """The antler sets on the new skull: the lines above are drawn about the base of a beam (_BEAM[0]); here that base is set into the crown, in front of the ears."""
    bx, by, bz = _BEAM[0]
    for choice, points, part in ANTLER_SETS:
        def build(bm, points=points):
            for s in (-1, 1):
                for line, radii in antler_tubes(points):
                    path = [(s * (0.032 + (x - bx) * 1.35), -0.516 + (y - by) * 0.82, 1.215 + (z - bz) * 0.82) for x, y, z in line]
                    sp_mod.tube(bm, path, [r * 0.92 for r in radii], n=4)
        ctx.make(part, build, lambda c_, n: "horn_cream", ["Head"], sub=0, smooth=False, option=("Antlers", choice, choice == ANTLER_DEFAULT, "None (shed)"))


# ===== White-tailed deer, drawn in centimetres on pet_shapes' planes (0.92 m at the withers): an upright neck, a fine long face, huge ears =====
_NECK = 5                                                             # the hide's first sections are the neck; the two after them the chest


def _heavier(hide, neck, chest):
    """The buck's trunk: the neck's sections and the chest's made wider by these factors, the neck's deeper too."""
    out = []
    for i, ((yt, zt), (yb, zb), w, *rest) in enumerate(hide):
        k, deep = 1.0, 0.0
        if 0 < i < _NECK:                                               # the first goes into the head and stays as narrow as it
            k, deep = neck, (neck - 1.0) * 6.0
        elif _NECK <= i < _NECK + 3:
            k = chest
        out.append(((yt + deep * 0.5, zt), (yb - deep, zb), w * k, *rest))
    return out


def _adult(name, neck=1.0, chest=1.0, more=()):
    d = {
        "body": farm._trunk([(-46, 76, 56, 8, 0.45, 0.66, 0.34), (-36, 92, 51, 11, 0.30, 0.66, 0.34), (-22, 93, 50, 14.5, 0.28, 0.62, 0.34), (-4, 94, 53, 16, 0.34, 0.62, 0.34),
                             (16, 96, 59, 14, 0.36, 0.66, 0.34), (34, 96, 66, 14.5, 0.36, 0.68, 0.32), (50, 82, 70, 6, 0.45, 0.66, 0.34)]),
        "hide": _heavier([((-49, 119), (-56, 107), 5.2, 0.5, 0.68, 0.32), ((-44, 112.5), (-55.5, 99), 6.5, 0.45, 0.66, 0.34), ((-40, 103), (-54.5, 87), 7.8, 0.40, 0.66, 0.34),
                 ((-36, 95), (-53, 75), 9.8, 0.34, 0.64, 0.36), ((-31, 92.5), (-46.5, 60), 12.5, 0.28, 0.62, 0.36), ((-23, 93), (-31, 50), 14.5, 0.28, 0.60, 0.34),
                 ((-11, 93), (-12, 51), 16, 0.34, 0.62, 0.34), ((3, 94), (4, 53), 16, 0.36, 0.62, 0.34), ((18, 96), (18, 59), 14.5, 0.36, 0.66, 0.34),
                 ((34, 96), (32, 63), 14.5, 0.34, 0.68, 0.32), ((45, 91), (43, 68), 11.5, 0.38, 0.68, 0.30), ((50.5, 82), (48.5, 72), 4.5, 0.45, 0.66, 0.34)], neck, chest),
        "muscles": ((20, 66, 6, 10, -1.5),),
        "neck": [(-39, 76, 9, 16, 40), (-47, 96, 5.0, 8, 62), (-50, 111, 4.0, 6.5, 60)],
        "head": farm._skull([(-45, 119, 105, 4.8), (-50, 123.5, 103.5, 6.7), (-56, 121.5, 102, 7.0), (-63, 114.5, 100, 4.9), (-68.5, 110.5, 98.5, 3.9), (-74, 108, 97, 4.0), (-77, 105.2, 99.6, 2.5)]),
        "ears": [((4.8, -49.5, 119.5), (1.7, 1.2, -1.6), (-0.6, 0.8, 0)), ((8.1, -48.1, 124), (2.5, 1.9, -2.3), (-0.48, 0.64, 0)), ((11.4, -46.7, 128.5), (2.7, 2, -2.5), (-0.36, 0.48, 0)),
                 ((14.4, -45.5, 132.7), (1.9, 1.4, -1.8), (-0.24, 0.33, 0)), ((17, -44.4, 136.2), (0.3, 0.2, -0.2), (-0.15, 0.2, 0))],
        "ear_inner": ("P", 0.62),
        "weld": leg_weld.spec((4, [(46, 0, 4.2, 5.8, 1.0, 4, -1), (40, 0.6, 3.2, 3.9, 0, 1, 0)], 5), (8, [(52, -7, 4.6, 8, 1.5, 5, 6), (43, 3, 2.8, 4.4, 0, 1, 3)], 6)),
        "tail": [(46, 88, 2.6), (51.5, 86, 4.2), (54.5, 78, 4.8), (55.5, 70, 3.8), (55, 63, 1.2)],
        "eyes": farm._side_eyes(8, -56.5, 115.5, 2.3, rim=0.22, rim_c="C", out=60, iris="E", clear=True),
        "feet": "cloven", "gait_leg": 55.0,
        "more": [_nostrils(1.1, -76.4, 102.8, 0.65), _chin(2.7, 99.3, 2.0, -74.5, -65, 1.8, "C"), *more],
        **farm._legs(8, -25, [(72, 4, 2.5, 6, -4), (64, 1, 3.6, 8.5, 3.2), (55, -1, 4.6, 8, 2.4), (48, 0, 4.5, 6, 0.8), (40, 0.6, 3.2, 3.9), (29, 0.2, 2.4, 2.9), (18, 0, 1.8, 2.1), (9, -0.2, 2.2, 2.6), (5, -1.2, 2.1, 2.5), (0, -2, 2.7, 3.4)],
                     7.5, 37, [(86, 0, 2.5, 7, -2), (76, -2, 4.6, 12, 3.8), (66, -6, 5.5, 12, 2.4), (56, -9, 5, 8.5, 0.8), (46, -2, 3.6, 5.8), (38, 7, 2.5, 3.8), (26, 4.5, 1.9, 2.3), (10, 0.5, 2.2, 2.7), (5, -0.6, 2.1, 2.5), (0, -1.6, 2.7, 3.3)], roots=(1, 1)),
    }
    head = [_BACK, _BACK, _BACK, "DAACC", "CCCCC", "KKCCC"]                     # a dark bridge, a white band behind the black nose and a white throat
    coat = {"hide": [_BACK] * 2 + ["AAAAA"] * 3 + [_BACK] * 3 + ["AAAAA"] * 3, "body": [_BACK] * 6, "neck": [_BACK] * 2, "head": head, "head_caps": "AK",
            "front": ["A"] * 7 + ["F"], "hind": ["A"] * 6 + ["F"], "tail": ["AAWWWW"] * 4, "ears": ["AAAA"] * 3 + ["DDDD"]}
    return ps.pet(name, {"A": "tan", "C": CREAM, "D": "brown_coat", "E": "black", "F": DARK, "K": "rubber", "P": CREAM, "W": CREAM, "H": "enamel_white"}, d, coat)       # "W": the white of the tail goes with the belly's


DEER_DOE = _adult("DeerDoe")
DEER_BUCK = dict(_adult("DeerBuck", neck=1.38, chest=1.13, more=(_antlers,)), scale=1.04)      # a heavier neck and chest, a little bigger all over


# ===== Fawn (0.56 m): not a small doe: long legs under a short body, a short face, big ears and eyes, rows of white spots =====
def _fawn():
    hide = [((-27, 75.5), (-32, 69), 3.0, 0.5, 0.68, 0.32), ((-24.5, 72), (-32.5, 64), 3.5, 0.45, 0.66, 0.34), ((-22, 66), (-31.5, 55), 4.1, 0.40, 0.66, 0.34),
            ((-20, 61), (-30.5, 47), 5.3, 0.34, 0.64, 0.36), ((-17, 58), (-26, 39), 6.8, 0.30, 0.62, 0.36), ((-12.7, 57.5), (-17, 34), 7.8, 0.30, 0.60, 0.34),
            ((-5.8, 57), (-5.8, 34.5), 8.2, 0.36, 0.62, 0.34), ((1, 57.5), (2, 36), 8.0, 0.36, 0.62, 0.34), ((8, 59), (8, 40), 7.6, 0.36, 0.66, 0.34),
            ((15.5, 59), (14, 43), 8.0, 0.36, 0.68, 0.32), ((20.8, 55.5), (19, 45), 6.1, 0.40, 0.68, 0.30), ((24, 50), (22, 46), 2.5, 0.45, 0.66, 0.34)]
    # three rows of spots along each flank, staggered
    rows = [(y, 15) for y in (-11, -4, 3, 10, 17)] + [(y, 33) for y in (-8, -1, 6, 13)] + [(y, 51) for y in (-11, -4, 3, 10, 16)]
    d = {
        "body": farm._trunk([(-25, 47, 37, 4.8, 0.45, 0.66, 0.34), (-19, 57, 36, 6.6, 0.30, 0.66, 0.34), (-11.8, 57.5, 34, 7.9, 0.28, 0.62, 0.34), (-5.8, 57, 35, 8.2, 0.34, 0.62, 0.34),
                             (3, 58, 37, 7.8, 0.36, 0.66, 0.34), (15, 59, 43, 8.0, 0.36, 0.68, 0.32), (23.4, 51, 46, 2.8, 0.45, 0.66, 0.34)]),
        "hide": hide,
        "neck": [(-21, 49, 4.7, 8.6, 40), (-26, 61, 3.2, 5.0, 60), (-28, 69, 2.8, 4.2, 60)],
        "head": farm._skull([(-24.5, 76, 66.5, 3.0), (-28, 81.8, 65.5, 4.5), (-32, 81, 64.5, 4.6), (-35, 74, 63.5, 3.0), (-37, 71, 63, 2.4), (-39, 69.8, 63, 2.2), (-40.8, 68.6, 63.8, 1.5)]),
        "ears": [((2.8, -28.5, 78), (1.35, 1.0, -1.35), (-0.45, 0.6, 0)), ((5.1, -27.4, 82), (2.2, 1.6, -2.1), (-0.36, 0.48, 0)), ((7.4, -26.2, 86), (2.45, 1.75, -2.2), (-0.27, 0.36, 0)),
                 ((9.5, -25.2, 89.5), (1.7, 1.25, -1.6), (-0.18, 0.25, 0)), ((11.2, -24.4, 92.5), (0.25, 0.2, -0.2), (-0.1, 0.15, 0))],
        "ear_inner": ("P", 0.62),
        "weld": leg_weld.spec((4, [(31, 0, 2.3, 3.0, 0.5, 3, -1), (26, 0.4, 1.7, 2.0, 0, 1, 0)], 5), (8, [(36, -4, 2.7, 4.4, 0.8, 3, 4), (29, 1, 1.8, 2.8, 0, 0.5, 2)], 6), swell=0.5),
        "tail": [(21.3, 54, 1.7), (24.3, 52, 2.4), (26, 47, 2.6), (26.4, 43, 1.9), (26, 40, 0.6)],
        "eyes": farm._side_eyes(5.5, -32, 73.5, 2.3, rim=0.4, rim_c="D", out=58, iris="E", pupil=(0.55, 0.55), inlaid=True),
        "feet": "cloven", "gait_leg": 37.0,
        "more": [_nostrils(0.6, -40.5, 66.5, 0.42), _chin(1.4, 63.7, 1.3, -39, -34, 1.0, "C")],
        "spots": (rows, 1.7, "W", 47),          # flat white spots, cut into the skin
        **farm._legs(4.4, -15, [(46, 2, 1.45, 3.5, -2), (41, 0.5, 2.2, 4.8, 1.7), (36, -0.5, 2.7, 4.3, 1.3), (32, 0, 2.5, 3.2, 0.4), (27, 0.4, 1.75, 2.1), (19.5, 0.2, 1.4, 1.7), (12, 0, 1.05, 1.22), (6, -0.1, 1.35, 1.55), (3, -0.7, 1.25, 1.48), (0, -1.2, 1.65, 2.1)],
                     4.1, 15.7, [(54, 0, 1.45, 3.9, -1), (49, -1, 2.7, 6.4, 2.0), (43, -3.5, 3.0, 6.4, 1.3), (37, -5, 2.8, 4.6, 0.4), (31, -1, 2.0, 3.2), (25, 4, 1.4, 2.1), (17.5, 2.6, 1.05, 1.28), (6.5, 0.3, 1.35, 1.55), (3, -0.4, 1.25, 1.48), (0, -1, 1.65, 2.0)], roots=(1, 1)),
    }
    head = [_BACK, _BACK, _BACK, "DAACC", "CCCCC", "KKCCC"]
    coat = {"hide": [_BACK] * 2 + ["AAAAA"] * 3 + [_BACK] * 3 + ["AAAAA"] * 3, "body": [_BACK] * 6, "neck": [_BACK] * 2, "head": head, "head_caps": "AK",
            "front": ["A"] * 7 + ["F"], "hind": ["A"] * 6 + ["F"], "tail": ["AAWWWW"] * 4, "ears": ["AAAA"] * 3 + ["DDDD"]}
    return ps.pet("DeerFawn", {"A": "tan", "C": CREAM, "D": "brown_coat", "E": "black", "F": DARK, "K": "rubber", "P": CREAM, "W": W, "H": "enamel_white"}, d, coat)


DEER_FAWN = _fawn()


# ===== Black bear (0.9 m at the shoulder), drawn in centimetres: heavy, a level back with the rump the highest point (a hump is the grizzly's), a broad skull, a pale muzzle, flat clawed feet =====
_PAWS = (("Front", 15.0, -34.0, 8.0, 11.5), ("Hind", 15.5, 36.0, 8.2, 12.5))    # each pair's foot: the bone, x, y of the sole's middle, half width, half length


def _claw(p, bm, at, front):
    """One claw: a small four-sided hook whose base is sunk in the toe at y = front and whose point reaches the ground ahead of it."""
    from mathutils import Vector
    base = [Vector((at + u, front + 1.8, z)) * ps.CM for u, z in ((-0.85, 2.8), (0.85, 2.8), (0.0, 1.2))]
    vs = [bm.verts.new(q) for q in (*base, Vector((at, front - 1.4, 0.6)) * ps.CM)]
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
        "body": farm._trunk([(-52, 80, 54, 13, 0.45, 0.66, 0.34), (-38, 84, 40, 20, 0.34, 0.66, 0.34), (-16, 89, 34, 26, 0.30, 0.62, 0.34), (8, 89.5, 34, 28, 0.36, 0.62, 0.34),
                             (32, 93, 35, 27, 0.40, 0.64, 0.34), (50, 87, 41, 22, 0.40, 0.68, 0.32), (62, 66, 52, 9, 0.50, 0.66, 0.34)]),
        "hide": [((-56, 85), (-62, 58), 13.0, 0.44, 0.68, 0.32), ((-47, 84.5), (-54, 50), 16.0, 0.42, 0.66, 0.34), ((-37, 85.5), (-47, 43), 19.5, 0.36, 0.64, 0.36),
                 ((-27, 88), (-36, 37), 23, 0.30, 0.62, 0.34), ((-15, 89), (-19, 34), 26, 0.30, 0.62, 0.34), ((0, 88.5), (-1, 34), 28, 0.36, 0.62, 0.34),
                 ((16, 90.5), (16, 34.5), 28.5, 0.38, 0.62, 0.34), ((32, 93), (32, 35), 27.5, 0.40, 0.64, 0.34), ((46, 89.5), (46, 39), 25, 0.40, 0.68, 0.32),
                 ((57, 80), (55, 45), 19, 0.42, 0.68, 0.30), ((63, 66), (60, 52), 8, 0.50, 0.66, 0.34)],
        "muscles": ((14, 45, 8, 12, -1.5),),
        "neck": [(-36, 65, 18, 22, 20), (-50, 70, 13, 16, 15), (-58, 72, 10, 13, 10)],
        "head": farm._skull([(-50, 85.5, 57, 13.2), (-57.5, 89, 55, 15.6), (-65.5, 84, 54, 14.8), (-71, 79.5, 51.5, 9.2), (-76.5, 75, 51.5, 7.6), (-84, 69.5, 52, 6.8), (-88.5, 66, 54.5, 5.0)]),
        "ears": [((10.4, -56.5, 84.5), (4.0, 2.4, -1.4), (-1.4, 2.4, 0)), ((11.6, -56, 89.5), (4.6, 2.8, -1.8), (-1.4, 2.3, 0)), ((12.4, -55.8, 93), (3.9, 2.4, -1.5), (-1.2, 2.0, 0)),
                 ((12.9, -55.6, 95), (2.0, 1.2, -0.8), (-0.6, 1.0, 0))],
        "ear_inner": ("D", 0.58),
        "weld": leg_weld.spec((3, [(30, -0.5, 8.4, 9.8, 0, 2, -1)], 5), (6, [(32, -2, 8.8, 10.8, 0.4, 3, 3)], 5)),
        "tail": [(60, 68, 4.0), (65, 64, 3.6), (67.5, 58, 1.6)],
        "eyes": farm._side_eyes(9.5, -68, 78.5, 2.9, out=34, up=18, dome=2.0, glint=0.34, iris="E", rim=0.45, rim_c="R", pupil=(0.62, 0.62), clear=True),
        "nose": (4.2, 4.2, 2.4, "K"), "feet": "paw", "gait_leg": 50.0,
        "more": [_claws, _chin(4.6, 54.6, 3.2, -84.5, -74, 1.0, "C")],
        **farm._legs(15, -30, [(70, 2, 4, 10, -5), (60, 0, 8.6, 15, 1.2), (50, -1, 10, 13.5, 1), (40, 0, 9.4, 11.5), (31, 0, 8.2, 9.6), (22, -0.5, 7.4, 8.4), (14, -1, 7.1, 8.3), (8, -1.5, 7.5, 9), (4, -4, 8.2, 11), (0, -4, 8.0, 11.5)],
                     15.5, 40, [(78, 2, 4, 12, -5), (68, 0, 10, 19, 1.6), (56, -4, 11.6, 18.5, 0.8), (44, -6, 10.4, 14), (32, -2, 8.6, 10.6), (22, 3, 7.3, 8.6), (14, 3, 7.3, 8.8), (8, 0, 7.6, 9.5), (4, -4, 8.2, 12), (0, -4, 8.2, 12.5)], roots=(1, 1)),
    }
    head = ["AAAAA", "AAAAA", "AAACC", "C", "C", "C"]                                  # the muzzle pale from the stop, a paler brow spot above it
    # one swatch for the whole coat, so that a recolour takes all of it: the planes are told apart by the light
    coat = {"hide": ["A"] * 10, "body": ["A"] * 6, "neck": ["A"] * 2, "head": head, "head_caps": "AC", "front": ["A"] * 7, "hind": ["A"] * 7,
            "tail": ["A"] * 2, "ears": ["A"] * 3}
    bear = ps.pet("Bear", {"A": "black", "C": "tan", "D": DARK, "K": "shadow", "E": DARK, "N": "horn_cream", "R": "brown_coat", "H": "enamel_white"}, d, coat)
    return dict(bear, flat_paw=True)                                   # it walks on the whole foot


BEAR = _bear()


# The deer walk as the farm animals do (the even walk); the bear and the three small ones, whose short legs it would snap, place each paw as the cats do
WILD = {**{key: dict(sp, even_walk=False) for key, sp in species_critters.CRITTERS.items()}, "fox": FOX,
        "deer_doe": DEER_DOE, "deer_buck": DEER_BUCK, "deer_fawn": DEER_FAWN, "bear": dict(BEAR, even_walk=False)}
