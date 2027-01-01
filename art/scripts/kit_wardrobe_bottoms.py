"""Bottoms: trousers and skirts (see kit_pieces)."""

import functools

from mathutils import Vector

from fresh_mesh import blend
from fresh_people import TORSO_STOPS
from kit_body import LEG, LEG_STOPS, PELVIS, THIGH, TORSO, interpolate
from kit_pieces import LAYERS, SIDES, TROUSER_EASE, Piece, laid, lip, piece, square, steps


def ankle_free(figure, side):
    """A trouser leg hangs from the shin: its hem does not fold with the ankle."""
    bones = figure.leg_weights(side)
    return lambda p, _i=0: bones(Vector((p.x, p.y, max(p.z, .2))))


def worn_over(f):
    """Whether a top hangs over the waistband and hides it."""
    return any(worn.layer == LAYERS["top"] and "top" in worn.fills for worn in f.pieces)


def breeches(f, colour, belt, buckle, hem, cut):
    """A pair of trousers, one skin from the belt down both legs to hem. cut: (ease, the turn-up's swatch or None)."""
    ease, turnup = cut
    under = worn_over(f)
    waist = 1.04 if under else 1.085
    top = [(waist, TROUSER_EASE + (.007 if not under else 0.0)), (.97, TROUSER_EASE)]
    if not under:
        top.insert(1, (1.045, TROUSER_EASE + .007))
    zs = steps([.16, .27, .39, .49, .57, .70, THIGH], hem, THIGH + .02)[::-1]
    rows = [(z, ease + (.012 if z < .2 else 0.0)) for z in zs]
    ring, ends = f.breeches(top, rows, lambda z: belt if not under and z >= 1.04 else colour)
    for (side, sgn), end in zip(SIDES, ends):
        hang = ankle_free(f, side)
        if turnup:
            cuff = [f.leg_skin(sgn, z, e) for z, e in ((hem, ease + .023), (hem + .058, ease + .020), (hem + .062, ease + .001))]
            f.s.loft(cuff, turnup, hang, caps=(False, False))
        lip(f, end, (sgn * f.leg_x(), f.leg_at(hem)[0], hem), ease + .009, (0, 0, .025), colour, hang)
    if under:
        return
    _w, front, back = f.torso_at(waist)
    lip(f, ring, (0, (front + back) / 2, waist), TROUSER_EASE + .022, (0, 0, -.02), belt, f.torso_weights)
    if buckle:
        laid(f, ((-.022, 1.048), (.022, 1.048), (.022, 1.080), (-.022, 1.080)), .005, buckle, PELVIS)


def hem_height(f, low):
    """Where a long leg ends: in boots worn over it, just inside them; otherwise at low."""
    return max(low, f.rise - .035) if f.rise else low


def on_the_side(leg, middle):
    """Whether a face's middle is on the outer side of the leg whose middle is at x = leg, for an inlay."""
    return (middle.x - leg) * leg > .04 * abs(leg) and abs(middle.x) > abs(leg) + .03


def legwear(low, draw):
    """A bottom reaching down to the height low."""
    return Piece(draw, ((TORSO, 0.0, 1.085), (LEG, low, 1.2)), ("bottom",), LAYERS["bottom"])


@piece
def trousers(colour="denim", belt="wood_dark", buckle="straw", turnup=None, low=.19):
    """Legs shaped to the thigh and calf, and a belt. Jeans (denim) have a turned-up cuff; turnup overrides that. low: where the legs end."""
    def draw(f, _head):
        hem = hem_height(f, low)
        rolled = (colour == "denim") if turnup is None else turnup
        breeches(f, colour, belt, buckle, hem, (.013, colour if rolled and not f.rise else None))

    return legwear(.19, draw)


@piece
def shorts(colour="tan_uniform", belt="leather_brown"):
    """To just above the knee, a little wide in the leg."""
    def draw(f, _head):
        breeches(f, colour, belt, None, .60, (.018, colour))

    return legwear(.62, draw)


@piece
def cargo_trousers(colour="leaf_dark", belt="dark_brown", low=.19):
    """Loose work trousers with a flapped pocket on each thigh. low: where the legs end."""
    def draw(f, _head):
        hem = hem_height(f, low)
        start = len(f.s.faces)
        breeches(f, colour, belt, "metal_dark", hem, (.019, None))
        seam = "navy" if colour != "navy" else "rubber"
        for _side, sgn in SIDES:                  # a pocket on the side of each thigh: its seam and its flap, cut into the cloth
            cy = f.leg_at(.68)[0]
            outer_side = functools.partial(on_the_side, sgn * f.leg_x())
            for bottom, high, deep, paint in ((.615, .735, .052, seam), (.625, .725, .043, colour), (.722, .762, .055, belt if belt != colour else seam)):
                f.s.inlay(start, square(cy - deep, cy + deep, bottom, high), paint, outer_side, axes=(1, 2))

    return legwear(.19, draw)


@piece
def leggings(colour="metal_dark"):
    """Close to the leg, down to the ankle."""
    def draw(f, _head):
        breeches(f, colour, colour, None, max(.19, f.rise - .035), (.006, None))

    return legwear(.19, draw)


