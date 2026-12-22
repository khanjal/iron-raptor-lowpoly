"""The big whales: the orca and the humpback. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, radians, sin

import sea_mammals
import sea_rig
import sea_shapes as S

N = 16
DORSAL, FLIPPER = "dorsal", "flipper"
ORCA_L = 7.0
ORCA_BLACK = "rubber"                # plain black shows no planes
ORCA = [(0, .012, -.018, .014), (.025, .036, -.036, .040), (.06, .058, -.054, .060), (.11, .078, -.070, .078), (.18, .094, -.086, .092),
        (.28, .106, -.100, .104), (.38, .110, -.104, .106), (.48, .103, -.095, .096), (.58, .086, -.075, .076), (.68, .064, -.052, .052),
        (.78, .043, -.031, .030), (.86, .028, -.018, .016), (.92, .014, -.010, .010), (.945, .006, -.006, .004), (.955, .002, -.004, .0015)]
# the upper edge of the white, as a height on the flank (1 the top, -1 the bottom): chin, between the flippers, the lobe up the flank
ORCA_WHITE = ((0, -.05), (.04, -.12), (.10, -.14), (.17, -.22), (.22, -.55), (.26, -.72), (.36, -.72), (.44, -.55), (.56, -.52), (.60, -.30),
              (.65, .06), (.70, .20), (.725, -.05), (.76, -.62), (.80, -.95))
WHITE_END = .78
PATCH = (.115, .190)                 # the white patch above and behind the eye
# the two edges ahead of and behind the patch, running into its points so no face twists
ORCA_HIGH = ((0, .66), (.04, .55), (.115, .25), (.19, .57), (.25, .66))
ORCA_LOW = ((0, .50), (.04, .42), (.115, .24), (.19, .56), (.25, .50))
# the saddle: a swept patch behind the dorsal; where its front and rear edges cross the levels (top, upper, lower)
SADDLE_FRONT = (.48, .53, .58)
SADDLE_REAR = (.60, .62, .63)
SADDLE_HEIGHTS = (.66, .36)


def _line(table, s):
    for (a, x), (b, y) in zip(table, table[1:]):
        if s <= b:
            return x + (y - x) * max(0.0, (s - a) / (b - a))
    return table[-1][1]


def _orca_levels(s):
    """Eight heights a side: the top flat, the saddle or patch edges, the white's edge and three below it."""
    white = _line(ORCA_WHITE, s)
    high, low = _line(ORCA_HIGH, s), _line(ORCA_LOW, s)
    if PATCH[0] <= s <= PATCH[1]:
        mid = (PATCH[0] + PATCH[1]) / 2
        half = .21 * max(0.0, 1 - ((s - mid) / (PATCH[1] - mid)) ** 2) ** .5
        centre = .24 + .32 * (s - PATCH[0]) / (PATCH[1] - PATCH[0])
        high, low = centre + half + .005, centre - half
    elif SADDLE_FRONT[0] - .04 < s < SADDLE_REAR[-1] + .02:
        high, low = SADDLE_HEIGHTS
    third = max(white + .02, min(low - .05, .25))
    under = [white + (-.97 - white) * k / 4 for k in (1, 2, 3)]
    return (.92, max(high, third + .06), max(low, third + .03), third, white, *under)


def _saddle(s, band):
    """The saddle's colour in band 0 (the top), 1 or 2, split along its swept edges; None outside it."""
    if band == 0:
        return S.GREY if SADDLE_FRONT[0] < s < SADDLE_REAR[0] else None
    top, low = band - 1, band
    if SADDLE_FRONT[top] < s < SADDLE_FRONT[low]:
        return (S.GREY, ORCA_BLACK, False)
    if SADDLE_FRONT[low] < s < SADDLE_REAR[top]:
        return S.GREY
    if SADDLE_REAR[top] < s < SADDLE_REAR[low]:
        return (ORCA_BLACK, S.GREY, False)
    return None


def _orca_coat(s, band):
    if band >= 5 and s < WHITE_END:
        return S.IVORY
    if band == 2 and PATCH[0] < s < PATCH[1]:
        return S.IVORY
    saddle = _saddle(s, band) if band <= 2 else None
    return saddle or ORCA_BLACK


