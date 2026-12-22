# What stands in a school (issue 136)

Everything a school is furnished with: classrooms, halls, gym, cafeteria, science lab, janitor's closet, music and art rooms, and the bus outside. The building is separate work (large buildings brief); nothing here is a wall, a room or a door. Ids start with `SL_` (the bus is `GV_`, the hamster `GN_`), types with `school/`. Scripts are `art/scripts/school_*.py` with shared shapes in `school_lib.py`; the catalog rows are in `tools/catalog_school.py`; `tests/test_school.py` holds the models to this page.

## Real numbers

Looked up in December 2026 in makers' and dealers' listings unless marked "typical" (general knowledge, not checked).

| Thing | Real | Used |
|---|---|---|
| Combination desk | seat 17.5 in (0.445), work surface 28.5 in (0.725), top 18 x 24 in, 35 in deep over all, chair back 31 in | the same |
| Student chair | seat 17.5 in, back 31 in high, 0.45-0.50 wide | seat 0.445, back 0.79 |
| Mobile cafeteria table | open 145 x 59 in, 29 in high, stools 17 in high and 13 in across; folded 59 x 35-39 in and 79.75 in high | 3.66 x 1.50 x 0.74, stools 0.43 / 0.33; folded 1.50 x 0.95 x 2.02 |
| Folding gym bleachers | rows 22, 24 or 26 in deep; wall attached from 3 rows up | rows 0.61 deep, 0.245 rise (typical), first seat 0.43 |
| Fume hood, 4 ft | 48 x 32.7 x 59 in on a base; sash opens 28 in | 1.22 x 0.83, 2.40 high with its base; sash 0.66 |
| School bus, conventional | 47 seats 362.9 in long (9.2 m), 71 seats 476.2 in (12.1); 116.5 in over mirrors; 118-121 in high | 9.4 x 2.44 (body) x 3.35; higher than real so that a 2.3 m alien stands in the aisle |
| Vaulting box | sections, 0.70-1.40 high in steps | 1.10, five sections |
| Pommel horse | 1.60 x 0.40, about 1.15-1.30 high | 1.60 x 0.36 x 1.15 |
| Stall bars | about 2.5-3.0 high, double bay 1.5-1.8 | 2.60 x 0.95, double 1.85 |
| Hall locker | 12 in wide, 12-15 in deep, 60-72 in high on a 4-6 in base (typical) | 0.305 x 0.38 x 1.83 with a 0.10 base |
| Blackboard | 4 ft high, 8-16 ft long, tray about 0.9 from the floor (typical) | 1.22 x 2.44 and 3.66 |
| Drinking fountain | spout at most 36 in for wheelchairs, 38-43 in for standing adults (typical) | 0.90 and 1.05 |
| Basketball | ring at 3.05, board 1.83 x 1.07, ring 0.457 across | the same |

## Direction

The newest furniture and appliances on the site are the measure: chunky but correct proportions, chamfered edges, tubes of 6-8 sides, two to four colors in blocks, dark feet, visible hinges and screws where they carry something. What makes school things read at a glance: tubular steel legs with rubber feet, molded plastic shells in one strong color, blond laminate with a dark edge band, louvers on the lockers, chalk drawings, primary colors in the gym. Published low-poly models were not browsed for this brief.

Pushed past the real thing: tube radius (12-14 mm instead of 11), sheet edges (18-25 mm), chalk and pen lines (12 mm wide), small supplies stay real in size but have thicker details.

## Rules for every row below

