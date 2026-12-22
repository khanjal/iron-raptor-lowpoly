# Small buildings: houses first, then the rest of the street

The ordinary buildings between the landmarks of `large-buildings.md`: houses, row houses, small apartment blocks, corner shops. Same promise as the large ones:
every room is built, every door works, a person 0.6 m wide and 1.8 m tall can walk to every room, windows are see-through, no furniture. Same code too: a plan and
a style on `art/scripts/big_building.py`.

Not here: the diner and the gas station (batches of their own). `GB_TownHouse_01`, `FM_Farmhouse_01`, `GB_Trailer_01`, `FM_Shed_01`, `FM_Barn_01`, `GB_Garage_01` and the
others of `buildings.md` keep their ids and stay as they are; the walk-through mobile home, sheds, barn and garage below are new ids beside them.

## Real numbers

| What | Real | Here | Source |
|---|---|---|---|
| Stair riser, tread | at most 0.196, at least 0.254 | 0.18, 0.26 | International Residential Code, in city guides |
| Stair width, headroom | at least 0.914, 2.03 | 0.95, 2.03 or more | same |
| Ceiling | 2.44 to 2.74 | 2.60 | typical, from memory |
| Storey, floor to floor | about 2.7 to 3.0 | 2.88 (16 risers: two flights of 8) | follows from the riser |
| Front door | 0.915 x 2.03 | 0.915 x 2.13, as in the large buildings | typical, from memory |
| Room door, bathroom door | 0.76 to 0.81, 0.71 | 0.81, 0.76 (so that 0.6 m passes with room to spare) | typical, from memory |
| Outside wall, inside wall | 0.15 to 0.25, 0.115 | 0.20, 0.12 | typical, from memory |
| Ground floor above the ground | 0.2 to 0.9 | 0.36 (two risers); row house 0.90 (five) | typical, from memory |
| Cape Cod footprint | 9.8 to 12.2 wide, 7.3 to 8.5 deep | 11.0 x 8.2 | a home improvement magazine's guide to the style |
| Row house width | 3 to 9 | 6.0 | an encyclopedia of urban history |
| Shotgun house | 3.7 wide, 12 to 18 long | 4.4 x 14.5 | one unreviewed web article; widened so that the rooms can be walked |
| Bungalow roof | 6:12 to 8:12, porch 3:12 to 5:12 | 6:12, porch 4:12 | a city preservation guide |

The footprints of the other types were not found in a source; they are the project's choice, from the rooms they hold.

## Low-poly examples looked at

Two published packs of American houses, seen as pictures on a model shop's site (one of them is marked as AI-generated); nothing was saved. What makes them read:

- **The roof is the house.** It takes a third to a half of the height, overhangs clearly on all sides, is much darker than the walls, and has a pale edge board.
- **White trim round everything**: corner boards, window surrounds, eaves, porch posts. The wall is one flat colour between them.
- **One big thing in front**: a full porch with thick posts, a front gable, or a garage door. It is what tells two houses apart from far away.
- Dormers and a chimney break the roof line. Windows are few and large, with a cross of glazing bars and sometimes shutters.
- A base in another material (brick, stone) ties the house and its porch together.

**How far ours goes:** overhang 0.45 instead of the usual 0.3, trim boards 0.14 wide instead of 0.09, porch posts 0.2 to 0.35 thick. Everything a person walks through
stays at the real size.

## The houses

Each is a type of its own (plan, height, footprint, outside); colour templates come on top. "Rooms" leaves out closets and halls.

