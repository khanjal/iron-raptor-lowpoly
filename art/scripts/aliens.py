"""The alien races (GA_*), our own designs: rigged, with looping clips. docs/assets/briefs/aliens.md has the sizes and parts.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/aliens.py", run_name="__main__")
Optional global ALIEN_LIST (keys of MODELS, such as "energy_1"). Writes Assets/Art/Global/Aliens/<id>.fbx with the armature and clips;
the site's GLBs come from tools/build_site_assets.py. Each race is in alien_<race>.py; the rig and clips are in alien_rig.py.
The humanoid aliens (GP_*) are the people's scripts'. The Mimic has its own file.
"""

import importlib
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import alien_shapes
import alien_rig
RACE_FILES = ("alien_energy", "alien_insectoid", "alien_crawler", "alien_synth", "alien_signal", "alien_watcher", "alien_phase")
for _m in (common, alien_shapes, alien_rig):
    importlib.reload(_m)

MODELS = {}
for _name in RACE_FILES:
    MODELS.update(importlib.reload(importlib.import_module(_name)).MODELS)


def export(coll, name):
    out = common.out_dir() / "Assets" / "Art" / "Global" / "Aliens" / f"{name}.fbx"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    # the exporter skips muted tracks (stash_clip mutes them) and samples at the scene's rate, so both are set for the write and put back
    tracks = [t for o in coll.all_objects if o.type == "ARMATURE" and o.animation_data for t in o.animation_data.nla_tracks]
    sc = bpy.context.scene
    saved = sc.render.fps, sc.render.fps_base, [t.mute for t in tracks]
    sc.render.fps, sc.render.fps_base = common.GLB_FPS, 1.0
    for t in tracks:
        t.mute = False
    try:
        bpy.ops.export_scene.fbx(
            filepath=str(out), collection=coll.name, object_types={"MESH", "ARMATURE"},
            use_mesh_modifiers=False, mesh_smooth_type="FACE", axis_forward="-Z", axis_up="Y", global_scale=1.0,
            apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", bake_space_transform=False, add_leaf_bones=False,
            use_armature_deform_only=False, primary_bone_axis="Y", secondary_bone_axis="X",
            bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True, bake_anim_force_startend_keying=True,
            bake_anim_step=1.0, bake_anim_simplify_factor=0.0, path_mode="AUTO", embed_textures=False)
    finally:
        sc.render.fps, sc.render.fps_base = saved[:2]
        for t, mute in zip(tracks, saved[2]):
            t.mute = mute
    common.slim_fbx(out)
    return out


if __name__ == "__main__":
    for key in globals().get("ALIEN_LIST") or list(MODELS):
        mesh, rig, coll = alien_rig.build(MODELS[key])
        common.sync_materials(coll.all_objects)
        print(common.stats(mesh))
        export(coll, mesh.name)
