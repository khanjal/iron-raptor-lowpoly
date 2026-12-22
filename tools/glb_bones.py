"""Move named joints of a GLB's skin to the end of its bone list (an engine reads that list by number, so the bones before them keep their
places): the joint list, the inverse bind matrices and every vertex's joint numbers are rewritten. No Blender, standard library only."""
import json
import struct
from pathlib import Path

JSON_CHUNK, BIN_CHUNK = 0x4E4F534A, 0x004E4942
SIZES = {5121: "B", 5123: "H"}


def _chunks(data):
    at, found = 12, {}
    while at < len(data):
        length, kind = struct.unpack_from("<II", data, at)
        found[kind] = data[at + 8:at + 8 + length]
        at += 8 + length
    return found


def _span(gltf, index):
    """(offset, stride, count, component type) of an accessor's data in the binary chunk."""
    accessor = gltf["accessors"][index]
    view = gltf["bufferViews"][accessor["bufferView"]]
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    return offset, view.get("byteStride"), accessor["count"], accessor["componentType"]


def _renumber(gltf, blob, number):
    """Every JOINTS_0 entry given its joint's new number."""
    seen = {p["attributes"]["JOINTS_0"] for mesh in gltf["meshes"] for p in mesh["primitives"] if "JOINTS_0" in p["attributes"]}
    for index in seen:
        offset, stride, count, kind = _span(gltf, index)
        form = "<4" + SIZES[kind]
        size = struct.calcsize(form)
        if stride not in (None, size):
            raise ValueError("joint numbers are interleaved with other data: not what Blender writes")
        span = slice(offset, offset + count * size)
        blob[span] = b"".join(struct.pack(form, *(number[j] for j in four)) for four in struct.iter_unpack(form, bytes(blob[span])))


def move_to_end(path, names):
    """Rewrite the GLB at `path` with the joints called `names` last in the skin, in that order. Only skins[0] is handled
    (the models here have one armature); every mesh is renumbered by it."""
    path = Path(path)
    chunks = _chunks(path.read_bytes())
    gltf, blob = json.loads(chunks[JSON_CHUNK]), bytearray(chunks[BIN_CHUNK])
    skin = gltf["skins"][0]
    joints = skin["joints"]
    last = [next(j for j in joints if gltf["nodes"][j]["name"] == n) for n in names]
    order = [j for j in joints if j not in last] + last
    offset, _, _, _ = _span(gltf, skin["inverseBindMatrices"])
    binds = [bytes(blob[offset + 64 * k:offset + 64 * (k + 1)]) for k in range(len(joints))]
    blob[offset:offset + 64 * len(joints)] = b"".join(binds[joints.index(j)] for j in order)
    _renumber(gltf, blob, [order.index(j) for j in joints])
    skin["joints"] = order
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    body = struct.pack("<II", len(text), JSON_CHUNK) + text + struct.pack("<II", len(blob), BIN_CHUNK) + bytes(blob)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)
