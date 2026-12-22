"""The harbour seal, lying on its belly with its head up. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_rig
import sea_shapes as S
import sea_whales

SEAL_L = 1.7
N = 16
COAT, PALE, SPOT, NOSE = S.GREY, "hair_grey", S.METAL, "rubber"
SEAL = [(0, .006, -.030, .024), (.025, .016, -.038, .036), (.045, .022, -.042, .043), (.07, .055, -.047, .053), (.10, .071, -.053, .061),
        (.13, .075, -.060, .068), (.17, .078, -.071, .078), (.23, .087, -.086, .089), (.32, .094, -.098, .098), (.44, .106, -.108, .116), (.56, .098, -.098, .108),
        (.68, .074, -.074, .082), (.78, .050, -.048, .055), (.86, .032, -.030, .038), (.90, .020, -.020, .025), (.93, .006, -.006, .006)]
FLOOR = -.096                        # the belly lies flat on this height
# (s, degrees from the top, half length, half height, centre along, centre up) of the spots, as shares of the face
SPOTS = ((.14, 30, .28, .22, .5, .5), (.20, 72, .24, .24, .4, .5), (.25, 25, .34, .30, .5, .4), (.29, 100, .22, .20, .6, .5),
         (.35, 55, .34, .28, .5, .6), (.39, 18, .22, .24, .6, .5), (.44, 88, .28, .24, .4, .5), (.49, 40, .36, .32, .5, .5),
         (.54, 68, .22, .22, .6, .4), (.60, 22, .30, .28, .4, .5), (.64, 96, .26, .22, .5, .5), (.69, 52, .32, .30, .5, .6),
         (.75, 28, .24, .24, .5, .5), (.81, 70, .30, .26, .5, .5))
# the spine: (bone, pivot s, parent), and the middle of the stretch each one holds, nose to tail
BONES = (("Neck", .31, sea_rig.BODY_BONE), ("Head", .17, "Neck"), ("Rear0", .58, sea_rig.BODY_BONE), ("Rear1", .76, "Rear0"))
STRETCH = (("Head", .11), ("Neck", .24), (sea_rig.BODY_BONE, .46), ("Rear0", .69), ("Rear1", .86))


def _lift(s):
    """The head is raised, the hindquarters come down to the floor."""
    head = min(1.0, max(0.0, (.34 - s) / .24))
    rear = min(1.0, max(0.0, (s - .58) / .32))
    return .064 * head * head * (3 - 2 * head) - .058 * rear


def _table():
    table = S.refine(S.stations(SEAL, 2.0), [.012, .085, .145, .20, .27, .38, .50, .62, .73, .82])
    for st in table:
        up = _lift(st.s)
        axis = (st.top + st.bot) / 2 + up
        st.top += up
        st.bot = max(st.bot + up, FLOOR)
        st.axis = max(axis, st.bot + .01)
        if st.bot == FLOOR:
            st.low = 3.2
    return table


def _coat(s, band):
    return PALE if band >= (6 if s > .12 else 5) else COAT


def _axis(s):
    return _lift(s)


def _spots(sea):
    body = sea.shell(S.BODY)
    for side in (1, -1):
        for s, degrees, ru, rv, cu, cv in SPOTS:
            point, out = sea_whales.surface(sea, s, degrees, _axis(s))
            index = S.hit(body, S.V((point.x * side, point.y, point.z)) + S.V((out.x * side, 0, out.z)), S.V((-out.x * side, 0, -out.z)))[2]
            S.spot(body, index, SPOT, (ru, rv), at_=(cu, cv))
        point, out = sea_whales.surface(sea, .128, 66, _axis(.128))
        index = S.hit(body, S.V((point.x * side, point.y, point.z)) + S.V((out.x * side, 0, out.z)), S.V((-out.x * side, 0, -out.z)))[2]
        S.spot(body, index, S.BLACK, (.16, .16))


def _onto(sea, x, z, direction):
    """(point, outward) on the body where a ray from the front meets it."""
    out = S.V(direction).normalized()
    point, _, _ = S.hit(sea.shell(S.BODY), sea.pt(x, .05, z) + out * sea.length, -out)
    return point, out


def _muzzle(sea, skin):
    length, up = sea.length, _lift(0)
    point, out = _onto(sea, .0115, up - .0125, (.2, -1, 0))
    pad = sea_whales.knob("pad_L", S.BODY, point, out, .0175 * length, .009 * length, PALE, 8, True)
    front = [i for i, f in enumerate(pad.faces) if len(f) == 3]
    for i in front[::3]:
        S.inset(pad, i, .34, NOSE)
    sea.add(pad, skin)
    sea.add(S.mirrored(pad, "pad_R"), skin)
    point, out = _onto(sea, 0, up + .001, (0, -1, .2))
    nose = sea_whales.knob("nose", S.BODY, point + out * (.004 * length), out, .0145 * length, .007 * length, NOSE)
    sea.add(nose, skin)
    for side, tag in ((1, "L"), (-1, "R")):
        tip = point + out * (.0105 * length)
        low = tip + S.V((side * .001, 0, -.004)) * length
        high = tip + S.V((side * .006, 0, .003)) * length
        width = S.V((side * .0022, 0, -.0008)) * length
        slit = [low - width * .5, low + width * .5, high + width, high - width]
        faces = [(S.BLACK, slit), (S.BLACK, [p - out * (.004 * length) for p in slit])]
        faces += [(S.BLACK, [a, b, b - out * (.004 * length), a - out * (.004 * length)]) for a, b in zip(slit, slit[1:] + slit[:1])]
        sea.add(S.make_shell(f"nostril_{tag}", faces, S.EYE, "nose"), skin)


def _face(sea, head):
    _muzzle(sea, head)
    body = sea.shell(S.BODY)
    path = [(sea.pt(0, s, z + _lift(s)).y, sea.pt(0, s, z + _lift(s)).z) for s, z in ((.006, -.0265), (.024, -.031), (.046, -.031), (.064, -.036))]
    line = S.strip("mouth_L", (body,), path, .007 * sea.length, NOSE)
    sea.add(line, head)
    sea.add(S.mirrored(line, "mouth_R"), head)
    for side, tag in ((1, "L"), (-1, "R")):
        out = S.V((side * .72, -.68, .14)).normalized()
        target = sea.pt(0, .075, _lift(.075) + .026)
        point, _, _ = S.hit(body, target + out * sea.length, -out)
        sea.add(S.eye(f"eye_{tag}", point, out, .0145 * sea.length, S.BLACK, S.BLACK, body), head)


def _claws(sea, skin_left, skin_right):
    for i in range(5):
        k = (i + .5) / 5
        point = sea.pt(.171 - .016 * k, .325 + .052 * k, -.0945)
        claw = sea_whales.knob(f"claw{i}_L", "fore_L", point, (1.0, -.25, -.05), .0050 * sea.length, .012 * sea.length, NOSE, 4)
        sea.add(claw, skin_left)
        other = S.mirrored(claw, f"claw{i}_R")
        other.on = "fore_R"
        sea.add(other, skin_right)


def _fore(sea, body_skin):
    spec = [((.060, .262, -.058), (.062, .335, -.072), .034), ((.108, .282, -.080), (.098, .352, -.086), .019),
            ((.148, .300, -.090), (.130, .374, -.092), .010), ((.174, .322, -.0935), (.156, .382, -.0945), .005)]
    skins = []
    for side, tag in ((1, "L"), (-1, "R")):
        rows = sea_whales.rows(sea, [((a[0] * side, a[1], a[2]), (b[0] * side, b[1], b[2]), t) for a, b, t in spec])
        points = [sea.pt(side * .066, .298, -.062), sea.pt(side * .165, .353, -.094)]
        skin = sea_rig.limb(sea, f"Fore_{tag}", points, sea_rig.BODY_BONE, body_skin)
        sea.add(S.blade(f"fore_{tag}", rows, S.Z, COAT, PALE), skin)
        skins.append(skin)
    _claws(sea, *skins)


def _hind(sea, spine_skin):
    """Two fans with five rays, side by side behind, soles towards each other."""
    edge = ((.052, .985, -.012), (.072, 1.020, -.034), (.056, .992, -.047), (.078, 1.028, -.062), (.058, .995, -.074), (.068, 1.012, -.092))
    base = [(.012, .862, -.036 - .030 * i / 5) for i in range(6)]
    rays = [(COAT, SPOT) if i % 2 else (COAT, COAT) for i in range(5)]
    for side, tag in ((1, "L"), (-1, "R")):
        fin = S.fan(f"hind_{tag}", [sea.pt(side * x, s, z) for x, s, z in base], [sea.pt(side * x, s, z) for x, s, z in edge],
                    .016 * sea.length, rays, S.X, .45)
        points = [sea.pt(side * .014, .875, -.052), sea.pt(side * .068, 1.02, -.056)]
        sea.add(fin, sea_rig.limb(sea, f"Hind_{tag}", points, "Rear1", spine_skin))


def _bones(sea):
    for name, s, parent in BONES:
        sea.bones.append((name, sea.pt(0, s, _lift(s) - .02), parent))
    names = [n for n, _ in STRETCH]
    centres = [sea.pt(0, s, 0).y for _, s in STRETCH]
    return lambda co: sea_rig.between(centres, names, co.y)


def _idle(p, t):
    w = 2 * pi * t
    breath = sin(2 * w)
    look = sin(w) ** 3
    p.move("Neck", (0, 0, .010 * (.5 + .5 * breath)))
    p.move("Head", (0, 0, -.003 * (.5 + .5 * breath)))
    p.turn("Neck", (1, 0, 0), -9 * (.5 - .5 * cos(w)))
    p.turn("Neck", (0, 0, 1), 9 * look)
    p.turn("Head", (0, 0, 1), 22 * look)
    p.turn("Head", (1, 0, 0), 4 * (.5 - .5 * cos(w)))


def _swim(p, t):
    w = 2 * pi * t
    p.turn("Neck", (1, 0, 0), 15 + 2 * sin(w))
    p.turn("Head", (1, 0, 0), 4)
    p.turn(sea_rig.BODY_BONE, (0, 0, 1), -3 * sin(w))
    p.turn("Rear0", (0, 0, 1), 11 * sin(w - .5))
    p.turn("Rear0", (1, 0, 0), 7)
    p.turn("Rear1", (0, 0, 1), 15 * sin(w - 1.3))
    for side, tag in ((1, "L"), (-1, "R")):
        p.turn(f"Fore_{tag}", (0, 0, 1), side * 52)
        p.turn(f"Hind_{tag}", (0, 0, 1), 20 * sin(w - 2.1))


def seal(ident):
    sea = S.Sea(ident, SEAL_L)
    skin = _bones(sea)
    head = sea_rig.rigid("Head")
    sea.add(S.body(sea, _table(), _coat, N, cap=COAT), skin)
    _spots(sea)
    _face(sea, head)
    _fore(sea, skin)
    _hind(sea, skin)
    sea.clips = [("Swim", _swim, 36, sea_rig.FPS), ("Idle", _idle, 96, sea_rig.FPS)]
    return sea
