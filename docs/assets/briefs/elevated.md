# An elevated railway over the street

A two-track city railway on a steel frame, like Chicago's "L", and the train that runs on it, for the view out of a window. Script: `art/scripts/elevated.py`. Catalog: `tools/catalog_elevated.py`. Checks: `tests/test_elevated.py`. The buildings that go with it are under Chicago in `city-buildings.md`.

## Sizes that hold the pieces together

Agreed with the game that places them (glTF axes, metres). Change one only with everything that depends on it.

| What | Size |
|---|---|
| Origin of a track piece | on the street, under the middle of the structure; the corner's is where the middle lines of its two streets cross |
| Tracks | along Z, two, their middles at x = -2.1 and 2.1; top of the rail at y = 6.6 |
| Columns | at x = -7.0 and 7.0, 0.45 m wide, which is the free line between the car lane and the bike lane of a 20 m avenue |
| Room under the steel | 4.6 m |
| Straight | 12 m, columns at its middle |
| Crossing | 36 m, columns only 16.5 m from its middle, clear of a 20 m street and its crosswalks |
| Corner | a quarter turn of 22 m radius from the front (+Z) to the right (+X), joining straights that end 22 m from its origin; one girder runs from sidewalk corner to sidewalk corner |
| Station | 36 m, in the place of three straights; platforms 1.05 m over the rail, their edge 1.52 m from the track's middle; stairs between 10.2 and 11.4 m from the middle of the street |
| Cars | front +Z, origin on top of the rail (stand them at y = 6.6), 15.0 m from one to the next; they turn about points 5.13 m in front of and behind the middle |

Triangles: the straight comes twice, once with open ties and riveted-looking columns and once at about 300 for a long row. There is one station in a view, so it may have 7,800.

## What the real ones are like

Read in words only; no picture, plan or model was saved or traced.

- **Structure**: pairs of columns joined by a cross girder, solid or latticed, with long girders under the rails; columns at the curb line or in the street, some under the sidewalk (chicago-l.org). Pairs stand about 30 to 50 feet apart, and a whole station is about 450 feet long (the city's landmark report on Quincy station). Ours are 39 feet apart; the station is cut to 36 m. The height of the rail, the room underneath and the tightness of the corner are set by the game's streets, not by a source.
- **Old stations**: wooden platforms, gull-winged canopies on posts with brackets, houses of pressed metal with pilasters and hipped roofs, covered stairs down to the street, black railings (same report). Kept: all of these, in simple shapes. The houses' wreaths and columns are dropped. Colors are ours.
- **Cars**: 48 feet long, 9 feet 4 inches wide at the windows and 8 feet 8 at the floor, 12 feet high, trucks 33 feet 8 inches apart with 6 feet 6 between axles, unpainted stainless steel with plastic ends and lit signs (chicago-l.org, the 5000 series of 2009). The place of the doors is by eye.

Every window is a flat rectangle of two triangles in `curtain_dark`, as on the buildings, so that an engine can light it. There is no name, number or emblem; the blue boards carry a white bar.

Low-poly references: none was looked at.

## The pieces

Width x depth x height, as built.

| Id | What | Size (m) | Triangles | Parts |
|---|---|---|---|---|
| GR_ElevatedTrack_01 | Elevated railway, straight | 14.7 x 12.0 x 7.3 | 1,236 | two built-up columns with knees on concrete feet, cross girder with stiffeners, four long girders, ties, rails, current rail, a walk with a pipe rail each side |
| GR_ElevatedTrackFar_01 | Elevated railway, straight, distant | 14.6 x 12.0 x 7.3 | 336 | the same outline in plain bars: closed deck with flat ties, no concrete feet |
| GR_ElevatedCrossing_01 | Elevated railway over a crossing | 14.7 x 36.0 x 7.6 | 3,396 | two pairs of columns near the ends, a 2.8 m deep girder outside each walk, floor beams between them |
| GR_ElevatedCorner_01 | Elevated railway, corner | 33.4 x 33.4 x 7.3 | 5,408 | a pair of columns near each end, a 30 m girder across the crossing in the middle, everything else bent in twelve lengths |
| GR_ElevatedStation_01 | Elevated railway station | 24.1 x 36.0 x 12.3 | 7,772 | two platforms with yellow edge, a canopy in three lengths over each, benches, name boards, railings; a house on legs each side with a stair each way |
| GV_ElevatedCar_01 | Elevated train car with cab | 2.9 x 15.0 x 3.8 | 1,388 | body wider at the windows, two pairs of doors a side, cab mask with two windscreens, lit sign and lamps, trucks, couplers, two roof units |
| GV_ElevatedCar_02 | Elevated train car, middle | 2.9 x 15.0 x 3.8 | 1,320 | the same with a plain end door instead of the cab |

## Not done

The corner's rails are twelve straight lengths, up to 5 cm inside the true curve. Not made: a turn to the left (turn the corner piece a quarter round), switches, a track that slopes or ends, an inside to the cars, doors that open.
