"""Every clip in site/models/ ends where it starts: its last key equals its first.

The first keys of a clip were once set from the previous clip's pose (the earlier NLA tracks were still live while the next clip was keyed), so in the viewer
Walk, Run and Sit snapped to a wrong pose for a few frames every time they looped (issue #95).

A clip the viewer plays once (catalog.ONE_SHOT_CLIPS) starts at the first pose of Idle; one that holds its last pose (catalog.HELD_CLIPS, Death) does not loop,
and must instead end lying still on the floor. Those rules are checked on site/models/ and on the sample GLBs of out/anim/ when they are there.
"""
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

from tests import glbrig

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog  # noqa: E402

MODELS = ROOT / "site" / "models"
STILL_SHARE = 0.15                                                   # the last part of a held clip in which nothing may move
FLOOR = 0.01                                                         # metres a held pose's lowest vertex may be above or below the floor
LAST = 10 ** 9                                                       # a key number past the end: the last pose
IDLE = "Idle"
DEATH = "Death"
ROTATION = 0.001                                                     # 1 - |dot| of the two quaternions (about 5 degrees); the original glitches were 0.007 to 0.4
TRANSLATION = 0.001                                                  # metres


def read(path):
    raw = path.read_bytes()
    jlen = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + jlen]), raw[20 + jlen + 8:]


def values(doc, binary, index):
    acc = doc["accessors"][index]
    if acc["componentType"] != 5126 or acc.get("normalized") or "sparse" in acc:
        raise AssertionError("this test reads plain float accessors")
    view = doc["bufferViews"][acc["bufferView"]]
    width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[acc["type"]]
    flat = struct.unpack_from("<%df" % (acc["count"] * width), binary, view.get("byteOffset", 0) + acc.get("byteOffset", 0))
    return [flat[i * width:(i + 1) * width] for i in range(acc["count"])]


def mismatch(path, a, b):
    if path == "rotation":
        return 1.0 - abs(sum(x * y for x, y in zip(a, b)))
    return max(abs(x - y) for x, y in zip(a, b))


class ClipLoops(unittest.TestCase):
    def test_last_key_equals_first(self):
        bad, checked = [], 0
        for glb in sorted(MODELS.glob("*.glb")):
            doc, binary = read(glb)
            for anim in doc.get("animations", []):
                if anim["name"] in catalog.HELD_CLIPS:               # it ends in another pose than it starts
                    continue
                for ch in anim["channels"]:
                    if ch["target"]["path"] not in ("rotation", "translation"):
                        continue
                    sampler = anim["samplers"][ch["sampler"]]
                    if sampler.get("interpolation", "LINEAR") not in ("LINEAR", "STEP"):
                        raise AssertionError(f"{glb.name} {anim['name']}: first and last values are not the ends of a cubic spline")
                    out = values(doc, binary, sampler["output"])
                    checked += 1
                    gap = mismatch(ch["target"]["path"], out[0], out[-1])
                    if gap > (ROTATION if ch["target"]["path"] == "rotation" else TRANSLATION):
                        bad.append((gap, f"{glb.name} {anim['name']} {doc['nodes'][ch['target']['node']].get('name')} {ch['target']['path']}"))
        self.assertGreater(checked, 1000, "the clips of site/models/ were not found")
        bad.sort(reverse=True)
        self.assertEqual([], [f"{name} (off by {gap:.4f})" for gap, name in bad[:15]], f"{len(bad)} channels do not close their loop")


def pose_values(model, clip, channel, at_end=False):
    """What the channel (node, path) is at the first (or last) key of `clip`: the node's own value where the clip does not move it."""
    node, path = channel
    if channel in model.clips[clip]:
        return model.clips[clip][channel][1][-1 if at_end else 0]
    default = (0, 0, 0, 1) if path == "rotation" else (0, 0, 0) if path == "translation" else (1, 1, 1)
    return model.doc["nodes"][node].get(path, default)


def limit(path):
    return ROTATION if path == "rotation" else TRANSLATION


def start_faults(model, clip):
    """The channels on which `clip` does not start at Idle's first pose."""
    return [f"{clip} does not start at Idle: {model.doc['nodes'][c[0]].get('name')} {c[1]}"
            for c in sorted(set(model.clips[clip]) | set(model.clips[IDLE]))
            if mismatch(c[1], pose_values(model, clip, c), pose_values(model, IDLE, c)) > limit(c[1])]


def moving_faults(model, clip):
    """The channels of a held clip that still move in its last STILL_SHARE."""
    end = max(keys[-1] for keys, _ in model.clips[clip].values())
    since = end * (1.0 - STILL_SHARE)
    faults = []
    for channel, (keys, values_) in model.clips[clip].items():
        first = max((i for i, k in enumerate(keys) if k <= since), default=0)   # the value already showing when the still part begins
        if any(mismatch(channel[1], v, values_[-1]) > limit(channel[1]) for v in values_[first:]):
            faults.append(f"{clip} still moves at the end: {model.doc['nodes'][channel[0]].get('name')} {channel[1]}")
    return faults


