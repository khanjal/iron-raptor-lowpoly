"""Measure the animation clips of an exported GLB: loop closure, floor, foot contacts and slide, parts through each other, joints and the death pose.

Run with the Python that has numpy (and, for the clipping depth, bpy's mathutils):
    python tools/clip_check.py out/anim/X.glb [--json out.json] [--clips Run,Attack] [--feet foot_l+ball_l,foot_r+ball_r]

It reads the GLB itself (no Blender scene). Directions are reported as along (+ forward), side and up. Feet default by the rig's bone names; with --feet each
comma-separated entry is one foot, "+" joins several bones into it. Speeds are what a planted sole travels backwards; slide is how far it strays from that
line. WARN lines use the thresholds below; a WARN may be right for a clip (read it), a PASS is not a look at the film strip.
"""

import argparse
import itertools
import json
import math
import struct
import sys
from pathlib import Path
from statistics import median

try:
    import numpy as np
except ImportError:                      # the pure functions below still work (CI has no numpy)
    np = None

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog

GROUNDED_EXEMPT = ("Run", "Trot", "Gallop", "Bolt", "Jump", "Fly", "Hop")      # clips that may leave the floor
CONTACT_SHARE = 0.003                 # a sole within this share of the model's height of the floor is planted (1% counted a low swing as planted) ...
CONTACT_MIN = 0.0003                  # ... or within this many metres (small props) ...
CONTACT_MIN_SHARE = 0.004             # ... but for a model millimetres long, within this share of its length: 0.3 mm is its whole swing
TRACK_SHARE = 0.33                    # slide follows the vertices within this share of the contact tolerance of the sole's lowest point
CLOSE_DEG, CLOSE_MM = 0.5, 0.5        # closure and first/last pose of a one-shot: degrees, and the larger of this and CLOSE_SHARE of the length
CLOSE_SHARE = 0.0005
SINK_SHARE = 0.005                    # floor: deeper than this share of the length is a WARN
HOVER_SHARE = 0.01
CLEARANCE_SHARE = 0.03                # a gait's swinging foot lifts its lowest point at least this share of the leg's length
SLIDE_SHARE = 0.01                    # planted sole: along, side or up off its line by more than this share of the length
CLIP_SHARE = 0.01                     # a part deeper than this share of the length inside an unrelated part
STRETCH, SQUASH = 1.6, 0.5            # skinned edge length against rest
GAP_SHARE = 0.005                     # rigid pieces: a joint opening by more than this share of the length
STILL_SHARE, STILL_MM = 0.002, 1.0    # death: movement allowed in the last 15%
FLOOR_BAND = 0.02                     # death: vertices within this share of the height are "on the floor"
TAIL = 0.15
PAIRS_SHOWN = 6
FOOT_PREFIXES = ("FrontFoot_", "HindFoot_", "Foot_")
INSECT_LEG = ("Tip_", "Shin_", "Leg_")
SIDE, ALONG, UP = 0, 1, 2
CTYPE = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


# ===== pure functions (no numpy) ==================================================================================

def contact_tolerance(height, length):
    """How close to the floor (m) a sole counts as planted, for a model this high and this long."""
    return max(CONTACT_SHARE * height, min(CONTACT_MIN, CONTACT_MIN_SHARE * length))


def contacts(heights, tol):
    """[bool] per sample: is the sole (its lowest height) on the floor."""
    return [h <= tol for h in heights]


def runs(flags, cyclic):
    """The runs of True as [(start, length)]; in a cycle a run may wrap past the end (start is where it begins)."""
    n = len(flags)
    if all(flags):
        return [(0, n)] if n else []
    origin = flags.index(False) if cyclic else 0
    out, start = [], None
    for k in range(n):
        i = (origin + k) % n
        if flags[i] and start is None:
            start = [i, 1]
        elif flags[i]:
            start[1] += 1
        elif start is not None:
            out.append(tuple(start))
            start = None
    if start is not None:
        out.append(tuple(start))
    return out


def footfalls(by_foot):
    """[(foot, touchdown phase 0..1)] in phase order, from {foot: [contact flags over one cycle]}."""
    out = [(foot, start / len(flags)) for foot, flags in by_foot.items() for start, length in runs(flags, True) if length < len(flags)]
    return sorted(out, key=lambda p: (p[1], p[0]))


def flights(by_foot, cyclic):
    """(number of spells with no foot down, share of the clip in them)."""
    columns = list(zip(*by_foot.values()))
    air = [not any(c) for c in columns]
    return len(runs(air, cyclic)), sum(air) / len(air) if air else 0.0


def step_of(first, second, band):
    """The mean (side, along) movement from one sample of a foot to the next of the vertices lowest in both (else in the first)."""
    low_first, low_second = min(p[2] for p in first), min(p[2] for p in second)
    lowest = [v for v, p in enumerate(first) if p[2] <= low_first + band]
    both = [v for v in lowest if second[v][2] <= low_second + band] or lowest
    return tuple(sum(second[v][k] - first[v][k] for v in both) / len(both) for k in (0, 1))


