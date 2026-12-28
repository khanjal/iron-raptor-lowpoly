"""What the other Nordics wear (nordic_people.py). Each outfit is one function of its colours that returns fn(figure): everything from the collar to the
soles, with the hands. The torso, arms and legs are one surface whose coats, cuffs and gathers are places where it stands further out, so nothing under
them can come through; what hangs from the waist is split, and each part goes with the leg it hangs over."""

import math

from mathutils import Vector

from fresh_mesh import blend, ellipse, leg_round
from fresh_people import TORSO_STOPS, X, Y
from kit_body import PELVIS
from kit_hands import hand
from kit_pieces import SIDES, SPINE, lip
from kit_wardrobe_bottoms import ankle_free, skirt_weights
from kit_wardrobe_footwear import low_boot

WRIST = .735


def table(value, rows):
    """A number read off rows [(at, number), ...]."""
    if value <= rows[0][0]:
        return rows[0][1]
    for (a, u), (b, v) in zip(rows, rows[1:]):
        if value <= b:
            return u + (v - u) * (value - a) / (b - a)
    return rows[-1][1]


UNDER_SUIT = .012          # how far what is worn under a gown stands off the leg


def front(m):
    return m.y < .0


def arms_of(f, body, ease, colour, stations=(.22, .28, .42, .47, .55, .66), end=WRIST):
    """Both arms out of the armholes of body, turned in at the wrist; ease and colour: fn(x)."""
    for side, sgn in SIDES:
        last, was = f.armhole(body, sgn), .15
        f.s.part()
        for x in [*stations, end]:
            ids = f._arm_verts(body, side, sgn, x, ease(x))
            f.band(last, ids, sgn, colour((was + x) / 2))
            last, was = ids, x
        f.band(last, f._arm_verts(body, side, sgn, end - .02, -.006), sgn, colour(end - .001))


def hands(f):
    for side, sgn in SIDES:
        hand(f, side, sgn, f.look.skin)


def body_suit(f, trunk, arm, leg, hem=.20, arms=None, legs=(.81, .575, .485, .38, .28), inside=True):
    """A seamless suit from the collar to the wrists and ankles: one surface, whose shells, cuffs and gathers are places where it stands further out.
    trunk: [(height, meters off the skin, swatch of the band above)] from the waist up; arm, leg: ([(place, meters), ...], fn(place) -> swatch). inside: the ankles end in boots."""
    rise = [(z, e) for z, e, _c in trunk]
    paints = [(z, c) for z, _e, c in trunk]
    body = f.upper([z for z, _e in rise], lambda z: table(z, rise), lambda z: next(c for low, c in reversed(paints) if z >= low - 1e-6))
    arms_of(f, body, lambda x: table(x, arm[0]), arm[1], **({"stations": arms} if arms else {}))
    hands(f)
    heights = [z for z in legs if z > hem + .03] + [hem]
    _ring, ends = f.breeches([(rise[0][0], rise[0][1]), (.98, rise[0][1])], [(z, table(z, leg[0])) for z in heights], leg[1])
    for (side, sgn), end in () if inside else zip(SIDES, ends):
        lip(f, end, (sgn * f.leg_x(), f.leg_at(hem)[0], hem), .014, (0, 0, .02), leg[1](hem), ankle_free(f, side))


def collar(f, colour, height=.030, flare=.004):
    """A close standing band round the neck."""
    r, y = f.neck_radius(), f.lean(1.53) + .004
    rings = [ellipse((0, y, z), r * 1.14 + e, r * 1.14 + e, 8, X, Y) for z, e in ((1.510, .008), (1.530 + height, .003 + flare), (1.522 + height, -.006))]
    f.s.loft(rings, colour, lambda p, _i: blend(p.z, [(1.52, SPINE), (1.62, "neck_01")]), caps=(False, False))


def belt(f, colour, low, high, ease, buckle=None, proud=.010):
    """A belt all round the waist, turned in at both edges. buckle: (its frame's swatch, its lens's), its face `proud` of the belt."""
    levels = [(low, ease - .014), (low, ease), (high, ease), (high, ease - .014)]
    first = len(f.s.faces)
    f.s.loft([f.torso_skin(z, e) for z, e in levels], colour, f.torso_weights, caps=(False, False))
    if not buckle:
        return
    s, hit, z = f.s, f.s.surface(first), (low + high) / 2
    tall, wide = (high - low) * .40, (high - low) * .50
    shape = [(-wide, 0), (-wide * .5, -tall), (wide * .5, -tall), (wide, 0), (wide * .5, tall), (-wide * .5, tall)]
    outer = [Vector((x, hit(x, z) - .006, z + v)) for x, v in shape]
    inner = [Vector((x * .62, hit(0, z) - proud, z + v * .62)) for x, v in shape]
    s.part()
    rows = [[s.vert(p, PELVIS) for p in ring] for ring in ([p + Vector((0, .016, 0)) for p in outer], outer, inner)]
    for a, b in ((0, 1), (1, 2)):
        for k in range(6):
            s.face((rows[a][k], rows[a][(k + 1) % 6], rows[b][(k + 1) % 6], rows[b][k]), buckle[0])
    s.face(rows[2], buckle[1])
    s.face(rows[0][::-1], buckle[0])


