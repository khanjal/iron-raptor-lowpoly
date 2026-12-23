# Campground buildings

Walk-through buildings for a game map: ranger cabin, fire lookout, bathhouse, picnic pavilion. Same code and promises as `small-buildings.md`, but sized for
a player capsule of radius 0.5 m, 1.8 m tall: every doorway at least 1.20 x 2.20 m clear with the leaf open, steps at most 0.20 m, rooms unfurnished (slots).

## GB_RangerCabin_01

A one-storey ranger station of stacked round logs. Recognisable: pale chinking between the logs, log ends crossing past the corners, a gable roof in green
with a porch along the whole front on log posts, a stone chimney on one gable end, a brown sign with cream letters. Sizes are typical ones from
memory, not from a measured source.

| Part | Size (m) | Where | Attaches to |
|---|---|---|---|
| Walls | 9.0 x 6.6 (centre lines), 0.20 core, floor 0.36, ceiling 2.6 | | stone base |
| Logs | courses 0.24, 0.07 proud of the core | all four walls and gable ends | wall core, sunk 0.01 |
| Log ends | radius 0.11, 0.25 past the corner; side walls half a course lower | four corners | wall logs |
| Roof | ridge along x, rise 0.55 per 1, overhang 0.6 | | walls |
| Porch | deck 2.4 deep at floor height, posts radius 0.11 at x 0, 3.35, 5.65, 9.0, rail 0.9 | front | base, main eave (roof 0.12 per 1) |
| Steps | two risers of 0.18, 2.0 wide; back stoop 1.8 wide, 1.5 deep | front bay, back door | ground, deck |
| Chimney | irregular coursed stone in three tones, a few corner stones 0.025 proud; 0.55 out and 1.6 wide below 1.9 m, 0.42 x 1.0 above, 0.6 over the ridge, stone cap with a flue | west gable | base, wall |
| Fireplace | stone breast 0.45 out, 1.5 wide; opening 0.8 x 0.8, dark firebox, logs; flames are an option (group Fire: Out, shown first, or Burning), and the light and crackle go with them; log mantel radius 0.1; chimney breast to the ceiling; hearth slab | office, west wall | wall, floor |
| Sign | 2.2 x 0.36, "RANGER STATION" and a pale border in the face, bottom 2.26 over the deck | front of the porch eave over the steps | two iron straps |
| Boards | walls of office and bunk room in two wood tones, 0.29 high; floors in two close browns, 0.2 wide; bath plain |
| Ceiling | boards 0.25 wide in two tones a little darker than the walls; four beams 0.14 x 0.18 across the office, underside 2.42 over the floor, clear of the chimney breast | office, bunk room | ceiling slab, walls | inside | surface colour |
| Doors | leaf 1.28 x 2.22: front, back, bunk room, bath | | frames |
| Windows | picture 1.8 x 1.35; others 0.7 to 1.2 wide; see-through; trim 0.085 proud | | walls |
| Rooms | office 5.4 x 6.4, bunk 3.4 x 3.5, bath 3.4 x 2.8; fireplace slot before the hearth | | |

Budget: 15,500 triangles. Paints: roof green, brown or rust; logs honey, dark or grey.