- Front faces -Y, floor at z = 0, middle of the base at the origin. **Wall pieces: back at y = 0, middle of the mount at the origin** (like `GD_BulletinBoard_01`); ceiling pieces hang from z = 0 down.
- Boards, maps, pictures, books, screens: simple shapes, **no letters and no digits** (a clock has ticks, a scoreboard's seven-bar digits and a calculator's keys are the exception: bars only). They are cut into the surface (`decor_shapes.paint`, `appliance_kit.painted`, `fresh_vehicles.inlay`), never raised blocks. No brands, no real school's name, no real country's flag.
- Doors, lids, drawers and covers are parts with visible hinges or runners, checked shut, half way and open. Containers are hollow and lined. Glass is `clear_glass` only where something is behind it.
- Shut unless the row says otherwise.
- Existing palette only.
- Triangles: supplies up to 700, seats and wall pieces 1,200, large furniture 1,800, sets with many things 2,500, the bus 9,000 (the ambulance is the guide).
- **Variety**: every model has 3-5 color presets with parts named by what they are (Seat, Frame, Doors); what stands in numbers also has several shapes. States (dented, tipped, open) are shapes, never a color.

## Group 1: classroom furniture and boards (`school_desks.py`, `school_boards.py`)

| Id | What | Size w x d x h, m | Design, moving parts |
|---|---|---|---|
| Desk_01 | Combination desk | 0.61 x 0.89 x 0.79 | plastic shell seat and laminate top on one bent-tube frame; the tube rises on the sitter's right side only, so one slides in from the left; wire book basket under the seat |
| Desk_02 | Open-front desk | 0.61 x 0.46 x 0.74 | steel book box under a laminate top, front (sitter's side, +Y) open and hollow, two books in it, four tapered tube legs |
| Desk_03 | Lift-lid desk | 0.61 x 0.46 x 0.76 | wood box, sloping `Lid` (hinge along the far edge), pencil groove, inside a notebook and ruler; steel legs |
| Desk_04 | Two-person table | 1.20 x 0.50 x 0.74 | laminate top, T or H legs, bag hooks at the ends |
| Desk_05 | Trapezoid table | 1.20 x 0.52 x 0.72 | six of them make a hexagon: sides at exactly 60 degrees; four legs |
| Desk_06 | Old schoolhouse desk | 0.62 x 0.85 x 0.78 | scrolled cast-iron sides, slatted wood seat `Seat` that folds up, sloped top with an ink well hole |
| Desk_07 | Desk with chair on top | 0.61 x 0.5 x 1.25 | Desk_02 with Chair_01 upside down on it, seat on the top, as left for the cleaner |
| Desk_08 | Tipped desk | about 0.8 x 0.75 x 0.62 | Desk_02 lying on its side, two books and paper slid out |
| Chair_01 | Plastic shell chair | 0.48 x 0.50 x 0.79 | one curved shell with a hand hole in the back, four splayed tube legs |
| Chair_02 | Sled base chair | same | the shell on two bent sled runners |
| Chair_03 | Wooden school chair | 0.42 x 0.46 x 0.80 | bent ply seat and back band on a square steel or wood frame |
| Chair_04 | Tablet-arm chair | 0.65 x 0.70 x 0.82 | shell chair with a writing tablet (`Tablet`, hinge, tips up to the side) and wire basket |
| Chair_05 | Four chairs stacked | 0.48 x 0.75 x 0.99 | nested as they really nest, legs outside legs |
| Chair_06 | Small child's chair | 0.34 x 0.34 x 0.55 | seat 0.30 |
| TeacherDesk_01 | Teacher's desk | 1.52 x 0.76 x 0.75 | wood, modesty panel to the class, one pedestal of 2 drawers + center drawer (slides), hollow drawers |
| TeacherDesk_02 | Teacher's desk, in use | same | 01 with papers, apple, cup of pencils, books on it |
| Lectern_01 | Lectern | 0.60 x 0.45 x 1.15 | sloped top with lip, open shelf at the back |
| Blackboard_01 | Wall blackboard | 2.44 x 0.10 x 1.22 | green-black slate, oak frame, tray with chalks and eraser, chalk drawings (sun, triangle, sums as dots, a little saucer) |
| Blackboard_02 | Long blackboard, wiped | 3.66 x 0.10 x 1.22 | three panels, smears of eraser as large soft patches, map rail with clips above |
| Blackboard_03 | Rolling turnover board | 1.80 x 0.60 x 1.85 | steel frame on casters, `Board` turns about its middle (hinge x, 360 or 180), both sides usable |
| Whiteboard_01 | Wall whiteboard | 2.44 x 0.09 x 1.22 | aluminum frame, tray with 4 markers and eraser, a graph and a cell in colored line |
| InteractiveBoard_01 | Smart board | 1.70 x 1.0 x 1.35 | board with dark bezel and a short-throw projector on an arm above; a planet picture lit |
| ProjectorScreen_01 | Pull-down screen | 2.0 x 0.10 x 1.6 | case, white sheet with black border, weighted bar with a pull ring; `Screen` slides: only as far as hides truthfully (sheet goes up into the case: bake as one shape shut, `_02`) |
| ProjectorScreen_02 | The screen rolled up | 2.0 x 0.10 x 0.2 | case, bar and ring only |
| OverheadProjector_01 | Overhead projector | 0.36 x 0.42 x 0.75 | lit glass stage, post, head with mirror (`Head` hinge), a transparency on the stage |
| Projector_01 | Ceiling projector | 0.36 x 0.32 x 0.45 | on a pole plate, lens, vents |
| AVCart_01 | TV cart | 0.80 x 0.60 x 1.75 | tall steel cart, strap over a tube TV, player on the middle shelf, big casters, cord |
| Globe_01 | Desk globe | 0.36 x 0.32 x 0.42 | continents cut in, half meridian, base; `Globe` spins on the axis tilted 23.5 degrees |
| Globe_02 | Floor globe | 0.65 x 0.65 x 1.05 | wood stand with a horizon ring, old map colors, spins |
| WallMap_01 | World map, pulled down | 1.80 x 0.08 x 1.35 | roller case, continents in six colors, bar |
| WallMap_02 | Country map | 1.60 x 0.08 x 1.25 | the United States as a dozen color regions |
| WallMap_03 | Map on a stand | 1.4 x 0.6 x 2.0 | hung from a tripod stand, terrain colors |
| Bookshelf_01 | Low classroom bookcase | 0.92 x 0.32 x 1.05 | three shelves, books leaning, a stack, a gap |
| Bookshelf_02 | Library stack, two-sided | 0.95 x 0.62 x 1.85 | steel uprights, end panels in wood, books both sides, one section that repeats side by side |
| Bookshelf_03 | Cubbies with bins | 1.20 x 0.42 x 0.90 | 3 x 3, colored tubs that slide out (`Bin1`...) |
| BookCart_01 | Library cart | 0.90 x 0.45 x 1.05 | two sloping shelves with books, casters |
| CardCatalog_01 | Card catalog | 0.85 x 0.45 x 1.25 | 5 x 4 small drawers with pulls and label frames, four of them slide, on legs |
| Clock_01 | Wall clock | 0.33 across x 0.06 | ticks, hands at ten past ten, red second hand, `clear_glass` not needed |
| Clock_02 | Hall clock, two faces | 0.40 x 0.30 x 0.45 | on a wall arm |
| Bell_01 | School bell | 0.26 x 0.10 x 0.30 | red gong, striker and box. Sound marker |
| Loudspeaker_01 | Loudspeaker box | 0.30 x 0.12 x 0.30 | slanted wood or steel box with grille cloth |
| Bell_02 | Hand bell | 0.13 x 0.13 x 0.25 | brass, turned handle, clapper seen from below |
| ExitSign_01 | Exit sign, wall | 0.32 x 0.05 x 0.20 | lit box, red EXIT letters. Light |
| ExitSign_02 | Exit sign with lamps | 0.50 x 0.12 x 0.24 | red EXIT letters, two emergency lamp heads |
| ExitSign_03 | Running man exit sign | 0.32 x 0.05 x 0.20 | the international green sign, figure, door and arrow as shapes. Light |
| ClassPicture_01 | Class picture | 0.60 x 0.03 x 0.45 | three rows of heads and shoulders in simple blocks |
| ClassPicture_02 | Portrait grid | 0.70 x 0.03 x 0.90 | 4 x 5 small portraits, one blank |
| ClassPicture_03 | Portrait of a principal | 0.50 x 0.04 x 0.62 | gilt frame |
| ClassPicture_04 | Three frames, one crooked | 1.10 x 0.04 x 0.55 | |
| Pennant_01 | Pennants on a cord | 2.0 x 0.03 x 0.35 | seven triangles |

## Group 2: supplies and bags (`school_supply.py`, `school_bags.py`)

Real sizes. Each lies or stands on the floor (z = 0) as it does on a desk.

PencilSharpener_01 crank one (0.11 x 0.09 x 0.12, `Crank` spins, shavings drum), _02 electric; Pencil_01, _02 bitten and worn short, _03 five loose in colors; PencilCup_01; PencilCase_01 zipped, _02 tin with a lid (hinge) and contents; Crayons_01 box with flip lid, rows of tips, _02 loose; Ruler_01 with set square and protractor (thin, holes real); Scissors_01 (`Blade` hinge); GlueBottle_01, GlueStick_01; Eraser_01; ChalkBox_01 with chalks and a felt eraser; Notebook_01 spiral, _02 marbled, _03 open with a drawing; Binder_01 (`Cover` hinge, rings, paper); Textbook_01, _02 stack of five the same with worn corners; Stapler_01 (`Arm` hinge); TapeDispenser_01; Calculator_01; Abacus_01; Clipboard_01; HallPass_01 (wood paddle on a cord); PaperTray_01 stacking letter trays with papers; PaperPlane_01; PaperBall_01; LunchBag_01 brown paper.

Bags: Backpack_01 day pack, _02 roll-top, _03 small child's with an animal face, _04 slumped open with books showing, _05 drawstring gym bag; GymBag_01 duffel; InstrumentCase see music.

## Group 3: hall (`school_hall.py`, `school_vents.py`)

| Id | What | Size | Design, moving parts |
|---|---|---|---|
| Locker_01 | Three tall lockers | 0.92 x 0.38 x 1.83 | recessed handle, louvers high and low cut as slots, number plate, inside a shelf and hooks, `Door1..3` |
| Locker_02 | Double tier, 3 x 2 | same | six doors |
| Locker_03 | Box lockers, 2 x 5 | 0.61 x 0.38 x 1.83 | ten doors |
| Locker_04 | One open, in use | 0.305 wide | door ajar; books, jacket on the hook, pictures and mirror inside the door |
| Locker_05 | Dented pair | 0.61 wide | one door bent and hanging from its top hinge, dents as shape |
| Locker_06 | Single tall locker with sloped top | 0.305 | big enough to hide in: clear inside 0.28 x 0.34 x 1.6 and no shelf below 1.6 |
| LockerBench_01 | Changing bench | 1.50 x 0.30 x 0.45 | board on two steel pedestals |
| TrophyCase_01 | Trophy case | 1.83 x 0.42 x 1.90 | wood, `clear_glass` sliding doors on runners, lit top, three glass shelves with eight trophies, a ball and a picture |
| TrophyCase_02 | Wall trophy cabinet | 1.2 x 0.3 x 1.0 | two hinged glass doors |
| Trophy_01.._05 | cup with handles; column with a figure; star; shield plaque (wall); medal on ribbon | 0.15-0.45 high | metal cups are hollow |
| HallBench_01, _02 | wood slat bench with back; round-cornered upholstered bench | 1.5 x 0.55 | seats at 0.45 |
| DrinkingFountain_01 | Wall fountain | 0.46 x 0.48 x 0.55 | steel basin with real hollow, spout, push bar, wall box, drain |
| DrinkingFountain_02 | Two heights with bottle filler | 0.95 x 0.48 x 1.35 | |
| DrinkingFountain_03 | Old porcelain pedestal | 0.36 x 0.36 x 0.98 | |
| BulletinBoard_01 | Bulletin board with glass doors | 1.2 x 0.07 x 0.9 | two locking glass doors (hinge), papers and pins inside |
| BulletinBoard_02 | Long bulletin board with paper border | 2.4 x 0.03 x 1.2 | scalloped color border, papers, cut-out leaves |
| EaselSign_01 | Easel sign | 0.65 x 0.6 x 1.5 | |
| Vent_01 | Wall vent, crawl size | 0.80 x 0.45 deep x 0.65 | sheet duct open at the back, lined, `Cover` louvered with four corner screws, hinged at the top |
| Vent_02 | Small wall grille | 0.45 x 0.12 x 0.30 | `Cover` slides out |
| Vent_03 | Ceiling diffuser | 0.60 x 0.60 x 0.25 | stepped square, `Cover` hinged down |
| Vent_04, 05, 06 | Duct straight, elbow, end with opening | bore 0.80 x 0.65 inside, 1.5 long | same flanges, they join; the end has a removable grille |
| VentCover_01 | Loose cover with bent corner | 0.80 x 0.65 | lying on the floor |
| LostFound_01 | Lost-and-found box | 0.80 x 0.55 x 0.75 | open wooden bin heaped with a jacket sleeve, cap, scarf, ball, shoe, umbrella; question mark shape as the sign is allowed |
| LostFound_02 | Lost-and-found rack | 1.2 x 0.45 x 1.6 | rail with coats, shelf with lunch box, mittens and hats |
| CoatHooks_01 | Row of coat hooks | 1.5 x 0.3 x 1.2 | six hooks, four small coats and a bag hanging from their loops |
| TrashCan_01, _02 | swing-top hall can; three-hole recycling station | 0.9-1.0 high | `Flap` hinges, hollow |
| FireAlarm_01, FireHose_01, FireCabinet_01 | pull station; hose reel cabinet with glass door; extinguisher cabinet | | `Handle`, `Door` |
| RoomSign_01 | Room sign on an arm | 0.35 x 0.03 x 0.2 | shapes only |
| StopPaddle_01 | Crossing guard's paddle | 0.45 x 0.04 x 0.75 | red octagon with a white hand |

Janitor (`school_clean.py`): JanitorCart_01 (1.25 x 0.55 x 1.0: two shelves, yellow bag on a ring, bottles, rolls, broom and duster in clips, casters); FloorPolisher_01 (disc 0.45, motor, wheels, `Handle` tilts, cord on hooks), FloorScrubber_01 walk-behind (0.6 x 1.2 x 1.05, tanks, squeegee); MopBucket_01 yellow with wringer (`Wringer` lever hinge, dirty water, casters), Mop_01 string mop, PushBroom_01, LobbyPan_01; WetFloorSign_01 A-frame, _02 cone, _03 fallen over; SlopSink_01 floor sink with hose; JanitorShelf_01 steel shelves with supplies; SprayBottle_01; Jug_01 cleaner jug; PaperRolls_01; KeyRing_01; KeyCabinet_01 (`Door`); Vacuum_01 canister on casters with hose.

## Group 4: gym (`school_gym.py`, `school_gym_more.py`)

| Id | What | Size | Design, moving parts |
|---|---|---|---|
| Bleachers_01 | Folding bleachers, out | 3.66 x 3.11, back rail to 2.00 | five rows, wood seats, steel risers and X braces, wheels under each row; `Row1..Row4` slide back under the ones above (`limit` such that they all end flush), exported out |
| Bleachers_02 | The same folded | 3.66 x 0.79, back rail to 2.00 | a wall of five boards |
| Bleachers_03 | Tip-and-roll stand | 2.7 x 1.6 x 0.95 | three rows, aluminum, two wheels |
| GymMat_01.._05 | folding panel mat open 2.4 x 1.2 x 0.05; folded; thick crash mat 2.4 x 1.5 x 0.3; wall pad 0.6 x 0.05 x 1.8; rolled wrestling mat on the floor | | seams and hook strips are color |
| ClimbingRope_01, _02 | rope with ceiling clamp, 5.0 long with a knot and leather end; the same tied up out of reach | | origin at the ceiling |
| CargoNet_01 | climbing net on a beam | 2.4 x 0.1 x 4.0 | |
| StallBars_01, _02 | single and double bay | 0.95 / 1.85 x 0.15 x 2.60 | 14 oval rungs, the top one stands out |
| Scoreboard_01 | Wall scoreboard | 2.4 x 0.15 x 1.2 | lit seven-bar digits, dots, `glow_*` |
| Scoreboard_02 | Table flip scoreboard | 0.4 x 0.2 x 0.25 | digit bars on rings |
| WallHoop_01 | Wall hoop, folds up | 1.83 x 2.4 x 1.9 | glass board, padded edge, `Frame` hinge swings to the side; ring at 3.05 when hung with the origin at 3.0 |
| PommelHorse_01 | Pommel horse | 1.60 x 0.70 x 1.15 | leather body, two grips |
| VaultBox_01 | Vaulting box | 1.50 x 0.80 x 1.10 | five sections (`Section2..5` lift, slide z), hand holes real, padded top |
| Springboard_01, BalanceBeam_01 (5.0 x 0.10, 1.25 high; the low one _02), ParallelBars_01, Trampoline_01 mini | | | |
| BallCart_01, _02 | cart with 9 mixed balls; caged cart with a lid | 1.1 x 0.5 x 1.0 | balls held by the rails; `Lid` |
| BallRack_01 | wall rack with basketballs | | |
| Hoops_01, JumpRopes_01, Whistle_01, Cones_01 stack, Hurdle_01, ScooterBoard_01, MedicineBall_01, Pinnies_01 hung, Dodgeballs_01 net bag, PullUpBar_01 | | | |

## Group 5: cafeteria (`school_canteen.py`)

LunchTable_01 12 ft table with 12 stools, open; _02 the same folded upright on its casters; _03 round table with 8 stools; _04 table with attached benches, 1.8 m; ServingCounter_01 hot section (1.5 x 0.85 x 0.9 + guard to 1.35: four hollow wells with food, clear sneeze guard, tray rail), _02 cold section with fruit, bowls and ice, _03 cashier end with a register (drawer slides) and keypad, _04 plain corner; all four share one height, depth and rail so they join; TrayRack_01 rolling rack of trays (0.55 x 0.65 x 1.7, trays on real runners), TrayStand_01 stacks of trays with silverware bins; LunchTray_01 five-compartment, empty, _02 with a meal, _03 stack; MilkCooler_01 chest (1.2 x 0.75 x 1.0, two `Lid`s, cartons in crates inside), MilkCrate_01, _02 with cartons; DishReturn_01 tray return cart with dirty trays; JuiceDispenser_01 (two clear tanks); FoodWarmer_01 tall cabinet (`Door`, glass, pans on runners); FloorMixer_01 (bowl hollow, hook, guard); SoupKettle_01 tilting kettle on a stand; LunchTrash_01 on a dolly; MenuBoard_01 with food pictures; CondimentStand_01; LadleRack_01.

## Group 6: science (`school_lab.py`, `school_lab_glass.py`, `school_models.py`)

LabBench_01 island for four (1.8 x 1.2 x 0.92 black top, sink with real bowl and tall faucet, two double gas faucets, outlets, cabinet `Door`s, drawers); _02 wall bench with drawers and cabinets; _03 plain student lab table with sink trough; LabStool_01 round steel, _02 with back; FumeHood_01 (`Sash` slides up, lined, baffle, lamp, gas faucet, base cabinet doors, duct stub); Beaker_01 set of three sizes with colored water, _02 single; Flask_01 Erlenmeyer, _02 round-bottomed on a cork ring, _03 volumetric; TestTubes_01 wooden rack of six; Cylinder_01 graduated; BunsenBurner_01 (hose), _02 lit; RingStand_01 with clamp, flask over a burner; Distillation_01; Microscope_01 student's, simpler than `GH_Microscope_01`; Balance_01 triple beam, _02 two-pan (`Beam` hinge); Goggles_01; EyeWash_01 (wall bowl); SafetyShower_01 (2.3 m, pull handle, eyewash); ChemCabinet_01 (glass doors, bottles); SpecimenJars_01 three jars; PeriodicTable_01 poster of color blocks; BodyChart_01; Skeleton_01 on a rolling stand 1.75 high (skull with sockets and jaw, spine of single vertebrae, 10 rib pairs, pelvis, hands and feet; hung from a hook, arms and head on hinges); Torso_01 (organs lift out: `Heart`, `Lungs`, `Stomach` slide); SolarSystem_01 orrery on a table stand (eight planets on arms, each arm spins, Saturn's ring); _02 paper planets hung from a bar; Planets are ordered and sized by eye; HamsterCage_01 (0.75 x 0.45 x 0.40: tray, wire bars, `Door`, `Wheel` spins, bottle, house, bedding), _02 plastic tank; `GN_Hamster_01` (0.12 long, rigged, Idle and Walk); ClassTank_01 aquarium with two fish and plants (static); Volcano_01 fair volcano on a board; FairBoard_01 trifold display; DNA_01, Molecule_01, Atom_01, StaticGlobe_01 (metal dome on a column), Magnet_01, PrismStand_01, Pendulum_01 (five steel balls), Telescope_01 on a tripod, PlantLight_01 rack of seedlings, Skull_01 on a base.

