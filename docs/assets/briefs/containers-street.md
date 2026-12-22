# Containers and street furniture (2026-12-21)

First batch for issues 108 (containers, drums, boxes, crates) and 100 (street furniture, barriers, signs). US reference sizes. Scripts: `art/scripts/fresh_drums.py`, `fresh_boxes.py`, `fresh_container.py`, `fresh_roadside.py`, `fresh_street.py`, with the shared `fresh_inlay.py`; catalogue data in `tools/catalog_street.py`.

Not repeated here because the library already has them: wooden barrel, steel jerrycan, wooden crate, small sports cone, rural mailboxes, dumpster, round trash can, wooden pole lamp, utility pole, plank bench, cooler, laundry basket, picnic basket, firewood stacks.

## Sources and direction
Sizes looked up in retailers' listings for steel drums, carriers' container tables, the MUTCD's figures for cones, barricades and signs (and state versions of it), highway departments' barrier descriptions and signal-head makers' data sheets. The rest (hydrant, meter, propane cylinder, tote, moving boxes, tool chest, collection box, shelter) are common trade sizes written from general knowledge, not from one drawing: treat them as within about 5 %.

Published low-poly street packs were only seen as search listings, not opened, so no habits are claimed from them. Direction is the library's own redrawn style: clear planes, 10 to 16 sides on round things, one or two flat colours per object plus the detail that names it. Nothing is stylised past its real size, except that sheet metal and card are drawn 3 to 6 mm thick so they hold up at a distance.

Triangles: small 100-500, medium 300-1,200, container and shelter up to 3,000.

## Rules for the whole batch
- Front is -Y, origin on the floor at the middle of the footprint, everything at z = 0.
- **Markings are in the surface** (stripes, bands, letters, dials, labels, rust): the face is split and its inner polygons coloured (`fresh_inlay.py`). No stripe, letter or patch has any height. Only real paper or tape is a sheet, at most 1 mm.
- Every moving part has visible hinges or runners, shuts without a gap, and opens onto a real hollow.
- No names, logos, maker's marks or postal emblems. The only lettering is STOP.
- Dented and rusty is its own shape, with the rust following the dents, seams and lower edge.

## Containers

