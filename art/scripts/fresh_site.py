"""Build the road vehicles: run by tools/build_site_assets.py, which sets where the GLBs go (catalog.BUILD "cars_fresh"), and by build_all.py (FBX).

This script owns these ids: the old car, pickup and tractor builders no longer make them (cars.REDRAWN, vehicles.VEHICLES)."""

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

sys.path.insert(0, str(_HERE.parents[1] / "tools"))

import bpy  # noqa: E402

import catalog  # noqa: E402
import common  # noqa: E402
import fresh_build  # noqa: E402
import props_lib  # noqa: E402

# the FBX folder of each model under Assets/Art/Global/Vehicles/ (where cars.py put the one it replaces)
FOLDERS = {"GV_Pickup_01": "Pickup/", "GV_Ambulance_White_01": "Ambulance/", "GV_Van_01": "Van/", "GV_Motorcycle_01": "Motorcycle/", "GV_Tractor_01": "Tractor/",
           "GV_Sedan_01": "Sedan/", "GV_Sedan_Damaged_01": "Sedan/", "GV_Taxi_Yellow_01": "Taxi/", "GV_Police_Sheriff_01": "Police/"}
ALSO = ("GV_Pickup_01", "GV_Tractor_01")         # also ids of vehicles.py's first pickup and tractor, which these replace under the same file names


def export(model, name, folder):
    """Build MODELS[model] as `name` and export it, then remove it (a second build under another name must not meet the first)."""
    _, coll = fresh_build.build(model, name)
    common.export_fbx(coll, f"Assets/Art/Global/Vehicles/{folder}{name}.fbx")
    for o in coll.all_objects[:]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(coll)


for _model in fresh_build.MODELS:
    export(_model, catalog.ALIASES.get(_model, _model), FOLDERS[_model])      # the generator's name; tools/rename_glb.py gives it the browser's id
for _model in ALSO:
    export(_model, _model, "")
props_lib.write_interactions()
print("fresh vehicles done", len(fresh_build.MODELS))
