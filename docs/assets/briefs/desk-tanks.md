# Small animals in a tank on a desk

Asked for by the game Next Cube Over, whose players want a small animal at their desk: "fish, turtle, lizards", a turtle in water and one on land, spiders and snakes. Script `art/scripts/desk_tanks.py`, rows in `tools/catalog_tanks.py`, tests in `tests/test_desk_tanks.py`.

## Real sizes

| What | Real | Here | Source |
|---|---|---|---|
| Tank | the common 5.5 gallon tank, 16 x 8 x 10 in (0.406 x 0.203 x 0.254 m) | 0.406 x 0.206 x 0.262, with its rims | retail listings |
| Betta's cube | nano cubes of 2 to 3 gallons, about 20 cm | 0.216 x 0.206 x 0.222 | general knowledge |
| Neon tetra, platy | 3 to 4 cm, 4 to 6 cm | 3.6 cm, 4.2 and 4.6 cm | general knowledge |
| Betta | body about 5 to 6 cm, fins longer on the male | body 5 cm, fins 4 cm | general knowledge |
| Red-eared slider | hatchling 3 cm, adult 15 to 25 cm of shell | a young one, 8.4 cm of shell | general knowledge |
| Eastern box turtle | adult 11 to 18 cm of shell, high domed | 11 cm, 4.4 cm high | general knowledge |
| Leopard gecko | adult 18 to 25 cm with its fat tail | 16 cm along its bend | general knowledge |
| Bearded dragon | adult 40 to 60 cm | a young one, 21 cm | general knowledge |
| Corn snake | 60 to 180 cm | a young one, about 75 cm | general knowledge |
| Red-knee tarantula | legs 12 to 14 cm across | 12 cm | general knowledge |

The animals' sizes were not looked up beyond search listings. **A real keeper needs more room**: a turtle, a dragon or an adult snake outgrows this tank. It is drawn this small because it has to fit on a desk.

## What makes each one read

- **Fish**: neon tetras by the bright stripe with red under it; platies by one strong color; the betta by a tail wider than its body is long.
- **Water turtle**: a flat green shell with a yellow rim, yellow stripes and the red mark behind the eye; a dock out of the water under a lamp.
- **Box turtle**: a high dome with gold rays on brown, thick legs, a red eye; soil, moss and half a log.
- **Leopard gecko**: yellow with dark spots, eyes that stand out, a fat ringed tail.
- **Bearded dragon**: a wide flat body with spines along the sides, a wedge of a head with a dark fringe under it, on a branch under a lamp.
- **Corn snake**: orange with red saddles edged in black, one loop on the ground and the neck lifted.
- **Tarantula**: a round abdomen, a pale shield, eight bent legs with orange knees and a pale ring.

## Parts

Every tank: foot and rim of black plastic (14 mm high); glass, 4 mm inside them, drawn only at its edges and as two bands of light, because a whole see-through pane laid a gray film over the animal; a printed sheet on the back pane, black from behind; a bed of sand or soil, 3.4 to 4.6 cm deep, that fills the glass. Water shows at its edge only, as in the fish bowl. Terrariums have a wire lid; a lamp stands on the lid, or over the turtle on two rails across the rim. Lamps and the filter have a cord over the back rim down to the desk; the betta and the unheated terrariums have no appliances.

What moves (glTF node names; the pivot is the node's origin):

| Model | Parts | For |
|---|---|---|
| GD_Aquarium_01 | `Fish1` to `Fish5`, each about its middle | swimming. Free: the middle 0.30 x 0.10 m between 0.10 and 0.20 high |
| GD_BettaTank_01 | `Body`, `Tail` on it | swimming, the tail fanning |
| GD_TurtleTank_01 | `Body`; on it `Head`, `LegFront_L/R`, `LegHind_L/R` | swimming left of the dock |
| GD_BoxTurtleTank_01 | `Body`, `Head` on it | looking round, a step |
| GD_GeckoTank_01 | `Body`; `Tail` and `Head` on it | breathing, looking, the tail tip |
| GD_DragonTank_01 | `Body`; `Tail` and `Head` on it | breathing, nodding |
| GD_SnakeTank_01 | `Head`, `Tongue` on it | looking, flicking the tongue |
| GD_TarantulaTank_01 | `Body`, `FrontLegs` on it | settling, lifting the front legs |

Budget: 2,700 triangles each. No rigs and no clips: a game moves the parts.

## Missing from the family

Seahorse, shrimp, axolotl, newt, tortoise, chameleon, iguana, ball python, jumping spider, tree frog, dart frog, hermit crab, snail, stick insect, ant farm, gerbil, mouse, parakeet.
