"""The horse, the sheep, the pig and the goat as species dicts for quadruped_builder.py, drawn in centimetres on pet_shapes' planes as the pets and the cow are.

    FARM = {"horse": ..., "sheep": ..., "pig": ..., "goat": ...}

Each is a drawing (rings for the trunk and the head, sections for the neck, a profile for each leg, a path for the tail) and a coat (a letter for each plane), plus
the parts only it has. The real sizes and what is pushed past them: docs/assets/briefs/animals.md.
"""

import common
import pet_shapes as ps

W, B = "paint_white", "black"


def _trunk(rows):
    """Sections front to back, each (y, top, bottom, half width, share of the flat top, height of the shoulder of the section, height where the side turns under): the
    withers and a bony croup are narrow on top, a barrel is widest low down."""
    return [ps.ring(y, top, bottom, w, tw=tw, bw=0.44, up=up, lo=lo) for y, top, bottom, w, tw, up, lo in rows]


def _skull(rows):
    """Seven rings: the nape, the crown (it carries the ears), the brow (it carries the eyes), the bridge, the lips' root, the muzzle and its end."""
    return [ps.ring(y, top, bottom, w, tw=0.55, bw=0.52, up=0.66, lo=0.30) for y, top, bottom, w in rows]


def _legs(front_x, front_y, front, hind_x, hind_y, hind, roots=(0, 0)):
    """The legs' profiles; the knee or the hock is the fifth ring from the ground and the fetlock the third. roots: the ring each leg swings from, when the shoulder
    blade and the thigh are drawn above it, up the flank."""
    def leg(x, y, profile, root):
        return {"x": x, "y": y, "joints": (len(profile) - 5, len(profile) - 3), "root": root, "profile": profile}
    return {"front": leg(front_x, front_y, front, roots[0]), "hind": leg(hind_x, hind_y, hind, roots[1])}


def _pebbles(name, places, letter, bones):
    """A part of rounded lumps: places are (centre, radius) pairs in cm."""
    def make(ctx, p, _tree):
        def build(bm):
            p.begin()
            for centre, radius in places:
                ps.pebble(p, bm, centre, radius, letter)
        ctx.make(name, build, p.next, bones, sub=0, smooth=False)
    return make


def _nostrils(x, y, z, size):
    return _pebbles("nostrils", [((s * x, y, z), (size, size * 1.2, size * 0.8)) for s in (1, -1)], "K", ["Head"])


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


def _side_eyes(x, y, z, size, **more):
    """A grazing animal's eyes, on the sides of the head: a dark bead with a highlight."""
    return {"x": x, "y": y, "z": z, "out": 64, "up": 10, "w": size, "h": size, "rim": 0.0, "dome": size * 0.5, "iris": "K", "pupil": (0.0, 0.0), "glint": 0.34, **more}


# ===== Horse (a riding horse, 1.57 m at the withers): a bay, with black points and a blaze ======================
_CREST = ((-45, 160), (-54, 168), (-66, 178), (-78, 188), (-90, 196), (-101, 202), (-110, 201), (-117, 192))       # (y, z) of the top of the neck, to the forehead


def _mane(ctx, p, _tree):
    from mathutils import Vector

    def build(bm):                                                     # a thick crest of hair, its edge uneven, and the forelock at its end
        p.begin()
        rings = []
        for i, (y, z) in enumerate(_CREST):
            (y0, z0), (y1, z1) = _CREST[max(0, i - 1)], _CREST[min(len(_CREST) - 1, i + 1)]
            along = Vector((0, y1 - y0, z1 - z0)).normalized()
            up = Vector((0, along.z, -along.y))                         # square to the crest, away from the neck
            tall = 3.0 if i in (0, len(_CREST) - 1) else (10.5, 8.0)[i % 2]
            rings.append([(Vector((x, y, z)) + up * h) * ps.CM for x, h in ((3.6, -15.0), (4.8, 1.5), (1.5, tall), (-1.5, tall), (-4.8, 1.5), (-3.6, -15.0))])
        p.loft(bm, rings, ["M"] * (len(rings) - 1), "MM")
    ctx.make("mane", build, p.next, ["Neck1", "Neck2", "Head"], sub=0, smooth=False)


