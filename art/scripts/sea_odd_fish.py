"""The flounder, lying flat on the bottom with both eyes on top, and the moray eel. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_fish as fish
import sea_rig
import sea_shapes as S
import sea_sharks as sharks

DARK_GREEN = "leaf_dark"
# ----------------------------------------------------------------------------------------------------------------------
# Flounder: seen from above; +Z is its upper (eyed) side
# ----------------------------------------------------------------------------------------------------------------------
FLOUNDER_L = 0.40
FLOUNDER = [(0, .015, -.010, .020), (.04, .038, -.020, .085), (.12, .058, -.026, .160), (.24, .070, -.028, .222), (.38, .074, -.029, .248),
            (.52, .068, -.028, .236), (.66, .049, -.024, .170), (.76, .028, -.018, .082), (.82, .017, -.014, .036), (.86, .006, -.006, .0015)]
N = 16
FRINGE_REACH = .050
FRINGE_S = (.07, .17, .28, .39, .50, .60, .69, .77)
FRINGE_PARTS = 3
# mottles: (station s, band, side +1/-1, colour, share of the face)
MOTTLES = ((.10, 2, 1, "dirt", .55), (.16, 0, -1, S.DARK, .40), (.22, 3, -1, "dirt", .60), (.28, 1, 1, S.DARK, .42), (.33, 2, -1, "dirt", .62),
           (.40, 0, 1, "rust", .38), (.40, 3, 1, "dirt", .55), (.46, 1, -1, S.DARK, .45), (.52, 3, -1, "dirt", .62), (.52, 2, 1, "dirt", .58),
           (.60, 0, -1, "rust", .42), (.64, 2, 1, S.DARK, .45), (.70, 1, -1, "dirt", .60), (.20, 1, -1, "rust", .30), (.58, 3, 1, S.DARK, .36),
           (.30, 3, 1, "cream", .28), (.48, 2, -1, "cream", .26))
SKIN, FRINGE = "tan", (S.BROWN, "dirt")


def _flat_coat(_s, band):
    if band >= 5:
        return S.PORCELAIN
    return SKIN


def _mottle(sea, table):
    body = sea.shell(S.BODY)
    mids = [(a.s + b.s) / 2 for a, b in zip(table, table[1:])]
    for s, band, side, colour, size in MOTTLES:
        i = min(range(len(mids)), key=lambda k, at=s: abs(mids[k] - at))
        j = (band - 1) % N if side > 0 else (N - 1 - band) % N
        S.patch(body, i * N + j, colour, min(.82, size * 1.4), S.Y, (1.0, .7, 1.1, .8, 1.0, .9))


def _top_point(sea, hosts, x, s):
    """The point and normal of the upper side at (x, s), in shares of L."""
    found = [S.hit(sea.shell(h), sea.pt(x, s, .5), -S.Z) for h in hosts]
    return max((f for f in found if f), key=lambda f: f[0].z)


def _twisted_mouth(sea, path, width, colour):
    """The mouth: a line in the skin of the upper side along [(x, s)], cut with the shell turned so that the upper side looks to +X."""
    body = sea.shell(S.BODY)
    body.verts = [S.V((v.z, v.y, -v.x)) for v in body.verts]
    S.line(body, [(sea.pt(0, s, 0).y, -x * sea.length) for x, s in path], width * sea.length, colour, sides=(1,))
    body.verts = [S.V((-v.z, v.y, v.x)) for v in body.verts]


def _mound_and_eye(sea, tag, x, s, lean, head):
    """A low round mound with the eye on top of it."""
    point = _top_point(sea, (S.BODY,), x, s)[0]
    size = sea.length
    rings = [[point + S.V((cos(2 * pi * (j + .5) / 8) * r, sin(2 * pi * (j + .5) / 8) * r, h)) * size for j in range(8)]
             for r, h in ((.042, -.010), (.032, .002), (.021, .009), (.010, .012))]
    mound = S.loft(f"mound_{tag}", rings, lambda i, j: SKIN)
    sea.add(mound, head)
    out = S.V((lean, -.30, .9)).normalized()
    where = S.hit(mound, point + out * size, -out)
    sea.add(S.eye(f"eye_{tag}", where[0], out, .022 * size, "golden", S.BLACK, mound), head)


def _edge_x(table, s):
    return S.at(table, s).w * .93


def _fringe_skin(sea, spine, table, tag, side):
    """The fringe's bones along one edge: the outer vertices follow them, the base keeps the spine's weights."""
    names = [f"Fringe_{tag}{i}" for i in range(FRINGE_PARTS)]
    centres = []
    for i, name in enumerate(names):
        s = FRINGE_S[0] + (FRINGE_S[-1] - FRINGE_S[0]) * (i + .5) / FRINGE_PARTS
        sea.bones.append((name, sea.pt(side * _edge_x(table, s), s, .004), spine.bone_at(s)))
        centres.append(sea.pt(0, s, 0).y)

    def skin(co):
        s = co.y / sea.length + .5
        base = _edge_x(table, min(max(s, FRINGE_S[0]), FRINGE_S[-1])) * sea.length
        k = max(0.0, min(1.0, (abs(co.x) - base) / (FRINGE_REACH * sea.length)))
        out = {bone: w * (1 - k) for bone, w in spine.skin(co).items()}
        for bone, w in sea_rig.between(centres, names, co.y).items():
            out[bone] = out.get(bone, 0.0) + w * k
        return out

    return skin


def _fringe(sea, spine, table):
    for side, tag in ((1, "L"), (-1, "R")):
        base = [sea.pt(side * _edge_x(table, s) * .97, s, .004) for s in FRINGE_S]
        edge = []
        for i, s in enumerate(FRINGE_S):
            reach = FRINGE_REACH * (.55 if i in (0, len(FRINGE_S) - 1) else 1.0) * (1.0 if i % 2 else .86)
            edge.append(sea.pt(side * (_edge_x(table, s) + reach), s + .012, .004))
        fin = S.fan(f"fringe_{tag}", base, edge, .007 * sea.length, FRINGE, S.Z, rim=.55)
        sea.add(fin, _fringe_skin(sea, spine, table, tag, side))


def _flat_tail(sea, spine):
    base = [sea.pt(x, .815, .002) for x in (.022, .011, 0, -.011, -.022)]
    edge = [sea.pt(x, s, .002) for x, s in ((.085, .955), (.052, .99), (0, 1.0), (-.052, .99), (-.085, .955))]
    sea.add(S.fan("tail", base, edge, .007 * sea.length, FRINGE, S.Z, rim=.6), spine.skin)


def _flat_swim(spine, amp, ripple):
    """A wave running up and down through the flat body, with the fringe rippling after it."""
    def pose(p, t):
        sea_rig.wave(p, t, spine, "z", lambda s: spine.sea.length * amp * (.25 + .75 * s), 1.1)
        for side, tag in ((1, "L"), (-1, "R")):
            for i in range(FRINGE_PARTS):
                p.turn(f"Fringe_{tag}{i}", (0, 1, 0), side * ripple * sin(4 * pi * t - 2.1 * i))
    return pose


def flounder(ident):
    sea = S.Sea(ident, FLOUNDER_L)
    table = S.stations(FLOUNDER, 1.5)
    spine = sea_rig.Spine(sea, [0, .22, .36, .48, .60, .71, .80], lambda s: 0.0)
    full = S.refine(table, [.08, .18, .31, .45, .59, .71])
    sea.add(S.body(sea, full, _flat_coat, N), spine.skin)
    _mottle(sea, full)
    head = sea_rig.rigid(spine.names[0])
    _twisted_mouth(sea, ((-.072, .082), (-.050, .055), (-.022, .043), (.004, .044)), .013, S.DARK)
    _mound_and_eye(sea, "a", .030, .135, .30, head)
    _mound_and_eye(sea, "b", -.048, .175, -.30, head)
    _fringe(sea, spine, table)
    _flat_tail(sea, spine)
    sea.clips = [("Swim", _flat_swim(spine, .096, 24), 32, sea_rig.FPS), ("Idle", _flat_swim(spine, .008, 9), 64, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Moray eel
# ----------------------------------------------------------------------------------------------------------------------
MORAY_L = 1.2
MORAY = [(0, .008, -.014, .008), (.012, .019, -.022, .014), (.028, .029, -.030, .019), (.048, .040, -.036, .023), (.07, .048, -.046, .026),
         (.095, .054, -.055, .029), (.125, .058, -.057, .030), (.16, .058, -.053, .029), (.20, .057, -.051, .027), (.25, .055, -.050, .025),
         (.31, .052, -.048, .024), (.38, .050, -.046, .023), (.45, .047, -.044, .022), (.52, .045, -.041, .021), (.59, .042, -.039, .019),
         (.66, .039, -.036, .018), (.73, .035, -.032, .016), (.80, .030, -.028, .014), (.86, .025, -.023, .012), (.91, .019, -.018, .009),
         (.95, .013, -.012, .006), (.975, .007, -.007, .0015)]
MOUTH_END = .072
UPPER = ((0, -.001), (.025, -.003), (.05, -.008), (MOUTH_END, -.014))        # the underside of the upper jaw
SKIN_EEL, BELLY_EEL = "mould", "banana_green"
PALE, BRIGHT = "straw", "paint_yellow"
# large irregular mottles in turn: (colour, share of the face, six corner factors)
EEL_MOTTLES = ((PALE, .96, (1.0, .7, 1.15, .8, 1.0, .9)), (DARK_GREEN, .92, (.8, 1.1, .75, 1.1, .9, 1.0)),
               (BRIGHT, .84, (1.1, .85, .9, 1.0, .7, 1.1)), (DARK_GREEN, .98, (.9, 1.0, 1.05, .7, 1.1, .8)))
EEL_STATIONS = tuple(.115 + .047 * i for i in range(18))
EEL_NEAR = .020              # of the length: behind the head a table station this close to a mottle edge is left out, so no mottle is cut to a strip


def _eel_coat(s, band):
    if s < MOUTH_END and band >= 5:
        return S.RED
    if band >= 5:
        return BELLY_EEL
    return SKIN_EEL


def _upper(s):
    for (a, za), (b, zb) in zip(UPPER, UPPER[1:]):
        if s <= b:
            return za + (zb - za) * max(0.0, (s - a) / (b - a))
    return UPPER[-1][1]


def _eel_keeps(s):
    """Whether a station stays: a mottle edge itself, on the head or at the tip, or well clear of every edge."""
    return s < EEL_STATIONS[0] or s in EEL_STATIONS or all(abs(s - edge) >= EEL_NEAR for edge in EEL_STATIONS)


def _eel_mottles(sea, table, n):
    """Mottles on every other face of the back and flanks, mirrored: the face j of a ring mirrors face n - 2 - j."""
    body = sea.shell(S.BODY)
    for i, (a, b) in enumerate(zip(table, table[1:])):
        if not .09 < (a.s + b.s) / 2 < .92:
            continue
        for band in range(4):
            if (i + band) % 2:
                continue
            colour, size, uneven = EEL_MOTTLES[(i // 2 + 3 * band) % len(EEL_MOTTLES)]
            j = (band - 1) % n
            for face in {j, (n - 2 - j) % n}:
                S.patch(body, i * n + face, colour, size, S.Y, uneven)


def _gill_hole(sea, index):
    body = sea.shell(S.BODY)
    if len(body.faces[index]) == 4:
        S.spot(body, index, S.BLACK, (.22, .30))


def _eel_jaw(sea):
    rows = [(.006, -.015, -.022, .006), (.018, -.019, -.036, .012), (.038, -.022, -.047, .018), (.058, -.018, -.053, .022),
            (.076, -.008, -.055, .024), (.094, -.014, -.052, .018)]
    jaw = [S.Station(*r, p=2.2) for r in rows]

    def coat(s, band):
        if band <= 1 and s < MOUTH_END:
            return S.RED
        return BELLY_EEL

    return S.body(sea, jaw, coat, 12, name=S.JAW, kind=S.JAW, on=S.BODY, cap=BELLY_EEL)


def _eel_teeth(sea, head):
    for i, s in enumerate((.014, .026, .040, .054)):
        x = .007 + .0016 * i
        for host, up, size, tag in ((S.BODY, -1, .0090, "up"), (S.JAW, 1, .0075, "low")):
            tooth = sharks._tooth(sea, host, x, s + (.005 if up > 0 else 0), up, size, f"tooth_{tag}{i}")
            sea.add(tooth, head)
            sea.add(S.mirrored(tooth, f"{tooth.name}_R"), head)


def _eel_fin(sea, spine, table):
    """One low continuous fin: along the back, round the tail and forward under the belly."""
    over = ((.14, .000), (.20, .030), (.28, .040), (.38, .042), (.48, .042), (.58, .042), (.68, .040), (.78, .038), (.87, .032), (.94, .026))
    under = ((.90, .026), (.80, .032), (.70, .032), (.62, .028), (.56, .001))
    base, edge = [], []
    for s, h in over:
        top = S.at(table, s).top
        base.append(sea.pt(0, s, top - .010))
        edge.append(sea.pt(0, s + .012, top + h))
    base += [sea.pt(0, .968, .001), sea.pt(0, .968, -.002)]
    edge += [sea.pt(0, .998, .014), sea.pt(0, 1.0, -.010)]
    for s, h in under:
        bot = S.at(table, s).bot
        base.append(sea.pt(0, s, bot + .010))
        edge.append(sea.pt(0, s + .012, bot - h))
    sea.add(S.fan("fin", base, edge, .006 * sea.length, (DARK_GREEN, DARK_GREEN), S.X, rim=.6), spine.skin)


def _eel_swim(spine, size, waves):
    def pose(p, t):
        sea_rig.wave(p, t, spine, "x", lambda s: spine.sea.length * size * (.3 + .7 * s), waves)
    return pose


def moray(ident):
    sea = S.Sea(ident, MORAY_L)
    table = S.stations(MORAY, 2.8)
    spine = sea_rig.Spine(sea, [0, .08, .16, .24, .32, .40, .48, .57, .66, .75, .84, .92], lambda s: 0.0)
    full = [st for st in S.refine(table, [MOUTH_END, *EEL_STATIONS]) if _eel_keeps(st.s)]
    for st in full:
        if st.s <= MOUTH_END:
            st.bot = _upper(st.s)
            st.axis = max(st.axis, st.bot + .012)
            st.low = 3.0
    sea.add(S.body(sea, full, _eel_coat, 12), spine.skin)
    _eel_mottles(sea, full, 12)
    for side in (1, -1):
        _gill_hole(sea, fish._face_at(sea, .135, 98, side))
    head = sea_rig.rigid(spine.names[0])
    sea.add(_eel_jaw(sea), head)
    _eel_teeth(sea, head)
    S.eyes(sea, S.BODY, .040, .013, .0078, "golden", S.BLACK, head)
    _eel_fin(sea, spine, table)
    sea.clips = [("Swim", _eel_swim(spine, .075, 1.3), 40, sea_rig.FPS), ("Idle", _eel_swim(spine, .055, 1.0), 80, sea_rig.FPS)]
    return sea