def boots(f, colour, sole, top, ease=.012, cuff=None, spread=1.0):
    """A long smooth boot in one line from the shin to the toe. cuff: a swatch for its upper edge."""
    for side, sgn in SIDES:
        cx = sgn * (f.leg_x() + .002)

        def bones(p, _i=0, side=side):
            return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

        k = f.foot
        rings = []
        for y, w, h, up in ((.082, .029, .070, .006), (.040, .041, .126, 0), (-.030, .043, .112, 0), (-.105, .048, .070, 0), (-.190, .030, .040, .008)):
            w *= spread
            half = [(-w * .86, 0), (-w * 1.06, .020), (-w * .80, h * .70 + .006), (0, h), (w * .80, h * .70 + .006), (w * 1.06, .020), (w * .86, 0)]
            shift = sgn * max(0.0, -y - .06) * .10
            rings.append([Vector((cx + shift + x * k, y * k + .004, z * k + up)) for x, z in half])
        rows = f.s.loft(rings, lambda _b, s_: sole if s_ in (0, 5, 6) else colour, bones, caps=(False, False))
        f.s.face(rows[0], colour)
        f.s.face(rows[-1][::-1], colour)
        low = [(.095, None), (.17, ease - .002), *([(.30, ease)] if top > .42 else []), (top - .03, ease + .004), (top, ease + .008)]
        shaft = [leg_ring(f, sgn, z, e) if e is not None else leg_round(sgn, abs(cx), .026, .042 * k * spread, .052 * k, z) for z, e in low]
        f.s.loft(shaft, lambda b, _s, band=len(low) - 2: cuff if cuff and b == band else colour, f.leg_weights(side), caps=(True, False))
        lip(f, shaft[-1], (sgn * f.leg_x(), f.leg_at(top)[0], top), .024, (0, 0, -.03), cuff or colour, f.leg_weights(side))


def leg_ring(f, sgn, z, ease):
    """The leg's ring with its corners where the trousers have theirs, so that one never pokes through the other."""
    y, rx, ry = f.leg_at(z)
    return leg_round(sgn, f.leg_x(), y, rx + ease, ry + ease, z)


def hang(p, share=1.0, above=0.0):
    """The weights of cloth hanging from the waist. Behind it folds a little lower than the hip does, so that a seat stays inside it; share: how much of the
    leg's way it goes, the hips keep the rest; above: cloth that ends over the knee does not bend with it."""
    back = max(0.0, min(1.0, p.y / .10)) * max(0.0, min(1.0, (p.z - .55) / .2))
    bones = skirt_weights(Vector((p.x, p.y, max(p.z, above) + .05 * back)))
    if share >= 1.0:
        return bones
    out = {bone: part * (share if bone.startswith(("thigh", "calf")) else 1.0) for bone, part in bones.items()}
    out[PELVIS] = out.get(PELVIS, 0.0) + 1.0 - sum(out.values())
    return out


def seat(f, start, colour):
    """Paint the seat of the trousers (faces from number start on) like the cloth that hangs over it."""
    s = f.s
    for i in range(start, len(s.faces)):
        middle = sum((s.verts[v] for v in s.faces[i]), Vector()) / len(s.faces[i])
        if middle.y > .012 and .70 < middle.z < 1.05 and abs(middle.x) < .30:
            s.colours[i] = colour


def to_thigh(weights, share):
    """That share of what a calf takes given to its thigh: behind the knee a long skirt that goes wholly with the shin folds up into the thigh."""
    out = dict(weights)
    for bone, part in weights.items():
        if bone.startswith("calf"):
            out[bone] -= part * share
            out["thigh" + bone[4:]] = out.get("thigh" + bone[4:], 0.0) + part * share
    return out


def walled(s, outer, inner, paint, lining, edges=()):
    """The two walls of a hanging piece, band by band from the top. paint(band, column): the outer wall's swatch; edges: (column, paint(band)) for each
    side where the walls are closed."""
    for b in range(len(outer) - 1):
        for k in range(len(outer[b]) - 1):
            s.face((outer[b][k], outer[b][k + 1], outer[b + 1][k + 1], outer[b + 1][k]), paint(b, k))
            s.face((inner[b][k], inner[b + 1][k], inner[b + 1][k + 1], inner[b][k + 1]), lining(b, k) if callable(lining) else lining)
        for k, side in edges:
            s.face((outer[b][k], outer[b + 1][k], inner[b + 1][k], inner[b][k]), side(b))


def rim(s, outer, inner, paint):
    """The strip that closes the two walls along one row."""
    for k in range(len(outer) - 1):
        s.face((outer[k], outer[k + 1], inner[k + 1], inner[k]), paint)


def ringed(f, rows, open_front=False, stand=0.0):
    """Say that what is drawn next, in rows (z, half width, ...), is a skirt that lies on a sleeper as lie_skirt.py lays one (kit_people.skirt_tags)."""
    legs = []
    for z, *_rest in rows:
        y, across, deep = f.leg_at(z)
        legs.append((f.leg_x(), y, (across + deep) / 2 + UNDER_SUIT + stand))           # stand: more for a coat, worn over more
    f.skirt = {"rows": [(z, wide, leg) for (z, wide, *_rest), leg in zip(rows, legs)], "tags": {}, "lift": .008, "open": open_front}


def ringed_row(f, sgn, row, columns, walls, joined=()):
    """Tag one row of a skirt's half with its place in lie_skirt.py's ring of fourteen: columns run 0..6 front to back on the left and 13..7 on the
    right. walls: its outer and inner vertices; joined: the places in it, the front's and back's middle, that go with both halves."""
    if not hasattr(f, "skirt"):
        return
    if len(columns) == 5:           # a panel with no points over the leg's shoulder: its own go to the ring's places so that none cuts through the leg
        columns = (0, 1, 2, 3, 6)
    for k, (column, outer, inner) in enumerate(zip(columns, *walls)):
        if k in joined:
            place = 13.5 if column == 0 else 6.5
        elif sgn > 0:
            place = column
        else:
            place = 13 - column
        f.skirt["tags"].update({outer: (row, place, 0.0), inner: (row, place, -.008)})


def _panel_rings(f, z, w, fore, back, gap):
    """The outer and the inner ring of one row of a panel, their front and back middles drawn apart by the gap."""
    ring = f.torso_ring(z, w, fore, back)
    thin = f.torso_ring(z, w - .010, fore + .010, back - .010)
    for i, apart in zip((0, 6), gap(z) if gap else (.004, .004)):
        for r in (ring, thin):
            near = r[1 if i == 0 else 5]
            r[i] = r[i].lerp(near, min(.9, apart / near.x))
    return ring, thin


