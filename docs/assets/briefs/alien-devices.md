# Alien devices (`AD_`)

30 models in `art/scripts/alien_dev_*.py`, type `sci-fi/<race>-tech/<kind>`: six families, so that whatever stands in a room says who lives there. Races as on the site (`GA_`, `GP_` models, `docs/assets/briefs/aliens.md`). Own designs only. Sizes are the project's choice, fitted to the user: a Grey (1.2 m) has low tables.

## The shape language of each family

Told apart in black silhouette, before color. A model takes at least three of its family's shapes and none of another's.

| Family | Silhouette | Shapes | Works by | Colors |
|---|---|---|---|---|
| Insectoid | humped, on bent legs | overlapping shell plates, six-sided cells, legs with a knee above the body, hooks | cells pressed with claws, resin that stores | `beetle_green`, `leaf_dark`, `horn_cream`, `glow_amber`, resin `clear_brown` |
| Energy Being | flame, light, open | long crystals, thin pale ribs that hug a light without closing on it, forked tips | light that is held, never touched | `glow_cyan`, `glow_white`, `clear_cyan`, ribs `paint_white`, `metal_galv` |
| Grey | smooth egg on a thin stem | eggs, lenses, seamless curves, three thin legs, black almond screens | a palm on a pad | `alien_grey`, `siding_grey`, `black`, `glow_green` |
| Reptilian | heavy, stepped, wedge | stepped blocks, scale rows, fangs that brace, wide feet | levers and weight, heat | `leaf_dark`, `alien_gold`, `rust_dark`, `glow_amber`, `glow_red` |
| Nordic | slender, sweeping | leaf and harp curves in pairs, thin foot, a disc or a drop of light | strings and touch | `enamel_white`, `alien_gold`, `siding_blue`, `glow_white`, `glow_cyan` |
| Shadow | jagged, thin, black | uneven thorns, broken-mirror plates, one bright slit | it swallows light | `shadow`, `black`, `alien_dark`, `glow_white` |

## Rules

- Each reads as a device: a place to use it (pad, groove, handle, cell), a thing it does, a source of power. Alien does not mean random.
- **Nothing floats.** Crystals sit in ribs, lids on hinges. (A race may hover; its tools do not.)
- Moving parts are real: a bail swings about the two pins that carry it, a pod's lid has its hinge.
- See-through only with something behind. Floor pieces stand on z = 0; hand devices stand in their own rest.
- 600-1,200 triangles for hand devices, 1,000-2,500 for floor pieces, up to 3,000 for gateways. A gateway's opening is at least 1.0 x 2.0 m clear and empty (the light sheet is a moving part named `Field` on a slide, so a game can hide it).

## Members

| Id | What | Size (w x d x h) | Parts | Moves |
|---|---|---|---|---|
| AD_InsectoidConsole_01 | Cell console | 1.20 x 0.80 x 1.20 | body of shell plates on four kneed legs, sloping face with 19 six-sided cells, some lit | none |
| AD_InsectoidCradle_01 | Egg cradle | 0.90 x 0.90 x 1.10 | three hooked legs hold a see-through amber egg with a curled larva, shell collar | none |
| AD_InsectoidResinJar_01 | Resin sample jar | 0.22 x 0.22 x 0.34 | resin drop with a seed pod inside, plated cap, three hook feet | Cap hinge |
| AD_InsectoidStinger_01 | Stinger injector | 0.14 x 0.46 x 0.20 | curved plated body, sac of amber, long curved sting, claw loop to hold | none |
| AD_InsectoidBeacon_01 | Hive beacon | 0.70 x 0.70 x 1.70 | bent-leg foot, ringed stalk, four wing blades round a lit comb | none |
| AD_EnergyLamp_01 | Light cradle | 0.60 x 0.60 x 1.40 | four thin ribs rise from a foot and lean in round a double-pointed crystal that stands on a prong | none |
| AD_EnergyVessel_01 | Traveling vessel | 0.44 x 0.44 x 0.85 | see-through flask with a twisting flame inside, ribs, carrying loop | Cap hinge |
| AD_EnergyConsole_01 | Light harp | 1.10 x 0.60 x 1.30 | a tall and a short forked horn, six slanting rods of light rising from the short side to the tall one in two rows at different depths, an upper rib that holds their tips, crystal foot (no row of upright lights on a curved arm: that is a candelabrum) | none |
| AD_EnergyShard_01 | Hand shard | 0.12 x 0.10 x 0.32 | crystal gripped by three ribs, stands on its rib ends | none |
| AD_EnergyGate_01 | Flame gateway | 2.40 x 0.70 x 3.30 | two rising flames of crystal that meet at forked tips, light sheet | Field |
| AD_GreyTable_01 | Examination table | 0.85 x 1.90 x 1.60 | smooth bed on one stem and three toes, arched arm with a lamp and three slim tools | Arm hinge |
| AD_GreyConsole_01 | Palm console | 0.60 x 0.50 x 1.00 | egg head on a thin stem, long-fingered palm shape in the slanted top, black almond screen. Accepted as built: 0.52 x 0.55 x 0.97 (the egg head is narrower and the toes reach deeper) | none |
| AD_GreyProbe_01 | Probe in its rest | 0.12 x 0.30 x 0.12 | teardrop handle, thin stalk, lit bead; open egg-cup rest | none |
| AD_GreyCase_01 | Sample egg | 0.36 x 0.28 x 0.34 | egg split round its middle, five sealed vials standing in it | Lid hinge |
| AD_GreyPod_01 | Sleeping egg | 1.00 x 1.10 x 1.90 | leaning egg on three toes, see-through front, sleeper's padded bed and dark shape | Front hinge |
| AD_GreySlate_01 | Handheld slate | 0.44 x 0.04 x 0.28 | twelve-sided tablet held in both hands (see below) | none |
| AD_ReptilianConsole_01 | War console | 1.60 x 0.90 x 1.30 | stepped plinth, wedge desk held by fangs, two big levers, scale rows, red map | two lever hinges |
| AD_ReptilianBrazier_01 | Signal brazier | 0.80 x 0.80 x 1.60 | stepped foot, four fangs hold a bowl of lit coals and flame tongues | none |
| AD_ReptilianIncubator_01 | Egg warmer | 1.20 x 0.90 x 0.90 | scaled trough of warm stones with three eggs, heat hood that shuts on the trough's rim, a power block behind | Hood hinge |
| AD_ReptilianBlaster_01 | Claw-guard blaster | 0.14 x 0.52 x 0.26 | wedge body with scale plates, fanged muzzle, guard shaped as three claws, on a stand | Trigger slide |
| AD_ReptilianGate_01 | Stepped gateway | 3.00 x 1.00 x 3.00 | stepped sides leaning in, fanged lintel, gold band, light sheet | Field |
| AD_NordicConsole_01 | Harp console | 1.20 x 0.60 x 1.50 | sweeping harp frame with nine strings of light over a leaf-shaped desk | none |
| AD_NordicBed_01 | Healing bed | 0.90 x 2.10 x 1.50 | leaf-shaped bed on a thin foot, two crossing arches with a drop of light | none |
| AD_NordicLamp_01 | Leaf lamp | 0.40 x 0.40 x 1.60 | three stems twist up and open round a drop of light | none |
| AD_NordicMedallion_01 | Medallion in a case | 0.18 x 0.16 x 0.16 | leaf-shaped case, sun disc on a cushion with a chain | Lid hinge |
| AD_NordicGate_01 | Leaf gateway | 2.60 x 0.70 x 3.40 | two leaves lean together, gold edge, drop of light at the meeting point, light sheet | Field |
| AD_ShadowLantern_01 | Dark lantern | 0.30 x 0.30 x 0.60 | thorn cage round a black shard with one white slit, hooked handle with a hand grip | Bail hinge |
| AD_ShadowCoffin_01 | Rest coffin | 0.90 x 0.80 x 2.30 | tall jagged case, lid of broken plates with a slit of light, dark hollow inside | Lid hinge |
| AD_ShadowConsole_01 | Broken-mirror console | 1.10 x 0.70 x 1.50 | thorn legs, seven mirror plates at different tilts, slit lights | none |
| AD_ShadowGate_01 | Thorn gateway | 2.60 x 0.70 x 3.30 | two bundles of uneven thorns that cross on top, thin white slit sheet | Field |