def track(frames, tol, cyclic):
    """Follow a foot's planted point. frames: per sample the foot's [(side, along, up)] vertices. Returns [[(sample, side, along, height)], ...], one list per
    contact, side and along being the planted point's travel since touchdown (the mean step of the vertices lowest in both of two samples, so a heel-to-toe
    roll is not read as a slide) and height the sole's lowest point."""
    low = [min(p[2] for p in f) for f in frames]
    out = []
    for start, length in runs(contacts(low, tol), cyclic):
        side = along = 0.0
        path = [(start, side, along, low[start])]
        for k in range(1, length):
            i, j = (start + k - 1) % len(frames), (start + k) % len(frames)
            step = step_of(frames[i], frames[j], tol * TRACK_SHARE)
            side, along = side + step[0], along + step[1]
            path.append((j, side, along, low[j]))
        out.append(path)
    return out


def speed_of(paths, dt):
    """The implied ground speed: the median speed at which planted points go backwards."""
    steps = [(a[2] - b[2]) / dt for path in paths for a, b in zip(path, path[1:])]
    return median(steps) if steps else 0.0


def slide_of(paths, speed, dt):
    """The worst departure of a planted point from the line at `speed`: (along, sideways, height) in metres."""
    worst = [0.0, 0.0, 0.0]
    for path in paths:
        along = [p[2] + speed * k * dt for k, p in enumerate(path)]
        side = [p[1] for p in path]
        worst[0] = max(worst[0], (max(along) - min(along)) / 2)
        worst[1] = max(worst[1], (max(side) - min(side)) / 2)
        worst[2] = max(worst[2], max(abs(p[3]) for p in path))
    return tuple(worst)


def drift_of(paths):
    """The furthest a planted point gets from where it touched down (for one-shots), metres."""
    return max((math.hypot(p[1], p[2]) for path in paths for p in path), default=0.0)


def hull(points):
    """The convex hull of 2D points, anticlockwise."""
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return half(pts) + half(pts[::-1])


def margin(polygon, point):
    """The distance from a point to the edge of a convex anticlockwise polygon: positive inside, negative outside."""
    if len(polygon) < 2:
        return -math.dist(polygon[0], point) if polygon else float("-inf")
    inside, nearest = len(polygon) > 2, float("inf")
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        px, py = point[0] - a[0], point[1] - a[1]
        inside = inside and ex * py - ey * px >= 0
        s = max(0.0, min(1.0, (px * ex + py * ey) / max(ex * ex + ey * ey, 1e-18)))
        nearest = min(nearest, math.hypot(px - s * ex, py - s * ey))
    return nearest if inside else -nearest


def leg_tops(parents, feet):
    """{foot: the bone its leg hangs from}: from each foot's bone up the parents, as far as no other foot shares the bone.
    parents: {bone: parent or None}; feet: {foot: [bones]}."""
    def chain(bone):
        out = [bone]
        while parents.get(out[-1]) is not None:
            out.append(parents[out[-1]])
        return out

    chains = {foot: chain(bones[0]) for foot, bones in feet.items()}
    out = {}
    for foot, mine in chains.items():
        shared = {b for other, theirs in chains.items() if other != foot for b in theirs}
        top = mine[0]
        for bone in mine[1:]:
            if bone in shared or parents.get(bone) is None:
                break
            top = bone
        out[foot] = top
    return out


def default_feet(bones):
    """{foot: [bones]} from a rig's bone names."""
    feet = {b: [b] for b in bones if b.startswith(FOOT_PREFIXES)}
    for s in ("l", "r"):
        if f"foot_{s}" in bones:
            feet[f"foot_{s}"] = [b for b in (f"foot_{s}", f"ball_{s}", f"ball_leaf_{s}") if b in bones]
    for tag in sorted({b.split("_", 1)[1] for b in bones if b.startswith("Leg_")}):
        feet[f"Leg_{tag}"] = [next(p + tag for p in INSECT_LEG if p + tag in bones)]          # the leg's last joint
    return feet


# ===== reading the GLB ============================================================================================

