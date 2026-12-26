"""Six other shapes of the Reptilian (GP_Reptilian_02 to _07), each the builder of reptilian_body.py with another Look: skull, horns, build, tail and
hide, and the parts listed here over the body. fresh_people.py casts them (names, heights, head sizes); docs/assets/briefs/reptilian.md has the sizes.

  shape    part                 size in rig units                         sits on
  heavy    broken spikes        0.09 to 0.13 long, 0.09 wide, 0.04 thick  the sides of the skull and the jaw's angle, swept back under the crown
           back plates          0.08 to 0.15 high, 0.10 wide              the trunk: every corner sunk in the skin and moving as the skin under it
           tail plates          one a ring, three rings                   the tail, corners sunk the same way
  slim     sawtooth crest       0.04 to 0.07 high, 14 mm thick            skull, neck and upper back, tooth to tooth on the middle line
  frilled  frill                0.53 wide, 7 ribs, membrane 6 mm thick    its root inside the back of the jaw and the neck; all of it on the Head bone
  elder    curled horns         0.40 along the curl, 0.09 to 0.014 thick  the back of the skull, round beside the jaw
           jowls and throat     a double fold 0.07 deep under the jaw                jaw and throat, weighted by height between head and neck
           old scars            8 mm grooves                              cut into the right cheek (one) and the chest (two)
  smooth   bare feet            0.24 long, no claws                       the foot bones, in the place of the clawed feet
"""

import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

import fresh_people as fp
import reptilian_body as rb
from fresh_mesh import blend

SINK = .012                                     # how deep a plate's corners go under the skin


# ---------------------------------------------------------------- armor that lies on the skin
def skin_under(body, tree, first, start, way):
    """Where a ray meets the faces made from `first` (the tree's), just under them, and the bones the skin moves with there."""
    hit, _normal, index, _far = tree.ray_cast(start, way)
    s = body.s
    face = s.faces[first + index]
    near = [1.0 / max((s.verts[i] - hit).length, .001) for i in face]
    weights = {}
    for i, share in zip(face, near):
        for bone, value in s.weights[i].items():
            weights[bone] = weights.get(bone, 0.0) + value / sum(s.weights[i].values()) * share / sum(near)
    return hit + way * SINK, weights


def plate(body, look, under, apex):
    """A pointed plate on four places of the skin, `under` [(point, weights)] from its top round, rising to `apex`; the two faces above are pale."""
    s = body.s
    s.part()
    ids = [s.vert(point, weights) for point, weights in under]
    middle = {}
    for _point, weights in under:
        for bone, value in weights.items():
            middle[bone] = middle.get(bone, 0.0) + value / len(under)
    top = s.vert(apex, middle)
    for k in range(4):
        s.face((ids[k], ids[(k + 1) % 4], top), look.coat.tip if k in (0, 3) else look.coat.horn)
    s.face(tuple(reversed(ids)), look.coat.horn)


def plates(rows):
    """Armor down the back: rows of (x, z, half width, half height, how far it stands), those off the middle on both sides."""
    def draw(body, look):
        first, end = body.trunk_span
        tree = BVHTree.FromPolygons(body.s.verts, body.s.faces[first:end])
        ahead = Vector((0.0, -1.0, 0.0))

        for x, z, w, h, rise in rows:
            for sgn in (1, -1) if x else (1,):
                ring = [(sgn * x, z + h), (sgn * x - w, z), (sgn * x, z - h), (sgn * x + w, z)]
                under = [skin_under(body, tree, first, Vector((px, 2.0, pz)), ahead) for px, pz in ring]
                back = skin_under(body, tree, first, Vector((sgn * x, 2.0, z)), ahead)[0].y + SINK
                plate(body, look, under, Vector((sgn * x, back + rise, z - h * .75)))
    return draw


