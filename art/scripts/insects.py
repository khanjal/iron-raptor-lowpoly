"""Insects and arachnids for the low-poly browser.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/insects.py", run_name="__main__")
Optional global INSECT_LIST (names or groups, see CRITTERS). Writes Assets/Art/Global/Animals/Insects/GN_<Name>_01.fbx; with formats="fbx,glb" also GLB.

Sizes are real (a worker ant is 14 mm, a butterfly 81 mm across): an engine can scale them up for gameplay. Each model is designed in millimetres and
scaled to its size. These are static resting poses (no rig); insect_anim.py rigs them and keys their clips. Importing this module registers every model:
the builders are in insects_beetles.py, insects_flyers.py, insects_crawlers.py and arachnids.py, the shapes and the registry in insect_shapes.py.
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import insect_shapes
import insects_beetles
import insects_flyers
import insects_crawlers
import arachnids
for _m in (common, props_lib, insect_shapes, insects_beetles, insects_flyers, insects_crawlers, arachnids):
    importlib.reload(_m)

CRITTERS = insect_shapes.CRITTERS
STATE = insect_shapes.STATE


def run():
    names = globals().get("INSECT_LIST")
    chosen = [k for k, (_, g) in CRITTERS.items() if not names or k in names or g in names]
    x = 0.0
    for key in chosen:
        fn, _ = CRITTERS[key]
        prop = fn()
        obj, coll = prop.finish()
        common.export_fbx(coll, f"Assets/Art/Global/Animals/Insects/{prop.name}.fbx")
        obj.location = (x, 0, 0)
        x += max(0.02, obj.dimensions.x + 0.01)
    print("insects done", len(chosen))


if __name__ == "__main__":
    run()
