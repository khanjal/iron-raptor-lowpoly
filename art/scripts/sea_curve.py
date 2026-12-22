"""Shapes for animals that sit or prop themselves up: a body lofted along a bent middle line, flippers that turn as they go, puffy pads, spikes
(whiskers, tusks) and the bones of a bent spine and of the flippers. Points are (x, y, z) in shares of the length, y forward negative.
"""

from math import cos, degrees, pi, radians, sin

from mathutils import Matrix

import sea_rig
import sea_shapes as S


def point(sea, x, y, z):
    """A point given in shares of the length, y measured from the middle of the length."""
    return sea.pt(x, y + 0.5, z)


def _up(rows, i):
    """The dorsal direction of a section: square to the middle line, up (or back where the line runs down a neck)."""
    a, b = rows[max(i - 1, 0)], rows[min(i + 1, len(rows) - 1)]
    along = S.V((0, b[0] - a[0], b[1] - a[1])).normalized()
    return S.V((0, -along.z, along.y))


def _section(sea, rows, i, n):
    y, z, up, down, wide, power = rows[i]
    out = _up(rows, i)
    ring = []
    for j in range(n):
        t = 2 * pi * (j + 0.5) / n
        c = cos(t)
        rise = (up if c > 0 else down) * S._super(c, power)
        ring.append(point(sea, wide * S._super(sin(t), power), y, z) + out * (rise * sea.length))
    return ring


def loft(sea, rows, n, coat, nose, tail, swell=None):
    """The body through rows of (y, z, height above the line, depth below it, half width, superellipse power). coat(i, band) colours the stretch after
    row i; nose and tail colour the two ends. swell(i, j, point) moves point j of row i (the low swellings of a muzzle)."""
    sections = [_section(sea, rows, i, n) for i in range(len(rows))]
    if swell:
        sections = [[swell(i, j, p) for j, p in enumerate(ring)] for i, ring in enumerate(sections)]
    def colour(i, j):
        if i < 0:
            return nose
        return tail if i >= len(rows) - 1 else coat(i, S.band_of(j, n))

    return S.loft(S.BODY, sections, colour, on="")


def along(sea, rows, co):
    """The row number (with a share towards the next) of the place on the middle line nearest to co."""
    p = S.V((0, co.y, co.z))
    line = [point(sea, 0, row[0], row[1]) for row in rows]
    best = None
    for i, (a, b) in enumerate(zip(line, line[1:])):
        k = max(0.0, min(1.0, (p - a).dot(b - a) / (b - a).length_squared))
        far = (p - a.lerp(b, k)).length
        if best is None or far < best[0]:
            best = (far, i + k)
    return best[1]


def spine(sea, rows, bones, stretch):
    """Add the bones (name, y, z, parent) and return the skin: each point follows the two of `stretch` (bone, row number) nearest along the body."""
    for name, y, z, parent in bones:
        sea.bones.append((name, point(sea, 0, y, z), parent))
    names = [name for name, _ in stretch]
    centres = [at for _, at in stretch]
    return lambda co: sea_rig.between(centres, names, along(sea, rows, co))


def paddle(sea, name, spec, top, under):
    """A flipper through sections (leading (x, y, z), trailing (x, y, z), thickness, the way its upper side faces), root to tip."""
    sections = []
    for lead, trail, thick, up in spec:
        a, b = point(sea, *lead), point(sea, *trail)
        middle, lift = a.lerp(b, 0.35), S.V(up).normalized() * (thick * sea.length / 2)
        sections.append([a, middle + lift, b, middle - lift])
    faces = [(top, sections[0]), (top, sections[-1])]
    for a, b in zip(sections, sections[1:]):
        for j, colour in enumerate((top, top, under, under)):
            k = (j + 1) % 4
            faces.append((colour, [a[j], a[k], b[k], b[j]]))
    return S.make_shell(name, faces, S.FIN, S.BODY)