def tail_plates(numbers):
    """Armor plates on top of the tail at these of its rings."""
    def draw(body, look):
        first, end = body.tail_span
        tree = BVHTree.FromPolygons(body.s.verts, body.s.faces[first:end])
        start = len(body.s.verts)
        for k in numbers:
            y, z, rx, rz = look.tail[k]
            out, along = Vector((0, .53, .85)), Vector((0, .85, -.53))
            top = Vector((0, y, z)) + out * rz
            ring = [top - along * rz * .9, top + Vector((-rx * .6, 0, 0)), top + along * rz * .9, top + Vector((rx * .6, 0, 0))]
            under = [skin_under(body, tree, first, p + out * .5, -out) for p in ring]
            plate(body, look, under, top + out * rz * .8 + along * rz * .5)
        rb.mark_tail(body, start)
    return draw


# ---------------------------------------------------------------- the crest
def fin(body, a, b, rise, colour, weights):
    """One tooth of a sawtooth crest from a to b (y, z on the middle line), its point `rise` (y, z) from b. Teeth meet edge to edge and never overlap."""
    body.s.plate([(.007, a[0], a[1]), (.007, b[0], b[1]), (.007, b[0] + rise[0], b[1] + rise[1])], (-.014, 0, 0), colour, weights)


def crest(body, look):
    """A low sawtooth crest from between the eyes, over the skull and down the neck to the shoulders."""
    head = [(y, half[0][1] + rb.DROP - .008) for y, half in look.skull[3:]]
    for number, (a, b) in enumerate(zip(head, head[1:])):
        fin(body, a, b, (.004, .034 + .012 * min(number, 3)), look.coat.extra, fp.HEAD)
    deep = look.neck[1]
    spine = [(y + ry * deep - .012, z) for y, z, _rx, ry in reversed(rb.NECK[1:4])]     # under the back of the skull, clear of its nod
    spine += [(back - .012, z) for z, _w, _front, back in (look.torso[4], look.torso[3], look.torso[2])]
    for number, (a, b) in enumerate(zip(spine, spine[1:])):
        fin(body, a, b, (.052 - .003 * number, 0.0), look.coat.extra, rb.spine_weights(min((a[1] + b[1]) / 2, 1.52)))     # with the neck, never the head


# ---------------------------------------------------------------- the frill
FRILL_Z = 1.715                                 # the frill's middle, level with the jaw's hinge
RIBS = 7


def frill_columns():
    """[(angle, how far out 0..1, how far back, is it a rib's edge)] round the frill from one side of the throat over the top to the other: each rib
    a narrow strip standing forward, the skin between two ribs sagging back and drawn in."""
    columns = []
    for k in range(RIBS):
        angle = -14 + k * 208 / (RIBS - 1)
        columns += [(angle - 2.4, 1.0, -.010, True), (angle + 2.4, 1.0, -.010, True)]
        if k < RIBS - 1:
            columns.append((angle + 104 / (RIBS - 1), .74, .016, False))
    return [(math.radians(a), out, back, rib) for a, out, back, rib in columns]


def frill():
    """A frill from the back of the jaw and the neck: ribs out to points and a thin skin between them, coloured on both sides, open under the chin."""
    def draw(body, look):
        coat, s = look.coat, body.s
        columns = frill_columns()
        n = len(columns)
        inner = [rb.low(.088 * math.cos(a), .052, FRILL_Z + .092 * math.sin(a)) for a, _o, _b, _r in columns]
        outer = [rb.low((.090 + .180 * out) * math.cos(a), .112 + back + .02 * math.sin(a), FRILL_Z + (.094 + .160 * out) * math.sin(a))
                 for a, out, back, _r in columns]
        thick = Vector((0, .006, 0))
        points = [*inner, *outer, *(p + thick for p in inner), *(p + thick for p in outer)]
        faces, colours, sector = [], [], 0
        for k in range(n - 1):
            a, b, c, d = k, k + 1, n + k + 1, n + k
            rib = columns[k][3] and columns[k + 1][3]
            sector += 1 if rib else 0
            web = coat.extra if sector % 2 else coat.extra2
            front, back = (coat.rib, coat.rib) if rib else (web, coat.under)
            faces += [(a, b, c, d), (d + 2 * n, c + 2 * n, b + 2 * n, a + 2 * n), (d, c, c + 2 * n, d + 2 * n), (b, a, a + 2 * n, b + 2 * n)]
            colours += [front, back, coat.rib, coat.rib]
        for a, d in ((0, n), (n - 1, 2 * n - 1)):
            faces.append((a, d, d + 2 * n, a + 2 * n))
            colours.append(coat.rib)
        first = len(s.faces)
        s.solid(points, faces, coat.rib, fp.HEAD)
        s.colours[first:] = colours
    return draw


