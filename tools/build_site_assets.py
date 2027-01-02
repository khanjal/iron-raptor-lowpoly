"""Build the models of the asset browser's first slice (run inside Blender, through the Blender MCP).

    import runpy
    runpy.run_path(r"<repo>/tools/build_site_assets.py", init_globals={"GROUPS": ["cars"]}, run_name="__main__")

GROUPS names entries of tools/catalog.py BUILD (ONLY=["cow"] limits an animals or people group to those keys, a static group to those generator names) (default: all, but each group is its own call in practice: a group takes from a few seconds to a
minute and the MCP gives up on a long call). For every group it runs the art script with the group's settings, writes a GLB for each wanted model
into site/models/ and a small JSON of facts about it into out/meta/ (tools/make_manifest.py turns those into site/manifest.json), then removes
what it built.

The Blender file may be shared with other work, so a build never touches what it did not make: the static groups are built with a name prefix
(common.configure(prefix=...)) that no other collection, object or mesh has, and deleted again by that prefix; the rigged groups (animals, people, insects, aliens, hands)
are built under their own names, which nothing else in the file uses, and only those collections are removed. The scene's fps and frame range, the
selection and the active object are put back.

Without Blender's window, with its Python module (bpy): python tools/build_site_assets.py --groups bld_shed,farm_bucket, or --groups people --only farmer (--only drops
every asked group that holds none of its names). --search-lie searches again the recipes of art/data/lie_recipes.json. PART=2/4 in the environment takes every fourth group from the second, of all groups without --groups. An unknown group, or an --only name in none of the groups, ends with 2, or through the MCP raises.
"""

import argparse
import importlib
import os
import runpy
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import common
import catalog
import rename_glb
importlib.reload(common)
importlib.reload(catalog)

SCRIPTS = ROOT / "art" / "scripts"
PREFIX = "lpa:"
MODELS = ROOT / "site" / "models"
ONLY = globals().get("ONLY")                                              # people / animals: build just these keys of the group


def purge_prefix(prefix):
    """Delete the collections, objects and meshes whose names start with prefix (what a static build made)."""
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]:
        bpy.data.objects.remove(o, do_unlink=True)
    for c in [c for c in bpy.data.collections if c.name.startswith(prefix)]:
        bpy.data.collections.remove(c)
    for m in [m for m in bpy.data.meshes if m.name.startswith(prefix) and m.users == 0]:
        bpy.data.meshes.remove(m)


def purge_collection(coll):
    """Delete one collection with its objects and their data (the rigged builds)."""
    rigs = [o for o in coll.all_objects if o.type == "ARMATURE"]
    for r in rigs:
        common.clear_clips(r)
    datas = [o.data for o in coll.all_objects if o.data is not None]
    # the loop removes from the live collection, so it iterates a copy
    for o in list(coll.all_objects):  # NOSONAR
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(coll)
    for d in datas:
        if d.users == 0:
            (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.armatures).remove(d)


class SceneGuard:
    """Put back what a clip script changes in the shared scene: fps, frame range, current frame, the active object and the selection."""

    def __enter__(self):
        sc = bpy.context.scene
        self.s = (sc.render.fps, sc.render.fps_base, sc.frame_start, sc.frame_end, sc.frame_current)
        self.active = bpy.context.view_layer.objects.active
        self.sel = [o for o in bpy.context.view_layer.objects if o.select_get()]
        return self

    def __exit__(self, *exc):
        if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        sc = bpy.context.scene
        sc.render.fps, sc.render.fps_base, sc.frame_start, sc.frame_end = self.s[:4]
        sc.frame_set(self.s[4])
        bpy.ops.object.select_all(action="DESELECT")
        for o in self.sel:
            if o.name in bpy.data.objects:
                o.select_set(True)
        if self.active is not None and self.active.name in bpy.data.objects:
            bpy.context.view_layer.objects.active = self.active


def build_static(g):
    """A group of static (or part-carrying) props: run the art script, which hands every finished model to common.export_fbx, which writes the GLB."""
    ids = [i for i in g["ids"] if not ONLY or i in ONLY]
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only=set(ids), prefix=PREFIX)
    try:
        runpy.run_path(str(SCRIPTS / g["script"]), init_globals=dict(g.get("globals", {})), run_name="__main__")
    finally:
        purge_prefix(PREFIX)
        common.configure(reset=True)
    return ids


def stand(rig):
    """Leave a keyed person standing, as Idle begins: the manifest's size is measured from the pose the rig is left in."""
    import gp_clips
    gp_clips.reset(rig)
    gp_clips.CLIPS["Idle"][0](rig, 0.0)