def knob(name, host, point, normal, r, h, colour, sides=6, fan_cap=False):
    """A low bump on the skin at `point`: its foot sunk in the host, a smaller flat top (cut into triangles when fan_cap, for marks on it)."""
    out = S.V(normal).normalized()
    across = S.X if abs(out.x) < .9 else S.Y
    u = (across - out * across.dot(out)).normalized()          # so a bump on the midline mirrors
    v = out.cross(u)
    foot, top = ([point + out * z + (u * cos(2 * pi * j / sides) + v * sin(2 * pi * j / sides)) * radius for j in range(sides)]
                 for radius, z in ((r, -.6 * h), (r * .55, h)))
    faces = [(colour, foot)]
    faces += [(colour, [foot[j], foot[(j + 1) % sides], top[(j + 1) % sides], top[j]]) for j in range(sides)]
    if fan_cap:
        centre = sum(top, S.V()) / sides + out * (h * .15)
        faces += [(colour, [top[j], top[(j + 1) % sides], centre]) for j in range(sides)]
    else:
        faces.append((colour, top))
    return S.make_shell(name, faces, S.EYE, host)


def surface(sea, s, degrees, z=0.0):
    """(point, outward) on the body at s, `degrees` round from the top on the left, seen from the axis at height z."""
    a = radians(degrees)
    out = S.V((sin(a), 0, cos(a)))
    point, _, _ = S.hit(sea.shell(S.BODY), sea.pt(0, s, z) + out * sea.length, -out)
    return point, out


def rows(sea, spec):
    """blade rows from ((x, s, z), (x, s, z), thickness)."""
    return [(sea.pt(*lead), sea.pt(*trail), thick * sea.length) for lead, trail, thick in spec]


def midline(sea, name, spec, colour):
    """A blade on the midline from (lead s, lead z, trail s, trail z, thickness)."""
    return S.blade(name, rows(sea, [((0, a, b), (0, c, d), t) for a, b, c, d, t in spec]), S.X, colour)


def flukes(sea, left, centre, top, under):
    """Level tail flukes from the left tip through the middle to the right tip."""
    right = [((-a[0], a[1], a[2]), (-b[0], b[1], b[2]), t) for a, b, t in left]
    return S.blade("flukes", rows(sea, left + [centre] + right[::-1]), S.Z, top, under)


def _side_skin(sea, spine, tag, root, tip):
    side = 1 if tag == "L" else -1
    a, b = (sea.pt(side * x, s, z) for x, s, z in (root, tip))
    return sea_rig.limb(sea, f"Flipper_{tag}", [a, a.lerp(b, .5), b], spine.bone_at(root[1]), spine.skin)


def _spine(sea, table, ss):
    return sea_rig.Spine(sea, ss, lambda s: (S.at(table, max(s, .2)).top + S.at(table, max(s, .2)).bot) / 2)


def _clips(sea, spine, amp, frames, idle_frames):
    sea.clips = [("Swim", sea_mammals.swim(spine, amp, 14, .7), frames, sea_rig.FPS),
                 ("Idle", sea_mammals.swim(spine, amp / 3, 5, .7), idle_frames, sea_rig.FPS)]
    return sea


def _mouth(sea, path, width, colour):
    """A mouth line coloured in the skin along [(s, z)], both sides."""
    S.line(sea.shell(S.BODY), [(sea.pt(0, s, z).y, sea.pt(0, s, z).z) for s, z in path], width * sea.length, colour)


