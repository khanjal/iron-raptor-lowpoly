"""The American lobster and the prawn (metres). Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_claws
import sea_crab
import sea_rig
import sea_shapes as S

V, TAU = S.V, 2 * pi
TAIL0, TAIL1 = "Tail0", "Tail1"      # the two tail bones of the lobster and the prawn


def ring(y, z, wide, up, down, n=10, ahead=(0, 1, 0)):
    """A rounded section square to `ahead` (in the y, z plane), `up` high above (y, z) and `down` below it."""
    a = V(ahead).normalized()
    top = V((0, -a.z, a.y))
    out = []
    for j in range(n):
        t = TAU * (j + .5) / n
        c, s = cos(t), sin(t)
        out.append(V((wide * S._super(s, 2.4), y, z)) + top * ((up if c > 0 else down) * S._super(c, 2.4)))
    return out


def banded(sea, name, rings, colours, on, skin):
    """A closed loft; colours(stretch, band) paints it, band 0 the top."""
    n = len(rings[0])

    def paint(i, j):
        return colours(max(0, min(i, len(rings) - 2)), S.band_of(j, n))

    return sea.add(S.loft(name, rings, paint, on=on), skin)


def plate(name, outline, z, thick, colour, on):
    """A flat plate with a convex outline of (x, y), from z down by `thick`."""
    top = [V((x, y, z)) for x, y in outline]
    low = [V((x, y, z - thick)) for x, y in outline]
    faces = [(colour, top), (colour, low)]
    for k in range(len(outline)):
        m = (k + 1) % len(outline)
        faces.append((colour, [top[k], top[m], low[m], low[k]]))
    return S.make_shell(name, faces, S.FIN, on)


def feeler(sea, name, path, radii, colour, bones, on=S.BODY):
    """A tapering whip through the points of `path`; `bones` names the bone of its root half and of its tip half."""
    rings = []
    for i, (p, r) in enumerate(zip(path, radii)):
        ahead = (path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]).normalized()
        a = ahead.cross(S.Z).normalized()
        b = ahead.cross(a)
        rings.append([p + a * (r * cos(TAU * j / 4)) + b * (r * sin(TAU * j / 4)) for j in range(4)])
    half = len(path) // 2

    def skin(co):
        k = min(range(len(path)), key=lambda i: (path[i] - co).length_squared)
        if k == 0:
            return {sea_rig.BODY_BONE: 1.0}
        return {bones[0] if k <= half else bones[1]: 1.0}

    sea.add(S.loft(name, rings, lambda i, j: colour, on=on), skin)


def whips(sea, key, points, radii, colour):
    """A pair of antennae, mirrored, each on two bones."""
    for side, tag in ((1, "L"), (-1, "R")):
        path = [V((side * x, y, z)) for x, y, z in points]
        bones = (f"{key}{tag}a", f"{key}{tag}b")
        sea.bones.append((bones[0], path[0], sea_rig.BODY_BONE))
        sea.bones.append((bones[1], path[len(path) // 2], bones[0]))
        feeler(sea, f"{key}_{tag}", path, radii, colour, bones)


def stalked_eyes(sea, root, top, colour, thick, snug=0.0):
    """A pair of black beads on short stalks, each on its own bone; `snug` draws a bead in on a thin stalk, so that its rim stays on it."""
    for side, tag in ((1, "L"), (-1, "R")):
        a, b = (V((side * p[0], p[1], p[2])) for p in (root, top))
        sea.bones.append((f"Eye{tag}", a, sea_rig.BODY_BONE))
        skin = sea_rig.rigid(f"Eye{tag}")
        sea.add(sea_crab.prism(f"stalk_{tag}", a, b, thick, thick * 1.2, colour, S.BODY, 8), skin)
        sea.add(sea_crab.eyeball(f"eye_{tag}", a, b, thick * 1.2 - snug, f"stalk_{tag}"), skin)


def stride(leg, t, step, lift):
    """The foot at phase t: planted for half the cycle while it moves at one speed against `step`, then lifted back. Neighbours alternate."""
    phase = (t + (0 if (leg.i % 2 == 0) == (leg.side > 0) else .5)) % 1.0
    if phase < .5:
        return leg.foot + step * (4 * phase - 1)
    k = (phase - .5) * 2
    return leg.foot + step * (1 - 2 * k) + V((0, 0, lift * sin(pi * k)))


# ----------------------------------------------------------------------------------------------------------------------
# American lobster: rostrum tip y -0.20, tail fan end y +0.20
# ----------------------------------------------------------------------------------------------------------------------
L_SHELL, L_SIDE, L_JOINT, L_UNDER, L_FEELER, L_TIP = "dark_brown", "bark", "food_orange", "tan", "rust", "rust_dark"
# (y, z, half width, above, below): rostrum point, then the carapace to the first tail segment
CARAPACE = ((-.200, .078, .0016, .0016, .0016), (-.170, .075, .009, .007, .007), (-.148, .070, .025, .022, .025), (-.120, .068, .037, .031, .037),
            (-.085, .068, .045, .035, .042), (-.045, .068, .047, .035, .042), (-.012, .068, .043, .029, .036))
# tail segments: (y of the front, y of the rim, z, half width, above, below)
TAIL = ((-.012, .016, .066, .0440, .0270, .028), (.016, .043, .064, .0425, .0255, .025), (.043, .069, .060, .0405, .0235, .022),
        (.069, .094, .056, .0385, .0215, .020), (.094, .118, .052, .0365, .0195, .018), (.118, .140, .048, .0340, .0175, .016))
LEGS = (  # (hip, knee, shin, foot) on the left
    ((.033, -.092, .046), (.078, -.090, .066), (.098, -.103, .030), (.108, -.111, .0)),
    ((.034, -.070, .046), (.090, -.074, .070), (.112, -.081, .030), (.124, -.086, .0)),
    ((.034, -.040, .046), (.090, -.036, .070), (.112, -.032, .030), (.124, -.030, .0)),
    ((.032, -.010, .046), (.082, .004, .066), (.104, .018, .030), (.116, .028, .0)))


def _tail_colour(i, band):
    if band >= 4:
        return L_UNDER
    return L_SIDE if i == 2 or band >= 2 else L_SHELL


def _carapace_colour(band):
    if band >= 4:
        return L_UNDER
    return L_SIDE if band >= 2 else L_SHELL


def _lobster_tail(sea):
    before, parent, names = S.BODY, sea_rig.BODY_BONE, []
    for i, (y0, y1, z, w, up, down) in enumerate(TAIL):
        name = f"tail{i}"
        rings = [ring(y0 - .007, z, w * .86, up * .84, down * .8), ring(y0 + .006, z, w * .99, up, down),
                 ring(y1 - .006, z - .001, w, up, down), ring(y1 + .001, z - .002, w * .97, up * .95, down * .9)]
        if i in (2, 4):
            bone = f"Tail{len(names)}"
            sea.bones.append((bone, V((0, y0, z)), parent))
            parent = bone
            names.append(bone)
        banded(sea, name, rings, _tail_colour, before, sea_rig.rigid(parent))
        before = name
    return before, parent


def _lobster_fan(sea, on, bone):
    """The broad fan: the middle plate and two a side, each lapping under the one inside it."""
    skin = sea_rig.rigid(bone)
    sea.add(plate("telson", ((-.018, .134), (.018, .134), (.022, .182), (.010, .200), (-.010, .200), (-.022, .182)), .0515, .0065, L_SHELL, on), skin)
    for k, (outline, z, colour) in enumerate(((((.010, .134), (.030, .138), (.056, .178), (.046, .198), (.016, .194)), .0475, L_SIDE),
                                              (((.022, .132), (.036, .134), (.078, .158), (.076, .184), (.046, .186)), .0435, L_SHELL))):
        left = plate(f"uropod{k}_L", outline, z, .0055, colour, on)
        sea.add(left, skin)
        sea.add(S.mirrored(left, f"uropod{k}_R"), skin)


def _lobster_claws(sea):
    colours = (L_SHELL, L_SIDE, L_UNDER, L_TIP, L_JOINT)
    crusher = sea_claws.Claw(shoulder=(.030, -.122, .052), elbow=(.066, -.136, .052), wrist=(.072, -.168, .052), end=(.066, -.268, .052),
                             fingers=.052, wide=.0262, thick=.0195, root=.0130, arm=(.0125, .0165, .0150), colours=colours)
    sea_claws.claw(sea, "L", 1, crusher)
    cutter = sea_claws.Claw(shoulder=(.030, -.122, .052), elbow=(.062, -.138, .052), wrist=(.066, -.172, .052), end=(.059, -.265, .052),
                            fingers=.053, wide=.0146, thick=.0122, root=.0076, arm=(.0110, .0140, .0120), colours=colours)
    sea_claws.claw(sea, "R", -1, cutter)


def _lobster_legs(sea):
    legs = []
    for side, tag in ((1, "L"), (-1, "R")):
        for i, (hip, knee, shin, foot) in enumerate(LEGS):
            spec = sea_crab.LegSpec(hip, knee, shin, foot, (.0085, .0072, .0064, .0046), L_SIDE, (.7, .8), L_JOINT)
            leg = sea_crab.Leg(sea, tag, side, i, spec)
            leg.build(sea)
            legs.append(leg)
    return legs


def _lobster_walk(legs):
    def pose(p, t):
        for leg in legs:
            leg.pose(p, stride(leg, t, V((0, .013, 0)), .014))
        for side, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Feel{tag}b", (0, 0, 1), side * 6 * sin(TAU * t))
            p.turn(f"Claw{tag}a", (1, 0, 0), -2 - 2 * sin(2 * TAU * t))

    return pose


def _lobster_idle(legs):
    def pose(p, t):
        w = TAU * t
        for leg in legs:
            leg.pose(p, leg.foot)
        for side, tag in ((1, "L"), (-1, "R")):
            lag = 0 if side > 0 else 1.7
            p.turn(f"Feel{tag}a", (0, 0, 1), side * 9 * sin(w - lag))
            p.turn(f"Feel{tag}b", (1, 0, 0), 7 * sin(2 * w - lag))
            p.turn(f"Claw{tag}f", (0, 0, 1), -side * 14 * (1 - cos(w - lag)) / 2)
            p.turn(f"Claw{tag}a", (1, 0, 0), -4 * (1 - cos(w - lag)) / 2)
            p.turn(f"Eye{tag}", (0, 0, 1), side * 8 * sin(w - lag) ** 3)
        p.turn(TAIL0, (1, 0, 0), 2.5 * (1 - cos(w)) / 2)
        p.turn(TAIL1, (1, 0, 0), 4 * (1 - cos(w)) / 2)

    return pose


def lobster(ident):
    sea = S.Sea(ident, .52)
    sea.centred = True
    rings = [ring(*row) for row in CARAPACE]
    banded(sea, S.BODY, rings, lambda i, band: _carapace_colour(band), "",
           sea_rig.rigid(sea_rig.BODY_BONE))
    last, bone = _lobster_tail(sea)
    _lobster_fan(sea, last, bone)
    legs = _lobster_legs(sea)
    _lobster_claws(sea)
    stalked_eyes(sea, (.015, -.155, .082), (.022, -.166, .089), L_SHELL, .0047)
    whips(sea, "Feel", ((.008, -.158, .072), (.030, -.190, .098), (.062, -.150, .124), (.090, -.070, .132), (.105, .030, .122),
                        (.112, .110, .094)), (.0034, .0030, .0026, .0021, .0016, .0008), L_FEELER)
    for side, tag in ((1, "L"), (-1, "R")):
        sea.add(sea_crab.prism(f"feelerlet_{tag}", V((side * .0055, -.160, .064)), V((side * .020, -.222, .072)), .0022, .0007, L_FEELER, S.BODY, 4),
                sea_rig.rigid(sea_rig.BODY_BONE))
    sea.clips = [("Walk", _lobster_walk(legs), 32, sea_rig.FPS), ("Idle", _lobster_idle(legs), 96, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Prawn: rostrum tip y -0.066, tail fan end y +0.060
# ----------------------------------------------------------------------------------------------------------------------
P_BODY, P_BACK, P_STRIPE, P_LIMB, P_FEELER = "skin_pale", "pink", "egg_white", "fabric_pink", "cream"
# the carapace: (y, z, half width, above, below)
HEAD = ((-.0480, .0330, .0062, .0078, .0072), (-.0400, .0320, .0078, .0100, .0090), (-.0280, .0320, .0086, .0110, .0100),
        (-.0140, .0325, .0088, .0112, .0100), (-.0050, .0330, .0080, .0102, .0090))
# the middle line of the humped tail, one segment between two points, and each point's (half width, above, below)
CURVE = ((-.0070, .0330), (.0045, .0385), (.0160, .0420), (.0265, .0385), (.0345, .0305), (.0400, .0225), (.0445, .0150))
GIRTH = ((.0082, .0098, .0085), (.0078, .0100, .0080), (.0070, .0095, .0072), (.0062, .0085, .0064), (.0053, .0072, .0054),
         (.0045, .0060, .0045), (.0036, .0046, .0036))


# the rostrum: its lower edge and its toothed top, (y, z) from the root in the head to the tip
BEAK_LOW = ((-.0300, .0390), (-.0345, .0395), (-.0390, .0395), (-.0435, .0392), (-.0480, .0390), (-.0520, .0392), (-.0560, .0402), (-.0600, .0418),
            (-.0645, .0440), (-.0690, .0468), (-.0725, .0498))
BEAK_TOP = ((-.0320, .0440), (-.0365, .0462), (-.0405, .0434), (-.0445, .0452), (-.0485, .0423), (-.0525, .0442), (-.0565, .0423), (-.0605, .0445),
            (-.0645, .0455), (-.0690, .0478), (-.0732, .0504))


def _prawn_colour(_i, band):
    if band == 0:
        return P_STRIPE
    return P_BACK if band < 3 else P_BODY


def _prawn_tail(sea):
    before, parent, bones = S.BODY, sea_rig.BODY_BONE, []
    for i in range(len(CURVE) - 1):
        (y0, z0), (y1, z1) = CURVE[i], CURVE[i + 1]
        ahead = (0, y1 - y0, z1 - z0)
        w, up, down = GIRTH[i]
        x, hi, lo = GIRTH[i + 1]
        a, b = V((0, y0, z0)), V((0, y1, z1))
        start, mid, end = a.lerp(b, -.20), a.lerp(b, .55), a.lerp(b, 1.04)
        rings = [ring(start.y, start.z, w * .86, up * .84, down * .8, ahead=ahead), ring(a.y, a.z, w, up * 1.02, down, ahead=ahead),
                 ring(mid.y, mid.z, (w + x) / 2 * 1.04, (up + hi) / 2 * 1.06, (down + lo) / 2, ahead=ahead),
                 ring(end.y, end.z, x * .96, hi * .96, lo * .92, ahead=ahead)]
        if i in (1, 3):
            bone = f"Tail{len(bones)}"
            sea.bones.append((bone, a, parent))
            parent = bone
            bones.append(bone)
        banded(sea, f"tail{i}", rings, _prawn_colour, before, sea_rig.rigid(parent))
        before = f"tail{i}"
    return before, parent


def _prawn_fan(sea, on, bone):
    skin = sea_rig.rigid(bone)
    sea.add(plate("telson", ((-.0022, .0420), (.0022, .0420), (.0014, .0590), (-.0014, .0590)), .0150, .0022, P_BACK, on), skin)
    left = plate("uropod_L", ((.0012, .0418), (.0040, .0428), (.0115, .0550), (.0092, .0600), (.0038, .0556)), .0138, .0014, P_LIMB, on)
    sea.add(left, skin)
    sea.add(S.mirrored(left, "uropod_R"), skin)


def _rostrum(sea):
    """The long beak over the eyes: a thin upturned blade with small teeth along its top."""
    base = [V((0, y, z)) for y, z in BEAK_LOW]
    edge = [V((0, y, z)) for y, z in BEAK_TOP]
    sea.add(S.fan("rostrum", base, edge, .0009, (P_BACK, P_BACK), S.X), sea_rig.rigid(sea_rig.BODY_BONE))


def _prawn_legs(sea):
    """Four thin walking legs a side, each with a knee, standing on the floor."""
    legs = []
    for side, tag in ((1, "L"), (-1, "R")):
        for i in range(4):
            y = -.0360 + .0085 * i
            hip = V((side * .0046, y, .0255))
            knee = V((side * (.0135 + .001 * (i % 2)), y - .0060 + .003 * i, .0175))
            foot = V((side * .0165, y - .0095 + .006 * i, 0.0))
            bone = f"Leg{tag}{i}"
            sea.bones.append((bone, hip, sea_rig.BODY_BONE))
            upper = sea_crab.prism(f"leg{tag}{i}", hip, knee, .0017, .0012, P_LIMB, S.BODY)
            sea.add(upper, sea_rig.rigid(bone))
            sea.add(sea_crab.toe(f"foot{tag}{i}", knee, foot, .0012, upper.name, P_LIMB), sea_rig.rigid(bone))
            legs.append((bone, i, side))
    return legs


def _swimmerets(sea, tail_bones):
    """Five little paddles a side under the tail segments."""
    paddles = []
    for side, tag in ((1, "L"), (-1, "R")):
        for i in range(5):
            (y0, z0), (y1, z1) = CURVE[i], CURVE[i + 1]
            root = V((side * .0036, (y0 + y1) / 2, (z0 + z1) / 2 - GIRTH[i][2] * .55))
            tip = root + V((side * .0030, .0050, -.0125))
            bone = f"Pad{tag}{i}"
            sea.bones.append((bone, root, tail_bones[i]))
            sea.add(sea_crab.prism(f"pad{tag}{i}", root, tip, .0019, .0026, P_LIMB, f"tail{i}", flat=.4), sea_rig.rigid(bone))
            paddles.append((bone, i, side))
    return paddles


def _prawn_swim(legs, paddles):
    def pose(p, t):
        w = TAU * t
        p.move(sea_rig.BODY_BONE, (0, .0015 * sin(w), .022 + .0016 * sin(w - 1)))
        for bone, i, _side in paddles:
            p.turn(bone, (1, 0, 0), 24 * sin(w + i * .9))
        for bone, i, _side in legs:
            p.turn(bone, (1, 0, 0), -24 - 4 * sin(w + i * .6))
        for tag, side in (("L", 1), ("R", -1)):
            p.turn(f"Feel{tag}b", (0, 0, 1), side * 5 * sin(w))
        p.turn(TAIL0, (1, 0, 0), 2.5 * sin(w))
        p.turn(TAIL1, (1, 0, 0), 3.5 * sin(w - .8))

    return pose


def _prawn_idle(paddles):
    def pose(p, t):
        w = TAU * t
        for bone, i, _side in paddles:
            p.turn(bone, (1, 0, 0), 10 * sin(2 * w + i * .9))
        for tag, side in (("L", 1), ("R", -1)):
            lag = 0 if side > 0 else 2.0
            p.turn(f"Feel{tag}a", (0, 0, 1), side * 8 * sin(w - lag))
            p.turn(f"Feel{tag}b", (1, 0, 0), 5 * sin(2 * w - lag))
            p.turn(f"Eye{tag}", (0, 0, 1), side * 9 * sin(w - lag) ** 3)

    return pose


def prawn(ident):
    sea = S.Sea(ident, .15)
    sea.centred = True
    banded(sea, S.BODY, [ring(*row) for row in HEAD], _prawn_colour, "", sea_rig.rigid(sea_rig.BODY_BONE))
    last, bone = _prawn_tail(sea)
    _prawn_fan(sea, last, bone)
    _rostrum(sea)
    legs = _prawn_legs(sea)
    paddles = _swimmerets(sea, (sea_rig.BODY_BONE, TAIL0, TAIL0, TAIL1, TAIL1))
    stalked_eyes(sea, (.0045, -.0430, .0360), (.0100, -.0500, .0375), P_BODY, .0024)
    whips(sea, "Feel", ((.0028, -.0455, .0310), (.0110, -.0640, .0440), (.0200, -.0560, .0600), (.0290, -.0300, .0660),
                        (.0350, .0050, .0660), (.0390, .0420, .0600), (.0420, .0780, .0480)),
          (.0012, .0011, .0010, .0009, .0008, .0007, .0005), P_FEELER)
    sea.clips = [("Swim", _prawn_swim(legs, paddles), 24, sea_rig.FPS), ("Idle", _prawn_idle(paddles), 72, sea_rig.FPS)]
    return sea
