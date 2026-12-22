# Hand gadgets (`SG_`)

Fictional field gear for people and for the alien game: 47 models in `art/scripts/gadget_*.py`, type `sci-fi/gadget/<kind>`. Own designs, nothing from films or games. No real counterpart, so sizes follow the hand or the tool each one resembles (a phone 0.15 m, a drill 0.22 m, a carbine 0.75 m) and a hand's measures: a grip is 0.028-0.042 m thick, cut across either way, and at least 0.095 m long, a trigger sits 0.02-0.03 m in front of it with a guard round it, a finger button is 0.008-0.014 m.

What exists and is not repeated: `SH_Scanner_01`, `SH_Translator_01`, `SH_RepairTool_01`, `SH_PowerCell_01`, `SH_Beacon_01` (alien, grey-green, hexagonal). These are other shapes by other makers.

## Rules for every gadget

- **It looks as if it works.** Every device has: somewhere to hold it, somewhere the power is (a cell behind a latch, a glowing window), somewhere it senses or emits, something to read or press, and a vent or fins if it makes heat. A cable ends in something at both ends.
- **Three makers, told apart by shape:** *Ranger* (expedition gear: chunky, cut corners, rubber bumpers standing proud at the corners, safety colors), *Clinic* (medical: rounded, white enamel, one teal or blue band), *Salvage* (workshop-built: copper coils, exposed tubes, strap-wrapped grips, mismatched plates).
- Handhelds rest on the floor the way they would be put down: upright on a flat base where one exists, a pistol on its side is wrong: it stands on its grip's foot and the muzzle's rest or lies in a small stand that is part of the model. Origin under the middle, front -Y. A pistol's muzzle points -Y.
- Screens, labels, buttons drawn flat are color in the surface (`appliance_kit.painted`); knobs, triggers and keys that stand proud have sides down to the case.
- Light: `glow_*` swatches only where something is lit. See-through (`clear_*`) only with something behind it.
- A shut lid or door sits on its rim all round, within 1 mm: the case's walls or deck come up to it (`SHUT` in the tests has each rim).
- Every light lies within 3 cm of a face that glows or lets it through.
- Chamfer every case. Triangle ceilings by kind: 1,200 for scanners, medical, goggles, communicators, earpiece, translators, stunners, shield, grenades and traps; 1,800 for beam weapons and launchers; 2,000 for trackers, drones, projectors, wrist gear, tools, kits and power. `tests/test_scifi_devices.py` holds the models to these, the sizes below, the grips and each model's lights and sounds.

## Low-poly direction

