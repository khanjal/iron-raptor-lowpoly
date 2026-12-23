"""Rebuild every model in the repo: run each asset script in turn, re-exporting all the FBX files.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/build_all.py", run_name="__main__")
Optional globals: GROUPS (a list of group names, default all) and WITH_CLIPS (True also regenerates the animal walk and idle clips,
which do not depend on the palette and are slow).

Needed whenever common.py's palette changes shape (a new grid size moves every swatch in the texture), and a handy way to check
that nothing has rotted. Groups: bucket, base, animals, birds, people, props, vehicles, buildings, kit, vegetation, aliens, household, decor, homestyles (about a minute), office, ships, cars, other_vehicles, cars_fresh, ground, contents, interactive (about a minute), terminals, ship_props, ship_hulls,
fresh_tools, fresh_garden, fresh_household, fresh_workshop, fresh_sports, fresh_nets, fresh_balls,
fresh_drums, fresh_boxes, fresh_pallets, fresh_cases, fresh_container, fresh_roadside, fresh_signs, fresh_street, fresh_shelter,
fresh_tanks, fresh_cartons, fresh_baskets, fresh_bins,
fresh_signs_more, fresh_lights,
fresh_barriers, fresh_fences, fresh_posts, fresh_roads, fresh_walks, fresh_rail,
nature_rocks, nature_wood, nature_fungi, nature_plants, nature_desert, nature_grass,
nature_weeds, nature_flowers, nature_clutter, nature_terrain, nature_water,
camp_fire, camp_cook, camp_gear, camp_seats,
camp_sleep, camp_fishing,
camp_shelter, camp_site,
road_fuel, road_shop, road_vend, road_street, road_outside, road_diner, road_display,
road_garage, road_tires, road_signs, road_highway, road_counter, road_tableware, road_kitchen,
road_kitchen_cold, road_trailers, road_trucks, road_trucks2,
road_trucks3,
school_desks, school_boards, school_supply, school_bags, school_vents, school_clean, school_fittings, school_bus, school_hall,
school_canteen, school_canteen_more, school_lab, school_lab_glass, school_models, school_art, school_music, school_gym,
school_gym_more, school_gym_small,
gadget_sense, gadget_talk, gadget_drones, gadget_wear,
gadget_tools, gadget_power, gadget_beams, gadget_traps,
alien_dev_grey, alien_dev_nordic, alien_dev_reptilian, alien_dev_insectoid, alien_dev_shadow, alien_dev_energy,
lab_electric, lab_specimens, lab_glass, lab_machines, lab_control.
Not in any group (run it directly, it exports its own FBX): gp_clips.py (the people's Idle, Sit, Walk and Run).
"""

import io
import contextlib
import runpy
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

SCRIPTS = {
    "bucket": "gt_bucket.py", "base": "gp_humanoid.py", "animals": "gn_animals.py", "birds": "gn_birds.py", "people": "gp_people.py",
    "props": "props_farm.py", "vehicles": "vehicles.py", "buildings": "buildings.py", "kit": "kit.py", "vegetation": "vegetation.py",
    "aliens": "aliens.py", "household": "household.py", "decor": "decor.py", "homestyles": "home_styles.py", "office": "office.py", "ships": "ships.py",
    "cars": "cars.py", "other_vehicles": "other_vehicles.py", "cars_fresh": "fresh_site.py",
    "ground": "ground.py", "contents": "contents.py", "interactive": "interactive.py", "terminals": "terminals.py",
    "ship_props": "ship_props.py", "ship_hulls": "ship_hulls.py", "ufo": "ufo.py",
    **{f"fresh_{n}": f"fresh_{n}.py" for n in ("tools", "garden", "household", "workshop", "sports", "nets", "balls",
                                              "drums", "boxes", "pallets", "cases", "container", "roadside", "signs", "street", "shelter",
                                              "tanks", "cartons", "baskets", "bins",
                                              "signs_more", "lights", "barriers", "fences", "posts",
                                              "roads", "walks", "rail")},
    "nature_rocks": "nature_rocks.py", "nature_wood": "nature_wood.py",
    "nature_fungi": "nature_fungi.py", "nature_plants": "nature_plants.py", "nature_desert": "nature_desert.py",
    "nature_grass": "nature_grass.py",
    "nature_weeds": "nature_weeds.py", "nature_flowers": "nature_flowers.py",
    "nature_clutter": "nature_clutter.py",
    "camp_fire": "camp_fire.py", "camp_cook": "camp_cook.py", "camp_gear": "camp_gear.py", "camp_seats": "camp_seats.py",
    "camp_sleep": "camp_sleep.py", "camp_fishing": "camp_fishing.py",
    "camp_shelter": "camp_shelter.py", "camp_site": "camp_site.py",
    **{f"gadget_{n}": f"gadget_{n}.py" for n in ("sense", "talk", "drones", "wear", "tools", "power", "beams", "traps")},
    **{f"alien_dev_{n}": f"alien_dev_{n}.py" for n in ("grey", "nordic", "reptilian", "insectoid", "shadow", "energy")},
    **{f"lab_{n}": f"lab_{n}.py" for n in ("electric", "specimens", "glass", "machines", "control")},
    "nature_terrain": "nature_terrain.py", "nature_water": "nature_water.py",
    **{f"road_{n}": f"road_{n}.py" for n in ("fuel", "shop", "vend", "street", "outside", "diner", "display", "garage", "tires", "signs", "highway",
                                                  "counter", "tableware", "kitchen", "kitchen_cold", "trailers",
                                                  "trucks", "trucks2", "trucks3")},
    **{f"school_{n}": f"school_{n}.py" for n in ("desks", "boards", "supply", "bags", "vents", "clean", "fittings", "bus", "hall",
                                              "canteen", "canteen_more", "lab", "lab_glass", "models", "art", "music",
                                              "gym", "gym_more", "gym_small")},
}
groups = globals().get("GROUPS") or list(SCRIPTS)
if not globals().get("GROUPS"):
    # a full rebuild starts art/data/interactions.json afresh, so an entry for a prop that no longer exists does not linger
    (HERE.parent / "data" / "interactions.json").unlink(missing_ok=True)
for g in groups:
    t0 = time.time()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(str(HERE / SCRIPTS[g]), run_name="__main__")
    except Exception:
        print(f"{g} FAILED; its output so far:\n" + buf.getvalue()[-1500:])
        raise
    done = [l for l in buf.getvalue().splitlines() if "done" in l]
    print(f"{g:11s} {time.time() - t0:5.1f}s  {done[-1] if done else ''}")
if globals().get("WITH_CLIPS"):
    runpy.run_path(str(HERE / "gn_animal_clips.py"), run_name="__main__")
    print("clips done")
print("build_all finished:", groups)
