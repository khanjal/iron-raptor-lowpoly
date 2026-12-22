"""School (art/scripts/school_*.py, docs/assets/briefs/school.md): how the models are built, described and painted.

Plain data like catalog_camp.py; catalog.py merges BUILD_SCHOOL, ASSETS_SCHOOL and PAINTS_SCHOOL at its end. A further school group adds
its rows with `_group` and its colors with `_paint`.
"""

COMMON_TAGS = "school classroom"

BUILD_SCHOOL, ASSETS_SCHOOL, PAINTS_SCHOOL = {}, {}, {}


def _full(short):
    """The model's id: the bus is a vehicle (GV_) and written out; everything else is SL_."""
    return short if short.startswith("GV_") else f"SL_{short}"


CONDITIONS = {"new", "damaged", "rotten", "fresh", "weathered"}


def _group(script, tags, table):
    """One build group, named after the script. `table` has a line per model: id without SL_ (the bus in full) | name | type after
    school/ (the bus's in full) | extra search words | variant group after sl- (may be empty). `tags` go on every model of the group."""
    rows = [[cell.strip() for cell in line.split("|")] for line in table.strip().splitlines()]
    BUILD_SCHOOL[script] = {"script": f"{script}.py", "ids": [_full(row[0]) for row in rows]}
    for short, label, kind, extra, variant in rows:
        words = f"{COMMON_TAGS} {tags} {extra}".split()
        if not CONDITIONS & set(words):
            words.append("new")
        ASSETS_SCHOOL[_full(short)] = {"name": label, "type": kind if kind.startswith("vehicles/") else f"school/{kind}",
                                       "tags": " ".join(dict.fromkeys(words)), "group": f"sl-{variant}" if variant else None}


def _paint(ids, base, parts, presets):
    """Give each of `ids` (without SL_) the same PAINTS entry. `parts` is "Name=swatch, Name=swatch" as built (two swatches joined "
       "with +),
    `presets` is "Name: swatch swatch; Name: swatch swatch" with the swatches in the order of the parts."""
    pairs = [item.strip().split("=") for item in parts.split(",")]
    named = {name: tuple(value.split("+")) if "+" in value else value for name, value in pairs}
    templates = {}
    for line in presets.split(";"):
        label, swatches = line.split(":")
        templates[label.strip()] = {"set": dict(zip(named, swatches.split(), strict=True))}
    for short in ids.split():
        PAINTS_SCHOOL[_full(short)] = {"base": base, "parts": named, "presets": templates}


_group("school_desks", "furniture", """
    Desk_01 | Combination desk and chair | desks/desk | desk chair combo student | desk
    Desk_02 | Open-front desk with books | desks/desk | desk book box student | desk
    Desk_03 | Lift-lid desk | desks/desk | desk lid wooden old | desk
    Desk_04 | Two-person table | desks/table | table desk double bag hooks | table
    Desk_05 | Trapezoid group table | desks/table | table trapezoid hexagon group | table
    Desk_06 | Old schoolhouse desk | desks/desk | desk antique cast iron inkwell weathered | desk
    Desk_07 | Desk with a chair put up on it | desks/desk | desk chair stacked cleaning | desk
    Desk_08 | Tipped-over desk | desks/desk | desk knocked over mess books | desk
    Chair_01 | Plastic shell chair | seating/chair | chair plastic seat | chair
    Chair_02 | Sled base chair | seating/chair | chair sled runners seat | chair
    Chair_03 | Wooden school chair | seating/chair | chair plywood wooden seat | chair
    Chair_04 | Tablet-arm chair | seating/chair | chair tablet arm writing seat | chair
    Chair_05 | Four chairs stacked | seating/chair | chairs stack pile | chair
    Chair_06 | Small child's chair | seating/chair | chair kindergarten small child | chair
    TeacherDesk_01 | Teacher's desk | desks/teacher-desk | teacher desk drawers | teacher-desk
    TeacherDesk_02 | Teacher's desk in use | desks/teacher-desk | teacher desk apple books pencils drawers | teacher-desk
    Lectern_01 | Lectern | desks/lectern | lectern podium speech assembly |
""")

_group("school_boards", "teaching", """
    Blackboard_01 | Wall blackboard with chalk drawings | boards/blackboard | blackboard chalkboard chalk wall | blackboard
    Blackboard_02 | Long wiped blackboard with map rail | boards/blackboard | blackboard chalkboard long map rail wall | blackboard
    Blackboard_03 | Rolling turnover blackboard | boards/blackboard | blackboard chalkboard rolling reversible casters | blackboard
    Whiteboard_01 | Wall whiteboard | boards/whiteboard | whiteboard dry erase markers diagram wall |
    InteractiveBoard_01 | Interactive board with projector | boards/interactive-board | smart board screen projector planet wall |
    ProjectorScreen_01 | Pull-down projector screen | boards/projector-screen | screen presentation wall | projector-screen
    ProjectorScreen_02 | Projector screen, rolled up | boards/projector-screen | screen closed wall | projector-screen
    OverheadProjector_01 | Overhead projector | equipment/overhead-projector | projector transparency lamp |
    Projector_01 | Ceiling projector on a pole | equipment/projector | beamer mount lens ceiling |
    AVCart_01 | TV cart with tube television | equipment/av-cart | tv television crt video player trolley |
    Globe_01 | Desk globe | geography/globe | globe world earth desk continents | globe
    Globe_02 | Floor globe | geography/globe | globe antique world floor library | globe
    WallMap_01 | Pull-down world map | geography/map | map world continents wall | wall-map
    WallMap_02 | Pull-down map of the United States | geography/map | map usa country states wall | wall-map
    WallMap_03 | World terrain map on a stand | geography/map | map terrain tripod relief | wall-map
""")

_group("school_supply", "supplies stationery", """
    PencilSharpener_01 | Crank pencil sharpener | supplies/sharpener | pencil sharpener crank shavings | pencil-sharpener
    PencilSharpener_02 | Electric pencil sharpener | supplies/sharpener | pencil sharpener electric drawer | pencil-sharpener
    Pencil_01 | Pencil, new | supplies/pencil | pencil writing eraser | pencil
    Pencil_02 | Pencil, chewed and worn short | supplies/pencil | pencil writing bitten short weathered | pencil
    Pencil_03 | Five loose pencils | supplies/pencil | pencils writing colored set | pencil
    PencilCup_01 | Pencil cup | supplies/pencil-cup | pencils pen ruler holder desk |
    PencilCase_01 | Zipped pencil case | supplies/pencil-case | pouch zip | pencil-case
    PencilCase_02 | Tin pencil case with lid | supplies/pencil-case | box tin hinge pencils | pencil-case
    Crayons_01 | Box of crayons | supplies/crayons | crayons art box drawing | crayons
    Crayons_02 | Loose crayons | supplies/crayons | crayons art drawing | crayons
    Ruler_01 | Ruler, set square and protractor | supplies/ruler | geometry math measuring set |
    Scissors_01 | Scissors | supplies/scissors | cutting craft blades |
    GlueBottle_01 | Glue bottle | supplies/glue | glue craft | glue
    GlueStick_01 | Glue stick | supplies/glue | glue craft | glue
    Eraser_01 | Pencil eraser | supplies/eraser | rubber |
    ChalkBox_01 | Chalk box with felt eraser | supplies/chalk | chalk blackboard eraser |
    Notebook_01 | Spiral notebook | supplies/notebook | notebook writing paper spiral | notebook
    Notebook_02 | Marbled composition book | supplies/notebook | notebook writing paper composition | notebook
    Notebook_03 | Open notebook with a drawing | supplies/notebook | notebook drawing paper open | notebook
    Binder_01 | Ring binder | supplies/binder | folder rings paper cover |
    Textbook_01 | Textbook | supplies/textbook | book reading geography | textbook
    Textbook_02 | Stack of five textbooks | supplies/textbook | books stack worn | textbook
    Stapler_01 | Stapler | supplies/stapler | staples office desk |
    TapeDispenser_01 | Tape dispenser | supplies/tape | tape office desk |
    Calculator_01 | Calculator | supplies/calculator | math keys solar |
    Abacus_01 | Abacus | supplies/abacus | math counting beads |
    Clipboard_01 | Clipboard with a checklist | supplies/clipboard | paper checklist clip |
    HallPass_01 | Hall pass paddle | supplies/hall-pass | pass paddle cord wooden |
    PaperTray_01 | Stacking paper trays | supplies/paper-tray | letter tray inbox folder papers |
    PaperPlane_01 | Paper airplane | supplies/paper-plane | paper plane toy fold | paper-toy
    PaperBall_01 | Crumpled paper ball | supplies/paper-ball | paper crumpled trash | paper-toy
    LunchBag_01 | Brown paper lunch bag | supplies/lunch-bag | lunch sack paper food |
""")

_group("school_bags", "bag student carry", """
    Backpack_01 | Day backpack with water bottle | bags/backpack | backpack rucksack day pack bottle | backpack
    Backpack_02 | Roll-top backpack | bags/backpack | backpack rucksack roll-top | backpack
    Backpack_03 | Child's animal backpack | bags/backpack | backpack child kindergarten bear face | backpack
    Backpack_04 | Slumped open backpack | bags/backpack | backpack open books slumped | backpack
    Backpack_05 | Drawstring gym bag | bags/backpack | drawstring sack gym sport | backpack
    GymBag_01 | Duffel gym bag | bags/gym-bag | duffel sport holdall |
""")

_group("school_vents", "ventilation", """
    Vent_01 | Crawl-size wall vent | ventilation/vent | vent grille duct air return crawl wall | vent
    Vent_02 | Small wall grille | ventilation/vent | vent grille register air wall slide | vent
    Vent_03 | Ceiling diffuser | ventilation/vent | diffuser vent ceiling air conditioning | vent
    Vent_04 | Crawl duct, straight | ventilation/duct | duct air shaft crawl tunnel | duct
    Vent_05 | Crawl duct, elbow | ventilation/duct | duct elbow bend corner air shaft crawl | duct
    Vent_06 | Crawl duct end with grille | ventilation/duct | duct end grille air shaft crawl cover | duct
    VentCover_01 | Loose vent cover, bent | ventilation/cover | vent cover grille bent broken floor damaged |
""")

_group("school_clean", "janitor cleaning", """
    JanitorCart_01 | Janitor's cart | janitor/cart | cart trolley custodian bag supplies |
    FloorPolisher_01 | Floor polisher | janitor/floor-machine | floor polisher buffer waxing machine | floor-machine
    FloorScrubber_01 | Walk-behind floor scrubber | janitor/floor-machine | floor scrubber machine squeegee gym hall | floor-machine
    MopBucket_01 | Mop bucket with wringer | janitor/mop | mop bucket wringer wheels water | mop
    Mop_01 | String mop | janitor/mop | mop string | mop
    PushBroom_01 | Push broom | janitor/broom | broom sweep floor |
    LobbyPan_01 | Lobby dustpan | janitor/dustpan | dustpan sweep |
    WetFloorSign_01 | Wet floor sign, A-frame | janitor/wet-floor-sign | caution slip sign | wet-floor-sign
    WetFloorSign_02 | Wet floor sign, cone | janitor/wet-floor-sign | caution slip sign cone | wet-floor-sign
    WetFloorSign_03 | Wet floor sign, knocked over | janitor/wet-floor-sign | caution slip sign fallen | wet-floor-sign
    SlopSink_01 | Floor mop sink | janitor/sink | slop sink mop basin faucet hose |
    JanitorShelf_01 | Janitor's supply shelves | janitor/shelf | shelving supplies closet storage |
    SprayBottle_01 | Trigger spray bottle | janitor/bottle | spray bottle cleaner trigger | cleaner-bottle
    Jug_01 | Cleaner jug | janitor/bottle | jug cleaner bottle chemical gallon | cleaner-bottle
    PaperRolls_01 | Stack of paper rolls | janitor/paper-rolls | toilet paper towel rolls supplies |
    KeyRing_01 | Ring of keys | janitor/keys | keys keyring lock tag | keys
    KeyCabinet_01 | Wall key cabinet | janitor/keys | key cabinet box wall lock office | keys
    Vacuum_01 | Canister vacuum | janitor/vacuum | vacuum cleaner shop vac hose |
""")

_group("school_fittings", "fittings", """
    Bookshelf_01 | Low classroom bookcase | library/bookshelf | bookcase books shelf library | bookshelf
    Bookshelf_02 | Two-sided library stack | library/bookshelf | library stack shelving books | bookshelf
    Bookshelf_03 | Cubbies with sliding tubs | library/cubbies | cubbies bins storage kindergarten tubs | bookshelf
    BookCart_01 | Library book cart | library/book-cart | cart trolley books casters |
    CardCatalog_01 | Card catalog on legs | library/card-catalog | card catalog drawers |
    Clock_01 | Round wall clock | wall/clock | clock time wall | clock
    Clock_02 | Two-faced hall clock | wall/clock | hall corridor clock two faces | clock
    Bell_01 | Electric school bell | wall/bell | bell ring alarm gong recess | bell
    Bell_02 | Loudspeaker box | wall/speaker | loudspeaker intercom announcement speaker | bell
    Bell_03 | Brass hand bell | wall/bell | hand bell teacher ring brass | bell
    ExitSign_01 | Lit exit sign | safety/exit-sign | exit sign emergency light running man | exit-sign
    ExitSign_02 | Exit sign with emergency lamps | safety/exit-sign | exit sign emergency lamps light | exit-sign
    ClassPicture_01 | Framed class photograph | wall/picture | class photo picture pupils frame | class-picture
    ClassPicture_02 | Grid of pupil portraits | wall/picture | portraits yearbook grid photos board | class-picture
    ClassPicture_03 | Portrait of a principal | wall/picture | principal portrait painting gilt frame | class-picture
    ClassPicture_04 | Three small frames, one crooked | wall/picture | pictures frames wall crooked drawings | class-picture
    Pennant_01 | Pennants on a cord | wall/pennants | pennants bunting flags party banner |
    RoomSign_01 | Room sign on an arm | wall/sign | room door sign corridor library |
    StopPaddle_01 | Crossing guard stop paddle | safety/stop-paddle | crossing guard stop paddle hand sign |
    FireAlarm_01 | Fire alarm pull station | safety/fire-alarm | fire alarm pull station emergency | fire-safety
    FireHose_01 | Hose reel cabinet | safety/fire-hose | fire hose reel cabinet emergency | fire-safety
    FireCabinet_01 | Extinguisher cabinet | safety/fire-cabinet | fire extinguisher cabinet emergency | fire-safety
    NoticeBoard_01 | Glazed notice board | wall/notice-board | notice board glass doors papers pins | notice-board
    NoticeBoard_02 | Long decorated cork board | wall/notice-board | bulletin board cork display border | notice-board
    NoticeBoard_03 | Easel sign | wall/notice-board | easel sign stand arrow welcome | notice-board
""")

_group("school_bus", "car vehicle modern bus student transport", """
    GV_SchoolBus_01 | School bus, long nose | vehicles/road/school-bus | yellow new diesel | school-bus
    GV_SchoolBus_02 | Short school bus | vehicles/road/school-bus | yellow new minibus van short | school-bus
    GV_SchoolBus_03 | Abandoned school bus | vehicles/road/school-bus | abandoned wrecked damaged rusty overgrown ruin | school-bus
""")

