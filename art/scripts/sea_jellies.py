"""The compass and barrel jellyfish (metres), on the moon jellyfish's bell rig (sea_soft.py). Sizes are in docs/assets/briefs/sea-life.md."""

from math import atan2, cos, pi, sin

import sea_rig
import sea_shapes as S
import sea_soft

V, TAU = S.V, 2 * pi
BELL, RAY, LAPPET, TENTACLE, ARM_PALE, ARM_EDGE = "clear_glass", "brown_coat", "dark_brown", "horn_cream", "cream", "tan"
STOMACH = "stomach"
B_BELL, B_RIM, B_ARM, B_FRILL, B_TIP = "clear_glass", "alien_violet", "porcelain", "linen", "tile_blue"
RAYS = 16
# the bell, from just below the crown to the rim: (radius, height), then the inner skin back up
COMPASS_OUTER = ((.036, .098), (.078, .088), (.114, .068), (.139, .040), (.150, .008))
COMPASS_INNER = ((.140, .006), (.112, .040), (.066, .064), (.030, .076))
BARREL_OUTER = ((.056, .197), (.108, .172), (.150, .128), (.180, .074), (.192, .030), (.196, 0.0))
BARREL_INNER = ((.180, .002), (.166, .040), (.136, .092), (.090, .134), (.044, .156))


def _ray_angles(spread):
    """The sixty-four corners round a row of the compass bell: each sixteenth holds a V whose two arms stand `spread` of a sixteenth apart."""
    half = .07                                  # of a sixteenth, an arm's half width
    out = []
    for k in range(RAYS):
        out += [TAU * (k + u) / RAYS for u in (.5 - spread - half, .5 - spread + half, .5 + spread - half, .5 + spread + half)]
    return out


def _bell(sea, outer, inner, apex, inner_apex, colour):
    """A closed bell, outside and inside. outer and inner rows are lists of corner lists; colour(stretch, j) paints the outer stretch after row."""
    n = len(outer[0])
    rows = outer + inner
    top, low = V((0, 0, apex)), V((0, 0, inner_apex))
    faces = [(colour(-1, j), [top, rows[0][j], rows[0][(j + 1) % n]]) for j in range(n)]
    faces += [(colour(len(rows), j), [low, rows[-1][(j + 1) % n], rows[-1][j]]) for j in range(n)]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        faces += [(colour(i, j), S._handed([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])) for j in range(n)]
    for k, name in enumerate(sea_soft._rim_names()):
        sea.bones.append((name, sea_soft._direction(k) * (outer[-1][0].xy.length * .5) + V((0, 0, apex * .65)), sea_rig.BODY_BONE))
    radius = outer[-1][0].xy.length

    def skin(co):
        k = sea_soft._smooth(((co.x * co.x + co.y * co.y) ** .5 - radius * .3) / (radius * .6))
        out = {b: w * k for b, w in sea_soft._round_skin(sea_soft._rim_names(), atan2(co.x, co.y) % TAU).items()}
        out[sea_rig.BODY_BONE] = 1 - k
        return out

    sea.add(S.make_shell(S.BODY, faces), skin)


def _row(radius, z, angles, notch=None):
    pts = []
    for j, a in enumerate(angles):
        cut = notch(j) if notch else 0.0
        pts.append(V((radius * (1 - cut) * sin(a), radius * (1 - cut) * cos(a), z + .15 * cut)))
    return pts


def _compass_colour(stretch, j):
    """The V of each sixteenth is brown, its point towards the crown, a dark lappet at the rim; the inside stays clear."""
    part = j % 4
    if stretch == len(COMPASS_OUTER) - 1:          # the rim band, between outside and inside
        return LAPPET if part in (1, 3) else RAY
    if stretch == 0:                               # where the two arms of a V meet
        return RAY if part < 3 else BELL
    if 0 < stretch < len(COMPASS_OUTER) - 1:
        return RAY if part in (0, 2) else BELL
    return BELL


def _compass_bell(sea):
    spreads = (.07, .10, .15, .20, .24)
    notch = (.045, 0.0, 0.0, .045)
    outer = [_row(r, z, _ray_angles(s), (lambda j: notch[j % 4]) if i == len(spreads) - 1 else None)
             for i, ((r, z), s) in enumerate(zip(COMPASS_OUTER, spreads))]
    inner_spreads = (.24, .20, .15, .10)
    inner = [_row(r, z, _ray_angles(s), (lambda j: notch[j % 4]) if i == 0 else None)
             for i, ((r, z), s) in enumerate(zip(COMPASS_INNER, inner_spreads))]
    _bell(sea, outer, inner, .102, .080, _compass_colour)


