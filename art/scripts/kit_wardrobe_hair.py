"""Hair and beards. A haircut is its own surface round the skull: a hairline (how high the hair starts, round the head), a thickness that gives it volume
and direction, and whatever hangs or is tied behind. Under a hat only what shows below the hat's line is made. Beards are grown from the head's faces."""

import functools
import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from fresh_mesh import blend, ellipse
from fresh_people import HEAD, X, Y
from kit_pieces import HAT_ROOM, LAYERS, NO_HAT, Piece, head_cover, piece

# degrees round the head from the middle of the forehead: the skull's own corners, so thin hair never dips inside them
HALF = (0, 22, 44, 63, 83, 119, 148, 180)
ROUND = tuple(-a for a in HALF[-2:0:-1]) + HALF                    # negative is the figure's right (-x)
LEVELS = (.010, .060, .108, .152, .190, .240, .278)                # the heights of the head's own rings
TOP, CROWN = .286, .298
EARS = (83, 119)


def along(points, angle):
    """A value read off points [(degrees, value), ...] at an angle."""
    for (a, u), (b, v) in zip(points, points[1:]):
        if angle <= b:
            return u + (v - u) * max(0.0, angle - a) / (b - a)
    return points[-1][1]


def skull(f, head):
    """fn(degrees, height above the chin) -> the point of the skull there and the way out from it."""
    chin, axis = head["chin"], head["y"] + .006
    tree = BVHTree.FromPolygons(f.s.verts, f.s.faces[head["first"]:head["skull"]])

    def at(degrees, z):
        way = Vector((math.sin(math.radians(degrees)), -math.cos(math.radians(degrees)), 0.0))
        middle = Vector((0.0, axis, chin + min(z, .284)))
        hit = tree.ray_cast(middle + way, -way)[0]
        point = hit if hit is not None else middle + way * .03
        return Vector((point.x, point.y, chin + z)), way

    return at


def turned_in(point, way, skin, lined):
    """Where the edge below an end's lowest point turns in to: just behind it, or for a lined end a little inside the skull. skin: (place, way out) there."""
    return skin[0] - skin[1] * .030 if lined else point - way * .003


def cut(f, head, colour, style):
    """One haircut. style: line [(degrees, height)] mirrored unless "right" gives the -x side its own; thick fn(degrees, height) -> metres;
    hangs=True keeps the width of the head below its widest (hair falling past the jaw); lined=True turns the edge of the hanging ends in and up to the
    skull, so that their inside, seen past the neck, is hair and not a thin rim round a hole; arc=(from, to) degrees for hair that leaves the front bare."""
    surface, chin, under = skull(f, head), head["chin"], head["hat"] < NO_HAT
    limit = head["hat"] if under else TOP
    low, high = style.get("arc", (0, 180))
    angles = [a for a in ROUND if low <= abs(a) <= high]
    if "arc" in style:
        angles.sort(key=lambda a: a % 360)                       # from one temple round the back to the other
    lines = {a: along(style["right"] if a < 0 and "right" in style else style["line"], abs(a)) for a in angles}

    def radius(a, z):
        point, way = surface(a, z)
        if style.get("hangs") and z < .152:
            wide = surface(a, .152)[0]
            if math.hypot(wide.x, wide.y - head["y"]) > math.hypot(point.x, point.y - head["y"]):
                point = Vector((wide.x, wide.y, point.z))
        return point, way

    f.s.part()
    columns, edges = [], []
    for a in angles:
        heights = [min(lines[a], limit)] + [min(max(z, lines[a]), limit) for z in (*style.get("levels", LEVELS[1:]), TOP)]
        columns.append(column(f, functools.partial(radius, a), heights, functools.partial(style["thick"], a), under))
        point, way = radius(a, heights[0])
        edges.append(f.s.vert(turned_in(point, way, surface(a, LEVELS[2]), style.get("lined") and lines[a] < LEVELS[1]), HEAD))
    closed = "arc" not in style
    apex = None if under or not closed else f.s.vert((0.0, head["y"] + .006, chin + CROWN + style["thick"](0, TOP) * .8), HEAD)
    join(f, (columns, edges, apex), closed, colour)
    bare_under(f, head, lines, limit)


