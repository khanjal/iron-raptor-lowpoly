"""The raccoon, the opossum and the skunk, drawn in centimetres for quadruped_builder.py: the trunk and neck in one skin (pet_shapes), the head a net on feature
lines (farm_heads), so a mask or a stripe ends on an edge of the model. species_wild.py puts them among the wildlife.

    CRITTERS = {"raccoon": ..., "opossum": ..., "skunk": ...}

The real sizes and what is pushed past them: docs/assets/briefs/animals.md.
"""

import farm_heads as fh
import pet_shapes as ps
import species_farm as farm

W, K = "paint_white", "rubber"
DARK_TOP = "grey_suit"
# the eight planes of a leg are all one letter; a trunk row has five: top, upper bevel, side, lower bevel, bottom
PAW = ["A"] * 4 + ["B"] * 5


def _finger(p, bm, at, radius, letter):
    ps.pebble(p, bm, at, radius, letter, n=5)


def _claw(p, bm, at, radius, letter):
    """A point from the toe that reaches the ground ahead of it."""
    import bmesh
    from mathutils import Vector
    x, y, z = at
    y += radius[1] * 0.55                                              # back to the paw's front
    base = [Vector((x + u, y + 0.6, h)) * ps.CM for u, h in ((-radius[0], z + radius[2]), (radius[0], z + radius[2]), (0.0, z - radius[2]))]
    vs = [bm.verts.new(q) for q in (*base, Vector((x, y - radius[1], 0.15)) * ps.CM)]
    made = [p.face(bm, tuple(vs[i] for i in face), letter) for face in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))]
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in made if f] or bm.faces)


def _digits(name, paws, spread, radius, letter, shape=_finger):
    """Fingers or claws at the front of each paw, a part a paw on that foot's bone so a step does not drag them towards the other feet.
    paws: (bone kind, x, y of the paw's front, z) in cm; spread: the sideways offsets; radius: of one digit (x, y, z); shape: _finger or _claw."""
    def make(ctx, p, _tree):
        for kind, x, y, z in paws:
            for s, side in ((1, "L"), (-1, "R")):
                def build(bm, s=s, x=x, y=y, z=z):
                    p.begin()
                    for t in spread:
                        shape(p, bm, (s * x + t, y - radius[1] * 0.55, z), radius, letter)
                ctx.make(f"{name}_{kind.lower()}_{side.lower()}", build, p.next, [f"{kind}Foot_{side}"], sub=0, smooth=False)
    return make


def _animal(name, colours, d, head, coat):
    """The species from a drawing and a head (its net, eyes, ears, coat and parts)."""
    net = head["net"]
    d = {**d, "net": net, "head": net.rings(), "ears": head["ears"], "eyes": head["eyes"], "mouth": "own", "feet": "hoof", "more": head["more"] + d["more"]}
    coat = {**coat, "head": head["coat"], "head_caps": head["caps"]}
    return dict(ps.pet(name, colours, d, coat), flat_paw=True)          # they walk on the whole foot


# ===== Raccoon (0.30 m at the hump of its back): hunched, a black mask under white brows, a bushy ringed tail, black hands =====================================
def _raccoon_head():
    f = fh.Frame(-21, 22, 6)
    net = fh.Net(f, [
        [(0, -1, 5.5), (2.5, -1, 5.2), (4.2, -1, 4), (5.2, -1, 1.5), (5.8, -1, -1), (3.6, -1, -4), (0, -1, -4.5)],
        [(0, 2, 6.4), (2.8, 2, 6.2), (4.8, 2, 4.6), (5.8, 2, 2), (7.4, 1.6, -2), (4.2, 2, -4.6), (0, 2, -5)],
        [(0, 4.5, 6), (2.0, 4.5, 5.8), (4.4, 4.5, 4.6), (5.6, 4.5, 2.2), (6.8, 4, -1.8), (3.8, 4.5, -4.2), (0, 4.5, -4.6)],
        [(0, 6.8, 4.4), (1.3, 6.8, 4.4), (3.6, 6.6, 3.6), (4.6, 6.6, 0.6), (5.2, 6, -1.8), (2.9, 6.6, -3.5), (0, 6.6, -3.8)],
        [(0, 9, 2.6), (1.0, 9, 2.5), (2.0, 9, 1.9), (2.8, 9, 0), (3.0, 9, -1.6), (1.9, 9, -2.6), (0, 9, -2.8)],
        [(0, 11.5, 1.6), (0.8, 11.5, 1.5), (1.4, 11.5, 1), (1.8, 11.5, -0.2), (1.8, 11.5, -1.3), (1.2, 11.5, -1.9), (0, 11.5, -2)],
        [(0, 13.2, 1.1), (0.6, 13.2, 1), (1.0, 13.2, 0.6), (1.1, 13.2, -0.1), (1.0, 13.2, -0.8), (0.7, 13.2, -1.2), (0, 13.2, -1.3)]],
        (0, 0.5, 5.2))
    look, eye, gaze = (0.55, 0.75, 0.18), (3.2, 6.4, 1.8), (1.15, 1.0)
    ear = [((4.3, -22.4, 26.4), (2.3, 0, -1.1), (0, 1.2, 0)), ((5.2, -22.3, 28.8), (1.9, 0, -0.9), (0, 1.0, 0)), ((5.8, -22.2, 30.5), (0.8, 0, -0.35), (0, 0.5, 0))]
    more = [fh.ears(ear, ["AK", "WK"]),
            farm._pebbles("nostrils", [((0, -34.2, 20.9), (1.15, 1.0, 0.9))], "K", ["Head"])]
    return {"net": net, "ears": ear, "more": more,
            "eyes": fh.eyes(f, eye, look, gaze, rim=0.22, rim_c="W", dome=0.35, iris="E", pupil=(0.55, 0.6), glint=0.36),
            "coat": ["AAAAAA", "AAAAWW", "KWKKWW", "KWKKWW", "KWWWWW", "WWWWWW"], "caps": "AK"}