class Gltf:
    def __init__(self, path):
        path = Path(path).resolve()
        if path.suffix.lower() != ".glb" or not path.is_relative_to(ROOT):
            raise ValueError(f"not a GLB of this project: {path.name}")
        raw = path.read_bytes()
        length = struct.unpack_from("<I", raw, 12)[0]
        self.doc, self.binary = json.loads(raw[20:20 + length]), raw[28 + length:]
        self.nodes = self.doc["nodes"]
        self.parent = {c: i for i, n in enumerate(self.nodes) for c in n.get("children", [])}
        self.clips = {a["name"]: self._clip(a) for a in self.doc.get("animations", [])}

    def array(self, index):
        acc = self.doc["accessors"][index]
        view = self.doc["bufferViews"][acc["bufferView"]]
        kind, width = np.dtype("<" + CTYPE[acc["componentType"]]), WIDTH[acc["type"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride") or kind.itemsize * width
        data = np.frombuffer(self.binary, np.uint8, stride * (acc["count"] - 1) + kind.itemsize * width, start)
        rows = np.lib.stride_tricks.as_strided(data, (acc["count"], kind.itemsize * width), (stride, 1))
        out = np.ascontiguousarray(rows).view(kind).reshape(acc["count"], width).astype(float)
        if acc.get("normalized"):
            out /= np.iinfo(kind).max
        return out

    def _clip(self, animation):
        out = {}
        for channel in animation["channels"]:
            sampler = animation["samplers"][channel["sampler"]]
            values = self.array(sampler["output"])
            if sampler.get("interpolation") == "CUBICSPLINE":
                values = values[1::3]
            out[(channel["target"]["node"], channel["target"]["path"])] = (self.array(sampler["input"])[:, 0], values, sampler.get("interpolation") == "STEP")
        return out

    def times(self, clip):
        """Every key time of the clip, to 0.1 ms."""
        return np.unique(np.round(np.concatenate([t for t, _, _ in self.clips[clip].values()]), 4))

    def _local(self, i, channels, t):
        node, values = self.nodes[i], []
        for name, default in (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1)), ("scale", (1, 1, 1))):
            if t is not None and (i, name) in channels:
                values.append(sample(*channels[(i, name)], t, name == "rotation"))
            else:
                values.append(np.array(node.get(name, default), float))
        if "matrix" in node:
            return np.array(node["matrix"], float).reshape(4, 4).T
        return compose(*values)

    def world(self, clip=None, t=None):
        """The world matrix of every node at time t of the clip (the rest pose without one)."""
        channels, out = self.clips.get(clip, {}), {}

        def at(i):
            if i not in out:
                local = self._local(i, channels, t)
                out[i] = at(self.parent[i]) @ local if i in self.parent else local
            return out[i]

        for i in range(len(self.nodes)):
            at(i)
        return out


def sample(keys, values, step, t, rotation):
    """The channel's value at t (linear, or the key before for STEP; quaternions normalised)."""
    i = int(np.searchsorted(keys, t + 5e-5, side="right")) - 1
    if i < 0:
        return values[0]
    if i >= len(keys) - 1 or step:
        return values[i]
    s = min(1.0, max(0.0, (t - keys[i]) / (keys[i + 1] - keys[i])))
    a, b = values[i], values[i + 1]
    if rotation and a @ b < 0:
        b = -b
    v = a + (b - a) * s
    return v / np.linalg.norm(v) if rotation else v


def compose(t, r, s):
    x, y, z, w = r / np.linalg.norm(r)
    m = np.eye(4)
    m[:3, :3] = ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)),
                 (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
                 (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))
    m[:3, :3] *= s
    m[:3, 3] = t
    return m


class Model:
    """The GLB's skinned (or rigidly attached) triangles, in (side, along, up) metres. Vertices in one place with the same weights are welded."""

    def __init__(self, path):
        self.gltf = Gltf(path)
        self.joints = []                                  # node index of every bone
        self.names = []
        inverses = []
        position, index, weight, faces = [], [], [], []
        offset = 0
        for i, node in enumerate(self.gltf.nodes):
            if "mesh" not in node:
                continue
            slots = self._slots(node, i, inverses)
            for prim in self.gltf.doc["meshes"][node["mesh"]]["primitives"]:
                p, j, w = self._vertices(prim, slots)
                f = self.gltf.array(prim["indices"])[:, 0].astype(int) if "indices" in prim else np.arange(len(p))
                position.append(p)
                index.append(j)
                weight.append(w)
                faces.append(f.reshape(-1, 3) + offset)
                offset += len(p)
        self.inverse = np.array(inverses)
        self._weld(np.concatenate(position), np.concatenate(index), np.concatenate(weight), np.concatenate(faces))
        self.parent = self._bone_parents()
        self.rest = self.vertices()

    def _bone(self, node, inverse, inverses):
        name = self.gltf.nodes[node].get("name", str(node))
        self.joints.append(node)
        self.names.append(name)
        inverses.append(inverse)
        return len(self.joints) - 1

    def _slots(self, node, i, inverses):
        """The bone numbers that a mesh node's JOINTS_0 index into (a mesh without a skin is one bone: itself)."""
        if "skin" not in node:
            return [self._bone(i, np.eye(4), inverses)]
        skin = self.gltf.doc["skins"][node["skin"]]
        matrices = self.gltf.array(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        return [self.joints.index(j) if j in self.joints else self._bone(j, m, inverses) for j, m in zip(skin["joints"], matrices)]

    def _vertices(self, prim, slots):
        attr = prim["attributes"]
        p = self.gltf.array(attr["POSITION"])
        p = np.concatenate([p, np.ones((len(p), 1))], axis=1)
        if "JOINTS_0" not in attr:
            j = np.full((len(p), 4), slots[0])
            w = np.tile((1.0, 0.0, 0.0, 0.0), (len(p), 1))
            return p, j, w
        j = np.array(slots)[self.gltf.array(attr["JOINTS_0"]).astype(int)]
        w = self.gltf.array(attr["WEIGHTS_0"])
        return p, j, w / w.sum(axis=1, keepdims=True)

    def _weld(self, p, j, w, faces):
        rows = np.arange(len(p))[:, None]
        order = np.argsort(-w, axis=1, kind="stable")
        j, w = j[rows, order], w[rows, order]
        key = np.round(np.concatenate([p[:, :3], np.where(w > 0, j, -1), w], axis=1), 5)
        _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
        self.p, self.j, self.w = p[first], j[first], w[first]
        faces = back.reshape(-1)[faces]
        self.faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])]
        self.dominant = self.j[:, 0]

    def _bone_parents(self):
        number = {node: k for k, node in enumerate(self.joints)}
        out = []
        for node in self.joints:
            up = self.gltf.parent.get(node)
            while up is not None and up not in number:
                up = self.gltf.parent.get(up)
            out.append(number.get(up))
        return out

    def matrices(self, clip=None, t=None):
        world = self.gltf.world(clip, t)
        return np.array([world[j] for j in self.joints])

    def vertices(self, matrices=None):
        """(n, 3) vertex positions as (side, along, up)."""
        m = self.matrices() if matrices is None else matrices
        skin = m @ self.inverse
        out = np.einsum("nkij,nj->nki", skin[self.j], self.p)
        out = np.einsum("nki,nk->ni", out, self.w)
        return out[:, [0, 2, 1]]