| Id | Real size (m) | Parts (size; where) | Moves | Colours |
|---|---|---|---|---|
| `GC_Drum_01` 55 gal drum, closed | 0.585 dia x 0.88 | one turned skin, 16 sides: chime r 0.292 at bottom and top, wall r 0.284, two rolling hoops r 0.294 at z 0.30 and 0.59; head sunk 18 mm inside the chime; 2 in bung r 0.035 and 3/4 in bung r 0.018 on the head, opposite each other, below the chime's top | - | truck_blue; black, red, green, white, grey |
| `GC_Drum_Open_01` open head | same | same wall, hollow (inner r 0.276, floor z 0.015), rolled rim; its lid (r 0.297, 20 mm skirt, lever ring with the lever) leans on the drum's right side, touching floor and wall | - (a loose lid has no hinge) | black, lid the same |
| `GC_Drum_Dented_01` dented, rusty | about the same | the closed drum's skin with more rings: one deep crease in the front left between the hoops, one shallow dent behind, the top chime pushed in above the crease, the bottom chime still flat on the floor; rust faces in the crease, along both hoops and the lower 60 mm in an uneven line | - | truck_blue with rust, rust_dark |
| `GC_PropaneTank_01` 20 lb cylinder | 0.31 dia x 0.455 | foot ring r 0.11 h 0.04; body z 0.03-0.345 with rounded shoulders and a weld band at its middle; collar r 0.105, z 0.33-0.455, open over 90 degrees at the front with two hand holes; brass valve inside the collar with a round hand wheel and a side outlet pointing at the opening | - | paint_white; grey, green |
| `GC_FuelCan_01` 5 gal plastic can | 0.36 x 0.24 x 0.38 | blocky body with cut corners and a sunk panel on each side; handle moulded over the top with a real hole; filler neck at the front end of the top, long black spout rising forwards, yellow cap; small vent cap behind the handle | - | cloth_red (petrol); yellow (diesel), blue (kerosene) |
| `GC_RainBarrel_01` rain barrel | 0.61 dia x 0.92 | bulged barrel, 14 sides, four moulded ribs; domed lid with a round mesh inlet sunk in it (dark, radial bars over a real recess); brass tap at z 0.10 on the front, handle on top, nozzle down; overflow stub near the top at the side | - | roof_green; brown, black, terracotta, grey |
| `GC_Tote_01` attached-lid tote | 0.55 x 0.40 x 0.32 | tapered hollow tub (narrower floor), rim flange, two ribs a side, hand grip under the rim at each end; two lid leaves meeting on the long middle line with interlocking square teeth, hinged on steel rods along the long sides | `LidFront`, `LidBack` hinges, fold right down the sides | office_grey with truck_blue lids; several |
| `GC_Box_Small_01`, `_Medium_01`, `_Large_01` taped boxes | 0.41 x 0.31 x 0.31; 0.46 x 0.46 x 0.41; 0.46 x 0.46 x 0.61 | six card faces; top seam along the length as a line where the two flaps meet; tape strip 50 mm wide over the seam running 60 mm down both ends (1 mm sheet, edges sunk); a blank white label on one, a plain up-arrow pair in the surface on another | - | crust-toned card (`tan`), tape `wood_light`; white |
| `GC_Box_Small_Open_01`, `_Medium_Open_01`, `_Large_Open_01` open boxes | same | hollow, walls 5 mm, floor; four flaps, the two short ones shut first and lie under the two long ones; the long ones meet in the middle | `FlapLeft`, `FlapRight`, `FlapFront`, `FlapBack` hinges, resting open at different angles | same, inside paler |
| `GC_MilkCrate_01` milk crate | 0.33 x 0.33 x 0.28 | corner posts, solid rim and foot band, a see-through grid of bars on four walls and the floor, a hand hole under the rim on each side | - | cloth_red; blue, black, green, grey, orange |
| `GC_Pallet_01` 48 x 40 in pallet | 1.22 x 1.02 x 0.12 | three stringers 38 x 89 mm with two fork notches each; seven top boards (wide ones at the ends), five bottom boards, 16 mm thick; nail heads as dark points in the surface | - | wood_light; grey (weathered), blue |
| `GC_PalletStack_01` six pallets | 1.28 x 1.08 x 0.73 | six of the above, each turned or shifted a little, resting on the one below, one with a broken top board | - | mixed new and weathered |
| `GC_ShippingContainer_01` 20 ft container | 2.44 wide x 6.06 long x 2.59 | eight corner castings 0.178 x 0.162 x 0.118 with their oval holes; four posts; top and bottom side rails, two fork pockets through each bottom rail; side walls of trapezoid corrugation 36 mm deep, 0.28 m pitch, real on both faces; back wall the same; roof with shallow cross corrugation; plank floor at z 0.15; door header and sill | `DoorLeft`, `DoorRight` hinges at the outer posts, four hinge plates each, open 180 or more; each leaf 1.17 x 2.28 with a dark gasket round it, sunk panels, two locking bars with cams top and bottom, guides and a handle | cloth_red or rust-red; blue, green, grey, orange, white |
| `GC_Footlocker_01` footlocker | 0.81 x 0.41 x 0.34 | hollow case, 80 mm lid; metal edging and eight corner caps; centre hasp over a lock case and two draw latches at the front; a strap handle at each end; two hinges at the back | `Lid` hinge | fabric_green; black, blue, brown |
| `GC_ToolChest_01` rolling tool chest | 0.70 x 0.46 x 1.02 | four castors r 0.055 (two swivel, with brake tabs); steel case z 0.13-0.90; five drawers, deeper towards the floor, each a hollow box on side runners with a full-width pull; push handle on the right; open till under a lid on top | `Drawer1`-`Drawer5` slides, `Lid` hinge | cloth_red, black drawers' runners; blue, black, yellow, grey |
| `GC_RecyclingBin_01` wheeled recycling cart, 65 gal | 0.61 x 0.70 x 1.04 | tapered hollow body, rim, front catch bar, two wheels r 0.125 on an axle through the back foot, handle bar at the back top that the lid hinges on; three chasing arrows in the surface of the front | `Lid` hinge | truck_blue, blue lid; green, black, brown, yellow lid |