# ---------------------------------------------------------------- age
def soft(body, points, faces, colour):
    """A loose fold of skin, each point going with the neck or the head by its height."""
    s = body.s
    s.part()
    ids = [s.vert(p, blend(p.z, rb.NECK_WEIGHTS)) for p in points]
    for face in faces:
        s.face([ids[i] for i in face], colour)


# the hanging throat of an old one from the chin back into the neck, two soft folds with a crease between: (y, top, bottom, half width)
THROAT = ((-.166, 1.660, 1.626, .040), (-.138, 1.662, 1.608, .052), (-.114, 1.660, 1.616, .046), (-.084, 1.658, 1.594, .060), (-.040, 1.654, 1.592, .060))
THROAT_ENDS = ((-.186, 1.649), (.004, 1.622))


def jowls(body, look):
    """An old one's throat in a double fold, and a heavy fold at each corner of the jaw."""
    coat = look.coat
    points = [rb.low(x, y, z) for y, top, bottom, w in THROAT for x, z in ((-w, top), (w, top), (w * .75, bottom), (-w * .75, bottom))]
    front, back = len(points), len(points) + 1
    points += [rb.low(0.0, y, z) for y, z in THROAT_ENDS]
    faces = [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(len(THROAT) - 1) for i in range(4)]
    end = 4 * (len(THROAT) - 1)
    faces += [f for i in range(4) for f in (((i + 1) % 4, i, front), (end + i, end + (i + 1) % 4, back))]
    soft(body, points, faces, coat.belly)
    for sgn in (1, -1):
        points = [rb.low(sgn * x, y, z) for x, y, z in ((.124, -.040, 1.670), (.120, .080, 1.698), (.140, .022, 1.636), (.070, .020, 1.660))]
        soft(body, points, [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], coat.flank)


def head_scars(body, look, first):
    """An old claw cut across the right cheek."""
    for lift in (.034,):
        line = [(-.188, 1.682 + lift), (-.112, 1.708 + lift), (-.110, 1.716 + lift), (-.186, 1.690 + lift)]
        body.s.inlay(first, [(y, z + rb.DROP) for y, z in line], look.coat.extra, axes=(1, 2), where=lambda c: c.x < -.02, groove=.006)


def body_scars(body, look):
    """Two old cuts across the chest."""
    first = body.trunk_span[0]
    for shift in (0.0, .056):
        line = [(-.140 + shift, 1.405), (-.030 + shift, 1.285), (-.019 + shift, 1.292), (-.129 + shift, 1.412)]
        body.s.inlay(first, line, look.coat.extra, where=lambda c: c.y < -.05 and abs(c.x) < .17 and 1.2 < c.z < 1.45, groove=.008)


def curl(centre, radius, spread, angles, thick):
    """A horn curling round `centre` (y, z) through `angles` (degrees, 90 is straight up) from `radius` to a little less, moving out from spread[0] to
    spread[1] beside the head and narrowing from thick[0] to thick[1]."""
    points, radii = [], []
    for k, angle in enumerate(angles):
        t = k / (len(angles) - 1)
        r = radius * (1.0 - .24 * t)
        points.append((spread[0] + (spread[1] - spread[0]) * t ** .8, centre[0] + r * math.cos(math.radians(angle)),
                       centre[1] + r * math.sin(math.radians(angle))))
        radii.append(thick[0] + (thick[1] - thick[0]) * t)
    return tuple(points), tuple(radii[:-1])


