"""Clips (Run, Attack, Hit, Death, and the spiders' Threat) for the walkers of insects.py and arachnids.py, on the joints crawler_rig.py adds.

Run headless:  python tools/build_clip_samples.py ant     (or spider for the wolf spider, house_spider, scorpion, mantis ... ; prepare() and add_clips()
               are called by that tool). clips_for(key) is the clip table of a model key (insects.CRITTERS).

Written for the body plan: legs are read from the rig (six walk in tripods, eight in two sets of four), sizes come from the skin, and what a model has
(tail, claws, forelegs, jaws, jumping legs, a chain of beads) decides how it attacks. The hoppers have no Run: their Hop is it.
"""

import math

from mathutils import Euler, Matrix, Quaternion, Vector

import clip_kit as kit
import crawler_rig

LEGS = {}                               # tag -> the leg's measured rest points; filled by prepare()
RIG = {}                                # sizes of the built model; filled by add_clips()
CLIPS = {}                              # filled by add_clips(): the table of the model being built
UP = Vector((0, 0, 1))
RUN, ATTACK, HIT, DEATH, THREAT = "Run", "Attack", "Hit", "Death", "Threat"
SPIDERS = ("Spider", "WolfSpider", "OrbWeaver", "JumpingSpider")
HOPPERS = ("Cricket", "Grasshopper")
CATERPILLAR = "Caterpillar"
FANS = {2: ((-0.7, 0.1), (0.7, 0.6)), 3: ((-0.75, 0.1), (0.35, 0.45), (0.75, 0.7)), 4: ((-0.75, 0.1), (-0.35, 0.15), (0.35, 0.55), (0.75, 0.7))}
LIMBS = ("Leg_", "Shin_", "Tip_", "Hind")
SWING = 0.0007                          # metres: a swinging foot clears the floor by at least this, however short the legs
BACK, AHEAD = 0.16, 0.10                # the butt's travel back and forward, as shares of the body's length (a quarter in all)
MISS = 0.00012                          # metres a pinned foot may be off before the butt's travel is cut
CLEAR = 0.002                           # metres in front of the head within which the sting may come below the back's height
SKIN_GAP = 0.000002                     # metres a lifted body is left over the floor
THIN = ("Antenna", "Tail1", "Arm_", "Wrist_", "Jaw_", "Fore_")


def prepare(rig, key):
    """Add the joints to the built rig and measure the legs."""
    LEGS.clear()
    LEGS.update(crawler_rig.prepare(rig, key))
    print("LEGS", key, {t: (round(v["length"] * 1000, 1), round(v["reach"] * 1000, 1)) for t, v in LEGS.items()})


def _measure(rig, key):
    RIG.clear()
    skin = kit.Skin(rig)
    body = skin.points(["Body"])
    all_points = skin.world()
    core = [b.name for b in rig.data.bones if not b.name.startswith(LIMBS)]
    RIG.update(skin=skin, belly=float(body[:, 2].min()), body=body, long=float(all_points[:, 1].max() - all_points[:, 1].min()),
               head=rig.data.bones["Body"].head_local.copy(), names={b.name for b in rig.data.bones}, key=key, core=core)
    if LEGS:
        feet = {s: sorted(v["tip"].y for v in LEGS.values() if v["side"] == s) for s in (1, -1)}
        RIG.update(leg=sum(v["length"] for v in LEGS.values()) / len(LEGS), count=len(LEGS) // 2,
                   spacing=min(b - a for ys in feet.values() for a, b in zip(ys, ys[1:])))


# ===== posing =====================================================================================================

def _turn(rig, name, x=0.0, y=0.0, z=0.0):
    """kit.turn about the BODY's axes, so that a part opens and closes the same way when the body lies on its back."""
    if name not in RIG["names"]:
        return
    _spin(rig, name, Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix())


def _spin(rig, name, turn):
    """Turn a bone about its head by a rotation given in the body's frame."""
    pb = rig.pose.bones[name]
    carry = _carry(rig).to_3x3().normalized()
    spin = carry @ turn @ carry.inverted()
    at = Matrix.Translation(pb.head.copy())
    pb.matrix = at @ spin.to_4x4() @ at.inverted() @ pb.matrix
    kit.update()


def _carry(rig):
    """The matrix that moves a rest point with the body."""
    pb = rig.pose.bones["Body"]
    return pb.matrix @ pb.bone.matrix_local.inverted()


def _planted(leg):
    """Where the foot's last ring stands at rest so that it touches the floor."""
    p = leg["tip"].copy()
    p.z = leg["floor"]
    return p


def _stretched(rig, tag, hip, tip, turned):
    """The last segment's rotation, swung towards the hip-to-foot line as far as needed for the leg to reach (a tarsus rising onto its tip)."""
    bones = [rig.data.bones[s + tag].head_local for s in crawler_rig.SEGMENTS]
    most = 0.99 * ((bones[1] - bones[0]).length + (bones[2] - bones[1]).length)
    along = turned @ LEGS[tag]["tipvec"]
    if (tip - along - hip).length <= most or along.length < 1e-6:
        return turned
    swing = along.rotation_difference(tip - hip)
    for step in range(1, 11):
        out = Quaternion().slerp(swing, step / 10).to_matrix() @ turned
        if (tip - out @ LEGS[tag]["tipvec"] - hip).length <= most:
            break
    return out


