"""The people and the humanoid aliens as build_all builds them: the same character the browser shows (the kit's cast and the aliens of fresh_people and grey_cast), with
its clips, exported as FBX and GLB under out/. tools/build_site_assets.py writes the site's copies.

Run in Blender:  runpy.run_path(r"<repo>/art/scripts/gp_people.py", run_name="__main__")   (CAST_LIST, a list of keys, limits the build)
"""
import common
import fresh_people
import gp_clips
import grey_cast
import kit_people
import nordic_body
import nordic_people


def build(key):
    """One of them in a collection of its own, rigged and with its clips; returns its id."""
    own = next((module for module in (fresh_people, grey_cast, nordic_body, nordic_people) if key in module.CAST), None)  # an alien, built by its own script
    pid = own.CAST[key][0] if own else kit_people.RECIPES[key]["id"]
    coll = common.fresh_collection(pid)
    rig = own.assemble(key, coll)[1] if own else kit_people.build_into(key, coll)
    for clip, made in {**gp_clips.CLIPS, **({} if own or pid.endswith("_Test") else gp_clips.SLEEP)}.items():          # only these people have a bed's clips, and no test recipe
        fresh_people.key_clip(rig, clip, *made)
    path = f"Assets/Art/Global/People/{pid}.fbx"
    common.export_fbx(coll, path, rigged=True)
    common.export_glb(coll, pid)
    return pid


if __name__ == "__main__":
    names = globals().get("CAST_LIST") or [*kit_people.RECIPES, *fresh_people.CAST, *grey_cast.CAST, *nordic_body.CAST, *nordic_people.CAST]
    for who in names:
        print("done", build(who))