| Batch | Id | Storeys, footprint | Rooms | What makes it that house |
|---|---|---|---|---|
| 1 | GB_House_Cape_01 | 1 and a half, 11.0 x 8.2 | living room, kitchen, dining room, bath; two bedrooms and a bath under the roof | steep side gable, two dormers, middle chimney, shutters |
| 1 | GB_House_Ranch_01 | 1, 18.0 x 8.6 with the garage | living room, kitchen, three bedrooms, two baths, garage | long and low, hipped roof, picture window, brick to sill height |
| 1 | GB_House_Bungalow_01 | 1, 8.6 x 12.5 | living room, dining room, kitchen, two bedrooms, bath | low front gable, porch with tapered posts on brick piers, brackets |
| 1 | GB_House_Colonial_01 | 2, 11.6 x 8.6 | stair hall, living room, dining room, kitchen, study; four bedrooms, two baths | five windows across, middle door with a small pediment, side gable, two end chimneys |
| 1 | GB_House_Foursquare_01 | 2, 9.0 x 9.0 | hall, living room, dining room, kitchen; four bedrooms, bath | a cube with a pyramid roof, one dormer, porch across the front |
| 1 | GB_House_RowHouse_01 | 3, 6.0 x 12.0 | parlour, dining room, kitchen; two rooms and a bath on each floor above | brick, stoop of five steps, flat roof behind a heavy cornice; blank sides, so that rows can be made |
| 2 | GB_House_Shotgun_01 | 1, 4.4 x 14.5 | four rooms one behind the other, bath | narrow front gable, small porch |
| 2 | GB_House_SplitLevel_01 | 2 half levels, 14.0 x 8.6 | living level, bedroom level, garage and family room below | two roofs at two heights |
| 2 | GB_House_Victorian_01 | 2 and an attic, 10.0 x 12.5 | parlours, dining room, kitchen, four bedrooms, bath, tower room | round-cornered porch, corner tower with a pointed roof, front gable |
| 2 | GB_House_Modern_01 | 2, 13.0 x 9.0 | one large living space, kitchen, study; three bedrooms, two baths | flat roofs, boxes that shift over each other, corner windows, terrace |
| 2 | GB_House_AFrame_01 | 1 and a gallery, 7.5 x 10.5 | living space, kitchen, bath, bedroom, open gallery | the roof is the walls, all-glass front, deck |
| 2 | GB_House_LogCabin_01 | 1, 7.2 x 6.0 | main room, bedroom, bath | round logs crossing at the corners, stone chimney, porch |
| 2 | GB_House_Ranch_Spanish_01 | 1, L of 14.0 x 12.0 | living room, kitchen, three bedrooms, two baths round a patio | stucco, low tiled roof, arched porch |
| 2 | GB_House_Farmhouse_Modern_01 | 2, 13.0 x 10.0 | open kitchen and living room, study, utility room; four bedrooms, two baths | white boards, two steep front gables, dark frames, metal porch roof |
| 2 | GB_House_Duplex_01 | 2, 13.0 x 9.0 | two homes side by side, mirrored | two doors under one porch |
| 2 | GB_House_Tiny_01 | 1 and a loft, 2.9 x 7.3 | one room, bath, loft | on a trailer, shed roof |
| 2 | GB_House_Cottage_01 | 1, 7.0 x 9.0 | main room, kitchen, bedroom, bath | stone or shingle walls, steep roof, arched door |
| 2 | GB_House_Mobile_01 | 1, 4.3 x 18.0 | living room, kitchen, two bedrooms, bath | a single-wide on piers with a skirt and a small deck (`GB_Trailer_01` stays) |

## Batch 1, plans and as built

Sizes are between wall faces, in metres, east-west by front-back; ceiling 2.6; stair two flights of 8 risers (0.18 up, 0.26 on), 0.95 wide. Room doors are 0.81, bathroom doors 0.76, outside doors 0.915. Doors and windows are listed in the plan modules `art/scripts/house_*.py`.

### GB_House_Ranch_01, as built
18.0 x 8.6 with the garage, floor 0.18, hipped roof rising 0.42 in 1 with 0.6 overhang, brick to 0.75. Outer walls pale green, brown roof.
- Front: a low cross gable over the picture window (the front wall carried up, taking 3.8 out of the eave, slopes 0.55 in 1, running back in two valleys), a small entry porch with two square posts and a gable of its own, shutters on the bedroom windows (painted with the front door), one chimney through the roof over a fireplace on the living room's east wall.
- Its own triangle limit is 14,000 (the other one storey houses: 12,000).
- Bedrooms 3.44 x 3.54, 3.08 x 3.54 and 3.04 x 3.34, off a hall 6.64 x 1.08; two baths 1.68 x 3.34 behind it, each with a window.
- Living room 6.68 x 4.74 with the picture window; kitchen 6.68 x 3.34 with the back door, open to it through a 2.4 gap.
- Garage 4.04 x 8.20 with a tip-up door 2.7 wide, a ramp outside and a door from the kitchen.

### GB_House_Bungalow_01, as built
8.6 x 12.5, floor 0.54, front gable rising 0.5 in 1 with 0.55 overhang and brackets; porch 6.0 wide and 2.4 deep with two tapered posts on brick piers and a gable of its own; a small attic window (dark, nothing to see into) in the front gable.
- Living room 4.44 x 4.44, dining room 4.44 x 3.48, kitchen 4.44 x 3.94 in a row on the west side, with the back door.
- On the east side: bedroom 3.64 x 4.04, hall 1.08 x 1.98, bath 2.44 x 1.98, bedroom 3.64 x 5.84.

