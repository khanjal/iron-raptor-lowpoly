"""The dogs: the farm dog (issue #275) in its five coats and seven breeds, drawn from pet_shapes.py's planes for quadruped_builder.py.

    make_farm_dog("DogCollie", "black_tan")  ->  a species dict (see species.py for the format)
    SKINS                                    ->  the farm dog's five coats: black_tan, brown_white, grey_merle, yellow, brindle (one mesh, painted differently)
    BREEDS, make_breed(...)                  ->  the husky, retriever, shepherd, beagle, bulldog, dachshund and stray
    DOGS                                     ->  every dog by its species key

`_dog_drawing` draws a dog in cm at about the collie's size (0.53 m to the back) and the rig is scaled to the breed's height (`size`), so the gaits keep the leg
lengths, and so the speeds, they had. A breed is a set of arguments (its body's length, girth and leg, its skull, muzzle, neck, ears and tail) and a coat, a table
of letters with one per plane of the model (pet_shapes.Painter). What each breed pushes past the real dog is in docs/assets/briefs/animals.md, "Stylised".
"""

import pet_shapes as ps
from pet_shapes import ring

W = "paint_white"
ELBOW = 25.0                             # the drawn dog's elbow height; a breed with a shorter `leg` is lowered above it and its legs squashed below

# y, top, bottom, half width of the trunk: the breastbone, the shoulders, the deepest chest under the withers, the ribs' end, the tucked loin, the hips, the croup
BODY = ((-32.0, 45.0, 32.0, 6.0), (-26.5, 51.5, 26.5, 10.0), (-15.0, 53.5, 24.4, 11.8), (-3.0, 52.0, 26.2, 11.2), (9.0, 51.4, 32.0, 9.0), (20.0, 52.6, 33.4, 9.8),
        (28.0, 49.5, 36.0, 8.2), (31.0, 46.0, 40.0, 4.6))
# height, y offset, half width, half depth, x offset
FRONT = ((44.0, 3.0, 4.5, 6.5, -3.0), (34.0, 2.2, 4.4, 6.4), (25.0, 0.8, 3.5, 4.4), (11.0, 0.0, 2.8, 3.2), (5.5, -0.8, 2.85, 3.6), (3.2, -2.4, 3.8, 5.6), (0.0, -2.6, 4.0, 5.9))
HIND = ((47.0, 0.0, 5.0, 7.5, -3.2), (38.0, -0.4, 5.1, 9.6), (28.0, -3.6, 4.0, 6.4), (19.0, 1.8, 3.2, 4.3), (12.0, 5.2, 2.8, 3.5), (5.6, 4.6, 2.8, 3.4), (3.2, 2.2, 3.7, 5.3), (0.0, 2.3, 3.9, 5.7))


