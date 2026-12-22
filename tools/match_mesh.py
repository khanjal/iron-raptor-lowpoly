"""Give a recoloured coat's GLB the vertex order of the model it recolours (standard library only, no Blender).

The GLB exporter sorts vertices that share a position and a normal by their UVs, so two coats of one mesh can come out with such a pair the other way round.
The geometry is the same either way; this puts the coat's UVs on the reference's order and copies the reference's indices, so a game can swap the colours alone.
"""
import json
import struct
from array import array

import paints

SAME = ("POSITION", "NORMAL", "JOINTS_0", "WEIGHTS_0")


def _parts(path):
    raw = path.read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    return raw, json.loads(raw[20:20 + length]), 20 + length + 8


def _column(doc, blob, path, i):
    """Accessor i as (values, numbers per element)."""
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[doc["accessors"][i]["type"]]
    a = doc["accessors"][i]
    view = doc["bufferViews"][a["bufferView"]]
    vals = array(paints.PLAIN_COMPONENTS[a["componentType"]])
    start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    if view.get("byteStride") not in (None, n * vals.itemsize):
        raise ValueError(f"{path.name}: accessor {i} is interleaved")
    vals.frombytes(blob[start:start + a["count"] * n * vals.itemsize])
    return vals, n


def match(reference, coat):
    """Rewrite `coat` (a GLB path) in the vertex order of `reference`; ValueError when the two are not the same mesh."""
    ref_raw, ref_doc, ref_at = _parts(reference)
    raw, doc, at = _parts(coat)
    ref_blob, out = ref_raw[ref_at:], bytearray(raw)
    prims = zip((p for m in ref_doc["meshes"] for p in m["primitives"]), (p for m in doc["meshes"] for p in m["primitives"]))
    for ref_prim, prim in prims:
        columns = {}
        for name in (*SAME, "TEXCOORD_0"):
            columns[name] = (_column(ref_doc, ref_blob, reference, ref_prim["attributes"][name]), _column(doc, raw[at:], coat, prim["attributes"][name]))
        ref_index, index = _column(ref_doc, ref_blob, reference, ref_prim["indices"])[0], _column(doc, raw[at:], coat, prim["indices"])[0]
        if len(ref_index) != len(index):
            raise ValueError(f"{coat.name}: not the mesh of {reference.name}")
        uv, n = columns["TEXCOORD_0"][1]
        new, placed = array(uv.typecode, uv), {}
        for r, c in zip(ref_index, index):
            for name in SAME:
                (a, k), (b, _) = columns[name]
                if a[r * k:(r + 1) * k] != b[c * k:(c + 1) * k]:
                    raise ValueError(f"{coat.name}: not the mesh of {reference.name} ({name})")
            if placed.setdefault(r, c) != c and uv[placed[r] * n:(placed[r] + 1) * n] != uv[c * n:(c + 1) * n]:
                raise ValueError(f"{coat.name}: one vertex of {reference.name} would need two colours")
            new[r * n:(r + 1) * n] = uv[c * n:(c + 1) * n]
        for i, values in ((prim["attributes"]["TEXCOORD_0"], new), (prim["indices"], ref_index)):
            a = doc["accessors"][i]
            start = at + doc["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
            out[start:start + len(values) * values.itemsize] = values.tobytes()
    coat.write_bytes(bytes(out))
