# Brief: wearing a model as a VR body

Which of the people (`GP_*`) and aliens (`GA_*`) can be worn in VR: the camera sits at the model's eyes, the player's hands and fingers drive its hands, and the player sees its chest, arms and hands. `tools/vr_check.py` measures it from the GLB; `python tools/vr_check.py [ids...] [--json PATH]`. No model changes come with this brief.

## Levels (proposed)

| Level (proposed) | Means | Needs |
|---|---|---|
| `body` | a full body with tracked fingers | points 1-8 |
| `no-fingers` | a body with whole hands that hold things, driven by controllers | points 1-5, 7 and 8 |
| none | not wearable yet | anything else; the failed points are in `missing` |

## The points

Meters, glTF axes (+y up, +z forward). Each outfit is checked, and a point passes only if it passes on every one.

| # | Point | Needed | Why | How it is tested | Number |
|---|---|---|---|---|---|
| 1 | `neck` | a neck joint above the head joint, both with skin | the head turns without dragging the chest | joint chain and weights | |
| 2 | `eyes` | eye joints (a pair, or one) | the camera goes at their middle | the eye point is ahead of the head joint and within the height of the head's vertices; reported with its offset from the head joint | offset z > 0 |
| 3 | `head_hides` | the head hides on its own | the camera is inside it | its own primitive ("own part"), or no arm joint below `Head` ("by joint"); then the nearest remaining face is measured from the eye point | at least 0.10 m |
| 4 | `arms` | upper arm, lower arm and hand on both sides, in one chain | arm IK | joint names and chain; the shoulder is optional (noted, not failed); a front limb whose hand skin is within 0.15 m of the floor walks and is a leg | |
| 5 | `wrist_twist` | the wrist does not pinch when the hand turns | players turn their hands | the hand is turned 90 degrees both ways about the forearm's axis (linear blend); blended points and edge middles of triangles that hold hand and forearm keep their distance from the axis. Separate shells pass if the hand reaches into the sleeve ("cuff N mm") | keeps 0.70; cuff at least 0 mm |
| 6 | `fingers` | a thumb and two more fingers or claws, on both hands | tracked hands | digits with at least 2 joints (leaf tips excluded) that hold skin; pinch (the thumb and index chains together span the distance between their roots) is noted | thumb + 2, 2 joints |
| 7 | `grip` | `HandSlot_L` and `HandSlot_R` below the hands | where a held thing sits | joints and chain; the distance to the palm is noted | |
| 8 | `floor_scale` | stands (or floats) at real size | VR is 1:1 | lowest rest point, origin, height, evenness of the armature and mesh node scales. With no `foot_*` or `ball_*` joint the body may float, and its origin is under the head joint (else hips or core) | on the floor within 0.02 m, origin within 0.05 m of between the feet; floating up to 0.30 m, within 0.15 m in x and z; height 0.9-2.7 m; scale axes within 0.0001 of each other |
| 9 | `rest_pose` | a T or A pose, mirrored (advice only) | retargeting starts from it; an engine can set the pose | upper arm to hand off level; left and right joints mirrored | 45 degrees; 5 mm |

A half-and-half blended ring turned 90 degrees in one joint keeps 0.707, so it just passes; the edges between coarse rings can still fall below. A forearm twist joint that shares the turn does better, and a cuff avoids the matter.

A uniform armature scale passes: the skin is in real meters and the scale is how each body's height is set. But a thing parented to a hand slot takes the scale, so give it the inverse.

10. By eye: from the eye point, look down at the chest, arms and hands held 30 cm ahead, and take pictures. No holes, no clipping, no blank inside of a sleeve.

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

## Seen from the eyes (point 10)

Judged on pictures of the Farmer, Waitress, FBI agent (man), Grey and Insectoid: hands 32-35 cm from the eyes, wrists rolled 90 degrees both ways, fist, point, pinch, and looking down 70 degrees. The other models were not looked at.

| What | People (three) | Grey | Insectoid |
|---|---|---|---|
| Chest and body, head shrunk | clean; the FBI agent shows sky between the lapels and the chest | clean | clean |
| Wrist rolled 90 degrees, both ways | holds; a corner of the wrist pokes out of the sleeve | holds; a step where the hand starts | no wrist: the whole forearm turns |
| Open hand | good | the finger roots stick out of the palm's edge as steps | one hook, no hand |
| Fist and point | the fist stays hollow, the thumb hangs below it, the finger roots stand out behind the knuckles as spikes | the same, more open | not possible |
| Pinch | the tips meet (1-3 mm), the finger's root stands up | the tips meet | not possible |

So a model can pass points 1-8 and still have a poor fist. Before a tag is given, the check needs two more measured points in stage 2: the closed fist (fingertips to the palm, thumb to the fingers) and finger roots that stay inside the palm in every hand pose.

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

To settle in the sample: the Grey's hand is 16 cm from wrist joint to the longest finger's tip joint, so from the middle of a 25 cm disc its fingers do not reach round both edges. The sample shows two holds at real size: the near rim (thumb on top, fingers under), and a grip in the middle of the underside. In each, measure that the thumb leaves the inner 20 cm of the disc free and that the tapping finger reaches the far edge.

## Results

As the tool printed on 2026-12-22 (models on `main`):