## Group 7: music, art, bus (`school_music.py`, `school_art.py`, `school_bus.py`)

Music: Piano_01 upright (1.5 x 0.62 x 1.22, `KeyLid` hinge, 52 white keys in blocks of 7 with 5 black, pedals, music rest), PianoStool_01 (`Seat` spins), PianoBench_01 (`Lid`); MusicStand_01, _02 with sheets; DrumKit_01; Timpani_01; Xylophone_01; Triangle_01 and Tambourine_01; Violin_01, Cello_01 on a stand, Guitar_01 on a stand, Trumpet_01, Tuba_01, Trombone_01 on a stand, Recorder_01; InstrumentCase_01 violin case (`Lid`, lined); ChoirRiser_01 three steps; Metronome_01 (`Arm` hinge); ConductorStand_01 podium with a baton.

Art: Easel_01 studio with a painting, _02 child's two-sided with paint pots; ArtTable_01 stained, tilting top (`Top`); PaintBox_01 (`Lid`), PaintBottles_01 row, Palette_01 with brush, BrushJar_01; PotteryWheel_01 (`Wheel` spins, clay pot on it); Kiln_01 (`Lid`, firebrick lining, shelf); DryingRack_01 with paintings, shelves of wire; PlasterBust_01; PaperCutter_01 (`Blade`); PaperRack_01 (colored paper rolls on a floor rack); ClayPots_01 children's pots; KidsArt_01 pictures clipped on a cord; Mannequin_01 jointed wooden figure; Loom_01 small.

Bus: `GV_SchoolBus_01` conventional, 9.4 x 2.44 x 3.35. Hood opens (`Hood`, tips forward) on a diesel from `engines.py`; two-leaf entry door on the right (-X), steps, driver's seat and controls, 8 rows of two bench seats (seat top 0.45 over the floor, backs 0.65 above it, 0.71 apart, aisle 0.50 and 2.35 high), rear emergency door, two roof hatches, stop arm (`StopArm`), eight warning lamps, mirrors, black rub rails, window panes that show the inside, wheels spin. Door opening at least 0.70 x 2.32 so that an alien of 2.3 m gets in. Seat markers. `GV_SchoolBus_02` short bus on a van front, 6.6 long, 4 rows.
`GV_SchoolBus_03` the first one abandoned: flat tires (those two wheels are part of the body and do not turn), broken panes, moss-green patches, door open.

## Next, not built here

Auditorium seats and curtain, computer lab, kindergarten play things, playground equipment, sports field goals and benches, security gate, nurse's room.
