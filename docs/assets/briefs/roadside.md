# Roadside: diner, gas station, trucks and highway signs

A stop on a two-lane highway that a map can be made of: a forecourt with pumps under a canopy, the shop's outdoor machines, a garage bay, a diner's room, counter and kitchen, trucks with trailers that couple, and the signs along the road. United States, 1950s to today: most families have an old (chrome, rounded, enamel) and a current shape. Ids start `RS_`; generators `art/scripts/road_*.py` with shared shapes in `road_lib.py`; catalog rows, build groups and paints in `tools/catalog_road.py`.

No brands, logos or product names anywhere. Lettering is limited to figures (prices, route and mile numbers) and plain public words that already stand on real signs (EXIT, STOP). Everything else is a pictogram, a color band or gray lines standing for text.

## Sizes looked up (December 2026) and assumed
Looked up:
- 53 ft trailers: 13 ft 6 in high (4.11 m), 8 ft 6 in wide (2.59), inside 101 x 110 in (2.57 x 2.79), kingpin 36 in (0.91) behind the front, fifth wheel 47-48 in (1.19-1.22) off the ground (Penske, Utility Trailer).
- 1950s pumps: 59-60 in (1.5 m) without the globe, 73-80 in (1.85-2.0) with it, 22-32 in wide, 16-23 in deep; the globe is about 16 in (0.42) (auction descriptions of restored pumps, reproduction makers).
- booths: single 24 in (0.61) deep, 48 in (1.22) long, seat 18 in (0.46), back 36, 42 or 48 in (0.91-1.22), table 30 in (0.76), 16-18 in from seat back to table edge (restaurant furniture makers).
- outdoor ice chests: 73 x 30-36 in, 76-79 in high (1.85 x 0.80 x 1.95); single door 30 in wide (makers' listings).
- billboards: bulletin 14 x 48 ft (4.27 x 14.6), poster about 10.5 x 22.75 ft (3.2 x 6.9), junior about 6 x 12 ft (1.8 x 3.6) (outdoor advertising association and agencies).

Not found, from general knowledge: modern dispenser about 0.95-1.2 wide x 0.55 deep x 2.2 high; phone booth 0.9 square x 2.3 (ours is 2.5 with 2.38 inside, because the game's tallest person is 2.3 m); three-spindle mixer 0.30 x 0.22 x 0.50; propane cage 0.9-1.5 wide x 0.8 deep x 1.8; conventional sleeper tractor about 7.5-8 m long; counter 0.92 high with stools of 0.62-0.66 (searched, not found); route markers 24-36 in; mile markers 10 in wide on a 4 ft post.

Low-poly direction: general habits of the style, no single model followed; paid previews were not opened. Rounded chrome edges as one or two broad bevels, thick rims and handles, big flat blocks of color with one contrasting band, tires and nozzles a little fat so they read at 10 m.

## Already on the site, not built again
`GB_Diner_01` (the building), `GI_VendingMachine_01`, `GC_NewsBox_01`, `GH_BarStool_01`, `GH_Counter_Bar_01`, `GH_CoffeeMachine_01` (home drip), `GH_Jukebox_01`, `GD_NeonSign_01` (OPEN), `GR_GuardRail_01`, `GR_Bollard_01`, `GR_Sign_*`, `GC_PropaneTank_01`, `GR_StreetLamp_*`, `FD_Ketchup_01`, `FD_Mustard_01`, `GH_Mug_01`, `GH_Plates_01`, `FD_Pie_01`, `GI_Dumpster_01`. Where one of these kinds is below, it is another shape.

## Rules for the whole theme
- Faces -Y (the side a customer uses), stands on z = 0, origin at the middle of its base. Wall pieces: origin at the mount's middle, back at y = 0, everything towards -Y. Tabletop pieces stand on z = 0.
- **It works.** A door, lid, drawer, flap, handle or cover is a `hinge` or `slide` part on a visible knuckle, pin or runner, and shows something real behind it. Vessels, cases, machines and cabinets are hollow. Hoses and cords run from a fitting to a fitting.
- **A hose that hangs from a moving nozzle moves with it**: nozzle, hose and swivel are one part, turning at the swivel on the pump, so nothing tears.
- See-through glass (`clear_*`) only where something is behind it. Screens are `screen`.
- Every color a person would choose has a palette swatch of its own on that model, so that a preset changes it alone.
- Seats: cushion top 0.45-0.48, a hip slot 7-9 cm above. A counter stool is 0.62-0.66 at a 0.92 counter with a 0.28 overhang. Knees: at least 0.62 clear under a table or counter.
- Inside: standing height 2.38 where a person goes in; door openings at least 0.70 x 2.36, except the truck cab's.
- Triangles: tabletop simple 900, tabletop machine 2,200; furniture 1,600 (sets and corner pieces 3,000); machines and pumps 3,500; phone booths 3,500; signs 1,500 (billboards, gantry and big roadside signs 3,000); canopies 3,000; trailers 5,500; trucks 10,000. `tests/test_roadside.py` holds each model to what it measured plus about 5 %. A truck has ten wheels, a sleeper and an engine; a car's limit is 6,000.

## Members (w x d x h, m; parts that move in *italics*)

### A. Fuel and forecourt (`road_fuel.py`)
| Id | What | Size | Recognized by; moving parts |
|---|---|---|---|
| RS_FuelPump_01 | modern dispenser, two sides | 1.05 x 0.55 x 2.2 | tall cabinet on a base, lit header, screen, keypad, card slot, three colored grade buttons, price figures, hoses from a high spreader; *NozzleFront, NozzleBack*, *PanelFront* (paper and card door) |
| RS_FuelPump_02 | modern slim, one side | 0.62 x 0.45 x 1.75 | one hose at the side, canted face; *Nozzle* |
| RS_FuelPump_03 | 1950s round-shouldered | 0.65 x 0.45 x 1.95 | rounded enamel case, chrome trim, dial face with figures, white glass globe, hose at the side; *Nozzle*, *Door* (lower front, meter and motor behind), *Crank* |
| RS_FuelPump_04 | 1920s visible | 0.55 dia. base x 2.9 | slim column, glass cylinder of amber fuel with gallon marks, globe, long hand lever; *Lever*, *Nozzle* |
| RS_FuelPump_05 | truck diesel, high flow | 0.9 x 0.55 x 1.9 | plain steel, green nozzle, fat hose, one big display; *Nozzle*, *Door* |
| RS_FuelPump_06 | 1950s, abandoned | as 03 | its own shape: door hanging open and bent, globe gone (bare ring), dented case, no hose |
| RS_PumpIsland_01 | island curb with two hoop guards | 4.2 x 1.2 x 0.9 | rounded concrete ends, yellow edge, steel hoops at both ends |
| RS_FuelCanopy_01 | modern canopy, four columns | 9 x 7 x 5.4 | deep flat fascia with a color band, light panels underneath, downpipes; clear height 4.6, over a truck |
| RS_FuelCanopy_02 | 1950s canopy, two slanted columns | 6.5 x 5 x 4.6 | butterfly wing roof tapering to thin edges, round lamps under it |
| RS_AirPump_01 | modern air and water | 0.45 x 0.4 x 1.5 | coin box, gauge, two coiled hoses (black and blue) on hooks; *Door* |
| RS_AirPump_02 | 1950s air tower | 0.4 x 0.35 x 1.5 | rounded enamel pillar, big clock dial, crank, hose hook; *Crank* |
| RS_CarVacuum_01 | coin vacuum | 0.6 x 0.6 x 1.6 | steel drum with a domed cap, fat ribbed hose on a hanger; *Lid* |
| RS_SqueegeeStand_01 | window-wash bucket and towels | 0.35 x 0.35 x 1.2 | post, bucket of blue water, *Squeegee* (lifts), towel box |
| RS_TankLids_01 | tank filler covers in a slab | 1.8 x 1.2 x 0.05 | round covers with colored rings; *Lid* on a hinge over a filler pipe in a pit |
| RS_TankVents_01 | vent pipes on a rack | 0.9 x 0.2 x 3.6 | three pipes with caps, clamped to a post frame |
| RS_AttendantBooth_01 | cashier's booth | 2.2 x 2.0 x 2.75 | windows all round, pay tray, counter and stool inside, *Door*, *Tray* |

### B. Shopfront machines (`road_shop.py`)
| Id | What | Size | Recognized by; moving parts |
|---|---|---|---|
| RS_IceChest_01 | ice merchandiser, two doors | 1.85 x 0.8 x 1.95 | white case, blue band of icicles, bags of ice inside; *DoorLeft, DoorRight* |
| RS_IceChest_02 | slant-front, one door | 0.95 x 0.85 x 1.8 | sloped front, *Door* |
| RS_PropaneCage_01 | exchange cage | 1.5 x 0.8 x 1.8 | steel bar cage, two shelves, white bottles inside; *DoorLeft, DoorRight*, lock hasp |
| RS_PropaneCage_02 | small cage | 0.8 x 0.8 x 1.75 | one bay, some bottles gone, *Door* |
| RS_SodaChest_01 | 1950s chest cooler | 0.95 x 0.6 x 1.0 | rounded lidded tub on legs, bottles standing in ice water, opener and cap catcher; *LidLeft, LidRight* |
| RS_SodaMachine_01 | 1950s upright, bottle door | 0.7 x 0.65 x 1.65 | rounded shoulders, narrow glass door with bottle ends in a column, coin slot; *Door*, *BottleDoor* |
| RS_SnackMachine_01 | snack vending, spirals | 1.0 x 0.85 x 1.83 | glass front, wire spirals with bags and bars in rows; *Door*, *Flap* |
| RS_CoffeeVendor_01 | hot drink machine | 0.75 x 0.7 x 1.83 | big cup picture, lit buttons, cup bay with *Flap*; *Door* |
| RS_GumballMachine_01 | on a stand | 0.35 x 0.35 x 1.25 | glass globe of colored balls, red cast base; *Knob*, *Chute* |
| RS_GumballMachine_02 | row of three square heads | 0.75 x 0.3 x 1.15 | different contents in each; *Knob_1..3* |
| RS_NewsRack_01 | three newspaper boxes on one stand | 1.35 x 0.45 x 1.25 | three colors, *Door_1..3* |
| RS_Atm_01 | freestanding ATM | 0.5 x 0.6 x 1.45 | hooded screen, keypad, cash slot, topper; *Door* (safe) |
| RS_CoinRide_01 | coin rocket ride | 0.7 x 1.5 x 1.5 | rocket with a saddle on a plinth with a coin box; *Rocket* rocks |
| RS_CoinViewer_01 | scenic viewer | 0.5 x 0.6 x 1.65 | twin-lens head on a post with a step; *Head* turns |
| RS_Payphone_01 | wall payphone with side wings | 0.65 x 0.4 x 0.85 | armored cord, keypad, coin return; *Handset*, *CoinDoor* |
| RS_Payphone_02 | pedestal, open hood | 0.7 x 0.6 x 2.1 | curved hood on a post, shelf with a phone book; *Handset* |
| RS_PhoneBooth_01 | aluminum and glass | 0.95 x 0.95 x 2.5 | lit header, *HingeDoor, FoldDoor* fold in the middle, phone, seat shelf, book |
| RS_PhoneBooth_02 | wooden, indoors | 0.95 x 0.95 x 2.5 | paneled wood, bench, ceiling lamp, *HingeDoor, FoldDoor* |
| RS_PostcardRack_01 | revolving rack | 0.5 x 0.5 x 1.7 | four sides of cards; *Rack* turns |
| RS_FirewoodRack_01 | bundles for sale | 1.2 x 0.5 x 1.4 | steel rack, shrink-wrapped bundles with handles |

### C. Garage bay (`road_garage.py`)
| Id | What | Size | Recognized by; moving parts |
|---|---|---|---|
| RS_Tire_01 | car tire, standing or laid | 0.66 dia. x 0.21 | tread blocks, hollow, whitewall as a color |
| RS_Tire_02 | truck tire | 1.05 dia. x 0.28 | deep lugs |
| RS_Tire_03 | whitewall car tire on a steel wheel | 0.66 dia. x 0.21 | white band on each side, hubcap with eight holes |
| RS_Tire_04 | truck tire on a ten-hole wheel | 1.05 dia. x 0.29 | hand holes, studs, pointed hub cap |
| RS_TireStack_01 | five in a stack | 0.7 x 0.7 x 1.05 | a little off true |
| RS_TireStack_02 | heap of old tires | 2.0 x 1.7 x 0.9 | leaning on one another, all supported |
| RS_TireRack_01 | rack with eight | 1.6 x 0.5 x 1.7 | two tiers standing on rails |
| RS_CarLift_01 | two-post lift | 3.4 x 0.9 x 3.6 | posts, overhead beam, *ArmsLeft, ArmsRight* slide up |
| RS_TireChanger_01 | tire machine | 0.95 x 1.1 x 1.8 | turntable with jaws, swing arm, *Arm*, *Table*, pedals |
| RS_FloorJack_01 | trolley jack | 0.35 x 1.3 x 0.9 | *Handle*, *Saddle* arm |
| RS_JackStands_01 | pair | 0.55 x 0.3 x 0.42 | ratchet post *Post_1, Post_2* |
| RS_EngineHoist_01 | folding crane with an engine on its chain | 1.1 x 1.6 x 1.7 | the engine from `engines.py` |
| RS_AirCompressor_01 | upright tank | 0.6 x 0.6 x 1.6 | belt guard, motor, gauge |
| RS_ToolCart_01 | roller cabinet | 0.7 x 0.45 x 0.95 | five *Drawer_n* with tools, *Lid* |
| RS_Creeper_01 | mechanic's creeper | 0.45 x 1.0 x 0.12 | padded board, six casters |
| RS_OilDrain_01 | rolling oil drain | 0.45 x 0.45 x 1.5 | tank, funnel on a pole *Funnel* slides |
| RS_OilRack_01 | oil bottles on a shelf stand | 0.9 x 0.4 x 1.4 | three tiers, two bottle shapes, cans |
| RS_OilRack_02 | 1950s glass oil bottles in a wire carrier | 0.4 x 0.28 x 0.45 | eight glass bottles with tin spouts |
| RS_BatteryCharger_01 | on wheels | 0.35 x 0.35 x 1.0 | meters, two clamps on leads |
| RS_WheelChocks_01 | rubber pair on a rope | 0.5 x 0.3 x 0.18 | |

### D. Diner room (`road_diner.py`)
| Id | What | Size | Recognized by; moving parts |
|---|---|---|---|
| RS_Booth_01 | single booth bench | 1.22 x 0.61 x 1.07 | tufted channels, chrome edge, kick plate |
| RS_Booth_02 | double, back to back | 1.22 x 1.22 x 1.07 | |
| RS_Booth_03 | corner booth, L | 1.9 x 1.9 x 1.07 | continuous back round the corner |
| RS_Booth_04 | half-round booth with table | 2.3 x 1.6 x 1.2 | |
| RS_Booth_05 | wooden booth, high back | 1.22 x 0.61 x 1.22 | plain boards, coat hook |
| RS_BoothSet_01 | two benches, table, wall end | 1.93 x 1.28 x 1.07 | table on a pedestal, set for two |
| RS_DinerTable_01 | booth table | 1.17 x 0.71 x 0.76 | ribbed chrome edge, wall bracket and one leg |
| RS_DinerTable_02 | round, pedestal | 0.76 dia. x 0.76 | |
| RS_DinerTable_03 | square, four chrome legs | 0.8 x 0.8 x 0.76 | |
| RS_DinerChair_01 | chrome tube, padded | 0.42 x 0.5 x 0.86 | |
| RS_DinerStool_01 | fixed counter stool | 0.38 dia. x 0.64 | mushroom seat on a fluted column; *Seat* turns |
| RS_DinerStool_02 | with a low back | 0.42 x 0.45 x 0.92 | *Seat* |
| RS_DinerCounter_01 | straight section | 1.8 x 0.75 x 0.92 | laminate top with ribbed edge, paneled front, foot rail, shelves on the server's side |
| RS_DinerCounter_02 | corner, outer | 0.95 x 0.95 x 0.92 | joins 01 |
| RS_DinerCounter_03 | rounded end | 0.75 x 0.75 x 0.92 | |
| RS_DinerCounter_04 | gate section | 0.8 x 0.75 x 0.92 | *Flap* up, *Gate* |
| RS_BackCounter_01 | steel back bar | 1.8 x 0.65 x 0.92 | *Door_1, Door_2*, *Drawer_1..2*, upstand |
| RS_PassWindow_01 | pass-through in a wall panel | 2.4 x 0.45 x 2.7 | steel sill, heat lamps, *Wheel* of order slips, *Shutter* |
| RS_PieCase_01 | counter pie case | 0.6 x 0.42 x 0.6 | curved glass, three shelves of pies and cakes, *Door* |
| RS_PieCase_02 | tall revolving | 0.65 x 0.65 x 1.75 | glass all round, lit, *Door*, *Shelves* turn |
| RS_MenuBoard_01 | wall board with rails | 1.8 x 0.06 x 0.75 | rows of lines and price figures, food pictures |
| RS_MenuBoard_02 | sidewalk A-board | 0.62 x 0.6 x 1.05 | chalk drawing; two leaves on a hinge |
| RS_HostStand_01 | | 0.6 x 0.5 x 1.15 | menus in a pocket, *Drawer*, lamp |
| RS_HighChair_01 | wooden restaurant high chair | 0.5 x 0.5 x 0.75 | |
| RS_DinerClock_01 | wall clock, neon ring | 0.5 x 0.1 x 0.5 | |
| RS_WaitBench_01 | padded entry bench | 1.3 x 0.5 x 0.5 | |

### E. On the counter (`road_counter.py`)
| Id | What | Size |
|---|---|---|
| RS_CoffeeBrewer_01 | two-burner brewer: *Basket*, *Pot_1, Pot_2* slide off | 0.42 x 0.45 x 0.5 |
| RS_CoffeeUrn_01 | twin urn, sight glasses, *Lid_1, Lid_2* | 0.75 x 0.45 x 0.85 |
| RS_EspressoMachine_01 | chrome, lever, eagle left off | 0.75 x 0.5 x 0.6 |
| RS_MilkshakeMixer_01 | three spindles, *Cup_1..3* slide down off their rests | 0.32 x 0.24 x 0.52 |
| RS_MilkshakeMixer_02 | one spindle, *Cup* | 0.17 x 0.2 x 0.48 |
| RS_Milkshake_01, _02 | glass with cream, cherry and straw; steel cup beside a full glass | 0.09 x 0.25 |
| RS_SodaFountain_01 | six-head dispenser, *Lever_1..6*, drip tray | 0.75 x 0.65 x 0.8 |
| RS_SodaFountain_02 | 1950s draft arms on a marble block | 0.5 x 0.4 x 0.55 |
| RS_IceCreamFreezer_01 | dipping cabinet: six tubs under *Lid_1, Lid_2* | 1.25 x 0.7 x 1.2 |
| RS_NapkinDispenser_01, _02 | tall chrome with a spring face; low flat one | 0.1 x 0.12 x 0.19 |
| RS_CondimentCaddy_01, _02 | wire caddy: ketchup, mustard, salt, pepper, sugar; the same with menus and napkins | 0.25 x 0.18 x 0.24 |
| RS_SqueezeBottles_01 | red and yellow pair | 0.14 x 0.065 x 0.2 |
| RS_SaltPepper_01 | glass with steel caps | 0.1 x 0.045 x 0.09 |
| RS_SugarPourer_01 | glass, *Flap* spout | 0.075 x 0.14 |
| RS_Creamer_01 | small steel pitcher, *Lid* | 0.09 x 0.11 |
| RS_StrawJar_01 | glass jar of striped straws, *Lid* lifts them | 0.11 x 0.28 |
| RS_DonutStand_01 | glass dome over donuts, *Dome* | 0.32 x 0.3 |
| RS_CashRegister_01 | 1950s: round shoulders, keys, *Drawer*, *Crank*, figures in a window | 0.42 x 0.45 x 0.5 |
| RS_CashRegister_02 | 1980s electronic, *Drawer*, pole display | 0.42 x 0.45 x 0.42 |
| RS_CardTerminal_01 | screen on a stand and card reader | 0.35 x 0.3 x 0.38 |
| RS_TableJukebox_01 | tabletop selector, chrome, *Pages* | 0.3 x 0.18 x 0.32 |
| RS_ServiceBell_01 | *Plunger* | 0.09 x 0.065 |
| RS_TipJar_01 | jar with bills and coins | 0.12 x 0.18 |
| RS_CoffeeCup_01 | thick cup, saucer, spoon | 0.15 x 0.08 |
| RS_DinerMenu_01 | folded laminated menu, open | 0.45 x 0.3 |
| RS_GuestCheck_01 | pad with a pen, and a check on a tray with mints | 0.2 x 0.15 |
| RS_ServingTray_01 | round tray with a burger plate, shake and fries | 0.4 dia. |
| RS_Breakfast_01, _02, _03 | eggs and bacon; pancake stack; waffle | 0.27 dia. |
| RS_BluePlate_01 | meatloaf, mash, peas on a divided plate | 0.27 dia. |
| RS_CoffeePot_01 | glass pot, orange or black handle | 0.2 x 0.16 x 0.18 |

### F. Kitchen (`road_kitchen.py`)
| Id | What | Size |
|---|---|---|
| RS_Griddle_01 | flat top with food, grease *Drawer*, knobs, on a stand | 0.95 x 0.75 x 1.0 |
| RS_DeepFryer_01 | two wells, *Basket_1, Basket_2* lift, *Door* | 0.4 x 0.8 x 1.15 |
| RS_RangeHood_01 | hood with filters and lamp (hung; origin at its back) | 1.8 x 1.0 x 0.6 |
| RS_Range_01 | six burners, two *OvenDoor*, shelf over | 1.5 x 0.8 x 1.45 |
| RS_PrepTable_01 | steel table, under-shelf, *Drawer* | 1.5 x 0.7 x 0.9 |
| RS_SandwichUnit_01 | cold table: pans of food under a *Lid*, *Door_1, Door_2* | 1.2 x 0.8 x 1.1 |
| RS_KitchenFridge_01 | steel two-door reach-in | 1.35 x 0.8 x 2.05 |
| RS_DishStation_01 | three-bowl sink, spring spray tap | 2.0 x 0.7 x 1.4 |
| RS_DishMachine_01 | *Hood* that lifts, rack of plates | 0.7 x 0.75 x 1.5 |
| RS_ToasterConveyor_01 | | 0.45 x 0.55 x 0.4 |
| RS_WaffleIron_01 | round, *Lid* flips | 0.3 x 0.45 x 0.25 |
| RS_WireShelf_01 | chrome shelf with cans, sacks and tubs | 1.2 x 0.45 x 1.85 |
| RS_BusCart_01 | cart with two tubs of dishes | 0.9 x 0.5 x 0.95 |
| RS_TicketRail_01 | wall rail with order slips | 0.6 x 0.04 x 0.2 |

### G. Trucks and trailers (`road_trucks.py`, `road_trailers.py`)
Coupling: fifth-wheel plate top 1.19 m off the ground; kingpin 0.91 m behind the trailer's nose. Slot `FifthWheel` on the tractors and `Kingpin` on the trailers, same height, so that putting one on the other couples them; a trailer's front corner clears the sleeper through a 60 degree turn.
| Id | What | Size | Recognized by; moving parts |
|---|---|---|---|
| RS_SemiTruck_01 | conventional, high-roof sleeper | 2.5 x 8.9 x 3.9 | long hood that tips forward with the fenders (*Hood*), inline six diesel, chrome stacks and tanks, two air-ride seats, bunk, cupboards, curtain; *Door_FL, Door_FR*, ten *Wheel_* , side-box *Hatch_L, Hatch_R* |
| RS_SemiTruck_02 | flat-nose, cab over engine | 2.45 x 6.1 x 3.2 | flat face, two-piece screen, whole cab tips (*Cab*), engine under it |
| RS_SemiTruck_03 | 1950s day cab | 2.4 x 6.8 x 2.9 | round fenders, tall narrow grille, butterfly hood *HoodLeft, HoodRight*, visor, roof lamps |
| RS_TowTruck_01 | wrecker | 2.2 x 6.5 x 2.6 | boom and hook (*Boom*, *Hook*), hood (*Hood*), *ToolDoor_1* to *4*, light bar, tool side boxes |
| RS_FuelTruck_01 | delivery tanker, rigid | 2.4 x 7.6 x 3.0 | oval tank, *Hood*, hose reel in a side bay (*HoseDoor*, *HoseReel*) |

Truck widths are of the body; mirrors add up to 0.6. Behind a tractor's cab or sleeper nothing above 1.15 is nearer than 1.65 to the fifth wheel's pin: a semi trailer's nose corners sweep 1.59 round the pin (half width 1.3, 0.91 ahead), so a coupled trailer turns 90 degrees without touching (`tests/test_roadside.py`). This is why SemiTruck_01 and _03 have long frames.
| RS_Trailer_Reefer_01 | refrigerated | 2.59 x 14.6 x 4.1 | cooling unit on the nose, ribbed floor, lined walls, *DoorLeft, DoorRight*, *Legs* |
| RS_Trailer_Dry_01 | short dry van | 2.59 x 8.5 x 4.1 | roll-up *Door*, wood floor, *Legs* |
| RS_Trailer_Cattle_01 | livestock | 2.59 x 14.6 x 4.0 | punched aluminum sides with rows of slots, inner gate, ramp *Ramp*, two decks, *Door* |
| RS_Trailer_Tanker_01 | fuel tank, polished | 2.5 x 13 x 3.3 | oval tank, manhole *Lid*s, catwalk and ladder, valve bay, hazard placard |
| RS_Trailer_Tanker_02 | round milk tank | 2.5 x 12.5 x 3.6 | |
| RS_Trailer_Flatbed_01 | with a strapped pipe load | 2.59 x 14.6 x 1.5 | |
| RS_Trailer_Stock_01 | small gooseneck for a pickup | 2.1 x 6.5 x 2.4 | slatted sides |

### H. Billboards and road signs (`road_signs.py`)
| Id | What | Size | Recognized by; moving parts |
|---|---|---|---|
| RS_Billboard_01 | bulletin on one steel column | 14.6 x 2.4 x 12 | two faces in a V, catwalk with rail and ladder, lamps on arms |
| RS_Billboard_02 | old poster on timber posts | 7.0 x 2.0 x 6.2 | lattice skirt, braces, plank walk, ladder |
| RS_Billboard_03 | the same, peeling and holed | | its own shape: strips of paper hanging, missing boards |
| RS_Billboard_04 | small roadside board | 3.7 x 0.6 x 3.2 | |
| RS_PriceSign_01 | tall two-post price sign | 2.4 x 0.5 x 7.5 | blank color panel, three rows of figures |
| RS_PriceSign_02 | low monument on a brick base | 2.4 x 0.6 x 2.0 | |
| RS_PriceSign_03 | 1950s lollipop on a pole | 1.5 x 0.4 x 5.5 | round disc, small price board under it |
| RS_NeonSign_01..06 | arrow with bulbs; coffee cup with steam; burger; milkshake; star; cactus | 0.8-1.2 | glass tube in stand-offs on a cut backing board, wired to a transformer box |
| RS_RoadsideSign_01 | boomerang sign: arrow, star burst, blank panels | 3.0 x 0.6 x 7.0 | |
| RS_RoadsideSign_02 | motel type: stacked blank panels and vacancy bar | 1.8 x 0.4 x 5.5 | |
| RS_RouteMarker_01, _02, _03 | blue county pentagon with a yellow rim, white shield, plain square, each with a number | 0.61-0.76 on a post, 2.6 high | |
| RS_RouteMarker_04 | junction assembly: county pentagon and state circle on a square, arrow plates | | |
| RS_HighwayExitSign_01 | EXIT gore sign with a number and an arrow | 1.8 x 0.15 x 2.9 | |
| RS_OverheadSign_01 | gantry over two lanes, two green panels | 11 x 0.9 x 7.4 | clear height 5.3, catwalk, lamps |
| RS_GuideSign_01 | green ground sign, gray lines for places and distances | 3.2 x 0.15 x 3.3 | |
| RS_ServiceSign_01 | blue, pictograms: pump, fork and knife, bed | 1.9 x 0.12 x 2.6 | |
| RS_MileMarker_01, _02 | green steel with figures; old stone | 0.25 x 0.06 x 1.4; 0.35 x 0.25 x 0.8 | |
| RS_GuardRailEnd_01, _02 | flared end and impact head, to join `GR_GuardRail_01` | 1.9 x 0.5 x 0.75 | |
| RS_CableRail_01 | wire-rope guard rail on timber posts | 3.8 x 0.2 x 0.85 | |
| RS_HistoryMarker_01 | cast plaque on a post | 1.05 x 0.1 x 2.1 | |
| RS_CallBox_01 | highway call box, solar panel, *Door* | 0.4 x 0.4 x 2.6 | |
| RS_AnimalSign_01 | yellow diamond, leaping deer; cow | 0.76 on a post | |
| RS_ArrowBoard_01 | trailer arrow board, lamps | 2.4 x 2.2 x 3.0 | *Board* folds |

## Colors
Forecourt: `label_white`/`enamel_white` cases with one band of `label_red`, `truck_blue`, `tractor_green` or `paint_yellow`. Diner: `cloth_red` or `trailer_teal` vinyl, `metal_galv` and `office_grey` for chrome, `enamel_cream`, `laminate`. Kitchen: `office_grey`, `metal_galv`. Signs: `label_blue`, `tractor_green`, `label_white`. Presets per family: red, teal, blue, green, yellow, cream, chrome-and-black where a real one comes in it; also "weathered" where only the colors fade.

## Verdict on what exists
The members in "Already on the site" are fine as they are (all redrawn 21 December 2026). Missing is everything in the tables.
