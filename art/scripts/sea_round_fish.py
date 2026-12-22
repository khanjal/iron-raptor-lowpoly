"""The round fish: the fancy goldfish and the pufferfish, resting and puffed up. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import acos, cos, pi, radians, sin

import sea_fish as fish
import sea_rig
import sea_shapes as S

# ----------------------------------------------------------------------------------------------------------------------
# Fancy goldfish
# ----------------------------------------------------------------------------------------------------------------------
GOLD_L = 0.15
GOLD = [(0, .012, -.030, .019), (.012, .046, -.060, .043), (.04, .085, -.085, .064), (.10, .140, -.125, .092), (.20, .198, -.170, .112), (.32, .214, -.200, .118),
        (.44, .192, -.190, .100), (.54, .134, -.140, .070), (.62, .078, -.082, .042), (.69, .052, -.052, .024), (.73, .018, -.018, .0015)]
TAIL_SPREAD = 25                     # of each half of the double tail from the midline
BLOTCHES = ((.17, 42, .34), (.28, 78, .28), (.37, 30, .36), (.46, 62, .30), (.54, 95, .26))     # (s, degrees from the top, half size)
RIMS = (S.ORANGE, "egg_white")


def _gold_coat(_s, band):
    if band >= 5:
        return S.CREAM
    if band >= 2:
        return S.ORANGE
    return "orange_cat"


def _blotches(sea, n=14):
    """Spots on the left flank and on the very faces that mirror them (face j of a ring mirrors face n - 2 - j)."""
    body = sea.shell(S.BODY)
    for s, degrees, size in BLOTCHES:
        ring, j = divmod(fish._face_at(sea, s, degrees, 1), n)
        for face in (j, (n - 2 - j) % n):
            S.spot(body, ring * n + face, "basket_orange", (size * 1.25, size * 1.1))


def _lobe(sea, side, name):
    """One half of the double tail: a membrane standing TAIL_SPREAD degrees off the midline, the two drooping apart. Its edge is (how far back, height)."""
    out, back = sin(radians(TAIL_SPREAD)), cos(radians(TAIL_SPREAD))
    base = [sea.pt(side * x, s, z) for x, s, z in ((.0015, .665, .035), (.004, .67, .015), (.006, .67, -.010), (.004, .665, -.030),
                                                   (.0015, .66, -.042))]
    edge = [sea.pt(side * (.004 + d * out), .665 + d * back, z) for d, z in ((.235, .165), (.370, .095), (.280, -.030), (.368, -.165),
                                                                             (.235, -.232))]
    return S.fan(name, base, edge, .006 * sea.length, RIMS, (back, -side * out, 0), rim=.64)


def _goldfish_fins(sea, spine, table):
    fish._median(sea, spine, table, "dorsal", ((.22, .25, .030), (.28, .34, .135), (.36, .45, .150), (.44, .53, .118), (.52, .60, .072),
                                               (.57, .635, .030)), RIMS, rim=.6)
    fish._median(sea, spine, table, "anal", ((.52, .55, .020), (.56, .62, .085), (.61, .68, .060), (.63, .68, .010)), RIMS, up=-1, rim=.6)
    for side, tag in ((1, "L"), (-1, "R")):
        lobe = _lobe(sea, side, f"tail_{tag}")
        root, tip = sea.pt(side * .004, .67, -.004), sea.pt(side * .128, .97, -.035)
        points = [root.lerp(tip, i / 2) for i in range(3)]
        sea.add(lobe, sea_rig.limb(sea, f"Tail_{tag}", points, spine.bone_at(.70), spine.skin))
    roots = ((.205, -.060), (.212, -.078), (.220, -.096), (.224, -.108))
    reach = ((.075, .006), (.125, -.028), (.105, -.070), (.050, -.064))
    pelvic = (.33, ((.050, .050, .075), (.045, .105, .078), (.020, .110, .042)), RIMS, .6)
    fish._pairs(sea, spine, table, fish.side_fin(sea, "pectoral", roots, reach, 40, RIMS, rim=.6), pelvic, (.10, .215, -.085), (.17, .31, -.12))


def _flowing(spine, amp, flap, rate):
    """A fancy goldfish: a short wave in the body and the two tail lobes streaming after it."""
    def pose(p, t):
        sea_rig.wave(p, t, spine, "x", sea_rig.envelope(amp * spine.sea.length), .8)
        for s, tag in ((1, "L"), (-1, "R")):
            for i, late in enumerate((1.0, 2.2)):
                p.turn(f"Tail_{tag}{i}", (0, 0, 1), 9 * sin(2 * pi * t - late) + s * 4 * sin(2 * pi * t - late - 1.0))
            p.turn(f"Pectoral_{tag}0", (0, 0, 1), -s * flap * sin(2 * pi * rate * t + .5))
            p.turn(f"Pectoral_{tag}1", (0, 0, 1), -s * flap * .7 * sin(2 * pi * rate * t - .6))
            p.turn(f"Pelvic_{tag}", (0, 1, 0), s * flap * .3 * cos(2 * pi * t + s))
    return pose


def goldfish(ident):
    sea = S.Sea(ident, GOLD_L)
    table = S.stations(GOLD, 2.0)
    spine = fish._spine_for(sea, table, [0, .30, .42, .52, .60, .67])
    sea.add(S.body(sea, S.refine(table, [.015, .07, .15, .26, .38, .50]), _gold_coat, 14), spine.skin)
    _blotches(sea)
    head = sea_rig.rigid(spine.names[0])
    fish._mouth(sea, ((.008, -.012), (.030, -.026), (.055, -.030)), .010, S.DARK)
    S.eyes(sea, S.BODY, .115, .036, .035, "egg_white", S.BLACK, head)
    _goldfish_fins(sea, spine, table)
    sea.clips = [("Swim", _flowing(spine, .06, 16, 2), 36, sea_rig.FPS), ("Idle", _flowing(spine, .02, 26, 2), 60, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Pufferfish
# ----------------------------------------------------------------------------------------------------------------------
PUFF_L = 0.25
BACK, BLOT = "straw", "brown_coat"
PUFFER = [(0, .016, -.036, .019), (.012, .060, -.064, .058), (.035, .090, -.086, .088), (.10, .126, -.114, .112), (.22, .156, -.136, .132), (.36, .152, -.138, .124),
          (.50, .118, -.110, .092), (.64, .070, -.066, .050), (.74, .040, -.038, .026), (.83, .034, -.032, .012), (.87, .012, -.012, .0015)]
# inset blotches: (s, degrees from the top, half size)
PUFF_SPOTS = ((.13, 25, .30), (.23, 55, .34), (.29, 15, .28), (.37, 45, .36), (.45, 20, .30), (.51, 65, .30), (.59, 30, .28), (.20, 85, .26),
              (.44, 82, .28), (.68, 55, .26))
BALL_AT, BALL_R = .42, .365          # the puffed body: centre along and radius
SPINE_ROWS, SPINES_A_ROW = 10, 6     # on each half
EYE_CLEAR = .085                     # no spine stands nearer an eye's middle than this share of the length


def _puffer_coat(_s, band):
    if band >= 5:
        return S.PORCELAIN
    return BACK


def _puffer_spots(sea):
    body = sea.shell(S.BODY)
    for side in (1, -1):
        for s, degrees, size in PUFF_SPOTS:
            face = fish._face_at(sea, s, degrees, side)
            if len(body.faces[face]) == 4:
                S.spot(body, face, BLOT, (size, size * .9))


def _plate(sea, name, rows, colour, head):
    stations = [S.Station(*row, p=2.6) for row in rows]
    sea.add(S.body(sea, stations, lambda s, band: colour, 10, name=name, on=S.BODY), head)


def _beak(sea, front, head):
    """The parrot-like beak: an upper and a lower tooth plate standing out of the blunt snout with the mouth between them."""
    for name, z, tall in (("beak_up", -.003, .013), ("beak_low", -.029, .011)):
        rows = [(front + .020, z + tall, z - tall, .028), (front - .004, z + tall * .85, z - tall * .85, .024),
                (front - .010, z + tall * .5, z - tall * .5, .016)]
        _plate(sea, name, rows, S.IVORY, head)
    _plate(sea, "mouth", [(front + .012, -.0135, -.0185, .026), (front - .003, -.0138, -.0182, .022)], S.DARK, head)


def _puffer_fins(sea, spine, table, at, tips=S.BROWN):
    """The little fins: dorsal and anal far back, a fan tail, rounded pectorals. at = (dorsal s, tail root s, pectoral s, pectoral half width)."""
    back, root, side, wide = at
    fins = (S.GOLD, tips)
    for name, up, spec in (("dorsal", 1, ((0, .02, .012), (.02, .06, .055), (.06, .11, .050), (.085, .12, .008))),
                           ("anal", -1, ((0, .02, .012), (.02, .06, .050), (.06, .10, .045), (.085, .11, .008)))):
        fish._median(sea, spine, table, name, tuple((back + a, back + b, h) for a, b, h in spec), fins, up=up)
    fish._tail(sea, spine, root, ((root + .11, .052), (1.0, .070), (1.0, .026), (1.0, -.026), (1.0, -.070), (root + .11, -.052)), fins)
    roots = ((side, .010), (side + .008, -.008), (side + .014, -.028), (side + .018, -.040))
    reach = ((.070, .040), (.105, .010), (.100, -.030), (.062, -.046))
    fin = fish.side_fin(sea, "pectoral", roots, reach, 40, fins)
    S.pair(sea, fin, lambda tag: fish.fin_skin(sea, spine, f"Pectoral_{tag}", tag, (wide, side + .01, -.012), (wide + .07, side + .10, -.02), 2))


def _puffer_swim(spine, amp, flap):
    """A puffer rows itself along with its small fins; the stiff body hardly bends."""
    def pose(p, t):
        sea_rig.wave(p, t, spine, "x", sea_rig.envelope(amp * spine.sea.length), .5)
        p.move(sea_rig.BODY_BONE, (0, 0, .006 * spine.sea.length * sin(2 * pi * t)))
        for s, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Pectoral_{tag}0", (0, 0, 1), -s * flap * sin(6 * pi * t + .5))
            p.turn(f"Pectoral_{tag}1", (0, 0, 1), -s * flap * .7 * sin(6 * pi * t - .6))
    return pose


def _puffer_clips(sea, spine, amp):
    sea.clips = [("Swim", _puffer_swim(spine, amp, 28), 36, sea_rig.FPS), ("Idle", _puffer_swim(spine, amp * .3, 20), 60, sea_rig.FPS)]
    return sea


def pufferfish(ident):
    sea = S.Sea(ident, PUFF_L)
    table = S.stations(PUFFER, 2.6)
    spine = fish._spine_for(sea, table, [0, .40, .56, .68, .76, .83])
    sea.add(S.body(sea, S.refine(table, [.015, .065, .16, .29, .43, .57]), _puffer_coat, 14), spine.skin)
    _puffer_spots(sea)
    head = sea_rig.rigid(spine.names[0])
    _beak(sea, 0, head)
    S.eyes(sea, S.BODY, .135, .060, .036, S.GOLD, S.BLACK, head)
    _puffer_fins(sea, spine, table, (.585, .815, .29, .10))
    return _puffer_clips(sea, spine, .06)


def _ball_table():
    """A ball with a short stalk to the tail."""
    rows = []
    for k in range(13):
        a = pi * (k + .35) / 13.7
        s = BALL_AT - BALL_R * cos(a)
        r = BALL_R * sin(a)
        rows.append((s, r * .98, -r * .98, r * .95))
    rows += [(.80, .050, -.046, .030), (.85, .034, -.032, .012), (.885, .012, -.012, .0015)]
    return S.stations(rows, 2.0)


def _spine_places():
    """Where the spines stand: rings round the ball in regular offset rows, as (latitude from the ball's middle, degrees from the top) on the left
    half; a negative latitude is towards the head."""
    out = []
    for i in range(SPINE_ROWS):
        lat = -58 + 114 * i / (SPINE_ROWS - 1)
        shift = .75 if i % 2 else .25
        out.extend((lat, 180 * (j + shift) / SPINES_A_ROW) for j in range(SPINES_A_ROW))
    return out


def _cone(name, point, normal, length, radius):
    """A three-sided spine standing on the skin, its root sunk."""
    side = normal.orthogonal().normalized()
    other = normal.cross(side)
    root = point - normal * (length * .2)
    base = [root + (side * cos(2 * pi * k / 3) + other * sin(2 * pi * k / 3)) * radius for k in range(3)]
    apex = point + normal * length
    faces = [(S.CREAM, base)] + [(S.CREAM, [base[i], base[(i + 1) % 3], apex]) for i in range(3)]
    return S.make_shell(name, faces, S.TOOTH, S.BODY)


def _clear(s, degrees):
    """Keep the eyes, the mouth, the paired fins and the back fins free of spines."""
    face = s < .15 and 25 < degrees < 130
    paired = .30 < s < .48 and 70 < degrees < 120
    midline = s > .58 and (degrees < 20 or degrees > 160)
    return not (face or paired or midline)


def _held(weights):
    """A skin that gives every vertex the same weights: a stiff part moves with its root."""
    return lambda co: dict(weights)


def _by_an_eye(sea, point):
    """Whether a spine standing here would reach into an eye."""
    for name in ("eye_L", "eye_R"):
        verts = sea.shell(name).verts
        middle = sum(verts, S.V()) / len(verts)
        side = point if point.x * middle.x > 0 else S.V((-point.x, point.y, point.z))
        if (side - middle).length < EYE_CLEAR * sea.length:
            return True
    return False


def _spines(sea, spine):
    """Every spine points straight out from the middle of the ball."""
    body = sea.shell(S.BODY)
    centre = sea.pt(0, BALL_AT, 0)
    number = 0
    for lat, degrees in _spine_places():
        a, turn = degrees * pi / 180, lat * pi / 180
        if not _clear(BALL_AT + BALL_R * sin(turn), degrees):
            continue
        aim = S.V((sin(a) * cos(turn), sin(turn), cos(a) * cos(turn)))
        found = S.hit(body, centre + aim * sea.length, -aim)
        if _by_an_eye(sea, found[0]):
            continue
        cone = _cone(f"spine{number}", found[0], aim, .050 * sea.length, .012 * sea.length)
        number += 1
        skin = _held(spine.skin(found[0]))
        sea.add(cone, skin)
        sea.add(S.mirrored(cone, f"{cone.name}_R"), skin)


def puffed(ident):
    sea = S.Sea(ident, PUFF_L)
    table = _ball_table()
    spine = fish._spine_for(sea, table, [0, .62, .72, .80, .85])
    sea.add(S.body(sea, table, _puffer_coat, 16), spine.skin)
    front = table[0].s
    _puffer_spots(sea)
    head = sea_rig.rigid(spine.names[0])
    _beak(sea, front, head)
    lat = acos((BALL_AT - .17) / BALL_R)
    S.eyes(sea, S.BODY, .17, .5 * BALL_R * sin(lat), .040, S.GOLD, S.BLACK, head)
    _spines(sea, spine)
    _puffer_fins(sea, spine, table, (.70, .84, .40, BALL_R * .93), BLOT)          # the tips go with the spots: five sections are the most a model has
    return _puffer_clips(sea, spine, .03)
