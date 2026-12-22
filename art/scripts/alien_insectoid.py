"""Insectoid: a mantis-like biped on bent hind legs. Hunter, warrior and burrower share the bone names of the first Insectoid
(Root > Hips > Spine > Head, UpperArm_x > Fore_x, Arm2_x; Hips > Abdomen, Thigh_x > Shin_x > Foot_x), with mandible and antenna bones added."""

from math import pi, radians, sin

from mathutils import Euler, Vector

from alien_rig import FPS, SIDES, Body, Pose, plant, stand, step, walking, wave
from alien_shapes import ball, eye, flow, path, skin, spike

CLAW, EYE = "horn_cream", "paint_yellow"


def _plate(p, colour, centre, rx, ry, tall, tilt=0.0, n=8):
    """One shell plate: a shallow cap standing just proud of the body, its lower edge flared over the next one."""
    c = Vector(centre)
    up = Vector((0.0, sin(tilt), 1.0)).normalized()
    path(p, colour, (c - up * tall * 0.5, c - up * tall * 0.2, c + up * tall * 0.3, c + up * tall * 0.5),
         ((rx * 1.06, ry * 1.08), (rx, ry), (rx * 0.8, ry * 0.8), (rx * 0.35, ry * 0.35)), n=n)


def _joint(p, colour, at, r):
    ball(p, colour, at, r, n=6, rings=2)


def _head(body, centre, seat, width, shell, joint, horns=False, feelers=1.0):
    """`seat` is the (y, z) inside the thorax the neck grows from."""
    _, y, z = centre
    neck = (0, y + 0.06, z - 0.16)
    with body.bone("Head", "Spine", neck) as p:
        _joint(p, joint, neck, 0.07)
        path(p, joint, ((0, y + 0.01, z - 0.07), neck, (0, seat[0], seat[1])), (0.05, 0.058, 0.065), n=6)
        skin(p, [((0, y - 0.05, z - 0.17), (0, 0, 1), 0.035, 0.035), ((0, y, z - 0.05), (0, 0, 1), width * 0.3, 0.085),
                 ((0, y, z + 0.075), (0, 0, 1), width * 0.56, 0.095), ((0, y + 0.015, z + 0.15), (0, 0, 1), width * 0.3, 0.065)],
             lambda i, j, d: joint if d.z > 0.85 else shell, n=10)
        for side, s in SIDES:
            eye(p, (s * width * 0.55, y - 0.035, z + 0.07), 0.082, look=(s * 0.55, -0.8, 0.05), ball_colour=EYE, size=0.78, n=10, rings=6, squash=1.2)
            path(p, "black", ((s * 0.02, y - 0.092, z - 0.02), (s * 0.045, y - 0.095, z - 0.02)), (0.012, 0.012), n=5)
            if horns:
                flow(p, CLAW, ((s * 0.07, y + 0.02, z + 0.12), (s * 0.19, y + 0.07, z + 0.27), (s * 0.31, y + 0.17, z + 0.4)), (0.05, 0.035, 0.003), n=6, steps=1)
        _plate(p, joint, (0, y + 0.01, z + 0.13), width * 0.22, 0.06, 0.07)
    for side, s in SIDES:
        root = (s * 0.045, y - 0.06, z - 0.1)
        with body.bone(f"Mandible_{side}", "Head", root) as p:
            flow(p, CLAW, (root, (s * 0.1, y - 0.15, z - 0.17), (s * 0.05, y - 0.2, z - 0.235), (s * 0.006, y - 0.19, z - 0.255)), (0.03, 0.024, 0.016, 0.003), n=5, steps=2)
            spike(p, CLAW, (s * 0.075, y - 0.17, z - 0.2), (s * 0.02, y - 0.17, z - 0.2), 0.012)
        base = (s * 0.05, y - 0.035, z + 0.13)
        with body.bone(f"Antenna_{side}", "Head", base) as p:
            flow(p, joint, (base, (s * 0.09, y - 0.13, z + 0.13 + 0.17 * feelers), (s * 0.19, y - 0.11, z + 0.13 + 0.28 * feelers), (s * 0.31, y - 0.02, z + 0.13 + 0.3 * feelers)),
                 (0.019, 0.014, 0.01, 0.004), n=4, steps=2)


