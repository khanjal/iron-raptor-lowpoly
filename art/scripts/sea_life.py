"""Build the sea animals as skinned, animated models (Swim and Idle). Run in Blender:
import runpy; runpy.run_path(r"<repo>/art/scripts/sea_life.py", run_name="__main__")
Optional global SEA_LIST (keys of CREATURES). Sizes and details are in docs/assets/briefs/sea-life.md.
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import sea_shapes
import sea_rig
import sea_fish
import sea_sharks
import sea_mammals
import sea_turtle

for _m in (common, sea_shapes, sea_rig, sea_fish, sea_sharks, sea_mammals, sea_turtle):
    importlib.reload(_m)

key_clips = sea_rig.key_clips
CREATURES = {                        # key -> (builder(id) -> Sea, id)
    "perch": (sea_fish.perch, "GN_Perch_01"),
    "great_white": (sea_sharks.great_white, "GN_GreatWhiteShark_01"),
    "dolphin": (sea_mammals.dolphin, "GN_Dolphin_01"),
    "turtle": (sea_turtle.green_turtle, "GN_SeaTurtle_01"),
}


def build_rigged(key):
    """Build sea animal `key` as one skinned mesh with its armature, in a collection of its own. Returns (mesh, rig, coll, clips),
    clips being the (name, pose, frames, fps) to key."""
    builder, ident = CREATURES[key]
    sea = builder(ident)
    mesh, rig, coll = sea_rig.finish(sea)
    return mesh, rig, coll, sea.clips


def run(names=None):
    x = 0.0
    for key in [k for k in CREATURES if not names or k in names]:
        _, rig, _, clips = build_rigged(key)
        key_clips(rig, clips)
        rig.location.x = x
        x += 3.0
        print(key, [c[0] for c in clips])


if __name__ == "__main__":
    run(globals().get("SEA_LIST"))