def people_clips(g, key):
    """The clips of one person: the group's, and lying down, sleeping and getting up for those who have a bed's clips."""
    return g["clips"] + (g.get("sleep_clips", []) if key in g.get("sleepers", ()) else [])


def build_people(g):
    import fresh_people
    import gp_clips
    import grey_cast
    import kit_people
    import nordic_body
    import nordic_hair
    import nordic_people
    import nordic_wear
    import reptilian_body
    import reptilian_shapes
    import shadow_variations
    for module in (gp_clips, fresh_people, grey_cast, nordic_body, nordic_hair, nordic_wear, nordic_people, reptilian_body, reptilian_shapes,
                   shadow_variations):
        importlib.reload(module)
    done = []
    for key, pid in g["people"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={pid})
        with SceneGuard():
            coll = common.fresh_collection(pid)
            if key in fresh_people.CAST:
                rig = fresh_people.assemble(key, coll)[1]
            elif key in grey_cast.CAST:
                rig = grey_cast.assemble(key, coll)[1]
            elif key in nordic_body.CAST:
                rig = nordic_body.assemble(key, coll)[1]
            elif key in shadow_variations.CAST:
                rig = shadow_variations.assemble(key, coll)[1]
            elif key in nordic_people.CAST:
                rig = nordic_people.assemble(key, coll)[1]
            else:
                rig = kit_people.build_into(key, coll)
            rig.location = (0, 0, 0)
            for clip in people_clips(g, key):
                pose, frames = {**gp_clips.CLIPS, **gp_clips.SLEEP}[clip]
                fresh_people.key_clip(rig, clip, pose, frames)
            stand(rig)
            common.export_glb(coll, pid)
            purge_collection(coll)
        common.configure(reset=True)
        done.append(pid)
    return done


def build_closets(g):
    """The bodies that carry a whole closet (kit_closet.py), and the list of their garments beside the manifest."""
    import fresh_people
    import gp_clips
    import kit_closet
    import kit_closet_list
    import kit_pieces
    first = [f"kit_wardrobe_{name}" for name in ("bottoms", "tops", "outerwear", "footwear", "shirts")]          # the others take functions from these
    pieces = [*first, *sorted(name for name in sys.modules if name.startswith("kit_wardrobe_") and name not in first)]
    for module in (gp_clips, fresh_people, kit_pieces, *(sys.modules[name] for name in pieces), kit_closet_list, kit_closet):
        importlib.reload(module)
    done = []
    for key, pid in g["closet"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={pid})
        with SceneGuard():
            coll = common.fresh_collection(pid)
            stand(kit_closet.build_into(key, coll, g["clips"]))
            common.export_glb(coll, pid)
            purge_collection(coll)
        common.configure(reset=True)
        done.append(pid)
    kit_closet.write_listing()
    return done


def build_robots(g):
    """The office robots (office_robots.py): rigid parts on the people's skeleton, with the people's clips."""
    import gp_clips
    import office_robots
    for module in (gp_clips, office_robots):
        importlib.reload(module)
    done = []
    for key, pid in g["robots"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={pid})
        with SceneGuard():
            coll = common.fresh_collection(pid)
            stand(office_robots.build_into(key, coll, g["clips"]))
            common.export_glb(coll, pid)
            purge_collection(coll)
        common.configure(reset=True)
        done.append(pid)
    return done


def run_animal(g, key):
    """Build one animal or bird with its art script; returns (the script's namespace, the clips to add)."""
    import species_pets
    if g.get("birds"):
        ns = runpy.run_path(str(SCRIPTS / "gn_birds.py"), init_globals={"SPECIES_LIST": [key]}, run_name="__main__")
        return ns, g.get("bird_clips", {}).get(key, [])            # a bird has no walk yet; the tom turkey has his Display
    ns = runpy.run_path(str(SCRIPTS / "gn_animals.py"), init_globals={"SPECIES_LIST": [key], "STYLES_LIST": ["faceted"]}, run_name="__main__")
    return ns, g["clips"] + (g.get("dog_clips", []) if key in species_pets.DOGS else [])