def _leg(rig, tag, tip, tip_dir=None, pole=None):
    """Put the foot of a leg at `tip` (armature space); the last segment keeps its rest pitch, yawed with the leg, unless tip_dir gives its direction."""
    leg = LEGS[tag]
    hip = rig.pose.bones["Leg_" + tag].head
    away = Vector((tip.x - hip.x, tip.y - hip.y, 0))
    yaw = 0.0
    if tip_dir is None and away.length > 1e-6:
        yaw = math.atan2(leg["out"].x * away.y - leg["out"].y * away.x, leg["out"].dot(away))
    turned = Matrix.Rotation(yaw, 3, "Z")
    if tip_dir is not None and leg["tipvec"].length > 1e-6:
        turned = leg["tipvec"].rotation_difference(tip_dir).to_matrix()
    turned = _stretched(rig, tag, hip, tip, turned)
    rest = rig.data.bones["Tip_" + tag].matrix_local.to_3x3()
    ankle = tip - turned @ leg["tipvec"]
    pole = UP if pole is None else pole
    miss = kit.plant(rig, "Leg_" + tag, "Shin_" + tag, "Tip_" + tag, ankle, foot_rotation=turned @ rest, pole=pole)
    under = RIG["skin"].lowest(["Shin_" + tag, "Tip_" + tag])
    if under < 0.0:                                    # a toe tipped into the floor: the same pose, that much higher
        miss = kit.plant(rig, "Leg_" + tag, "Shin_" + tag, "Tip_" + tag, ankle - UP * under, foot_rotation=turned @ rest, pole=pole)
    return miss


def _stand_legs(rig):
    for tag in LEGS:
        _leg(rig, tag, _planted(LEGS[tag]))


def _stand(rig):
    """Every foot where it stands at rest, the jumping legs' too."""
    _stand_legs(rig)
    for tag, _ in crawler_rig.SIDES:
        if "Hind_" + tag in RIG["names"]:
            upper, lower, foot = (part + tag for part in crawler_rig.HIND)
            kit.plant(rig, upper, lower, foot, rig.data.bones[foot].head_local)


def _body(rig, pitch=0.0, roll=0.0, yaw=0.0, shift=(0.0, 0.0, 0.0)):
    """Turn and move the body; shift is in leg lengths."""
    kit.turn(rig, "Body", x=pitch, y=roll, z=yaw, shift=Vector(shift) * RIG["leg"])


def _clear_floor(rig, gap=0.02):
    """Lift the body until nothing of it (legs aside) is closer to the floor than `gap` leg lengths."""
    low = RIG["skin"].lowest(RIG["core"])
    want = min(gap * RIG["leg"], RIG["belly"])
    if low < want:
        kit.turn(rig, "Body", shift=(0, 0, want - low))


def _idle(rig, t, keys):
    """Blend towards the first Idle frame with the weight curve(t, keys)."""
    weight = kit.curve(t, keys)
    if weight > 0.0:
        kit.blend_to(rig, RIG["idle"], weight)


def _ends(rig, t, into=0.1, out=0.86):
    """A one-shot starts and ends on the first Idle frame; on the way no feeler or jaw goes under the floor."""
    _lay_thin(rig)
    _idle(rig, t, [(0.0, 1.0), (into, 0.0), (out, 0.0), (1.0, 1.0)])


def _antennae(rig, x=0.0, z=0.0):
    for tag, side in crawler_rig.SIDES:
        _turn(rig, "Antenna_" + tag, x=x, z=side * z)


def _bones_under(rig, name):
    bone = rig.data.bones[name]
    return [name] + [b.name for b in bone.children_recursive]


def _lay(rig, name):
    """Swing a feeler, tail or claw up about its root until none of it is under the floor."""
    bones = _bones_under(rig, name)
    for _ in range(36):
        points = RIG["skin"].points(bones)
        low = points[int(points[:, 2].argmin())]
        if low[2] >= -0.00003:
            return
        head = rig.pose.bones[name].head.copy()
        axis = (Vector(low) - head).cross(UP)
        if axis.length < 1e-6:
            return
        spin = Matrix.Rotation(math.radians(5.0), 4, axis.normalized())
        rig.pose.bones[name].matrix = Matrix.Translation(head) @ spin @ Matrix.Translation(-head) @ rig.pose.bones[name].matrix
        kit.update()


def _lay_thin(rig):
    for name in sorted(RIG["names"]):
        if name.startswith(THIN):
            _lay(rig, name)


# ===== Run ========================================================================================================

def _stride():
    reach = min(v["reach"] for v in LEGS.values())
    return min(0.72 * RIG["spacing"], 0.4 * reach)


def _gait(u, stride):
    """(travel back along the body, lift share) of a foot at phase u of the cycle: half down moving straight back, half swung forward, matching speed."""
    if u < 0.5:
        return -stride / 2 + stride * u / 0.5, 0.0
    s = (u - 0.5) / 0.5
    y = (2 * s ** 3 - 3 * s ** 2 + 1) * stride / 2 + (s ** 3 - 2 * s ** 2 + s) * stride
    y += (-2 * s ** 3 + 3 * s ** 2) * -stride / 2 + (s ** 3 - s ** 2) * stride
    return y, math.sin(math.pi * s) ** 2


def run(rig, t):
    """Alternating sets: left odd legs with right even ones (tripods of six legs, fours of eight), then the others."""
    w = 2 * math.pi * t
    stride = _stride()
    _body(rig, yaw=1.2 * math.sin(w), shift=(0.012 * math.sin(w), 0, -0.045 + 0.008 * math.cos(2 * w)))
    _clear_floor(rig, 0.01)
    _antennae(rig, x=6.0 * math.sin(2 * w), z=5.0 * math.sin(w))
    for tag, leg in LEGS.items():
        first = (leg["index"] + (0 if leg["side"] > 0 else 1)) % 2 == 0
        y, lift = _gait((t + (0.0 if first else 0.5)) % 1.0, stride)
        _leg(rig, tag, _planted(leg) + Vector((0, y, lift * max(0.11 * leg["length"], SWING))))
    _lay_thin(rig)