_group("school_hall", "hallway corridor", """
    Locker_01 | Three tall lockers | hall/locker | hall locker metal tall | locker
    Locker_02 | Six double tier lockers | hall/locker | hall locker double tier | locker
    Locker_03 | Ten box lockers | hall/locker | locker cubby small box | locker
    Locker_04 | Open locker in use | hall/locker | locker open books jacket shoes | locker
    Locker_05 | Dented pair of lockers | hall/locker | locker dented broken damaged door | locker
    Locker_06 | Hiding locker with sloped top | hall/locker | locker tall hide sloped top | locker
    LockerBench_01 | Changing room bench | hall/locker-bench | locker room bench changing |
    HallBench_01 | Slat bench with back | hall/hall-bench | hall bench wood seat | hall-bench
    HallBench_02 | Padded hall bench | hall/hall-bench | hall bench upholstered seat | hall-bench
    TrophyCase_01 | Trophy case with sliding doors | hall/trophy-case | trophy display case cabinet glass | trophy-case
    TrophyCase_02 | Wall trophy cabinet | hall/trophy-case | wall trophy cabinet glass | trophy-case
    Trophy_01 | Two handled cup trophy | hall/trophy | trophy cup prize award winner | trophy
    Trophy_02 | Column trophy with a player | hall/trophy | trophy sports column figure award | trophy
    Trophy_03 | Star trophy | hall/trophy | trophy star award prize | trophy
    Trophy_04 | Wall shield plaque | hall/trophy | plaque shield award wall | trophy
    Trophy_05 | Medal on a stand | hall/trophy | medal ribbon award prize | trophy
    DrinkingFountain_01 | Wall drinking fountain | hall/drinking-fountain | water fountain wall sink | drinking-fountain
    DrinkingFountain_02 | Two-height fountain with filler | hall/drinking-fountain | bottle filler station | drinking-fountain
    DrinkingFountain_03 | Old porcelain drinking fountain | hall/drinking-fountain | old water fountain pedestal weathered | drinking-fountain
    LostFound_01 | Lost and found box | hall/lost-found | lost and found bin box clothes | lost-found
    LostFound_02 | Lost and found coat rack | hall/lost-found | lost and found rack coats hats | lost-found
    CoatHooks_01 | Coat pegs with children's coats | hall/coat-hooks | coat hooks pegs cloakroom jackets |
    TrashCan_01 | Swing top trash can | hall/trash-can | trash can garbage bin | trash-can
    TrashCan_02 | Three bin recycling station | hall/trash-can | recycling station bins trash | trash-can
""")

_group("school_canteen", "cafeteria canteen lunchroom", """
    LunchTable_01 | Folding lunch table with stools | cafeteria/lunch-table | lunch table stools |
""")

_group("school_canteen_more", "cafeteria canteen lunchroom", """
    LunchTable_02 | Folded mobile lunch table with stools | cafeteria/lunch-table | lunch table folded stools rolling storage | lunch-table
    LunchTable_03 | Round lunch table with eight stools | cafeteria/lunch-table | round lunch table stools | lunch-table
    LunchTable_04 | Lunch table with attached benches | cafeteria/lunch-table | picnic bench lunch table | lunch-table
    ServingCounter_01 | Hot food serving counter | cafeteria/serving-counter | serving counter hot food sneeze guard | serving-counter
    ServingCounter_02 | Cold food serving counter | cafeteria/serving-counter | salad bar fruit ice serving counter | serving-counter
    ServingCounter_03 | Cashier counter with till | cafeteria/serving-counter | cashier register checkout counter | serving-counter
    ServingCounter_04 | Corner section of the serving line | cafeteria/serving-counter | serving counter corner | serving-counter
    LunchTray_01 | Five compartment lunch tray | cafeteria/lunch-tray | lunch tray compartment | lunch-tray
    LunchTray_02 | Lunch tray with a meal | cafeteria/lunch-tray | lunch tray meal milk food | lunch-tray
    LunchTray_03 | Stack of lunch trays | cafeteria/lunch-tray | lunch trays stack | lunch-tray
    TrayRack_01 | Rolling tray rack | cafeteria/tray-rack | tray rack trolley rolling |
    TrayStand_01 | Tray and cutlery stand | cafeteria/tray-stand | tray stand cutlery forks spoons |
    MilkCooler_01 | Chest milk cooler with crates | cafeteria/milk-cooler | milk cooler chest fridge cartons |
    MilkCrate_01 | Empty milk crate | cafeteria/milk-crate | milk crate plastic dairy box | milk-crate
    MilkCrate_02 | Milk crate full of cartons | cafeteria/milk-crate | milk crate cartons dairy | milk-crate
    DishReturn_01 | Dish return cart with dirty trays | cafeteria/dish-return | dish return cart bus trolley dirty |
    JuiceDispenser_01 | Two tank juice dispenser | cafeteria/juice-dispenser | juice drink dispenser machine |
    FoodWarmer_01 | Holding cabinet with food pans | cafeteria/food-warmer | food warmer holding cabinet pans kitchen |
    FloorMixer_01 | Planetary floor mixer | cafeteria/floor-mixer | kitchen mixer dough bakery floor bowl |
    SoupKettle_01 | Tilting soup kettle | cafeteria/soup-kettle | kitchen soup kettle tilting steam cooking |
    CanteenBin_01 | Canteen bin on a dolly | cafeteria/canteen-bin | trash bin garbage can wheels |
    MenuBoard_01 | Menu board with food pictures | cafeteria/menu-board | menu board lunch pictures wall |
    CondimentStand_01 | Condiment stand with pumps and napkins | cafeteria/condiment-stand | condiment station ketchup mustard napkins |
    LadleRack_01 | Wall rack of kitchen ladles | cafeteria/ladle-rack | kitchen ladle spoon whisk spatula rack wall |
""")

_group("school_lab", "science lab laboratory", """
    LabBench_01 | Island lab bench with sink | science/lab-bench | bench island sink gas | lab-bench
    LabBench_02 | Wall lab bench with drawers | science/lab-bench | bench wall counter cabinet | lab-bench
    LabBench_03 | Student lab table with trough sink | science/lab-bench | table student sink trough | lab-bench
    LabStool_01 | Round lab stool | science/lab-stool | stool round | lab-stool
    LabStool_02 | Lab stool with back | science/lab-stool | stool chair back | lab-stool
    FumeCupboard_01 | Fume cupboard with sliding sash | science/fume-cupboard | fume cupboard hood chemistry |
    EyeWash_01 | Wall eyewash station | science/eye-wash | eyewash safety first aid |
    SafetyShower_01 | Emergency shower with eyewash | science/safety-shower | safety shower emergency eyewash |
    ChemCabinet_01 | Chemical cabinet with glass doors | science/chem-cabinet | chemical cabinet bottles cupboard |
    PeriodicTable_01 | Periodic table wall chart | science/periodic-table | periodic table chemistry poster chart elements |
    BodyChart_01 | Human body wall chart | science/body-chart | anatomy chart body poster organs |
""")

_group("school_lab_glass", "science lab laboratory", """
    Beaker_01 | Three beakers with colored water | science/beaker | beakers set glass liquid | beaker
    Beaker_02 | Beaker with a stirring rod | science/beaker | beaker stirring rod glass | beaker
    Flask_01 | Conical flask | science/flask | conical flask erlenmeyer chemistry | flask
    Flask_02 | Round flask on a cork ring | science/flask | round bottom flask cork ring | flask
    Flask_03 | Volumetric flask with a stopper | science/flask | volumetric flask stopper measure | flask
    TestTubes_01 | Wooden rack of six test tubes | science/test-tubes | test tubes rack samples chemistry |
    Cylinder_01 | Graduated cylinder | science/cylinder | graduated cylinder measure |
    BunsenBurner_01 | Gas burner with its hose | science/bunsen-burner | bunsen burner gas heat | bunsen-burner
    BunsenBurner_02 | Lit gas burner | science/bunsen-burner | bunsen burner lit flame heat | bunsen-burner
    RetortStand_01 | Retort stand with a flask over a burner | science/retort-stand | retort stand clamp flask burner |
    Distillation_01 | Still with a condenser and receiving flask | science/distillation | distillation still condenser chemistry |
    Microscope_01 | Student microscope with a mirror | science/microscope | microscope student biology |
    Balance_01 | Triple beam balance | science/balance | triple beam balance scale weigh | balance
    Balance_02 | Two-pan balance | science/balance | balance scales two pan weigh | balance
    Goggles_01 | Safety goggles | science/goggles | safety goggles glasses eye protection |
    SpecimenJars_01 | Three specimen jars | science/specimen-jars | specimen jars frog snake fish biology |
    Magnet_01 | Horseshoe magnet with paper clips | science/magnet | horseshoe magnet clips physics |
    PrismStand_01 | Prism on a turntable with a spectrum card | science/prism-stand | prism light spectrum optics physics |
    Pendulum_01 | Cradle of five swinging balls | science/pendulum | newtons cradle pendulum balls physics desk |
    StaticGlobe_01 | Static generator with a metal dome | science/static-globe | static generator dome electricity physics |
    DNA_01 | Double helix model | science/dna | dna double helix model biology genetics |
    Molecule_01 | Ball and stick molecule | science/molecule | molecule model ball stick chemistry |
    Atom_01 | Atom model on a stand | science/atom | atom model nucleus electrons physics |
    Volcano_01 | Fair volcano on a board with a village | science/volcano | volcano fair project model village |
    FairBoard_01 | Three-fold science fair board | science/fair-board | fair board display poster trifold |
    Telescope_01 | Refracting telescope on a tripod | science/telescope | telescope tripod astronomy stars |
    PlantLight_01 | Seedling rack under a lamp | science/plant-light | grow light seedlings plants pots |
    Skull_01 | Classroom skull on a wooden base | science/skull | skull anatomy biology model bones |
""")

_group("school_models", "science model", """
    Skeleton_01 | Skeleton on a rolling stand | science/skeleton | skeleton anatomy biology |
    Torso_01 | Torso model with lift-out organs | science/torso | torso anatomy organs biology |
    SolarSystem_01 | Brass orrery | science/solar-system | orrery solar system planets astronomy | solar-system
    SolarSystem_02 | Hanging paper planets | science/solar-system | planets hanging mobile solar system | solar-system
    HamsterCage_01 | Wire hamster cage | science/hamster-cage | hamster cage pet wheel | hamster-cage
    HamsterCage_02 | Clear tank hamster home | science/hamster-cage | hamster tank pet wheel | hamster-cage
    ClassTank_01 | Classroom aquarium | science/class-tank | aquarium fish tank pet |
""")

_group("school_art", "art studio", """
    Easel_01 | Studio easel with a landscape painting | art/easel | easel painting canvas stand | easel
    Easel_02 | Child's two-sided easel with paint pots | art/easel | child easel kids painting pots two sided | easel
    ArtTable_01 | Paint-stained art table with a tilting top | art/art-table | table drafting tilt desk stained craft |
    PaintBox_01 | Watercolor tin with a hinged lid | art/paint-box | paint box watercolor set pans tin |
    PaintBottles_01 | Row of five paint bottles | art/paint-bottles | paint bottles tempera row supplies |
    Palette_01 | Wooden paint palette with a brush | art/palette | palette paint brush artist thumb hole |
    BrushJar_01 | Jar of water with paint brushes | art/brush-jar | brush jar brushes water |
    PotteryWheel_01 | Electric pottery wheel with a pot | art/pottery-wheel | pottery wheel clay potter ceramics pot |
    Kiln_01 | Top-loading brick-lined kiln | art/kiln | kiln pottery oven ceramics firing lid |
    DryingRack_01 | Wire drying rack with paintings | art/drying-rack | drying rack paintings shelves wire casters |
    PlasterBust_01 | Plaster bust on a socle | art/plaster-bust | bust statue plaster head sculpture drawing model |
    PaperCutter_01 | Guillotine paper cutter | art/paper-cutter | paper cutter guillotine trimmer blade |
    PaperRack_01 | Floor rack of colored paper rolls | art/paper-rack | paper roll rack craft butcher colored |
    ClayPots_01 | Five lopsided pots made by children | art/clay-pots | clay pots pinch pot pottery child ceramics |
    KidsArt_01 | Children's pictures pegged on a cord | art/kids-art | kids drawings pictures cord pegs wall |
    Mannequin_01 | Jointed wooden drawing mannequin | art/mannequin | mannequin figure wooden drawing model joints pose |
    Loom_01 | Small table loom with weaving | art/loom | loom weaving thread warp shuttle craft |
""")

_group("school_music", "music band orchestra", """
    Piano_01 | Upright piano with a key lid | music/piano | piano upright keyboard keys |
    PianoStool_01 | Spinning piano stool | music/piano-stool | stool piano seat spin |
    PianoBench_01 | Piano bench with a music box lid | music/piano-bench | bench piano seat storage |
    MusicStand_01 | Folding wire music stand | music/music-stand | stand folding sheet tripod | music-stand
    MusicStand_02 | Orchestra music stand | music/music-stand | stand sheet | music-stand
    DrumKit_01 | Drum kit with cymbals | music/drum-kit | drum kit drums cymbals percussion |
    Timpani_01 | Kettle drum with pedal | music/timpani | timpani kettle drum percussion |
    Xylophone_01 | Xylophone on wheels with mallets | music/xylophone | xylophone marimba percussion mallets |
    Triangle_01 | Triangle with beater | music/triangle | triangle percussion beater |
    Tambourine_01 | Tambourine | music/tambourine | tambourine percussion jingles |
    Violin_01 | Violin and bow | music/violin | violin fiddle bow strings |
    Cello_01 | Cello on a floor stand | music/cello | cello strings stand |
    Guitar_01 | Acoustic guitar on a stand | music/guitar | guitar acoustic strings stand |
    Trumpet_01 | Trumpet on a stand | music/trumpet | trumpet brass horn |
    Trombone_01 | Trombone on a stand | music/trombone | trombone brass slide |
    Tuba_01 | Tuba on a floor cradle | music/tuba | tuba brass bass horn |
    Recorder_01 | Recorder flute | music/recorder | recorder flute woodwind |
    InstrumentCase_01 | Violin case with violin and bow | music/instrument-case | violin case instrument open lining bow |
    ChoirRiser_01 | Choir riser, three steps | music/choir-riser | choir riser stage steps concert |
    Metronome_01 | Metronome | music/metronome | metronome tempo |
    ConductorStand_01 | Conductor's podium and stand | music/conductor-stand | conductor podium baton stand |
""")

_group("school_gym", "gym sport physical-education", """
    Bleachers_01 | Folding gym bleachers, open | gym/bleachers | bleachers seats stands open | bleachers
    Bleachers_02 | Folding gym bleachers, folded | gym/bleachers | bleachers seats stands folded | bleachers
""")

