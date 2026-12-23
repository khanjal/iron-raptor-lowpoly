# art/: how our Blender assets are made

Models are built by Python scripts run inside Blender (through the Blender MCP tool), not modelled by hand, so any
asset can be regenerated, diffed and tweaked by changing numbers. Sources live here; exports go to `Assets/Art/...`.
Conventions are in [`docs/assets/asset-list.md`](../docs/assets/asset-list.md) section 2.

## Running a script

In Blender (the MCP add-on running), `execute_blender_code` with:

```python
import runpy
runpy.run_path(r"<repo>\art\scripts\gt_bucket.py", run_name="__main__")
```

**Where files go.** Exports are written under an output folder: `out/` in this repo by default (`common.configure(out=r"<folder>")` or the `LOWPOLY_OUT` environment variable change it; set it to a Unity project's root to build into `Assets/Art/...` as before). `common.configure(formats="fbx,glb")` also writes GLB files for the web viewer (`export_glb`); `only={...}` limits the exporters to some model names and `prefix=` keeps a build from replacing same-named collections in a Blender file that other work shares.

Scripts take optional settings through `init_globals`, for example
`runpy.run_path(path, init_globals={"SPECIES_LIST": ["goat"], "STYLES_LIST": ["faceted"]}, run_name="__main__")`.
Always pass `run_name="__main__"`: most scripts build only under `if __name__ == "__main__"`, so without it they import and do nothing.

**Without this computer.** `python tools/gh_blender.py <script> ...` runs a committed script (or, with `--with`, an uncommitted one, which publishes it) on a GitHub runner with Blender's Python and fetches what it wrote; see "Running scripts" in `.claude/skills/blender-assets`.

## What is here

| File | Does |
|---|---|
| `scripts/common.py` | Shared helpers: the 16 x 16 **palette** (append-only; indices are baked into UVs), lofting, subdivision, per-face colouring, FBX and clip export |
| `scripts/gt_bucket.py` | A prop (`GT-03`): the pipeline test |
| `scripts/quadruped_builder.py`, `species.py`, `species_pets.py`, `species_farm_dog.py`, `pet_shapes.py` (the cats' and dogs' planes), `leg_weld.py` (the farm animals' legs, one skin with the trunk), `species_farm.py` (the horse, the sheep, the pig and the goat), `farm_heads.py` (the horse's, pig's, goat's and cow's heads) | **Any four-legged animal from a description**; dogs and cats are generators with breed and coat arguments; the farm dog (`species_farm_dog.py`, issue #275) has its own shape and five coats that are one mesh painted five ways (`GN_DogCollie<Coat>_faceted_01.fbx`: the game swaps the mesh, `DogSkin`) |
| `scripts/gn_animals.py` | Builds and exports every species: cow, horse, sheep, pig, goat, 8 dog breeds, 8 cat coats and the wildlife of `species_wild.py` (raccoon, opossum, skunk, fox, deer doe, buck and fawn, bear) |
| `scripts/clips_wild.py`, `clip_gallop.py`, `film_strip.py` | The deer's Graze, Alert and Bolt and the bear's Run, Eat and RearUp (`clips_wild.py`, keyed with `clip_kit.py`); the gallop engine for the quadruped rig (`clip_gallop.py`); film strips of a GLB's clips to look at (`film_strip.py`, with `tools/clip_check.py` for measurements) |
| `scripts/quadruped_rig.py` | The shared quadruped skeleton (bone names, skinning by distance) |
| `scripts/quadruped_walk.py`, `quadruped_idle.py`, `gn_animal_clips.py` | Walk and idle clips that adapt to each animal's legs; one FBX per clip. `quadruped_walk.py` takes a `GAIT` (walk, trot or run): the dogs also get `@Trot` and `@Run` (a diagonal trot; a rotary gallop with the legs gathered and the back arching), and a walk, trot and run whose legs also slide along the body (the legs are too short from the elbow down to take a real stride) so every planted hoof moves back exactly as fast as the body moves forward. It prints each clip's ground speed and foot slide, and `gn_animal_clips.py` writes the speeds to `Anims/gait-speeds.json` for the animator tool (`docs/art/animal-notes.md`, "Dog gaits"). It touches only its own action, so it can run in a Blender file others are using |
| `scripts/biped_bird.py`, `gn_birds.py` | The same idea for birds on a shared biped-bird rig (18 bones); a chicken hen and the turkey tom and hen so far. No walk or idle clips yet (the tom has a **Display** clip: `turkey_display.py`, below) |
| `scripts/humanoid_rig.py`, `gp_builder.py` | The humanoid rig and a person builder: palette outfit, hair, hat and extras (badge, tie, sunglasses, beard, vest); `mf=` gives the person a **build** (a belly, thighs, neck, arms and face of their own: `data/content/builds.json`, `builds.py`, [`docs/art/human-builds.md`](../docs/art/human-builds.md)) |
| `data/content/builds.json`, `scripts/builds.py`, `dev/builds_check.py` | The body builds of the people (#269): each cast role's mass factor `mf`, the limits, the region factors at the anchors 0.8 to 1.6 that `gp_builder.py` interpolates, the design's gameplay hooks as data (nothing reads them yet). `builds.py` is the reader (no Blender), `builds_check.py` the checker `dev/check.py` runs |
| `scripts/fresh_people.py`, `fresh_mesh.py`, `kit_*.py` | The people: the base bodies and hands (`kit_body.py`, `kit_hands.py`), the wardrobe (`kit_wardrobe_*.py`), who wears what (`kit_cast.py`), the humanoid aliens (`fresh_people.py`); `gp_clips.py` moves them. The Reptilian's body is `reptilian_body.py` (`docs/assets/briefs/reptilian.md`). `gp_humanoid.py` and `gp_cast.py` are the earlier cast |
| `scripts/props_lib.py`, `props_farm.py` | A box-and-cylinder builder and 32 farm props (the FBI's tripod **floodlight stand** `GL_FloodlightStand_01` among them; tools, containers, fences, lamps, doghouse, generator, scarecrow, and the power line's **utility poles** (plain, corner with a second arm, transformer) and the **service entry** (meter box, riser, weatherhead: `GL_UtilityPole_01`, `GL_UtilityPoleCorner_01`, `GL_UtilityPoleTransformer_01`, `GL_ServiceEntry_01`; the wires are made in Unity, `FarmsteadPowerLines.cs`)...) |
| `scripts/vehicles.py` | Sheriff cruiser, crashed ship and the pickup and tractor builders for `cars.py`'s paint jobs (importable: `cars.py` reuses it), and the road-vehicle helpers: `body_loft` (a shell skinned from cross-sections), `glasshouse`, `car_wheel`, `arch`, `mirror`. The pickup and tractor are about 1,700-1,800 tris (#344) |
| `scripts/ship_props.py` | **Alien set dressing for the landed ship's inner wall ring** (four interior types, `LAYOUTS`): 15 pieces drawn with `ship_fittings.py`; the helm and the table have `Seat_n` slots |
| `scripts/ship_hulls.py` | The three walk-in hulls (crashed saucer, egg, freighter): room, ramp (`ShipRamp`), legs (`ShipLeg_n`), engines, seats and storage. `docs/assets/briefs/ships.md` has the slots and pivots |
| `scripts/terminals.py` | **The ship's control panels** (`docs/art/terminal-notes.md`): the console (sloped ledge, button groups, holo-ring, cables into the deck), the green bank terminal, and the red launch terminal, each a curved screen on a leaning control face with glow strips, dials, a hologram and three state lamps (`Lamp_Locked`, `Lamp_Ready`, `Lamp_Working`, separate objects that `TerminalLamps.cs` switches in Unity); about 1450-1850 triangles each; `Assets/Art/Global/Vehicles/GV_ShipConsole_01`, `GV_ShipTerminalBank_01`, `GV_ShipTerminalLaunch_01` |
| `scripts/fresh_sedans.py`, `fresh_wreck.py`, `fresh_vehicles.py`, `engines.py`, `drive_pose.py` | **The browser's nine road and farm vehicles**, drawn from scratch with interiors, engines, seats sized to the people and hinged parts; built by `fresh_site.py` (catalog group `cars_fresh`), or `python art/scripts/fresh_build.py [id]` with Blender as a module. `fresh_site.py` also exports their FBX (and runs in `build_all.py`); `cars.py` below makes the other colour and condition variants |
| `scripts/cars.py` | Sedan, wagon, SUV, minivan, van, taxi, ambulance, tow truck, jeep, ATV, motorcycle, flatbed trailer, semi truck, semi trailers, school bus and fire truck in civilian paint jobs plus the sheriff, state police, FBI and Man in Black liveries, each New and Damaged, and the farm pickup and tractor in the same paint jobs (126 files). `box_car` builds a lofted body, a glasshouse on pillars, arches, wheels, lights and trim: about 1,500 tris per car (#344). The family table maps to `other_vehicles.py` for everything that is not a car; Damaged models go through `prune_floating`, which drops parts left with nothing to touch after the random part loss |
| `scripts/other_vehicles.py` | **The rest of the vehicle list (#357)**, built with the helpers of `vehicles.py` and called from `cars.py`'s family table: motorcycle (1,120 tris), ATV (1,520), jeep (1,576), flatbed trailer (948), semi tractor in four cabs (2,452), box trailer in white and blue (1,948) and tanker trailer (1,912), school bus (1,968) and fire truck (2,368). Helpers `truck_wheel` (dual tyres), `mudguard`, `lug_wheel`, `lamp` |
| `scripts/houses.py`, `house_*.py` | The walk-through houses: a plan module per house, `house_building.py` and its pieces (roofs, porch, trim) on the large buildings' generator |
| `scripts/mobile_homes.py`, `mobile_*.py` | The walk-through mobile homes: a plan module per home, `mobile_building.py` on the houses' generator with its walls, fittings and what is under the floor |
| `scripts/camp_ranger.py`, `camp_lookout.py`, `camp_bathhouse.py`, `camp_pavilion.py` | Campground buildings: the log ranger cabin, the fire lookout tower, the bathhouse and the picnic pavilion on the houses' generator; `camp_build.py` holds the pieces they share |
| `scripts/buildings.py` | Farmhouse, barn, workshop and town shells from `wall_run()` (walls with door and window openings), gable roofs; each building in several **skins** (white, yellow, blue and green siding, brick, stone, log, block, corrugated, weathered boards) and **conditions** (New, Damaged with holes in the walls) |
| `scripts/big_parts.py`, `big_building.py`, `big_outline.py`, `big_stairs.py`, `big_lifts.py`, `big_facade.py`, `big_theatre.py`, `big_portico.py`, `school_wing.py`, `hospital.py`, `university_hall.py`, `big_curtain.py`, `big_doors.py`, `glass_tower.py` | **Large walk-through buildings** (`docs/assets/briefs/large-buildings.md`): the shared pieces (walls, floors, doors, windows, entrance, stairs, roof), the generator that makes a building from a plan and a style, the school wing (`GB_SchoolWing_01`), the community hospital (`GB_Hospital_01`) the university hall (`GB_UniversityHall_01`) and the glass tower (`GB_Skyscraper_01`). `big_outline` works out footprints that differ per storey, `big_stairs` stairs in any direction, `big_lifts` lifts and their cars, `big_facade` the outside skin, glass fronts, canopies and helipad, `big_theatre` a dug-in raked theatre, `big_portico` porch, columns, pediment, hipped roof and open floors, `big_curtain` a curtain wall, terrace and slanted crown, `big_doors` revolving and roller doors. Each storey and the roof is its own node (`storeys` in the manifest); the lift car is a part of kind `lift` |
| `scripts/kit.py` | The modular building kit on a 3 m grid: wall, floor, ceiling, roof, door, window, stair and trim pieces; wall-type pieces in 6 skins (clapboard, barn, corrugated, brick, concrete, interior), 160 files |
| `scripts/vegetation.py` | Oak, pine, dead tree, bush, boulder, stump and the corn (a 4 m strip of crossed silhouette cards, about 350 tris, built from triangles instead of an alpha texture) |
| `scripts/household.py`, `decor.py` | 79 pieces of furniture and fixtures (since #146 also five seeded bookcases `GH_Bookcase_01..05`, three more rugs, a toy box, a coat rack and a shelf of jars; the water heater's and boiler's pipes run into the wall) (seating, tables, beds, storage, kitchen, bath, soft furnishings, heating, office, diner) and 71 small decor items (lamps, electronics, wall decor, plants, toys, paper, clutter) |
| `scripts/furniture_shapes.py`, `furniture_home.py`, `furniture_storage.py`, `furniture_office.py` | **The 58 furniture models**, redrawn from scratch: shared shapes, then seats, tables, beds and soft furnishings; wardrobes, chests, cabinets, bookcases and wall shelves; office and cubicle pieces. `household.py`, `home_styles.py`, `interactive.py` and `office.py` take their build entries from these. Everything that opens is hollow with slots (`docs/assets/briefs/furniture.md`) |
| `scripts/home_styles.py` | **Modern, Retro and Damaged versions of every household and decor piece** (409 files): colour themes, about 40 bespoke shapes (slab sofa vs tufted sofa vs a slashed one; steel fridge vs rounded cream vs rusty with the door hanging), automatic damage (missing parts, sag and tilt, grime) and wrecks such as an overturned table and a tipped bookcase; also `GK_Window_Boarded` |
| `scripts/ships.py` | The other alien craft (walk-in rooms or sit-in cockpits); `ship_parts.py` draws the parts, tools and debris; `ship_kit.py`, `ship_fittings.py`, `ship_engines.py` are shared |
| `scripts/space_set.py` | **Things that drift past a ship's windows** (`SP_*`): telescopes, probes, a station, a rover, rocks, junk, astronauts, a cow in a bubble; shapes in `space_kit.py`, `space_craft.py`, `space_junk.py`, `space_folk.py` |
| `scripts/planets.py` | **The Earth and the Moon**: `SP_Earth_Day_01`, `SP_Earth_Night_01` (three sets of clouds that turn, four storms, city lights) and `SP_Moon_01`, radius 1 m and 0.27 m, origin at the centre; coastlines typed in `planet_coasts.py`, places in `planet_places.py`, triangulation in `planet_mesh.py` |
| `scripts/ufo.py` | **The abduction UFO**: `SH_AbductionUfo_01`, a claw saucer with a walk-in cabin, clear dome, antigravity ring and three talons |
| `scripts/ground.py` | Tileable 256 px ground textures (grass, dirt, gravel, asphalt, concrete, sand, snow, carpet (a red one and a near-white one to tint), tile...), transparent decals (road lines, puddles, oil, scorch, crop circle, tyre tracks) and road, sidewalk and curb pieces (and `Tex_Crop_Green/Gold`, crop rows for the far fields); `data/ground_surfaces.json` says how many metres one tile covers and which footstep sound it plays |
| `scripts/insects.py` | The 27 insects and arachnids (`docs/assets/briefs/insects.md`), real length in millimetres. `insect_shapes.py` holds the shared parts and the registry, `insect_marks.py` cuts markings into their surfaces; `insects_beetles.py`, `insects_flyers.py`, `insects_crawlers.py` and `arachnids.py` hold the models. The FBX is a resting pose (not rigged). `scripts/insect_anim.py` rigs each one from the pieces `moving()` marks and keys Idle plus Fly, Walk, Hop or (ladybug) Open, lifting the body so that nothing goes below the floor; the site's GLBs carry those clips. 374 to 710 triangles |
| `scripts/sea_life.py` | The sea life (`docs/assets/briefs/sea-life.md`): yellow perch, brown trout, clownfish, blue tang, great white, hammerhead, manta, bottlenose dolphin, orca, humpback, harbour seal, green turtle, octopus, moon jellyfish, shore crab and starfish, each one skinned mesh on its own armature (Swim or Walk, and Idle; the starfish only Idle); scallop, whelk, cockle and conch shells and staghorn, brain and fan corals, static; blue whale (`sea_whales.py`), California sea lion (`sea_pinnipeds.py`) and walrus (`sea_walrus.py`), both on the bent-body kit `sea_curve.py`, and manatee (`sea_manatee.py`); bluefin tuna, swordfish, whale shark (`sea_fish2.py`), fancy goldfish, pufferfish resting and puffed (`sea_round_fish.py`), flounder, moray eel (`sea_odd_fish.py`) and seahorse (`sea_seahorse.py`). `sea_shapes.py` and `sea_rig.py` hold the closed shells, fins, eyes and the rig; `sea_fish.py`, `sea_sharks.py`, `sea_rays.py`, `sea_mammals.py`, `sea_whales.py`, `sea_seal.py`, `sea_turtle.py`, `sea_soft.py`, `sea_crab.py`, `sea_star.py` and `sea_shells.py` the models. Common squid (`sea_squid.py`), American lobster and prawn (`sea_lobster.py`), edible and fiddler crabs on the shore crab's claws and legs (`sea_crab2.py`), compass and barrel jellyfish on the moon jelly's bell rig (`sea_jellies.py`) and cushion, brittle and sun stars (`sea_stars.py`); long-spined and slate pencil urchins and an urchin shell (`sea_urchins.py`), an open and a closed anemone (`sea_anemone.py`, Idle only); table, tube, mushroom, cabbage, elkhorn, thicket staghorn and feather fan corals (`sea_corals.py`); razor clam, mussel, oyster with a pearl, giant clam and closed scallop (`sea_bivalves.py`); moon snail, top, auger, nautilus, cowrie, limpet and sand dollar (`sea_snails.py`), on the shapes of `sea_forms.py` (the coiled ones on `sea_whorl.py`); the shore props: floats, lobster pot and crab trap (`sea_gear.py`), net heap (`sea_net.py`), pearl, message bottle, egg case, dried seaweed and kelp (`sea_shore.py`, the kelp with Idle); the lobster's and crabs' claws are in `sea_claws.py`. 308 to 2,996 triangles |
| `scripts/fresh_tools.py` | Claw hammer, wrench, screwdriver, pliers, hand saw, cordless drill, bow rake, axe and the toolbox (hollow, lift-out tray, hinged lid). Shapes in `fresh_lib.py` |
| `scripts/fresh_garden.py` | Hoe, coiled hose, pitchfork, pruning shears, shovel, snow shovel, spade, oscillating sprinkler, watering can |
| `scripts/fresh_household.py` | Mallet, sledgehammer, bathroom scale, boot scraper, clothes iron, fire poker, plunger, toilet brush |
| `scripts/fresh_workshop.py` | Bench vise, car battery, cord reel, hand truck, paint can, rope coil, sawhorse, work light |
| `scripts/fresh_sports.py`, `scripts/fresh_nets.py` | Sports equipment and the hockey puck; goals, nets and the basketball hoop (thin three-sided cords). `GS_` prefix |
| `scripts/fresh_balls.py` | The eight balls, their faces following the real seam patterns. `GS_` prefix |
| `scripts/fresh_drums.py`, `fresh_boxes.py`, `fresh_pallets.py`, `fresh_cases.py`, `fresh_container.py`, `fresh_tanks.py`, `fresh_cartons.py`, `fresh_baskets.py`, `fresh_bins.py` | Drums, tanks, gas cylinders, boxes, cartons, pallets, cases, baskets, bags, bins and the shipping containers; `fresh_inlay.py` cuts their markings into the surface. `GC_` prefix |
| `scripts/fresh_roadside.py`, `fresh_signs.py`, `fresh_street.py`, `fresh_shelter.py`, `fresh_signs_more.py`, `fresh_lights.py`, `fresh_barriers.py`, `fresh_fences.py`, `fresh_posts.py`, `fresh_roads.py`, `fresh_walks.py`, `fresh_rail.py` | Road, sidewalk and rail pieces that join on a 3 m module (sizes shared in `road_section.py`), a culvert and a footbridge; cones, drums, barriers, the guard rail, fences and gates, bollards, the turnstile, the hydrant, road signs, the rail crossing, the flag pole, lamps, traffic lights, meters, benches, the mail box and the bus shelter. Fences, barriers and the guard rail repeat along X at the pitch their script gives. `GR_` prefix |
| `scripts/nature_rocks.py`, `scripts/nature_lib.py` | Rocks, cave pieces and ice (17 models, `docs/assets/briefs/nature.md`): cut convex stones, coloured closed shells and uneven cones. `NT_` prefix |
| `scripts/nature_wood.py` | Dead wood (12 models): logs, hollow logs, stumps, branches, firewood piles and driftwood, lofted along crooked axes. `NT_` prefix |
| `scripts/nature_fungi.py` | Fungi (10 models): fly agarics, morels, bracket fungi, puffballs and mushroom clusters, with warts, gills and growth bands as colour in the surface. `NT_` prefix |
| `scripts/nature_plants.py` | Wild plants (8 models): ferns, reeds, cattails and lily pads, closed folded blades and toothed fronds, veins as colour in the surface. `NT_` prefix |
| `scripts/nature_desert.py` | Desert plants (6 models): saguaros with ribs in relief, prickly pears and tumbleweeds of forking twigs. `NT_` prefix |
| `scripts/nature_grass.py`, `scripts/scatter_lib.py` | Grass for scattering (87 models, `docs/assets/briefs/nature-ground.md`): nine kinds as tufts, patches and dense patches of 0.5, 1 and 2 m, and strips; closed blades with roots below the ground, leaves and layouts in `scatter_lib.py`. `NT_` prefix |
| `scripts/nature_weeds.py`, `scripts/scatter_lib.py` | Weeds (26 models, `docs/assets/briefs/nature-ground.md`): dandelions, thistles, docks, plantains, nettles, burdock, ragweed, chickweed, bindweed, crabgrass and weeds for cracks. `NT_` prefix |
| `scripts/nature_flowers.py`, `scripts/scatter_lib.py` | Wildflowers (28 models, same brief): eight kinds as two singles and a clump, and four mixed patches with grass. `NT_` prefix |
| `scripts/nature_clutter.py` | Ground clutter (32 models, `docs/assets/briefs/nature-ground.md`): leaf litter, twigs, gravel, pine needles, small ferns, moss, ivy, bramble, low shrubs, bare earth and a modular worn path. `NT_` prefix |
| `scripts/nature_terrain.py` | Terrain pieces (18 models, `docs/assets/briefs/nature-terrain.md`): modular cliffs and hill slopes, rock arches, cave mouths, dunes, snow, craters and mud. `NT_` prefix |
| `scripts/nature_water.py` | Ground cover and the water's edge (12 models, same brief): lichen, saplings, stepping stones, rock pools, modular shore and beaver dam. `NT_` prefix |
| `scripts/scifi_kit.py` | Shapes shared by the sci-fi gadgets: turned solids about any axis, painted faces, crystals, sparks, glass with fluid, grips, fins, cables, bolts and coils |
| `scripts/gadget_sense.py` | Sensing gadgets (8 models, `docs/assets/briefs/gadgets.md`): three scanners, a medical scanner, two trackers, a tag case and goggles. `SG_` prefix |
| `scripts/gadget_talk.py` | Talking gadgets (6 models, same brief): communicators, an ear hook on its stand and two translators. `SG_` prefix |
| `scripts/gadget_drones.py` | Repair drones and their dock (4 models, same brief). `SG_` prefix |
| `scripts/gadget_wear.py` | Projectors and wrist gear (4 models, same brief). `SG_` prefix |
| `scripts/gadget_tools.py` | Gadget tools and kits (6 models, same brief): multi-tools, plasma cutter, lifting clamp, field kit and sample tubes. `SG_` prefix |
| `scripts/gadget_power.py` | Power cells, charger, injector and implants (6 models, same brief). `SG_` prefix |
| `scripts/gadget_beams.py` | Stunners, beam weapons, launchers and the forearm shield (7 models, same brief; own designs). `SG_` prefix |
| `scripts/gadget_traps.py` | Thrown and set devices (6 models, same brief): grenades, snare, trip beam posts and noise lure. `SG_` prefix |
| `scripts/alien_dev_grey.py` | Grey devices (5 models, `docs/assets/briefs/alien-devices.md`): examination table, palm console, probe, sample egg and sleeping egg. `AD_` prefix |
| `scripts/alien_dev_nordic.py` | Nordic devices (5 models, same brief): harp console, healing bed, leaf lamp, medallion and leaf gateway. `AD_` prefix |
| `scripts/alien_dev_reptilian.py` | Reptilian devices (5 models, same brief): war console, signal brazier, egg warmer, claw-guard blaster and stepped gateway. `AD_` prefix |
| `scripts/alien_dev_insectoid.py` | Insectoid devices (5 models, same brief): cell console, egg cradle, resin jar, stinger injector and hive beacon. `AD_` prefix |
| `scripts/alien_dev_shadow.py` | Shadow Entity devices (4 models, same brief): dark lantern, rest coffin, broken-mirror console and thorn gateway. `AD_` prefix |
| `scripts/alien_dev_energy.py` | Energy Being devices (5 models, same brief): light cradle, traveling vessel, light harp, hand shard and flame gateway. `AD_` prefix |
| `scripts/camp_fire.py` | Camping fires (12 models, `docs/assets/briefs/camping.md`): stone rings laid, burning, in embers, cold and empty, three fire lays, a tripod with a pot, a folding grill, a park ring and marshmallow sticks. `CP_` prefix |
| `scripts/camp_cook.py` | Camp cooking (14 models, same brief): stoves, gas canisters, kettle, pots, pans, mess kit, enamelware and a water jug. `CP_` prefix |
| `scripts/camp_gear.py` | Camp light and gear (18 models): lanterns, headlamp, hatchet, folding saw, canteens, compass, maps, binoculars, poles, bear canister, clothesline, carabiner and tent pegs. `CP_` prefix |
| `scripts/camp_seats.py` | Camp seats and tables (9 models): folding chairs, a tripod stool, log benches, folding tables and a picnic table; cloth and tube shapes from `camp_lib.py`. `CP_` prefix |
| `scripts/camp_sleep.py` | Camp sleeping things (10 models): sleeping bags rolled, closed, open and rectangular, foam mats, an air mattress, a cot and pillows. `CP_` prefix |
| `scripts/camp_fishing.py` | Camp fishing (11 models): three rods, a tackle box with a lifting tray, landing net, bait pail, creel, rod rest, lures, paddle and life jacket. `CP_` prefix |
| `scripts/camp_shelter.py` | Camp shelter (14 models): dome, ridge, tunnel, cabin and wall tents, a fallen and a torn one, two tarps, a screen house, a canopy and two hammocks. `CP_` prefix |
| `scripts/camp_site.py` | Campsite fixtures (11 models): pitch posts, trail signs, an information board, a food locker, a gravel tent pad, a trail marker, a water tap and a trail camera. `CP_` prefix |
| `scripts/camp_lake.py` | Lake gear (3 models, `docs/assets/briefs/campground-lake.md`): a canoe, the same canoe turned over on two logs, and a concrete boat ramp with its boarding dock and riprap. `CP_` prefix |
| `scripts/road_fuel.py` | Roadside fuel and forecourt (16 models, `docs/assets/briefs/roadside.md`): pumps of five ages, the island, two canopies, air machines, vacuum, window-wash stand, tank covers and vents, attendant booth (`road_forecourt.py` holds the fixtures). `RS_` prefix |
| `scripts/road_shop.py` | Roadside shopfront (5 models): ice merchandisers, propane exchange cages and a soda chest. `RS_` prefix |
| `scripts/road_vend.py` | Roadside vending (5 models): soda, snack and coffee machines and gumball stands. `RS_` prefix |
| `scripts/road_street.py` | Roadside sidewalk pieces (6 models): newspaper boxes, cash machine, coin ride, scenic viewer, postcard and firewood racks. `RS_` prefix |
| `scripts/road_outside.py` | Roadside telephones (4 models): two payphones and two booths. `RS_` prefix |
| `scripts/road_diner.py` | Diner room (18 models): booths, tables, chair, stools, high chair, bench and counter sections. `RS_` prefix |
| `scripts/road_display.py` | Diner wall and display pieces (8 models): back counter, pass window, pie cases, menu boards, host stand and clock. `RS_` prefix |
| `scripts/road_garage.py` | Garage bay (12 models): lift, tire changer, jacks, hoist, compressor, tool cabinet, creeper, oil drain and racks, charger. `RS_` prefix |
| `scripts/road_counter.py` | Diner counter machines (16 models): coffee brewers, mixers, soda fountains, ice cream cabinet, registers, card terminal, table jukebox, bell and napkin dispensers. `RS_` prefix |
| `scripts/road_tableware.py` | Diner tableware and food (19 models): shakes, condiments, cups, menus, plates of food and a serving tray. `RS_` prefix |
| `scripts/road_kitchen.py` | Diner kitchen, cooking side (7 models): griddle, fryer, hood, range, toaster, waffle iron and ticket rail. `RS_` prefix |
| `scripts/road_kitchen_cold.py` | Diner kitchen, cold and wash side (7 models): prep table, sandwich unit, fridge, sinks, dish machine, shelf and bussing cart; shared kitchen shapes. `RS_` prefix |
| `scripts/road_trucks.py` | Long-nose sleeper tractor (1 model) and the running gear the other trucks share. `RS_` prefix |
| `scripts/road_trucks2.py` | Tractors (2 models): a flat-nose cab-over and a 1950s day cab, cabs from `road_cabs.py`. `RS_` prefix |
| `scripts/road_trucks3.py` | Working trucks (2 models): a wrecker and a fuel delivery tanker. `RS_` prefix |
| `scripts/road_trailers.py` | Trailers (7 models): refrigerated, box, livestock, two tankers, flatbed and a gooseneck stock trailer. `RS_` prefix |
| `scripts/road_tires.py` | Tires (8 models): tires and wheels, a stack, a heap, a rack and wheel chocks. `RS_` prefix |
| `scripts/road_signs.py` | Billboards and signs (15 models): billboards, price signs, neon signs and big roadside signs. `RS_` prefix |
| `scripts/road_highway.py` | Highway furniture (18 models): route markers, guide signs, mile markers, guard rail ends, cable rail, plaque, call box and arrow board. `RS_` prefix |
| `scripts/school_desks.py`, `scripts/school_lib.py` | School: desks, chairs, teachers' desks and a lectern (17 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_boards.py` | School: blackboards, whiteboards, projectors, a TV cart, globes and maps (15 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_supply.py` | School: pencils, notebooks, tools of the desk and lunch bag (32 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_bags.py` | School: backpacks and a gym bag (6 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_vents.py` | School: crawl-size vent, grilles, a ceiling diffuser, duct pieces that join and a loose cover (7 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_clean.py` | School: janitor's cart, floor machines, mops, signs, shelves and keys (18 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_fittings.py` | School: bookcases, clocks, bells, exit signs, pictures, bulletin boards and fire equipment (25 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_bus.py` | School: school buses, sound, used and abandoned (`GV_`) (3 models, `docs/assets/briefs/school.md`). `GV_` prefix |
| `scripts/school_hall.py` | School: lockers, trophy cases, benches, fountains and bins (24 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_canteen.py` | School: the open lunch table (1 model, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_canteen_more.py` | School: the other tables, serving counters, trays and kitchen equipment (24 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_lab.py` | School: lab benches, stools, fume hood, safety fittings and charts (11 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_lab_glass.py` | School: glassware, burners, instruments and models of the science room (28 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_models.py` | School: skeleton, torso, solar systems, hamster cages and a fish tank (7 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_art.py` | School: easels, pottery, paints and craft things (17 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_music.py` | School: piano, drum kit, orchestral instruments and stands (21 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_gym.py` | School: folding bleachers, out and folded (2 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_gym_more.py` | School: wall and ceiling apparatus and the gymnastics pieces (18 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/school_gym_small.py` | School: mats, ball carts and small gear (16 models, `docs/assets/briefs/school.md`). `SL_` prefix |
| `scripts/office.py` | Office furniture and equipment, `GO_` prefix: desks (wood and steel with a drawer pedestal, a corner desk, a conference table), a chair, a filing cabinet, a whiteboard on a stand, a **cubicle kit on a 1.5 m module** (low, high and glass-topped panels, a corner worksurface, an overhead bin with a flap, and an assembled pod), a copier (three trays and a lid that move), a desktop printer, a water cooler (door), a shredder (bin drawer), a wastebasket, a monitor with keyboard, a desk phone. Drawers, trays, doors and lids are parts in `data/interactions.json` |
| `scripts/contents.py` | Things that go inside things: 94 foods, drinks, groceries, pet treats and clothes (all real size, origin on the base), and a **Rotten** version of every fresh food for abandoned houses and the trailer park; the produce has the apple in red, green and golden (one dimpled shape, three palette colours), a banana bunch (five fingers on a crown), lemon, pear, two grapes and a strawberry; `EXPORT = False` builds them in the scene without writing files |
| `scripts/food_kit.py` | What the food is drawn with: lofts, lathes, tubes, leaves and discs on a `Food`, option groups, the hinged parts and the `Condition` (rotten) pass; `draw` turns it into a `Prop` of the asked size |
| `scripts/food_meals.py`, `food_produce.py`, `food_packaged.py`, `food_new.py`, `food_fries.py` | The foods themselves, one function each, sized in the `FOODS` table of `contents.py`; what each must read by is in [`docs/assets/briefs/food.md`](../docs/assets/briefs/food.md) |
| `scripts/appliance_*.py` | The shapes of the appliances, bathroom and heating fixtures, office and lab equipment, outdoor bins and poles, and the arcade machines (`appliance_kit.py` holds the shared solids, hinges and knuckles). `household.py`, `interactive.py`, `office.py` and `props_farm.py` register them |
| `scripts/interactive.py` | **Appliances and storage that open**: fridge, stove, microwave, toaster, washer, dryer, kitchen counter, bread box, wardrobe, dresser, nightstand, cabinet, locker, filing cabinet, safe, chest, suitcase, toolbox, medicine cabinet, fuse box, vending machine, cooler, dumpster, trash can, mailbox, each in Classic, Modern, Retro and Damaged (the Damaged ones hang ajar). Writes `data/interactions.json` |
| `scripts/emitters.py` | Lights, sounds and switches for props (a lamp's bulb and switch, a radio's sound, a fridge's hum and light, the fuse box's main breaker) and traits for the alien abilities (power, possess, jam, blackout, noisy); a table per prop, applied when the prop finishes |
| `scripts/inventory.py` | **The asset inventory** (#345, `docs/assets/inventory.md`): plain Python, no Blender, Unity or LFS objects. Lists every FBX under `Assets/Art` (not `Anims/`) with its category, size (from the Git LFS pointer) and its emitters, parts and traits from `data/interactions.json`; the Tris and Mats columns fill from `Logs/dev_world_inventory.json` (a list of `{id, tris, materials}`) when the Unity dev test world writes it. `python art/scripts/inventory.py` rewrites the table, `--check` says whether it is current |
| `scripts/audit.py` | The check to run before exporting: lists models with parts that touch nothing else (floating handles, seats above frames); with `AUDIT_CLIP = True` also the models whose parts **pass through each other** or share a coplanar face (a corn cob through its husk), with how deep; run it over the Food folder as `docs/art/food-notes.md` says |
| `scripts/build_all.py` | Re-runs the asset scripts (the groups in its `SCRIPTS` table, `ship_props` and `ship_hulls` among them) and re-exports every FBX they make (a few minutes; the home styles and interactive groups take about a minute each); needed after a palette change. `GROUPS=[...]` limits it, `WITH_CLIPS=True` also redoes the animal clips. Not in it: `ufo.py`, `gp_clips.py`, `turkey_display.py`, the animal clips unless `WITH_CLIPS=True`, and the audits; run those directly |
| `scripts/grey_cast.py`, `grey_forms.py`, `grey_clothes.py`, `grey_sheets.py` | The five Greys beside `GP_Grey_01` (`docs/assets/briefs/grey.md`): their bodies as tables, their clothes, and the pictures for looking at them. The hand of all six is `fresh_people.grey_hand` |
| `scripts/aliens.py` | The alien races of our own design that are not on the person skeleton (`GA_*`): three each of the Energy Being, Insectoid, Crawler, Synthetic Biologic, Signal Intelligence, Watcher and Phase Entity, rigged (rigid skinning) with Idle, Walk or Hover and Run or Dash (the Insectoid also Carry) **inside the same FBX**. Each race is in `alien_<race>.py`, the rig, posing and two-bone IK in `alien_rig.py`, the lofted shapes in `alien_shapes.py`; sizes and parts in `docs/assets/briefs/aliens.md`. The Mimic has its own file. The humanoid aliens are in `gp_cast.py`: Grey (a big egg of a head over a small chin, huge slanted black eyes, three long fingers and a thumb), Shadow Entity (a long head with two glowing slits, long thin fingers) and an older Reptilian and Nordic, which the site no longer uses (`reptilian_body.py`, `nordic_body.py`). Their heads and faces are in `alien_parts.py` |
| `scripts/nordic_body.py` | The Nordic (`GP_Nordic_01`), a body of its own (`docs/assets/briefs/nordic.md`): tall, long fair hair, blue eyes, a close suit that is the body's own surface. `tools/build_site_assets.py` and `gp_people.py` build it; alone, `python art/scripts/nordic_body.py` writes the GLB to `out/fresh` |
| `scripts/alien_parts.py` | The alien parts `gp_builder.py` adds when `face=`, `joints=` or `hands=` is set: a head shape per race (`HEADS`), faces made of caps that sit ON the skull (`Skull`: where the head's front is at any x and z; `dome`: a faceted cap with its rim buried and its middle proud: eyes, pupils, brows, nostrils), long fingers (`HANDS`), the hip block that covers both hip joints and the ball over each shoulder joint (the skeleton's joints are outside a narrow torso, so a bare limb opens a gap when it swings) |
| `scripts/species_critters.py` | The raccoon, opossum and skunk (heads on `farm_heads.py`'s feature lines); `species_wild.py` adds them to the wildlife |
| `scripts/species_wild.py` | The wildlife for `quadruped_builder.py`: raccoon (black mask, ringed tail), opossum (pale face, bald tail), skunk (two back stripes, big raised tail), red fox (black stockings, white-tipped tail), white-tailed deer (doe, buck with antlers, spotted fawn) and black bear (level back, tan muzzle, tall ears, a very short tail), each scaled to its real size (`docs/art/animal-notes.md` holds the research and sizes); the turkeys (tom with a wattle, beard and a tail of one plate per feather, each on its own bone, that lies folded together and flat behind him; hen with a smaller one) are in `biped_bird.py`, and `turkey_display.py` makes the tom's **Display** clip (`TurkeyTom_faceted@Display.fbx`: the tail rises 80 degrees, the feathers open from 3 to 13 degrees apart into the fan, it quivers, and folds back). Idle and Walk clips for the quadrupeds come from `gn_animal_clips.py` |
| `scripts/audit_animals.py` | The animal audit (skill `body-audit`): builds every species and checks that all the parts are there (eyes, ears, nose, tail, four legs, and the species' own: mane, horns, udder...), that each one joins the animal (a surface test), that the eyes and ears are spaced and placed right, and that the size matches the real animal (`REFERENCE`) |
| `scripts/audit_bodies.py` | The body audit (skill `body-audit`): imports each person and alien FBX (the Insectoid and the Energy Being too) and checks that the parts join (neck, arms, legs, shoes, nothing floating: for an alien the surfaces must touch), that every alien has eyes that show, and that the lengths are proportional (head, neck, arms, legs, feet); people in human ranges, aliens a little looser, with each allowed deviation written down in the script. The people are also audited **at their build and at the lightest and heaviest build the data allows** (joins, the measures of the build in `HUMAN_BUILD`, the arm clearance in the clips' poses: [`docs/art/human-builds.md`](../docs/art/human-builds.md)). It removes only the objects it imported, so it can run in a Blender file others are working in |
| `scripts/render_views.py` | Renders models (or a reference model imported to compare with) from the standard views, the same way each: the site's thumbnail angle, front, side and the other three-quarter, the whole model or `HEAD=True`, into `out/compare`, for `tools/compare_sheet.py` to lay beside the reference pictures. It puts the scene's camera, engine, resolution and render visibility back |
| `scripts/audit_props.py` | The prop audit (skill `layout-audit`): builds every prop in `props_farm.py`, `household.py`, `decor.py`, `interactive.py`, `office.py`, `ship_props.py` and `ship_hulls.py` and the bespoke variants of `home_styles.py` part by part without touching the Blender scene, and checks origin on the floor, real sizes, the front facing -Y, floating parts (1 cm), gaps between parts that should touch (1 mm to 1 cm), coplanar faces of different colours that flicker, open slots round doors, drawers and lids, parts running through each other (the handle through the head, the wheelbarrow beams) and pipes ending in the air; `WRITE=True` writes `data/prop_geometry.json` (sizes and the heights of the tops things stand on) |
| `scripts/audit_layout.py` | The layout audit (skill `layout-audit`): plain Python on `Logs/farmstead_layout.json`, which `FarmsteadLayoutDump.Run` writes from Unity: people sunk in floors, lamps off their tables, things facing or too close to walls, duplicated appliances and a washer without a dryer, pipes in the air, doors that cannot swing, empty rooms, twins, identical bookshelves. `dev/check.py` runs it when the JSON exists |
| `scripts/gp_transitions.py` | The people's one-shots between two loops: `SitDown` (Idle to Sit) and `StandUp` (Sit to Idle), 1.4 s, root still. `SitDown` ends `offset` behind the root, where the game moves it before playing `Sit`; `StandUp` starts there. The Grey, Shadow and Reptilian do not carry them yet (their next rebuild adds them) |
| `scripts/gp_seat.py` | Measures how each body sits on a 0.45 m chair (hip lift, chair place, root offset, feet on the floor or hanging, palms on the thighs), used by `Sit` and the one-shots; a game reads offset and event times from `data/sit_moves.json` |
| `scripts/gp_clips.py` | The hand-made loops every person shares (standing, looking, sitting, the six gaits, crouching, carrying), in place, with no root motion, because the Universal Animation Library's own clips are not in the repo. The speeds at scale 1 are `_people` in `data/gaits.json`; each person's own (times its size) is in the manifest. Run it directly for the Unity FBX clips `People/Anims/GP_Humanoid@<Clip>.fbx` |
| `data/ual_skeleton.json` | The 65-bone humanoid skeleton of Quaternius's Universal Animation Library (CC0), so the rig rebuilds without the download |

## Quality bar and brief

Models are **better-made low-poly** (issue #344): the shared palette and these generators, not realism, and never scanned, library or `generate_3d` models. The bar (proposed triangle budgets, bevels, hollow things hollow) is `docs/assets/asset-list.md` §2.1; the procedure is the `blender-assets` skill, "Brief before build". In short:

- **Write the brief first** (real object and variant, size, 3-5 recognisable features, palette colours, how the game uses it, moving parts and markers), kept in the category's notes file next to `animal-notes.md` and `terminal-notes.md` in `docs/art/`. Build a blockout, look at it, then add trim and detail.
- **Keep what works:** a rework never renames or replaces rigs, clips, moving parts, markers, `data/interactions.json`, ids or file names; the animals stay faceted unless the owner says otherwise.
- **Alien tech on starships (the look):** ramps, doors, hatches and landing legs telescope, extend or open like an iris, with a lit edge, and landing legs come out of a recess in the hull and end in a foot pad. Only the two part kinds the game can pose exist, `hinge` and `slide` (telescoping = several slide stages, an iris = several hinged leaves); existing parts (`ShipRamp`, `ShipLeg_N`) keep their names and kinds. A part that scales or shrinks needs a Unity change first: #364.
- **Vehicle lights are emitters at their real positions** (`emitters.py`), and each `Light_` becomes a real Unity Light, so only the headlights (front, aimed forward), red tail and brake lights (rear) and the light bar of police and ambulance liveries are `Light_` markers; indicators and the plate light are glow only (emissive palette colour). Not one point in the middle.
- **The United States is the reference** (ambulance types, police liveries, signs, appliances, packaging). Other regions are #346 (`needs-decision`): do not build them.
- **Reference images and models are looked at, never traced, copied or committed.**
- **Loft shells, do not box them** (road vehicles, first batch #358; the rest of the vehicle list, second batch #357, uses the same helpers): a body is lofted from cross-sections (hood, cowl, tail), the glasshouse has slanted pillars and wheel arches, wheels have a rim, dish and cap; measured 1,500-1,850 triangles per car. Run `audit.py` after: its bounding-box test misses a gap hidden by a large part, so also look.
- **A Damaged variant drops small parts at random** (`props_lib.damage`): a chain such as a mirror arm and head must be one part, and structural parts (wheels, legs, links) must be protected with `keep_solid`.

## Adding an animal

1. Add an entry to `scripts/species.py`: body and head cross-sections, the two leg profiles, the tail, a colour
   function, and an `extras` hook for horns, ears, udders and so on. Copy the closest species and change the numbers.
2. `gn_animals.py` with `SPECIES_LIST = ["yours"]` builds both styles and exports them. Look at it, adjust, repeat.
3. `gn_animal_clips.py` with the same list makes its walk and idle (and, for a dog, trot and run: `CLIPS` picks which; `EXPORT=False`
   only reports). The walk solves each hoof onto the ground, so
   it needs no hand tuning, but it caps the stride to what the legs can reach.

**House style: `faceted`** (flat, hard-edged, no subdivision), matching the Quaternius packs (CC0, about 300-400 verts,
quads, 2-3 flat colours). Everything builds faceted by default. A rounded `smooth` variant exists
(`STYLES_LIST = ["smooth"]` for animals, `STYLE = "smooth"` for people) but it was judged not to look right and is not exported.

| | faceted | smooth |
|---|---|---|
| Animals | 8-sided body, 6-sided head, 5-sided legs, flat shaded: about 400-700 tris | 12-sided, subdivided 1-2 times: 3,000-4,500 tris |
| People | 6-8 sided limbs and torso, flat shaded: about 800-900 tris | subdivided once: about 3,500-4,000 tris |

## Adding a person

Add a recipe to `RECIPES` in `scripts/kit_cast.py`: a base body, a build, a skin and a list of pieces from the wardrobe (`kit_wardrobe_*.py`). Name its paint parts (at most six) in `data/part_names.json`, which also gives it the skin, hair and clothes presets. The people share one rig, so the same clips play on every one of them. `scripts/gp_people.py` (the `people` group of `build_all.py`) exports them.

## On the farm

`Assets/Editor/FarmsteadArt.cs` puts these models on the Farmstead graybox when you run `Tools > <game name> > Build Farmstead Layout`
(or Auto Setup Scene). The graybox primitives keep every collider, so the NavMesh and `FarmsteadSelfTest` do not change; the model hides the
primitive's renderer and stands in its place (`Dress`). Fences, the cover groups (bushes, boulders, stumps, dead trees in `FarmsteadLayout.CoverGroups`) and the set dressing in
`FarmsteadLayout.ArtProps` have no colliders, except the boulders and the tractor (cover you can bump into; the NavMesh goes round them). The ground, roads, drive, yard and cornfield soil use the tiling `Tex_*.png` from `ground.py`.
If a model or texture is missing the graybox stays visible and one warning is logged. Add a prop by adding a row to `ArtProps`.

The building interiors are furnished the same way: `FarmsteadBuildings.cs` lists each piece (`At` centres it, `Back` puts it against a wall, `Hang` mounts it at a height; models are found by file name, and the footprint and collider come from the model itself), and `BuildingGenerator` stands the model on it. A missing model leaves a grey box.

## Facing and axes

Everything is modelled facing **-Y**, +X is the character's left (`_l`), Z up, feet on z = 0 (it arrives facing +Z in Unity). Static meshes export
with transforms baked in; rigged ones do not (baking rotates bones), so check Bake Axis Conversion on import in Unity.

Every exported model carries two empties, **`Socket_Front`** and **`Socket_Back`**, just outside its front and back faces (added by
`export_fbx`). Place a prop against a wall by lining its `Socket_Back` up with the wall; stand a person or open a door at
`Socket_Front`. Wall-mounted pieces have their origin at the centre of the mount.

## Variants

Most categories come in several versions made from one definition, not drawn twice: furniture and decor in Modern, Retro and Damaged
(`home_styles.py`); buildings in skins and New/Damaged; cars in paint jobs and New/Damaged; fresh food in Rotten; interactive props in all
four styles. A variant is a colour remap (`props_lib.THEME`) plus, where the shape differs, its own function; `Prop.damage()` makes
anything look neglected (missing small parts, grime, tilt) with a seed so the result is the same every run.

## Interactive props

`interactive.py` builds props whose doors, drawers and lids are **separate child objects with the origin on the pivot**, named for their
role (`Door`, `DoorL`, `Drawer1`, `Lid`...). Unity opens a part by rotating (hinge) or moving (slide) that transform about its own origin.
`data/interactions.json` lists each part's `kind`, `axis`, `pivot`, `limit` (hinge: degrees to open, the sign is the direction; slide
and lift (a lift car):
metres, negative is out the front) and `rest` (the exported pose, 0 = shut), plus each **slot**: an empty called `Slot_<name>` marking where
loose items go (a fridge shelf, a wardrobe rail, a drawer floor). A slot's position is the surface an item's base sits on, its size the room
above it, and a slot with a `part` rides on that part (parent the spawned item to the drawer). The items are the models from
`contents.py` and the small decor, spawned by game code. The axes in the JSON are Blender's; Unity's axes differ (a rotation about Blender Z is
about Unity Y, and handedness may flip the sign), so try one prop in Unity and the rest follow.
**Lights, sounds and switches.** Props also export `Light_<name>`, `Sound_<name>` and `Switch_<name>` empties, listed under `emitters` in the
same JSON with what they do (colour and range, which clip, how far the noise carries, what a switch controls and who may use it), and `traits`:
`power` (the fuse box turns it off), `possess` (an Energy Being can take it over), `jam` (an Energy Being can jam it), `blackout` (a Shadow Entity can
switch it off), `noisy` (its sound alerts humans). They come from the table in `emitters.py`, keyed by the prop's base name, so every style of a
prop gets them (the Damaged ones are marked `working: false`). Nothing plays or lights in Blender: in Unity `Assets/Scripts/Props/PropRuntime.cs` does it. `Assets/Editor/PropRuntimeSetup.cs` reads this JSON when `FarmsteadArt.Place` stands a model on the map, converts it to Unity's axes and bakes it into a networked `PropRuntime` on the model (lights from the `Light_` empties, an `AudioSource` for each `Sound_`, an aimable point at each `Switch_`, doors, drawers and lids that swing or slide, the traits for the abilities); the server decides whether a lamp is on or a door open and every machine shows it. A sound's `event` is `Resources/PropAudio/<event>` (missing = a generated placeholder tone in the editor, silence in a release build). Changing this file needs *Build Farmstead Layout* to re-bake the props. Cars are not in the JSON yet: `PropRuntimeSetup` gives every car an alarm in code (move it into `emitters.py` when the art side wants it).

To add a prop, write a function in `interactive.py` with `door()`, `drawer()` or `lid_back()` for the moving parts and `p.slot()` for the slots. A lidded container with no door or drawer on its front (cooler, bread box, chest, suitcase, dumpster) must call `shell(..., top=False, front=True)`: `shell()` leaves the front open for doors, so without `front=True` you see straight into the box. `front=True` also protects every wall of the shell from `Prop.damage()` (`keep_solid`), so a Damaged one is still a closed box (the lid hangs ajar, the grime stays).

## Humanoid clips

Quaternius's Universal Animation Library (CC0, 43 free clips: idle, walk, jog, sprint, crouch, sit, drive, push,
interact...) plays on our humanoid because it shares the skeleton in `data/ual_skeleton.json`. The clips themselves
are not in the repo (22 MB). Download `Universal Animation Library[Standard].zip` from
<https://quaternius.itch.io/universal-animation-library> (free, "No thanks, just take me to the downloads") if you
need them in Blender; in Unity, import its FBX and use a Humanoid avatar.

## Unity import checklist (done: `Assets/Editor/ArtImportRules.cs` applies all of it)

Found while assembling a test room in Blender from the exported FBX files (walls, floor, furniture and decor all lined up at the right
scale, so the round trip works):

- **The palette texture needs Point filtering and no mipmaps.** Each swatch is only 4 px, so with the default bilinear filtering and mip
  maps the colours smear into their neighbours at a distance (the test room's walls showed stripes until I forced nearest-neighbour).
  `ArtImportRules` sets `GlobalPalette.png` to Filter Mode: Point, Generate Mip Maps: off, Compression: None on every import, so a
  re-export cannot undo it. Ground textures tile (Repeat); decals clamp and use alpha as transparency.
- **One shared material.** Every FBX references a material called `GlobalPalette` with that texture. Remap it to a single URP Lit material
  (smoothness low) rather than letting Unity create one per file. Run `Tools > <game name> > Set Up Art Materials` once (it
  creates `M_GlobalPalette.mat` and re-imports every model); the importer then applies the remap to each FBX on import.
- **Transparent parts use a second material.** A face painted with a `clear_*` swatch (`clear_glass`, `clear_brown`, `clear_green`; `GLASS_PREFIXES` in `common.py`) is put on `GlobalPaletteGlass`, the same texture at 0.4 alpha and blended, when the model is exported (`sync_materials`), so a model with a window, jar or wing has two materials and any other has one. In Unity, remap it to a second URP Lit material set to Transparent. The smoked swatch `clear_smoke` goes on a third material, `GlobalPaletteSmoke`, at 0.78 alpha (dark windows with only faint shapes behind); remap it like the glass one, with little reflection. The older `glass*` swatches stay solid (the car windows); pick a `clear_*` one to make a part see-through. The web viewer draws it without depth writes and clicks through it to a door behind.
- **Axes.** Static meshes are exported with the axis conversion baked in; rigged ones are not (baking rotates bones). Check that both come in
  upright with scale 1 and that rigged ones have no stray -90 degree rotation (turn on Bake Axis Conversion if they do).
- Humanoid rigs: everything under `People/` imports as Humanoid and the avatars map cleanly; animal and bird rigs use Generic.
  Clips named `@Idle`, `@Walk`, `@Trot`, `@Sit`, `@Run`, `@Carry` and `@CarryOne` loop (and so do the clips of the `GA_` aliens); the People clips also get the root's height, position and turn baked into the pose. The Insectoid is a Generic rig whose avatar is created from its own model (`ArtImportRules` has a rule for `GA_Insectoid_01.fbx` alone; the rest of `Aliens/` has none), and Unity names its clips `GA_Insectoid_01_Rig|Idle`, `|Walk`, `|Run` and `|Carry`. It has no `Socket_Front`/`Socket_Back` empties.
- Floors: the kit's floor pieces have their origin on the walking surface (the slab hangs below), so furniture and walls placed at z = 0
  stand on them.