def spike(sea, name, host, path, radius, colour, sides=4):
    """A tapering spike along the points of path (shares of L), from its sunk root to its point: whiskers and tusks."""
    pts = [point(sea, *p) for p in path]
    rings = []
    for i, p in enumerate(pts[:-1]):
        ahead = (pts[i + 1] - pts[max(i - 1, 0)]).normalized()
        u = ahead.cross(S.X if abs(ahead.x) < 0.9 else S.Y).normalized()
        v = ahead.cross(u)
        r = radius * sea.length * (1 - 0.75 * i / max(len(pts) - 2, 1) if len(pts) > 2 else 1)
        rings.append([p + (u * cos(2 * pi * j / sides) + v * sin(2 * pi * j / sides)) * r for j in range(sides)])
    faces = [(colour, rings[0])]
    for a, b in zip(rings, rings[1:]):
        faces += [(colour, [a[j], a[(j + 1) % sides], b[(j + 1) % sides], b[j]]) for j in range(sides)]
    faces += [(colour, [rings[-1][j], rings[-1][(j + 1) % sides], pts[-1]]) for j in range(sides)]
    return S.make_shell(name, faces, S.TOOTH, host)


def both(sea, shell, skin):
    """Add a shell built for the left side, and its mirror, under one skin."""
    S.pair(sea, shell, lambda tag: skin)


def surface_of(sea, x, y, z, towards):
    """Where a ray from (x, y, z) along `towards` first meets the body."""
    found = S.hit(sea.shell(S.BODY), point(sea, x, y, z), S.V(towards))
    if found is None:
        raise ValueError(f"no skin from {(x, y, z)} along {towards}")
    return found[0]


SIDES = ((1, "L"), (-1, "R"))
ARM, HAND, FOOT = "Fore_", "Hand_", "Hind_"      # the flippers' bones, each followed by L or R
WRIST_BLEND = .05                     # of the length, the stretch over which the arm gives way to the hand
DOWN = S.V((0, 0, -1))
# a pad from its back to its front: (place along its depth, share of its width and height)
PAD_RINGS = ((1.0, .45), (.6, .88), (.05, 1.0), (-.5, .9), (-.85, .65), (-1.0, .35))
PAD_POINTS = 10


def puff(sea, name, centre, radii, colour, kind=S.JAW):
    """A rounded pad bulging forward: a closed ellipsoid of (half width, half depth, half height) round centre."""
    (x, y, z), (wide, deep, high) = centre, radii
    turns = [2 * pi * (j + 0.5) / PAD_POINTS for j in range(PAD_POINTS)]
    rings = [[point(sea, x + wide * k * sin(t), y + deep * at, z + high * k * cos(t)) for t in turns] for at, k in PAD_RINGS]
    return S.loft(name, rings, lambda i, j: colour, kind=kind)


def dot(sea, shell, start, towards, size, colour):
    """A mark in the skin of `shell` where a ray from start (shares of L) meets it: the face's middle, `size` of it, coloured."""
    found = S.hit(shell, point(sea, *start), S.V(towards))
    if found is None:
        raise ValueError(f"no skin for a dot from {start}")
    S.inset(shell, found[2], size, colour)


def _mirror(side, x_y_z):
    x, y, z = x_y_z
    return S.V((side * x, y, z))


def _wrist_skin(sea, tag, points, arm_skin):
    """The arm's skin up to the wrist and the hand's bone beyond it, blended over a short stretch."""
    shoulder, wrist, tip = (point(sea, *p) for p in points)
    across = ((wrist - shoulder).normalized() + (tip - wrist).normalized()).normalized()

    def skin(co):
        k = max(0.0, min(1.0, (co - wrist).dot(across) / (WRIST_BLEND * sea.length) + 0.5))
        out = {bone: w * (1 - k) for bone, w in arm_skin(co).items()}
        out[f"{HAND}{tag}"] = k
        return out

    return skin