def column(f, radius, heights, thick_at, under):
    """The vertices up one angle of a haircut, one for each height (heights that ran together share one)."""
    ids, made = [], {}
    for z in heights:
        key = round(z, 4)
        if key not in made:
            point, way = radius(z)
            thick = min(thick_at(z), HAT_ROOM) if under else thick_at(z)
            lift = max(0.0, (z - .17) / .10)                  # near the crown the volume stands up, not only out
            made[key] = f.s.vert(point + way * thick + Vector((0.0, 0.0, thick * lift)), HEAD)
        ids.append(made[key])
    return ids


def join(f, hair, closed, colour):
    """The faces of a haircut: between each column and the next, its edge turned in, and the fan at the crown."""
    columns, edges, apex = hair
    for k in range(len(columns) - (0 if closed else 1)):
        j = (k + 1) % len(columns)
        for i in range(len(columns[k]) - 1):
            patch(f, (columns[k][i], columns[j][i], columns[j][i + 1], columns[k][i + 1]), colour)
        patch(f, (edges[k], edges[j], columns[j][0], columns[k][0]), colour)
        if apex is not None:
            patch(f, (columns[k][-1], columns[j][-1], apex), colour)


def patch(f, corners, colour):
    """A face from corners that may have run together (where a hairline passes a ring of the skull)."""
    kept = [v for i, v in enumerate(corners) if v != corners[i - 1]]
    if len(kept) > 2:
        f.s.face(kept, colour)


def bare_under(f, head, lines, limit):
    """Drop the skin of the skull that lies wholly under the hair."""
    chin, axis = head["chin"], head["y"] + .006
    front = sorted(lines.items())

    def covered(v):
        angle = math.degrees(math.atan2(v.x, axis - v.y))
        if not front[0][0] <= angle <= front[-1][0]:
            return False
        return along(front, angle) + .006 < v.z - chin < (limit + .05 if limit >= TOP else limit)

    f.hidden.update(i for i in range(head["first"], head["skull"]) if all(covered(f.s.verts[v]) for v in f.s.faces[i]))


def haircut(colour, style, extra=None):
    """The piece of one haircut; extra(f, head, colour) adds what is tied or hangs behind."""
    def draw(f, head):
        cut(f, head, colour, style)
        if extra:
            extra(f, head, colour)

    return Piece(draw, (), ("hair",), LAYERS["worn"])


def even(thick, top=None, ears=0.0):
    """A thickness: thick all round, `top` on the crown, and at least `ears` where the ears are."""
    def at(a, z):
        if z >= .24 and top is not None:
            return top
        return max(thick, ears) if EARS[0] <= abs(a) <= EARS[1] and z < .2 else thick

    return at


SHORT = ((0, .246), (22, .244), (44, .226), (63, .170), (83, .200), (119, .140), (148, .095), (180, .085))


@piece
def short_hair(colour="dark_brown"):
    """Short back and sides, a touch longer on top, the hairline stepping down to the front of the ear."""
    return haircut(colour, {"line": SHORT, "thick": even(.011, .020)})


@piece
def buzz_cut(colour="hair_black"):
    """Clipped to the skull, squared off at the temples and high at the nape."""
    line = ((0, .250), (22, .250), (44, .244), (63, .196), (83, .202), (119, .164), (148, .118), (180, .112))
    return haircut(colour, {"line": line, "thick": even(.0045)})


@piece
def side_part(colour="hair_blond"):
    """Parted on one side and combed across: a tall sweep on the far side of the parting, flat on the near side."""
    line = ((0, .236), (22, .246), (44, .222), (63, .166), (83, .198), (119, .120), (148, .080), (180, .072))
    sweep = ((0, .226), (22, .214), (44, .206), (63, .166), (83, .198), (119, .120), (148, .080), (180, .072))

    def thick(a, z):
        if z < .2:
            return .012
        if a == 22:                                              # the parting itself
            return .004
        return .034 if -63 <= a <= 0 else .013

    return haircut(colour, {"line": line, "right": sweep, "thick": thick})


