# Camping and fishing gear (issue 137)

A campsite a person can walk through: shelters to enter, a fire in every state, cooking and light, seats, fishing gear and the site's own fixtures. Generators, one per family: `art/scripts/camp_shelter.py`, `camp_sleep.py`, `camp_fire.py`, `camp_cook.py`, `camp_gear.py`, `camp_seats.py`, `camp_fishing.py`, `camp_site.py`, with shared cloth, pole and folding-frame shapes in `camp_lib.py`. Ids start with `CP_`, types `camping/<group>/<kind>`. No weapons. Origin on the floor, front -Y (a tent's door faces -Y); hand tools lie flat.

Sizes are the usual catalogue sizes from general knowledge, except the ones that matter for fit, looked up in December 2026 in outdoor shops' listings and makers' pages (REI, MSR, Coleman, Eureka, ALPS, Kamp-Rite) and shop guides:
- two-person backpacking dome: floor 88 x 52 in (2.24 x 1.32), peak 40-43 in (1.02-1.09). Ours is the roomier car-camping dome, square and 1.3 high, so two bags lie side by side with space to kneel;
- mummy bag about 72 x 26 in (1.83 x 0.66), rectangular 75 x 33 in (1.90 x 0.84), rolled about 0.36-0.46 x 0.20-0.23 (one little-known guide for the lengths, so taken as typical, not exact);
- folding quad chair: seat 17-19.5 in (0.43-0.50) high, whole chair about 34-36 wide, 20-25 deep, 36-38 high in (0.88 x 0.60 x 0.93); a low chair's seat from 5 in (0.13) up;
- 6 ft picnic table: 72 x 60 in footprint (1.83 x 1.52), top 30 in (0.76), top 28-30 in wide, bench 17-18 in (0.43-0.46).

## Already on the site, reused in the campsite and not built again
Backpack, flashlight, thermos, cooler, picnic basket, axe, firewood stacks, `NT_LogPile_*`, rope coil (`GT_RopeCoil_01`), first-aid kit (`GD_FirstAidKit_01`), outhouse (`FM_Outhouse_01`, whose door already swings), three-legged stool, kerosene lamp, handsaw. The kitchen kettle, pot and mug are indoor ones: the camping ones below are other objects (bail handles, enamel with a dark rim, blackened foot).

## Members (size w x d x h or length, m)
**Shelter, 14** (cloth at least 5 mm thick and closed, hollow, floor sheet inside, poles visible; doors `hinge` flaps that roll or swing, and one `slide` zip pull)
- `CP_TentDome_01` closed, 2.2 x 2.2 x 1.3, crossed bent poles, room for two bags; `_02` with a porch fly, 3.0 long.
- `CP_TentRidge_01` A-frame, 2.1 x 1.5 x 1.2, two flaps (a small one: a bag lies the long way), guy lines and pegs; `CP_TentSolo_01` low one-person, 2.2 x 0.9 x 0.95.
- `CP_TentCabin_01` 3.6 x 2.7 x 2.25, upright walls, mesh windows (a see-through swatch), a person walks in.
- `CP_TentWall_01` canvas wall tent, 3.0 x 2.4 x 2.2, wooden ridge pole, rolled side, stove-pipe ring.
- `CP_TentCollapsed_01` fallen dome, a pole through the cloth; `CP_TentTorn_01` ridge tent with a torn side and one pole down.
- `CP_Tarp_01` lean-to on two poles; `_02` diamond pitch on a ridge rope; `CP_ScreenHouse_01` 3 x 3 x 2.1; `CP_Canopy_01` pop-up 3 x 3 x 2.6, scissor frame.
- `CP_Hammock_01` between two posts, 3.2 long; `_02` strapped between two slim tree trunks, with a rain fly.

**Sleeping, 10**: `CP_SleepingBag_01` rolled, `_02` laid out closed (mummy, 1.95 x 0.70), `_03` open, `_04` rectangular; `CP_FoamMat_01` flat, `_02` rolled; `CP_AirMattress_01` 1.9 x 1.35; `CP_Cot_01` 1.9 x 0.7 x 0.42; `CP_CampPillow_01`, `_02` rolled jacket shape.

