---
name: blender-assets
description: How the models in khanjal/iron-raptor-lowpoly are made and checked (Python scripts in art/ driven through the Blender MCP, exported to out/ as FBX and GLB, shown by the site/ browser): the conventions, the sign rule that tilts parts the wrong way, the brief before a build, the checks that catch floating or hollow-looking parts, gaps and clipping between parts, animation clips (loops that must close, limbs through bodies, foot slide), moving parts and markers, and what has to be re-run after a change (GLB, thumbnail, manifest). Use this whenever creating or changing a model, variant or palette colour under art/, when a model looks wrong in the browser or an engine (flipped, floating, upside down, hollow, z-fighting, gaps), when a clip hitches or bobs, or when re-exporting models.
---

# Making and fixing models (art/)

Models are code: Python in `art/scripts/` run inside Blender through the Blender MCP, exported under the output folder (`out/` by default, `LOWPOLY_OUT` or `common.configure(out=...)`), then shown by `site/`. Read `art/README.md` for the file list and the README for the pipeline; this skill is what is *not* obvious from them, mostly learned from mistakes in the game repo this was extracted from.

Adapted from the `blender-assets` skill in the game repo (Unity, Git LFS and `.meta` parts removed; GLB and the site added).

## Running scripts

- `runpy.run_path(path, run_name="__main__")`: always pass `run_name`; most scripts build only under `if __name__ == "__main__"`, so without it they import and do nothing. Options go in `init_globals` (e.g. `{"SPECIES_LIST": ["goat"]}`, `{"GROUPS": ["props"]}` for `build_all.py`).
- GLB is only written when asked: `common.configure(formats="fbx,glb")`. `only={...}` limits the exporters to some names; `prefix=` keeps a build from replacing same-named collections in a Blender file other work shares.
- A long run (buildings 50 s, cars 70 s, home styles 90 s, interactive 2 min) makes the MCP call fail with "No data received" while Blender carries on and finishes. Do not re-run: look at the scene (`get_scene_info`; the last object built is active) or `git status`. Run the heavy groups one per call.
- After changing `common.py` (palette) or `props_lib.py`, rebuild everything that uses it: `build_all.py` re-exports the FBX files (it does not cover `insects.py`, `office.py` or `sports.py`), and the site's GLBs come only from `tools/build_site_assets.py`, so run every `BUILD` group of `tools/catalog.py` (one per call), then `make_manifest.py`, the thumbnails and `check_site.py`. The scripts reload their imports.
- Do not run two renders or build a second scene in the shared Blender (`temp_override` closed the connection twice). Thumbnails are rendered by the site's own viewer, not Blender.

### On GitHub instead (`tools/gh_blender.py`)

A committed script can run on a GitHub runner with `bpy` 5.2.3 (free on this public repository, workflow "Blender job"): `python tools/gh_blender.py <script> [--outputs <folders>] [--parts N] [--graphics] -- <script's arguments>`. The branch must be pushed and must contain `.github/workflows/blender-job.yml`: merge `main` into an older branch first. Files the run wrote under `--outputs` come back into `out/gh/<id>/` (kept on GitHub for 3 days).

- **Use it** when this computer's queue is long: builds (`tools/build_site_assets.py --outputs site/models out/meta -- --groups bld_shed,farm_bucket`, or `... -- --groups people --only farmer` for one of a group; `out/meta` brings back the facts for the manifest), measurements (`tools/clip_check.py -- site/models/<id>.glb`), pictures (`art/scripts/film_strip.py --outputs out/film --graphics -- <glb> out/film`; `--engine cycles` needs no `--graphics`). A run takes about half a minute to set up, at most 30 minutes (a script still going after 27 is stopped, and what it had written comes back); `--parts` gives each copy `PART=i/N` (`build_site_assets.py` then takes every Nth of the asked groups, or of all of them; tried with two parts on a runner).
- **Uncommitted trial scripts**: `python tools/gh_blender.py out/try.py --with out/try.py out/helper.py --outputs out/shots`. It commits the pushed head plus just those files through a temporary index (your index and branch stay as they are), pushes it to `jobs/<id>`, runs it and deletes the branch, after a failure too; no workflow starts on that push. **This publishes them**: the files (the commit stays reachable by its hash for a while after the branch is gone), the script's arguments, the log and the returned files are all readable by others. It refuses private paths, email addresses, this computer's user name and what looks like a token, naming the line; that catches mistakes, so still read what you send. Text files only (`.py`, `.json`, `.txt`, `.csv`, `.md`) under `art`, `out`, `tests` or `tools`; the script must find the repository from `__file__`, not by a drive path.
- **Stay local** for a quick look while drawing, anything that needs the Blender window or the MCP, anything that must not be published, or a script that takes its settings only through `init_globals`.
- **What comes back** from a build has the committed files' geometry and clips, but not their bytes (another glTF exporter version): copy a model into `site/models/` only when you changed it, never to tidy up.

## Brief before build

Style: **better-made low-poly** with the shared palette and the Blender generators; not realism, and no scanned, library (Poly Pizza, Sketchfab, Poly Haven) or `generate_3d` models (wrong style, no rigs or markers, and the licence is the project's own; see LICENSES.md). Third-party material needs an entry in `CREDITS.md` first.

For every new or reworked model, write down before any code (use the `asset-brief` skill; the brief goes in `docs/assets/briefs/<category>.md`, and the PR description links it):

1. **Which real object, which variant**, and why (a wedge or a wheel of cheese; a Type I or Type II ambulance). **An existing id keeps its variant, name and file name.**
2. **Real size** in metres. For a fantasy or sci-fi thing with no real counterpart, the size is the project's choice: pick it from a real animal or object it resembles and write the reason in the brief.
3. **3-5 features that make it recognisable**, and the low-poly direction (`asset-brief` step 3): what the model pushes past the real numbers, and its colour blocks.
4. **Colours** as palette names (`common.PALETTE`), never RGB.
5. **Pivot and use**: where the origin goes decides how people place it.
6. **Moving parts and markers** (`hinge` / `slide` only), and their `interactions.json` entries. Keep what already works (rigs, clips, parts, ids, file names).
7. **Parts table**: each part's size, centre and what it attaches to (see "Parts, fit and clipping" below).

Reference pictures: look at the real object and at other people's low-poly models of it, viewed and never saved (`asset-brief` step 3: what they push past real proportions, how the colour sits in blocks) for direction; describe what you learned in words; never trace, copy or commit an image or a model. The one exception is a side-view silhouette of the real thing (an animal's, say) saved in the git-ignored `out/reference/` for `tools/silhouette.py`, which lays the model's outline over it: prefer CC0 or CC BY sources (PhyloPic gives each image's licence), note the source next to it, and never commit or copy it into the repository. A worktree has its own `out/reference/`: copy the picture there.

**Build order:** (1) blockout of the main shapes at the right proportions, and `look` at it before adding anything; (2) secondary features (bevels, trim, handles, feet, seams, wear; not bevels on the 3 m grid kit pieces, which must butt without a groove, nor on the faceted animals and people); hollow only what anyone can see into or put something in; (3) small details with the triangle budget left. Check from four angles and at 10 m, then against the brief: size, front faces -Y, pivot, palette-only colours, triangles, markers.

## Matching the references (asset-brief step 3)

What a model is judged on is a sheet: the references in one row, **the model as it was before the change** in the next, and the change in the last, at the same angles and the same size. Not a description of any of them, and not the change on its own or next to the previous trial only.

