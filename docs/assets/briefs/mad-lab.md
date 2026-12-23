# Mad scientist's laboratory (`ML_`)

55 models for issue 229, in `art/scripts/lab_*.py`, type `sci-fi/laboratory/<kind>`. The over-the-top kind, about 1890-1935: slate, brass, copper, oak, cast iron, glass and glowing fluid. Generic designs only. The plain school kit (beakers, microscope) is not here.

## Real things and their sizes

Looked up (vendors' and hobbyists' pages, search summaries): 
- **Tesla coil:** winding height 3-5 times its diameter (thinner for small coils), toroid's tube as thick as the winding and 3-4 times as wide, flat spiral primary under it about 2.75 times the winding's width, at most 15 turns.
- **Van de Graaff generator:** globe 0.20-0.32 m, whole unit 0.50-0.75 m, discharge globe 0.07-0.23 m on its own stem beside it.
- **Knife switch:** slate base about 0.25 x 0.13 m for a small double pole; ours on the wall is a power-house size, 0.6 m high, blades of copper that turn on lower jaws and enter the upper ones.
- **Jacob's ladder:** two rods 0.6-0.9 m, 6-15 mm apart at the bottom, opening to about 0.15 m; the arc starts at the narrow end and climbs.
- The rest from ordinary objects: bench 0.90 m high, table top 0.80, wall switch at 1.5 m, wine carboy 0.45 m, adult 1.8 m on a table 2.0 x 0.75 m, seat 0.45 m.

## Rules

- **Working order:** a wire goes from terminal to terminal; glass is held by a clamp, ring or stand; what drips has something under it; a flywheel has bearings, a belt runs round two wheels, a gauge has a pipe.
- Glass (`clear_glass`) is a thin vessel with its fluid, a solid of its own color, inside: fluid 2-3 mm clear of the wall, its top flat. Fluids are lit (`glow_green`, `glow_violet`, `glow_amber`, `glow_cyan`) or plain (`water_blue`, `food_orange`), each a paint part where it is opaque. Bubbles are small balls half out of the surface.
- Sparks are thin zigzag solids in `glow_violet` or `glow_cyan` that touch both ends.
- Warning labels are blank triangles and bands in the surface. Writing is made-up strokes.
- Wall pieces: back on +Y, origin at the middle of the mount. Everything else on the floor.
- A few big shapes, oversize the part that says what it is; at most 2,500 triangles for floor machines and 4,000 for the eight big machines (ray gun, shrink ray, time chair, both transporters, robot, weather machine, swap helmets), 1,200 for table things.
- Creatures and specimens are friendly-strange, never gory.

## Members

