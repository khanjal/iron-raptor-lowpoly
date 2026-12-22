"""Dogs and cats as species dicts for quadruped_builder.py: the cats are drawn here, the dogs in species_farm_dog.py, both from pet_shapes.py's planes.

    DOGS = {"dog_collie": ..., "dog_retriever": ..., ...}
    make_cat(...)  and  CATS = {"cat_tabby": ..., "cat_black": ..., ...}

A cat is one drawing (`_cat_drawing`, in cm for a cat 0.27 m to the back) with a few build arguments (a kitten's big head and short legs, a siamese's wedge face and
slim body) and a coat: tables of letters, one per plane of the model (pet_shapes.Painter), so every marking ends on an edge.
"""

from functools import partial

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


def _cat_drawing(slim=1.0, head=1.06, wedge=0.0, leg=1.0, body_len=1.0, ear=1.0, eye=1.0, tail=1.0, tail_shape="curl"):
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
    return {"body": body, "neck": neck, "head": skull, "ears": ears, "ear_inner": ("P", 0.66), "front": front, "hind": hind, "tail": path, "eyes": eyes,
            "nose": (1.0 * head, 1.1 * head, 0.5 * head, "P", 0.15), "gait_leg": 20.0, "mouth": "pads"}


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


def _forehead(d):
    """The tabby's M: three bars up the forehead, over the brow's edge and on across the crown (a mark for each plane)."""
    crown, brow, root = d["head"][1:4]
    front, above = (0.0, -1.0, 0.5), (0.0, -0.15, 1.0)
    marks = []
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
    return ps.pet(name, colours, d, _CAT_COATS[pattern])


def _laid_bands(d, ctx, p, tree):
    ps.make_bands(ctx, p, d["body"], d["bands"], "C")


CATS = {
    "cat_tabby":   make_cat("CatTabby", pattern="tabby", c1="orange_cat", c3="rust"),
    "cat_black":   make_cat("CatBlack", c1="black", iris="paint_yellow", tail_shape="sweep"),
    "cat_orange":  make_cat("CatOrange", c1="orange_cat"),
    "cat_tuxedo":  make_cat("CatTuxedo", pattern="tuxedo", c1="black", iris="paint_yellow", tail_shape="question"),
    "cat_calico":  make_cat("CatCalico", pattern="calico", c1="orange_cat", c3="black", tail_shape="sweep"),
    "cat_siamese": make_cat("CatSiamese", pattern="siamese", c1="cream", c3="dark_brown", iris="tile_blue", size=1.05, slim=0.94, wedge=1.0, ear=1.10, tail_shape="straight"),
    "cat_grey":    make_cat("CatGrey", c1="grey_cat", slim=1.08, iris="paint_yellow", tail_shape="question"),
    "cat_kitten":  make_cat("CatKitten", pattern="tabby", c1="cream", c3="tan", iris="tile_blue", size=0.55, head=1.24, leg=0.86, body_len=0.88, eye=1.12, ear=0.82, tail=0.72, tail_shape="straight"),
}
