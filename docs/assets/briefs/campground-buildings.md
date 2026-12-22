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