## Street

| Id | Real size (m) | Parts (size; where) | Moves | Colours |
|---|---|---|---|---|
| `GR_TrafficCone_01` 36 in cone | 0.36 x 0.36 x 0.91 | heavy black rubber base 45 mm with cut corners; cone r 0.135 to 0.03, open at the tip; white bands 150 mm and 100 mm in the surface, 50 mm apart, the first 90 mm below the tip | - | basket_orange; lime, yellow |
| `GR_Barricade_01` folding A-frame barricade | 0.91 x 0.60 x 1.05 | two leg frames of square tube meeting at a hinge pin at the top; a 0.30 rail and a 0.20 rail on each frame, orange and white stripes 150 mm wide at 45 degrees in the surface (they all lean one way, as on the real one); folding stay each side; amber lamp on a bracket at the top | - | basket_orange, paint_white |
| `GR_JerseyBarrier_01` concrete barrier | 3.05 x 0.61 x 0.81 | one profile: foot 76 mm upright, slope to half-width 0.127 at z 0.33, steep face to half-width 0.076 at the top; two fork openings through the foot; two steel loops at each end, staggered so two barriers pin together; small chipped corners | - | concrete; white, orange, yellow |
| `GR_Bollard_01` pipe bollard | 0.17 dia x 1.07 | base plate 0.26 with four bolts; pipe r 0.084; domed concrete fill; two bands in the surface | - | paint_yellow; white, black, red, grey |
| `GR_FireHydrant_01` dry-barrel hydrant | 0.48 x 0.42 x 0.76 | bolted ground flange, breakaway flange; barrel r 0.10; nozzle section r 0.12; front pumper nozzle r 0.07 with cap and five-sided nut; hose nozzle and cap on each side at z 0.48; bolted bonnet flange, domed bonnet, five-sided operating nut; three hanging chains | - | cloth_red, caps the same; yellow, silver, white with blue, green |
| `GR_StreetLamp_01` lantern post | 0.45 dia x 3.80 | eight-sided stepped base with a door outline, fluted tapering shaft, collars, ladder bar, four-sided lantern (narrow foot, wide shoulder) with clear panes in a frame, bulb inside, hipped cap and finial | - | black; green, grey, brown |
| `GR_TrafficLight_01` signal on a post | 0.36 x 0.68 x 4.05 | square pedestal base with bolts, post r 0.057, brackets top and bottom holding a three-section head 0.34 wide x 1.03 high x 0.18 deep, a tunnel visor 0.22 long over each lens, joints between the sections; crossing button box at z 1.07 | - | paint_yellow head; black, green; red, amber or green lit as colour templates |
| `GR_Sign_Stop_01`, `GR_Sign_Yield_01`, `GR_Sign_Curve_01` | sheet 0.76 across the flats; triangle 0.91; diamond 0.76 a side; sheet's foot at 2.13 | U-channel post to the sheet's top, 4 mm sheet in front of it on two bolts, plain metal back; face in the surface: red octagon, white edge line and block-letter STOP; white triangle with wide red border; yellow diamond, black edge line and a bent arrow | - | sign colours fixed; post green or metal |
| `GR_ParkingMeter_01` single-space meter | 0.19 x 0.14 x 1.48 | base flange with bolts, post r 0.03, yoke collar, rounded housing with a domed top, window with a dial in the surface, coin slot plate, winding knob; coin door outline below | - | metal_dark; grey, green, blue, red |
| `GR_ParkBench_01` park bench | 1.52 x 0.62 x 0.84 | two cast ends drawn as one bar (front leg, curled arm, back post, back leg) with feet, middle support, four seat slats at 0.43 and four back slats leaning about 12 degrees, a tie rod | - | black iron, wood; green, red, grey slats |
| `GR_CollectionBox_01` street mail box | 0.50 x 0.53 x 1.27 | four short legs on foot plates; hollow steel box, front upright to z 1.0, top rounded front to back; sheet 6 mm | `Hopper` hinge at its lower edge, tips out about 45 degrees, with side cheeks and a pull bar; `CollectionDoor` hinge at its side, lock | truck_blue; red, green, grey |
| `GR_BusShelter_01` bus stop shelter | 3.05 x 1.45 x 2.50 | four posts on foot plates; roof tray with a slight fall to the back and a gutter edge; back of three clear panes in rails; one end pane, the other end a poster case with an abstract picture; slatted bench on brackets; route panel with coloured lines; blade sign with a plain bus shape in the surface | - | metal_dark; green, blue, white, grey |

