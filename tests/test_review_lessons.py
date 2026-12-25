"""Lessons from reviews that the built GLBs can show (.claude/skills/blender-assets, "Is it like the real thing?"): a part that spins in a clip is
keyed closely enough to turn the right way, and no eyelid's lash line is drawn in a swatch that a paint part recolors. Standard library only.

Two keys are read as the short way round between them, as a viewer plays them, so a step of 345 degrees looks like 15 backwards and cannot be caught."""

import json
import math
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PALETTE, ROOT, Skinned  # noqa: E402

WIDEST_STEP = 30.0             # degrees between two keys of a spinning part
SPINS = 300.0                  # degrees turned over a clip, from which a part is spinning and not swinging
FLIP = 150.0                   # degrees: a step near 180 has no sure direction, in any clip
ROUNDING = 0.5                 # degrees
# the swatches the lash lines are drawn in, on animals (GN_) and people (GP_)
LASHES = {"GN": {"tash_black", "fur_grey", "teddy", "rubber"}, "GP": {"shadow", "dark_brown"}}
KNOWN_SPINS = ()               # (file, clip, node) of a live model not yet fixed
KNOWN_LASHES = ()              # ids of live models not yet fixed


def turn(a, b):
    """The turn from quaternion a to b, the short way round, as (axis times angle in degrees)."""
    ax, ay, az, aw = -a[0], -a[1], -a[2], a[3]
    bx, by, bz, bw = b
    x = bw * ax + bx * aw + by * az - bz * ay
    y = bw * ay - bx * az + by * aw + bz * ax
    z = bw * az + bx * ay - by * ax + bz * aw
    w = bw * aw - bx * ax - by * ay - bz * az
    length = math.sqrt(x * x + y * y + z * z)
    if length < 1e-9:
        return (0.0, 0.0, 0.0)
    scale = math.degrees(2 * math.atan2(length, abs(w))) / length * (-1.0 if w < 0 else 1.0)
    return (x * scale, y * scale, z * scale)


def wide_steps(keys):
    """The widest step in degrees of a part that turns round, or 0.0 for one that swings. It turns round when it goes a long way, when it never turns
    back (a part with a symmetry may loop after 90 degrees) or when a step is so wide that its direction is a guess."""
    steps = [turn(a, b) for a, b in zip(keys, keys[1:])]
    sizes = [math.hypot(*s) for s in steps]
    widest = max(sizes, default=0.0)
    net = math.hypot(*(sum(s[i] for s in steps) for i in range(3)))
    one_way = sum(sizes) - net < ROUNDING
    return widest if net >= SPINS or one_way or widest > FLIP else 0.0


def animated(path):
    """(document, binary) of a GLB that has clips, or None, without reading the binary of one that has none."""
    with path.open("rb") as file:
        length = struct.unpack_from("<I", file.read(20), 12)[0]
        if not json.loads(file.read(length)).get("animations"):
            return None
    return glbrig.read(path)


class SpinKeys(unittest.TestCase):
    def test_a_spinning_part_is_keyed_every_30_degrees_or_closer(self):
        for path in sorted((ROOT / "site" / "models").rglob("*.glb")):
            read = animated(path)
            if not read:
                continue
            doc, binary = read
            for clip in doc["animations"]:
                for channel in clip["channels"]:
                    if channel["target"]["path"] != "rotation":
                        continue
                    sampler = clip["samplers"][channel["sampler"]]
                    keys = glbrig.accessor(doc, binary, sampler["output"])
                    if sampler.get("interpolation") == "CUBICSPLINE":
                        keys = keys[1::3]
                    node = doc["nodes"][channel["target"]["node"]].get("name")
                    if (path.name, clip["name"], node) not in KNOWN_SPINS:
                        with self.subTest(path.name, clip=clip["name"], node=node):
                            self.assertLessEqual(wide_steps(keys), WIDEST_STEP + ROUNDING)

    def test_it_catches_a_coarse_spin_and_leaves_a_swing(self):
        def about_z(degrees):
            return (0.0, 0.0, math.sin(math.radians(degrees) / 2), math.cos(math.radians(degrees) / 2))
        for keys, widest in ((range(0, 361, 90), 90), ((0, 90), 90), ((0, 90, 180), 90), ((0, 180), 180), ((0, 179, 0), 179), ((0, 345), 15)):
            with self.subTest(keys=list(keys)):
                self.assertAlmostEqual(wide_steps([about_z(d) for d in keys]), widest)
        self.assertEqual(wide_steps([about_z(d) for d in (0, 80, 0, -80, 0)]), 0.0)


class LashLines(unittest.TestCase):
    def test_no_paint_part_recolors_a_lash_line(self):
        for asset in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]:
            if not asset.get("eyelids") or asset["id"] in KNOWN_LASHES:
                continue
            path = ROOT / "site" / asset["glb"]
            painted = {PALETTE[part["swatch"]] for part in asset.get("paintable", [])}
            for mesh in range(len(glbrig.read(path)[0]["meshes"])):
                model = Skinned(path, mesh)
                lids = {model.swatches[n] for n, face in enumerate(model.faces) if all(model.lead[i].startswith("eyelid") for i in face)}
                if not lids:
                    continue
                with self.subTest(asset["id"], mesh=mesh):
                    lash = lids & LASHES[asset["id"][:2]]
                    self.assertTrue(lash, "no lash line")
                    self.assertEqual(lash & painted, set())


if __name__ == "__main__":
    unittest.main()