def _horse():
    d = {
        "body": _trunk([(-84, 134, 104, 11, 0.50, 0.66, 0.34), (-70, 149, 88, 21, 0.36, 0.66, 0.34), (-48, 160, 79, 24, 0.20, 0.60, 0.34), (-22, 152, 77, 27.5, 0.30, 0.62, 0.34),
                        (6, 149, 79, 29.5, 0.36, 0.62, 0.34), (30, 152, 86, 27, 0.36, 0.66, 0.34), (52, 158, 95, 27.5, 0.32, 0.68, 0.30), (72, 151, 104, 21, 0.30, 0.68, 0.30), (84, 138, 114, 10, 0.40, 0.66, 0.34)]),
        "hide": [((-103, 197), (-107, 165), 8, 0.5, 0.68, 0.32), ((-95, 195), (-101, 153), 9.5, 0.4, 0.66, 0.34), ((-82, 187), (-92, 132), 12.5, 0.32, 0.64, 0.36), ((-70, 177), (-84, 108), 17, 0.26, 0.60, 0.36),
                 ((-58, 166), (-68, 88), 21.5, 0.22, 0.60, 0.34), ((-46, 160), (-46, 79), 24.5, 0.20, 0.60, 0.34), ((-24, 152), (-22, 77), 28, 0.30, 0.62, 0.34), ((4, 148.5), (6, 80), 29.5, 0.36, 0.62, 0.34),
                 ((30, 152), (34, 87), 26.5, 0.36, 0.66, 0.34), ((54, 158), (60, 95), 27.5, 0.32, 0.68, 0.30), ((74, 151), (74, 104), 20, 0.30, 0.68, 0.30), ((84, 140), (81, 112), 8, 0.40, 0.66, 0.34)],
        "muscles": ((-24, 104, 9, 20, -2.0), (30, 112, 9, 20, -2.5)),
        "neck": [(-52, 126, 19, 37, 36), (-80, 157, 13, 27, 46), (-100, 180, 9.5, 18, 52)],
        "head": _skull([(-97, 196, 168, 7.5), (-105, 201, 162, 10.5), (-118, 191, 148, 11.5), (-134, 171, 136, 8.2), (-146, 155, 126, 7.4), (-154, 145, 121, 8.8), (-158, 139, 124, 7.2)]),
        "ears": [((6.0, -104, 196), (3.4, 0.4, -0.6), (0.2, 1.7, 0)), ((7.2, -104.5, 209), (3.3, 0.2, -0.2), (0.1, 1.0, 0)), ((7.6, -105.5, 223), (0.4, 0, 0), (0, 0.3, 0))],
        "tail": [(78, 147, 4.6), (91, 144, 6.0), (98, 127, 8.2), (101, 104, 9.4), (102, 80, 8.6), (102, 57, 6.2), (101, 42, 1.4)],
        "eyes": _side_eyes(11, -121, 177, 2.4), "feet": "hoof", "mouth": "own", "gait_leg": 100.0,
        "more": [_mane, _nostrils(4.6, -156.6, 137, 1.5), _chin(6.4, 124.5, 7.5, -154, -138, 11.0, "S")],
        **_legs(15, -50, [(146, 5, 2.5, 8, -4), (126, -3, 6, 16, 5.5), (106, -6, 8.5, 16.5, 3.5), (90, -1, 9.3, 13, 0.5), (72, 0, 7.4, 9.8), (50, -0.6, 6.2, 7.4), (31, 0, 4.3, 5.2), (14, 0, 5.0, 5.8), (9, -0.6, 5.4, 6.4), (0, -1.6, 7.2, 8.4)],
                14, 58, [(148, 2, 3, 12, 0), (130, 2, 7, 19, 8), (110, 3, 10, 19.5, 4.5), (90, -4, 10.5, 15.5, 1), (72, 4, 7.6, 10.5), (54, 14, 5.2, 8.0), (30, 9, 4.4, 5.4), (14, 4.6, 4.9, 5.8), (9, 3.8, 5.3, 6.3), (0, 2.4, 7.0, 8.3)], roots=(1, 1)),
    }
    coat = {"hide": ["A"] * 11, "body": ["A"] * 8, "neck": ["A"] * 2, "head": ["A", "A", "WAAAA", "WAAAA", "SSSSS", "S"], "head_caps": "AS", "front": ["A"] * 5 + ["M", "M", "M", "F"],
            "hind": ["A"] * 5 + ["M", "M", "M", "F"], "tail": ["M"] * 6, "ears": ["A"] * 2}
    return ps.pet("Horse", {"A": "brown_coat", "M": B, "S": B, "W": W, "F": "dark_brown", "K": "rubber", "H": "enamel_white"}, d, coat)


