# Brief: emergency lights and agency vehicles

Light bars and hidden lamps the game can switch on. Every lamp group is a node of its own (`Light_L`, `Light_R`, and `Light_C` where
there is a middle one), modelled dark (unlit lens colours), with a `light` marker on each lamp that names its node in `part`. The
node is a moving part with no travel.

Research: a full-size sedan is about 5.0 x 1.85 x 1.5 m; an unmarked federal car is plain black with dark glass, its lamps flush
behind the grille, at the top of the windshield or dash and on the parcel shelf, so that nothing shows until they flash. A roof
light bar is 1.1 to 1.4 m wide with red on the driver's side and blue on the other in most US states.

## Parts

| Model | Base | Light parts | Where |
| --- | --- | --- | --- |
| GV_Police_MIB_Sedan_01 | police sedan body | Light_L, Light_R: cold green lenses in dark housings | grille, top of the windshield inside, rear shelf |
| MIB SUV (GV_Police_MIB_SUV_01) | SUV body | Light_L, Light_R as the sedan | grille, top of the windshield, rear window |
| GV_Police_Deputy_01 | SUV body | Light_L, Light_R, Light_C | roof bar |
| GV_Police_StatePolice_01 | police sedan body | Light_L, Light_R, Light_C | roof bar |
| GV_Police_FBI_SUV_01 | SUV body | Light_L, Light_R | grille and windshield, hidden |
| GV_Police_Sheriff_01 | as it is | Light_L, Light_R, Light_C | its roof bar, split |
| GV_Ambulance_White_01 | as it is | Light_L, Light_R, Light_C, Light_Rear_L, Light_Rear_R, Light_Rear_C | US ambulances run red, not red and blue: red, a small clear, red in front; red, amber, red along the roof's rear edge |
| GV_Van_Fbi_01 | as it is | Light_L, Light_R, Light_C | its roof bar, split |
| RS_TowTruck_01 | as it is | Light_L, Light_R, Light_C | its roof bar, split: amber, amber, a white middle |
| Work lamp on a stand | new, about 1.0 m | one lamp head | tripod or post with a foot |

MIB vehicles: black paint (`rubber_b`), smoked glass (`clear_smoke`, 78 % opaque), a thin dark chrome line, pale headlamps, black wheels and bumpers, no writing, no badge, no roof bar.

## SUVs, part by part (m)

| Part | Size | Place | Attached to |
| --- | --- | --- | --- |
| platform, doors, hood, engine, cabin | the sedan's, belt 0.15 higher | as the sedan | each other |
| wheels | 0.38 radius x 0.28 | y +-1.35 | axles, as the sedan |
| roof | 1.55 x 2.87, top at 1.83 | y -0.53 to 2.34 | windshield header and posts |
| middle and rear posts | 4.5 cm | behind the rear door and at the tail | side panels and roof |
| quarter windows | 1.2 long | over the load floor | posts, side panel, roof |
| load floor and its front board | 1.72 x 1.19 | z 0.81 to 0.84 | side panels |
| Liftgate (hinge at the roof, 80 degrees) | 1.58 x 1.05 with a window | tail | two brackets under the roof |
| roof bar (deputy) | as the sheriff's | on the roof | two feet |

## Work lamp (GL_WorkLamp_01, 0.6 x 0.55 x 1.03)

| Part | Size | Place | Attached to |
| --- | --- | --- | --- |
| foot: two runners, a cross tube, four rubber ends | 0.40 x 0.50 | on the floor | each other |
| post and height clamp | 3.6 cm tube | z 0 to 0.70 | cross tube |
| yoke | 0.38 wide | z 0.69 to 0.89 | post |
| two pivot knobs | 4 cm | sides of the head | yoke and shell |
| shell, rear hump, dark face, lens (`Light_C`) | 0.29 x 0.22 x 0.12 | z 0.87 | knobs |
| wire guard, handle | 1 and 2 cm rod | front, top | shell |
| cable and plug | 1.6 cm | back of the head, down the post, on the floor | hump |

## MIB sedan, part by part (m; -Y is forward, +X the driver's side)

| Part | Size | Place | Attached to |
| --- | --- | --- | --- |
| body, doors, hood, trunk, wheels | police sedan, 5.0 x 2.0 x 1.5 | as `fresh_sedans.Police` | each other |
| grille panel and 3 slats | 0.72 x 0.26 | nose, z 0.53 to 0.79 | nose panel |
| headlamps | 0.34 x 0.10 each | |x| 0.45 to 0.79 | nose panel |
| bumpers, front and rear | full width x 0.13 | z 0.37 to 0.50, dark | two irons each |
| grille lamps | 0.20 x 0.035 each | |x| 0.07 to 0.27, on the slats | grille (Light_L / Light_R) |
| windshield lamps | 0.30 x 0.05 x 0.085 | under the roof edge at z 1.42, |x| 0.14 to 0.44 | roof front edge |
| shelf lamps | 0.30 x 0.05 x 0.037 | parcel shelf, |x| 0.14 to 0.44 | shelf |
