"""Build the redrawn road and farm vehicles (fresh_vehicles.py, fresh_sedans.py).

Run: python art/scripts/fresh_build.py [id ...]   (headless bpy), writes GLB to out/fresh/ and facts to out/fresh/facts.json.
"""

import importlib
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bpy  # noqa: E402

import common  # noqa: E402
import engines  # noqa: E402
import props_lib  # noqa: E402
import fresh_vehicles  # noqa: E402
import fresh_sedans  # noqa: E402
import fresh_wreck  # noqa: E402

for _m in (common, props_lib, engines, fresh_vehicles, fresh_sedans):
    importlib.reload(_m)

ROOT = _HERE.parents[1]
OUT = ROOT / "out" / "fresh"
MODELS = {**fresh_sedans.MODELS, **fresh_vehicles.MODELS, **fresh_wreck.MODELS}


def build(model, name=None):
    """Build MODELS[model] under `name` (default: the model's own id)."""
    name = name or model
    fresh_vehicles.FACTS[name] = {"tags": {}}
    prop = MODELS[model](name=name)
    fresh_vehicles.cull_buried(prop)
    obj, coll = prop.finish()
    seats = fresh_vehicles.FACTS[name].get("seats", [])
    for seat in seats:                                      # which way each seat faces, degrees about Z from -Y
        props_lib.INTERACTIONS[name]["slots"][seat["name"]]["facing"] = seat["facing"]
    return obj, coll


def main(names=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(out=str(ROOT / "out"), glb=str(OUT), reset=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names or MODELS:
        _, coll = build(name)
        common.export_glb(coll, name)
        reg = props_lib.INTERACTIONS.get(name, {})
        (OUT / f"{name}.interactions.json").write_text(json.dumps(reg, indent=1), encoding="utf-8")
        tris = sum(len(q.vertices) - 2 for o in coll.all_objects if o.type == "MESH" for q in o.data.polygons)
        fresh_vehicles.FACTS[name]["triangles"] = tris
        for o in list(coll.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        print("FACT", name, tris)
    (OUT / "facts.json").write_text(json.dumps(fresh_vehicles.FACTS), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
