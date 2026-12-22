"""Move the hand slot joints of an exported GLB to the end of its joint list (standard library only, no Blender).

Blender's exporter lists joints as it walks the tree, which would put a hand's slot among the fingers and move every later joint along. The game expects
the joints it knows in their places and the slots after them, so the list, the bind matrices and the vertices' joint numbers are rewritten."""

import json
import struct
from pathlib import Path

SLOTS = ("HandSlot_L", "HandSlot_R")
JSON_CHUNK = 0x4E4F534A
MATRIX = 64                                                # bytes of one inverse bind matrix
JOINT_CODES = {5121: ("B", 1), 5123: ("H", 2)}


def _start(doc, index):
    """(accessor, the byte at which its data starts in the binary chunk, its view)."""
    accessor = doc["accessors"][index]
    view = doc["bufferViews"][accessor["bufferView"]]
    return accessor, view.get("byteOffset", 0) + accessor.get("byteOffset", 0), view


def _renumber(doc, binary, index, new):
    accessor, start, view = _start(doc, index)
    code, size = JOINT_CODES[accessor["componentType"]]
    stride = view.get("byteStride") or 4 * size
    count = accessor["count"]                              # read from the file, as the stride and the offset are: all must stay inside the buffer
    if count < 0 or start < 0 or stride < 4 * size or start + max(0, count - 1) * stride + 4 * size > len(binary):
        raise ValueError("the joint numbers run outside the binary chunk")
    for n in range(count):
        at = start + n * stride
        struct.pack_into("<4" + code, binary, at, *(new[j] for j in struct.unpack_from("<4" + code, binary, at)))


def _reorder(doc, binary):
    """Reorder every skin; whether anything moved."""
    changed, done = False, set()
    for number, skin in enumerate(doc.get("skins", [])):
        joints = skin["joints"]
        slot = [doc["nodes"][joint].get("name") in SLOTS for joint in joints]
        order = sorted(range(len(joints)), key=slot.__getitem__)          # stable: the others keep their order
        if order == list(range(len(joints))):
            continue
        changed = True
        new = {old: place for place, old in enumerate(order)}
        skin["joints"] = [joints[i] for i in order]
        _accessor, start, _view = _start(doc, skin["inverseBindMatrices"])
        held = [bytes(binary[start + i * MATRIX:start + (i + 1) * MATRIX]) for i in range(len(joints))]
        binary[start:start + len(joints) * MATRIX] = b"".join(held[i] for i in order)
        meshes = {node["mesh"] for node in doc["nodes"] if node.get("skin") == number}
        for mesh in sorted(meshes):
            for primitive in doc["meshes"][mesh]["primitives"]:
                index = primitive["attributes"]["JOINTS_0"]
                if index not in done:
                    done.add(index)
                    _renumber(doc, binary, index, new)
    return changed


def reorder(path):
    """Rewrite the GLB at `path` with the slots last; a file without slots, or with them last already, is left alone."""
    path = Path(path)
    raw = path.read_bytes()
    length, kind = struct.unpack_from("<II", raw, 12)
    if kind != JSON_CHUNK:
        raise ValueError(f"not a GLB: {path}")
    doc = json.loads(raw[20:20 + length])
    rest = bytearray(raw[20 + length:])                    # the binary chunk with its 8 byte head
    binary = memoryview(rest)[8:]
    if not _reorder(doc, binary):
        return
    text = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    text += b" " * (-len(text) % 4)
    head = raw[:8] + struct.pack("<I", 20 + len(text) + len(rest)) + struct.pack("<II", len(text), JSON_CHUNK)
    path.write_bytes(head + text + bytes(rest))
