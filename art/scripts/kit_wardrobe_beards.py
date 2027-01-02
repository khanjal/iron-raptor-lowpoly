"""Beards for the wardrobe bodies, beside the full beard and the moustache of kit_wardrobe_hair.py. Each is grown from the head's own faces, so it follows
the jaw, and takes the haircut's swatch (stubble has one of its own, for a shade between hair and skin). A beard is cut to a cheek line: the height it reaches above the chin, by degrees round the head from the middle of
the face (the mouth is at .060, the underside of the nose at .096, an ear from 83 to 119 degrees and from .108 to .188)."""

import math

from fresh_mesh import ellipse
from fresh_people import HEAD, X, Y
from kit_pieces import LAYERS, NO_HAT, Piece, head_cover, piece
from kit_wardrobe_hair import along, drape, front_triangles, moustache_and_mouth, skull

LIPS = "meat_red"
UNDERSIDE = .030
# high on the lip, down below the cheekbone, and up in front of the ear, where whiskers() go on to the hair
FULL_LINE = ((0, .100), (20, .098), (38, .074), (60, .088), (76, .160), (92, .100), (119, .040))
GOATEE = 33                              # degrees: just past the corners of a broad smile
WIDEST, HAIR = .160, .206                              # the strip in front of the ear: its widest, and inside the lower edge of every haircut
CHIN_LINE, CHIN_WIDE = ((0, .040), (20, .039), (44, .034)), 24              # below the mouth only, and how far round
CHOPS_LINE = ((40, .050), (52, .070), (64, .092), (76, .160), (92, .100), (119, .040))          # from the jaw beside the chin to the ear
CHOPS_FOOT = .034
JAW_LINE = ((0, .034), (22, .036), (44, .044), (60, .064), (76, .160), (92, .100), (119, .040))


def grown(f, head, line, colour, thick, spread=None, low=-1.0):
    """The head's faces below a cheek line, pushed out as hair and cut off at the line; returns the number of its first face and
    the vertices of the edge that closes it against the skin. A line that starts beside the face leaves the front bare.
    spread(degrees): where round the head each corner goes, for a beard narrower than the head's faces. low: no face whose middle is nearer the chin than this."""
    first, start = len(f.s.verts), len(f.s.faces)
    chin, axis, surface = head["chin"], head["y"] + .006, skull(f, head)

    def round_to(v):
        return abs(math.degrees(math.atan2(v.x, axis - v.y)))

    def chosen(c):
        turn = round_to(c)
        return line[0][0] - 12 < turn < line[-1][0] and c.y < axis - .020 and low < c.z - chin < along(line, turn) + .020

    was, head["hat"] = head["hat"], NO_HAT                  # a hat does not thin a beard
    head_cover(f, head, chosen, colour, thick)
    head["hat"] = was
    edge = own_edge(f, first, start)
    for v in f.s.verts[first:]:
        turn, height = round_to(v), v.z - chin
        to = spread(turn) if spread else turn
        top = along(line, to)
        if height > top or to != turn:
            if height < UNDERSIDE:                          # below the chin there is no skull to lie on
                v.x *= math.sin(math.radians(to)) / math.sin(math.radians(turn))
            else:
                reseat(v, surface, chin, [math.copysign(t, v.x) for t in (turn, to)], (height, min(height, top)))
    drop_slivers(f, start)
    return start, edge


def own_edge(f, first, start):
    """Give the edge of a beard vertices of its own where it uses the head's, so that they can be moved with it; returns them."""
    made = {}
    for face in f.s.faces[start:]:
        for k, at in enumerate(face):
            if at < first:
                if at not in made:
                    made[at] = f.s.vert(f.s.verts[at].copy(), HEAD)
                face[k] = made[at]
    return set(made.values())


