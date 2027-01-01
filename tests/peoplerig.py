"""What the people's tests share: the GLBs, each read once, every vertex skinned by all its weights."""

import functools
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import glbrig  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
import paints  # noqa: E402

PEOPLE = [a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"].startswith("GP_") and a["type"].startswith("people/")]
SHADOWS_ROBED = ("GP_Shadow_02", "GP_Shadow_03", "GP_Shadow_04")
EYELESS = ("GP_Shadow_05", "GP_Shadow_06")          # no eyes are drawn: their eye bones hold nothing
SKIRTED = ("GP_Waitress_01", "GP_FarmerSpouse_01", "GP_Grey_04", *SHADOWS_ROBED)          # their default outfit has no trousers to join
EYES = ("Eye_L", "Eye_R")
IDENTITY = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]
GREYS = tuple(f"GP_Grey_0{n}" for n in range(1, 7))
ALIENS = ("GP_Shadow_01", *SHADOWS_ROBED, *EYELESS, *(f"GP_Reptilian_0{n}" for n in range(1, 8)))          # not held to the limits of the others (the Greys have limits of their own)
PALETTE = [name for name, _hex in paints.palette_entries()]
GRID = 16
HEAD_REST = next(b["head"][2] for b in json.loads((ROOT / "art" / "data" / "ual_skeleton.json").read_text(encoding="utf-8"))["bones"]
                 if b["name"] == "Head")


@functools.lru_cache(maxsize=None)
def rig(path):
    """One GLB read once, however many outfits and tests ask for it."""
    return glbrig.Model(path)


@functools.lru_cache(maxsize=None)
def posed(path, clip, key):
    """The joints' matrices at one key, worked out once for all the outfits."""
    return rig(path).pose(clip, key)


TUCKS = {"HeadTuck": "Head", "BrimTuck": "Head", "TailTuck": "spine_03", "HindShin_L": "HindUpper_L", "HindShin_R": "HindUpper_R"}