@piece
def swept_back(colour="hair_black"):
    """Combed straight back off a high forehead, standing up at the front and smooth at the sides."""
    line = ((0, .262), (22, .256), (44, .228), (63, .180), (83, .200), (119, .130), (148, .080), (180, .066))

    def thick(a, z):
        if z < .2:
            return .008
        return .034 if abs(a) <= 44 and z < .286 else .014

    return haircut(colour, {"line": line, "thick": thick})


@piece
def curls(colour="hair_black"):
    """A rounded crop of tight curls."""
    line = ((0, .240), (22, .232), (44, .222), (63, .186), (83, .198), (119, .140), (148, .100), (180, .090))

    def thick(a, z):
        return .036 if (ROUND.index(a) + round(z * 40)) % 2 else .016

    return haircut(colour, {"line": line, "thick": thick})


@piece
def mop_hair(colour="hair_blond"):
    """A child's thick tousled head of hair: a jagged fringe, over the tops of the ears."""
    line = ((0, .214), (22, .192), (44, .222), (63, .158), (83, .130), (119, .105), (148, .060), (180, .075))
    other = ((0, .214), (22, .228), (44, .190), (63, .190), (83, .130), (119, .085), (148, .085), (180, .075))

    def thick(a, z):
        base = .030 if abs(a) < 83 else .034
        return base + (.012 if (ROUND.index(a) % 3 == 0 and z > .15) else 0.0)

    return haircut(colour, {"line": line, "right": other, "thick": thick})


@piece
def shag(colour="hair_grey"):
    """Grown out to the collar and flicked out at the ends."""
    line = ((0, .244), (22, .238), (44, .210), (63, .150), (83, .150), (119, .045), (148, .000), (180, .010))

    def thick(a, z):
        if z < .07:
            return .034
        return .028 if EARS[0] <= abs(a) <= EARS[1] else .016

    return haircut(colour, {"line": line, "thick": thick, "hangs": True, "lined": True})


@piece
def horseshoe(colour="hair_grey"):
    """Bald on top: a ring of hair from temple to temple round the back."""
    line = ((44, .186), (63, .152), (83, .198), (119, .122), (148, .075), (180, .066))

    def thick(_a, z):
        return .004 if z >= .2 else .018

    def draw(f, head):
        low = dict(head, hat=min(head["hat"], .232))
        cut(f, low, colour, {"line": line, "thick": thick, "arc": (44, 180), "levels": (.108, .190)})

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def bob(colour="dark_brown"):
    """Level with the chin all round, under a full fringe cut a little longer over one eye."""
    line = ((0, .212), (22, .212), (44, .220), (63, .020), (83, .008), (119, .000), (180, .012))
    other = ((0, .212), (22, .198), (44, .216), (63, .020), (83, .008), (119, .000), (180, .012))

    def thick(a, z):
        if z < .09:
            return .026 if abs(a) > 44 else .012
        return .030 if EARS[0] <= abs(a) <= EARS[1] else .022

    return haircut(colour, {"line": line, "right": other, "thick": thick, "hangs": True})


PULLED = ((0, .250), (22, .244), (44, .224), (63, .172), (83, .198), (119, .130), (148, .085), (180, .078))


@piece
def ponytail(colour="hair_black", tie="paint_white"):
    """Drawn back smooth into a tail that swings out from a band high on the back of the head."""
    def tail(f, head, shade):
        chin, y0 = head["chin"], head["y"]
        z = .200 if head["hat"] < NO_HAT else .235
        path = ((.100, z, .026), (.130, z + .008, .030), (.162, z - .010, .046), (.188, z - .070, .050), (.190, z - .140, .038), (.176, z - .205, .006))
        rings = [ellipse((0, y + y0, chin + zz), r, r * .8, 6, X, (0, .5, .85)) for y, zz, r in path]
        first = len(f.s.verts)
        f.s.loft(rings, lambda band, _s: tie if band == 0 else shade, HEAD)
        f.s.tail = ("swing", first, len(f.s.verts))            # a lying head swings it to one side (people_tuck)

    return haircut(colour, {"line": PULLED, "thick": even(.010, .014)}, tail)


