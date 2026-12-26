"""How one person sits on a chair: measured once from their own body, and used by Sit, SitDown and StandUp.

The chair is the library's school chair (SL_Chair_03) with its seat SEAT_TOP high. fit() measures, for the rig's own meshes:

lift    how far the hips go up or down from where a free Sit puts them, so that the lowest cloth over the seat rests on it;
chair   where the chair's middle is, ahead of (+) the Sit root: as far forward as the backrest and the calves allow;
offset  how far behind a standing person the Sit root is: with the calves CALF_GAP in front of the seat's edge, the root moves this far back by sitting;
ankle   (ahead of the root, height) of the feet sitting: on the floor under the knees, or off it where the legs are too short (dangle: the move then
        goes up over the seat; the toes reach down to the floor, and hang is true for those whose feet still cannot);
depth   how far off the thigh's bone each wrist lies, so that the palms rest on the thighs.

Everything is in the world's metres at the person's size, but depth (armature units). Blender axes: ahead is -y.
"""

import json
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import clip_kit

SEAT_TOP = 0.45
SEAT_HALF = 0.21
SEAT_BACK, SEAT_FRONT = -0.18, 0.224    # the seat's edges, ahead of the chair's middle
SEAT_SINK = 0.005                       # how far the lowest cloth goes into the seat
SOFT_SINK = 0.009                       # the same for a soft seat (the people)
# a soft seat (the people): the weight rests under the hip joint, and the seated shape flattens the flesh and cloth there onto the seat
REST_AT = SEAT_TOP - 0.004              # where the pressed underside lies
UNDER_HIP = (-0.06, 0.0)                # the band, front to back from the hip joint, that says how low the hips go
SQUASH = 0.015                          # how much of the underside there is pressed down onto the seat, not carried down by the hips
FLAT_BAND = (-0.14, 0.07)               # front to back from the hip joint: a rounded underside here is pressed down flat
FLAT_REACH = 0.09                       # from no higher over the seat than this
GROWN = 1.25                            # a head bone this high (metres): a grown person, whose feet belong on the floor
MORE_SQUASH = 0.09                      # how much further a grown person's underside may be pressed to get the feet down
PAST_EDGE = 0.1                         # thighs are pressed this far past the front edge too, so that no long face from hip to knee crosses it
KEPT = 0.05                             # the part of a depth or gap left, which keeps two layers apart and in order
CALF_GAP = 0.045                        # standing: from the back of the calves to the seat's front edge
CALF_CLEAR = 0.012                      # sitting: from the seat's front edge to the back of the calves
TAIL = 0.18                              # anything further behind the hip joint than this is a tail, not a seat
LEG_BAND = (0.38, 0.47)                 # the heights at which a leg meets the seat's front edge
BACKREST = 0.119                        # from the backside to the chair's middle, at most: the backrest (0.164 behind it) is 4.5 cm clear
BACK_TOP = 0.82                         # the backrest's top
SHAPE = "Seated"                        # the shape key of skirts and coats pressed flat (kit_people.flatten_seat)
HAND_SINK = 0.004
THIGH_DEEP = (0.095, 0.125)             # the wrist off the thigh's bone before it is measured: trousers, a long skirt
ON_THIGH = 0.5                          # the part of the way from hip to knee where a wrist rests
LEANS = (0, 8, 16, 24, 30, 36)              # degrees the trunk may lean forward, sitting, for the forearms to get past the belly
ON = (ON_THIGH, 0.65, 0.85, 0.4)        # where along the thigh the wrist may rest
APART = (0.0, 0.04, 0.07, 0.1)               # how far out from over the thigh's bone it may lie (armature units)
BREATHS = (0.125, 0.375, 0.875)        # places in the Sit loop where the breath and the sway are furthest out
ELBOWS = (0.0, -0.7)                    # which way the elbow turns: 0 straight out
OVER_THIGH = 40                         # this many points of the hand have to be over the thigh for it to count as resting on it
REST = (ON_THIGH, 0.0, 0.0)             # (along the thigh, apart, elbow) before it is measured
ARMS = ("upperarm", "lowerarm", "hand")
PROPERTY = "sit_fit"
FINGERS = ("thumb", "index", "middle", "ring", "pinky")
BELLY = 0.0015                          # how far a forearm may sink into the belly
HIP_ROW, HIP_SIDE = 0.02, 0.05        # metres: how far from the hips' height, and at least how far out from the middle, that row's cloth is
HIP_HELD = (0.03, 0.07)                # metres forward and up it is held
UNFOLDED = ("pelvis", "spine", "thigh", "calf")      # what leads the cloth whose sides are unfolded
UNFOLD_GRID, UNFOLD_WALLS = 0.004, 0.016                             # metres between the rays; how near the other wall's corner is
ARM_LED = ("lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")     # arms and hands: not cloth the rays look for
UNFOLD_STEPS = (0.04, 0.02, 0.01, 0.005)                             # metres a corner is moved at a time
UNFOLD_WAYS = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float)
PALM_ON = 0.004                        # metres a long hand's lowest palm point lies over what is straight below it
CURLS = (-35.0, 25.0)                  # degrees a finger of a long hand may be straightened or bent to come down on what is under it
BEYOND_KNUCKLE = (0.0, 70.0)           # and degrees its end may be bent further, past the knuckle's segment
FINGER_ON = 0.0025                     # metres the lowest point of such a finger lies over it
ROOT_DEEP = -0.001                     # metres its root may be in it
PAST_WRIST = 0.012                     # metres past the wrist joint from which a point is hand, not the joint that meets the arm
UNCROSS = ((0.0, 0.0), (0.0, 0.025), (0.25, 0.0), (0.0, 0.05), (0.25, 0.04), (0.5, 0.03), (0.0, 0.09), (0.6, 0.08),
           (0.25, 0.09), (1.0, 0.08), (0.0, 0.13))   # (clear, metres up)