def orca(ident):
    sea = S.Sea(ident, ORCA_L)
    table = S.stations(ORCA, 2.1)
    spine = _spine(sea, table, [0, .2, .34, .47, .59, .69, .79, .89])
    head = sea_rig.rigid(spine.names[0])
    cuts = [.012, .042, .085, PATCH[0], .125, .14, .152, .165, .178, PATCH[1], .22, .24, *SADDLE_FRONT, *SADDLE_REAR, .65, .70, .72, .75]
    sea.add(S.body(sea, S.refine(table, cuts), _orca_coat, N, warp=S.level_warp(N, _orca_levels, 2.1)), spine.skin)
    _mouth(sea, ((.010, -.008), (.025, -.013), (.040, -.018), (.055, -.021), (.070, -.024), (.084, -.026), (.098, -.028),
                        (.110, -.024)), .0058, S.METAL)
    S.eyes(sea, S.BODY, .108, -.001, .0075, S.BLACK, S.BLACK, head)
    dorsal = [(.400, .085, .528, .085, .020), (.424, .170, .532, .170, .013), (.452, .245, .537, .245, .008), (.476, .292, .539, .291, .005),
              (.494, .311, .537, .308, .0035), (.508, .320, .532, .318, .002)]
    sea.add(midline(sea, DORSAL, dorsal, ORCA_BLACK), spine.skin)
    left = [((.140, .984, -.002), (.134, .992, -.002), .002), ((.105, .945, -.002), (.100, .988, -.002), .005),
            ((.062, .905, -.002), (.056, .982, -.002), .008), ((.022, .886, -.001), (.018, .970, -.002), .010)]
    sea.add(flukes(sea, left, ((0, .882, 0), (0, .956, -.002), .011), ORCA_BLACK, S.IVORY), spine.skin)
    spec = [((.060, .215, -.048), (.060, .305, -.058), .022), ((.104, .228, -.068), (.098, .336, -.078), .017),
            ((.146, .255, -.088), (.132, .362, -.096), .013), ((.180, .295, -.102), (.162, .374, -.108), .009),
            ((.198, .340, -.110), (.188, .366, -.111), .004)]
    fin = S.blade(FLIPPER, rows(sea, spec), (.5, 0, 1), ORCA_BLACK)
    S.pair(sea, fin, lambda tag: _side_skin(sea, spine, tag, (.075, .26, -.055), (.19, .35, -.108)))
    return _clips(sea, spine, .08, 48, 96)


# ----------------------------------------------------------------------------------------------------------------------
# Humpback
# ----------------------------------------------------------------------------------------------------------------------
HUMP_L = 14.0
HUMP_N = 24
HUMP_BACK, PLEAT_PALE, PLEAT_LINE = "alien_dark", S.PORCELAIN, S.GREY
HUMPBACK = [(0, .010, -.022, .018), (.03, .022, -.048, .042), (.08, .034, -.074, .066), (.15, .046, -.094, .086), (.23, .060, -.106, .100),
            (.32, .072, -.110, .106), (.42, .078, -.102, .100), (.52, .076, -.084, .084), (.62, .068, -.062, .064), (.72, .050, -.042, .044),
            (.82, .032, -.026, .025), (.90, .018, -.014, .013), (.935, .008, -.008, .006), (.955, .002, -.004, .0015)]
PLEATS_END = .52
# where the white stops along each edge between the bands of the throat, from the side down: one slanting line
PLEAT_ENDS = (.34, .39, .42, .47, .49, .52)    # further apart across the wide pale strips than the lines
PLEAT_FROM = 7                       # the first band of the throat, counted from the top
LINE_IN = 3.6                        # degrees each side of a dark line is drawn in, so the lines are narrower than the pale strips
MOUTH = ((.012, -.012), (.070, -.022), (.110, -.028), (.150, -.036), (.180, -.047), (.205, -.072))
# (s, degrees from the top) of the bumps down the middle of the head, along each side of it and along the jaw
MID_KNOBS = (.030, .055, .085, .120)
SIDE_KNOBS = ((.030, 55), (.060, 50), (.095, 48), (.135, 45))
JAW_KNOBS = ((.025, 118), (.055, 114), (.090, 112), (.130, 112))


def _hump_coat(s, band):
    """The throat's pale strips and dark lines; each band's white is cut obliquely, so the outline is one slanting line."""
    if band < PLEAT_FROM:
        return HUMP_BACK
    k = band - PLEAT_FROM
    colour = PLEAT_LINE if k % 2 else PLEAT_PALE
    upper = PLEAT_ENDS[min(k, len(PLEAT_ENDS) - 1)]
    lower = PLEAT_ENDS[min(k + 1, len(PLEAT_ENDS) - 1)]
    if s < upper:
        return colour
    return (HUMP_BACK, colour, False) if s < lower else HUMP_BACK


def _pleat_warp(s, j):
    """Draw the two edges of each dark line together."""
    if s > PLEATS_END + .001:
        return 0.0
    left = j < HUMP_N // 2
    k = j if left else HUMP_N - 1 - j
    if k < PLEAT_FROM or k >= HUMP_N // 2:
        return 0.0
    turn = radians(LINE_IN if (k - PLEAT_FROM) % 2 == 0 else -LINE_IN)
    return turn if left else -turn


