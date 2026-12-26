"""Dogs and cats as species dicts for quadruped_builder.py: the cats are drawn here, the dogs in species_farm_dog.py, both from pet_shapes.py's planes.

    DOGS = {"dog_collie": ..., "dog_retriever": ..., ...}
    make_cat(...)  and  CATS = {"cat_tabby": ..., "cat_black": ..., ...}

A cat is one drawing (`_cat_drawing`, in cm for a cat 0.27 m to the back) with a few build arguments (a kitten's big head and short legs, a siamese's wedge face and
slim body) and a coat: tables of letters, one per plane of the model (pet_shapes.Painter), so every marking ends on an edge.
The face is one loft from the crown to a blunt muzzle, with the eyes, the markings and the mouth's line cut into its faces: nothing of them is a part of its own.
"""

import math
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
# the tails: (behind the rump, above it, radius) in cm
CAT_TAILS = {
    "curl": ((-2.6, 0.2, 2.1), (1.8, 2.2, 2.1), (5.0, 5.8, 2.0), (6.2, 10.4, 1.95), (5.4, 15.0, 1.85), (3.0, 18.8, 1.7), (0.2, 20.6, 1.0)),           # up, the tip over the back
    "straight": ((-2.6, 0.2, 2.1), (1.4, 2.8, 2.05), (2.8, 7.2, 1.95), (3.4, 11.8, 1.85), (3.7, 16.2, 1.75), (3.9, 20.2, 1.6), (4.0, 23.4, 0.9)),    # a greeting
    "question": ((-2.6, 0.2, 2.1), (1.6, 2.8, 2.05), (3.0, 7.2, 1.95), (2.8, 11.8, 1.9), (3.4, 16.2, 1.8), (6.0, 19.4, 1.7), (9.4, 19.6, 1.0)),      # up, the tip hooked back
    "sweep": ((-2.6, 0.0, 2.1), (2.2, -0.2, 2.1), (6.6, -2.8, 2.0), (10.4, -6.6, 1.95), (14.6, -9.0, 1.85), (18.8, -7.8, 1.7), (22.0, -4.4, 1.0)),   # low and easy, the tip lifted
}


# the faces a drawing can have besides the round one, and two of the coats
_WEDGE, _KITTEN = "wedge", "kitten"
_CALICO, _SIAMESE = "calico", "siamese"
# the rings of a cat's head, from the back of the skull to the nose: which of a coat's four head rows each stretch between them takes, and where the crown (which
# carries the ears), the brow and the muzzle's root are
_HEAD_ROWS = (0, 1, 1, 2, 3, 3)
_CROWN, _BROW, _ROOT = 1, 3, 4
_EAR_TURN = math.radians(14)                                    # the ears look a little outwards


def _turned(v):
    """A direction turned outwards with the left ear."""
    cos, sin = math.cos(_EAR_TURN), math.sin(_EAR_TURN)
    return (v[0] * cos - v[1] * sin, v[0] * sin + v[1] * cos, v[2])


def _box(at, wide, thick):
    """The four corners of an ear's cross section about `at`: edge, back, edge, front."""
    return [tuple(at[i] + sw * wide[i] + st * thick[i] for i in range(3)) for sw, st in ((1, -1), (1, 1), (-1, 1), (-1, -1))]


def _inside(x, z, ring):
    """Whether (x, z) is within the octagon of `ring`."""
    o = ps.octagon(ring)
    return ps.in_outline(SimpleNamespace(x=x, y=z), [SimpleNamespace(x=a, y=b) for a, b in o])


def _seated(skull, corners, reach, drop):
    """An ear's foot drawn into the skull: each corner no further out than `reach` of the head's half width there and down until it is inside, so the ear keeps its
    outline, then `drop` cm further, so an ear flick lifts nothing of the foot or of the lining's lower end out of the head. The two ears' feet never meet on the
    middle line."""
    foot = []
    for x, y, z in corners:
        r = ps.ring_at(skull, y)
        x = max(0.5, math.copysign(min(abs(x), reach * r.w), x))
        while z > r.bottom and not _inside(x, z + 0.3, r):
            z -= 0.1
        foot.append((x, y, max(r.bottom, z - drop)))
    return foot


