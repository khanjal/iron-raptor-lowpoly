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
- **No visible clipping.** Faces that are coplanar (flush boxes, a decal at the same depth, a lid exactly on a rim) z-fight; a part that pokes out through a surface shows as a spike or a hole. Overlap that is hidden inside another part is fine and is how things are joined; overlap that shows is not. Sink a joint by its own thickness, offset a sticker or paper label by 0.5-1 mm with its edges sunk (painted markings are never separate geometry, see "Is it like the real thing?"), and give every thin plate its own depth.
- Check it with numbers first (`audit.py` (its default run is only a rough bounding-box check for floating parts with a 2 cm margin; with `AUDIT_CLIP=True` it also finds clipping, coplanar faces and parts that miss each other by more than 2 mm); `audit_props.py` (its `gap`, `coplanar` and `reveal` tests: parts 1 mm to 1 cm apart, flickering faces of different colours, an open slot round a door, drawer or lid), `audit_animals.py` and `audit_bodies.py` each cover only their own scripts (props, furniture and office pieces, four-legged animals, people and aliens), so anything else (tools, office, sports, vehicles, buildings, food, insects) has only `audit.py`; or a bounding-box check of the parts against each other: touching, inside, intersecting), then with `look`: four angles, a close view of every joint and a view from below and behind. What is small in the full view is what shows at the joints.
- **Whatever a player or user moves is a part** (flipper, joystick, pedal, wheel, shifter, trackball, gun, ball in a return), not fixed geometry. Pivot it where the real one turns, on a knuckle or point that stays within 1 mm of its seat.
- **Where a ball rolls, let balls go all over it**, not along the paths you meant it to take: `tests/test_arcade_paths.py` rolls a simulated ball downhill over the built GLB from hundreds of starts and fails where one stays. Close the space under any ramp or ledge lower than the ball, and leave no notch where two slopes meet.
- Moving parts get the same check at **both ends of their travel** (a door open as well as shut, a lid up, a drawer out) **and in its first tenth**, where a hinge blade cuts its post, a hasp's bar meets the staple in it, a latch bar is driven through its keeper (shut, and in the first 2 cm: a latch that holds has to lift first, as a part of its own riding on the gate) and a lid's edge starts inside the hinge block (`tests/test_street_joints.py`): they clear the body, do not pass through a neighbour, and stay attached to their hinge.

## Animation (every clip)

The same rules hold in motion, and a clip has its own ways to go wrong:

- **The loop closes.** The last key equals the first, in the GLB, not only in the Blender action (`tests/test_glb_clips.py` checks the rotation and translation channels of every clip in `site/models/` and fails otherwise; a clip that is deliberately not a loop, such as a door that stays open, needs an exemption in the test). Key every clip on a rig with no other clip live (`stash_clip`, called by `tools/build_site_assets.py` after each clip is keyed, leaves its track muted, and the exporter writes muted tracks; unmute one to play it in Blender): a live track overrides the pose the next clip's keys are read from (issue #95).
- Reset every pose property (location, rotation **and scale**) between frames: setting a bone's matrix leaves a little scale behind that adds up over a loop (Sit's pelvis ended 4 mm from where it began). `gp_clips.reset` does this; `insect_anim.reset` does not yet.
- **No clipping at the extremes.** Pose the rig at each key and at the extreme of each swing (a stride at full reach, an arm fully raised, a wing at the top and the bottom of its stroke) and look: limbs do not pass through the body or each other, a foot does not sink into the floor or hover, a wing does not go through the thorax. Look at three or more frames of the loop, not only the first.
- **Joints stay joined.** At every frame the parts that touch at rest still touch (no gap opening at the shoulder, hip, neck or wing root). A rotated child bone keeps its distance from its parent's pivot, so measure the distance between the two pieces' surfaces (each vertex to the other piece's surface, as `audit_bodies.py` does for the arms) at the extreme frames, not between the pivots.
- **Ground and travel.** Planted feet do not slide (`quadruped_walk.py` prints the drift for the four-legged animals in Blender's console when the clip is built; read it; the people and insects need a measurement of their own), the body keeps its height above the ground, and the clip's speed matches the model's size.
- **Motion is the right size.** A bob or sway is measured against the model, not the world: millimetres on a small insect look huge once the viewer frames it (issue #96). A body that a real animal holds still stays still (a bee's, a fly's; a butterfly's does move a little).
- Check the exported GLB, not only the Blender scene: open it in the site's viewer and watch the loop wrap several times. Say which clips you watched.

## Is it like the real thing? (every model, before you report it)

The checks above find gaps and clipping. They do not find a model that is wrong as a thing, and thumbnails hide it: whole groups were approved from small pictures and then sent back. Render every model at 500-700 px from the front-left, **straight from the side**, the back, above, and inside or below where someone can look (`render_views.py` with `SIZE=640` gives the front-left and the side; `look` or a small headless render the rest), and answer for each one:

1. **How is the real one built, held, hung up, opened, loaded and used, and does this one work that way?** What would someone who owns one call wrong? Failures so far: coats hanging beside their hooks, boots with no opening, a toy truck without axles, a drill that tips over, a claw that cannot reach the prizes, balls larger than the holes, a calendar with five weekdays, pilots with no view out, a sliding door through its own wheel, a pinball table with no shooter lane or walls, an air hockey goal with nowhere for the puck to go, skee-ball holes painted on a solid board, appliances with no lead, hose or pipe. A ball wedged under a ramp, held in a notch at the foot of a target board, flippers and joysticks that are one mesh with the cabinet, a monitor standing off its cabinet, a sink trap hanging out of the back.
   **A game or machine that moves something is built from the real layout** and the thing is rolled along its paths through the built GLB (`tests/test_arcade_paths.py`): a fault there is fixed by laying it out again, not by patching.
2. **Markings are colour in the surface, never blocks on it.** Spots, stripes, labels, print, dials, stitching and tape: split the face and colour the inner polygon (no height, shared vertices; `inlay` in `fresh_vehicles.py` cuts it into a flat panel; `appliance_kit.painted()` does the same for a flat face, holes included; `ship_kit.inlay` takes the same box `p.box` would and colours that patch of the surface under it, and `tests/test_ship_marks.py` fails on any face a hair in front of another colour). A part that does stand proud (a lamp, a grille bar, a strap) has sides back to what carries it (`tests/test_vehicle_flat_parts.py`). Real paper, stickers and cloth: at most 0.5-1 mm proud, edges sunk. The side view shows what the front view hides: an orb-weaver's spots, a doll's mouth and a battery's label all stood off the surface. So did a fuse box sticker 6 mm in front of its door and a record label 3.5 mm over its record (`FlushStickers` in `tests/test_flush_marks.py`).
3. **Patterns mirror left to right** unless the real one does not. Check which face index is the middle one: a loft whose vertices sit at half steps has its top face at `n - 1` (face `j` mirrors face `(n - 2 - j) % n`), and pairing the sides one step off gave a stink bug bands on one side only.
4. **Closed is closed, on the floor is on the floor.** No daylight round a shut lid, door or window; wheels, feet and bases at z = 0. Where the real thing has a gap round a door, visible hinges bridge it, and the body has a jamb or return behind the seam, so that a slanting look through it meets something (`tests/test_vehicle_seams.py`: rays at 5 heights).
5. **A planted foot is measured sideways, along and in height**, on the exported GLB. A check along the walk only missed 11 cm of sideways slide.
6. **The file is the script's.** Rebuild after the last edit and compare: a fix in the script that never reached the GLB is not a fix. A full `build_all.py` must not put old shapes or old `interactions.json` entries back.
7. **Several of them side by side do not look the same**: simple things get colour templates, others different shapes; damaged or rotten is a shape of its own, never only a colour.
8. **Themed variants are models too.** Render them and run `audit.gaps` on the Damaged ones: a dropped part must not leave what hung from it (a broom's knob, an aerial's tip) or what is painted on it floating. `prop.supports_stay` keeps supports; `decor_shapes.paint` holds on to what it colours. A squashed or bent part must not swallow its own details (a flat tyre's side bulged over its hubcap).
9. **What is carried is held.** A spare wheel, a tool or a load has the well, bracket or strap that keeps it where it is, visible where it is looked at.
10. **A rebuild leaves the site complete.** A file published under an older name is kept when a build writes over it (`catalog.KEPT_OLD`, `tests/test_rename_keeps.py`).
11. **A closed body has no daylight and no steps.** Windscreen, pillar, quarter glass, roof and door frame share their edges; under a door there is a sill or a step; a shut door is flush with the panels beside it (`tests/test_vehicle_seams.py`, which also checks that it catches a short door, a proud door and a missing part).
12. **A hip marker is 7-9 cm above its cushion, the same in every model** (`tests/test_vehicle_marks.py`, which also holds stripes and checks flush).
13. **Nothing flickers.** Two colours never share a plane: sink or trim one part, a hair inside the other's edges (`tests/glbflicker.py`, run over the vehicles by `tests/test_vehicle_flicker.py`).
14. **A rotten block is a few deliberate planes, not a crumpled one.** Cutting big flat faces up to wrinkle them leaves fans of needle triangles that read as torn paper: draw the slumped shape (`Food.condition(warp=...)`, `planes=True` or its own drawing). A label on a round jar follows the glass facet by facet; a flat one stands off at its corners.
15. **Every combination of options is a model.** A topping drawn over the fresh food must still lie on it when the food is rotten (keep the top of the rotten shape where the topping goes), and what holds the food (tin, stand, plate) does not rot.
16. **One touching point holds nothing up.** A piece rests on several points that lead down to the floor; a candle and its flame that touch each other in mid-air are both floating.
17. **Judge a head's profile**, straight from the side, against the real one's proportions. A canine head is one wedge: cheeks and brow run into the muzzle (not a tube on a ball), the jaws meet (the lip line is paint, no daylight), the eye sits on the skull behind the stop, an upright ear is a triangle. Front and three-quarter views hide all of it.
18. **Flattening a marking must not shred it.** A strip laid nearly flush lets the skin poke through in ragged bits: cut the marking into the skin's own faces (`pet_shapes.paint_stripes`), then look at every striped or spotted animal from the side.
19. **A patch on a twisted face is cut into it, and a face's line is one line.** A flat plate over an ear's front pokes through it, and more on one side than the other (`pet_shapes._lined_ear`); a mouth drawn as a separate dash floats: one line from corner to corner, joined, mirrored, clear of the nose.
20. **A tail passes through no leg and a hoof through no floor, in every frame.** A hanging tail swings between the hind legs: swing it less and carry it higher (`quadruped_rig.tail_carry`). A sole partly weighted to the shin, or on a trunk that rolls, dips (`tests/test_tails_and_hooves.py`).
21. **Cutting a marking in must not shatter the skin.** Cutters laid over cutters leave thousands of slivers that look right and weigh three times as much: one outline per patch, its corners snapped to the skin's, the faces under it made anew (`pet_shapes.emboss`), then count the triangles (`tests/test_clean_mesh.py`).
    A cut passing near a corner, or an n-gon fanned from a corner with a point on one of its sides, does the same: mend the finished shell without moving its other diagonals (`sea_tidy.py`; `tests/test_sea_life.py`, `CleanSkins`).
22. **A rim goes all the way round, on the smallest head too.** A tolerance that suits an adult (snapping corners by 1.5 mm) closes a kitten's 2 mm rim, and an eye standing on the face sinks into it along one side: measure the width round the whole outline (`tests/eyerim.py`, `tests/test_eye_rims.py`).
23. **A room with someone in it has no holes.** From every seat's eyes, with every door, ramp, lid and canopy shut, each line of sight ends on a face or on glass: a cab cut wider than its bubble, a room's corner poking out through a curved hull, a wheelhouse ceiling above its roof slope. `tests/test_ship_shut.py` renders all round each seat; do the same for any new model you can sit inside.
24. **A shut part's gap is 5 mm at most**, on ships as on buildings. If a ramp needs more to start moving, cover the gap with a fixed sill; do not widen it.
25. **A round or flat part laid on a face of the same height flickers** (an emitter's underside on a belly ring's): step one of them 2 cm.
26. **A boolean cut across a warped face folds over itself.** The exporter's triangles of the cut face can lie in the cutter's plane and flicker against the part that fills the cut (`ship_kit.pieces`, `tests/test_ship_flicker.py`).
27. **What lies on the top stays on the top.** Grass or snow given to a whole loft also paints its back wall and underside: colour only the faces that look up and the lip that hangs over (`tests/test_terrain.py`).
28. **A shared name brings shared fittings.** A prop whose name matches an `emitters.SPECS` key inherits its lights and switches: check the sidecar of every new model for entries it should not have, or lacks.
29. **A hung thing is carried.** A hammock, fly, ring or lamp ends on a post, trunk, hook or wall that reaches the ground or its mount; a ring in mid-air carries nothing.
30. **A marking that follows the mesh grid looks like pixels** (squares and stair steps): cut its own outline into the faces.
31. **A colour template changes every zone that shows,** or is named after the part it changes; one zone left in the base colour (a third stone, a second lichen tone) reads as a fault (`tests/test_paints.py`).
32. **A digit, strap or lapel is joined, not parked beside.** A thumb grows out of the palm (one skin from the hand to the thumb's middle joint, `tests/test_people_thumbs.py`), a strap runs from where it is held to where it is held, and hair that shows below a hat joins the hair under it.
33. **Cloth lies on cloth.** Pockets, collars, plackets and aprons follow the surface under them, corner by corner, with the same bone weights (and, on a skirt, the same columns and diagonals), or they stand off as boards when the body bends.
34. **A haircut is a shape**: a hairline that rises and falls, volume on one side, something tied or hanging. One smooth dome with a straight rim reads as a swim cap, and two of the cast must not share a cut.
35. **A joint is looked at from behind and from the side, close** (within half a metre), at rest and at the ends of its turn. From the front, a neck that stops short of the skull, a collar standing 3 cm open and a flat rim under the head all look right. The neck goes up into the skull and down into the collar, and the turn is spread along it (`tests/test_people_joints.py`).
36. **Trunk and legs are one skin.** Legs lofted as tubes of their own leave a rim and a notch round the hip: the hips are the widest part and fork into both thighs (`Skin.fork`).
37. **A small flat thing follows what it is fixed to** (badge, button, buckle, cap patch): tilted with the slope, edge sunk (`kit_pieces.laid`), never an upright plate.
38. **What slides on a surface slides, not turns.** A plate turned about a point behind it tips one edge into the surface; the eye bones are keyed by position, square to the face.
39. **An edge turned in reaches what is under it.** A vest's armhole and front, a skirt's waist and an apron string end inside the layer beneath, never a few millimetres above it (that slot shows the inside of the garment, and the background), and a lining's floor faces up and its roof down (aim each strip across the opening, not all the same way).
40. **A detail on a bending surface is part of the surface.** A strap, pocket, button, placket or lapel laid over a garment sinks into it or stands off it; cut it into the faces and paint it (`fresh_mesh.Skin.inlay`).
41. **Planted feet are on the floor and still in every clip** (2 mm and 5 mm): solve the leg to the foot (`clip_kit.plant`), key linear, and check every mesh of every outfit.
42. **A test reads every mesh.** A GLB with outfits has one mesh each; `meshes[0]` leaves the others unchecked.
43. **Hanging hair stays on the back** when the head turns: weight it to the head only above the collar, and keep it clear of a collar.
44. **A walk lands on a straight leg.** Keeping feet still with flat soles and low hips reads as creeping: heel strike, roll to the toes (the contact goes back with the floor, not the ankle), knees under 20 degrees at strike and mid-stance, hips rising over each foot (`gp_clips.walking`, `GAITS`).
45. **Long clothes go with the legs.** A skirt or coat weighted to the hips is walked through: weight each side like that side's leg at the same height, with cloth rows where the leg bends, and check every second key of every clip (`tests/test_people_cloth.py`). A hat needs an underside, or one looks up into it and through.
47. **A pad is a swelling, not a ball, and a body does not end in a disc.** Whisker pads and lips are the muzzle's own rings drawn out, coloured in the skin; a blunt end closes in shrinking rings; a ridge or a turned corner fades in over two stations or it reads as a ledge (`tests/test_sea_life.py`: `proud_balls`, `end_discs`, `width_steps`).

46. **A clip that barely moves is a fault.** Look at eight frames of each clip from the side and the front: a walk strides, a run is faster, strides further and carries the body differently, a hover's parts stir against each other. `tests/aliencheck.py` holds the alien ones to a share of the body's size. A limb that bends fore and aft swings like a hinge (`Pose.reach`), or a long stride flings the knee out sideways. A robe glides: small steps inside it, and a test that no leg vertex is outside the cloth above the hem at every second key.

47. **Cloth and limbs are checked at every key.** A robe split into panels opens at the seams: make it one closed skirt, share its points between the legs' bones, and give it rings enough to bend over a knee. No limb passes through another, at any key or half way to the next, for every pair (`tests/alienlimbs.py`). Key a fast clip at the file's own rate, or the guessed keys in between dip the feet.
48. **A run is a run.** Land under the hips on a bent knee, sink in the support, push off and fly: never a drop into a split, never a foot under the floor between keys (key a fast clip finely), elbows bent, a shorter swing in a long skirt (`tests/test_people_run.py`).

49. **A guard has balusters** (or panels) close enough that no child goes through; a rail on two posts is not a guard.
50. **What stands, stands on something.** A canopy post or a step must not end in the grass beside its apron: the paving covers the whole footprint and runs on past it.
51. **A wall taken off shows a plain top.** Cut-away views (a storey hidden) show the tops of walls and the ends of reveals: they take the wall's colour, not a room's.
52. **No protected emblems.** The red cross, crescent and crystal are protected by law; a hospital's sign is a white H on blue.
53. **An inside corner is not an outside one.** A band course or plinth that runs on past a corner by its own depth pokes through into the room behind it where the outline turns inwards (a wing behind a block).
54. **One wall in one place.** Where an upper outline runs on past a shorter lower one (either side of a wing), the band between them must be one wall: two on top of each other render black and flicker.
55. **What is dug in has walls all round and a way out.** A floor below ground needs pit walls up to floor 1 along every side, a sunk landing whose steps reach the ground, and a guard on the open sides; the walk test climbs out with only that door open.
56. **A storey that opens into the one below fills the floor's depth.** A room two storeys high has no floor cells, so the walls beside it need liners through that depth, and its open edge a guard.
57. **Two walls in line that meet at a corner are one wall.** Each runs on to the far face of the crossing wall, so they overlap and show a black line. Join them in the plan.
58. **Posts and columns stop a few millimetres short of the walls' cut tops**, or the two share a face where a wall runs into one.
59. **A turning leaf inside a segmented drum is measured to the flat pieces**, not to the circle: the chords are nearer the middle.
60. **A door in a wall with no plinth still has a sill**: the wall goes down to the ground, or there is daylight under the door.
61. **Every top at a cut plane is there, and only once.** An upright without its top (a mullion, a corner post) shows a black hole when the storeys above are hidden; two tops in one place flicker: crossing walls, a ladder post under a hatch frame, a rail in a post. Cap what reaches the cut, and stop the thinner piece a few millimetres lower (`tests/test_big_cut.py`).
62. **A part's name is not one the viewer makes up.** Loading a mesh with two materials, three.js names its pieces `Door1_1`, `Door1_2`, so a second door called `Door1_2` is never found and cannot be opened. Number repeats with letters (`Door1B`); `tools/check_site.py` refuses the other names.

48. **A paint part paints what its name says.** Render each part alone in a loud colour and look: a swatch shared with another place (a holdfast's bark on three fronds, a foot line that is the whole underside, an "Upper half" on the bottom) makes the name a lie. Rename it or give the other faces their own swatch (`tests/test_sea_paints.py`, `misplaced`).

**When someone finds a fault, it is a kind of fault, not one fault.** Look for it in every model of the group and in the other groups, fix the cause in the shared helper, add a test that fails on the old files where numbers can catch it, and add it to this list in the same PR.

## Markers and `interactions.json`

`Prop.part()` (moving parts), `Prop.slot()` (where items go), `Prop.emit()` / `Prop.trait()` (lights, sounds, switches; `emitters.py` has a table per prop) export marker empties (`Slot_`, `Light_`, `Sound_`, `Switch_`) and entries in `art/data/interactions.json` (and the per-model interactions files). The marker empties are not in the GLBs. Add a prop's markers to `emitters.SPECS` (position as a fraction of its bounding box), not inside every style's function.

## After the build: the site's files

A new or changed model is not finished until the browser has it. In this order:

1. Add or edit the entry in `tools/catalog.py` (three-level `category/group/kind` type, tags, variants; the rules are tested).
2. Build it: in Blender, `runpy.run_path(r"<repo>/tools/build_site_assets.py", init_globals={"GROUPS": ["<group>"]}, run_name="__main__")`, one group per call (group names are the keys of `BUILD` in `tools/catalog.py`; `ONLY=[...]` limits an animals or people group). It runs the art script, writes the GLB into `site/models/` and the facts file into `out/meta/`, and removes what it built. Writing GLBs with `common.configure(formats="fbx,glb")` alone goes to `out/glb/`, which the site does not read. New builds carry the credit line (`GLB_COPYRIGHT` in `common.py`); older files: `python tools/stamp_glb.py`.
3. `python tools/make_manifest.py`, then thumbnails: `python tools/thumb_server.py` and open `http://localhost:8766/tools/thumbs.html` (`?only=ID,ID` for some).
3b. Name the colour-picker parts in `art/data/part_names.json` (`{id: {swatch name: area}}`, and `"$main": "Case"` for a model with a single colour); a one-colour model left as "Main" fails `tests/test_paints.py`. `python tools/make_manifest.py --part-names` applies it to the committed manifest. Names follow `tools/color_names.py` (`tests/test_color_names.py` checks them): a thing you can point at, at most 4 words, no hue or bare material words, American spelling, at most two things joined, unique in the model. Moving parts get their names from the node names (`Door_FL`, `DoorLeft`, `Drawer1`; `tools/part_labels.py`).
4. `python tools/check_site.py` and `python -m unittest discover -s tests -t .`.
5. Run the site (`cd site && python -m http.server 8000`) and open the model: size, which way it faces, moving parts turn about the right pivots, clips play. Say what you looked at.

Keep the counts in README and NOTES.md in step with the manifest (the count appears in the badge, the intro and "The asset browser"); docs whose counts did not match the code were a repeated review finding.

## Review lessons

Reviews of this pipeline found, repeatedly: grime and decals floating or buried; slot/pivot hierarchies that do not survive the axis conversion (hang empties off the body, not a part); sockets measured from stale bounds (call `view_layer.update()`); `.001` name suffixes from leftover objects; stale exports after a shared change. After a change to a shared helper, rebuild everything and check a few outputs by eye.

Cutting markings into a surface and laying wing covers on a body (insects) left faults that passed the first tests (all in `tests/test_insect_markings.py` now): hairline cracks where a split point was put back from a face that was not quite flat, so it missed the neighbour's edge (every surface must stay closed, no sliver triangles); a body showing through a cover whose top was sampled along one diagonal only; cover fronts kicked up on the collar because it was part of the height they were laid on (build the cover before the part it tucks under); and a marking test with fixed limits that a small raised block, proud spots and moved spots all passed (scale limits to the model, compare mirrored places, and prove a new test on made-up bad cases).

Spots cut into a trunk that has welded leg openings (the fawn) must stay clear of the openings: a cut that reaches one splits its rim and leaves the leg seam open (`tests/test_leg_weld.py` catches it).

A later review found more: two covers that stop a hair short of the midline at their tips show the floor; a flat underside pokes through a top that dips between its edges; an ear-clipping step that assumed convex faces turned a moth's hind wing tops inside out (check that no underside is the topmost face).