def _stomach(sea, z, radius, high, colour):
    rows = [V((0, 0, z - high)), V((0, 0, z - high * .4)), V((0, 0, z + high * .3)), V((0, 0, z + high * .55))]
    sea.add(sea_soft._tube(STOMACH, rows, (radius * .35, radius, radius * .72, radius * .2), colour, 8, S.BODY),
            sea_rig.rigid(sea_rig.BODY_BONE))


def _tentacle_skin(group, angle, drop):
    upper, lower = f"Ten{group}a", f"Ten{group}b"

    def skin(co):
        if co.z > -.010:
            k = sea_soft._smooth(-co.z / .010)
            out = {b: w * (1 - k) for b, w in sea_soft._round_skin(sea_soft._rim_names(), angle).items()}
            out[upper] = k
            return out
        return sea_rig.between([-drop * .3, -drop * .75], [upper, lower], co.z)

    return skin


def _compass_tentacles(sea):
    """Twelve long thin tentacles hung from the rim, mirrored in pairs."""
    drop = .240
    for k, name in enumerate(sea_soft._rim_names()):
        out = sea_soft._direction(k)
        sea.bones.append((f"Ten{k}a", out * .145 + V((0, 0, .008)), name))
        sea.bones.append((f"Ten{k}b", out * .150 + V((0, 0, -drop * .5)), f"Ten{k}a"))
    for i in range(6):
        a = TAU * (i + .5) / 12
        out = V((sin(a), cos(a), 0))
        side = V((out.y, -out.x, 0))
        path = [out * .1280 + V((0, 0, .0300))]
        for step, (r, z) in enumerate(((.152, -.035), (.150, -.085), (.155, -.135), (.152, -.185), (.156, -drop))):
            path.append(out * r + side * (.006 * sin(step * 2.1 + i)) + V((0, 0, z)))
        radii = (.0030, .0024, .0020, .0017, .0013, .0005)
        tentacle = sea_soft._tube(f"tentacle{i}_L", path, radii, TENTACLE, 3, S.BODY)
        sea.add(tentacle, _tentacle_skin(round(a / (TAU / 8)) % 8, a, drop))
        sea.add(S.mirrored(tentacle, f"tentacle{i}_R"), _tentacle_skin((8 - round(a / (TAU / 8))) % 8, TAU - a, drop))


def _arm_skin(names, levels):
    def skin(co):
        if co.z > levels[0]:
            return {sea_rig.BODY_BONE: 1.0}
        return sea_rig.between([levels[3], levels[2], levels[1]], names[::-1], co.z)

    return skin


def _arm_bones(sea, chains, out_at, levels):
    """The four chains of three bones the mouth arms hang on."""
    for n in chains:
        a = TAU * (n + .5) / 4
        out = V((sin(a), cos(a), 0))
        parent = sea_rig.BODY_BONE
        for i in range(3):
            name = f"Frill{n}_{i}"
            sea.bones.append((name, out * out_at + V((0, 0, levels[i])), parent))
            parent = name


def _compass_arms(sea):
    """Four long frilly ribbons from under the middle: each a flat four-cornered loft whose edges wave in and out."""
    levels = (.060, .010, -.080, -.190)
    _arm_bones(sea, range(4), .030, levels)
    path = ((.012, .066), (.024, .040), (.034, .012), (.042, -.028), (.046, -.070), (.042, -.112), (.046, -.154), (.042, -.196),
            (.050, -.232), (.056, -.262))
    wide = (.008, .019, .014, .020, .015, .019, .013, .015, .008, .001)          # narrow enough that no two ribbons meet
    for n in range(2):
        a = TAU * (n + .5) / 4
        out = V((sin(a), cos(a), 0))
        across = V((out.y, -out.x, 0))
        sections = []
        for i, ((r, z), w) in enumerate(zip(path, wide)):
            mid = out * r + across * (.008 * sin(i * .9)) + V((0, 0, z))
            wavy = out * (.008 if i % 2 else -.008)
            sections.append([mid + across * w + wavy, mid + out * .006, mid - across * w + wavy, mid - out * .006])
        frill = S.loft(f"frill{n}_L", sections, lambda i, j: ARM_EDGE if j in (0, 1) and i % 2 else ARM_PALE, on=STOMACH)
        sea.add(frill, _arm_skin([f"Frill{n}_{i}" for i in range(3)], levels))
        sea.add(S.mirrored(frill, f"frill{n}_R"), _arm_skin([f"Frill{3 - n}_{i}" for i in range(3)], levels))


