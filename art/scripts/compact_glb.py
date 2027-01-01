"""Store the skin weights and texture coordinates of an exported GLB in fewer bytes (standard library only, no Blender).

Blender writes both as 32 bit floats. glTF also takes weights as normalized bytes and coordinates as normalized shorts, without an extension: a quarter and
a half of the size. That is worth it for a model with many skinned meshes, such as a closet of clothes; the others keep Blender's floats."""

import json
import struct
from collections import Counter
from pathlib import Path

FLOAT, BYTE, SHORT = 5126, 5121, 5123
WIDTH = {"WEIGHTS_0": 4, "TEXCOORD_0": 2}
JSON_CHUNK, BINARY_CHUNK = 0x4E4F534A, 0x004E4942


def byte_weights(values):
    """Four weights as bytes that add up to exactly 255: what rounding leaves over goes to those it cut most."""
    total = sum(values) or 1.0
    exact = [value / total * 255 for value in values]
    whole = [int(value) for value in exact]
    short = 255 - sum(whole) if sum(values) else 0
    for at in sorted(range(4), key=lambda i: whole[i] - exact[i])[:short]:
        whole[at] += 1
    return struct.pack("<4B", *whole)


def short_coordinates(values):
    return struct.pack("<2H", *(round(min(1.0, max(0.0, value)) * 65535) for value in values))


STORED = {"WEIGHTS_0": (BYTE, byte_weights), "TEXCOORD_0": (SHORT, short_coordinates)}


def _rows(doc, views, accessor, width):
    """The elements of a packed float accessor."""
    view = doc["bufferViews"][accessor["bufferView"]]
    if view.get("byteStride", 4 * width) != 4 * width:
        raise ValueError("the vertex data is interleaved")
    start = accessor.get("byteOffset", 0)
    return struct.iter_unpack(f"<{width}f", views[accessor["bufferView"]][start:start + accessor["count"] * 4 * width])


def _repack(doc, views, accessor, name):
    """Put one attribute's numbers in a smaller view and say so in its accessor."""
    kind, pack = STORED[name]
    views[accessor["bufferView"]] = b"".join(pack(row) for row in _rows(doc, views, accessor, WIDTH[name]))
    doc["bufferViews"][accessor["bufferView"]].pop("byteStride", None)          # (that of the floats; packed rows need none)
    accessor.update(componentType=kind, normalized=True, byteOffset=0)
    for bound in ("min", "max"):
        accessor.pop(bound, None)


def _shrink(doc, views):
    """Replace the views of weights and coordinates by smaller ones."""
    users = Counter(accessor.get("bufferView") for accessor in doc["accessors"])
    primitives = [primitive for mesh in doc.get("meshes", []) for primitive in mesh["primitives"]]
    for attributes, name in ((primitive["attributes"], name) for primitive in primitives for name in STORED):
        accessor = doc["accessors"][attributes[name]] if name in attributes else None
        if not accessor or accessor["componentType"] != FLOAT:
            continue
        if users[accessor["bufferView"]] > 1:
            raise ValueError("a buffer view is shared by several accessors")
        _repack(doc, views, accessor, name)


def compact(path):
    """Rewrite the GLB at `path` with small weights and coordinates."""
    path = Path(path)
    raw = path.read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + length])
    binary = raw[28 + length:]
    views = [binary[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]] for view in doc["bufferViews"]]
    _shrink(doc, views)
    joined = bytearray()
    for view, data in zip(doc["bufferViews"], views):
        view["byteOffset"], view["byteLength"] = len(joined), len(data)
        joined += data + b"\0" * (-len(data) % 4)
    doc["buffers"][0]["byteLength"] = len(joined)
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    whole = struct.pack("<II", len(head), JSON_CHUNK) + head + struct.pack("<II", len(joined), BINARY_CHUNK) + joined
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(whole)) + whole)
