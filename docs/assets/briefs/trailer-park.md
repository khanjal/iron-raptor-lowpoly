# Trailer park

A small park of mobile homes at the edge of a town: homes one can walk through, a few campers, the park's own fittings and what stands in the yards.
Three groups, one pull request each. US types, invented names, no brands, existing palette colors.

Walk-through buildings are sized for a tall game character (2.3 m high, a capsule of 0.5 m radius), not for the narrow real openings.

## What the library has already, and is not made again

| Wanted | There is | Verdict |
|---|---|---|
| Mobile home | `GB_Trailer_01` and its wrecked version: closed windows, one door, no rooms | stays; the homes below are new ids beside it |
| Chain-link fence and gate | `GR_Fence_ChainLink_01`, `GR_Fence_ChainLink_Gate_01` | enough |
| Propane | `GC_PropaneTank_01` cylinder, `GC_PropaneTank_Large_01`, exchange cages `RS_PropaneCage_01`, `_02` | missing: the pair of tall cylinders beside a home |
| Fire ring, grate | `CP_FireRing_01` to `_05`, `CP_FirePit_01` | enough |
| Camping chairs | `CP_CampChair_01` to `_03`, `CP_CampStool_01` | missing: the webbed folding lawn chair, the molded plastic chair |
| Grill | only fire grates | missing: kettle grill, gas grill, drum smoker |
| Clothesline | `CP_Clothesline_01`, a rope with towels | missing: T posts with clothes, the umbrella dryer |
| Shed | `FM_Shed_01`, planks, not walk-through | missing: a metal garden shed and a barn-roofed one |
| Doghouse | `FM_DogHouse_01` | missing: the run, a plastic igloo-type house |
| Washer, dryer | `GI_Washer_01`, `GI_Dryer_01`, home machines | missing: coin machines |
| Mailbox | `GI_Mailbox_01`, `GT_MailboxPost_01` | missing: a row of them, a cluster unit |
| Tires | `RS_Tire_01` to `_04`, stacks | missing: tire planter, tire swing |
| Drums | rusted drums in containers | missing: the burn barrel |
| Garden gnome | made in the garden yard set | not made here |
| Boom gate | `GR_RailGate_01`, a railroad gate | missing: the park's small one |

## Real numbers

| What | Real | Here | Source |
|---|---|---|---|
| Single-wide | 14 to 18 ft wide, 66 to 80 ft long; older ones 600 to 1,000 sq ft | 4.9 wide (16 ft), 13.4 to 19.4 long | a listing site's size guide |
| Double-wide | 20 to 36 ft wide, 32 to 80 ft long | 8.4 x 16.6 (27.5 x 54 ft) | a dealer's size guide |
| Height over the ground | at most 13 ft 6 in (4.11) on the road | single-wides under 4.3 with the crawl space | the same guide |
| Ceiling | about 8 ft (2.44) | 2.50 | the same guide |
| Crawl space | 28 to 42 in (0.71 to 1.07) | floor 0.95 over the ground, 0.70 clear under it, 0.55 under the beams | a web article |
| Chassis | a pair of steel beams, 8 ft (2.44) apart for a 16 ft home | the same | HUD foundation guide |
| Piers | 5 to 10 ft apart along the beams | about 2.5 m | a maker's guide |
| Outside door | about 0.86 x 1.93 to 2.03 | leaf 1.28 x 2.22, at least 1.20 x 2.20 clear | the game; real size from memory |
| Room door | about 0.61 to 0.76 x 2.0 | leaf 1.06 x 2.20, at least 1.02 clear: a walker 1.0 wide passes | the game; real size from memory |
| Hall | about 0.75 to 0.9 | 1.20 clear | the game; real size from memory |
| Travel trailer | 8 ft wide (2.44), 10 to 11 ft high, 6 ft 6 to 7 ft inside | 2.6 wide, 2.4 inside | makers' data sheets |
| Class C motorhome, 24 ft | 7 ft 6 to 8 ft 6 wide, 11 ft high, 6 ft 8 to 7 ft inside | 2.6 wide, 2.4 inside | makers' data sheets |