# ===== Hit ========================================================================================================

def hit(rig, t):
    """Knocked back and up from the front, feet planted, then settling."""
    jolt = kit.curve(t, [(0.04, 0.0), (0.2, 1.0, "out"), (0.45, -0.18), (0.68, 0.06), (0.85, 0.0)])
    if RIG["key"] in HOPPERS:
        jolt *= 0.5                                        # their front legs barely sink into the thorax: a full jolt would draw one out
    _body(rig, pitch=-9.0 * jolt, yaw=3.0 * jolt, shift=(0, 0.14 * jolt, -0.03 * jolt))
    _clear_floor(rig, 0.01)
    _stand(rig)
    _antennae(rig, x=-28.0 * jolt, z=10.0 * jolt)
    for tag, side in crawler_rig.SIDES:
        _turn(rig, "Jaw_" + tag, z=side * 12.0 * jolt)
        _turn(rig, "Arm_" + tag, x=-8.0 * jolt)
    _turn(rig, "Tail1", x=-12.0 * jolt)
    _ends(rig, t, 0.06, 0.82)


# ===== Attack =====================================================================================================

def _raised(rig, tag, spread, lift, stretch):
    """A leg held up in the air, in the body's frame: (tip, direction of the last segment, knee pole). lift is its elevation (degrees), stretch the share
    of its length from hip to tip, spread how far its azimuth turns forward."""
    leg = LEGS[tag]
    out = (leg["out"] * (1 - spread) + Vector((0, -1, 0)) * spread).normalized()
    a, b = math.radians(lift), math.radians(lift + 15.0)
    tip = leg["hip"] + (out * math.cos(a) + UP * math.sin(a)) * leg["length"] * stretch
    carry = _carry(rig)
    direction = carry.to_3x3() @ (out * math.cos(b) + UP * math.sin(b))
    return carry @ tip, direction, UP * math.cos(a) - out * math.sin(a)


def _mix_dir(tag, a, b, s):
    base = LEGS[tag]["tipvec"].normalized() if a is None else a
    return (base * (1 - s) + b * s).normalized()


def _attack_front(rig, tag, t):
    leg = LEGS[tag]
    second = leg["index"] == 1
    raised = kit.curve(t, [(0.1, 0.0), (0.40, 1.0), (0.48, 1.0), (0.58, 0.0, "in")])
    step = 0.72 + (0.06 if leg["index"] + (leg["side"] > 0) == 1 else 0.0)
    struck = kit.curve(t, [(0.47, 0.0), (0.58, 1.0, "in"), (step, 1.0), (step + 0.16, 0.0)])
    back = kit.curve(t, [(step, 0.0), (step + 0.08, 1.0), (step + 0.16, 0.0)])
    tip, direction, pole = _raised(rig, tag, 0.05 if second else 0.35, 14.0 if second else 36.0, 0.8)
    grab = _planted(leg) + Vector((-leg["side"] * 0.04, -0.28 if second else -0.38, 0.0)) * leg["length"]
    target = _planted(leg).lerp(tip, raised).lerp(grab, struck)
    target.z += 0.12 * leg["length"] * back
    aim = _mix_dir(tag, None, direction, raised) if raised > 0 else None
    _leg(rig, tag, target, aim, pole=UP.lerp(pole, raised))


def lunge(rig, t):
    """Spider: rear up with two pairs raised, lunge forward over the planted hind legs to grab, bite, step back."""
    ahead_by = 0.2 * float(RIG["body"][:, 1].max() - RIG["body"][:, 1].min()) / RIG["leg"]
    pitch = kit.curve(t, [(0.08, 0.0), (0.40, -24.0), (0.47, -27.0), (0.58, 11.0, "in"), (0.66, 17.0, "out"), (0.74, 9.0), (0.94, 0.0)])
    ahead = kit.curve(t, [(0.08, 0.0), (0.40, 0.08), (0.47, 0.09), (0.58, -ahead_by, "in"), (0.70, -ahead_by), (0.94, 0.0)])
    height = kit.curve(t, [(0.08, 0.0), (0.40, 0.05), (0.58, -0.04, "in"), (0.66, -0.07, "out"), (0.74, -0.03), (0.94, 0.0)])
    _body(rig, pitch=pitch, shift=(0, ahead, height))
    _clear_floor(rig)
    for tag, leg in LEGS.items():
        if leg["index"] < 2:
            _attack_front(rig, tag, t)
        else:
            _leg(rig, tag, _planted(leg))
    _ends(rig, t, 0.12)


def _strike_curves(t):
    """(wind up, strike): the shared timing of the one-strike attacks. The strike lands in three frames of a 0.8 s clip."""
    wind = kit.curve(t, [(0.08, 0.0), (0.40, 1.0), (0.50, 1.0), (0.57, 0.0, "in")])
    strike = kit.curve(t, [(0.50, 0.0), (0.57, 1.0, "in"), (0.64, 0.88, "out"), (0.72, 0.95), (0.93, 0.0)])
    return wind, strike


def _charge(rig, t, back, ahead, down, up):
    """Crouch back, drive the body forward (leg lengths) over the planted feet with the head pitched `down` degrees; `up` rears the front in the wind-up."""
    wind, strike = _strike_curves(t)
    _body(rig, pitch=down * strike - up * wind, shift=(0, back * wind - ahead * strike, 0.04 * wind * (up > 0) - 0.04 * strike))
    _clear_floor(rig, 0.01)
    _stand(rig)
    return wind, strike


