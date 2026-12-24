"""Make the animation in a binary FBX small: constant curves that only repeat the rest value go, and the baked keys are thinned.

    python tools/fbx_slim.py <file.fbx> [<out.fbx>]

Every FBX export runs it (common.slim_fbx). Texture paths are made relative; of the rest only AnimationCurve / AnimationCurveNode records change; meshes, bones, names and takes stay as written.
The first and last key of every curve that stays are exact. A blend shape keeps a curve in every take, so no take inherits another's value.
"""
import array
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np

# largest difference a thinned curve may have from the baked one, per property (degrees, file units = metres, factor, per cent)
MOVE, TURN, SIZE, SHAPE = b"Lcl Translation", b"Lcl Rotation", b"Lcl Scaling", b"DeformPercent"
TOLERANCE = {TURN: 0.02, MOVE: 0.0001, SIZE: 0.0001, SHAPE: 0.05}
STEP = {TURN: 30.0}       # the most a value may change between two keys that stay: a reader turns 0 and 360 degrees into the same pose
CONSTANT = {TURN: 0.001, MOVE: 0.00001, SIZE: 0.0001}
REST = {TURN: (0.0, 0.0, 0.0), MOVE: (0.0, 0.0, 0.0), SIZE: (1.0, 1.0, 1.0)}
ADDERS = {"Z": "add_bool", "B": "add_bool", "C": "add_char", "Y": "add_int16", "I": "add_int32", "L": "add_int64", "F": "add_float32", "D": "add_float64",
          "R": "add_bytes", "S": "add_string", "i": "add_int32_array", "l": "add_int64_array", "f": "add_float32_array", "d": "add_float64_array",
          "b": "add_bool_array", "c": "add_byte_array"}


def _child(elem, name):
    return next((e for e in elem.elems if e is not None and e.id == name), None)


def thin(times, values, tolerance, step=np.inf):
    """Indices of the keys to keep, so that straight lines between them stay within tolerance of every baked key, and no two of them differ by more than
    step (unless they were baked next to each other)."""
    last = len(values) - 1
    keep = np.zeros(last + 1, dtype=bool)
    keep[0] = keep[last] = True
    spans = [(0, last)]
    while spans:
        a, b = spans.pop()
        if b - a < 2:
            continue
        t = (times[a + 1:b] - times[a]) / (times[b] - times[a])
        off = np.abs(values[a + 1:b] - (values[a] + t * (values[b] - values[a])))
        worst = int(off.argmax())
        if off[worst] > tolerance:
            middle = a + 1 + worst
        elif abs(values[b] - values[a]) > step:
            middle = (a + b) // 2
        else:
            continue
        keep[middle] = True
        spans += [(a, middle), (middle, b)]
    return np.flatnonzero(keep)


def _set_keys(curve, times, values):
    for elem in curve.elems:
        if elem is None:
            continue
        if elem.id == b"KeyTime":
            elem.props[0] = array.array(elem.props[0].typecode, times.tolist())      # int64 is "q" on Windows, "l" on Linux
        elif elem.id == b"KeyValueFloat":
            elem.props[0] = array.array(elem.props[0].typecode, values.tolist())
        elif elem.id == b"KeyAttrRefCount":
            elem.props[0] = array.array(elem.props[0].typecode, [len(values)])


def _rest_values(model):
    """A Model's own transform: what a channel without a curve shows."""
    found = dict(REST)
    for p in (_child(model, b"Properties70") or model).elems:
        if p is not None and p.id == b"P" and p.props[0] in found:
            found[p.props[0]] = tuple(p.props[4:7])
    return found


def _turn(angle, axis):
    c, s = np.cos(angle), np.sin(angle)
    m, (j, k) = np.eye(4), ((1, 2), (2, 0), (0, 1))[axis]
    m[j, j] = m[k, k] = c
    m[j, k], m[k, j] = -s, s
    return m


def _bind_poses(objects):
    """{model: its world matrix in the bind pose}."""
    bind = {}
    for pose in [o for o in objects.values() if o.id == b"Pose"]:
        for node in [e for e in pose.elems if e is not None and e.id == b"PoseNode"]:
            bind[_child(node, b"Node").props[0]] = np.array(_child(node, b"Matrix").props[0]).reshape(4, 4).T
    return bind