def _cat_ears(skull, ex, ey, ez, e, seat):
    """The left ear of most cats: three cross sections to a point."""
    stations = [((ex, ey, ez), (3.0 * e, 0.05 * e, -2.1 * e), (0.2 * e * 0.72, e * 0.72, 0)),
                ((ex + 1.0 * e, ey + 0.1, ez + 4.0 * e), (1.95 * e, 0.3 * e, -0.45 * e), (0.1, 0.6 * e, 0)),
                ((ex + 1.9 * e, ey + 0.2, ez + 7.7 * e), (0.07 * e, 0.01 * e, 0), (0, 0.08 * e, 0))]
    foot, *rest = [_box(at, _turned(wide), _turned(thick)) for at, wide, thick in stations]
    return [_seated(skull, foot, *seat), *rest]


def _wedge_ears(skull, ey, e, outer, inner, tip):
    """The siamese's left ear: one triangle, its edges straight from the foot to the point. outer and inner are the foot's two ends (x, z), tip is the point's; the
    outer end carries on the face's wedge."""
    def station(x, z, wide, thick):
        return _box((x, ey, z), _turned((wide[0], 0.0, wide[1])), _turned((thick[0], thick[1], 0)))

    base = station((outer[0] + inner[0]) / 2, (outer[1] + inner[1]) / 2, ((outer[0] - inner[0]) / 2, (outer[1] - inner[1]) / 2), (0.2 * e, 1.45 * e))
    foot = _seated(skull, base, 0.83, 0.2)
    point = station(tip[0], tip[1], (0.07 * e, 0.0), (0.0, 0.14 * e))
    middle = [tuple(p + (q - p) * 0.52 for p, q in zip(one, two)) for one, two in zip(foot, point)]
    return [foot, middle, point]


def _bone_skull(h, n, wedge):
    """The skull and muzzle the cats' bones were placed on. The faces have been redrawn since, but the bones stay where they were (the clips and whatever is built on
    them keep fitting): pet() takes the head's bones from these rings (`bones_head`) and from where the ears stood (`bones_ear`), not from the mesh."""
    return [h(-4.4, 3.6, -2.6, 4.3 * n, tw=0.6, bw=0.6),
            h(-0.6, 6.0, -4.0, 7.2 * n, tw=0.56, bw=0.56, up=0.66, lo=0.30),
            h(3.8, 5.4, -4.7, 7.5 * n, tw=0.50, bw=0.50, up=0.62, lo=0.24),
            h(6.7 + 0.7 * wedge, 0.7, -4.5, 3.5 * n, tw=0.42, bw=0.62, up=0.62, lo=0.30),
            h(8.7 + 1.7 * wedge, -0.5, -4.1, 2.5 * n, tw=0.55, bw=0.6, up=0.66, lo=0.36)]


def _upper_rings(h, n, face):
    """The crown, the forehead and the brow. A siamese's are one straight-sided wedge, with one straight line down the nose."""
    if face == _WEDGE:
        return [h(-0.6, 6.0, -4.0, 7.2 * n, tw=0.46, bw=0.30, up=0.72, lo=0.60),
                h(2.4, 5.4, -4.6, 7.45 * n, tw=0.46, bw=0.28, up=0.72, lo=0.60),
                h(4.7, 3.7, -4.7, 6.5 * n, tw=0.46, bw=0.28, up=0.70, lo=0.56)]
    kitten = face == _KITTEN
    up = 0.4 if kitten else 0.0
    return [h(-0.6, 6.0 + up, -4.0, 7.2 * n, tw=0.52, bw=0.50, up=0.65, lo=0.32),
            h(2.4, 5.7 + up * 1.5, -4.6, 7.5 * n, tw=0.52, bw=0.40, up=0.65, lo=0.36),
            h(4.5, 4.0 + up, -4.7 + up, (7.5 if kitten else 7.2) * n, tw=0.52, bw=0.40, up=0.60, lo=0.34 if kitten else 0.38)]


