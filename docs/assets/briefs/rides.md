# Street rides: bike, scooters, wheelchair, walker, stroller, leash

What passers-by on a street ride or push. First use: people on the streets of an office game, seen from a cafe window a few meters away and from a high window. Seven models (`art/scripts/rides.py`) and a far version of each (`rides_far.py`, `Far` in the id, for 30 m and more). Two more stand in for the bike and the e-scooter in the street of other times, near versions only (`era_rides.py`): see "Other times".

Already in the library and not repeated: the motorcycle, the gym's scooter board, carts, the dogs.

## Rules for the set

- At most 1,500 triangles (1,700 for the cruiser, whose fenders and tires are round and bright), 150 for a far one. Front -Y, origin on the ground in the middle, real sizes, palette swatches only, no maker's marks.
- Wheels are parts that spin. What steers is one part about its real slanted axis, with its wheel on it. Small front wheels swivel, and trail behind their pin.
- One paintable color each, as on the cars; the far one has the same presets.
- A far one is one mesh, nothing moves. Its wheels are dark gray: what a black tire and a bright rim come to.

## Sizes

| Thing | Real size | From |
|---|---|---|
| City bike, 28 in wheels | wheelbase 1,085-1,105 mm, length 1,780-1,795, stack 625-640, reach 360-385, chainstay 470, seat tube 74°, bar 620 wide | r-m.de, a step-through city bike's geometry table |
| Electric kick scooter | 47.2 x 22.4 x 50 in, deck 20.5 x 6.7 in, 10 in tires, 4.3 in clearance | eridehero.com, a common sharing-type scooter |
| Wheelchair | 42 in long, 26 in wide, seat 19 in, arms 30 in, handles 36 in, toes 8 in | archive.ada.gov, figure A3, adult wheelchair |
| Rolling walker | 23.5 x 25.5 in, handles 31-35 in, 7.5 in wheels | vitalitymedical.com, a standard four-wheeled one; seat height from memory |
| Three-wheeled mobility scooter | 45.25 x 22.25 in, 10 in tires, seat 23.5-25 in up and 17.5-19 in over the floor | vitalitymedical.com, a mid-size one |
| Stroller | 40 x 37.5 x 22.75 in, wheels 7 in front and 10 in rear | rei.com, a full-size one; handle height from memory |
| Leash | 20 mm webbing, hand 0.8 m up, collar 0.52 m up, 1.2 m apart | from memory; the collar fits the library's larger dogs |
| Cruiser bike of the 1950s | 26 x 2 1/8 in white-walled balloon tires, 26 in bar; patented cantilever frame, tank with chrome trim, chrome extra-wide fenders with the lamp built into the front one, chrome bar and rims, leather saddle, chain guard, coaster brake, kickstand, a 3 1/4 in reflector; the tail light was an extra | bikehistory.org, the Schwinn Phantom's pages and the 1955 catalog |

No other artist's low-poly models were looked at, and no picture was saved.

## Parts, and what each is fixed to

Width x height x length in meters; triangles near / far.