def _raccoon():
    d = {
        "body": farm._trunk([(-18, 25, 12, 7, 0.45, 0.66, 0.34), (-10, 26.5, 9, 9.5, 0.36, 0.62, 0.34), (-2, 28.5, 8, 10.5, 0.34, 0.62, 0.34), (6, 30.5, 8.5, 11, 0.34, 0.62, 0.34),
                             (13, 30, 10, 10, 0.36, 0.66, 0.34), (20, 22, 14, 4, 0.45, 0.66, 0.34)]),
        "hide": [((-23.5, 26.5), (-24, 18), 3.8, 0.5, 0.68, 0.32), ((-20, 27), (-22, 14.5), 5.8, 0.45, 0.66, 0.34), ((-16, 26), (-19, 11), 7.8, 0.38, 0.64, 0.34),
                 ((-10, 26.5), (-11, 9), 9.8, 0.34, 0.62, 0.34), ((-2, 28.5), (-2, 8), 10.8, 0.34, 0.62, 0.34), ((6, 30.8), (6, 8.5), 11.2, 0.34, 0.62, 0.34),
                 ((13, 30), (13, 10), 10.4, 0.36, 0.66, 0.34), ((18, 26.5), (18, 12), 8, 0.40, 0.66, 0.34), ((21, 21), (20, 15), 4, 0.45, 0.66, 0.34)],
        "neck": [(-14, 18, 8, 9, 20), (-20, 21, 6, 7, 25), (-22, 22, 5, 6, 20)],
        "tail": [(17, 22, 2.6), (23, 22.5, 4.4), (28, 20.5, 4.0), (33, 18.5, 4.8), (38, 16.5, 4.0), (43, 15.5, 4.0), (47, 15.5, 1.4)],
        "gait_leg": 12.0,
        "more": [_digits("fingers", (("Front", 6, -15.0, 0.6), ("Hind", 6.5, 8.6, 0.6)), (-1.65, -0.55, 0.55, 1.65), (0.48, 1.7, 0.55), "K")],
        **farm._legs(6, -11, [(18, 1, 1.5, 3, -2), (14.5, 0, 1.7, 2.2, -0.7), (11, 0, 2.7, 3.4, 0.4), (8.5, 0, 2.2, 2.6), (6.8, 0.3, 1.9, 2.2), (5, 0, 1.7, 2.0), (3.6, 0, 1.6, 1.9), (2.4, -0.3, 1.7, 2.0), (1.2, -1.4, 2.0, 3.1), (0, -1.4, 2.1, 3.4)],
                     6.5, 13, [(21, 0, 1.8, 4, -2), (16.5, -1.5, 1.8, 2.8, -0.6), (12, -2, 3.9, 5.6, 0.6), (9, -2.5, 3.0, 4.0), (7, -1, 2.2, 2.8), (4.8, 2, 1.8, 2.2), (3.4, 2, 1.7, 2.0), (2.2, 1, 1.8, 2.2), (1.1, -1.2, 2.1, 3.5), (0, -1.2, 2.2, 3.8)], roots=(1, 1)),
    }
    coat = {"hide": ["DAAAC"] * 8, "body": ["A"] * 5, "neck": ["A"] * 2,
            "front": PAW, "hind": PAW, "tail": ["A", "K", "A", "K", "A", "K"]}
    return _animal("Raccoon", {"A": "fur_grey", "B": "black", "C": "wood_grey", "D": DARK_TOP, "E": "dark_brown", "K": "black", "W": W, "H": "enamel_white"}, d, _raccoon_head(), coat)


