# A rabbit, a macaw and a tortoise

Pets for the game Next Cube Over that are neither a cat nor a dog. Script `art/scripts/companion_pets.py`, rows in `tools/catalog_companions.py`, tests in `tests/test_companion_pets.py`.

## Real sizes

General knowledge, not looked up further.

| What | Real | Here |
|---|---|---|
| House rabbit, sitting | 30 to 40 cm long, back at 18 to 20 cm, ears 8 to 11 cm | 0.36 long, back at 0.18, 0.31 to the ear tips, 0.15 wide |
| Scarlet macaw, standing | 81 to 90 cm from bill to tail tip, more than half of it tail; a wingspan of about 1 m | smaller, as a pet beside a chair: 0.38 high, 0.56 along the back and tail, wings 0.6 across |
| Hermann's or young sulcata tortoise | 15 to 30 cm shell | shell 0.24 long, 0.18 wide, 0.17 to the top on its board; board 0.32 |

## What makes each one read

- **Rabbit**: a round back that is highest behind, a big haunch over a long flat hind foot, short forelegs, upright ears that are pink inside (color in the surface), a white scut, a split lip, eyes on the sides of the head.
- **Macaw**: upright, a bare white cheek round a yellow eye, a big pale hooked bill with a black tip and a black lower half, wings red, yellow and blue from the shoulder to the tip, a long tail, two toes ahead and two behind.

- **Tortoise**: a high dome of large plates with dark grooves and a row of small ones round the rim, thick bent legs with blunt claws, a small head on a bare neck, a dark opening under an arched rim. It lies on a skateboard, as some pet tortoises do for fun, and because a walking one never keeps up.

## Parts and bones

One skinned mesh each. Trunk on `Hips`, `Chest` and `Neck1` (it bends softly), `Head`, `Lid_L/R` (a shut eyelid that lies inside the head while the eye is open), `Tail1`.

- Rabbit: `Ear_L/R`; `FrontUpper/Lower/Foot`, `HindUpper` (the haunch), `HindLower`, `HindFoot`.
- Macaw: `Jaw`; `Wing1` and `Wing2` (one blade that bends at the wrist); `LegUpper/Lower/Foot`.

- Tortoise: `FrontUpper/Lower/Foot`, `HindUpper/Lower/Foot`; `Board`, and on it `Wheels_F` and `Wheels_B`, one axle with its two wheels each. The shell is on `Hips` and bends nowhere.

## Clips

| Clip | Rabbit | Macaw |
|---|---|---|
| `Idle`, 6 s | breathes, twitches its nose, looks round, flicks an ear | looks about in jerks with its head aslant, opens its bill |
| `Walk` | a hop: both hind feet push, it lands on the forepaws (0.55 m/s) | waddles, toes turned in (0.2 m/s) |
| `Run` / `Fly` | long low bounds (3 m/s) | two wing beats, level, its feet drawn up, 0.95 m above the floor (2.6 m/s) |
| `Sit` | chest up on straight forelegs | low on its legs |
| `LieDown`, `Sleep`, `GetUp` | belly and chin down, ears along the back, eyes shut | head turned round onto its back, eyes shut |

`LieDown` and `GetUp` play once. The tortoise: `Idle` looks about slowly (8 s), `Walk` paddles beside the board (0.15 m/s), `Roll` with the feet up and the neck out (2.2 m/s), `Sit` half drawn in, `Sleep` with the head in the shell and the legs drawn up against it. The wheels turn with the ground in `Walk`. In `Roll` they would turn 124 degrees from one key to the next and seem to stand still or go backwards, so they turn 9 times where they should turn 41.

Budget 3,000 triangles each.

## Missing from the family

Lop-eared and dwarf rabbits, a budgerigar and a cockatoo of this kind, a perch.
