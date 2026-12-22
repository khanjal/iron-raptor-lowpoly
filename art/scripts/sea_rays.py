"""The reef manta ray: one closed loft from wing tip to wing tip, two head lobes and a whip tail. Sizes are in docs/assets/briefs/sea-life.md.

The tables are in metres with y = 0 at the front of the mouth; the model is moved so its origin is under the middle of the disc.
"""

from math import cos, pi, sin

import sea_rig
import sea_shapes as S

MIDDLE = .75                         # metres behind the mouth: the origin
BACK, SHOULDER, BELLY = "alien_dark", S.IVORY, S.PORCELAIN
# (x from the middle, leading y, trailing y, thickness, mouth gap, patch front y, patch back y); no patch where the last two are None
WING = [(0.0, .05, 1.45, .40, .11, None, None), (.18, .06, 1.45, .38, .10, .17, .30), (.22, .08, 1.44, .36, .006, .17, .38),
        (.36, .16, 1.42, .29, .006, .24, .66), (.60, .32, 1.32, .19, .006, .42, .76), (.80, .44, 1.21, .14, .006, .58, .66),
        (.95, .52, 1.14, .11, .006, None, None), (1.30, .76, 1.10, .06, .004, None, None), (1.55, .95, 1.12, .035, .003, None, None),
        (1.70, 1.10, 1.17, .015, .002, None, None)]
PROFILE = ((0.0, 0.0), (.08, .55), (.16, .75), (.35, 1.0), (.62, .72), (.85, .32), (1.0, 0.0))     # (share of the chord, of the thickness)
LOWER = (.83, .62, .48, .40, .32, .24, .16, .08)           # where the underside's lines cross the chord, back to front
TIP = 1.70
TOP_PATCH, TRAIL_EDGE, MOUTH = 1, 5, 14                    # faces round a section
GILLS = (8, 9, 10, 11, 12)
TAIL_ROWS = [(1.30, .050), (1.50, .042), (1.75, .022), (2.10, .013), (2.57, .003)]
JOINTS = (.25, .55, .95, 1.30, TIP)                        # the wing bones
LAG = .6                             # radians each wing bone trails the one inside it
LIFT = (8.0, 17.0, 27.0, 35.0)       # degrees of each wing bone's swing
TAIL_BONES = 4


def _at(x, y, z):
    return S.V((x, y - MIDDLE, z))


def _profile(f):
    for (a, va), (b, vb) in zip(PROFILE, PROFILE[1:]):
        if f <= b:
            return va + (vb - va) * (f - a) / (b - a)
    return 0.0


def _section(x, row):
    _, lead, trail, thick, gap, front, back = row
    chord = trail - lead
    droop = -.05 * (x / TIP) ** 2

    def point(f, side):
        return _at(x, lead + f * chord, droop + side * _profile(f) * thick / 2)

    top = (.15, .35) if front is None else ((front - lead) / chord, (back - lead) / chord)
    upper = [point(f, 1) for f in (*top, .62, .85)]
    lower = [point(f, -.8) for f in LOWER]
    return [_at(x, lead, droop + gap / 2), *upper, _at(x, trail, droop), *lower, _at(x, lead, droop - gap / 2)]


def _rows():
    return [(-row[0], row) for row in WING[:0:-1]] + [(row[0], row) for row in WING]


def _face_colour(rows, i, j):
    """The colour of face j of the stretch after section i; the two end caps lie outside every patch."""
    if not 0 <= i < len(rows) - 1:
        return BACK
    (x_in, row_in), (x_out, row_out) = rows[i], rows[i + 1]
    middle = abs(x_in + x_out) / 2
    if j == MOUTH:
        return S.BLACK if middle < .23 else BACK
    if j == TOP_PATCH and row_in[5] is not None and row_out[5] is not None:
        return SHOULDER
    if j < TRAIL_EDGE or j == TRAIL_EDGE and middle > .35:
        return BACK
    return BELLY


def _disc():
    rows = _rows()
    return S.loft(S.BODY, [_section(x, row) for x, row in rows], lambda i, j: _face_colour(rows, i, j))


def _underside(sh):
    """Five gill slits a side and a handful of dark spots, cut into the belly."""
    def face(x, j):
        rows = [r for r in _rows() if r[0] * x >= 0]
        inner = next((a, b) for a, b in zip(rows, rows[1:]) if a[0] <= x <= b[0])
        points = [_section(x_, row) for x_, row in inner]
        centre = sum((points[n][k] for n in (0, 1) for k in (j, j + 1)), S.V()) / 4
        return S.hit(sh, S.V((centre.x, centre.y, -2.0)), S.Z)[2]

    for side in (1, -1):
        for j in GILLS:
            S.spot(sh, face(side * .29, j), S.METAL, (.46, .11), axes=(S.X, S.Y))
        for x, j, size in ((.12, 6, .20), (.29, 7, .28), (.48, 8, .16), (.48, 12, .12), (.12, 8, .12), (.29, 6, .14)):
            S.spot(sh, face(side * x, j), S.METAL, (size, size * 1.4), axes=(S.X, S.Y))