# ===== Opossum (0.22 m): a long pointed white face, bare black ears, grizzled coat, pink hands and a long bare tail ===========================================
def _opossum_head():
    f = fh.Frame(-17, 15.5, 14)
    net = fh.Net(f, [
        [(0, -1, 3.0), (1.6, -1, 2.9), (2.7, -1, 2.2), (3.3, -1, 0.6), (3.5, -1, -1), (2.4, -1, -2.8), (0, -1, -3.2)],
        [(0, 2, 3.6), (1.8, 2, 3.4), (3.0, 2, 2.5), (3.8, 2, 0.6), (4.1, 2, -1), (2.7, 2, -3), (0, 2, -3.4)],
        [(0, 4.5, 3.0), (1.3, 4.5, 2.9), (2.5, 4.5, 2.2), (3.1, 4.5, 0.5), (3.2, 4.5, -1.2), (2.1, 4.5, -2.8), (0, 4.5, -3)],
        [(0, 7.5, 1.9), (0.9, 7.5, 1.8), (1.5, 7.5, 1.3), (2.0, 7.5, 0.2), (2.0, 7.5, -1.1), (1.3, 7.5, -2.1), (0, 7.5, -2.3)],
        [(0, 11, 1.1), (0.6, 11, 1), (0.95, 11, 0.7), (1.15, 11, 0), (1.15, 11, -0.8), (0.7, 11, -1.3), (0, 11, -1.4)],
        [(0, 13.6, 0.7), (0.45, 13.6, 0.65), (0.65, 13.6, 0.45), (0.75, 13.6, 0), (0.7, 13.6, -0.5), (0.45, 13.6, -0.8), (0, 13.6, -0.9)]],
        (0, 0.3, 3.2))
    look, eye, gaze = (0.75, 0.62, 0.25), (1.95, 5.6, 1.4), (0.92, 0.84)
    ear = [((2.9, -18.6, 18.0), (1.4, 0, -0.7), (0, 0.7, 0)), ((4.0, -18.4, 20.3), (1.8, 0, -0.9), (0, 0.7, 0)), ((4.6, -18.3, 22.1), (1.0, 0, -0.5), (0, 0.4, 0))]
    more = [fh.ears(ear, ["KK", "KK"]),
            farm._pebbles("nostrils", [((0, -30.4, 12.1), (0.85, 0.85, 0.75))], "P", ["Head"])]
    return {"net": net, "ears": ear, "more": more,
            "eyes": fh.eyes(f, eye, look, gaze, rim=0.2, rim_c="K", dome=0.41, iris="K", pupil=(0.0, 0.0), glint=0.34),
            "coat": ["AAAAWW", "DWWWWW", "DWKWWW", "WWWWWW", "WWWWWW"], "caps": "AP"}