def _leg(body, s, side, hip_z, spread, shell, joint, thick):
    hip, knee = (s * 0.14, 0.12, hip_z), (s * spread, -0.22, hip_z * 0.62)
    ankle, toe = (s * (spread - 0.02), 0.24, 0.27), (s * spread, 0.02, max(0.055, 0.048 * thick + 0.002))
    with body.bone(f"Thigh_{side}", "Hips", hip) as p:
        _joint(p, joint, hip, 0.085 * thick)
        flow(p, shell, (hip, Vector(hip).lerp(Vector(knee), 0.45), knee), (0.075 * thick, 0.095 * thick, 0.05 * thick), n=6, steps=1)
    with body.bone(f"Shin_{side}", f"Thigh_{side}", knee) as p:
        _joint(p, joint, knee, 0.066 * thick)
        flow(p, shell, (knee, Vector(knee).lerp(Vector(ankle), 0.35), ankle), (0.05 * thick, 0.062 * thick, 0.032 * thick), n=6, steps=1)
        for k in (0.35, 0.55, 0.75):
            at = Vector(knee).lerp(Vector(ankle), k)
            spike(p, CLAW, at, at + Vector((0, 0.09 * thick, 0.03)), 0.018 * thick)
    with body.bone(f"Foot_{side}", f"Shin_{side}", ankle) as p:
        _joint(p, joint, ankle, 0.045 * thick)
        path(p, shell, (ankle, toe), (0.034 * thick, 0.04 * thick), n=5)
        _joint(p, joint, toe, 0.048 * thick)
        for dx, dy in ((-0.085, -0.17), (0.0, -0.22), (0.085, -0.17), (0.0, 0.12)):
            mid = Vector((toe[0] + dx * 0.7, toe[1] + dy * 0.7, 0.05))
            tip = Vector((toe[0] + dx, toe[1] + dy, 0.0))
            flow(p, CLAW, (toe, mid, tip + Vector((0, 0, 0.012))), (0.032 * thick, 0.022 * thick, 0.006), n=4, steps=1)


def _raptor_arm(body, side, sh, el, wr, shell, joint, thick, teeth, reach):
    with body.bone(f"UpperArm_{side}", "Spine", sh) as p:
        _joint(p, joint, sh, 0.085 * thick)
        flow(p, shell, (sh, Vector(sh).lerp(Vector(el), 0.5), el), (0.06 * thick, 0.075 * thick, 0.05 * thick), n=6, steps=1)
    with body.bone(f"Fore_{side}", f"UpperArm_{side}", el) as p:
        _joint(p, joint, el, 0.065 * thick)
        flow(p, shell, (el, Vector(el).lerp(Vector(wr), 0.4), wr), (0.065 * thick, 0.078 * thick, 0.036 * thick), n=6, steps=1)
        for k in range(teeth):
            at = Vector(el).lerp(Vector(wr), (k + 0.8) / (teeth + 0.6))
            spike(p, CLAW, at, at + Vector(reach), 0.024 * thick, n=5)
        _joint(p, joint, wr, 0.042 * thick)


def _small_arm(body, s, side, sh, el, hand, joint):
    with body.bone(f"Arm2_{side}", "Spine", sh) as p:
        _joint(p, joint, sh, 0.045)
        path(p, joint, (sh, el), (0.034, 0.028), n=6)
        _joint(p, joint, el, 0.03)
        path(p, joint, (el, hand), (0.028, 0.018), n=6)
        for dz in (-0.04, 0.035):
            spike(p, CLAW, hand, (hand[0] - s * 0.02, hand[1] - 0.1, hand[2] + dz), 0.014)


def _trunk(body, shell, under, joint, rows, hip_z, plates):
    """The pelvis (main bone) and the thorax on the Spine: rows of (y, z, rx, ry), and shell plates (y, z, rx, ry, tall) over its back."""
    _joint(body.p, joint, (0, 0.1, hip_z), 0.15)
    _plate(body.p, shell, (0, 0.11, hip_z), 0.17, 0.15, 0.17)
    with body.bone("Spine", "Hips", (0, 0.09, hip_z + 0.06)) as p:
        _joint(p, joint, (0, 0.085, hip_z + 0.08), 0.1)
        skin(p, [((0, y, z), (0, -0.2, 1), rx, ry) for y, z, rx, ry in rows],
             lambda i, j, d: under if d.y < -0.6 and abs(d.x) < 0.62 else shell, n=10)
        for y, z, rx, ry, tall in plates:
            _plate(p, shell, (0, y, z), rx, ry, tall, n=10)