Presets: every family can be painted as each of two or three "houses" (another frame color, another shell color...), each named for the color of its largest part, plus Unlit (all lights out: `glow_*` to `alien_dark` or `screen`).

## The Greys' handheld slate (AD_GreySlate_01)

A chunky tablet held in both hands: twelve-sided outline, widest in the middle, broad bevels, gray-green that fades from light on top to dark below, matte. No writing and no labels. It is built in `art/scripts/grey_slate.py`. Front (to the holder) is -Y; the origin is the middle of the screen's surface. **L and R are as the person holding it sees them** (L is -X), for the lamps and the grips. About 600 triangles (580). The wanted screen is 0.36 x 0.22 and the body 0.44 x 0.28 x 0.03; the screen's bow and the lens on the back make it 0.037 deep over all.

| Part | Node | Size (m) | Where | Attached by |
|---|---|---|---|---|
| Body | `AD_GreySlate_01` | 0.44 x 0.28, 0.03 thick (y 0.004 to 0.034) | one closed shell: back face, back bevel, edge, broad front bevel, dark face, a well behind the screen | the whole |
| Notch | in the body | 0.032 wide at the top, 0.021 at the bottom, 0.008 high, 0.003 deep | top bevel, middle | cut into the shell |
| Back lens | in the body | 0.14 x 0.05, stands 0.003 out | middle of the back | sunk 0.0075 into the back |
| Screen | `Screen_Main` | 0.36 x 0.22, corners cut, bowed 0.01 (middle y 0, edge y 0.01) | in the well | its edge lies inside the lit rim |
| Lit rim | `Lamp_Rim` | 0.0032 wide, y 0.0082 to 0.0112 | round the screen | the dark face of the body runs into it |
| Side lamps | `Lamp_L`, `Lamp_R` | across 0.011, stand 0.0024 out | side bevels at x -/+0.2065, z 0.056 | sunk 0.003 into the bevel |
| Grips | `Grip_L`, `Grip_R` (empties) | - | lower side edges at x -/+0.213, y 0.019, z -0.05 | - |

**Left and right** are one surface mirrored (the left half is built, the right is its image).

**Screen.** `Screen_Main` has its own material, `GlobalScreen`: a plain dark image until a picture is put there. Its UVs cover the whole surface (its bounding box): u 0 to 1 from left to right as the holder sees it, and in the GLB v 0 at the top and 1 at the bottom, so a picture applied in glTF stands upright. The cut corners cut the picture's corners off. It is not a palette surface, so color presets do not touch it.

**Grips.** The thumbs lie on the front face, the palms press the side edges. In the GLB's axes each grip's **+Y is the way the thumb points** (up along the side edge) and **+Z the way the palm faces** (in, toward the other hand, square to the edge).

**Lamps.** `Lamp_Rim`, `Lamp_L`, `Lamp_R` and `Screen_Main` are listed as `surfaces` in the interactions file, for an engine to light or draw on. The model has no light of its own. Color sections: Top, Upper corners, Sides and back, Lower edges, Lights; presets White, Graphite, Unlit.

