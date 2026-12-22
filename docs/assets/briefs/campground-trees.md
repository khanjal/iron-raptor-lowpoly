# Campground forest trees and bushes

About 700 stand on one game map, also on a Steam Deck. United States reference. 1 unit = 1 m, origin on the ground at the trunk's middle, trunk 0.5 m below. One mesh, one material, closed solids, no moving parts, lights or cards. Player: capsule 0.5 m radius, 1.8 m tall, 1.05 m crouched. Ids `NT_`; each has a far version `NT_XFar_NN` (40 triangles at most; 80 for `_03` and `_04`). Sizes: checked for the conifers against Wikipedia (balsam fir grows to 14-20 m, so 3.2 m is a young one; black spruce 5-15 m with a 15-50 cm trunk; northern white cedar to 15 m with a 0.9 m trunk; Douglas fir 20 m and up, trunk to 2.4 m); the white pine's 15 m and 0.65 m trunk are an estimate for a half-grown tree (old ones are far taller), and the sizes under "Still to build" are estimates. No published low-poly models were browsed: the direction is the library's approved test spruce.

Conifers: `art/scripts/forest_conifers.py`, shared shapes `forest_lib.py`. Budget 400 (aim 350); far 40, 80 for `_03` and `_04`. The far tree casts the near one's shadow, so every side's outline overlaps by 80 % or more (85 % on average). Beside paths (`_03`, `_04`) nothing but trunk is below 2.2 m. Far trees: `forest_far.py`, fitted numbers.

| Id | Real tree and size | Recognised by | Parts (where, attached to) |
|---|---|---|---|
| `NT_Conifer_02` | young balsam fir, 3.2 m | dense crisp cone to the ground, pointed top | trunk 0.10; seven whorls from 0.15 up, each apex inside the next, on the trunk |
| `NT_Conifer_03` | Douglas fir / ponderosa, 21 m, trunk 0.85 | thick bare pole to 8 m, irregular crown, blunter top | fluted trunk with lighter bark plates; five broken stubs from the axis; eight whorls, off center |
| `NT_Conifer_04` | eastern white pine, 15 m, trunk 0.65 | tiers of flat ragged boughs, tips swept up, sky between, long on one side | trunk; nine tiers from 5 m, about 1.1 m apart, each of two or three fans from the axis; blunt top of two short fans |
| `NT_Conifer_05` | cedar, 12 m | narrow dense column, flared fluted foot, drooping sprays, nodding leader | trunk with 0.75 foot; nine overlapping skirts from 0.6 up; slim leaning tip from inside the top skirt |
| `NT_Conifer_06` | black spruce, 8 m, 1.6 wide | very slim, ragged, gaps, club at the top, dead twigs, lean | leaning trunk; seven twig stubs from the axis; eleven small whorls, thin waist under the club |

## Still to build
Next: the dead trees and the fallen tree, and `NT_Conifer_07`, a cedar with its lower crown gone (branches from 2.6 m, flared fluted foot, stubs above 2.2 m, a height and outline unlike `_05`). Birch, aspen, maple and the bushes wait for a new leaf design.

| Id | Real tree, size | Recognised by |
|---|---|---|
| `NT_Broadleaf_01` | red maple, 13 m, trunk 0.70 | forks at 3 m in three, full oval crown of clumps with sky holes |
| `NT_Broadleaf_02` | paper birch, 11 m | two leaning white stems with dark bands, light drooping crown |
| `NT_Broadleaf_03` | quaking aspen, 15 m, trunk 0.32 | straight pale stem with dark eyes, narrow high crown |
| `NT_DeadTree_01` | old snag, 9 m, trunk 0.75 | splintered top, broken limbs, bark patches, hollow |
| `NT_DeadTree_02` | dead spruce, 12 m, trunk 0.35 | grey, many short down-hanging branches, longest in the middle |
| `NT_FallenTree_01` | windthrow, 11 m, butt 0.75 | upright root plate 2.4, broken crown end, moss on top; top of trunk 0.9 up |
| `NT_Bush_01` | 1.45 high, 1.9 wide | a shape unlike the garden branch's round bush (bush over a mossy boulder, or a sapling thicket) |
| `NT_Bush_02` | 1.3 high, 2.7 x 1.6 | long, two unequal low humps, berries as color |
| `NT_Bush_03` | hazel, 1.8 high | upright vase, stems at the foot, uneven top |
