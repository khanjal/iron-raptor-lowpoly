# Brief: wearing a model as a VR body

Which of the people (`GP_*`) and aliens (`GA_*`) can be worn in VR: the camera sits at the model's eyes, the player's hands and fingers drive its hands, and the player sees its chest, arms and hands. `tools/vr_check.py` measures it from the GLB; `python tools/vr_check.py [ids...] [--json PATH]`. No model changes come with this brief.

## Levels

| Level | On the site | Means | Needs |
|---|---|---|---|
| `body` | VR body | a full body with tracked fingers | points 1-10 |
| `no-fingers` | VR body, no fingers | a body with whole hands that hold things, driven by controllers: hands without fingers | points 1-5, 9 and 10; only `fingers`, `finger_roots` and `fist` are lacking, `fingers` among them |
| none | nothing | not wearable yet | anything else; the failed points are in `missing` |

A model that has fingers but a poor fist, a root that stands out or no `Fist` clip gets no level.

## Two ways to play

The models must serve both.

| | Standing | Seated |
|---|---|---|
| Moving | the sticks, or point at a spot and jump there | the controllers are an ordinary gamepad |
| Looking | the head; the whole body turns with the player | only the head looks around; the body stays as the game has it |
| Hands | the player's own hands drive the arms (IK) and fingers | clips move them |
| What must look right | own chest, arms, hands and feet from standing eye height | the neck and head turned and tilted far with the body still; looking down: chest, arms and the held item; the arms of every clip (idle, walk, run, carry, sit) seen from the eyes |
| What it needs | "VR body" (or "VR body, no fingers" with controllers) | eyes, a head that hides and good clips; fingers only as the clips pose them |

The seated view is judged on pictures, and those are not made yet.

## The points

Meters, glTF axes (+y up, +z forward). Each outfit is checked, and a point passes only if it passes on every one.

| # | Point | Needed | Why | How it is tested | Number |
|---|---|---|---|---|---|
| 1 | `neck` | a neck joint above the head joint, both with skin | the head turns without dragging the chest | joint chain and weights | |
| 2 | `eyes` | eye joints (a pair, or one) | the camera goes at their middle | the eye point is ahead of the head joint and within the height of the head's vertices; reported with its offset from the head joint | offset z > 0 |
| 3 | `head_hides` | the head hides on its own | the camera is inside it | its own primitive ("own part"), or no arm joint below `Head` ("by joint"); then the nearest remaining face is measured from the eye point | at least 0.10 m |
| 4 | `arms` | upper arm, lower arm and hand on both sides, in one chain | arm IK | joint names and chain; the shoulder is optional (noted, not failed); a front limb whose hand skin is within 0.15 m of the floor walks and is a leg (not for a model whose only skin is its arms: a pair of hands has no floor) | |
| 5 | `wrist_twist` | the wrist does not pinch when the hand turns | players turn their hands | the hand is turned 90 degrees both ways about the forearm's axis (linear blend); blended points and edge middles of triangles that hold hand and forearm keep their distance from the axis. Separate shells pass if the hand reaches into the sleeve ("cuff N mm") | keeps 0.70; cuff at least 0 mm |
| 6 | `fingers` | a thumb and two more fingers or claws, on both hands | tracked hands | digits with at least 2 joints (leaf tips excluded) that hold skin; pinch (the thumb and index chains together span the distance between their roots) is noted | thumb + 2, 2 joints |
| 7 | `finger_roots` | every digit's root stays in the palm | a root that stands out shows as a spike or a step | at rest and with the three joints bent 70, 75 and 45 degrees toward the palm (side and axis from the joints), the digit's first ring and what is behind its first joint is measured from the palm and the ball of the thumb, where it is behind or above the knuckle. An open root ring outside them fails. Fingers in one mesh with the palm cannot stand out, so a hand of one continuous skin passes by construction: judge its roots in pictures | at most 3 mm x hand size |
| 8 | `fist` | the clip `Fist` closes the hand | a hollow fist or a hanging thumb | on the clip's last key: each fingertip against the palm; the thumb's tip segment against the index or middle finger, on their outer side; the segment before it lies on the fingers or palm (a thumb that loops under them leaves a hole). No clip fails | tip within 8 mm, at most 3 mm into the palm; thumb within 8 mm; the segment before the tip within 5 mm past its first third (all x hand size) |
| 9 | `grip` | `HandSlot_L` and `HandSlot_R` below the hands | where a held thing sits | joints and chain; the distance to the palm is noted | |
| 10 | `floor_scale` | stands (or floats) at real size | VR is 1:1 | lowest rest point, origin, height, evenness of the armature and mesh node scales. With no `foot_*` or `ball_*` joint the body may float, and its origin is under the head joint (else hips or core) | on the floor within 0.02 m, origin within 0.05 m of between the feet; floating up to 0.30 m, within 0.15 m in x and z; height 0.9-2.7 m; scale axes within 0.0001 of each other |
| 11 | `rest_pose` | a T or A pose, mirrored (advice only) | retargeting starts from it; an engine can set the pose | upper arm to hand off level; left and right joints mirrored | 45 degrees; 5 mm |

