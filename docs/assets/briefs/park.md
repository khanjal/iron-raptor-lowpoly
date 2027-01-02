# A city park and its trees

Far pieces for a park seen from an office window, 20 m and more away: places to play, things to stop at, water, and trees known by their outline. Scripts: `art/scripts/park_play.py`, `park_sights.py`, `park_trees.py`, with `park_kit.py`. Catalog: `tools/catalog_park.py`. Checks: `tests/test_park.py`.

## Rules of their own

- At most 900 triangles; the ones with a fence or many thin parts have their own limits in the test, the basketball court the highest, 1,800.
- The front faces -Y. The origin is in the middle on the ground, for the rowing boat and the landing at the waterline, for a tree at the foot of its trunk.
- Only the carousel moves: its part `Platform` turns about the middle, left to right in front, the way the horses look. A real one does at most 5 turns a minute.
- Nobody is on them. A game puts people on benches, and children where it wants them.
- What stands on a mat, wood chips or a court brings its ground with it, 5 cm high. Lines are in the surface, not on it.
- The mesh of a fence is two crossed wires in every bay: a real mesh is not seen from here.
- Trees carry their season in their paints: the cherry and the maple also have a summer green, the bare tree a snowy one.

## Real sizes looked up

| What | Size | From |
|---|---|---|
| Playground | guard boards above a deck 30 in up; steps and slides at most 30 degrees on average; slide ends 7 to 15 in up, sides at least 4 in high; roundabout platform at least 9 in clear under its edge | Public Playground Safety Handbook, cpsc.gov |
| Basketball | 28 x 15 m, ring at 3.05 m, board 1.80 x 1.05 m and 1.2 m inside the end line with its post behind the line, 1 m clear round the court, fence 3 m and more | basketballengland.co.uk |
| Tennis | 23.77 x 10.97 m, 8.23 m for singles, net 0.91 m in the middle and 1.07 m at the posts, service line 6.40 m from it, 36 x 18 m with the space round it | Wikipedia, Tennis court |
| Dog run | fence at least 4 ft, two gates one after the other | phila.gov, dog run guidelines |
| Carousel | 36 ft across, 30 horses, two chariots, 5 turns a minute | chancerides.com |
| Bandstand | 7.5 m across the flats, 3.2 m to the eaves, 6.35 m high with its tip | broxap.com |
| Weeping willow | 9 to 15 m high | dimensions.com |
| Yoshino cherry | 9 to 15 m high, round and wide | nps.gov |
| Ginkgo, plane | over 14 m | phila.gov, street trees |

The carousel has 12 horses, not 30: at this distance they stay apart. The bandstand stands on a base 0.9 m high, and its lantern and tip are taller than the one looked up. Boats are cut off at the waterline like the other boats here: nothing of them is under it. The steps of the climbing tower are steeper than the slide's rule, as ladders of steps are. Fountain, pond, landing, rowing boat, gate, poplar and maple are by eye.

## Models

Width x height x length in meters.

| id | size | triangles | parts |
|---|---|---|---|
| GR_PlayTowerFar_01 | 10.80 x 4.10 x 10.40 | 708 | two decks on posts, roof, bridge with rails, guards with gaps, slide with sides and a foot, five steps with rails, climbing wall with seven holds, pole with two stays, mat |
| GR_SwingSetFar_01 | 8.00 x 2.51 x 8.80 | 332 | beam, three frames, two flat seats, two closed seats, eight chains, mat |
| GR_PlayCornerFar_01 | 9.20 x 1.09 x 7.80 | 514 | sandbox of four beams with sand, heap and bucket, seesaw with seats and handles on its stand, two horses on springs, roundabout on its foot with four bars, wood chips |
| GR_BasketballCourtFar_01 | 17.20 x 4.00 x 30.20 | 1,716 | plate with its lines, two posts with arm, board, ring and net, fence, bench |
| GR_TennisCourtFar_01 | 18.20 x 3.64 x 36.40 | 1,136 | plate with its lines, two posts, net with a white band, fence, two benches |
| GR_DogRunFar_01 | 18.20 x 1.58 x 12.20 | 1,220 | fence, lock with two open gates, ramp of two boards, tunnel, two jumps, bench, bin, tap and bowl |
| GR_ChessTablesFar_01 | 5.20 x 0.77 x 2.80 | 948 | paving, two tables with a board in the top, four stools |
| GR_CarouselFar_01 | 11.12 x 7.90 x 11.12 | 1,620 | step (stands still); part Platform: floor, middle drum with mirrors, 12 horses on poles, two chariots, roof with its edge, 16 bulbs, flag |
| GR_CarouselHallFar_01 | 23.20 x 8.10 x 23.20 | 3,028 | floor, 30 posts, 24 panes and eight folded leaves of clear glass, roof frame with four beams and nine panes, four rows of lights, four benches; the carousel without its flag, part Platform |
| GR_BandstandFar_01 | 8.31 x 7.80 x 9.41 | 1,056 | base, five steps, eight columns, railing on seven sides, roof with lantern and tip, lamp |
| GR_ParkFountainFar_01 | 8.00 x 4.05 x 8.00 | 964 | basin, water, stem with two bowls, eight jets, falling water from both bowls, plume |
| GR_BoatPondFar_01 | 22.96 x 1.76 x 13.28 | 692 | edge, water, three model boats with two sails each, four benches |
| GV_RowboatFar_01 | 1.36 x 0.56 x 4.25 | 204 | hull with its rim, three seats, two pins for the oars, two oars |
| GR_BoatLandingFar_01 | 10.00 x 2.11 x 10.10 | 532 | jetty and head on 14 posts, two railings, two buffers, life ring on its post, bench |
| GR_ParkGateFar_01 | 12.40 x 3.86 x 3.13 | 652 | two piers with balls, two open leaves with hinges, two low walls with railings, two end posts |
| NT_WillowFar_01 | 12.29 x 11.60 x 12.48 | 802 | trunk, three limbs, five lumps, 19 hanging curtains |
| NT_CherryBlossomFar_01 | 10.27 x 9.18 x 10.07 | 468 | short trunk, five limbs, nine lumps in two pinks |
| NT_MapleAutumnFar_01 | 7.66 x 10.40 x 8.07 | 306 | trunk, two limbs, six lumps in three colors |
| NT_GinkgoFar_01 | 5.83 x 14.00 x 5.28 | 350 | trunk, two limbs, seven lumps in two yellows |
| NT_PoplarFar_01 | 3.76 x 18.00 x 3.26 | 186 | trunk, three narrow spindles |
| NT_BareTreeFar_01 | 7.45 x 10.54 x 5.20 | 566 | trunk, five boughs, 15 branches, 45 twigs |

## Not done

Near versions; people and dogs; swings that swing; ducks, lawns and paths (a game lays them out); trees in every season as models of their own.