# ---------------------------------------------------------------- the one that passes for a person
def domed(skull):
    """No brow ridge, and the back of the head rounded off with two more rings."""
    rings = []
    for k, (y, half) in enumerate(skull):
        ring = list(half)
        if k >= rb.EYE_AT - 1:
            crown, eye = half[0][1], half[2]
            ring[1] = (eye[0] * .72, eye[1] + (crown - eye[1]) * .8 + .008)
        rings.append((y, ring))
    out = rings[:7]
    for (y0, a), (y1, b) in zip(rings[6:], rings[7:]):
        for t, full in ((1 / 3, 1.035), (2 / 3, 1.035)):
            swell = [((x0 + (x1 - x0) * t) * full, z0 + (z1 - z0) * t + (.005 if i < 3 else 0.0)) for i, ((x0, z0), (x1, z1)) in enumerate(zip(a, b))]
            out.append((y0 + (y1 - y0) * t, swell))
        out.append((y1, b))
    return tuple(out)


# y, half width, height, how far the sole is off the floor there: rounded at the heel and the toe, so that rolling over them does not dig in
SOLE = [(.078, .030, .062, .008), (.060, .040, .092, .003), (.045, .044, .100, .001), (.000, .045, .112, 0), (-.035, .049, .094, 0),
        (-.070, .054, .070, 0), (-.125, .058, .046, .003), (-.175, .050, .030, .006), (-.205, .028, .020, .010)]


def bare_foot(body, side, sgn, coat):
    """A long smooth foot with no claws: what goes into a shoe."""
    def bones(p, _i=0):
        return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

    rings = [[Vector((sgn * .098 + x, y, z)) for x, z in ((-w, low), (-w * .94, h * .55), (-w * .55, h * .92), (0, h), (w * .55, h * .92),
                                                          (w * .94, h * .55), (w, low))] for y, w, h, low in SOLE]
    body.s.loft(rings, coat.flank, bones)


# ---------------------------------------------------------------- the six
HEAVY = rb.Look(
    coat=rb.Coat(back="rust_dark", flank="fabric_brown", belly="tan", seam="teddy", band="hair_black", horn="wood_grey", tip="stucco",
                 iris="food_orange"),
    skull=rb.shaped(length=.72, width=1.16, muzzle=1.36, depth=1.12, jaw=.012),
    horns=((((.074, .030, 1.820), (.094, .112, 1.868)), ((.046, .024), (.030, .012))),
           (((.110, .046, 1.770), (.158, .138, 1.768)), ((.022, .040), (.010, .024))),
           rb.straight((.108, .040, 1.700), (.150, .108, 1.694), .030)),
    teeth=((.14, .024, False), (.36, .016, True), (.58, .022, False)),
    neck=(1.42, 1.26), torso=rb.girth(hips=1.10, waist=1.14, chest=1.16, depth=1.20, hump=.030), arms=1.28, legs=1.22,
    saddles=(), ridge=(), tail=rb.tail_shape(length=.84, thick=1.14, lift=.08), tail_blades=0,
    extras=(plates(((.136, 1.452, .050, .060, .095), (0, 1.450, .058, .075, .085), (.112, 1.420, .052, .064, .060), (0, 1.300, .056, .072, .080),
                    (.100, 1.270, .048, .060, .052), (0, 1.160, .046, .062, .066), (.080, 1.135, .036, .048, .040))), tail_plates((1, 2, 3))))