### GB_House_Colonial_01, as built
11.6 x 8.6, floor 0.36, side gable rising 0.7 in 1 with 0.4 overhang, a chimney outside each gable end with a fireplace in the living and dining rooms, five windows across with shutters, a pediment over the middle door.
- Ground: living room 4.44 x 4.84, study 4.44 x 3.24, stair hall 2.08 x 4.84 (the stair climbs away from the door), bath 2.08 x 3.24 behind it, dining room 4.44 x 4.24, kitchen 4.44 x 3.84 with the back door.
- Upper: two bedrooms 4.44 x 4.04 to the west, a landing with a rail by the well, bath 3.20 x 2.09 behind it; to the east bath 3.32 x 1.74 and bedrooms 3.32 x 2.88 and 3.32 x 3.34.

### GB_House_Foursquare_01, as built
9.0 x 9.0, floor 0.54, pyramid roof rising 0.62 in 1 with 0.5 overhang and one dormer in front; porch across the whole front, 2.3 deep, five square posts, a low hipped roof. Both floors' front windows are mirrored about the middle, the door mirrors a window, and the posts stand between them.
- Ground: entry hall 4.24 x 3.09, stair hall 4.24 x 2.18 (the stair climbs west), kitchen 4.24 x 3.09 with the back door, living room 4.24 x 4.84, dining room 4.24 x 3.64.
- Upper: two bedrooms 4.24 x 3.09 and the landing to the west; two bedrooms 4.24 x 3.34 and a bath 3.14 x 1.68 to the east.

### GB_House_RowHouse_01, as built
6.0 x 12.0, floor 0.90, three storeys, flat roof behind a parapet with a cornice on brackets to the street, a stoop of five steps with rails, heavy lintels and sills and a downspout on the back. The side walls are flat, blank and exactly on the 6.0 m lines, so that copies stand side by side.
- Ground: entry and stair 2.04 x 7.29 along the west wall, parlor 3.44 x 4.04, dining room 3.44 x 3.88, kitchen 5.60 x 3.44 with the back door.
- Each upper floor: front room 5.60 x 3.04, landing, bath 2.30 x 2.68 with no window (it is on a party wall), rear room 5.60 x 4.19 with an arm beside the bath.

## Cape Cod, as built

GB_House_Cape_01, 11.0 x 8.2 m, floor 0.36 above the ground, two steps front and back. Room sizes are between wall faces, in metres, east-west by front-back.

- **Ground floor** (ceiling 2.6): living room 4.19 x 7.80, the whole of one side, with the fireplace; entry with the stair 1.98 wide; dining room 4.19 x 4.24; kitchen 4.19 x 3.44, with the back door; bath 1.98 x 2.34 behind the stair, off the living room.
- **Stair**: two flights of 8 risers (0.18 up, 0.26 on), 0.95 wide, at least 2.03 of headroom.
- **Upper floor**: landing; two bedrooms, 4.19 and 3.19 wide, 5.91 deep between the low walls; bath 2.98 wide and 1.40 deep behind the stair well (1.85 into its dormer), off a short passage beside it.
- **Roof**: rise 0.9 in 1 (a little under 12:12), overhang 0.45. The low walls (1.5) stand in from the outer walls, at the eaves side; above them the ceiling follows the slope to a flat part at 2.4. The outer wall goes 0.65 above the upper floor, so the eaves read low.
- **Outside**: two dormers in front and one behind over the bath, two windows in each gable end, one chimney out at the ridge, shutters on the four front windows, shingle courses 0.45 apart on every slope.
- **Inside woodwork**: casings 0.07 wide, 0.015 proud round the windows and outside doors; baseboards 0.10 high, 0.012 proud; a newel post at each end of both flights' rails. All take the room doors' color.
- The stairs' risers and stringers are pale and the treads wood (all the houses).
- Floors (all the houses): a mid wood tone; kitchens and baths a pale gray tile (a paint section of its own only on the row house, the one with a section to spare). No baseboard crosses a doorway; open doorways are framed like the doors.
- The chimney and the brick base share a swatch, so they are one paint section, Base walls (ten sections; there are no porch posts).

## Small town buildings (batch 3)

