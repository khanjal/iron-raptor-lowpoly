"""The big open-water fish: bluefin tuna, swordfish and whale shark. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import acos, pi, sin

import sea_fish as fish
import sea_rig
import sea_shapes as S
import sea_sharks as sharks

FIN_DARK = "alien_dark"
PECTORAL = "Pectoral"
DORSAL = "dorsal"
DORSAL2 = "dorsal2"
ANAL = "anal"
TAIL = "tail"
SILVER, DARK_BLUE, FIN_YELLOW = "metal_galv", "navy", "banana_yellow"


def _pair_blade(sea, spine, name, spec, colours, root, tip, bones=2):
    """A pair of blades from ((x, s, z) lead, trail, thickness) rows: colours (top, under), its bones from root to tip."""
    rows = [(sea.pt(*lead), sea.pt(*trail), thick * sea.length) for lead, trail, thick in spec]
    fin = S.blade(name.lower(), rows, (.45, 0, 1), *colours)
    S.pair(sea, fin, lambda tag: sharks._fin_skin(sea, spine, f"{name}_{tag}", tag, root, tip, bones))


def _midline(sea, spine, name, spec, colour):
    sea.add(sharks._mid(sea, name, spec, colour), spine.skin)


def _stiff(spine, amp, waves, flap):
    """A swim whose bend is all behind `amp(s)`; the pectorals tilt by `flap` degrees."""
    def pose(p, t):
        sea_rig.wave(p, t, spine, "x", amp, waves)
        for s, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Pectoral_{tag}0", (0, 1, 0), -s * flap * sin(2 * pi * t))
            p.turn(f"Pectoral_{tag}1", (0, 1, 0), -s * flap * sin(2 * pi * t - 1.0))
    return pose


def _tail_only(length, size, start):
    """A wave height that is nearly nothing ahead of `start` and `size` (share of the length) at the tail."""
    return lambda s: length * (.003 + size * (max(0.0, s - start) / (1 - start)) ** 2)


def _clips(sea, spine, size, start, frames, idle_frames):
    sea.clips = [("Swim", _stiff(spine, _tail_only(sea.length, size, start), .9, 3), frames, sea_rig.FPS),
                 ("Idle", _stiff(spine, _tail_only(sea.length, size * .35, start), .9, 6), idle_frames, sea_rig.FPS)]
    return sea


def _level(table, s):
    st = S.at(table, s)
    return (st.top + st.bot) / 2


# ----------------------------------------------------------------------------------------------------------------------
# Bluefin tuna
# ----------------------------------------------------------------------------------------------------------------------
TUNA_L = 2.0
TUNA = [(0, .008, -.012, .010), (.04, .040, -.044, .034), (.10, .072, -.074, .058), (.20, .105, -.105, .080), (.32, .124, -.124, .090),
        (.45, .118, -.118, .084), (.58, .092, -.092, .066), (.70, .058, -.058, .042), (.80, .030, -.030, .024), (.88, .014, -.014, .018),
        (.915, .006, -.006, .0015)]
TUNA_GILL = (.212, .219)
FINLETS = tuple(.615 + .033 * i for i in range(8))


def _tuna_coat(s, band):
    if TUNA_GILL[0] < s < TUNA_GILL[1] and 3 <= band <= 5:
        return S.METAL
    if band <= 3:
        return DARK_BLUE
    return SILVER if band <= 5 else S.PORCELAIN


def _finlets(sea, spine, table):
    for i, s in enumerate(FINLETS):
        for up, tag in ((1, "top"), (-1, "low")):
            st = S.at(table, s)
            edge = st.top if up > 0 else st.bot
            base = [sea.pt(0, a, edge - up * .012) for a in (s - .008, s + .012)]
            tips = [sea.pt(0, a, edge + up * h) for a, h in ((s + .014, .018), (s + .027, .001))]
            sea.add(S.fan(f"finlet_{tag}{i}", base, tips, .006 * sea.length, (FIN_YELLOW, FIN_YELLOW), S.X), spine.skin)


def _tuna_fins(sea, spine):
    first = [(.27, .100, .475, .100, .016), (.295, .150, .42, .128, .010), (.318, .182, .355, .170, .004)]
    second = [(.485, .095, .565, .092, .016), (.515, .155, .568, .128, .009), (.556, .205, .584, .172, .005), (.602, .232, .605, .228, .0015)]
    anal = [(.530, -.092, .610, -.085, .016), (.560, -.150, .612, -.118, .009), (.600, -.200, .628, -.165, .005),
            (.645, -.226, .648, -.222, .0015)]
    tail = [(.985, -.165, .992, -.160, .002), (.945, -.118, .975, -.102, .006), (.912, -.062, .952, -.045, .012),
            (.885, 0, .938, 0, .017), (.912, .062, .952, .045, .012), (.945, .118, .975, .102, .006), (.985, .165, .992, .160, .002)]
    for name, spec, colour in ((DORSAL, first, DARK_BLUE), (DORSAL2, second, FIN_DARK), (ANAL, anal, "fabric_grey"),
                               (TAIL, tail, FIN_DARK)):
        _midline(sea, spine, name, spec, colour)
    _pair_blade(sea, spine, PECTORAL, [((.070, .235, -.012), (.070, .305, -.025), .018), ((.108, .29, -.025), (.102, .355, -.038), .012),
                                         ((.128, .39, -.040), (.122, .43, -.048), .007), ((.136, .50, -.056), (.135, .505, -.056), .0015)],
                (DARK_BLUE, FIN_DARK), (.078, .27, -.018), (.136, .50, -.056))
    _pair_blade(sea, spine, "Pelvic", [((.030, .30, -.108), (.030, .36, -.110), .010), ((.052, .335, -.140), (.050, .365, -.138), .005),
                                       ((.066, .385, -.158), (.065, .389, -.158), .0015)],
                (SILVER, S.PORCELAIN), (.032, .33, -.11), (.066, .385, -.158), 1)


def tuna(ident):
    sea = S.Sea(ident, TUNA_L)
    table = S.stations(TUNA, 2.0)
    st = table[-2]
    st.p = st.low = 1.3
    spine = sea_rig.Spine(sea, [0, .22, .42, .56, .66, .74, .81, .87], lambda s: 0.0)
    full = S.refine(table, list(TUNA_GILL) + [.02, .15, .26, .38])
    sea.add(S.body(sea, full, _tuna_coat, 16), spine.skin)
    head = sea_rig.rigid(spine.names[0])
    fish._mouth(sea, ((.004, -.006), (.035, -.019), (.075, -.028), (.105, -.034)), .006, S.DARK)
    S.eyes(sea, S.BODY, .09, .018, .017, "egg_white", S.BLACK, head)
    _finlets(sea, spine, table)
    _tuna_fins(sea, spine)
    return _clips(sea, spine, .085, .55, 32, 56)


# ----------------------------------------------------------------------------------------------------------------------
# Swordfish
# ----------------------------------------------------------------------------------------------------------------------
SWORD_L = 3.0
SWORD_BACK = FIN_DARK
SWORD = [(.265, .018, .002, .010), (.30, .036, -.022, .025), (.37, .070, -.056, .042), (.45, .090, -.076, .055), (.54, .082, -.070, .052),
         (.65, .058, -.050, .037), (.76, .032, -.030, .020), (.84, .014, -.014, .012), (.885, .010, -.010, .017), (.92, .005, -.005, .0015)]
BILL = ((0, .010, .0015, .0010), (.05, .011, .0060, .0030), (.14, .012, .0110, .0060), (.24, .012, .0160, .0095), (.31, .012, .0200, .0150),
        (.37, .010, .0140, .0120))       # (s, centre height, half width, half thickness): flat
JAW_ROWS = ((.235, -.001, -.004, .002), (.27, -.002, -.018, .011), (.32, -.008, -.036, .023), (.38, -.020, -.052, .026),
            (.425, -.030, -.052, .012))


def _sword_coat(_s, band):
    if band <= 3:
        return SWORD_BACK
    return SILVER if band <= 5 else S.PORCELAIN


def _bill(sea):
    """The flat sword: a loft of flattened six-sided sections."""
    sections = []
    for s, z, w, t in BILL:
        ring = ((-1, 0), (-.5, 1), (.5, 1), (1, 0), (.5, -1), (-.5, -1))
        sections.append([sea.pt(x * w, s, z + up * t) for x, up in ring])
    return S.loft("bill", sections, lambda i, j: SILVER if j >= 3 else SWORD_BACK, on=S.BODY)


def _sword_fins(sea, spine):
    dorsal = [(.350, .040, .470, .050, .018), (.385, .120, .470, .095, .012), (.420, .185, .470, .150, .007),
              (.462, .220, .484, .200, .004), (.500, .228, .503, .224, .0015)]
    second = [(.80, .010, .825, .010, .005), (.815, .030, .834, .024, .002), (.832, .040, .836, .038, .001)]
    anal = [(.660, -.034, .720, -.030, .010), (.685, -.072, .722, -.052, .006), (.718, -.098, .728, -.090, .0015)]
    anal2 = [(.80, -.010, .825, -.010, .005), (.815, -.030, .834, -.024, .002), (.832, -.040, .836, -.038, .001)]
    tail = [(.975, -.135, .985, -.130, .002), (.930, -.090, .962, -.078, .006), (.897, -.045, .938, -.032, .011),
            (.878, 0, .925, 0, .016), (.897, .045, .938, .032, .011), (.930, .090, .962, .078, .006), (.975, .135, .985, .130, .002)]
    for name, spec in ((DORSAL, dorsal), (DORSAL2, second), (ANAL, anal), ("anal2", anal2), (TAIL, tail)):
        _midline(sea, spine, name, spec, SWORD_BACK)
    _pair_blade(sea, spine, PECTORAL, [((.030, .40, -.044), (.030, .47, -.050), .014), ((.062, .445, -.066), (.058, .50, -.068), .009),
                                         ((.095, .52, -.095), (.090, .545, -.097), .005), ((.110, .60, -.116), (.109, .605, -.116), .0015)],
                (SWORD_BACK, SWORD_BACK), (.042, .43, -.05), (.11, .60, -.116))


def swordfish(ident):
    sea = S.Sea(ident, SWORD_L)
    table = S.stations(SWORD, 2.0)
    spine = sea_rig.Spine(sea, [0, .46, .58, .68, .76, .82, .87], lambda s: 0.0)
    sea.add(S.body(sea, S.refine(table, [.285, .345, .41, .5, .6, .7]), _sword_coat, 14), spine.skin)
    head = sea_rig.rigid(spine.names[0])
    sea.add(_bill(sea), head)
    jaw = [S.Station(*r, p=2.0) for r in JAW_ROWS]
    sea.add(S.body(sea, jaw, lambda s, band: S.DARK if band <= 1 and s < .34 else SILVER, 10, name=S.JAW, kind=S.JAW, on=S.BODY, cap=SILVER), head)
    S.eyes(sea, S.BODY, .355, .016, .019, "tile_blue", S.BLACK, head)
    _sword_fins(sea, spine)
    return _clips(sea, spine, .08, .55, 36, 64)


# ----------------------------------------------------------------------------------------------------------------------
# Whale shark
# ----------------------------------------------------------------------------------------------------------------------
WHALE_L = 10.0
BLUE_GREY, BAR, SPOT = "fabric_blue", "siding_blue", "porcelain"
WHALE = [(0, .010, -.024, .064), (.03, .020, -.036, .083), (.09, .033, -.050, .093), (.18, .052, -.062, .095), (.30, .078, -.070, .092),
         (.42, .080, -.068, .084), (.56, .064, -.054, .064), (.70, .044, -.036, .042), (.82, .026, -.022, .026), (.90, .016, -.014, .014),
         (.915, .006, -.005, .0015)]
BARS = (.27, .36, .45, .54, .63, .72)
BAR_W = .006
GILLS = tuple(.152 + .018 * i for i in range(5))
GILL_W = .0045
MOUTH_Z, MOUTH_HALF, MOUTH_END = -.007, .0048, .028
MOUTH_CORNER = 3                     # of the flank's corners, the upper lip's
RIDGE_CORNERS = (1, 3, 5, 10, 12, 14)  # of the 16 round a section: the three ridges of each flank
RIDGE_SPAN, RIDGE_OUT = (.14, .30, .72, .86), 1.09    # where the ridges begin and are full, and where they begin to fade and end
WARP_FADE = .09                        # the mouth's turned corners are back in their places by here
SPOT_CUTS = (.05, .085, .12)              # extra stations for more columns of spots


def _whale_coat(s, band):
    if s < MOUTH_END and band == MOUTH_CORNER + 1:
        return S.BLACK
    if 3 <= band <= 6 and any(a < s < a + GILL_W for a in GILLS):
        return S.METAL
    if band >= 6:
        return SPOT
    if any(a < s < a + BAR_W for a in BARS):
        return BAR
    return BLUE_GREY


def _ramp(s, start, end):
    """0 before `start`, 1 after `end`, straight between."""
    return max(0.0, min(1.0, (s - start) / (end - start)))


def _dot(sea, index, size):
    """A diamond-shaped spot cut into the four-cornered face `index`, without height; size is its share of the way to the edges."""
    body = sea.shell(S.BODY)
    face = body.faces[index]
    pts = [body.verts[i] for i in face]
    centre = sum(pts, S.V()) / 4
    first = len(body.verts)
    body.verts.extend(centre.lerp((pts[k] + pts[(k + 1) % 4]) / 2, size) for k in range(4))
    rim = body.colours[index]
    for k in range(4):
        near, after = first + k, first + (k - 1) % 4
        body.faces.extend(([face[k], near, after], [face[k], face[(k + 1) % 4], near]))
        body.colours.extend((rim, rim))
    body.faces[index] = list(range(first, first + 4))
    body.colours[index] = SPOT


def _spotted(s, wide):
    """Whether the stretch of skin round s, `wide` long, takes a row of spots: not a bar, a gill slit or a sliver."""
    if not .012 < s < .86 or wide < .012:
        return False
    return not (any(x < s < x + BAR_W for x in BARS) or any(x < s < x + GILL_W for x in GILLS))


def _spot_row(sea, i, s, n):
    """The spots of one stretch of the loft: every other face down the flanks, clear of the gills."""
    for j in range(n):
        band = S.band_of(j, n)
        slit = GILLS[0] - .01 < s < GILLS[-1] + .02 and band >= 3
        if band <= 5 and band % 2 == i % 2 and not slit and sea.shell(S.BODY).colours[i * n + j] == BLUE_GREY:
            _dot(sea, i * n + j, .52 if s < GILLS[0] else .68)


def _spots(sea, table):
    """Pale spots in rows between the bars, in a checkerboard: small and close on the head, larger on the flank."""
    for i, (a, b) in enumerate(zip(table, table[1:])):
        s = (a.s + b.s) / 2
        if _spotted(s, b.s - a.s):
            _spot_row(sea, i, s, 16)


def _ridges(sea, table):
    """The three lengthwise ridges of each flank: the ring corners there are drawn out, so they cost no triangles."""
    body = sea.shell(S.BODY)
    place = {tuple(round(c, 5) for c in p): i for i, p in enumerate(body.verts)}
    begin, full, fade, end = RIDGE_SPAN
    for st in table:
        out = 1 + (RIDGE_OUT - 1) * min(_ramp(st.s, begin, full), _ramp(-st.s, -end, -fade))
        if out > 1:
            points = S.ring(sea, st, 16)
            axis = sea.pt(0, st.s, st.axis)
            for j in RIDGE_CORNERS:
                body.verts[place[tuple(round(c, 5) for c in points[j])]] = axis + (points[j] - axis) * out


def _mouth_warp(table):
    """Turns the two corners of each flank round the front of the head to the heights of the mouth's two lips."""
    def warp(s, j):
        left = j < 8
        k = j if left else 15 - j
        share = _ramp(-s, -WARP_FADE, -MOUTH_END)
        if not share or k not in (MOUTH_CORNER, MOUTH_CORNER + 1):
            return 0.0
        st = S.at(table, s)
        z = MOUTH_Z + (MOUTH_HALF if k == MOUTH_CORNER else -MOUTH_HALF)
        h = (z - st.axis) / (st.top - st.axis if z > st.axis else st.axis - st.bot)
        angle = acos(max(-1.0, min(1.0, S._super(h, 4.0 / st.p))))
        return ((angle if left else 2 * pi - angle) - 2 * pi * (j + .5) / 16) * share

    return warp


