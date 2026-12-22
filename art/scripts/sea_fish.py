"""The small fish: yellow perch, brown trout, ocellaris clownfish and blue tang. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, radians, sin

import sea_rig
import sea_shapes as S

PERCH_L = 0.25
PERCH_N = 12
PERCH = [(0, .006, -.020, .008), (.03, .026, -.032, .025), (.08, .060, -.062, .040), (.15, .104, -.086, .052), (.24, .146, -.102, .062),
         (.30, .162, -.108, .065), (.36, .158, -.112, .065), (.45, .136, -.110, .062), (.56, .102, -.094, .053), (.66, .072, -.070, .040),
         (.75, .046, -.045, .026), (.82, .036, -.034, .015), (.86, .030, -.029, .007), (.89, .012, -.012, .0015)]
BARS = [(.235, .272), (.315, .352), (.395, .430), (.475, .507), (.555, .583), (.640, .666), (.730, .755)]
GILL = (.198, .213)
CORNER = .062                        # where the mouth ends
NARROW = .009                        # how far each edge of a bar closes in towards the belly


def _inside(s, spans):
    return any(a < s < b for a, b in spans)


def _coat(s, band):
    if band >= 5:
        return S.CREAM
    if _inside(s, BARS) and band <= 3:
        return S.DARK
    if band <= 1:
        return S.OLIVE
    if GILL[0] < s < GILL[1] and band >= 2:
        return S.GOLD
    return S.YELLOW


def _lean(s, z):
    """Each bar's edges close in towards the belly."""
    depth = min(1.0, max(0.0, (.11 - z) / .14))
    for a, b in BARS:
        if abs(s - a) < .002:
            return NARROW * depth
        if abs(s - b) < .002:
            return -NARROW * depth
    return 0.0


def _mouth_z(s):
    return -.010 - .18 * s


def _head_coat(s, band):
    if s < CORNER and band >= 4:
        return S.DARK
    return _coat(s, band)


def _body(sea):
    table = S.stations(PERCH, 1.8)
    cuts = [c for bar in BARS for c in bar] + list(GILL) + [.012, .045, CORNER, .075]
    full = S.refine(table, cuts)
    for st in full:
        if st.s <= CORNER:
            st.bot = _mouth_z(st.s)
            st.axis = max(st.axis, st.bot + .006)
            st.low = 3.0
    sea.add(S.body(sea, full, _head_coat, PERCH_N, _lean))
    jaw = []
    for s, w in ((.004, .010), (.022, .021), (.044, .029), (.066, .029), (.082, .016)):
        bot = S.at(table, s).bot - (.002 if s < .06 else -.012)
        jaw.append(S.Station(s, _mouth_z(s) + .003 - (.006 if s > .075 else 0), bot, w, p=2.0))
    sea.add(S.body(sea, jaw, lambda s, band: S.DARK if band <= 1 and s < CORNER else S.CREAM, 10, name=S.JAW, kind=S.JAW, on=S.BODY, cap=S.CREAM))


def _top(table, s):
    return S.at(table, s).top


def _midline(sea, spine, name, spec, colours, thick=.007, rim=.62):
    """A fin on the midline: spec is [(base s, base z, edge s, edge z)]."""
    base = [sea.pt(0, a, b) for a, b, _, _ in spec]
    edge = [sea.pt(0, c, d) for _, _, c, d in spec]
    sea.add(S.fan(name, base, edge, thick * sea.length, colours, S.X, rim), spine.skin)


def _spiny(sea, table):
    spec = []
    for i in range(13):
        s = .275 + .235 * i / 12
        high = .102 - .068 * (i / 12) ** 1.3 - (.030 if i % 2 else 0.0)
        spec.append((s, S.at(table, s).top - .014, s + .022 + (0 if i % 2 else .012), _top(table, s + .02) + high))
    spec.insert(0, (.258, S.at(table, .258).top - .02, .27, S.at(table, .27).top + .012))
    spec.append((.53, S.at(table, .53).top - .014, .545, S.at(table, .545).top + .004))
    return spec