def _muzzle(h, n, wedge, face):
    """The muzzle's three rings, one blunt loft: its root (the step back to the cheeks is the eyes' plane), the lips and the end, where the bridge turns down into
    the nose and the chin is a little back. A kitten's is shorter and smaller."""
    kitten, siamese = face == _KITTEN, face == _WEDGE

    def m(f, top, bottom, w, **kw):
        short = 0.75 if kitten else 1.0
        return h(3.8 + (f - 3.8) * short, top, bottom * (0.9 if kitten else 1.0), w * (0.86 if kitten else 1.0), **kw)

    tops = (1.7, 0.3, -0.85) if siamese else (0.7, -0.3, -1.1)
    widths = (3.15, 2.3, 1.65) if siamese else (3.6, 3.0, 1.9)
    return [m(6.7 + 0.7 * wedge, tops[0], -4.5, widths[0] * n, tw=0.42, bw=0.50, up=0.62, lo=0.30),
            m(8.1 + 1.2 * wedge, tops[1], -4.1, widths[1] * n, tw=0.50, bw=0.50, up=0.66, lo=0.36),
            m(9.0 + 1.7 * wedge, tops[2], -3.45, widths[2] * n, tw=0.55, bw=0.55, up=0.66, lo=0.36)]


def _lips(end, head, line):
    """The mouth on the muzzle's end `end`: a short stem from the nose and two soft arms (a flat omega), as one outline of (x, z) in cm, `line` of the head's size wide."""
    w = line * head
    stem_top, mid = end.top - 0.55 * head * 0.8, end.top - 1.45 * head * 0.8
    reach = end.w * 1.08
    arm = [(reach * x, mid + head * 0.8 * z) for x, z in ((0.3, -0.34), (0.68, -0.42), (1.0, -0.10))]
    left = [(-x, z) for x, z in arm[::-1]]
    upper = [(x, z + w / 2) for x, z in left] + [(-w / 2, mid + w / 2), (-w / 2, stem_top), (w / 2, stem_top), (w / 2, mid + w / 2)] + [(x, z + w / 2) for x, z in arm]
    lower = [(x, z - w / 2) for x, z in [*left, (0.0, mid), *arm]]
    return {"outline": upper + lower[::-1], "width": w}


def _nose_and_mouth(head, face, pads, end):
    """The nose pad, lying on the muzzle's end with its top the end of the bridge's line, and the mouth cut below it: pink on a siamese, so it shows on every point
    colour, else a dark swatch of its own ("M"), which the black coats lighten."""
    k = head * {_KITTEN: 0.86, _WEDGE: 0.92}.get(face, 1.0)
    size = (0.95 * k, 1.0 * k, 0.5 * k) if face == _WEDGE else (1.1 * k, 1.05 * k, 0.5 * k)
    lips = {**_lips(end, head * 0.9 if face == _KITTEN else head, 0.28), "letter": "P" if face == _WEDGE else "M"}
    return {"nose": (*size, "P", 0.15), "nose_face": ((1, 0), (0.85, -0.3), (0.16, -1), (-0.16, -1), (-0.85, -0.3), (-1, 0)),
            "nose_flat": (0.12, (pads.top - end.top) / (pads.y - end.y), 0.19 * head), "lips": lips}


def _cat_eyes(at, head, n, eye, face):
    """Almond eyes with upright slits, on the plane that steps back from the muzzle to the cheeks; a kitten's are rounder with wider pupils. at: the neck's end (y, z)."""
    hy, hz = at
    kitten, siamese = face == _KITTEN, face == _WEDGE
    big = 1.08 if kitten else 1.0
    w, h = 1.74 * head * eye * big, 1.56 * head * eye * big
    if siamese:
        h = 1.42 * head * eye
    if not kitten:
        h *= 0.88
    eyes = {"y": hy - 4.4 * head, "out": 24, "up": 4, "lean": 0.25, "inlaid": True, "mirrored": True, "glint": 0.24, "pupil_slant": 0,
            "x": 3.65 * head * n, "z": hz + 1.5 * head, "w": w, "h": h, "rim": 0.32 * head, "slant": 16, "sides": 14, "almond": 0.10, "pupil": (0.34, 0.86)}
    if kitten:
        eyes.update(z=hz + 1.0 * head, rim=0.40 * head, slant=15, sides=12, pupil=(0.58, 0.82))
    elif siamese:
        eyes.update(x=3.25 * head * n, z=hz + 1.4 * head, w=w * 1.25, h=h * 1.25, rim=0.34 * head, slant=21, almond=0.16)
    return eyes


