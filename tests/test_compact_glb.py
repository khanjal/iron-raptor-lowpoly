"""art/scripts/compact_glb.py on a made-up GLB: weights as bytes that add up, coordinates as shorts, everything else as it was."""

import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "art" / "scripts")]
import compact_glb  # noqa: E402
import glbrig  # noqa: E402

PLACES = [(0.0, 1.0, 2.0), (3.0, 4.0, 5.0), (6.0, 7.0, 8.0)]
WEIGHTS = [(1.0, 0.0, 0.0, 0.0), (1 / 3, 1 / 3, 1 / 3, 0.0), (0.7, 0.2, 0.06, 0.04)]
COORDINATES = [(0.5 / 16, 3.5 / 16), (15.5 / 16, 15.5 / 16), (1.0, 0.0)]


def glb(path):
    """A mesh of three points with the given weights, coordinates and places, in that order in the file."""
    data, views, accessors = b"", [], []
    for rows, kind in ((WEIGHTS, "VEC4"), (COORDINATES, "VEC2"), (PLACES, "VEC3")):
        packed = b"".join(struct.pack(f"<{len(row)}f", *row) for row in rows)
        accessors.append({"bufferView": len(views), "componentType": 5126, "count": len(rows), "type": kind})
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": len(packed)})
        data += packed
    doc = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(data)}], "bufferViews": views, "accessors": accessors,
           "meshes": [{"primitives": [{"attributes": {"WEIGHTS_0": 0, "TEXCOORD_0": 1, "POSITION": 2}}]}]}
    head = json.dumps(doc).encode()
    head += b" " * (-len(head) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(data)) + struct.pack("<I4s", len(head), b"JSON") + head
                     + struct.pack("<I4s", len(data), b"BIN\0") + data)


def read(path):
    raw = path.read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + length]), raw[28 + length:], raw


class Compact(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "small.glb"
        glb(self.path)

    def test_what_is_read_back_is_what_was_written(self):
        before = self.path.stat().st_size
        compact_glb.compact(self.path)
        doc, binary, raw = read(self.path)
        self.assertLess(len(raw), before)
        self.assertEqual(struct.unpack_from("<I", raw, 8)[0], len(raw))
        self.assertEqual(doc["buffers"][0]["byteLength"], len(binary))
        for index, rows, near in ((0, WEIGHTS, 1 / 255), (1, COORDINATES, 1 / 65535), (2, PLACES, 1e-9)):
            for got, want in zip(glbrig.accessor(doc, binary, index), rows, strict=True):
                for a, b in zip(got, want, strict=True):
                    self.assertAlmostEqual(a, b, delta=near)

    def test_the_bytes_of_the_weights_add_up(self):
        for row in (*WEIGHTS, (0.1, 0.1, 0.1, 0.1)):
            self.assertEqual(sum(compact_glb.byte_weights(row)), 255)
        self.assertEqual(compact_glb.byte_weights((0.0, 0.0, 0.0, 0.0)), b"\0\0\0\0")

    def test_twice_is_once(self):
        compact_glb.compact(self.path)
        once = self.path.read_bytes()
        compact_glb.compact(self.path)
        self.assertEqual(self.path.read_bytes(), once)


if __name__ == "__main__":
    unittest.main()