class Skinned:
    """One mesh of a GLB (each outfit is a mesh): welded points with all their weights, triangles and each one's palette swatch. glTF axes: +y up, +z
    the front."""

    def __init__(self, path, mesh=0):
        self.path, self.model = path, rig(path)
        doc, binary = self.model.doc, self.model.binary
        welded, self.points, self.held, self.faces, self.swatches = {}, [], [], [], []
        for prim in doc["meshes"][mesh]["primitives"]:
            attributes = prim["attributes"]
            uvs = glbrig.accessor(doc, binary, attributes["TEXCOORD_0"])
            position, joints, weights = (glbrig.accessor(doc, binary, attributes[n]) for n in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
            ids = []
            for p, j, w in zip(position, joints, weights):
                skin = tuple(sorted((bone, round(share / sum(w), 3)) for bone, share in zip(j, w) if share > 0))
                key = (tuple(round(c, 6) for c in p), skin)
                if key not in welded:
                    welded[key] = len(self.points)
                    self.points.append(p)
                    self.held.append(skin)
                ids.append(welded[key])
            index = [i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
            self.faces += [(ids[index[i]], ids[index[i + 1]], ids[index[i + 2]]) for i in range(0, len(index), 3)]
            self.swatches += [PALETTE[int(uvs[index[i]][1] * GRID) * GRID + int(uvs[index[i]][0] * GRID)] for i in range(0, len(index), 3)]
        # the tucks carry a hat, its brim or a tail of hair out of the pillow's way (art/scripts/people_tuck.py); they are the head's and the chest's otherwise
        self.lead = [self._leader(skin) for skin in self.held]
        self.world = {name: self._world(joint, self.model.parent) for name, joint in zip(self.model.names, self.model.joints)}

    def _world(self, node, parents):
        doc = self.model.doc["nodes"][node]
        local = glbrig.compose(doc.get("translation", (0, 0, 0)), doc.get("rotation", (0, 0, 0, 1)), doc.get("scale", (1, 1, 1)))
        return glbrig.times(self._world(parents[node], parents), local) if node in parents else local

    def _leader(self, skin):
        """The bone with the largest share of a point."""
        shares = {}
        for bone, weight in skin:
            name = TUCKS.get(self.model.names[bone], self.model.names[bone])
            shares[name] = shares.get(name, 0.0) + weight
        return max(shares, key=shares.get)

    def at(self, bone):
        """Where a bone starts, in the model (from its inverse bind matrix)."""
        inverse = self.model.inverse[self.model.names.index(bone)]
        scale = sum(inverse[0][j] ** 2 for j in range(3))
        return tuple(-sum(inverse[j][i] * inverse[j][3] for j in range(3)) / scale for i in range(3))

    def under(self, bone, name):
        """Whether the bone `name` is `bone` or hangs from it."""
        node = self.model.joints[self.model.names.index(name)]
        wanted = self.model.joints[self.model.names.index(bone)]
        while node != wanted and node in self.model.parent:
            node = self.model.parent[node]
        return node == wanted

    def pose(self, clip, key):
        return posed(self.path, clip, key)

    def skinned(self, matrices):
        return [self.moved(matrices, i) for i in range(len(self.points))]

    def moved(self, matrices, i):
        """One point, posed."""
        p, skin = self.points[i], self.held[i]
        moved = [glbrig.apply(matrices[bone], p) for bone, _share in skin]
        return tuple(sum(m[k] * share for m, (_bone, share) in zip(moved, skin)) for k in range(3))

    def lowest(self, matrices, which):
        """The lowest of the points `which`, posed."""
        return min(sum(glbrig.apply(matrices[bone], self.points[i])[1] * share for bone, share in self.held[i]) for i in which)

    def turned(self, yaw, pitch):
        """The points with the head turned (degrees; +pitch up), shared between neck and head as the Look clip shares it."""
        steps = [(bone, about(self.at(bone), yaw * share, -pitch * share)) for bone, share in (("neck_01", .4), ("Head", .6))]
        matrices = []
        for name in self.model.names:
            matrix = IDENTITY
            for bone, step in reversed(steps):
                if self.under(bone, name):
                    matrix = glbrig.times(step, matrix)
            matrices.append(matrix)
        return self.skinned(matrices)


TAILED = tuple(f"GP_Reptilian_0{n}" for n in range(1, 7))


def tail_points(model):
    """The points of a Reptilian's tail and of what grows on it: those its own bones lead."""
    return {i for i, bone in enumerate(model.lead) if bone.startswith("tail_")}


STRIP_POINTS = 120      # a loose strip of a Shadow is a surface of no more points than this, held by one bone


def strips(model):
    """The points of each of those strips."""
    found = surfaces(model, lambda i: tuple(round(c, 5) for c in model.points[i]))
    return [group for group in found if len({model.lead[i] for i in group}) == 1 and len(group) <= STRIP_POINTS]


def surfaces(model, key):
    """The connected surfaces of the faces, as sets of vertex numbers; key(i) says which vertices are one."""
    root = {}

    def find(a):
        while root.setdefault(a, a) != a:
            root[a] = root[root[a]]
            a = root[a]
        return a

    for f in model.faces:
        root[find(key(f[1]))] = find(key(f[0]))
        root[find(key(f[2]))] = find(key(f[0]))
    found = {}
    for i in range(len(model.points)):
        found.setdefault(find(key(i)), set()).add(i)
    return list(found.values())


def about(centre, yaw, pitch):
    """A turn of pitch about the sideways axis and then yaw about the upright one, both through centre."""
    a, b = math.radians(yaw), math.radians(pitch)
    up = [[math.cos(a), 0.0, math.sin(a), 0.0], [0.0, 1.0, 0.0, 0.0], [-math.sin(a), 0.0, math.cos(a), 0.0]]
    side = [[1.0, 0.0, 0.0, 0.0], [0.0, math.cos(b), -math.sin(b), 0.0], [0.0, math.sin(b), math.cos(b), 0.0]]
    turn = glbrig.times(up, side)
    for i in range(3):
        turn[i][3] = centre[i] - sum(turn[i][j] * centre[j] for j in range(3))
    return turn


def people():
    """Every mesh of every person's GLB (each outfit is a mesh), by "id#mesh"."""
    models = {}
    for asset in PEOPLE:
        path = ROOT / "site" / asset["glb"]
        for mesh in range(len(glbrig.read(path)[0]["meshes"])):
            models[f"{asset['id']}#{mesh}"] = Skinned(path, mesh)
    return models