def _cat_drawing(slim=1.0, head=1.06, wedge=0.0, leg=1.0, body_len=1.0, ear=1.0, eye=1.0, tail=1.0, tail_shape="curl", face="round"):
    """The cat, in cm. slim: the body's and legs' girth; head: the head's size about the end of the neck; wedge: 0 a round face, 1 a siamese's narrow one; leg: the
    legs' length below the body; ear, eye, tail: their sizes; tail_shape: one of CAT_TAILS; face: round, wedge (the siamese) or kitten."""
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
    in_w, in_d = (0.78, 0.84) if face == _WEDGE else (0.98, 0.98)          # the neck's end goes well inside the skull, a siamese's narrow one too
    neck = [(ny + 1.4, nz, 5.2 * slim, 6.0, 48), (ny - 2.8, nz + 4.6, 4.8 * slim, 5.4, 50), (hy + 0.6, hz - 0.8, 4.6 * slim * in_w, 5.0 * in_d, 50)]

    def h(f, top, bottom, w, **kw):                                        # f: forward of the neck's end; the heights from it
        return ring(hy - f * head, hz + top * head, hz + bottom * head, w * head, **kw)

    n = 1 - 0.16 * wedge
    old = _bone_skull(h, n, wedge)
    ex, ez, e = old[1].w * 0.62, old[1].top - 2.1 * head, head * ear
    muzzle = _muzzle(h, n, wedge, face)
    skull = [old[0], *_upper_rings(h, n, face), *muzzle]
    ears_y = old[1].y - 1.65 * head
    if face == _WEDGE:
        crown, forehead = skull[_CROWN], skull[_CROWN + 1]
        tip = (forehead.w * 1.13, crown.top - 2.1 * head + 7.7 * e * 1.08 * 0.88)
        ears = _wedge_ears(skull, ears_y, e, (forehead.w * 0.96, hz + 2.3 * head), (1.0 * head, crown.top - 0.4 * head), tip)
    else:
        # how far in from the side and how much further down the foot goes: a kitten's small ears flick its lining's lower end out unless it goes deeper
        ears = _cat_ears(skull, ex, ears_y, ez, e, (0.74, 1.8) if face == _KITTEN else (0.8, 0.0))
    front = {"x": 3.7 * slim, "y": yf, "joints": (3, 4),
             "profile": [(20.0 - drop, 0.8, 2.0, 3.4, -1.0), (14.0 - drop, 0.7, 2.3 * slim, 3.1), (9.0 * leg, 0.0, 1.8 * slim, 2.1), (4.8 * leg, -0.1, 1.65 * slim, 1.8),
                         (2.5, -0.5, 1.9, 2.2), (1.5, -1.3, 2.35, 3.2), (0.0, -1.4, 2.4, 3.4)]}
    hind = {"x": 3.9 * slim, "y": yh, "joints": (2, 4),
            "profile": [(23.0 - drop, 0.4, 2.0, 4.4, -1.2), (17.0 - drop, -0.4, 3.2 * slim, 5.9), (11.6 * leg, -2.2, 2.5 * slim, 3.9), (8.2 * leg, 1.2, 1.95 * slim, 2.6),
                        (5.6 * leg, 3.2, 1.8 * slim, 2.1), (2.9, 2.7, 1.8, 2.1), (1.6, 1.4, 2.3, 3.2), (0.0, 1.6, 2.4, 3.5)]}
    ty, tz, t = body[-1].y, body[-1].top - 2.2, tail
    path = [(ty + y * t if y > 0 else ty + y, tz + z * t, r) for y, z, r in CAT_TAILS[tail_shape]]
    return {"body": body, "neck": neck, "head": skull, "head_fine": (0,), "chin": 0.12, "ears": ears, "ear_inner": ("P", 0.66), "front": front, "hind": hind,
            "tail": path, "eyes": _cat_eyes((hy, hz), head, n, eye, face), "gait_leg": 20.0, **_nose_and_mouth(head, face, muzzle[1], muzzle[2]),
            "bones_head": old, "bones_ear": ((ex, old[1].y - 0.6 * head, ez), (2.75 * e, 0.5 * e, -1.9 * e), (0.2 * e, e, 0))}