def _front_mouth(sea):
    """The wide straight mouth across the front: the flat face of the head is split along the two lips."""
    body = sea.shell(S.BODY)
    front = min(v.y for v in body.verts)
    index = next(i for i, f in enumerate(body.faces) if len(f) == 16 and all(body.verts[v].y < front + 1e-6 for v in f))
    loop = body.faces[index]
    height = lambda v: body.verts[v].z
    upper, lower = sorted(loop, key=height, reverse=True), sorted(loop, key=height)
    lip = [v for v in loop if abs(height(v) - (MOUTH_Z + MOUTH_HALF) * sea.length) < 1e-4]
    low = [v for v in loop if abs(height(v) - (MOUTH_Z - MOUTH_HALF) * sea.length) < 1e-4]
    keep = lambda wanted: [v for v in loop if v in wanted]
    body.faces[index] = keep(set(lip) | set(low))
    body.colours[index] = S.BLACK
    top = keep(set(upper[:upper.index(lip[0]) + 1]) | set(lip))
    bottom = keep(set(lower[:lower.index(low[0]) + 1]) | set(low))
    body.faces.extend((top, bottom))
    body.colours.extend((BLUE_GREY, SPOT))


def _whale_fins(sea, spine):
    dorsal = [(.475, .050, .600, .050, .022), (.515, .110, .605, .092, .014), (.555, .150, .598, .132, .008), (.582, .168, .590, .164, .002)]
    second = [(.705, .034, .742, .032, .007), (.722, .056, .746, .046, .004), (.738, .063, .744, .061, .001)]
    anal = [(.735, -.026, .770, -.028, .006), (.752, -.050, .773, -.042, .003), (.768, -.056, .774, -.054, .001)]
    tail = [(.958, -.092, .966, -.090, .002), (.920, -.072, .955, -.060, .007), (.884, -.040, .935, -.020, .015),
            (.868, 0, .915, .006, .020), (.890, .045, .940, .030, .017), (.925, .095, .968, .075, .011), (.958, .135, .990, .120, .006),
            (.996, .165, 1.000, .160, .002)]
    for name, spec in ((DORSAL, dorsal), (DORSAL2, second), (ANAL, anal), (TAIL, tail)):
        _midline(sea, spine, name, spec, BLUE_GREY)
    _pair_blade(sea, spine, PECTORAL, [((.070, .235, -.034), (.068, .350, -.040), .022), ((.130, .275, -.052), (.122, .370, -.058), .015),
                                         ((.182, .335, -.066), (.170, .395, -.070), .009), ((.222, .420, -.080), (.214, .430, -.080), .002)],
                (BLUE_GREY, SPOT), (.085, .29, -.038), (.222, .42, -.08))
    _pair_blade(sea, spine, "Pelvic", [((.012, .60, -.040), (.012, .655, -.040), .010), ((.050, .63, -.062), (.046, .662, -.062), .005),
                                       ((.066, .665, -.072), (.063, .670, -.072), .0015)],
                (BLUE_GREY, SPOT), (.016, .625, -.042), (.066, .665, -.072), 1)


def whale_shark(ident):
    sea = S.Sea(ident, WHALE_L)
    table = S.stations(WHALE, 2.3)
    spine = sea_rig.Spine(sea, [0, .2, .36, .50, .62, .72, .80, .88], lambda s: 0.0)
    cuts = [c for a in GILLS for c in (a, a + GILL_W)] + [c for a in BARS for c in (a, a + BAR_W)] + list(SPOT_CUTS) + [MOUTH_END]
    cuts += [a + (.09 + BAR_W) / 2 for a in BARS[:-1]]
    full = S.refine(table, cuts)
    sea.add(S.body(sea, full, _whale_coat, 16, warp=_mouth_warp(table)), spine.skin)
    _front_mouth(sea)
    _ridges(sea, full)
    _spots(sea, full)
    head = sea_rig.rigid(spine.names[0])
    S.eyes(sea, S.BODY, .036, .008, .0062, S.BLACK, S.BLACK, head)
    _whale_fins(sea, spine)
    return _clips(sea, spine, .08, .3, 60, 96)
