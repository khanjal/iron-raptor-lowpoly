"""Dogs and cats as species dicts for quadruped_builder.py: the cats are drawn here, the dogs in species_farm_dog.py, both from pet_shapes.py's planes.

    DOGS = {"dog_collie": ..., "dog_retriever": ..., ...}
    make_cat(...)  and  CATS = {"cat_tabby": ..., "cat_black": ..., ...}

A cat is one drawing (`_cat_drawing`, in cm for a cat 0.27 m to the back) with a few build arguments (a kitten's big head and short legs, a siamese's wedge face and
slim body) and a coat: tables of letters, one per plane of the model (pet_shapes.Painter), so every marking ends on an edge.
"""

import math
import os
from functools import partial
from types import SimpleNamespace

import pet_shapes as ps
import species_farm_dog
from pet_shapes import ring

# the two of the collie's coats that are models of their own on the site, with its bones and clips; their markings are cut into the skin (collie_marks.py)
_PATTERNS = {"dog_collie_" + skin: species_farm_dog.make_farm_dog("DogCollie" + skin.capitalize(), skin) for skin in ("merle", "brindle")}
DOGS = {**species_farm_dog.DOGS, **_PATTERNS}

# The farm dog's other coats (issue #275): the same mesh with the faces painted differently, one FBX each (GN_DogCollie<Coat>_faceted_01.fbx, the model only: the game swaps its mesh
# onto the dog that is in the scene, which keeps the one skeleton and the one set of clips). They are not in DOGS, and gn_animal_clips.py skips them: no clips are made for them.
DOG_SKINS = {
    "dog_collie_" + skin: species_farm_dog.make_farm_dog("DogCollie" + "".join(w.capitalize() for w in skin.split("_")), skin)
    for skin in species_farm_dog.SKINS if skin != species_farm_dog.DEFAULT_SKIN and "dog_collie_" + skin not in _PATTERNS
}


# ===== Cats ====================================================================================================
ROUNDS = set(os.environ.get("CAT_ROUNDS", "1,2,3,4,5,6,7").split(","))          # PROTOTYPE: which face changes are on
# the tails: (behind the rump, above it, radius) in cm
CAT_TAILS = {
    "curl": ((-2.6, 0.2, 2.1), (1.8, 2.2, 2.1), (5.0, 5.8, 2.0), (6.2, 10.4, 1.95), (5.4, 15.0, 1.85), (3.0, 18.8, 1.7), (0.2, 20.6, 1.0)),           # up, the tip over the back
    "straight": ((-2.6, 0.2, 2.1), (1.4, 2.8, 2.05), (2.8, 7.2, 1.95), (3.4, 11.8, 1.85), (3.7, 16.2, 1.75), (3.9, 20.2, 1.6), (4.0, 23.4, 0.9)),    # a greeting
    "question": ((-2.6, 0.2, 2.1), (1.6, 2.8, 2.05), (3.0, 7.2, 1.95), (2.8, 11.8, 1.9), (3.4, 16.2, 1.8), (6.0, 19.4, 1.7), (9.4, 19.6, 1.0)),      # up, the tip hooked back
    "sweep": ((-2.6, 0.0, 2.1), (2.2, -0.2, 2.1), (6.6, -2.8, 2.0), (10.4, -6.6, 1.95), (14.6, -9.0, 1.85), (18.8, -7.8, 1.7), (22.0, -4.4, 1.0)),   # low and easy, the tip lifted
}


def _lips(end, head, up, line=0.28):
    """The mouth on the muzzle's end `end`: a short stem from the nose and two soft arms (a flat omega), as one outline of (x, z) in cm."""
    w = line * head
    stem_top, mid = end.top - 0.55 * head * up, end.top - 1.45 * head * up
    reach = end.w * 1.08
    arm = [(reach * x, mid + head * up * z) for x, z in ((0.3, -0.34), (0.68, -0.42), (1.0, -0.10))]
    left = [(-x, z) for x, z in arm[::-1]]
    upper = [(x, z + w / 2) for x, z in left] + [(-w / 2, mid + w / 2), (-w / 2, stem_top), (w / 2, stem_top), (w / 2, mid + w / 2)] + [(x, z + w / 2) for x, z in arm]
    lower = [(x, z - w / 2) for x, z in [*left, (0.0, mid), *arm]]
    return {"outline": upper + lower[::-1], "width": w}