def _own_matrix(model):
    """A Model's own transform as a matrix."""
    rest = _rest_values(model)
    own = np.eye(4)
    own[:3, 3] = rest[MOVE]
    for axis in (2, 1, 0):
        own = own @ _turn(np.radians(rest[TURN][axis]), axis)
    return own @ np.diag([*rest[SIZE], 1.0])


def _posed(objects, links):
    """Models whose own transform is not their bind pose (a file written while posed): a reader of the bind pose needs all their curves."""
    parent = {c.props[1]: c.props[2] for c in links if c.props[0] == b"OO" and c.props[1] in objects and c.props[2] in objects
              and objects[c.props[1]].id == b"Model" and objects[c.props[2]].id == b"Model"}
    bind, posed = _bind_poses(objects), set()
    for uid, world in bind.items():
        above = parent.get(uid)
        if uid not in objects or (above is not None and above not in bind):
            continue
        local = world if above is None else np.linalg.inv(bind[above]) @ world
        if np.abs(_own_matrix(objects[uid]) - local).max() > 1e-3:
            posed.add(uid)
    return posed


def _records(root):
    top = {e.id: e for e in root.elems if e is not None}
    return top, {e.props[0]: e for e in top[b"Objects"].elems if e is not None}


def _keys(curve):
    return (np.array(_child(curve, b"KeyTime").props[0], dtype=np.int64),
            np.array(_child(curve, b"KeyValueFloat").props[0], dtype=np.float64))


def _keep_ends(curve):
    times, values = _keys(curve)
    _set_keys(curve, times[[0, -1]], values[[0, -1]])


def _animation(objects, links):
    """What the curve nodes drive, the curves each holds and the layer each is in."""
    target, curves_of, layer_of = {}, defaultdict(list), {}
    for c in links:
        kind, child, parent = c.props[0], c.props[1], c.props[2]
        record = objects.get(child)
        if record is None:
            continue
        if record.id == b"AnimationCurveNode":
            if kind == b"OP":
                target[child] = (parent, c.props[3])
            else:
                layer_of[child] = parent
        elif record.id == b"AnimationCurve" and kind == b"OP":
            curves_of[parent].append((child, c.props[3]))
    return target, curves_of, layer_of


def _slim_curve(curve, prop, rest, posed):
    """Thin one curve; False, and left as it was, when it only repeats the rest value."""
    times, values = _keys(curve)
    if rest is not None and np.ptp(values) <= CONSTANT[prop]:
        if not posed and abs(values[0] - rest) <= CONSTANT[prop]:
            return False
        _keep_ends(curve)
    else:
        kept = thin(times.astype(np.float64), values, TOLERANCE.get(prop, TOLERANCE[SHAPE]), STEP.get(prop, np.inf))
        _set_keys(curve, times[kept], values[kept])
    return True


def _slim_node(objects, model, prop, curves, posed):
    """Thin the curves of one curve node; the ids of those that only repeat the rest value."""
    rest = _rest_values(objects[model])[prop] if prop in REST else None
    return [curve_id for curve_id, axis in curves
            if not _slim_curve(objects[curve_id], prop, None if rest is None else rest[b"XYZ".index(axis[-1:])], posed)]


def slim_tree(root):
    """Thin the curves of a parsed file in place."""
    top, objects = _records(root)
    links = [c for c in top[b"Connections"].elems if c is not None]
    target, curves_of, layer_of = _animation(objects, links)
    gone, spare = set(), {}
    posed = _posed(objects, links)
    alive = set()                     # layers with a curve node left
    for node, curves in curves_of.items():
        model, prop = target[node]
        dropped = _slim_node(objects, model, prop, curves, model in posed)
        gone.update(dropped)
        if dropped:
            spare.setdefault(layer_of.get(node), (node, dropped[0]))
        if len(dropped) < len(curves):
            alive.add(layer_of.get(node))
        else:
            gone.add(node)
    for layer, (node, curve_id) in spare.items():          # a take keeps at least one curve, or an importer drops it
        if layer not in alive:
            gone -= {node, curve_id}
            _keep_ends(objects[curve_id])
    top[b"Objects"].elems[:] = [e for e in top[b"Objects"].elems if e is None or e.props[0] not in gone]
    top[b"Connections"].elems[:] = [c for c in top[b"Connections"].elems if c is None or not (c.props[1] in gone or c.props[2] in gone)]
    _count(top)