def _knobs(sea, skin):
    length = sea.length
    for i, s in enumerate(MID_KNOBS):
        point, out = surface(sea, s, 0)
        sea.add(knob(f"knob_mid{i}", S.BODY, point, out, .0075 * length, .0042 * length, HUMP_BACK), skin)
    for i, (s, degrees) in enumerate(SIDE_KNOBS + JAW_KNOBS):
        point, out = surface(sea, s, degrees, -.02)
        bump = knob(f"knob{i}_L", S.BODY, point, out, .0065 * length, .0036 * length, PLEAT_PALE if degrees > 100 else HUMP_BACK)
        sea.add(bump, skin)
        sea.add(S.mirrored(bump, f"knob{i}_R"), skin)


def _hump_flipper(sea):
    """Very long, with a knobbed front edge: white underneath and along the front."""
    root, span = S.V((.082, .272, -.050)), S.V((.215, .185, -.078))
    ahead = S.V((.65, -.76, 0))
    spec = []
    for i in range(17):
        u = i / 16
        chord = .066 * (.90 + .10 * sin(pi * u)) * (1 - .72 * u ** 4)
        bump = .0085 * (i % 2) if i < 16 else 0.0
        middle = root + span * u
        lead = middle + ahead * (chord / 2 + bump)
        spec.append((lead, middle - ahead * (chord / 2), .020 * (1 - .82 * u)))
    fin = S.blade(FLIPPER, rows(sea, spec), (.45, 0, 1), HUMP_BACK, S.IVORY)
    for i in range(len(spec) - 1):
        fin.colours[4 * i] = S.IVORY
    return fin, root, root + span


def _hump_flukes(sea):
    edges = (((.162, .972), (.160, .985)), ((.140, .952), (.136, .993)), ((.116, .934), (.112, .975)), ((.094, .920), (.090, .990)),
             ((.070, .908), (.067, .972)), ((.045, .899), (.043, .987)), ((.020, .892), (.019, .968)))
    left = [((a, b, -.003), (c, d, -.003), .0018 + .0012 * i) for i, ((a, b), (c, d)) in enumerate(edges)]
    return flukes(sea, left, ((0, .886, -.001), (0, .952, -.003), .011), HUMP_BACK, S.IVORY)


def _hump_back_fin(sea, spine):
    dorsal = [(.615, .055, .712, .040, .012), (.652, .074, .708, .062, .007), (.678, .085, .696, .083, .0025)]
    sea.add(midline(sea, DORSAL, dorsal, HUMP_BACK), spine.skin)
    for i, s in enumerate((.735, .775, .815)):
        point, out = surface(sea, s, 0)
        sea.add(knob(f"knuckle{i}", S.BODY, point, out, .0085 * sea.length, .0045 * sea.length, HUMP_BACK), spine.skin)


def humpback(ident):
    sea = S.Sea(ident, HUMP_L)
    table = S.stations(HUMPBACK, 2.2)
    spine = _spine(sea, table, [0, .26, .40, .52, .63, .73, .82, .89])
    head = sea_rig.rigid(spine.names[0])
    cuts = [.012, .05, .115, .19, .21, .27, *PLEAT_ENDS, .57, .77]
    sea.add(S.body(sea, S.refine(table, cuts), _hump_coat, HUMP_N, warp=_pleat_warp, cap=HUMP_BACK), spine.skin)
    _knobs(sea, head)
    _mouth(sea, MOUTH, .0048, S.BLACK)
    S.eyes(sea, S.BODY, .212, -.048, .0072, S.BLACK, S.BLACK, head)
    _hump_back_fin(sea, spine)
    sea.add(_hump_flukes(sea), spine.skin)
    fin, root, tip = _hump_flipper(sea)
    S.pair(sea, fin, lambda tag: _side_skin(sea, spine, tag, tuple(root), tuple(tip)))
    return _clips(sea, spine, .07, 72, 120)


