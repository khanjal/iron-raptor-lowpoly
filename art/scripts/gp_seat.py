"""How one person sits on a chair: measured once from their own body, and used by Sit, SitDown and StandUp.

The chair is the library's school chair (SL_Chair_03) with its seat SEAT_TOP high. fit() measures, for the rig's own meshes:

lift    how far the hips go up or down from where a free Sit puts them, so that the lowest cloth over the seat rests on it;
chair   where the chair's middle is, ahead of (+) the Sit root: as far forward as the backrest and the calves allow;
offset  how far behind a standing person the Sit root is: with the calves CALF_GAP in front of the seat's edge, the root moves this far back by sitting;
ankle   (ahead of the root, height) of the feet sitting: on the floor under the knees, or hanging where the legs are too short (dangle);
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
ARMS = ("upperarm", "lowerarm", "hand")
PROPERTY = "sit_fit"


class Body:
    """Points all over the surface of a rig's meshes, posed, each with the bone that leads it."""

    def __init__(self, rig, cuts=5):
        self.skin = clip_kit.Skin(rig)
        faces, start = [], 0
        for obj in clip_kit._meshes(rig):
            obj.data.calc_loop_triangles()
            faces += [[start + v for v in t.vertices] for t in obj.data.loop_triangles]
            start += len(obj.data.vertices)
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


def lay_hands(rig, depth, breath=0.0, weight=1.0):
    """Lay the palms on the thighs, fingers to the knees, `weight` of the way from where the arms are now. breath: a small rise, armature units."""
    names = [f"{bone}_{side}" for side in "lr" for bone in ARMS]
    free = {name: rig.pose.bones[name].rotation_quaternion.copy() for name in names}
    for (side, sgn), deep in zip((("l", 1), ("r", -1)), depth):
        thigh, knee = rig.pose.bones[f"thigh_{side}"].head, rig.pose.bones[f"calf_{side}"].head
        along = (knee - thigh).normalized()
        out = Vector((0.0, along.z, -along.y)).normalized()                       # off the top of a level thigh, the front of a hanging one
        wrist = thigh.lerp(knee, ON_THIGH) + out * deep + Vector((0.0, 0.0, breath))
        pitch = math.atan2(-along.z, -along.y) if along.y < 0 else 0.0              # the hand lies along the thigh
        flat = Matrix.Rotation(pitch + math.radians(14), 3, "X") @ Matrix.Rotation(math.radians(-sgn * 80), 3, "Z")
        clip_kit.plant(rig, f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", wrist,
                       flat @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3(), (sgn, 1.0, 0.0))
    for name, turn in free.items():
        pb = rig.pose.bones[name]
        if weight < 1.0:
            pb.rotation_quaternion = turn.slerp(pb.rotation_quaternion.copy(), weight)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def read(rig):
    """The measured fit, or None."""
    return json.loads(rig[PROPERTY]) if PROPERTY in rig else None


def depths(rig):
    found = read(rig)
    return found["depth"] if found else [THIGH_DEEP[bool(rig.get("skirted"))]] * 2


def _feet(rig, gp, found, lift):
    """(ahead, height, dangle) of the ankles of one sitting with the hips `lift` up from the free Sit."""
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


def short_of(rig, gp, body, chair):
    """How far (metres) the hips of the posed rig have to rise for nothing from the waist to the knees to be in the seat (<= 0: clear)."""
    points = body.points()
    cloth = ~body.of("foot", "ball", "calf", "head", *ARMS, "thumb", "index", "middle", "ring", "pinky")
    hip = rig.pose.bones["thigh_l"].head
    inside = cloth & (-points[:, 1] > -hip.y * rig.scale.x - TAIL) & _over_seat(points, chair) & (points[:, 2] > SEAT_TOP - 0.15)
    return SEAT_TOP - SEAT_SINK - float(points[inside, 2].min()) if inside.any() else 0.0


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
    calf = body.of("calf")
    band = body.of("calf", "thigh") & (points[:, 2] > LEG_BAND[0]) & (points[:, 2] < LEG_BAND[1])
    stand_calf = float((-points[band, 1]).min())                    # the back of the legs at the seat's height
    found = {"lift": 0.0, "chair": 0.0, "offset": 0.0, "ankle": [0.0, 0.0], "dangle": False, "depth": [THIGH_DEEP[bool(rig.get("skirted"))]] * 2}
    seated_on = body.of("pelvis", "spine", "thigh", "calf")
    leaning = body.of("pelvis", "spine", "thigh", "clavicle")
    body.press(1.0)
    for _ in range(14):
        ahead, high, found["dangle"] = _feet(rig, gp, found, found["lift"])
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
        found["under"] = float(points[over, 2].min())
        if abs(SEAT_TOP - SEAT_SINK - found["under"]) < 0.001:
            break
        found["lift"] += SEAT_TOP - SEAT_SINK - found["under"]
    ahead, high, found["dangle"] = _feet(rig, gp, found, found["lift"])
    found["ankle"] = [ahead, high]
    found["offset"] = SEAT_FRONT + CALF_GAP - stand_calf + found["chair"]
    hands = body.of("hand", "thumb", "index", "middle", "ring", "pinky")
    for _ in range(3):
        rig[PROPERTY] = json.dumps(found)
        gp.reset(rig)
        gp.seated(rig, 0.0)
        points = body.points()
        for n, side in enumerate("lr"):
            own = points[hands & (points[:, 0] * (1 - 2 * n) > 0)]          # +x is the left
            top = top_under(own, body.triangles(f"thigh_{side}", "pelvis"))
            gap = (own[:, 2] - top)[np.isfinite(top)]
            if len(gap):
                found["depth"][n] -= float(gap.min() + HAND_SINK) / rig.scale.x
    rig[PROPERTY] = json.dumps(found)
    gp.reset(rig)
    return found