class Clip:
    """One clip sampled at its own key times."""

    def __init__(self, model, name):
        self.name = name
        times = model.gltf.times(name)
        self.times = times
        self.matrices = [model.matrices(name, t) for t in times]
        self.verts = [model.vertices(m) for m in self.matrices]
        self.loop = name not in catalog.ONE_SHOT_CLIPS + catalog.TRANSITION_CLIPS
        self.dt = float((times[-1] - times[0]) / max(1, len(times) - 1))
        self.seconds = float(times[-1] - times[0])

    def cycle(self):
        """The samples of one cycle: a loop's last key repeats its first."""
        return self.verts[:-1] if self.loop and len(self.verts) > 1 else self.verts


# ===== the checks =================================================================================================

def verdict(bad):
    return "WARN" if bad else "PASS"


def pose_difference(a, b):
    """The worst bone rotation (degrees) and joint movement (mm) between two sets of bone matrices."""
    ra = a[:, :3, :3] / np.linalg.norm(a[:, :3, :3], axis=1, keepdims=True)
    rb = b[:, :3, :3] / np.linalg.norm(b[:, :3, :3], axis=1, keepdims=True)
    cos = np.clip((np.einsum("nij,nij->n", ra, rb) - 1.0) / 2.0, -1.0, 1.0)
    move = np.linalg.norm(a[:, :3, 3] - b[:, :3, 3], axis=1)
    return float(np.degrees(np.arccos(cos)).max()), float(move.max() * 1000)


def check_ends(model, clip, idle):
    """Loop closure, or a one-shot's first (and last) pose against Idle's first."""
    limit = max(CLOSE_MM, CLOSE_SHARE * model.length * 1000)
    if clip.name in catalog.TRANSITION_CLIPS:
        return {}, ["  ends: a transition between two loops (tests/test_bird_clips.py holds it to their poses)"]
    if clip.loop:
        pairs = [("closure", clip.matrices[0], clip.matrices[-1])]
    elif idle is None:
        return {}, ["  ends: no Idle clip to compare with"]
    else:
        pairs = [("first pose vs Idle", clip.matrices[0], idle)]
        if clip.name not in catalog.HELD_CLIPS:
            pairs.append(("last pose vs Idle", clip.matrices[-1], idle))
    data, lines = {}, []
    for label, a, b in pairs:
        deg, mm = pose_difference(a, b)
        data[label] = {"deg": round(deg, 3), "mm": round(mm, 3)}
        lines.append(f"  {label}: {deg:.2f} deg, {mm:.2f} mm  {verdict(deg > CLOSE_DEG or mm > limit)}")
    return data, lines


def check_floor(model, clip):
    low = [float(v[:, UP].min()) for v in clip.verts]
    below, hover = min(low), max(low)
    bad = below < -SINK_SHARE * model.length
    line = f"  floor: lowest {below * 1000:+.1f} mm (at key {low.index(below)})"
    if clip.name not in GROUNDED_EXEMPT:
        bad = bad or hover > HOVER_SHARE * model.length
        line += f", highest lowest point {hover * 1000:+.1f} mm"
    return {"lowest_mm": round(below * 1000, 2), "hover_mm": round(hover * 1000, 2)}, [f"{line}  {verdict(bad)}"]


