"""Accessories, fixed at the figure's sockets (Figure.socket); each fills the socket it takes (see kit_pieces)."""

from fresh_people import HEAD
from kit_body import HAND
from kit_hands import hand
from kit_pieces import LAYERS, SIDES, UNDER_EASE, Piece, piece


def stroke(f, start, end, thick, colour):
    """A thin square bar between two points of the head."""
    (x0, y0, z0), (x1, y1, z1) = start, end
    flat = abs(x1 - x0) + abs(y1 - y0) > abs(z1 - z0)
    dx, dz = (0.0, thick) if flat else (thick, 0.0)
    corners = [(x0 - dx, y0, z0 - dz), (x1 - dx, y1, z1 - dz), (x1 + dx, y1, z1 + dz), (x0 + dx, y0, z0 + dz)]
    f.s.plate(corners, (0, thick * 2, 0), colour, HEAD)


@piece
def glasses(colour="black"):
    """Spectacles: two four-sided rims, a bridge and arms back to the ears."""
    def draw(f, head):
        bridge, _bone = f.socket("face")
        w, y, z = head["size"][0], bridge.y - .010, bridge.z
        for side, sgn in (("l", 1), ("r", -1)):
            cx = sgn * .047 * w
            rim = [(cx + u, y, z + v) for u, v in ((-.029, .016), (.029, .016), (.020, -.022), (-.020, -.022))]
            for a, b in zip(rim, rim[1:] + rim[:1]):
                stroke(f, a, b, .0030, colour)
            ear, _bone = f.socket(f"ear_{side}")
            hinge, temple = (cx + sgn * .030, y, z + .004), (sgn * .116 * w, y + .050, z + .006)
            stroke(f, hinge, temple, .0030, colour)
            stroke(f, temple, (sgn * .118 * w, ear.y, ear.z + .022), .0030, colour)
        stroke(f, (-.017 * w, y, z + .008), (.017 * w, y, z + .008), .0030, colour)

    return Piece(draw, (), ("face",), LAYERS["worn"])


@piece
def gloves(colour="leather_brown"):
    """Work gloves: the hand itself, a little larger, with the same finger joints."""
    def draw(f, _head):
        for side, sgn in SIDES:
            hand(f, side, sgn, colour, UNDER_EASE)

    return Piece(draw, ((HAND, 0.0, 1.0),), ("hands",), LAYERS["worn"])