def _ringed(shell, under, joint):
    """A skin() picker for an abdomen: pale underneath, the rest in rings of shell and joint."""
    def pick(i, _j, way):
        if way.z < -0.2:
            return under
        return shell if i % 2 else joint
    return pick


def _seamed(shell, under, joint):
    """A skin() picker for a domed back: a seam down the middle, pale underneath."""
    def pick(_i, _j, way):
        if abs(way.x) < 0.16 and way.z > 0.3:
            return joint
        return under if way.z < -0.35 else shell
    return pick


def _abdomen(body, shell, under, joint, rows, bands):
    with body.bone("Abdomen", "Hips", (0, 0.2, rows[0][1])) as p:
        _joint(p, joint, (0, 0.2, rows[0][1]), 0.1)
        skin(p, [((0, y, z), (0, 1, 0), rx, rz) for y, z, rx, rz in rows], _ringed(shell, under, joint), n=10)
        for y, z, rx, rz in bands:
            path(p, shell, ((0, y - 0.09, z + 0.035), (0, y, z + 0.03), (0, y + 0.1, z - 0.01)), ((rx * 1.02, rz * 0.9), (rx, rz), (rx * 0.6, rz * 0.5)), n=10)


# ----------------------------------------------------------------------------------------------------------------------
# Clips
# ----------------------------------------------------------------------------------------------------------------------

LEGS = (("Thigh_L", "Shin_L", "Foot_L", 0.0), ("Thigh_R", "Shin_R", "Foot_R", 0.5))


def _face(pose, t, times=2):
    for side, s in SIDES:
        pose.turn(f"Mandible_{side}", z=s * 9.0 * (0.5 - 0.5 * sin(2 * pi * times * t + 1.5)))
        pose.turn(f"Antenna_{side}", x=8.0 * wave(t, times, 0.2 * s), y=s * 7.0 * wave(t, 1, 0.3))


def _idle(raised, tail):
    """`tail` sets the abdomen back, clear of the thorax (metres)."""
    def move(pose, t):
        _breathe(pose, t, raised)
        pose.shift("Abdomen", (0, tail, 0))
    return move


def _breathe(pose, t, raised):
    breath = wave(t, 2)
    pose.shift("Hips", (0.012 * wave(t), 0, -0.012 * (1.0 + breath)))
    pose.turn("Spine", x=1.5 * breath, z=-2.0 * wave(t))
    pose.turn("Head", x=3.0 * wave(t, 1, 0.15), z=12.0 * wave(t, 1, 0.06) + 5.0 * wave(t, 3))
    pose.turn("Abdomen", x=3.0 * wave(t, 1, 0.1) + breath, z=6.0 * wave(t))
    for side, s in SIDES:
        pose.turn(f"UpperArm_{side}", x=2.5 * wave(t, 1, 0.15 * s) - raised)
        pose.turn(f"Fore_{side}", x=4.0 * wave(t, 2, 0.15 * s) - raised)
        pose.turn(f"Arm2_{side}", x=7.0 * wave(t, 3, 0.3 * s), z=s * 4.0 * wave(t))
    _face(pose, t)
    stand(pose, LEGS)


# What a gait does to keep a body out of itself: `tail` sets the abdomen back and `reach` the small arms forward (metres), `splay` turns the
# knees out (degrees, negative), `dip` lowers the tip of an abdomen that would curl into the back (degrees) and calms its bounce, `wide`
# holds the upper arms further out and `small` the small arms lower (degrees).
UNTOUCHED = {"tail": 0.0, "reach": 0.0, "splay": 0.0, "dip": 0.0, "wide": 0.0, "small": 0.0}


