"""The pieces of the people kit: hair, headwear, tops, bottoms, footwear and accessories. Each function returns a Piece: the stretches of the body it
covers and a drawing function that takes the figure's measurements, so one shirt fits every base and build. A piece's vertices take the weights of the
skin under them.

The materials are one sided, so every open edge turns back inwards (a lip) and a skirt has a whole inner wall."""

from dataclasses import dataclass

from mathutils import Vector

from fresh_mesh import blend, ellipse
from fresh_people import HEAD, TORSO_STOPS, X, Y
from kit_body import ARM, FOOT, LEG, NECK, PELVIS, TORSO

SIDES = (("l", 1), ("r", -1))
SPINE = "spine_03"
SHIRT_EASE, TROUSER_EASE = .010, .017


@dataclass
class Piece:
    draw: object                     # draw(figure, head) makes its faces
    covers: tuple = ()               # (part, from, to)
    slot: str = "accessory"
    layer: int = 1                   # what lies under what: a higher layer is outside
    name: str = ""


def steps(samples, lo, hi):
    """lo, hi and the body's own ring positions between them, so the piece bends where the skin does."""
    return [lo, *[v for v in samples if lo + .012 < v < hi - .012], hi]


def lip(figure, ring, centre, inset, shift, colour, weights):
    """Turn an open edge inwards: from the ring to a smaller one, a little back into the tube."""
    c, move = Vector(centre), Vector(shift)
    inner = [p + (c - p).normalized() * inset + move for p in ring]
    figure.s.loft([ring, inner], colour, weights, caps=(False, False))


def torso_tube(figure, zs, ease, colour, cap_top=False):
    """A garment's body: rings at the heights zs round the torso. colour: a swatch or fn(z of the band's middle)."""
    pick = colour if callable(colour) else lambda _z: colour
    rings = [figure.torso_skin(z, ease) for z in zs]
    figure.s.loft(rings, lambda band, _s: pick((zs[band] + zs[band + 1]) / 2), figure.torso_weights, caps=(False, cap_top))


def sleeve(figure, side, sgn, end, ease, colour, puff=0.0):
    xs = steps([.13, .195, .29, .42, .47, .64], .13, end)
    rings = [figure.arm_skin(sgn, x, ease + (puff if .17 < x < end - .03 else 0.0)) for x in xs]
    figure.s.loft(rings, colour, figure.arm_weights(side), caps=(True, False))
    lip(figure, rings[-1], (sgn * end, .067, 1.441), ease + .004, (-sgn * .02, 0, 0), colour, figure.arm_weights(side))


# ------------------------------------------------------------------------------------------------ tops
def square(x0, x1, z0, z1):
    """The corners (x, z) of an upright rectangle."""
    return ((x0, z0), (x1, z0), (x1, z1), (x0, z1))


def patch(f, hit, corners, proud, colour, weights):
    """A flat patch lying on a garment's front (hit: the ray finder over that garment)."""
    f.s.plate([(x, hit(x, z) - proud, z) for x, z in corners], (0, proud + .016, 0), colour, weights)


def shirt_front(f, hit, trim):
    """The placket with its buttons."""
    front = [(z, hit(0.0, z)) for z in (1.06, 1.20, 1.33, 1.44)]
    for (z0, y0), (z1, y1) in zip(front, front[1:]):
        pts = [(-.015, y0 - .006, z0), (.015, y0 - .006, z0), (.015, y1 - .006, z1), (-.015, y1 - .006, z1)]
        f.s.plate(pts, (0, .016, 0), trim, blend((z0 + z1) / 2, TORSO_STOPS))
    for z in (1.11, 1.22, 1.33):
        y = hit(0.0, z) - .011
        f.s.plate([(x, y, zz) for x, zz in square(-.007, .007, z - .007, z + .007)], (0, .010, 0), "straw", blend(z, TORSO_STOPS))