Older homes (Forest Service, HUD field study): vertical metal siding, small windows, skirting, a high floor, later aluminum clapboards, coach lamps beside
the door and pitched roofs.

Low-poly examples: none were looked at for this set (only data sheets and size guides). The direction is that of `small-buildings.md`: flat walls, white trim,
large details, a dark roof.

## Group 1: mobile homes

What makes a mobile home of a house: long and narrow, on a skirt over a crawl space, a very low roof, a hitch or its trace at one end, small high windows,
a deck or metal steps that plainly came later. Built on `art/scripts/house_building.py`.

| Id | Outside (m) | Rooms | What makes it that home | Triangles |
|---|---|---|---|---|
| GB_MobileHome_Single_01 | 18.2 x 4.9 | living room, kitchen, bath, a bedroom at each end | 1990s: lap siding, shingled low gable, shutters, a wooden deck with a rail | 8,000 to 14,000 |
| GB_MobileHome_Single_02 | 19.4 x 4.9 | living room, kitchen, hall, three bedrooms, bath | 1970s: ribbed metal in two tones, bowed metal roof, a stripe, metal steps under a small awning, a big end window | 8,000 to 14,000 |
| GB_MobileHome_Single_03 | 13.4 x 4.5 | kitchen at the hitch end, living room, bath, one bedroom | 1950s to 60s, run down: horizontal bands, raised middle roof with small lights, rounded roof edge, hitch still on, a long patio awning on thin posts | 8,000 to 14,000 |
| GB_MobileHome_Double_01 | 16.6 x 8.4 | living room, kitchen, utility room, three bedrooms, two baths | two halves with a seam: low gable along the length, a gabled porch, shutters | up to 17,000 |

### Shared parts

| Part | Size (m) | Where | Attaches to |
|---|---|---|---|
| Floor | slab 0.25 thick, top at 0.95 | whole footprint | on the beams |
| Beams | two, 0.10 wide, 0.15 high, along x | 2.44 apart (double: two pairs) | under the floor, on the piers |
| Piers | two gray blocks, 0.40 x 0.40, from the ground | under the beams, about 2.5 apart | ground, beam |
| Skirt | sheet 0.03 thick with ribs, top rail and foot rail | round the outside, in line with the wall's face less 0.02 | ground, floor's edge |
| Loose panel | 1.20 wide, 0.70 high, hinged at its foot, falls flat outwards; part `SkirtPanel` | back, clear of steps | foot rail |
| Vents | grilles 0.40 x 0.20 | two on each long side | skirt |
| Steps | five risers of 0.19, 0.28 going, 1.4 wide or more | each outside door, after a landing | ground, home |
| Porch light | lamp beside each outside door, a light marker | 1.9 over the floor | wall |
| Air conditioner | 0.60 x 0.40, 0.35 out, 0.12 in, louvred sides, two brackets | the lower half of one bedroom window, a filler panel beside it | sill, sash |
| Meter box | 0.30 x 0.45 with a pipe up to the eave | an end wall | wall |

Windows are see-through; each room except the hall has one. Rooms are empty and have a slot each, named as in the houses.

### Detail