def _gait(stride, lift, duty, lean, drop, bob, arms, raised=0.0, running=0.0, clear=UNTOUCHED):
    """`raised` lifts forearms that hang near the floor (degrees); `clear` holds any of the values of UNTOUCHED."""
    room = dict(UNTOUCHED, **clear)
    def move(pose, t):
        pose.shift("Hips", (0.022 * wave(t, 1, 0.0), 0, -drop + bob * wave(t, 2, 0.25)))
        pose.turn("Hips", z=-4.0 * wave(t))
        pose.turn("Spine", x=lean + 1.5 * wave(t, 2), z=6.0 * wave(t))
        pose.turn("Head", x=-lean * 0.8, z=-3.0 * wave(t))
        pose.turn("Abdomen", x=(4.0 + 6.0 * running - 0.45 * room["dip"]) * wave(t, 2, 0.1) - lean * 0.3 + 8.0 + 14.0 * running - room["dip"], z=-(3.0 + 3.0 * running) * wave(t, 1, 0.05))
        pose.shift("Abdomen", (0, 0.03 + 0.02 * running + room["tail"], 0.05 + 0.03 * running))          # clear of thighs swung back
        for side, s in SIDES:
            pose.turn(f"UpperArm_{side}", x=-arms * 0.5 * s * wave(t) - lean * 0.2 - raised - (0.0 if raised else 24.0) * running, y=-s * (running * (4.0 + 2.0 * raised) + room["wide"]))
            pose.turn(f"Fore_{side}", x=-arms * 0.4 * s * wave(t, 1, 0.1) - raised)
            pose.turn(f"Arm2_{side}", x=arms * s * wave(t) * (1.0 - 0.6 * running) - (0.0 if raised else 57.0) * running)          # held up out of the knees' way
            pose.shift(f"Arm2_{side}", (0, -room["reach"], 0))
            pose.turn(f"Arm2_{side}", x=room["small"])
        _face(pose, t, 1)
        for k, (side, _) in enumerate(SIDES):
            pose.turn(f"Antenna_{side}", x=running * (-48.0 + 8.0 * wave(t, 2, 0.2 + 0.2 * k)))
        plant(pose, LEGS, t, stride, lift, duty, toe=11.0 - 11.0 * running)
        for (upper, lower, foot, _), (_, s) in zip(LEGS, SIDES):
            pose.flare(upper, lower, foot, s * room["splay"])
    return move


def _carry(upper, fore, inward, tail):
    """The forearms held forward and in like a cradle, the small arms against the chest; standing."""
    def move(pose, t):
        _cradle(pose, t, upper, fore, inward)
        pose.shift("Abdomen", (0, tail, 0))
    return move


def _cradle(pose, t, upper, fore, inward):
    """With hand points, what is held is brought down to HOLD, clear of the face."""
    _cradle_arms(pose, t, upper, fore, inward)
    if "HandSlot_L" in pose.bones:
        _hands(pose, _held(pose.bones, t, upper, fore, inward), HOLD[1] - 0.012 * (1.0 + wave(t, 2)), CARRIED)


def _held(bones, t, upper, fore, inward):
    """The plain cradle of the arms, whose hand points say how a held thing is turned and how far apart the hands are."""
    pose = Pose(bones)
    _cradle_arms(pose, t, upper, fore, inward)
    return pose


def _hands(pose, cradle, height, room):
    """The hand points at `height`, turned as in `cradle`. `room` keeps the arms out of the body: each hand this far forward and from
    the middle, the elbows swung out (degrees), the small arms turned (degrees) and set forward (metres)."""
    for side, s in SIDES:
        pose.turn(f"Arm2_{side}", x=room["small"])
        pose.shift(f"Arm2_{side}", (0, -room["reach"], 0))
        slot = f"HandSlot_{side}"
        pose.reach(f"UpperArm_{side}", f"Fore_{side}", slot, Vector((s * room["apart"], -room["forward"], height)))
        pose.flare(f"UpperArm_{side}", f"Fore_{side}", slot, s * room["flare"])
        pose.aim(slot, cradle.rot(slot))


def _cradle_arms(pose, t, upper, fore, inward):
    breath = wave(t, 2)
    pose.shift("Hips", (0, 0, -0.012 * (1.0 + breath)))
    pose.turn("Spine", x=-3.0 + 1.2 * breath)
    pose.turn("Head", x=5.0)
    pose.turn("Abdomen", x=2.0 * wave(t))
    for side, s in SIDES:
        pose.turn(f"UpperArm_{side}", x=upper + breath, z=-s * 8.0 * inward)
        pose.turn(f"Fore_{side}", x=fore, z=-s * 6.0 * inward)
        pose.turn(f"Arm2_{side}", x=-8.0 + 3.0 * breath, z=-s * 6.0 * inward)
    _face(pose, t)
    stand(pose, LEGS)


# A playable alien's extra gaits and its crouch. `low` is how the body is held: how far the hips drop, how far the thorax leans, how much
# the head turns back up, and the turns of the abdomen, upper arms, forearms and small arms (degrees).