def shirt_chest(f, hit, sgn, colour, trim):
    """One chest pocket with its flap, and one wing of the open collar."""
    pocket = [(sgn * x, z) for x, z in square(.045, .125, 1.265, 1.345)]
    patch(f, hit, pocket, .009, colour, SPINE)
    patch(f, hit, [(sgn * x, z) for x, z in square(.040, .130, 1.343, 1.368)], .015, trim, SPINE)
    neck, lean = f.factor["neck"], f.lean(1.5)
    flap = [(sgn * .004, -.056 + lean, 1.545), (sgn * .072 * neck, -.040 + lean, 1.553), (sgn * .095, hit(sgn * .095, 1.475) - .012, 1.475),
            (sgn * .030, hit(sgn * .030, 1.465) - .012, 1.462)]
    f.s.plate(flap, (0, .022, .006), trim, SPINE)


def shirt_sleeve(f, side, sgn, end, colour, trim):
    sleeve(f, side, sgn, end, .009, colour)
    band = [f.arm_skin(sgn, x, ease) for x, ease in ((.690, .008), (.694, .018), (.736, .010))]
    f.s.loft(band, trim, f.arm_weights(side), caps=(False, False))


def work_shirt(colour, trim):
    """A long-sleeved shirt, tucked in: placket, buttons, two chest pockets and an open collar."""
    hem, end = 1.05, .725

    def draw(f, _head):
        start = len(f.s.faces)
        torso_tube(f, steps([1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.53), SHIRT_EASE, colour)
        hit = f.s.surface(start)
        shirt_front(f, hit, trim)
        for side, sgn in SIDES:
            shirt_chest(f, hit, sgn, colour, trim)
            shirt_sleeve(f, side, sgn, end, colour, trim)

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end), (NECK, 1.0, 1.515)), "top", 1, "shirt")


def dress_top(colour, bodice):
    """A blouse with puffed short sleeves under a laced bodice."""
    hem, end, waist = 1.05, .31, 1.285

    def draw(f, _head):
        zs = steps([1.07, 1.13, 1.20, waist, 1.33, 1.38, 1.43, 1.47, 1.505], hem, 1.512)
        torso_tube(f, zs, SHIRT_EASE, lambda z: bodice if z < waist else colour)
        rings = [f.torso_skin(1.512, SHIRT_EASE), f.torso_skin(1.512, -.008)]
        f.s.loft(rings, colour, f.torso_weights, caps=(False, False))
        for side, sgn in SIDES:
            sleeve(f, side, sgn, end, .006, colour, puff=.022)
            band = [f.arm_skin(sgn, x, ease) for x, ease in ((end - .03, .006), (end - .026, .014), (end + .002, .012), (end + .004, .003))]
            f.s.loft(band, bodice, f.arm_weights(side), caps=(False, False))
            path = [(z, x) for z, x in ((waist - .01, .062), (1.36, .078), (1.435, .090), (1.50, .072))]
            strap = [ellipse((sgn * x, f.torso_at(z)[1] - SHIRT_EASE, z), .015, .009, 4, X, (0, .5, .5)) for z, x in path]
            f.s.loft(strap, bodice, f.torso_weights)

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end)), "top", 1, "bodice")


# ------------------------------------------------------------------------------------------------ bottoms
def ankle_free(figure, side):
    """A trouser leg hangs from the shin: its hem does not fold with the ankle."""
    bones = figure.leg_weights(side)
    return lambda p, _i=0: bones(Vector((p.x, p.y, max(p.z, .2))))


def trousers(colour, belt="wood_dark", buckle="straw"):
    """Jeans: a seat up to the waist, legs shaped to the thigh and calf, a turned-up cuff, a belt."""
    waist, hem = 1.085, .19

    def draw(f, _head):
        seat = [.86, .94, 1.04, waist]
        rings = [f.torso_skin(z, TROUSER_EASE) for z in seat]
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
            cuff = [f.leg_skin(sgn, z, ease) for z, ease in ((hem, .036), (hem + .058, .033), (hem + .062, .014))]
            f.s.loft(cuff, colour, hang, caps=(False, False))
            cy = f.leg_at(hem)[0]
            lip(f, legs[0], (sgn * f.leg_x(), cy, hem), .022, (0, 0, .025), colour, hang)

    return Piece(draw, ((TORSO, 0.0, waist), (LEG, hem, 1.2)), "bottom", 2, "jeans")


def skirt_rows(f, waist, hem):
    """(z, half width, front y, back y) from the waist down."""
    wide = f.factor["torsoWidth"][0]
    w, front, back = f.torso_at(waist)
    hip_w, hip_front, hip_back = f.torso_at(.94)
    return [(waist, w + .018, front - .018, back + .018), (.95, hip_w + .030, hip_front - .032, hip_back + .026),
            (.76, .200 * wide, -.150, .165), (.57, .240 * wide, -.158, .178), (.49, .254 * wide, -.160, .182), (hem, .268 * wide, -.162, .186)]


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