_group("school_gym_more", "gym sport physical-education", """
    Bleachers_03 | Tip and roll stand | gym/bleachers | bleachers stand seats rolling |
    ClimbingRope_01 | Climbing rope | gym/climbing-rope | rope climbing ceiling | climbing-rope
    ClimbingRope_02 | Climbing rope tied up | gym/climbing-rope | rope tied hooked away | climbing-rope
    CargoNet_01 | Cargo climbing net | gym/cargo-net | climbing net beam |
    WallBars_01 | Wall bars | gym/wall-bars | wall bars swedish ladder | wall-bars
    WallBars_02 | Double wall bars | gym/wall-bars | wall bars double ladder | wall-bars
    Scoreboard_01 | Wall scoreboard with cage | gym/scoreboard | scoreboard digits lights score | scoreboard
    Scoreboard_02 | Table flip scoreboard | gym/scoreboard | score cards flip table | scoreboard
    WallHoop_01 | Folding wall basketball hoop | gym/wall-hoop | basketball hoop backboard glass net |
    PommelHorse_01 | Pommel horse | gym/pommel-horse | gymnastics pommel horse leather |
    VaultBox_01 | Vaulting box | gym/vault-box | vault box sections horse jump |
    Springboard_01 | Springboard | gym/springboard | springboard vault jump |
    BalanceBeam_01 | High balance beam | gym/balance-beam | gymnastics balance beam | balance-beam
    BalanceBeam_02 | Low practice beam | gym/balance-beam | balance beam low practice | balance-beam
    ParallelBars_01 | Parallel bars | gym/parallel-bars | gymnastics parallel bars |
    Trampoline_01 | Mini trampoline | gym/trampoline | mini trampoline jump springs |
    PullUpBar_01 | Wall pull-up bar | gym/pull-up-bar | pull up chin bar wall |
    Hurdle_01 | Hurdle | gym/hurdle | track hurdle jump |
""")

_group("school_gym_small", "gym sport physical-education", """
    GymMat_01 | Folding mat, open | gym/gym-mat | mat folding tumbling | gym-mat
    GymMat_02 | Folding mat, folded | gym/gym-mat | mat folded stack | gym-mat
    GymMat_03 | Thick crash mat | gym/gym-mat | crash mat landing thick | gym-mat
    GymMat_04 | Wall pad | gym/gym-mat | wall padding safety | gym-mat
    GymMat_05 | Rolled wrestling mat | gym/gym-mat | wrestling mat rolled roll | gym-mat
    BallCart_01 | Ball cart | gym/ball-cart | ball cart basketball soccer volleyball rack | ball-cart
    BallCart_02 | Caged ball cart with lid | gym/ball-cart | ball cage cart lid storage | ball-cart
    BallRack_01 | Wall rack of basketballs | gym/ball-rack | basketball rack wall balls |
    Hoops_01 | Hoops on a peg rail | gym/hoops | hula hoops rack pegs |
    JumpRopes_01 | Jump ropes on pegs | gym/jump-ropes | jump ropes skipping pegs |
    Bibs_01 | Team bibs on pegs | gym/bibs | bibs pinnies vests team |
    Whistle_01 | Referee whistle | gym/whistle | whistle referee coach lanyard |
    Cones_01 | Stack of marker cones | gym/cones | cones markers stack training |
    ScooterBoard_01 | Scooter board | gym/scooter-board | scooter board rolling square |
    MedicineBall_01 | Medicine ball | gym/medicine-ball | medicine ball heavy leather |
    Dodgeballs_01 | Net bag of dodgeballs | gym/dodgeballs | dodgeballs net bag foam |
""")

# ----- color templates: desks and chairs ----------------------------------------------------------------------------------------------

_paint("Desk_01", "Burgundy", "Seat=barn_red, Desktop=laminate, Frame=metal_galv, Edging=dark_brown, Book basket=metal_dark",
       "Blue: truck_blue laminate metal_galv dark_brown metal_dark; Green: tractor_green wood_light office_grey wood_dark metal_dark; "
       "Teal: trailer_teal paint_white metal_galv metal_dark black")
_paint("Desk_02", "Teal", "Book box=trailer_teal, Desktop=laminate, Legs=metal_galv, Box inside=metal_dark, Edging=dark_brown",
       "Tan: tan wood_light metal_galv dark_brown wood_dark; Red: cloth_red laminate office_grey metal_dark black; "
       "Blue: truck_blue paint_white metal_galv black metal_dark")
_paint("Desk_03", "Oak", "Lid=wood_light, Box=wood_dark, Legs=truck_blue, Lining=cream",
       "Black legs: wood_light wood_dark black cream; Green: wood_light leather_brown tractor_green tan; "
       "Red: tan wood_dark barn_red paper")
_paint("Desk_04", "Red", "Desktop=laminate, Legs=cloth_red, Edging=dark_brown, Bag hooks=metal_galv",
       "Blue: laminate truck_blue metal_dark metal_galv; Yellow: paint_white paint_yellow black metal_galv; "
       "Gray: office_grey metal_dark black metal_galv")
_paint("Desk_05", "Sky", "Desktop=tile_blue, Legs=metal_galv, Edging=metal_dark",
       "Lime: tile_green metal_galv metal_dark; Sun: paint_yellow metal_galv dark_brown; Wood: laminate metal_dark dark_brown")
_paint("Desk_06", "Walnut", "Desktop=wood_dark, Side frames=black, Seat=leather_brown, Inkwell=glass_brown",
       "Oak: wood_light black wood_light glass_brown; Green frames: wood_dark pine leather_brown glass_green; "
       "Red frames: leather_brown barn_red wood_dark glass_brown")
_paint("Desk_07", "Orange", "Chair shell=food_orange, Book box=trailer_teal, Desktop=laminate, Desk legs=metal_galv, "
       "Chair frame=metal_dark",
       "Red: cloth_red tan wood_light metal_galv metal_dark; Blue: truck_blue paint_white laminate metal_galv metal_dark; "
       "Green: tractor_green wood_light laminate office_grey black")
_paint("Desk_08", "Teal", "Book box=trailer_teal, Desktop=laminate, Legs=metal_galv, Fallen book=book_red, Loose sheets=paper",
       "Tan: tan wood_light metal_galv book_green paper; Red: cloth_red laminate office_grey book_blue paper; "
       "Blue: truck_blue paint_white metal_galv book_green linen")
_paint("Chair_01", "Blue", "Shell=truck_blue, Frame=metal_galv, Feet=rubber",
       "Red: cloth_red metal_galv rubber; Green: tractor_green metal_dark rubber; Orange: food_orange metal_galv rubber; "
       "Teal: trailer_teal metal_dark rubber")
_paint("Chair_02", "Red", "Shell=cloth_red, Frame=metal_galv, Glides=black",
       "Blue: truck_blue metal_dark black; Burgundy: barn_red metal_galv black; Yellow: paint_yellow metal_dark black")
_paint("Chair_03", "Birch", "Seat and back=wood_light, Frame=metal_dark, Screws=metal_galv, Feet=rubber",
       "Walnut: wood_dark metal_dark metal_galv rubber; Green frame: wood_light tractor_green metal_galv rubber; "
       "Red frame: leather_brown barn_red metal_galv rubber")
_paint("Chair_04", "Green", "Shell=tractor_green, Frame=metal_galv, Tablet=laminate, Tablet edge=dark_brown, Book basket=metal_dark",
       "Blue: truck_blue metal_galv laminate dark_brown metal_dark; Burgundy: barn_red metal_dark wood_light wood_dark black")
_paint("Chair_05", "Orange", "Shells=food_orange, Frames=metal_galv, Feet=black",
       "Blue: truck_blue metal_galv black; Red: cloth_red metal_dark black; Green: tractor_green metal_galv black")
_paint("Chair_06", "Sunny", "Shell=paint_yellow, Frame=truck_blue, Feet=rubber",
       "Berry: cloth_red paint_yellow rubber; Meadow: tractor_green food_orange rubber; Sea: trailer_teal barn_red rubber")
_paint("TeacherDesk_01", "Oak", "Desktop=wood_light, Carcass=wood_dark, Drawer fronts=leather_brown, Pulls=metal_galv, Plinth=black",
       "Gray: laminate office_grey office_dark metal_galv black; Green: laminate tractor_green leaf_dark metal_galv black; "
       "Walnut: wood_dark leather_brown wood_dark gold black")
_paint("TeacherDesk_02", "Oak", "Desktop=wood_light, Carcass=wood_dark, Drawer fronts=leather_brown, Loose sheets=paper, "
       "Pencil cup=truck_blue",
       "Gray: laminate office_grey office_dark paper cloth_red; Green: laminate tractor_green leaf_dark paper paint_yellow; "
       "Walnut: wood_dark leather_brown wood_dark linen tractor_green")
_paint("Lectern_01", "Burgundy", "Front=barn_red, Sides=wood_dark, Top=wood_light, Emblem=gold, Base=black",
       "Navy: navy wood_dark wood_light gold black; Forest: pine leather_brown wood_light gold black; "
       "Red: cloth_red wood_dark tan paint_white black")

# ----- color templates: boards, screens, equipment and maps -----------------------------------------------------------------------

_paint("Blackboard_01", "Classic", "Frame=wood_light, Writing surface=roof_green, Chalk lines=paint_white, Eraser backs=fabric_blue",
       "Dark oak: wood_dark roof_green paint_white fabric_red; Black slate: wood_light black paint_white fabric_blue")
_paint("Blackboard_02", "Classic", "Frame=wood_light, Writing surface=roof_green, Eraser swipes=pine, Map rail=metal_galv",
       "Dark oak: wood_dark roof_green pine metal_galv; Black slate: wood_light black shadow metal_galv")
_paint("Blackboard_03", "Classic", "Writing surface=roof_green, Board frame=wood_light, Stand=metal_galv, Knobs=metal_dark",
       "Black: black wood_dark metal_dark rubber; Blue stand: roof_green wood_light truck_blue metal_dark")
_paint("Whiteboard_01", "Aluminum", "Writing surface=enamel_white, Frame=metal_galv, Corner caps=metal_dark, Eraser=truck_blue",
       "Wood frame: enamel_white wood_light wood_dark barn_red; Black frame: enamel_white metal_dark black barn_red")
_paint("InteractiveBoard_01", "Night", "Sky picture=navy, Bezel=rubber, Arm and ledge=metal_galv, Projector=porcelain, "
       "Planet=food_orange",
       "White bezel: navy paint_white metal_galv porcelain food_orange; Black sky: black rubber metal_dark office_grey fabric_green")
_paint("ProjectorScreen_01", "Cream", "Sheet=paint_white, Sheet border=black, Case=enamel_cream, Bar=metal_galv",
       "White case: paint_white black enamel_white metal_galv; Blue case: paint_white black truck_blue metal_galv")
_paint("ProjectorScreen_02", "Cream", "Case=enamel_cream, End caps=metal_dark, Bar=metal_galv",
       "White: enamel_white metal_dark metal_galv; Blue: truck_blue black metal_galv")
_paint("OverheadProjector_01", "Gray", "Body=office_grey, Stage rim=office_dark, Post=metal_galv, Switch=label_red",
       "Beige: enamel_cream fabric_brown metal_galv label_red; Blue: truck_blue metal_dark metal_galv label_red")
_paint("Projector_01", "White", "Body=porcelain, Pole=metal_galv, Mount=metal_dark, Lens=tile_blue",
       "Black: rubber metal_dark black tile_blue; Silver: office_grey metal_galv metal_dark tile_blue")
_paint("AVCart_01", "Navy", "Cart=navy, Front bezel=office_grey, Tube back=wood_grey, Tape player=rubber, Strap=cloth_red",
       "Black cart: metal_dark office_grey wood_grey rubber fabric_mustard; "
       "Beige TV: office_dark enamel_cream fabric_brown rubber cloth_red; "
       "Red cart: barn_red office_grey wood_grey black fabric_mustard")
_paint("Globe_01", "Blue", "Ocean=label_blue, Asia=apple_green, Base=wood_dark, Meridian=gold",
       "Light: water_blue apple_green wood_light metal_galv; Antique: wallpaper leather_brown wood_dark gold")
_paint("Globe_02", "Parchment", "Ocean=wallpaper, Stand=wood_dark, Horizon ring=wood_light, Asia=leather_brown, Meridian=gold",
       "Blue sea: tile_blue wood_dark wood_light fabric_mustard gold; Night: navy wood_dark leather_brown fabric_mustard gold")
_paint("WallMap_01", "Classic", "Ocean=water_blue, Asia=paint_yellow, Roller case=roof_green, Bar=wood_dark",
       "Parchment: wallpaper fabric_mustard enamel_cream wood_light; Deep sea: tile_blue paint_yellow metal_dark wood_dark")
_paint("WallMap_02", "Classic", "Water=water_blue, Plains=paint_yellow, Southeast=fabric_pink, Roller case=enamel_cream, Bar=wood_light",
       "Parchment: wallpaper fabric_mustard terracotta roof_green wood_dark; Deep sea: tile_blue paint_yellow pink metal_dark wood_dark")
_paint("WallMap_03", "Terrain", "Sea=water_blue, Land=grass, Rods=wood_dark, Stand=metal_dark",
       "Deep sea: label_blue grass wood_light metal_galv; Parchment: wallpaper fabric_green wood_dark metal_dark")

# ----- color templates: supplies --------------------------------------------------------------------------------------------------

_paint("PencilSharpener_01", "Red", "Body=label_red, Base=black, Shavings=wood_light, Knob=wood_dark",
       "Blue: truck_blue black wood_light wood_dark; Green: tractor_green black wood_light wood_dark; "
       "Silver: metal_galv metal_dark wood_light black")
_paint("PencilSharpener_02", "Tan", "Body=tan, Foot=black, Drawer front=dark_brown, Button=label_red",
       "Blue: truck_blue black navy label_red; Gray: office_grey office_dark metal_dark label_red; "
       "Red: barn_red black dark_brown paint_white")
_paint("Pencil_01", "Yellow", "Paint=paint_yellow, Eraser=pink, Ferrule=metal_galv",
       "Red: label_red pink metal_galv; Green: apple_green pink metal_galv; Black: black paint_white gold")
_paint("Pencil_02", "Blue", "Paint=label_blue, Eraser=pink, Ferrule=metal_galv",
       "Red: label_red pink metal_galv; Purple: grape_purple pink metal_galv; Yellow: paint_yellow pink gold")
_paint("Pencil_03", "Bright", "First pencil=label_red, Second pencil=basket_orange, Third pencil=apple_green, "
       "Fourth pencil=label_blue, Fifth pencil=grape_purple",
       "Pastel: pink tan tile_green water_blue fabric_pink; Forest: barn_red fabric_mustard pine navy leather_brown")
_paint("PencilCup_01", "Blue", "Cup=label_blue, Cup band=linen, Pencils=paint_yellow, Ruler=tan",
       "Red: label_red linen paint_yellow tan; Green: tractor_green cream apple_green wood_light; "
       "Black: black paint_white paint_yellow tan")
_paint("PencilCase_01", "Blue", "Pouch=label_blue, End panels=navy, Stripe=paint_yellow, Zipper pull=metal_galv",
       "Red: label_red barn_red paint_white metal_galv; Green: tractor_green pine paint_yellow gold; "
       "Purple: grape_purple navy pink metal_galv")
_paint("PencilCase_02", "Red", "Tin=label_red, Lid panel=horn_cream, Circle=label_blue, Triangle=paint_yellow",
       "Blue: label_blue horn_cream label_red paint_yellow; Green: tractor_green cream navy paint_yellow; "
       "Black: black horn_cream label_red label_blue")
