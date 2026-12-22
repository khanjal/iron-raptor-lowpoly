"""Hair and beards: cut from the head, and cut again under a hat by head_cover (see kit_pieces)."""

from fresh_mesh import blend, ellipse
from fresh_people import HEAD, X, Y
from kit_pieces import LAYERS, NO_HAT, Piece, head_cover, piece


@piece
def short_hair(colour="dark_brown"):
    """Short hair round the back and sides."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]
        head_cover(f, head, lambda c: (c.y > y0 + .030 and c.z - chin > .085) or c.z - chin > .250, colour, .014)

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def braid_hair(colour="hair_blond", tie="wood_dark"):
    """Hair drawn back off the face with a fringe lower on one side and one thick braid down the back."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]

        def chosen(c):
            z = c.z - chin
            # the fringe is the skull's own front, lower on one side
            return z > .200 or (z > .185 and abs(c.x) > .055) or (c.y > y0 - .060 and z > .100) or (c.y > y0 + .030 and z > .050)

        head_cover(f, head, chosen, colour, .019)
        stops = [(1.45, "spine_03"), (1.60, HEAD)]
        path = [(.094, .150, .046), (.130, .082, .062), (.152, .010, .048), (.158, -.050, .056), (.162, -.110, .040), (.162, -.165, .050),
                (.160, -.215, .022), (.158, -.262, .040), (.156, -.305, .006)]
        over = .036 if f.has("outer") else .016
        rings = []
        for yy, z, r in path:
            behind = f.torso_at(chin + z)[2] + over + r * .75 if z < -.04 else 0.0       # the braid lies on whatever is worn on the back
            rings.append(ellipse((0, max(yy + y0, behind), chin + z), r, r * .75, 6, X, Y))
        f.s.loft(rings, lambda band, _s: tie if band == 6 else colour, lambda p, _i: blend(p.z, stops))

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def mop_hair(colour="hair_blond"):
    """A child's thick head of hair with a ragged fringe."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]

        def chosen(c):
            z = c.z - chin
            return z > .200 or (z > .185 and abs(c.x) > .055) or (c.y > y0 - .060 and z > .105) or (c.y > y0 + .030 and z > .050)

        # a parting: the two sides of it lie at different heights
        head_cover(f, head, lambda c: chosen(c) and c.x < .025, colour, .036)
        head_cover(f, head, lambda c: chosen(c) and c.x >= .025, colour, .016)
        if head["hat"] < NO_HAT:
            return
        # broken edges: locks over the forehead and round the nape, no two alike
        for x, drop, y in ((-.064, .066, -.140), (-.030, .080, -.150), (.004, .046, -.150), (.068, .062, -.134)):
            lock = ((x - .022, y + .008, .236), (x + .024, y + .006, .232), (x - .006, y - .008, .236 - drop))
            f.s.plate([(px, py + y0, chin + pz) for px, py, pz in lock], (0, .022, 0), colour, HEAD)
        for x, drop, y in ((-.070, .050, .086), (-.020, .066, .108), (.042, .044, .104)):
            lock = ((x - .026, y, .070), (x + .026, y, .070), (x + .006, y + .006, .070 - drop))
            f.s.plate([(px, py + y0, chin + pz) for px, py, pz in lock], (0, -.022, 0), colour, HEAD)

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def full_beard(colour="hair_grey", lips="wood_dark"):
    """A beard grown out of the chin, jaw and cheeks (the head's own faces pushed out), with a moustache and a small mouth on it."""
    def draw(f, head):
        chin, y0, first = head["chin"], head["y"], len(f.s.verts)
        line, head["hat"] = head["hat"], NO_HAT                  # a hat does not thin a beard

        def chosen(c):
            z = c.z - chin
            return z < .108 and (z < .055 or c.y < y0 - .020)

        head_cover(f, head, chosen, colour, .017)
        head["hat"] = line
        for v in f.s.verts[first:]:
            if v.z - chin < .020 and v.y < y0:
                v.z -= .020
        w = head["size"][0]
        for sgn in (1, -1):
            tash = ((0, -.134, .090), (sgn * .050 * w, -.118, .070), (sgn * .044 * w, -.120, .056), (0, -.136, .070))
            f.s.plate([(x, y + y0, chin + z) for x, y, z in tash], (0, .030, 0), colour, HEAD)
        mouth = ((-.018, .046), (.018, .046), (.015, .058), (-.015, .058))
        f.s.plate([(x, -.1265 + y0, chin + z) for x, z in mouth], (0, .02, 0), lips, HEAD)

    return Piece(draw, (), ("beard",), LAYERS["worn"])


def hang(f, head, colour, rows):
    """A sheet of hair down the back of the head: rows of (height above the chin, half width, depth behind). It lies on whatever is worn on the back."""
    chin, y0 = head["chin"], head["y"]
    over = .040 if f.has("outer") else .022
    stops = [(1.45, "spine_03"), (1.60, HEAD)]
    rings = []
    for z, w, back in rows:
        behind = f.torso_at(chin + z)[2] + over + .02 if z < -.03 else 0.0
        rings.append(ellipse((0, max(back + y0, behind), chin + z), w, .028, 8, X, Y))
    f.s.loft(rings, colour, lambda p, _i: blend(p.z, stops))


def crown(c, chin, y0):
    """The faces of the skull that a full head of hair grows from."""
    z = c.z - chin
    return z > .200 or (z > .185 and abs(c.x) > .055) or (c.y > y0 - .050 and z > .105) or (c.y > y0 + .030 and z > .050)


@piece
def buzz_cut(colour="hair_black"):
    """Clipped to the skull."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]
        head_cover(f, head, lambda c: crown(c, chin, y0), colour, .006)

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def long_hair(colour="hair_blond"):
    """Loose to below the shoulders."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]
        head_cover(f, head, lambda c: crown(c, chin, y0), colour, .022)
        hang(f, head, colour, ((.150, .095, .100), (.060, .100, .110), (-.040, .108, .110), (-.140, .100, .120), (-.200, .060, .125)))

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def bob(colour="dark_brown"):
    """Cut level with the chin."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]
        head_cover(f, head, lambda c: crown(c, chin, y0), colour, .022)
        hang(f, head, colour, ((.160, .100, .096), (.080, .116, .088), (.010, .112, .084), (-.012, .080, .084)))
        for sgn in (1, -1):
            side = ((.098, -.030, .165), (.118, .050, .165), (.120, .070, .010), (.092, -.020, .014))
            f.s.plate([(sgn * x * w, y + y0, chin + z) for x, y, z in side], (sgn * .020, 0, 0), colour, HEAD)

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def bun(colour="hair_black"):
    """Drawn back into a knot high on the back of the head."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]
        head_cover(f, head, lambda c: crown(c, chin, y0), colour, .016)
        z = .170 if head["hat"] < NO_HAT else .235
        knot = [ellipse((0, y + y0, chin + z), r, r, 8, X, (0, 0, 1)) for y, r in ((.100, .040), (.128, .058), (.158, .050), (.176, .022))]
        f.s.loft(knot, colour, HEAD)

    return Piece(draw, (), ("hair",), LAYERS["worn"])


@piece
def moustache(colour="hair_black"):
    """Under the nose, drooping a little past the mouth."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]
        for sgn in (1, -1):
            tash = ((0, -.128, .086), (sgn * .044 * w, -.116, .068), (sgn * .040 * w, -.118, .052), (0, -.130, .070))
            f.s.plate([(x, y + y0, chin + z) for x, y, z in tash], (0, .028, 0), colour, HEAD)

    return Piece(draw, (), ("moustache",), LAYERS["worn"])