1. **The reference card first** (asset-brief step 3): the owner's references, measured into ratios, agreed before anything is built.
2. **Start from the committed model**, and keep it on every sheet. Prototype in Blender in a script under `out/` (git ignores it), next to the committed model; a trial that is not better than it is thrown away, not built on.
3. **The sheet, every round.** Render the committed model, the trial and any reference models with `art/scripts/render_views.py` (the thumbnail angle, front, side and the other three-quarter, the whole model and `HEAD=True`), then put them with the reference pictures with `python tools/compare_sheet.py --row "References" ... --row "Before" ... --row "After" ...`. Look at the whole sheet before anyone else does, and say first whether the trial is better than the committed model, then row by row what still differs from the references.
4. **One change per round**, the biggest difference on the sheet first, and keep it only if the sheet shows it is better than before. Shape before detail, colour last.
5. **Check it at 256 px.** The site's thumbnails are that size, from the front-left. A detail that reads in a close-up can vanish there (forward-facing eyes, eyes set in sockets did); a face is judged at both sizes.

**What went wrong on the cat (issue #125's pets rework), so it is not repeated.** More than a dozen rounds of trials, each fixing what the last round's look or the owner's words pointed at and each judged against the round before it, ended worse than the first pass they started from; the owner saw it, the session did not, because no sheet carried the first pass. In particular:
- *A decimate "facet pass"* (subdivide the lofted parts, collapse them to a share of their faces) does not give the references' look. Their facets are a few deliberate planes that follow the form, in one light colour, and read through light; random small triangles, each painted by the coat's rules, read as noise and dirt (speckled stripes, scattered white). It was removed.
- *Eyes in sockets* came out small and dark at thumbnail size, the brow's shadow swallowing them; the first pass's round eyes with a black pupil read better there. *A short flat face* with forward-facing eyes lost the eyes from the three-quarter view.
- *An upright neck* made the head small and stuck on a column; the references sit, and a standing cat is not a sitting one with its head lifted.
- What held up: the ears' height measured above the crown from the owner's reference models (ours were three times too tall), coat-coloured ears with a smaller pink inside, and the white kept to the chin and chest.

**Who designs it.** A design pass for a new body shape (a head, a body plan) can go to the strongest model available, as a sub-agent given the code, the references and the card, not this session's earlier attempts, and its result goes on a sheet with the committed model like any other trial.

## Conventions that bite

- A model faces **-Y** in Blender (arrives facing **+Z** in a GLB and in Unity), origin on the floor at the centre of its base, 1 unit = 1 m. Wall-mounted pieces have the origin at the mount's centre.
- One shared palette (`common.PALETTE`, **append-only**: indices are baked into the UVs of every exported model). Colour names, not RGB. Variants are a colour remap (`props_lib.THEME`) plus own shapes where needed, never a second copy of a model.
- **The sign rule** (a rotation `rot=(rx, ry, rz)` is degrees, Euler XYZ, right-handed). Rotation about X by +θ moves a point at offset `dy` along Y by `dz = dy·sinθ`: **positive X rotation lowers the -Y end of a part that extends towards -Y** and raises the +Y end. Rotation about Y by +θ lowers the +X end. Roof halves, ramps, handles, hoods and porch roofs were built backwards six times. Never trust the sign; look at it. For a beam between two points use `props_lib.rod(p, colour, a, b, w)`.
- `Prop.box(taper=)` scales the **top** face: `taper < 1` narrows the top, `taper > 1` widens it. A bucket wider at the rim needs `taper > 1`.
- Hollow things must be hollow if anyone can see inside or put something in: floor + walls (+ roof) with openings (`wall_run(..., fill=False)`), not a solid box with a dark patch. A part that moves (door, lid, drawer) is a separate object with its origin on its pivot: `with p.part(role, pivot=..., kind="hinge"|"slide", axis=..., limit=...)`.
- Things that must be see-through (a fence, a grille) are thin bars, not a panel; a palette swatch named `clear_*` goes on the blended glass material.
- **Glass is a `clear_*` swatch** (see-through and glossy) wherever something is behind it: oven, microwave, washer and vending doors, canopies, car and house windows with a room behind, jars, bottles; put real contents behind it. The solid `glass*` swatches are only for screens and panes with nothing behind.
- `Prop.damage()` puts grime only on flat, uncovered upward faces and re-seats the prop on the floor only when it tilts it.

## Check it before you export

1. Look: lay the objects out and `look` at them from a 3/4 angle (several models per image). Slopes, hinges, handles, hollowness, which way things face.
2. `art/scripts/audit.py` lists models with parts that touch nothing (floating handles, seats above frames). `audit_props.py`, `audit_animals.py` and `audit_bodies.py` cover props, animals and people (`audit_layout.py` needs a layout dump from the game's Unity project and does not run here). Fix the real ones; loose items (logs on the ground, books) are expected.
3. Re-import one exported file into Blender to check hierarchy and pivots survive (the FBX importer adds a 90 degree X rotation to the root; that is normal).
4. Look at it in the site's viewer (below). Things fine in Blender can be wrong in glTF (axes, pivots of moving parts).

## Parts, fit and clipping (every model)

Write the parts down before any code, as a short table in the brief or the script's docstring: **part, size (w x d x h, m), centre or origin, what it sits on or attaches to**. Sizes come from the real object (the brief) and positions from the parts they touch, not from numbers typed twice:

- Derive a position from its neighbour (`top = base_z + base_h`, `x = wall_x - t / 2`), so changing one size moves everything that depends on it. A literal that has to equal another literal is a gap or a clip waiting for the next edit.
- **No gaps.** Parts that should touch must touch or overlap slightly (a leg into the seat, a handle into the door, a neck into the head, a roof into the walls). A visible sliver of background between two parts is a bug even when each part is right.
- **No visible clipping.** Faces that are coplanar (flush boxes, a decal at the same depth, a lid exactly on a rim) z-fight; a part that pokes out through a surface shows as a spike or a hole. Overlap that is hidden inside another part is fine and is how things are joined; overlap that shows is not. Sink a joint by its own thickness, and give every thin plate its own depth. How far apart surfaces stay, stickers and painted markings included: "Flicker and shared planes" below.
- **What stands on a skin still shows when the skin folds.** A spine scale that is proud at rest can be swallowed where the neck or back bends: its tip must show in every clip (`test_the_spine_scales_show` in `tests/test_reptilian.py`).
- Check it with numbers first (`audit.py` (its default run is only a rough bounding-box check for floating parts with a 2 cm margin; with `AUDIT_CLIP=True` it also finds clipping, coplanar faces and parts that miss each other by more than 2 mm); `audit_props.py` (its `gap`, `coplanar` and `reveal` tests: parts 1 mm to 1 cm apart, flickering faces of different colours, an open slot round a door, drawer or lid), `audit_animals.py` and `audit_bodies.py` each cover only their own scripts (props, furniture and office pieces, four-legged animals, people and aliens), so anything else (tools, office, sports, vehicles, buildings, food, insects) has only `audit.py`; or a bounding-box check of the parts against each other: touching, inside, intersecting), then with `look`: four angles, a close view of every joint and a view from below and behind. What is small in the full view is what shows at the joints.
- **Whatever a player or user moves is a part** (flipper, joystick, pedal, wheel, shifter, trackball, gun, ball in a return), not fixed geometry. Pivot it where the real one turns, on a knuckle or point that stays within 1 mm of its seat.
- **Where a ball rolls, let balls go all over it**, not along the paths you meant it to take: `tests/test_arcade_paths.py` rolls a simulated ball downhill over the built GLB from hundreds of starts and fails where one stays. Close the space under any ramp or ledge lower than the ball, and leave no notch where two slopes meet.
- Moving parts are **swept over their whole travel against every other part**, not only the body and not only at both ends. Look hardest at the ends (a door open as well as shut, a lid up, a drawer out) **and the first tenth**, where a hinge blade cuts its post, a hasp's bar meets the staple in it, a latch bar is driven through its keeper (shut, and in the first 2 cm: a latch that holds has to lift first, as a part of its own riding on the gate) and a lid's edge starts inside the hinge block (`tests/test_street_joints.py`): they clear the body, do not pass through a neighbour, and stay attached to their hinge.

## Animation (every clip)

The same rules hold in motion, and a clip has its own ways to go wrong:

- **The loop closes.** The last key equals the first, in the GLB, not only in the Blender action (`tests/test_glb_clips.py` checks the rotation and translation channels of every clip in `site/models/` and fails otherwise; a clip that is deliberately not a loop, such as a door that stays open, needs an exemption in the test). Key every clip on a rig with no other clip live (`stash_clip`, called by `tools/build_site_assets.py` after each clip is keyed, leaves its track muted, and the exporter writes muted tracks; unmute one to play it in Blender): a live track overrides the pose the next clip's keys are read from (issue #95).
- Reset every pose property (location, rotation **and scale**) between frames: setting a bone's matrix leaves a little scale behind that adds up over a loop (Sit's pelvis ended 4 mm from where it began). `gp_clips.reset` does this; `insect_anim.reset` does not yet.
- **No clipping at the extremes.** Pose the rig at each key and at the extreme of each swing (a stride at full reach, an arm fully raised, a wing at the top and the bottom of its stroke) and look: limbs do not pass through the body or each other, a foot does not sink into the floor or hover, a wing does not go through the thorax. A new test takes every frame, not a sample.
- **A spinning part is keyed no more than 30 degrees apart**, or it cuts across the turn, stalls or runs backwards (`tests/test_review_lessons.py`).
- **Joints stay joined.** At every frame the parts that touch at rest still touch (no gap opening at the shoulder, hip, neck or wing root). A rotated child bone keeps its distance from its parent's pivot, so measure the distance between the two pieces' surfaces (each vertex to the other piece's surface, as `audit_bodies.py` does for the arms) at the extreme frames, not between the pivots.
- **Ground and travel.** Planted feet stay down and still (limits under "Feet, walks and clips" below; `quadruped_walk.py` prints the drift in Blender's console when a clip is built; insects need a measurement of their own), the body keeps its height above the ground, and the clip's speed matches the model's size.
- **Motion is the right size.** A bob or sway is measured against the model, not the world: millimetres on a small insect look huge once the viewer frames it (issue #96). A body that a real animal holds still stays still (a bee's, a fly's; a butterfly's does move a little).
- Check the exported GLB, not only the Blender scene: open it in the site's viewer and watch the loop wrap several times. Say which clips you watched.

## Is it like the real thing? (every model, before you report it)

The checks above find gaps and clipping, not a model that is wrong as a thing, and thumbnails hide it: whole groups were approved from small pictures and then sent back. Render every model at 500-700 px from the front-left, **straight from the side**, the back, above, and inside or below where someone can look (`render_views.py` with `SIZE=640` gives the front-left and the side; `look` or a small headless render the rest), and answer for each one:

**How is the real one built, held, hung up, opened, loaded and used, and does this one work that way?** What would someone who owns one call wrong? Failures so far: coats beside their hooks, boots with no opening, a toy truck without axles, a drill that tips over, a claw that cannot reach the prizes, balls larger than the holes, a calendar with five weekdays, pilots with no view out, a sliding door through its own wheel, a pinball table with no shooter lane or walls, an air hockey goal with nowhere for the puck to go, skee-ball holes painted on a solid board, appliances with no lead, hose or pipe, a ball wedged under a ramp or in a notch at a target board's foot, flippers and joysticks one mesh with the cabinet, a monitor standing off its cabinet, a sink trap out of the back.

Then go through the themes below.

### Real thing and real size

- **A game or machine that moves something is built from the real layout**, and the thing is rolled along its paths through the built GLB (`tests/test_arcade_paths.py`, see "Parts, fit and clipping"): fix a fault by laying it out again, not by patching.
- **Things that turn or wind have a real direction** (storms, screws, clocks, snail shells): look it up and test it; both Earths' cyclones were built mirrored (`tests/test_planets.py`).
- **A thing opens towards its user**: a lid lifts from the user's side and hinges on the far one, a door swings out of the way. Decide first where the user stands (behind a serving counter, not the front). Add each new serving counter or case to `tests/test_opens_toward_user.py`.
- **What couples is tried coupled**: a semi trailer on a tractor's real fifth wheel clears the cab at 0, 45 and 90 degrees either way (`tests/test_roadside.py`, `test_coupled_trailers_turn_clear_of_the_truck`). An arm that rises, extends and turns (a fire ladder) is swept through all three against the cab and body, and what stows or deploys (outriggers) is stowed well clear of the ground, reaches it when out, and its sliding halves stay joined (`tests/test_rescue.py`).
- **A tray or shelf reaches both ledges**, bearing on each runner by at least 5 mm (`tests/test_school.py`, `Fits`).
- **A spring or coil shows** its loops, clear of what it hangs beside, and tapers into both ends.
- **A size is measured from vertices, and an FBX is read back.** A turned mesh's own box reaches past the mesh (17 sizes were up to 11 cm too big), and Blender's FBX exporter displaces a part hung on another part (`tests/test_model_sizes.py`; `tests/test_fbx_export.py`, needs `bpy`).
- **Look at the exported GLB, not only the scene.** The exporter splits faces its own way: a face with a point on one of its straight edges came out with a hole that no Blender render showed. Triangulate such faces in the script, and compare surfaces by the mesh's loop triangles (a bent quad has two shapes).
- **A hip marker is 7-9 cm above its cushion**, the same in every model (`tests/test_vehicle_marks.py`, which also holds stripes and checks flush).
- **Each part has its real size, not only the whole.** A right longest side hid a probe's dish a fifth too wide, a record three times too big and a short telescope tube (`test_each_part_is_the_briefs_size`, same file).
- **A correction does not push a part into another.** A leg turned up off the floor can be turned into the body: judge the finished frames, not the pose before the clean-up (`clips_dog_rest._axes`); and a step search ("raise 2 degrees until clear") makes a tip tick, so bisect to the least angle.

### Markings, patterns and paint

- **Markings are colour in the surface, never blocks on it.** Spots, stripes, labels, print, dials, stitching, tape: split the face and colour the inner polygon (no height, shared vertices). Helpers: `inlay` in `fresh_vehicles.py` (flat panel); `appliance_kit.painted()` (flat face, holes included); `ship_kit.inlay` (takes the box `p.box` would and colours that patch of the surface under it; `tests/test_ship_marks.py`); `fresh_mesh.Skin.inlay` (bending surfaces); `pet_shapes.paint_stripes` and `pet_shapes.emboss` (animals). Look from the side, which shows what the front hides (an orb-weaver's spots, a doll's mouth, a battery's label, a fuse box sticker 6 mm and a record label 3.5 mm proud; `FlushStickers` in `tests/test_flush_marks.py`).
- **A part that does stand proud** (lamp, grille bar, strap) has sides back to what carries it (`tests/test_vehicle_flat_parts.py`).
- **Writing on a round body is cut into its own surface**: give a tank a flat facet and cut the word into it, never a raised slab (`test_the_tankers_word_stands_on_no_slab`).
- **A marking follows its own outline, not the mesh grid** (that looks like pixels), and is **cut into the skin's own faces**: a strip laid nearly flush lets the skin poke through in ragged bits, a flat plate over a twisted face pokes through more on one side (`pet_shapes._lined_ear`). Look at every striped or spotted animal from the side.
- **Two cuts through one level edge are two points**, and both faces beside a cut edge get them: a split point is remembered by where it is in all three coordinates, not by its height, or a second line throws a sliver across the surface (`fresh_mesh.Skin._split`, `tests/test_fresh_mesh.py`); and a `where` that lets an inlay cut one face but not its neighbour leaves a point on the neighbour's edge, which opens as the two bend apart (`tests/test_skin_seams.py`). Look at every inlay for a sliver outside its outline.
- **Cutting must not shatter the skin.** Cutters over cutters leave thousands of slivers at three times the weight: one outline per patch, corners snapped to the skin's, the faces under it made anew, then count triangles (`tests/test_clean_mesh.py`). A cut passing near a corner, or an n-gon fanned from a corner with a point on one of its sides, does the same: mend the finished shell without moving its other diagonals (`sea_tidy.py`; `tests/test_sea_life.py`, `CleanSkins`).
- **Patterns mirror left to right** unless the real one does not. Check the middle face index: a loft whose vertices sit at half steps has its top face at `n - 1` (face `j` mirrors `(n - 2 - j) % n`); one step off put a stink bug's bands on one side.
- **A colour template changes every zone that shows**, or is named after the part it changes; a zone left in the base colour (a third stone, a second lichen tone) reads as a fault (`tests/test_paints.py`).
- **A paint part paints what its name says.** Render each part alone in a loud colour: a swatch shared with another place (a holdfast's bark on three fronds, a foot line that is the whole underside, an "Upper half" on the bottom) makes the name a lie. Rename it or give those faces their own swatch (`tests/test_sea_paints.py`, `misplaced`).
- **Clothes presets reach all the clothes and nothing else.** A swatch shared between a face mark and a garment (a lash line in the lining's color) recolors the face with the clothes, and a garment in no part stays as it was: every piece of clothing is in a part (`tests/test_nordic_paints.py`) and no lash swatch is in any (`tests/test_review_lessons.py`).
- **`decor_shapes.paint` does nothing on an `appliance_kit` surface** unless the colour is given as `common.swatch_index(name)`: look for the mark in the built model.
- **What lies on the top stays on the top.** Grass or snow given to a whole loft also paints its back wall and underside: colour only upward faces and the lip that hangs over (`tests/test_terrain.py`).

### Signs, writing and emblems

- **No protected or borrowed emblems.** The red cross, crescent and crystal are protected by law (a hospital's sign is a white H on blue). Compare an invented emblem, shape and colours together, with the real brands of its kind: a shell, a star in a ring or a winged mark on a pump or grille reads as theirs.
- **A figure is read, not just drawn**: number marks are thick enough for thumbnail size, inside their plate, and like figures told apart (`test_the_coil_loops_and_the_figures_are_told_apart`).
- **Writing reads from each side.** Give a two-sided face its writing once, in its viewer's left-to-right, never mirrored again for the back (`face_plate` already turns u round); an arrow or lopsided outline points the same way in the world from both sides. Look from behind and the sides (`tests/test_mirrored_writing.py`: add a new model's text to its table).
- **A post stands behind what it holds**, never in front of a sign's plate or through a panel.
- **A small display piece reads by its black outline, at 256 px**, not by colour or facets (a creased grey cone read as a wizard's hat, a creased cap as hair). Give it its own cues (a folded rim, aerials, the head under it), and look at the outline alone.

### Faces and heads

- **Judge a head's profile** straight from the side against the real proportions; other views hide it. A canine head is one wedge: cheeks and brow run into the muzzle (not a tube on a ball), the jaws meet (the lip line is paint, no daylight), the eye sits on the skull behind the stop, an upright ear is a triangle.
- **A face is one shape, not parts stuck on it** (lumps read as paw toes, an overhanging nose as a beak). Loft one blunt muzzle, cut the mouth in as one line from corner to corner (joined, mirrored, clear of the nose; a separate dash floats), keep the nose foremost by only a few mm with lips and a soft chin just behind, and seat each ear's foot inside the skull (`tests/test_cat_faces.py`). Judge it large, from front and side.
- **A shut eyelid is flat, follows the face and is lit like the head**, not a ball; open, it stays hidden inside the head. Its lash line contrasts with the lid in every color preset (tested today only for the farm animals, the fox and the cats, `tests/test_dog_eyelids.py`: look at the rest), and the lash line's swatch is in no paint part (`tests/test_review_lessons.py`).
- **A fixed upper lid has no slits or slivers**, and no eye shows through it.
- **A pad is a swelling, not a ball, and a body does not end in a disc.** Whisker pads and lips are the muzzle's own rings drawn out, coloured in the skin; a blunt end closes in shrinking rings; a ridge or turned corner fades in over two stations or reads as a ledge (`tests/test_sea_life.py`: `proud_balls`, `end_discs`, `width_steps`).
- **A rim goes all the way round, on the smallest head too.** Snapping corners by 1.5 mm suits an adult but closes a kitten's 2 mm rim, and the eye sinks in along one side: measure the whole outline (`tests/eyerim.py`, `tests/test_eye_rims.py`).
- **The hidden end of a part stays hidden.** A neck's lower rings lie inside the back of every build, a shallow one too, in every key: they came through as a star and a loose fleck (`tests/test_reptilian.py`). Check the heels against a tail the same way, and give a scale height enough to read (25 mm).
- **A detail cut into a head grows with the head.** A head scaled after its shape is drawn carries the outlines of nostrils, ear drums and scars with it, or they are cut where the smaller head was (a young one lost its nostrils into its mouth line; `fresh_mesh.Skin.grow_head` with `marks`).
- **What slides on a surface slides, not turns**: a plate turned about a point behind it tips an edge in. Eye bones are keyed by position, square to the face. A pupil or slit slides with them: check it against the rim of its iris at the limits of the eyes, not only looking ahead (`test_the_slit_stays_in_the_iris` in `tests/test_reptilian.py`).

### People, hands and hair

- **A digit, strap or lapel is joined, not parked beside.** A thumb grows out of the palm (one skin to the thumb's middle joint, `tests/test_people_thumbs.py`), a strap runs from one hold to the other, hair below a hat joins the hair under it.
- **A haircut is a shape**: a hairline that rises and falls, volume on one side, something tied or hanging (a smooth dome with a straight rim reads as a swim cap). No two of the cast share a cut.
- **A mark seen at night is looked for single-sided**: a hanging sheet of hair needs an inside (else its turned-in edge is a thin spike round a hole), a moustache or other soft thing on a face slopes into what carries it (a plate's upright edges, half sunk, read as a scratch), and two cuts through one level edge must not share a point (buttons come out as flags) (`tests/test_people_slivers.py`, so far the farmer only).
- **Hanging hair stays on the back and bends; it does not break or stand off like a board** when the head turns: it passes from the head to the neck and the chest over a long stretch of several rings, so that nothing stands out or folds sharply when the head is far back from the chest (51 degrees in a crouch); a lock is one strip that only goes down, its rings square to its path (level rings lie edge on where it runs forward over a shoulder, and it seems to end there); and it never goes through collar, neck or shoulders: over a collar it bends smoothly, with no knot and no flattened tail. Check it with the head turned and nodded together and at the real angles of every clip, from the front, side and back (`tests/test_people_hair.py`).
- **Hair in front lies on the clothes.** A braid or lock over a shoulder follows the chest's slope down to its tip, at most 10 mm off it from the side, in every pose: its underside is laid on what is under it (`nordic_body.lock(rest=True)`, `tests/test_people_hair.py`), not dropped from the temple on its own line.
- **A strand passes a collar in one bend, at one width.** Laid on each thing under it ring by ring, a lock crumples into a knot where it meets a collar: it goes over in one smooth curve and lies down below, no ring much narrower than its neighbours and no face folded over. Look at it large from the side, front and three quarters (`nordic_body.Strand`, `tests/test_people_locks.py`).
- **A joint is looked at from behind and the side, within half a metre**, at rest and at the ends of its turn; from the front, a neck short of the skull, a collar 3 cm open and a flat rim under the head look right. The neck goes up into the skull and down into the collar, the turn spread along it (`tests/test_people_joints.py`).
- **Trunk and legs are one skin**: the hips are the widest part and fork into both thighs (`Skin.fork`); separate leg tubes leave a rim and notch.
- **Hands stay off the face, arms bend like arms.** A running or carrying hand comes no higher than shoulder or chin, no hand within 5 cm of the head, and a crouch does not hold both arms straight out (`tests/test_people_arms.py`).

### Clothes

- **A detail on a garment**, by kind (`tests/test_people_joints.py` fails on small things standing off the chest):
  - flat and sewn (strap, pocket, button, placket, lapel, print): **part of the surface**, cut in and painted (`fresh_mesh.Skin.inlay`); laid over, it sinks in or stands off as the body bends;
  - small, stiff, with its own thickness (badge, buckle, cap patch): **laid to follow what carries it**, tilted with the slope, edge sunk (`kit_pieces.laid`), never an upright plate;
  - a separate layer (collar, apron): **lies on the cloth** corner by corner with the same bone weights (on a skirt, the same columns and diagonals), or it stands off like a board.
- **An edge turned in reaches what is under it.** A vest's armhole and front, a skirt's waist and an apron string end inside the layer beneath, never a few mm above it (the slot shows inside and background); a lining's floor faces up, its roof down (aim each strip across the opening).
- **Loose clothes are looked at in a crouch, from behind.** A wide sleeve's lining that runs up to the elbow comes through the sleeve when the arm bends: it ends in the cuff (`test_grey_family` finds where it comes out). A cape's points lie close to the upper arm and go with it, and its underside is the cape's color one step darker, as a black one reads as a plate. A skirt's top moves with the bodice it is tucked under, or a stripe across the two breaks at the waist.
- **Long clothes go with the legs.** In a crouch, sitting and running, no leg comes through a coat, gown or skirt, no skirt balloons and no hat slides. A skirt or coat weighted to the hips is walked through: weight each side like that side's leg at the same height, with cloth rows where the leg bends, and check every key of every clip (`tests/test_people_cloth.py` samples every second key: look at the rest). A hat needs an underside.
- **A leg through folded cloth can pass a radial check.** Count leg edges that cross the cloth above the hem, at keys and between; a long garment may need a shallower crouch than trousers (`tests/test_people_skirts.py`, `gp_clips.squat`).
- **A robe is one closed skirt** (panels open at the seams), its points shared between the legs' bones, with rings enough to bend over a knee. It glides on small steps, and no leg vertex is outside the cloth above the hem at any key.
- **A coat's tails are cut in the hem of one closed skirt**; two halves from the hip gape at the seat in a crouch. **A tear or a line of light in a part that bends** is a column of the mesh (`shadow_shapes.torn`, `Dark.tear`), not a cut, and **both its edges are held alike**: each going with its own leg, a stride pulls it open. Trails and licks are few and broad (thin ones read as thorns), each held by one bone (`tests/test_shadow_variations.py`), and clear of the swinging arms.
- **Tails behind stay behind the seat in a squat.** A long coat's tails weighted like the thighs are carried forward with them and the trousers come through: at the waist their back stays mostly with the hips, toward the ends with the leg and the heel (`nordic_wear.tailed`). List every outfit in `tests/test_people_cloth.py`, not only the ones that already pass.
- **A skirt the test takes for trousers is not tested.** A multicolored gown whose colors hug the legs was sorted with the under-layer, and the knee came through it in a run unseen (`hugs` in `tests/test_people_cloth.py`). A new long garment is checked to be in the cloth, not only to pass.
- **A hem moved out of a run's way still hangs on a seat.** Giving the front of a gown to the thigh covers a runner's knee, but at the hem it stands out sitting like an awning over bare shins: the hem stays with the shin, and Sit, SitDown and StandUp are looked at after any change of a skirt's weights (`tests/test_people_hanging.py`).
- **A loose end in a squat is looked at from the front.** A cloak hem or sash end led by its own leg weights bends out flat and shows as a sliver beside the body: it moves as the row above it does, or only in part with the thigh. Held mostly on the hips, though, the thigh swallows it at each step: it is weighted by rows, its end with the thigh and the middle half, and every key of the gaits is measured, not only the clip the fault was seen in (`tests/test_people_hanging.py`).
- **Open clothes need a lining**: engines draw a face from its front only, so a coat, a robe, a sleeve or a gap under a hood without an inner wall shows the background, often only in a run or a crouch. Line all of it, not only the hem (`test_no_garment_shows_the_background_through_it` in `tests/test_shadow_fit.py`).
- **A hood goes with the face**: its rim and all of it round the face are held by the head alone, down to the chin, and only what lies low and at the back takes the twist. A stiff collar follows neck and head in part, or a head bent back in a crouch comes through it. Look at both ends of `Look` and at `Crouch`, large (`tests/test_shadow_fit.py`).

### Feet, walks and clips

Loops, reset, extremes, joints and size of motion: "Animation".

- **A planted foot is on the floor and still, in every clip**, measured sideways, along and in height on the exported GLB (along only missed 11 cm of sideways slide). Solve the leg to the foot (`clip_kit.plant`), key linear, check every mesh of every outfit; a planting pose reads back what `clip_kit.plant` missed by and stops when out of reach (`clips_wild.stand`). A sole partly weighted to the shin, or on a trunk that rolls, dips. Limits (where rows overlap, the smaller holds):

  | Who (test) | Under / over the floor | Slide |
  |---|---|---|
  | people (`tests/test_people_feet.py`, `tests/test_people_moves.py`) | 2 mm / lower foot 2 mm (walk, standing) | 5 mm |
  | quadrupeds (`tests/test_planted_feet.py`: standing sole, or a moving foot's lowest point) | 5 / 5 mm | - |
  | farm, cats, dogs, wild (`tests/test_tails_and_hooves.py`: every foot, every frame) | 2 mm under | - |
  | paws in walk, trot, run (`tests/test_paw_slide.py`): large / small / cats | 10, 5, 1 / 10, 5, 2 mm | 10, 5, 2 mm |
  | bear and deer (`tests/test_wild_clips.py`) | 1 mm under | 10 mm |

- **A hand, a head or a back that rests on something is solved for each body**, not keyed once and corrected: find the place by what touches (palm on the cloth, each finger bent until it meets it), then the arm to it, then test every key between. One shared pose with corrections left hands 70 mm in a mattress and fingers standing in the air. Look for jumps too: a bone rolled about its own length by another clip must be unrolled over many keys (`art/scripts/lie_moves.py`).
- **Cloth lies down with who wears it.** A skirt shaped for standing or sitting lies on a sleeper as a stiff open hoop, unseen from the side and from above: look from the foot of the bed. Give it a shape key of its own from the lying pose (`art/scripts/lie_skirt.py`), and measure the hem against the legs and the bed (`test_a_skirt_settles_round_the_legs`). Hair hangs by its weight until it meets the bed; a braid turned to its place through the air is seen as a swing (`test_a_braid_hangs_or_lies_and_does_not_swing`).
- **A hand goes into what no bone owns alone.** A skirt, an apron, a coat and the fold of a lap have faces between two bones, and a check of "the trunk" and "the thigh" by their leading bone passes over all of them: hands sank 100 mm into a skirt and into a raised thigh with every test green. Take each piece of clothing whole, in its shape at that key, count what is under its outside as in it even where waist and hem are open (`tests/test_people_lie_hands.py`), and look at both hands close up every few keys.
- **A clip in a list every race goes through must work on every race.** The sleep clips were added to `gp_clips.CLIPS` for eleven people and stopped the build of the Greys and Shadows, which nobody had rebuilt. A clip for some goes in a list of its own that only they ask for (`tests/test_people_clip_lists.py`).
- **Legs that gather are measured against each other** on every clip: at most 10 mm of one inside another (`tests/test_planted_feet.py`; `python -m tests.test_planted_feet` prints every quadruped; its `KNOWN` list holds older clips to fix). A side strip shows neither this (a front leg 20 mm through a hind one) nor a hoof 26 mm up.
- **A tail passes through no leg, in any frame**: swing a hanging tail less and carry it higher (`quadruped_rig.tail_carry`; `tests/test_tails_and_hooves.py`).
- **No limb passes through another**, at any key or half way to the next, for every pair (`tests/alienlimbs.py`). Key a fast clip at the file's own rate, or the guessed keys between dip the feet.
- **A clip that barely moves is a fault.** Look at eight frames of each from side and front: a walk strides; a run is faster, strides further and carries the body differently; a hover's parts stir against each other (`tests/aliencheck.py` holds the alien ones to a share of body size). A limb bending fore and aft swings like a hinge (`Pose.reach`), or a long stride flings the knee sideways.
- **A walk lands on a straight leg** (flat soles and low hips read as creeping): heel strike, roll to the toes (the contact goes back with the floor, not the ankle), knees under 20 degrees at strike and mid-stance, hips rising over each foot (`gp_clips.walking`, `GAITS`).
- **Contact is where the weight rests, not the lowest vertex**, which can be a thigh touching while the bottom hangs clear. Measure it straight down, in bands across the part that bears (palm, hip, heel, head; wheels and anything laid down too), over the whole loop: no floating hands, heads or calves (`test_the_bottom_rests_on_the_seat` reads only the first key of Sit, under the hips: look at the rest).
- **Sitting is on a real chair** (seat 0.45 m): nobody stands inside it, nothing from waist to knee or behind passes through seat or backrest at any key, hands rest on top of the thighs (touching a belly or belt is not resting there), skirts and coats are pressed flat (shape key `Seated`, `gp_seat.py`), short legs hang (`tests/test_people_transitions.py`).
- **Loose cloth sits too.** A cloak, cape, drape or long skirt behind the sitter is not over the seat, so pressing what is over the seat misses it, and its faces cut through: list its vertices (`seat_trails`; `seat_hems` for a skirt, which also stands between the calves and the seat) and `gp_seat.py` lays or hangs them clear. What shows through loose cloth when sitting is painted its color (`tests/test_people_transitions.py`, the seat tests).
- **A chair has a back.** Cloth that trails behind a sitter goes down between the back and the backrest and ends on the seat beside or behind the hips, never through either: look at it from the side and from behind on a chair with a backrest, not on a bare block (`tests/test_people_capes.py`).
- **Arms swing behind the back.** A cape or cloak wide enough to reach where the hand passes is cut through in a walk, a run or a carry: narrow it or hang it farther back, and check every clip for the forearm and hand against it (`tests/test_people_capes.py`).
- **A knee-length coat tears at a sitter's hip.** Its two walls and its hem fold through each other where the leg bends, and it looks ripped from the side and behind. End a jacket above the bend, or count the edges that go through their own surface round the hips, sitting and crouching (`hip_folds` in `tests/test_grey_sit.py`).
- **Render sheets with the shape keys the clip drives.** A GLB's bones and its `Seated` shape are separate tracks: posing only the bones shows the seat unpressed, and a jacket's teal underside, pulled down round the hips in every viewer, was approved from such a sheet. `film_strip.play` sets both. Pressing the seat may not bring out paint that is hidden standing, nor cover a belt (`tests/test_people_seat_paint.py`). Pressing squeezes a hanging piece's two walls almost into one plane, so where it is pressed paint the inner wall like the outer (`nordic_wear.panel`, `faced=`).
- **A hand near a moving leg follows the leg.** Moved through the room from standing to the lap, it goes through the thigh that rises under it: keep its place in the thigh's own frame (`grey_moves.py`, `tests/test_people_transitions.py`).
- **What lies on a long face parts from it in a bend.** Skinning blends a face's corners, so hair or a badge weighted from a face 20 cm long stands centimeters off it when the back folds (a drape under long hair: 18 mm in Crouch): give the cloth underneath rows close enough that no face there outlasts what lies on it, and check every clip, not only the first pose a test stops at (`tests/test_people_hair.py`).
- **A run is a run**: land under the hips on a bent knee, sink, push off and fly; never a split or a foot under the floor between keys, elbows bent, a shorter swing in a long skirt (`tests/test_people_run.py`).
- **A body lies on all of its skin**, not on the trunk bones' points: the thigh's and shoulder's skin hangs below them, and resting the trunk alone buries it 6 cm (19 cm on the pig's jaw). Settle what is lowest of trunk and upper legs, and hold a folded joint's skin (not its bone) off the floor at every key, not only the end poses (`tests/test_farm_rest.py`).
- **A hoof that steps is lifted more than it travels** (at least 0.8 of the way it goes), or it slides flat along the floor for the last centimetres of the step (`test_a_flat_hoof_does_not_slide`).
- **A lid slides by the manifest's `shift`, not by its bone's length**: they are the same on a dog, not on the farm
  animals, whose lids then overshot the eye. Test turn and slide at full shut (`test_farm_rest.py`).
- **What cannot be squashed by its bones gets one**: the cow's udder hangs below her belly and would sink into the floor lying down; it has a bone of its own that pushes it up into the belly and rests in every other clip.
- **A neck bent sharply at one joint parts from its mane**: share the bend between the neck bones and hang the head steeper (`test_the_mane_stays_on_the_neck`).

### What holds it up

- **Nothing floats, shut or open.** Every separate piece touches something that leads to floor, wall or ceiling, at rest and at both ends of each moving part: a basket hangs from its frame, a mirror stalk has a foot, a drawer's back stays on runners, a door's knuckles on the pin, a pulled rod in its valve (`tests/test_school_contact.py`; exemptions need a reason).
- **One touching point holds nothing up.** A piece rests on several points that lead to the floor; a candle and flame touching only each other both float.
- **A hung or carried thing is visibly held.** A hammock, fly, ring or lamp ends on a post, trunk, hook or wall that reaches the ground or its mount; a spare wheel, tool or load has its well, bracket or strap.
- **What stands, stands on something**: paving covers the whole footprint of canopy posts and steps and runs on past it, so none ends in the grass.
- **A slot fits its place, and what lies in it rests.** The canoe's stern seat declared a box 0.55 wide where the boat is 0.41 to 0.59 wide, so the sitter ran through the gunwales, and the paddles lay 17 mm over the ribs. Test the slot's own declared box against the real mesh (not a smaller one that happens to pass), and put the real library model in every slot: the smallest gap under it is 0 to 2 mm, and it runs into nothing (`tests/test_camp_lake.py`).
- **A brace ends on a timber.** Both ends of every brace, rail and stringer lie in a post, beam or pad, and no post's pad blocks the stair's foot (`tests/test_camp_lookout.py`). A side rail reaches the house on half a post (`wall_posts` in `house_porch.py`), and a stair's handrail shares the deck's post, never a second one jammed beside it (`tests/mobile_checks.py`).
- **Fold a slanted leg and it goes through the floor.** Look at the whole travel (`tests/test_school_moving.py`, `floor_faults`); keep the leg fixed if nothing needs it to fold.

### Closed is closed (doors, gaps, daylight)

On the floor is on the floor too: wheels, feet and bases at z = 0.

- **A shut door, lid, ramp, window or canopy shows no daylight**: a gap of **5 mm at most**, ships as buildings (`tests/test_ship_shut.py`, `tests/test_outdoor_doors.py`); if a ramp needs more to start moving, cover it with a fixed sill. A road vehicle's shut line is at most 16 mm, the door within 6 mm of flush. Where the real thing has a gap round a door, visible hinges bridge it and a jamb or return behind meets a slanting look (`tests/test_vehicle_seams.py`: rays at 5 heights, plus a check that it catches a short door, a proud door and a missing part).
- **A closed body has no daylight and no steps.** Windscreen, pillar, quarter glass, roof and door frame share edges; under a door is a sill or step (`tests/test_vehicle_seams.py`). A wall with no plinth goes down to the ground, so its door still has a sill. Shut rear doors meet a sill, a truck body has its floor and front bulkhead (no skirt hanging as a sheet), and a wheel opening is one clean arch: a panel lower than its arch shatters into needle fans (`rp.skirt` refuses it; `tests/test_rescue.py`).
- **Nothing runs through a windscreen**: a low cab's steering wheel or a bell on the cowl pokes out through the glass and reads as a stray mark (`test_nothing_runs_through_a_windscreen`). A pillar between side windows is in the body's color and a car's width, not one broad black field.
- **A lamp's lens shows from where it faces.** A bezel bigger than the lens hid roof bars from the front, and a roof cap buried lamps (`test_every_lens_shows_from_where_it_faces`). A lit red lens stays red: a lamp marker's light right at the lens washes it out, so keep it weak and off the face, and `shine` under 1.
- **Closed at rest is not closed in motion.** Faces that meet share their corners, and so their weights: a cut that splits an edge on one side only (an inlay that takes the faces on one side of a line) leaves a point on the neighbor's edge, shut at rest and 7 mm open where the skin bends. Split both sides at the same point (`fresh_mesh.Skin` does after its cuts), and test that no point lies on another face's edge (`junctions` in `tests/test_reptilian.py`).
- **A room with someone in it has no holes.** From every seat's eyes, everything shut, each line of sight ends on a face or glass (watch a cab cut wider than its bubble, a room's corner through a curved hull, a ceiling above its roof slope). `tests/test_ship_shut.py` renders all round each seat; do the same for any new model you can sit inside.
- **Open every hatch and look in**: behind a hatch, box lid or cabinet door is a closed space with floor, ceiling and walls, no daylight or back faces. Open both sides and look straight through against a loud background.
- **What is shut looks shut from below too**: a fixed deck hatch has boards, battens and a frame underneath; a dark square reads as a hole.
- **A cut for a moving part's swing stays inside the skin, and a dark patch reads as a hole** (a saucer ramp's trough broke through its pod's foot; black lens marks read as openings). Look from below and all round with every part in and out (`test_the_saucers_pod_is_not_cut_open_from_below` in `tests/test_ship_shut.py`).
- **A wall is not turned by the direction it runs along.** A wall that looks inward shows as a hole. Facing a rim "along `out`" is chance when it drops straight down `out`: turn it away from the middle of its patch. `test_no_face_of_a_trophy_looks_inward` in `tests/test_ship_interior.py` reads this from the GLB (neighbours that disagree, or a piece inside out).
- **An open door leaves the way free**: judge a doorway with its leaves in their open pose, not removed (`test_a_tall_person_walks_into_the_booths`). Measure the clear width exactly, every leaf open: a walker on a 0.1 m grid is too coarse near its own width (`tests/mobile_checks.py`).
- **A shut door touches only its frame; an open one clears the wall with its handle.** A 6 mm frame on a flat leaf cut into the hinges and the stop, and handles ran into a side wall at 95 degrees; pictures show neither, so run the swing test, and hinge a corner door on the side away from the wall.
- **A wheel well is a closed box.** A lining one face thick shows from the road and is not there from inside: tyres and road showed in ambulance rooms and cab footwells. Cast rays down and out at each wheel from inside, faces seen from behind not counted (`test_no_tyre_shows_from_inside_a_wheel_well` in `tests/test_rescue.py`).
- **A raised roof meets the roof under it all the way, and nothing runs through a locker.** A sloped roof over a cab roof left a see-through triangle each side, and a hose bed's floor crossed two shut locker doors (`test_no_daylight_under_a_raised_roof`, `test_nothing_runs_into_a_shut_locker_door`).
- **The gap under a shut door, and a colour that goes right through a wall.** A missing sill left a slit under the 1950s cab doors, straight through the truck; stripes built as full-thickness boxes striped the rooms inside, so only a skin of the wall takes the stripe (`rescue_parts.faced`; `test_no_daylight_under_a_side_door`, `test_no_stripe_shows_inside`).
- **A follower's pin is on its own side.** One shared pin at x = 0 for two rams at x = ±0.46 made the viewer lift them 4 degrees short, the rod 137 mm off its pin; a test that "corrected" the x hid it. Test with the data as it is (`test_the_rod_ends_stay_on_their_pins`).

### Flicker and shared planes

| Surfaces | How far apart |
|---|---|
| print, paint, dial, painted mark | none: colour in the surface |
| real paper, sticker, label, cloth | 0.5-1 mm proud, edges sunk (`tests/test_flush_marks.py`); not on ships (`tests/test_ship_marks.py` fails 0.4-3.5 mm in front) |
| two colours that would share a plane (under 0.4 mm apart) | sink or trim one part, a hair inside the other's edges |
| round or flat part on a large face of the same height (an emitter's underside on a belly ring's) | step one 2 cm |

- **Nothing flickers**: two colours never share a plane (`tests/glbflicker.py`, run by `tests/test_vehicle_flicker.py`, `tests/test_ship_flicker.py` and the other groups' tests).
- **A boolean cut across a warped face folds over itself**: the exported triangles of the cut face can lie in the cutter's plane and flicker against the part filling the cut (`ship_kit.pieces`, `tests/test_ship_flicker.py`).

### Buildings

- **A guard has balusters** or panels close enough that no child goes through; a rail on two posts is not a guard.
- **One wall in one place.** Where an upper outline runs past a shorter lower one (either side of a wing), the band between is one wall: two render black and flicker. Two walls in line meeting at a corner each run to the crossing wall's far face, overlap and show a black line: join them in the plan.
- **An inside corner is not an outside one**: a band course or plinth running past a corner by its own depth pokes into the room behind where the outline turns inwards (a wing behind a block).
- **Cut-away views (a storey hidden) are whole.** Wall tops and reveal ends take the wall's colour, not a room's. Every top at a cut plane is there, once: a mullion or corner post without one is a black hole, two in one place flicker (crossing walls, a ladder post under a hatch frame, a rail in a post). Cap what reaches the cut; stop the thinner piece, and posts and columns against walls, a few mm short (`tests/test_big_cut.py`).
- **What is dug in has walls all round and a way out**: pit walls up to floor 1 on every side, a sunk landing whose steps reach the ground, a guard on open sides; the walk test climbs out with only that door open.
- **A storey open to the one below fills the floor's depth.** A two-storey room has no floor cells, so the walls beside it need liners through that depth, and its open edge a guard.
- **A turning leaf in a segmented drum is measured to the flat pieces**, not the circle: the chords are nearer the middle.
- **No board runs across a doorway.** A baseboard or rail breaks at every doorway, open ones and garage doors included, and ends against its frame; an open doorway has a frame like a door's. Its plan entry is ("open", middle, width, height), unlike a door's: take each span from its own fields (`tests/house_checks.py`, `doorways`). Where two open rooms share a wall their boards meet; a wall ending there from the other side does not break them (`house_trim._corner`).
- **A gable on a front wall is that wall carried up**, not a prop on the roof: face flush, same siding, eave board and soffit stopping at it on both sides, rake boards down to meet them, its roof running back in two valleys. A porch roof keeps 0.10 m clear of window trims and shutters (`tests/house_checks.py`).
- **Nothing stands before steps or a window.** Awning and porch posts, lamps and air conditioners keep clear of the way up to a door, of its trim, of every pane and of the way through a room.
- **A door sill is not the siding**: the bottom of an outside doorway gets a threshold in metal, stone or wood, or the wall's colour shows as a stripe in the floor.
- **Glass stops where something stands in the window**: over an air conditioner the pane ends above the unit.

### Moving parts and what the game uses

What moves is its own part, swept over its whole travel: "Parts, fit and clipping".

- **A part's name is not one the viewer makes up.** three.js names the pieces of a two-material mesh `Door1_1`, `Door1_2`, so a second door called `Door1_2` is never found or opened. Number repeats with letters (`Door1B`); `tools/check_site.py` refuses the other names.
- **What a game lights or draws on is its own mesh** (niche lamp, screen, status strip), listed under `surfaces` in `interactions.json`, never a facet of a moving part (`tests/test_ship_interior.py`).
- **A spinning part is built square to its own axis and centred on it** (an orb squashed along world Z on a tilted deck wobbled): build it upright, tip it with `ship_interior_lib.turned`, and test that one facet of turn lands every corner on a corner.
- **A shared name brings shared fittings.** A prop whose name matches an `emitters.SPECS` key inherits its lights and switches: check each new model's sidecar for entries it should not have, or lacks.
- **A fire can be out.** Fireplace, stove and campfire flames are their own option, off by default, named by the fire's light marker (`option`), so no lamp burns over a cold hearth (`tests/test_camp_cabin.py`).
- **Left and right are the model's own.** A model faces -Y, so its left is +X: `_L` and a port lamp sit at +X, `_R` and starboard at -X (only buildings name doors from the visitor's side). Panels, lamps and an arm were swapped (`test_left_is_plus_x_and_right_is_minus_x`, `tests/test_space_set.py`).
- **A sweep turns the part in steps through its limit in the GLB**, not just to it: a door swung into its own tube and dishes folded into the hull, while rest looked right (`test_no_part_swings_into_the_body`, same file).
- **Both ends of a ram or beam stay on something at every position.** Lift rams that turned with the ladder left the turntable, and outrigger beams slid out of their housing: a ram is a cylinder and a rod that follow the part they push (`follow` in `interactions.json`), and a sliding beam keeps a length inside its mount (`test_the_lift_rams_stay_on_their_pins`, `test_the_outrigger_beams_stay_in_their_housing`).
- **A hood opens the way the real one does.** A rear-hinged bonnet cut a 1950s open cab's cowl, glass and bell: those open in halves from the side.

### Food, damage and variants

- **Several side by side do not look the same**: simple things get colour templates, others different shapes; damaged or rotten is a shape of its own, never only a colour.
- **Themed variants are models too.** Render them and run `audit.gaps` on the Damaged ones: a dropped part must not leave what hung from it (a broom's knob, an aerial's tip) or is painted on it floating. `prop.supports_stay` keeps supports; `decor_shapes.paint` holds on to what it colours. A squashed or bent part must not swallow its details (a flat tyre's side over its hubcap).
- **A rotten block is a few deliberate planes, not a crumpled one**: wrinkling big flat faces leaves needle triangles that read as torn paper. Draw the slumped shape (`Food.condition(warp=...)`, `planes=True` or its own drawing). A label on a round jar follows the glass facet by facet; a flat one stands off at its corners.
- **Every combination of options is a model.** A topping drawn over fresh food still lies on it when rotten (keep the top of the rotten shape there), and what holds the food (tin, stand, plate) does not rot.

### Plants

- **A bush or crown is leaves on an uneven form; no core shows, no ball clumps.** The form is dark, at least 8 sides, drawn in at the foot and 5-8 cm inside the leaves, with no flat face, straight upright edge or flat strip at the ground to be seen; a hedge's leaves reach the ground. Look from 1.5 m, 5 m and 15 m at eye height (`tests/test_bushes.py` counts how much seen is form, not leaf).

### The files and the tests

- **The file is the script's.** Before the last commit, rebuild every affected model from the final code and compare the GLB files' bytes with the committed ones (two builds can order vertices differently: `tools/compare_builds.py` tells that apart, between two checkouts that were each built and so hold `out/meta`): a fix that never reached the GLB is not a fix, and a refactor changes nothing (a door lost its window with every test passing, `test_each_side_door_keeps_its_window`). A full `build_all.py` must not bring back old shapes or old `interactions.json` entries.
- **A rebuild leaves the site complete**: a file published under an older name is kept when a build writes over it (`catalog.KEPT_OLD`, `tests/test_rename_keeps.py`).
- **A test reads every mesh.** A GLB with outfits has one mesh each; `meshes[0]` leaves the others unchecked.
- **A test counts front faces only.** A double-sided material hides an inside-out face; an engine that culls backs does not.
- **Mirrored parts are checked on each side separately**: one can be right and its twin wrong.
- **A new test has tight limits and takes every frame, not some.** No older test gets an exemption or a skip to let a new model through; a known fault on a live model is listed by name with its reason.

**When someone finds a fault, it is a kind of fault, not one fault.** Look for it in every model of the group and in the other groups, fix the cause in the shared helper, add a test that fails on the old files where numbers can catch it, and add it to its theme above in the same PR. Before adding a lesson, read its theme: sharpen or merge with the rule that is there, and if the two disagree, settle it (the stricter one unless there is a reason) in the same PR.

## Markers and `interactions.json`

`Prop.part()` (moving parts), `Prop.slot()` (where items go), `Prop.emit()` / `Prop.trait()` (lights, sounds, switches; `emitters.py` has a table per prop) export marker empties (`Slot_`, `Light_`, `Sound_`, `Switch_`) and entries in `art/data/interactions.json` (and the per-model interactions files). The marker empties are not in the GLBs. Add a prop's markers to `emitters.SPECS` (position as a fraction of its bounding box), not inside every style's function.

## After the build: the site's files

A new or changed model is not finished until the browser has it. In this order:

1. Add or edit the entry in `tools/catalog.py` (three-level `category/group/kind` type, tags, variants; the rules are tested).
2. Build it: in Blender, `runpy.run_path(r"<repo>/tools/build_site_assets.py", init_globals={"GROUPS": ["<group>"]}, run_name="__main__")`, one group per call (group names are the keys of `BUILD` in `tools/catalog.py`; `ONLY=[...]` limits an animals or people group). It runs the art script, writes the GLB into `site/models/` and the facts file into `out/meta/`, and removes what it built. Writing GLBs with `common.configure(formats="fbx,glb")` alone goes to `out/glb/`, which the site does not read. New builds carry the credit line (`GLB_COPYRIGHT` in `common.py`); older files: `python tools/stamp_glb.py`.
3. `python tools/make_manifest.py`, then thumbnails: `python tools/thumb_server.py` and open `http://localhost:8766/tools/thumbs.html` (`?only=ID,ID` for some).
3b. (A branch built before sizes came from vertices fails `tests/test_model_sizes.py` after merging `main`: `python tools/make_manifest.py --sizes` fixes its static entries, no Blender.) Name the colour-picker parts in `art/data/part_names.json` (`{id: {swatch name: area}}`, and `"$main": "Case"` for a model with a single colour); a one-colour model left as "Main" fails `tests/test_paints.py`. `python tools/make_manifest.py --part-names` applies it to the committed manifest. Names follow `tools/color_names.py` (`tests/test_color_names.py` checks them): a thing you can point at, at most 4 words, no hue or bare material words, American spelling, at most two things joined, unique in the model. Moving parts get their names from the node names (`Door_FL`, `DoorLeft`, `Drawer1`; `tools/part_labels.py`).
4. `python tools/check_site.py` and, locally, only the test modules you touched (`python -m unittest tests.test_<name>`); the full suite runs on GitHub for every PR.
5. Run the site (`cd site && python -m http.server 8000`) and open the model: size, which way it faces, moving parts turn about the right pivots, clips play. Say what you looked at.

Keep the counts in README and NOTES.md in step with the manifest (the count appears in the badge, the intro and "The asset browser"); docs whose counts did not match the code were a repeated review finding.

## Review lessons

Reviews of this pipeline found, repeatedly: grime and decals floating or buried; slot/pivot hierarchies that do not survive the axis conversion (hang empties off the body, not a part); sockets measured from stale bounds (call `view_layer.update()`); `.001` name suffixes from leftover objects; stale exports after a shared change. After a change to a shared helper, rebuild everything and check a few outputs by eye.

Cutting markings into a surface and laying wing covers on a body (insects) left faults that passed the first tests (all in `tests/test_insect_markings.py` now): hairline cracks where a split point was put back from a face that was not quite flat, so it missed the neighbour's edge (every surface must stay closed, no sliver triangles); a body showing through a cover whose top was sampled along one diagonal only; cover fronts kicked up on the collar because it was part of the height they were laid on (build the cover before the part it tucks under); and a marking test with fixed limits that a small raised block, proud spots and moved spots all passed (scale limits to the model, compare mirrored places, and prove a new test on made-up bad cases).

Spots cut into a trunk that has welded leg openings (the fawn) must stay clear of the openings: a cut that reaches one splits its rim and leaves the leg seam open (`tests/test_leg_weld.py` catches it).

A later review found more: two covers that stop a hair short of the midline at their tips show the floor; a flat underside pokes through a top that dips between its edges; an ear-clipping step that assumed convex faces turned a moth's hind wing tops inside out (check that no underside is the topmost face).