| Part | Home | Size (m) and look | Attaches to |
|---|---|---|---|
| Ribbed walls | Single_02 | upright ribs 0.03 wide, 0.012 proud, 0.20 apart, over both colors, broken at openings, corner strips over the ends | wall face, sunk |
| Banded walls | Single_03 | level laps 0.15 high on the lower color, 0.30 on the upper | wall face |
| Sliding windows | Single_02, Single_03 | flat metal frame 0.05, one upright where the two panes meet, one pane a little behind the other; no glazing bars | reveal |
| Louver windows | Single_03, living room and bedroom fronts | six glass slats, thin level bars | reveal |
| Metal doors | Single_02, Single_03 | flat leaf, one small square pane at eye height, thin edge frame, plain frame 0.06 outside without a cap | doorway |
| Open steps | Single_02 | metal: two side plates, treads with gaps, pipe rails on both sides | landing on four legs |
| Wooden steps | the others | two stringers, thick treads, open risers, rails where there is no deck | deck or a landing on posts |
| Paneling | Single_02, Single_03 | dark wood walls, grooves 0.012 wide as color in the surface, about 0.40 apart | inside walls |
| Door awning | Single_02 | 1.9 wide, 1.2 out, sheet with rolled edge, two braces | wall under the roof edge |
| Patio awning | Single_03 | 6.0 x 2.8, ribbed sheet from 3.44 at the wall to 3.05, scalloped edge, four thin posts on pads | wall, ground |
| Hitch, wheels | Single_03 | tongue (two rails to a coupler) slid in under the kitchen end; two axles with four wheels of 0.34 radius under the back half | beams; seen when the panel is off |
| Rust | Single_03 | streaks below the roof rail and window corners on the upper wall, with a swatch of their own close to the wall's, so that a preset turns them to rust | cut into the wall face |
| Hall windows | Single_02 | two sliders of 0.7 in the back wall by the hall | reveal |

The room slots are the houses' own; kitchen runs and bath fixtures are furniture and are left out. Every home has at least five color presets, sun-faded ones among them; Single_03
also has the worn one with rust.

### Plans

Coordinates between the centre lines of the outer walls (0.20 thick), x along the home, y from the front. Inside walls are 0.12.

**Single_01**, 18.0 x 4.7. Bedroom1 x 0 to 3.6; hall x 3.6 to 6.2, y 0 to 1.36, open to the living room; bath x 3.6 to 6.2, y 1.36 to 4.7; living room x 6.2 to
11.6; kitchen x 11.6 to 14.4 through a 2.6 wide opening; bedroom2 x 14.4 to 18.0 off the kitchen. Front door in the living room, on a deck 3.6 x 2.2; back door in
the kitchen.

**Single_02**, 19.2 x 4.7. Living room x 0 to 5.0, picture window in the west end; kitchen x 5.0 to 8.4 through a 3.0 opening; hall along the back x 8.4 to 15.8, y 3.34
to 4.7, open to the kitchen; off it bedroom2 x 8.4 to 11.2, bath x 11.2 to 13.1, bedroom3 x 13.1 to 15.8; bedroom1 x 15.8 to 19.2 at its end. Front door in the
living room, back door in the kitchen.

**Single_03**, 13.2 x 4.3. Kitchen x 0 to 3.2 with a wide end window; living room x 3.2 to 7.4 through a 2.6 opening; hall along the back x 7.4 to 9.8, y 2.94 to 4.3;
bath x 7.4 to 9.8, y 0 to 2.94; bedroom1 x 9.8 to 13.2. Front door in the living room, back door in the bedroom.

**Double_01**, 16.4 x 8.2. Living room x 5.0 to 11.2, y 0 to 4.72; kitchen behind it, y 4.72 to 8.2, through a 3.4 opening; bedroom1 x 0 to 5.0, y 0 to 4.72; bath
x 0 to 2.6 behind it; utility room x 2.6 to 5.0 off the kitchen, with the back door; hall x 11.2 to 13.3, y 3.4 to 4.72; bedroom2 x 11.2 to 16.4, y 0 to 3.4; bath2
x 11.2 to 13.3, y 4.72 to 8.2; bedroom3 x 13.3 to 16.4, y 3.4 to 8.2.

Colors by role, painted as in the houses: outer walls, second wall color or shutters, trim, roof, front door, skirt, inside walls, room doors, floors. At least five presets each.

## Group 2: campers and the park's fittings (prefix `TP_`)