CRADLE = (-22.0, 62.0, 1.0)                  # Carry: upper arms, forearms (degrees), how far in
HOLD = (0.67, 1.34)                          # the hand points of a held thing standing: forward of the middle and above the floor (metres)
STOOPED_HOLD = (0.9, 0.68)                   # and crouched: further out and low, below and before the mandibles
# what keeps the arms out of the body while something is held (see _hands), standing and crouched
CARRIED = {"forward": HOLD[0], "apart": 0.16, "flare": 25.0, "small": 0.0, "reach": 0.0}
STOOPED = {"forward": STOOPED_HOLD[0], "apart": 0.2, "flare": 40.0, "small": 0.0, "reach": 0.0}
SCUTTLE = {"drop": 0.20, "lean": 30.0, "head": -26.0, "abdomen": 18.0, "upper": -14.0, "fore": -12.0, "small": -45.0, "reach": 0.035, "feelers": -48.0}
SPRINT = {"drop": 0.10, "lean": 36.0, "head": -30.0, "abdomen": 22.0, "upper": -48.0, "small": -35.0, "reach": 0.04, "fore": -20.0, "feelers": -58.0, "splay": -30.0, "wide": 0.05}
CROUCH = {"drop": 0.36, "lean": 56.0, "head": -46.0, "abdomen": 20.0, "upper": -48.0, "fore": -14.0, "small": -35.0, "reach": 0.04, "feelers": -100.0}
# crouched with something held: hips lower, thorax more upright and head drawn back and tipped up, to make room before the chest
HUGGING = dict(CROUCH, drop=0.54, lean=42.0, head=-90.0, tuck=0.065, look=3.0, splay=-60.0)
CREEP = dict(CROUCH, drop=0.29, lean=61.0, head=-50.0, splay=-35.0, wide=0.08, toe=0.0, rise=0.7)          # moving: a little higher, so the knees come up under the small arms


def _hold(pose, low, t, breath):
    """The body held as `low` says; `breath` (-1..1) stirs it."""
    pose.turn("Spine", x=low["lean"] + 1.2 * breath)
    pose.turn("Head", x=low["head"] - 0.8 * breath)
    pose.shift("Head", (0, low.get("tuck", 0.0), 0))          # drawn back
    pose.turn("Abdomen", x=low["abdomen"] + breath)
    pose.shift("Abdomen", (0, 0.05, 0.06))          # clear of thighs swung back
    for side, s in SIDES:
        pose.turn(f"UpperArm_{side}", x=low["upper"] + breath, y=-s * 3.0)          # out, clear of the thorax
        pose.turn(f"Fore_{side}", x=low["fore"] + breath)
        pose.turn(f"Arm2_{side}", x=low["small"] + 4.0 * wave(t, 2, 0.2 * s))
        pose.shift(f"Arm2_{side}", (0, -low["reach"], 0))          # forward, clear of the chest
        pose.turn(f"Antenna_{side}", x=low["feelers"] + 4.0 * wave(t, 2, 0.2 * s))


def _plant_apart(pose, low, t, stride, lift, duty):
    """plant(), with the feet set `wide` of their rest places and each knee turned `splay` degrees out about the line from hip to ankle, so a
    rising thigh passes beside the thorax and not through it. Neither moves a planted foot along the ground."""
    for (upper, lower, foot, offset), (_, s) in zip(LEGS, SIDES):
        by, u = step(t + offset, stride, lift, duty)
        by.z = lift * max(sin(pi * u), 0.0) ** low.get("rise", 1.0)          # under 1: off the ground sooner
        target = pose.bones[foot][1] + by + Vector((s * low.get("wide", 0.0), 0.0, 0.0))
        pose.reach(upper, lower, foot, target)
        pose.flare(upper, lower, foot, s * low.get("splay", 0.0))
        pose.aim(foot, Euler((radians(low.get("toe", 8.0) * sin(pi * u)), 0.0, 0.0), "XYZ").to_quaternion())


def _hurry(low, stride, lift, duty, bob, sway):
    """A gait of its own: `stride` metres of ground under a planted foot, `duty` of the cycle it stays down."""
    def move(pose, t):
        pose.shift("Hips", (sway * wave(t), 0, -low["drop"] + bob * wave(t, 2, 0.25)))
        pose.turn("Hips", z=-3.0 * wave(t))
        pose.turn("Spine", z=4.0 * wave(t))
        pose.turn("Head", z=-1.5 * wave(t))
        _hold(pose, low, t, wave(t, 2, 0.1))
        _face(pose, t, 1)
        _plant_apart(pose, low, t, stride, lift, duty)
    return move