# ===== Sheep (a ewe in full wool, 0.79 m): a cloud on thin dark legs ============================================
def _sheep():
    d = {
        "body": _trunk([(-43, 71, 42, 12, 0.44, 0.70, 0.32), (-35, 77, 37, 19, 0.44, 0.70, 0.32), (-20, 79, 34.5, 22.0, 0.44, 0.70, 0.32), (-4, 77.5, 34.5, 21.5, 0.44, 0.70, 0.32), (12, 79, 34.5, 22.5, 0.44, 0.70, 0.32), (27, 77.5, 35, 21.8, 0.44, 0.70, 0.32), (38, 73, 38, 18, 0.44, 0.70, 0.32), (43, 66, 45, 10, 0.44, 0.70, 0.32)]),
        "neck": [(-32, 60, 13.5, 17, 25), (-43, 67, 11.5, 14, 30), (-52, 72, 7.0, 10.5, 30)],
        "head": _skull([(-49, 82, 64, 5.5), (-53, 85, 62, 7.2), (-58.5, 82, 58, 7.6), (-65, 75, 54.5, 5.8), (-70, 70, 52.5, 5.0), (-74, 66, 51, 5.2), (-76.5, 63.5, 53, 4.4)]),
        "ears": [((5.8, -54, 77), (0, 0.4, 2.2), (0, 1.0, -0.2)), ((11.5, -53, 77), (0, 0.5, 3.3), (0, 0.8, -0.1)), ((17.0, -52, 74.5), (0, 0.3, 2.3), (0, 0.6, 0)), ((20.0, -51.5, 72), (0, 0.1, 0.5), (0, 0.3, 0))],
        "ear_inner": ("P", 0.60),
        "tail": [(40, 66, 4.0), (45, 63, 4.4), (48, 57, 4.4), (49, 50, 4.2), (49, 44, 3.8), (48.5, 38, 3.2), (48, 33, 1.2)],
        "eyes": _side_eyes(7, -59.5, 73, 1.6, iris="E", rim=0.35, rim_c="K", pupil=(0.78, 0.34), glint=0.24), "feet": "cloven", "mouth": "own", "gait_leg": 40.0, "wool": 0.11,
        "more": [_pebbles("topknot", [((0, -49.5, 82.5), (7.8, 8.5, 6.4))], "A", ["Head"]), _nostrils(2.4, -76.0, 61, 0.8),
                 _chin(3.8, 54.0, 4.6, -74.5, -66, 3.6, "B")],
        **_legs(11, -24, [(50, 2, 5, 6, -4), (40, 1, 5.2, 6.4), (31, 0.4, 4.0, 4.8), (22, -0.2, 3.4, 3.9), (12, 0, 2.9, 3.3), (6.5, 0, 3.1, 3.5), (4.5, -0.3, 3.3, 3.8), (0, -0.7, 3.9, 4.6)],
                11, 26, [(54, 0, 6, 8, -4), (44, -1, 7.0, 9.2), (32, -3, 4.6, 5.6), (21, 5, 3.3, 3.9), (11, 2.5, 2.9, 3.3), (6.5, 1.2, 3.1, 3.5), (4.5, 0.8, 3.3, 3.8), (0, 0, 3.9, 4.6)]),
    }
    coat = {"body": ["A"] * 7, "neck": ["A"] * 2, "head": ["A", "ABBBB", "B", "B", "B", "B"], "head_caps": "AB", "front": ["A", "A", "B", "B", "B", "B", "F"],
            "hind": ["A", "A", "B", "B", "B", "B", "F"], "tail": ["A"] * 6, "ears": ["B"] * 3}
    return ps.pet("Sheep", {"A": W, "B": B, "F": "dark_brown", "K": "rubber", "P": "pink", "E": "paint_yellow", "H": "enamel_white"}, d, coat)


