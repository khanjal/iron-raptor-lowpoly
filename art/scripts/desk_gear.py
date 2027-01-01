"""Things that stand on a desk (docs/assets/briefs/desk-gear.md): keyboards, mice, mats, speakers, headphones, microphones, lamps, camera lights,
a fan, gaming gear, cups and stationery. The models are drawn in desk_input.py, desk_sound.py, desk_light.py, desk_stream.py and desk_paper.py.

Run through tools/build_site_assets.py, group "desk_gear". Origin on the desk at the middle of the footprint (a cup's axis for cups); the user sits at -Y.
"""

import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import desk_kit
import desk_input
import desk_sound
import desk_light
import desk_stream
import desk_paper
for _module in (desk_kit, desk_input, desk_sound, desk_light, desk_stream, desk_paper):        # desk_kit first: reloading it empties the registry
    importlib.reload(_module)


if __name__ == "__main__":
    lib.run(desk_kit.PIECES, "DeskGear")