# how each pattern paints the planes (rows: pet_shapes' text). Letters: A the coat, B the second colour (white), C the third (stripes, points)
_PLAIN = {"body": ["A"] * 6, "neck": ["A"] * 2, "head": ["A"] * 4, "front": ["A"] * 6, "hind": ["A"] * 7, "tail": ["A"] * 6, "ears": ["A"] * 2}
_CAT_COATS = {
    "solid": _PLAIN,
    # one colour with a paler muzzle, chin and chest
    "bib": {"body": ["AAABB", "AAAAB", "AAAAB", "AAAAA", "AAAAA", "AAAAA"], "body_caps": "BA", "neck": ["AAABB", "AAABB"], "head": ["A", "AAAAA", "AAAAB", "BBBBB"],
            "head_caps": "AB", "front": ["A"] * 6, "hind": ["A"] * 7, "tail": ["A"] * 6, "ears": ["A"] * 2},
    # ginger with a white muzzle, bib, belly and socks, the stripes laid over the back and round the tail and the thighs
    "tabby": {"body": ["AABBB", "AAABB", "AAAAB", "AAAAB", "AAAAB", "AAAAA"], "body_caps": "BA", "neck": ["AAABB", "AAABB"], "head": ["A", "AAABB", "AAABB", "BBBBB"],
              "head_caps": "AB", "front": ["A", "A", "A", "B", "B", "B"], "hind": ["A", "A", "C", "A", "B", "B", "B"], "tail": ["A", "C", "A", "C", "A", "C"], "ears": ["A"] * 2},
    # a dinner jacket: black, the shirt front, the muzzle and all four feet white
    "tuxedo": {"body": ["AABBB", "AAAAB", "AAAAB", "AAAAB", "AAAAA", "AAAAA"], "body_caps": "BA", "neck": ["AAABB", "AAABB"], "head": ["A", "AAAAB", "BAABB", "BBBBB"],
               "head_caps": "AB", "front": ["A", "A", "A", "B", "B", "B"], "hind": ["A", "A", "A", "A", "B", "B", "B"], "tail": ["A"] * 5 + ["B"], "ears": ["A"] * 2},
    # white with big ginger and black patches, a face half and half
    _CALICO: {"body": ["BBBBBBBB", "AABBBBBB", "ABBBBCCB", "CBBBBCCC", "CCBBBBAC", "CCBBBAAA"], "body_caps": "BA", "neck": ["ABBBBBCB", "ABBBBBCB"],
               "head": ["AABBBCCB", "AAABBCCB", "AABBBBCB", "BBBBB"], "head_caps": "BB", "front": ["B"] * 6, "hind": ["A", "A", "B", "B", "B", "B", "B"],
               "tail": ["C", "C", "A", "A", "C", "C"], "ears": ["A"] * 2, "ears_right": ["C"] * 2},
    # a pale body with dark points: the mask, the ears, the legs and the tail
    _SIAMESE: {"body": ["A"] * 6, "body_caps": "AA", "neck": ["A"] * 2, "head": ["A", "AAAAA", "CCCCC", "CCCCC"], "head_caps": "AC", "front": ["A", "A", "C", "C", "C", "C"],
                "hind": ["A", "A", "C", "C", "C", "C", "C"], "tail": ["C"] * 6, "ears": ["C"] * 2},
}
_BANDS = ((-9.0, -6.2, 0.75), (-3.4, -0.4, 0.95), (2.4, 5.4, 0.95), (8.2, 11.2, 0.75), (13.6, 16.0, 0.6))