def _ears(kind, crown, k):
    """The left ear's stations for a kind of ear on the crown ring; k its size."""
    x, y, z, w = crown.w * 0.62, crown.y, crown.top, crown.w
    if kind == "up":                                               # from the side a triangle too: the base runs back along the head
        return [((x, y + 0.6, z - 2.5), (3.3 * k, 2.0 * k, -2.0 * k), (0.3, 1.3 * k, 0.2)), ((x + 0.7 * k, y, z + 4.6 * k), (2.5 * k, 1.1 * k, -0.4 * k), (0.2, 0.8 * k, 0)),
                ((x + 1.3 * k, y - 0.4, z + 11.0 * k), (0.35 * k, 0, 0), (0, 0.25 * k, 0))]
    if kind == "fold":                                             # pricked, the tip falling forward
        return [((x, y + 0.6, z - 2.5), (3.2 * k, 1.8 * k, -2.0 * k), (0.3, 1.3 * k, 0.2)), ((x + 1.0 * k, y + 0.4, z + 5.6 * k), (2.5 * k, 0.1, -0.9 * k), (0.1, 0.8 * k, 0.4 * k)),
                ((x + 1.4 * k, y - 1.7 * k, z + 5.4 * k), (2.4 * k, 0, -0.9 * k), (0, 0.4 * k, 0.6 * k)), ((x + 2.2 * k, y - 3.1 * k, z + 1.2 * k), (0.8 * k, 0, -0.3 * k), (0, 0.5 * k, 0.1 * k))]
    if kind == "rose":                                             # small, folded back and out
        return [((x, y, z - 1.8), (3.0 * k, 0.4, -1.0 * k), (0.3, 1.2 * k, 0.4)), ((x + 2.4 * k, y + 0.8 * k, z + 2.8 * k), (1.9 * k, 0.3, -0.9 * k), (0.2, 0.8 * k, 0.5)),
                ((x + 5.4 * k, y + 0.4 * k, z + 1.8 * k), (0.4 * k, 0.2, -0.3), (0.1, 0.4 * k, 0.3))]
    ln = {"drop": 1.0, "long": 1.45}[kind]                          # a flap from the crown's edge down the outside of the cheek
    return [((x * 0.95, y + 0.4, z - 0.9), (0, -2.6 * k, 0), (0.5, 0, 1.0)), ((w + 0.6, y - 0.2, z - 2.2), (0.9 * k, -3.5 * k, 0), (0.9, 0.2, 0.8)),
            ((w + 1.5, y - 1.0, z - 2.2 - 6.6 * k * ln), (1.3 * k, -3.9 * k, 0), (1.1, 0.3, 0.1)), ((w + 0.9, y - 1.6, z - 2.2 - 11.0 * k * ln), (0.6 * k, -1.8 * k, 0), (0.7, 0.2, 0))]


def _mouth(face, head, nose_h):
    """The shut mouth's line (pet_shapes.draw_mouth): its corners a third of the way up the muzzle's end but always clear below the nose, its middle a little lower."""
    end, root = face[-1], face[-2]
    tall, nose_foot = end.top - end.bottom, end.top + 0.25 - nose_h
    corner = min(end.bottom + 0.36 * tall, nose_foot - 0.30 * head)
    return {"letter": "Q", "front": (end.y, corner), "back": (root.y + 1.6 * head, root.bottom + (root.top - root.bottom) * 0.34), "width": 0.28 * head,
            "low": max(corner - 0.13 * tall, end.bottom + 0.13 * tall), "stem": nose_foot + 0.30 * head}


def _jowls(ctx, p, tip, k):
    """A bulldog's mouth: two heavy lips that part under the nose over a dark mouth, and an undershot chin with a tooth at each side."""
    from mathutils import Vector
    w, top, y = tip.w, tip.top - 0.6 * k, tip.y

    def build(bm):
        p.begin()
        for s in (1, -1):
            rings = []
            for z, inner, outer, out in ((top, 0.0, 0.62, 0.8), (top - 3.2 * k, 0.0, 1.08, 2.2), (top - 6.8 * k, 0.20, 1.18, 2.0), (top - 9.6 * k, 0.52, 1.04, 0.9)):
                a, b = inner * w * s, outer * w * s
                rings.append([Vector(q) * ps.CM for q in ((a, y - out * k, z), (b * 0.86, y - out * 0.8 * k, z), (b, y + 1.8 * k, z), (b * 0.98, y + 5.0 * k, z), (a, y + 5.0 * k, z))])
            p.loft(bm, rings, ["B"] * 3, "BB")
        cleft = [[Vector((x * w, y + d * k, z)) * ps.CM for x, d in ((-a, -out + 0.4), (a, -out + 0.4), (a, 5.0), (-a, 5.0))]          # the lips part by a shallow dark cleft, not a slot
                 for z, a, out in ((top - 3.2 * k, 0.03, 2.2), (top - 6.8 * k, 0.24, 2.0), (top - 9.6 * k, 0.56, 0.9))]
        p.loft(bm, cleft, ["K", "K"], "KK")
        z = top - 10.4 * k
        chin = [[Vector((x * w, y + d * k, z + h * k)) * ps.CM for x, d in ((-f, 4.0), (f, 4.0), (f * 0.86, -1.7), (-f * 0.86, -1.7))] for h, f in ((0, 0.50), (3.4, 0.62))]
        p.loft(bm, chin, ["B"], "BB")
        for s in (1, -1):
            tooth = [[Vector((s * 0.34 * w + x * f * k, y - 1.35 * k + d * f * k, z + h * k)) * ps.CM for x, d in ((-0.6, 0.35), (0.6, 0.35), (0.6, -0.3), (-0.6, -0.3))] for h, f in ((3.2, 1.0), (5.0, 0.3))]
            p.loft(bm, tooth, ["H"], "HH")
    ctx.make("jowls", build, p.next, ["Head"], sub=0, smooth=False)