def add_clip(rig, anim_prefix, clip, key, report):
    """Run the clip's script on the rig and stash its action under the clip's name."""
    import quadruped_rig
    import species_pets
    import species_small
    import clips_hen
    if key in clips_hen.CLIPS:                                        # the hen's own clips (clips_hen.py), keyed by clip_kit
        clips_hen.key(key, rig, clip)
        return
    init = {"RIG_NAME": rig.name, "ANIM_PREFIX": anim_prefix, "EXPORT": False, "KEEP": True, "REPORT": report, "TAIL_MOTION": "cat" if key in species_pets.CATS else ""}
    if clip == "Idle":
        runpy.run_path(str(SCRIPTS / "quadruped_idle.py"), init_globals=init, run_name="__main__")
        fps = 24
    elif clip == "Display":                                         # the tom turkey's tail fan (turkey_display.py: 24 fps, it starts and ends folded)
        runpy.run_path(str(SCRIPTS / "turkey_display.py"), init_globals={"RIG_NAME": rig.name}, run_name="__main__")
        fps = 24
    else:
        init["GAIT"] = clip.lower()
        init.update(species_small.GAIT.get(key, {}))
        if clip == "Walk" and key in species_pets.DOGS:
            init["SHOULDER_SLIDE"] = 0.45                          # as gn_animal_clips.py does for the dogs
        runpy.run_path(str(SCRIPTS / "quadruped_walk.py"), init_globals=init, run_name="__main__")
        fps = report[f"{anim_prefix}@{clip.lower()}"]["fps"]
    if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    common.stash_clip(rig, rig.animation_data.action, clip, fps=fps)
    quadruped_rig.rest_pose(rig)


def build_animals(g):
    done = []
    for key, aid in g["animals"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={aid})
        with SceneGuard():
            report = {}
            ns, clips = run_animal(g, key)
            rig, coll = ns["rig"], ns["coll"]
            rig.location = (0, 0, 0)
            prefix = rig.name[:-len("_Rig")]                                  # GN_Cow_faceted
            anim_prefix = prefix[len("GN_"):]                                  # Cow_faceted
            for clip in clips:
                add_clip(rig, anim_prefix, clip, key, report)
            import clips_wild
            clips_wild.add(key, rig)                                          # the bear's and the deer's own clips
            import clips_farm
            clips_farm.add(key, rig)                                          # the farm animals' own clips
            import clips_dog_rest
            clips_dog_rest.add(key, rig)                                      # the dogs' Sit, LieDown and Sleep
            import clips_cat_rest
            clips_cat_rest.add(key, rig)                                      # the cats' and the fox's Sit, LieDown, Sleep and GetUp
            import clips_cat_run
            clips_cat_run.add(key, rig)                                       # the cats' Run
            import clips_farm_rest
            clips_farm_rest.add(key, rig)                                     # the farm animals' LieDown, Sleep and GetUp
            import species_small
            species_small.finish(key, rig, ns["mesh"])                        # a small one is drawn large, shrunk once its clips are keyed
            common.export_glb(coll, aid)
            purge_collection(coll)
        common.configure(reset=True)
        done.append(aid)
    return done


def build_critters(g):
    """The insects: insect_anim.py rigs each one from the moving pieces insects.py marks and keys its clips; one model at a time under the build prefix."""
    import insect_anim
    importlib.reload(insect_anim)
    done = []
    for key, aid in g["critters"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={aid}, prefix=PREFIX)
        try:
            with SceneGuard():
                _, rig, coll, clips = insect_anim.build_rigged(key)
                insect_anim.key_clips(rig, clips)
                common.export_glb(coll, aid)
                purge_collection(coll)
        finally:
            purge_prefix(PREFIX)
            common.configure(reset=True)
        done.append(aid)
    return done


def build_aliens(g):
    """The alien races: alien_rig.py builds each one from its race's script, rigs it and keys its clips."""
    import aliens
    import alien_rig
    import glb_bones
    done = []
    for key, aid in g["aliens"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={aid})
        with SceneGuard():
            coll = alien_rig.build(aliens.MODELS[key])[2]
            path = common.export_glb(coll, aid)
            slots = sorted(b.name for o in coll.all_objects if o.type == "ARMATURE" for b in o.data.bones if b.name.startswith("HandSlot_"))
            if slots:
                glb_bones.move_to_end(path, slots)
            purge_collection(coll)
        common.configure(reset=True)
        done.append(aid)
    return done


def build_companions(g):
    """The pets that are neither a cat nor a dog (companion_pets.py), drawn and keyed with alien_rig.py."""
    import alien_rig
    import companion_pets
    importlib.reload(companion_pets)
    done = []
    for key, aid in g["companions"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={aid})
        with SceneGuard():
            body, clips = companion_pets.MODELS[key]()
            _, armature, coll = alien_rig.rig(body)
            for name, move, seconds in clips:
                alien_rig.key_clip(body, armature, name, move, seconds * alien_rig.FPS, loop=name not in companion_pets.ONCE)
            common.export_glb(coll, aid)
            purge_collection(coll)
        common.configure(reset=True)
        done.append(aid)
    return done