def _on_profile(d, z):
    """Where the head's middle line, from the crown to the muzzle's root, stands at the height z, so a mark lands where it is drawn."""
    profile = d["head"][_CROWN:_ROOT + 1]
    for above, below in zip(profile, profile[1:]):
        if z >= below.top:
            return below.y + (above.y - below.y) * min(1.0, (z - below.top) / (above.top - below.top))
    return profile[-1].y


def _mark_scale(d):
    """The size of the head the marks are drawn on, as a share of the drawing's (6.0 cm from the neck's end up to the crown, 0.7 to the muzzle's root)."""
    return (d["head"][_CROWN].top - d["head"][_ROOT].top) / (6.0 - 0.7)


def _on_face(d, points):
    """Points (x, z) as drawn, laid on the head's middle line."""
    k, z0 = _mark_scale(d), d["head"][_ROOT].top
    return [(x * k, _on_profile(d, z0 + (z - 0.7) * k), z0 + (z - 0.7) * k) for x, z in points]


def _letter_m(d):
    """The tabby's M: a middle bar coming to a point towards the nose, and one over each eye's inner corner leaning in at its foot, all running on over the crown."""
    crown, brow = d["head"][_CROWN], d["head"][_BROW]
    size, root_top = _mark_scale(d), d["head"][_ROOT].top
    look, over = (0.0, -0.6, 0.8), (brow.y, brow.top)

    def at(x, z):
        z = root_top + (z - 0.7) * size
        return (x * size, _on_profile(d, z), z)

    def top(x):
        return (x * size, crown.y - 0.3, crown.top)

    middle = [at(-0.1, 1.5), at(0.1, 1.5), (0.8 * size, *over), top(0.8), top(-0.8), (-0.8 * size, *over)]
    side = [at(1.8, 3.1), at(2.1, 3.1), (3.0 * size, *over), top(3.1), top(2.0), (1.9 * size, *over)]
    return [(middle, look, "C"), (side, look, "C")]


# how far each cat's lid slides as it turns, cm (pet_lids)
_CAT_LIDS = {"CatTabby": 1.6, "CatTuxedo": 1.6, "CatCalico": 1.6, "CatSiamese": 1.75, "CatKitten": 1.26,
             "CatOrange": 1.6, "CatBlack": 1.6, "CatGrey": 1.6}


def make_cat(name, size=1.0, pattern="solid", c1="orange_cat", c2="paint_white", c3="dark_brown", iris="corn_green", **build):
    """A house cat, 0.27 m to the back at size 1. pattern: solid, bib, tabby, tuxedo, calico or siamese; c1, c2, c3: its colours; build: _cat_drawing's arguments.
    Stylised (docs/assets/briefs/animals.md, "Stylised"): a head as wide as the body with cheeks, tall ears and big eyes on planes that look forward and out."""
    d = ps.scaled(_cat_drawing(**build), size)
    if pattern == "tabby":
        along = size * build.get("body_len", 1.0)
        bands = [(y0 * along, y1 * along, reach) for y0, y1, reach in _BANDS]
        d["stripes" if ps.FINE else "bands"] = bands                      # cut into the body and legs (fine), or laid over the back
        if not ps.FINE:
            d["more"] = [partial(_laid_bands, d)]
        d["face_marks"] = _letter_m(d)
    colours = {"A": c1, "B": c2, "C": c3, "K": "rubber", "H": "enamel_white", "P": "pink", "E": iris}
    if pattern == "solid" and c1 == "black" or pattern == "tuxedo":
        d["eyes"]["rim_c"] = "R"
    colours["R"] = "rubber"
    d["eyes"].update(lids=_CAT_LIDS.get(name, 1.6), turn=-40.0, slide="ahead", any_fur=True, own_fur=pattern == _CALICO,
                     lash=("tash_black", "teddy" if name == "CatSiamese" else "fur_grey"))
    colours["M"] = "pink" if pattern == "solid" and c1 == "black" else "rubber_b"            # the mouth: a dark line would not show on a black cat
    coat = dict(_CAT_COATS[pattern])
    coat["head"] = [coat["head"][i] for i in _HEAD_ROWS]
    _cat_markings(d, coat["head"], pattern)
    return ps.pet(name, colours, d, coat)


