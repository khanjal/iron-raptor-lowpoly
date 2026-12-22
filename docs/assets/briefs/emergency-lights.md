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
| GV_Ambulance_White_01 | as it is | Light_L, Light_R | its roof lamps, split |
| GV_Van_Fbi_01 | as it is | Light_L, Light_R, Light_C | its roof bar, split |
| Tow truck | as it is | Light_L, Light_R | roof beacon, split |
| Work lamp on a stand | new, about 1.0 m | one lamp head | tripod or post with a foot |

MIB vehicles: black, smoked see-through glass, black wheels and bumpers, no writing, no badge, no roof bar.

## MIB sedan, part by part (m; -Y is forward, +X the driver's side)

| Part | Size | Place | Attached to |
| --- | --- | --- | --- |
| body, doors, hood, trunk, wheels | police sedan, 5.0 x 2.0 x 1.5 | as `fresh_sedans.Police` | each other |
| grille panel and 3 slats | 0.72 x 0.26 | nose, z 0.53 to 0.79 | nose panel |
| headlamps | 0.34 x 0.10 each | |x| 0.45 to 0.79 | nose panel |
| bumpers, front and rear | full width x 0.13 | z 0.37 to 0.50, dark | two irons each |
| grille lamps | 0.20 x 0.035 each | |x| 0.07 to 0.27, on the slats | grille (Light_L / Light_R) |
| windshield lamps | 0.30 x 0.05 x 0.085 | behind the glass at z 1.42, |x| 0.14 to 0.44 | roof front edge |
| shelf lamps | 0.30 x 0.05 x 0.037 | parcel shelf, |x| 0.14 to 0.44 | shelf |