def foot_frames(model, clip, feet):
    """{foot: per sample, the list of its vertices}."""
    out = {}
    for foot, bones in feet.items():
        mask = foot_mask(model, bones)
        if mask.any():
            out[foot] = [v[mask].tolist() for v in clip.cycle()]
    return out


def leg_lengths(model, feet):
    """{foot: rest distance from the joint its leg hangs from to the foot's lowest point}."""
    parents = {n: None if p is None else model.names[p] for n, p in zip(model.names, model.parent)}
    heads = model.matrices()[:, :3, 3][:, [0, 2, 1]]
    out = {}
    for foot, top in leg_tops(parents, feet).items():
        points = model.rest[foot_mask(model, feet[foot])]
        if len(points):
            out[foot] = float(np.linalg.norm(points[points[:, UP].argmin()] - heads[model.names.index(top)]))
    return out


def foot_mask(model, bones):
    return np.isin(model.dominant, [model.names.index(b) for b in bones])


def check_feet(model, clip, feet):
    frames = foot_frames(model, clip, feet)
    if not frames:
        return {}, ["  feet: none found"]
    tol = contact_tolerance(model.height, model.length)
    down = {f: contacts([min(p[2] for p in s) for s in fr], tol) for f, fr in frames.items()}
    paths = {f: track(fr, tol, clip.loop) for f, fr in frames.items()}
    speed = speed_of([p for ps in paths.values() for p in ps], clip.dt) if clip.loop else 0.0
    gait = clip.loop and any(not all(d) for d in down.values()) and abs(speed) * clip.seconds > 0.02 * model.length
    count, share = flights(down, clip.loop)
    data = {"tolerance_mm": round(tol * 1000, 2), "flights": count, "flight_share": round(share, 3), "feet": {}}
    lines = [f"  feet (planted within {tol * 1000:.1f} mm): flights {count}, {share * 100:.0f}% of the clip"]
    if gait:
        order = footfalls(down)
        data.update(speed_m_s=round(speed, 3), footfalls=[(f, round(p, 3)) for f, p in order])
        lines.append(f"  ground speed {speed:.2f} m/s, {1 / clip.seconds:.2f} cycles/s; touchdowns: " + ", ".join(f"{f} {p:.2f}" for f, p in order))
    for foot, flags in down.items():
        data["feet"][foot], line = foot_line(model, clip, foot, flags, paths[foot], speed if gait else 0.0)
        lines.append(line)
    if gait:
        more = check_clearance(model, frames, feet, data["feet"])
        lines += more
    return data, lines


def check_clearance(model, frames, feet, facts):
    """How high each foot's lowest point gets in its swing."""
    legs = leg_lengths(model, feet)
    lines = []
    for foot, samples in frames.items():
        high = max(min(p[2] for p in s) for s in samples)
        share = high / legs[foot]
        facts[foot].update(clearance_mm=round(high * 1000, 2), clearance_leg_share=round(share, 4))
        lines.append(f"    {foot}: swing clearance {high * 1000:.1f} mm ({share * 100:.1f}% of the {legs[foot] * 1000:.0f} mm leg)  {verdict(share < CLEARANCE_SHARE)}")
    return lines


def foot_surfaces(model, feet):
    """{foot: (its vertex numbers, its triangles)}: the triangles most of whose corners are the foot's."""
    out = {}
    for foot, bones in feet.items():
        mask = foot_mask(model, bones)
        if mask.any():
            out[foot] = (np.flatnonzero(mask), model.faces[mask[model.faces].sum(axis=1) >= 2])
    return out


def box_distance(a, b):
    """The distance between the bounding boxes of two sets of points: never more than between the points."""
    gap = np.maximum(0.0, np.maximum(a.min(0) - b.max(0), b.min(0) - a.max(0)))
    return float(np.linalg.norm(gap))


def pair_distance(surfaces, verts, a, b, best):
    """(distance, do they intersect) between two feet in one pose; (inf, False) when their boxes are further apart than `best`."""
    pa, pb = verts[surfaces[a][0]], verts[surfaces[b][0]]
    apart = box_distance(pa, pb)
    if apart > best:
        return float("inf"), False
    if apart <= 0.0 and (len(inside(surfaces_as_parts(surfaces), verts, a, b)) or len(inside(surfaces_as_parts(surfaces), verts, b, a))):
        return 0.0, True
    from mathutils.bvhtree import BVHTree
    near = float("inf")
    for points, other in ((pa, b), (pb, a)):
        tree = BVHTree.FromPolygons(verts.tolist(), surfaces[other][1].tolist())
        near = min(near, min(tree.find_nearest(p)[3] for p in points.tolist()))
    return near, False