## Varieties
Colour templates carry the simple things (drum, crate, tote, cone, hydrant). Other shapes in this batch: three drums, three box sizes shut and open, single and stacked pallets, three signs.

## Batch 2
The owner asked for more of both issues (2026-12-21). The same rules hold. Built in groups; each is finished, looked at large and committed before the next starts. Sizes are common trade sizes from general knowledge unless a rule above gives them.

### Group C: more drums, tanks, boxes
| Id | Real size (m) | What it shows and how it works | Moves |
|---|---|---|---|
| `GC_Drum_Plastic_01` | 0.58 dia x 0.93 | blue plastic drum: smooth wall, two moulded grip rings, domed head with two screw bungs | - |
| `GC_DrumRack_01` | 1.35 x 0.95 x 1.45 | welded angle-iron rack, two drums lying on cradles one above the other, a tap in the lower bung of each, drip tray | - |
| `GC_OilTank_01` heating-oil tank, 275 gal | 1.52 x 0.69 x 1.40 | upright flat-sided oval on four pipe legs with foot plates, fill and vent pipes on top, float gauge, outlet valve at the low end | - |
| `GC_PropaneTank_Large_01` 500 gal tank | 3.05 x 0.95 x 1.25 | long cylinder with round ends on two saddles and concrete blocks, valves under a dome | `Dome` hinge |
| `GC_GasCylinder_01` tall cylinder | 0.23 dia x 1.45 | rounded shoulder, screwed cap with side slots, painted shoulder in the surface | - |
| `GC_OilCan_01` and funnel | 0.10 dia x 0.24 | pump oiler: cone body, long thin spout, thumb lever; a funnel standing beside it on its rim | - |
| `GC_AmmoCan_01` | 0.28 x 0.14 x 0.19 | steel can, lid hinged at one end, clamp at the other, folding handle; no markings | `Lid` hinge |
| `GC_Box_Crushed_01` | about 0.46 x 0.46 x 0.33 | a taped box sagging on one corner, creased sides, split seam, damp-dark foot in the surface | - |
| `GC_Parcel_01` | 0.36 x 0.26 x 0.12 | flat parcel with tape both ways and a blank label | - |
| `GC_BoxStack_01` | 0.95 x 0.5 x 1.05 | five boxes of three sizes piled, each resting flat on those below | - |
| `GC_PalletLoad_01` | 1.22 x 1.02 x 1.25 | a pallet with three layers of boxes, laid like bricks, in clear stretch wrap | - |
| `GC_ProduceCrate_01` | 0.50 x 0.35 x 0.27 | thin slatted field crate: solid ends with hand holes, gaps between side slats, empty | - |
| `GC_StorageBox_01` | 0.60 x 0.42 x 0.33 | see-through tub under a coloured lid held by two swinging latches | `LatchLeft`, `LatchRight` hinges |
| `GC_ShippingContainer_Rusty_01` | as the first | wall panels dented in, roof sagging, rust along the lower rail and from the dents, one door ajar with a bent locking bar | doors |