_paint("Crayons_01", "Yellow", "Box=paint_yellow, Box band=apple_green, Dot=paint_white",
       "Orange: basket_orange navy paint_white; Blue: label_blue paint_yellow paint_white; Red: label_red banana_yellow black")
_paint("Crayons_02", "Bright", "First crayon=label_red, Second crayon=banana_yellow, Third crayon=grass, Fourth crayon=label_blue, "
       "Fifth crayon=grape_purple",
       "Pastel: pink egg_white tile_green water_blue fabric_pink; Forest: barn_red fabric_mustard pine navy leather_brown")
_paint("Ruler_01", "Classic", "Ruler=wood_light, Set square=clear_cyan, Protractor=clear_violet, Ruler marks=black",
       "Clear set: paint_white clear_white clear_white black; Green set: paint_yellow clear_green clear_cyan black; "
       "Brown set: wood_dark clear_brown clear_brown paint_white")
_paint("Scissors_01", "Blue", "Handles=label_blue, Blades=metal_galv, Screw=metal_dark",
       "Red: label_red metal_galv metal_dark; Green: apple_green metal_galv metal_dark; Black: black metal_galv gold")
_paint("GlueBottle_01", "Orange cap", "Bottle=paint_white, Cap=basket_orange, Label=label_blue, Drop=apple_green",
       "Blue cap: paint_white label_blue label_red apple_green; Red cap: paint_white label_red label_blue paint_yellow; "
       "Cream: cream basket_orange tractor_green paint_yellow")
_paint("GlueStick_01", "Orange", "Tube=basket_orange, Cap=grape_purple, Label=paint_white, Stripe=apple_green",
       "Red: label_red black paint_white paint_yellow; Blue: label_blue navy paint_white paint_yellow; "
       "Purple: grape_purple basket_orange cream apple_green")
_paint("Eraser_01", "Pink", "Rubber tip=pink, Sleeve=label_blue, Sleeve label=paint_white",
       "White: paint_white label_blue label_red; Green: apple_green navy paint_white; Red: cloth_red black paint_yellow")
_paint("ChalkBox_01", "Green box", "Box=apple_green, Box label=horn_cream, Eraser back=wood_dark, Eraser felt=fabric_grey",
       "Blue box: label_blue horn_cream wood_dark fabric_grey; Red box: label_red paint_white wood_light office_dark; "
       "Yellow box: paint_yellow paint_white leather_brown fabric_grey")
_paint("Notebook_01", "Red", "Front cover=label_red, Back cover=office_dark, Label=linen, Spiral=metal_galv",
       "Blue: label_blue office_dark linen metal_galv; Green: tractor_green office_dark paper metal_galv; "
       "Purple: grape_purple navy linen gold")
_paint("Notebook_02", "Black", "Cover=black, Flecks=paint_white, Spine stripe=fabric_red, Label=linen",
       "Blue: navy tile_blue label_blue linen; Green: pine apple_green paint_yellow paper; Red: barn_red fabric_pink black linen")
_paint("Notebook_03", "Red cover", "Cover=cloth_red, Ruled lines=water_blue, Margin line=pink",
       "Blue cover: truck_blue water_blue pink; Green cover: tractor_green office_grey label_red; "
       "Black cover: black water_blue label_red")
_paint("Binder_01", "Green", "Cover=book_green, Label=linen, Rings=metal_galv",
       "Blue: book_blue linen metal_galv; Red: book_red paper metal_galv; Black: black linen gold")
_paint("Textbook_01", "Blue", "Cover=book_blue, Sea=tile_blue, Land=grass, Title bars=horn_cream",
       "Green: book_green water_blue apple_green paper; Red: book_red tile_blue apple_green horn_cream; "
       "Brown: leather_brown wallpaper fabric_mustard gold")
_paint("Textbook_02", "Red", "Covers=book_red, Title panel=horn_cream, Emblem=paint_yellow, Scuffed corners=tan",
       "Blue: book_blue horn_cream paint_yellow office_grey; Green: book_green linen gold tan; "
       "Brown: leather_brown paper gold wood_light")
_paint("Stapler_01", "Red", "Body=label_red, Foot=rubber, Anvil and channel=metal_galv",
       "Blue: truck_blue rubber metal_galv; Black: black metal_dark metal_galv; Gray: office_grey office_dark metal_galv")
_paint("TapeDispenser_01", "Charcoal",
       "Dispenser=office_dark, Tape=clear_brown, Core=tan, Spool=black, Blade=metal_galv",
       "Red: label_red clear_white tan black metal_galv; Blue: truck_blue clear_white paint_white black metal_galv; "
       "Black: black clear_white tan metal_dark metal_galv")
_paint("Calculator_01", "Navy", "Case=navy, Keys=linen, Operator keys=basket_orange, Clear key=label_red",
       "Black: black office_grey basket_orange label_red; Gray: office_grey paint_white label_blue label_red; "
       "Pink: fabric_pink paint_white grape_purple label_red")
_paint("Abacus_01", "Bright", "Frame=wood_light, Outer rows=label_red+label_blue, Inner rows=basket_orange+grass, "
       "Middle row=banana_yellow",
       "Dark frame: wood_dark label_red basket_orange banana_yellow; Pastel: wood_light pink water_blue tan; "
       "Sea: tan tile_blue trailer_teal paint_white")
_paint("Clipboard_01", "Brown", "Board=crust, Sheet=paper, Clip=metal_galv",
       "Black: black paper metal_galv; Blue: truck_blue paper metal_galv; Wood: wood_dark linen gold")
_paint("HallPass_01", "Red disc", "Paddle=wood_light, Disc=label_red, Door picture=paint_white, Cord=cloth_red",
       "Blue disc: wood_light label_blue paint_white navy; Green disc: tan tractor_green paint_white pine; "
       "Painted: paint_yellow navy paint_white label_blue")
_paint("PaperTray_01", "Charcoal", "Trays=office_dark, Posts=metal_galv, Folder=paint_yellow",
       "Gray: office_grey metal_galv label_blue; Wood: wood_light wood_dark apple_green; Black: black metal_dark basket_orange")
_paint("PaperPlane_01", "Red stripe", "Plane=paper, Stripe=label_red",
       "Blue stripe: paper label_blue; Yellow plane: paint_yellow label_blue; Pink plane: fabric_pink paint_white")
_paint("PaperBall_01", "White",
       "Ball=paper, Ruled lines=water_blue",
       "Yellow: banana_yellow label_red; Pink: pink label_blue")
_paint("LunchBag_01", "Kraft", "Sack=tan, Heart=label_red",
       "White sack: paper label_red; Pink sack: fabric_pink barn_red; Blue heart: tan label_blue")

# ----- color templates: bags ------------------------------------------------------------------------------------------------------

_paint("Backpack_01", "Blue", "Body=label_blue, Back and pockets=navy, Straps=black_c, Badge=basket_orange, Water bottle=trailer_teal",
       "Red: label_red barn_red black_c paint_yellow paint_white; Green: tractor_green leaf_dark black_c paint_yellow label_blue; "
       "Purple: grape_purple navy black_c pink fabric_pink; Charcoal: office_dark black black_c label_red cloth_red")
_paint("Backpack_02", "Mustard", "Body=fabric_mustard, Lower trim=dirt, Shoulder straps=leather_brown, Buckle face=metal_galv",
       "Forest: pine leaf_dark leather_brown metal_galv; Navy: navy black leather_brown gold; "
       "Terracotta: terracotta leather_brown wood_dark metal_galv")
_paint("Backpack_03", "Teddy", "Head and body=teddy, Inner ears=pink, Muzzle=horn_cream, Shoulder straps=label_red",
       "Gray bear: fur_grey fabric_pink cream label_blue; Brown bear: fabric_brown tan horn_cream tractor_green; "
       "Ginger bear: orange_cat pink paint_white grape_purple")
_paint("Backpack_04", "Green", "Body=fabric_green, Base and pocket=pine, Shoulder straps=black_c, Folder=paint_yellow, "
       "First book=book_red",
       "Blue: truck_blue navy black_c label_red book_green; Red: cloth_red barn_red black_c water_blue book_blue; "
       "Gray: fabric_grey office_dark black_c basket_orange book_red")
_paint("Backpack_05", "Sky", "Sack=tile_blue, Base=navy, Cords=paint_white, Badge=basket_orange",
       "Red: label_red barn_red paint_white paint_yellow; Green: tractor_green leaf_dark black label_blue; "
       "Black: office_dark black paint_white label_red")
_paint("GymBag_01", "Red", "Body=fabric_red, End panels=fabric_grey, Pockets and caps=black_c, Handles=black_b, Name label=paint_white",
       "Blue: fabric_blue fabric_grey black_c black_b paint_white; Green: fabric_green fabric_grey black_c black_b paint_yellow; "
       "Black: office_dark fabric_grey black black_b basket_orange")

# ----- color templates: ventilation, cleaning and fittings ------------------------------------------------------------------------

_paint("Vent_01", "Painted white", "Cover=paint_white, Duct=metal_galv, Frame=office_grey, Inside=office_dark, Screws=metal_dark",
       "School beige: enamel_cream metal_galv tan office_dark metal_dark; "
       "Gray steel: office_grey metal_galv metal_dark office_dark black; Old green: tile_green metal_galv pine office_dark metal_dark")
_paint("Vent_02", "White", "Cover=paint_white, Duct=metal_galv, Frame=office_grey, Inside=office_dark, Screws=metal_dark",
       "Cream: enamel_cream metal_galv tan office_dark metal_dark; Charcoal: metal_dark metal_galv office_dark shadow black")
_paint("Vent_03", "White", "Cover=paint_white, Duct=metal_galv, Frame=office_grey, Inside=office_dark, Screws=metal_dark",
       "Aluminum: office_grey metal_galv metal_galv office_dark metal_dark; "
       "Cream: enamel_cream metal_galv horn_cream office_dark metal_dark")
_paint("Vent_04", "Galvanized", "Sheet=metal_galv, Inside=office_dark, Flanges=office_grey, Bolts=metal_dark",
       "Old: grey_cat black rust rust_dark; Painted: office_grey metal_dark paint_white metal_dark")
_paint("Vent_05", "Galvanized", "Sheet=metal_galv, Inside=office_dark, Flanges=office_grey, Bolts=metal_dark",
       "Old: grey_cat black rust rust_dark; Painted: office_grey metal_dark paint_white metal_dark")
_paint("Vent_06", "Galvanized", "Sheet=metal_galv, Cover=paint_white, Inside=office_dark, Flanges=office_grey, Screws=metal_dark",
       "Old: grey_cat enamel_cream black rust rust_dark; Painted: office_grey office_grey metal_dark paint_white metal_dark")
_paint("VentCover_01", "White", "Cover=paint_white, Screws=metal_dark, Slots=office_grey",
       "Cream: enamel_cream metal_dark tan; Rusty: rust rust_dark rust_dark")
_paint("JanitorCart_01", "Gray", "Body=office_grey, Bag=paint_yellow, Frame=metal_galv, Handle=metal_dark, Wheels=rubber",
       "Navy: navy paint_yellow metal_galv metal_dark rubber; Teal: trailer_teal fabric_red metal_galv metal_dark rubber; "
       "Black: metal_dark fabric_grey metal_galv black rubber")
_paint("FloorPolisher_01", "Blue", "Housing=label_blue, Motor=metal_galv, Cord=food_orange, Bumper=rubber, Pad=straw",
       "Red: label_red metal_galv black rubber straw; Green: tractor_green metal_galv paint_yellow rubber straw; "
       "Gray: office_grey metal_dark food_orange rubber straw")
_paint("FloorScrubber_01", "Teal", "Body=trailer_teal, Tank=office_grey, Frame=metal_dark, Squeegee and tires=rubber, Water=wood_grey",
       "Red: label_red office_grey metal_dark rubber wood_grey; Blue: label_blue paint_white metal_dark rubber wood_grey; "
       "Yellow: paint_yellow office_dark metal_dark rubber wood_grey")
_paint("MopBucket_01", "Yellow", "Bucket=paint_yellow, Water=wood_grey, Lever=metal_galv, Grip=rubber, Plate=metal_dark",
       "Blue: label_blue wood_grey metal_galv rubber metal_dark; Red: label_red wood_grey metal_galv rubber metal_dark; "
       "Gray: office_grey wood_grey metal_galv rubber metal_dark")
_paint("Mop_01", "Cotton", "Strings=linen, Handle=wood_light, Head=label_blue",
       "Dirty: fur_grey wood_dark metal_dark; Blue: fabric_blue metal_galv label_blue; Red: linen wood_light label_red")
_paint("PushBroom_01", "Green", "Bristles=straw, Head=apple_green, Handle=wood_light, Braces=metal_galv, Socket=metal_dark",
       "Red: hair_black label_red wood_light metal_galv metal_dark; Blue: tan label_blue wood_dark metal_galv metal_dark")
_paint("LobbyPan_01", "Red", "Pan=label_red, Lip=rubber, Handle=metal_galv, Fittings=metal_dark",
       "Black: metal_dark rubber metal_galv black; Blue: label_blue rubber metal_galv metal_dark")
_paint("WetFloorSign_01", "Yellow", "Board=paint_yellow, Picture=black, Hinge=metal_dark",
       "Orange: food_orange black metal_dark; Lime: hi_vis black metal_dark")
_paint("WetFloorSign_02", "Yellow", "Body=paint_yellow, Base=black_b, Picture=black, Band=label_red, Cap=metal_dark",
       "Orange: food_orange black_b black label_white metal_dark; Lime: hi_vis black_b black label_red metal_dark")
_paint("WetFloorSign_03", "Yellow", "Board=paint_yellow, Picture=black, Hinge=metal_dark",
       "Orange: food_orange black metal_dark; Lime: hi_vis black metal_dark")
_paint("SlopSink_01", "Terrazzo", "Basin=concrete, Splash=metal_galv, Hose=trailer_teal, Hanger=metal_dark, Clips=rubber",
       "Porcelain: porcelain metal_galv label_red metal_dark rubber; Stained: rock metal_galv fabric_green rust_dark rubber")
_paint("JanitorShelf_01", "Steel", "Shelves=metal_galv, Posts=metal_dark, Rolls=paper, Boxes=tan, Bucket=label_blue",
       "Painted: office_grey office_dark paper tan label_red; Green: tile_green pine paper tan paint_yellow")
_paint("SprayBottle_01", "Blue", "Bottle=water_blue, Label=label_white, Head=label_red, Trigger=metal_dark",
       "Green: apple_green label_white black metal_dark; Pink: pink label_white label_blue metal_dark; "
       "Clear white: paint_white label_blue tractor_green metal_dark")
_paint("Jug_01", "Orange", "Jug=food_orange, Label=label_white, Cap=paint_white, Stripe=label_red, Dot=label_blue",
       "Blue: label_blue label_white paint_white label_red navy; Green: apple_green label_white black tractor_green label_blue; "
       "White: paint_white paper label_red label_blue navy")
_paint("PaperRolls_01", "White", "Rolls=paper, Cores=tan",
       "Brown: crust wood_dark; Blue: egg_blue tan")
