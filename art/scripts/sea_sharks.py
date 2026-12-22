"""The sharks: the great white. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import pi, radians, sin

import sea_rig
import sea_shapes as S

WHITE_L = 4.5
N = 16
BACK = "grey_cat"
GREAT_WHITE = [(0, .004, -.006, .006), (.025, .024, -.022, .0264), (.06, .0456, -.041, .0504), (.10, .058, -.053, .064), (.16, .074, -.068, .078),
               (.23, .0924, -.0858, .0924), (.31, .1034, -.0968, .1012), (.40, .1078, -.1012, .1034), (.50, .099, -.0924, .0924),
               (.60, .075, -.069, .069), (.70, .050, -.046, .045), (.79, .030, -.028, .030), (.86, .019, -.019, .026), (.91, .014, -.012, .009),
               (.924, .006, -.003, .0015)]
SLITS = (.197, .209, .221, .233, .245)
SLIT = .0042
ROOF = ((.058, -.014), (.075, -.019), (.10, -.026), (.122, -.033))
CHIN = ((.132, -.053), (.148, -.058), (.16, -.065))   # the throat behind the mouth, just inside the lower jaw


# the grey's lower edge wanders: (s, degrees the edge vertex is turned towards the belly)
WAVES = ((.06, 0), (.16, -2), (.23, 5), (.31, 2), (.40, 4), (.50, -2), (.60, 0), (.70, -3), (.79, 3), (.86, 0))
EDGE_VERTEX = 4                      # of the N round a section, the one between grey and white on the left


def _edge(s):
    """The lowest grey band along the body: it drops at the tail."""
    return 5 if s > .79 else 4


def _warp(s, j):
    if j not in (EDGE_VERTEX, N - 1 - EDGE_VERTEX):
        return 0.0
    turn = 0.0
    for (a, x), (b, y) in zip(WAVES, WAVES[1:]):
        if a <= s <= b:
            turn = x + (y - x) * (s - a) / (b - a)
    return radians(turn if j == EDGE_VERTEX else -turn)


def _roof(s):
    for (a, za), (b, zb) in zip(ROOF, ROOF[1:]):
        if s <= b:
            return za + (zb - za) * max(0.0, (s - a) / (b - a))
    return ROOF[-1][1]


def _coat(s, band):
    if ROOF[0][0] < s < .122 and band >= 6:
        return S.RED
    if 3 <= band <= 6 and any(a < s < a + SLIT for a in SLITS):
        return S.METAL
    return BACK if band <= _edge(s) else S.PORCELAIN


def _lean(s, z):
    """The gill slits lean back at the top."""
    near = min(1.0, max(0.0, (s - .165) / .025), max(0.0, (.29 - s) / .03))
    return .22 * z * near


def _shape_mouth(st):
    """Raise the underside of a station where the mouth and the lower jaw are."""
    if .03 < st.s < ROOF[0][0]:
        st.bot = max(st.bot, -.024)
    if ROOF[0][0] <= st.s <= .122:
        st.bot = _roof(st.s)
        st.axis = max(st.axis, st.bot + .02)
        st.low = 3.4
    for s, z in CHIN:
        if abs(st.s - s) < .001:
            st.bot = z


def _table():
    table = S.stations(GREAT_WHITE, 2.0)
    next(st for st in table if st.s == .86).p = 1.3
    next(st for st in table if st.s == .86).low = 1.3
    cuts = [c for a in SLITS for c in (a, a + SLIT)] + [.036, .046, .052, ROOF[0][0], .08, .122, .132, .148, .16]
    full = S.refine(table, cuts)
    for st in full:
        _shape_mouth(st)
    return full


def _jaw(sea):
    rows = [(.064, -.031, -.037, .016), (.072, -.031, -.042, .028), (.088, -.033, -.049, .041), (.105, -.033, -.051, .056),
            (.125, -.028, -.055, .065), (.148, -.032, -.056, .060), (.17, -.044, -.056, .030)]
    jaw = [S.Station(*r, p=2.4) for r in rows]

    def coat(s, band):
        return S.RED if band <= 2 and s < .125 else S.PORCELAIN

    return S.body(sea, jaw, coat, 12, name=S.JAW, kind=S.JAW, on=S.BODY, cap=S.PORCELAIN)


def _tooth(sea, host, x, s, up, size, name):
    """One triangular tooth standing on `host` (up +1) or hanging from it (up -1), its root sunk."""
    shell = sea.shell(host)
    origin = sea.pt(x, s, -.2 if up < 0 else .2)
    if up < 0:
        found = S.hit(shell, origin, S.Z)
    else:
        found = S.hit(shell, origin, -S.Z)
    if found is None:
        raise ValueError(f"no surface for tooth {name}")
    point = found[0]
    along = S.V((1.0, 2 * 7.5 * x, 0)).normalized()          # the tangent of the crescent
    inward = S.V((-along.y, along.x, 0))
    half = along * (size * .42 * sea.length)
    root = point - S.Z * (up * size * .3 * sea.length)
    base = [root - half, root + half, root + inward * (size * .4 * sea.length)]
    apex = point + S.Z * (up * size * sea.length)
    faces = [(S.IVORY, base)] + [(S.IVORY, [base[i], base[(i + 1) % 3], apex]) for i in range(3)]
    return S.make_shell(name, faces, S.TOOTH, host)


def _teeth(sea, spine):
    for i in range(7):
        a = (i + .5) / 7
        x = .040 * a
        s = .0665 + .048 * a * a
        for host, up, size, tag in ((S.BODY, -1, .0125, "up"), (S.JAW, 1, .0105, "low")):
            tooth = _tooth(sea, host, x, s + (.002 if up > 0 else 0), up, size, f"tooth_{tag}{i}")
            skin = sea_rig.rigid(spine.names[0])
            sea.add(tooth, skin)
            sea.add(S.mirrored(tooth, f"{tooth.name}_R"), skin)


def _rows(sea, spec):
    """blade rows from ((x, s, z), (x, s, z), thickness)."""
    return [(sea.pt(*lead), sea.pt(*trail), thick * sea.length) for lead, trail, thick in spec]


def _mid(sea, name, spec):
    """A blade on the midline from (lead s, lead z, trail s, trail z, thickness)."""
    rows = [((0, a, b), (0, c, d), t) for a, b, c, d, t in spec]
    return S.blade(name, _rows(sea, rows), S.X, BACK)


def _median_fins(sea, spine):
    dorsal = [(.338, .082, .488, .088, .018), (.372, .130, .500, .115, .014), (.404, .170, .490, .142, .011),
              (.438, .200, .496, .175, .008), (.466, .216, .500, .200, .005), (.484, .220, .498, .212, .003)]
    second = [(.705, .034, .738, .034, .006), (.722, .058, .743, .048, .003), (.738, .065, .744, .062, .001)]
    anal = [(.735, -.026, .770, -.028, .006), (.752, -.050, .773, -.042, .003), (.768, -.058, .774, -.055, .001)]
    tail = [(.978, -.122, .983, -.119, .002), (.922, -.088, .968, -.074, .007), (.868, -.051, .945, -.022, .014),
            (.834, -.007, .925, .005, .020), (.864, .041, .948, .026, .016), (.906, .085, .970, .064, .011), (.950, .125, .990, .108, .006),
            (.996, .153, 1.004, .147, .002)]
    for name, spec in (("dorsal", dorsal), ("dorsal2", second), ("anal", anal), ("tail", tail)):
        sea.add(_mid(sea, name, spec), spine.skin)


def _pectoral(sea):
    spec = [((.055, .248, -.038), (.055, .345, -.052), .024), ((.105, .268, -.060), (.100, .362, -.072), .017),
            ((.160, .310, -.082), (.142, .385, -.092), .012), ((.210, .372, -.100), (.186, .418, -.103), .007),
            ((.252, .446, -.116), (.242, .456, -.115), .002)]
    return S.blade("pectoral", _rows(sea, spec), (.45, 0, 1), BACK, S.PORCELAIN, S.METAL)


def _pelvic(sea):
    spec = [((.022, .595, -.052), (.022, .645, -.056), .008), ((.045, .618, -.072), (.040, .652, -.072), .004),
            ((.064, .648, -.082), (.060, .655, -.082), .0015)]
    return S.blade("pelvic", _rows(sea, spec), (.4, 0, 1), BACK, S.PORCELAIN)


def _fin_skin(sea, spine, name, tag, root, tip, bones):
    side = 1 if tag == "L" else -1
    a, b = (sea.pt(side * x, s, z) for x, s, z in (root, tip))
    points = [a.lerp(b, i / bones) for i in range(bones + 1)]
    return sea_rig.limb(sea, name, points, spine.bone_at(root[1]), spine.skin)


def _swim(spine, amp, waves, tilt):
    def pose(p, t):
        sea_rig.wave(p, t, spine, "x", sea_rig.envelope(amp * spine.sea.length), waves)
        for s, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Pectoral_{tag}0", (0, 1, 0), -s * tilt * sin(2 * pi * t))
            p.turn(f"Pectoral_{tag}1", (0, 1, 0), -s * tilt * sin(2 * pi * t - 1.0))
    return pose


def _nostrils(sea):
    body = sea.shell(S.BODY)
    for side in (1, -1):
        _, _, index = S.hit(body, sea.pt(side, .030, -.006), -side * S.X)
        S.inset(body, index, .4, S.METAL)


def great_white(ident):
    sea = S.Sea(ident, WHITE_L)
    table = _table()
    spine = sea_rig.Spine(sea, [0, .2, .36, .50, .62, .72, .80, .88, .94], lambda s: 0.0)
    sea.add(S.body(sea, table, _coat, N, _lean, warp=_warp), spine.skin)
    _nostrils(sea)
    head = sea_rig.rigid(spine.names[0])
    sea.add(_jaw(sea), head)
    _teeth(sea, spine)
    S.eyes(sea, S.BODY, .085, .016, .0109, S.BLACK, S.BLACK, head)
    _median_fins(sea, spine)
    S.pair(sea, _pectoral(sea), lambda tag: _fin_skin(sea, spine, f"Pectoral_{tag}", tag, (.07, .295, -.048), (.25, .45, -.115), 2))
    S.pair(sea, _pelvic(sea), lambda tag: spine.skin)
    sea.clips = [("Swim", _swim(spine, .10, .8, 3), 48, sea_rig.FPS), ("Idle", _swim(spine, .05, .8, 2), 72, sea_rig.FPS)]
    return sea