THUMB_ROLL = 9.0                       # degrees a long hand is rolled, its thumb's side up: the thumb's root is thicker than the palm
LEG_DEEP = 0.008                        # how far a hand may sink into a thigh or the seat before it is lifted
CLEAR_OUT, CLEAR_AHEAD = 0.12, 0.12     # how far the hand moves apart and toward the knee at clear = 1 (armature units)
ARC = 0.12                              # how high the hand swings on its way to the thigh
LONG_ARC = 0.18                         # the same for long hands, whose fingers hang far under it
SWAY = (0.0, *BREATHS, 0.25, 0.75)        # places in the Sit loop looked at for a finger's clearance
HANGS = 0.08                            # feet further off the floor than this dangle


class Body:
    """Points all over the surface of a rig's meshes, posed, each with the bone that leads it."""

    def __init__(self, rig, cuts=5):
        self.skin = clip_kit.Skin(rig)
        faces, start, of_mesh = [], 0, []
        for number, obj in enumerate(clip_kit._meshes(rig)):
            obj.data.calc_loop_triangles()
            faces += [[start + v for v in t.vertices] for t in obj.data.loop_triangles]
            start += len(obj.data.vertices)
            of_mesh += [number] * len(obj.data.loop_triangles)
        self.mesh_faces = np.array(of_mesh)
        self.mesh = self.mesh_faces
        self.faces = np.array(faces)
        self.shares = np.array([(i, j, cuts - i - j) for i in range(cuts + 1) for j in range(cuts + 1 - i)]) / cuts
        lead = np.array([self.skin.names[i] if i < len(self.skin.names) else "" for i in self.skin.dominant])
        corner = self.shares.argmax(axis=1)
        self.lead = lead[self.faces[:, corner]].ravel()

        rest, flat, to_rig = [], [], rig.matrix_world.inverted()
        for obj in clip_kit._meshes(rig):
            m = to_rig @ obj.matrix_world
            keys = obj.data.shape_keys
            for v in obj.data.vertices:
                rest.append((*(m @ v.co), 1.0))
                flat.append((*(m @ (keys.key_blocks[SHAPE].data[v.index].co if keys else v.co)), 1.0))
        self.rest, self.flat = np.array(rest), np.array(flat)

    def press(self, share):
        """Skirts and coats pressed flat by `share` (0..1) from here on."""
        self.skin.co = self.rest + share * (self.flat - self.rest)

    def face_of(self, *starts):
        """Which faces have a corner led by a bone whose name starts so."""
        lead = np.array([(self.skin.names[i] if i < len(self.skin.names) else "").startswith(starts) for i in self.skin.dominant])
        return lead[self.faces].any(axis=1)

    def of(self, *starts):
        """Which points are led by a bone whose name starts so."""
        return np.array([name.startswith(starts) for name in self.lead])

    def points(self):
        corners = self.skin.world()[self.faces]
        return np.einsum("sk,fkc->fsc", self.shares, corners).reshape(-1, 3)

    def triangles(self, *starts):
        lead = np.array([self.skin.names[i] for i in self.skin.dominant])
        keep = np.array([name.startswith(starts) for name in lead[self.faces[:, 0]]])
        return self.skin.world()[self.faces[keep]]