| Id | Storeys, footprint | Rooms | What makes it that building |
|---|---|---|---|
| GB_Shop_Corner_01 | 2, 9.0 x 13.0 | shop, store room, toilet; a flat above with its own stair | glass shop front on the corner, awning, cornice |
| GB_Shop_Main_01 | 2, 7.0 x 16.0 | shop, back room; two offices above | brick main street front, blank sides |
| GB_Shop_Strip_01 | 1, 30.0 x 15.0 | four shops with back rooms | long canopy on posts, high front, parking side doors |
| GB_Walkup_01 | 3, 16.0 x 12.0 | two flats a floor round a stair | brick, fire escapes, flat roof |
| GB_Motel_01 | 2, 36.0 x 8.0 | twelve rooms with baths, office | outside galleries and two outside stairs |
| GB_Church_Country_01 | 1, 9.0 x 18.0 | nave, vestry, entrance under the steeple | white boards, pointed windows, steeple |
| GB_PostOffice_01 | 1, 14.0 x 12.0 | public hall, sorting room, office | brick, flag pole, loading door |
| GB_Bank_01 | 1, 12.0 x 14.0 | hall, two offices, vault with a round door | stone front with two columns |
| GB_FireHouse_01 | 2, 11.0 x 16.0 | two engine bays, watch room; bunk room, kitchen | two large doors, hose tower |
| GB_Garage_Repair_01 | 1, 15.0 x 11.0 | two bays, office, toilet | roll-up doors, block walls |
| GB_Police_Small_01 | 1, 16.0 x 12.0 | front desk hall, two offices, interview room, two cells | flat front with a sign over the door, barred cell windows |
| GB_Cafe_01 | 1, 9.0 x 12.0 | dining room, kitchen, toilet | glass front, awning |
| GB_Garage_02 | 1, 7.0 x 7.0 | two-car bay | two tip-up doors, a side door (`GB_Garage_01` stays) |
| GB_Shed_02 | 1, 3.0 x 4.0 | one room | plank walls, a single door (`FM_Shed_01` stays) |
| GB_Barn_02 | 1 and a loft, 12.0 x 18.0 | aisle, stalls, tack room, hay loft | big end doors, loft door under the ridge (`FM_Barn_01` stays) |

The fire house is the small-town one; the fire station of the longer list in `large-buildings.md` has three bays.

## Rules for the plans

- Rooms are at least 2.6 m the short way, kitchens 2.4, baths 1.6 x 2.3, halls 1.0, closets 0.65 deep. A closet is a niche with a door, not a room to walk to.
- A door swings into the room, clears the wall beside it, and no two open doors hit each other.
- Every bedroom has a window; a bath has one where it lies on an outside wall. No window is crossed by an inside wall or a stair.
- A room is a slot `Room_*` with its name, as in the large buildings, so that a game can furnish it.
- Back door from the kitchen wherever the plan allows it. A house next to another (row house, duplex) has blank side walls.

## What the code needs

New inputs, each with today's value when it is left out, so that the four large buildings come out the same, triangle for triangle:

1. **Plan**: ceiling height, outside and inside wall thickness, inside door size, riser and tread. They are constants of the generator now.
2. **Roofs**: gable (side or front), hipped, crossed gables, with overhang, pale edge boards, gable walls and a flat ceiling below. All of it belongs to the `Roof` node.
3. **Rooms under the roof** (Cape, A-frame): low side walls of 1.5 m, a ceiling that follows the slope and a flat part at 2.4 m. The slope, the dormers and the gables above the
   low walls go with `Roof`, so the rooms open from above when it is hidden. The walk test holds the 1.8 m person to the slope as well.
4. **Outside pieces**: porch (deck, posts, beam, rail, its own roof), dormer, chimney (through the roof, closed at the joint), shutters, corner boards, window surrounds, garage door, stoop.
5. **Wall skins**: clapboard and board-and-batten as shallow relief, brick as flat colour with bands, stucco flat. Relief is on the outside only.

## Limits

One storey 12,000 triangles, two or three storeys 20,000, town buildings 25,000, a file under 1.5 MB. A door costs about the same as in the large buildings, and a house has a dozen.

Colours by role, each with a swatch of its own so that it can be painted; at least four presets a house. The section names, the same on every house that has the part:
Outer walls, Outer trim, Roof, Front door (the ranch: Front door and shutters), Base walls, Shutters, Porch posts, Garage door, Window frames, Inside walls, Room doors, Room floors, Kitchen and bath floors (at most ten on one house). A name says the thing one can
point at, in at most four words, without a hue or a bare material, in American spelling; one section is one part, or two that belong together.

## Order

The Cape first, alone: it has the hardest roof (rooms under it, dormers) and shows the size and look of all of them. Pictures of it large, from the street and
straight from the side, are judged before the other five of batch 1 are built. Then batch 2, then batch 3.