_paint("KeyRing_01", "Red tag", "Ring and short keys=metal_galv, Large keys=gold, Middle key=metal_dark, Tag=label_red, Label=paper",
       "Blue tag: metal_galv gold metal_dark label_blue paper; Old: rust golden rust_dark fabric_mustard paper")
_paint("KeyCabinet_01", "Gray", "Cabinet=office_grey, Inside=horn_cream, Panel=metal_galv, Fittings=metal_dark",
       "Red: label_red horn_cream metal_galv metal_dark; Beige: enamel_cream horn_cream tan metal_dark")
_paint("Vacuum_01", "Red", "Tank=label_red, Lid=office_grey, Hose=rubber, Trim=metal_dark, Wand=metal_galv",
       "Blue: label_blue office_grey rubber metal_dark metal_galv; Yellow: paint_yellow metal_dark rubber black metal_galv; "
       "Green: tractor_green office_grey rubber metal_dark metal_galv")
_paint("Bookshelf_01", "Oak", "Case=wood_light, Back panel=tile_green, First books=book_red, Second books=book_blue",
       "Walnut: wood_dark horn_cream barn_red denim; Painted: paint_white trailer_teal food_orange alien_violet")
_paint("Bookshelf_02", "Walnut", "End panels=wood_dark, Shelves=metal_galv, Uprights=metal_dark, First books=book_red, "
       "Second books=book_blue",
       "Oak: wood_light paint_white grey_suit barn_red denim; Green steel: tractor_green metal_galv metal_dark food_orange navy")
_paint("Bookshelf_03", "Bright", "Case=paint_white, Top=wood_light, Top tubs=food_orange, Middle tubs=trailer_teal, "
       "Bottom tubs=paint_yellow",
       "Primary: paint_white wood_light cloth_red book_blue paint_yellow; Forest: cream wood_dark tractor_green plant_green straw; "
       "Berry: paint_white wood_light alien_violet fabric_pink tile_blue")
_paint("BookCart_01", "Green", "Ends=tractor_green, Shelves=paint_yellow, First books=book_red, Second books=book_blue",
       "Blue: truck_blue metal_galv barn_red navy; Red: barn_red cream book_green denim; Gray: grey_suit metal_galv book_red book_blue")
_paint("CardCatalog_01", "Walnut", "Case=wood_dark, Drawer fronts=wood_light, Pulls and frames=gold, Cards=paper",
       "Oak: wood_light wood_dark metal_galv paper; Painted: navy tile_blue gold paper; Office: grey_suit metal_galv metal_dark paper")
_paint("Clock_01", "Navy", "Rim=navy, Dial=paint_white, Hands=black, Second hand=cloth_red, Ticks=grey_suit",
       "Black: black paint_white black cloth_red metal_dark; Wood: wood_dark cream black barn_red dark_brown; "
       "Red: cloth_red paint_white navy food_orange grey_suit")
_paint("Clock_02", "Gray", "Case=metal_dark, Dial=paint_white, Hands=black, Second hand=cloth_red, Ticks=grey_suit",
       "Black: black cream black barn_red metal_dark; Green: tractor_green paint_white black cloth_red grey_suit")
_paint("Bell_01", "Red", "Gong=cloth_red, Box and post=metal_dark, Striker and nut=metal_galv",
       "Brass: gold wood_dark metal_galv; Steel: metal_galv grey_suit metal_dark")
_paint("Bell_02", "Walnut", "Cabinet=wood_dark, Grille cloth=tan, Grille slats=fabric_brown",
       "Oak: wood_light fabric_grey metal_dark; Steel: metal_galv metal_dark black")
_paint("Bell_03", "Brass", "Bell=gold, Handle=wood_dark, Clapper=metal_dark",
       "Copper: copper black metal_dark; Silver: metal_galv wood_light metal_dark")
_paint("ExitSign_01", "Green", "Housing=enamel_white, Sign face=glow_green, Figure=paint_white",
       "Red: enamel_white glow_red paint_white; Dark case: metal_dark glow_green paint_white")
_paint("ExitSign_02", "Red", "Housing=enamel_white, Sign face=glow_red, Figure=paint_white, Lamps=glow_amber, Wall bar=metal_galv",
       "Green: enamel_white glow_green paint_white glow_amber metal_galv; "
       "Dark case: metal_dark glow_red paint_white glow_amber grey_suit")
_paint("ClassPicture_01", "Walnut", "Frame=wood_dark, Backdrop=fabric_blue, Floor strip=dark_brown",
       "Gold: gold fabric_grey wood_dark; Black: black linen grey_suit")
_paint("ClassPicture_02", "Slate", "Frame=metal_dark, Mat=paper, Photo ground=tile_blue, Blank place=metal_galv",
       "Oak: wood_light cream fabric_grey tan; Red: barn_red paint_white denim fur_grey")
_paint("ClassPicture_03", "Gilt", "Frame=gold, Backdrop=barn_red, Suit=navy, Tie=cloth_red, Hair=hair_grey",
       "Forest: gold tractor_green black paint_yellow hair_black; Walnut: wood_dark denim grey_suit book_green brown_coat")
_paint("ClassPicture_04", "Mixed", "Left frame=wood_dark, Middle frame=gold, Right frame=metal_dark",
       "Oak: wood_light wood_light wood_light; Bright: cloth_red paint_yellow truck_blue")
_paint("Pennant_01", "Primary", "First pennants=cloth_red, Second pennants=paint_yellow, Third pennants=tractor_green, "
       "Fourth pennant=book_blue, Cord=horn_cream",
       "Spirit: book_blue gold book_blue gold linen; Sunset: food_orange fabric_pink alien_violet barn_red linen")
_paint("RoomSign_01", "Teal", "Frame=trailer_teal, Panel=paint_white, Symbol=navy, Bracket=metal_dark",
       "Red: barn_red cream black metal_dark; Blue: truck_blue paint_white book_blue metal_galv")
_paint("StopPaddle_01", "Red", "Sign=cloth_red, Hand and rim=paint_white, Pole=wood_light, Grip=black, Wall clip=metal_dark",
       "Orange: food_orange paint_white metal_galv black metal_dark")
_paint("FireAlarm_01", "Red", "Box=cloth_red, Handle=enamel_white, Card=paint_white, Flame=food_orange, Pivot=metal_galv",
       "Yellow: paint_yellow black paint_white cloth_red metal_dark")
_paint("FireHose_01", "Red", "Case=cloth_red, Lining=paint_white, Hose=linen, Reel=metal_dark, Door frame=barn_red",
       "White: enamel_white metal_galv linen metal_dark cloth_red")
_paint("FireCabinet_01", "White", "Case=enamel_white, Lining=metal_galv, Door frame=barn_red, Extinguisher=cloth_red",
       "Red: cloth_red paint_white barn_red cloth_red; Steel: metal_galv metal_dark grey_suit cloth_red")
_paint("NoticeBoard_01", "Aluminum", "Case=metal_galv, Pin surface=tan, Door frames=grey_suit",
       "Walnut: wood_dark tan dark_brown; Blue: truck_blue fabric_grey navy")
_paint("NoticeBoard_02", "Teal", "Pin surface=tan, Border=trailer_teal, Notices=paint_white, Leaves=book_green",
       "Autumn: tan food_orange cream barn_red; Winter: fabric_blue paint_white paint_white tile_blue")
_paint("NoticeBoard_03", "Oak", "Legs=wood_light, Board=wood_dark, Poster edge=book_blue, Poster=paint_white, Arrow=cloth_red",
       "Dark: wood_dark black tractor_green cream food_orange; Steel: metal_galv metal_dark barn_red paint_white navy")

# ----- color templates: school buses ----------------------------------------------------------------------------------------------

_paint("GV_SchoolBus_01", "School", "Body=paint_yellow, Roof=paint_white, Seats=book_green, Rub rails=black_b, Bumpers=black_c",
       "Activity: paint_white paint_white book_blue truck_blue black_c; Church: paint_white tan book_red barn_red black_c; "
       "Camp: tractor_green cream leather_brown black_b black_c; Blue: truck_blue paint_white grey_suit black_b black_c; "
       "Prison transport: fabric_grey paint_white office_dark black_b black_c")
_paint("GV_SchoolBus_02", "School", "Body=paint_yellow, Roof=paint_white, Seats=book_green, Rub rails=black_b, Bumpers=black_c",
       "Shuttle: paint_white paint_white book_blue truck_blue black_c; Daycare: trailer_teal cream book_red paint_white black_c; "
       "Senior center: barn_red cream tan black_b black_c; Prison transport: fabric_grey paint_white office_dark black_b black_c")
_paint("GV_SchoolBus_03", "School", "Body=paint_yellow, Roof=paint_white, Faded panels=apple_yellow, Seats=book_green, "
       "Corroded patches=rust",
       "Old church: paint_white tan cream book_red rust; Camp: tractor_green cream fabric_green leather_brown rust; "
       "Bleached: tan paint_white cream grey_suit rust_dark")

# ----- color templates: hall, cafeteria, science, art and music ----------------------------------------

_paint("Locker_01", "Blue", "Cabinet=office_grey, Doors=truck_blue, Inside=office_dark, Base=black, Hinges=metal_galv",
       "Red: office_grey label_red office_dark black metal_galv; Green: office_grey tractor_green office_dark black metal_galv; "
       "Yellow: office_grey paint_yellow office_dark black metal_galv")
_paint("Locker_02", "Red", "Cabinet=office_grey, Doors=label_red, Inside=office_dark, Base=black, Hinges=metal_galv",
       "Blue: office_grey truck_blue office_dark black metal_galv; "
       "Green: office_grey tractor_green office_dark black metal_galv; "
       "Orange: office_grey basket_orange office_dark black metal_galv")
_paint("Locker_03", "Green", "Cabinet=office_grey, Doors=tractor_green, Inside=office_dark, Base=black, Hinges=metal_galv",
       "Blue: office_grey truck_blue office_dark black metal_galv; Red: office_grey label_red office_dark black metal_galv; "
       "Orange: office_grey basket_orange office_dark black metal_galv")
_paint("Locker_04", "Orange", "Cabinet=office_grey, Door=basket_orange, Inside=office_dark, Jacket=fabric_blue, Base=black",
       "Blue: office_grey truck_blue office_dark fabric_red black; "
       "Green: office_grey tractor_green office_dark fabric_grey black; "
       "Yellow: office_grey paint_yellow office_dark fabric_green black")
_paint("Locker_05", "Yellow", "Cabinet=office_grey, Doors=paint_yellow, Inside=office_dark, Base=black, Hinges=metal_galv",
       "Blue: office_grey truck_blue office_dark black metal_galv; Red: office_grey label_red office_dark black metal_galv; "
       "Green: office_grey tractor_green office_dark black metal_galv")
_paint("Locker_06", "Burgundy", "Cabinet=office_grey, Doors=barn_red, Inside=office_dark, Base=black, Hinges=metal_galv",
       "Blue: office_grey truck_blue office_dark black metal_galv; "
       "Green: office_grey tractor_green office_dark black metal_galv; "
       "Orange: office_grey basket_orange office_dark black metal_galv")
_paint("LockerBench_01", "Light wood", "Seat board=wood_light, Pedestals=metal_dark",
       "Dark wood: wood_dark metal_dark; Blue: truck_blue metal_galv")
_paint("HallBench_01", "Oak", "Slats=wood_light, Frame=metal_dark, Feet=rubber",
       "Walnut: wood_dark black rubber; Green: tractor_green metal_dark rubber")
_paint("HallBench_02", "Teal", "Cushion=trailer_teal, Base=wood_dark, Piping=navy, Foot caps=metal_galv",
       "Burgundy: barn_red wood_dark black metal_galv; Mustard: fabric_mustard wood_light wood_dark metal_galv")
_paint("TrophyCase_01", "Walnut", "Case=wood_dark, Back lining=fabric_blue, Plinth=black, Countertop=wood_light, Door frames=metal_galv",
       "Red velvet: wood_dark fabric_red black wood_light metal_galv; "
       "Oak: wood_light fabric_green wood_dark wood_dark metal_galv")
_paint("TrophyCase_02", "Walnut", "Cabinet=wood_dark, Back lining=fabric_blue, Door frames=wood_light",
       "Red velvet: wood_dark fabric_red wood_light; White: paint_white fabric_blue paint_white")
_paint("Trophy_01", "Gold", "Cup=gold, Base=wood_dark",
       "Silver: metal_galv wood_dark; Copper: copper black")
_paint("Trophy_02", "Silver", "Column and figure=metal_galv, Base=porcelain, Plate=gold",
       "Gold: gold black gold; Copper: copper wood_dark gold")
_paint("Trophy_03", "Copper", "Star=copper, Base=wood_dark, Plate=gold",
       "Gold: gold black gold; Silver: metal_galv porcelain gold")
_paint("Trophy_04", "Silver", "Outer shield=wood_dark, Inner shield=metal_galv, Star and plate=gold",
       "Gold: black gold metal_galv; Copper: wood_light copper gold")
_paint("Trophy_05", "Gold", "Stand=wood_dark, Medal=gold, Left ribbon=label_red, Right ribbon=label_blue",
       "Silver: black metal_galv label_blue label_blue; Copper: wood_light copper tractor_green paint_white")
_paint("DrinkingFountain_01", "Steel", "Fountain=metal_galv, Push bar=office_dark",
       "White: enamel_white metal_dark; Blue: truck_blue black")
_paint("DrinkingFountain_02", "Steel", "Fountain=metal_galv, Trim=office_dark, Indicator=label_blue",
       "White: enamel_white metal_dark label_blue; Dark: metal_dark black glow_green")
_paint("DrinkingFountain_03", "White", "Bowl and pedestal=porcelain, Spout and tap=gold",
       "Cream: enamel_cream copper; Green: tile_green gold")
_paint("LostFound_01", "Wood", "Box=wood_light, Posts=wood_dark, Clothes heap=fabric_grey, Sign=navy, Scarf=paint_yellow",
       "Green: tractor_green wood_dark fabric_brown black cloth_red; Blue: truck_blue navy fabric_grey black paint_yellow")
_paint("LostFound_02", "Bright",
       "Shelf=wood_light, Frame=metal_dark, Left coat=tractor_green, Middle coat=label_red, Right coat=paint_yellow",
       "Cool: wood_grey black truck_blue trailer_teal alien_violet; "
       "Warm: wood_dark metal_dark barn_red basket_orange fabric_mustard")
_paint("CoatHooks_01", "Bright",
       "Rail=wood_light, First coat=label_red, Second coat=paint_yellow, Third coat=trailer_teal, Fourth coat=tractor_green",
       "Cool: wood_grey truck_blue alien_violet trailer_teal navy; Warm: wood_dark barn_red basket_orange pink fabric_mustard")
_paint("TrashCan_01", "Blue", "Bin=tile_blue, Hood=navy, Liner=linen, Flap=office_grey",
       "Green: siding_green pine linen office_grey; Gray: office_grey office_dark black metal_galv")
_paint("TrashCan_02", "Steel",
       "Body=metal_galv, Lid=office_dark, Left stream=label_blue, Middle stream=paint_yellow, Right stream=tractor_green",
       "White: enamel_white metal_dark label_blue basket_orange tractor_green; "
       "Wood: wood_light wood_dark label_blue paint_yellow label_red")