def heeled(weights, z, top, most=.3):
    """A share of what the thighs lead given to the calves, growing downward from the height top: the end of loose cloth follows a heel that kicks back."""
    heel = most * max(0.0, min(1.0, (top - z) / .25))
    out = dict(weights)
    for bone, part in weights.items():
        if bone.startswith("thigh"):
            calf = "calf" + bone[5:]
            out[calf] = out.get(calf, 0.0) + part * heel
            out[bone] -= part * heel
    return out


def tailed(weights, p, share):
    """The back of a coat's tails (share 0: not tails, unchanged). At the waist that share stays on the hips, less and less of it downward: the thighs
    fold away from under the seat in a squat, and the tails must not go with them. Toward their ends they follow the leg, and the heel a little."""
    if not share or p.y <= 0:
        return weights
    hips = share * max(0.0, min(1.0, (p.z - .45) / .50)) * (1.0 - .4 * max(0.0, min(1.0, (.85 - p.z) / .30)))
    out = {bone: part * (1.0 - hips) for bone, part in weights.items()}
    out[PELVIS] = out.get(PELVIS, 0.0) + hips
    return heeled(out, p.z, .80, .2)       # more, and a sprint's kick throws the tails through the front of the thigh


def _panel_weights(sgn, z, pts, above, knee, hips):
    """Those of one row of a panel; see to_thigh for what is behind at the knee, tailed for the back of tails."""
    weights = [tailed(hang(Vector((sgn * max(.035, abs(p.x)), p.y, p.z)), above=above), p, hips) for p in pts]
    if not .4 < z < .7:
        return weights
    return [to_thigh(w, knee) if p.y >= 0 else w for p, w in zip(pts, weights)]


def _roomier(rings, room):
    """The back middle of one row's two rings drawn further back by room, the point beside it by half."""
    for ring in rings:
        ring[5] = ring[5] + Vector((0, room / 2, 0))
        ring[6] = ring[6] + Vector((0, room, 0))


def panel(f, sgn, rows, columns, colour, lining, border, gap=None, placket=False, above=0.0, knee=0.0, hips=0.0, faced=None):
    """One side of what hangs from the waist, two walls thick, going with that side's leg. rows: (z, half width, front y, back y) from the top down, and,
    where a heel needs room in a squat, how much further back the back's middle stands (see _roomier);
    above: see hang; knee: see to_thigh, for what is behind at the knee; columns: which of the seven points from the front's middle to the back's;
    gap: fn(z) -> (how far off the middle its front and its back edge hang); border: the swatch of the hem (the last row) and, with placket, of the
    front edge's own column; faced: from this column back the inner wall is painted as the outer one, for a tail that sitting presses flat: its two walls
    then lie in one plane, and the lining would show through."""
    s = f.s
    s.part()
    outer, inner = [], []
    for z, w, fore, back, *room in rows:
        rings = _panel_rings(f, z, w, fore, back, gap)
        if room:
            _roomier(rings, room[0])
        pts, back_pts = ([Vector((sgn * r[i].x, r[i].y, r[i].z)) for i in columns] for r in rings)
        weights = _panel_weights(sgn, z, pts, above, knee, hips)
        outer.append([s.vert(p, w_) for p, w_ in zip(pts, weights)])
        inner.append([s.vert(p, w_) for p, w_ in zip(back_pts, weights)])
    for row, numbers in enumerate(zip(outer, inner)):
        ringed_row(f, sgn, row, columns, numbers)
    hem = len(rows) - 2

    def side(b):
        return border if placket or b == hem else colour

    def paint(b, k):
        return border if b == hem or (placket and k == 0) else colour

    def inside(b, k):
        return lining if faced is None or k < faced else paint(b, k)

    walled(s, outer, inner, paint, inside, [(0, side), (len(columns) - 1, side)])
    rim(s, outer[0], inner[0], colour)
    rim(s, outer[-1], inner[-1], border)


def pauldron(f, sgn, span, ease, colour, rim, weights, arc=108):
    """A shell over the shoulder: part of the arm's own rings standing off it, so it turns with the arm and never sinks into it."""
    s = f.s
    s.part()
    turns = [math.radians(a) for a in (-arc, -arc * .5, 0, arc * .5, arc)]
    rows = []
    for x, off in zip((span[0], span[0] + (span[1] - span[0]) * .80, span[1]), ease):
        ry, up, _down = f.arm_section(x)
        rows.append([[s.vert((sgn * x, .067 + (ry + off + d) * math.sin(a), 1.441 + (up + off + d) * math.cos(a)), weights(x)) for a in turns]
                     for d in ((0.0,) if x == span[0] else (0.0, -.014))])          # both walls start in one edge
    for b, (one, two) in enumerate(zip(rows, rows[1:])):
        for k in range(len(turns) - 1):
            s.face((one[0][k], one[0][k + 1], two[0][k + 1], two[0][k]), rim if b else colour)
            s.face((one[-1][k], two[-1][k], two[-1][k + 1], one[-1][k + 1]), rim)
        for k in (0, len(turns) - 1):
            s.face(list(dict.fromkeys((one[0][k], two[0][k], two[-1][k], one[-1][k]))), rim)
    outer, inner = rows[-1]
    for k in range(len(turns) - 1):
        s.face((outer[k], outer[k + 1], inner[k + 1], inner[k]), rim)


# ==================================================================================================== the outfits
def _flight_suit(f, c):
    """The contact stories' own: no seam, no fastener, gathered at wrist and ankle like a ski suit, a hand-wide belt, a lit line under the yoke."""
    f.out = .014
    suit, yoke = c["suit"], c["yoke"]
    body_suit(f, [(1.05, .012, suit), (1.14, .012, suit), (1.23, .012, suit), (1.318, .012, c["line"]), (1.33, .012, yoke), (1.43, .012, yoke), (1.505, .012, yoke), (1.53, .008, yoke)],
              ([(0, .012), (.42, .014), (.55, .028), (.67, .046), (.70, .007), (WRIST, .007)], lambda x: yoke if x < .25 or x > .69 else suit),
              ([(.235, .010), (.28, .056), (.38, .046), (.53, .030), (.81, .018)], lambda _z: suit), hem=.235, arms=(.22, .28, .42, .47, .55, .67, .70), inside=False)
    collar(f, yoke, .034)
    belt(f, c["belt"], 1.000, 1.105, .020, (c["trim"], c["line"]))
    boots(f, c["boot"], c["sole"], .262)