| Id | Name | Size | Triangles | Parts | Moves |
|---|---|---|---|---|---|
| `GV_CityBike_01` | City bike | 0.65 x 1.08 x 1.83 | 1,496 / 147 | low double tube from head tube to cranks and seat tube, seat post and sprung saddle on it; stays to the rear axle; chain case on the crank shell; mudguards hung from fork crown and seat tube and stayed to the axles; carrier on seat tube and axle; fork, stem, bar, lamp and basket turn together | Steering 40°, Wheel_Front (on Steering), Wheel_Rear, Crank, Pedal_L/R (on Crank), Kickstand |
| `GV_EScooter_01` | Electric kick scooter | 0.57 x 1.21 x 1.24 | 916 / 110 | battery deck with a grip mat, neck up to the head tube, two arms back to the rear axle; fork, mudguard, stem, bar with two brake levers, display and lamp turn together | Steering 45°, Wheel_Front (on Steering), Wheel_Rear, Kickstand |
| `GV_MobilityScooter_01` | Mobility scooter | 0.58 x 1.09 x 1.20 | 1,372 / 150 | motor box on the rear axle under a cover that is also both mudguards; floor and neck in front; seat on a post, arms from the back; fork, mudguard, tiller, control head, hand loop, lamp and basket turn together | Steering 35°, Wheel_Front (on Steering), Wheel_RL/RR |
| `GV_Wheelchair_01` | Wheelchair | 0.64 x 0.93 x 1.06 | 1,500 / 148 | each side one bent tube (handle, back post, lower rail, front post, seat rail); cross brace, sling seat and back between them; arms with side panels; a lever in front of each big wheel that locks it; footplates on hangers; wheels with push rims on stub axles | Caster_L/R, Wheel_FL/FR (on them), Wheel_RL/RR |
| `GV_Rollator_01` | Rolling walker | 0.56 x 0.89 x 0.63 | 1,136 / 150 | each side a long tube from grip to front caster and a rear leg off it; seat on rails between, pouch under it, back strap in front, brake levers with cables to a shoe over each rear wheel | Caster_L/R, Wheel_FL/FR (on them), Wheel_RL/RR |
| `GV_Stroller_01` | Baby stroller | 0.57 x 1.07 x 0.98 | 1,110 / 148 | one tube from caster over the handle to caster, rear legs to the axle; seat unit on two brackets, hood on its sides, bumper bar; basket on the lower rails | Caster_L/R, Wheel_FL/FR (on them), Wheel_RL/RR |
| `GD_DogLeash_01` | Dog leash, held | 0.02 x 0.34 x 1.28 | 240 / 62 | webbing 20 mm wide, hand loop sewn to it, swivel and snap hook |  |
| `GV_CruiserBike_01` | Cruiser bike, 1950s | 0.66 x 1.08 x 1.81 | 1,680 / none | top and lower tube sweep back from the head to the seat tube, where the lower one parts and runs on to the rear axle; tank between them; down tube, chain stays; bright fenders hung from frame and fork crown, stayed to the axles; guard over the chain, sprocket on the crank; sprung saddle; fork with truss rods, bullet lamp on the fender, stem and swept bar turn together; plain red reflector behind | Steering 40°, Wheel_Front (on Steering), Wheel_Rear, Crank, Pedal_L/R (on Crank), Kickstand |
| `GV_HoverScooter_01` | Hover scooter, neon future | 0.57 x 1.09 x 1.24 | 696 / none | board on two lift pads, a strip of light under it and a line low on each side, grip mat, tail fins with the red lamp between them, neck up to the head tube; stem with a line of light, lamp, bar and screen turn together | Steering 45° |

`Steering` turns both ways by its limit, positive to the model's left.

## Where people go

Slots in each model's `interactions.json`, like the cars': `Seat_1` (hips, 8 cm over the cushion; 5 cm for the child in the stroller), `Hand_L`, `Hand_R` (middle of the closed hand), `Foot_L`, `Foot_R` (under the sole). A slot with a `part` rides on it: the bike's feet on the pedals, a rider's hands on `Steering`. Whoever pushes the walker, the stroller or the wheelchair stands behind (+Y) with hands on the grips. Who rests on the walker looks back (`facing` 180). The wheelchair's hand slots are the pusher's. The leash has `Hand` and `Collar`: a game turns and stretches it between the two.

## Other times

`GV_CruiserBike_01` takes the place of `GV_CityBike_01`, `GV_HoverScooter_01` that of `GV_EScooter_01`: same origin, facing, part names and places for hands, hips and feet, held by `test_a_rider_fits_what_stands_in`. What differs:

- The cruiser's wheels have a radius of 0.330 m (city bike 0.350), 0.560 m in front of the middle and 0.550 m behind it.
- The hover scooter has no wheels and no stand. Its lowest part is 11 cm over the ground, the top of the board 20 cm (feet at 0.203 m, the e-scooter's at 0.173).
- The cruiser follows no one make: a rigid fork with truss rods (no spring fork) and a lamp, tank and fenders as several had; no carrier, no name. The hover scooter is invented.
- Nothing lit at the back of the cruiser: the reflector is the plain swatch `book_red`. The hover scooter's lamps are `glow_warm` in front, `glow_red` behind, its lines `glow_cyan`.

## Choices and limits

- A three-wheeled mobility scooter, because its tiller turns the wheel directly; the four-wheeled kind steers by rods.
- Pedals have to be turned back as the crank turns, to stay level.
- The bike has a closed chain case, so no chain is modeled. Brake cables only on the walker.
- The e-scooter's stand and the bike's are folded up; folded down they reach the ground while the vehicle is upright.
- Nothing folds (walker, wheelchair, stroller, scooter stem).
- The leash is a fixed curve: stretched much beyond a quarter, its loop and hook stretch too. A leash that swings has to be drawn by the game.
- The stroller is empty.
- Thin tubes cover two pixels at 30 m, so the far ones are held to looser limits than the cars' (`tests/test_rides.py`).