KNEE, BEHIND = (.485, .580), .1        # the stops the knee bends between, and how far up they move at the back
PART = .03                  # half the width of the strip of a skirt that both legs share


def skirt_waist(f):
    """(height, how far off the skin) of a skirt's top: lower and closer under a top that hangs over it."""
    return (1.03, .016) if worn_over(f) else (1.085, .026)


def skirt_rows(f, hem, top=None):
    """(z, half width, front y, back y) from the waist down, a row at each height where a leg bends, so that the cloth bends where the leg in it does."""
    wide = f.factor["torsoWidth"][0]
    waist, out = top or skirt_waist(f)
    w, front, back = f.torso_at(waist)
    hip_w, hip_front, hip_back = f.torso_at(.94)
    shape = [(hem, .29 * wide, -.178, .202), (.49, .262 * wide, -.166, .198), (.57, .245 * wide, -.160, .190), (.76, .205 * wide, -.152, .168),
             (.95, hip_w + .030, hip_front - .032, hip_back + .026), (waist, w + out, front - out, back + out)]
    heights = [waist, .95, .90, .76, .66, .58, .53, .485, *[z for z in (.39,) if z > hem + .04], hem]
    return [(z, *interpolate(z, shape)) for z in heights]


def parted(ring):
    """A skirt's ring with its front and back middle points drawn apart to each side, so that all but a narrow strip between the legs goes with one of them."""
    def toward(at, other):
        return ring[at].lerp(ring[other], PART / abs(ring[other].x))

    return [toward(0, 1), *ring[1:6], toward(6, 5), toward(6, 7), *ring[7:], toward(0, 11)]


def skirt_stops(p, behind):
    """The leg's own stops; behind the knee the cloth goes with the shin from a little higher, so a heel kicked up does not come through it."""
    if p.y <= 0:
        return LEG_STOPS
    return [(z + behind if z in KNEE else z, name) for z, name in LEG_STOPS]


def skirt_weights(p, _i=0, behind=BEHIND):
    """The cloth on each side goes with that side's leg, weighted as the leg is at the same height, so the leg cannot pass through it; across the
    middle it is shared between the two."""
    left = max(0.0, min(1.0, .5 + p.x / (2 * PART)))
    out = {}
    for side, share in (("l", left), ("r", 1.0 - left)):
        for bone, part in blend(max(p.z, .2), [(z, name.format(side)) for z, name in skirt_stops(p, behind)]).items():
            if bone != PELVIS:
                out[bone] = out.get(bone, 0.0) + share * part
    for bone, part in blend(p.z, TORSO_STOPS).items():           # what the leg leaves to the hips
        out[bone] = out.get(bone, 0.0) + part * (1.0 - sum(v for name, v in out.items() if name.startswith(("thigh", "calf", "foot"))))
    return {bone: share for bone, share in out.items() if share > 0}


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


def leg_middle(f, z):
    """(front to back, radius) of the leg at a height."""
    y, across, deep = f.leg_at(z)
    return y, (across + deep) / 2


def tube(f, rows, paints, border, behind=BEHIND):
    """A skirt's two walls and the strips that close them at the waist and hem."""
    f.hangs = True                                    # loose cloth behind the legs: flattened in the seat (kit_people.flatten_seat)
    f.skirted = rows[-1][0] < .6                      # a long one: its wearer crouches less deeply (gp_clips.squat)
    outer = [parted(f.torso_ring(*row)) for row in rows]
    walls = [.022] + [.012] * (len(rows) - 1)         # deeper at the waist, so the top edge reaches into whatever is worn inside it
    inner = [parted(f.torso_ring(z, a - d, b + d, c - d)) for (z, a, b, c), d in zip(rows, walls)]
    outer_ids = [[f.s.vert(p, skirt_weights(p, behind=behind)) for p in ring] for ring in outer]
    # an inner vertex moves exactly as the outer one beside it, so the two walls never cross
    inner_ids = [[f.s.vert(p, skirt_weights(q, behind=behind)) for p, q in zip(ring, twin)] for ring, twin in zip(inner, outer)]
    f.skirt = {"rows": [(z, w, (f.leg_x(), *leg_middle(f, z))) for z, w, _front, _back in rows], "tags": {}}          # how it lies on a sleeper (lie_skirt.py)
    for row, (outside, inside, wall) in enumerate(zip(outer_ids, inner_ids, walls)):
        for column, (out, within) in enumerate(zip(outside, inside)):
            f.skirt["tags"].update({out: (row, column, 0.0), within: (row, column, -wall)})
    first = len(f.s.faces)
    f.s.part()
    skirt_wall(f.s, outer_ids, paints)
    skirt_wall(f.s, inner_ids, paints)
    skirt_rim(f.s, outer_ids[0], inner_ids[0], paints[0])
    skirt_rim(f.s, outer_ids[-1], inner_ids[-1], border)
    f.lined.update(range(first, len(f.s.faces)))      # one looks up into a skirt: nothing of it is left out for being covered