@piece
def braid_hair(colour="hair_blond", tie="wood_dark"):
    """Parted in the middle and drawn down over the temples into one thick braid down the back."""
    def braid(f, head, shade):
        chin, y0 = head["chin"], head["y"]
        stops = [(1.52, "spine_03"), (1.62, HEAD)]               # below the neck it stays on the back and does not sweep through it
        path = [(.094, .150, .046), (.130, .082, .062), (.152, .010, .048), (.158, -.050, .056), (.162, -.110, .040), (.162, -.165, .050),
                (.160, -.215, .022), (.158, -.262, .040), (.156, -.305, .006)]
        over = .036 if f.has("outer") else .016
        rings = []
        for yy, z, r in path:
            behind = f.torso_at(chin + z)[2] + over + r * .75 if z < -.04 else 0.0       # the braid lies on whatever is worn on the back
            rings.append(ellipse((0, max(yy + y0, behind), chin + z), r, r * .75, 6, X, Y))
        first = len(f.s.verts)
        f.s.loft(rings, lambda band, _s: tie if band == 6 else shade, lambda p, _i: blend(p.z, stops))
        f.s.tail = ("lift", first, len(f.s.verts))             # a lying head has it up beside it on the pillow (people_tuck)

    line = ((0, .250), (22, .228), (44, .200), (63, .150), (83, .135), (119, .095), (148, .070), (180, .070))

    def thick(a, z):
        if a == 0 and z >= .24:
            return .004
        return .024 if EARS[0] <= abs(a) <= EARS[1] else .018

    return haircut(colour, {"line": line, "thick": thick}, braid)


def left_of(polygon, a, b, turn):
    """The part of a polygon of (x, z, lift) on one side of the line a-b as seen from the front; turn says which side."""
    def side(p):
        return turn * ((b.x - a.x) * (p[1] - a.z) - (b.z - a.z) * (p[0] - a.x))

    kept = []
    for p, q in zip(polygon, polygon[1:] + polygon[:1]):
        here, there = side(p), side(q)
        if here >= -1e-10:
            kept.append(p)
        if min(here, there) < -1e-10 and max(here, there) > 1e-10:
            kept.append(tuple(u + (v - u) * here / (here - there) for u, v in zip(p, q)))
    return kept


def front_triangles(f, head, start, end=None):
    """The beard's triangles that look to the front, each with the way it looks: its faces fanned from the first corner, as the export cuts them."""
    found = []
    for face in f.s.faces[start:end]:
        for k in range(1, len(face) - 1):
            a, b, c = (f.s.verts[i] for i in (face[0], face[k], face[k + 1]))
            way = (b - a).cross(c - a)
            if (a.y + b.y + c.y) / 3 < head["y"] - .06 and abs(way.y) > .2 * way.length:
                found.append((a, b, c, way))
    return found


def over(shape, a, b, c):
    """The part of a triangle of (x, z, lift) that lies in front of the beard's triangle abc, as seen from the front."""
    turn = 1 if (b.x - a.x) * (c.z - a.z) > (b.z - a.z) * (c.x - a.x) else -1
    for u, v in ((a, b), (b, c), (c, a)):
        shape = left_of(shape, u, v, turn) if shape else shape
    return shape


def drape(f, beard, shapes, colour):
    """Triangles of (x, z, lift) laid on the beard: cut wherever the beard bends, so that no part of them dips into it."""
    f.s.part()
    first, made = len(f.s.faces), {}

    def vertex(point, a, way):
        x, z, lift = point
        key = (round(x, 5), round(z, 5))
        if key not in made:
            made[key] = f.s.vert((x, a.y - (way.x * (x - a.x) + way.z * (z - a.z)) / way.y - lift, z), HEAD)
        return made[key]

    for shape in shapes:
        for a, b, c, way in beard:
            ids = list(dict.fromkeys(vertex(point, a, way) for point in over(shape, a, b, c)))
            if len(ids) > 2:
                f.s.face(ids, colour)
    f.s.aim(first, (0, -1, 0))


