# Alien races

Our own designs for a low-poly library "for a game": nothing from films or games, nothing gory. No real counterpart, so sizes are the project's choice, picked against a 1.8 m person. Ids `GA_<Race>_01..03`; `GA_EnergyBeing_01` and `GA_Insectoid_01` keep their ids (the Insectoid its bone names and Idle, Walk, Run, Carry).

Rules for all: face -Y, origin on the floor, metres; palette names only; 1,500-3,000 triangles; rigged, with Idle, Walk or Hover, Run or Dash; bones left for Attack, Hit and Death. Each race is told apart by its black silhouette, and none is a thin-limbed big-headed Grey. Colour templates through at most 5 paint parts.

| Race | Size (m) | Silhouette | Features | Moves | Variations |
|---|---|---|---|---|---|
| Energy Being | 2.0 high, floats 0.2 up | flame with arms, loose shards | glowing core in a see-through shell, two dark slanted eyes, one twisting tail for legs, orbiting shards | Hover, Dash | 01 figure; 02 elder, forked crown, three great shards; 03 young drop of light, many motes |
| Insectoid | 2.3 high | mantis: upright thorax, abdomen behind, bent legs | shell plates, compound eyes, mandibles, spiked forearms, knees and ankles | Walk, Run, Carry | 01 hunter; 02 warrior, shield and scythes; 03 burrower, domed back and shovels |
| Crawler | 2.8 long, 0.9 high | low, long, elbows cocked over the back | belly near the floor, splayed long-fingered hands, blind wide head, back spines | Walk, Run | 01 four limbs, hammer head; 02 six limbs, three jaws; 03 two huge arms and a dragging body |
| Synthetic Biologic | 2.0 high | top-heavy, one arm unlike the other | muscle and shell over a frame, tubes, reverse-jointed legs, low head with a lit slit | Walk, Run | 01 piston fist; 02 ram spike; 03 shield and tanks |
| Signal Intelligence | 1.9 across, centre 1.5 up | rings, blades and antennae round a dot | one eye of light, plates that hold a pattern | Hover, Dash | 01 tilted rings and mast; 02 fan of blades; 03 stack of level rings |
| Watcher | 2.7-3.3 high | tall narrow robe, long still arms | folded robe to the floor, great eye or many | Walk, Run | 01 one eye, tall collar; 02 pointed head, many eyes; 03 bent elder, crescent crest |
| Phase Entity | 1.4-2.0, floats 0.4 up | broken into shifted slices | solid on one side, see-through and fading on the other, lit slit eyes | Hover, Dash | 01 upright figure; 02 glider of blades; 03 hooked crescent |
| Mimic | 1.6-1.9 high | to be chosen | copies others, turns into objects | Walk, Run | not designed yet: five ideas are to be picked from first |

## Main parts (01 of each; variants change them as above)

| Race | Part | Size (m) | Centre or ends | Attaches to |
|---|---|---|---|---|
| Energy Being | core | 0.38 x 0.32 x 0.52 | 0, 0, 1.24 | inside the shell |
| Energy Being | shell, head, tail, two ribbon arms | torso 0.68 wide, head r 0.17 | head at z 1.76, tail to z 0.18 | each overlaps the shell |
| Energy Being | 6 shards | 0.34 long | on a 0.92 x 0.70 orbit, z 1.35 | nothing: they orbit |
| Insectoid | hips, thorax, abdomen | thorax 0.40 wide, abdomen 0.9 long | z 0.92, up to 1.9, back to y 1.0 | a ball at each joint |
| Insectoid | head, mandibles, antennae | 0.42 wide | z 2.02 | neck |
| Insectoid | forearms, small arms, legs | thigh, shin, foot | hip z 0.9, toes on the floor | joint balls |
| Crawler | body, head, two tails | 0.72 wide, head 0.92 wide | belly z 0.2, head y -1.2 | spine |
| Crawler | 4 limbs with hands | elbows z 0.8 | shoulders to the floor | body sides |
| Synthetic | pelvis, waist tube, chest, head | chest 0.9 wide | z 1.0 to 1.86 | each overlaps the next |
| Synthetic | fist arm, frame arm, legs, plates, tubes | fist 0.48 wide | fist z 0.2-0.6 | shoulders, hips, back |
| Signal | eye, 2 rings, 4 plates, mast, antennae | eye r 0.17, rings r 0.48 and 0.66 | centre z 1.55 | nothing: a held pattern |
| Watcher | robe, collar, neck, eye head, arms | robe 0.88 wide at the hem, eye r 0.19 | head z 2.73 | robe shoulders |
| Phase Entity | 8 slices x 3 fading parts, head, arms | 0.8 wide, 1.95 high | z 0.4 to 2.3 | nothing: they hover, shifted |
