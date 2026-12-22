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


def worn_over(f):
    """Whether a top hangs over the waistband and hides it."""
    return any(worn.layer == LAYERS["top"] and "top" in worn.fills for worn in f.pieces)


def seat(f, colour, belt, buckle):
    """The part from the hips to the waist that every pair of trousers shares, with its belt."""
    under = worn_over(f)
    waist = 1.04 if under else 1.085
    zs = [.86, .94, waist] if under else [.86, .94, 1.04, waist]
    rings = [f.torso_skin(z, TROUSER_EASE + (.007 if z > 1.0 and not under else 0.0)) for z in zs]
    f.s.loft(rings, lambda band, _s: belt if band == len(zs) - 2 and not under else colour, f.torso_weights, caps=(True, False))
    if under:
        return
    _w, front, back = f.torso_at(waist)
    lip(f, rings[-1], (0, (front + back) / 2, waist), TROUSER_EASE + .022, (0, 0, -.02), belt, f.torso_weights)
    if buckle:
        y = front - TROUSER_EASE
        f.s.plate([(x, y - .006, z) for x, z in ((-.022, 1.048), (.022, 1.048), (.022, 1.084), (-.022, 1.084))], (0, .012, 0), buckle, PELVIS)


def legs(f, colour, hem, cut):
    """Both trouser legs down to hem. cut: (ease, the turn-up's swatch or None)."""
    ease, turnup = cut
    for side, sgn in SIDES:
        zs = steps([.16, .27, .39, .49, .57, .74, .88], hem, .90 if f.has("outer") else .97)
        hang = ankle_free(f, side)
        rings = [f.leg_skin(sgn, z, ease + (.012 if z < .2 else 0.0)) for z in zs]
        f.s.loft(rings, colour, hang, caps=(False, True))
        if turnup:
            cuff = [f.leg_skin(sgn, z, e) for z, e in ((hem, ease + .023), (hem + .058, ease + .020), (hem + .062, ease + .001))]
            f.s.loft(cuff, turnup, hang, caps=(False, False))
        lip(f, rings[0], (sgn * f.leg_x(), f.leg_at(hem)[0], hem), ease + .009, (0, 0, .025), colour, hang)


def hem_height(f, low):
    """Where a long leg ends: in boots worn over it, just inside them; otherwise at low."""
    return max(low, f.rise - .035) if f.rise else low


def legwear(low, draw):
    """A bottom reaching down to the height low."""
    return Piece(draw, ((TORSO, 0.0, 1.085), (LEG, low, 1.2)), ("bottom",), LAYERS["bottom"])


@piece
def trousers(colour="denim", belt="wood_dark", buckle="straw"):
    """Jeans: a seat up to the waist, legs shaped to the thigh and calf, a turned-up cuff, a belt."""
    def draw(f, _head):
        hem = hem_height(f, .19)
        seat(f, colour, belt, buckle)
        legs(f, colour, hem, (.013, None if f.rise else colour))

    return legwear(.19, draw)


@piece
def shorts(colour="tan_uniform", belt="leather_brown"):
    """To just above the knee, a little wide in the leg."""
    def draw(f, _head):
        seat(f, colour, belt, None)
        legs(f, colour, .60, (.018, colour))

    return legwear(.62, draw)


@piece
def cargo_trousers(colour="leaf_dark", belt="dark_brown"):
    """Loose work trousers with a flapped pocket on each thigh."""
    def draw(f, _head):
        hem = hem_height(f, .19)
        seat(f, colour, belt, "metal_dark")
        legs(f, colour, hem, (.019, None))
        for _side, sgn in SIDES:
            cy, rx, _ry = f.leg_at(.68)
            x = sgn * (f.leg_x() + rx + .020)
            for low, high, out, paint in ((.62, .73, .014, colour), (.725, .755, .022, belt)):
                pocket = [(x, cy - .045, low), (x, cy + .045, low), (x, cy + .045, high), (x, cy - .045, high)]
                f.s.plate(pocket, (sgn * out, 0, 0), paint, f"thigh_{'l' if sgn > 0 else 'r'}")

    return legwear(.19, draw)


