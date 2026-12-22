"""Build the roadside models (road_*.py) headless and report their faults.

Run: python art/scripts/road_build.py [id ...]; writes GLB and interactions JSON to out/road/glb/.
"""

import importlib
import json
import os
import shutil
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(ROOT))

import bpy  # noqa: E402

import common  # noqa: E402
import props_lib  # noqa: E402

OUT = ROOT / "out" / "road" / "glb"
NAMES = ("road_fuel", "road_shop", "road_vend", "road_street", "road_outside", "road_diner", "road_display", "road_counter", "road_tableware", "road_signs", "road_highway", "road_garage", "road_tires", "road_kitchen", "road_trucks",
         "road_trailers", "road_trucks2", "road_trucks3")
# triangle ceilings from the brief
BUDGET = {"RS_FuelPump_01": 3500, "RS_FuelPump_03": 3500, "RS_PhoneBooth_01": 3500, "RS_Booth_01": 1400, "RS_DinerStool_01": 1400,
          "RS_PieCase_01": 900, "RS_MilkshakeMixer_01": 2100, "RS_Billboard_01": 3000}


def modules():
    """The road_*.py model modules that exist and import; a broken one is reported and left out, so the others still build."""
    found = []
    for name in NAMES:
        if (_HERE / f"{name}.py").exists():
            try:
                found.append(importlib.import_module(name))
            except (ImportError, AttributeError, SyntaxError, NameError) as error:
                print(f"SKIPPED {name}: {error}")
    return found


def collect():
    models, coupled = {}, {}
    for module in modules():
        models.update(module.MODELS)
        coupled.update(getattr(module, "COUPLED", {}))
    return models, coupled


def export(name, build):
    """Build one model and write its GLB and interactions; returns its triangle count and size."""
    prop = build()
    _, coll = prop.finish()
    common.export_glb(coll, name)
    reg = props_lib.INTERACTIONS.get(name, {})
    reg.setdefault("parts", {})
    (OUT / f"{name}.interactions.json").write_text(json.dumps(reg, indent=1), encoding="utf-8")
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    size = [round(max(c[i] for c in corners) - min(c[i] for c in corners), 2) for i in range(3)]
    tris = sum(len(q.vertices) - 2 for o in meshes for q in o.data.polygons)
    for o in coll.all_objects[:]:
        bpy.data.objects.remove(o, do_unlink=True)
    return tris, size


def _carried_steps(parts, meshes, spec, role, riders):
    """The steps of its travel at which `role`, moved with the parts riding on it, goes through something."""
    from tests import test_outdoor_doors as doors
    from tests.test_street_joints import STEPS, crosses, low_x, prepared, surroundings
    still = sorted((t for t in map(prepared, surroundings(meshes, spec, role, riders)) if t), key=low_x)
    lows = [low_x(t) for t in still]
    steps = []
    for s in STEPS:
        moved = parts[role] + [t for r in riders for t in doors.posed(parts[r], spec[r], s)]
        if crosses(doors.posed(moved, spec[role], s), still, lows, spec[role]):
            steps.append(s)
    return steps


def moving_faults(name, coupled):
    """Moving parts that go through something; coupled parts (rider on carrier) are moved together."""
    from tests import test_outdoor_doors as doors
    from tests.test_street_joints import crossings, riding, surroundings
    doors.MODELS = OUT
    parts, body, spec = doors.load(name)
    meshes = {"": body, **parts}
    carried = {rider: carrier for carrier, rider in coupled}
    out = []
    for role in parts:
        if role in carried:
            continue
        riders = [r for r, c in carried.items() if c == role]
        if riders:
            steps = _carried_steps(parts, meshes, spec, role, riders)
        else:
            steps = crossings(riding(meshes, spec, role, ()), surroundings(meshes, spec, role), spec[role])
        if steps:
            out.append(f"{role} crosses at {[round(s, 2) for s in steps[:4]]} of its travel")
    return out


def _where(fault, solids):
    """A fault about "solid n" with that solid's box (glTF axes) added."""
    words = fault.split()
    if words[0] != "solid" or not words[1].isdigit():
        return fault
    corners = [c for tri in solids[int(words[1])] for c in tri]
    box = [[round(pick(c[i] for c in corners), 3) for i in range(3)] for pick in (min, max)]
    return f"{fault} {box}"


def faults(name, coupled):
    """Every fault of the exported GLB, in words."""
    from tests import glbflicker, test_nature as nature
    from tests.test_street_joints import loose
    path = OUT / f"{name}.glb"
    tris, colours = nature.coloured(path)
    # same-colored faces in one plane look alike whichever wins, so only glbflicker's differing colors count
    out = [f for f in nature.faults(tris, (None, None, None), False, False, colours) if "coplanar" not in f]
    out = [_where(f, nature.solids(nature.welded(tris))) for f in out]
    upright = [tuple((x, -z, y) for x, y, z in tri) for tri in tris]
    out += [f"nothing holds the shell at {box[0]}" for box in loose(upright, True)]
    flick = glbflicker.flicker(list(zip(colours, tris)))
    if flick:
        out.append(f"flicker {len(flick)}: {flick[:4]}")
    return out + moving_faults(name, coupled.get(name, ()))


def main(names):
    models, coupled = collect()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    work = ROOT / "out" / "road" / "work" / str(os.getpid())         # its own palette file: builds run side by side
    common.configure(out=str(work), glb=str(OUT), reset=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names or models:
        tris, size = export(name, models[name])
        found = faults(name, coupled)
        ceiling = BUDGET.get(name)
        if ceiling and tris > ceiling:
            found.append(f"{tris} triangles, over {ceiling}")
        print(f"MODEL {name}: {tris} tris, size {size}, {len(found)} faults")
        for fault in found:
            print("   -", fault[:300])
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main(sys.argv[1:])