# the tails: (behind the rump, above it, radius) in cm
TAILS = {
    "sweep": ((-2.0, 0, 3.0), (5.0, -3.0, 3.8), (11.0, -10.0, 4.8), (15.0, -18.0, 5.0), (20.0, -23.0, 3.8), (26.0, -24.0, 1.0)),          # low, the tip lifted
    "sabre": ((-2.0, -1.0, 3.2), (4.0, -5.0, 4.0), (8.0, -13.0, 4.8), (10.0, -21.0, 4.8), (13.0, -28.0, 3.6), (18.0, -32.0, 1.0)),
    "curl": ((-3.0, -1.0, 3.6), (3.0, 6.0, 4.8), (4.5, 14.5, 5.8), (-2.0, 21.5, 6.0), (-10.5, 21.5, 4.8), (-14.5, 16.0, 1.4)),            # over the back
    "flag": ((-2.0, 0, 3.0), (6.0, 1.0, 3.8), (14.0, 3.5, 4.8), (22.0, 7.0, 4.6), (29.0, 11.0, 3.0), (33.0, 14.0, 0.8)),
    "stern": ((-2.0, 0, 2.8), (3.0, 4.0, 2.8), (5.0, 11.0, 2.8), (6.0, 19.0, 2.8), (7.5, 26.0, 2.6), (10.0, 32.0, 1.0)),                 # straight up
    "brush": ((-2.0, 0, 2.8), (6.0, -1.5, 5.0), (14.0, -6.0, 7.0), (23.0, -12.0, 7.6), (32.0, -16.0, 6.2), (40.0, -16.5, 1.2)),            # a fox's
    "whip": ((-2.0, 0, 3.0), (5.0, 1.0, 2.8), (12.0, 3.2, 2.4), (19.0, 7.0, 2.0), (25.0, 12.0, 1.5), (29.0, 17.0, 0.6)),
    "stub": ((-2.5, 0, 3.0), (-0.5, 1.0, 3.0), (1.5, 1.6, 2.8), (3.0, 1.2, 2.4), (4.0, 0.2, 1.8), (4.6, -1.0, 0.8)),
    "jaunty": ((-2.0, 0, 2.8), (4.0, 3.0, 3.2), (9.0, 9.0, 3.6), (10.0, 17.0, 3.6), (6.0, 23.0, 2.8), (1.0, 25.5, 0.8)),
}