# ===== Pig (a market hog, 0.82 m): a long barrel, a flat snout, ears over the eyes and a curl of a tail =========
def _snout(ctx, p, _tree):
    from mathutils import Vector

    def build(bm):                                                     # the flat disc
        import math
        p.begin()
        rings = [[Vector((r * math.cos(t), y, 41.5 + r * 0.92 * math.sin(t))) * ps.CM for t in (math.tau * (j + 0.5) / 8 for j in range(8))] for y, r in ((-106.5, 8.6), (-109.5, 10.0), (-112.5, 9.4))]
        p.loft(bm, rings, ["N", "N"], "NN")
    ctx.make("snout", build, p.next, ["Head"], sub=0, smooth=False)


def _pig():
    d = {
        "body": _trunk([(-58, 73, 35, 17, 0.50, 0.68, 0.32), (-46, 80, 29, 25, 0.44, 0.68, 0.32), (-28, 84, 27, 29.5, 0.40, 0.68, 0.32), (-4, 86.5, 25, 30, 0.40, 0.64, 0.34),
                        (20, 87, 25, 29.5, 0.40, 0.64, 0.34), (40, 84, 29, 29.5, 0.42, 0.68, 0.30), (54, 75, 35, 24, 0.44, 0.68, 0.32), (62, 63, 43, 12, 0.50, 0.66, 0.34)]),
        "hide": [((-72, 76.5), (-72, 38), 14, 0.5, 0.68, 0.32), ((-60, 77.5), (-62, 33), 20, 0.46, 0.68, 0.32), ((-46, 81), (-48, 29), 26, 0.42, 0.68, 0.32), ((-28, 85), (-28, 26), 29.5, 0.38, 0.68, 0.32), ((-6, 87.5), (-6, 24.5), 30, 0.38, 0.64, 0.34),
                 ((16, 88), (16, 24), 29.5, 0.38, 0.64, 0.34), ((36, 85), (34, 28), 29.5, 0.40, 0.68, 0.30), ((50, 78.5), (48, 33), 25.5, 0.42, 0.68, 0.32), ((60, 67), (57, 42), 14, 0.46, 0.66, 0.34), ((63, 60), (61, 50), 6, 0.5, 0.66, 0.34)],
        "muscles": ((16, 48, 9, 16, -1.5),),
        "neck": [(-40, 55.5, 26, 28, 6), (-57, 55.5, 22, 24, 5), (-70, 57, 16, 20, 3)],
        "head": _skull([(-61, 76, 38, 14), (-69, 79, 36, 15.4), (-79, 74, 32, 15.8), (-90, 61, 29.5, 12.4), (-99, 54, 29.5, 9.4), (-105, 51.5, 31, 8.8), (-108, 50, 32.5, 8.2)]),
        "ears": [((10, -70, 76), (6.2, 0.8, -1.8), (0, 1.0, 1.8)), ((14, -78, 80), (6.4, 1.5, -2.6), (0, 0.6, 1.4)), ((15.5, -87, 75), (3.4, 0.8, -1.6), (0, 0.7, 0.8)), ((15.5, -92, 69), (0.5, 0.1, -0.2), (0, 0.4, 0.3))],
        "tail": [(58, 64, 2.5), (64, 67, 2.3), (69, 72, 2.1), (68, 78.5, 1.9), (62, 80, 1.7), (59.5, 75.5, 1.4), (63, 72, 0.7)],
        "eyes": _side_eyes(11, -82, 62, 1.7, out=50), "feet": "cloven", "mouth": "own", "gait_leg": 40.0,
        "more": [_snout, _nostrils(3.6, -111.6, 42, 1.5), _chin(5.6, 32.6, 3.8, -101.5, -88, 0.6, "A")],
        **_legs(15, -29, [(74, 4, 2.5, 8, 2), (58, 0, 5.5, 14.5, 9.6), (44, -1, 8.6, 14.5, 5.6), (32, 0, 8.4, 11, 1.5), (21, -0.2, 5.4, 6.2), (12, 0, 4.5, 5.0), (7, 0, 4.9, 5.4), (5, -0.3, 5.1, 5.6), (0, -0.6, 5.5, 5.7)],
                14, 36, [(76, 4, 2.5, 9, 2), (58, 1, 6.2, 18, 9.6), (44, 0, 9.5, 18, 6.5), (31, -4, 9, 12.5, 1.5), (20, 6, 5.0, 6.2), (11, 3, 4.4, 5.0), (7, 1.6, 4.8, 5.4), (5, 1, 5.0, 5.5), (0, 0.4, 5.4, 5.7)], roots=(1, 1)),
    }
    coat = {"hide": ["A"] * 9, "body": ["A"] * 7, "neck": ["A"] * 2, "head": ["A"] * 6, "front": ["A"] * 7 + ["F"], "hind": ["A"] * 7 + ["F"], "tail": ["A"] * 6, "ears": ["A"] * 3}
    return ps.pet("Pig", {"A": "pink", "N": "pink", "F": "dark_brown", "K": "rubber", "H": "enamel_white"}, d, coat)