def _high_uniform(f, c):
    """A speaker's: a stiff collar standing open round the head, a crossed front with one lit edge, tails cut away to the back, tall boots."""
    f.out = .020
    coat, trim = c["coat"], c["trim"]
    start = len(f.s.faces)
    body_suit(f, [(1.05, .014, coat), (1.14, .016, coat), (1.23, .016, coat), (1.33, .016, coat), (1.43, .016, coat), (1.505, .016, coat), (1.53, .010, coat)],
              ([(0, .016), (.42, .012), (.60, .012), (.606, .026), (WRIST, .034)], lambda x: trim if x > .603 else coat),
              ([(0, .010)], lambda _z: c["under"]), hem=.42, arms=(.22, .28, .42, .48, .60, .606))
    f.s.inlay(start, [(0, 1.05), (.050, 1.05), (.125, 1.40), (.050, 1.53), (0, 1.53)], trim, front)
    f.s.inlay(start, [(.050, 1.05), (.060, 1.05), (.136, 1.40), (.125, 1.40)], c["line"], front)
    f.s.inlay(start, [(.125, 1.40), (.136, 1.40), (.061, 1.53), (.050, 1.53)], c["line"], front)
    seat(f, start, coat)
    belt(f, trim, 1.030, 1.090, .024)
    hip, fore, back = f.torso_at(.94)
    waist = f.torso_at(1.05)
    rows = [(1.05, waist[0] + .018, waist[1] - .018, waist[2] + .018), (.94, hip + .054, fore - .030, back + .054), (.87, hip + .064, fore - .032, back + .068),
            (.80, hip + .074, fore - .034, back + .082), (.70, hip + .084, fore - .016, back + .104), (.59, hip + .094, fore + .004, back + .126),
            (.555, hip + .095, fore + .008, back + .132)]
    for _side, sgn in SIDES:
        panel(f, sgn, rows, (2, 3, 4, 5, 6), coat, c["lining"], trim, gap=lambda z: (.004, .004 + max(0, 1.0 - z) * .05), above=.62, hips=.7)
    boots(f, c["boot"], c["sole"], .47, cuff=trim)
    high_collar(f, c)


def high_collar(f, c):
    """Open in front, highest behind the ears, leaning out, its edge lit."""
    s, r, y = f.s, f.neck_radius(), f.lean(1.53) + .006
    s.part()
    ids = []
    for a, h in ((-140, .118), (-98, .122), (-58, .102), (-26, .040)):
        ids.append((a, h))
    ids = [*[(a, h) for a, h in ids[::-1]], (180, .112), *[(-a, h) for a, h in ids]]
    walls = []
    for a, h in ids:
        way = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        column = [Vector((0, y, 1.508 + h * t)) + way * (r * 1.25 + wide + (.014 * t if abs(a) >= 140 else 0)) for t, wide in ((0, .010), (.5, .026), (1, .048))]
        walls.append(([s.vert(p, SPINE) for p in column], [s.vert(p - way * .006, SPINE) for p in column]))
    for (o1, i1), (o2, i2) in zip(walls, walls[1:]):
        for b in range(2):
            s.face((o1[b], o2[b], o2[b + 1], o1[b + 1]), c["coat"])
            s.face((i1[b], i1[b + 1], i2[b + 1], i2[b]), c["lining"])
        s.face((o1[2], o2[2], i2[2], i1[2]), c["line"])
    for o, i in (walls[0], walls[-1]):
        for b in range(2):
            s.face((o[b], o[b + 1], i[b + 1], i[b]), c["line"])


def _wide_sleeves(f, body, c):
    """A wide sleeve, lined, and the tight one that comes out of it."""
    robe = c["robe"]
    wide = [(0, .008), (.28, .018), (.42, .028), (.60, .074)]
    for side, sgn in SIDES:
        last, was = f.armhole(body, sgn), .15
        for x in (.22, .28, .42, .565, .60):
            ids = f._arm_verts(body, side, sgn, x, table(x, wide))
            f.band(last, ids, sgn, c["trim"] if was > .56 else robe)
            last, was = ids, x
        f.band(last, f._arm_verts(body, side, sgn, .52, .006), sgn, c["lining"])
        f.s.part()
        last = f._arm_verts(body, side, sgn, .51, .006)
        for x, e in ((WRIST, .013), (WRIST - .02, -.006)):
            ids = f._arm_verts(body, side, sgn, x, e)
            f.band(last, ids, sgn, c["under"])
            last = ids


def _robe_ease(z):
    """How far the robe's body stands off at a height."""
    return next(ease for top, ease in ((1.25, .020), (1.40, .004), (1.45, -.004), (math.inf, -.012)) if z < top)