### Group D: baskets, bags, bins
| Id | Real size (m) | What it shows and how it works | Moves |
|---|---|---|---|
| `GC_LaundryCart_01` | 0.76 x 0.50 x 0.80 | canvas tub hung in a steel tube frame on four castors | - |
| `GC_Hamper_01` | 0.45 x 0.35 x 0.62 | slatted hamper, cloth liner showing at the rim | `Lid` hinge |
| `GC_FirewoodBasket_01` | 0.55 x 0.42 x 0.45 | iron hoop cradle holding split logs | - |
| `GC_FlowerPots_01` | 0.62 x 0.32 x 0.28 | three terracotta pots with thick rims, drain holes and a saucer, one pair nested on its side | - |
| `GC_CharcoalBag_01` | 0.36 x 0.16 x 0.55 | folded-top paper sack with soft corners, a plain flame shape in the surface | - |
| `GC_CompostBin_01` | 0.70 x 0.70 x 0.90 | slotted, tapered bin with a hatch at the foot | `Lid`, `Hatch` |
| `GC_NewsBox_01` | 0.50 x 0.42 x 1.25 | news box on a pedestal, window with a paper behind it, coin head on top | `Door` hinge |
| `GC_RecyclingTub_01` | 0.62 x 0.42 x 0.36 | open kerbside tub with a few bottles and cans | - |
| `GR_LitterBin_01` | 0.60 dia x 1.05 | street bin: upright steel slats, liner inside, domed top with an opening | - |

### Group E: more signs and lights
| Id | Real size (m) | What it shows |
|---|---|---|
| `GR_Sign_DoNotEnter_01` | 0.76 square | red disc, white bar, no words |
| `GR_Sign_SpeedLimit_01` | 0.61 x 0.76 | black edge line, SPEED LIMIT 25 in block letters in the surface |
| `GR_Sign_OneWay_01` | 0.91 x 0.30 | white arrow on black, no words |
| `GR_Sign_NoParking_01` | 0.30 x 0.46 | P in a red ring with a bar |
| `GR_Sign_Crossing_01` | 0.76 diamond | walking figure on yellow |
| `GR_RailCrossing_01` | crossed boards 1.22 long, 3.4 high | white crossbuck, two red lamps with hoods on a crossarm, bell |
| `GR_StreetSign_01` | 3.0 high | two blank green blades crossed on a post |
| `GR_Sign_Yard_01`, `GR_Sign_Warning_01` | 0.36 x 0.25; 0.36 triangle | no-trespassing hand and radiation trefoil, each on a short stake. The trefoil is drawn as in the figure of 10 CFR 20.1901 (read on ecfr.gov, 2026-12-21): one blade straight down, a disc of radius A, blades from 1.5 A to 5 A, 60 degrees wide |
| `GR_StreetLamp_Arm_01` | 8.0 high, 2.4 arm | tapered pole, curved arm, flat lamp head with its lens underneath |
| `GR_StreetLamp_Double_01` | 3.9 high | two globes on a crossbar over a fluted post |
| `GR_TrafficLight_Arm_01` | 6.2 high, 5 m arm | mast arm carrying two heads with backplates, a third on the pole, pedestrian signal |
| `GR_TrafficLight_Hanging_01` | head 1.03 high | head on a hanger with a short length of span wire |
| `GR_ParkingMeter_Double_01` | 1.5 high | two meter heads on a yoke |
| `GR_FlagPole_01` | 6.1 high | tapered pole, ball, halyard and cleat, waving US flag: 13 stripes and canton in the surface on both sides, stars as small points |

