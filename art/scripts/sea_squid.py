"""The common squid (metres). Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, radians, sin

import sea_rig
import sea_shapes as S

# strings used three times or more
K_HEAD = "head"

V, TAU = S.V, 2 * pi
SKIN, UNDER, FRECKLE, ARM, FIN, RING = "skin_pale", "egg_white", "rust", "skin_tan", "pink", "horn_cream"
AXIS = .075                                     # height of the body's axis
N = 12
DARK_OPENING = "skin_dark"                      # the mouth of the mantle and of the funnel
# the mantle from its open front to its point: (y, radius across, radius up)
MANTLE = ((-.030, .040, .037), (-.010, .048, .044), (.030, .050, .046), (.075, .049, .045), (.120, .046, .042), (.165, .041, .037),
          (.210, .034, .031), (.250, .025, .023), (.285, .016, .015), (.310, .008, .008), (.325, .0016, .0016))
HEAD = ((-.098, .026, .024), (-.078, .034, .032), (-.055, .037, .034), (-.032, .034, .032), (-.010, .026, .025))
# the fins: (y, how far out the edge is, how far it droops); the root runs along the flank
FINS = ((.130, .050, .000), (.170, .088, .009), (.225, .128, .018), (.270, .088, .011), (.318, .012, .000))
PUMP = (("PumpL", V((1, 0, 0))), ("PumpR", V((-1, 0, 0))), ("PumpU", V((0, 0, 1))), ("PumpD", V((0, 0, -1))))
ARM_Y = -.090                                   # where the arms start, inside the head
CLUB_TIP = -.325
# the four arms of a side, from the top one down, evenly round the head, so that neighbours never share their room
ARM_ANGLES = (22.5, 67.5, 112.5, 157.5)
ARM_ROOT = .0078                                # the radius of an arm where it leaves the head


def _ring(y, wide, high, z=AXIS, n=N):
    return [V((wide * sin(TAU * (j + .5) / n), y, z + high * cos(TAU * (j + .5) / n))) for j in range(n)]


def _radius_at(y):
    for (y0, a, _), (y1, b, _high) in zip(MANTLE, MANTLE[1:]):
        if y <= y1:
            return a + (b - a) * max(0.0, (y - y0) / (y1 - y0))
    return MANTLE[-1][1]


def _mantle_skin(co):
    """The body's middle swells and shrinks on four bones round it; the front edge and the point hold still."""
    k = max(0.0, 1 - abs(co.y - .075) / .150)
    x, z = co.x, co.z - AXIS
    total = abs(x) + abs(z)
    if total < 1e-6 or k == 0:
        return {sea_rig.BODY_BONE: 1.0}
    out = {sea_rig.BODY_BONE: 1 - k}
    for name, way in PUMP:
        share = max(0.0, way.x * x + way.z * z) / total
        if share > 0:
            out[name] = k * share
    return out


def _colour(_i, j):
    return UNDER if _i >= 0 and S.band_of(j, N) >= 5 else SKIN


def _freckle(sh, spots, along):
    """Cut a spot into each (stretch, band) face, both sides."""
    for stretch, band, size in spots:
        for j in range(N):
            if S.band_of(j, N) == band:
                S.patch(sh, 2 + stretch * N + j, FRECKLE, size, along)


def _mantle(sea):
    rings = [_ring(*row) for row in MANTLE]
    sh = S.loft(S.BODY, rings, lambda i, j: DARK_OPENING if i == -1 else _colour(i, j), on="")
    spots = [(i, band, .46 if (i + band) % 2 else .30) for i in range(8) for band in range(4) if (i + 2 * band) % 3 != 1]
    _freckle(sh, spots, S.Y)
    for name, way in PUMP:
        sea.bones.append((name, V((0, .075, AXIS)) + way * .045, sea_rig.BODY_BONE))
    sea.add(sh, _mantle_skin)



def _head(sea):
    rings = [_ring(*row) for row in HEAD]
    sh = S.loft(K_HEAD, rings, _colour, on=S.BODY)
    _freckle(sh, ((1, 1, .40), (2, 2, .34), (3, 0, .42)), S.Y)
    sea.add(sh, sea_rig.rigid(sea_rig.BODY_BONE))


