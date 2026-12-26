"""Every piece of a Nordic's clothing is in a paint part (the glowing lines and the Healer's instrument are the accents that stay as they are)."""

import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peoplerig import PALETTE, PEOPLE, ROOT, Skinned  # noqa: E402

NORDICS = tuple(f"GP_Nordic_0{n}" for n in range(1, 10))
ASSETS = {a["id"]: a for a in PEOPLE}
ACCENTS = {"GP_Nordic_09": {"metal_dark"}}          # the instrument at the Healer's wrist
HEAD = ("Head", "Eye", "eye")                       # the face's own colours, and the bones of the lids


def boxed(asset):
    """The swatches the colour boxes paint: each part's own, and those that go with it."""
    return {PALETTE[i] for p in asset.get("paintable", []) for i in (p["swatch"], *p.get("with", ()))}


class NordicPaints(unittest.TestCase):
    def test_every_piece_of_clothing_is_in_a_part(self):
        for person in NORDICS:
            with self.subTest(person):
                model = Skinned(ROOT / "site" / ASSETS[person]["glb"], 0)
                parted = boxed(ASSETS[person])
                worn = Counter(swatch for face, swatch in zip(model.faces, model.swatches) if not model.lead[face[0]].startswith(HEAD)
                               and not swatch.startswith(("skin", "glow_")))
                self.assertEqual({s: n for s, n in worn.items() if s not in parted | ACCENTS.get(person, set())}, {})


if __name__ == "__main__":
    unittest.main()