@piece
def leggings(colour="metal_dark"):
    """Close to the leg, down to the ankle."""
    def draw(f, _head):
        seat(f, colour, colour, None)
        legs(f, colour, max(.19, f.rise - .035), (.006, None))

    return legwear(.19, draw)


def skirt_waist(f):
    """(height, how far off the skin) of a skirt's top: lower and closer under a top that hangs over it."""
    return (1.03, .016) if worn_over(f) else (1.085, .026)


def skirt_rows(f, hem, top=None):
    """(z, half width, front y, back y) from the waist down."""
    wide = f.factor["torsoWidth"][0]
    waist, out = top or skirt_waist(f)
    w, front, back = f.torso_at(waist)
    hip_w, hip_front, hip_back = f.torso_at(.94)
    return [(waist, w + out, front - out, back + out), (.95, hip_w + .030, hip_front - .032, hip_back + .026),
            (.76, .200 * wide, -.150, .165), (.57, .240 * wide, -.158, .178), (.49, .254 * wide, -.160, .182),
            (hem, .268 * wide, -.162, .186)]


def skirt_weights(p, _i=0):
    """Above the knee a skirt lies on the thighs, below it hangs with the shins."""
    drop = max(0.0, min(1.0, (1.03 - p.z) / .22))
    shin = .45 * max(0.0, min(1.0, (.62 - p.z) / .12))              # part way only: a running knee must not fold the hem back through itself
    left = max(0.0, min(1.0, .5 + p.x / .30))
    out = {bone: share * (1.0 - drop) for bone, share in blend(p.z, TORSO_STOPS).items()}
    for side, share in (("l", left), ("r", 1.0 - left)):
        out[f"thigh_{side}"] = drop * (1 - shin) * share
        out[f"calf_{side}"] = drop * shin * share
    return out


def skirt_wall(s, ids, paints, closed=True):
    """One wall of a skirt, each quad cut along the same diagonal; closed: round to the first column again."""
    for top, low, paint in zip(ids, ids[1:], paints):
        n = len(top)
        for k in range(n if closed else n - 1):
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
    hem = .43

    def draw(f, _head):
        rows = skirt_rows(f, hem)
        tube(f, rows, [colour] * (len(rows) - 2) + [border], border)

    return Piece(draw, ((TORSO, 0.0, 1.085), (LEG, hem + .05, 1.2)), ("bottom",), LAYERS["bottom"])


@piece
def short_skirt(colour="denim", belt="leather_brown"):
    """To above the knee: one closed tube, shared between the two thighs."""
    hem = .66

    def draw(f, _head):
        wide = f.factor["torsoWidth"][0]
        grow = max(0.0, f.leg_at(.74)[2] - .075)          # a heavy thigh needs more room to swing in
        waist, out = skirt_waist(f)
        w, front, back = f.torso_at(waist)
        hip_w, hip_front, hip_back = f.torso_at(.94)
        rows = [(waist, w + out, front - out, back + out),
                (.94, hip_w + .034, hip_front - .036, hip_back + .030), (.80, .215 * wide, -.160 - grow, .180 + grow), (hem, .245 * wide + grow, -.180 - 2 * grow, .200 + 2 * grow)]
        tube(f, rows, [belt, colour, colour], colour)

    return Piece(draw, ((TORSO, 0.0, 1.085), (LEG, hem + .05, 1.2)), ("bottom",), LAYERS["bottom"])


def tube(f, rows, paints, border):
    """A skirt's two walls and the strips that close them at the waist and hem."""
    outer = [f.torso_ring(*row) for row in rows]
    inner = [f.torso_ring(z, a - .012, b + .012, c - .012) for z, a, b, c in rows]
    outer_ids = [[f.s.vert(p, skirt_weights(p)) for p in ring] for ring in outer]
    # an inner vertex moves exactly as the outer one beside it, so the two walls never cross
    inner_ids = [[f.s.vert(p, skirt_weights(q)) for p, q in zip(ring, twin)] for ring, twin in zip(inner, outer)]
    f.s.part()
    skirt_wall(f.s, outer_ids, paints)
    skirt_wall(f.s, inner_ids, paints)
    skirt_rim(f.s, outer_ids[0], inner_ids[0], paints[0])
    skirt_rim(f.s, outer_ids[-1], inner_ids[-1], border)