def _median_fins(sea, spine):
    table = S.stations(PERCH, 1.8)
    _midline(sea, spine, "dorsal_spiny", _spiny(sea, table), (S.OLIVE, S.DARK))
    soft = [(s, S.at(table, s).top - .014, e, S.at(table, min(e, .8)).top + h)
            for s, e, h in ((.555, .575, .030), (.59, .625, .066), (.63, .675, .062), (.68, .725, .046), (.715, .752, .024))]
    _midline(sea, spine, "dorsal_soft", soft, (S.OLIVE, S.LEAF_DARK))
    anal = [(s, S.at(table, s).bot + .014, e, S.at(table, min(e, .8)).bot - h)
            for s, e, h in ((.60, .615, .030), (.63, .665, .056), (.66, .71, .048), (.70, .745, .022), (.725, .758, .008))]
    _midline(sea, spine, "anal", anal, (S.ORANGE, S.ORANGE))
    edge = [(.915, .066), (.955, .086), (1.0, .096), (.975, .052), (.948, .0), (.975, -.050), (1.0, -.090), (.955, -.082), (.915, -.060)]
    base_z = [.026, .022, .017, .009, 0, -.009, -.017, -.022, -.026]
    tail = [(.828, z, s, ez) for z, (s, ez) in zip(base_z, edge)]
    _midline(sea, spine, "tail", tail, (S.OLIVE, S.LEAF_DARK))


def _pelvic(sea):
    out, down = sin(radians(18)), cos(radians(18))
    table = S.stations(PERCH, 1.8)
    base = [sea.pt(x, s, S.at(table, s).bot + .016) for x, s in ((.010, .252), (.018, .29), (.018, .34))]
    root = base[1]
    reach = [(.095, .050), (.105, .100), (.050, .108)]
    edge = [root + S.V((out * far * .75, back, -down * far * .72)) * sea.length for far, back in reach]
    return S.fan("pelvic", base, edge, .007 * sea.length, (S.ORANGE, S.ORANGE), (down, -.1, out))


def side_fin(sea, name, roots, reach, angle, colours, thick=.006, rim=.62):
    """A paired fin standing out from the side: roots [(s, z)] on the skin, reach [(how far, rise)] from each, held `angle` degrees out."""
    body = sea.shell(S.BODY)
    base = []
    for s, z in roots:
        point, _, _ = S.hit(body, sea.pt(1, s, z), -S.X)
        base.append(point - S.X * (.006 * sea.length))
    out, back = sin(radians(angle)), cos(radians(angle))
    edge = [root + S.V((out * far, back * far, rise)) * sea.length for root, (far, rise) in zip(base, reach)]
    return S.fan(name, base, edge, thick * sea.length, colours, (back, -out, 0), rim)


def _pectoral(sea):
    roots = ((.232, -.012), (.238, -.031), (.245, -.052), (.247, -.058))
    reach = ((.066, .024), (.100, -.002), (.102, -.030), (.070, -.044))
    return side_fin(sea, "pectoral", roots, reach, 30, (S.GOLD, S.ORANGE))


def _swim(spine, amp, fan_deg, rate, waves):
    def pose(p, t):
        sea_rig.wave(p, t, spine, "x", sea_rig.envelope(amp * spine.sea.length), waves)
        for s, tag in ((1, "L"), (-1, "R")):
            flap = sin(2 * pi * rate * t + (0.5 if s > 0 else 1.4))
            p.turn(f"Pectoral_{tag}0", (0, 0, 1), -s * fan_deg * flap)
            p.turn(f"Pectoral_{tag}1", (0, 0, 1), -s * fan_deg * 0.7 * sin(2 * pi * rate * t - 0.6))
            p.turn(f"Pelvic_{tag}", (0, 1, 0), s * fan_deg * 0.3 * cos(2 * pi * t + s))
    return pose


def perch(ident):
    sea = S.Sea(ident, PERCH_L)
    table = S.stations(PERCH, 1.8)
    spine = sea_rig.Spine(sea, [0, .24, .40, .54, .66, .76, .86], lambda s: (S.at(table, min(s, .86)).top + S.at(table, min(s, .86)).bot) / 2)
    _body(sea)
    for name in (S.BODY, S.JAW):
        sea.shell(name).skin = spine.skin if name == S.BODY else sea_rig.rigid(spine.names[0])
    S.eyes(sea, S.BODY, .086, .016, .028, S.GOLD, S.BLACK, sea_rig.rigid(spine.names[0]))
    _median_fins(sea, spine)
    S.pair(sea, _pectoral(sea), lambda tag: fin_skin(sea, spine, f"Pectoral_{tag}", tag, (.038, .238, -.031), (.11, .33, -.05), 2))
    S.pair(sea, _pelvic(sea), lambda tag: fin_skin(sea, spine, f"Pelvic_{tag}", tag, (.018, .29, -.102), (.040, .39, -.160), 1))
    sea.clips = [("Swim", _swim(spine, .09, 8, 1, .9), 24, sea_rig.FPS), ("Idle", _swim(spine, .025, 22, 2, .8), 48, sea_rig.FPS)]
    return sea