_paint("LunchTable_01", "Blue", "Frame=metal_galv, Tabletop=laminate, Stools=truck_blue, Edge=dark_brown, Casters=rubber",
       "Red: metal_galv laminate cloth_red dark_brown rubber; Green: metal_galv wood_light tractor_green dark_brown rubber")
_paint("LunchTable_02", "Blue", "Tabletop=laminate, Stools=truck_blue, Frame=metal_galv, Table edge=dark_brown, Underside=wood_grey",
       "Red: laminate fabric_red metal_galv dark_brown wood_grey; Green: paper fabric_green metal_dark office_dark wood_grey")
_paint("LunchTable_03", "Red", "Tabletop=laminate, Stools=fabric_red, Frame=metal_galv, Table edge=dark_brown",
       "Blue: laminate truck_blue metal_galv dark_brown; Yellow: paper paint_yellow metal_dark office_dark")
_paint("LunchTable_04", "Orange", "Tabletop=laminate, Benches=food_orange, Frame=metal_galv, Table edge=dark_brown, Bench edges=rust",
       "Wood: wood_light wood_dark metal_dark dark_brown bark; Teal: laminate trailer_teal metal_galv dark_brown truck_blue")
_paint("ServingCounter_01", "Teal",
       "Body panels=trailer_teal, Countertop and rails=metal_galv, Front insets=tile_blue, Shelves=office_grey, "
       "Toe kick=office_dark",
       "Red: barn_red metal_galv fabric_red office_grey office_dark; Wood: wood_dark metal_galv wood_light office_grey black")
_paint("ServingCounter_02", "Teal",
       "Body panels=trailer_teal, Countertop and rails=metal_galv, Front insets=tile_blue, Shelves=office_grey, "
       "Toe kick=office_dark",
       "Red: barn_red metal_galv fabric_red office_grey office_dark; Wood: wood_dark metal_galv wood_light office_grey black")
_paint("ServingCounter_03", "Teal",
       "Body panels=trailer_teal, Countertop and rails=metal_galv, Front insets=tile_blue, Shelves=office_grey, "
       "Toe kick=office_dark",
       "Red: barn_red metal_galv fabric_red office_grey office_dark; Wood: wood_dark metal_galv wood_light office_grey black")
_paint("ServingCounter_04", "Teal",
       "Body panels=trailer_teal, Countertop and rails=metal_galv, Front insets=tile_blue, Shelves=office_grey, "
       "Toe kick=office_dark",
       "Red: barn_red metal_galv fabric_red office_grey office_dark; Wood: wood_dark metal_galv wood_light office_grey black")
_paint("LunchTray_01", "Red", "Tray=fabric_red",
       "Blue: truck_blue; Green: fabric_green; Yellow: straw")
_paint("LunchTray_02", "Yellow", "Tray=straw, Milk band=label_blue, Apple=label_red, Peas=apple_green, Mash=dough",
       "Blue: truck_blue label_red apple_green plant_green dough; Gray: office_grey label_blue label_red apple_green dough")
_paint("LunchTray_03", "Red and yellow", "Trays=straw, Second trays=fabric_red",
       "Blue: tile_blue truck_blue; Green: straw fabric_green")
_paint("TrayRack_01", "Steel", "Frame=metal_galv, Trays=straw, Second trays=fabric_red, Casters=rubber",
       "Dark: metal_dark truck_blue fabric_green black; Gray: office_grey office_dark fabric_blue rubber")
_paint("TrayStand_01", "Classic",
       "Shelves and cutlery=metal_galv, Legs=metal_dark, Left trays=label_blue, Right trays=fabric_green, "
       "Cutlery bins=office_grey",
       "Warm: metal_galv metal_dark fabric_red straw office_grey; Wood: metal_galv wood_dark truck_blue fabric_red wood_light")
_paint("MilkCooler_01", "White",
       "Cabinet=enamel_white, Lids and trim=metal_galv, Stripe=fabric_blue, Side crates=barn_red, Middle crate=truck_blue",
       "Cream: enamel_cream metal_galv fabric_red fabric_green barn_red; "
       "Steel: office_grey metal_galv metal_dark black truck_blue")
_paint("MilkCrate_01", "Red", "Crate=barn_red",
       "Blue: truck_blue; Green: fabric_green; Black: black")
_paint("MilkCrate_02", "Blue", "Crate=truck_blue, Cartons=label_white, Carton bands=label_blue, Second bands=label_red",
       "Red: barn_red label_white label_blue fabric_green; Green: fabric_green label_white plant_green food_orange")
_paint("DishReturn_01", "Gray",
       "Shelves=office_grey, Bus tub=fabric_blue, Shelf rims=office_dark, First trays=fabric_red, Frame=metal_galv",
       "Black: office_dark fabric_brown black fabric_red metal_dark; "
       "Beige: enamel_cream rubber fabric_brown fabric_green metal_galv")
_paint("JuiceDispenser_01", "Classic",
       "Base=metal_galv, Lids and taps=black, Left juice=food_orange, Right juice=berry_red, Levers=label_red",
       "White: enamel_white office_dark lemon grape_purple label_blue; "
       "Dark: metal_dark black food_orange apple_green paint_yellow")
_paint("FoodWarmer_01", "Steel", "Cabinet=metal_galv, Lining=office_grey, Control top=metal_dark, Door handle=black, Casters=rubber",
       "White: enamel_white office_grey office_dark black rubber; Red: barn_red office_grey metal_dark black rubber")
_paint("FloorMixer_01", "Cream", "Motor housing=enamel_cream, Base and hook=metal_dark, Bowl and guard=metal_galv, Bowl dough=dough",
       "White: enamel_white office_dark metal_galv dough; Green: fabric_green black metal_galv dough")
_paint("SoupKettle_01", "Steel", "Kettle and stand=metal_galv, Feet and spokes=metal_dark, Soup=food_orange, Crank rim=black",
       "Red enamel: label_red metal_dark label_red black; Pea soup: office_grey office_dark apple_green rubber")
_paint("CanteenBin_01", "Green", "Bin=plant_green, Bands and handles=office_dark, Dolly=black",
       "Gray: fur_grey office_dark black; Blue: truck_blue metal_dark black; Yellow: paint_yellow metal_dark black")
_paint("MenuBoard_01", "Green", "Frame=wood_light, Background=roof_green, Cards=enamel_cream, Banner=paint_yellow",
       "Black: wood_dark black paper food_orange; Blue: metal_galv truck_blue paper paint_yellow")
_paint("CondimentStand_01", "Mustard", "Cabinet=fabric_mustard, Doors=wood_light, Countertop=laminate, Cutlery cups=tile_blue",
       "Teal: trailer_teal wood_light laminate office_grey; Red: barn_red enamel_cream paper tile_blue")
_paint("LadleRack_01", "Black grips", "Rail and utensils=metal_galv, Brackets=metal_dark, Grips=black",
       "Wood grips: metal_galv wood_dark wood_light; Red grips: metal_galv metal_dark barn_red")
_paint("LabBench_01", "Blue", "Cabinets=truck_blue, Worktop=black, Kickboards=metal_dark, Frame and tap=metal_galv, Sink rim=porcelain",
       "Oak: wood_light black metal_dark metal_galv porcelain; Teal: trailer_teal black metal_dark metal_galv porcelain")
_paint("LabBench_02", "Birch", "Cabinets=wood_light, Worktop=black, Inside=office_grey, Kickboard=metal_dark, Sockets=porcelain",
       "Blue: truck_blue black office_grey metal_dark porcelain; Burgundy: barn_red black office_grey metal_dark porcelain")
_paint("LabBench_03", "Steel", "Worktop=black, Legs=metal_galv, Sink=porcelain, Feet=rubber, Gas handles=paint_yellow",
       "Green legs: black tractor_green porcelain rubber paint_yellow; "
       "Gray top: metal_dark metal_galv porcelain rubber paint_yellow")
_paint("LabStool_01", "Green", "Frame=metal_galv, Seat=tractor_green, Seat mount=metal_dark, Feet=rubber",
       "Blue: metal_galv truck_blue metal_dark rubber; Oak: metal_galv wood_light metal_dark rubber")
_paint("LabStool_02", "Burgundy", "Frame=metal_galv, Seat and back=barn_red, Seat mount=metal_dark, Feet=rubber",
       "Blue: metal_galv truck_blue metal_dark rubber; Orange: metal_galv food_orange metal_dark rubber")
_paint("FumeCupboard_01", "Teal", "Hood=enamel_cream, Cabinet=trailer_teal, Baffle=office_grey, Lining=porcelain, Trim=metal_dark",
       "Blue: enamel_cream truck_blue office_grey porcelain metal_dark; "
       "White: paint_white office_grey office_grey porcelain metal_dark")
_paint("EyeWash_01", "Green", "Bowl and pipes=tractor_green, Back plate=metal_galv, Cross=porcelain, Caps and paddle=paint_yellow",
       "Yellow: paint_yellow metal_galv porcelain tractor_green; Blue: truck_blue metal_galv porcelain paint_yellow")
_paint("SafetyShower_01", "Yellow",
       "Pipes=paint_yellow, Head and bowl=tractor_green, Base=metal_dark, Valve=metal_galv",
       "Green: tractor_green paint_yellow metal_dark metal_galv; Steel: metal_galv tractor_green metal_dark metal_galv")
_paint("ChemCabinet_01", "Walnut", "Cabinet=wood_dark, Inside=office_grey, Shelves=wood_light, Plinth=metal_dark, Panes=clear_glass",
       "Gray: office_dark office_grey metal_galv metal_dark clear_glass; "
       "Green: tractor_green office_grey wood_light metal_dark clear_glass")
_paint("PeriodicTable_01", "Classic",
       "Sheet=paper, Middle block=truck_blue, Right block=tractor_green, Left block=cloth_red, Bottom rows=paint_yellow",
       "Bright: paper trailer_teal food_orange barn_red tile_blue; Night: navy tile_blue tile_green cloth_red paint_yellow")
_paint("BodyChart_01", "Classic", "Sheet=paper, Figure=skin, Rods=metal_galv, Intestine=terracotta, Lungs=fabric_pink",
       "Cream: cream skin wood_dark terracotta fabric_pink; Dark: navy skin metal_galv terracotta fabric_pink")
_paint("Beaker_01", "Standard",
       "Beaker walls=clear_glass, Large fill=label_blue, Middle fill=apple_green, Small fill=basket_orange, "
       "Graduations=paint_white",
       "Warm: clear_glass label_red paint_yellow basket_orange paint_white; "
       "Cool: clear_cyan tile_blue trailer_teal grape_purple paint_white; "
       "Water: clear_white water_blue tile_blue clear_water paint_white")
_paint("Beaker_02", "Standard", "Beaker walls=clear_glass, Liquid=label_red, Stirring rod=clear_cyan, Graduations=paint_white",
       "Blue: clear_glass label_blue clear_white paint_white; Green: clear_glass apple_green clear_violet paint_white; "
       "Yellow: clear_white paint_yellow clear_cyan black")
_paint("Flask_01", "Standard", "Flask walls=clear_glass, Liquid=paint_yellow, Graduations=paint_white",
       "Blue: clear_glass label_blue paint_white; Red: clear_glass label_red paint_white; "
       "Green: clear_glass apple_green paint_white; Brown: clear_brown leather_brown paint_white")
_paint("Flask_02", "Standard", "Flask walls=clear_glass, Liquid=grape_purple, Cork ring=crust",
       "Red: clear_glass label_red crust; Green: clear_glass apple_green wood_dark; Orange: clear_white basket_orange crust")
_paint("Flask_03", "Standard", "Flask walls=clear_glass, Liquid=tile_blue, Stopper=fabric_red, Fill mark=paint_white",
       "Green: clear_glass apple_green rubber paint_white; Red: clear_glass label_red label_blue paint_white; "
       "Amber: clear_brown paint_yellow fabric_red paint_white")
_paint("TestTubes_01", "Standard",
       "Tube walls=clear_glass, Rack frame=wood_dark, Top board=wood_light, Third fill=paint_yellow, Fifth fill=label_blue",
       "Painted: clear_glass paint_white tile_blue apple_green label_red; "
       "Metal: clear_glass metal_dark metal_galv basket_orange tile_green; "
       "Dark wood: clear_white dark_brown wood_dark paint_yellow label_blue")
_paint("Cylinder_01", "Standard", "Cylinder walls=clear_glass, Liquid=apple_green, Foot=label_blue, Graduations=paint_white",
       "Red: clear_glass label_red metal_dark paint_white; Blue: clear_glass tile_blue label_blue paint_white; "
       "Orange: clear_white basket_orange black paint_white")
_paint("BunsenBurner_01", "Standard", "Base=metal_dark, Hose=basket_orange, Barrel=metal_galv, Collar and nipple=gold, Air hole=black",
       "Black hose: metal_dark rubber metal_galv gold black; Red hose: metal_dark label_red metal_galv copper black; "
       "Blue base: label_blue basket_orange metal_galv gold black")
_paint("BunsenBurner_02", "Standard",
       "Base=metal_dark, Hose=basket_orange, Barrel=metal_galv, Outer flame=wing_blue, Flame tip=glow_amber",
       "Black hose: metal_dark rubber metal_galv wing_blue glow_amber; "
       "Red hose: metal_dark label_red metal_galv wing_blue glow_amber; "
       "Blue base: label_blue basket_orange metal_galv wing_blue glow_amber")
_paint("RetortStand_01", "Standard",
       "Flask walls=clear_glass, Foot and clamps=metal_dark, Rod and gauze=metal_galv, Liquid=label_blue, Hose=basket_orange",
       "Red fill: clear_glass metal_dark metal_galv label_red rubber; "
       "Green fill: clear_glass metal_dark metal_galv apple_green basket_orange; "
       "Painted stand: clear_glass label_blue metal_galv paint_yellow rubber")
_paint("Distillation_01", "Standard",
       "Glassware=clear_glass, Stands and clamps=metal_dark, Rods and gauze=metal_galv, Hoses=basket_orange, "
       "Boiling liquid=leather_brown",
       "Green fill: clear_glass metal_dark metal_galv rubber apple_green; "
       "Red fill: clear_glass metal_dark metal_galv label_red barn_red; "
       "Painted stands: clear_glass label_blue metal_galv basket_orange leather_brown")
_paint("Microscope_01", "Standard",
       "Foot and nosepiece=metal_dark, Stage and knobs=black, Arm=label_blue, Tube and clips=metal_galv, Objectives=gold",
       "Red: metal_dark black label_red metal_galv gold; Green: metal_dark black tractor_green metal_galv gold; "
       "Gray: office_dark black office_grey metal_galv gold; White: office_grey black paint_white metal_galv gold")
_paint("Balance_01", "Standard", "Base=office_grey, Beams and stand=metal_dark, Pan=metal_galv, Riders=gold, Feet=rubber",
       "Blue: label_blue metal_dark metal_galv gold rubber; Tan: tan dark_brown metal_galv gold rubber; "
       "Green: tractor_green metal_dark metal_galv paint_yellow rubber")