def top_under(points, triangles):
    """The height of the highest triangle straight under or over each point (-inf where there is none)."""
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    flat = np.abs(det) > 1e-10
    a, b, c, det = a[flat], b[flat], c[flat], det[flat]
    out = np.full(len(points), -np.inf)
    for n, p in enumerate(points):
        u = ((b[:, 1] - c[:, 1]) * (p[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[1] - c[:, 1])) / det
        v = ((c[:, 1] - a[:, 1]) * (p[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[1] - c[:, 1])) / det
        inside = (u >= 0) & (v >= 0) & (u + v <= 1)
        if inside.any():
            out[n] = (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[inside].max()
    return out


def _thigh_target(rig, side, sgn, deep, breath, place):
    """Where a wrist rests on its thigh (armature space)."""
    thigh, knee = rig.pose.bones[f"thigh_{side}"].head, rig.pose.bones[f"calf_{side}"].head
    along = (knee - thigh).normalized()
    out = Vector((0.0, along.z, -along.y)).normalized()                       # off the top of a level thigh, the front of a hanging one
    pitch = math.atan2(-along.z, -along.y) if along.y < 0 else 0.0            # the hand lies along the thigh
    tilt = place[3] if len(place) > 3 else 14                                  # degrees; long hands have their own (rig["lap_places"])
    roll = THUMB_ROLL if len(place) > 3 else 0.0
    flat = (Matrix.Rotation(pitch + math.radians(tilt), 3, "X") @ Matrix.Rotation(math.radians(sgn * roll), 3, "Y")
            @ Matrix.Rotation(math.radians(-sgn * 80), 3, "Z"))
    return thigh.lerp(knee, place[0]) + out * deep + Vector((sgn * place[1], 0.0, breath)), flat @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3()


def lay_hand(rig, side, deep, weight=1.0, clear=0.0, up=0.0, breath=0.0, place=REST):
    """Bring one hand `weight` of the way from where its arm is posed now to the palm on the thigh, over an arc so that it does not pass through the leg.
    clear (0..1): elbow out, the hand further apart and toward the knee, out of a belly's way. up: a further rise, armature units."""
    sgn = 1 if side == "l" else -1
    names = [f"{bone}_{side}" for bone in ARMS]
    if weight <= 0.0 and clear <= 0.0 and up <= 0.0:
        return
    free = {name: rig.pose.bones[name].rotation_quaternion.copy() for name in names}
    hand = rig.pose.bones[f"hand_{side}"]
    hanging, turned = hand.head.copy(), hand.matrix.to_quaternion()
    rest, flat = _thigh_target(rig, side, sgn, deep, breath, place)
    arc = math.sin(math.pi * max(0.0, min(1.0, weight)))
    wrist = hanging.lerp(rest, weight) + Vector((sgn * (CLEAR_OUT * clear + 0.05 * arc), -CLEAR_AHEAD * clear, (LONG_ARC if rig.get("long_hands") else ARC) * arc + up))
    pole = (sgn, place[2] * (1.0 - min(1.0, clear)), 0.0)
    clip_kit.plant(rig, names[0], names[1], names[2], wrist, turned.slerp(flat.to_quaternion(), weight).to_matrix(), pole)
    share = min(1.0, 2.5 * max(weight, clear, up * 20.0))                     # eases out of the arm as posed, whose elbow may point elsewhere
    for name, turn in free.items():
        pb = rig.pose.bones[name]
        pb.rotation_quaternion = turn.slerp(pb.rotation_quaternion.copy(), share)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def buried(points, triangles):
    """How deep (metres) the deepest of the points lies inside the closed surface the triangles make up: 0 when none is inside. A point is inside when
    a ray along every one of the six axis directions meets the surface; its depth is the nearest of them."""
    if not len(points) or not len(triangles):
        return 0.0
    low, high = points.min(axis=0), points.max(axis=0)
    depth = np.full(len(points), np.inf)
    for axis in range(3):
        u, v = [k for k in range(3) if k != axis]
        near = ((triangles[:, :, u].max(axis=1) >= low[u]) & (triangles[:, :, u].min(axis=1) <= high[u])
                & (triangles[:, :, v].max(axis=1) >= low[v]) & (triangles[:, :, v].min(axis=1) <= high[v]))
        a, b, c = triangles[near, 0], triangles[near, 1], triangles[near, 2]
        det = (b[:, v] - c[:, v]) * (a[:, u] - c[:, u]) + (c[:, u] - b[:, u]) * (a[:, v] - c[:, v])
        keep = np.abs(det) > 1e-12
        a, b, c, det = a[keep], b[keep], c[keep], det[keep]
        if not len(det):
            return 0.0
        pu, pv = points[:, u, None] - c[:, u], points[:, v, None] - c[:, v]
        s = ((b[:, v] - c[:, v]) * pu + (c[:, u] - b[:, u]) * pv) / det
        t = ((c[:, v] - a[:, v]) * pu + (a[:, u] - c[:, u]) * pv) / det
        along = s * a[:, axis] + t * b[:, axis] + (1 - s - t) * c[:, axis] - points[:, axis, None]
        inside = (s >= 0) & (t >= 0) & (s + t <= 1)
        for way in (1, -1):
            first = np.where(inside & (along * way > 0), along * way, np.inf).min(axis=1)
            depth = np.where(np.isinf(first), -1.0, np.minimum(depth, first))          # one open way: outside for good
    return float(max(0.0, depth.max()))


def _through(start, way, triangles):
    """Which of the segments from `start` along `way` go through one of the triangles (Moller-Trumbore, all against all)."""
    one, two = triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    cross = np.cross(way[:, None, :], two[None, :, :])
    det = (one[None] * cross).sum(axis=2)
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = start[:, None, :] - triangles[None, :, 0]
        u = (rel * cross).sum(axis=2) / det
        other = np.cross(rel, one[None])
        v = (way[:, None, :] * other).sum(axis=2) / det
        t = (two[None] * other).sum(axis=2) / det
    return ((np.abs(det) > 1e-14) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)).any(axis=1)


def crossings(rig, body, side):
    """How many edges of one hand, past the wrist joint, go through the cloth, the body or the cuff (what tests/test_grey_hands.py looks for)."""
    skin = body.skin
    lead = np.array([skin.names[i] if i < len(skin.names) else "" for i in skin.dominant])
    mine = np.array([n.startswith((*FINGERS, "hand")) and n.endswith(f"_{side}") for n in lead])
    wrist, elbow = (np.array(rig.data.bones[f"{n}_{side}"].head_local) for n in ("hand", "lowerarm"))
    along = (body.rest[:, :3] - wrist) @ ((wrist - elbow) / np.linalg.norm(wrist - elbow)) * rig.scale.x
    faces = body.faces
    hand = faces[mine[faces].all(axis=1)]
    edges = np.unique(np.sort(np.concatenate([hand[:, [0, 1]], hand[:, [1, 2]], hand[:, [2, 0]]]), axis=1), axis=0)
    edges = edges[(along[edges] > PAST_WRIST).all(axis=1)]
    own = (lead[faces[:, 0]] == f"lowerarm_{side}") & (along[faces].max(axis=1) > -0.02)
    others = faces[~mine[faces].any(axis=1) & ~own]
    world = skin.world()
    start, way = world[edges[:, 0]], world[edges[:, 1]] - world[edges[:, 0]]
    ends = np.concatenate([start, start + way])
    tris = world[others]
    near = ((tris.max(axis=1) >= ends.min(axis=0)) & (tris.min(axis=1) <= ends.max(axis=0))).all(axis=1)
    return int(_through(start, way, tris[near]).sum()) if near.any() else 0


class Arms:
    """What a rig's forearms and hands must stay out of, outfit by outfit: the trunk and the thighs; and the seat."""

    def __init__(self, rig, pressed):
        self.body = Body(rig, cuts=3)
        self.body.press(pressed)
        meshes = range(int(self.body.mesh.max()) + 1)
        self.trunks = [(self.body.mesh_faces == m) & self.body.face_of("pelvis", "spine") for m in meshes]
        legs = ("thigh", "calf") if rig.get("long_hands") else ("thigh",)          # (long fingers reach past the knee)
        self.thighs = [(self.body.mesh_faces == m) & self.body.face_of(*[f"{n}_{side}" for n in legs]) for m in meshes for side in "lr"]
        self.arm = {side: self.body.of(*[f"{n}_{side}" for n in ("lowerarm", "hand")], *[f"{n}_0{k}_{side}" for n in FINGERS for k in (1, 2, 3, 4)])
                    for side in "lr"}

    def depth(self, side, chair=None):
        """(into the trunk, into a thigh or the seat) of one arm as posed."""
        corners = self.body.skin.world()[self.body.faces]
        points = np.einsum("sk,fkc->fsc", self.body.shares, corners).reshape(-1, 3)[self.arm[side]]
        trunk = max(buried(points, corners[which]) for which in self.trunks)
        leg = max(buried(points, corners[which]) for which in self.thighs)
        if chair is not None:
            under = _over_seat(points, chair) & (points[:, 2] < SEAT_TOP) & (points[:, 2] > SEAT_TOP - 0.1)
            if under.any():
                leg = max(leg, float((SEAT_TOP - points[under, 2]).max()))
        return trunk, leg


def _clearing(lay):
    """The least `clear` that keeps the forearm out of the belly (2.0 where nothing does). lay(clear, up) -> (into the belly, into a leg or the seat)."""
    if lay(0.0, 0.0)[0] <= BELLY:
        return 0.0
    low = 0.0
    for high in (0.2, 0.4, 0.6, 0.8, 1.0, 1.3, 1.6, 2.0):
        if lay(high, 0.0)[0] <= BELLY:
            for _ in range(4):
                middle = (low + high) / 2
                low, high = (low, middle) if lay(middle, 0.0)[0] <= BELLY else (middle, high)
            return high
        low = high
    return 2.0


def _raising(rig, lay, clear, leg):
    """How far up the hand has to go, from lying `leg` deep in a thigh or the seat, to be out of them."""
    up = 0.0
    for _ in range(4):
        if leg <= LEG_DEEP:
            break
        up += (leg - HAND_SINK) / rig.scale.x
        leg = lay(clear, up)[1]
    return up


def _uncrossed(rig, arms, side, lay, way):
    """(clear, up) for a long hand on the move, a little further out or up than `way` where a finger would go through cloth, cuff or leg: the first
    of UNCROSS that is clear, else the one with the least through."""
    best = None
    for out, up in UNCROSS:
        tried = way[0] + out, way[1] + up / rig.scale.x
        lay(*tried)
        count = crossings(rig, arms.body, side)
        if best is None or count < best[0]:
            best = count, tried
        if not count:
            break
    lay(*best[1])
    return best[1]


def keep_hand_out(rig, arms, side, deep, weight, chair=None, place=REST):
    """Pose one hand as lay_hand does, as little further out of the way and up as keeps it and its forearm out of the belly,
    the thigh and the seat. Returns (clear, up)."""
    posed = {f"{bone}_{side}": rig.pose.bones[f"{bone}_{side}"].rotation_quaternion.copy() for bone in ARMS}

    def lay(clear, up):
        for name, turn in posed.items():
            rig.pose.bones[name].rotation_quaternion = turn
        bpy.context.view_layer.update()
        lay_hand(rig, side, deep, weight, clear, up, place=place)
        return arms.depth(side, chair)

    clear = _clearing(lay)
    leg = lay(clear, 0.0)[1]
    up = _raising(rig, lay, clear, leg)
    if rig.get("long_hands") and weight > 0.0:
        clear, up = _uncrossed(rig, arms, side, lay, (clear, up))
    return clear, up


def read(rig):
    """The measured fit, or None."""
    return json.loads(rig[PROPERTY]) if PROPERTY in rig else None


def depths(rig):
    found = read(rig)
    return found["depth"] if found else [THIGH_DEEP[bool(rig.get("skirted"))]] * 2


def _feet(rig, gp, lift):
    """(ahead, height, hangs) of the ankles of one sitting with the hips `lift` up from the free Sit."""
    scale = rig.scale.x
    thigh, shin = (length * scale for length in gp.leg_parts(rig))
    floor = rig.data.bones["foot_l"].head_local.z * scale
    hip = gp.seat_hip(rig)
    ahead, high = -hip.y * scale, (hip.z + lift / scale) * scale
    cos = (high - shin - floor) / thigh
    if cos > math.cos(math.radians(80)):                     # the thighs stay level on the seat and the shins hang
        knee = math.radians(86)
        return (ahead + thigh * math.sin(knee) + shin * 0.08, high - thigh * math.cos(knee) - shin * 0.997, True)
    knee = math.acos(max(-0.5, cos))
    return (ahead + thigh * math.sin(knee), floor, False)


def _over_seat(points, chair):
    """Which points are inside the plan of the seat of a chair whose middle is `chair` ahead of the root."""
    forward = -points[:, 1]
    return (np.abs(points[:, 0]) < SEAT_HALF) & (forward > chair + SEAT_BACK) & (forward < chair + SEAT_FRONT)


def short_of(rig, body, chair):
    """How far (metres) the hips of the posed rig have to rise for nothing from the waist to the knees to be in the seat (<= 0: clear)."""
    points = body.points()
    cloth = ~body.of("foot", "ball", "calf", "head", *ARMS, "thumb", "index", "middle", "ring", "pinky")
    hip = rig.pose.bones["thigh_l"].head
    inside = cloth & (-points[:, 1] > -hip.y * rig.scale.x - TAIL) & _over_seat(points, chair) & (points[:, 2] > SEAT_TOP - 0.15)
    sink = SOFT_SINK if rig.get("soft_seat") else SEAT_SINK
    return SEAT_TOP - sink - float(points[inside, 2].min()) if inside.any() else 0.0


def calf_in(body, chair, sgn):
    """How far (metres) one calf (sgn 1 left, -1 right) reaches back into the seat of a chair whose middle is `chair` ahead of the root."""
    points = body.points()
    inside = (body.of("calf") & (points[:, 0] * sgn > 0) & (np.abs(points[:, 0]) < SEAT_HALF)
              & (-points[:, 1] > chair + SEAT_BACK) & (points[:, 2] < SEAT_TOP) & (points[:, 2] > SEAT_TOP - 0.1))
    deep = chair + SEAT_FRONT + 0.004 - (-points[inside, 1]) if inside.any() else np.zeros(1)
    return float(max(0.0, deep.max()))


def _under_hip(rig, body):
    """The height of the underside under the hip joint, of the outfit where it is highest, so that every outfit's reaches the seat."""
    points = body.points()
    hip = rig.pose.bones["thigh_l"].head.y * rig.scale.x
    ahead = -points[:, 1] + hip
    band = body.of("pelvis", "spine", "thigh") & (ahead >= UNDER_HIP[0]) & (ahead <= UNDER_HIP[1]) & (np.abs(points[:, 0]) < 0.15)
    of_mesh = body.mesh_faces.repeat(len(body.shares))
    return max(float(points[band & (of_mesh == m), 2].min()) for m in np.unique(of_mesh[band]))


def _more_squash(rig, gp, lift, more):
    """How much lower than usual a grown person's hips go, the flesh and cloth there pressed the more, so that the feet reach the floor."""
    scale = rig.scale.x
    high = gp.seat_hip(rig).z * scale + lift
    if rig.data.bones["Head"].head_local.z * scale < GROWN:
        return 0.0
    thigh, shin = (length * scale for length in gp.leg_parts(rig))
    level = rig.data.bones["foot_l"].head_local.z * scale + shin + thigh * math.cos(math.radians(80))
    return max(0.0, min(MORE_SQUASH, more + high - level + 0.002))


def _normals(world, faces):
    """The outward direction of the surface at each vertex."""
    corners = world[faces]
    face = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    out = np.zeros_like(world)
    for k in range(3):
        np.add.at(out, faces[:, k], face)
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]


def _pressed_heights(rig, body, chair):
    """The height each vertex of the seated rig is pressed to (its own where the seat does not touch it)."""
    body.press(1.0)
    world = body.skin.world()
    height, ahead = world[:, 2].copy(), -world[:, 1]
    hip = -rig.pose.bones["thigh_l"].head.y * rig.scale.x
    lead = np.array([(body.skin.names[i] if i < len(body.skin.names) else "").startswith(("pelvis", "spine", "thigh")) for i in body.skin.dominant])
    over = lead & (_over_seat(world, chair) | _over_seat(world, chair + PAST_EDGE)) & (ahead > hip - TAIL)
    deep = over & (height < REST_AT) & (height > REST_AT - 0.2)
    flat = (over & (height >= REST_AT) & (height < REST_AT + FLAT_REACH) & (ahead > hip + FLAT_BAND[0]) & (ahead < hip + FLAT_BAND[1])
            & (_normals(world, body.faces)[:, 2] < -0.3))
    moved = deep | flat
    height[moved] = REST_AT + (height[moved] - REST_AT) * KEPT
    return world[:, 2], height


def _press_seat(rig, chair):
    """Write the pressing of the seat into each mesh's shape key, on top of what is there: the move up or down, taken back through the skin's weights."""
    body = Body(rig, cuts=1)
    now, want = _pressed_heights(rig, body, chair)
    skin = body.skin
    mats = [np.array(rig.pose.bones[n].matrix @ inv) for n, inv in zip(skin.names, skin.rest_inv)]
    mats = np.array([*mats, np.eye(4)])
    blended = np.einsum("nkij,nk->nij", mats[skin.index], skin.weight)[:, :3, :3]
    up = np.linalg.inv(np.array(rig.matrix_world)[:3, :3]) @ np.array((0.0, 0.0, 1.0))
    deltas = np.linalg.solve(blended, np.broadcast_to(up, (len(now), 3))[..., None])[..., 0] * (want - now)[:, None]
    if rig.get("hip_row") or rig.get("unfold"):
        held = _hip_row(rig, body) if rig.get("hip_row") else np.zeros((len(now), 3))
        if rig.get("unfold"):
            moved = body.skin.world() + held
            moved[:, 2] += want - now
            held = held + _unfold(rig, body, moved) - moved
        own = held @ np.linalg.inv(np.array(rig.matrix_world)[:3, :3]).T
        deltas = deltas + np.linalg.solve(blended, own[..., None])[..., 0]
    start, to_rig = 0, rig.matrix_world.inverted()
    for obj in clip_kit._meshes(rig):
        turn = (to_rig @ obj.matrix_world).to_3x3().inverted()
        own = deltas[start:start + len(obj.data.vertices)]
        start += len(obj.data.vertices)
        moved = np.flatnonzero(np.abs(own).max(axis=1) > 1e-5)
        if not len(moved):
            continue
        if obj.data.shape_keys is None:
            obj.shape_key_add(name="Basis", from_mix=False)
        keys = obj.data.shape_keys.key_blocks
        key = keys[SHAPE] if SHAPE in keys else obj.shape_key_add(name=SHAPE, from_mix=False)
        for i in moved:
            key.data[int(i)].co += turn @ Vector(own[i])
        key.value = 0.0


def _hip_row(rig, body):
    """A robe's row of cloth level with the hips would swing back and down with the thighs, and the side panels over it turn inside out: it is held
    up and forward instead (metres, a move for each vertex)."""
    skin = body.skin
    led = np.array([i < len(skin.names) and skin.names[i].startswith("thigh") for i in skin.dominant])
    hip = rig.data.bones["thigh_l"].head_local.z
    row = led & (np.abs(body.rest[:, 2] - hip) * rig.scale.x < HIP_ROW) & (np.abs(body.rest[:, 0]) * rig.scale.x > HIP_SIDE)
    return row[:, None] * np.array((0.0, -HIP_HELD[0], HIP_HELD[1]))


def _backs(points, faces, grid, side):
    """(how many of the grid's level rays from one side meet the back of a face first, the faces they meet). grid: (ahead, up), world metres."""
    a, b, c = (points[faces[:, k]] for k in range(3))
    ab, ac = b - a, c - a
    det = ab[:, 2] * -ac[:, 1] - ac[:, 2] * -ab[:, 1]                          # its sign: which way the face looks along x
    keep = np.abs(det) > 1e-12
    a, ab, ac, det = a[keep], ab[keep], ac[keep], det[keep]
    ahead, up = grid[:, 0, None] + a[:, 1], grid[:, 1, None] - a[:, 2]
    u = (up * -ac[:, 1] - ac[:, 2] * ahead) / det
    v = (ab[:, 2] * ahead - up * -ab[:, 1]) / det
    near = np.where((u >= 0) & (v >= 0) & (u + v <= 1), side * (a[:, 0] + u * ab[:, 0] + v * ac[:, 0]), -np.inf)
    first = near.argmax(axis=1)
    back = np.isfinite(near.max(axis=1)) & (det[first] * side <= 0)
    return int(back.sum()), np.flatnonzero(keep)[np.unique(first[back])]


def _unfold(rig, body, points):
    """The seated places (world metres) with no side of a tunic seen from within, from the hips to behind the knee: a corner of a face that shows its
    back, with the cloth of the other wall beside it, is moved a little at a time to wherever fewer rays meet a back, until none does."""
    hip = rig.matrix_world @ rig.pose.bones["pelvis"].head
    grid = np.array([(-hip.y + ahead * UNFOLD_GRID, hip.z + up * UNFOLD_GRID) for ahead in range(-15, 63) for up in range(-27, 28)])
    faces = np.asarray(body.faces)
    height = points[faces][:, :, 2]
    arm = np.array([(body.skin.names[i] if i < len(body.skin.names) else "").startswith(ARM_LED) for i in body.skin.dominant])
    faces = faces[(height.max(axis=1) > hip.z - 0.14) & (height.min(axis=1) < hip.z + 0.15) & ~arm[faces].all(axis=1)]
    led = np.array([(body.skin.names[i] if i < len(body.skin.names) else "").startswith(UNFOLDED) for i in body.skin.dominant])
    together = np.linalg.norm(body.rest[:, None] - body.rest[led][None], axis=2).T * rig.scale.x < UNFOLD_WALLS if led.any() else None
    index = np.flatnonzero(led)

    def seen(at):
        found = [_backs(at, faces, grid, side) for side in (-1, 1)]
        return sum(count for count, _ in found), np.concatenate([which for _, which in found])

    out = points.copy()
    count, which = seen(out)
    for step in UNFOLD_STEPS:
        better = True
        while count and better:
            better = False
            for corner in [v for v in np.unique(faces[which]) if led[v]]:
                found = _nudged(seen, out, np.flatnonzero(together[np.searchsorted(index, corner)]), step, count)
                if found:
                    out, count, which, better = *found, True
    return out


def _nudged(seen, points, group, step, count):
    """(places, rays meeting a back, their faces) with the corners `group` moved a step the first way that leaves fewer than `count`; None if none."""
    for move in UNFOLD_WAYS * step:
        tried = points.copy()
        tried[group] += move
        now, faced = seen(tried)
        if now < count:
            return tried, now, faced
    return None


def _settle(rig, gp, body, found, soft):
    """Lower or raise the hips, and move the chair and the feet with them, until the seat carries the sitter."""
    calf = body.of("calf")
    seated_on = body.of("pelvis", "spine", "thigh", "calf")
    leaning = body.of("pelvis", "spine", "thigh", "clavicle")
    body.press(1.0)
    more = 0.0
    for _ in range(14):
        ahead, high, found["dangle"] = _feet(rig, gp, found["lift"])
        found["ankle"] = [ahead, high]
        rig[PROPERTY] = json.dumps(found)
        gp.reset(rig)
        gp.seated(rig, 0.0)
        points = body.points()
        forward = -points[:, 1]
        hip = gp.seat_hip(rig)
        behind = -hip.y * rig.scale.x - TAIL
        back = max(behind, float(forward[leaning & (points[:, 2] < BACK_TOP)].min()))
        shin = calf & (points[:, 2] > 0.36) & (points[:, 2] < 0.47)
        knee = -rig.pose.bones["calf_l"].head.y * rig.scale.x
        calf_back = float(forward[shin].min()) if shin.any() else knee - 0.07 * rig.scale.x
        found["chair"] = min(back + BACKREST, calf_back - SEAT_FRONT - CALF_CLEAR)
        over = seated_on & (forward > behind) & _over_seat(points, found["chair"])
        wanted = _more_squash(rig, gp, found["lift"], more) if soft else 0.0
        found["under"] = _under_hip(rig, body) - SQUASH + wanted if soft else float(points[over, 2].min())
        target = REST_AT if soft else SEAT_TOP - SEAT_SINK
        settled = abs(wanted - more) < 0.002
        more = wanted
        if settled and abs(target - found["under"]) < 0.001:
            break
        found["lift"] += target - found["under"]
    ahead, high, found["dangle"] = _feet(rig, gp, found["lift"])
    found["ankle"] = [ahead, high]


def fit(rig, gp):
    """Measure this rig's sitting and keep it on the rig; None for a rig with no body. gp: gp_clips' names."""
    if PROPERTY in rig:
        return read(rig)
    if not clip_kit._meshes(rig):
        return None
    body = Body(rig)
    body.press(0.0)
    gp.reset(rig)
    gp.standing(rig, 0.0)
    points = body.points()
    band = body.of("calf", "thigh") & (points[:, 2] > LEG_BAND[0]) & (points[:, 2] < LEG_BAND[1])
    stand_calf = float((-points[band, 1]).min())                    # the back of the legs at the seat's height
    found = {"lift": 0.0, "chair": 0.0, "offset": 0.0, "ankle": [0.0, 0.0], "dangle": False, "hang": False, "toe": 0.0, "lean": 0, "arm": [list(REST), list(REST)], "depth": [THIGH_DEEP[bool(rig.get("skirted"))]] * 2}
    soft = bool(rig.get("soft_seat"))
    _settle(rig, gp, body, found, soft)
    found["offset"] = SEAT_FRONT + CALF_GAP - stand_calf + found["chair"]
    rig[PROPERTY] = json.dumps(found)
    _reach_floor(rig, gp, body, found)
    if soft:
        rig[PROPERTY] = json.dumps(found)
        gp.reset(rig)
        gp.seated(rig, 0.0)
        _press_seat(rig, found["chair"])
    _rest_hands(rig, gp, found)
    rig[PROPERTY] = json.dumps(found)
    gp.reset(rig)
    return found


def _reach_floor(rig, gp, body, found):
    """Feet that hang a little short of the floor point their toes down to it; those that hang far above it are the dangling ones."""
    feet = body.of("foot", "ball")
    of_mesh = body.mesh_faces.repeat(len(body.shares))
    outfits = [feet & (of_mesh == m) for m in np.unique(of_mesh[feet])]
    high = 0.0
    for _ in range(5):
        rig[PROPERTY] = json.dumps(found)
        gp.reset(rig)
        gp.seated(rig, 0.0)
        points = body.points()
        high = max(float(points[own, 2].min()) for own in outfits)   # every outfit's shoes have to reach
        if not found["dangle"] or high > HANGS or abs(high) < 0.0005:
            break
        found["toe"] = max(0.0, min(40.0, found["toe"] + math.degrees(math.atan(high / (0.19 * rig.scale.x)))))
    found["hang"] = found["dangle"] and high > HANGS          # dangle: the move goes over the seat; hang: the feet stay off the floor
    if found["hang"]:
        found["toe"] = 8.0


def _rest_hands(rig, gp, found):
    """How far the trunk leans and where each wrist lies, so that both palms rest on their thighs with the forearms out of the belly: the least lean
    and the most ordinary place that do it (or the nearest there is to it)."""
    arms = Arms(rig, 1.0)
    if rig.get("long_hands"):
        _lap_hands(rig, gp, found, arms)
        return
    best = None
    for lean in LEANS:
        found["lean"] = lean
        worst = max(_place_hand(rig, gp, found, arms, n) for n in (0, 1))
        if best is None or worst < best[0]:
            best = worst, lean, [list(a) for a in found["arm"]], list(found["depth"])
        if worst <= BELLY:
            break
    _, found["lean"], found["arm"], found["depth"] = best


def _place_hand(rig, gp, found, arms, n):
    """Try the places for one hand with the trunk as found["lean"] has it and keep the first that is clear; returns how deep it still is (metres)."""
    best = None
    for place in ((on, apart, elbow) for on in ON for apart in APART for elbow in ELBOWS):
        found["arm"][n] = list(place)
        into, leg, over = _try_hand(rig, gp, found, arms, n)
        bad = max(into, leg - LEG_DEEP + BELLY) if over >= OVER_THIGH else 1.0 + into
        if best is None or bad < best[0]:
            best = bad, list(place), found["depth"][n]
        if bad <= BELLY:
            break
    found["arm"][n], found["depth"][n] = best[1], best[2]
    return best[0]


def _try_hand(rig, gp, found, arms, n):
    """Sit with one hand at found["arm"][n], its palm brought down onto the thigh: (into the belly, into a thigh, points of it over the thigh)."""
    side = "lr"[n]
    hands = arms.body.of(*[f"{name}_{side}" for name in ("hand",)], *[f"{f}_0{k}_{side}" for f in FINGERS for k in (1, 2, 3, 4)])
    found["depth"][n] = THIGH_DEEP[bool(rig.get("skirted"))]
    over = 0
    for _ in range(2):
        rig[PROPERTY] = json.dumps(found)
        gp.reset(rig)
        gp.seated(rig, 0.0)
        own = arms.body.points()[hands]
        gap = own[:, 2] - top_under(own, arms.body.triangles(f"thigh_{side}", "pelvis"))
        gap = gap[np.isfinite(gap)]
        over = len(gap)
        if not over:
            break
        found["depth"][n] -= float(gap.min() + HAND_SINK) / rig.scale.x
    rig[PROPERTY] = json.dumps(found)
    gp.reset(rig)
    gp.seated(rig, 0.0)
    into, leg = arms.depth(side)
    for t in BREATHS:                                        # the loop's breath moves the belly and the arms: only worth looking at for a place that is clear
        if into > BELLY:
            break
        gp.reset(rig)
        gp.seated(rig, t)
        into, leg = (max(a, b) for a, b in zip((into, leg), arms.depth(side)))
    return into, leg, over


def _lap_hands(rig, gp, found, arms):
    """Long hands lie where the rig says (rig["lap_places"]: the lean, then (along the thigh, apart, elbow, tilt) for each hand), each moved up or down
    until its palm rests on the thigh or the cloth over it."""
    found["lean"], places = json.loads(rig["lap_places"])
    for n, side in enumerate("lr"):
        found["arm"][n] = list(places[n])
        depth = THIGH_DEEP[bool(rig.get("skirted"))]
        for _ in range(4):
            found["depth"][n] = depth
            depth -= (_palm_gap(rig, gp, found, arms.body, side) - PALM_ON) / rig.scale.x
        found["depth"][n] = depth
    found["curl"] = [{}, {}]
    for n, side in enumerate("lr"):
        for digit in FINGERS:
            found["curl"][n][digit] = _curl(rig, gp, found, arms.body, (n, side, digit))


def _curl(rig, gp, found, body, which):
    """(degrees added to the lap pose along one finger, further degrees beyond its knuckle's segment): as far down as all of it goes with FINGER_ON left
    over the thigh, lap or other hand under it, and then its end further, where it was the knuckle that stopped it."""
    n, side, digit = which
    mine = [name.startswith(digit) and name.endswith(f"_{side}") for name in body.lead]
    root = np.array([own and name.startswith(f"{digit}_01") for own, name in zip(mine, body.lead)])
    rest = np.array(mine) & ~root
    end = rest & np.array([not name.startswith(f"{digit}_02") for name in body.lead])

    def gap(bend, own):
        """The least of the points `own` over what is straight under or over them (infinite: nothing there), the finger bent so."""
        found["curl"][n][digit] = bend
        rig[PROPERTY] = json.dumps(found)
        least = np.inf
        for t in SWAY:
            gp.reset(rig)
            gp.seated(rig, t)
            points = body.points()[own]
            over = points[:, 2] - top_under(points, body.triangles(f"thigh_{side}", f"calf_{side}", "pelvis"))
            least = float(min([least, *over[np.isfinite(over)]]))
        return least

    deepest = min(ROOT_DEEP, gap((0.0, 0.0), root))                   # the root is the palm's: no deeper for the bend than it is without
    def best(base):
        return base, _most(lambda more: gap((base, more), end) >= FINGER_ON, BEYOND_KNUCKLE)

    if digit != "thumb":
        return best(_most(lambda bend: gap((bend, 0.0), rest) >= FINGER_ON and gap((bend, 0.0), root) >= deepest, CURLS))
    tip = np.array(mine) & np.array([name.startswith((f"{digit}_03", f"{digit}_04")) for name in body.lead])

    def cost(bends):                              # a thumb: every bend of its root is tried, for the one whose end lies nearest without anything in
        height = gap(bends, tip)
        inside = max(0.0, FINGER_ON - gap(bends, rest)) + max(0.0, deepest - gap(bends, root))
        through = 0
        for t in SWAY:                            # (the pose gap() left has the bends on)
            gp.reset(rig)
            gp.seated(rig, t)
            through += crossings(rig, body, side)
        return through, 20.0 * inside + min(height, 0.05), abs(bends[0])

    return min((best(float(base)) for base in range(-45, 26, 5)), key=cost)


def _most(clear, between):
    """The most of the range for which clear() holds, to half a degree (its least where nothing does)."""
    low, high = between
    if clear(high):
        return high
    for _ in range(7):
        middle = (low + high) / 2
        low, high = (middle, high) if clear(middle) else (low, middle)
    return round(low, 2)


def _palm_gap(rig, gp, found, body, side):
    """Metres the lowest point of a sitting palm is over the thigh or lap straight below it; less where its thumb's root, which bulges under it,
    would be in the lap (so that PALM_ON keeps that out too)."""
    rig[PROPERTY] = json.dumps(found)
    gp.reset(rig)
    gp.seated(rig, 0.0)
    palm = body.points()[body.of(f"hand_{side}")]
    gap = palm[:, 2] - top_under(palm, body.triangles(f"thigh_{side}", f"calf_{side}", "pelvis"))
    gap = gap[np.isfinite(gap)]
    if not len(gap):
        raise ValueError(f"{rig.name}: hand_{side} is not over the lap")
    root = body.points()[body.of(f"thumb_01_{side}")]
    under = root[:, 2] - top_under(root, body.triangles(f"thigh_{side}", f"calf_{side}", "pelvis"))
    under = under[np.isfinite(under)]
    return float(min(gap.min(), under.min() + PALM_ON if len(under) else np.inf))