# a breed is its numbers, each with the collie's as its default: a class or a dict of them would only move the list
def _dog_drawing(leg=ELBOW, length=1.0, width=1.0, body=None, body_w=None, slope=0.0, thick=1.0, stance=1.0,  # NOSONAR
                 neck=(11.0, 14.5), neck_w=1.0, ruff=1.0, head=1.15, skull=(8.0, 13.6), muzzle=(9.8, 4.4, 7.6), stop=5.6, cheek=1.0, jowl=0.0,
                 ears="drop", ears_right=None, ear_k=1.0, ear_inner=None, tail="sweep", tail_k=1.0, tail_r=1.0, eye=1.0, eye_x=1.0, nose=1.0, iris=None, lips=False, mane=None,
                 depth=(0.63, 0.43), lids=None, own_fur=False):
    """A dog in cm. leg: height to the elbow; length, width: the trunk's factors, body_w one more per section, body: its own sections; slope: how far the croup
    falls below the withers; thick: the legs' girth, stance: how wide they stand; neck: (forward, up) from its root to the skull, neck_w its width, ruff its fur at the
    chest; skull: (half width, height); muzzle: (length, half width, depth); stop: how far the brow stands above the muzzle; cheek: the brow ring's width against the
    crown's; jowl: how far the lips hang; depth: a muzzle's depth at its root and at its end as shares of the skull's (a bulldog's lips take the muzzle tuple's)."""
    drop = ELBOW - leg
    rows = body or BODY
    factors = body_w or (1.0,) * len(rows)
    if len(factors) != len(rows):
        raise ValueError(f"{len(factors)} body_w factors for {len(rows)} body sections")
    y0, y1 = rows[0][0], rows[-1][0]
    trunk = []
    for (y, top, bottom, w), f in zip(rows, factors):
        fall = slope * max(0.0, (y + 15.0) / (y1 + 15.0))
        trunk.append(ring(y * length, top - drop - fall, bottom - drop - fall * 0.7, w * width * f, tw=0.50, bw=0.42, up=0.70, lo=0.40))
    ny, nz = y0 * length + 9.0, 44.0 - drop
    hy, hz = ny - neck[0], nz + neck[1]
    collar = [(ny + 1.5, nz - 0.5, 8.8 * neck_w * ruff, 10.0 * min(ruff, 1.08), 44), (ny - neck[0] * 0.52, nz + neck[1] * 0.50, 7.3 * neck_w * ruff, 8.0 * ruff, 52),
              (hy + 0.8, hz - 0.5, 5.8 * neck_w, 6.2, 56)]

    def h(f, top, bottom, w, **kw):
        return ring(hy - f * head, hz + top * head, hz + bottom * head, w * head, **kw)

    sw, sh = skull
    ml, mw, md = muzzle
    up = sh * 0.58
    low = up - sh
    bridge = up - 0.6 - stop                                           # the top of the muzzle at its root
    # one wedge from the cheeks to the nose, the mouth shut: the lower jaw is part of it and the lip line is painted
    root = md + jowl * 0.5 if lips else depth[0] * sh
    end_top = bridge - (1.4 if lips else 1.0)
    end = bridge - 0.9 - md * 0.92 - jowl if lips else end_top - depth[1] * sh
    face = [h(-5.2 if lips else -4.0, up - 2.6, low + 2.6, sw * 0.62, tw=0.6, bw=0.6), h(-0.4, up, low + 0.3, sw, tw=0.55, bw=0.55, up=0.66, lo=0.34),
            h(5.4, up - 0.8, low, sw * 0.98 * cheek, tw=0.46, bw=0.50, up=0.64, lo=0.28),
            h(8.8, bridge, bridge - root, mw * 1.16, tw=0.50, bw=0.62, up=0.70, lo=0.30),
            h(8.8 + ml, end_top, end, mw, tw=0.58, bw=0.62, up=0.70, lo=0.32)]
    k = thick
    shift = lambda prof, ref: [(z - drop if z > ref else z * (ref - drop) / ref, dy, hx * k, hd * (1 + (k - 1) * 0.6), *(v * k for v in rest)) for z, dy, hx, hd, *rest in prof]
    front = {"x": 6.6 * width * stance, "y": -19.0 * length, "joints": (3, 4), "profile": shift(FRONT, ELBOW)}
    hind_prof = [(z - slope * 0.85 if z > 30 else z, *rest) for z, *rest in HIND]
    hind = {"x": 6.4 * width * stance, "y": 18.5 * length, "joints": (2, 4), "profile": shift(hind_prof, 28.0)}
    rump = trunk[-1]
    path = [(rump.y + a * tail_k, (rump.top + rump.bottom) / 2 + 1.5 + b * tail_k, r * tail_r) for a, b, r in TAILS[tail]]
    eyes = {"x": sw * 0.60 * head * eye_x, "y": hy - (6.4 if lips else 3.6) * head, "z": hz + (up - 4.4) * head, "out": 34, "up": 8, "w": 1.5 * head * eye, "h": 1.65 * head * eye, "rim": 0.0,
            "dome": 0.75, "pupil": (0.0, 0.0), "glint": 0.34, "iris": "K"}
    if lids:                                                          # eyelids and their fit (pet_lids._size); without, none
        eyes.update(lids=lids, own_fur=own_fur)
    if iris:
        eyes.update(iris="E", rim=0.38, pupil=(0.55, 0.55), glint=0.26, clear=True)
    crown = face[1]
    out = {"body": trunk, "neck": collar, "head": face, "ears": _ears(ears, crown, ear_k * head), "ear_inner": ear_inner, "front": front, "hind": hind, "tail": path, "eyes": eyes,
           "nose": (mw * 0.56 * head * nose, 2.7 * head * nose, 1.5 * head, "K"), "gait_leg": leg + 3.0}
    out.update(mane=mane, cheeks=bool(mane))
    if not lips:
        out["lip"] = _mouth(face, head, out["nose"][1])
    if lips:
        out["more"] = [lambda ctx, p, tree: _jowls(ctx, p, face[-1], head)]
        out["nose_out"] = 1.0                          # the jowls stand in front of the muzzle's end
    if ears_right:
        out["ears_right"] = _ears(ears_right, crown, ear_k * head)
    return out