def _eyes(sea):
    skin = sea_rig.rigid(sea_rig.BODY_BONE)
    head = sea.shell(K_HEAD)
    point, normal, _ = S.hit(head, V((1, -.060, AXIS + .004)), -S.X)
    left = S.eye("eye_L", point, normal, .0200, S.BLACK, S.BLACK, head, rim=RING, bulge=.30)
    sea.add(left, skin)
    sea.add(S.mirrored(left, "eye_R"), skin)


def _tube(name, path, radii, colour, n, on):
    rings = []
    for i, (p, r) in enumerate(zip(path, radii)):
        ahead = (path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]).normalized()
        a = ahead.cross(S.Z).normalized()
        b = ahead.cross(a)
        rings.append([p + a * (r * cos(TAU * (j + .5) / n)) + b * (r * sin(TAU * (j + .5) / n)) for j in range(n)])
    return S.loft(name, rings, lambda i, j: colour, on=on)


def _chain(names, joints):
    """Weights along a limb that runs forward: the body at its root, then bone by bone."""
    def skin(co):
        if co.y > joints[0]:
            return {sea_rig.BODY_BONE: 1.0}
        return sea_rig.between([(a + b) / 2 for a, b in zip(joints[1:], joints)][::-1], names[::-1], co.y)

    return skin


def _arm(sea, k, side, tag):
    """One of the four arms of a side, `k` from the top one down: a tapering cone member."""
    a = radians(ARM_ANGLES[k])
    way = V((side * sin(a), 0, cos(a)))
    reach = (.110, .128, .140, .122)[k]
    path = []
    for i in range(6):
        u = i / 5
        spread = .0215 + .0080 * sin(pi * u) - .0065 * u
        path.append(V((0, ARM_Y - reach * u, AXIS)) + way * spread)
    radii = [ARM_ROOT * (1 - .84 * (i / 5) ** 1.1) for i in range(6)]
    names = [f"Arm{tag}{k}a", f"Arm{tag}{k}b"]
    sea.bones.append((names[0], path[0], sea_rig.BODY_BONE))
    sea.bones.append((names[1], path[2], names[0]))
    joints = (ARM_Y - .006, path[2].y, path[-1].y)
    sea.add(_tube(f"arm{tag}{k}", path, radii, ARM if k % 2 else SKIN, 5, K_HEAD), _chain(names, joints))


def _tentacle(sea, side, tag):
    """A long thin tentacle out of the middle of the arms, ending in a flat leaf of a club."""
    path = [V((side * x, y, AXIS)) for x, y in ((.0042, ARM_Y), (.0048, -.140), (.0052, -.185), (.0062, -.232), (.0075, -.258))]
    names = [f"Ten{tag}a", f"Ten{tag}b"]
    sea.bones.append((names[0], path[0], sea_rig.BODY_BONE))
    sea.bones.append((names[1], path[2], names[0]))
    skin = _chain(names, (ARM_Y - .006, path[2].y, CLUB_TIP))
    stalk = _tube(f"tentacle{tag}", path, (.0040, .0031, .0028, .0027, .0026), ARM, 5, K_HEAD)
    sea.add(stalk, skin)
    club = [[V((side * (x + w * e), y, AXIS + h * f)) for e, f in ((0, 1), (1, 0), (0, -1), (-1, 0))]
            for x, y, w, h in ((.0072, -.250, .0028, .0028), (.0100, -.272, .0082, .0034), (.0112, -.295, .0078, .0030),
                               (.0108, CLUB_TIP, .0010, .0010))]
    sea.add(S.loft(f"club{tag}", club, lambda i, j: RING if i == 1 and j in (2, 3) else FIN, on=f"tentacle{tag}"), skin)


