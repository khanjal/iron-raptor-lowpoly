"""The shape keys of a GLB's meshes as its clips drive them: a pressed seat ("Seated") and a skirt on a sleeper ("Lying"). Standard library only."""

import functools

import glbrig
from fastskin import Skinning

RATE = 60


def names(model):
    """The names of the shape keys of a Skinned mesh (its mesh_number set)."""
    return model.model.doc["meshes"][model.mesh_number].get("extras", {}).get("targetNames", [])


def moved_points(model, name):
    """Skinned's points with one shape key all the way on (the same points where the mesh has none of that name)."""
    if name not in names(model):
        return list(model.points)
    doc, binary, number = model.model.doc, model.model.binary, names(model).index(name)
    out = list(model.points)
    at = {(tuple(round(c, 6) for c in p), skin): i for i, (p, skin) in enumerate(zip(model.points, model.held))}
    for prim in doc["meshes"][model.mesh_number]["primitives"]:
        if not prim.get("targets"):
            continue
        position, joints, weights = (glbrig.accessor(doc, binary, prim["attributes"][n]) for n in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
        for p, j, w, delta in zip(position, joints, weights, glbrig.accessor(doc, binary, prim["targets"][number]["POSITION"])):
            skin = tuple(sorted((bone, round(share / sum(w), 3)) for bone, share in zip(j, w) if share > 0))
            out[at[(tuple(round(c, 6) for c in p), skin)]] = tuple(c + d for c, d in zip(p, delta))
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
        self.moved = {name: Skinning(moved_points(model, name), model.held, which) for name in names(model)}

    def shares(self, clip, key):
        return shares(self.model.model, self.model.mesh_number, clip, key) if self.moved else {}

    def place(self, clip, key, matrices=None):
        """Where each vertex is at a key, by vertex number (None for those not asked for)."""
        matrices = matrices or self.model.pose(clip, key)
        out = here = self.skin.place(matrices)
        for name, share in self.shares(clip, key).items():
            if share:
                out = [p and tuple(c + share * (b - a) for c, a, b in zip(p, start, end))
                       for p, start, end in zip(out, here, self.moved[name].place(matrices))]
        return out