def build_sea(g):
    """The sea life: sea_life.py builds each animal as one skinned mesh and keys its clips, the shells and corals as plain meshes; one model at a time
    under the build prefix."""
    import sea_life
    importlib.reload(sea_life)
    done = []
    for key, aid in g["sea"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={aid}, prefix=PREFIX)
        try:
            with SceneGuard():
                _, rig, coll, clips = sea_life.build(key)
                if clips:
                    sea_life.key_clips(rig, clips)
                common.export_glb(coll, aid)
                purge_collection(coll)
        finally:
            purge_prefix(PREFIX)
            common.configure(reset=True)
        done.append(aid)
    return done


def build_hands(g):
    """The first-person pairs: fp_hands.py assembles each one in the open file and keys its clips; the markers go into the GLB."""
    import fp_hands
    importlib.reload(fp_hands)
    done = []
    for key, pid in g["hands"].items():
        if ONLY and key not in ONLY:
            continue
        common.configure(reset=True, out=str(ROOT / "out"), glb=str(MODELS), formats="glb", only={pid})
        with SceneGuard():
            frame, skins, rig, _mesh = fp_hands.assemble(key)
            fp_hands.add_clips(rig, frame, skins)
            coll = bpy.data.collections[pid]
            common.export_glb(coll, pid, empties=True)
            purge_collection(coll)
        common.configure(reset=True)
        done.append(pid)
    return done


def command_line(argv):
    """(GROUPS, ONLY) as --groups and --only give them, each None when not given; other arguments (Blender's own) are left alone."""
    ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    ap.add_argument("--groups", type=lambda s: s.split(","))
    ap.add_argument("--only", type=lambda s: s.split(","))
    options = ap.parse_known_args(argv)[0]
    return options.groups, options.only


def names_of(group):
    """What ONLY can name in a group of catalog.BUILD: a static group's generator names, else the art script's keys."""
    kind = group.get("kind", "static")
    return group["ids"] if kind == "static" else list(group[kind])


def select(groups, only, part, build):
    """The names of the groups to build: `groups` (None: all of `build`), those that hold one of `only`, and of them part i/N's share (None: all).
    ValueError for a group `build` does not have, or a name in `only` that none of the asked groups has (judged over all of them, not one part's share)."""
    asked = list(build) if groups is None else groups
    unknown = [name for name in asked if name not in build]
    if unknown:
        raise ValueError(f"no such group in tools/catalog.py BUILD: {', '.join(unknown)}")
    if only:
        have = {name for group in asked for name in names_of(build[group])}
        missing = [name for name in only if name not in have]
        if missing:
            raise ValueError(f"--only (ONLY) names nothing in the asked groups: {', '.join(missing)}")
        asked = [group for group in asked if set(only) & set(names_of(build[group]))]
    if part:
        index, count = (int(n) for n in part.split("/"))
        asked = asked[index - 1::count]
    return asked


def chosen(groups, only, argv, env, build):
    """(the groups to build, ONLY): through the MCP from its GROUPS and ONLY (PART does not count there), else from the command line and PART."""
    asked, named = command_line(argv)
    only = named or only
    if groups:
        return select(groups, only, None, build), only
    return select(asked, only, env.get("PART"), build), only


if __name__ == "__main__":
    through_mcp = bool(globals().get("GROUPS") or ONLY)
    if "--search-lie" in sys.argv:                                    # search again how each sleeper lies down and gets up (art/scripts/gp_lie.py): slow
        sys.argv.remove("--search-lie")
        os.environ["LIE_SEARCH"] = "1"
    try:
        wanted, ONLY = chosen(globals().get("GROUPS"), ONLY, sys.argv[1:], os.environ, catalog.BUILD)
    except ValueError as problem:
        if through_mcp:
            raise                                                     # leaving Python would take Blender's session with it
        print(problem, file=sys.stderr)
        sys.exit(2)
    if not wanted:
        print(f"part {os.environ.get('PART')}: no groups to build in this share")
    for name in wanted:
        g = catalog.BUILD[name]
        kind = g.get("kind", "static")
        with rename_glb.keeping(catalog.KEPT_OLD):
            ids = {"static": build_static, "people": build_people, "closet": build_closets, "robots": build_robots, "animals": build_animals, "critters": build_critters, "sea": build_sea, "aliens": build_aliens, "companions": build_companions, "hands": build_hands}[kind](g)
            ids = rename_glb.rename_group(ids, catalog.SITE_IDS, kept_ids=catalog.KEPT_OLD)  # the generator's name -> the browser's id
        print("built", name, len(ids), "models")
