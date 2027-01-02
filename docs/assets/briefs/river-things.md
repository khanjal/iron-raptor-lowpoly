# Boats and banks of five cities' rivers

Nine far pieces (`art/scripts/river_things.py`, `tools/catalog_river.py`, `tests/test_river_harbor.py`) for the rivers in the views of Paris, London, Tokyo, New York and Chicago. They go with the boats
of `boats.md`, whose `GV_WaterTaxiFar_01` is the water taxi for New York and Chicago, and with the piers and the houseboat of `city-squares.md`.

- The waterline is at the origin's height and nothing is under it. The bow faces -Y. One mesh each; nothing moves; nobody is on them.
- Each is the kind of boat one knows from that river, none is a certain one: no line's colors, no names, no writing. The glass river bus is a plain flat one, not the drop-shaped ones by a known artist.
- `GR_FerryPierFar_01`: its back edge is the river wall, 7 m above the water, with the float 26 m out in the river. `GR_RiverStairsFar_01`: the wall is at its back edge, its top 7 m above the lowest water;
  the stone is stained up to 5 m, a usual high tide. Both are for London.
- `GR_MarinaFar_01`: the bank is at its back end, where the gate is. Set fingers 16 m apart.
- Every boat carries a green lamp on its right and a red one on its left, but for the small ones.

## Real sizes

| Thing | Size | Source |
|---|---|---|
| Fast river ferry | 35.37 x 8.3 m, 150 people; ours is 38 x 8.9 m | [a catamaran built for the Thames](https://www.nauticexpo.com/prod/incat/product-27117-531753.html) |
| Sightseeing boat in London | 34.5 m, two decks, the upper one open; ours is 31 m | [an operator's fleet](https://thamesriversightseeing.com/about/our-boats/) |
| Tide of the Thames in London | up to about 7 m between low and high | common knowledge, not looked up |
| The rest | by eye, against a person of 1.8 m and the bridges: the two glass boats and the lantern boats stay under 4 m, the sightseeing boat under 5.1 m | |

## Models

| Model | Width x height x depth, m | Triangles | Parts |
|---|---|---|---|
| GV_GlassBoatFar_01 | 7.20 x 3.32 x 46.00 | 916 | hull with deck and rail, glass hall with 11 frames, wheelhouse, four rows of seats, rails, flagpole, lamps |
| GV_SightseeingBoatFar_01 | 6.16 x 5.00 x 31.00 | 1,124 | hull with deck and rail, saloon with nine windows a side, wheelhouse, ten rows of benches on the roof, rails, stair, mast, lamps |
| GV_FastFerryFar_01 | 8.90 x 7.41 x 38.00 | 808 | two hulls, body, cabin with a band of glass, roof, stern deck with seats and rails, bridge, mast, lamps |
| GV_GlassRiverBusFar_01 | 8.06 x 3.90 x 30.00 | 588 | hull with deck and rail, vault of glass with seven frames and a spine, lobby, rails, mast, lamps |
| GV_LanternBoatFar_01 | 3.51 x 3.20 x 17.20 | 692 | hull, house with five paper windows a side, roof, 18 lanterns and a large one on a pole |
| GV_LanternBoatsFar_01 | 16.60 x 2.50 x 19.40 | 956 | four hulls with houses, roofs and eight lanterns each, float, five posts, four planks |
| GR_FerryPierFar_01 | 60.10 x 9.72 x 35.20 | 1,484 | float with buffers, six piles, two waiting rooms with doors under wing roofs, two benches, sign, rails, covered bridge |
| GR_RiverStairsFar_01 | 12.64 x 8.03 x 2.24 | 572 | 28 steps in two colors of stone, courses in the front, iron rail, two rings |
| GR_MarinaFar_01 | 15.20 x 2.75 x 26.00 | 1,100 | float with four side floats a side, eight posts, six boats, six power posts, gate |