def _slit_robe(f, c):
    """An elder's: a robe open from the belt down in front and behind over close trousers, wide sleeves over tight ones, a pointed mantle."""
    f.out, f.skirted = .046, True
    robe, under = c["robe"], c["under"]
    body = f.upper([1.05, 1.19, 1.33, 1.43, 1.505], _robe_ease, robe)
    f.s.group = f.s.last
    _wide_sleeves(f, body, c)
    start = len(f.s.faces)
    f.breeches([(1.05, .006), (.98, .006)], [(z, .008) for z in (.81, .60, .49, .20)], lambda _z: under)
    seat(f, start, robe)
    hip, fore, back = f.torso_at(.94)
    waist = f.torso_at(1.05)
    rows = [(1.05, waist[0] + .022, waist[1] - .022, waist[2] + .022), (.94, hip + .040, fore - .046, back + .044), (.79, hip + .080, fore - .070, back + .074),
            (.56, hip + .118, fore - .072, back + .104), (.485, hip + .122, fore - .070, back + .108), (.27, hip + .130, fore - .082, back + .108), (.215, hip + .126, fore - .086, back + .112)]
    ringed(f, rows, open_front=True, stand=.012)
    for _side, sgn in SIDES:
        panel(f, sgn, rows, (0, 1, 3, 5, 6), robe, c["lining"], c["trim"], gap=lambda z: (.006 + max(0, 1.0 - z) * .095, .003 + max(0, .90 - z) * .012), placket=True, knee=.5)
    hands(f)
    belt(f, c["sash"], 1.025, 1.100, .028, (c["trim"], c["line"]))
    # the mantle: from the neck over the shoulders, a point down the chest and one down the back
    r, y = f.neck_radius() * 1.2, f.lean(1.53) + .004
    lows = (1.245, 1.335, 1.420, 1.442, 1.420, 1.335, 1.235)
    rows = []
    for t in (0.0, .42, 1.0):
        ring = []
        for k in range(12):
            z = 1.535 + (lows[min(k, 12 - k)] - 1.535) * t
            p = f.torso_skin(min(z, 1.505), .046 - .004 * t)[k]
            if min(k, 12 - k) in (2, 3, 4):
                p = p + Vector((math.copysign(.022 * t, p.x), 0, .022))
            if t == 0:
                way = Vector((p.x, p.y - y, 0)).normalized()
                p = Vector((way.x * r, y + way.y * r, 1.535))
            ring.append(p)
        rows.append(ring)
    rows.append([p + (Vector((0, .01, p.z)) - p) * .20 for p in rows[-1]])
    f.s.loft(rows, lambda b, _k: c["trim"] if b == 2 else c["mantle"], SPINE, caps=(False, False))
    collar(f, c["mantle"], .050, .010)
    boots(f, c["boot"], c["sole"], .215)


def _split_cloak(f, c):
    """A traveler's: a cowl round the shoulders and a cloak that is two tails behind the legs, over a fitted tunic."""
    f.out = .040
    suit, tunic, start = c["suit"], c["tunic"], len(f.s.faces)
    body_suit(f, [(1.05, .010, tunic), (1.19, .010, tunic), (1.33, .010, tunic), (1.43, .010, tunic), (1.505, -.012, tunic)],
              ([(0, .010), (.65, .010), (WRIST, .015)], lambda x: tunic if x < .25 else suit), ([(0, .009)], lambda _z: suit), hem=.35, legs=(.81, .575, .485), arms=(.22, .28, .42, .48))
    seat(f, start, tunic)
    hip, fore, back = f.torso_at(.94)
    waist = f.torso_at(1.05)
    skirt = [(1.05, waist[0] + .016, waist[1] - .016, waist[2] + .016), (.94, hip + .028, fore - .030, back + .024), (.80, hip + .040, fore - .044, back + .034), (.785, hip + .042, fore - .046, back + .035)]
    for _side, sgn in SIDES:
        panel(f, sgn, skirt, (0, 1, 2, 3, 4), tunic, suit, c["line"], above=.62, gap=lambda z: (.004 + max(0, 1.0 - z) * .24, .004))
    belt(f, c["belt"], 1.030, 1.080, .022, (c["belt"], c["line"]))
    boots(f, c["boot"], c["sole"], .40)
    loose(f, f.trails, cloak, c)
    r, y = f.neck_radius(), f.lean(1.5) + .004
    rings = []
    # (height, half width, depth in front, depth behind, how much lower its front falls)
    for z, wide, fore, back, dip in ((1.488, .130, .080, .080, 0), (1.478, .196, .106, .128, .060), (1.548, r * 1.95, r * 1.95, r * 1.7, .012), (1.520, r * 1.15, r * 1.15, r * 1.15, 0)):
        ring = ellipse((0, y, z), wide, 1.0, 8, X, Y)
        for p in ring:
            lean = p.y - y
            p.y = y + lean * (fore if lean < 0 else back)
            p.z += dip * min(0.0, lean) - (.012 if lean > .5 and z < 1.52 else 0)
        rings.append(ring)
    f.s.loft(rings, lambda b, _k: c["cloak"] if b < 2 else c["lining"], SPINE, caps=(False, False))


def loose(f, note, draw, *args):
    """Draw loose cloth and note its vertices in `note` (f.trails, or f.hems for a long skirt): sitting, they lie on the seat or hang clear of it
    (gp_seat._trailing)."""
    first = len(f.s.verts)
    draw(f, *args)
    note.update(range(first, len(f.s.verts)))


def draped(sgn, p, share, above=0.0):
    """Those of cloth that falls from the shoulders: the back's down to the waist, below it a share of that side's leg."""
    if p.z > 1.0:
        return blend(p.z, TORSO_STOPS)
    return hang(Vector((sgn * max(.04, abs(p.x)) if p.x else 0.0, .12, p.z)), share, above)


def _cloak_weights(sgn, p):
    """The end of the cloak moves as the row above it does: led on its own, it bends out flat in a crouch and shows as slivers to the sides."""
    held = Vector((p.x, p.y, max(p.z, .69)))
    return heeled(draped(sgn, held, .65, .64), held.z, .82)


def cloak(f, c):
    """Two tails from the shoulders to above the knee; each goes half of its leg's way, so that it stays behind the leg in the run and round the seat in a crouch."""
    s = f.s
    rows = [(1.485, .150, .024, .010), (1.41, .196, .040, .034), (1.02, .198, .066, .054), (.86, .212, .100, .040), (.69, .232, .128, .024), (.62, .240, .136, .014)]
    for _side, sgn in SIDES:
        s.part()
        walls = ([], [])
        for z, wide, off, wrap in rows:
            level = f.torso_at(max(z, .94))[2] + off
            gap = .003 + max(0.0, 1.06 - z) * .09
            line = [(gap, level + .004), (gap + (wide - gap) * .36, level + .020), (gap + (wide - gap) * .72, level - .006), (wide, level - .030 - wrap * .8)]
            tail = .020 if z < .65 else 0.0                          # the hem falls to a slight point on the outside
            pts = [Vector((sgn * x, y, z - tail * k / 3)) for k, (x, y) in enumerate(line)]
            for wall, shift in zip(walls, (0.0, -.009)):
                wall.append([s.vert(p + Vector((0, shift, 0)), _cloak_weights(sgn, p)) for p in pts])
        outer, inner = walls
        hem = len(rows) - 2

        def paint(b, _k=0, hem=hem):
            return c["trim"] if b == hem else c["cloak"]

        walled(s, outer, inner, paint, c["lining"], [(0, paint), (3, paint)])
        rim(s, outer[-1], inner[-1], c["trim"])


