"""Which limbs of an alien pass through one another: every pair of parts of different limbs, at every key of a clip and half way to the next."""
import json
import math
import os
import unittest
from itertools import combinations
from pathlib import Path

from tests import glbrig

# the bones that make up the trunk; a limb is whatever hangs from one of them (a head with its jaws, an arm with its hand, a shard)
TRUNK = {"Root", "Body", "Hips", "Spine", "Torso", "Neck", "Neck2", "Haunch", "Mid", "Rear", "Core", "Heart", "Skirt"}
LEGS = ("Thigh_", "Shin_", "Foot_")
SITE = Path(__file__).resolve().parents[1] / "site"
# keys from one look to the next: half a key, every key and half way to the next; on GitHub's runner (CI is set), which has five minutes for all the
# tests, every sixth key. The full check is the one run here before a push.
STEP = 6.0 if os.environ.get("CI") else 0.5
# the races, dealt out over the test files so that they run side by side in about the same time
GROUPS = {"walkers": ("Insectoid", "Crawler"), "energy": ("EnergyBeing",), "watchers": ("Watcher",), "others": ("SyntheticBiologic", "SignalIntelligence", "PhaseEntity")}


class Lazy(glbrig.Posed):
    """A posed model that only works out the parts it is asked about: the others are known by a box round them."""

    def __init__(self, model, pose, corners):
        self.parts, self.pose = model.parts, pose
        self.points = _Points(self)
        self.boxes, self.faces = [], {}
        for i, part in enumerate(model.parts):
            points = self.points[i] if part.soft else [glbrig.apply(pose[part.bone], c) for c in corners[i]]
            self.boxes.append(([min(c) for c in zip(*points)], [max(c) for c in zip(*points)]))


    def crossing(self, i, j):
        """As glbrig's, but each face is tried only against the edges whose box meets its own: many times quicker."""
        lo = [max(self.boxes[i][0][k], self.boxes[j][0][k]) for k in range(3)]
        hi = [min(self.boxes[i][1][k], self.boxes[j][1][k]) for k in range(3)]
        faces = [(f, box) for f, box in enumerate(self._face_boxes(j)) if _meet(box, (lo, hi))]
        if not faces:
            return None
        points = self.points[i]
        for e, (a, b) in enumerate(self.parts[i].edges):
            edge = _box(points[a], points[b])
            if not _meet(edge, (lo, hi)):
                continue
            for f, box in faces:
                if _meet(edge, box) and self.crosses(i, e, j, f):
                    return i, e, j, f
        return None

    def _face_boxes(self, j):
        if j not in self.faces:
            self.faces[j] = [_box(*self.triangle(j, f)) for f in range(len(self.parts[j].faces))]
        return self.faces[j]


def _box(*points):
    xs, ys, zs = zip(*points)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def _meet(a, b):
    (ax, ay, az), (bx, by, bz) = a
    (cx, cy, cz), (dx, dy, dz) = b
    return ax <= dx and cx <= bx and ay <= dy and cy <= by and az <= dz and cz <= bz


class _Points(dict):
    def __init__(self, posed):
        super().__init__()
        self.posed = posed

    def __missing__(self, i):
        part = self.posed.parts[i]
        self[i] = [glbrig.skinned(self.posed.pose, shares, p) for shares, p in zip(part.shares, part.points)]
        return self[i]


def corners(part):
    lo, hi = [min(c) for c in zip(*part.points)], [max(c) for c in zip(*part.points)]
    return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


def limb_of(model):
    """Per part, the name of the limb it belongs to, or None for the trunk and the cloth."""
    nodes = model.doc["nodes"]
    out = []
    for part in model.parts:
        node, limb = model.joints[part.bone], None
        while node is not None and nodes[node]["name"] not in TRUNK:
            node, limb = model.parent.get(node), nodes[node]["name"]
        out.append(None if part.soft else limb)
    return out


def pairs(model):
    """The pairs of parts to hold apart: of two limbs, or a leg and the cloth, and not already meeting at rest."""
    limbs = limb_of(model)
    out = []
    for i, j in combinations(range(len(model.parts)), 2):
        both = limbs[i] and limbs[j] and limbs[i] != limbs[j]
        cloth = any(model.parts[a].soft and model.names[model.parts[b].bone].startswith(LEGS) for a, b in ((i, j), (j, i)))
        if both or cloth:
            out.append((i, j))
    rest = glbrig.Posed(model, model.pose())
    seen = {}
    return [(i, j) for i, j in out if not rest.touch(i, j, seen)]


def crossings(model, clip, held, step=STEP):
    """{(bone of one, bone of the other): the first key where they pass through each other} over a clip."""
    box = [corners(p) for p in model.parts]
    found, seen = {}, {}
    for n in range(int(math.ceil((model.keys(clip) - 1) / step)) + 1):
        key = n * step
        posed = Lazy(model, model.pose(clip, key), box)
        for i, j in held:
            names = (model.names[model.parts[i].bone], model.names[model.parts[j].bone])
            if names not in found and posed.near(i, j) and posed.touch(i, j, seen):
                found[names] = key
    return found


def aliens(group=None):
    """The ids of the aliens in the manifest, of one group of races or of all."""
    ids = [a["id"] for a in json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"].startswith("GA_")]
    return [i for i in ids if group is None or i.split("_")[1] in GROUPS[group]]


class Limbs(unittest.TestCase):
    """No limb through another, nor a leg through the cloth over it. A test file names the group."""

    group = ""

    def test_no_limb_passes_through_another(self):
        for aid in aliens(self.group):
            model = glbrig.Model(SITE / "models" / f"{aid}.glb")
            held = pairs(model)
            for clip in model.clips:
                with self.subTest(aid, clip=clip):
                    found = {f"{a}/{b}": key for (a, b), key in crossings(model, clip, held).items()}
                    self.assertEqual(found, {})