**Fire, 12**: `CP_FireRing_01` unlit (laid wood), `_02` burning (glow swatches as closed flame solids over logs), `_03` embers, `_04` cold ashes, `_05` ring only; `CP_FireLay_01` tepee, `_02` log cabin, `_03` star; `CP_FireTripod_01` with a hanging pot; `CP_FireGrate_01` folding grill; `CP_FirePit_01` steel park ring with a grate that swings; `CP_MarshmallowStick_01` pair, one toasted. Each fire carries a light and a sound marker.

### Fire: parts (part, size in m, where, attaches to)
All stand on z = 0. Flames are glow_amber and glow_red (there is no yellow or orange glow swatch). Each fire but the tripod, grill and sticks carries `Light_Fire` and `Sound_Crackle` (`working: false` on the cold and empty rings).

| Model | Part | Size | Where, and what it touches |
|---|---|---|---|
| all FireRing | ring of 11 stones (12 on `_05`), inner faces sooty | each 0.22-0.32 wide, 0.13-0.18 deep, 0.10-0.20 high | round a circle whose radius follows from the stones, each about 24 mm into the next, feet cut flat on the floor; 0.92-1.0 across |
| FireRing_01 | tinder lump and six blades | 0.16 across | floor, middle |
| | 7 split sticks | r 0.022, 0.30 high | feet on a 0.22 circle, tops touching each other over the tinder |
| FireRing_02 | charred bed, 9 ember lumps; 9 twisted flame tongues (3-5 sided) | bed r 0.26; tongues 0.12-0.50 high, half width 0.03-0.105 | bed on the floor; tall tongues in the middle leaning one way, small ones between the logs |
| | 4 logs, charred in the middle | r 0.043, 0.49 long | two on the floor at x = +-0.13, two across on top of them, 7 mm into them |
| | 7 flame tongues | 0.19-0.56 high | rise from the bed between the logs, widest low |
| FireRing_03 | ash mound; 34 coals with glowing faces; 3 charred stubs | mound r 0.30, 0.075 high; coals 0.06-0.08; stubs r 0.037 | coals heaped on the mound, stubs lying at random on them |
| FireRing_04 | ash mound; 4 charred stubs; 8 lumps | mound r 0.29, 0.085 high | stubs lie on the mound and floor |
| FireLay_01 | tinder; 5 twigs; 8 split sticks | sticks r 0.028, 0.46 high | two cones, tops touching, feet on circles of 0.14 and 0.29 |
| FireLay_02 | tinder; 6 twigs; 4 courses of 2 sticks | sticks r 0.033, 0.54 long | courses crossed, each 9 mm into the one below; kindling inside |
| FireLay_03 | tinder; 6 twigs; 6 logs | logs r 0.05, out to 0.63 | flat on the floor, inner ends against the kindling |
| FireTripod_01 | 3 poles | r 0.02, 1.40 high | feet on a 0.52 circle, passing side by side at 1.20 |
| | 3 turns of rope and a strap | rope r 0.009 | round all three poles; strap hangs under the middle |
| | 9 chain links | 0.053 long | first hooks over the strap, each through the next |
| | black pot, ears, bail | r 0.125, 0.15 high | bail caught in the last link; bottom about 0.42 up |
| FireGrate_01 | frame and 13 bars | 0.60 x 0.38 at 0.23 | on the legs' pivot bars |
| | `LegLeft`, `LegRight` (hinge about y, 90 degrees) | U legs 0.22 long | pivot bars in blocks under the frame's ends; fold inward under the grate |
| FirePit_01 | ring wall with draught slots and lip; 4 tabs and bolts; ash bed | r 0.435, 0.29 high, wall 15 mm | floor; the ash reaches into the wall all round |
| | ash bed, lumps | r 0.34 | inside |
| | post and 2 brackets | 0.36 high | behind the wall, bracketed to it |
| | `Grate` (hinge about z, 110 degrees) | 0.54 x 0.47 at 0.33 | collar on the post's shoulder, above the rim |
| MarshmallowStick_01 | 2 sticks with a peeled grip and a side twig; 2 marshmallows | 0.80 long; marshmallow r 0.022, 0.048 long | lie on the floor; each tip through its marshmallow |

