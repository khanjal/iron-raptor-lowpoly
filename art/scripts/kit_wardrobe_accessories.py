"""Accessories, fixed at the figure's sockets (Figure.socket); each fills the socket it takes (see kit_pieces)."""

from mathutils import Vector

from fresh_people import HEAD
from kit_body import HAND
from kit_hands import hand
from kit_pieces import LAYERS, OUTER_EASE, SHIRT_EASE, SIDES, TOP_EASE, UNDER_EASE, Piece, piece
from kit_wardrobe_bottoms import skirt_rows, skirt_weights


def stroke(f, start, end, thick, colour):
    """A thin square bar between two points of the head."""
    (x0, y0, z0), (x1, y1, z1) = start, end
    flat = abs(x1 - x0) + abs(y1 - y0) > abs(z1 - z0)
    dx, dz = (0.0, thick) if flat else (thick, 0.0)
    corners = [(x0 - dx, y0, z0 - dz), (x1 - dx, y1, z1 - dz), (x1 + dx, y1, z1 + dz), (x0 + dx, y0, z0 + dz)]
    f.s.plate(corners, (0, thick * 2, 0), colour, HEAD)


@piece
def glasses(colour="black", lens="clear_glass"):
    """Spectacles: two four-sided rims, a bridge and arms back to the ears."""
    def draw(f, head):
        bridge, _bone = f.socket("face")
        w, y, z = head["size"][0], bridge.y - .010, bridge.z
        for side, sgn in (("l", 1), ("r", -1)):
            cx = sgn * .047 * w
            rim = [(cx + u, y, z + v) for u, v in ((-.029, .016), (.029, .016), (.020, -.022), (-.020, -.022))]
            f.s.plate([(px, py + .002, pz) for px, py, pz in rim], (0, .002, 0), lens, HEAD)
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


@piece
def sunglasses(colour="alien_dark", lens="rubber"):
    """Dark lenses in a thin frame."""
    def draw(f, head):
        bridge, _bone = f.socket("face")
        w, y, z = head["size"][0], bridge.y - .012, bridge.z
        for side, sgn in (("l", 1), ("r", -1)):
            cx = sgn * .047 * w
            rim = [(cx + u, y, z + v) for u, v in ((-.031, .015), (.031, .015), (.022, -.020), (-.022, -.020))]
            f.s.plate([(px, py + .002, pz) for px, py, pz in rim], (0, .002, 0), lens, HEAD)
            for a, b in zip(rim, rim[1:] + rim[:1]):
                stroke(f, a, b, .0030, colour)
            ear, _bone = f.socket(f"ear_{side}")
            hinge, temple = (cx + sgn * .032, y, z + .006), (sgn * .116 * w, y + .050, z + .006)
            stroke(f, hinge, temple, .0034, colour)
            stroke(f, temple, (sgn * .118 * w, ear.y, ear.z + .022), .0034, colour)
        stroke(f, (-.016 * w, y, z + .012), (.016 * w, y, z + .012), .0032, colour)

    return Piece(draw, (), ("face",), LAYERS["worn"])


@piece
def tie(colour="metal_dark"):
    """A necktie down the shirt front."""
    def draw(f, _head):
        path = ((1.485, .016), (1.455, .022), (1.33, .026), (1.19, .032), (1.14, .002))
        for (z0, w0), (z1, w1) in zip(path, path[1:]):
            y0, y1 = (f.torso_at(z)[1] - SHIRT_EASE - .012 for z in (z0, z1))
            f.s.plate([(-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1)], (0, .010, 0), colour, "spine_02" if z1 < 1.3 else "spine_03")

    return Piece(draw, (), ("tie",), LAYERS["top"])


@piece
def badge(colour="gold"):
    """A shield on the left of the chest."""
    def draw(f, _head):
        y = f.torso_at(1.37)[1] - (OUTER_EASE if f.has("outer") else SHIRT_EASE) - .022
        shield = ((.060, 1.395), (.100, 1.395), (.098, 1.355), (.080, 1.335), (.062, 1.355))
        f.s.plate([(x, y, z) for x, z in shield], (0, .016, 0), colour, "spine_03")

    return Piece(draw, (), ("badge",), LAYERS["worn"])


@piece
def apron(colour="paint_white"):
    """A waist apron with its strings, lying on the front of a skirt."""
    def draw(f, _head):
        rows = [(z, w * .62, front - .014) for z, w, front, _back in skirt_rows(f, .43, (1.085, .026)) if z >= .57]
        # one strip that bends with the skirt under it, every corner weighted where it is
        strip = [[Vector((x, y + d, z)) for x, y, d in ((-w, y0, 0), (0, y0 - .012, 0), (w, y0, 0), (w, y0, .010), (0, y0 - .012, .010), (-w, y0, .010))]
                 for z, w, y0 in rows]
        f.s.loft(strip, colour, lambda p, _i: skirt_weights(p))
        string = [f.torso_skin(z, TOP_EASE) for z in (1.070, 1.095)]
        f.s.loft(string, colour, f.torso_weights, caps=(False, False))

    return Piece(draw, (), ("apron",), LAYERS["top"])