A half-and-half blended ring turned 90 degrees in one joint keeps 0.707, so it just passes; the edges between coarse rings can still fall below. A forearm twist joint that shares the turn does better, and a cuff avoids the matter.

Hand size is the distance from the wrist joint to the middle knuckle against an adult's 0.11 m.

12. By eye: from the eye point, look down at the chest, arms and hands held 30 cm ahead, and take pictures. No holes, no clipping, no blank inside of a sleeve.

## For whoever uses the models

The people's armatures are scaled 0.66 to 1.17, the way each body's height is set; the skin itself is in real meters, so `floor_scale` passes. A thing put in a hand slot takes that scale, so undo the slot's scale: set the thing's local scale to 1 / the slot's world scale.

Stage 2 will add these clips: `Open`, `Fist`, `Point`, `Pinch`, `Hold`.

## Facts

- OpenXR hand tracking ([joint list](https://registry.khronos.org/OpenXR/specs/1.1/man/html/XrHandJointEXT.html), [specification](https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html)): 26 joints a hand: palm, wrist, thumb metacarpal, proximal, distal and tip (no intermediate), and metacarpal, proximal, intermediate, distal and tip for the four others. The wrist joint is at the wrist's pivot, +Z backward away from the fingertips, +Y out of the back of the hand. The palm joint is in the middle of the middle finger's metacarpal. The grip pose is at the palm's centroid when closing the fist, at the surface of the palm; +X along the palm's normal (away from the palm in the left hand, into it in the right); -Z through the tube the curled fingers make, from little finger to thumb.
- [Unity XR Hands 1.9](https://docs.unity3d.com/Packages/com.unity.xr.hands@1.9/manual/hand-data/xr-hand-visuals.html): the wrist is at the top, and the palm and each finger's first joint are its children. Not every joint is needed, but one that is included needs all its parents; a whole finger may be left out.
- [Unity humanoid avatar](https://docs.unity3d.com/Manual/ConfiguringtheAvatar.html): at least 15 bones, and a T-pose is required (Enforce T-Pose exists). [HumanBodyBones](https://docs.unity3d.com/ScriptReference/HumanBodyBones.html) has three bones a finger (proximal, intermediate, distal), fifteen a hand, and no metacarpals or tips. The pages read do not list which bones are optional, so this brief claims nothing about that.

## Joint mapping (people rig; `_l` shown, `_r` alike)

| GP joint | Unity humanoid bone | OpenXR joint |
|---|---|---|
| `neck_01`, `Head` | Neck, Head | |
| `Eye_L`, `Eye_R` | LeftEye, RightEye | |
| `clavicle_l`, `upperarm_l`, `lowerarm_l` | LeftShoulder, LeftUpperArm, LeftLowerArm | |
| `hand_l` | LeftHand | wrist |
| `thumb_01_l`, `_02_l`, `_03_l` | LeftThumb Proximal, Intermediate, Distal | thumb metacarpal, proximal, distal |
| `thumb_04_leaf_l` | | thumb tip |
| `index_01_l`, `_02_l`, `_03_l` | LeftIndex Proximal, Intermediate, Distal | index proximal, intermediate, distal |
| `index_04_leaf_l` | | index tip |
| `middle_*`, `ring_*` | LeftMiddle, LeftRing, as index | middle, ring, as index |
| `pinky_*` | LeftLittle, as index | little, as index |

The rig has no palm joint and no finger metacarpals, so the tracked palm and metacarpals are dropped. The four-digit aliens keep the skeleton of five digits; the little finger's joints hold no skin.

## Hiding the head

In the player's own view, scale the `Head` joint to 0.001 and leave the camera at the eye point. The neck then closes to a small cone. Do not drop the head's triangles instead: on the people (not the Grey) that leaves an open, jagged neck, and looking down one sees through the empty body. Keep the full head for other players, mirrors and shadows.

## Seen from the eyes (point 12)

Judged on pictures of the Farmer, Waitress, FBI agent (man), Grey and Insectoid: hands 32-35 cm from the eyes, wrists rolled 90 degrees both ways, fist, point, pinch, and looking down 70 degrees. The other models were not looked at.

| What | People (three) | Grey | Insectoid |
|---|---|---|---|
| Chest and body, head shrunk | clean; the FBI agent shows sky between the lapels and the chest | clean | clean |
| Wrist rolled 90 degrees, both ways | holds; a corner of the wrist pokes out of the sleeve | holds; a step where the hand starts | no wrist: the whole forearm turns |
| Open hand | good | the finger roots stick out of the palm's edge as steps | one hook, no hand |
| Fist and point | the fist stays hollow, the thumb hangs below it, the finger roots stand out behind the knuckles as spikes | the same, more open | not possible |
| Pinch | the tips meet (1-3 mm), the finger's root stands up | the tips meet | not possible |

The fist and the finger roots seen here are now measured (points 7 and 8). Driven with the directions of the people kit's `fist` pose (`art/scripts/kit_hands.py`), today's hands fail both:

| Model | Roots stand out (allowed) | Fingertips from the palm | Thumb from the fingers |
|---|---|---|---|
| Farmer | 12.1 mm (3.3), open ring | 32 mm | 25 mm |
| Waitress | 11.9 mm (3.0), open ring | 33 mm | 24 mm |
| Grey | 6.1 mm (2.3) | 26 mm | 23 mm |
| Reptilian | 13.9 mm (3.5) | 47 mm | 32 mm |
| Shadow | 7.1 mm (3.9) | 64 mm | 48 mm |

## Stage 2a: first-person hands (planned, before any change to the bodies)

A pair of hands with forearms for each playable alien race, made for close view, on a flat screen and in VR. A handheld map device is the first thing they hold.

| Need | Rule |
|---|---|
| Joints | the bodies' names and order for everything the pair has (`lowerarm_l`, `hand_l`, the five digits with their leaf tips, `HandSlot_L`; the same on the right), so a pose carries over; a rig of its own with one root. The Insectoid and the Energy Being get these names here first, and their bodies follow |
| Budget | 2,500-4,000 triangles a pair |
| Looks | the body's colors and marks; the shape (a table of sizes) and the colors (palette names) are data, separate from the builder, because the Grey, Nordic, Reptilian and Shadow are being given new looks |
| Closed | a closed end at the elbow, no open finger roots, no open cuff |
| Moves | raise, hold, tap with the other hand, lower; hold a box; and as hand poses open, fist, point, pinch, grip |
| Scale | the armature at scale 1, so a thing put in a hand slot keeps its size |

Sample first: the Grey with a stand-in disc 25 cm across in the left hand, the right forefinger tapping it. Pictures: from the eyes (field of view 60-70 degrees), from the side, and both hands large from the back and from the palm. The other races wait until it is approved.

The hold is the rim hold (chosen by the owner, 2026-12-22): the left hand at the near rim, the thumb on top in its rest and the fingers under the device, the right forefinger tapping the map. The rim is about 13 mm thick at the thumb rests; its thickness is a parameter of the hold. The Grey's hand is 16 cm from the wrist joint to the longest finger's tip joint, so its fingers do not reach across a 25 cm disc.

### The pair as built

`python art/scripts/fp_hands.py` writes `out/fp/FP_Grey_01.glb` and `.fbx`: 3,552 triangles, one closed skin an arm, drawn as a cage of few quads with one level of smoothing (`art/scripts/cage_hands.py`, sizes in `fp_hands_looks.py`). The solved poses are in `art/data/fp_hand_poses.json`.

| Clips | What they hold |
|---|---|
| `Open`, `Fist`, `Point`, `Pinch`, `Grip`, `Hold` | the free hands, both arms alike; `Hold` is a 6 cm ball |
| `HoldRim`, `HoldUnder`, `HoldSlate` | the map scanner at its rim or carried from below (the right forefinger ready above the map), the slate in both hands |
| `Tap` | from `HoldRim`: the forefinger down onto the map and back; loops |
| `Raise`, `Lower` | into and out of `HoldRim` |

### Markers

The pair's left arm carries six empty nodes for the game's display, shared by every race. They are plain child nodes of a joint, not joints of the skin.

| Name | Joint | Place |
|---|---|---|
| `Forearm_1`, `Forearm_2`, `Forearm_3` | `lowerarm_l` | on the forearm's flat face, from the elbow toward the wrist, evenly spaced, 1 mm above it |
| `Hand` | `hand_l` | the middle of the flat face on the back of the hand, 1 mm above it |
| `Tip_Primary` | `index_03_l` | the index fingertip, on the nail side |
| `Tip_Secondary` | `ring_03_l` | the ring fingertip, on the nail side |

| File | Out of the skin (tips: out of the nail side) | Toward the fingertips | How it was checked |
|---|---|---|---|
| FBX | +Z | +Y | read from the exported file at rest |
| GLB | +Y | -Z | read from the exported file at rest |
| Unity, by the documented FBX import | +Z (local X mirrored) | +Y | not tested in Unity; the effect of "Bake Axis Conversion" is unknown |

### Hands on the bodies

`cage_hands.hand(joints, look, "light")` gives a body its hand: 310 triangles, weighted to the bodies' joint names; `look` sets size, finger length and thickness, which fingers and colors. Given `wrist` (the half size of the arm or sleeve end) it is 326 triangles: the wrist takes that size, the next ring is eased so the arm flares evenly into the hand, and one more ring reaches 14 mm back inside the arm. The hand is a shell of its own that turns inside the arm, all on the hand joint; the arm keeps its end cap, and the hand's inner ring stays open inside it. Tried on `GP_Grey_01` with `wrist` (10.2, 8.9), its arm end's half width and half depth in mm, at the Grey's real size (`size` 1 on the GLB's joints; in the builder, whose skeleton is 1.45 times as large, `size` is 1.45) (a throwaway script in `out/`, not in the repository; the steps are below), the wrist points moved onto the arm's last ring: no step, `vr_check` wrist twist passes ("cuff 15mm", old hand 9 mm), no hand point inside the body or legs at four keys of each of the 15 clips, 1,860 triangles against 1,680; `finger_roots` passes (0 mm, old hand 6 mm). The light hand does not hold its shape in the pair's finger poses (no body clip bends a finger yet): skin measure open 0 crossing pairs, 97 degrees, 0.85 of rest area; pinch 0, 101, 0.62; fist 22, 152, 0.14; point 0, 157, 0.21; grip 4, 146, 0.34 (limits 0, 110, 0.3), so it needs its own poses or weights before it gets finger clips. The steps of the trial: take the GLB of `GP_Grey_01`; drop the old hand shells (every shell weighted only to hand and finger joints); read the arm's end ring at its far end and halve its width and depth for `wrist`; draw the left light hand on the body's left joints (`size` 1 there) and no forearm, and mirror it; move each point of the hand's first ring (`skin.rings[0]`) onto the arm's end-ring point at the same angle about the arm; give the new corners the body's skin colour; write the GLB and run `tools/vr_check.py` on it, then look for hand points inside the body and legs at four keys of each clip and compare the light hand's outline with the full hand's from above, the side and the end. A welded wrist was tried first and reads at most 0.67 against the 0.70 needed: a blend across the triangles of an eight-sided tube pinches. To do it in the builder:

| File | Function | Change |
|---|---|---|
| `art/scripts/fresh_people.py` | `grey`, the arm loop (lines 198-202) | replace `long_fingers` by the cage hand, `mirrored` for the right |
| `art/scripts/fresh_people.py` | `Body.arm` (lines 133-138) | keep the wrist cap; return the last ring |
| `art/scripts/fresh_people.py` | new, beside `long_fingers` (line 251) | add the hand's points and faces to `body.s`, moving `skin.rings[0]` onto the arm's last ring |
| `art/scripts/fresh_people.py` | `long_finger`, `long_thumb`, `long_fingers` (lines 220-261) | stay while the Shadow uses them (line 343) |

The people's hands are `kit_hands.hand` (line 79), called from `kit_body.skin_body` (line 420) over its sleeves, and from the gloves (`kit_wardrobe_accessories.py` line 47). Five fingers come from the same tables, but no human shape has been drawn yet.

## Results

As the tool printed on 2026-12-23, on the site's GLBs:

```
id                        neck  eyes  head_hides  arms  wrist_twist       fingers  finger_roots  fist     grip  floor_scale                rest_pose  level
GA_Crawler_01             ok    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO origin,h 0.88           NO         -
GA_Crawler_02             ok    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO origin,h 0.70           NO         -
GA_Crawler_03             ok    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO origin                  NO         -
GA_EnergyBeing_01         NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    2.24m                      NO         -
GA_EnergyBeing_02         NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    2.61m                      NO         -
GA_EnergyBeing_03         NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    1.63m                      NO         -
GA_Insectoid_01           NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    2.46m                      NO         -
GA_Insectoid_02           NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    2.36m                      NO         -
GA_Insectoid_03           NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    1.43m                      NO         -
GA_PhaseEntity_01         NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO low 0.35                NO         -
GA_PhaseEntity_02         NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO low 1.10,origin,h 0.69  NO         -
GA_PhaseEntity_03         NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO low 0.60,origin         NO         -
GA_SignalIntelligence_01  NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO low 0.52                NO         -
GA_SignalIntelligence_02  NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO low 0.37                NO         -
GA_SignalIntelligence_03  NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    NO low 0.50                NO         -
GA_SyntheticBiologic_01   NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    1.94m                      NO         -
GA_SyntheticBiologic_02   NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    2.22m                      NO         -
GA_SyntheticBiologic_03   NO    NO    NO          NO    NO no hand joint  NO 0     NO            NO clip  NO    2.15m                      NO         -
GA_Watcher_01             ok    ok    0.17m       ok    cuff 42mm         NO 0     NO            NO clip  NO    NO origin,h 2.99           NO 77deg   -
GA_Watcher_02             ok    NO    NO          ok    cuff 41mm         NO 0     NO            NO clip  NO    NO origin,h 2.81           NO 66deg   -
GA_Watcher_03             ok    ok    0.17m       ok    cuff 37mm         NO 0     NO            NO clip  NO    NO origin,h 2.83           NO 64deg   -
GP_Deputy_01              ok    ok    0.15m       ok    cuff 18mm         5        NO 12mm open  NO clip  76mm  1.84m                      0deg       -
GP_FarmerKid_01           ok    ok    0.14m       ok    cuff 13mm         5        NO 8mm open   NO clip  53mm  1.38m                      0deg       -
GP_FarmerSpouse_01        ok    ok    0.14m       ok    cuff 17mm         5        NO 12mm open  NO clip  70mm  1.69m                      0deg       -
GP_Farmer_01              ok    ok    0.15m       ok    cuff 19mm         5        NO 12mm open  NO clip  78mm  1.93m                      0deg       -
GP_FbiAgentF_01           ok    ok    0.14m       ok    cuff 17mm         5        NO 12mm open  NO clip  72mm  1.75m                      0deg       -
GP_FbiAgent_01            ok    ok    0.15m       ok    cuff 18mm         5        NO 12mm open  NO clip  77mm  1.88m                      0deg       -
GP_Grandparent_01         ok    ok    0.14m       ok    cuff 18mm         5        NO 13mm open  NO clip  75mm  1.80m                      0deg       -
GP_Grey_01                ok    ok    0.11m       ok    cuff 9mm          4        NO 6mm        NO clip  55mm  1.40m                      0deg       -
GP_Mib_01                 ok    ok    0.15m       ok    cuff 19mm         5        NO 12mm open  NO clip  78mm  1.88m                      0deg       -
GP_Nordic_01              ok    ok    0.12m       ok    cuff 8mm          5        NO 15mm open  NO clip  91mm  2.11m                      0deg       -
GP_Reptilian_01           ok    ok    0.15m       ok    cuff 26mm         5        0mm           NO clip  84mm  2.01m                      0deg       -
GP_Shadow_01              ok    ok    0.11m       ok    cuff 70mm         4        NO 7mm        NO clip  93mm  2.07m                      0deg       -
GP_Sheriff_01             ok    ok    0.16m       ok    cuff 20mm         5        NO 13mm open  NO clip  83mm  2.06m                      0deg       -
GP_Waitress_01            ok    ok    0.14m       ok    cuff 17mm         5        NO 12mm open  NO clip  72mm  1.73m                      0deg       -
GP_Worker_01              ok    ok    0.14m       ok    cuff 18mm         5        NO 11mm open  NO clip  77mm  1.92m                      0deg       -
```

- No model reaches a level. Every `GP_*` model passes `grip` (the hand slots) and waits for `finger_roots` (the Reptilian's passes) and `fist` (no clip); all other required points pass.
- The tool notes each `GP_*` armature scale.
- No alien has finger joints. The Watchers have arms and hands; the other aliens have no hand joints.