def _light_armor(f, c):
    """A guard's: smooth shells over a dark suit, on the chest, shoulders, forearms, hips and shins, a lit bar bent across the breast."""
    f.out = .036
    suit, shell, trim = c["suit"], c["shell"], c["trim"]
    start = len(f.s.faces)
    body_suit(f, [(1.05, .008, suit), (1.150, .008, trim), (1.155, .024, shell), (1.33, .032, shell), (1.43, .030, shell), (1.490, .026, trim), (1.505, .010, suit), (1.53, .008, suit)],
              ([(0, .010), (.50, .008), (.525, .028), (.693, .018), (.70, .007), (WRIST, .007)], lambda x: shell if 0.50 < x < .692 else suit),
              ([(.155, .008), (.160, .017), (.30, .020), (.485, .026), (.490, .008), (.81, .009)], lambda z: shell if .16 <= z < .487 else suit), hem=.150,
              arms=(.22, .28, .42, .47, .525, .693), legs=(.81, .575, .490, .485, .33))
    for sgn in (1, -1):
        f.s.inlay(start, [(0, 1.262), (sgn * .105, 1.318), (sgn * .105, 1.330), (0, 1.276)], c["line"], front)
        f.s.inlay(start, [(sgn * .105, 1.318), (sgn * .150, 1.300), (sgn * .150, 1.312), (sgn * .105, 1.330)], c["line"], front)
    collar(f, suit, .030)
    belt(f, trim, 1.030, 1.095, .020, (shell, c["line"]), proud=.008)
    hip, fore, back = f.torso_at(.94)
    waist = f.torso_at(1.045)
    rows = [(1.045, waist[0] + .018, waist[1] - .018, waist[2] + .018), (.93, hip + .034, fore - .030, back + .030), (.79, hip + .050, fore - .034, back + .036), (.770, hip + .046, fore - .030, back + .034)]
    for side, sgn in SIDES:
        pauldron(f, sgn, (.160, .345), (.034, .076, .068), shell, trim, lambda x, side=side: f.arm_weight(side, x))
        panel(f, sgn, rows, (2, 3, 4), shell, suit, trim)
    boots(f, c["boot"], c["sole"], .19, ease=.010, spread=1.10)


def _fluted_ring(sgn, row, columns):
    """The outer and the inner points of one row of a gown's half."""
    z, wide, fore, back, fold = row
    ring, thin = [], []
    for k in range(columns):
        a = math.pi * k / (columns - 1)
        ridge = fold if k % 2 else -fold * .6
        side = 0.0 if k in (0, columns - 1) else max(math.sin(a) * (wide + ridge), .002)
        depth = -math.cos(a)
        y = depth * ((fore if depth < 0 else back) + ridge * abs(depth))
        ring.append(Vector((sgn * side, y + .004, z)))
        thin.append(Vector((sgn * max(side - .008, .002) if side else 0.0, y * .94 + .004, z)))
    return ring, thin


def _handed(weights, take, give, share):
    """That share of what the bones named `take`... have, given to the `give`... of the same leg."""
    out = dict(weights)
    for bone, part in weights.items():
        if bone.startswith(take):
            other = give + bone[len(take):]
            out[other] = out.get(other, 0.0) + part * share
            out[bone] -= part * share
    return out


def _gown_weights(p):
    """What hangs from the waist, for a gown to the ankles: in a run the knee drives forward through the front unless that goes mostly with the thigh there,
    and the heel kicks up through the back unless that follows the shin a little. The hem stays with the shin: led by the thigh it stands out sitting
    like an awning."""
    weights = hang(Vector((math.copysign(max(.035, abs(p.x)), p.x) if p.x else 0.0, p.y, p.z)))
    if p.y < 0:
        knee = max(0.0, min(1.0, (.75 - p.z) / .10)) * max(0.0, min(1.0, (p.z - .19) / .20))
        return _handed(weights, "calf", "thigh", .8 * knee)
    return _handed(weights, "thigh", "calf", .25 * max(0.0, min(1.0, (.75 - p.z) / .30)))


def fluted(f, sgn, c, rows, columns=7):
    """One half of a gown's skirt, from the middle of the front round to the middle of the back, falling in folds that deepen downwards.
    rows: (z, half width, depth in front, depth behind, depth of the folds). The two halves meet in the middle, and what is there goes with both
    legs alike, so that no seam opens."""
    s = f.s
    s.part()
    outer, inner = [], []
    for row in rows:
        ring, thin = _fluted_ring(sgn, row, columns)
        weights = [_gown_weights(Vector((sgn * abs(p.x), p.y, p.z))) for p in ring]
        outer.append([s.vert(p, w) for p, w in zip(ring, weights)])
        inner.append([s.vert(p, w) for p, w in zip(thin, weights)])
    hem = len(rows) - 2

    def paint(b, k):
        if b == hem:
            return c["trim"]
        return c["robe"] if k % 2 else c["fold"]

    walled(s, outer, inner, paint, c["lining"])
    rim(s, outer[0], inner[0], c["trim"])
    rim(s, outer[-1], inner[-1], c["trim"])
    for row, numbers in enumerate(zip(outer, inner)):
        ringed_row(f, sgn, row, range(columns), numbers, joined=(0, columns - 1))

def _drape_level(f, z, off):
    """How far back the drape hangs at a height. off None: on the straight from 1.37 to .96, so that no face there is longer than the hair over it can
    follow when the back bends."""
    if off is not None:
        return f.torso_at(max(z, .94))[2] + off
    top, foot = f.torso_at(1.37)[2] + .042, f.torso_at(.96)[2] + .083
    return top + (foot - top) * (1.37 - z) / (1.37 - .96)