def _opossum():
    d = {
        "body": farm._trunk([(-13, 20, 8, 5, 0.45, 0.66, 0.34), (-6, 21, 6, 6.5, 0.36, 0.62, 0.34), (0, 22, 6, 7, 0.34, 0.62, 0.34), (7, 22, 6.5, 7, 0.36, 0.62, 0.34),
                             (12, 21, 8, 6, 0.36, 0.66, 0.34), (18, 15, 11, 2, 0.45, 0.66, 0.34)]),
        "hide": [((-18.5, 18), (-19, 12.5), 2.6, 0.5, 0.68, 0.32), ((-15, 19), (-17, 9), 4.2, 0.45, 0.66, 0.34), ((-11, 20), (-14, 7), 5.7, 0.38, 0.64, 0.34),
                 ((-6, 21.2), (-7, 6), 6.7, 0.34, 0.62, 0.34), ((0, 22.2), (0, 6), 7.2, 0.34, 0.62, 0.34), ((7, 22.2), (7, 6.5), 7.2, 0.34, 0.62, 0.34),
                 ((12, 21), (12, 8), 6.2, 0.36, 0.66, 0.34), ((16, 17.5), (16, 10), 4.2, 0.40, 0.66, 0.34), ((18.5, 15.5), (18, 11.5), 2, 0.45, 0.66, 0.34)],
        "neck": [(-10, 13, 5, 7, 15), (-15, 15, 3.5, 4.5, 15), (-17, 15.5, 3, 4, 10)],
        "tail": [(17, 15, 1.9), (22, 13, 1.6), (27, 10, 1.35), (32, 7, 1.15), (37, 5, 0.95), (41, 4.5, 0.75), (43.5, 5.8, 0.3)],
        "gait_leg": 9.0,
        "more": [_digits("fingers", (("Front", 4.5, -11.0, 0.45), ("Hind", 5, 6.6, 0.45)), (-1.35, -0.45, 0.45, 1.35), (0.38, 1.3, 0.42), "P")],
        **farm._legs(4.5, -8, [(13.5, 1, 1.1, 2.2, -1.5), (10.8, 0, 1.0, 1.2, -1.1), (8.4, 0, 2.0, 2.5, 0.3), (6.3, 0, 1.7, 2.0), (5, 0.2, 1.45, 1.7), (3.8, 0, 1.35, 1.55), (2.7, 0, 1.3, 1.5), (1.8, -0.2, 1.35, 1.6), (0.9, -1, 1.6, 2.3), (0, -1, 1.7, 2.6)],
                     5, 10, [(15.5, 0, 1.3, 3, -1.5), (12.4, -1.2, 1.1, 1.7, -0.9), (9.2, -1.5, 2.8, 4.0, 0.4), (6.8, -1.8, 2.2, 2.9), (5.2, -0.8, 1.6, 2.0), (3.6, 1.5, 1.35, 1.65), (2.5, 1.5, 1.3, 1.5), (1.6, 0.7, 1.35, 1.65), (0.8, -1, 1.7, 2.5), (0, -1, 1.8, 2.8)], roots=(1, 1)),
    }
    legs = ["A"] * 3 + ["B"] * 4 + ["P"] * 2                          # the top of a leg is the colour of the flank it lies on
    coat = {"hide": ["DAAAC"] * 8, "body": ["A"] * 5, "neck": ["A"] * 2,
            "front": legs, "hind": legs, "tail": ["A", "P", "P", "P", "P", "P"]}
    return _animal("Opossum", {"A": "grey_cat", "B": "alien_dark", "C": "hair_grey", "D": "grey_cat", "K": K, "P": "pink", "W": W, "H": "enamel_white"}, d, _opossum_head(), coat)


# ===== Skunk (0.21 m): a small head with a white blaze, an arched back with two stripes and a great plume of a tail ===========================================
def _skunk_head():
    f = fh.Frame(-14.5, 14.5, 12)
    net = fh.Net(f, [
        [(0, -1, 3.2), (1.3, -1, 3.1), (2.7, -1, 2.3), (3.3, -1, 0.7), (3.5, -1, -1), (2.4, -1, -2.8), (0, -1, -3.1)],
        [(0, 2, 3.6), (1.2, 2, 3.5), (3.0, 2, 2.5), (3.8, 2, 0.6), (4.0, 2, -1), (2.5, 2, -2.8), (0, 2, -3.2)],
        [(0, 4, 3.0), (0.9, 4, 2.9), (2.4, 4, 2.2), (3.0, 4, 0.5), (3.1, 4, -1), (2.0, 4, -2.5), (0, 4, -2.7)],
        [(0, 7, 1.6), (0.6, 7, 1.55), (1.3, 7, 1.1), (1.7, 7, 0), (1.7, 7, -1), (1.1, 7, -1.7), (0, 7, -1.8)],
        [(0, 9.2, 1.0), (0.35, 9.2, 0.98), (0.85, 9.2, 0.65), (1.0, 9.2, 0), (1.0, 9.2, -0.7), (0.65, 9.2, -1.1), (0, 9.2, -1.2)]],
        (0, 0.3, 3.2))
    look, eye, gaze = (0.75, 0.62, 0.25), (1.95, 4.6, 1.3), (0.75, 0.68)
    ear = [((2.8, -15.6, 17.0), (1.4, 0, -0.8), (0, 0.7, 0)), ((3.8, -15.5, 19.0), (1.2, 0, -0.7), (0, 0.6, 0)), ((4.3, -15.4, 20.4), (0.4, 0, -0.2), (0, 0.3, 0))]
    more = [fh.ears(ear, ["AK", "WK"]),
            farm._pebbles("nostrils", [((0, -23.6, 12.6), (0.8, 0.8, 0.65))], "P", ["Head"])]
    return {"net": net, "ears": ear, "more": more,
            "eyes": fh.eyes(f, eye, look, gaze, rim=0.24, rim_c="K", dome=0.41, iris="K", pupil=(0.0, 0.0), glint=0.36),
            "coat": ["WAAAAA"] * 4, "caps": "AK"}