def _barrel_bell(sea):
    n = 32
    angles = [TAU * j / n for j in range(n)]

    def notch(j):
        return .035 if j % 2 else 0.0

    outer = [_row(r, z, angles, notch if i == len(BARREL_OUTER) - 1 else None) for i, (r, z) in enumerate(BARREL_OUTER)]
    inner = [_row(r, z, angles, notch if i == 0 else None) for i, (r, z) in enumerate(BARREL_INNER)]
    low = len(BARREL_OUTER) - 2

    def colour(stretch, j):
        if stretch in (low, low + 1):
            return B_RIM if stretch == low + 1 or min(j, n - 1 - j) % 2 else B_TIP
        return B_BELL

    _bell(sea, outer, inner, .208, .164, colour)


FRILL_LIFT = {1: .34, 3: -.34}                      # of a ragged section's corners, how far every other outer one rides up or down


def _frill_corner(j, ragged):
    """How far corner j stands out and rides up, in shares of the section's radius."""
    if not ragged:
        return .9, 0.0
    return 1.0 if j % 2 else .42, FRILL_LIFT.get(j % 4, 0.0)


def _frill_colour(i, j):
    if i >= CLUB:
        return B_TIP
    return B_FRILL if j % 2 else B_ARM


def _frill_ring(centre, radius, turn, ragged):
    """An eight-sided section of a mouth arm: ragged, every other corner stands out and rides up or down; else a plain round one."""
    pts = []
    for j in range(8):
        a = turn + TAU * j / 8
        out, lift = _frill_corner(j, ragged)
        pts.append(centre + V((cos(a), sin(a), 0)) * (radius * out) + V((0, 0, radius * lift)))
    return pts


# down one mouth arm: (distance from the axis, height, radius, ragged)
BARREL_ARM = ((.030, .140, .022, False), (.050, .094, .030, True), (.056, .068, .022, False), (.062, .038, .038, True), (.068, .008, .024, False),
              (.073, -.022, .042, True), (.078, -.052, .026, False), (.082, -.080, .040, True), (.085, -.106, .024, False), (.088, -.130, .034, True),
              (.090, -.156, .013, False), (.093, -.190, .025, False), (.095, -.222, .006, False))
ARM_GIRTH = .60                                     # of each section's radius, so that neighbouring arms keep a gap
CLUB = 10                                           # the stretch from which the arm is a plain club


def _barrel_arms(sea):
    """Eight thick arms in pairs on four chains of bones, fused under the stomach: ragged frills above, plain clubs below."""
    levels = (.055, .000, -.070, -.150)
    _arm_bones(sea, range(4), .050, levels)
    for k in range(4):
        a = TAU * (k + .5) / 8
        out = V((sin(a), cos(a), 0))
        chain = k // 2
        sections = [_frill_ring(out * r * 1.07 + V((0, 0, z)), w * ARM_GIRTH, i * .47 - a, ragged) for i, (r, z, w, ragged) in enumerate(BARREL_ARM)]
        arm = S.loft(f"frill{k}_L", sections, _frill_colour, on=STOMACH)
        sea.add(arm, _arm_skin([f"Frill{chain}_{i}" for i in range(3)], levels))
        sea.add(S.mirrored(arm, f"frill{k}_R"), _arm_skin([f"Frill{3 - chain}_{i}" for i in range(3)], levels))


def _moves(size, rise, tilt, arms):
    def pose(p, t):
        sea_soft._move_jelly(p, t, size, rise, tilt)
        for n in range(4):
            a = TAU * (n + .5) / 4
            axis = V((sin(a), cos(a), 0)).cross(-S.Z)
            for i in range(3):
                p.turn(f"Frill{n}_{i}", axis, -arms * (i + 1) * size * (sea_soft._pulse(t, .12 * (i + 1)) - .5))

    return pose


def compass(ident):
    sea = S.Sea(ident, .31)
    _compass_bell(sea)
    _stomach(sea, .074, .042, .020, RAY)
    _compass_tentacles(sea)
    _compass_arms(sea)
    sea.clips = [("Swim", _moves(.8, .030, 3, 2.0), 48, sea_rig.FPS), ("Idle", _moves(.3, .012, 4, 1.0), 96, sea_rig.FPS)]
    return sea


def barrel(ident):
    sea = S.Sea(ident, .40)
    _barrel_bell(sea)
    _stomach(sea, .150, .062, .048, B_FRILL)
    _barrel_arms(sea)
    sea.clips = [("Swim", _moves(.8, .040, 2, 1.2), 56, sea_rig.FPS), ("Idle", _moves(.28, .015, 3, .8), 112, sea_rig.FPS)]
    return sea