def _butt_front(rig, tag, rear, strike, reach):
    """A first-pair leg: up with the rearing front, down ahead with the ram, stepped back with a little arc."""
    leg = LEGS[tag]
    stand = _planted(leg)
    raised = stand + Vector((0.0, -0.12, 0.3)) * leg["length"]
    ahead = stand + Vector((0.0, -reach, 0.0)) * leg["length"]
    target = stand.lerp(raised, rear).lerp(ahead, strike)
    target.z += 0.1 * leg["length"] * math.sin(math.pi * strike) * (1.0 - rear)
    return _leg(rig, tag, target)


def _ram(rig, rear, strike, drive):
    """The body and legs of a butt: rear and strike are 0..1, drive the share of the full travel the legs can follow. Returns the worst miss of a pinned
    foot (m)."""
    length = float(RIG["body"][:, 1].max() - RIG["body"][:, 1].min())
    travel = drive * length * (BACK * rear - AHEAD * strike)
    hips = max(v["hip"].y for v in LEGS.values()) - RIG["head"].y
    sink = math.sin(math.radians(11.0)) * hips * strike / RIG["leg"]          # tip about the hind hips, so the rear legs are not pulled
    _body(rig, pitch=-18.0 * rear + 11.0 * strike, shift=(0, travel / RIG["leg"], -0.06 * rear - 0.12 * strike - sink))
    _clear_floor(rig, 0.01)
    worst = 0.0
    for tag, leg in LEGS.items():
        if leg["index"]:
            worst = max(worst, _leg(rig, tag, _planted(leg)))
        else:
            _butt_front(rig, tag, rear, strike, min(0.35, drive * AHEAD * length / leg["length"]))
    return worst


def _reachable(rig):
    """The largest share (of 1) of the full travel at which the pinned feet stay where they are, wound back and struck."""
    low, high = 0.0, 1.0
    for _ in range(8):
        middle = (low + high) / 2
        worst = 0.0
        for rear, strike in ((1.0, 0.0), (0.0, 1.0)):
            kit.reset(rig)
            worst = max(worst, _ram(rig, rear, strike, middle))
        low, high = (middle, high) if worst < MISS else (low, middle)
    kit.reset(rig)
    return low


def butt(rig, t):
    """Beetles and bugs: rear the front up with the first pair off the ground, then ram forward head down."""
    rear = kit.curve(t, [(0.08, 0.0), (0.40, 1.0), (0.50, 1.0), (0.60, 0.0, "in")])
    strike = kit.curve(t, [(0.50, 0.0), (0.60, 1.0, "in"), (0.66, 0.9, "out"), (0.73, 0.95), (0.94, 0.0)])
    _ram(rig, rear, strike, RIG["drive"])
    _antennae(rig, x=-24.0 * strike - 10.0 * rear, z=10.0 * rear)
    _ends(rig, t)


def bite(rig, t):
    """Ant and stag beetle: rear a little with the jaws wide, lunge and snap them shut."""
    wind, strike = _charge(rig, t, 0.08, 0.20, 7.0, 16.0 if RIG["key"] == "StagBeetle" else 9.0)
    opened = max(wind, kit.curve(t, [(0.50, 0.0), (0.54, 1.0), (0.59, 0.0, "in")]))
    shut = kit.curve(t, [(0.57, 0.0), (0.62, 1.0), (0.74, 1.0), (0.9, 0.0)])
    for tag, side in crawler_rig.SIDES:
        _turn(rig, "Jaw_" + tag, z=side * (24.0 * opened - 6.0 * shut))
    _antennae(rig, x=-15.0 * strike, z=14.0 * wind)
    _ends(rig, t)


def pinch(rig, t):
    """Earwig: head down, the rear comes up, the pincers open and snap."""
    wind, strike = _strike_curves(t)
    cock = max(wind, strike)
    _body(rig, pitch=9.0 * cock, shift=(0, -0.08 * wind + 0.18 * strike, 0))
    _clear_floor(rig, 0.01)
    _stand(rig)
    opened = max(wind, kit.curve(t, [(0.50, 0.0), (0.54, 1.0), (0.60, 0.0, "in")]))
    for tag, side in crawler_rig.SIDES:
        _turn(rig, "Jaw_" + tag, x=30.0 * wind + 48.0 * strike, z=-side * 26.0 * opened)
    _ends(rig, t)


def seize(rig, t):
    """Mantis: rock back with the forelegs drawn in, then both shoot out and close on the prey."""
    wind, strike = _charge(rig, t, 0.09, 0.24, 9.0, 8.0)
    held = kit.curve(t, [(0.56, 0.0), (0.64, 1.0), (0.76, 1.0), (0.92, 0.0)])
    for tag, side in crawler_rig.SIDES:
        _turn(rig, "Arm_" + tag, x=18.0 * wind - 68.0 * strike + 14.0 * held, z=side * 8.0 * wind)
        _turn(rig, "Fore_" + tag, x=-18.0 * wind + 78.0 * strike - 44.0 * held)
    _antennae(rig, x=-10.0 * strike)
    _ends(rig, t)


def _chain_points(joints, angles):
    """The tail in the side view (y, z): joints at rest of the body pose, turned by each joint's own angle (degrees, a child adding to its parent)."""
    points, turned = [joints[0]], 0.0
    for angle, a, b in zip(angles, joints, joints[1:]):
        turned += angle
        c, s = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        y, z = b[0] - a[0], b[1] - a[1]
        points.append((points[-1][0] + y * c - z * s, points[-1][1] + y * s + z * c))
    return points


