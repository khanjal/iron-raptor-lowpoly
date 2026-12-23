"""Things that drift past a ship's windows: telescopes, probes, a station, a rover, junk, rocks and a few oddities.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/space_set.py", run_name="__main__")
Exports Assets/Art/Global/Space/SP_*.fbx. Built at real size in meters (docs/assets/briefs/space-set.md gives the factor a game shows each at);
the origin is at the center, Z up, the front is -Y. Panels, dishes and lids are parts of their own; lamps are meshes listed under `surfaces`.
"""

import importlib
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import common
import props_lib
import space_craft as craft
import space_folk as folk
import space_junk as junk
for _m in (common, props_lib, craft, folk, junk):
    importlib.reload(_m)

# id, builder, the direction its best view looks from (towards the model: x, y, z)
MODELS = (
    ("SP_Telescope_Hubble_01", craft.hubble, (1.0, -0.75, 0.3)),
    ("SP_Telescope_Webb_01", craft.webb, (0.4, -1.0, 0.16)),
    ("SP_Probe_Voyager_01", craft.voyager, (0.45, 1.0, 0.2)),
    ("SP_Satellite_Sputnik_01", craft.sputnik, (1.0, -0.35, 0.25)),
    ("SP_Station_01", craft.station, (0.25, -0.4, 1.0)),
    ("SP_Rover_01", craft.rover, (1.0, -0.7, 0.25)),
    ("SP_Satellite_01", craft.satellite, (0.3, -0.8, 0.7)),
    ("SP_Rock_01", junk.rock_1, (0.3, -1.0, 0.3)),
    ("SP_Rock_02", junk.rock_2, (0.3, -1.0, 0.3)),
    ("SP_Rock_03", junk.rock_3, (0.1, -1.0, 0.2)),
    ("SP_RockCluster_01", junk.rock_cluster, (0.1, -1.0, 0.1)),
    ("SP_Junk_Panel_01", junk.junk_panel, (0.2, -1.0, 0.45)),
    ("SP_Junk_Bolt_01", junk.junk_bolt, (0.4, -1.0, 0.35)),
    ("SP_Junk_Tank_01", junk.junk_tank, (0.3, -1.0, 0.25)),
    ("SP_RocketStage_01", junk.rocket_stage, (0.2, -1.0, 0.35)),
    ("SP_Glove_01", junk.glove, (0.55, -1.0, 0.25)),
    ("SP_Astronaut_01", folk.astronaut, (0.35, -1.0, 0.1)),
    ("SP_CarAstronaut_01", folk.car_astronaut, (-1.0, -0.55, 0.5)),
    ("SP_CowBubble_01", folk.cow_bubble, (1.0, -0.35, 0.15)),
    ("SP_Comet_01", junk.comet, (0.0, -1.0, 0.1)),
    ("SP_Duck_01", junk.duck, (1.0, -0.6, 0.25)),
)


def run():
    for mid, build, _ in MODELS:
        if common.wanted(mid):
            obj, coll = build(mid)
            print(common.stats(obj))
            common.export_fbx(coll, f"Assets/Art/Global/Space/{mid}.fbx", sockets=False)
    props_lib.write_interactions()
    print("space set done")


if __name__ == "__main__":
    run()