| Id | What | Size (w x d x h) | Parts | Moves |
|---|---|---|---|---|
| ML_TeslaCoil_01 | Tesla coil, floor | 1.10 x 1.10 x 2.30 | oak box base with terminals and vents, 7-turn copper spiral on spacers, winding 0.24 x 1.0 with ribs, toroid 0.80 x 0.22, three sparks | none |
| ML_TeslaCoil_02 | Tesla coil, table | 0.42 x 0.32 x 0.62 | board, spark gap with two balls, bottle capacitor, winding, ball on top, one spark to a rod | none |
| ML_JacobsLadder_01 | Jacob's ladder | 0.36 x 0.30 x 1.00 | transformer box, two insulators, two rods opening upward, three arcs climbing | none |
| ML_PlasmaGlobe_01 | Plasma globe | 0.28 x 0.28 x 0.38 | wooden foot with a knob, glass ball, middle electrode, seven branching threads that reach the glass | none |
| ML_VanDeGraaff_01 | Van de Graaff generator | 0.60 x 0.30 x 0.72 | base with motor and crank, clear column with the belt over two rollers, globe with collar, discharge globe on a stem | Crank spin |
| ML_KnifeSwitch_01 | Big knife switch | 0.45 x 0.39 x 0.65 | slate panel, two copper blades on lower jaws, upper jaws, cross bar with a wooden handle, fuses, cable out | Blades hinge |
| ML_KnifeSwitch_02 | Switch board, three switches | 1.20 x 0.26 x 0.90 | slate in an iron frame, three single blades (one shut), lamps, bus bars | three blade hinges |
| ML_WallLever_01 | Wall lever | 0.24 x 0.30 x 0.60 | iron plate with a slotted quadrant and two stops, long lever with a red knob | Lever hinge |
| ML_FuseBoard_01 | Fuse board | 0.70 x 0.18 x 0.80 | oak board, six porcelain fuse holders in two rows, meter, wires pinned between, one fuse blown | none |
| ML_GaugePanel_01 | Gauge panel | 0.90 x 0.20 x 0.70 | brass-rimmed dials of three sizes, valves, pipes in and out | two valve spins |
| ML_Generator_01 | Dynamo with flywheel | 1.70 x 0.90 x 1.30 | bed plate, field coils, armature with brushes, spoked flywheel 1.1, bearings, crank | Flywheel spin |
| ML_BatteryBank_01 | Battery bank | 1.10 x 0.45 x 0.95 | two-shelf rack, eight glass jars with plates and acid, lead straps from post to post, two cables | none |
| ML_ValveRack_01 | Rack of glowing valves | 0.70 x 0.40 x 1.60 | open iron rack, three rows of glass valves with lit filaments, meters, vents, handles | none |
| ML_LightningRod_01 | Lightning mast with winch | 1.00 x 1.00 x 3.20 | four-legged foot, mast with insulator discs, three-pronged tip, winch with rope, heavy cable to a terminal | Winch spin |
| ML_DistillingSet_01 | Distilling set | 0.95 x 0.35 x 0.60 | round flask on a ring stand over a burner, bent tube, coil in a clear jacket on a second stand, receiving flask | none |
| ML_Flasks_01 | Three flasks | 0.40 x 0.18 x 0.26 | conical, round on a cork ring, long neck, each with fluid | none |
| ML_Flasks_02 | Three-necked flask on a tripod | 0.24 x 0.24 x 0.40 | big round flask with three necks, stoppers, one tube, iron tripod, burner flame | none |
| ML_TestTubes_01 | Test tube rack | 0.30 x 0.10 x 0.20 | wooden rack, six tubes at different levels and colors | none |
| ML_Retort_01 | Retort on a stand | 0.50 x 0.22 x 0.42 | glass bulb with its beak bent down into a small flask, clamp stand, spirit lamp | none |
| ML_Burette_01 | Burette on a stand | 0.24 x 0.18 x 0.80 | graduated tube in a clamp, tap, drop falling onto a dish below (the drop hangs on the tip) | Tap spin |
| ML_Vat_01 | Bubbling vat | 1.20 x 1.20 x 1.10 | riveted copper cauldron on three feet over coals, glowing brew with bubbles and an overflow run down the side, paddle | none |
| ML_Carboy_01 | Acid carboy in a crate | 0.42 x 0.42 x 0.62 | big glass bottle in a slatted crate with straw, stopper, warning label | none |
| ML_Bottles_01 | Labeled bottles | 0.42 x 0.16 x 0.26 | five bottles of different shapes, blank warning labels, one open with its stopper beside it | none |
| ML_Bottles_02 | Spilled and broken | 0.55 x 0.40 x 0.18 | a flask on its side with its pool, a broken one with jagged rim and four pieces | none |
| ML_ChemShelf_01 | Chemical shelf | 1.10 x 0.32 x 1.80 | oak shelves with rails, some twenty jars and bottles, scale, books | none |
| ML_ChemShelf_02 | Chemical shelf, collapsed | 1.10 x 0.60 x 1.70 | one board fallen at an angle on the one below, bottles slid to its end, pool | none |
| ML_BrainJar_01 | Brain in a jar | 0.30 x 0.30 x 0.46 | round base with a dial and lamps, glass dome, folded brain on a stem with wires, fluid line | none |
| ML_EyesJar_01 | Jar of eyes | 0.18 x 0.18 x 0.28 | lidded jar, nine eyes piled and looking different ways | Lid hinge |
| ML_SpecimenTank_01 | Specimen tank, creature | 1.10 x 1.10 x 2.40 | iron base with pipes and gauge, glass drum, creature of our own (frilled swimmer with folded arms) held by a harness, bubbles, cap | none |
| ML_SpecimenTank_02 | Specimen tank, empty | 1.10 x 1.10 x 2.40 | same tank, curved door open, grille floor, harness hanging | Door hinge |
| ML_SpecimenTank_03 | Specimen tank, broken | 1.40 x 1.40 x 2.40 | jagged glass, pieces and a pool on the floor, hose loose | none |
| ML_OperatingTable_01 | Tilting table | 0.90 x 2.10 x 1.10 | padded top with four buckled straps and head rest on a trunnion, iron column, toothed quadrant, hand wheel | Top hinge, Wheel spin |
| ML_ElectrodeHelmet_01 | Electrode helmet | 0.36 x 0.34 x 0.46 | copper bowl with six electrodes, two coils, chin strap, wires gathered to a plug, on a head stand | none |
| ML_SwapHelmets_01 | Mind-swap chairs | 2.40 x 1.00 x 1.70 | two chairs back to a middle machine, a helmet over each on an arm, cables crossing to it, big switch | Switch hinge, two helmet hinges |
| ML_HandDome_01 | Hand under a dome | 0.20 x 0.20 x 0.32 | stitched green hand standing on its wrist on a wooden foot under a glass dome, two electrodes | none |
| ML_Cage_01 | Small cage | 0.50 x 0.40 x 0.55 | bars, tray, arched top with a ring, door with a latch | Door hinge |
| ML_Cage_02 | Large cage | 1.20 x 1.20 x 2.20 | flat iron bars riveted to bands, plank floor, door with a lock box | Door hinge |
| ML_BitingPlant_01 | Biting plant | 0.60 x 0.60 x 1.10 | cracked pot, thick bent stem, two-lobed toothed head, leaves, a smaller head | Jaw hinge |
| ML_RayGun_01 | Ray gun on a tripod | 0.90 x 1.50 x 1.60 | brass barrel with growing discs, ruby tip, glass chamber, seat-less yoke, tripod, cable to a pack | Yaw spin, Barrel hinge |
| ML_ShrinkRay_01 | Shrink ray | 1.10 x 1.60 x 2.00 | wheeled frame, big reflector dish pointing down at a small round stage, coil stack, levers | Head hinge |
| ML_TimeChair_01 | Time machine chair | 1.40 x 1.60 x 1.90 | buttoned seat in a cage of two crossed hoops, great dial at a front corner with three hands, lever, runners | Lever hinge, Dial spin |
| ML_Transporter_01 | Transporter, sending | 1.50 x 1.50 x 2.60 | round stepped stage with a lit grid, three curved arms to a ring lamp above, control post with a lever, coil at its foot | Lever hinge |
| ML_Transporter_02 | Transporter, receiving | 1.50 x 1.50 x 2.60 | same stage, arms straight and square to it, screen post, a see-through figure arriving | none |
| ML_Robot_01 | Robot being built | 0.90 x 0.90 x 1.90 | boiler-chested robot in a gantry, one arm on, the other on a hook, open chest with cogs, head with two lamps | ChestDoor hinge |
| ML_ControlDesk_01 | Control desk with dials | 1.80 x 0.80 x 1.35 | sloped oak and iron desk, big center dial, eight small, rows of levers and buttons, lamp row, knee space | three lever hinges |
| ML_ControlDesk_02 | Corner control stand | 0.70 x 0.60 x 1.25 | iron pedestal, slanted plate, one great wheel, two gauges, speaking tube | Wheel spin |
| ML_ReelComputer_01 | Reel computer cabinet | 0.80 x 0.65 x 1.85 | two tape reels with tape run past a head, lamp grid, switches, paper slot | two reel spins |
| ML_Oscilloscope_01 | Oscilloscope | 0.32 x 0.44 x 0.36 | round green screen with a wave and grid in the surface, knobs, handle, feet, probe lead | none |
| ML_RadarScope_01 | Radar set | 0.60 x 0.60 x 1.20 | hooded round screen facing up on a pedestal, sweep and marks, hand wheel | none |
| ML_Periscope_01 | Periscope | 0.70 x 0.50 x 2.50 | tube from a ceiling collar, eyepieces, two fold-down handles, hangs on a floor-standing guide pole | two handle hinges |
| ML_WeatherMachine_01 | Weather machine | 1.30 x 1.10 x 2.20 | boiler with a door, cloud (solid, pale) held on the end of a bent horn, spinning cups, vane, gauges | Cups spin |
| ML_Chalkboard_01 | Chalkboard | 1.80 x 0.60 x 1.90 | wheeled frame, board that turns over, made-up formulas and a machine sketch in its surface, ledge with chalk | Board hinge |
| ML_Workbench_01 | Lab workbench | 1.80 x 0.75 x 0.92 | scarred oak top, vise, drawers, shelf below, gas tap | two drawer slides, Vise slide |
| ML_SkullCandle_01 | Skull with a candle | 0.18 x 0.22 x 0.30 | plain skull on a book, candle on top with wax runs and a flame | none |
| ML_SecretDoor_01 | Bookcase door | 1.20 x 0.50 x 2.20 | bookcase in a stone frame, hinged as one, three shelves of books, a candle arm that opens it | Bookcase hinge, CandleArm hinge |

Presets: fluids (Green, Purple, Orange, Blue), metals (Brass, Copper, Iron), woods (Oak, Dark, Weathered) as they fit. Lights, sounds and switches get markers (`p.emit`), never through a shared `emitters.SPECS` name.

Left for later from the issue: spiral stair, trapdoor, stone wall with pipes, blueprints on a stand, notebooks, anatomical chart, skeleton on a stand, stool, goggles, gloves, wig.
