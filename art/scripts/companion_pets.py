"""Pets that come along and are neither a cat nor a dog: a rabbit that hops, a macaw that waddles, and flies when it has to hurry, and a tortoise on a skateboard
(docs/assets/briefs/companion-pets.md, with sizes and parts).

Drawn bone by bone with alien_rig.py (one skinned mesh, the clips worked out by maths): tools/build_site_assets.py, group "companions".
Front is -Y, +X the animal's left, metres, degrees; a positive turn about X lowers the front.
"""

from functools import partial
from math import cos, exp, pi, radians, sin, tau

from mathutils import Euler, Quaternion, Vector

from alien_rig import Body, _frame, smooth, wave
from alien_shapes import path
from decor_shapes import blob

RUBBER, WHITE = "rubber", "label_white"
SLEEP, LIE, RISE = "Sleep", "LieDown", "GetUp"                                # clip names

HIPS, CHEST, NECK, HEAD, JAW, TAIL_BONE = "Hips", "Chest", "Neck1", "Head", "Jaw", "Tail1"
X = Vector((1.0, 0.0, 0.0))


# ===== shapes =====================================================================================================

def mirrored(s, point):
    return Vector((s * point[0], point[1], point[2]))


def hull(p, rows, pick, n=10):
    """A solid through oval rings that stand across the Y-Z plane: rows of (y, z, half width, half height, way), `way` the degrees the ring's axis points
    up from straight ahead. pick(i, direction) names the swatch of a face between ring i and the next."""
    rings = []
    for y, z, wide, high, way in rows:
        up = Vector((0.0, sin(radians(way)), cos(radians(way))))
        rings.append([Vector((0, y, z)) + X * (wide * sin(tau * (k + 0.5) / n)) + up * (high * cos(tau * (k + 0.5) / n)) for k in range(n)])
    shell(p, rings, lambda i, _j, way: pick(i, way))


def shell(p, rings, pick):
    """A closed solid through rings of equal length, coloured face by face: pick(i, j, direction)."""
    mids = [sum(r, Vector()) / len(r) for r in rings]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        mid = (mids[i] + mids[i + 1]) / 2
        for j in range(n):
            quad = (rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j])
            p.poly(pick(i, j, (sum(quad, Vector()) / 4 - mid).normalized()), quad, away_from=mid)
    for k, other in ((0, 1), (-1, -2)):
        way = (mids[k] - mids[other]).normalized()
        p.poly(pick(0 if k == 0 else len(rings) - 2, 0, way), rings[k], facing=way)