def surfaces_as_parts(surfaces):
    """foot_surfaces in the shape inside() reads."""
    return {foot: (faces, numbers) for foot, (numbers, faces) in surfaces.items()}


def check_crossing(model, clip, feet):
    """The closest any two feet come over the clip, and whether one runs into another."""
    surfaces = {f: s for f, s in foot_surfaces(model, feet).items() if len(s[1])}
    names = sorted(surfaces)
    closest, hits = (float("inf"), "", "", 0), {}
    for key, verts in enumerate(clip.cycle()):
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                near, hit = pair_distance(surfaces, verts, a, b, closest[0])
                if near < closest[0]:
                    closest = (near, a, b, key)
                if hit:
                    hits.setdefault((a, b), []).append(key)
    if not closest[1]:
        return {}, []
    data = {"closest_mm": round(closest[0] * 1000, 2), "pair": list(closest[1:3]), "key": closest[3],
            "intersecting": [{"pair": list(p), "keys": len(k), "first_key": k[0]} for p, k in hits.items()]}
    line = f"  feet apart: closest {closest[0] * 1000:.1f} mm ({closest[1]} - {closest[2]}, key {closest[3]})  {verdict(bool(hits))}"
    return data, [line] + [f"    {a} runs into {b}: {len(k)} keys, first key {k[0]}" for (a, b), k in hits.items()]




def foot_line(model, clip, foot, flags, paths, speed):
    duty = sum(flags) / len(flags)
    limit = SLIDE_SHARE * model.length
    if not clip.loop:
        drift = drift_of(paths)
        return ({"duty": round(duty, 3), "drift_mm": round(drift * 1000, 2)},
                f"    {foot}: down {duty * 100:.0f}%, drifts {drift * 1000:.1f} mm ({drift / model.length * 100:.1f}%)  {verdict(drift > limit)}")
    worst = slide_of(paths, speed, clip.dt)
    mm = [w * 1000 for w in worst]
    share = [w / model.length * 100 for w in worst]
    return ({"duty": round(duty, 3), "slide_along_mm": round(mm[0], 2), "slide_side_mm": round(mm[1], 2), "height_mm": round(mm[2], 2)},
            f"    {foot}: down {duty * 100:.0f}%, slide along {mm[0]:.1f} ({share[0]:.1f}%) side {mm[1]:.1f} ({share[1]:.1f}%) up {mm[2]:.1f} mm  {verdict(max(worst) > limit)}")


# ----- clipping ---------------------------------------------------------------------------------------------------

def winding(points, tris):
    """The winding number of triangles (m, 3, 3) round each point (n, 3): about 1 inside, 0 outside, also for a part with small openings."""
    a, b, c = (tris[None, :, k, :] - points[:, None, :] for k in range(3))
    la, lb, lc = (np.linalg.norm(v, axis=2) for v in (a, b, c))
    det = np.einsum("nmi,nmi->nm", a, np.cross(b, c))
    den = la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb
    return np.abs(np.arctan2(det, den).sum(axis=1)) / (2 * math.pi)


def part_table(model):
    """{bone: (its triangles, its vertices)}: each triangle goes to the bone most of its corners belong to."""
    d = model.dominant[model.faces]
    owner = np.where(d[:, 1] == d[:, 2], d[:, 1], d[:, 0])
    out = {}
    for bone in np.unique(owner):
        faces = model.faces[owner == bone]
        if len(faces) >= 4:
            out[int(bone)] = (faces, np.unique(faces))
    return out


def related(model, a, b):
    """Parent and child, or two children of one bone."""
    pa, pb = model.parent[a], model.parent[b]
    return pa == b or pb == a or (pa is not None and pa == pb)


def inside(parts, verts, a, b):
    """The vertices of part a inside part b."""
    faces, _ = parts[b]
    pts = verts[parts[a][1]]
    tris = verts[faces]
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    pts = pts[((pts > lo) & (pts < hi)).all(axis=1)]
    return pts[winding(pts, tris) > 0.5] if len(pts) else pts