_paint("Balance_02", "Standard", "Base=wood_dark, Beam and pans=gold, Pan wires=metal_galv, Weight and pointer=metal_dark, Scale=paper",
       "Copper: wood_light copper metal_galv metal_dark paper; "
       "Steel: black metal_galv office_grey metal_dark paper")
_paint("Goggles_01", "Standard", "Frame=label_blue, Strap=black_b, Lenses=clear_glass, Vents=black",
       "Red: label_red black_b clear_glass black; Green: tractor_green black_b clear_glass black; "
       "Clear frame: office_grey navy clear_cyan metal_dark; Orange: basket_orange black_b clear_glass black")
_paint("SpecimenJars_01", "Standard", "Jars=clear_glass, Fluid=clear_water, Frog=pear_green, Snake=tan, Fish=basket_orange",
       "Amber jars: clear_brown clear_water apple_green cream label_red; "
       "Green fluid: clear_glass clear_green pear_green tan paint_yellow; "
       "Pale: clear_white clear_white pink horn_cream office_grey")
_paint("Magnet_01", "Standard", "Magnet=label_red, Poles and clips=metal_galv",
       "Blue: label_blue metal_galv; Green: tractor_green metal_galv; Black: black office_grey; "
       "Yellow: paint_yellow metal_galv")
_paint("PrismStand_01", "Standard", "Base=metal_dark, Lamp post=black, Prism=clear_glass, Card=paint_white, Column=metal_galv",
       "Wood: wood_dark black clear_glass paint_white gold; Blue: label_blue navy clear_glass paint_white metal_galv; "
       "Gray: office_grey office_dark clear_cyan paper metal_galv")
_paint("Pendulum_01", "Standard", "Base=wood_dark, Frame=metal_galv, Balls=office_grey, Threads=linen, Hooks=metal_dark",
       "Light wood: wood_light metal_galv office_grey linen metal_dark; "
       "Black: black metal_galv office_grey paint_white metal_dark; Brass: wood_dark gold office_grey linen metal_dark")
_paint("StaticGlobe_01", "Standard", "Dome and wand=metal_galv, Base=label_blue, Column=clear_white, Collars=metal_dark, Belt=fabric_red",
       "Red: metal_galv label_red clear_white metal_dark rubber; Black: metal_galv black clear_white metal_dark fabric_red; "
       "Green: metal_galv tractor_green clear_cyan metal_dark fabric_red")
_paint("DNA_01", "Standard",
       "Stand=metal_dark, First strand=paint_white, Second strand=tile_blue, First pairs=label_red, Second pairs=paint_yellow",
       "Bright: metal_dark basket_orange grape_purple label_red paint_yellow; "
       "Wood stand: wood_dark paint_white office_grey label_red paint_yellow; "
       "Teal: metal_dark paint_white trailer_teal basket_orange cream")
_paint("Molecule_01", "Standard",
       "Foot=wood_light, Sticks=office_grey, Small atoms=paint_white, Carbon atoms=black, Oxygen atom=label_red",
       "Dark foot: wood_dark office_grey paint_white black label_red; Pastel: wood_light linen cream navy pink; "
       "Plastic: metal_dark metal_galv paint_white office_dark basket_orange")
_paint("Atom_01", "Standard", "Orbits=gold, Foot=metal_dark, Neutrons=office_grey, Protons=label_red, Electrons=label_blue",
       "Steel orbits: metal_galv metal_dark office_grey label_red label_blue; "
       "Copper: copper wood_dark paint_white basket_orange apple_green; "
       "Bright: paint_white black paint_yellow grape_purple trailer_teal")
_paint("Volcano_01", "Standard", "Ground=grass, Mountain=fabric_brown, Lava=label_red, Board edge=wood_light, Trees=plant_green",
       "Gray rock: grass office_dark label_red wood_light plant_green; Autumn: hay dirt basket_orange wood_dark rust; "
       "Snowy: paint_white fabric_grey label_red wood_light pine")
_paint("FairBoard_01", "Standard", "Panels=label_blue, Card backing=tan, Sheets=paper, Title bands=paint_yellow, Center picture=tile_blue",
       "Red: label_red tan paper paint_yellow tile_blue; Green: tractor_green tan paper banana_yellow tile_green; "
       "Black: black office_grey paper basket_orange tile_blue; White: enamel_white tan paper label_red tile_blue")
_paint("Telescope_01", "Standard", "Legs=wood_light, Tube=paint_white, Dew shield=black, Mount=metal_dark, Fittings=metal_galv",
       "Red tube: wood_light label_red black metal_dark metal_galv; "
       "Blue tube: wood_dark label_blue black metal_dark metal_galv; "
       "Black tube: metal_galv black office_dark metal_dark office_grey")
_paint("PlantLight_01", "Standard", "Rack=metal_dark, Lamp hood=label_blue, Pots=terracotta, Tray=office_dark, Leaves=plant_green",
       "Green hood: metal_dark tractor_green terracotta office_dark plant_green; "
       "White hood: office_grey paint_white terracotta metal_dark plant_green; "
       "Red hood: metal_dark label_red enamel_cream office_dark plant_green")
_paint("Skull_01", "Standard", "Skull=horn_cream, Base=wood_dark, Sockets=shadow, Teeth=egg_white, Peg=gold",
       "Old bone: tan dark_brown shadow cream gold; Cast: paint_white black shadow paper metal_galv; "
       "Light base: horn_cream wood_light shadow egg_white gold")
_paint("Skeleton_01", "Ivory", "Bones=horn_cream, Stand post=metal_galv, Base=metal_dark, Cartilage=tan, Casters=rubber",
       "Old: cream metal_dark black tan rubber; White: paint_white metal_galv metal_dark horn_cream rubber")
_paint("Torso_01", "Classic", "Body=skin, Cut faces=terracotta, Base=dark_brown, Lungs=fabric_pink, Intestine and brain=pink",
       "Dark base: skin terracotta black fabric_pink pink; Deep tone: skin_deep terracotta dark_brown fabric_pink pink")
_paint("SolarSystem_01", "Brass", "Arms and drum=gold, Base=wood_dark, Gears=copper, Sun=paint_yellow, Moons=office_grey",
       "Steel: metal_galv black metal_dark paint_yellow office_grey; Oak: gold wood_light copper paint_yellow office_grey")
_paint("SolarSystem_02", "Wood bar", "Sun=paint_yellow, Bar=wood_light, Saturn ring=horn_cream, Jupiter bands=tan, Strings=paper",
       "Dark bar: paint_yellow wood_dark horn_cream tan paper; Steel bar: paint_yellow metal_galv horn_cream tan paper")
_paint("HamsterCage_01", "Blue", "Tray=truck_blue, Bars=metal_galv, Wheel and door=food_orange, Hut roof=barn_red, Hut=wood_light",
       "Teal: trailer_teal metal_galv paint_yellow barn_red wood_light; "
       "Red: cloth_red metal_galv paint_yellow wood_dark wood_light")
_paint("HamsterCage_02", "Green",
       "Tray and lid=tractor_green, Walls=clear_glass, Wheel and tube=food_orange, Hut roof=barn_red, Hut=wood_light",
       "Blue: truck_blue clear_glass paint_yellow barn_red wood_light; "
       "Teal: trailer_teal clear_glass food_orange wood_dark wood_light")
_paint("ClassTank_01", "Black", "Rim and hood=black, Panes=clear_glass, Gravel=tan, Water=clear_water, Plants=plant_green",
       "White: paint_white clear_glass tan clear_water plant_green; "
       "Silver: metal_galv clear_glass horn_cream clear_water leaf_dark")
_paint("Easel_01", "Beech", "Frame=wood_light, Ledge and pegs=wood_dark, Canvas=paper, Sky=water_blue, Fields=food_orange",
       "Walnut: wood_dark dark_brown paper water_blue golden; Black: metal_dark black paper water_blue food_orange; "
       "Pine: tan brown_coat linen tile_blue straw")
_paint("Easel_02", "Red", "Legs and trays=tan, Boards=label_red, Sheets=paper, Clips and hinge=metal_dark",
       "Blue: tan label_blue paper metal_dark; Green: wood_light tractor_green paper metal_dark; "
       "Yellow: wood_light paint_yellow paper metal_dark")
_paint("ArtTable_01", "Maple", "Tabletop and shelf=wood_light, Frame=wood_dark, Hinges=metal_dark",
       "White: paint_white office_grey metal_dark; Old: wood_grey dead_wood rust_dark; Green: laminate pine metal_dark")
_paint("PaintBox_01", "Blue", "Box=black, Lid cover=label_blue, Lid lining=paint_white, Hinge=metal_galv",
       "Red: label_red label_red paint_white metal_galv; Green: metal_dark tractor_green paint_white metal_galv")
_paint("PaintBottles_01", "Bright",
       "Labels=paint_white, Caps=metal_dark, First bottle=label_red, Second bottle=paint_yellow, Third bottle=label_blue",
       "Earth: paper dark_brown rust golden denim; Pastel: paint_white office_grey pink lamp_shade egg_blue")
_paint("Palette_01", "Wood", "Board=wood_light, Brush handle=label_blue, Brush tip=label_red",
       "Dark wood: wood_dark label_red label_blue; White: paint_white black tractor_green")
_paint("BrushJar_01", "Clear",
       "Jar=clear_glass, Water=clear_water, First handle=label_red, Second handle=label_blue, Third handle=paint_yellow",
       "Murky: clear_glass clear_brown label_red label_blue paint_yellow; "
       "Green: clear_green clear_water wood_light wood_dark black")
_paint("PotteryWheel_01", "Blue", "Splash pan=metal_galv, Motor housing=label_blue, Legs=metal_dark, Pot=terracotta, Cord=black",
       "Green: office_grey tractor_green metal_dark fabric_brown black; Red: metal_galv label_red metal_dark stucco black")
_paint("Kiln_01", "Steel", "Jacket=metal_galv, Bands and stand=metal_dark, Firebrick=horn_cream, Brick courses=tan, Handle=black",
       "Blue: label_blue metal_dark horn_cream tan black; Old: grey_cat rust_dark stucco brick black")
_paint("DryingRack_01", "Steel", "Wires=metal_galv, Uprights=metal_dark, Sheets=paper",
       "Blue: metal_galv label_blue paper; Black: metal_dark black linen")
_paint("PlasterBust_01", "Plaster", "Bust=paint_white",
       "Terracotta: terracotta; Bronze: brown_coat; Marble: porcelain")
_paint("PaperCutter_01", "Wood", "Board=wood_light, Back fence=wood_dark, Blade arm=metal_dark, Cutting edge=metal_galv, Handle=label_red",
       "Gray: office_grey office_dark metal_dark metal_galv black; Green: tile_green pine metal_dark metal_galv black")
_paint("PaperRack_01", "Bright",
       "Stand=wood_dark, Bottom roll=label_blue, Second roll=label_red, Middle roll=tractor_green, Fourth roll=paint_yellow",
       "Pastel: wood_light egg_blue pink tile_green lamp_shade; Fall: wood_dark brown_coat rust golden straw")
_paint("ClayPots_01", "Glazed", "Tall pot=terracotta, Bowl=tile_blue, Jar=tile_green, Vase=fabric_brown, Small pot=pink",
       "Unfired: fur_grey concrete stucco grey_cat wood_grey; "
       "Bright: label_red label_blue apple_green alien_violet paint_yellow")
_paint("KidsArt_01", "Classroom", "Plain sheets=paper, Pegs=wood_light, Second sheet=egg_blue, Cord=metal_dark, End pins=label_red",
       "Craft: linen tan pink brown_coat label_blue; Bright: paint_white paint_yellow tile_green black tractor_green")
_paint("Mannequin_01", "Beech", "Body=wood_light, Joints=tan, Base=wood_dark, Rod=metal_dark",
       "Walnut: wood_dark dark_brown black metal_galv; White: paint_white office_grey metal_dark metal_galv")
_paint("Loom_01", "Wood", "Frame=wood_light, Beams and feet=wood_dark, Warp=linen, Cloth=cream, Shuttle=tan",
       "Dark: wood_dark dark_brown linen linen wood_light; Painted: tile_blue label_blue paint_white paper tan")
_paint("Piano_01", "Walnut", "Case=wood_dark, Front panels=dark_brown, Long keys=cream, Short keys=black, Pedals=gold",
       "Black: black metal_dark cream shadow gold; White: paint_white enamel_cream cream black gold; "
       "Oak: wood_light wood_grey cream black gold")
_paint("PianoStool_01", "Burgundy", "Cushion=barn_red, Stool frame=wood_dark, Screw=metal_galv, Feet=gold",
       "Green: tractor_green dark_brown metal_galv gold; Blue: truck_blue wood_dark metal_galv gold; "
       "Black: black wood_light metal_galv copper")
_paint("PianoBench_01", "Black", "Cushion=black, Bench frame=wood_dark, Lining=wood_light, Book=truck_blue, Hinges=gold",
       "Red: barn_red dark_brown wood_light tractor_green gold; Green: tractor_green wood_dark tan barn_red gold")
_paint("MusicStand_01", "Black", "Desk=metal_dark, Pole=metal_galv, Pages=paper, Notes=shadow",
       "Red: barn_red metal_galv paper shadow; Blue: truck_blue metal_galv paint_white shadow")
_paint("MusicStand_02", "Black", "Desk=black, Base=metal_dark, Pole=metal_galv, Pages=paper, Notes=shadow",
       "Burgundy: barn_red black metal_galv paper shadow; Teal: trailer_teal metal_dark metal_galv paint_white shadow")
_paint("DrumKit_01", "Red", "Shells=cloth_red, Heads=linen, Rims=metal_galv, Cymbals=gold, Stands=metal_dark",
       "Blue: truck_blue paint_white metal_galv gold metal_dark; Black: black linen metal_galv copper metal_dark; "
       "Green: tractor_green paint_white metal_galv gold black")
_paint("Timpani_01", "Copper", "Bowl=copper, Head=linen, Rim=metal_galv, Frame=metal_dark, Pedal pad=rubber",
       "Silver: enamel_white linen metal_galv metal_dark rubber; Blue: truck_blue paint_white gold metal_dark rubber")
_paint("Xylophone_01", "Rosewood", "Low bars=leather_brown, High bars=barn_red, Resonators=metal_galv, Frame=wood_dark, Legs=metal_dark",
       "Maple: wood_light golden metal_galv dark_brown metal_dark; Gold: golden leather_brown gold black metal_dark")
_paint("Triangle_01", "Steel", "Triangle=metal_galv, Cord=cloth_red, Grip=black",
       "Brass: gold truck_blue black; Copper: copper tractor_green black")
_paint("Tambourine_01", "Natural", "Hoop=wood_light, Head=linen, Jingles=gold, Pins=metal_dark",
       "Red: cloth_red linen metal_galv metal_dark; Blue: truck_blue paint_white gold metal_dark; "
       "Dark: wood_dark tan copper black")
_paint("Violin_01", "Amber", "Plates=golden, Sides=leather_brown, Fingerboard=black, Bow stick=barn_red, Strings=metal_galv",
       "Red: barn_red wood_dark black dark_brown metal_galv; Pale: wood_light golden black wood_dark metal_galv")
_paint("Cello_01", "Brown", "Plates=leather_brown, Fingerboard=black, Bridge=wood_light, Strings=metal_galv, Stand=metal_dark",
       "Amber: golden black wood_light metal_galv metal_dark; Dark: wood_dark black tan metal_galv metal_dark")