def moustache_and_mouth(f, head, start, colour, lips):
    """Both lie on the beard, whose faces begin at `start`. The moustache is one low ridge that slopes down to the beard all round: a plate's upright
    edges, half sunk in the beard, read as a crooked scratch beside the mouth."""
    chin, y0, w = head["chin"], head["y"], head["size"][0]
    hit = f.s.surface(start)
    edge = .0006                                                                        # just clear of the beard
    points = [(0.0, chin + .092, edge), (0.0, chin + .068, edge), (0.0, chin + .080, .008)]          # the middle: top, foot, ridge
    shapes = []
    for sgn in (1, -1):
        top, tip, foot, ridge = range(len(points), len(points) + 4)
        points += [(sgn * x * w, chin + z, lift) for x, z, lift in ((.034, .085, edge), (.054, .058, edge), (.030, .060, edge), (.032, .073, .007))]
        shapes += [(0, top, ridge), (0, ridge, 2), (top, tip, ridge), (ridge, tip, foot), (2, ridge, foot), (2, foot, 1)]
    drape(f, front_triangles(f, head, start), [[points[i] for i in shape] for shape in shapes], colour)
    mouth = ((-.018, .046), (.018, .046), (.015, .058), (-.015, .058))
    f.s.plate([(x, hit(x, chin + z, y0 - .12) - .003, chin + z) for x, z in mouth], (0, .012, 0), lips, HEAD)


@piece
def full_beard(colour="hair_grey", lips="wood_dark"):
    """A beard grown out of the chin, jaw and cheeks (the head's own faces pushed out), with a moustache and a small mouth on it."""
    def draw(f, head):
        chin, y0, first, start = head["chin"], head["y"], len(f.s.verts), len(f.s.faces)
        line, head["hat"] = head["hat"], NO_HAT                  # a hat does not thin a beard

        def chosen(c):
            z = c.z - chin
            return z < .108 and (z < .055 or c.y < y0 - .020)

        head_cover(f, head, chosen, colour, .017)
        head["hat"] = line
        for v in f.s.verts[first:]:
            if v.z - chin < .020 and v.y < y0:
                v.z -= .020
        moustache_and_mouth(f, head, start, colour, lips)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


def hang(f, head, colour, rows):
    """A sheet of hair down the back of the head: rows of (height above the chin, half width, depth behind). It lies on whatever is worn on the back."""
    chin, y0 = head["chin"], head["y"]
    over = .040 if f.has("outer") else .022
    over += .014 if f.has("robe") else 0.0
    stops = [(1.52, "spine_03"), (1.62, HEAD)]               # below the neck it stays on the back and does not sweep through it
    rings = []
    for z, w, back in rows:
        behind = f.torso_at(chin + z)[2] + over + .02 if z < -.03 else 0.0
        rings.append(ellipse((0, max(back + y0, behind), chin + z), w, .028, 8, X, Y))
    f.s.loft(rings, colour, lambda p, _i: blend(p.z, stops))


@piece
def long_hair(colour="hair_blond"):
    """Loose to below the shoulders from a centre parting, curtaining the sides of the face."""
    def fall(f, head, shade):
        hang(f, head, shade, ((.150, .095, .100), (.060, .100, .110), (-.040, .108, .110), (-.140, .100, .120), (-.200, .060, .125)))

    line = ((0, .252), (22, .222), (44, .190), (63, .070), (83, .030), (119, .030), (180, .040))

    def thick(a, z):
        if a == 0 and z >= .24:
            return .004
        return .028 if EARS[0] <= abs(a) <= EARS[1] else .020

    return haircut(colour, {"line": line, "thick": thick, "hangs": True}, fall)


@piece
def moustache(colour="hair_black"):
    """Under the nose, drooping a little past the mouth."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]
        for sgn in (1, -1):
            tash = ((0, -.128, .086), (sgn * .044 * w, -.116, .068), (sgn * .040 * w, -.118, .052), (0, -.130, .070))
            f.s.plate([(x, y + y0, chin + z) for x, y, z in tash], (0, .028, 0), colour, HEAD)

    return Piece(draw, (), ("moustache",), LAYERS["worn"])