def depth_in(points, verts, faces):
    """How deep the deepest of the points lies under the surface of the triangles (m)."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(verts.tolist(), faces.tolist())
    return max(tree.find_nearest(p)[3] for p in points.tolist())


def overlapping(parts, verts, a, b):
    return len(inside(parts, verts, a, b)) > 0 or len(inside(parts, verts, b, a)) > 0


def separate_pairs(model, parts, poses):
    """The pairs of unrelated bones whose parts are clear of each other in every one of the poses, both ways round."""
    pairs = []
    for a, b in itertools.combinations(sorted(parts), 2):
        if not related(model, a, b) and not any(overlapping(parts, v, a, b) for v in poses):
            pairs += [(a, b), (b, a)]
    return pairs


def deepest_overlaps(parts, clip, pairs):
    """{(part, the part it is inside): [keys, greatest depth (m), the key of it]} over a clip."""
    found = {}
    for (key, verts), (one, other) in itertools.product(enumerate(clip.verts), pairs):
        pts = inside(parts, verts, one, other)
        if len(pts):
            deep = depth_in(pts, verts, parts[other][0])
            entry = found.setdefault((one, other), [set(), 0.0, 0])
            entry[0].add(key)
            if deep > entry[1]:
                entry[1], entry[2] = deep, key
    return found


def check_clipping(model, clip, idle_verts):
    parts = part_table(model)
    poses = [model.rest] + ([idle_verts] if idle_verts is not None else [])
    found = deepest_overlaps(parts, clip, separate_pairs(model, parts, poses))
    worst = sorted(found.items(), key=lambda kv: -kv[1][1])
    limit = CLIP_SHARE * model.length
    deepest = worst[0][1][1] if worst else 0.0
    data = [{"part": model.names[a], "inside": model.names[b], "keys": len(e[0]), "depth_mm": round(e[1] * 1000, 2), "worst_key": e[2]}
            for (a, b), e in worst[:PAIRS_SHOWN]]
    over = sum(1 for _, e in worst if e[1] > limit)
    lines = [f"  clipping: {len(worst)} unrelated pairs touch, {over} deeper than {limit * 1000:.0f} mm  {verdict(deepest > limit)}"]
    lines += [f"    {d['part']} in {d['inside']}: {d['depth_mm']:.1f} mm (key {d['worst_key']}), {d['keys']} keys" for d in data]
    return data, lines


# ----- joints -----------------------------------------------------------------------------------------------------

def is_rigid(model):
    return bool((model.w[:, 0] > 0.999).all())


def edge_stretch(model, clip):
    """(worst stretch, bone), (worst squash, bone) of the triangle edges against rest."""
    f = model.faces
    edges = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1), axis=0)
    rest = np.linalg.norm(model.rest[edges[:, 0]] - model.rest[edges[:, 1]], axis=1)
    edges, rest = edges[rest > 0.002 * model.length], rest[rest > 0.002 * model.length]
    ratios = np.array([np.linalg.norm(v[edges[:, 0]] - v[edges[:, 1]], axis=1) / rest for v in clip.verts])
    high, low = ratios.max(axis=0), ratios.min(axis=0)
    i, j = int(high.argmax()), int(low.argmin())
    return (float(high[i]), model.names[model.dominant[edges[i, 0]]]), (float(low[j]), model.names[model.dominant[edges[j, 0]]])


def bone_gap(parts, verts, child, mother):
    """The distance from the child piece's vertices to the parent piece (0 when one reaches inside)."""
    from mathutils.bvhtree import BVHTree
    if len(inside(parts, verts, child, mother)) or len(inside(parts, verts, mother, child)):
        return 0.0
    tree = BVHTree.FromPolygons(verts.tolist(), parts[mother][0].tolist())
    return min(tree.find_nearest(p)[3] for p in verts[parts[child][1]].tolist())


def piece_gaps(model, clip):
    """{(child, parent): how much the joint opens beyond rest (m)} of a rigid model."""
    parts = part_table(model)
    out = {}
    for child in parts:
        mother = model.parent[child]
        while mother is not None and mother not in parts:
            mother = model.parent[mother]
        if mother is not None:
            rest = bone_gap(parts, model.rest, child, mother)
            out[(child, mother)] = max(bone_gap(parts, v, child, mother) for v in clip.verts) - rest
    return out


def check_joints(model, clip):
    if not is_rigid(model):
        (high, hb), (low, lb) = edge_stretch(model, clip)
        line = f"  joints: stretch x{high:.2f} ({hb}), squash x{low:.2f} ({lb})  {verdict(high > STRETCH or low < SQUASH)}"
        return {"stretch": round(high, 3), "squash": round(low, 3)}, [line]
    gaps = piece_gaps(model, clip)
    if not gaps:
        return {}, ["  joints: rigid pieces, none joined"]
    pair = max(gaps, key=gaps.get)
    gap = gaps[pair]
    line = f"  joints: rigid pieces, widest opening {gap * 1000:.1f} mm ({model.names[pair[0]]} from {model.names[pair[1]]})  {verdict(gap > GAP_SHARE * model.length)}"
    return {"gap_mm": round(gap * 1000, 2)}, [line]


# ----- death and flight -------------------------------------------------------------------------------------------

def centroid(model, verts):
    """The area-weighted centroid of the surface."""
    t = verts[model.faces]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    return (t.mean(axis=1) * area[:, None]).sum(axis=0) / area.sum()