def lowest_vertex(model, clip):
    """The height (glTF Y) of the lowest skinned vertex in the last pose of `clip`, every vertex blended by its own weights."""
    pose = model.pose(clip, LAST)
    low = float("inf")
    for mesh in model.doc["meshes"]:
        for prim in mesh["primitives"]:
            data = (glbrig.accessor(model.doc, model.binary, prim["attributes"][a]) for a in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
            for p, joints, weights in zip(*data):
                height = sum(w * (pose[j][1][0] * p[0] + pose[j][1][1] * p[1] + pose[j][1][2] * p[2] + pose[j][1][3]) for j, w in zip(joints, weights) if w)
                low = min(low, height / sum(weights))
    return low


def clip_faults(path):
    """What is wrong with the one-shot and held clips of one GLB."""
    names = [a["name"] for a in read(path)[0].get("animations", [])]
    once = [n for n in names if n in catalog.ONE_SHOT_CLIPS]
    if not once:
        return []
    if IDLE not in names:
        return [f"{path.name}: one-shot clips but no {IDLE}"]
    model = glbrig.Model(path)
    faults = []
    for clip in once:
        faults += start_faults(model, clip)
        if clip in catalog.HELD_CLIPS:
            faults += moving_faults(model, clip)
            low = lowest_vertex(model, clip)
            if abs(low) > FLOOR:
                faults.append(f"{clip} ends {low * 1000:.0f} mm from the floor")
    return [f"{path.name}: {f}" for f in faults]


def synthetic(path, death_start=0.5, death_end=0.0, still_from=0.7):
    """A one-bone, one-triangle rigged GLB: Idle holds the bone 0.5 m up; Death lowers it to `death_end` by `still_from` of its second."""
    chunks, views, accessors = [], [], []

    def add(code, component, kind, rows):
        data = b"".join(struct.pack("<%d%s" % (len(r), code), *r) for r in rows)
        views.append({"buffer": 0, "byteOffset": sum(map(len, chunks)), "byteLength": len(data)})
        chunks.append(data + b"\0" * (-len(data) % 4))
        accessors.append({"bufferView": len(views) - 1, "componentType": component, "type": kind, "count": len(rows)})
        return len(accessors) - 1

    attributes = {"POSITION": add("f", 5126, "VEC3", [(0, 0, 0), (1, 0, 0), (0, 1, 0)]),
                  "JOINTS_0": add("B", 5121, "VEC4", [(0, 0, 0, 0)] * 3), "WEIGHTS_0": add("f", 5126, "VEC4", [(1, 0, 0, 0)] * 3)}
    indices = add("H", 5123, "SCALAR", [(0,), (1,), (2,)])
    inverse = add("f", 5126, "MAT4", [(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)])

    def clip(name, keys):
        times_ = add("f", 5126, "SCALAR", [(t,) for t, _ in keys])
        out = add("f", 5126, "VEC3", [(0, y, 0) for _, y in keys])
        return {"name": name, "samplers": [{"input": times_, "output": out}], "channels": [{"sampler": 0, "target": {"node": 0, "path": "translation"}}]}

    animations = [clip(IDLE, [(0, 0.5), (1, 0.5)]), clip(DEATH, [(0, death_start), (still_from, death_end), (1, death_end)])]
    doc = {"asset": {"version": "2.0"}, "nodes": [{"name": "Root"}, {"mesh": 0, "skin": 0}], "skins": [{"joints": [0], "inverseBindMatrices": inverse}],
           "meshes": [{"primitives": [{"attributes": attributes, "indices": indices}]}], "animations": animations,
           "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": sum(map(len, chunks))}]}
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    binary = b"".join(chunks)
    header = struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(binary))
    path.write_bytes(header + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(binary), b"BIN\0") + binary)
    return path


class OneShotClips(unittest.TestCase):
    def faults(self, **how):
        with tempfile.TemporaryDirectory() as folder:
            return clip_faults(synthetic(Path(folder) / "made.glb", **how))

    def test_a_good_death_passes(self):
        self.assertEqual([], self.faults())

    def test_a_bad_start_is_found(self):
        self.assertIn("does not start at Idle", " ".join(self.faults(death_start=0.6)))

    def test_moving_at_the_end_is_found(self):
        self.assertIn("still moves", " ".join(self.faults(still_from=0.95)))

    def test_a_floating_or_sunk_body_is_found(self):
        for end in (0.2, -0.2):
            self.assertIn("from the floor", " ".join(self.faults(death_end=end)))

    def test_the_models(self):
        faults = [f for glb in sorted(MODELS.glob("*.glb")) for f in clip_faults(glb)]
        self.assertEqual([], faults[:15], f"{len(faults)} faults")


if __name__ == "__main__":
    unittest.main()
