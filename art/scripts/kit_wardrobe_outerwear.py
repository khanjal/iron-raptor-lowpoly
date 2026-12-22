"""Outerwear: jackets and coats, over any top (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import blend
from fresh_people import TORSO_STOPS
from kit_body import ARM
from kit_pieces import LAYERS, OUTER_EASE, SIDES, Piece, lip, piece, sleeve, steps, torso_tube


def open_front(f, start):
    """Leave out the faces down the middle of the front, of those made since start."""
    for i in range(start, len(f.s.faces)):
        centre = sum((f.s.verts[v] for v in f.s.faces[i]), Vector()) / len(f.s.faces[i])
        if abs(centre.x) < .085 and centre.y < f.lean(centre.z) - .02:
            f.hidden.add(i)


def front_edge(f, hit, sgn, colour, zs):
    """The facing down one side of an open front."""
    for z0, z1 in zip(zs, zs[1:]):
        pts = [(sgn * x, hit(sgn * x, z) - .006, z) for x, z in ((.052, z0), (.088, z0), (.088, z1), (.052, z1))]
        f.s.plate(pts, (0, .014, 0), colour, blend((z0 + z1) / 2, TORSO_STOPS))


def coat(f, colour, look):
    """An open coat: look is (hem, sleeve end or 0 for none, the hem band's swatch or None, the facings' swatch or None)."""
    hem, end, band_colour, facing = look
    start = len(f.s.faces)
    torso_tube(f, steps([1.07, 1.20, 1.33, 1.43], hem, 1.525), OUTER_EASE, lambda z: band_colour if band_colour and z < 1.07 else colour)
    hit = f.s.surface(start)
    open_front(f, start)
    for side, sgn in SIDES:
        if facing:
            front_edge(f, hit, sgn, facing, (1.0, 1.22, 1.45))
        if end:
            sleeve(f, side, sgn, end, .022, colour)
            cuff = [f.arm_skin(sgn, x, ease) for x, ease in ((end - .04, .024), (end - .036, .030), (end + .004, .028), (end + .006, .020))]
            f.s.loft(cuff, facing or colour, f.arm_weights(side), caps=(False, False))
    _w, front, back = f.torso_at(hem)
    lip(f, f.torso_skin(hem, OUTER_EASE), (0, (front + back) / 2, hem), .012, (0, 0, .02), band_colour or colour, f.torso_weights)


def open_coat(colour, look):
    end = look[1]
    covers = ((ARM, 0.0, end - .05),) if end else ()
    return Piece(lambda f, _head: coat(f, colour, look), covers, ("outer",), LAYERS["outer"])


@piece
def jacket(colour="denim", trim="wood_dark"):
    """An open work jacket to the hips: a gap down the front, faced edges, a hem band."""
    return open_coat(colour, (.98, .68, trim, trim))


@piece
def suit_jacket(colour="navy"):
    """A suit coat: one cloth throughout, longer than a work jacket, with lapels."""
    def draw(f, head):
        coat(f, colour, (.97, .70, None, colour))
        lean = f.lean(1.4)
        for sgn in (1, -1):
            front = f.torso_at(1.38)[1] - OUTER_EASE - .008
            lapel = ((sgn * .050, 1.30), (sgn * .120, 1.43), (sgn * .086, 1.49), (sgn * .044, 1.47))
            f.s.plate([(x, front + lean * .2 + (.03 if z > 1.45 else 0.0), z) for x, z in lapel], (0, .020, 0), colour, "spine_03")

    return Piece(draw, ((ARM, 0.0, .65),), ("outer",), LAYERS["outer"])


@piece
def cardigan(colour="grey_suit", trim="grey_suit"):
    """A knitted coat that hangs open."""
    return open_coat(colour, (.98, .69, None, trim))


@piece
def hivis_vest(colour="hi_vis", stripe="metal_galv"):
    """A sleeveless open vest with two reflective bands."""
    def draw(f, head):
        coat(f, colour, (1.00, 0.0, stripe, stripe))
        band = [f.torso_skin(z, OUTER_EASE + .005) for z in (1.215, 1.250)]
        start = len(f.s.faces)
        f.s.loft(band, stripe, f.torso_weights, caps=(False, False))
        open_front(f, start)

    return Piece(draw, (), ("outer",), LAYERS["outer"])


@piece
def vest(colour="leather_brown", trim="wood_dark"):
    """A sleeveless waistcoat, open down the front."""
    return open_coat(colour, (1.00, 0.0, None, trim))
