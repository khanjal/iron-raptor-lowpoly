"""The houses, each a plan and a style of house_building.House (docs/assets/briefs/small-buildings.md). Run through tools/build_site_assets.py,
group "houses".

The plan's x and y are wall centre lines, the front is -Y. Every house has a plan module of its own (house_cape.py, house_ranch.py and so
on).
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import shapes
import big_parts
import big_facade
import big_outline
import big_stairs
import big_lifts
import big_portico
import big_building
import house_parts
import house_roof
import house_trim
import house_caps
import house_porch
import house_building
import house_plan
import house_cape
import house_ranch
import house_bungalow
import house_colonial
import house_foursquare
import house_rowhouse

for _m in (common, props_lib, shapes, big_parts, big_facade, big_outline, big_stairs, big_lifts, big_portico, big_building, house_parts, house_roof,
           house_trim, house_caps, house_porch,
           house_building, house_plan, house_cape, house_ranch, house_bungalow, house_colonial, house_foursquare, house_rowhouse):
    importlib.reload(_m)

CAPE = house_cape.NAME
HOUSES = {m.NAME: (m.PLAN, m.STYLE) for m in (house_cape, house_ranch, house_bungalow, house_colonial, house_foursquare, house_rowhouse)}


def build(name=CAPE):
    return house_building.House(name, *HOUSES[name])


if __name__ == "__main__":
    for _name in HOUSES:
        if common.wanted(_name):
            obj, coll = build(_name).finish()
            common.export_fbx(coll, f"Assets/Art/Global/Buildings/House/{_name}.fbx")
    props_lib.write_interactions()
    print("houses done")
