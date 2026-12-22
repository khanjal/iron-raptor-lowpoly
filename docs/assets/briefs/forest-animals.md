# Brief: the forest animals of a campground at night

For a game map: a campground in the woods, at night, seen from a few metres and by flashlight. United States animals. Issues [#104](https://github.com/khanjal/iron-raptor-lowpoly/issues/104), [#123](https://github.com/khanjal/iron-raptor-lowpoly/issues/123) and [#124](https://github.com/khanjal/iron-raptor-lowpoly/issues/124). The style is that of the finished pets and wild animals (`animals.md`): faceted planes that follow the form, colour in a few blocks cut into the surface, big readable heads. Sizes are typical adults from general field-guide knowledge, rounded; they were not checked against a particular source. No reference picture was saved.

Every animal: one mesh, one palette material, faces -Y, existing palette colours, an `Idle` that closes, and two or more varieties. A preset recolours whole zones; a different shape is a model of its own.

## What makes them read in the dark

The outline first, then the pale parts, then the eyes. So each one gets its outline pushed (ears, tail, crest, bill), one pale block a flashlight picks up (throat bib, tail flag, belly) and large eyes with a glint.

## Group 1: owl, coyote, new clips for the deer and the bear

| Animal | Real size | What says it is that animal | Colours | Triangles |
| --- | --- | --- | --- | --- |
| Great horned owl | 0.55 m bill to tail, about 0.50 m tall on a perch, wingspan 1.25 m | a barrel with no neck; two wide-set ear tufts; a flat rusty face disc with a black edge; huge yellow eyes facing forward under a pale V; white throat bib; barred front; feathered legs, black talons | brown back, tan and cream front, rust disc | 900-1,500 |
| Coyote | 0.58 m at the shoulder, trunk 0.80 m, tail 0.35 m | between a fox and a shepherd: leggy, narrow chest, long thin muzzle, big upright ears, a bushy tail carried low with a black tip | grizzled grey-tan back, tan legs, ears and muzzle, cream throat and belly, yellow iris | 2,000-2,400 |
| White-tailed deer (doe, buck, fawn) | as in `animals.md` | unchanged models | unchanged | unchanged |
| Black bear | as in `animals.md` | unchanged model | unchanged | unchanged |

Varieties: owl eastern brown, pale (northern), dark (Pacific); coyote gray-tan, desert (pale), dark. The deer and the bear have theirs.

Pushed past the real numbers: the owl's head a tenth wider and its eyes and tufts about a third bigger; the coyote's ears a tenth taller. Nothing else.

### Clips

| Animal | Clip | Kind | What happens |
| --- | --- | --- | --- |
| Owl | `Idle` | loop, about 8 s | grips a perch and breathes; the head turns far to one side (about 120 degrees), holds, comes back, turns a little to the other |
| | `TakeOff` | transition, about 1 s | crouches, leans, opens the wings, pushes off; ends on the first frame of `Fly` |
| | `Fly` | loop | slow deep silent beats, legs tucked, head level |
| | `Glide` | loop | wings held out, small corrections |
| | `Land` | transition, about 1.2 s | from the first frame of `Fly`: body up, wings and tail braking, legs forward, wings fold; ends on the first frame of `Idle` |
| Coyote | `Idle`, `Walk`, `Trot`, `Run` | loops | the dogs' gaits, fitted to its longer legs |
| | `Howl` | one-shot, about 4 s, from and to `Idle` | sits back a little, muzzle up to about 60 degrees, ears back, holds with a tremble, comes down |
| Deer | `Graze` | loop | muzzle at the grass, small tearing pulls, one ear turns, a tail flick |
| | `Alert` | loop | neck straight up, ears forward, still, one ear swivels |
| | `Bolt` | loop | a bounding gallop, the white tail up as a flag |
| Bear | `Run` | loop | a heavy rolling gallop |
| | `Eat` | loop | head down at food on the ground, jaw end working, one front paw holding |
| | `RearUp` | one-shot, about 4 s, from and to `Idle` | rises on its hind legs, sniffs left and right, drops back onto all fours |

All clips play in place; the game moves the model. A looping gait has its ground speed in `art/data/gaits.json`.

**Origin of the owl:** between its feet, at the top of what it sits on. The soles are at height 0 and the tail ends above 0, so it can be put on a branch, a post or the ground. The toes curl round a branch about 6 cm thick.

### Owl: parts

A bird is drawn with its wings open and saved with them folded: the wing is three bones (upper arm, forearm, hand), each with rigid feather plates, that fold over each other against the body. The same bones serve the other birds.

| Part | Size (w x d x h, m) | Centre height (m) | Attaches to |
| --- | --- | --- | --- |
| Trunk | 0.20 x 0.19 x 0.36, leaning back about 20 degrees | 0.25 | |
| Head with disc | 0.17 x 0.15 x 0.13 | 0.43 | sunk into the trunk's top, no visible neck |
| Ear tufts | 0.03 x 0.02 x 0.055 | 0.51 | the head's upper corners |
| Eyes, bill | eye 0.035 across; bill hooked, 0.02 long, black | 0.44 | inlaid in the disc |
| Wing: arm, forearm and hand plates | open 0.54 long each side, 0.24 deep, 5 mm thick; folded 0.30 long | shoulder 0.34 | the trunk's side, the shoulder end sunk in |
| Tail | folded 0.07 wide, 0.20 long; opens to 0.20 | 0.10 | the trunk's rear end |
| Legs | feathered, 0.045 thick, 0.08 of them showing | 0.05 | sunk into the trunk's underside |
| Toes and talons | two forward, two back, each 0.05 | 0.01 | the legs' ends |

### Coyote: parts

The drawing of the dogs and the fox (`species_farm_dog._dog_drawing`), so its parts, joints and welds are theirs. New: the proportions above, the coat, and the tail's hang.

## Group 2 and 3 (after group 1)

Raccoon, skunk and opossum exist and get new clips. New: rabbit, squirrel, beaver; loon, mallard, crow, bat, three songbirds and a frog. Their tables are added here before they are built.
