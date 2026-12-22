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
- `CP_TentCabin_01` 3.6 x 2.7 x 2.0, upright walls, mesh windows (thin bars or a see-through swatch), a person stands inside.
- `CP_TentWall_01` canvas wall tent, 3.0 x 2.4 x 2.2, wooden ridge pole, rolled side, stove-pipe ring.
- `CP_TentCollapsed_01` fallen dome, a pole through the cloth; `CP_TentTorn_01` ridge tent with a torn side and one pole down.
- `CP_Tarp_01` lean-to on two poles; `_02` diamond pitch on a ridge rope; `CP_ScreenHouse_01` 3 x 3 x 2.1; `CP_Canopy_01` pop-up 3 x 3 x 2.6, scissor frame.
- `CP_Hammock_01` between two posts, 3.2 long; `_02` without posts (origin between its two rings), with a rain fly.

**Sleeping, 10**: `CP_SleepingBag_01` rolled, `_02` laid out closed (mummy, 1.95 x 0.70), `_03` open, `_04` rectangular; `CP_FoamMat_01` flat, `_02` rolled; `CP_AirMattress_01` 1.9 x 1.35; `CP_Cot_01` 1.9 x 0.7 x 0.42; `CP_CampPillow_01`, `_02` rolled jacket shape.

**Fire, 12**: `CP_FireRing_01` unlit (laid wood), `_02` burning (glow swatches as closed flame solids over logs), `_03` embers, `_04` cold ashes, `_05` ring only; `CP_FireLay_01` tepee, `_02` log cabin, `_03` star; `CP_FireTripod_01` with a hanging pot; `CP_FireGrate_01` folding grill; `CP_FirePit_01` steel park ring with a grate that swings; `CP_MarshmallowStick_01` pair, one toasted. Each fire carries a light and a sound marker.

**Cooking, 14**: `CP_Stove_01` one burner on a canister, `_02` two-burner case with a lid that opens; `CP_GasCanister_01` squat, `_02` green bottle; `CP_CampKettle_01`; `CP_CampPot_01` with bail and lid, `_02` nested set; `CP_FryingPan_01` cast iron, `_02` folding handle; `CP_MessKit_01` open; `CP_EnamelMug_01`, `_02` pair hanging; `CP_EnamelPlate_01` with cutlery; `CP_WaterJug_01` with a tap.

**Light and gear, 18**: `CP_LanternGas_01`, `CP_LanternElectric_01`, `_02` folded; `CP_Headlamp_01`; `CP_Hatchet_01`; `CP_FoldingSaw_01` blade a `hinge`; `CP_Canteen_01`, `_02` metal bottle; `CP_Compass_01` lid a `hinge`; `CP_Map_01` open, `_02` folded; `CP_Binoculars_01`; `CP_TrekkingPoles_01` pair, `CP_WalkingStick_01`; `CP_BearCanister_01`; `CP_Clothesline_01` with towels and pegs; `CP_Carabiner_01`; `CP_TentPegs_01` with a mallet.

**Seats and tables, 9**: `CP_CampChair_01` quad fold, `_02` low, `_03` director's; `CP_CampStool_01` tripod; `CP_LogBench_01`, `_02` split log on two rounds; `CP_FoldingTable_01`, `_02` roll-top; `CP_PicnicTable_01` 1.83 x 1.52 x 0.76, benches 0.45 high.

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