def whiskers(f, head, colour, foot, thick, closed=False):
    """A strip down each cheek in front of the ear, from the hair to a beard: a low ridge that slopes down to the skin on both sides and narrows
    towards the beard. It runs out in a point under the hair, which is also how it ends on a bald head. foot: how high above the chin it starts. closed: its foot slopes down
    to the skin too, for a strip that ends in no beard."""
    surface = skull(f, head)
    for sgn in (1, -1):
        def on_skin(turn, height, lift, sgn=sgn):
            point, way = surface(sgn * turn, height)
            return f.s.vert(point + way * lift, HEAD)

        first = len(f.s.faces)
        low, high = ([on_skin(turn, height, lift) for turn, lift in zip(turns, (.002, thick, .002))]
                     for height, turns in ((foot, (74, 77, 80)), (WIDEST, (67, 74, 81))))
        tip = on_skin(76, HAIR, .002)
        end = on_skin(77, foot - .006, -.001) if closed else None
        for k in (0, 1):
            f.s.face([low[k], low[k + 1], high[k + 1], high[k]], colour)
            f.s.face([high[k], high[k + 1], tip], colour)
            if closed:
                f.s.face([low[k], low[k + 1], end], colour)
        f.s.aim(first, (sgn, 0, 0))


def drop_slivers(f, start):
    """Take out the faces that were cut down to a line."""
    def flat(face):
        corners = [f.s.verts[v] for v in face]
        area = sum(((b - corners[0]).cross(c - corners[0])).length for b, c in zip(corners[1:], corners[2:])) / 2
        return area < .03 * max((a - b).length for a, b in zip(corners, corners[1:] + corners[:1])) ** 2

    kept = [i for i in range(start, len(f.s.faces)) if not flat(f.s.faces[i])]
    for column in (f.s.faces, f.s.colours, f.s.groups):
        column[start:] = [column[i] for i in kept]


def reseat(v, surface, chin, turns, heights):
    """Move a vertex along the skull from one place to another (degrees round the head, height above the chin), as far off it as it was."""
    old, way = surface(turns[0], heights[0])
    new, out = surface(turns[1], heights[1])
    off = (v - old).dot(way)
    v.x, v.y, v.z = new.x + out.x * off, new.y + out.y * off, chin + heights[1]


def hang_down(f, head, first, edge, longer, narrower):
    """Pull what has grown on the chin down and forward, clear of a collar. first: the number of the beard's first vertex; edge stays on the jaw,
    so that the hanging part is closed underneath."""
    for i, v in enumerate(f.s.verts[first:], first):
        if i in edge:
            continue
        share = max(0.0, min(1.0, (.050 - (v.z - head["chin"])) / .050))
        if v.y < head["y"] and share:
            v.z -= longer * share
            v.x *= 1.0 - narrower * share
            v.y -= longer * .42 * share


def bearded(line, colour, lips, thick, longer=0.0, narrower=0.0):
    """A beard with a moustache and a small mouth on it. longer, narrower: how far it hangs below the chin, and the share of its width it loses there."""
    def draw(f, head):
        first = len(f.s.verts)
        start, edge = grown(f, head, line, colour, thick)
        hang_down(f, head, first, edge, longer, narrower)
        moustache_and_mouth(f, head, start, colour, lips)
        whiskers(f, head, colour, .120, .008)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def short_beard(colour="hair_black", lips=LIPS):
    """Trimmed close along the jaw."""
    return bearded(FULL_LINE, colour, lips, .007)


@piece
def bushy_beard(colour="hair_black", lips=LIPS):
    """Grown out on the chin and cheeks."""
    return bearded(FULL_LINE, colour, lips, .016, longer=.024)


@piece
def long_beard(colour="hair_black", lips=LIPS):
    """Down to the collar, narrowing to a blunt end."""
    return bearded(FULL_LINE, colour, lips, .014, longer=.070, narrower=.30)


@piece
def goatee(colour="hair_black", lips=LIPS):
    """On the chin and round the mouth only."""
    def draw(f, head):
        line = ((0, .100), (20, .098), (34, .088), (44, .088))
        start, _edge = grown(f, head, line, colour, .008, lambda turn: min(turn, GOATEE))
        moustache_and_mouth(f, head, start, colour, lips)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def ducktail(colour="hair_black", lips=LIPS):
    """Full on the cheeks, trimmed to a point below the chin."""
    return bearded(FULL_LINE, colour, lips, .012, longer=.056, narrower=.72)