**Cooking, 14**: `CP_Stove_01` one burner on a canister, `_02` two-burner case with a lid that opens; `CP_GasCanister_01` squat, `_02` green bottle; `CP_CampKettle_01`; `CP_CampPot_01` with bail and lid, `_02` nested set; `CP_FryingPan_01` cast iron, `_02` folding handle; `CP_MessKit_01` open; `CP_EnamelMug_01`, `_02` pair hanging; `CP_EnamelPlate_01` with cutlery; `CP_WaterJug_01` with a tap.

### Cooking: parts (part, size in m, where, attaches to)
Vessels are hollow with a wall that shows at the rim; blackened feet, dark rims and labels are colours.

| Model | Part | Size | Where, and what it touches |
|---|---|---|---|
| Stove_01 | squat canister | 0.11 across, 0.096 to the collar | floor |
| | valve, neck, burner head | 0.07 head, top 0.162 | stacked on the collar |
| | wire key; 3 folding supports | tips at 0.19, 0.075 out | into the valve body |
| Stove_02 | case on 4 feet, hollow | 0.56 x 0.34 x 0.10 | feet on the floor |
| | 2 burners, grate wires | grate at 0.094 | burners on the case floor, wires end in the walls |
| | 2 knobs, latch | | front wall |
| | fittings: a flame light at each burner, its knob the switch (Stove_01: flame and valve); no power trait | | |
| | `Lid` (hinge about x, -105 degrees, exported open) | 0.56 x 0.34 x 0.04 | two knuckle pairs along the back edge |
| GasCanister_01 | canister and cap | 0.11 x 0.107 | floor |
| GasCanister_02 | foot ring, bottle, collar, valve | 0.075 x 0.26 | floor |
| CampKettle_01 | body, lid and knob | 0.21 across, 0.19 | floor; lid on the rim |
| | open spout; 2 ears; bail and grip | bail top 0.26 | spout into the wall, bail ends in the ears |
| CampPot_01 | pot, lid and knob, ears, bail and grip | r 0.11, 0.14; bail top 0.26 | as the kettle |
| CampPot_02 | 3 open pots | r 0.115, 0.09, 0.066 | each stands on the floor of the one outside it |
| | the big pot's lid | r 0.118 | floor beside them |
| FryingPan_01 | pan with 2 pour lips; handle; helper tab | r 0.14, 0.05; handle to 0.29 | handle and tab into the wall |
| FryingPan_02 | pan; 2 lugs; `Handle` (hinge about y, 176 degrees) | r 0.117, 0.041 | handle pivots in the lugs, folds in over the pan |
| MessKit_01 | deep oval pan and bail; lid pan and folded-out handle; cup; fork; spoon | about 0.49 x 0.27 x 0.06 | laid out on the floor |
| EnamelMug_01 | mug and ear | r 0.043, 0.085 | floor |
| EnamelMug_02 | wooden foot, post, 2 pegs; 2 mugs | post 0.40 | each mug's ear over its peg |
| EnamelPlate_01 | plate; fork, knife, spoon | plate r 0.13 | all on the floor |
| WaterJug_01 | jug, handle, cap, tap and lever | 0.30 x 0.30 x 0.41 | tap into the front wall low down |

**Light and gear, 18**: `CP_LanternGas_01`, `CP_LanternElectric_01`, `_02` folded; `CP_Headlamp_01`; `CP_Hatchet_01`; `CP_FoldingSaw_01` blade a `hinge`; `CP_Canteen_01`, `_02` metal bottle; `CP_Compass_01` lid a `hinge`; `CP_Map_01` open, `_02` folded; `CP_Binoculars_01`; `CP_TrekkingPoles_01` pair, `CP_WalkingStick_01`; `CP_BearCanister_01`; `CP_Clothesline_01` with towels and pegs; `CP_Carabiner_01`; `CP_TentPegs_01` with a mallet.

### Light and gear: parts (part, size in m, attaches to)
Everything stands or lies on z = 0; hand tools lie flat with their profile up. Glass is `clear_glass`; dials, map and lens glints are colour in the surface.