def drape(f, c):
    """One full length of cloth from the shoulders down the back to the calves, in three folds."""
    s = f.s
    # (height, half width, how far behind the back, how deep its folds)
    rows = [(1.487, .158, -.0035, .000), (1.37, .208, .042, .000), (1.28, .188, None, .000), (1.19, .190, None, .000), (1.09, .195, None, .000),
            (.96, .208, .083, .000), (.74, .232, .092, .026), (.56, .248, .100, .034)]
    hem = len(rows) - 2

    def paint(b, k):
        if b == hem:
            return c["trim"]
        return c["robe"] if k % 2 else c["fold"]

    for _side, sgn in SIDES:
        s.part()
        walls = ([], [])
        for z, wide, off, fold in rows:
            level = _drape_level(f, z, off)
            line = [(.000, level + fold), (wide * .25, level - fold * .4), (wide * .50, level + fold), (wide * .75, level - fold * .6), (wide, level - .045 - fold)]
            pts = [Vector((sgn * x, y, z)) for x, y in line]
            for wall, shift in zip(walls, (0.0, -.008)):
                wall.append([s.vert(p + Vector((0, shift, 0)), draped(sgn, p, .55)) for p in pts])
        outer, inner = walls
        walled(s, outer, inner, paint, c["lining"], [(4, lambda _b: c["trim"])])
        rim(s, outer[-1], inner[-1], c["trim"])


def _gown(f, c):
    """The Robed One: a long gown in deep folds from a high girdle, a broad gold collar, close sleeves with a flared fall, and a drape down the back."""
    f.out, f.skirted = .030, True
    robe, trim = c["robe"], c["trim"]
    start = len(f.s.faces)
    body = f.upper([1.07, 1.175, 1.215, 1.33, 1.43, 1.505, 1.53], lambda z: table(z, [(1.07, .014), (1.215, .010), (1.33, .008), (1.53, .006)]),
                   lambda z: trim if 1.175 < z < 1.215 else robe)
    f.s.inlay(start, [(-.140, 1.53), (0, 1.335), (.140, 1.53)], trim, front)
    f.s.inlay(start, [(-.085, 1.53), (0, 1.415), (.085, 1.53)], c["line"], front)
    arms_of(f, body, lambda x: table(x, [(0, .008), (.42, .010), (.55, .026), (.705, .048), (WRIST, .050)]), lambda x: trim if x > .70 else robe,
            stations=(.22, .28, .42, .55, .70))
    hands(f)
    start = len(f.s.faces)
    f.breeches([(1.07, .006), (.98, .006)], [(z, .004) for z in (.81, .485, .10)], lambda _z: c["under"])
    seat(f, start, robe)                                             # what comes through the gown, sitting, is its own colour
    rows = [(1.185, .130, .122, .100, .000), (1.04, .176, .152, .128, .005), (.93, .196, .156, .150, .010), (.70, .210, .168, .192, .017),
            (.46, .224, .198, .204, .022), (.21, .250, .220, .222, .028)]
    ringed(f, rows)
    for _side, sgn in SIDES:
        loose(f, f.hems, fluted, sgn, c, rows)
    for side, sgn in SIDES:
        low_boot(f, side, sgn, (sgn * (f.leg_x() + .004), .80), (c["boot"], c["sole"]))
    collar(f, trim, .034, .008)
    loose(f, f.trails, drape, c)


def half_cape(f, c):
    """Over the left shoulder alone and down behind that side to the thigh."""
    s = f.s
    s.part()
    rows = [(1.492, .140, .020), (1.43, .232, .042), (1.20, .190, .066), (.92, .212, .100), (.68, .235, .122)]
    walls = ([], [])
    for z, wide, off in rows:
        level = f.torso_at(max(z, .94))[2] + off
        pts = [Vector((x, y, z)) for x, y in ((.030, level), (.030 + (wide - .030) * .50, level + .018), (wide, level - .060))]
        for wall, shift in zip(walls, (0.0, -.009)):
            wall.append([s.vert(p + Vector((0, shift, 0)), blend(p.z, TORSO_STOPS) if p.z > 1.0 else hang(Vector((max(.04, p.x), .12, p.z)), .5, .64)) for p in pts])
    outer, inner = walls
    for b in range(len(rows) - 1):
        paint = c["trim"] if b == len(rows) - 2 else c["cape"]
        for k in range(2):
            s.face((outer[b][k], outer[b][k + 1], outer[b + 1][k + 1], outer[b + 1][k]), paint)
            s.face((inner[b][k], inner[b + 1][k], inner[b + 1][k + 1], inner[b][k + 1]), c["lining"])
        for k in (0, 2):
            s.face((outer[b][k], outer[b + 1][k], inner[b + 1][k], inner[b][k]), paint)
    for k in range(2):
        s.face((outer[-1][k], outer[-1][k + 1], inner[-1][k + 1], inner[-1][k]), c["trim"])