def fin_skin(sea, spine, name, tag, root, tip, bones):
    side = 1 if tag == "L" else -1
    a, b = (sea.pt(side * x, s, z) for x, s, z in (root, tip))
    points = [a.lerp(b, i / bones) for i in range(bones + 1)]
    return sea_rig.limb(sea, name, points, spine.bone_at(root[1]), spine.skin)


# ----------------------------------------------------------------------------------------------------------------------
# Shared by the other fish: fins from short tables
# ----------------------------------------------------------------------------------------------------------------------
def _median(sea, spine, table, name, spec, colours, up=1, **kw):
    """A fin on the back (up 1) or belly (-1) from [(base s, edge s, height)], its base sunk in the body."""
    rows = []
    for s, e, h in spec:
        a, b = S.at(table, s), S.at(table, min(e, table[-4].s))
        rows.append((s, (a.top if up > 0 else a.bot) - up * .014, e, (b.top if up > 0 else b.bot) + up * h))
    _midline(sea, spine, name, rows, colours, **kw)


def _tail(sea, spine, root, edge, colours, rim=.62):
    """A tail fan: edge [(s, z)] from the upper tip round to the lower; its base lies on the line s = root, a share of the first tip's height."""
    high, last = edge[0][1] * .45, len(edge) - 1
    rows = [(root, high * (1 - 2 * i / last), s, z) for i, (s, z) in enumerate(edge)]
    _midline(sea, spine, "tail", rows, colours, rim=rim)


def _spine_for(sea, table, ss):
    end = table[-3].s
    return sea_rig.Spine(sea, ss, lambda s: (S.at(table, min(s, end)).top + S.at(table, min(s, end)).bot) / 2)


def _low_fin(sea, spine, table, name, s, reach, colours, rim=.62):
    """The pelvic pair: three roots under the belly from s on, reach [(out, back, down)]."""
    base = [sea.pt(x, a, S.at(table, a).bot + .016) for x, a in ((.008, s), (.016, s + .035), (.014, s + .065))]
    edge = [base[1] + S.V((x, y, -z)) * sea.length for x, y, z in reach]
    return S.fan(name, base, edge, .007 * sea.length, colours, (.9, -.1, .4), rim)


def _pairs(sea, spine, table, pectoral, pelvic, root, tip):
    """Both paired fins with their bones; root and tip are the pectoral's (x, s, z)."""
    S.pair(sea, pectoral, lambda tag: fin_skin(sea, spine, f"Pectoral_{tag}", tag, root, tip, 2))
    s = pelvic[0]
    low = S.at(table, s + .04).bot
    fin = _low_fin(sea, spine, table, "pelvic", s, *pelvic[1:])
    S.pair(sea, fin, lambda tag: fin_skin(sea, spine, f"Pelvic_{tag}", tag, (.016, s + .035, low + .006), (.035, s + .12, low - .045), 1))


def _mouth(sea, path, width, skin, colour):
    """A mouth line in the surface along [(s, z)], both sides."""
    line = S.strip("mouth_L", (sea.shell(S.BODY),), [(sea.pt(0, s, z).y, sea.pt(0, s, z).z) for s, z in path], width * sea.length, colour)
    sea.add(line, skin)
    sea.add(S.mirrored(line, "mouth_R"), skin)


def _face_at(sea, s, degrees, side):
    """The body's face at s, `degrees` round from the top on one side (+1 left)."""
    a = radians(degrees)
    out = S.V((side * sin(a), 0, cos(a)))
    return S.hit(sea.shell(S.BODY), sea.pt(0, s, 0) + out * sea.length, -out)[2]