| Model | Parts |
|---|---|
| LanternGas_01 | tank r 0.085 x 0.075 with pump, filler and valve knobs; collar on the tank; burner tube and hanging mantle inside a glass globe r 0.064 (z 0.09-0.21); 4 cage wires from the tank into the vented cap r 0.095; bail into the cap, top 0.35. Light |
| LanternElectric_01, _02 | base r 0.062 x 0.05 with a button; LED column inside a globe r 0.048; 4 posts; cap; bail. `_01` 0.26 tall, `_02` globe retracted, bail folded flat on the cap. Light; its button the switch |
| Headlamp_01 | band loop 0.17 x 0.20 x 0.022; lamp box on its front; lens in the box; button on top. Light; the button on top the switch |
| Hatchet_01 | head 0.14 x 0.03 with a flared, ground edge; curved handle 0.39 through its eye; grip wrap at the end |
| FoldingSaw_01 | two grip plates with a spine and butt block between them; rivet; `Blade` (hinge about z, 180) 0.20 toothed, folds into the slot |
| Canteen_01, _02 | flat round bottle in a cover r 0.09, neck, cap, edge strap; `_02` turned steel bottle r 0.038 x 0.26 with a loop cap |
| Compass_01 | hollow case r 0.033 x 0.016, dial inside, thumb ring, `Lid` (hinge about x, -120, exported open) |
| Map_01, _02 | folded sheet 0.60 x 0.42 with soft ridges, land, water, wood and path blocks; `_02` three leaves 0.12 x 0.21 with a map cover |
| Binoculars_01 | two barrels: objective r 0.032, prism housing, eyepiece and cup; bridge and focus wheel; lens discs |
| TrekkingPoles_01, WalkingStick_01 | pair 1.18 long: grip, wrist loop, two shaft sections, basket, tip; stick 1.35 with leather loop and ferrule |
| BearCanister_01 | barrel r 0.115 x 0.31, screw lid with three coin locks, label band |
| Clothesline_01 | two posts 1.5 tall wedged with stones, sagging cord tied round them, 2 towels folded over it, pegs |
| Carabiner_01 | D frame 0.07 x 0.11, `Gate` (hinge about z, 30) |
| TentPegs_01 | 5 hooked pegs side by side; mallet: rubber head r 0.04, wooden handle |

**Seats and tables, 9**: `CP_CampChair_01` quad fold, `_02` low, `_03` director's; `CP_CampStool_01` tripod; `CP_LogBench_01`, `_02` split log on two rounds; `CP_FoldingTable_01`, `_02` roll-top; `CP_PicnicTable_01` 1.83 x 1.52 x 0.76, benches 0.45 high.

### Seats and tables: parts (part, size in m, attaches to)
Crossing tubes of a folding frame pass side by side and are joined by a pivot bolt; cloth is 6 mm thick, closed and sags.

| Model | Parts |
|---|---|
| CampChair_01 | 4 rubber feet; X pairs front, back and both sides into feet and corner joints; seat sling between the joints (middle 0.43); back posts with a back panel (to 0.93); arm posts, cloth arms |
| CampChair_02 | side X pairs with crossbars; seat sling (middle about 0.24); back posts and panel; wooden arms |
| CampChair_03 | director's: floor runners, uprights, wooden arm boards; X boards front and back; seat rails with canvas (middle 0.44); back band |
| CampStool_01 | three legs passing side by side at 0.25 inside a ring; triangle seat on their tops (middle 0.44) |
| LogBench_01, _02 | log 1.6 x 0.54 flattened to a seat at 0.45; split half log 1.5 on two sawn rounds, seat 0.46 |
| FoldingTable_01, _02 | top 0.90 x 0.60 at 0.70 on two end X frames with a stretcher; `_02` slats on two rails on front and back X frames, 0.65 |
| PicnicTable_01 | 1.83 x 1.52 x 0.76: five top planks, two bench planks at 0.45, two end frames (splayed legs, bench bearer, top cleat) and braces |