_paint("Guitar_01", "Natural", "Top=wood_light, Body=wood_dark, Fingerboard=black, Strings=metal_galv, Stand=metal_dark",
       "Sunburst: golden leather_brown black metal_galv metal_dark; Red: cloth_red barn_red black metal_galv metal_dark; "
       "Blue: tile_blue navy black metal_galv metal_dark")
_paint("Trumpet_01", "Brass", "Horn tubing=gold, Valves=metal_galv, Buttons=cream, Stand=metal_dark, Cone=black",
       "Silver: enamel_white metal_galv cream metal_dark black; Copper: copper metal_galv cream metal_dark black")
_paint("Trombone_01", "Brass", "Horn tubing=gold, Slide=metal_galv, Stand=metal_dark, Cone=black",
       "Silver: enamel_white metal_galv metal_dark black; Copper: copper metal_galv metal_dark black")
_paint("Tuba_01", "Brass", "Horn tubing=gold, Valve caps=metal_galv, Buttons=cream, Cradle=metal_dark, Pads=rubber",
       "Silver: enamel_white metal_galv cream metal_dark rubber; Copper: copper metal_galv cream metal_dark rubber")
_paint("Recorder_01", "Burgundy", "Body=barn_red, Joints=cream, Holes=black",
       "Wood: leather_brown cream black; Blue: truck_blue paint_white black; Green: tractor_green cream black")
_paint("InstrumentCase_01", "Navy", "Shell=navy, Lining=cloth_red, Violin=golden, Handle=leather_brown, Latches=gold",
       "Brown: dark_brown barn_red golden black gold; Green lined: navy tractor_green golden leather_brown metal_galv")
_paint("ChoirRiser_01", "Blue", "Carpet=truck_blue, Edges=metal_galv, Step stripe=paint_white, Legs=metal_dark",
       "Red: barn_red metal_galv paint_white metal_dark; Gray: fabric_grey metal_galv paint_yellow metal_dark; "
       "Green: tractor_green metal_galv paint_white black")
_paint("Metronome_01", "Walnut", "Case=wood_dark, Base=dark_brown, Scale=cream, Weight=gold, Arm=metal_galv",
       "Black: black metal_dark paint_white gold metal_galv; Red: cloth_red barn_red cream gold metal_galv")
_paint("ConductorStand_01", "Burgundy", "Carpet=barn_red, Podium=dark_brown, Desk=wood_dark, Rail=metal_dark, Trim=gold",
       "Blue: truck_blue wood_dark dark_brown metal_dark gold; Green: tractor_green wood_light leather_brown black gold")
_paint("Bleachers_01", "Gray deck", "Footboards=wood_grey, Seats=wood_light, Frame=metal_galv, Under frame=metal_dark, Wheels=rubber",
       "Red seats: wood_grey cloth_red metal_galv metal_dark rubber; "
       "Blue seats: wood_grey truck_blue metal_galv metal_dark rubber")
_paint("Bleachers_02", "Gray deck", "Footboards=wood_grey, Seats=wood_light, Frame=metal_galv, Under frame=metal_dark, Wheels=rubber",
       "Red seats: wood_grey cloth_red metal_galv metal_dark rubber; "
       "Blue seats: wood_grey truck_blue metal_galv metal_dark rubber")
_paint("Bleachers_03", "Standard", "Seats=metal_galv, Footboards=office_grey, Frame=truck_blue, Caps and wheels=rubber, Hubs=office_dark",
       "Red: metal_galv office_grey cloth_red rubber office_dark; "
       "Green: metal_galv office_grey tractor_green rubber office_dark; "
       "Wood: wood_light wood_dark metal_dark rubber office_dark")
_paint("ClimbingRope_01", "Standard", "Rope=hay, Twist=straw, Whipping=cloth_red, Leather end=leather_brown, Clamp=metal_dark",
       "Blue rope: truck_blue denim paint_white dark_brown metal_dark; White: paint_white linen truck_blue leather_brown metal_dark; "
       "Tan: tan fabric_brown black leather_brown metal_dark")
_paint("ClimbingRope_02", "Standard", "Rope=hay, Twist=straw, Whipping=cloth_red, Leather end=leather_brown, Clamp=metal_dark",
       "Blue rope: truck_blue denim paint_white dark_brown metal_dark; White: paint_white linen truck_blue leather_brown metal_dark; "
       "Tan: tan fabric_brown black leather_brown metal_dark")
_paint("CargoNet_01", "Standard", "Ropes=hay, Knots=straw, Beam=wood_light, Collars=cloth_red, Fittings=metal_dark",
       "Blue: truck_blue navy wood_light paint_yellow metal_dark; White: paint_white linen wood_dark truck_blue metal_dark; "
       "Black: black rubber wood_light cloth_red metal_dark")
_paint("WallBars_01", "Standard", "Uprights=wood_light, Rungs=tan, Brackets=metal_dark, Feet=rubber, Screws=metal_galv",
       "Walnut: wood_dark tan metal_dark rubber metal_galv; Blue: truck_blue wood_light metal_dark rubber metal_galv; "
       "Red: cloth_red wood_light black rubber metal_galv")
_paint("WallBars_02", "Standard", "Uprights=wood_light, Rungs=tan, Brackets=metal_dark, Feet=rubber, Screws=metal_galv",
       "Walnut: wood_dark tan metal_dark rubber metal_galv; Blue: truck_blue wood_light metal_dark rubber metal_galv; "
       "Red: cloth_red wood_light black rubber metal_galv")
_paint("Scoreboard_01", "Standard", "Case=truck_blue, Face=black, Cage=metal_galv, Home digits=glow_red, Guest digits=glow_amber",
       "Red: cloth_red black metal_galv glow_red glow_amber; Green: tractor_green black metal_galv glow_amber glow_green; "
       "Gray: office_dark black metal_galv glow_red glow_cyan")
_paint("Scoreboard_02", "Standard", "Left cards=cloth_red, Right cards=truck_blue, Base=wood_dark, Rings=metal_galv, Digits=label_white",
       "Green: tractor_green food_orange wood_dark metal_galv label_white; "
       "Black: black cloth_red wood_light metal_galv label_white; Teal: trailer_teal barn_red black metal_galv label_white")
_paint("WallHoop_01", "Standard", "Arms=truck_blue, Board frame=office_grey, Padding=navy, Rim=basket_orange, Net=label_white",
       "Red: cloth_red office_grey barn_red basket_orange label_white; Black: black metal_galv black basket_orange label_white; "
       "Green: tractor_green office_grey leaf_dark basket_orange label_white")
_paint("PommelHorse_01", "Standard", "Body=tan, Legs=truck_blue, Fittings=metal_galv, Grips=wood_light, Bands=leather_brown",
       "Brown: leather_brown metal_dark metal_galv wood_light dark_brown; "
       "Red: tan cloth_red metal_galv wood_dark leather_brown; Black: fabric_brown black metal_galv wood_light dark_brown")
_paint("VaultBox_01", "Standard", "Sections=wood_light, Top pad=tan, Lips=wood_dark, Seam=leather_brown",
       "Walnut: wood_dark tan black leather_brown; Red top: wood_light cloth_red wood_dark barn_red; "
       "Blue top: wood_light truck_blue wood_dark navy")
_paint("Springboard_01", "Standard", "Board=wood_light, Carpet=truck_blue, Base=wood_dark, Springs=metal_galv, Stripe=paint_white",
       "Red: wood_light cloth_red wood_dark metal_galv paint_white; "
       "Green: wood_light tractor_green wood_dark metal_galv paint_yellow; Black: wood_dark black black metal_galv paint_white")
_paint("BalanceBeam_01", "Standard", "Beam sides=fabric_brown, Beam top=tan, Legs=truck_blue, Uprights=metal_galv, Caps=metal_dark",
       "Red legs: fabric_brown tan cloth_red metal_galv metal_dark; Black: dark_brown tan black metal_galv black; "
       "Blue top: navy truck_blue office_grey metal_galv metal_dark")
_paint("BalanceBeam_02", "Standard", "Beam sides=wood_dark, Beam top=tan, Blocks=truck_blue, Soles=rubber, Caps=metal_dark",
       "Red: wood_dark tan cloth_red rubber metal_dark; Green: wood_dark tan tractor_green rubber metal_dark; "
       "Yellow: navy truck_blue paint_yellow rubber metal_dark")
_paint("ParallelBars_01", "Standard", "Rails=wood_light, Base=truck_blue, Uprights=metal_galv, Collars=metal_dark, Pads=rubber",
       "Red: wood_light cloth_red metal_galv metal_dark rubber; Black: wood_light black metal_galv metal_dark rubber; "
       "Green: wood_dark tractor_green metal_galv metal_dark rubber")
_paint("Trampoline_01", "Standard", "Bed=black, End pads=truck_blue, Side pads=cloth_red, Frame=metal_galv, Feet=rubber",
       "All blue: black truck_blue navy metal_galv rubber; All red: black cloth_red barn_red metal_galv rubber; "
       "Bright: navy tractor_green paint_yellow metal_galv rubber")
_paint("PullUpBar_01", "Standard", "Arms=truck_blue, Plates=metal_dark, Bar=metal_galv, Grips=rubber",
       "Red: cloth_red metal_dark metal_galv rubber; Black: black office_dark metal_galv rubber; "
       "Yellow: paint_yellow metal_dark metal_galv rubber")
_paint("Hurdle_01", "Standard", "Board=paint_white, Stripes=cloth_red, Base=metal_dark, Uprights=metal_galv, Collars=paint_yellow",
       "Blue: paint_white truck_blue metal_dark metal_galv paint_yellow; "
       "Yellow: paint_yellow black metal_dark metal_galv cloth_red; "
       "Green: paint_white tractor_green black metal_galv food_orange")
_paint("GymMat_01", "Standard", "Panels=truck_blue, Folds=navy, Hook strips=black",
       "Red: cloth_red barn_red black; Green: tractor_green leaf_dark black; Yellow: paint_yellow food_orange black")
_paint("GymMat_02", "Standard", "Panels=cloth_red, Folds=barn_red, Hook strips=black",
       "Blue: truck_blue navy black; Green: tractor_green leaf_dark black; Yellow: paint_yellow food_orange black")
_paint("GymMat_03", "Standard", "Cover=tractor_green, Base=fabric_grey, Bands=paint_yellow, Handles=black",
       "Blue: truck_blue fabric_grey paint_white black; Red: cloth_red fabric_grey paint_yellow black; "
       "Teal: trailer_teal office_dark navy black")
_paint("GymMat_04", "Standard", "Padding=truck_blue, Backing=wood_light, Seams=navy, Screws=metal_galv",
       "Red: cloth_red wood_light barn_red metal_galv; Green: tractor_green wood_light leaf_dark metal_galv; "
       "Gold: paint_yellow wood_dark food_orange metal_galv")
_paint("GymMat_05", "Standard", "Outside=paint_yellow, Inside=cloth_red, Straps=black, Buckles=metal_galv",
       "Blue: truck_blue cloth_red black metal_galv; Green: tractor_green paint_yellow black metal_galv; "
       "Gray: office_dark truck_blue black metal_galv")
_paint("BallCart_01", "Standard", "Frame=truck_blue, Rails=metal_galv, Wheels=rubber, Basketballs=basket_orange, Volleyballs=paint_yellow",
       "Red: cloth_red metal_galv rubber basket_orange paint_yellow; "
       "Black: black office_grey rubber basket_orange paint_yellow; "
       "Green: tractor_green metal_galv rubber basket_orange paint_yellow")
_paint("BallCart_02", "Standard", "Frame=truck_blue, Lid=cloth_red, Bars=metal_galv, Tray=office_dark, Wheels=rubber",
       "Green: tractor_green paint_yellow metal_galv office_dark rubber; Black: black cloth_red office_grey office_dark rubber; "
       "Teal: trailer_teal food_orange metal_galv metal_dark rubber")
_paint("BallRack_01", "Standard",
       "Balls=basket_orange, Rails=metal_galv, Plates=metal_dark, Arms=truck_blue, Seams=black",
       "Red: basket_orange metal_galv metal_dark cloth_red black; Black: basket_orange metal_galv office_dark black black; "
       "Gold: leather_brown metal_galv metal_dark paint_yellow black")
_paint("Hoops_01", "Standard", "Back hoops=cloth_red, Middle hoops=truck_blue, Front hoops=paint_yellow, Rail=wood_light, Pegs=metal_dark",
       "Cool: tractor_green trailer_teal truck_blue wood_light metal_dark; "
       "Warm: cloth_red food_orange paint_yellow wood_dark metal_dark; "
       "Party: pink alien_violet tractor_green wood_light metal_galv")
_paint("JumpRopes_01", "Standard", "Ropes=cloth_red, Other ropes=truck_blue, Handles=black, Rail=wood_light, Pegs=metal_dark",
       "Green: tractor_green paint_yellow black wood_light metal_dark; "
       "Bright: food_orange alien_violet navy wood_light metal_dark; Plain: hay straw wood_dark wood_light metal_dark")
_paint("Bibs_01", "Standard", "Outer bibs=cloth_red, Second bib=paint_yellow, Third bib=tractor_green, Rail=wood_light, Pegs=metal_dark",
       "Cool: truck_blue trailer_teal alien_violet wood_light metal_dark; "
       "Bright: food_orange hi_vis pink wood_light metal_dark; Dark: navy barn_red leaf_dark wood_dark metal_galv")
_paint("Whistle_01", "Standard", "Whistle=metal_galv, Lanyard=cloth_red, Mouthpiece=black, Ring=metal_dark",
       "Black: metal_dark truck_blue black metal_galv; Gold: gold navy black metal_dark; "
       "Bright: paint_yellow tractor_green black metal_dark")
_paint("Cones_01", "Standard",
       "Outer cones=food_orange, Second cone=paint_yellow, Middle cone=tractor_green, Fourth cone=truck_blue, "
       "Bands=label_white",
       "Orange: food_orange food_orange food_orange food_orange label_white; "
       "Reds: cloth_red paint_yellow cloth_red paint_yellow label_white; "
       "Cool: truck_blue trailer_teal tractor_green alien_violet label_white")
_paint("ScooterBoard_01", "Standard", "Board=cloth_red, Caster plates=metal_dark, Wheels=rubber, Hubs=metal_galv",
       "Blue: truck_blue metal_dark rubber metal_galv; Yellow: paint_yellow metal_dark rubber metal_galv; "
       "Green: tractor_green metal_dark rubber metal_galv")
_paint("MedicineBall_01", "Standard", "Cover=leather_brown, Seams=dark_brown, Weight band=cloth_red",
       "Black: black rubber paint_yellow; Tan: tan leather_brown truck_blue; Green: tractor_green leaf_dark paint_white")
_paint("Dodgeballs_01", "Standard",
       "Balls=cloth_red, Second balls=truck_blue, Third balls=tractor_green, Net=paint_white, Drawstring=black",
       "Bright: food_orange alien_violet paint_yellow paint_white black; Red: cloth_red barn_red cloth_red fabric_grey black; "
       "Neon: hi_vis pink trailer_teal paint_white navy")