def _sting_cost(joints, angles, goal, front, top):
    """How bad a pose of the tail is: the tip away from the goal, any of the tail low over the back, and sharp joints."""
    points = _chain_points(joints, angles)
    middles = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(points, points[1:])]
    low = sum(max(0.0, top - z) ** 2 for y, z in points[1:] + middles if y > front + CLEAR)
    miss = (points[-1][0] - goal[0]) ** 2 + (points[-1][1] - goal[1]) ** 2
    return miss + 4.0 * low + 1e-8 * sum(a * a for a in angles)


def _solve_sting(rig):
    """The joint angles that bring the stinger down in front of the head, at prey height between the claws, with the body lunged."""
    kit.reset(rig)
    _lunged(rig, 1.0)
    height = float(RIG["skin"].co[:, 2].max())
    tail = RIG["skin"].points(["Tail6"])
    heads = [rig.pose.bones[f"Tail{n}"].head for n in range(1, 7)]
    joints = [(h.y, h.z) for h in heads]
    far = max(tail, key=lambda p: (p[1] - heads[-1].y) ** 2 + (p[2] - heads[-1].z) ** 2)
    joints.append((float(far[1]), float(far[2])))
    core = RIG["skin"].points(["Body"])
    front = float(core[:, 1].min())
    goal = (front - 0.15 * RIG["leg"], 0.3 * height)
    top = float(core[:, 2].max()) + 0.1 * RIG["leg"]
    starts = ([50.0, 20.0, -15.0, -20.0, -25.0, -30.0], [70.0, 10.0, 0.0, -30.0, -40.0, -20.0], [40.0, 40.0, 0.0, -10.0, -30.0, -50.0])
    angles = min((_descend(joints, list(a), goal, front, top) for a in starts), key=lambda a: _sting_cost(joints, a, goal, front, top))
    tip = _chain_points(joints, angles)[-1]
    print(f"STING tip y {tip[0] * 1000:.1f} z {tip[1] * 1000:.1f} mm, goal y {goal[0] * 1000:.1f} z {goal[1] * 1000:.1f}, head front {front * 1000:.1f}")
    kit.reset(rig)
    return angles


def _descend(joints, angles, goal, front, top):
    """Lower _sting_cost one joint at a time, halving the step when nothing helps."""
    step = 16.0
    best = _sting_cost(joints, angles, goal, front, top)
    while step > 0.2:
        improved = False
        for n, sign in ((n, sign) for n in range(6) for sign in (1.0, -1.0)):
            trial = list(angles)
            trial[n] = max(-85.0, min(85.0, trial[n] + sign * step))
            cost = _sting_cost(joints, trial, goal, front, top)
            if cost < best:
                angles, best, improved = trial, cost, True
        step = step if improved else step / 2
    return angles


def _lunged(rig, weight):
    """The body pushed forward and tipped nose down, which tilts the tail's root up; the feet stay."""
    _body(rig, pitch=14.0 * weight, shift=(0, -0.42 * weight, -0.05 * weight))
    _clear_floor(rig, 0.01)
    _stand(rig)


def sting(rig, t):
    """Scorpion: the claws reach out and close on the prey, then the tail whips over the head and stings between them, holds and draws back."""
    reach = kit.curve(t, [(0.08, 0.0), (0.30, 1.0), (0.74, 1.0), (0.94, 0.0)])
    shut = kit.curve(t, [(0.28, 0.0), (0.40, 1.0, "in"), (0.74, 1.0), (0.90, 0.0)])
    cock = kit.curve(t, [(0.22, 0.0), (0.46, 1.0), (0.50, 1.0), (0.62, 0.0, "in")])
    strike = kit.curve(t, [(0.50, 0.0), (0.62, 1.0, "in"), (0.73, 1.0), (0.96, 0.0)])
    _lunged(rig, max(0.5 * reach, strike))
    for n, (back, whip) in enumerate(zip((-10.0, -5.0, 0.0, 0.0, 0.0, 0.0), RIG["sting"]), 1):
        _turn(rig, f"Tail{n}", x=back * cock + whip * strike)
    for tag, side in crawler_rig.SIDES:
        _turn(rig, "Arm_" + tag, x=-6.0 * reach, z=side * (10.0 * reach - 20.0 * shut))
        _turn(rig, "Wrist_" + tag, z=side * (6.0 * reach - 14.0 * shut))
        _turn(rig, "Finger_" + tag, z=-side * 26.0 * reach * (1.0 - shut))
    _ends(rig, t)


def kick(rig, t):
    """Cricket and grasshopper: head down on the front legs, both jumping legs tuck, then lash straight back."""
    tuck = kit.curve(t, [(0.08, 0.0), (0.42, 1.0), (0.50, 1.0), (0.55, 0.0, "in")])
    out = kit.curve(t, [(0.50, 0.0), (0.56, 1.0, "in"), (0.66, 0.85, "out"), (0.74, 0.9), (0.93, 0.0)])
    _body(rig, pitch=4.0 * tuck + 12.0 * out, shift=(0, -0.12 * tuck - 0.18 * out, 0))
    _clear_floor(rig, 0.01)
    _stand_legs(rig)
    for tag, _ in crawler_rig.SIDES:
        _turn(rig, "Hind_" + tag, x=12.0 * tuck - 42.0 * out)
        _turn(rig, "HindShin_" + tag, x=-14.0 * tuck + 74.0 * out)
        _turn(rig, "HindTip_" + tag, x=-18.0 * out)
    _antennae(rig, x=14.0 * tuck, z=8.0 * out)
    _ends(rig, t)


# ===== Threat =====================================================================================================