**Fishing, 11**: `CP_FishingRod_01` spinning, `_02` fly, `_03` cane with a bobber; `CP_TackleBox_01` lid and trays open; `CP_LandingNet_01`; `CP_BaitBucket_01`; `CP_Creel_01` lid opens; `CP_RodHolder_01` bank stick; `CP_Lures_01` set; `CP_Paddle_01`; `CP_LifeJacket_01`.

**Site, 11**: `CP_SitePost_01` with number, `_02` without; `CP_TrailSign_01` arrow, `_02` two boards, `_03` low routed board (all blank); `CP_InfoBoard_01` roofed, blank sheets; `CP_FoodLocker_01` steel, two doors open; `CP_TentPad_01` 3.6 x 3.0 timber edge and gravel; `CP_TrailMarker_01` blazed post; `CP_WaterTap_01` standpipe; `CP_TrailCamera_01` strapped to a post.

99 models. Colour templates: tents and bags (orange, green, blue, tan canvas, grey), enamel (blue, white, red, green), chairs (blue, red, green, plaid is not attempted), timber (new, weathered).

## Hard points to get right
- **Fit is a test**: a laid-out bag fits in every tent (two in the dome), a 1.75 m person stands in the cabin and wall tents, passes under the canopy, and a chair's seat is 0.43-0.48 high (low chair 0.25). Doors and lids are checked shut and open.
- Cloth sags between poles and is tight at seams; guy lines run from the cloth to a peg in the ground, never into the air.
- A folding frame's crossing tubes pass each other side by side, joined by a pivot, not through each other.
- Fire glows in the surface colours; charred wood is colour, ash is a low mound.
- Stitching, zips, logos and dials are colour in the surface.

## Campsite picture
A scratch scene of about 12 x 10 m made only from the site's models: two tents on grass, a burning ring with log benches and chairs, tripod, cooking corner on a picnic table, clothesline, tackle and rods by a log, food locker, sign, boulders, ferns and grass patches. Prints the instances and triangles. Judged from eye height and from above.

## Parts: shelter (`camp_shelter.py`)
Metres, door toward -Y, ground z = 0. Every cloth piece is one closed sheet (tents 8 mm, flaps 6 mm), so seams cannot open; flaps lie 0.4 mm into the wall they close. Every guy is a cord from the cloth or a pole to a peg's head.

