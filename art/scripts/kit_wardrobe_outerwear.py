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


@piece
def jacket(colour="denim", trim="wood_dark"):
    """An open work jacket to the hips, over a shirt: a gap down the front, faced edges, a hem band."""
    hem, end = .98, .68

    def draw(f, _head):
        start = len(f.s.faces)
        torso_tube(f, steps([1.07, 1.20, 1.33, 1.43], hem, 1.525), OUTER_EASE, lambda z: trim if z < 1.07 else colour)
        hit = f.s.surface(start)
        open_front(f, start)
        for side, sgn in SIDES:
            front_edge(f, hit, sgn, trim, (1.0, 1.22, 1.45))
            sleeve(f, side, sgn, end, .022, colour)
            band = [f.arm_skin(sgn, x, ease) for x, ease in ((end - .04, .024), (end - .036, .030), (end + .004, .028), (end + .006, .020))]
            f.s.loft(band, trim, f.arm_weights(side), caps=(False, False))
        _w, front, back = f.torso_at(hem)
        lip(f, f.torso_skin(hem, OUTER_EASE), (0, (front + back) / 2, hem), .012, (0, 0, .02), trim, f.torso_weights)

    return Piece(draw, ((ARM, 0.0, end - .05),), ("outer",), LAYERS["outer"])