def _lobe():
    """A head lobe: a paddle curling in and down ahead of the mouth's corner."""
    rows = [((.25, .20, .07), (.25, .20, -.08), .07), ((.255, .03, .065), (.27, .03, -.095), .055), ((.235, -.12, .025), (.265, -.11, -.12), .045),
            ((.200, -.23, -.035), (.225, -.23, -.115), .028), ((.175, -.28, -.070), (.185, -.28, -.095), .010)]
    return S.blade("lobe", [(_at(*a), _at(*b), t) for a, b, t in rows], (1, 0, 0), BACK, BELLY)


def _eyes(sea, sh, skin):
    out = S.V((.70, -.62, .34)).normalized()
    point, _, _ = S.hit(sh, _at(.335, .215, .035) + out, -out)
    left = S.eye("eye_L", point, out, .045, S.BLACK, S.BLACK, sh, S.DARK_GREY)
    sea.add(left, skin)
    sea.add(S.mirrored(left, "eye_R"), skin)


def _tail(sea):
    stations = [S.Station(y - MIDDLE + .5, r, -r, r) for y, r in TAIL_ROWS]
    return S.body(sea, stations, lambda s, band: BACK, 6, name="tail", kind=S.FIN, on=S.BODY)


def _dorsal():
    rows = [((1.34, .030), (1.62, .020), .040), ((1.45, .095), (1.62, .070), .022), ((1.57, .140), (1.60, .130), .006)]
    return S.blade("dorsal", [(_at(0, a, b), _at(0, c, d), t) for (a, b), (c, d), t in rows], S.X, BACK, on="tail")


def _bones(sea):
    """The wing, lobe and tail chains; returns the skins of the disc and the tail."""
    body = sea_rig.rigid(sea_rig.BODY_BONE)
    wings = {}
    for side, tag in ((1, "L"), (-1, "R")):
        points = [_at(side * x, .80, 0) for x in JOINTS]
        wings[tag] = sea_rig.limb(sea, f"Wing_{tag}", points, sea_rig.BODY_BONE, body)
    ys = [1.40 + (2.57 - 1.40) * i / TAIL_BONES for i in range(TAIL_BONES + 1)]
    tail = sea_rig.limb(sea, "Tail", [_at(0, y, 0) for y in ys], sea_rig.BODY_BONE, body)
    return (lambda co: wings["L" if co.x > 0 else "R"](co)), tail


def _motion(share):
    """The swim, at `share` of its size: the wings beat with a wave running from root to tip and front to back, the body heaving against them."""
    def pose(p, t):
        w = 2 * pi * t
        p.move(sea_rig.BODY_BONE, (0, 0, -.07 * share * sin(w - .3)))
        for side, tag in ((1, "L"), (-1, "R")):
            before = 0.0
            for i, size in enumerate(LIFT):
                angle = share * size * (.14 + sin(w - LAG * i))
                p.turn(f"Wing_{tag}{i}", (0, 1, 0), -side * (angle - before))
                p.turn(f"Wing_{tag}{i}", (1, 0, 0), 3 * share * cos(w - LAG * i))
                before = angle
            p.turn(f"Lobe_{tag}", (0, 0, 1), side * 5 * share * sin(w - 1.2))
        for i in range(TAIL_BONES):
            p.turn(f"Tail{i}", (1, 0, 0), 3.5 * share * sin(w - 1.0 - .6 * i))
    return pose


def manta(ident):
    sea = S.Sea(ident, 1.0)
    sea.centred = True
    disc_skin, tail_skin = _bones(sea)
    body = sea_rig.rigid(sea_rig.BODY_BONE)
    disc = sea.add(_disc(), disc_skin)
    _underside(disc)
    _eyes(sea, disc, body)

    def lobe_skin(tag):
        side = 1 if tag == "L" else -1
        return sea_rig.limb(sea, f"Lobe_{tag}", [_at(side * .25, .18, 0), _at(side * .18, -.28, -.08)], sea_rig.BODY_BONE, body)

    S.pair(sea, _lobe(), lobe_skin)
    sea.add(_tail(sea), tail_skin)
    sea.add(_dorsal(), tail_skin)
    sea.clips = [("Swim", _motion(1.0), 60, sea_rig.FPS), ("Idle", _motion(1 / 3), 96, sea_rig.FPS)]
    return sea