def _knees(pose, low):
    """Each knee turned `splay` degrees out, when `low` says so, which keeps a deep squat off the floor."""
    if "splay" in low:
        for (upper, lower, foot, _), (_, s) in zip(LEGS, SIDES):
            pose.flare(upper, lower, foot, s * low["splay"])


def _crouched(low):
    """Low and still, breathing."""
    def move(pose, t):
        breath = wave(t, 2)
        pose.shift("Hips", (0.008 * wave(t), 0, -low["drop"] - 0.008 * (1.0 + breath)))
        _hold(pose, low, t, breath)
        pose.turn("Head", z=low.get("look", 14.0) * wave(t, 1, 0.06))          # looking about
        _face(pose, t)
        stand(pose, LEGS)
        _knees(pose, low)
    return move


def _crouch_carry(low, cradle):
    """Crouch, the arms holding low: the hand points at STOOPED_HOLD, before and below the face."""
    crouch = _crouched(low)

    def move(pose, t):
        crouch(pose, t)
        _hands(pose, _held(pose.bones, t, *cradle), STOOPED_HOLD[1] - 0.008 * (1.0 + wave(t, 2)), STOOPED)
    return move


def playable():
    """[(name, move, frames)] beyond the four every Insectoid has, and each gait's ground speed in m/s: stride / (duty * seconds)."""
    gaits = {"Scuttle": (SCUTTLE, 0.564, 0.09, 0.30, 0.012, 0.012, 9.6), "Sprint": (SPRINT, 0.915, 0.30, 0.20, 0.022, 0.008, 12),
             "CrouchWalk": (CREEP, 0.605, 0.045, 0.55, 0.012, 0.016, 12)}
    clips = [(name, _hurry(low, stride, lift, duty, bob, sway), frames) for name, (low, stride, lift, duty, bob, sway, frames) in gaits.items()]
    clips.insert(2, ("Crouch", _crouched(CROUCH), 96))
    clips.append(("CrouchCarry", _crouch_carry(HUGGING, CRADLE), 96))
    speeds = {name: round(stride / (duty * frames / FPS), 2) for name, (_, stride, _, duty, _, _, frames) in gaits.items()}
    return clips, speeds


def _clips(walk, run, raised=0.0, cradle=CRADLE, tail=0.0, run_clear=UNTOUCHED, neck=0.0, tilt=0.0):
    """`tail`: the abdomen set back in every clip but the run; `run_clear`: the values of UNTOUCHED for the run;
    `neck`: the head set higher in every clip (metres); `tilt`: the abdomen turned (degrees) in every clip but the run."""
    moves = walking((_idle(raised, tail), 96), (_gait(*walk, raised=raised, clear={"tail": tail}), 32),
                    (_gait(*run, raised=raised, running=1.0, clear=run_clear), 16))
    moves = moves + [("Carry", _carry(*cradle, tail), 96)]
    return [(name, _forward(move, neck, 0.0 if name == "Run" else tilt), frames) for name, move, frames in moves]


def _forward(move, neck, tilt):
    def posed(pose, t):
        move(pose, t)
        pose.shift("Head", (0, 0, neck))
        pose.turn("Abdomen", x=tilt)
    return posed


# ----------------------------------------------------------------------------------------------------------------------
# The three
# ----------------------------------------------------------------------------------------------------------------------

