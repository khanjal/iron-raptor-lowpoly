"""The West Indian manatee. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import pi, sin

import sea_curve as C
import sea_rig
import sea_shapes as S
import sea_whales

MANATEE_L = 3.0
N = 16
HIDE, PALE, CREASE, NAIL = "rock", "fur_grey", "grey_cat", "horn_cream"
NOSTRIL = "metal_dark"
PADDLE_ARM = "Flipper_"              # the flippers' bones, followed by L or R and the joint
# the two halves of the split upper lip are swellings of the snout's own rings: per front station (how far forward, how much drawn out)
SWELL = ((.006, 1.10), (.009, 1.16), (.003, 1.10))
CLEFT = .006                         # how far the middle of the lip is set back between them
LIP_BANDS, UNDER = range(4, 7), (7, 8)        # the flank faces of a ring that swell, and the two ring corners either side of the cleft
# the bristles, as dots on a lip: (x, z)
DOTS = ((.022, -.072), (.040, -.082), (.024, -.094), (.038, -.100), (.050, -.092))
# a nostril seen from above, a crescent: (x, s)
CRESCENT = ((.010, .014), (.015, .021), (.023, .023), (.030, .019))
# the body: a drooping square snout, a thick neck, a fat trunk and a narrow tail stock
MANATEE = ((0, -.064, -.096, .024), (.009, -.052, -.108, .044), (.024, -.033, -.114, .058), (.060, .006, -.098, .060), (.105, .046, -.086, .066), (.160, .068, -.088, .084),
           (.230, .086, -.104, .104), (.330, .112, -.124, .130), (.450, .124, -.132, .142), (.570, .108, -.120, .128), (.670, .080, -.092, .098),
           (.750, .048, -.058, .062), (.810, .022, -.034, .038), (.850, .006, -.018, .012))
# the tail: one round flat paddle: (s, top, bottom, half width)
PADDLE = ((.775, .012, -.026, .032), (.810, .010, -.022, .074), (.855, .006, -.020, .112), (.905, .004, -.018, .128), (.950, .002, -.016, .116),
          (.982, .000, -.014, .086), (1.0, -.003, -.011, .040))
CREASES = (.130, .175, .215)         # the folds of the neck
CREASE_HALF = .005
SPINE_AT = (0, .20, .36, .50, .62, .73, .84)


def _coat(s, band):
    if band >= 3 and any(abs(s - at) < CREASE_HALF for at in CREASES):
        return CREASE
    return PALE if band >= 6 or s < .045 else HIDE


def _table():
    table = S.stations(MANATEE, 2.3)
    for st in table[:4]:
        st.p = st.low = 3.6
    table = S.refine(table, [at + side * CREASE_HALF for at in CREASES for side in (-1, 1)] + [.085, .39, .51])
    for st in table:
        if st.s in [at + side * CREASE_HALF for at in CREASES for side in (-1, 1)]:
            st.w, st.top = st.w * 1.02, st.top + .002
    return table


def _face(sea, head):
    body = sea.shell(S.BODY)
    for side in (1, -1):
        crescent = [sea.pt(side * x, s, 0) for x, s in CRESCENT]
        C.top_line(body, [(p.x, p.y) for p in crescent], .0065 * sea.length, NOSTRIL)
    lip = [sea.pt(0, s, z) for s, z in ((.040, -.085), (.056, -.080), (.074, -.073))]
    S.line(body, [(p.y, p.z) for p in lip], .007 * sea.length, NOSTRIL)
    _bristles(sea)
    S.eyes(sea, S.BODY, .100, .002, .0100, S.BLACK, S.BLACK, head)


def _lips(sea, table):
    """The split upper lip: the lower sides of the front rings swell a little forward and out, the middle of the lip stays back."""
    body = sea.shell(S.BODY)
    place = {tuple(round(c, 5) for c in p): i for i, p in enumerate(body.verts)}
    for st, (forward, out) in zip(table, SWELL):
        points = S.ring(sea, st, N)
        axis = sea.pt(0, st.s, st.axis)
        for j, p in enumerate(points):
            here = place[tuple(round(c, 5) for c in p)]
            if j in UNDER:
                body.verts[here] = p + S.V((0, CLEFT * sea.length, 0))
            elif (j if j < N // 2 else N - 1 - j) in LIP_BANDS:
                body.verts[here] = S.V((p.x * out, p.y - forward * sea.length, axis.z + (p.z - axis.z) * out))


def _bristles(sea):
    """Short bristles, only dots in the skin of the lips."""
    body = sea.shell(S.BODY)
    taken = set()
    for x, z in DOTS:
        for side in (1, -1):
            found = S.hit(body, sea.pt(side * x, -.5, z), S.Y)
            if found and found[2] not in taken:
                taken.add(found[2])
                S.inset(body, found[2], .42, CREASE)


def _flipper(sea):
    spec = [((.075, .215, -.066), (.085, .300, -.072), .044), ((.140, .232, -.096), (.130, .322, -.102), .030),
            ((.178, .262, -.116), (.162, .346, -.122), .022), ((.200, .300, -.126), (.184, .352, -.128), .014),
            ((.210, .326, -.129), (.200, .350, -.129), .008)]
    rows = sea_whales.rows(sea, spec)
    return S.blade("flipper", rows, (.5, 0, 1), HIDE)


def _nails(sea, skins):
    for i, (x, s) in enumerate(((.206, .308), (.212, .325), (.210, .341))):
        nail = sea_whales.knob(f"nail{i}_L", "flipper_L", sea.pt(x - .006, s, -.127), (1.0, -.1, .25), .0075 * sea.length,
                               .0070 * sea.length, NAIL, 5)
        sea.add(nail, skins["L"])
        other = S.mirrored(nail, f"nail{i}_R")
        other.on = "flipper_R"
        sea.add(other, skins["R"])


def _fore(sea, spine):
    skins = {}
    for side, tag in ((1, "L"), (-1, "R")):
        points = [sea.pt(side * .085, .258, -.072), sea.pt(side * .150, .290, -.108), sea.pt(side * .208, .338, -.129)]
        skins[tag] = sea_rig.limb(sea, f"{PADDLE_ARM}{tag}", points, spine.bone_at(.258), spine.skin)
    S.pair(sea, _flipper(sea), skins.get)
    _nails(sea, skins)


def _stroke(spine, amp, scull):
    """A slow wave up and down that grows towards the paddle, the flippers sculling."""
    def pose(p, t):
        sea_rig.wave(p, t, spine, "z", sea_rig.envelope(amp * spine.sea.length), .6)
        p.turn(spine.names[-1], (1, 0, 0), -amp * 130 * sin(2 * pi * t - 2 * pi * .85))
        for side, tag in ((1, "L"), (-1, "R")):
            p.turn(f"{PADDLE_ARM}{tag}0", (0, 0, 1), side * scull * sin(2 * pi * t))
            p.turn(f"{PADDLE_ARM}{tag}1", (0, 0, 1), side * scull * sin(2 * pi * t - 1.0))
    return pose


def manatee(ident):
    sea = S.Sea(ident, MANATEE_L)
    table = _table()
    spine = sea_rig.Spine(sea, SPINE_AT, lambda s: -.006)
    head = sea_rig.rigid(spine.names[0])
    sea.add(S.body(sea, table, _coat, N, cap=PALE), spine.skin)
    _lips(sea, table)
    _face(sea, head)
    sea.add(S.body(sea, S.stations(PADDLE, 2.0), lambda s, band: PALE if band >= 6 else HIDE, N, name="tail", kind=S.FIN, on=S.BODY, cap=HIDE),
            spine.skin)
    _fore(sea, spine)
    sea.clips = [("Swim", _stroke(spine, .06, 12), 72, sea_rig.FPS), ("Idle", _stroke(spine, .012, 5), 120, sea_rig.FPS)]
    return sea