| model | part | size / position | attaches to |
|---|---|---|---|
| TentDome_01 | fly and walls, one sheet; floor tray | ring half-width 1.09 cos(t)^0.85, height 1.26 sin(t)^0.95; side panels drawn in 11%; a trapezoid doorway in the curved front | floor slab 1.2 cm inside the foot of the walls |
| | 2 poles, r 0.012 | corner to corner over the apex, the second 2 cm higher (top 1.30) | 9 mm outside the corner seams |
| | 4 corner cords and pegs; `Door` (curved panel between two straight seams, on a tilted hinge 2.8 cm outside its left edge, -120) | | pole feet; curved flap over the opening |
| TentDome_02 | the dome, centre y = +0.4; porch fly; porch hoop | hoop 1.8 wide, 1.25 high at y = -1.5 | fly from the dome's front poles to the hoop; `Door` -54 (the porch fly limits it) |
| TentRidge_01 | slopes and end walls, one sheet | half-width 0.75, ridge 1.17, length 2.1; doorway 0.6 x 0.98 | floor slab inside |
| | 2 A pole pairs; apex guys; corner pegs; `DoorLeft`, `DoorRight` (hinge z at the outer sides, 105) | poles 2.2 cm apart in y, side by side | along the end walls' edges, crossing at the ridge |
| TentSolo_01 | tunnel sheet with both ends; 3 hoops; `Door` (-105) | sections: 0.9 x 0.92 front, 0.86 x 0.78 middle, 0.78 x 0.55 back, 2.2 long | hoops on the seams; guys from the front shoulders and the back |
| TentCabin_01 | walls and hip roof, one sheet; floor; mesh window in the door | 3.6 x 2.7, eave 1.9, ridge 2.25 from x -0.9 to 0.9 | windows 0.7 x 0.55 (sides 0.9), sill 0.85 |
| | 4 corner poles, eave rails, hips, ridge; 4 guys | r 0.015-0.02 | outside the roof and corner seams |
| | mesh panels in a tan surface frame, one seam on the sides | `clear_brown`, 5 mm | edges 1.2 cm into the cloth round the hole |
| | `Door` 0.93 x 1.85 (-105), clear doorway 0.92 x 1.84; `ZipPull` (slides 1.65 up, rides on Door) | | hinge at the left jamb; pull on the free edge |
| TentWall_01 | walls 1.0, roof to 2.2, gables; floor boards colour | 3.0 x 2.4; clear doorway 0.8 x 1.82 between two posts; opening in the +X wall 1.2 x 0.8 | |
| | ridge pole (wood r 0.048), back upright, 2 front posts beside the door with braces to the ridge, rolled side and 2 ties, stove collar on the -X slope | roll r 0.062 above the opening | ridge under the roof seam; roll on the wall |
| | `DoorLeft`, `DoorRight` 0.4 wide (105); 5 guys | | jambs; eaves |
| TentCollapsed_01 | folded sheet, floor, broken pole, pole across, 3 cords | 2.4 x 2.1, humps to 0.5 | pole up through the highest fold |
| TentTorn_01 | ridge sheet with the back sunk to 0.38, a hole in the -X slope, the torn piece | as the ridge tent | the piece hangs from the hole's upper edge |
| | front A poles, two loose back poles, `DoorRight` only | | back poles from the sunk end to the ground |
| Tarp_01 | tarp; 2 poles; 4 guys, 3 pegs | 2.4 wide, 1.7 high in front, to the ground 2.0 back, sag 9 cm | corners through the pole tops |
| Tarp_02 | 2 triangle wings; ridge rope; 2 poles; 4 guys | ridge 1.45, side corners 0.32 high at x = 1.2 | cloth rides on the rope |
| ScreenHouse_01 | corner and door posts, eave tubes, low skirt, mesh, peaked roof, floor; `Door` (-100), 0.84 wide, its stiles just short of the jamb posts, 4 mm clear of the floor and the eave tube | 2.94 square, eave 1.85, peak 2.1 | roof on the eave tubes; two knuckles hang the door on the left jamb |
| | `Door` 0.86 x 1.78 (-100): frame, kick panel, mesh, handle | | hinge beside the left door post |
| Canopy_01 | 4 legs on foot plates, 4 scissor sides with pivots, 4 rafters, top with valance | 2.94 square, valance foot 1.85, peak 2.58 | crossing tubes 1.6 cm apart on a pin |
| Hammock_01 | sling, 2 posts with collars, eyes and ropes | posts at x = +-1.54, 1.36 high; sling low point 0.45 | ropes from the gathered ends to the eyes |
| Hammock_02 | sling, 2 trunks with branch stubs, 4 straps, ropes, ridge line, diamond fly, 4 cords | trunks at x = +-1.66, 2.0 high, on the floor (origin midway); sling 0.45 to 0.93, straps at 1.17 and 1.61, fly ridge 1.62, sides to 1.35 | ropes and cords into the lower straps, ridge line into the upper ones |

## Parts: sleeping (`camp_sleep.py`)
Bags lie along Y with the head toward -Y; rolls lie along X.

| model | part | size / position | attaches to |
|---|---|---|---|
| SleepingBag_01 | roll with turns coloured on its ends; 2 straps and buckles | 0.42 long, r 0.11 | straps round the roll |
| SleepingBag_02 | one quilted loft; lined hood and dark opening in the surface | 0.70 x 1.95 x 0.15 | floor |
| SleepingBag_03 | pad with lining up; quilted top from y -0.2; turned corner; hood | 0.70 x 1.95 | each lies on the pad or the top |
| SleepingBag_04 | one quilted loft, red head end | 0.84 x 1.90 | floor |
| FoamMat_01 | ridged slab | 0.56 x 1.84 x 0.022 | floor |
| FoamMat_02 | 3-turn spiral sheet; 2 straps and buckles | 0.56 long, r 0.09 | straps follow the outer turn |
| AirMattress_01 | 6 air tubes and side walls, one loft; valve | 1.35 x 1.92 x 0.21 | valve in the foot end |
| Cot_01 | 2 rails, 2 end bars, 3 leg pairs with pins and feet, bed | rails at x = +-0.33, top 0.42; legs side by side 2.4 cm apart | bed edges inside the rails |
| CampPillow_01 | loft with piped seam and dimple | 0.46 x 0.32 x 0.11 | floor |
| CampPillow_02 | rolled jacket loft; sleeve and cuff | 0.44 long | sleeve wrapped on the front |

