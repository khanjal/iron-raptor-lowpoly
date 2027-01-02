# A harbor

Ten far pieces (`art/scripts/harbor_things.py`, `tools/catalog_river.py`, `tests/test_river_harbor.py`) for a harbor seen from an office. Tugs, ferries, barges and sailing boats are in `boats.md`,
a marina in `river-things.md`.

- The front and the bow face -Y. The origin is in the middle on the ground, or at the waterline of what floats. One mesh each; nothing moves; nobody is part of them. No names, lines or liveries.
- The crane stands on a quay with the water at -Y. Its front rail is 15 m before the origin; put the quay's edge 3 m before that, and a container ship along it. Its beam passes over all the containers of `GV_ContainerShipFar_01`.
- `GR_BreakwaterFar_01` is 30 m long, to set end to end; the sea is at -Y. `GB_HarborLightFar_01` and `GR_BuoyFar_01` are red; their green paint marks the other side of the way in. Which side is which differs between America and the rest of the world.

## Real sizes

| Thing | Size | Source |
|---|---|---|
| Container of 40 ft | 12.19 x 2.44 x 2.59 m | as in `building-site.md` |
| Container crane | rails up to 33 m apart, 13 containers across a ship and five high on deck for a Panamax ship | [Container crane](https://en.wikipedia.org/wiki/Portainer) |
| Cruise ship | 202 m long and 28 m wide | a ship in [a list of cruise ships by size](https://www.cruisemapper.com/wiki/753-cruise-ship-sizes-comparison-dimensions-length-weight-draft) |
| Buoy | 2.6 m across, lamp up to 4.1 m above the water | [a maker's ocean buoy](https://www.sealite.com/large-ocean-buoy-2600mm-diameter/) |
| Container ship of 170 m, trawler, lighthouse, fish hall | by eye, against the containers and a person of 1.8 m | |

Our crane's rails are 30 m apart. The ship carries ten containers across.

## Models

| Model | Width x height x depth, m | Triangles | Parts |
|---|---|---|---|
| GV_ContainerShipFar_01 | 28.40 x 33.00 x 170.00 | 1,844 | hull with deck and rail, 43 piles of containers in nine bays, house with bridge, funnel, two masts, two lifeboats, lamps |
| GV_CruiseShipFar_01 | 32.40 x 45.70 x 200.00 | 2,272 | hull with deck and rail, five decks of balconies, 16 lifeboats, bridge, top deck with pool and two halls of glass, funnel, mast, lamps |
| GV_FishingBoatFar_01 | 6.20 x 10.30 x 20.00 | 608 | hull with deck and rail, deckhouse, wheelhouse, stern frame with two net doors, net drum, mast with boom and stays, three fish boxes, lamps |
| GB_ContainerCraneFar_01 | 24.50 x 61.70 x 86.60 | 860 | four legs on 12 wheels, beams between them, two long girders, mast with stays, machine house, trolley, cab, lifting frame with a container, stair tower, two lamps |
| GR_ContainerYardFar_01 | 25.06 x 10.34 x 15.44 | 348 | 12 piles of containers, one to four high |
| GB_FishHallFar_01 | 39.20 x 9.00 x 18.60 | 612 | hall, roof with two gables, six gates, 12 windows, canopy on six posts, two end gates, two lamps, 11 boxes |
| GB_LighthouseFar_01 | 12.40 x 26.14 x 14.20 | 704 | stone base with four steps, tower in five bands, door, four windows, gallery with rail, lantern with its lamp, cap |
| GB_HarborLightFar_01 | 4.80 x 8.53 x 4.57 | 532 | foot, tower, door, ladder, gallery with rail, lantern with its lamp, cap |
| GR_BreakwaterFar_01 | 30.20 x 3.60 x 15.04 | 1,128 | core, path, low wall, 42 stones |
| GR_BuoyFar_01 | 2.60 x 4.10 x 2.47 | 256 | float, four legs with two rings, board, lamp, eye to lift it by |