def _fish_clips(sea, spine, amp, fan_deg, idle_deg):
    sea.clips = [("Swim", _swim(spine, amp, fan_deg, 1, .9), 24, sea_rig.FPS), ("Idle", _swim(spine, .025, idle_deg, 2, .8), 48, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Brown trout
# ----------------------------------------------------------------------------------------------------------------------
TROUT_L = 0.40
TROUT = [(0, .017, -.025, .016), (.03, .035, -.039, .029), (.08, .048, -.048, .040), (.15, .066, -.062, .050), (.24, .082, -.076, .056),
         (.36, .092, -.086, .058), (.48, .088, -.084, .055), (.60, .072, -.070, .045), (.70, .054, -.052, .033), (.79, .040, -.040, .021),
         (.85, .040, -.040, .012), (.875, .022, -.022, .005), (.89, .008, -.008, .0015)]
TROUT_BANDS = ("dark_brown", S.BROWN, S.GOLD, S.GOLD, "tan", S.CREAM, S.CREAM)
# (s, degrees from the top, half length, half height, centre along, centre up), the last four as shares of the face
BLACK_SPOTS = ((.19, 55, .30, .24, .4, .6), (.28, 32, .26, .26, .5, .5), (.33, 62, .22, .22, .6, .4), (.40, 38, .34, .28, .4, .5),
               (.45, 64, .26, .22, .5, .6), (.52, 34, .24, .24, .5, .5), (.57, 58, .34, .28, .5, .4), (.64, 36, .26, .26, .4, .5),
               (.69, 62, .24, .22, .6, .6), (.76, 40, .28, .24, .5, .5))
RED_SPOTS = ((.26, 92, .34, .30), (.38, 86, .26, .24), (.50, 94, .36, .30), (.62, 88, .28, .26), (.73, 92, .30, .28))


def _trout_spots(sea):
    body = sea.shell(S.BODY)
    for side in (1, -1):
        for s, deg, ru, rv, cu, cv in BLACK_SPOTS:
            S.spot(body, _face_at(sea, s, deg, side), S.BLACK, (ru, rv), at_=(cu, cv))
        for s, deg, ru, rv in RED_SPOTS:
            index = _face_at(sea, s, deg, side)
            S.spot(body, index, S.PORCELAIN, (ru, rv))
            S.inset(body, index, .62, "cloth_red")


def trout(ident):
    sea = S.Sea(ident, TROUT_L)
    table = S.stations(TROUT, 2.0)
    spine = _spine_for(sea, table, [0, .24, .40, .54, .66, .76, .85])
    full = S.refine(table, [.012, .12, .19, .30, .42, .54, .66, .76])
    sea.add(S.body(sea, full, lambda s, band: TROUT_BANDS[band], 12), spine.skin)
    _trout_spots(sea)
    head = sea_rig.rigid(spine.names[0])
    _mouth(sea, ((.004, -.008), (.035, -.015), (.07, -.019), (.108, -.024)), .007, head, S.DARK)
    S.eyes(sea, S.BODY, .075, .016, .017, S.GOLD, S.BLACK, head)
    fins = (S.BROWN, S.DARK)
    _median(sea, spine, table, "dorsal", ((.40, .415, .030), (.43, .47, .066), (.47, .51, .058), (.50, .535, .040), (.53, .555, .008)), fins)
    _median(sea, spine, table, "adipose", ((.675, .69, .008), (.69, .715, .028), (.71, .74, .022), (.73, .745, .004)), fins, thick=.016)
    _median(sea, spine, table, "anal", ((.655, .665, .02), (.68, .715, .056), (.71, .75, .040), (.74, .77, .008)), ("tan", S.DARK), up=-1)
    _tail(sea, spine, .835, ((.91, .046), (.955, .066), (1.0, .085), (.983, .046), (.975, 0), (.983, -.046), (1.0, -.085), (.955, -.066),
                             (.91, -.046)), fins)
    roots = ((.212, -.030), (.218, -.043), (.224, -.056), (.228, -.062))
    reach = ((.075, -.004), (.115, -.026), (.102, -.047), (.062, -.048))
    pelvic = (.49, ((.040, .045, .045), (.042, .090, .048), (.022, .095, .030)), ("tan", S.DARK))
    _pairs(sea, spine, table, side_fin(sea, "pectoral", roots, reach, 30, ("tan", S.DARK)), pelvic, (.045, .22, -.043), (.085, .32, -.08))
    return _fish_clips(sea, spine, .09, 8, 22)


# ----------------------------------------------------------------------------------------------------------------------
# Ocellaris clownfish
# ----------------------------------------------------------------------------------------------------------------------
CLOWN_L = 0.10
CLOWN = [(0, .026, -.028, .022), (.03, .056, -.050, .039), (.08, .090, -.075, .058), (.15, .135, -.110, .078), (.24, .172, -.140, .090),
         (.35, .195, -.165, .095), (.46, .195, -.172, .090), (.57, .172, -.158, .076), (.67, .130, -.125, .056), (.75, .095, -.092, .036),
         (.81, .080, -.076, .022), (.85, .078, -.074, .010), (.87, .048, -.046, .004), (.885, .018, -.018, .0015)]
EDGE_LINE = .014
WHITE_BANDS = ((.172, .25), (.442, .55), (.772, .822))


def _clown_coat(s, band):
    if _inside(s, WHITE_BANDS):
        return S.IVORY
    if any(_inside(s, ((a - EDGE_LINE, a), (b, b + EDGE_LINE))) for a, b in WHITE_BANDS):
        return S.BLACK
    return S.ORANGE


def _clown_lean(s, z):
    """The middle band's front edge bulges forward at mid height."""
    front = WHITE_BANDS[1][0]
    if min(abs(s - front), abs(s - front + EDGE_LINE)) < .002:
        return -.055 * max(0.0, 1 - (z / .11) ** 2)
    return 0.0


def clownfish(ident):
    sea = S.Sea(ident, CLOWN_L)
    table = S.stations(CLOWN, 2.0)
    spine = _spine_for(sea, table, [0, .28, .44, .58, .68, .76, .84])
    cuts = [c for a, b in WHITE_BANDS for c in (a - EDGE_LINE, a, b, b + EDGE_LINE)]
    sea.add(S.body(sea, S.refine(table, cuts + [.015]), _clown_coat, 12, _clown_lean), spine.skin)
    head = sea_rig.rigid(spine.names[0])
    _mouth(sea, ((.006, -.006), (.030, -.017), (.060, -.024)), .012, head, S.BLACK)
    S.eyes(sea, S.BODY, .11, .040, .038, "orange_cat", S.BLACK, head)
    fins = (S.ORANGE, S.BLACK)
    _median(sea, spine, table, "dorsal", ((.24, .25, .025), (.30, .315, .082), (.37, .395, .082), (.45, .465, .052), (.52, .545, .078),
                                          (.60, .655, .090), (.65, .72, .068), (.70, .745, .012)), fins, rim=.76)
    _median(sea, spine, table, "anal", ((.57, .575, .02), (.61, .645, .070), (.65, .70, .076), (.69, .745, .050), (.72, .755, .01)), fins,
            up=-1, rim=.76)
    _tail(sea, spine, .815, ((.875, .080), (.925, .112), (.970, .108), (.994, .062), (1.0, 0), (.994, -.062), (.970, -.108), (.925, -.112),
                             (.875, -.080)), fins, rim=.76)
    roots = ((.262, .004), (.270, -.012), (.278, -.028), (.284, -.046), (.288, -.060), (.290, -.070))
    reach = ((.075, .060), (.150, .048), (.180, .006), (.170, -.040), (.120, -.072), (.050, -.060))
    pelvic = (.31, ((.030, .040, .095), (.035, .095, .100), (.020, .120, .062)), fins, .72)
    _pairs(sea, spine, table, side_fin(sea, "pectoral", roots, reach, 36, fins, rim=.76), pelvic, (.09, .28, -.028), (.17, .40, -.04))
    return _fish_clips(sea, spine, .07, 25, 25)


# ----------------------------------------------------------------------------------------------------------------------
# Blue tang (palette surgeonfish)
# ----------------------------------------------------------------------------------------------------------------------
TANG_L = 0.25
FLAT = .966                          # cos 15 degrees: the edges of the flat face on top and underneath, where the fins stand
YELLOW_TAIL = "banana_yellow"
TANG = [(0, .012, -.014, .012), (.03, .050, -.045, .026), (.07, .105, -.085, .040), (.13, .160, -.130, .052), (.22, .205, -.175, .060),
        (.34, .228, -.205, .062), (.46, .225, -.208, .058), (.58, .185, -.175, .048), (.68, .125, -.120, .034), (.76, .070, -.068, .022),
        (.82, .045, -.044, .014), (.86, .045, -.043, .007), (.885, .022, -.022, .003), (.90, .008, -.008, .0015)]
# the black palette mark, as heights on the flank (1 the top, -1 the bottom) along the body
MARK_TOP = ((.07, .55), (.11, .66), (.22, .72), (.45, .74), (.62, .66), (.75, .50), (.83, .28))
MARK_LOW = ((.07, .30), (.11, .08), (.22, .30), (.36, .40), (.50, .40), (.62, .30), (.72, .12), (.83, -.22))
MARK = (.10, .82)                    # from the eye to the tail root
ARM = (.25, .66)                     # the second arm, curling down
HOLE = (.33, .60)                    # the blue oval inside it
ARM_DEPTH, HOLE_DEPTH = 1.05, .62


def _line(table, s):
    for (a, x), (b, y) in zip(table, table[1:]):
        if s <= b:
            return x + (y - x) * max(0.0, (s - a) / (b - a))
    return table[-1][1]


def _oval(s, span, depth):
    mid, half = (span[0] + span[1]) / 2, (span[1] - span[0]) / 2
    return depth * max(0.0, 1 - ((s - mid) / half) ** 2) ** .5


def _tang_levels(s):
    top, low = _line(MARK_TOP, s), _line(MARK_LOW, s)
    arm = low - .004 - _oval(s, ARM, ARM_DEPTH)
    hole = max(arm + .002, low - .002 - _oval(s, HOLE, HOLE_DEPTH))
    return (FLAT, top, low, hole, arm, -FLAT)


def _tang_coat(s, band):
    marked = MARK[0] < s < MARK[1] and band == 2 or ARM[0] < s < ARM[1] and band == 4
    return S.BLACK if marked else "wing_blue"


def blue_tang(ident):
    sea = S.Sea(ident, TANG_L)
    table = S.stations(TANG, 2.0)
    spine = _spine_for(sea, table, [0, .28, .44, .58, .68, .76, .84])
    cuts = [MARK[0], ARM[0], .28, HOLE[0], .36, .40, .50, .56, HOLE[1], .64, ARM[1], .72, MARK[1], .015]
    sea.add(S.body(sea, S.refine(table, cuts), _tang_coat, 12, warp=S.level_warp(12, _tang_levels)), spine.skin)
    head = sea_rig.rigid(spine.names[0])
    _mouth(sea, ((.014, -.012), (.028, -.016), (.042, -.018)), .007, head, S.BLACK)
    S.eyes(sea, S.BODY, .115, .046, .024, S.GOLD, S.BLACK, head)
    fins = ("wing_blue", S.BLACK)
    _median(sea, spine, table, "dorsal", ((.16, .175, .020), (.24, .27, .045), (.36, .395, .050), (.48, .52, .050), (.60, .645, .048),
                                          (.70, .74, .042), (.76, .80, .016)), fins, rim=.6)
    _median(sea, spine, table, "anal", ((.31, .33, .020), (.40, .43, .045), (.51, .55, .046), (.62, .665, .044), (.71, .75, .036),
                                        (.76, .80, .014)), fins, up=-1, rim=.6)
    wedge, edge = (YELLOW_TAIL, YELLOW_TAIL), (S.BLACK, S.BLACK)
    _tail(sea, spine, .83, ((.90, .075), (1.0, .130), (.975, .088), (.958, 0), (.975, -.088), (1.0, -.130), (.90, -.075)),
          [edge, edge, wedge, wedge, edge, edge])
    roots = ((.262, -.022), (.268, -.040), (.274, -.058), (.278, -.066))
    reach = ((.070, .022), (.125, .000), (.115, -.036), (.055, -.042))
    pelvic = (.28, ((.028, .045, .060), (.028, .100, .058), (.014, .105, .030)), fins, .6)
    _pairs(sea, spine, table, side_fin(sea, "pectoral", roots, reach, 34, ("wing_blue", YELLOW_TAIL), rim=.55), pelvic,
           (.055, .27, -.045), (.10, .37, -.06))
    return _fish_clips(sea, spine, .07, 25, 25)