def long_skirt(colour, border):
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

    return Piece(draw, ((TORSO, 0.0, waist), (LEG, hem + .05, 1.2)), "bottom", 2, "skirt")


# ------------------------------------------------------------------------------------------------ footwear
def boots(colour, sole, top=.235, size=.86):
    """Ankle boots: a sole with a lifted toe and a rounded heel (so a tipping foot does not sink), an upper and a shaft."""
    def draw(f, _head):
        for side, sgn in SIDES:
            cx, k = sgn * (f.leg_x() + .004), size * f.factor["foot"] * (.94 if f.base == "woman" else 1.0)

            def bones(p, _i=0, side=side):
                return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

            outline = [(-.050, .082), (-.062, .030), (-.066, -.080), (-.074, -.135), (-.054, -.184), (-.012, -.200), (.040, -.192), (.068, -.155),
                       (.066, -.085), (.052, .030), (.042, .082), (0, .094)]
            lift = [max(0.0, -y - .12) * .34 + max(0.0, y - .05) * .42 for _, y in outline]
            base = [Vector((cx + sgn * x * k, y * k + .012, up * k)) for (x, y), up in zip(outline, lift)]
            welt = [Vector((p.x, p.y, max(p.z, .012 * k) + .022 * k)) for p in base]
            f.s.loft([base, welt], sole, bones)
            sections = [(.078, .042, .112), (.042, .056, .137), (-.030, .060, .130), (-.095, .060, .096), (-.145, .067, .086), (-.184, .046, .064)]
            rings = []
            for y, w, h in sections:
                half = [(-w, .030), (-w * .92, h * .72), (-w * .45, h), (w * .45, h), (w * .92, h * .72), (w, .030)]
                lifted = max(0.0, -y - .12) * .30
                rings.append([Vector((cx + x * k, y * k + .012, (z + lifted) * k)) for x, z in half])
            f.s.loft(rings, colour, bones)
            zs = [.075, top]
            shaft = [f.leg_skin(sgn, z, .011) if z > .1 else ellipse((sgn * f.leg_x(), .038, z), .056 * k, .062 * k, 8, X, Y) for z in zs]
            f.s.loft(shaft, colour, f.leg_weights(side), caps=(True, False))
            lip(f, shaft[-1], (sgn * f.leg_x(), f.leg_at(top)[0], top), .014, (0, 0, -.025), colour, f.leg_weights(side))

    return Piece(draw, ((FOOT, 0.0, 1.0), (LEG, 0.0, top)), "footwear", 1, "boots")


# ------------------------------------------------------------------------------------------------ head pieces
def head_cover(f, head, chosen, colour, thick):
    """Turn some of the head's own faces into hair: push them out, close the edge, and drop the skin that was under them."""
    first = head["first"]
    picked = [i for i in range(first, head["end"]) if chosen(sum((f.s.verts[v] for v in f.s.faces[i]), Vector()) / len(f.s.faces[i]))]
    keep = set(picked)
    f.s.shell(first, lambda c, i: i in keep, colour, thick, HEAD)
    f.hidden.update(picked)


