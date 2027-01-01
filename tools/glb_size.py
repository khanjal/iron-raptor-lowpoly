"""The size of a model as its GLB draws it, measured from the vertices, for tools/make_manifest.py --sizes and tests/test_model_sizes.py. No Blender; standard
library only (the GLB reading is tests/glbrig.py's)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import glbrig  # noqa: E402

IDENTITY = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]
TOLERANCE = 0.0021                    # 2 mm, and the float noise of a difference of two rounded numbers


def _local(node):
    return glbrig.compose(node.get("translation", (0, 0, 0)), node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1)))


def _turned(m):
    """Whether the matrix does more than move: then the box of a mesh is not the moved box of its vertices."""
    return any(abs(m[i][k] - IDENTITY[i][k]) > 1e-6 for i in range(3) for k in range(3))


def _corners(doc, binary, mesh, m):
    """Points that have the same bounds as the mesh's vertices under m: the two corners the file records when m only moves, else every vertex."""
    for prim in mesh["primitives"]:
        index = prim["attributes"]["POSITION"]
        acc = doc["accessors"][index]
        points = glbrig.accessor(doc, binary, index) if _turned(m) else (acc["min"], acc["max"])
        yield from (glbrig.apply(m, p) for p in points)


def size(path, hidden=()):
    """[width, height, depth] in metres of the GLB's meshes at rest, without the nodes named in `hidden` (an option's other choices).
    A skinned mesh is measured in its bind pose, which is the pose the models are exported in."""
    doc, binary = glbrig.read(path)
    lo, hi = [float("inf")] * 3, [float("-inf")] * 3
    todo = [(root, IDENTITY) for root in doc["scenes"][doc.get("scene", 0)]["nodes"]]
    while todo:
        index, parent = todo.pop()
        node = doc["nodes"][index]
        m = glbrig.times(parent, _local(node))
        todo.extend((child, m) for child in node.get("children", ()))
        if "mesh" not in node or node.get("name") in hidden:
            continue
        for p in _corners(doc, binary, doc["meshes"][node["mesh"]], IDENTITY if "skin" in node else m):
            lo = [min(a, b) for a, b in zip(lo, p)]
            hi = [max(a, b) for a, b in zip(hi, p)]
    return [round(h - l, 3) for l, h in zip(lo, hi)]


def hidden_nodes(entry):
    """The nodes of a manifest entry's options that are not shown first."""
    groups = entry.get("options", [])
    hidden = {n for g in groups for c in g["choices"] if c["name"] != g["default"] for n in (c["node"], *c.get("with", ()))}
    first = [c for g in groups for c in g["choices"] if c["name"] == g["default"]]
    covered = any(c.get("covers") for c in first)                    # a jacket, and what it leaves to be seen of the shirt (common.option_groups)
    unseen = "node" if covered else "tucked"
    return hidden | {c["tucked"] for g in groups for c in g["choices"] if "tucked" in c and c not in first} | {c[unseen] for c in first if "tucked" in c}


def differs(a, b, axes=range(3)):
    """Whether two sizes are more than TOLERANCE apart on any of the axes."""
    return any(abs(a[i] - b[i]) > TOLERANCE for i in axes)


def correct(entries, site):
    """Give every static entry whose size is not its GLB's the GLB's (a rigged model's size is taken posed, so it is left to a rebuild); the ids changed."""
    changed = []
    for entry in entries:
        if entry["rigged"]:
            continue
        mesh = size(site / entry["glb"], hidden_nodes(entry))
        if differs(entry["size"], mesh):
            entry["size"] = mesh
            changed.append(entry["id"])
    return changed
