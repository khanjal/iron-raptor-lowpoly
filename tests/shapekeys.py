"""The shape keys of a GLB's meshes as its clips drive them: a pressed seat ("Seated") and a skirt on a sleeper ("Lying"). Standard library only."""

import functools

import glbrig
from fastskin import Skinning, blend

RATE = 60


def names(model):
    """The names of the shape keys of a Skinned mesh (its mesh_number set)."""
    return model.model.doc["meshes"][model.mesh_number].get("extras", {}).get("targetNames", [])


def _written(model):
    """[(the shape keys of a primitive, the number of the point each of its vertices is)], worked out once for a mesh."""
    known = model.__dict__.setdefault("written", {})
    if model.mesh_number not in known:
        doc, binary = model.model.doc, model.model.binary
        at = {(tuple(round(c, 6) for c in p), skin): i for i, (p, skin) in enumerate(zip(model.points, model.held))}
        known[model.mesh_number] = found = []
        for prim in doc["meshes"][model.mesh_number]["primitives"]:
            if prim.get("targets"):
                position, joints, weights = (glbrig.accessor(doc, binary, prim["attributes"][n]) for n in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
                skins = (tuple(sorted((bone, round(share / sum(w), 3)) for bone, share in zip(j, w) if share > 0)) for j, w in zip(joints, weights))
                found.append((prim["targets"], [at[(tuple(round(c, 6) for c in p), skin)] for p, skin in zip(position, skins)]))
    return known[model.mesh_number]


def moves(model, name):
    """{point: how far one shape key moves it all the way on}, of the points it moves."""
    doc, binary, number = model.model.doc, model.model.binary, names(model).index(name)
    return {i: delta for targets, numbers in _written(model) for i, delta in zip(numbers, glbrig.accessor(doc, binary, targets[number]["POSITION"])) if any(delta)}


def moved_points(model, name):
    """Skinned's points with one shape key all the way on (the same points where the mesh has none of that name)."""
    out = list(model.points)
    if name in names(model):
        for i, delta in moves(model, name).items():
            out[i] = tuple(c + d for c, d in zip(out[i], delta))
    return out


@functools.lru_cache(maxsize=None)
def _track(model, mesh, clip):
    """(times from the first key, the weights at each: one a shape key), or None where the clip does not drive the mesh's shapes."""
    doc = model.doc
    animation = next(a for a in doc["animations"] if a["name"] == clip)
    node = next(i for i, item in enumerate(doc["nodes"]) if item.get("mesh") == mesh)
    for channel in animation["channels"]:
        if channel["target"] == {"node": node, "path": "weights"}:
            sampler = animation["samplers"][channel["sampler"]]
            times = [t[0] for t in glbrig.accessor(doc, model.binary, sampler["input"])]
            values = [v[0] for v in glbrig.accessor(doc, model.binary, sampler["output"])]
            count = len(values) // len(times)
            return [t - times[0] for t in times], [values[i:i + count] for i in range(0, len(values), count)]
    return None


def shares(model, mesh, clip, key):
    """{shape key: its weight} of one mesh at a key of a clip (keys as the bones', 60 a second)."""
    found = model.doc["meshes"][mesh].get("extras", {}).get("targetNames", [])
    track = _track(model, mesh, clip) if found else None
    if not track:
        return dict.fromkeys(found, 0.0)
    times, values = track
    now = key / RATE
    return dict(zip(found, values[min(range(len(times)), key=lambda i: abs(times[i] - now))]))


class Shaped:
    """The vertices `which` of a Skinned mesh (all of them by default), posed with its shape keys as each clip has them."""

    def __init__(self, model, which=None):
        self.model, which = model, range(len(model.points)) if which is None else which
        self.skin = Skinning(model.points, model.held, which)
        asked = set(which)
        self.moves = {name: [(i, *delta) for i, delta in moves(model, name).items() if i in asked] for name in names(model)}

    def shares(self, clip, key):
        return shares(self.model.model, self.model.mesh_number, clip, key) if self.moves else {}

    def place(self, clip, key, matrices=None, without=None):
        """Where each vertex is at a key, by vertex number (None for those not asked for). without: the shapes whose
        names begin so are off, to show that a test fails without them."""
        matrices = matrices or self.model.pose(clip, key)
        out, extra = self.skin.place(matrices), {}
        for name, share in self.shares(clip, key).items():
            for i, x, y, z in self.moves[name] if share and not (without and name.startswith(without)) else ():
                a, b, c = extra.get(i, (0.0, 0.0, 0.0))
                extra[i] = (a + share * x, b + share * y, c + share * z)
        turns = {}                                        # what the shapes add up to is turned as the point is
        for i, (x, y, z) in extra.items():
            held = self.model.held[i]
            if held not in turns:
                turns[held] = blend(matrices, held)
            (a, b, c, _d), (e, f, g, _h), (k, l, m, _n) = turns[held]
            p = out[i]
            out[i] = (p[0] + a * x + b * y + c * z, p[1] + e * x + f * y + g * z, p[2] + k * x + l * y + m * z)
        return out