def insectoid_1():
    """The hunter: an upright thorax, folded spiked forearms, the abdomen carried out behind."""
    b = Body("GA_Insectoid_01", "Hips", (0, 0.1, 0.92))
    shell, under, joint = "tractor_green", "corn_leaf", "leaf_dark"
    _trunk(b, shell, under, joint, [(0.08, 1.0, 0.1, 0.09), (0.01, 1.18, 0.19, 0.14), (-0.05, 1.38, 0.18, 0.14), (-0.11, 1.62, 0.15, 0.12), (-0.14, 1.84, 0.065, 0.055)], 0.92,
           [(0.015, 1.22, 0.2, 0.155, 0.17), (-0.04, 1.43, 0.2, 0.15, 0.17), (-0.09, 1.63, 0.17, 0.13, 0.16)])
    _abdomen(b, shell, under, joint, [(0.18, 0.93, 0.08, 0.08), (0.36, 0.93, 0.2, 0.15), (0.54, 0.87, 0.23, 0.16), (0.72, 0.8, 0.19, 0.13), (0.9, 0.72, 0.11, 0.08), (1.05, 0.66, 0.006, 0.006)],
             [(0.42, 1.0, 0.19, 0.09), (0.6, 0.95, 0.2, 0.09), (0.78, 0.86, 0.14, 0.07)])
    _head(b, (0, -0.2, 2.03), (-0.13, 1.79), 0.3, shell, joint)
    for side, s in SIDES:
        _raptor_arm(b, side, (s * 0.19, -0.1, 1.56), (s * 0.34, -0.43, 1.12), (s * 0.28, -0.5, 1.74), shell, joint, 1.0, 5, (-s * 0.03, -0.14, -0.015))
        with b.bone(f"Fore_{side}", "", (0, 0, 0)) as p:
            flow(p, CLAW, ((s * 0.28, -0.5, 1.74), (s * 0.25, -0.62, 1.7), (s * 0.22, -0.66, 1.52), (s * 0.21, -0.63, 1.4)), (0.038, 0.032, 0.022, 0.003), n=7, steps=2)
        _small_arm(b, s, side, (s * 0.13, -0.08, 1.24), (s * 0.2, -0.22, 1.05), (s * 0.09, -0.36, 1.04), joint)
        _leg(b, s, side, 0.9, 0.3, shell, joint, 1.0)
    for side, s in SIDES:          # the hand points: bones with nothing on them, kept last in the file's list of bones
        b.empty(f"HandSlot_{side}", f"Fore_{side}", (s * 0.28, -0.501, 1.782))
    return b, _clips((0.56, 0.13, 0.62, 4.0, 0.06, 0.02, 14.0), (1.15, 0.34, 0.36, 18.0, 0.11, 0.06, 36.0), run_clear={"reach": 0.03}) + playable()[0]


def insectoid_2():
    """The warrior: a broad pointed shield behind the head, head horns, long scythe blades."""
    b = Body("GA_Insectoid_02", "Hips", (0, 0.1, 0.95))
    shell, under, joint = "rust_dark", "rust", "dark_brown"
    _trunk(b, shell, under, joint, [(0.08, 1.02, 0.12, 0.11), (0.0, 1.22, 0.22, 0.17), (-0.06, 1.42, 0.27, 0.18), (-0.11, 1.64, 0.28, 0.16), (-0.14, 1.8, 0.1, 0.08)], 0.95,
           [(0.0, 1.28, 0.24, 0.185, 0.16), (-0.06, 1.48, 0.29, 0.19, 0.18), (-0.1, 1.67, 0.3, 0.175, 0.17)])
    with b.bone("Spine", "", (0, 0, 0)) as p:
        for s in (-1, 1):
            for z, out, rise in ((1.68, 0.8, 0.3), (1.48, 0.56, 0.22)):
                flow(p, shell, ((s * 0.2, 0.0, z), (s * (out * 0.66), 0.08, z + rise * 0.45), (s * out, 0.13, z + rise)), ((0.12, 0.09), (0.075, 0.05), 0.004), n=6, steps=1)
    _abdomen(b, shell, under, joint, [(0.2, 0.97, 0.09, 0.09), (0.35, 1.0, 0.19, 0.15), (0.5, 1.07, 0.19, 0.14), (0.63, 1.18, 0.12, 0.09), (0.72, 1.3, 0.006, 0.006)],
             [(0.4, 1.11, 0.17, 0.08), (0.54, 1.2, 0.14, 0.07)])
    _head(b, (0, -0.24, 1.96), (-0.13, 1.75), 0.27, shell, joint, horns=True, feelers=0.45)
    for side, s in SIDES:
        _raptor_arm(b, side, (s * 0.28, -0.08, 1.6), (s * 0.63, -0.2, 1.28), (s * 0.66, -0.55, 1.5), shell, joint, 1.3, 3, (s * 0.04, -0.03, 0.14))
        with b.bone(f"Fore_{side}", "", (0, 0, 0)) as p:
            flow(p, CLAW, ((s * 0.66, -0.55, 1.5), (s * 0.73, -0.8, 1.34), (s * 0.74, -0.9, 1.04), (s * 0.69, -0.86, 0.66)), ((0.03, 0.07), (0.028, 0.095), (0.02, 0.075), 0.003), n=6, steps=1)
        _small_arm(b, s, side, (s * 0.16, -0.12, 1.22), (s * 0.2, -0.25, 1.07), (s * 0.085, -0.4, 1.08), joint)
        _leg(b, s, side, 0.93, 0.38, shell, joint, 1.3)
    return b, _clips((0.56, 0.13, 0.64, 3.0, 0.07, 0.022, 10.0), (1.1, 0.32, 0.38, 15.0, 0.12, 0.055, 28.0), run_clear={"reach": 0.03, "splay": -12.0, "small": 19.0})