def fore(sea, spec, joints, body_skin, colour):
    """The fore flippers: from inside the shoulders down to the floor, the hands flat and turned out, bending at the wrist. joints: the left
    (shoulder, wrist, tip)."""
    skins = {}
    for side, tag in SIDES:
        points = [_mirror(side, p) for p in joints]
        arm = sea_rig.limb(sea, f"{ARM}{tag}", [point(sea, *p) for p in points[:2]], sea_rig.BODY_BONE, body_skin)
        sea.bones.append((f"{HAND}{tag}", point(sea, *points[1]), f"{ARM}{tag}"))
        skins[tag] = _wrist_skin(sea, tag, points, arm)
    S.pair(sea, paddle(sea, "fore", spec, colour, colour), skins.get)


def beat(p, joints, lift, lag, straight):
    """The fore flippers as wings: raised `lift` degrees from hanging, the hand `straight` of the way into line with the arm and its tip
    turned `lag` degrees after it."""
    for side, tag in SIDES:
        shoulder, wrist, tip = (_mirror(side, x) for x in joints)
        axis, angle = (tip - wrist).rotation_difference(wrist - shoulder).to_axis_angle()
        p.turn(f"{ARM}{tag}", (0, 1, 0), -side * lift)
        p.turn(f"{HAND}{tag}", axis, degrees(angle) * straight)
        p.turn(f"{HAND}{tag}", (0, 1, 0), -side * lag)


def _toes(spec, count, long):
    """Blunt toes along the end edge of a flipper, each a short flat finger."""
    (lead, trail, thick, up), before = spec[-1], spec[-2]
    lead, trail = S.V(lead), S.V(trail)
    ahead = ((lead + trail) - (S.V(before[0]) + S.V(before[1]))).normalized()
    across = (trail - lead) / count
    for k in range(count):
        root = lead + across * (k + .5) - ahead * .012
        end = root + ahead * (long + .012)
        rows = [(tuple(root - across * .42), tuple(root + across * .42), thick, up),
                (tuple(end - across * .24), tuple(end + across * .24), thick * .6, up)]
        yield rows


def hind(sea, spec, toes, pivot, parent, colour):
    """The hind flippers, turned forward along the floor, with `toes` = (how many, how long): each moves as one piece about a point inside the
    hips."""
    for side, tag in SIDES:
        sea.bones.append((f"{FOOT}{tag}", point(sea, *_mirror(side, pivot)), parent))
    shells = [paddle(sea, "hind", spec, colour, colour)]
    shells += [paddle(sea, f"toe{k}", rows, colour, colour) for k, rows in enumerate(_toes(spec, *toes))]
    for shell in shells:
        S.pair(sea, shell, lambda tag: sea_rig.rigid(f"{FOOT}{tag}"))


def trail(p, length, pivot, tip, behind, above, sway, splay=.06):
    """Swim: the hind flippers carried to `behind` (the left one's new pivot) and turned to trail there as a pair, soles facing each other.
    pivot and tip: the left one at rest; above: the degrees its parents have turned about X; sway: degrees of side to side, one number for the
    pair or one for each side; splay: how far the tips part for each unit of their length."""
    sways = sway if isinstance(sway, tuple) else (sway, sway)
    back = Matrix.Rotation(radians(-above), 3, "X")
    for (side, tag), swing in zip(SIDES, sways):
        rest = _mirror(side, tip) - _mirror(side, pivot)
        aim = back @ S.V((side * splay, 1, 0))
        turn = sea_rig.swing(rest, DOWN, aim, back @ S.V((-side, 0, 0)))
        axis, angle = turn.to_axis_angle()
        p.turn(f"{FOOT}{tag}", axis, degrees(angle))
        p.turn(f"{FOOT}{tag}", (0, 0, 1), swing)
        p.move(f"{FOOT}{tag}", (_mirror(side, behind) - _mirror(side, pivot)) * length)


def top_line(sh, path, width, colour):
    """A line in the skin seen from above (a nostril): path points are (x, y) in metres. The shell is turned so its top faces the side that
    S.line paints, then turned back."""
    clear = 100.0                     # puts every point on the +X side while turned
    sh.verts = [S.V((v.z + clear, v.y, -v.x)) for v in sh.verts]
    S.line(sh, [(y, -x) for x, y in path], width, colour, (1,))
    sh.verts = [S.V((-v.z, v.y, v.x - clear)) for v in sh.verts]