Looked for on the open web (search results only, paid packs' listings; no pack was opened or saved): the sets described are flat-shaded, a few big shapes a prop, one bright accent. Kept: oversize the part that says what it is (the dish, the claw, the coil) by 20-40 %, at most three colors and one glow a model, thick grips.

## Members

Sizes are width x depth x height in metres. "Moves" names the part, its kind and its limit.

| Id | What | Size | Parts, and what makes it read | Moves |
|---|---|---|---|---|
| SG_Scanner_01 | Pistol-grip scanner (Ranger) | 0.10 x 0.24 x 0.25 | grip with trigger and guard; blocky body; eight-sided dish of 0.10 in front with a glowing pip on a tripod of struts; screen on the back tilted up to the user; cell in the grip's foot | Trigger slide |
| SG_Scanner_02 | Folding scanner (Ranger) | 0.12 x 0.19 x 0.17 open | lower case with a pad of 9 keys and a dial; lid with screen, two sensor eyes on its rim; a hinge barrel across | Lid hinge |
| SG_Scanner_03 | Hoop wand (Clinic) | 0.16 x 0.05 x 0.42 | grip, slim neck, open hoop with six lit pips on its inside, readout at the neck; stands in a round foot | none |
| SG_BioScanner_01 | Medical scanner (Clinic) | 0.09 x 0.12 x 0.07 | palm shell with a hand strap over it; small barrel probe docked in a groove on top, its lens lit; heart trace on the front | Probe slide |
| SG_Communicator_01 | Swing-arm communicator (Ranger) | 0.085 x 0.045 x 0.175 | upright slab with speaker slots, a round screen, a stub antenna, and a microphone arm at its side that swings down to the mouth | MicArm hinge |
| SG_Communicator_02 | Field radio (Ranger) | 0.10 x 0.06 x 0.34 | thick handset, blade antenna on a hinge, channel knob, side talk bar, carrying loop | Antenna hinge, Knob spin |
| SG_Communicator_03 | Collar clip communicator (Clinic) | 0.05 x 0.036 x 0.06 | spring clip with two jaws, speaker mesh, one lit bar | Jaw hinge |
| SG_EarPiece_01 | Ear hook on its charging stand | 0.09 x 0.07 x 0.10 | hook that goes behind the ear, bud, boom microphone; hangs on a small post whose foot glows | none |
| SG_Tracker_01 | Two-handed tracker (Ranger) | 0.32 x 0.09 x 0.24 | round sweep screen between two upright grips like a yoke, thumb buttons, fan-shaped antenna on top | none |
| SG_Tracker_02 | Pointer tracker (Salvage) | 0.095 x 0.113 x 0.117 | brass bowl, floating-looking arrow on a needle under a glass dome, degree ring, lid | Lid hinge, Arrow spin |
| SG_TrackerTags_01 | Tag case (Ranger) | 0.20 x 0.15 x 0.13 open | case with four limpet tags in fitted wells (three legs, lit eye), lid with a small map screen | Lid hinge |
| SG_MultiTool_01 | Drum multi-tool (Salvage) | 0.11 x 0.125 x 0.30 | wrapped handle, drum of five bits (blade, driver, hook, torch, clamp) fanned out round a hub, index latch | Drum spin |
| SG_MultiTool_02 | Fold-out multi-tool (Ranger) | 0.225 x 0.055 x 0.17 | thick handle with three slots along its top, three arms half out, each lying down in its slot when shut: cutter with a lit edge, pincer, probe; each on a visible pin | three hinges |
| SG_PlasmaCutter_01 | Plasma cutter with tank (Salvage) | 0.34 x 0.22 x 0.28 | torch with a bent neck, copper nozzle, short flame; hose to a small twin tank on a base with gauge | Valve spin |
| SG_GripClamp_01 | Lifting clamp (Ranger) | 0.20 x 0.20 x 0.30 | D-handle on top, round body with a lit ring, three jointed claws below that carry it on the floor | three claw hinges |
| SG_StunBaton_01 | Stun baton | 0.07 x 0.07 x 0.55 | ribbed grip, round guard, dark shaft with a copper wire wound round it, two prongs with a spark between; stands on its pommel in a low socket foot | none |
| SG_StunPistol_01 | Stun pistol (Clinic) | 0.07 x 0.26 x 0.19 | rounded body, fat ribbed barrel, twin forks at the muzzle, cell pack across the back, on a low stand | Trigger slide |
| SG_BeamPistol_01 | Beam pistol (Salvage) | 0.07 x 0.28 x 0.21 | four-bar cage round a lit crystal, front lens, three cooling fins on top, wrapped grip, on a stand | Trigger slide |
| SG_BeamRifle_01 | Beam rifle (Ranger) | 0.09 x 0.82 x 0.32 | skeleton stock, grip, foregrip, glass tube with a lit core along the top, muzzle collar, sight; stands on a folding bipod and the stock's heel | Trigger slide, Bipod hinge |
| SG_NetLauncher_01 | Net launcher (Ranger) | 0.20 x 0.50 x 0.28 | four-lobed wide mouth with a folded net and four weights seen in it, two handles, gas bottle under | Trigger slide |
| SG_GrappleLauncher_01 | Grapple launcher (Salvage) | 0.16 x 0.46 x 0.26 | hook with three flukes in the muzzle, open cable drum at the side with a crank | Drum spin |
| SG_Translator_01 | Two-way translator (Clinic) | 0.12 x 0.10 x 0.16 | twin horns pointing left and right from a round body, screen in two halves, foot | none |
| SG_Translator_02 | Translator collar (Clinic) | 0.20 x 0.175 x 0.06 | open neck band, hinge at the back, speaker at the throat, lit line | HalfRight hinge |
| SG_Implant_01 | Nerve implant in its case | 0.13 x 0.113 x 0.10 | small case with a cushion, chip with six curled legs and a lit eye | Lid hinge |
| SG_Implant_02 | Eye implant on a stand | 0.07 x 0.07 x 0.12 | metal eyeball with a lens ring, plug and three wires at the back, held in a three-finger cup | none |
| SG_Injector_01 | Implant injector (Clinic) | 0.056 x 0.18 x 0.20 | pistol shape, glass vial upright on top with lit fluid, short needle guard, plunger at the back | Plunger slide |
| SG_HandCell_01 | Hand cells, two | 0.12 x 0.05 x 0.12 | two slim cells with contact rings, a slot window showing the charge, one spent (dark) | none |
| SG_BlockCell_01 | Block cell with a handle (Ranger) | 0.22 x 0.16 x 0.26 | cut-corner block, rubber feet, lit window on two sides, folding handle, two clip latches | Handle hinge |
| SG_CellCharger_01 | Cell charger | 0.34 x 0.20 x 0.20 | dock with four wells, three cells in it (empty, half, full), lamp by each, cable and plug | three Cell slides |
| SG_HoloProjector_01 | Pocket projector, globe | 0.14 x 0.14 x 0.30 | puck with a lens, see-through cone of light, wire globe with a lit heart standing on the beam | none |
| SG_HoloProjector_02 | Tripod projector, terrain map | 0.55 x 0.55 x 0.75 | three legs, head with three lenses, square see-through sheet with solid lit hills and a marker | none |
| SG_WristUnit_01 | Wrist computer (Ranger) | 0.09 x 0.10 x 0.132 open | cuff with a gap to put it on, flip-up screen over keys | Screen hinge |
| SG_WristUnit_02 | Forearm unit (Salvage) | 0.12 x 0.24 x 0.124 | tapering bracer with two straps, three cells in a row, dish that folds up, keys | Dish hinge |
| SG_Grenade_01 | Stun ball | 0.07 x 0.07 x 0.10 | ball cut by a lit equator, lever along its side, ring pin | Lever hinge |
| SG_Grenade_02 | Foam canister | 0.07 x 0.066 x 0.15 | glass body with fluid between two caps, twist top, three nozzles | Top spin |
| SG_Grenade_03 | Throwing disc | 0.14 x 0.14 x 0.03 | three-bladed flat disc with a finger ring and lit rim | none |
| SG_SnareRing_01 | Snare trap | 0.43 x 0.57 x 0.21 (shut) | low ring with six petals snapped shut over it (they open flat), lit floor in the middle, pull cable to a foot pedal with a sprung plate | six petal hinges |
| SG_TripBeam_01 | Trip beam posts | 1.50 x 0.12 x 0.60 | two stakes with heads facing each other, three thin red beams between, battery at one foot | none |
| SG_Lure_01 | Noise lure | 0.24 x 0.24 x 0.30 | squat tripod, horn that turns, wind-up key | Horn spin |
| SG_ShieldEmitter_01 | Forearm shield | 0.70 x 0.22 x 0.80 | forearm mount lying on two straps with an upright handle; emitter bar with three lenses and a lit slot along its front; a tall shield outline of honeycomb cells of light rising from the slot (no spokes, no hub) | none |
| SG_Goggles_01 | Scanner goggles (Salvage) | 0.17 x 0.19 x 0.09 | two unequal lens tubes open right through (dark see-through glass at the eye), one with a flip-down color filter, leather band closed at the back | Filter hinge |
| SG_FieldKit_01 | Field kit, open | 0.46 x 0.36 x 0.36 open | case with fitted wells: probe, two vials, cell, tweezers, small scanner; pocket and screen in the lid | Lid hinge |
| SG_SampleTubes_01 | Sample tube carrier | 0.26 x 0.12 x 0.24 | carrying bail, six glass tubes with colored samples and caps | Bail hinge |
| SG_RepairDrone_01 | Hover repair drone | 0.62 x 0.62 x 0.32 | body with one eye, four ducted fans on arms, two tool arms folded under, skids on the floor | four Fan spins, two arm hinges |
| SG_RepairDrone_02 | Walking repair drone | 0.50 x 0.50 x 0.36 | round shell on six jointed legs, welding snout, tool rack on its back | Snout hinge |
| SG_RepairDrone_03 | Tracked repair drone | 0.46 x 0.60 x 0.70 | two tracks with wheels, tool drawer, folding crane arm with a pincer, lamp mast | Drawer slide, Arm hinge |
| SG_DroneDock_01 | Drone dock | 0.80 x 0.80 x 0.35 | square landing pad with marks in the surface, charging arm, cable drum | ChargeArm hinge |

Colors: Ranger `basket_orange` / `hi_vis` / `fabric_green` on `rubber` and `office_dark`; Clinic `enamel_white` with `trailer_teal` or `label_blue`; Salvage `copper`, `gold`, `leather_brown`, `metal_dark`. Presets in `tools/catalog_gadgets.py`: at least four a model, and every part that shows changes.
