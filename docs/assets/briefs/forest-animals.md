# Brief: the forest animals of a campground at night

For a game map: a campground in the woods, at night, seen from a few metres and by flashlight. United States animals. Issues [#104](https://github.com/khanjal/iron-raptor-lowpoly/issues/104), [#123](https://github.com/khanjal/iron-raptor-lowpoly/issues/123) and [#124](https://github.com/khanjal/iron-raptor-lowpoly/issues/124). The style is that of the finished pets and wild animals (`animals.md`): faceted planes that follow the form, colour in a few blocks cut into the surface, big readable heads. Sizes are typical adults from general field-guide knowledge, rounded; they were not checked against a particular source. No reference picture was saved.

Every animal: one mesh, one palette material, faces -Y, existing palette colours, an `Idle` that closes, and two or more varieties. A preset recolours whole zones; a different shape is a model of its own.

## What makes them read in the dark

The outline first, then the pale parts, then the eyes. So each one gets its outline pushed (ears, tail, crest, bill), one pale block a flashlight picks up (throat bib, tail flag, belly) and large eyes with a glint.

## Group 1: owl, coyote, new clips for the deer and the bear

| Animal | Real size | What says it is that animal | Colours | Triangles |
| --- | --- | --- | --- | --- |
| Great horned owl | 0.55 m bill to tail, about 0.50 m tall on a perch, wingspan 1.25 m | a barrel with no neck; two wide-set ear tufts; a flat rusty face disc with a black edge; huge yellow eyes facing forward under a pale V; white throat bib; barred front; feathered legs, black talons | brown back, tan and cream front, rust disc | 1,500-2,000 (built: 1,712; it carries two sets of wings, the folded shields and the open wings with five fingers each) |
| Coyote | 0.58 m at the shoulder, trunk 0.80 m, tail 0.35 m | between a fox and a shepherd: leggy, narrow chest, long thin muzzle, big upright ears, a bushy tail carried low with a black tip | grizzled grey-tan back, tan legs, ears and muzzle, cream throat and belly, yellow iris | 2,000-2,400 |
| White-tailed deer (doe, buck, fawn) | as in `animals.md` | unchanged models | unchanged | unchanged |
| Black bear | as in `animals.md` | unchanged model | unchanged | unchanged |

Varieties: owl eastern brown, pale (northern), dark (Pacific); coyote gray-tan, desert (pale), dark. The deer and the bear have theirs.

Pushed past the real numbers: the owl's head a tenth wider and its eyes and tufts about a third bigger; the coyote's ears a tenth taller. Nothing else.

### Clips

| Animal | Clip | Kind | What happens |
| --- | --- | --- | --- |
| Owl | `Idle` | loop, 8 s | grips a perch and breathes (2.5 mm); the head turns 120 degrees to its left, quick start and soft stop, holds 1.5 s, comes back, turns 40 to the right, holds, comes back |
| | `TakeOff` | transition, 0.8 s | crouches and leans, the wing comes out of the folded shield between one key and the next, pushes off with the first full downstroke; starts on `Idle`'s first pose and ends on `Fly`'s |
| | `Fly` | loop, 0.23 s a beat (4.3 a second) | downstroke 60 % of the beat, the wrist drawn in on the way up, tips lag, the body bobs 2.4 cm, the head carried forward and steady, legs tucked, toes closed |
| | `Glide` | loop, 3 s | wings held out a little raised, small tip and tail corrections |
| | `Land` | transition, 1.2 s | from `Fly`'s first pose: body up, tail fanned, two short braking beats, legs forward, toes open and grip, the wing folds; ends on `Idle`'s first pose |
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

### Owl: the wing beat

No published measurement of a great horned owl's wing beat was found (searched December 2026). The rate is therefore worked out with C. J. Pennycuick's formula for birds in steady cruising flight ("Wingbeat frequency of birds in steady cruising flight: new data and improved predictions", Journal of Experimental Biology 199, 1996), fitted to 47 species: mass^(3/8) x gravity^(1/2) x span^(-23/24) x wing area^(-1/3) x air density^(-3/8). A bird of 1.4 kg with this model's span of 1.25 m and wing area of 0.26 m2 (body between the wings included) gives 4.1 beats a second; `Fly` is 14 frames at 60 a second, 4.3. It is an estimate, not a measurement of an owl.

### Owl: left as it is

- The toes lie over the upper part of the branch with the talons in the bark. Curling them right round needs a second bone per group of toes.
- In flight the head's lower rim stands slightly out of the collar. Five settings of the neck were compared (levelling 75, 90 and 100 %, head carried higher or lower): every other one pushes the neck out through the white bib, so the first was kept.

### Coyote: parts

The drawing of the dogs and the fox (`species_farm_dog._dog_drawing`), so its parts, joints and welds are theirs. New: the proportions above, the coat, and the tail's hang.

## Group 2 and 3 (after group 1)

Raccoon, skunk and opossum exist and get new clips. New: rabbit, squirrel, beaver; loon, mallard, crow, bat, three songbirds and a frog. Their tables are added here before they are built.