# ----------------------------------------------------------------------------------------------------------------------
# Blue whale
# ----------------------------------------------------------------------------------------------------------------------
BLUE_L = 25.0
BLUE_N = 24
BLUE, BLUE_PALE, BLUE_UNDER, BLUE_LINE = "fabric_blue", "siding_blue", "siding_grey", "fabric_blue"
# long and slim: a flat, broad U-shaped head; (s, top, bot, halfwidth)
BLUEWHALE = [(0, .001, -.012, .012), (.012, .006, -.022, .030), (.035, .010, -.036, .047), (.075, .015, -.050, .058), (.13, .025, -.066, .067),
             (.20, .043, -.080, .073), (.29, .058, -.086, .075), (.40, .062, -.080, .071), (.50, .060, -.068, .063), (.60, .052, -.052, .050),
             (.70, .040, -.036, .035), (.80, .028, -.026, .020), (.88, .017, -.017, .012), (.93, .008, -.008, .007), (.955, .002, -.004, .0015)]
BLUE_PLEATS = 8                      # the first band of the throat, counted from the top
BLUE_TAPER_START = .29              # where the top of the pale throat starts to fall away
BLUE_PLEAT_ENDS = (.36, .42, .47, .50, .52)
BLUE_MOUTH = ((.008, -.008), (.050, -.015), (.100, -.022), (.150, -.031), (.185, -.043), (.200, -.058))
RIDGE = ((.022, .0015), (.045, .0045), (.085, .0065), (.125, .007), (.160, .006), (.185, .002))      # (s, height) along the top of the head
# mottles: (station s, band, share of the face, colour)
BLUE_MOTTLES = ((.17, 3, .65, BLUE_PALE), (.19, 1, .5, BLUE_PALE), (.24, 2, .8, BLUE_PALE), (.24, 5, .6, BLUE_PALE), (.27, 4, .75, BLUE_PALE),
                (.31, 1, .6, BLUE_PALE), (.31, 6, .8, BLUE_PALE), (.34, 3, .85, BLUE_PALE), (.38, 2, .55, BLUE_PALE), (.38, 5, .8, BLUE_PALE),
                (.42, 1, .75, BLUE_PALE), (.42, 4, .85, BLUE_PALE), (.45, 3, .6, BLUE_PALE), (.45, 6, .75, BLUE_PALE), (.49, 2, .8, BLUE_PALE),
                (.49, 5, .65, BLUE_PALE), (.53, 4, .7, BLUE_PALE), (.53, 7, .6, BLUE_PALE), (.56, 1, .8, BLUE_PALE), (.56, 3, .55, BLUE_PALE),
                (.58, 6, .7, BLUE_PALE), (.62, 2, .65, BLUE_PALE), (.62, 4, .85, BLUE_PALE), (.66, 5, .75, BLUE_PALE), (.69, 1, .6, BLUE_PALE),
                (.69, 3, .7, BLUE_PALE), (.74, 4, .65, BLUE_PALE), (.79, 2, .7, BLUE_PALE))


def _blue_coat(s, band):
    """Blue above, paler under the belly, and the throat striped with long pleats that stop on a slant."""
    if band < BLUE_PLEATS:
        return BLUE
    k = band - BLUE_PLEATS
    if s < BLUE_PLEAT_ENDS[min(k, len(BLUE_PLEAT_ENDS) - 1)]:
        return BLUE_LINE if k % 2 else BLUE_UNDER
    return BLUE_PALE if k > 1 else BLUE


def _blue_warp(s, j):
    """Draw the two edges of each dark pleat together."""
    left = j < BLUE_N // 2
    k = j if left else BLUE_N - 1 - j
    if s > BLUE_PLEAT_ENDS[-1] + .001 or k < BLUE_PLEATS or k >= BLUE_N // 2:
        return 0.0
    turn = radians(LINE_IN if (k - BLUE_PLEATS) % 2 == 0 else -LINE_IN)
    return turn if left else -turn


def _mottles(sea, table):
    body = sea.shell(S.BODY)
    mids = [(a.s + b.s) / 2 for a, b in zip(table, table[1:])]
    for s, band, size, colour in BLUE_MOTTLES:
        i = min(range(len(mids)), key=lambda k, at=s: abs(mids[k] - at))
        for j in ((band - 1) % BLUE_N, (BLUE_N - 1 - band) % BLUE_N):
            S.patch(body, i * BLUE_N + j, colour, size, S.Y, (1.0, .7, 1.1, .8, 1.0, .9))