# ===== The coats ===============================================================================================
# The farm dog's coats share one table of areas (AREAS); a coat gives each area a palette colour. An area it leaves out takes its `body`, "under", "legs"... as in _farm_colours.
#   A back and sides   X, Y the pattern's planes (merle's and brindle's; the back's or the sides' colour in a plain coat)   U belly   R ruff   C chest   L lower legs   S feet
#   Z blaze   W brow planes   M sides of the muzzle   J jaw   E ears   F the ears' front   T tail   D its underside   I its tip
AREAS = {
    "body": ["RRCCCRRR", "RRCCCRRR", "XACCCAYA", "AYUUUAXA", "XAUUUYAA", "AXUUUAYA", "AAUUUXAA"], "body_caps": "CA",
    "neck": ["RRRCC", "RRRCC"], "head": ["V", "VVVVJ", "ZWMMJ", "ZMMJJ"], "head_caps": "AJ",
    "front": ["A", "A", "L", "L", "S", "S"], "hind": ["A", "A", "L", "L", "S", "S", "S"],
    "tail": ["TTTTTT", "TTTDDT", "TTTDDT", "TTTDDT", "I"], "ears": ["EEEF", "EEEF", "EEEE"],
}
SKINS = {
    # every area that another coat colours differently has a swatch of its own, several of them alike (see PALETTE's end)
    "black_tan":   {"body": "black", "head": "black_b", "under": "tan", "legs": "tan_b", "sock": W, "ruff": "white_b", "chest": W, "blaze": "white_b", "brows": "tan_d", "muzzle": "tan_d",
                    "jaw": W, "ears": "black_c", "ear_front": "rubber_b", "tail_under": "tan_c", "tip": "white_b", "label": "a tricolour collie: black and tan with a white collar, chest, paws and tail tip"},
    "brown_white": {"body": "brown_coat", "under": W, "legs": W, "sock": W, "ruff": W, "chest": W, "blaze": W, "brows": "brown_coat", "muzzle": W, "jaw": W,
                    "ears": "brown_coat", "ear_front": "pink", "tail_under": "brown_coat", "tip": W, "label": "a brown and white collie"},
    "grey_merle":  {"body": "grey_cat", "pattern": ("black", "grey_suit"), "under": W, "legs": "tan", "sock": W, "ruff": W, "chest": W, "blaze": W, "brows": "tan", "muzzle": "grey_cat", "jaw": W,
                    "ears": "black", "ear_front": "grey_suit", "tail_under": "grey_cat", "tip": W, "label": "a blue merle collie"},
    "yellow":      {"body": "golden", "under": "cream", "legs": "golden", "sock": "cream", "ruff": "golden", "chest": "cream", "blaze": "golden", "brows": "golden", "muzzle": "cream", "jaw": "cream",
                    "ears": "tan", "ear_front": "tan", "tail_under": "cream", "tip": "cream", "label": "a plain yellow farm dog"},
    "brindle":     {"body": "tan", "head": "tan_b", "under": "cream", "legs": "tan", "sock": W, "ruff": "tan", "chest": W, "blaze": "tan_b", "brows": "tan_b", "muzzle": "dark_brown",
                    "jaw": "dark_brown", "ears": "dark_brown", "ear_front": "brown_coat", "tail_under": "tan", "tip": "tan", "marks": ("tan", "dark_brown", "stripes"), "label": "a brindle collie"},
    # the blue merle of the site: black blotches, no two sides alike
    "merle":       {"body": "grey_cat", "under": W, "legs": "grey_cat", "sock": W, "ruff": W, "chest": W, "blaze": W, "brows": "tan", "muzzle": "grey_cat", "jaw": W,
                    "ears": "black", "ear_front": "grey_suit", "tail_under": "grey_cat", "tip": W, "marks": ("grey_cat", "black", "blotches"), "label": "a blue merle collie with white trim"},
}
DEFAULT_SKIN = "black_tan"