def check_death(model, clip):
    last = clip.verts[-1]
    tail = clip.verts[int((1 - TAIL) * (len(clip.verts) - 1)):]
    still = max(float(np.linalg.norm(v - last, axis=1).max()) for v in tail) * 1000
    step = float(np.linalg.norm(last - clip.verts[-2], axis=1).max()) * 1000 if len(clip.verts) > 1 else 0.0
    low = float(last[:, UP].min())
    on = last[last[:, UP] <= FLOOR_BAND * model.height]
    polygon = hull([(float(p[SIDE]), float(p[ALONG])) for p in on])
    c = centroid(model, last)
    inner = margin(polygon, (float(c[SIDE]), float(c[ALONG])))
    share = len(on) / len(last)
    limit = max(STILL_MM, STILL_SHARE * model.length * 1000)
    data = {"still_mm": round(still, 2), "last_step_mm": round(step, 2), "lowest_mm": round(low * 1000, 2), "on_floor_share": round(share, 3),
            "centroid_margin_mm": round(inner * 1000, 2) if math.isfinite(inner) else None, "height_share": round(float(last[:, UP].max()) / model.height, 3)}
    lines = [f"  death: last {TAIL * 100:.0f}% moves {still:.1f} mm, last step {step:.1f} mm  {verdict(still > limit)}",
             f"  last pose: lowest {low * 1000:+.1f} mm, {share * 100:.0f}% of vertices on the floor, height {data['height_share'] * 100:.0f}% of standing;"
             f" centroid {inner * 1000:.0f} mm inside the contact polygon ({len(polygon)} corners)  {verdict(inner < 0 or low > HOVER_SHARE * model.length)}"]
    return data, lines


def check_falling(model, clip):
    """Info only: the fastest the centroid comes down, and the g of its arc while no vertex is on the floor."""
    heights = np.array([centroid(model, v)[UP] for v in clip.verts])
    speed = float(-(np.diff(heights) / np.diff(clip.times)).min()) if len(heights) > 1 else 0.0
    tol = contact_tolerance(model.height, model.length)
    flags = [bool(v[:, UP].min() > tol) for v in clip.verts]
    data, line = {"down_m_s": round(speed, 3)}, f"  centroid: fastest down {speed:.2f} m/s"
    spells = [r for r in runs(flags, False) if r[1] > 3]
    if spells:
        start, length = max(spells, key=lambda r: r[1])
        a = np.polyfit(clip.times[start:start + length], heights[start:start + length], 2)[0]
        data["flight_g"] = round(float(-2 * a / 9.81), 2)
        line += f", longest flight {length * clip.dt:.2f} s at {data['flight_g']:.2f} g"
    return data, [line]


# ===== running ====================================================================================================

def clip_checks(model, clip, feet, idle):
    """[(name of the check, (facts, lines))] of one clip."""
    parts = [("ends", check_ends(model, clip, idle.matrices[0] if idle else None)), ("floor", check_floor(model, clip)),
             ("feet", check_feet(model, clip, feet)),
             ("crossing", check_crossing(model, clip, feet)), ("clipping", check_clipping(model, clip, idle.verts[0] if idle else None)),
             ("joints", check_joints(model, clip))]
    if clip.name == "Death":
        parts.append(("death", check_death(model, clip)))
    if clip.name in catalog.ONE_SHOT_CLIPS:
        parts.append(("falling", check_falling(model, clip)))
    return parts


def check(path, clips=None, feet=None):
    """(facts per clip, printed lines) of one GLB."""
    model = Model(path)
    size = model.rest.max(axis=0) - model.rest.min(axis=0)
    model.height, model.length = float(size[UP]), float(max(size[ALONG], size[UP]))
    feet = feet or default_feet(model.names)
    unknown = [b for bones in feet.values() for b in bones if b not in model.names]
    if unknown:
        raise ValueError(f"no such bones: {unknown}; the rig has {model.names}")
    names = clips or list(model.gltf.clips)
    idle = Clip(model, "Idle") if "Idle" in model.gltf.clips else None
    lines = [f"{Path(path).name}: {len(model.names)} bones, {len(model.faces)} tris, height {model.height:.3f} m, length {model.length:.3f} m"]
    facts = {}
    for name in names:
        clip = Clip(model, name)
        lines.append(f"{name}: {clip.seconds:.2f} s, {len(clip.times)} keys, {'loop' if clip.loop else 'one-shot'}")
        parts = clip_checks(model, clip, feet, idle)
        facts[name] = {"seconds": round(clip.seconds, 3), **{k: v[0] for k, v in parts}}
        for _, (_, more) in parts:
            lines += more
    return facts, lines


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("glb", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--clips")
    ap.add_argument("--feet")
    args = ap.parse_args(argv)
    if np is None:
        ap.error("numpy is needed: run this with the Blender venv's python")
    try:
        # mathutils, for the depths, comes with it
        import bpy  # noqa: F401
    except ImportError:
        pass
    feet = {f: f.split("+") for f in args.feet.split(",")} if args.feet else None
    facts, lines = check(args.glb, args.clips.split(",") if args.clips else None, feet)
    print("\n".join(lines))
    if args.json:
        args.json.write_text(json.dumps(facts, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