# ===== Goat (a dairy goat, 0.81 m): slim and straight-backed, scimitar horns and a beard ========================
def _goat_horns(ctx, _p, _tree):
    from species import tube

    def build(bm):                                                     # up from the crown, then sweeping back and out
        for s in (-1, 1):
            tube(bm, [(s * 0.032, -0.585, 0.92), (s * 0.038, -0.575, 1.03), (s * 0.050, -0.52, 1.13), (s * 0.066, -0.44, 1.18), (s * 0.082, -0.36, 1.165), (s * 0.092, -0.31, 1.11)],
                 [0.027, 0.025, 0.021, 0.016, 0.011, 0.005], n=5)
    ctx.make("horns", build, lambda _c, _n: "horn_cream", ["Head"], sub=0, smooth=False)


def _beard(ctx, _p, _tree):
    ctx.make("beard", lambda bm: common.add_box(bm, (0, -0.785, 0.535), (0.036, 0.045, 0.11), taper=0.4, rot_deg=(180, 0, 0)), lambda _c, _n: W, ["Head"], sub=0, smooth=False)


def _goat():
    d = {
        "body": _trunk([(-47, 71, 53, 7, 0.50, 0.66, 0.34), (-39, 78, 46, 12.5, 0.34, 0.66, 0.34), (-28, 83, 41, 15, 0.16, 0.58, 0.36), (-11, 79.5, 41, 17, 0.26, 0.58, 0.38),
                        (7, 78.5, 39.5, 19, 0.28, 0.56, 0.38), (23, 80, 42, 17, 0.32, 0.62, 0.38), (34, 82.5, 47, 16, 0.44, 0.74, 0.32), (44, 77.5, 54, 11.5, 0.40, 0.70, 0.32), (49, 70, 60, 5.5, 0.50, 0.66, 0.34)]),
        "hide": [((-58, 92), (-61, 72), 5.4, 0.5, 0.68, 0.32), ((-53, 90), (-56, 68), 6, 0.4, 0.66, 0.34), ((-46, 86), (-51, 60), 7.5, 0.34, 0.64, 0.36), ((-38, 83.5), (-47, 50), 10.5, 0.24, 0.60, 0.36), ((-28, 83), (-33, 42), 14.5, 0.16, 0.58, 0.36),
                 ((-12, 79.5), (-12, 41), 17, 0.26, 0.58, 0.38), ((6, 78.5), (6, 39.5), 19, 0.28, 0.56, 0.38), ((22, 80), (22, 42), 17, 0.32, 0.62, 0.38), ((34, 82.5), (36, 47), 15.5, 0.50, 0.74, 0.32), ((44, 77), (45, 55), 11, 0.42, 0.70, 0.32),
                 ((49, 70), (48, 61), 5, 0.50, 0.66, 0.34)],
        "muscles": ((33, 76, 5, 5, 1.2), (21, 62, 7, 12, -2.0)),
        "neck": [(-33, 63, 10.5, 18, 32), (-46, 74, 7.8, 13, 42), (-56, 83, 5.6, 9, 46)],
        "head": _skull([(-54, 92, 73, 4.8), (-58.5, 95, 71, 6.6), (-64.5, 91, 67, 7.0), (-71.5, 83, 62, 5.2), (-77, 77, 59.5, 4.6), (-81.5, 72.5, 58, 4.9), (-84, 70, 60, 4.1)]),
        "ears": [((5.2, -58.5, 85), (0, 0.5, 2.2), (0, 1.0, -0.2)), ((11.5, -57.5, 86), (0, 0.6, 3.3), (0, 0.8, -0.1)), ((15.5, -56.5, 83.5), (0, 0.4, 2.3), (0, 0.6, 0)), ((18.2, -56, 81), (0, 0.1, 0.5), (0, 0.3, 0))],
        "ear_inner": ("P", 0.60),
        "tail": [(43, 74, 2.4), (47, 77, 3.0), (49.5, 80.5, 2.9), (50.5, 83.5, 2.6), (50.2, 86, 2.1), (49.2, 88, 1.5), (48, 89, 0.5)],
        "eyes": _side_eyes(6.6, -65.8, 82, 1.5, iris="E", rim=0.30, rim_c="K", pupil=(0.78, 0.34), glint=0.24), "feet": "cloven", "mouth": "own", "gait_leg": 46.0,
        "more": [_goat_horns, _beard, _nostrils(2.3, -83.5, 67.5, 0.8), _chin(3.6, 61.0, 4.4, -82, -73, 3.6, "B")],
        **_legs(9, -30, [(76, 3, 1.8, 5, -2), (66, -2, 3.2, 8.5, 3.5), (55, -3, 4.8, 8.6, 2), (45, -0.5, 5.6, 7, 0), (36, 0.2, 4.0, 5.0), (26, -0.2, 3.2, 3.8), (14, 0, 2.6, 3.1), (7, 0, 2.9, 3.4), (5, -0.3, 3.1, 3.6), (0, -0.8, 3.7, 4.6)],
                8.5, 33, [(78, 1, 2, 7, 0), (68, 1, 4, 10, 4.5), (57, 1, 6, 10.5, 2.5), (46, -3, 6, 8.5, 0.5), (36, 1, 4.2, 5.6), (24, 6, 3.0, 3.9), (13, 3, 2.6, 3.1), (7, 1.4, 2.9, 3.4), (5, 1, 3.1, 3.6), (0, 0, 3.7, 4.6)], roots=(1, 1)),
    }
    coat = {"hide": ["AABBB"] * 10, "body": ["AABBB"] * 8, "body_caps": "BB", "neck": ["AAABB"] * 2, "head": ["A", "AAAAB", "BAAAA", "BAAAA", "B", "B"], "head_caps": "AB",
            "front": ["A"] + ["B"] * 3 + ["A"] * 4 + ["F"], "hind": ["A"] + ["B"] * 3 + ["A"] * 4 + ["F"], "tail": ["B"] * 6, "ears": ["A"] * 3}
    return ps.pet("Goat", {"A": "brown_coat", "B": W, "F": "dark_brown", "K": "rubber", "P": "pink", "E": "paint_yellow", "H": "enamel_white"}, d, coat)


FARM = {"horse": _horse(), "sheep": _sheep(), "pig": _pig(), "goat": _goat()}