def cap(colour, badge):
    """A feed cap: a tall front panel and a short peak tipped up, so it does not shade the eyes."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]
        outline = ((0, -.120), (.070, -.108), (.114, -.040), (.116, .050), (.074, .118), (0, .134), (-.074, .118), (-.116, .050), (-.114, -.040), (-.070, -.108))
        rings = [[Vector((x * k * w, yy * k + y0 + dy, chin + z + (-.012 if yy > 0 else 0) + (lift if yy < -.05 else 0))) for x, yy in outline]
                 for z, k, dy, lift in ((.228, 1.01, 0, .004), (.272, 1.01, 0, .012), (.320, .76, .010, .020), (.340, .34, .012, .010))]
        f.s.loft(rings, colour, HEAD, caps=(False, True))
        lip(f, rings[0], (0, y0, chin + .228), .012, (0, 0, .018), colour, HEAD)
        peak = [(-.082, -.100, .234), (-.070, -.168, .244), (-.030, -.190, .247), (.030, -.190, .247), (.070, -.168, .244), (.082, -.100, .234), (0, -.112, .244)]
        f.s.plate([(x * w, y + y0, chin + z) for x, y, z in peak], (0, 0, -.012), colour, HEAD)
        f.s.plate([(x, -.124 + y0, chin + z) for x, z in ((-.030, .248), (.030, .248), (.024, .292), (-.024, .292))], (0, .016, 0), badge, HEAD)

    return Piece(draw, (), "headwear", 3)


def short_hair(colour):
    """Short hair round the back and sides."""
    def draw(f, head):
        chin, y0, top = head["chin"], head["y"], .226 if f.has("headwear") else 9.0
        head_cover(f, head, lambda c: c.z - chin < top and ((c.y > y0 + .030 and c.z - chin > .085) or (c.z - chin > .250)), colour, .014)

    return Piece(draw, (), "hair", 1)


def braid_hair(colour, tie):
    """Hair drawn back off the face with a swept fringe and one thick braid down the back."""
    def draw(f, head):
        chin, y0, hat = head["chin"], head["y"], f.has("headwear")
        top = .226 if hat else 9.0

        def chosen(c):
            z = c.z - chin
            return z < top and (z > .222 or (c.y > y0 - .045 and z > .100) or (c.y > y0 + .030 and z > .050))

        head_cover(f, head, chosen, colour, .019)
        stops = [(1.45, "spine_03"), (1.60, HEAD)]
        path = [(.094, .150, .046), (.130, .082, .062), (.152, .010, .048), (.158, -.050, .056), (.162, -.110, .040), (.162, -.165, .050),
                (.160, -.215, .022), (.158, -.262, .040), (.156, -.305, .006)]
        rings = [ellipse((0, yy + y0, chin + z), r, r * .75, 6, X, Y) for yy, z, r in path]
        f.s.loft(rings, lambda band, _s: tie if band == 6 else colour, lambda p, _i: blend(p.z, stops))
        if not hat:
            for pts in ([(.038, -.128, .278), (-.094, -.106, .248), (-.116, -.060, .200), (-.052, -.124, .238)],
                        [(.038, -.128, .278), (.096, -.104, .250), (.116, -.060, .206), (.074, -.116, .250)]):
                f.s.plate([(x, y + y0, chin + z) for x, y, z in pts], (0, .026, .004), colour, HEAD)

    return Piece(draw, (), "hair", 1)


def full_beard(colour, lips):
    """A beard of a few planes round the jaw, a moustache and sideburns; the mouth shows above it."""
    def draw(f, head):
        chin, y = head["chin"], head["y"]
        rows = [(-.052, .030, -.092, -.062), (-.010, .070, -.118, -.055), (.040, .100, -.112, -.012)]
        rings = []
        for dz, w, front, side_y in rows:
            outer = [(-w, side_y + .03), (-w * .86, side_y - .016), (-w * .45, front + .004), (0, front - .004), (w * .45, front + .004),
                     (w * .86, side_y - .016), (w, side_y + .03)]
            back = [(x * .7, side_y + .05) for x, _ in outer[::-1][1:-1]]
            rings.append([Vector((x, yy + y, chin + dz)) for x, yy in outer + back])
        f.s.loft(rings, colour, HEAD)
        for sgn in (1, -1):
            side = [(sgn * .064, -.090 + y, chin + .030), (sgn * .100, -.040 + y, chin + .042), (sgn * .108, -.018 + y, chin + .146),
                    (sgn * .094, -.050 + y, chin + .146)]
            f.s.plate(side, (-sgn * .022, .012, 0), colour, HEAD)
            tash = [(0, -.128 + y, chin + .092), (sgn * .052, -.112 + y, chin + .062), (sgn * .040, -.116 + y, chin + .050), (0, -.130 + y, chin + .070)]
            f.s.plate(tash, (0, .030, 0), colour, HEAD)
        mouth = [(-.019, -.124 + y, chin + .049), (.019, -.124 + y, chin + .049), (.016, -.121 + y, chin + .058), (-.016, -.121 + y, chin + .058)]
        f.s.plate(mouth, (0, .02, 0), lips, HEAD)

    return Piece(draw, (), "accessory", 2)
