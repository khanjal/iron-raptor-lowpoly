# A street cable car

One car for the steep streets of San Francisco in the view out of a window. Script: `art/scripts/cable_car.py`. Catalog: `tools/catalog_elevated.py`. Checks: `tests/test_cable_car.py`. The train on the steel viaduct is in `elevated.md`, the buildings of San Francisco are in `city-buildings.md`.

## What the real ones are like

Read in words only; no picture, plan or model was saved or traced.

- **Two kinds** (hawkinsrails.net, the city's cable car museum): the single-ended car, 27 feet 6 inches long, 8 feet wide and 10 feet 4 inches high, which is turned on a turntable at the end of its line; and the double-ended one, 30 feet 3 inches long, open at both ends. Ours is the single-ended one.
- **Layout** (same): the front is open at the sides, with seats facing outward on each side of the gripman and the levers; the rear half is closed, with seats facing each other, an entrance at each end and a small platform at the back. 29 people sit, 31 stand, many of them on the steps along the sides.
- Brass poles, a raised roof with little windows, a bell and one lamp in front are general knowledge.

## Ours

| Id | Width x height x length (m) | Triangles | Parts |
|---|---|---|---|
| GV_CableCar_01 | 2.44 x 3.15 x 8.24 | at most 1,500 | two trucks of four wheels under a dark frame; floor; a step along each side on brackets; rounded dash with lamp and three panes; two benches with their backs to two levers; three brass poles a side; cabin with five windows a side and a door in each end wall; platform with rail, poles and two red lamps; arched roof, raised middle with six windows a side, bell |

Front +Z (glTF), origin on the street under the middle, one mesh. The step is 0.42 m up and runs on to the platform at the back; the floor is 0.82 m up, over the wheels. The benches leave 23 cm of floor for the feet.

- **Kept**: open front and closed back, outward benches, steps, poles, the raised roof. **Faked**: the cabin has no inside, its panes are solid. **Dropped**: the grip under the floor, hand brakes, side lamps, boards with the line's name.
- **Color**: dark red with cream window frames, ours, with green and blue presets. No number, name or emblem of a real line.
- Panes are flat rectangles in `curtain_dark`, and the lamps use `glow_warm` and `glow_red`, so that an engine can light them.

Low-poly references: none was looked at.

## Not done

The double-ended car, a slot and rails for the street, a turntable, people on the steps.