def _farm_colours(sk):
    x, y = sk.get("pattern", (sk["body"], sk["body"]))
    return {"A": sk["body"], "V": sk.get("head", sk["body"]), "X": x, "Y": y, "U": sk["under"], "R": sk["ruff"], "C": sk["chest"], "L": sk["legs"], "S": sk["sock"], "Z": sk["blaze"], "W": sk["brows"], "M": sk["muzzle"],
            "J": sk["jaw"], "E": sk["ears"], "F": sk["ear_front"], "T": sk["body"], "D": sk["tail_under"], "I": sk["tip"]}


# The breeds' coats: "colours" (letters A, B, C...) and a table each
def _coat(colours, body, neck, head, front, hind, tail, ears, **caps):
    return {"colours": colours, "table": {"body": body, "neck": neck, "head": head, "front": list(front), "hind": list(hind), "tail": tail, "ears": ears, **caps}}


BREED_SKINS = {
    # grey above, white below, and the mask: white cheeks, muzzle and brows with the grey running down to a point between the eyes
    "husky": _coat({"A": "grey_suit", "B": W, "E": "tile_blue", "P": "pink"},
                   ["AABBB", "AABBB", "AAABB", "AAABB", "AAABB", "AAABB", "AAABB"], ["AABBB", "AABBB"], ["A", "AABBB", "ABBBB", "BBBBB"], "ABBBBB", "AABBBBB",
                   ["AAABBA", "AAABBA", "AAABBA", "AAABBA", "B"], ["AAAA", "AAAA"], body_caps="BA", head_caps="AB"),
    "retriever": _coat({"A": "golden", "B": "cream", "C": "tan"},
                       ["AAABB", "AAABB", "AAAAB", "AAAAB", "AAAAB", "AAAAA", "AAAAA"], ["AAABB", "AAABB"], ["A", "AAAAA", "AAAAA", "AAABB"], "AAAAAA", "AAAAAAA",
                       ["AAABBA", "AAABBA", "AAABBA", "AAABBA", "A"], ["CCCC", "CCCC", "CCCC"], body_caps="BA", head_caps="AB"),
    "shepherd": _coat({"A": "tan", "B": "black", "C": "cream", "Q": "grey_suit"},
                      ["AAAAA", "BAAAA", "BBBAA", "BBBAA", "BBBAA", "BBAAA", "BAAAA"], ["BAAAA", "BAAAA"], ["A", "AAAAA", "BAAAA", "BBBBA"], "AAAAAA", "AAAAAAA",
                      ["BBBAAB", "BBBAAB", "BBBAAB", "BBBAAB", "B"], ["BBBB", "BBBB"], body_caps="AA", head_caps="AB"),
    # a tan head with a white blaze and muzzle, a black blanket, white legs, chest and tail tip
    "beagle": _coat({"A": "tan", "B": W, "C": "black", "D": "brown_coat"},
                    ["AABBB", "CAABB", "CCABB", "CCCBB", "CCCAB", "CCAAB", "CAAAB"], ["AAABB", "AAABB"], ["A", "AAAAB", "BAABB", "BBBBB"], "ABBBBB", "AABBBBB",
                    ["C", "C", "C", "B", "B"], ["DDDD", "DDDD", "DDDD"], body_caps="BA", head_caps="AB"),
    "bulldog": _coat({"A": "tan", "B": W, "C": "pink", "D": "crust"},
                     ["BBBBB", "AABBB", "AABBB", "BBBBB", "AABBB", "AABBB", "AABBB"], ["AABBB", "AABBB"], ["A", "AAAAB", "BAABB", "BBBBB"], "BBBBBB", "ABBBBBB",
                     ["B", "B", "B", "B", "B"], ["AAAA", "AAAA"], body_caps="BB", head_caps="AK"),
    "dachshund": _coat({"A": "dark_brown", "B": "copper"},
                       ["AAABB", "AAAAB", "AAAAB", "AAAAA", "AAAAA", "AAAAA", "AAAAA"], ["AAAAB", "AAAAB"], ["A", "AAAAA", "ABAAB", "AABBB"], "AABBBB", "AABBBBB",
                       ["A", "A", "A", "A", "A"], ["AAAA", "AAAA", "AAAA"], body_caps="BA", head_caps="AB"),
    # tan with a dark patch over one eye, one on the back and one on the rump
    "stray": _coat({"A": "tan", "B": "cream", "C": "dark_brown"},
                   ["AAABB", "AABBBAAA", "CCBBBAAC", "CABBBAAC", "AABBBAAA", "AAABAACC", "AAAAAACC"], ["AAABB", "AAABB"], ["A", "AAAAB", "CCBBBAAA", "BABBB"], "AAAABB", "AAAABBB",
                   ["A", "A", "A", "A", "B"], ["CCCC", "CCCC", "CCCC"], body_caps="BA", head_caps="AB"),
}
# the eyes, the nose and the mouth line are not the coat's black: painting a black coat in the site's viewer must leave the face alone
_FIXED = {"K": "rubber", "H": "enamel_white"}


