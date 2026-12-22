"""Bottoms: trousers and skirts (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import blend
from fresh_people import TORSO_STOPS
from kit_body import LEG, PELVIS, TORSO
from kit_pieces import LAYERS, SIDES, TROUSER_EASE, Piece, lip, piece, steps


def ankle_free(figure, side):
    """A trouser leg hangs from the shin: its hem does not fold with the ankle."""
    bones = figure.leg_weights(side)
    return lambda p, _i=0: bones(Vector((p.x, p.y, max(p.z, .2))))


@piece
def trousers(colour="denim", belt="wood_dark", buckle="straw"):
    """Jeans: a seat up to the waist, legs shaped to the thigh and calf, a turned-up cuff, a belt."""
    waist, low = 1.085, .19

    def draw(f, _head):
        hem = max(low, f.rise - .035)        # tucked into footwear that is worn over them
        seat = [.86, .94, 1.04, waist]
        rings = [f.torso_skin(z, TROUSER_EASE + (.007 if z > 1.0 else 0.0)) for z in seat]
        f.s.loft(rings, lambda band, _s: belt if band == len(seat) - 2 else colour, f.torso_weights, caps=(True, False))
        w, front, back = f.torso_at(waist)
        lip(f, rings[-1], (0, (front + back) / 2, waist), TROUSER_EASE + .004, (0, 0, -.02), belt, f.torso_weights)
        y = front - TROUSER_EASE
        f.s.plate([(x, y - .006, z) for x, z in ((-.022, 1.048), (.022, 1.048), (.022, 1.084), (-.022, 1.084))], (0, .012, 0), buckle, PELVIS)
        for side, sgn in SIDES:
            zs = steps([.39, .49, .57, .74, .88], hem, .97)
            hang = ankle_free(f, side)
            legs = [f.leg_skin(sgn, z, .013 + (.012 if z < .2 else 0.0)) for z in zs]
            f.s.loft(legs, colour, hang, caps=(False, True))
            if not f.rise:                  # no turn-up inside a boot
                cuff = [f.leg_skin(sgn, z, ease) for z, ease in ((hem, .036), (hem + .058, .033), (hem + .062, .014))]
                f.s.loft(cuff, colour, hang, caps=(False, False))
            cy = f.leg_at(hem)[0]
            lip(f, legs[0], (sgn * f.leg_x(), cy, hem), .022, (0, 0, .025), colour, hang)

    return Piece(draw, ((TORSO, 0.0, waist), (LEG, low, 1.2)), ("bottom",), LAYERS["bottom"])


def skirt_rows(f, waist, hem):
    """(z, half width, front y, back y) from the waist down."""
    wide = f.factor["torsoWidth"][0]
    w, front, back = f.torso_at(waist)
    hip_w, hip_front, hip_back = f.torso_at(.94)
    return [(waist, w + .026, front - .026, back + .026), (.95, hip_w + .030, hip_front - .032, hip_back + .026),
            (.76, .200 * wide, -.150, .165), (.57, .240 * wide, -.158, .178), (.49, .254 * wide, -.160, .182),
            (hem, .268 * wide, -.162, .186)]


def skirt_weights(p, _i=0):
    """Above the knee a skirt lies on the thighs, below it hangs with the shins."""
    drop = max(0.0, min(1.0, (1.03 - p.z) / .22))
    shin = max(0.0, min(1.0, (.62 - p.z) / .12))
    left = max(0.0, min(1.0, .5 + p.x / .10))
    out = {bone: share * (1.0 - drop) for bone, share in blend(p.z, TORSO_STOPS).items()}
    for side, share in (("l", left), ("r", 1.0 - left)):
        out[f"thigh_{side}"] = drop * (1 - shin) * share
        out[f"calf_{side}"] = drop * shin * share
    return out


def skirt_wall(s, ids, paints):
    """One wall of a skirt, each quad cut along the same diagonal."""
    for top, low, paint in zip(ids, ids[1:], paints):
        n = len(top)
        for k in range(n):
            t = (k + 1) % n
            s.face((top[k], top[t], low[t]), paint)
            s.face((top[k], low[t], low[k]), paint)


def skirt_rim(s, outer, inner, paint):
    """The strip that closes the two walls at an edge."""
    n = len(outer)
    for k in range(n):
        t = (k + 1) % n
        s.face((outer[k], outer[t], inner[t], inner[k]), paint)


@piece
def long_skirt(colour="cream", border="wood_dark"):
    """A-line skirt to below the knee: it lies on the thighs above the knee and hangs with the shins below it, so sitting does not open it like a bell."""
    waist, hem = 1.085, .43

    def draw(f, _head):
        rows = skirt_rows(f, waist, hem)
        outer = [f.torso_ring(*row) for row in rows]
        inner = [f.torso_ring(z, a - .012, b + .012, c - .012) for z, a, b, c in rows]
        outer_ids = [[f.s.vert(p, skirt_weights(p)) for p in ring] for ring in outer]
        # an inner vertex moves exactly as the outer one beside it, so the two walls never cross
        inner_ids = [[f.s.vert(p, skirt_weights(q)) for p, q in zip(ring, twin)] for ring, twin in zip(inner, outer)]
        skirt_wall(f.s, outer_ids, [colour] * (len(rows) - 2) + [border])
        skirt_wall(f.s, inner_ids, [colour] * (len(rows) - 1))
        skirt_rim(f.s, outer_ids[0], inner_ids[0], colour)
        skirt_rim(f.s, outer_ids[-1], inner_ids[-1], border)

    return Piece(draw, ((TORSO, 0.0, waist), (LEG, hem + .05, 1.2)), ("bottom",), LAYERS["bottom"])