Every fireplace in these buildings (the pavilion's too) shows its flames as that `Fire` option, hidden at first.

## GB_LookoutTower_01

A US forest fire lookout: a glazed cab on a braced timber tower, a catwalk all round, shutters propped level over the windows, a hipped roof with a
lightning rod. Sizes are typical ones from memory, not from a measured source.

| Part | Size (m) | Where | Attaches to |
|---|---|---|---|
| Legs | 0.35 square at x, y = +-2.0, footings 0.6 square | ground to 8.75 | footings, deck beams |
| Girts, braces | girts at 2.2, 4.4, 6.6, 8.58; an X in each bay of the four faces; knee braces out to the deck's beams | tower | legs |
| Deck | 7.84 square, top 9.0: the catwalk (1.5 clear) and the cab floor | | beams on the leg tops, rim |
| Catwalk rail | 1.07 high; a gap of 1.34 at the back for the stair | deck edge | deck |
| Stair | 4 flights of 12 risers 0.1875, going 0.28, 1.2 clear, open risers; half landings 1.6 deep at 2.25, 4.5, 6.75; top landing flush with the catwalk | behind the tower, along x | six posts (four corners, two in line with the legs), girts, ties to the back legs |
| Ladder | for looks: rails 0.46 apart, rungs 0.3, up to a shut hatch | front | girts, hatch |
| Cab | 4.6 square, walls 0.12: boards to 0.9, glazed to 2.22, header to 2.5; wood floor and ceiling | deck | corner posts |
| Door | leaf 1.28 x 2.21, opens into the cab | back wall | jambs |
| Shutters | 0.84 out, underside 2.25 over the catwalk, two stays each from the eave | over every window | wall, eave |
| Roof | hipped, eave 3.2 from the middle at 11.5, apex 13.0, rod to 13.7 | cab | walls |
| Slot | fire finder, 0.9 square | middle of the cab | floor |

Budget: 14,000 triangles.

## GB_Bathhouse_01

A campground washhouse, 13.4 x 7.6 m, floor 0.05 (level entry). Grey concrete blocks (0.6 x 0.3, running bond) to 1.2 m with board siding over them, a low gable with its ridge along the long side, high ribbon windows under the eaves. Two mirrored halves (Men at the left, Women at the right as you face the front) with a utility room between them. Each half is entered from a porch behind a screen wall that carries the plaque.

| Part | Size (m) | Where | Attaches to |
|---|---|---|---|
| Slab and floor tiles | 13.4 x 9.5, top 0.05 | under the house and both porches | ground |
| Outer walls | 0.15 thick, to 2.90 | round the house | slab |
| Ribbon windows (clear glass) | 2.20 to 2.60 | sides, back, front middle | walls |
| Entrance, open | 1.30 x 2.25 | front, 4.15 from the middle | wall |
| Screen wall | 3.20 x 2.00, 0.12 thick | 1.50 before the entrance | porch posts |
| Plaque, man or woman in the surface | 0.50 x 0.60 | outer face of the screen | screen |
| Porch posts, beams and shed roof | posts 0.14, roof 2.45 to 2.79 | before each entrance | slab, wall |
| Storage and utility room | 1.50 wide, full depth | middle | walls |
| Utility door | 1.28 x 2.22 leaf | back wall, opens out | frame |
| Toilet stalls x3 | 1.52 x 1.72 inside | outer side wall, at the back | wall, legs on the floor |
| Stall partitions and fronts | 0.04 thick, 0.25 to 1.95 over the floor | stalls | side wall, legs |
| Stall doors x3 | 1.25 leaf, 1.23 clear | open out into the aisle, 90 degrees | front legs side |
| Shower stalls x2 | 1.47 x 1.56, tiled (0.2) with a blue band, drain | inner wall, at the back | utility wall, floor |
| Shower head, pipe, valve, soap ledge | head at 2.0 | tiled back and side walls | walls |
| Rail and folded curtain | rail at 2.1, curtain 0.22 wide, 1.25 free beside it | across each shower front | stall walls |
| Basin places x3 | 0.65 apart | inner wall before the showers | wall |
| Aisle | 2.38 (1.13 past an open door) | between showers and stalls | |
| Ceiling boards | 2.78 | inside | walls |
| Gables, roof, ridge | slope 0.3, eaves 0.5 out | over all | walls |

Slots: GH_Toilet_01 (0.42 x 0.58) in each stall; GH_Sink_Bath_01 (0.55 x 0.43) and over it GD_Mirror_Wall_01 (0.6 x 0.9) at each basin place; a bench (GH_Bench_01, 1.5 x 0.48) along each front wall.

## GB_Pavilion_01

An open picnic pavilion: heavy timber posts on stone piers, king-post trusses with nothing closing them, the same green shingle roof as the washhouse, a double stone fireplace at one end. Level with the ground all round; walk in from any side.

| Part | Size (m) | Where | Attaches to |
|---|---|---|---|
| Concrete slab with sloped edges | 12.7 x 7.9 (plan: 11 x 7.5; larger for the fireplace and the aisle), top 0.05 | under all of it | ground |
| Stone piers x8 | 0.45 square, to 0.55, a cap on each | posts' feet | slab |
| Posts x8 | 0.25 square, to 2.66 | x -5.2, -1.73, 1.73, 5.2; y -3.55, 3.55 | piers |
| Wall plates x2 | 0.20 x 0.24, underside 2.62 | along both rows of posts | post tops |
| Trusses x4: tie beam, king post, two rafters, two struts | tie 0.18 x 0.20; rafters 0.16 x 0.18 | over each pair of posts | plates |
| Knee braces | 0.12 square, from 2.42 on the post to the plate and the tie beam | every post, along both ways | post and beam |
| Purlins x8 | 0.12 square | four to a slope | rafters |
| Roof deck with shingle courses | slope 0.4, eaves at 0.7 beyond the posts | over all | purlins |
| Ridge cap | | ridge | deck |
| Double fireplace | 0.8 x 1.7 base, a firebox to each side | east end, on the slab | slab |
| Chimney and flashing | 0.6 x 1.0, to 5.6 | through the ridge | fireplace |
| Flames and ash (option Fire: Out, Burning) | | both fireboxes, hidden at first | hearths |

Slots: six CP_PicnicTable_01 (1.83 x 1.52) in two rows of three, with an aisle of 1.2 m between the rows, 1.15 m or more from the stone piers and 1.2 m or more from the fireplace.

## Electric lamps

Fixtures (`art/scripts/building_lamps.py`), each a lens with its housing, sunk 2 mm into the face it is fixed on:

| Kind | Size (m) | Fixed to | Used |
| --- | --- | --- | --- |
| dome | 0.32 across, 0.09 deep | ceiling | cabin rooms (two in the office, between the beams), lookout cab |
| caged | 0.27 across, 0.21 deep | ceiling or wall | bathhouse rooms |
| strip | 1.6 x 0.11 x 0.07 | wall, over the mirrors | bathhouse basins |
| wall (porch) | 0.16 x 0.24 x 0.15 | wall beside an outer door | bathhouse, cabin (on a wooden block 1.5 cm past the plate all round, 9 cm deep, from a log's crest to inside the wall) |
| pendant | shade 0.34 across, drop as given | ceiling or ridge | pavilion (drop 1.72) |

Every lamp hangs 2.1 m or more over the floor people walk on, clear of door swings.

Switches: a plate 0.07 x 0.115 x 0.006 m, or a metal box 0.075 x 0.12 x 0.045 m, with one toggle; middle 1.2 m over the floor, on the latch side of the door (two side by side 3 cm apart where a porch's is with a room's).

## Storage and utility room (slots only)

All along the west wall, backs to it, from the door inwards; 0.8 m or more stays clear beside them.

| Slot | Size along the wall x deep x high (m) | Model |
| --- | --- | --- |
| Shelf1, Shelf2 | 1.21 x 0.46 x 1.85 | RS_WireShelf_01 |
| Shelf3 | 0.94 x 0.42 x 1.89 | SL_JanitorShelf_01 |
| Boxes | 0.46 x 0.46 x 0.82 (two) | GC_Box_Medium_01 |
| Broom | 0.64 x 0.53 x 1.38 | SL_PushBroom_01 |
| MopBucket | 0.53 x 0.33 x 0.94 | SL_MopBucket_01 |
| MopSink | 0.65 x 0.65 x 1.30 | SL_SlopSink_01 |
| WaterHeater | 0.55 x 0.61 x 1.56 | GH_WaterHeater_01 |