def _dog(name, d, size, colours, table):
    sp = ps.pet(name, {"Q": "hair_black", **colours, **_FIXED}, d, table)          # Q: the mouth's line, paler on a black muzzle
    sp.update(scale=size, uv_jitter=True)                             # uv_jitter: every coat keeps the same vertex count (quadruped_builder._jitter_uvs)
    return sp


FARM_DOG = {"ears": "fold", "ear_k": 1.05, "ruff": 1.30, "neck_w": 1.10, "muzzle": (9.2, 4.0, 7.5), "stop": 4.0, "tail": "sweep", "tail_r": 1.12, "mane": (1.20, 11.0), "lids": (1.0, 1.3, 1.27, -0.75, 52.0)}


def make_farm_dog(name, skin=DEFAULT_SKIN):
    """The farm dog, a collie / shepherd cross, in one of SKINS' coats."""
    sp = _dog(name, _dog_drawing(**FARM_DOG), 1.0, _farm_colours(SKINS[skin]), AREAS)
    if "marks" in SKINS[skin]:
        sp["marks"] = SKINS[skin]["marks"]                           # (the coat's swatch, the marking's, its pattern): quadruped_builder cuts it in
    return sp


def make_breed(name, skin, size, **build):
    """Another dog: skin: one of BREED_SKINS; size: the rig's scale; build: _dog_drawing's arguments."""
    return _dog(name, _dog_drawing(**build), size, skin["colours"], skin["table"])


# the low-slung ones have a trunk of their own (drawn on the collie's leg, lowered by `leg`)
_BULLDOG_BODY = ((-26.0, 45.0, 26.0, 9.5), (-21.5, 50.5, 23.0, 15.2), (-11.0, 52.0, 22.2, 16.6), (0.0, 50.4, 23.6, 14.6), (9.0, 50.0, 26.8, 12.0), (17.0, 51.0, 28.0, 11.6),
                 (23.0, 48.0, 30.0, 10.4), (26.0, 44.5, 35.0, 5.5))