def _fin(sea, side, tag):
    """One half of the rhombus at the tail: a thin loft from inside the flank out to the edge, rippling on three bones."""
    rows = []
    for y, out, droop in FINS:
        root = _radius_at(y) * .80
        out = max(out, _radius_at(y) + .004)
        mid = (root + out) / 2
        thick = .0060
        rows.append([V((side * root, y, AXIS + thick / 2)), V((side * mid, y, AXIS + thick * .3 - droop / 2)), V((side * out, y, AXIS - droop)),
                     V((side * mid, y, AXIS - thick * .3 - droop / 2)), V((side * root, y, AXIS - thick / 2))])
    names = [f"Fin{tag}{i}" for i in range(3)]
    for name, y in zip(names, (.170, .225, .270)):
        sea.bones.append((name, V((side * _radius_at(y) * .80, y, AXIS)), sea_rig.BODY_BONE))

    def skin(co):
        root = _radius_at(co.y) * .82
        k = min(1.0, max(0.0, (abs(co.x) - root) / .030))
        out = {b: w * (1 - k) for b, w in _mantle_skin(co).items()}
        for bone, w in sea_rig.between([.170, .225, .270], names, co.y).items():
            out[bone] = out.get(bone, 0.0) + w * k
        return out

    sea.add(S.loft(f"fin{tag}", rows, lambda i, j: FIN if j in (0, 3, 4) else RING, on=S.BODY, kind=S.FIN), skin)


def _funnel(sea):
    path = (V((0, -.010, AXIS - .030)), V((0, -.040, AXIS - .040)), V((0, -.062, AXIS - .044)))
    rings = []
    for p, r in zip(path, (.015, .011, .0075)):
        rings.append([p + V((r * sin(TAU * (j + .5) / 6), 0, r * cos(TAU * (j + .5) / 6))) for j in range(6)])
    sea.add(S.loft("funnel", rings, lambda i, j: DARK_OPENING if i == len(rings) - 1 else SKIN, on=K_HEAD), sea_rig.rigid(sea_rig.BODY_BONE))


def _fins_ripple(p, t, size):
    for side, tag in ((1, "L"), (-1, "R")):
        for i in range(3):
            p.turn(f"Fin{tag}{i}", (0, 1, 0), side * size * sin(TAU * t - i * 1.7))


def _pump(p, amount):
    for name, way in PUMP:
        p.move(name, way * amount)


def _spread(p, degrees_, t):
    """Turn every arm a little away from the axis and back, the outer part later."""
    for side, tag in ((1, "L"), (-1, "R")):
        for k in range(4):
            a = radians(ARM_ANGLES[k])
            axis = V((0, -1, 0)).cross(V((side * sin(a), 0, cos(a))))
            for bone, lag, share in (("a", 0.0, .6), ("b", .12, 1.0)):
                p.turn(f"Arm{tag}{k}{bone}", axis, degrees_ * share * (1 - cos(TAU * (t - lag))) / 2)


def _swim(p, t):
    w = TAU * t
    p.move(sea_rig.BODY_BONE, (0, .012 * sin(w - 1.2), .050 + .004 * sin(w)))
    _fins_ripple(p, t, 22)
    _pump(p, .0042 * sin(w))
    _spread(p, 2.5, t)
    for side, tag in ((1, "L"), (-1, "R")):
        p.turn(f"Ten{tag}b", (1, 0, 0), 3 * sin(w - 1.5))
        p.turn(f"Ten{tag}b", (0, 0, 1), side * 1.5 * (1 - cos(w)) / 2)


def _idle(p, t):
    w = TAU * t
    p.move(sea_rig.BODY_BONE, (0, 0, .006 * (1 - cos(w)) / 2))
    _fins_ripple(p, 2 * t, 10)
    _pump(p, .0022 * sin(2 * w))
    _spread(p, 7, t)
    for side, tag in ((1, "L"), (-1, "R")):
        p.turn(f"Ten{tag}a", (1, 0, 0), 3 * sin(w))
        p.turn(f"Ten{tag}b", (1, 0, 0), 6 * sin(w - 1.0))


def squid(ident):
    sea = S.Sea(ident, .65)
    sea.centred = True
    _mantle(sea)
    _head(sea)
    _eyes(sea)
    for side, tag in ((1, "L"), (-1, "R")):
        for k in range(4):
            _arm(sea, k, side, tag)
        _tentacle(sea, side, tag)
        _fin(sea, side, tag)
    _funnel(sea)
    sea.clips = [("Swim", _swim, 32, sea_rig.FPS), ("Idle", _idle, 96, sea_rig.FPS)]
    return sea
