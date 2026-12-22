"""The mobile homes, each a plan and a style of mobile_building.MobileHome (docs/assets/briefs/trailer-park.md). Run through
tools/build_site_assets.py, group "mobile_homes".

The plan's x and y are wall centre lines, the front is -Y. Every home has a plan module of its own (mobile_single1.py and so on).
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import houses
import props_lib
import mobile_plan
import mobile_fittings
import mobile_ground
import mobile_walls
import mobile_building
import mobile_single1
import mobile_single2
import mobile_single3
import mobile_double1

# houses reloads everything a house is built from
for _m in (houses, mobile_plan, mobile_fittings, mobile_ground, mobile_walls, mobile_building, mobile_single1, mobile_single2, mobile_single3,
           mobile_double1):
    importlib.reload(_m)

HOMES = {m.NAME: (m.PLAN, m.STYLE) for m in (mobile_single1, mobile_single2, mobile_single3, mobile_double1)}


def build(name=mobile_single1.NAME):
    return mobile_building.MobileHome(name, *HOMES[name])


if __name__ == "__main__":
    for _name in HOMES:
        if common.wanted(_name):
            obj, coll = build(_name).finish()
            common.export_fbx(coll, f"Assets/Art/Global/Buildings/House/{_name}.fbx")
    props_lib.write_interactions()
    print("mobile homes done")