def _captain(f, c):
    """A close blue suit with squared shoulders, a sash from shoulder to hip with its end hanging, flared cuffs and tall boots."""
    f.out = .016
    suit, panel_, sash, trim = c["suit"], c["panel"], c["sash"], c["trim"]
    start = len(f.s.faces)
    body_suit(f, [(1.05, .008, suit), (1.14, .010, suit), (1.23, .010, suit), (1.33, .012, suit), (1.43, .012, suit), (1.505, .012, suit), (1.53, .008, suit)],
              ([(0, .012), (.42, .008), (.595, .008), (.60, .028), (.695, .016), (.70, .007), (WRIST, .007)], lambda x: trim if .597 < x < .695 else suit),
              ([(0, .008)], lambda _z: suit), hem=.42, arms=(.22, .28, .42, .47, .55, .595, .60, .695, .70))
    for sgn in (1, -1):
        f.s.inlay(start, [(sgn * .196, 1.43), (sgn * .150, 1.385), (sgn * .072, 1.07), (sgn * .23, 1.07), (sgn * .23, 1.40)], panel_,
                  lambda m: abs(m.x) < .215 and 1.06 < m.z < 1.45)
    f.s.inlay(start, [(-.175, 1.505), (-.105, 1.53), (.120, 1.075), (.050, 1.05)], sash, front)
    seat(f, start, suit)
    belt(f, sash, 1.025, 1.095, .022, (trim, c["line"]), proud=.008)
    s = f.s                                                          # the sash's end, down over the left hip
    s.part()
    ends = [(1.04, .060, .100, -.104), (.90, .068, .116, -.104), (.74, .072, .128, -.102)]     # clear of the trousers' front
    walls = []
    for z, a, b, y in ends:
        pts = [Vector((a, y, z)), Vector((b, y + .008, z - (.035 if z < .8 else 0)))]
        down = min(1.0, max(0.0, (1.04 - z) / .28))                  # by rows: the end goes with the thigh, the middle half, or a crouch folds it up
        weights = [{"thigh_l": down, PELVIS: 1.0 - down} if down else hang(p) for p in pts]
        walls.append([[s.vert(p + Vector((0, d, 0)), w) for p, w in zip(pts, weights)] for d in (0.0, .006)])
    for (one, two) in zip(walls, walls[1:]):
        s.face((one[0][0], one[0][1], two[0][1], two[0][0]), sash)
        s.face((one[1][0], two[1][0], two[1][1], one[1][1]), sash)
        for k in (0, 1):
            s.face((one[0][k], two[0][k], two[1][k], one[1][k]), trim)
    s.face((walls[-1][0][0], walls[-1][0][1], walls[-1][1][1], walls[-1][1][0]), trim)
    pauldron(f, -1, (.150, .285), (.022, .058, .040), suit, trim, lambda x: f.arm_weight("r", x), arc=96)
    loose(f, f.trails, half_cape, c)
    boots(f, c["boot"], c["sole"], .47, cuff=trim)
    collar(f, trim, .040, .006)


def wrist_device(f, c):
    """A small flat instrument on the left wrist, its face lit."""
    _ry, up, _down = f.arm_section(.67)
    top = 1.441 + up + .010
    s = f.s
    s.part()
    six = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 60)]
    weights = f.arm_weight("l", .67)
    rows = [[s.vert((.665 + x * r, .067 + y * r * .9, z), weights) for x, y in six] for r, z in ((.038, top - .012), (.036, top + .008), (.022, top + .011))]
    for a, b in ((0, 1), (1, 2)):
        for k in range(6):
            s.face((rows[a][k], rows[a][(k + 1) % 6], rows[b][(k + 1) % 6], rows[b][k]), c["device"])
    s.face(rows[2], c["line"])


def _coat_split(z):
    """How far off the middle the Healer's coat stands at the back: closed over the hips, split from the thighs down."""
    return .003 if z > .80 else .035 + (.90 - z) * .03


def _long_coat(f, c):
    """A healer's: a long coat to the shins, open over a close suit, split behind, with the instrument at the wrist."""
    f.out = .024
    coat, trim, suit = c["coat"], c["trim"], c["suit"]
    start = len(f.s.faces)
    body_suit(f, [(1.05, .014, coat), (1.14, .016, coat), (1.23, .016, coat), (1.33, .016, coat), (1.43, .016, coat), (1.505, .014, coat), (1.53, .010, coat)],
              ([(0, .016), (.42, .012), (.55, .016), (.648, .024), (.65, .006), (WRIST, .006)], lambda x: coat if x < .649 else suit),
              ([(0, .008)], lambda _z: suit), hem=.10, arms=(.22, .28, .42, .55, .648, .65), legs=(.81, .575, .485))
    f.s.inlay(start, [(-.036, 1.05), (.036, 1.05), (.066, 1.53), (-.066, 1.53)], suit, front)
    for sgn in (1, -1):
        f.s.inlay(start, [(sgn * .036, 1.05), (sgn * .052, 1.05), (sgn * .092, 1.53), (sgn * .066, 1.53)], trim, front)
        f.s.inlay(start, [(sgn * .050, 1.33), (sgn * .130, 1.45), (sgn * .085, 1.53), (sgn * .070, 1.46)], trim, front)       # the lapels
    seat(f, start, coat)                                             # what presses through the coat, sitting, is its own colour
    hip, fore, back = f.torso_at(.94)
    waist = f.torso_at(1.05)
    # cut as the Elder's robe is, which goes through a squat without lumps: broad faces, long at the back, and room there for a heel
    rows = [(1.05, waist[0] + .018, waist[1] - .018, waist[2] + .018), (.94, hip + .044, fore - .046, back + .044),
            (.79, hip + .062, fore - .074, back + .074, .050), (.56, hip + .082, fore - .050, back + .104, .040), (.485, hip + .088, fore - .056, back + .108),
            (.27, hip + .100, fore - .042, back + .108), (.215, hip + .102, fore - .042, back + .112)]
    first = len(f.s.verts)
    ringed(f, rows, open_front=True, stand=.005)
    for _side, sgn in SIDES:
        panel(f, sgn, rows, (0, 1, 2, 3, 5, 6), coat, c["lining"], trim, gap=lambda z: (.026 + max(0, 1.0 - z) * .13, _coat_split(z)), placket=True, knee=.8, faced=3)
    f.hems.update(range(first, len(f.s.verts)))                                # a long skirt, sitting: it lies on the seat, and stands between calves and chair
    collar(f, coat, .030, .012)
    for side, sgn in SIDES:
        low_boot(f, side, sgn, (sgn * (f.leg_x() + .004), .82), (c["boot"], c["sole"]))
    wrist_device(f, c)


def _outfit(draw):
    return lambda **colours: (lambda f: draw(f, colours))


flight_suit, high_uniform, slit_robe = _outfit(_flight_suit), _outfit(_high_uniform), _outfit(_slit_robe)
split_cloak, light_armor, gown = _outfit(_split_cloak), _outfit(_light_armor), _outfit(_gown)
captain, long_coat = _outfit(_captain), _outfit(_long_coat)