def threat(rig, t):
    """Front end up, the first two pairs high and spread, a slow sway, the back pairs planted."""
    w = 2 * math.pi * t
    sway = math.sin(w)
    _body(rig, pitch=-25.0 + 2.5 * math.sin(w + 0.7), roll=3.0 * sway, yaw=2.5 * math.cos(w), shift=(0.025 * sway, 0.04, 0.05))
    _clear_floor(rig, 0.06)
    for tag, leg in LEGS.items():
        if leg["index"] < 2:
            second = leg["index"] == 1
            wave = 4.0 * math.sin(w + leg["index"] * 2.0)
            tip, direction, pole = _raised(rig, tag, 0.0 if second else 0.42, (40.0 if second else 44.0) + wave, 0.98)
            _leg(rig, tag, tip, direction, pole)
        else:
            _leg(rig, tag, _planted(leg))


# ===== Death ======================================================================================================

def _level_pitch():
    """The pitch at which, on its back, the head end and the abdomen both reach the floor (from the body's rest skin)."""
    body = RIG["body"]
    hips = [v["hip"].y for v in LEGS.values()]
    mid = float(body[:, 1].mean()) if RIG["key"] in HOPPERS else sum(hips) / len(hips)      # a hopper's Leg_ bones are all in front
    front, rear = body[body[:, 1] < mid], body[body[:, 1] >= mid]
    low, high = -30.0, 30.0
    for _ in range(30):
        angle = (low + high) / 2
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        a, b = (float((-(p[:, 1] * s + (p[:, 2] - RIG["head"].z) * c)).min()) for p in (front, rear))
        low, high = (low, angle) if a > b else (angle, high)
    return (low + high) / 2


def _curled(tag):
    """A dead leg in the body's frame (flexed over the belly): tip, direction of the last segment, knee pole."""
    leg = LEGS[tag]
    out, index = leg["out"], leg["index"]
    ankle = leg["hip"] + out * leg["reach"] * (0.20 + 0.08 * (index % 2))
    ankle.z = leg["hip"].z - leg["length"] * (0.32 - 0.02 * index)
    direction = (-out * 0.8 + Vector((0, 0, -0.55))).normalized()
    line = ankle - leg["hip"]
    dorsal = out * -line.z + UP * line.dot(out)            # square to hip-ankle, on the rest side: the knee leads the flexion
    return ankle + direction * leg["tipvec"].length, direction, dorsal.normalized()


def _tucked(tag):
    """A low-side leg folded out of the way of the roll: hardly any width, swept fore or aft under the belly. (tip, last segment's direction, knee pole)"""
    leg = LEGS[tag]
    fan, width = FANS[RIG["count"]][leg["index"]]
    ahead = Vector((0, 1 if fan > 0 else -1, 0))
    tip = leg["hip"] + Vector((leg["side"] * leg["reach"] * width, leg["reach"] * fan, -leg["length"] * 0.15))
    return tip, ahead, ahead + Vector((0, 0, 0.6))


def _high_leg(rig, tag, t, curl):
    """A leg on the side that goes up: planted, then curling in the body's frame."""
    leg = LEGS[tag]
    free = kit.curve(t, [(0.20, 0.0), (0.34, 1.0)])
    tip, direction, pole = _curled(tag)
    carry = _carry(rig)
    held = carry @ leg["tip"].lerp(tip, curl)
    target = _planted(leg).lerp(held, free)
    target.z = max(target.z, leg["floor"] if free < 1.0 else target.z)
    aim = None
    if curl > 0.0:
        aim = _mix_dir(tag, None, direction, curl)
        aim = (aim * (1 - free) + (carry.to_3x3() @ aim) * free).normalized()
    _leg(rig, tag, target, aim, pole=UP.lerp(pole, curl))


def _stretch_out(rig, tag, target, weight, ahead):
    """Move a folded foot fore or aft until the leg lies along the floor: a foot close under a low hip would drive the knee into the ground."""
    hip = rig.pose.bones["Leg_" + tag].head
    flat = Vector((target.x - hip.x, target.y - hip.y, 0))
    short = 0.75 * LEGS[tag]["length"] - flat.length
    if short > 0.0:
        target += ahead * short * weight
    belly = _carry(rig).to_3x3() @ -UP                  # the way the belly faces: clear of the flank that is rolling down
    belly.z = 0.0
    target += belly * LEGS[tag]["length"] * (0.15 + 0.12 * LEGS[tag]["index"]) * weight


def _low_leg(rig, tag, t, curl):
    """A leg on the side the body rolls onto: folds flat before the roll, joins the curl once the body is over."""
    leg = LEGS[tag]
    fold = kit.curve(t, [(0.05, 0.0), (0.25, 1.0)])
    over = kit.curve(t, [(0.42, 0.0), (0.68, 1.0)])
    tip, ahead, pole = _tucked(tag)
    end, end_direction, end_pole = _curled(tag)
    carry = _carry(rig)
    target = _planted(leg).lerp(carry @ tip.lerp(end, over * curl), fold)
    if over < 1.0:
        target.z = max(target.z, leg["floor"])
        _stretch_out(rig, tag, target, fold * (1 - over), ahead)
    aim = None
    if fold > 0.0:
        aim = _mix_dir(tag, None, ahead, fold)
        aim = _mix_dir(tag, aim, end_direction, over)
        aim = (aim * (1 - fold) + (carry.to_3x3() @ aim) * fold).normalized()
    level = carry.to_3x3().inverted() @ pole           # while the body tumbles the folded knee stays up in the world, off the floor
    _leg(rig, tag, target, aim, pole=UP.lerp(level, fold).lerp(end_pole, over))