| Id | Model | Size (m) | Notes, *moving parts* |
|---|---|---|---|
| TP_TravelTrailer_01 | box travel trailer, about 22 ft | 6.6 body, 2.6 wide | enterable, *Door*, step, awning out on its arms, jacks, twin cylinders, hitch |
| TP_TravelTrailer_02 | small 1950s trailer, rounded front and back, two tones | 4.9 body, 2.5 wide | enterable, *Door*, no awning |
| TP_Motorhome_01 | class C, 24 ft, bed over the cab | 7.4 x 2.6 | enterable from the side, open through to the cab, seats, *doors*, wheels |
| TP_Awning_01 | patio awning, freestanding | 3.6 x 2.4 | posts and scalloped edge |
| TP_Carport_01 | metal carport | 3.6 x 6.0 | clear 2.4 |
| TP_HookupPost_01, _02 | metal pedestal; wooden post with box and tap | 1.1 to 1.4 high | *Lid*, sockets under it |
| TP_SewerHose_01 | ribbed hose on its sloping supports, elbow into the ground pipe | 3.0 | |
| TP_SatDish_01, _02 | small dish on a tripod; large mesh dish on a pipe | 0.8; 2.4 | *Dish* turns |
| TP_PropanePair_01 | two tall cylinders on a slab with a regulator | 1.4 high | |
| TP_MailboxRow_01, _02 | eight rural boxes on a plank; metal cluster unit | 2.6; 0.8 wide | *lids, flags; doors* |
| TP_ParkSign_01, _02 | brick base with a board; tall old pole sign with a light box | 3.0; 5.5 high | "Starlite Pines Mobile Home Park", invented |
| TP_BoomGate_01 | post, arm with counterweight, rest post | arm 4.5 | *Arm* |
| TP_ParkBoard_01 | rules board, "Office", "5 MPH" plates | 1.2 | |

## Group 3: yards (prefix `TP_`)

| Id | Model | Notes, *moving parts* |
|---|---|---|
| TP_Pool_01, TP_Pool_02 | above-ground pool 4.6 round, 1.2 high, ribbed wall, water, A-frame ladder, pump and hoses; the same empty and torn | |
| TP_KiddiePool_01 | hard plastic wading pool, 1.5 | |
| TP_Clothesline_01, _02 | T posts with shirts, trousers, a sheet; umbrella dryer | *Dryer* turns |
| TP_KidsBike_01, _02 | 16 in with training wheels; 20 in with a banana seat | *Handlebar, wheels, cranks* |
| TP_Tricycle_01 | steel tricycle | *Handlebar, wheels* |
| TP_BigWheel_01 | low plastic three-wheeler, our own design | *Handlebar, wheels* |
| TP_Slide_01 | small plastic slide | |
| TP_Playset_01 | metal A-frame swing set with two swings and a slide | *swings* |
| TP_Flamingo_01, _02 | plastic flamingo, head up and head down | |
| TP_LawnDeer_01, TP_GazingBall_01, TP_WhirligigDuck_01, TP_WishingWell_01 | lawn ornaments | *wings* |
| TP_TirePlanter_01, _02, TP_TireSwing_01 | painted tire with flowers, cut and turned one; swing on a rope | *swing* |
| TP_LawnChair_01, _02 | webbed folding chair; molded plastic chair | |
| TP_Grill_01, _02, _03 | kettle, gas, drum smoker | *Lid* |
| TP_BurnBarrel_01 | rusted drum with holes, ash and scraps, on blocks | |
| TP_Shed_01, _02 | ribbed metal shed; wooden barn-roofed shed; both enterable | *doors* |
| TP_DogHouse_01, TP_DogRun_01 | molded dome house; chain-link run with a gate and a roof sheet | *Gate* |
| TP_LaundryHut_01 | block hut 5.0 x 4.0, enterable, big window, bench, sign | *Door* |
| TP_CoinWasher_01, TP_CoinDryer_01, TP_SoapVendor_01 | coin machines to stand in it (the hut itself stays empty) | *lids, doors* |

Small things 200 to 1,000 triangles; bikes, machines and sets up to 2,000; campers up to 10,000; sheds and hut up to 6,000.
Each part's size and place is written in the script's docstring before it is built.