def _inside(x, z, ring):
    """Whether (x, z) is within the octagon of `ring`."""
    o = ps.octagon(ring)
    return ps._in_outline(SimpleNamespace(x=x, y=z), [SimpleNamespace(x=a, y=b) for a, b in o])


def _cat_ears(skull, ex, ey, ez, e, turn, wide=1.0, thick=1.0, skew=0.5):
    """The left ear turned `turn` degrees outwards, to a point, the four corners of its foot all drawn in until they are inside the skull."""
    stations = [((ex, ey, ez), (3.0 * e * wide, skew * e, -2.1 * e * wide), (0.2 * e * thick, 1.0 * e * thick, 0)),
                ((ex + 1.0 * e, ey + 0.1, ez + 4.0 * e), (1.95 * e * (1 + (wide - 1) * 0.7), 0.3 * e, -0.45 * e), (0.1, 0.6 * e, 0)),
                ((ex + 1.9 * e, ey + 0.2, ez + 7.7 * e), (0.07 * e, 0.01 * e, 0), (0, 0.08 * e, 0))]
    a = math.radians(turn)
    out = []
    for c, w, t in stations:
        w, t = ((v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2]) for v in (w, t))
        out.append([tuple(c[i] + sw * w[i] + st * t[i] for i in range(3)) for sw, st in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
    foot = []
    for x, y, z in out[0]:
        r = ps.ring_at(skull, y)                                     # straight down, so the ear keeps its outline; in from the side only if it must
        x = math.copysign(min(abs(x), (0.8 if "6" in ROUNDS else 0.93) * r.w), x)
        while z > r.bottom and not _inside(x, z + (0.3 if "6" in ROUNDS else 1.1), r):
            z -= 0.1
        foot.append((max(x, 0.5) if "6" in ROUNDS else x, y, z))                # the two ears' feet never meet on the middle line
    return [foot, *out[1:]]


def _wedge_ears(skull, ey, e, outer, inner, tip):
    """A left ear that is one triangle, its edges straight from the foot to the point: outer and inner the foot's two ends (x, z), tip the point's; the outer end
    carries on the face's wedge. The foot's corners are drawn down until they are inside the skull."""
    a = math.radians(14)

    def station(x, z, wx, wz, t):
        w = (wx * math.cos(a), wx * math.sin(a), wz)
        tv = (t[0] * math.cos(a) - t[1] * math.sin(a), t[0] * math.sin(a) + t[1] * math.cos(a), 0)
        return [tuple((x, ey, z)[i] + sw * w[i] + st * tv[i] for i in range(3)) for sw, st in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

    base = station((outer[0] + inner[0]) / 2, (outer[1] + inner[1]) / 2, (outer[0] - inner[0]) / 2, (outer[1] - inner[1]) / 2, (0.2 * e, 1.05 * e))
    foot = []
    for x, y, z in base:
        r = ps.ring_at(skull, y)
        x = max(0.5, math.copysign(min(abs(x), 0.9 * r.w), x))
        while z > r.bottom and not _inside(x, z + 0.3, r):
            z -= 0.1
        foot.append((x, y, z))
    point = station(tip[0], tip[1], 0.07 * e, 0.0, (0.0, 0.08 * e))
    return [foot, [tuple(p + (q - p) * 0.52 for p, q in zip(one, two)) for one, two in zip(foot, point)], point]


def _cat_drawing(slim=1.0, head=1.06, wedge=0.0, leg=1.0, body_len=1.0, ear=1.0, eye=1.0, tail=1.0, tail_shape="curl", face="round"):
    """The cat, in cm. slim: the body's and legs' girth; head: the head's size about the end of the neck; wedge: 0 a round face, 1 a siamese's narrow one; leg: the
    legs' length below the body; ear, eye, tail: their sizes; tail_shape: one of CAT_TAILS."""
    drop = 11.0 * (1 - leg)                                                # the body comes down with shorter legs

    def b(y, top, bottom, w):
        return ring(y * body_len, top - drop, bottom - drop, w * slim, tw=0.46, bw=0.40, up=0.66, lo=0.42)

    # a lithe body: a deep little chest, the loin tucked up, the back rising to round haunches
    body = [b(-14.6, 22.6, 15.6, 3.4), b(-11.0, 25.6, 12.6, 5.9), b(-4.0, 25.6, 12.0, 6.3), b(4.0, 25.6, 13.6, 5.7), b(11.0, 27.0, 15.2, 6.0),
            b(16.0, 26.6, 15.4, 5.8), b(19.6, 23.6, 17.6, 3.6)]
    yf, yh = -9.6 * body_len, 13.0 * body_len
    # the neck: short, thick and steep, so the head is carried over the paws
    ny, nz = yf - 1.4, 20.0 - drop
    hy, hz = ny - 6.0, nz + 10.4
    neck = [(ny + 1.4, nz, 5.2 * slim, 6.0, 48), (ny - 2.8, nz + 4.6, 4.8 * slim, 5.4, 50), (hy + 0.6, hz - 0.8, 4.6 * slim, 5.0, 50)]

    def h(f, top, bottom, w, **kw):                                        # f: forward of the neck's end; the heights from it
        return ring(hy - f * head, hz + top * head, hz + bottom * head, w * head, **kw)

    n = 1 - 0.16 * wedge
    skull = [h(-4.4, 3.6, -2.6, 4.3 * n, tw=0.6, bw=0.6),
             h(-0.6, 6.0, -4.0, 7.2 * n, tw=0.56, bw=0.56, up=0.66, lo=0.30),            # the crown, which carries the ears
             h(3.8, 5.4, -4.7, 7.5 * n, tw=0.50, bw=0.50, up=0.62, lo=0.24),             # the brow above and the cheeks below: the widest
             h(6.7 + 0.7 * wedge, 0.7, -4.5, 3.5 * n, tw=0.42, bw=0.62, up=0.62, lo=0.30),            # the muzzle's root: the wide step back to the cheeks is the eyes' plane
             h(8.7 + 1.7 * wedge, -0.5, -4.1, 2.5 * n, tw=0.55, bw=0.6, up=0.66, lo=0.36)]
    crown = skull[1]
    ex, ez, ey, e = crown.w * 0.62, crown.top - 2.1 * head, crown.y - 0.6 * head, head * ear
    ears = [((ex, ey, ez), (2.75 * e, 0.5 * e, -1.9 * e), (0.2 * e, 1.0 * e, 0)),
            ((ex + 1.0 * e, ey + 0.1, ez + 4.0 * e), (1.75 * e, 0.3 * e, -0.45 * e), (0.1, 0.6 * e, 0)),
            ((ex + 1.9 * e, ey + 0.2, ez + 7.6 * e), (0.28 * e, 0.05, 0), (0, 0.2 * e, 0))]
    front = {"x": 3.7 * slim, "y": yf, "joints": (3, 4),
             "profile": [(20.0 - drop, 0.8, 2.0, 3.4, -1.0), (14.0 - drop, 0.7, 2.3 * slim, 3.1), (9.0 * leg, 0.0, 1.8 * slim, 2.1), (4.8 * leg, -0.1, 1.65 * slim, 1.8),
                         (2.5, -0.5, 1.9, 2.2), (1.5, -1.3, 2.35, 3.2), (0.0, -1.4, 2.4, 3.4)]}
    hind = {"x": 3.9 * slim, "y": yh, "joints": (2, 4),
            "profile": [(23.0 - drop, 0.4, 2.0, 4.4, -1.2), (17.0 - drop, -0.4, 3.2 * slim, 5.9), (11.6 * leg, -2.2, 2.5 * slim, 3.9), (8.2 * leg, 1.2, 1.95 * slim, 2.6),
                        (5.6 * leg, 3.2, 1.8 * slim, 2.1), (2.9, 2.7, 1.8, 2.1), (1.6, 1.4, 2.3, 3.2), (0.0, 1.6, 2.4, 3.5)]}
    ty, tz, t = body[-1].y, body[-1].top - 2.2, tail
    path = [(ty + y * t if y > 0 else ty + y, tz + z * t, r) for y, z, r in CAT_TAILS[tail_shape]]
    eyes = {"x": 3.9 * head * n, "y": hy - 4.4 * head, "z": hz + 1.5 * head, "out": 30, "up": 4, "w": 1.55 * head * eye, "h": 1.65 * head * eye, "rim": 0.32 * head, "lean": 0.0, "inlaid": True,
            "pupil": (0.42, 0.80), "slant": 14, "glint": 0.24}
    d = {"body": body, "neck": neck, "head": skull, "ears": ears, "ear_inner": ("P", 0.66), "front": front, "hind": hind, "tail": path, "eyes": eyes,
         "nose": (1.0 * head, 1.1 * head, 0.5 * head, "P", 0.15), "gait_leg": 20.0, "mouth": "pads", "bones_head": skull, "bones_ear": ears[0]}
    face = face if "5" in ROUNDS else "round"
    kitten, siamese = face == "kitten", face == "wedge"

    # which of the four drawn stretches of coat each stretch of the head takes, and where the crown, the brow and the muzzle's root are
    d["head_rows"], d["face_rings"] = (0, 1, 2, 3), (1, 2, 3)
    if "1" in ROUNDS:
        brow, muz = skull[2], 0.75 if kitten else 1.0

        def m(f, top, bottom, w, **kw):                                    # a muzzle's ring: a kitten's is shorter and smaller
            return h(3.8 + (f - 3.8) * muz, top, bottom * (0.9 if kitten else 1.0), w * (0.86 if kitten else 1.0), **kw)

        tops = (1.7, 0.3, -0.5) if siamese else (0.7, -0.3, -0.6)
        widths = (3.5, 2.6, 1.8) if siamese else (3.6, 3.0, 1.9)
        if siamese and "6" in ROUNDS:
            widths = (3.15, 2.3, 1.65)
        if "7" in ROUNDS:                                                  # a blunt end: the bridge turns down into it, the chin a little back
            tops = (*tops[:2], -0.85 if siamese else -1.1)
        root = m(6.7 + 0.7 * wedge, tops[0], -4.5, widths[0] * n, tw=0.42, bw=0.50, up=0.62, lo=0.30)
        pads = m(8.1 + 1.2 * wedge, tops[1], -4.1, widths[1] * n, tw=0.50, bw=0.50, up=0.66, lo=0.36)
        end = m(9.0 + 1.7 * wedge, tops[2], -3.45 if "7" in ROUNDS else -3.1, widths[2] * n, tw=0.55, bw=0.55, up=0.66, lo=0.36)
        upper, d["head_rows"] = [skull[0], crown, brow], (0, 1, 2, 3, 3)
        if "2" in ROUNDS:
            if siamese:                                                    # one straight-sided wedge, one straight line down the nose
                upper = [skull[0], h(-0.6, 6.0, -4.0, 7.3 * n, tw=0.48, bw=0.50, up=0.64, lo=0.34),
                         h(2.4, 5.4, -4.6, 6.7 * n, tw=0.48, bw=0.38, up=0.67, lo=0.40),
                         h(4.7, 3.7, -4.7, 5.8 * n, tw=0.48, bw=0.38, up=0.66, lo=0.42)]
                if "7" in ROUNDS:
                    upper = [skull[0], h(-0.6, 6.0, -4.0, 7.2 * n, tw=0.46, bw=0.30, up=0.72, lo=0.60),
                             h(2.4, 5.4, -4.6, 7.45 * n, tw=0.46, bw=0.28, up=0.72, lo=0.60),
                             h(4.7, 3.7, -4.7, 6.5 * n, tw=0.46, bw=0.28, up=0.70, lo=0.56)]
            else:
                up = 0.4 if kitten else 0.0
                upper = [skull[0], h(-0.6, 6.0 + up, -4.0, 7.2 * n, tw=0.52, bw=0.50, up=0.65, lo=0.32),
                         h(2.4, 5.7 + up * 1.5, -4.6, 7.5 * n, tw=0.52, bw=0.40, up=0.65, lo=0.36),
                         h(4.5, 4.0 + up, -4.7 + up, (7.5 if kitten else 7.2) * n, tw=0.52, bw=0.40, up=0.60, lo=0.34 if kitten else 0.38)]
            d["head_rows"], d["face_rings"] = (0, 1, 1, 2, 3, 3), (1, 3, 4)
        skull = [*upper, root, pads, end]
        k = head * (0.86 if kitten else 1.0)
        d.update(head=skull, head_fine=(0,), chin=0.30, mouth="cut", lips=_lips(end, head, 0.85 if kitten else 1.0),
                 nose=(1.1 * k, 1.05 * k, 0.5 * k, "P", 0.15), nose_face=((1, 0), (0.85, -0.3), (0.16, -1), (-0.16, -1), (-0.85, -0.3), (-1, 0)))
        if face == "kitten":
            d["lips"] = _lips(end, head * 0.9, 0.9)
        if "6" in ROUNDS:                                                  # the nose lies on the muzzle's end, its top the end of the bridge's line
            if siamese:
                k = head * 0.92
                d["nose"] = (0.95 * k, 1.0 * k, 0.5 * k, "P", 0.15)
            d["nose_flat"] = (0.30, (pads.top - end.top) / (pads.y - end.y), 0.14 * head)
        if "7" in ROUNDS:
            d["chin"] = 0.12
            d["nose_flat"] = (0.12, d["nose_flat"][1], 0.19 * head, True)
            d["lips"] = _lips(end, head * 0.9 if kitten else head, 0.8)
            if siamese:                                                    # pink, so it shows on every point colour
                d["lips"] = {**_lips(end, head, 0.8, 0.22), "letter": "P"}
    if "3" in ROUNDS:
        big = 1.08 if kitten else 1.0
        eyes.update(x=3.65 * head * n, out=24, lean=0.25, w=1.74 * head * eye * big, h=1.56 * head * eye * big, rim=0.32 * head, slant=15, sides=14, almond=0.10,
                    pupil=(0.34, 0.86), pupil_slant=0)
        if kitten:
            eyes.update(z=hz + 1.0 * head, rim=0.40 * head, sides=12)
        if siamese:
            eyes.update(slant=21, h=1.42 * head * eye, almond=0.16, z=hz + 1.6 * head)
    if "6" in ROUNDS:
        if kitten:
            eyes["pupil"] = (0.58, 0.82)
        else:                                                              # almonds, not rounds
            eyes["h"] *= 0.88
            if not siamese:
                eyes["slant"] = 16
    if "7" in ROUNDS and siamese:
        eyes.update(x=3.25 * head * n, w=eyes["w"] * 1.25, h=eyes["h"] * 1.25, rim=0.34 * head, slant=21, z=hz + 1.4 * head)
    if "4" in ROUNDS:
        big = 1.08 if siamese else 1.0
        ex4 = ex if not siamese else 4.6 * head * n
        if "6" in ROUNDS:                                                  # the foot stands between the crown's ring and the forehead's: it meets one plane of the skull
            d["ears"] = _cat_ears(skull, ex4, crown.y - 1.65 * head, ez, e * big, 14, wide=1.2 if siamese else 1.0, thick=0.72, skew=0.05)
        else:
            d["ears"] = _cat_ears(skull, ex4, crown.y - 1.7 * head, ez, e * big, 25)
    if "7" in ROUNDS and siamese:
        crown, forehead = skull[1], skull[2]
        e = head * ear
        tall = crown.top - 2.1 * head + 7.7 * e * 1.08 * 0.88
        d["ears"] = _wedge_ears(skull, crown.y - 1.65 * head, e, (forehead.w * 0.96, hz + 2.3 * head), (1.0 * head, crown.top - 0.4 * head), (forehead.w * 1.13, tall))
    return d


# how each pattern paints the planes (rows: pet_shapes' text). Letters: A the coat, B the second colour (white), C the third (stripes, points)
_PLAIN = {"body": ["A"] * 6, "neck": ["A"] * 2, "head": ["A"] * 4, "front": ["A"] * 6, "hind": ["A"] * 7, "tail": ["A"] * 6, "ears": ["A"] * 2}
_CAT_COATS = {
    "solid": _PLAIN,
    # ginger with a white muzzle, bib, belly and socks, the stripes laid over the back and round the tail and the thighs
    "tabby": {"body": ["AABBB", "AAABB", "AAAAB", "AAAAB", "AAAAB", "AAAAA"], "body_caps": "BA", "neck": ["AAABB", "AAABB"], "head": ["A", "AAABB", "AAABB", "BBBBB"],
              "head_caps": "AB", "front": ["A", "A", "A", "B", "B", "B"], "hind": ["A", "A", "C", "A", "B", "B", "B"], "tail": ["A", "C", "A", "C", "A", "C"], "ears": ["A"] * 2},
    # a dinner jacket: black, the shirt front, the muzzle and all four feet white
    "tuxedo": {"body": ["AABBB", "AAAAB", "AAAAB", "AAAAB", "AAAAA", "AAAAA"], "body_caps": "BA", "neck": ["AAABB", "AAABB"], "head": ["A", "AAAAB", "BAABB", "BBBBB"],
               "head_caps": "AB", "front": ["A", "A", "A", "B", "B", "B"], "hind": ["A", "A", "A", "A", "B", "B", "B"], "tail": ["A"] * 5 + ["B"], "ears": ["A"] * 2},
    # white with big ginger and black patches, a face half and half
    "calico": {"body": ["BBBBBBBB", "AABBBBBB", "ABBBBCCB", "CBBBBCCC", "CCBBBBAC", "CCBBBAAA"], "body_caps": "BA", "neck": ["ABBBBBCB", "ABBBBBCB"],
               "head": ["AABBBCCB", "AAABBCCB", "AABBBBCB", "BBBBB"], "head_caps": "BB", "front": ["B"] * 6, "hind": ["A", "A", "B", "B", "B", "B", "B"],
               "tail": ["C", "C", "A", "A", "C", "C"], "ears": ["A"] * 2, "ears_right": ["C"] * 2},
    # a pale body with dark points: the mask, the ears, the legs and the tail
    "siamese": {"body": ["A"] * 6, "body_caps": "AA", "neck": ["A"] * 2, "head": ["A", "AAAAA", "CCCCC", "CCCCC"], "head_caps": "AC", "front": ["A", "A", "C", "C", "C", "C"],
                "hind": ["A", "A", "C", "C", "C", "C", "C"], "tail": ["C"] * 6, "ears": ["C"] * 2},
}
_BANDS = ((-9.0, -6.2, 0.75), (-3.4, -0.4, 0.95), (2.4, 5.4, 0.95), (8.2, 11.2, 0.75), (13.6, 16.0, 0.6))


def _on_profile(d, z):
    """Where the head's middle line, from the crown to the muzzle's root, stands at the height z, so a mark lands where it is drawn."""
    profile = d["head"][d["face_rings"][0]:d["face_rings"][2] + 1]
    for above, below in zip(profile, profile[1:]):
        if z >= below.top:
            return below.y + (above.y - below.y) * min(1.0, (z - below.top) / (above.top - below.top))
    return profile[-1].y


def _letter_m(d):
    """The tabby's M: a middle bar coming to a point towards the nose, and one over each eye's inner corner leaning in at its foot, all running on over the crown."""
    crown, brow, root = (d["head"][i] for i in d["face_rings"])
    size = (crown.top - root.top) / (6.0 - 0.7)
    look, over = (0.0, -0.6, 0.8), (brow.y, brow.top)

    def at(x, z):
        z = root.top + (z - 0.7) * size
        return (x * size, _on_profile(d, z), z)

    def top(x):
        return (x * size, crown.y - 0.3, crown.top)

    middle = [at(-0.1, 1.5), at(0.1, 1.5), (0.8 * size, *over), top(0.8), top(-0.8), (-0.8 * size, *over)]
    side = [at(1.8, 3.1), at(2.1, 3.1), (3.0 * size, *over), top(3.1), top(2.0), (1.9 * size, *over)]
    return [(middle, look), (side, look)]


def _forehead(d):
    """The tabby's M: three bars up the forehead, over the brow's edge and on across the crown (a mark for each plane)."""
    if "6" in ROUNDS:
        return _letter_m(d)
    crown, brow, root = (d["head"][i] for i in d["face_rings"])
    front, above = (0.0, -1.0, 0.5), (0.0, -0.15, 1.0)
    marks = []
    if "2" in ROUNDS:                                                           # one outline a bar, seen from above and ahead: the forehead is a curve now
        size = (crown.top - root.top) / (6.0 - 0.7)
        for x0, x1, foot in ((-0.11, 0.11, 2.6), (0.24, 0.40, 3.9)):
            lo, hi, z = brow.w * x0, brow.w * x1, root.top + (foot - 0.7) * size
            marks.append(([(lo * 0.7, brow.y - 0.3, z), (hi * 0.8, brow.y - 0.3, z), (hi, brow.y, brow.top), (hi, crown.y - 0.3, crown.top),
                           (lo, crown.y - 0.3, crown.top), (lo, brow.y, brow.top)], (0.0, -0.6, 0.8)))
        return marks
    for x0, x1, foot in ((-0.12, 0.12, 0.25), (0.26, 0.42, 0.62)):              # shares of the brow's half width, and how far up from the muzzle's root each starts
        lo, hi = brow.w * x0, brow.w * x1
        z = root.top + (brow.top - root.top) * foot
        marks.append(([(lo * 0.8, brow.y, z), (hi * 0.8, brow.y, z), (hi, brow.y, brow.top - 0.1), (lo, brow.y, brow.top - 0.1)], front))
        marks.append(([(lo, brow.y + 0.08, brow.top), (hi, brow.y + 0.08, brow.top), (hi, crown.y - 0.3, crown.top), (lo, crown.y - 0.3, crown.top)], above))
    return marks


def make_cat(name, size=1.0, pattern="solid", c1="orange_cat", c2="paint_white", c3="dark_brown", iris="corn_green", **build):
    """A house cat, 0.27 m to the back at size 1. pattern: solid, tabby, tuxedo, calico or siamese; c1, c2, c3: its colours; build: _cat_drawing's arguments.
    Stylised (docs/assets/briefs/animals.md, "Stylised"): a head as wide as the body with cheeks, tall ears and big eyes on planes that look forward and out."""
    d = ps.scaled(_cat_drawing(**build), size)
    if pattern == "tabby":
        along = size * build.get("body_len", 1.0)
        bands = [(y0 * along, y1 * along, reach) for y0, y1, reach in _BANDS]
        d["stripes" if ps.FINE else "bands"] = bands                      # cut into the body and legs (fine), or laid over the back
        if not ps.FINE:
            d["more"] = [partial(_laid_bands, d)]
        d["face_marks"] = [(poly, look, "C") for poly, look in _forehead(d)]
    colours = {"A": c1, "B": c2, "C": c3, "K": "rubber", "H": "enamel_white", "P": "pink", "E": iris}
    if pattern == "solid" and c1 == "black" or pattern == "tuxedo":
        d["eyes"]["rim_c"] = "R"
    colours["R"] = "rubber"
    coat = dict(_CAT_COATS[pattern])
    coat["head"] = [coat["head"][i] for i in d["head_rows"]]
    if "5" in ROUNDS:
        _cat_markings(d, coat, pattern)
    return ps.pet(name, colours, d, coat)


def _cat_markings(d, coat, pattern):
    """The faces of the patterned cats: a narrow blaze for the tuxedo and the calico, a mask round the eyes and down the nose for the siamese."""
    crown, brow, root = (d["head"][i] for i in d["face_rings"])
    k, z0 = (crown.top - root.top) / (6.0 - 0.7), root.top
    ahead = (0.0, -1.0, 0.5)

    on_profile = partial(_on_profile, d)

    def poly(points):
        return [(x * k, on_profile(z0 + (z - 0.7) * k), z0 + (z - 0.7) * k) for x, z in points]

    rows = coat["head"]
    if pattern == "tuxedo":
        rows[-3:] = ["AAABB", "BBBBB", "BBBBB"]
        d["face_marks"] = [(poly(((-0.2, 3.5), (0.2, 3.5), (2.1, 0.55), (2.1, 0.1), (-2.1, 0.1), (-2.1, 0.55))), ahead, "B")]
    elif pattern == "calico":
        # eight letters: upper bevel, side, lower bevel (left, orange), bottom, lower, side, upper bevel (right, black), top
        rows[:] = [rows[0], *(r[:7] + "A" for r in rows[1:-2]), *rows[-2:]]
        rows[-3] = "AABBBBCA"
        half = [(-4.4, on_profile(root.top - 0.3), root.top - 0.3), (0.0, on_profile(root.top - 0.3), root.top - 0.3), (0.0, brow.y, brow.top),
                (0.0, crown.y, crown.top), (-4.4, crown.y, crown.top), (-4.4, brow.y, brow.top)]
        if "6" in ROUNDS:                                                  # no corners on the brow's crease: they left a sliver
            half = [half[0], half[1], *half[3:5]]
        d["face_marks"] = [(half, (0.0, -0.6, 0.8), "C"),
                           (poly(((-0.2, 3.8), (0.25, 3.8), (2.0, 0.55), (2.0, 0.1), (-2.0, 0.1), (-2.0, 0.55))), ahead, "B")]
        if "6" in ROUNDS:                                                  # the white runs on up as a narrow band between the black and the orange
            band = 0.6 / k
            blaze = [(-band * k, crown.y, crown.top), (band * k, crown.y, crown.top), (band * k, brow.y - 0.6 * k, brow.top - 0.7 * k),
                     *poly(((2.0, 0.55), (2.0, 0.1), (-2.0, 0.1), (-2.0, 0.55))), (-band * k, brow.y - 0.6 * k, brow.top - 0.7 * k)]
            d["face_marks"][1] = (blaze, (0.0, -0.6, 0.8), "B")
    elif pattern == "siamese":
        d["face_marks"] = [(poly(((-6.4, 0.2), (-6.2, 3.3), (-4.4, 4.3), (-2.0, 4.3), (0.0, 3.6), (2.0, 4.3), (4.4, 4.3), (6.2, 3.3), (6.4, 0.2))), ahead, "C")]
        rows[-3] = "CCCCC"
        if "6" in ROUNDS:                                                  # one plane a side: round the eyes and down the cheek
            del d["face_marks"]
            rows[-3] = "AAAAA"
            f = brow.y
            d["mask"] = ([((0.0, f + 0.3 * k, root.top - 0.7 * k), (0.2, -1.0, 0.3))], "C")
            if "7" in ROUNDS:
                widest = d["head"][2]
                d["mask"] = ([((0.0, widest.y + 2.4 * k, widest.bottom + 0.65 * (widest.top - widest.bottom)), (0.0, -1.0, 0.25))], "C")


def _laid_bands(d, ctx, p, tree):
    ps.make_bands(ctx, p, d["body"], d["bands"], "C")


CATS = {
    "cat_tabby":   make_cat("CatTabby", pattern="tabby", c1="orange_cat", c3="rust"),
    "cat_black":   make_cat("CatBlack", c1="black", iris="paint_yellow", tail_shape="sweep"),
    "cat_orange":  make_cat("CatOrange", c1="orange_cat"),
    "cat_tuxedo":  make_cat("CatTuxedo", pattern="tuxedo", c1="black", iris="paint_yellow", tail_shape="question"),
    "cat_calico":  make_cat("CatCalico", pattern="calico", c1="orange_cat", c3="black", tail_shape="sweep"),
    "cat_siamese": make_cat("CatSiamese", face="wedge", pattern="siamese", c1="cream", c3="dark_brown", iris="tile_blue", size=1.05, slim=0.94, wedge=1.0, ear=1.10, tail_shape="straight"),
    "cat_grey":    make_cat("CatGrey", c1="grey_cat", slim=1.08, iris="paint_yellow", tail_shape="question"),
    "cat_kitten":  make_cat("CatKitten", face="kitten", pattern="tabby", c1="cream", c3="tan", iris="tile_blue", size=0.55, head=1.24, leg=0.86, body_len=0.88, eye=1.12, ear=0.82, tail=0.72, tail_shape="straight"),
}
