# City squares and river banks

Twelve far pieces for open squares and for the banks of a city's river (`art/scripts/city_squares.py`, `tools/catalog_squares.py`, `tests/test_squares.py`).

- The front faces -Y. The origin is in the middle on the ground; for the pier and the houseboat at the waterline, where they are cut off; for the book stall **on top of the wall** it sits on.
- One mesh each, nothing moves, nobody is part of them, no names or writing. The plate on the statue and the signs are blank.
- The rider is nobody in particular: bare head, a cloak, no weapon, no uniform, no crown. The pose, one front leg lifted, is that of hundreds of such statues.
- The pier's river side is the front. Its back edge, 4 m behind the origin, is the quay wall, and the landing at the back right is as high as the top of that wall: 6 m above the water for `_01` (Paris), 7 m for `_02` (London), 4.5 m for `_03` (Tokyo).
- The pier's walkway climbs about 1 in 4 (`_03`: 1 in 6), steeper than a real one would, so that it fits in 30 m.
- The book stall hangs over the sidewalk: the wall's street face is 0.2 m in front of the origin, where its two brackets rest, and the wall is at least 0.45 m thick.
- The taxi stand's curb is 2.2 m in front of the middle, just before the pole of its sign.
- The clock stands still at ten past ten.

## Real sizes

| Thing | Size | Source |
|---|---|---|
| Book dealer's box on a Paris quay | at most 2 m long, 0.75 deep, 0.6 high on the river side, 0.35 on the street side; dark green | the city's recommendations, [paris.fr](https://cdn.paris.fr/paris/2019/07/24/b868c53dce68e9c47e4e33a21be183b1.pdf) |
| Pier for river buses | float with a 30 m face, up to 13.4 m wide; bridge 3.9 m wide | [Millbank pier](https://www.millbankpier.co.uk/design/TheDesign0.html); ours is narrower and its walkway runs along the wall |
| Statue of a rider | figure 3.4 m, pedestal 3.7 m | [one in Chester](https://en.wikipedia.org/wiki/Equestrian_statue_of_Viscount_Combermere) |
| Houseboat | 30 x 5 m, as a river barge of the small kind | asked for in this size |
| Taxi stand, bench, flower bed, fountains | 12 x 3, 6 x 1.5, 8 and 8 m | asked for in these sizes |

## The models

| Model | Width x height x depth, m | Triangles | Parts |
|---|---|---|---|
| GR_StoneBenchFar_01 | 6.00 x 0.82 x 1.50 | 356 | plinth, stone block with a bed of earth, seven shrubs, four wooden seats |
| GR_TaxiStandFar_01 | 12.12 x 4.15 x 3.52 | 404 | roof on four posts with arms, strip of light, two glass walls in rails, two benches, sign on its pole |
| GR_SquareClockFar_01 | 0.92 x 4.40 x 0.92 | 1,520 | stone foot, post, case with two gold bands, four faces with marks and hands in their plane, roof, ball |
| GR_FlowerRoundFar_01 | 8.00 x 2.50 x 8.00 | 1,512 | edge, grass mound, 48 tufts of flowers in three rings, cone |
| GR_JetFountainFar_01 | 8.00 x 2.60 x 8.00 | 1,678 | paving with the wet square in its surface, 25 nozzles, jets and puddles |
| GR_BowlFountainFar_01 | 8.00 x 2.95 x 8.00 | 872 | basin, water, stem with bowl, 18 sheets of falling water, plume, four jets |
| GR_RiderStatueFar_01 | 4.00 x 6.70 x 6.20 | 832 | two steps, block with foot and top slab, plate; horse with one front leg lifted, rider with cloak, arms and reins |
| GR_WaterBusPierFar_01 | 30.00 x 7.08 x 8.12 | 1,860 | float with seven buffers, four piles, railings all round but where the boats stop, shelter with three benches, ticket hut, machine, sign; walkway with railings, landing on two piles |
| GR_WaterBusPierFar_02 | 30.00 x 8.08 x 8.12 | 1,860 | float with seven buffers, four piles, railings all round but where the boats stop, shelter with three benches, ticket hut, machine, sign; walkway with railings, landing on two piles |
| GR_WaterBusPierFar_03 | 30.00 x 5.58 x 8.12 | 1,860 | float with seven buffers, four piles, railings all round but where the boats stop, shelter with three benches, ticket hut, machine, sign; walkway with railings, landing on two piles |
| GR_BookStallFar_01 | 2.04 x 1.53 x 0.79 | 788 | box with slanting sides, lid on two struts, three rows of books, four prints, two brackets |
| GV_HouseboatFar_01 | 5.42 x 3.71 x 30.00 | 1,184 | hull with rim, deck, cabin with 14 windows and a door, wheelhouse with two doors, stovepipe, two solar panels, four plant boxes, table, two chairs, sunshade, four fenders |
