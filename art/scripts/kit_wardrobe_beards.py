"""Beards for the wardrobe bodies, beside the full beard and the moustache of kit_wardrobe_hair.py. Each is grown from the head's own faces, so it follows
the jaw, and takes the haircut's swatch. A beard is cut to a cheek line: the height it reaches above the chin, by degrees round the head from the middle of
the face (the mouth is at .060, the underside of the nose at .096, an ear from 83 to 119 degrees and from .108 to .188)."""

import math

from fresh_people import HEAD
from kit_pieces import LAYERS, NO_HAT, Piece, head_cover, piece
from kit_wardrobe_hair import along, drape, front_triangles, moustache_and_mouth, skull

LIPS = "meat_red"
UNDERSIDE = .030
# high on the lip, down below the cheekbone, and up in front of the ear, where whiskers() go on to the hair
FULL_LINE = ((0, .100), (20, .098), (38, .074), (60, .088), (76, .160), (92, .100), (119, .040))
GOATEE = 33                              # degrees: just past the corners of a broad smile
WIDEST, HAIR = .160, .206                              # the strip in front of the ear: its widest, and inside the lower edge of every haircut
JAW_LINE = ((0, .034), (22, .036), (44, .044), (60, .064), (76, .160), (92, .100), (119, .040))


def grown(f, head, line, colour, thick, spread=None):
    """The head's faces below a cheek line, pushed out as hair and cut off at the line; returns the number of its first face and
    the vertices of the edge that closes it against the skin. spread(degrees): where round the head each corner goes, for a beard narrower than the head's faces."""
    first, start = len(f.s.verts), len(f.s.faces)
    chin, axis, surface = head["chin"], head["y"] + .006, skull(f, head)

    def round_to(v):
        return abs(math.degrees(math.atan2(v.x, axis - v.y)))

    def chosen(c):
        turn = round_to(c)
        return turn < line[-1][0] and c.y < axis - .020 and c.z - chin < along(line, turn) + .020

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


def whiskers(f, head, colour, foot, thick):
    """A strip down each cheek in front of the ear, from the hair to a beard: a low ridge that slopes down to the skin on both sides and narrows
    towards the beard. It runs out in a point under the hair, which is also how it ends on a bald head. foot: how high above the chin it starts."""
    surface = skull(f, head)
    for sgn in (1, -1):
        def on_skin(turn, height, lift, sgn=sgn):
            point, way = surface(sgn * turn, height)
            return f.s.vert(point + way * lift, HEAD)

        first = len(f.s.faces)
        low, high = ([on_skin(turn, height, lift) for turn, lift in zip(turns, (.002, thick, .002))]
                     for height, turns in ((foot, (74, 77, 80)), (WIDEST, (67, 74, 81))))
        tip = on_skin(76, HAIR, .002)
        for k in (0, 1):
            f.s.face([low[k], low[k + 1], high[k + 1], high[k]], colour)
            f.s.face([high[k], high[k + 1], tip], colour)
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


def bearded(line, colour, lips, thick, longer=0.0, narrower=0.0):
    """A beard with a moustache and a small mouth on it. longer, narrower: how far it hangs below the chin, and the share of its width it loses there."""
    def draw(f, head):
        first = len(f.s.verts)
        start, edge = grown(f, head, line, colour, thick)
        for i, v in enumerate(f.s.verts[first:], first):
            if i in edge:                                   # stays on the jaw, so the hanging part is closed underneath
                continue
            share = max(0.0, min(1.0, (.050 - (v.z - head["chin"])) / .050))
            if v.y < head["y"] and share:
                v.z -= longer * share
                v.x *= 1.0 - narrower * share
                v.y -= longer * .42 * share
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