def blade(p, points, widths, across, thick, pick, line=None):
    """A flat leaf along `points` (an ear, a wing, a tail): six-sided, `widths` half across the direction `across`. Side 1 is the flat face that looks
    along across x length, side 4 the opposite one. `line`: one direction for all the rings of a leaf that must not twist."""
    rings = []
    pts = [Vector(q) for q in points]
    for i, (q, w) in enumerate(zip(pts, widths)):
        along = line or (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = (across - along * across.dot(along)).normalized()
        out = a.cross(along)
        t = min(thick, w * 0.5)
        rings.append([q + a * (w * u) + out * (t * v) for u, v in ((-1, 0), (-0.72, 1), (0.72, 1), (1, 0), (0.72, -1), (-0.72, -1))])
    shell(p, rings, lambda i, j, _way: pick(i, j))


def eye(body, s, at, r, iris, lid, pupil=0):
    """A bead of an eye set in the head's side, and a lid of the coat's colour that lies inside the head until it is pushed out over the eye."""
    look = Vector((s, -0.35, 0.1)).normalized()
    side = body.side(s)
    at = mirrored(s, at)
    with body.bone(HEAD, NECK, body.head(HEAD)) as p:
        shell(p, _dome(at, look, r, EYE), lambda i, _j, _way: "black" if pupil and i >= pupil else iris)
        blob(p, "enamel_white", at + look * (r * 0.30) + Vector((0, -0.22 * r, 0.42 * r)), (r * 0.21,) * 3, n=5, rings=1)
    with body.bone(f"Lid_{side}", HEAD, at) as p:
        shell(p, _dome(at - _lid_way(look) * r, look, r, LID), lambda i, j, _way: RUBBER if i == LASH and 3 <= j <= 5 else lid)


EYE = ((-0.30, 0.90), (0.00, 1.00), (0.24, 0.88), (0.40, 0.62), (0.46, 0.50), (0.50, 0.20))           # (how far out, how wide) of its rings, in eye radii
LID = ((-0.10, 1.04), (0.14, 1.14), (0.42, 0.98), (0.60, 0.64), (0.67, 0.20))         # a shallow cap that goes over it
LASH = 1                                            # the ring of it that carries the dark line of a shut eye, on its lower side


def _dome(at, look, r, rows):
    """A flat round cap on the side of a head."""
    up = lid_up(look)
    across = up.cross(look)
    return [[at + look * (r * deep) + (across * sin(tau * (k + 0.5) / 10) + up * cos(tau * (k + 0.5) / 10)) * (r * wide) for k in range(10)] for deep, wide in rows]


def lid_up(look):
    """Upward along the face."""
    z = Vector((0.0, 0.0, 1.0))
    return (z - look * z.dot(look)).normalized()


def _lid_way(look):
    """From where a lid lies in the head, above and behind the open eye, to where it shuts it; in eye radii."""
    return look * 1.25 - lid_up(look) * 0.9


class Pet(Body):
    @staticmethod
    def side(s):
        return "L" if s > 0 else "R"

    def limb(self, name, s, parent, joints):
        """Three bones in a row, each where its joint is: {upper, lower, foot} of one side."""
        names = [f"{name}{part}_{self.side(s)}" for part in ("Upper", "Lower", "Foot")]
        for bone, above, at in zip(names, [parent, *names], joints):
            self.bones.setdefault(bone, (above, mirrored(s, at)))
        return names


# ===== poses ======================================================================================================

def bump(t, centre, width):
    """A soft hump round `centre` of the loop."""
    d = (t - centre + 0.5) % 1.0 - 0.5
    return exp(-d * d / (2.0 * width * width))


def reach(pose, names, target, foot):
    """Bend a leg so that its foot's joint comes to `target`, as far as the leg is long and folds."""
    upper, lower, end = names
    top = pose.head(upper)
    full = sum((pose.bones[b][1] - pose.bones[a][1]).length for a, b in ((upper, lower), (lower, end)))
    line = Vector(target) - top
    if line.length > full * 0.995:
        target = top + line * (full * 0.995 / line.length)
    elif line.length < full * 0.37:                                                     # nearly folded: the joint would whip round
        target = top + line * (full * 0.37 / line.length)
    pose.reach(upper, lower, end, target)
    pose.aim(end, foot)


def tipped(x=0.0, y=0.0, z=0.0):
    return Euler((radians(x), radians(y), radians(z)), "XYZ").to_quaternion()


def shut(pose, share, r):
    """The lids pushed out over the eyes, 0..1."""
    for s in (1, -1):
        look = Vector((s, -0.35, 0.1)).normalized()
        name = f"Lid_{Pet.side(s)}"
        pose.shift(name, pose.rot(HEAD) @ _lid_way(look) * (r * share))


def mixed(a, b, k):
    """Two sets of numbers, k of the way from one to the other."""
    return {name: a[name] + (b[name] - a[name]) * k for name in a}


def between(t, a, b):
    return smooth(min(1.0, max(0.0, (t - a) / (b - a))))


def stance(t, start, duty, travel):
    """A foot of a moving animal at t: (how far behind its middle place, how far through its swing, 0 while it is on the floor). On the floor it goes back at
    the ground's own speed."""
    phase = (t - start) % 1.0
    if phase < duty:
        return travel * (phase / duty - 0.5), 0.0
    u = (phase - duty) / (1.0 - duty)
    return travel * (0.5 - smooth(u)), u


# ===== the rabbit =================================================================================================

FUR, BELLY, SKIN = "teddy", "cream", "fabric_pink"
R_EYE = 0.0098
R_FRONT = ((0.029, -0.072, 0.085), (0.032, -0.058, 0.046), (0.030, -0.088, 0.013))
R_HIND = ((0.043, 0.072, 0.088), (0.054, 0.012, 0.056), (0.053, 0.104, 0.019))
R_TOE = Vector((0.053, 0.004, 0.0))
R_TRUNK = ((0.132, 0.080, 0.020, 0.022, -20), (0.118, 0.084, 0.050, 0.055, -12), (0.080, 0.095, 0.072, 0.083, -4), (0.032, 0.096, 0.073, 0.084, 2),
           (-0.022, 0.093, 0.060, 0.073, 8), (-0.070, 0.099, 0.049, 0.060, 14), (-0.097, 0.124, 0.041, 0.049, 34), (-0.112, 0.168, 0.027, 0.030, 50))
R_HEAD = ((-0.092, 0.190, 0.020, 0.024, -18), (-0.108, 0.186, 0.034, 0.038, -18), (-0.136, 0.177, 0.039, 0.042, -18), (-0.164, 0.166, 0.033, 0.035, -18),
          (-0.184, 0.157, 0.023, 0.026, -18), (-0.196, 0.152, 0.012, 0.015, -18))


def _rabbit_weights(co):
    """The trunk bends softly between the hips and the chest, and the chest's front follows the neck."""
    chest = min(1.0, max(0.0, (0.055 - co.y) / 0.085))
    neck = min(1.0, max(0.0, (-0.078 - co.y) / 0.040))
    return {HIPS: 1.0 - chest, CHEST: chest * (1.0 - neck), NECK: chest * neck}


def _rabbit_head(body):
    with body.bone(HEAD, NECK, (0, -0.108, 0.160)) as p:
        hull(p, R_HEAD, lambda i, way: BELLY if way.z < -0.55 or i == 4 else FUR)
        blob(p, "pink", (0, -0.1965, 0.1600), (0.0065, 0.0040, 0.0045), n=6, rings=1)
        for s in (1, -1):                                                               # the split lip
            path(p, RUBBER, [(0, -0.1985, 0.1555), (0, -0.1975, 0.1490), (s * 0.0060, -0.1925, 0.1455)], [0.0009] * 3, n=4)
            blob(p, BELLY, (s * 0.0100, -0.1845, 0.1500), (0.0125, 0.0120, 0.0105), n=8, rings=3)
    for s in (1, -1):
        eye(body, s, (0.0335, -0.148, 0.184), R_EYE, "dark_brown", FUR)
        root = mirrored(s, (0.017, -0.108, 0.212))
        with body.bone(f"Ear_{body.side(s)}", HEAD, root) as p:
            points = [root + Vector((s * x, y, z)) for x, y, z in ((-0.002, -0.002, -0.014), (0.002, 0.001, 0.018), (0.007, 0.005, 0.050), (0.011, 0.010, 0.082), (0.012, 0.014, 0.102))]
            blade(p, points, (0.0100, 0.0150, 0.0175, 0.0125, 0.0025), Vector((1, 0.25 * s, 0)).normalized(), 0.0045, lambda i, j: SKIN if j == 1 and i < 3 else FUR)


def _rabbit_legs(body):
    legs = []
    for s in (1, -1):
        front = body.limb("Front", s, CHEST, R_FRONT)
        a, b, c = (mirrored(s, q) for q in R_FRONT)
        with body.bone(front[0], CHEST, a) as p:
            path(p, FUR, [a + Vector((0, 0, 0.012)), a, b], [0.012, 0.0185, 0.0120], n=7)
        with body.bone(front[1], front[0], b) as p:
            blob(p, FUR, b, (0.0118, 0.0118, 0.0118), n=7)
            path(p, FUR, [b, c], [0.0112, 0.0092], n=7)
        with body.bone(front[2], front[1], c) as p:
            blob(p, BELLY, c + Vector((0, -0.006, -0.0025)), (0.0112, 0.0175, 0.0105), n=8)
        hind = body.limb("Hind", s, HIPS, R_HIND)
        a, b, c = (mirrored(s, q) for q in R_HIND)
        with body.bone(hind[0], HIPS, a) as p:                                          # the haunch: what one sees of a sitting rabbit's leg
            blob(p, FUR, (a + b) / 2 + Vector((0, 0.012, 0.000)), (0.0290, 0.0620, 0.0600), n=10, rings=4, rot=(-14, 0, 0))
        with body.bone(hind[1], hind[0], b) as p:
            path(p, FUR, [b, c], [0.0170, 0.0110], n=7)
        with body.bone(hind[2], hind[1], c) as p:
            rows = ((0.116, 0.011, 0.0065, 0.0065), (0.106, 0.0135, 0.0115, 0.0130), (0.060, 0.0110, 0.0125, 0.0110), (0.014, 0.0095, 0.0135, 0.0095), (-0.006, 0.0070, 0.0080, 0.0065))
            shell(p, [[Vector((c.x + w * sin(tau * (k + 0.5) / 8), y, z + h * cos(tau * (k + 0.5) / 8) / cos(pi / 8))) for k in range(8)] for y, z, w, h in rows],
                  lambda i, _j, _way: BELLY if i > 1 else FUR)
        legs.append((s, front, hind))
    return legs


def rabbit():
    """A house rabbit: a round back, a big haunch over a long flat foot, upright ears with a pink inside, a white scut."""
    body = Pet("GN_Rabbit_01", HIPS, (0, 0.066, 0.092))
    body.bones[CHEST] = (HIPS, Vector((0, -0.030, 0.096)))
    body.bones[NECK] = (CHEST, Vector((0, -0.086, 0.122)))
    body.bones[HEAD] = (NECK, Vector((0, -0.108, 0.160)))
    with body.bone(HIPS, "Root", body.head(HIPS)) as p:
        hull(p, R_TRUNK, lambda i, way: BELLY if way.z < -0.6 or i > 4 and way.y < -0.5 and way.z < 0.0 else FUR, n=12)
    body.soft[HIPS] = _rabbit_weights
    with body.bone(TAIL_BONE, HIPS, (0, 0.122, 0.096)) as p:
        blob(p, WHITE, (0, 0.138, 0.102), (0.0225, 0.0210, 0.0240), n=8)
    _rabbit_head(body)
    legs = _rabbit_legs(body)
    hop = partial(_hop, legs)
    still = partial(_rabbit_still, legs)
    return body, [
        ("Idle", lambda pose, t: still(pose, R_IDLE, t, alive=1.0), 6.0),
        ("Walk", lambda pose, t: hop(pose, R_WALK, t), R_WALK["seconds"]),
        ("Run", lambda pose, t: hop(pose, R_RUN, t), R_RUN["seconds"]),
        ("Sit", lambda pose, t: still(pose, R_SIT, t, alive=1.0), 6.0),
        (LIE, lambda pose, t: still(pose, mixed(R_IDLE, R_SLEEP, between(t, 0.0, 1.0)), 0.0), 1.2),
        (SLEEP, lambda pose, t: still(pose, R_SLEEP, t, asleep=1.0), 4.0),
        (RISE, lambda pose, t: still(pose, mixed(R_SLEEP, R_IDLE, between(t, 0.0, 1.0)), 0.0), 1.0),
    ]


# drop: the body sinks; pitch: nose up; neck, head: turned down; ears: laid back; ahead, apart: the forepaws; lids: 0 open, 1 shut
R_IDLE = {"drop": 0.0, "pitch": 0.0, "neck": 0.0, "head": 0.0, "ears": 0.0, "ahead": 0.0, "lids": 0.0}
R_SIT = {"drop": 0.0110, "pitch": 17.0, "neck": -6.0, "head": 10.0, "ears": -6.0, "ahead": -0.004, "lids": 0.0}
R_SLEEP = {"drop": 0.0105, "pitch": -14.0, "neck": 50.0, "head": -16.0, "ears": 104.0, "ahead": 0.034, "lids": 1.0}


def _rabbit_still(legs, pose, how, t, alive=0.0, asleep=0.0):
    """Every pose on one place: breathing, and awake a nose that twitches, a look round and an ear that turns."""
    breath = 0.0011 * wave(t, 6) * alive + 0.0016 * wave(t, 2) * asleep
    pose.shift(HIPS, (0, 0, -how["drop"] + max(breath, 0.0) * alive))
    pose.turn(HIPS, x=-how["pitch"] * 0.4)
    pose.turn(CHEST, x=-how["pitch"] * 0.6 + breath * 500)
    look = (bump(t, 0.35, 0.06) - 0.8 * bump(t, 0.72, 0.07)) * alive
    pose.turn(NECK, x=how["neck"], z=14.0 * look)
    sniff = (bump(t, 0.12, 0.05) + bump(t, 0.55, 0.05) + bump(t, 0.90, 0.04)) * alive
    pose.turn(HEAD, x=how["head"] + 2.2 * sniff * wave(t, 24), z=20.0 * look)
    for s in (1, -1):
        flick = alive * (bump(t, 0.50 if s > 0 else 0.82, 0.02) * 22.0)
        pose.turn(f"Ear_{Pet.side(s)}", x=-how["ears"], y=s * how["ears"] * 0.12, z=s * flick)
    shut(pose, how["lids"], R_EYE)
    for s, front, hind in legs:
        reach(pose, front, mirrored(s, R_FRONT[2]) + Vector((0, -how["ahead"], 0)), Quaternion())
        reach(pose, hind, mirrored(s, R_HIND[2]), Quaternion())


OFF = 54.0                                          # how steep a hind foot stands as it leaves the floor
CARRY = 0.3                                         # the share of the ground's speed a hind foot has as it lifts and lands
TOE_ROUND = 0.006                                   # the toes are round: a foot on its tip stands this much higher

# push: how far behind its place at rest the middle of a hind foot's step is; trail: how much further it turns in the air; stretch: of the back, in flight
# speed: of the ground, m/s; dive: how far it tips down as it lands, a share of lean; rise: how high the body flies; hind, front: the share of the hop each pair is on the floor; lean: how far it pitches
R_WALK = {"speed": 0.55, "seconds": 0.5, "rise": 0.034, "hind": 0.48, "front": 0.28, "lean": 11.0, "dive": 1.0, "front_at": 0.72, "ears": 14.0, "tuck": 0.020, "push": 0.064, "trail": 10.0, "low": -0.004, "stretch": 0.006}
R_RUN = {"speed": 3.0, "seconds": 0.35, "rise": 0.100, "hind": 0.17, "front": 0.10, "lean": 20.0, "dive": 0.55, "front_at": 0.66, "ears": 48.0, "tuck": 0.020, "push": 0.088, "trail": 62.0, "low": 0.004, "stretch": 0.026}


def _hop(legs, pose, how, t):
    """One hop: both hind feet push off together, it flies, lands on the forepaws and the hind feet swing in under it, ahead of where the forepaws stood."""
    way = how["speed"] * how["seconds"]
    off = how["hind"]                                                                    # when the hind feet leave the floor
    fly = (t - off) / (how["front_at"] - 0.03 - off)                                     # from the push to the forepaws' landing
    up = sin(pi * fly) if 0.0 < fly < 1.0 else 0.0
    nose = bump(t, off - 0.02, 0.13) - how["dive"] * bump(t, off + 0.36, 0.13)                         # up as it leaves, down as it lands
    pose.shift(HIPS, (0, 0, how["rise"] * up + how["low"]))
    pose.turn(HIPS, x=-how["lean"] * nose)
    pose.turn(CHEST, x=-how["lean"] * 0.35 * nose)
    pose.shift(CHEST, (0, -how["stretch"] * up, 0))
    pose.turn(NECK, x=how["lean"] * 0.6 * nose + 6.0)
    pose.turn(HEAD, x=how["lean"] * 0.6 * nose - 4.0)
    for s, front, hind in legs:
        pose.turn(f"Ear_{Pet.side(s)}", x=-how["ears"] - 10.0 * bump(t, off + 0.2, 0.14))
        late = 0.03 * s                                                                  # one forepaw a little before the other
        back, swung = stance(t, how["front_at"] + late, how["front"], way * how["front"])
        lift = sin(pi * swung)
        ground = Vector((0, back - how["stretch"] * 2.0 * up, how["tuck"] * lift * 1.2 + how["rise"] * up * (swung > 0.0) * 0.9 + 0.001))
        reach(pose, front, mirrored(s, R_FRONT[2]) + ground, tipped(34.0 * lift))
        _hind_foot(pose, how, hind, s, t, up, way)


def _hind_foot(pose, how, names, s, t, up, way):
    """A hind foot rolls off over its toes, trails behind in the air with the body, then comes forward under it and lands flat."""
    half = way * how["hind"] / 2
    back, swung = stance(t, 0.0, how["hind"], way * how["hind"])

    def heel(at, roll):
        """The turn of a foot with its toes on the floor at `at`, and where its joint is then."""
        turn = tipped(roll)
        toe = mirrored(s, R_TOE) + Vector((0, at + how["push"], TOE_ROUND * min(1.0, roll / 40.0)))
        return turn, toe + turn @ (mirrored(s, R_HIND[2]) - mirrored(s, R_TOE))

    if swung <= 0.0:
        turn, joint = heel(back, OFF * between(t % 1.0, how["hind"] * 0.35, how["hind"]))
    else:
        k = between(swung, 0.0, 1.0)
        carry = CARRY * way * (1.0 - how["hind"]) * swung * (1.0 - swung) * (1.0 - 2.0 * swung)         # it leaves and meets the floor already going back with it
        trail = how["trail"] * bump(swung, 0.28, 0.14)
        joint = heel(half, OFF)[1].lerp(heel(-half, 0.0)[1], k) + Vector((s * 0.010 * sin(pi * swung), carry + trail * 0.0006, how["rise"] * up))
        turn, lowest = heel(0.0, OFF * (1.0 - between(swung, 0.2, 0.85)) + trail)
        joint.z = max(joint.z, lowest.z + 0.004 * sin(pi * swung))
    reach(pose, names, joint, turn)


# ===== the macaw ==================================================================================================

RED, CHEEK, GOLD, BLUE, BREAST, TAIL = "cloth_red", WHITE, "paint_yellow", "truck_blue", "label_red", "barn_red"
M_EYE = 0.0062
M_LEG = ((0.026, 0.004, 0.102), (0.031, -0.014, 0.066), (0.028, 0.01, 0.022))
M_TRUNK = ((0.064, 0.092, 0.014, 0.014, 60), (0.050, 0.110, 0.034, 0.032, 62), (0.026, 0.146, 0.050, 0.047, 64), (0.004, 0.190, 0.056, 0.052, 66),
           (-0.014, 0.232, 0.052, 0.048, 68), (-0.028, 0.268, 0.041, 0.040, 72), (-0.038, 0.300, 0.033, 0.034, 74), (-0.044, 0.320, 0.030, 0.031, 78))
M_SHOULDER = Vector((0.037, -0.026, 0.266))
M_WING = ((0.000, 0.000, 0.012), (0.012, 0.022, -0.026), (0.014, 0.062, -0.082), (0.013, 0.077, -0.102), (0.003, 0.116, -0.144), (-0.012, 0.156, -0.184), (-0.020, 0.180, -0.208))
M_WIDE = (0.022, 0.040, 0.046, 0.045, 0.037, 0.022, 0.004)
WRIST = 2                                           # the wing's ring where it bends


def _macaw_weights(co):
    along = (co.z - 0.144) / 0.10
    chest = min(1.0, max(0.0, along))
    neck = min(1.0, max(0.0, (co.z - 0.259) / 0.045))
    return {HIPS: 1.0 - chest, CHEST: chest * (1.0 - neck), NECK: chest * neck}


def _head_coat(i, way):
    """Red, with the bare white cheek of a macaw round the eye and down to the bill."""
    return CHEEK if abs(way.x) > 0.55 and way.y < 0.30 and -0.65 < way.z < 0.40 and i > 1 else RED


def _macaw_head(body):
    with body.bone(HEAD, NECK, (0, -0.046, 0.324)) as p:
        hull(p, ((-0.008, 0.340, 0.018, 0.020, 0), (-0.018, 0.340, 0.032, 0.034, 0), (-0.046, 0.341, 0.038, 0.040, 0), (-0.074, 0.339, 0.033, 0.035, 0),
                 (-0.092, 0.336, 0.021, 0.024, 0)), _head_coat)
        bill = [(0, -0.084, 0.342), (0, -0.108, 0.344), (0, -0.126, 0.332), (0, -0.134, 0.312), (0, -0.131, 0.292)]
        path(p, "cream", bill[:4], [(0.0185, 0.0200), (0.0150, 0.0175), (0.0105, 0.0125), (0.0065, 0.0075)], n=8)
        path(p, "black", [Vector(bill[3]) + Vector((0, 0.0003, 0.002)), bill[3], bill[4]], [(0.0060, 0.0070), (0.0062, 0.0072), (0.0008, 0.0008)], n=8)
    with body.bone(JAW, HEAD, (0, -0.082, 0.327)) as p:
        path(p, "black", [(0, -0.078, 0.326), (0, -0.098, 0.321), (0, -0.114, 0.313), (0, -0.120, 0.317)], [(0.0135, 0.0100), (0.0125, 0.0100), (0.0080, 0.0065), (0.0020, 0.0015)], n=8)
    for s in (1, -1):
        eye(body, s, (0.0335, -0.060, 0.350), M_EYE, "lemon", CHEEK, pupil=3)


def _macaw_wing(body, s):
    side = body.side(s)
    root = mirrored(s, M_SHOULDER)
    points = [root + mirrored(s, q) for q in M_WING]
    across = Vector((0, 0.80, 0.60))
    coat = (RED, RED, GOLD, BLUE, BLUE, BLUE)
    with body.bone(f"Wing1_{side}", CHEST, root) as p:
        blade(p, points, M_WIDE, across, 0.0055, lambda i, _j: coat[i], line=(points[-1] - points[0]).normalized())
    body.empty(f"Wing2_{side}", f"Wing1_{side}", points[WRIST])
    line = (points[-1] - points[0]).normalized()
    wrist = (points[WRIST] - points[0]).dot(line)

    def share(co):
        k = min(1.0, max(0.0, ((co - points[0]).dot(line) - wrist + 0.015) / 0.05))
        return {f"Wing1_{side}": 1.0 - k, f"Wing2_{side}": k}

    body.soft[f"Wing1_{side}"] = share


def _macaw_legs(body):
    legs = []
    for s in (1, -1):
        names = body.limb("Leg", s, HIPS, M_LEG)
        a, b, c = (mirrored(s, q) for q in M_LEG)
        with body.bone(names[0], HIPS, a) as p:                                          # feathered trousers
            path(p, BREAST, [a + Vector((0, 0.004, 0.012)), a, b + Vector((0, 0.002, -0.010))], [0.016, 0.0235, 0.0105], n=8)
        with body.bone(names[1], names[0], b) as p:
            path(p, "fur_grey", [b, c], [0.0070, 0.0058], n=6)
        with body.bone(names[2], names[1], c) as p:                                      # two toes ahead, two behind
            blob(p, "fur_grey", c + Vector((0, 0, -0.006)), (0.0080, 0.0090, 0.0100), n=6)
            for x, y in ((0.012, -0.034), (-0.008, -0.036), (0.011, 0.024), (-0.008, 0.024)):
                tip = Vector((c.x + s * x, c.y + y, 0.0045))
                path(p, "fur_grey", [c + Vector((s * x * 0.2, y * 0.1, -0.012)), c.lerp(tip, 0.55) - Vector((0, 0, 0.004)), tip], [0.0052, 0.0048, 0.0040], n=6)
                path(p, "black", [tip - Vector((0, 0.1 * y, -0.0005)), tip + Vector((0, 0.24 * y, -0.0035))], [0.0030, 0.0006], n=5)
        legs.append((s, names))
    return legs


def macaw():
    """A scarlet macaw: upright, a white bare cheek, a big hooked bill, wings red, yellow and blue, a long tail."""
    body = Pet("GN_Macaw_01", HIPS, (0, 0.020, 0.134))
    body.bones[CHEST] = (HIPS, Vector((0, -0.004, 0.199)))
    body.bones[NECK] = (CHEST, Vector((0, -0.032, 0.282)))
    body.bones[HEAD] = (NECK, Vector((0, -0.046, 0.324)))
    with body.bone(HIPS, "Root", body.head(HIPS)) as p:
        hull(p, M_TRUNK, lambda i, way: BREAST if way.y < -0.25 and i < 6 else RED)
    body.soft[HIPS] = _macaw_weights
    with body.bone(TAIL_BONE, HIPS, (0, 0.050, 0.108)) as p:
        over = ((0, 0.040, 0.120), (0, 0.092, 0.092), (0, 0.175, 0.060), (0, 0.262, 0.034), (0, 0.315, 0.020))
        blade(p, over, (0.018, 0.026, 0.021, 0.013, 0.003), X, 0.0050, lambda i, _j: TAIL if i < 3 else BLUE)
    _macaw_head(body)
    for s in (1, -1):
        _macaw_wing(body, s)
    legs = _macaw_legs(body)
    still = partial(_macaw_still, legs)
    return body, [
        ("Idle", lambda pose, t: still(pose, M_IDLE, t, alive=1.0), 6.0),
        ("Walk", lambda pose, t: _waddle(legs, pose, t), M_WALK["seconds"]),
        ("Fly", lambda pose, t: _fly(legs, pose, t), M_FLY["seconds"]),
        ("Sit", lambda pose, t: still(pose, M_SIT, t, alive=1.0), 6.0),
        (LIE, lambda pose, t: still(pose, mixed(M_IDLE, M_SLEEP, between(t, 0.0, 1.0)), 0.0), 1.4),
        (SLEEP, lambda pose, t: still(pose, M_SLEEP, t, asleep=1.0), 4.0),
        (RISE, lambda pose, t: still(pose, mixed(M_SLEEP, M_IDLE, between(t, 0.0, 1.0)), 0.0), 1.0),
    ]


# drop: the body sinks on its legs; lean: forward; neck, back: the head drawn in and turned round to the back; lids
M_IDLE = {"drop": 0.0, "lean": 0.0, "neck": 0.0, "nod": 0.0, "back": 0.0, "lids": 0.0}
M_SIT = {"drop": 0.022, "lean": -6.0, "neck": 8.0, "nod": 0.0, "back": 0.0, "lids": 0.0}
M_SLEEP = {"drop": 0.030, "lean": 2.0, "neck": 10.0, "nod": 26.0, "back": 150.0, "lids": 1.0}


def _macaw_still(legs, pose, how, t, alive=0.0, asleep=0.0):
    """Standing, sitting low or asleep: it breathes, and awake it looks about in jerks with its head aslant, and opens its bill once."""
    breath = wave(t, 4) * alive + wave(t, 2) * asleep
    pose.shift(HIPS, (0, 0, -how["drop"]))
    pose.turn(HIPS, x=how["lean"])
    pose.turn(CHEST, x=1.0 * breath)
    look = (between(t, 0.10, 0.13) - between(t, 0.30, 0.33)) * alive
    other = (between(t, 0.42, 0.45) - between(t, 0.66, 0.69)) * alive
    pose.turn(NECK, x=how["neck"] - breath, z=12.0 * look - 10.0 * other + how["back"] * 0.4)
    pose.turn(HEAD, x=how["nod"] - how["lean"], y=16.0 * look - 20.0 * other, z=26.0 * look - 22.0 * other + how["back"] * 0.6)
    pose.turn(JAW, x=16.0 * (bump(t, 0.80, 0.015) + bump(t, 0.86, 0.015)) * alive)
    for s in (1, -1):
        pose.turn(f"Wing1_{Pet.side(s)}", y=-s * 1.2 * breath)
    pose.turn(TAIL_BONE, x=how["lean"] * -0.5 + how["drop"] * 420.0)
    shut(pose, how["lids"], M_EYE)
    for s, names in legs:
        reach(pose, names, mirrored(s, M_LEG[2]), Quaternion())


M_WALK = {"speed": 0.20, "seconds": 0.5, "duty": 0.62}
M_FLY = {"speed": 2.6, "seconds": 0.5, "beats": 2, "high": 0.95}


def _waddle(legs, pose, t):
    """Two short steps with the toes turned in, the body rolling over the foot that stands."""
    over = cos(tau * (t - M_WALK["duty"] / 2))                                           # +1 in the middle of the left foot's stance
    pose.shift(HIPS, (0.010 * over, 0, -0.008 + 0.003 * cos(2 * tau * (t - M_WALK["duty"] / 2))))
    pose.turn(HIPS, x=9.0, y=7.0 * over, z=5.0 * sin(tau * t))
    pose.turn(CHEST, y=-3.0 * over)
    pose.turn(NECK, x=-4.0 + 5.0 * wave(t, 2))
    pose.turn(HEAD, x=-6.0 - 5.0 * wave(t, 2), y=-4.0 * over, z=-5.0 * sin(tau * t))
    pose.turn(TAIL_BONE, x=-7.0, z=-6.0 * sin(tau * t))
    for s, names in legs:
        back, swung = stance(t, 0.0 if s > 0 else 0.5, M_WALK["duty"], M_WALK["speed"] * M_WALK["seconds"] * M_WALK["duty"])
        lift = sin(pi * swung)
        reach(pose, names, mirrored(s, M_LEG[2]) + Vector((0, back, 0.022 * lift)), tipped(24.0 * lift, 0, -6.0 * s))


def _fly(legs, pose, t):
    """In the air beside its owner's shoulder: level, the feet drawn up, two wing beats."""
    beat = M_FLY["beats"] * t
    flap = cos(tau * beat)
    pose.shift(HIPS, (0, 0, M_FLY["high"] - 0.018 * sin(tau * beat)))
    pose.turn(HIPS, x=52.0 + 2.0 * flap)
    pose.turn(NECK, x=-18.0)
    pose.turn(HEAD, x=-30.0 - 2.0 * flap)
    pose.turn(TAIL_BONE, x=-24.0 + 3.0 * sin(tau * beat))
    for s, names in legs:
        pose.turn(names[0], x=58.0)
        pose.turn(names[1], x=-64.0)
        pose.turn(names[2], x=70.0)
        _spread(pose, s, 6.0 + 40.0 * flap, -24.0 * sin(tau * beat) - 6.0)


def _spread(pose, s, lift, tip):
    """A wing opened to the side, `lift` degrees above level, its outer half bent `tip` degrees more."""
    side = Pet.side(s)
    root, end = Vector(M_WING[0]), Vector(M_WING[-2])
    rest = _frame(mirrored(s, end - root), Vector((s, 0, 0)))
    along = tipped(y=-s * lift) @ Vector((s, 0.16, 0))
    up = tipped(y=-s * lift) @ Vector((0, 0.10, 1.0))
    pose.aim(f"Wing1_{side}", _frame(along, up) @ rest.inverted())
    pose.aim(f"Wing2_{side}", tipped(y=-s * tip) @ pose.rot(f"Wing1_{side}"))


# ===== the tortoise ===============================================================================================

SHELL, PLATE, SKIN, UNDER, DECK, TYRE = "hair_black", "cheese_rind", "mould", "straw", "wood_light", "apple_green"
BOARD, AXLES = "Board", ("Wheels_F", "Wheels_B")
T_EYE = 0.0050
T_FRONT = ((0.058, -0.070, 0.073), (0.088, -0.078, 0.050), (0.080, -0.079, 0.018))
T_HIND = ((0.056, 0.070, 0.073), (0.085, 0.082, 0.050), (0.077, 0.080, 0.018))
T_MIDDLE, T_LONG, T_HALF, T_HIGH = Vector((0, 0, 0.078)), 0.122, 0.092, 0.092       # the shell: the middle of its rim, half its length and width, its height
T_DOME = ((-0.16, 0.84), (-0.02, 1.00), (0.15, 0.985), (0.19, 0.970), (0.56, 0.80), (0.61, 0.765), (0.89, 0.44), (0.92, 0.385), (1.00, 0.10))
T_ARCH = (0.014, 0.026, 0.013, 0.013, 0.026, 0.044, 0.044, 0.026, 0.013, 0.013, 0.026, 0.014)          # the rim is arched over the neck, the legs and the tail: metres at each corner
T_RISE = (0.0, 1.0, 1.0, 1.0, 0.5, 0.5, 0.0, 0.0, 0.0)                              # how much of the arch each ring of the dome takes
WHEEL = 0.017                                       # the radius of a wheel
AXLE = 0.092                                        # how far ahead and behind the axles are


def _plates(i, j, _way):
    """The pattern of the shell: a rim of small plates, two rows of large ones and one on top, with dark grooves between."""
    if i == 0:
        return UNDER if j in (2, 8) else "shadow"                                       # the openings for the head, the legs and the tail
    if i in (2, 4, 6):
        return SHELL
    if i == 1:
        return SHELL if j % 2 else PLATE
    return SHELL if i < 7 and j % 3 == 2 else PLATE


def _tortoise_shell(p):
    rings = [[T_MIDDLE + Vector((T_HALF * wide * sin(tau * (k + 0.5) / 12), T_LONG * wide * cos(tau * (k + 0.5) / 12), T_HIGH * up + T_ARCH[k] * T_RISE[i]))
              for k in range(12)] for i, (up, wide) in enumerate(T_DOME)]
    shell(p, rings, _plates)


def _tortoise_head(body):
    with body.bone(NECK, HIPS, body.head(NECK)) as p:
        path(p, SKIN, [(0, -0.060, 0.084), (0, -0.102, 0.085), (0, -0.142, 0.110)], [0.0150, 0.0170, 0.0150], n=8)
    with body.bone(HEAD, NECK, body.head(HEAD)) as p:
        rows = ((-0.126, 0.113, 0.0150, 0.0150, 0), (-0.140, 0.117, 0.0215, 0.0195, 0), (-0.160, 0.117, 0.0210, 0.0180, 0), (-0.176, 0.112, 0.0150, 0.0135, -6), (-0.185, 0.107, 0.0070, 0.0070, -12))
        hull(p, rows, lambda _i, way: UNDER if way.z < -0.45 and way.y > -0.8 else SKIN, n=10)
        path(p, "shadow", [(0.0165, -0.158, 0.1085), (0.0135, -0.1755, 0.1050), (0.0045, -0.1857, 0.1040), (-0.0045, -0.1857, 0.1040), (-0.0135, -0.1755, 0.1050), (-0.0165, -0.158, 0.1085)],
             [0.0010] * 6, n=4)                                                          # the line of its mouth
    for s in (1, -1):
        eye(body, s, (0.0196, -0.158, 0.1185), T_EYE, "black", SKIN)


def _tortoise_legs(body):
    """Thick legs with blunt claws: [(side, front names, hind names)]."""
    legs = []
    for s in (1, -1):
        sides = []
        for name, joints in (("Front", T_FRONT), ("Hind", T_HIND)):
            names = body.limb(name, s, HIPS, joints)
            a, b, c = (mirrored(s, q) for q in joints)
            with body.bone(names[0], HIPS, a) as p:
                path(p, SKIN, [a + Vector((-s * 0.020, 0, 0.006)), a.lerp(b, 0.5), b], [0.0190, 0.0185, 0.0165], n=8)
            with body.bone(names[1], names[0], b) as p:
                blob(p, SKIN, b, (0.0168, 0.0168, 0.0168), n=8, rings=2)
                path(p, SKIN, [b, b.lerp(c, 0.6), c], [0.0165, 0.0155, 0.0150], n=8)
            with body.bone(names[2], names[1], c) as p:
                path(p, SKIN, [c + Vector((0, 0, 0.004)), Vector((c.x, c.y, 0.006)), Vector((c.x, c.y, 0.0005))], [0.0152, 0.0165, 0.0150], n=8)
                for k in (-1, 0, 1):
                    x, y = c.x + k * 0.0085, c.y - 0.0125 + abs(k) * 0.003
                    path(p, UNDER, [(x, y + 0.004, 0.0065), (x, y - 0.0065, 0.0022)], [0.0036, 0.0012], n=5)
            sides.append(names)
        legs.append((s, *sides))
    return legs


def _skateboard(body):
    """A small board on four wheels, its ends turned up, under the belly."""
    with body.bone(BOARD, "Root", (0, 0, 0.044)) as p:
        line = ((0, -0.158, 0.064), (0, -0.126, 0.050), (0, 0.126, 0.050), (0, 0.158, 0.064))
        rings = [[Vector(q) + Vector((x * wide, 0, z)) for x, z in ((-1, 0), (-0.9, 0.0045), (0.9, 0.0045), (1, 0), (0.9, -0.0045), (-0.9, -0.0045))] for q, wide in zip(line, (0.026, 0.050, 0.050, 0.026))]
        shell(p, rings, lambda _i, j, _way: RUBBER if j == 1 else DECK)
        blob(p, UNDER, (0, 0, 0.060), (0.060, 0.090, 0.012), n=10, rings=2)                       # the belly's pad, which the shell rests on
        for y in (-AXLE, AXLE):
            path(p, "metal_galv", [(0, y, 0.047), (0, y, 0.014)], [0.0120, 0.0070], n=6)
    for name, y in zip(AXLES, (-AXLE, AXLE)):
        with body.bone(name, BOARD, (0, y, WHEEL)) as p:
            path(p, "metal_galv", [(-0.046, y, WHEEL), (0.046, y, WHEEL)], [0.0035, 0.0035], n=6)
            for s in (1, -1):
                path(p, TYRE, [(s * 0.026, y, WHEEL), (s * 0.029, y, WHEEL), (s * 0.042, y, WHEEL), (s * 0.045, y, WHEEL)], [WHEEL * 0.86, WHEEL, WHEEL, WHEEL * 0.86], n=12)
                blob(p, WHITE, (s * 0.045, y + 0.008, WHEEL), (0.0016, 0.0032, 0.0032), n=5, rings=1)   # a dot, so that one sees it turn


def tortoise():
    """A tortoise on a small skateboard: it paddles along on its feet, and draws them up and rolls when it has to hurry."""
    body = Pet("GN_Tortoise_01", HIPS, (0, 0, 0.078))
    body.bones[NECK] = (HIPS, Vector((0, -0.092, 0.092)))
    body.bones[HEAD] = (NECK, Vector((0, -0.136, 0.112)))
    with body.bone(HIPS, "Root", body.head(HIPS)) as p:
        _tortoise_shell(p)
    with body.bone(TAIL_BONE, HIPS, (0, 0.100, 0.076)) as p:
        path(p, SKIN, [(0, 0.090, 0.084), (0, 0.120, 0.077), (0, 0.140, 0.074)], [0.0110, 0.0075, 0.0015], n=6)
    _tortoise_head(body)
    legs = _tortoise_legs(body)
    _skateboard(body)
    still = partial(_tortoise_still, legs)
    return body, [
        ("Idle", lambda pose, t: still(pose, T_IDLE, t, alive=1.0), 8.0),
        ("Walk", lambda pose, t: _paddle(legs, pose, t), T_WALK["seconds"]),
        ("Roll", lambda pose, t: _roll(legs, pose, t), T_ROLL["seconds"]),
        ("Sit", lambda pose, t: still(pose, T_SIT, t, alive=1.0), 8.0),
        (LIE, lambda pose, t: still(pose, mixed(T_IDLE, T_SLEEP, between(t, 0.0, 1.0)), 0.0), 1.8),
        (SLEEP, lambda pose, t: still(pose, T_SLEEP, t, asleep=1.0), 5.0),
        (RISE, lambda pose, t: still(pose, mixed(T_SLEEP, T_IDLE, between(t, 0.0, 1.0)), 0.0), 1.6),
    ]


# into: how far the head is drawn into the shell; legs: how far the legs are; neck, head: turned down
T_IDLE = {"into": 0.0, "legs": 0.0, "neck": 0.0, "head": 0.0, "lids": 0.0}
T_SIT = {"into": 0.014, "legs": 0.0, "neck": 0.0, "head": -3.0, "lids": 0.0}
T_UNDER = 0.012                                     # drawn in this far, the neck is down where the head goes in under the rim
T_SLEEP = {"into": 0.070, "legs": 1.0, "neck": 6.0, "head": 4.0, "lids": 1.0}


def _tucked(pose, legs, share):
    """The legs on the floor (0), drawn up against the shell (1) or between."""
    for s, front, hind in legs:
        for names, joints, ahead in ((front, T_FRONT, -1), (hind, T_HIND, 1)):
            pose.shift(names[0], Vector((-s * 0.008, -ahead * 0.022, 0.006)) * share)
            reach(pose, names, mirrored(s, joints[2]) + Vector((-s * 0.018, -ahead * 0.030, 0.030)) * share, tipped(ahead * -50.0 * share))


def _tortoise_still(legs, pose, how, t, alive=0.0, asleep=0.0):
    """On its board: awake it looks about slowly and stretches its neck; asleep it has drawn everything in."""
    breath = wave(t, 3) * alive + wave(t, 2) * asleep
    look = (between(t, 0.08, 0.20) - between(t, 0.34, 0.46)) * alive
    other = (between(t, 0.52, 0.64) - between(t, 0.82, 0.94)) * alive
    pose.shift(NECK, (0, how["into"] - 0.004 * look - 0.0012 * breath, -0.022 * smooth(min(1.0, how["into"] / T_UNDER))))
    pose.turn(NECK, x=how["neck"] - 6.0 * look, z=14.0 * look - 12.0 * other)
    pose.turn(HEAD, x=how["head"] + 4.0 * look, z=22.0 * look - 20.0 * other)
    blink = bump(t, 0.49, 0.010) * alive
    shut(pose, max(how["lids"], blink), T_EYE)
    pose.turn(TAIL_BONE, x=-5.0 * how["legs"], z=10.0 * bump(t, 0.7, 0.04) * alive)
    _tucked(pose, legs, how["legs"])


TURN = tau * WHEEL                                  # metres in one turn of a wheel: a clip is a whole number of turns long


def _wheeled(speed, turns, shown, **more):
    """A gait of so many turns of the wheels at about this speed, in whole keys; `shown` is how many turns one sees: over 30 degrees a key, a wheel seems to stand still or go backwards."""
    seconds = round(turns * TURN / speed * 60) / 60
    return {"speed": turns * TURN / seconds, "seconds": seconds, "shown": shown, **more}


T_WALK = _wheeled(0.15, 1, 1, duty=0.60)
T_ROLL = _wheeled(2.2, 41, 9)


def _spin(pose, turns):
    for name in AXLES:
        pose.turn(name, x=360.0 * turns)


def _paddle(legs, pose, t):
    """Slow steps on the floor beside the board, one front foot with the hind foot across from it."""
    _spin(pose, T_WALK["shown"] * t)
    pose.turn(NECK, x=3.0 * wave(t, 2), z=3.0 * wave(t))
    pose.turn(HEAD, x=-3.0 * wave(t, 2), z=-3.0 * wave(t))
    pose.turn(TAIL_BONE, z=8.0 * wave(t))
    travel = T_WALK["speed"] * T_WALK["seconds"] * T_WALK["duty"]
    for s, front, hind in legs:
        for names, joints, start, inward in ((front, T_FRONT, 0.0 if s > 0 else 0.5, 0.006), (hind, T_HIND, 0.5 if s > 0 else 0.0, -0.006)):
            back, swung = stance(t, start, T_WALK["duty"], travel)
            lift = sin(pi * swung) ** 2                                              # up and down without a knock
            reach(pose, names, mirrored(s, joints[2]) + Vector((0, back + inward, 0.016 * lift)), tipped(16.0 * lift))


def _roll(legs, pose, t):
    """Rolling: the neck stretched ahead, the feet up and trailing a little, swaying on the board."""
    _spin(pose, T_ROLL["shown"] * t)
    sway = wave(t)
    pose.turn(BOARD, y=1.2 * sway)
    for name in AXLES:
        pose.turn(name, y=-1.2 * sway)                                                   # the wheels stay flat on the floor
    pose.turn(HIPS, y=2.2 * sway)
    pose.shift(NECK, (0, -0.008, 0))
    pose.turn(NECK, x=-8.0 + 2.0 * wave(t, 2), y=-1.5 * sway)
    pose.turn(HEAD, x=8.0 - 2.0 * wave(t, 2), z=5.0 * sway)
    pose.turn(TAIL_BONE, x=18.0, z=8.0 * wave(t, 3))
    for s, front, hind in legs:
        for names, joints, back in ((front, T_FRONT, 0.030), (hind, T_HIND, 0.034)):
            flutter = 0.003 * wave(t, 4, 0.25 * s)
            reach(pose, names, mirrored(s, joints[2]) + Vector((s * 0.008, back, 0.034 + flutter)), tipped(42.0))


MODELS = {"rabbit": rabbit, "macaw": macaw, "tortoise": tortoise}
ONCE = (LIE, RISE)