```
id                        neck  eyes  head_hides  arms  wrist_twist       fingers  grip  floor_scale                rest_pose  level
GA_Crawler_01             ok    NO    NO          NO    NO no hand joint  NO 0     NO    NO origin,h 0.88           NO         -
GA_Crawler_02             ok    NO    NO          NO    NO no hand joint  NO 0     NO    NO origin,h 0.70           NO         -
GA_Crawler_03             ok    NO    NO          NO    NO no hand joint  NO 0     NO    NO origin                  NO         -
GA_EnergyBeing_01         NO    NO    NO          NO    NO no hand joint  NO 0     NO    2.24m                      NO         -
GA_EnergyBeing_02         NO    NO    NO          NO    NO no hand joint  NO 0     NO    2.61m                      NO         -
GA_EnergyBeing_03         NO    NO    NO          NO    NO no hand joint  NO 0     NO    1.63m                      NO         -
GA_Insectoid_01           NO    NO    NO          NO    NO no hand joint  NO 0     NO    2.46m                      NO         -
GA_Insectoid_02           NO    NO    NO          NO    NO no hand joint  NO 0     NO    2.36m                      NO         -
GA_Insectoid_03           NO    NO    NO          NO    NO no hand joint  NO 0     NO    1.43m                      NO         -
GA_PhaseEntity_01         NO    NO    NO          NO    NO no hand joint  NO 0     NO    NO low 0.35                NO         -
GA_PhaseEntity_02         NO    NO    NO          NO    NO no hand joint  NO 0     NO    NO low 1.10,origin,h 0.69  NO         -
GA_PhaseEntity_03         NO    NO    NO          NO    NO no hand joint  NO 0     NO    NO low 0.60,origin         NO         -
GA_SignalIntelligence_01  NO    NO    NO          NO    NO no hand joint  NO 0     NO    NO low 0.52                NO         -
GA_SignalIntelligence_02  NO    NO    NO          NO    NO no hand joint  NO 0     NO    NO low 0.37                NO         -
GA_SignalIntelligence_03  NO    NO    NO          NO    NO no hand joint  NO 0     NO    NO low 0.50                NO         -
GA_SyntheticBiologic_01   NO    NO    NO          NO    NO no hand joint  NO 0     NO    1.94m                      NO         -
GA_SyntheticBiologic_02   NO    NO    NO          NO    NO no hand joint  NO 0     NO    2.22m                      NO         -
GA_SyntheticBiologic_03   NO    NO    NO          NO    NO no hand joint  NO 0     NO    2.15m                      NO         -
GA_Watcher_01             ok    ok    0.17m       ok    cuff 42mm         NO 0     NO    NO origin,h 2.99           NO 77deg   -
GA_Watcher_02             ok    NO    NO          ok    cuff 41mm         NO 0     NO    NO origin,h 2.81           NO 66deg   -
GA_Watcher_03             ok    ok    0.17m       ok    cuff 37mm         NO 0     NO    NO origin,h 2.83           NO 64deg   -
GP_Deputy_01              ok    ok    0.15m       ok    cuff 18mm         5        NO    1.84m                      0deg       -
GP_FarmerKid_01           ok    ok    0.14m       ok    cuff 13mm         5        NO    1.38m                      0deg       -
GP_FarmerSpouse_01        ok    ok    0.14m       ok    cuff 17mm         5        NO    1.69m                      0deg       -
GP_Farmer_01              ok    ok    0.15m       ok    cuff 19mm         5        NO    1.93m                      0deg       -
GP_FbiAgentF_01           ok    ok    0.14m       ok    cuff 17mm         5        NO    1.75m                      0deg       -
GP_FbiAgent_01            ok    ok    0.15m       ok    cuff 18mm         5        NO    1.88m                      0deg       -
GP_Grandparent_01         ok    ok    0.14m       ok    cuff 18mm         5        NO    1.80m                      0deg       -
GP_Grey_01                ok    ok    0.11m       ok    cuff 9mm          4        NO    1.40m                      0deg       -
GP_Mib_01                 ok    ok    0.15m       ok    cuff 19mm         5        NO    1.88m                      0deg       -
GP_Nordic_01              ok    ok    0.17m       ok    cuff 21mm         5        NO    2.11m                      0deg       -
GP_Reptilian_01           ok    ok    0.13m       ok    cuff 14mm         4        NO    2.01m                      0deg       -
GP_Shadow_01              ok    ok    0.11m       ok    cuff 70mm         4        NO    2.07m                      0deg       -
GP_Sheriff_01             ok    ok    0.16m       ok    cuff 20mm         5        NO    2.06m                      0deg       -
GP_Waitress_01            ok    ok    0.14m       ok    cuff 17mm         5        NO    1.73m                      0deg       -
GP_Worker_01              ok    ok    0.14m       ok    cuff 18mm         5        NO    1.92m                      0deg       -
```

- On `main`, no model reaches a level yet. Every `GP_*` model waits for `grip` only (no `HandSlot` joints); all other required points pass.
- With the GLBs of the branch that adds the slots (`models/people-moves` at 896e52ab), all 15 `GP_*` models reach `body`; `GP_Grey_01`'s slot is 55 mm from the palm.
- The `GP_*` armature nodes carry a uniform scale (x0.66 to x1.17, noted by the tool); the skin itself is in real meters.
- No alien has finger joints. The Watchers have arms and hands; the other aliens have no hand joints.