def _count(top):
    """The Definitions section says how many records of each type there are."""
    have = defaultdict(int)
    for e in top[b"Objects"].elems:
        if e is not None:
            have[e.id] += 1
    definitions = top[b"Definitions"]
    total = 0
    for kind in [e for e in definitions.elems if e is not None and e.id == b"ObjectType"]:
        count = _child(kind, b"Count")
        if kind.props[0] != b"GlobalSettings":
            count.props[0] = have[kind.props[0]]
        total += count.props[0]
    _child(definitions, b"Count").props[0] = total


def portable(root, fbx):
    """Texture references relative to the FBX, not the builder's own folders: to Global/Palette from anywhere under Global, else the bare name.
    True if anything changed."""
    fbx, changed = Path(fbx).resolve(), False

    def near(value):
        name = value.decode("utf-8").replace("\\", "/").rsplit("/", 1)[-1]
        above = next((p for p in fbx.parents if p.name == "Global"), None)
        return (os.path.relpath(above / "Palette" / name, fbx.parent).replace("\\", "/") if above else name).encode("utf-8")

    for record in _records(root)[1].values():
        if record.id not in (b"Texture", b"Video"):
            continue
        found = [(e, 0) for e in record.elems if e is not None and e.id in (b"FileName", b"Filename", b"RelativeFilename")]
        found += [(p, 4) for e in record.elems if e is not None and e.id == b"Properties70" for p in e.elems
                  if p is not None and p.id == b"P" and p.props[0] == b"Path"]
        for elem, i in found:
            if elem.props[i] and elem.props[i] != near(elem.props[i]):
                elem.props[i], changed = near(elem.props[i]), True
    return changed


def _replace(path, write):
    """write(temporary file beside path), then put that file in path's place, so path is never left half written."""
    handle, temporary = tempfile.mkstemp(suffix=".fbx", dir=Path(path).resolve().parent)
    os.close(handle)
    try:
        write(temporary)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def slim(path, out=None):
    """Rewrite one binary FBX (in place unless out is given): curves thinned, texture paths made relative.

    A failure raises RuntimeError. In place, the file is then removed, since as written it names this computer's folders; with out, path is left as it was
    and out is not written."""
    try:
        _slim(path, out)
    except Exception as error:
        if out is None:
            Path(path).unlink(missing_ok=True)
        fate = "removed it, as it may hold this computer's folders" if out is None else "wrote nothing"
        raise RuntimeError(f"FBX slimming of {Path(path).name} failed, {fate}: {error!r}") from error


def _slim(path, out):
    from io_scene_fbx import encode_bin, parse_fbx

    def mutable(elem):
        return None if elem is None else elem._replace(props=list(elem.props), elems=[mutable(e) for e in elem.elems])

    def encoded(elem):
        made = encode_bin.FBXElem(elem.id)
        for kind, value in zip(elem.props_type, elem.props):
            getattr(made, ADDERS[chr(kind)])(value)
        made.elems.extend(encoded(e) for e in elem.elems if e is not None)
        return made

    parsed, version = parse_fbx.parse(str(path))
    root = mutable(parsed)
    changed = portable(root, out or path)
    curves = any(e is not None and e.id == b"AnimationCurve" for e in _records(root)[0][b"Objects"].elems)
    if out is None and not curves and not changed:
        return                                                              # nothing to do: the file stays as written
    if curves:
        slim_tree(root)
    encode_bin.init_version(version)
    _replace(out or path, lambda temporary: encode_bin.write(temporary, encoded(root), version))


if __name__ == "__main__":
    import bpy  # noqa: F401  (puts Blender's FBX add-on on the path)
    slim(*sys.argv[1:3])