def _blaze(ctx, p, _tree):
    """The white patch on the nape that the two stripes start from, a small plate over the back of the neck."""
    from mathutils import Vector

    def build(bm):
        p.begin()
        rings = [[Vector((x, y, z + h)) * ps.CM for x, h in ((w, 0.0), (0.0, 0.5), (-w, 0.0), (0.0, -0.8))] for y, z, w in ((-16.8, 17.6, 0.5), (-15.2, 18.05, 2.0), (-12.5, 18.0, 2.2), (-11.2, 17.9, 0.8))]
        p.loft(bm, rings, ["W"] * 3, "WW")
    ctx.make("blaze", build, p.next, ["Head", "Neck2"], sub=0, smooth=False)


def _skunk():
    d = {
        "body": farm._trunk([(-12, 18, 8, 4.4, 0.45, 0.66, 0.34), (-6, 18.5, 5, 6.5, 0.36, 0.62, 0.34), (0, 20, 4.8, 7.5, 0.34, 0.62, 0.34), (6, 21, 5.5, 7.5, 0.34, 0.62, 0.34),
                             (11, 20, 7, 6.5, 0.36, 0.66, 0.34), (16, 14, 9, 2.5, 0.45, 0.66, 0.34)]),
        "hide": [((-15.5, 17.6), (-16, 11.5), 3.0, 0.5, 0.68, 0.32), ((-12, 18.2), (-14, 8), 4.6, 0.45, 0.66, 0.34), ((-8, 18.2), (-11, 6), 6.0, 0.38, 0.64, 0.34),
                 ((-3, 19.2), (-3, 4.8), 7.2, 0.36, 0.62, 0.34), ((3, 21.2), (3, 5), 7.7, 0.36, 0.62, 0.34), ((9, 21.2), (9, 6), 7.4, 0.36, 0.62, 0.34),
                 ((13, 18.5), (13, 8), 5.7, 0.40, 0.66, 0.34), ((16, 14.5), (15.5, 9.5), 2.5, 0.45, 0.66, 0.34)],
        "neck": [(-8, 12, 5, 6, 15), (-12.5, 14, 3.6, 4.5, 20), (-14.5, 15, 3, 4, 10)],
        "tail": [(14, 17, 2.6), (19, 20.5, 5.0), (22, 27, 6.4), (20.5, 34, 7.6), (16.5, 38.5, 6.2), (11.5, 39.5, 4.4), (7.5, 37.5, 1.2)],
        "gait_leg": 8.0,
        "more": [_blaze, _digits("claws", (("Front", 4.3, -10.0, 0.8), ("Hind", 4.8, 5.9, 0.8)), (-0.9, 0.0, 0.9), (0.34, 1.6, 0.34), "N", shape=_claw)],
        **farm._legs(4.3, -7, [(11.5, 1, 1.0, 2, -1.5), (9.2, 0, 0.9, 1.2, -1.2), (7.2, 0, 1.9, 2.4, 0.3), (5.5, 0, 1.6, 1.9), (4.4, 0.2, 1.4, 1.65), (3.3, 0, 1.3, 1.5), (2.4, 0, 1.25, 1.45), (1.6, -0.2, 1.3, 1.55), (0.8, -0.9, 1.5, 2.1), (0, -0.9, 1.6, 2.4)],
                     4.8, 9, [(13.5, 0, 1.2, 2.8, -1.5), (10.8, -1.0, 1.0, 1.5, -0.8), (8.2, -1.3, 2.6, 3.6, 0.4), (6.2, -1.5, 2.0, 2.6), (4.7, -0.7, 1.5, 1.9), (3.2, 1.3, 1.3, 1.55), (2.3, 1.3, 1.25, 1.45), (1.5, 0.6, 1.3, 1.55), (0.7, -0.9, 1.6, 2.3), (0, -0.9, 1.7, 2.6)], roots=(1, 1)),
    }
    coat = {"hide": ["KWAAA"] * 7, "body": ["A"] * 5, "neck": ["A"] * 2, "front": ["A"] * 9, "hind": ["A"] * 9,
            "tail": ["AAWAAW", "AAWAAW", "AAWWWW", "WAWWWW", "W", "W"]}
    return _animal("Skunk", {"A": "black", "K": "black", "C": "tan", "N": "horn_cream", "P": "pink", "W": W, "H": "enamel_white"}, d, _skunk_head(), coat)


CRITTERS = {"raccoon": _raccoon(), "opossum": _opossum(), "skunk": _skunk()}