def _tail_flat(rig, weight):
    """Straighten the scorpion's hoop out behind it."""
    if "Tail1" not in RIG["names"]:
        return
    heads = [rig.data.bones[f"Tail{n}"].head_local for n in range(1, 7)]
    steps = [b - a for a, b in zip(heads, heads[1:])]
    steps.append(Vector((0, -0.4, -1.0)))              # the needle hangs down and forward
    turned, before = 0.0, 0.0
    for n, step in enumerate(steps, 1):
        lean = math.degrees(math.atan2(step.z, step.y))
        lean += 360.0 if lean < before - 90.0 else 0.0
        before = lean
        _turn(rig, f"Tail{n}", x=(-lean - turned) * weight)
        turned = -lean


def _fold_hind(rig, weight):
    """A dead hopper's jumping legs: the thigh back along the body, the shin folded forward against it, the foot following the shin."""
    for tag, side in crawler_rig.SIDES:
        if "Hind_" + tag not in RIG["names"]:
            continue
        bones = [part + tag for part in crawler_rig.HIND]
        for n, way in enumerate(((0.3, 1.0, 0.05), (0.5, -1.0, 0.0), (0.4, -1.0, 0.0))):
            head = rig.pose.bones[bones[n]].head
            if n < 2:
                end = rig.pose.bones[bones[n + 1]].head
            else:
                end = Vector(max(RIG["skin"].points([bones[n]]), key=lambda p: (Vector(p) - head).length))
            now = _carry(rig).to_3x3().normalized().inverted() @ (end - head)
            swing = now.normalized().rotation_difference(Vector((way[0] * side, way[1], way[2])).normalized())
            _spin(rig, bones[n], Quaternion().slerp(swing, weight).to_matrix())


def death(rig, t):
    """The legs lose pressure, the low side folds, it tumbles onto its back and the legs curl over the belly; a last twitch, then still."""
    sink = kit.curve(t, [(0.04, 0.0), (0.22, -0.85, "in")])
    roll = kit.curve(t, [(0.26, 0.0), (0.48, 180.0, "in"), (0.55, 169.0, "out"), (0.62, 180.0, "in")])
    pitch = kit.curve(t, [(0.04, 0.0), (0.22, 3.0), (0.48, _level_pitch())])
    _body(rig, pitch=pitch, roll=roll)
    turned = min(1.0, max(0.0, roll / 60.0))
    drop = sink * RIG["belly"] * (1 - turned) - RIG["skin"].lowest(["Body"]) * turned
    kit.turn(rig, "Body", shift=(0, 0, drop))
    _tail_flat(rig, kit.curve(t, [(0.1, 0.0), (0.5, 1.0, "in")]))
    twitch = kit.curve(t, [(0.70, 0.0), (0.73, 1.0, "out"), (0.77, 0.15), (0.80, 0.6, "out"), (0.85, 0.0)])
    for tag, leg in LEGS.items():
        late = 0.02 * leg["index"] + (0.03 if leg["side"] > 0 else 0.0)
        curl = kit.curve(t - late, [(0.08, 0.0), (0.30, 0.45), (0.66, 1.0)])
        if leg["index"] in (0, 2) and leg["side"] > 0 or leg["index"] == 1 and leg["side"] < 0:
            curl -= 0.16 * twitch
        if leg["side"] > 0:
            _low_leg(rig, tag, t, curl)
        else:
            _high_leg(rig, tag, t, curl)
    slack = kit.curve(t, [(0.2, 0.0), (0.66, 1.0)])
    for tag, side in crawler_rig.SIDES:
        _turn(rig, "Antenna_" + tag, z=side * 25.0 * slack)
        _turn(rig, "Jaw_" + tag, z=(side if RIG["key"] != "Earwig" else -side) * 14.0 * slack)
        _turn(rig, "Arm_" + tag, z=side * 14.0 * slack)
    _fold_hind(rig, slack)
    _lay_thin(rig)
    low = RIG["skin"].lowest()
    if low < 0.0:
        kit.turn(rig, "Body", shift=(0, 0, -low))
    _idle(rig, t, [(0.0, 1.0), (0.1, 0.0)])


# ===== Caterpillar ================================================================================================

def _chain():
    """The beads from the head to the tail (the second is the body bone itself)."""
    return ["Head", "Body"] + [f"Seg{i}" for i in range(1, 20) if f"Seg{i}" in RIG["names"]]


def _place_chain(rig, pitches, anchor, moved=(), whole=None):
    """Lay the beads out as a chain. pitches: degrees about X of each bead (positive: its front end down); the bead number `anchor` stays where it is at
    rest and the others follow it, joint to joint. moved: a shift (y, z) per bead; whole: a matrix that turns the result (the fall onto its side)."""
    names = _chain()
    rest = [rig.data.bones[n].head_local.copy() for n in names]
    turns = [Matrix.Rotation(math.radians(p), 3, "X") for p in pitches]
    links = [Matrix.Rotation(math.radians((a + b) / 2), 3, "X") for a, b in zip(pitches, pitches[1:])]       # a joint turns with both its beads
    heads = [None] * len(names)
    heads[anchor] = rest[anchor]
    for i in range(anchor - 1, -1, -1):
        heads[i] = heads[i + 1] + links[i] @ (rest[i] - rest[i + 1])
    for i in range(anchor + 1, len(names)):
        heads[i] = heads[i - 1] + links[i - 1] @ (rest[i] - rest[i - 1])
    for i, shift in enumerate(moved):
        heads[i] = heads[i] + Vector((0, *shift))
    order = [1, 0] + list(range(2, len(names)))                  # the body bone first: the others hang on it
    for i in order:
        m = turns[i].to_4x4() @ rig.data.bones[names[i]].matrix_local.to_3x3().to_4x4()
        m.translation = heads[i]
        rig.pose.bones[names[i]].matrix = m if whole is None else whole @ m
        kit.update()