def _cat_markings(d, rows, pattern):
    """The faces of the patterned cats: a white blaze for the tuxedo and the calico, a mask round the eyes and down the nose for the siamese. rows: the head's coat."""
    if pattern == "tuxedo":
        rows[-3:] = ["AAABB", "BBBBB", "BBBBB"]
        d["face_marks"] = [(_on_face(d, ((-0.2, 3.5), (0.2, 3.5), (2.1, 0.55), (2.1, 0.1), (-2.1, 0.1), (-2.1, 0.55))), (0.0, -1.0, 0.5), "B")]
    elif pattern == _CALICO:
        # eight letters: upper bevel, side, lower bevel (left, orange), bottom, lower, side, upper bevel (right, black), top
        rows[:] = [rows[0], *(r[:7] + "A" for r in rows[1:-2]), *rows[-2:]]
        rows[-3] = "AABBBBCA"
        _calico_face(d)
    elif pattern == _SIAMESE:
        rows[-3] = "AAAAA"
        forehead, k = d["head"][_CROWN + 1], _mark_scale(d)
        at = (0.0, forehead.y + 2.4 * k, forehead.bottom + 0.65 * (forehead.top - forehead.bottom))
        d["mask"] = ([(at, (0.0, -1.0, 0.25))], "C")                     # one plane a side: round the eyes and down the cheek


def _calico_face(d):
    """Half the face black, and the white running up from the muzzle as a narrow band between the black and the orange."""
    crown, brow, root = d["head"][_CROWN], d["head"][_BROW], d["head"][_ROOT]
    k, look = _mark_scale(d), (0.0, -0.6, 0.8)
    low = root.top - 0.3
    half = [(-4.4, _on_profile(d, low), low), (0.0, _on_profile(d, low), low), (0.0, crown.y, crown.top), (-4.4, crown.y, crown.top)]
    band, waist = 0.6 / k, (brow.y - 0.6 * k, brow.top - 0.7 * k)
    blaze = [(-band * k, crown.y, crown.top), (band * k, crown.y, crown.top), (band * k, *waist),
             *_on_face(d, ((2.0, 0.55), (2.0, 0.1), (-2.0, 0.1), (-2.0, 0.55))), (-band * k, *waist)]
    d["face_marks"] = [(half, look, "C"), (blaze, look, "B")]


def _laid_bands(d, ctx, p, tree):
    ps.make_bands(ctx, p, d["body"], d["bands"], "C")


CATS = {
    "cat_tabby":   make_cat("CatTabby", pattern="tabby", c1="orange_cat", c3="rust"),
    "cat_black":   make_cat("CatBlack", c1="black", iris="paint_yellow", tail_shape="sweep"),
    "cat_orange":  make_cat("CatOrange", pattern="bib", c1="orange_cat", c2="cream", tail_shape="straight"),
    "cat_tuxedo":  make_cat("CatTuxedo", pattern="tuxedo", c1="black", iris="paint_yellow", tail_shape="question"),
    "cat_calico":  make_cat("CatCalico", pattern=_CALICO, c1="orange_cat", c3="black", tail_shape="sweep"),
    "cat_siamese": make_cat("CatSiamese", face=_WEDGE, pattern=_SIAMESE, c1="cream", c3="dark_brown", iris="tile_blue", size=1.05, slim=0.94, wedge=1.0, ear=1.10, tail_shape="straight"),
    "cat_grey":    make_cat("CatGrey", c1="grey_cat", slim=0.93, wedge=0.3, ear=1.12, iris="corn_green", tail_shape="question"),
    "cat_kitten":  make_cat("CatKitten", face=_KITTEN, pattern="tabby", c1="cream", c3="tan", iris="tile_blue", size=0.55, head=1.24, leg=0.86, body_len=0.88, eye=1.12, ear=0.82, tail=0.72, tail_shape="straight"),
}
