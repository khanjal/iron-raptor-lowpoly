"""The sea mammals: the bottlenose dolphin. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_rig
import sea_shapes as S

DOLPHIN_L = 2.6
N = 16
DOLPHIN = [(0, -.007, -.017, .005), (.02, .000, -.026, .015), (.045, .005, -.030, .019), (.062, .010, -.034, .024), (.072, .032, -.040, .036),
           (.095, .054, -.050, .050), (.13, .068, -.062, .062), (.19, .080, -.078, .074), (.28, .092, -.090, .086), (.38, .097, -.094, .090),
           (.48, .092, -.086, .082), (.58, .078, -.068, .066), (.68, .060, -.048, .046), (.78, .042, -.030, .026), (.86, .027, -.018, .014),
           (.93, .007, -.007, .010), (.945, .002, -.006, .005), (.955, -.0012, -.0045, .0018)]
BLOWHOLE = (.112, .124)
BEAK_END = .062                      # where the upper beak's underside drops to the throat
MOUTH_Z = -.0122


# (from s, to s, band, rising, upper colour, lower colour): a diagonal in a colour edge, each across one segment of the body
RAMPS = [(.13, .19, 4, True, S.GREY, S.IVORY), (.28, .38, 4, False, S.GREY, S.IVORY), (.58, .68, 6, False, S.GREY, S.IVORY),
         (.68, .78, 7, False, S.GREY, S.IVORY), (.38, .48, 5, False, S.GREY, S.IVORY), (.38, .48, 3, False, S.DARK_GREY, S.GREY), (.58, .68, 3, True, S.DARK_GREY, S.GREY)]


def _belly(s):
    """The highest band of the pale belly, from the throat to the vent."""
    if s < .06 or s > .73:
        return N
    if s < .16:
        return 5
    return 4 if s < .30 else 5 if s < .40 else 6 if s < .68 else 7


def _coat(s, band):
    for a, b, edge, rising, upper, lower in RAMPS:
        if a < s < b and band == edge:
            return (upper, lower, rising)
    if band <= (3 if .43 < s < .63 else 2):
        return S.DARK_GREY
    return S.IVORY if band >= _belly(s) else S.GREY


def _upper_coat(s, band):
    if s < BEAK_END and band >= 6:
        return S.METAL
    return _coat(s, band)


def _jaw_coat(s, band):
    if band <= 1 and s < .085:
        return S.METAL
    return S.IVORY if band >= 3 else S.GREY


def _body(sea, table):
    full = S.refine(table, [BEAK_END, .070, .085, *BLOWHOLE])
    for st in full:
        if st.s <= BEAK_END:
            st.bot = MOUTH_Z
            st.axis = max(st.axis, st.bot + .004)
            st.low = 4.0
    return S.body(sea, full, _upper_coat, N)


def _jaw(sea):
    rows = [(-.004, -.0120, -.0180, .0048), (.012, -.0115, -.0248, .0125), (.035, -.0112, -.0295, .0172), (.058, -.0112, -.0335, .0222),
            (.070, -.0090, -.0345, .0270), (.084, -.0170, -.0350, .0200), (.096, -.0240, -.0350, .0080)]
    jaw = [S.Station(*r, p=2.3) for r in rows]
    return S.body(sea, jaw, _jaw_coat, 12, name=S.JAW, kind=S.JAW, on=S.BODY, cap=S.GREY)


def _rows(sea, spec):
    return [(sea.pt(*lead), sea.pt(*trail), thick * sea.length) for lead, trail, thick in spec]


def _dorsal(sea):
    spec = [(.430, .070, .575, .068, .018), (.470, .116, .566, .104, .013), (.515, .152, .560, .134, .009),
            (.553, .176, .573, .164, .006), (.593, .189, .598, .185, .0018)]
    rows = [((0, a, b), (0, c, d), t) for a, b, c, d, t in spec]
    return S.blade("dorsal", _rows(sea, rows), S.X, S.DARK_GREY)


def _flukes(sea):
    left = [((.128, .985, -.003), (.124, .992, -.003), .0018), ((.095, .945, -.003), (.090, .986, -.003), .0045),
            ((.055, .910, -.003), (.050, .980, -.003), .007), ((.022, .892, -.002), (.018, .972, -.003), .009)]
    right = [((-a[0], a[1], a[2]), (-b[0], b[1], b[2]), t) for a, b, t in left]
    spec = left + [((0, .888, -.001), (0, .958, -.003), .010)] + right[::-1]
    return S.blade("flukes", _rows(sea, spec), S.Z, S.DARK_GREY)


def _flipper(sea):
    spec = [((.050, .232, -.045), (.050, .295, -.058), .024), ((.090, .245, -.068), (.086, .318, -.077), .016),
            ((.122, .272, -.090), (.112, .342, -.093), .011), ((.146, .315, -.105), (.135, .366, -.106), .007),
            ((.163, .374, -.117), (.158, .379, -.116), .0022)]
    return S.blade("flipper", _rows(sea, spec), (.55, 0, 1), S.DARK_GREY)


def _face(sea, head):
    body = sea.shell(S.BODY)
    _, _, top = S.hit(body, sea.pt(0, sum(BLOWHOLE) / 2, 1), -S.Z)
    S.inset(body, top, .55, S.METAL)
    for side in (1, -1):
        _, _, index = S.hit(body, sea.pt(side, .107, -.001), -side * S.X)
        S.inset(body, index, .92, S.PALE_GREY)
    S.eyes(sea, S.BODY, .107, -.001, .0109, S.BLACK, S.BLACK, head)


MOUTH = ((.040, -.0122), (.060, -.0122), (.072, -.0132), (.083, -.0134), (.091, -.0115), (.097, -.0082))


def _mouth(sea, head):
    """The mouth line, running back from the beak and turning up at its corner."""
    hosts = (sea.shell(S.BODY), sea.shell(S.JAW))
    path = [(sea.pt(0, s, z).y, sea.pt(0, s, z).z) for s, z in MOUTH]
    line = S.strip("mouth_L", hosts, path, .0056 * sea.length, S.METAL)
    sea.add(line, head)
    sea.add(S.mirrored(line, "mouth_R"), head)


def _fin_skin(sea, spine, tag):
    side = 1 if tag == "L" else -1
    root, tip = sea.pt(side * .065, .265, -.055), sea.pt(side * .16, .375, -.116)
    return sea_rig.limb(sea, f"Flipper_{tag}", [root, root.lerp(tip, .5), tip], spine.bone_at(.265), spine.skin)


def _swim(spine, amp, pitch, waves):
    def pose(p, t):
        sea_rig.wave(p, t, spine, "z", sea_rig.envelope(amp * spine.sea.length), waves)
        p.turn(spine.names[-1], (1, 0, 0), -pitch * cos(2 * pi * t - 2 * pi * waves * .95))
        for s, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Flipper_{tag}0", (0, 1, 0), -s * 4 * sin(2 * pi * t + 1.0))
            p.turn(f"Flipper_{tag}1", (0, 1, 0), -s * 4 * sin(2 * pi * t))
    return pose


def dolphin(ident):
    sea = S.Sea(ident, DOLPHIN_L)
    table = S.stations(DOLPHIN, 2.1)
    spine = sea_rig.Spine(sea, [0, .2, .34, .47, .59, .69, .79, .89], lambda s: (S.at(table, max(s, .2)).top + S.at(table, max(s, .2)).bot) / 2)
    head = sea_rig.rigid(spine.names[0])
    sea.add(_body(sea, table), spine.skin)
    sea.add(_jaw(sea), head)
    _face(sea, head)
    _mouth(sea, head)
    sea.add(_dorsal(sea), spine.skin)
    sea.add(_flukes(sea), spine.skin)
    S.pair(sea, _flipper(sea), lambda tag: _fin_skin(sea, spine, tag))
    sea.clips = [("Swim", _swim(spine, .09, 14, .7), 30, sea_rig.FPS), ("Idle", _swim(spine, .03, 5, .7), 60, sea_rig.FPS)]
    return sea