def _ground_all(rig):
    low = RIG["skin"].lowest()
    kit.turn(rig, "Body", shift=(0, 0, -low))


def crawl(rig, t):
    """A wave of humps running from the tail to the head, fast."""
    w = 2 * math.pi * t
    names = _chain()
    unit = RIG["long"] / len(names)
    lift = [0.45 * unit * max(0.0, math.sin(w + 1.2 * i)) ** 2 for i in range(len(names))]
    pitches = [13.0 * math.sin(w + 1.2 * i + 1.3) for i in range(len(names))]
    lift[0], pitches[0] = lift[1], pitches[1]              # the head moves as one with the body bead: it barely overlaps it
    _place_chain(rig, pitches, 1, [(0.16 * unit * math.cos(w + 1.2 * max(i, 1)), lift[i]) for i in range(len(names))])
    _ground_all(rig)


def rear_up(rig, t):
    """The front third rises off the leaf, then whips down head first."""
    wind, strike = _strike_curves(t)
    up = [-18.0, -18.0, -17.0, -15.0, -9.0, -4.0]
    down = [16.0, 8.0, 0.0]
    count = len(_chain())
    pitches = [(up[i] * wind if i < len(up) else 0.0) + (down[i] * strike if i < len(down) else 0.0) for i in range(count)]
    _place_chain(rig, pitches, 7)
    low = RIG["skin"].lowest()
    if low < 0.0:
        kit.turn(rig, "Body", shift=(0, 0, -low))
    _ends(rig, t)


def recoil(rig, t):
    """The front jerks up and back, then eases down."""
    jolt = kit.curve(t, [(0.04, 0.0), (0.2, 1.0, "out"), (0.45, -0.1), (0.75, 0.0)])
    count = len(_chain())
    pitches = [-10.0 * jolt * max(0.0, 1 - i / 5) for i in range(count)]
    _place_chain(rig, pitches, 6, [(0.0009 * jolt * max(0.0, 1 - i / 7), 0.0) for i in range(count)])
    low = RIG["skin"].lowest()
    if low < 0.0:
        kit.turn(rig, "Body", shift=(0, 0, -low))
    _ends(rig, t, 0.06, 0.8)


def curl_up(rig, t):
    """It flinches, curls its ends towards its belly and topples onto its side."""
    curl = kit.curve(t, [(0.05, 0.0), (0.45, 1.0), (0.75, 1.0), (0.82, 0.96), (0.87, 1.0)])
    over = kit.curve(t, [(0.20, 0.0), (0.52, 90.0, "in"), (0.60, 82.0, "out"), (0.68, 90.0, "in")])
    count = len(_chain())
    middle = count // 2
    pitches = [(middle - i) * 17.0 * curl for i in range(count)]
    roll = Matrix.Rotation(math.radians(over), 4, "Y")
    pivot = Matrix.Translation(Vector((0, 0, RIG["head"].z)))
    _place_chain(rig, pitches, middle, whole=pivot @ roll @ pivot.inverted())
    _ground_all(rig)
    _idle(rig, t, [(0.0, 1.0), (0.1, 0.0)])


# ===== the clips ==================================================================================================

ATTACKS = {"Scorpion": sting, "Mantis": seize, "Ant": bite, "StagBeetle": bite, "Earwig": pinch, "Cricket": kick, "Grasshopper": kick,
           **{name: lunge for name in SPIDERS}}


def _grounded(pose):
    """The pose with nothing under the floor: tests/test_insects.py holds every key of every clip above it."""
    def held(rig, t):
        pose(rig, t)
        low = RIG["skin"].lowest()
        if low < 0.0:
            kit.turn(rig, "Body", shift=(0, 0, SKIN_GAP - low))
    return held


def clips_for(key):
    """{name: (pose, seconds, fps, loop)} of the insects.CRITTERS key."""
    if key == CATERPILLAR:
        return {RUN: (crawl, 0.5, 60, True), ATTACK: (rear_up, 0.9, 60, False), HIT: (recoil, 0.45, 60, False), DEATH: (curl_up, 1.6, 60, False)}
    table = {ATTACK: (ATTACKS.get(key, butt), 0.8, 60, False), HIT: (hit, 0.45, 60, False), DEATH: (death, 1.6, 60, False)}
    if key not in HOPPERS:
        table = {RUN: (run, 0.25, 60, True), **table}
    if key in SPIDERS:
        table[THREAT] = (threat, 3.0, 30, True)
    return table


def key_all(rig, key):
    """The site build's one call: key every clip of this model onto its rig (prepare() and the insects' own clips come first)."""
    kit.reset(rig)
    add_clips(rig, key)
    for name, (pose, seconds, fps, loop) in CLIPS.items():
        kit.key_clip(rig, name, pose, seconds, fps=fps, loop=loop)


def add_clips(rig, key):
    """Measure the built model before the clips are keyed; Idle must be on the rig already."""
    _measure(rig, key)
    RIG["idle"] = kit.clip_pose(rig, "Idle", 0.0)
    if key == "Scorpion":
        RIG["sting"] = _solve_sting(rig)
    if key not in ATTACKS and key != CATERPILLAR:
        RIG["drive"] = _reachable(rig)
        print(f"BUTT {key} travel {RIG['drive'] * (BACK + AHEAD):.3f} of the body")
    CLIPS.clear()
    CLIPS.update({name: (_grounded(pose), *rest) for name, (pose, *rest) in clips_for(key).items()})
    if LEGS:
        print("CRAWLER", key, f"leg {RIG['leg'] * 1000:.1f} mm, stride {_stride() * 1000:.1f} mm, run {_stride() / 0.125:.3f} m/s")