def _taper(sea, table):
    """Cut the last stretch of each side band of the throat on the slant, so the pale runs down to a point toward the navel."""
    body = sea.shell(S.BODY)
    ends = (BLUE_TAPER_START, *BLUE_PLEAT_ENDS)
    for i, (a, b) in enumerate(zip(table, table[1:])):
        s = (a.s + b.s) / 2
        for j in range(BLUE_N):
            k = S.band_of(j, BLUE_N) - BLUE_PLEATS
            if 0 <= k < BLUE_N // 2 - BLUE_PLEATS and ends[min(k, len(ends) - 2)] < s < ends[min(k + 1, len(ends) - 1)]:
                _slant(body, i * BLUE_N + j, _blue_coat(ends[min(k + 1, len(ends) - 1)], k + BLUE_PLEATS))


def _slant(body, index, past):
    """Split a side face from its upper front corner to its lower back one and give the upper half the colour `past`."""
    face = body.faces[index]
    by_y = sorted(face, key=lambda v: body.verts[v].y)
    front, back = (sorted(half, key=lambda v: -body.verts[v].z) for half in (by_y[:2], by_y[2:]))
    n = face.index(front[0])
    turned = face[n:] + face[:n]
    halves = ([turned[0], turned[1], turned[2]], [turned[0], turned[2], turned[3]])
    upper, lower = halves if back[0] in halves[0] else halves[::-1]
    body.faces[index] = upper
    body.faces.append(lower)
    body.colours.append(body.colours[index])
    body.colours[index] = past


def _ridge(sea, table):
    """The one ridge along the middle of the flat head, ending at the blowholes."""
    rings = []
    for s, high in RIDGE:
        top = S.at(table, s).top
        rings.append([sea.pt(-.0055, s, top - .004), sea.pt(0, s, top + high), sea.pt(.0055, s, top - .004)])
    return S.loft("ridge", rings, lambda i, j: BLUE, kind=S.FIN)


def bluewhale(ident):
    sea = S.Sea(ident, BLUE_L)
    table = S.stations(BLUEWHALE, 2.3)
    for st in table[:6]:
        st.p = 3.2
    spine = _spine(sea, table, [0, .22, .36, .49, .61, .72, .81, .89])
    head = sea_rig.rigid(spine.names[0])
    full = S.refine(table, [.022, .055, .10, .165, *BLUE_PLEAT_ENDS, .555, .65, .745, .775])
    for st in full:
        st.low = 2.3                 # the flat top is the head's only; the throat keeps one section so the pleats run straight
    sea.add(S.body(sea, full, _blue_coat, BLUE_N, warp=_blue_warp, cap=BLUE), spine.skin)
    _mottles(sea, full)
    _taper(sea, full)
    _mouth(sea, BLUE_MOUTH, .0040, S.METAL)
    S.eyes(sea, S.BODY, .200, -.036, .0058, S.BLACK, S.BLACK, head)
    sea.add(_ridge(sea, table), head)
    point, out = surface(sea, .180, 0)
    sea.add(knob("blowhole", S.BODY, point, out, .011 * sea.length, .006 * sea.length, BLUE), head)
    dorsal = [(.735, .024, .790, .022, .007), (.765, .038, .792, .032, .004), (.782, .044, .794, .042, .0015)]
    sea.add(midline(sea, DORSAL, dorsal, BLUE), spine.skin)
    left = [((.128, .982, -.003), (.124, .990, -.003), .0016), ((.096, .950, -.003), (.092, .992, -.003), .004),
            ((.058, .920, -.003), (.054, .985, -.003), .006), ((.022, .899, -.002), (.018, .974, -.003), .008)]
    sea.add(flukes(sea, left, ((0, .892, -.001), (0, .958, -.003), .009), BLUE, BLUE_PALE), spine.skin)
    spec = [((.058, .255, -.052), (.058, .300, -.058), .016), ((.094, .270, -.070), (.086, .318, -.074), .011),
            ((.124, .298, -.084), (.114, .336, -.087), .007), ((.150, .338, -.094), (.144, .352, -.095), .002)]
    fin = S.blade(FLIPPER, rows(sea, spec), (.5, 0, 1), BLUE, BLUE_PALE)
    S.pair(sea, fin, lambda tag: _side_skin(sea, spine, tag, (.064, .275, -.055), (.150, .346, -.095)))
    return _clips(sea, spine, .06, 96, 144)