### Group F: more barriers, fences, benches
| Id | Real size (m) | What it shows | Moves |
|---|---|---|---|
| `GR_TrafficDrum_01` | 0.58 dia x 0.95 | orange traffic barrel, stepped, four bands in the surface, rubber ring foot, handle | - |
| `GR_Barricade_Wide_01` | 1.83 x 0.75 x 1.55 | three striped rails on two uprights with long feet and sandbags | - |
| `GR_Barrier_Plastic_01` | 1.83 x 0.61 x 0.81 | water-filled barrier: moulded ribs, filler cap, fork slots, knuckle ends | - |
| `GR_Delineator_01` | 0.30 x 1.07 | slim post on a rubber base, two bands, loop top | - |
| `GR_CrowdBarrier_01` | 2.3 x 0.6 x 1.1 | bent-tube frame, thin uprights, flat feet, hooks at the ends | - |
| `GR_Bollard_Classic_01` | 0.28 dia x 1.0 | turned iron bollard with a ball top and a ring for a chain | - |
| `GR_Bollards_Chain_01` | 2.2 long | two posts with a sagging chain of real links | - |
| `GR_Fence_Picket_01`, `_Picket_Gate_01` | 2.4 x 1.0; 1.0 | pointed pickets on two rails, evenly spaced between the posts and across the joint, posts with caps; braced gate, its latch bar lifting out of a keeper before it can swing | `Gate` hinge, `Latch` hinge riding on it |
| `GR_Fence_ChainLink_01`, `_ChainLink_Gate_01` | 3.0 x 1.8; 1.2 | see-through diamond wire in a pipe frame | `Gate` hinge |
| `GR_Fence_Privacy_01` | 2.4 x 1.8 | boards on rails, capped posts, slightly uneven tops | - |
| `GR_GuardRail_01` | 3.8 x 0.35 x 0.75 | two-wave steel beam bolted to blocks on posts | - |
| `GR_Turnstile_01` | 0.30 x 1.1 x 1.0 | steel cabinet with a three-arm rotor | `Rotor` spin |
| `GR_Bench_Backless_01`, `GR_Bench_Concrete_01` | 1.5 x 0.45 x 0.45; 1.8 x 0.6 x 0.8 | slats on two steel frames; thick slab seat and back on two blocks | - |

### Group G: road and ground pieces, 3 m module

Checked first: `art/scripts/ground.py` has seven older road pieces (`GI_Road_*`, `GI_Sidewalk_01`, `GI_Curb_01`, `GI_Driveway_Gravel_01`) for the game. They are not on the site, are 7 or 8 m long, do not share a module, and their lines are raised blocks. They stay as they are; the set below is new and has its own ids. The tile textures and decals of that script are not repeated.

**How the pieces fit**
- A road is 6 m wide and runs along Y. Its top is z 0 and its slab goes down to z -0.15, so every model that stands on z 0 stands on the road unchanged. Pieces are whole multiples of 3 m and butt with no bevel and no gap.
- Section of the road, from the middle: asphalt to 2.7 m, a concrete gutter from 2.7 to 3.0 m. The sidewalk is a separate piece from 3.0 to 4.5 m: a 0.15 m curb, then 1.35 m of paving. Its top is z 0.15 and its foot z -0.15.
- The centre line is a yellow dash 0.10 m wide and 3 m long, centred on a 6 m piece, so that two pieces make an even 3 m dash and 3 m gap. All lines and joints are colour in the surface.
- Origins are at the centre of the piece's plan, at road level.