## Parts: fishing (`camp_fishing.py`)
Hand things lie along X. Front is -Y. Line is a closed tube of 5 mm.

| model | part | size / position | attaches to |
|---|---|---|---|
| FishingRod_01 | blank (tapered), cork grip, 5 guides under it, spinning reel (foot, body, spool, bail, crank), line and lure | 1.9 long; rests on the bail and the tip | guides touch the blank; line runs from the spool through them |
| FishingRod_02 | blank, grip, fly reel (2 plates, spool, pillars, knob), 7 snake guides, line | 2.6 long | reel under the butt end |
| FishingRod_03 | cane with nodes, line on the ground, red and white bobber, hook | 2.4 long, flat | line tied at the tip |
| TackleBox_01 | hollow box, latch; `Lid` (hinge x, exported open) with handle; `Tray` (slides 6 cm up, exported up) with arms; lures, spools | 0.44 x 0.24 x 0.19 | tray arms against the end walls |
| LandingNet_01 | handle with grip, oval hoop, bag of cords: 12 down, 3 round | hoop 0.52 x 0.40 at 0.27 high | the bag's foot and the grip on the ground |
| BaitBucket_01 | hollow pail, soil, worms, 2 ears, bail and grip | r 0.135, 0.24 high | bail ends in the ears |
| Creel_01 | hollow woven basket, fish; `Lid` with slot (hinge x); leather strap | 0.34 x 0.2 x 0.22 | hinge at the back rim; strap from the back corners |
| RodHolder_01 | spike, collar, stem, forked rest | 0.62 high | pointed foot on the ground |
| Lures_01 | wooden board with spoon, spinner, plug, worm, bobber, hooks | 0.34 x 0.22 | all lie on the board |
| Paddle_01 | T grip, shaft, blade | 1.45 long, flat | |
| LifeJacket_01 | hollow foam vest: front panels, back, arm holes, shoulder straps; 3 buckled belts | 0.43 x 0.25 x 0.5, standing | belts across the front opening |

## Parts: site (`camp_site.py`)
Front -Y, ground z = 0. Signs are blank; arrows come from the board's shape.

| model | part | size / position | attaches to |
|---|---|---|---|
| SitePost_01 / _02 | chamfered post; _01 a plate with a painted 7, _02 a painted band | 0.12 x 0.12 x 1.0 | plate sunk into the front |
| TrailSign_01 / _02 | post; one arrow board, or two pointing opposite ways; bolts | post 1.35; boards 0.72 x 0.18 | boards on the post's front |
| TrailSign_03 | 2 short posts, board with a routed border | 1.15 x 0.55 | board across the posts |
| InfoBoard_01 | 2 legs, board, frame, blank sheets as colour, gable roof | 1.7 x 0.5 x 2.1 | legs from the ground into the roof |
| FoodLocker_01 | hollow steel case on 4 feet, shelf, centre post; `DoorLeft`, `DoorRight` (hinge z, 110) with latches | 1.2 x 0.76 x 0.95 | knuckles at the outer edges, each door turning about their middle |
| TentPad_01 | 4 timbers, gravel fill in large two-grey facets, corner spikes, 20 pebbles; 692 triangles | 3.6 x 3.0 x 0.1; top within 1.5 cm, every tent to 3.6 x 2.7 fits | gravel to the timbers, pebbles sunk in it along them |
| TrailMarker_01 | post with cap and a painted blaze | 0.1 x 0.1 x 1.1 | |
| WaterTap_01 | wooden post, standpipe, 2 straps, tap, handle, drain base with grate; water sound at the spout, the handle its switch, trait noisy | 0.9 high | straps round the pipe into the post |
| TrailCamera_01 | cut trunk, camera case, lens, sensor, strap round the trunk; traits power, possess | 1.2 high, camera at 0.9 | strap through the case's back |