def insectoid_3():
    """The burrower: hunched under a domed wing shell, broad shovel forearms with claws, short feelers."""
    b = Body("GA_Insectoid_03", "Hips", (0, 0.1, 0.75))
    shell, under, joint = "crust", "teddy", "dark_brown"
    _trunk(b, shell, under, joint, [(0.08, 0.82, 0.12, 0.11), (-0.06, 0.88, 0.22, 0.2), (-0.22, 0.97, 0.22, 0.19), (-0.38, 1.03, 0.17, 0.14), (-0.46, 1.06, 0.08, 0.07)], 0.75,
           [(-0.2, 1.06, 0.22, 0.17, 0.12), (-0.36, 1.11, 0.18, 0.13, 0.1)])
    with b.bone("Abdomen", "Hips", (0, 0.2, 0.86)) as p:
        _joint(p, joint, (0, 0.2, 0.86), 0.14)
        skin(p, [((0, y, z), (0, 1, 0), rx, rz) for y, z, rx, rz in ((-0.14, 1.1, 0.14, 0.1), (0.04, 1.16, 0.34, 0.2), (0.3, 1.13, 0.42, 0.28),
                                                                      (0.58, 0.95, 0.34, 0.24), (0.8, 0.72, 0.19, 0.14), (0.93, 0.55, 0.012, 0.012))],
             _seamed(shell, under, joint), n=10)
        for y, z, rx in ((0.18, 1.2, 0.41), (0.46, 1.1, 0.4)):
            path(p, shell, ((0, y - 0.08, z + 0.05), (0, y, z + 0.02), (0, y + 0.08, z - 0.08)), ((rx * 0.9, 0.2), (rx, 0.22), (rx * 0.8, 0.17)), n=10)
    _head(b, (0, -0.62, 1.1), (-0.41, 1.04), 0.25, shell, joint, feelers=0.2)
    for side, s in SIDES:
        sh, el, wr = (s * 0.22, -0.26, 1.0), (s * 0.54, -0.34, 0.68), (s * 0.46, -0.66, 0.32)
        _raptor_arm(b, side, sh, el, wr, shell, joint, 1.35, 3, (s * 0.12, 0.02, 0.04))
        with b.bone(f"Fore_{side}", "", (0, 0, 0)) as p:
            flow(p, shell, (wr, (s * 0.46, -0.78, 0.22), (s * 0.46, -0.92, 0.13)), ((0.09, 0.07), (0.17, 0.055), (0.19, 0.035)), n=10, steps=2)
            for dx in (-0.14, -0.047, 0.047, 0.14):
                flow(p, CLAW, ((s * 0.46 + dx, -0.9, 0.13), (s * 0.46 + dx * 1.25, -1.04, 0.1), (s * 0.46 + dx * 1.4, -1.11, 0.012)), (0.04, 0.026, 0.005), n=6, steps=1)
        _small_arm(b, s, side, (s * 0.12, -0.28, 0.86), (s * 0.09, -0.45, 0.66), (s * 0.06, -0.59, 0.64), joint)
        _leg(b, s, side, 0.75, 0.36, shell, joint, 1.2)
    return b, _clips((0.42, 0.11, 0.65, 2.0, 0.05, 0.016, 8.0), (0.66, 0.09, 0.44, 4.0, 0.04, 0.03, 22.0), raised=14.0, cradle=(-26.0, -34.0, 0.0), tail=0.03,
                     run_clear={"splay": -18.0, "dip": 14.0, "wide": 8.0}, neck=-0.005, tilt=-12.0)


MODELS = {"insectoid_1": insectoid_1, "insectoid_2": insectoid_2, "insectoid_3": insectoid_3}
