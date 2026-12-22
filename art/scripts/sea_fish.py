"""The small fish: the yellow perch. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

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


def _midline(sea, spine, name, spec, colours):
    """A fin on the midline: spec is [(base s, base z, edge s, edge z)]."""
    base = [sea.pt(0, a, b) for a, b, _, _ in spec]
    edge = [sea.pt(0, c, d) for _, _, c, d in spec]
    sea.add(S.fan(name, base, edge, .007 * sea.length, colours, S.X), spine.skin)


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


def _pectoral(sea):
    body = sea.shell(S.BODY)
    base = []
    for s, z in ((.232, -.012), (.238, -.031), (.245, -.052)):
        point, _, _ = S.hit(body, sea.pt(1, s, z), -S.X)
        base.append(point - S.X * (.006 * sea.length))
    out, back = sin(radians(30)), cos(radians(30))
    reach = [(.066, .020), (.100, .006), (.102, -.022), (.070, -.036)]
    edge = []
    for i, (far, rise) in enumerate(reach):
        root = base[min(i, 2)]
        edge.append(root + S.V((out * far, back * far, rise - (.008 if i else -.004))) * sea.length)
    base.append(base[-1] + S.V((0, .004, -.006)) * sea.length)
    return S.fan("pectoral", base, edge, .006 * sea.length, (S.GOLD, S.ORANGE), (back, -out, 0))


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
    S.pair(sea, _pectoral(sea), lambda tag: _fin_skin(sea, spine, f"Pectoral_{tag}", tag, (.038, .238, -.031), (.11, .33, -.05), 2))
    S.pair(sea, _pelvic(sea), lambda tag: _fin_skin(sea, spine, f"Pelvic_{tag}", tag, (.018, .29, -.102), (.040, .39, -.160), 1))
    sea.clips = [("Swim", _swim(spine, .09, 8, 1, .9), 24, sea_rig.FPS), ("Idle", _swim(spine, .025, 22, 2, .8), 48, sea_rig.FPS)]
    return sea


def _fin_skin(sea, spine, name, tag, root, tip, bones):
    side = 1 if tag == "L" else -1
    a, b = (sea.pt(side * x, s, z) for x, s, z in (root, tip))
    points = [a.lerp(b, i / bones) for i in range(bones + 1)]
    return sea_rig.limb(sea, name, points, spine.bone_at(root[1]), spine.skin)