_DACHSHUND_BODY = ((-37.0, 45.0, 29.0, 5.6), (-31.5, 50.5, 26.0, 9.2), (-19.0, 52.6, 24.9, 10.8), (-3.0, 51.6, 25.4, 10.4), (14.0, 51.0, 28.0, 9.4), (27.0, 51.6, 29.0, 9.6),
                   (34.5, 49.0, 31.5, 7.8), (38.0, 45.5, 37.0, 4.2))
BREEDS = {
    "husky": {"lids": (0.88, 1.15, 1.6, -0.4, 58.0), "size": 1.0, "width": 1.08, "neck_w": 1.12, "ruff": 1.20, "skull": (8.8, 14.0), "cheek": 1.10, "muzzle": (8.6, 4.6, 8.1), "stop": 4.2, "ears": "up", "ear_k": 0.80,
              "ear_inner": ("P", 0.62), "tail": "curl", "thick": 1.03, "iris": True, "mane": (1.10, 8.0)},
    "retriever": {"lids": (0.88, 1.0, 1.15, -0.4, 52.0), "size": 1.09, "length": 0.96, "width": 1.08, "neck_w": 1.12, "ruff": 1.04, "skull": (8.8, 14.2), "muzzle": (8.8, 5.2, 9.0), "stop": 4.6, "depth": (0.68, 0.52), "ears": "drop", "ear_k": 1.0,
                  "tail": "flag", "thick": 1.1, "nose": 0.95},
    "shepherd": {"lids": (0.88, 1.15, 1.15, -0.4, 58.0), "size": 1.165, "length": 1.0, "slope": 5.0, "neck": (11.0, 15.5), "neck_w": 1.12, "ruff": 1.10, "skull": (7.6, 13.2), "muzzle": (9.8, 4.3, 7.7), "stop": 3.8, "ears": "up",
                 "ear_k": 1.04, "ear_inner": ("A", 0.62), "tail": "sabre", "eye": 0.95},
    "beagle": {"lids": (0.88, 1.3, 1.35, -0.75, 58.0), "size": 0.74, "leg": 23.0, "width": 1.06, "neck": (10.0, 14.0), "neck_w": 1.0, "skull": (8.2, 14.2), "muzzle": (7.7, 4.8, 8.6), "stop": 5.0, "depth": (0.68, 0.52), "ears": "long",
               "tail": "stern", "thick": 1.08, "eye": 1.12, "head": 1.2},
    "bulldog": {"lids": (1.12, 1.3, 1.25, 0.0, 58.0), "size": 0.86, "leg": 15.0, "body": _BULLDOG_BODY, "neck": (9.0, 8.5), "neck_w": 1.75, "head": 1.0, "skull": (12.4, 15.6), "muzzle": (3.0, 7.6, 8.2), "stop": 5.6, "cheek": 1.06, "lips": True,
                "ears": "rose", "ear_k": 0.86, "tail": "stub", "thick": 1.36, "stance": 1.62, "eye": 1.05, "eye_x": 0.92, "nose": 0.95},
    "dachshund": {"lids": (1.0, 1.3, 1.3, -0.75, 58.0), "size": 0.58, "leg": 10.0, "body": _DACHSHUND_BODY, "length": 1.0, "neck": (10.0, 13.5), "neck_w": 0.98, "skull": (7.4, 13.0), "muzzle": (12.2, 4.1, 8.1), "stop": 2.4, "depth": (0.60, 0.42),
                  "ears": "long", "ear_k": 1.0, "tail": "whip", "thick": 1.12, "stance": 0.94, "eye": 1.05, "head": 1.15},
    "stray": {"lids": (0.88, 1.15, 1.15, -0.4, 58.0), "own_fur": True, "size": 0.88, "length": 0.96, "width": 0.94, "neck_w": 0.96, "skull": (8.0, 13.8), "ears": "fold", "ears_right": "up", "ear_k": 0.95, "muzzle": (8.6, 4.5, 8.8), "stop": 4.2, "tail": "jaunty",
              "eye": 1.0},
}
DOGS = {"dog_collie": make_farm_dog("DogCollie"), **{"dog_" + breed: make_breed("Dog" + breed.capitalize(), BREED_SKINS[breed], **spec) for breed, spec in BREEDS.items()}}