| Id | Size (m) | What it shows | Moves |
|---|---|---|---|
| `GR_Road_Straight_01` | 6 x 6 | asphalt, gutters, one dash | - |
| `GR_Road_Straight_Worn_01` | 6 x 6 | as above, with two square repairs, sealed cracks and a worn dash | - |
| `GR_Road_Crosswalk_01` | 6 x 6 | six white bars along the road, a stop line in the arriving lane on each side, no dash | - |
| `GR_Road_Corner_01` | 9 x 9 | quarter turn, inner radius 3, outer 9; two dashes on the curve with 1.5 m of gap at each end | - |
| `GR_Road_T_01` | 12 x 9 | through road along X, a leg to -Y; both corners have a 1.5 m curb return with the sidewalk round it; stop line on the leg | - |
| `GR_Road_Crossroads_01` | 12 x 12 | four legs, four corners like the T's, four stop lines | - |
| `GR_Road_Manhole_01` | 6 x 6 | straight road with a round brick shaft 0.61 wide and 1.5 deep, iron rungs, hinged cover | `Cover` hinge |
| `GR_Road_RailCrossing_01` | 6 x 6 | road over a track along X: rail heads level with the road, slots beside them, rubber panels, a stop line each side | - |
| `GR_Sidewalk_01` | 1.5 x 3 | curb, two slabs with joints | - |
| `GR_Sidewalk_Ramp_01` | 1.5 x 3 | dropped curb: 1.2 m ramp with sloped sides and a yellow panel of studs drawn in the surface. It rises 1:8.6, steeper than the 1:12 of a new ramp: 0.14 m at 1:12 takes 1.68 m, more than the 1.5 m walk is deep, and a level strip has to stay behind it | - |
| `GR_Sidewalk_Driveway_01` | 1.5 x 6 | the walk dips to a 3 m wide driveway apron | - |
| `GR_Sidewalk_Inner_01`, `GR_Sidewalk_Outer_01` | radius 1.5 to 3; 9 to 10.5 | quarter rings for the road corner, joints on the radius | - |
| `GR_Sidewalk_Drain_01` | 1.5 x 3 | storm inlet: a real opening under the curb with a chamber behind, iron plate on top | - |
| `GR_Sidewalk_RailCrossing_01` | 1.5 x 6 | the walk beside the road's rail crossing: down to the rails at 1:12 on both sides, a yellow panel of studs in each slope, the track with its rubber panels and flange gaps level through the middle | - |
| `GR_Drive_Gravel_01` | 3 x 3 | gravel drive, two paler wheel tracks, grass down the middle | - |
| `GR_SpeedBump_01` | 1.83 x 0.30 x 0.055 | rubber bump, black with yellow blocks, bolts | - |
| `GR_WheelStop_01` | 1.83 x 0.15 x 0.10 | concrete wheel stop, chamfered, drain slots, two pins | - |
| `GR_ManholeCover_01` | 0.76 dia | loose frame and cover for any surface, raised ring pattern as colour, pick holes | - |
| `GR_StormGrate_01` | 0.60 x 0.90 | iron grate with open slots in a frame | - |
| `GR_RailTrack_01` | 3.0 long | ballast bed, five timber ties at 0.6, two flat-bottom rails at 1.435 gauge, plates and spikes | - |
| `GR_RailBuffer_01` | 2.4 x 1.3 | buffer stop: bent rails, red and white beam, two buffers; stands on the track piece | - |
| `GR_RailGate_01` | arm 4.0 | crossing gate: machine box on a post, red and white arm, counterweight, three lamps | `Arm` hinge |
| `GR_Footbridge_01` | 1.5 x 4.5 | timber deck on two beams, handrails with posts and braces | - |
| `GR_Culvert_01` | 0.9 dia x 6 | corrugated pipe you see through, a concrete headwall with wing walls at each end | - |

Ties are 2.6 x 0.23 x 0.18 and the track repeats every 3 m along Y (first tie 0.3 m from the end). The track piece stands on z 0; at the crossing its rail heads must be level with the road, so it is placed lower by its own height, which the script states.

Checks: each pair that is meant to join is placed together in a picture, and a test reads the edge vertices: the same section and the same line positions on both sides of every joint.