@piece
def stubble(colour="skin_dark"):
    """A few days' growth: a shade on the jaw and the lip, so thin that the face's own mouth stands out of it."""
    def draw(f, head):
        grown(f, head, FULL_LINE, colour, .0012)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def chin_point(colour="hair_black"):
    """A pointed tuft on the chin, the lip and cheeks shaved: with a moustache it is a Van Dyke."""
    def draw(f, head):
        first = len(f.s.verts)
        _start, edge = grown(f, head, CHIN_LINE, colour, .009, lambda turn: min(turn, CHIN_WIDE))
        hang_down(f, head, first, edge, .046, .66)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def soul_patch(colour="hair_black"):
    """A small tuft under the lower lip."""
    def draw(f, head):
        chin, edge = head["chin"], .0012
        points = [(-.013, chin + .040, edge), (.013, chin + .040, edge), (.009, chin + .022, edge), (0.0, chin + .012, edge), (-.009, chin + .022, edge),
                  (0.0, chin + .030, .0075)]
        drape(f, front_triangles(f, head, head["first"], head["skull"]), [[points[k], points[(k + 1) % 5], points[5]] for k in range(5)], colour)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def braided_beard(colour="hair_black", lips=LIPS, tie="golden"):
    """A full beard gathered under the chin into one braid with a ring at its end."""
    full = bearded(FULL_LINE, colour, lips, .014, longer=.024, narrower=.25)

    def draw(f, head):
        full.draw(f, head)
        chin, front = head["chin"], head["y"] - .078
        path = ((-.004, .024), (-.022, .034), (-.040, .021), (-.058, .030), (-.076, .018), (-.092, .025), (-.108, .014), (-.112, .018), (-.122, .018),
                (-.126, .013), (-.146, .016), (-.164, .004))
        rings = [ellipse((0, front - .020 - .34 * max(0.0, -z), chin + z), r, r * .8, 6, X, Y) for z, r in path]
        f.s.loft(rings, lambda band, _side: tie if band in (7, 8, 9) else colour, HEAD)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def chin_curtain(colour="hair_black"):
    """Along the edge of the jaw from ear to ear, the lip and cheeks shaved."""
    def draw(f, head):
        grown(f, head, JAW_LINE, colour, .009)
        whiskers(f, head, colour, .120, .008)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def sideburns(colour="hair_black"):
    """Wide whiskers down the cheeks, the chin shaved."""
    def draw(f, head):
        wide = head["size"][0]
        was, head["hat"] = head["hat"], NO_HAT
        head_cover(f, head, lambda c: .020 < c.z - head["chin"] < .165 and abs(c.x) > .055 * wide and head["y"] - .075 < c.y < head["y"] - .005, colour, .007)
        head["hat"] = was

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def mutton_chops(colour="hair_black"):
    """Bushy whiskers that widen down the cheeks to the jaw, the chin and lip shaved."""
    def draw(f, head):
        first, chin, axis, surface = len(f.s.verts), head["chin"], head["y"] + .006, skull(f, head)
        grown(f, head, CHOPS_LINE, colour, .014, lambda turn: max(turn, CHOPS_LINE[0][0]), .030)
        for v in f.s.verts[first:]:                         # in front they end on the jaw, not below it
            turn, height = math.degrees(math.atan2(v.x, axis - v.y)), v.z - chin
            if abs(turn) < 62 and height < UNDERSIDE:
                reseat(v, surface, chin, (turn, turn), (CHOPS_FOOT, CHOPS_FOOT))
        whiskers(f, head, colour, .120, .011)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def short_sideburns(colour="hair_black"):
    """A narrow strip in front of each ear, cut straight across at the middle of it."""
    def draw(f, head):
        whiskers(f, head, colour, .112, .006, closed=True)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


@piece
def lip_moustache(colour="hair_black"):
    """Under the nose, thick in the middle and drooping past the mouth, lying on the face."""
    def draw(f, head):
        chin, w = head["chin"], head["size"][0]
        skin = front_triangles(f, head, head["first"], head["skull"])
        edge = .0015
        points = [(0.0, chin + .094, edge), (0.0, chin + .070, edge), (0.0, chin + .082, .010)]
        shapes = []
        for sgn in (1, -1):
            top, tip, foot, ridge = range(len(points), len(points) + 4)
            points += [(sgn * x * w, chin + z, lift) for x, z, lift in ((.034, .087, edge), (.052, .056, edge), (.032, .064, edge), (.032, .075, .009))]
            shapes += [(0, top, ridge), (0, ridge, 2), (top, tip, ridge), (ridge, tip, foot), (2, ridge, foot), (2, foot, 1)]
        drape(f, skin, [[points[i] for i in shape] for shape in shapes], colour)

    return Piece(draw, (), ("moustache",), LAYERS["worn"])