SLIM = rb.Look(
    coat=rb.Coat(back="fabric_mustard", flank="straw", belly="enamel_cream", seam="dough", band="wood_dark", horn="barn_red", claw="hair_black",
                 iris="cloth_red", extra="barn_red"),
    skull=rb.shaped(length=1.78, width=.70, muzzle=.70, depth=.74),
    horns=(), teeth=((.08, .016, False), (.20, .010, True), (.32, .018, False), (.46, .010, True), (.60, .014, False)),
    neck=(.74, .80), torso=rb.girth(hips=.84, waist=.76, chest=.82, depth=.80), arms=.74, legs=.76,
    saddles=((1.06, .060), (1.22, .085), (1.38, .105)), ridge=(), tail=rb.tail_shape(length=1.24, thick=.66), tail_blades=3,
    extras=(crest,))

FRILLED = rb.Look(
    coat=rb.Coat(back="bark", flank="brown_coat", belly="dough", seam="crust", band="hair_black", iris="paint_yellow", extra="food_orange",
                 extra2="cloth_red", rib="wood_dark", under="fabric_mustard"),
    skull=rb.shaped(length=.88, width=.94, depth=.94),
    horns=(rb.straight((.052, .030, 1.815), (.082, .100, 1.900), .018),),
    neck=(.82, .86), torso=rb.girth(hips=.95, waist=.88, chest=.92, depth=.94), arms=.88, legs=.92,
    ridge=((.172, 1.300, .044), (.128, 1.160, .036)), tail_blades=2,
    extras=(frill(),))

ELDER = rb.Look(
    coat=rb.Coat(back="wood_grey", flank="fur_grey", belly="hair_grey", seam="concrete", band="grey_suit", horn="horn_cream", ring="horn_cream",
                 tip="wood_dark", claw="dead_wood", iris="gold", extra="skin_pale"),
    skull=rb.shaped(length=1.06, width=1.04, depth=1.04, jaw=.006),
    horns=(curl((.085, 1.772), .084, (.070, .198), (148, 114, 80, 44, 6, -36, -80, -132), (.046, .008)),),
    teeth=((.12, .016, False), (.40, .020, False)),
    neck=(.84, .90), torso=rb.girth(hips=.92, waist=.86, chest=.94, depth=.96, hump=.065), arms=.84, legs=.86,
    saddles=(), ridge=((.240, 1.450, .056), (.214, 1.300, .050)), tail=rb.tail_shape(length=.92, thick=.84),
    tail_blades=0, head_marks=(head_scars,), extras=(jowls, body_scars))

SCOUT = rb.Look(
    coat=rb.Coat(back="plant_green", flank="corn_leaf", belly="lamp_shade", seam="corn_green", band="hair_black", horn="horn_cream", tip="rubber",
                 claw="rubber", iris="food_orange"),
    skull=rb.shaped(length=.66, width=1.02, depth=1.04, crown=.012),
    horns=(rb.straight((.056, .042, 1.826), (.098, .110, 1.902), .028),), eye=1.36,
    teeth=((.20, .012, False), (.50, .012, False)),
    neck=(.82, .86), torso=rb.girth(hips=.86, waist=.88, chest=.80, depth=.84), arms=.80, legs=.84,
    saddles=((1.10, .080), (1.34, .120)), ridge=((.150, 1.300, .034),), tail=rb.tail_shape(length=.66, thick=.80, curl=.22), tail_blades=2, tail_from=2, tail_blade=.64)

SMOOTH = rb.Look(
    coat=rb.Coat(back="navy", flank="fabric_blue", belly="siding_grey", seam="fabric_grey", band="book_blue", claw="rubber", iris="gold"),
    skull=domed(rb.shaped(length=.44, width=.90, muzzle=1.22, depth=.98, crown=.026)),
    horns=(), teeth=((.16, .010, False), (.30, .008, True), (.46, .010, False), (.62, .008, True)), eye=1.16,
    neck=(.78, .80), torso=rb.girth(hips=.98, waist=.92, chest=.90, depth=.84), arms=.82, legs=.92,
    saddles=(), ridge=(), tail=(), tail_blades=0, foot=bare_foot)

LOOKS = {"heavy": HEAVY, "slim": SLIM, "frilled": FRILLED, "elder": ELDER, "scout": SCOUT, "smooth": SMOOTH}
