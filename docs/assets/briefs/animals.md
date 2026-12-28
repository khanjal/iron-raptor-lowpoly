# Brief: the animals (cat, collie, husky, cow, horse, pig, sheep, goat, hen)

Issue [#87](https://github.com/khanjal/iron-raptor-lowpoly/issues/87). Written with the `asset-brief` skill before any rebuild. United States reference (the animals of a US farm and household); style stays the faceted low-poly of `quadruped_builder.py` on the shared palette and the shared rig.

Heights and weights are rounded from the American Kennel Club breed standards (Border Collie, Siberian Husky); the cat is a typical non-pedigree house cat (the Cat Fanciers' Association does not register it, so its numbers come from veterinary anatomy references); chest, head and paw sizes of every species are estimates from veterinary anatomy and extension-service texts and photographs, not from breed standards. A range is the real spread (the table below divided by the height) with a little slack, widened where a real animal's numbers fall outside it: a model inside it reads as the animal, one outside it reads wrong whatever its colour.

## What was wrong (the thumbnails, issue #87)

| Seen | Cause in the numbers |
| --- | --- |
| head is a small wedge on a slab | the cat's head was 19 % of its trunk length (real 30-35 %) and much wider than long (1.66 times); the collie's 27 % (real 38 %) |
| no neck or shoulder | the head rings start at the back and run level with the spine; no shoulder blade or withers |
| narrow flat-sided body | the cat's 8-sided body section was a rectangle; no barrel (rib cage) and no tuck-up at the flank |
| thin legs, stub feet | straight tubes from elbow to ground, the foot a dark stub with no toes; the husky's legs were short and its chest too wide (the husky was 0.54 m tall with an elbow at 35 % of the height, real 50 %) |

## How the proportions are measured

All shares are of the back height **H** (top of the body over the withers) or the trunk length **L** (chest front to rump), so they hold at any size. `art/scripts/animal_proportions.py` measures a species dict by these definitions; `audit_animals.py` prints them and fails a species outside its range; `tests/test_animal_proportions.py` tests the table.

| Ratio | Meaning |
| --- | --- |
| `LH` | trunk length / back height |
| `width`, `depth` | widest and deepest body section, full size, / H |
| `elbow` | lowest point of the chest / H (what is left under the chest for the legs: leg length as a share of height) |
| `head` | head length along its slope (nose to the skull, where the ears sit; a horse's head is tipped 45 degrees, so its length counts, not its shadow on the floor) / L |
| `head_w` | head width at its widest (skull and cheeks) / head length |
| `carry` | top of the skull / H (the neck lifts the head above the back) |
| `leg_top`, `leg_low` | front leg width at the top ring and at the ankle / H |
| `paw` | front foot length / H |

## Per species: real measurements

| Species | Shoulder height | Trunk length (chest front to rump: point of shoulder to buttock) | Chest width / depth | Elbow height (legs) | Head length / trunk | Neck | Feet |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cat, domestic shorthair (4-5 kg) | 0.23-0.28 m | 0.30-0.38 m | 0.12-0.15 / 0.12-0.15 m | about 45 % of H | 0.09-0.11 m, 30-35 % | short; the head rides just above the back; head a round wedge, 0.07-0.08 m wide | small oval paws, 0.045-0.055 m long |
| Collie / farm dog (Border Collie; 14-25 kg) | 0.46-0.56 m | 0.52-0.62 m | 0.17-0.22 / 0.23-0.27 m | about 50 % of H | 0.19-0.23 m, 38 % | 0.15-0.2 m, raises the head 10-20 % above the withers | oval paws 0.09-0.10 m long |
| Husky (Siberian; 16-27 kg) | 0.51-0.60 m | 0.55-0.66 m | 0.19-0.24 / 0.25-0.29 m | about 50 % of H | 0.21-0.24 m, 36 % | strong, 0.15-0.2 m | large oval paws, 0.10-0.11 m |
| Golden retriever (25-34 kg) | 0.55-0.61 m | 0.60-0.70 m | 0.22-0.28 / 0.27-0.31 m | about 50 % of H | 0.22-0.25 m, 35 % | strong, medium; head carried a little above the back | round paws, 0.10-0.11 m |
| German shepherd (22-40 kg) | 0.55-0.66 m | 0.65-0.78 m (longer than tall, about 10 : 8.5) | 0.20-0.26 / 0.27-0.32 m | about 50 % of H | 0.24-0.27 m, 36 % | long, muscular, carried forward | oval paws, 0.10-0.12 m |
| Beagle (9-11 kg; the 15-inch variety) | 0.33-0.38 m | 0.40-0.48 m | 0.16-0.20 / 0.18-0.22 m | about 45 % of H | 0.17-0.20 m, 40 % | medium, clean; head carried up | round paws, 0.06-0.07 m |
| Bulldog (English; 18-23 kg) | 0.31-0.38 m | 0.40-0.50 m | 0.28-0.35 / 0.22-0.27 m | 30-40 % of H (a low, deep brisket) | 0.12-0.15 m to the skull, a muzzle of only 3-5 cm | very short and thick: the head sits on the shoulders | broad, thick paws, 0.08-0.10 m |
| Dachshund (standard; 7-15 kg) | 0.20-0.23 m | 0.38-0.46 m (about twice the height) | 0.11-0.14 / 0.13-0.16 m | about a third of H (the ground clearance) | 0.16-0.19 m, 40 % | long, carried up | large front paws for its size, 0.06-0.07 m |
| Stray (a medium mixed breed) | 0.40-0.55 m | about the collie's | as the collie | about 50 % | as the collie | as the collie | as the collie |
| Raccoon (5-12 kg) | 0.23-0.30 m (the back higher at the hips) | 0.40-0.50 m (head and body 0.40-0.70 m) | chunky, about 0.20 / 0.21 m | 30-35 % of H | 0.10-0.13 m, about 28 % | short; the head carried at the level of the back | hand-like front paws, 0.05-0.07 m |
| Virginia opossum (2-6 kg) | 0.15-0.25 m | 0.28-0.35 m (head and body 0.36-0.50 m) | 0.13-0.15 / 0.14-0.16 m | about 30 % | 0.10-0.13 m, a long pointed snout, about 40 % | short; the head carried low | small five-toed feet, 0.04-0.05 m |
| Striped skunk (2-6 kg) | 0.14-0.24 m (an arched back) | 0.25-0.33 m (head and body 0.33-0.46 m) | 0.15-0.17 / 0.16-0.18 m | 25-30 % | 0.07-0.09 m, about 30 % | short; the head carried low | small feet with long front claws |
| Red fox (4-8 kg) | 0.35-0.50 m | 0.45-0.60 m (head and body 0.45-0.90 m) | 0.15-0.20 / 0.20-0.24 m | about 50 % | 0.14-0.17 m, about 36 % | medium; the head carried a little above the back | small oval paws, 0.04-0.06 m |
| White-tailed deer (doe 40-70 kg, buck 60-130 kg) | 0.80-1.00 m (buck to 1.05 m) | 0.95-1.10 m (head and body 1.5-2.0 m) | 0.28-0.36 / 0.40-0.46 m | 55-60 % of H | 0.28-0.33 m, about 30 % | long; the head carried well above the back | narrow cloven hooves, 0.06-0.08 m |
| Black bear (60-250 kg) | 0.75-1.05 m | 1.2-1.5 m (head and body 1.2-2.0 m) | 0.50-0.62 / 0.50-0.60 m | about 45 % of H | 0.28-0.33 m, about 25 % | short and thick; the head carried at or below the back | broad flat feet, 0.20-0.25 m |
| Cow (Holstein) | 1.30-1.55 m | 1.5-1.8 m | 0.55-0.70 / 0.75-0.90 m | 43-50 % | 0.50-0.58 m, 30-33 % | short, level with the back | cloven hoof, 0.11-0.13 m long |
| Horse (riding, 15-15.2 hands = 1.52-1.57 m) | 1.45-1.65 m | 1.45-1.7 m | 0.40-0.58 / 0.75-0.95 m | 49-55 % | 0.60-0.70 m, 40-45 % | long, 0.7 m, head carried above the back | round hoof 0.13-0.15 m |
| Pig (domestic, market) | 0.75-1.0 m | 1.05-1.4 m | 0.50-0.65 / 0.50-0.65 m | 33 % | 0.36-0.45 m, 30-35 % | short and thick; jowl; ham at the rear | small cloven hooves |
| Sheep (adult ewe) | 0.65-0.85 m | 0.75-1.0 m | 0.30-0.40 / 0.40-0.50 m (wool adds 8 cm a side) | 40-45 % | 0.22-0.28 m, 28-33 % | short | small cloven hooves |
| Goat (dairy) | 0.70-0.90 m | 0.80-1.0 m | 0.28-0.35 / 0.40-0.50 m | 50 % | 0.22-0.28 m, 28-33 % | medium, raised | hooves, 0.07 m |
| Hen (laying hen, 2-2.5 kg) | 0.35-0.45 m high | a bird: body 0.25-0.32 m | 0.14-0.18 m wide | legs 30 % of height | head 0.06-0.08 m | upright S-neck, 0.12-0.15 m | four toes, 0.08-0.10 m span |

## The shape: what made them read wrong after #87 (issue #125)

The ratios above held, and the animals still looked like a straight tube on four posts with a horse's neck. The causes, and what the builder (`quadruped_builder.py`) and the species now do:

| Seen | Cause | Now |
| --- | --- | --- |
| the back and the belly two parallel lines | every body section a rounded box at about the same height | sections traced from the animal's side profile (top and bottom set apart: the withers high, the croup falling, the chest deep and forward of the front legs, the belly tucked up behind the ribs) |
| a box of a chest | the sections symmetric top and bottom | `body_keel` / `head_keel`: each section's lower half narrows towards the bottom (a rib cage's keel, a throat, a jaw) |
| legs stuck on under the body | each leg's first ring at the underside, straight down | the first ring inside the body at the shoulder or the hip (a profile ring may carry a fifth number, dx, to set it in), the upper arm and the thigh a little proud of the body |
| straight hind legs | the rings stacked vertically | the stifle forward of the hip and the hock behind it (the dogs' and cats' hind legs fold the other way from the old ones, so the gait solver measures each leg's folding direction on the rig) |
| a horse's neck on a dog | the neck's root on top of the back, rising steeply | the root inside the top of the chest, the neck forward and up at about 45 degrees (the horse's and the deer's still rise: theirs do) |
| a dog's face on a cat | a long sloping muzzle | a round domed skull, a steep short nose bridge, wide-based ears |

`animal_proportions.check_shape` measures these on the species numbers, and `audit_animals.py` and `tests/test_animal_proportions.py` fail an enforced species that misses them (shares of the back height H):

| Measure | Meaning | Limit |
| --- | --- | --- |
| `tuck` | how far the underline rises from the deepest point of the chest to the loin | at least 0.08 for the cats and dogs, 0.03 for the horse, cow, fox and deer, 0 for the rest |
| `front_in`, `hind_in` | how far the top of each leg is inside the body above its underside | at least 0.10 |
| `stifle` | how far the stifle (the most forward hind ring above 30 % of H) is in front of the hip | at least 0.03 |
| `hock` | how far the hock (the rearmost hind ring below the stifle) is behind the stifle | at least 0.06 |
| `root` | how far the top of the neck's root stands above the withers | at most 0.08 |

A straight tube on posts fails all of the first five (the test builds one from the collie). The farm animals of #87 had legs that started at the barrel's underside and a stifle that barely came forward; they got a shoulder and a thigh ring and a keel too. Triangles: dogs 1060-1164 (were about 1000-1050), cats 900 (676), farm animals 776-1040 (up by 40 each), within the budget below.

## Laid over real outlines: the dogs and the deer (2026-11-20)

The keels, set-in legs and bent hind legs above passed `check_shape`, and the dogs and deer still read wrong in the face, body and legs. The first real references, scored with `tools/silhouette.py --facing right` against the committed GLBs, show where.

**References.** One side view per model, all from PhyloPic, kept in the git-ignored `out/reference/` with their source, licence and attribution in `out/reference/SOURCES.json` (never committed). Each was chosen for a standing animal with its head in profile: a head turned to the viewer, or a body at an angle, moves the outline more than the model's faults do (the first set had four such, and the husky was laid tail to nose until `--facing` was added). All are saved facing right.

| Model | Reference (PhyloPic image, licence) | Overlap | Model length / real (same height) | Nose past the real one | Rear past the real one |
| --- | --- | --- | --- | --- | --- |
| Shepherd | German shepherd, `d149744f`, CC0 | 0.60 | 1.05 | 11 % | -6 % |
| Retriever | long-coated retriever type, `762af985`, CC0 | 0.59 | 1.49 | 30 % | 19 % |
| Beagle | scent hound standing, `b9bd2274`, CC0 | 0.57 | 1.11 | 17 % | -6 % |
| Husky | West Siberian laika (a spitz with a curled tail), `e4e0554d`, CC BY | 0.55 | 1.20 | 6 % | 14 % |
| Collie | long-coated herding type, `6c9cb19d`, CC0 | 0.49 | 1.24 | 7 % | 17 % |
| Stray | village dog walking, `bb2ba44c`, CC BY | 0.41 | 1.02 | 0 % | 3 % |
| Buck | white-tailed buck, `4584be20`, CC0 | 0.48 | 1.33 | 12 % | 21 % |
| Doe, fawn | elk cow walking, `97f83f5e`, CC0 (no antlerless deer in profile on PhyloPic; heavier than a doe) | 0.61 | 1.16 | 7 % | 9 % |

(Percentages are shares of the real animal's length with both outlines at the model's height. The bulldog and dachshund have no reference yet: PhyloPic has nothing close.)

**What the overlays show**, in every dog and deer:

| Seen (red: model only, blue: real only) | Cause | To change |
| --- | --- | --- |
| a red wedge in front of the face | the muzzle is a long tapering point, and the stop (the step from forehead to nose) is shallow | a shorter, blunter muzzle that ends in a block, with a clear stop; the deer's head shorter and deeper at the jaw |
| red behind the rump, blue above it on the husky | the tail sticks straight out and droops, longer than real | each breed's tail carriage: the husky's curled over the back, the shepherd's hanging in a low curve, the beagle's up, the collie's low with a lift at the tip, the deer's a short flag |
| blue under the chest and on the legs | the chest is too shallow and the legs too thin; the hind legs barely bend | a deeper chest (the brisket at about the elbow), thicker upper legs, and a sharper hock: the hind cannon sloping and the foot under or behind the hip |
| blue above the back of the neck (deer, collie, retriever) | the neck is carried forward like a dog's | the deer's neck upright, the head held high with big ears; the long-coated dogs' ruff and neck raised |
| a model longer than the real animal at the same height (1.2-1.5 on four of them) | the trunk and the head-to-tail span are long for the height | shorter trunks, or the same length with a taller back and head |

**Stylised, by the owner's choice.** The models need not be realistic: exaggerating the face or the body is fine where it makes the animal read as itself (a bigger head and ears, a blockier muzzle, chunkier legs and paws), as in "Stylised" for the cats. The overlap is therefore a guide, not a target of 1.0: a pass mark is set once the first rebuilt dog and deer have been looked at, somewhere above today's 0.41-0.61.

**Antler varieties (decided: one buck with several antler sets).** The buck carries five sets, each a mesh of its own on the Head bone (`species_wild.ANTLER_SETS`, made by `antler_tubes`; quadruped_builder keeps a part made with `option=` out of the joined body): Spike (one point a side, a near-straight spike clear of the ears), Forkhorn (a smaller beam that forks once), 6-point (the beam, the brow tine and one tine), 8-point (two tines) and 10-point (three tines: the antlers the buck always had, the same triangles, and the default). Points are counted a side, as hunters do. The manifest lists them as the `Antlers` option with "None (shed)"; the viewer has a row of pills for it, and a game hides all but one (README, "Parts with choices"), at random if it wants variety. Not done: mule-deer forked tines, elk, moose and caribou antlers (other species), non-typical racks, and a seed for small left-right differences; goat and sheep horns could use the same option mechanism.

**Order.** One dog (the shepherd: the cleanest reference) and one deer (the buck) first, with the overlay and a sheet against the committed model each round; then the other dogs on the same builder.

## Wild animals drawn again (2026-12-21)

The deer and the bear (`species_wild._adult`, `_fawn`, `_bear`) and the three small ones (`species_critters.py`, heads on `farm_heads`' feature lines) are drawn afresh in centimetres. The doe's and the bear's top line and underline were taken from PhyloPic side views (white-tailed doe `ccdfd1a8`, CC0; black bear `5a5dafa2`, CC0; viewed, not saved); the fawn, raccoon, opossum and skunk have no traced reference and follow this brief's ratios. The fox is unchanged.

| Animal | Body | Head | Ears, tail | Feet, markings |
| --- | --- | --- | --- | --- |
| Doe | upright neck, withers 93 cm, rump 96 | long, fine; nose set in the muzzle | ears 20 cm; a white flag | cloven; pale eye ring, muzzle band, throat and belly |
| Buck | the doe's, neck 38 % and chest 13 % wider, scale 1.04 | the doe's, with the antler sets set into the crown | as the doe | as the doe |
| Fawn | short body on long thin legs | short muzzle, domed forehead, big eyes | big ears; short tail | three rows of white spots a side |
| Black bear | level back, rump the highest, no shoulder hump | broad, tan muzzle, round ears | stub tail | flat paws, three short claws; one black all over, so that a recolour takes the whole coat |
| Raccoon | hunched back | black mask under pale brows | ringed bushy tail | four-fingered black hands |
| Opossum | low, grizzled | long pointed white face | small round black ears; long bare tail | pink four-fingered hands |
| Skunk | arched back, two white stripes | small, white blaze on the face and nape | a plume curled over the back | pale digging claws |

## Clips for the deer and the bear (2026-12-22)

For the campground at night. The models are unchanged; only clips are added (`art/scripts/clips_wild.py`, gallops on `clip_gallop.py`). Every one-shot starts and ends on Idle's first pose.

| Animal | Clip | Kind | What | Ground speed |
| --- | --- | --- | --- | --- |
| Deer (three) | Graze | loop, 5 s | front feet set well apart fore and aft, neck reaching out (up to 1.24 times as long), muzzle about 2 cm above the ground, short tearing pulls, chewing, an ear turn and a tail flick | 0 |
| Deer (three) | Alert | loop, 4 s | neck up, head level, ears forward, body still; one ear swivels back, the head turns a little, tail half raised | 0 |
| Deer (three) | Bolt | loop | bounding gallop, tail straight up as a white flag | doe 9.15, buck 9.51, fawn 7.0 m/s |
| Black bear | Run | loop | heavy rolling gallop, back flexing, head low | 6.4 m/s |
| Black bear | Eat | loop, 4 s | head down (muzzle about 4.5 cm above the ground), one forepaw forward, chewing, side tugs, lifts the muzzle once to swallow | 0 |
| Black bear | RearUp | one-shot, 4.5 s | rises on planted hind feet, front paws hanging, sniffs left and right, drops | 0 |

Not done: jaws do not move; no lying down.

## The cats' Run (2026-12-28)

For a cat that flees. The models and their other clips are unchanged (`art/scripts/cat_run_moves.py`, keyed by `clips_cat_run.py`).

| | Grown cats (seven) | Kitten |
| --- | --- | --- |
| Speed over the ground | 3.5 m/s | 2.4 m/s: the grown cats' times the square root of the leg's length (0.10 against 0.20 m) gives 2.5; rounded down so that a stride is a whole number of keys |
| Stride | 0.93 m in 0.267 s, 3.75 a second | 0.48 m in 0.2 s, 5 a second |
| A paw on the ground | a fifth of the stride, 53 ms | the same share, 40 ms |

Order: left hind and right hind a moment apart, a short flight stretched out, right fore, left fore, a flight gathered with the back round and the hind paws passing outside the forepaws. The forepaw on the other side lands first (a rotary gallop).

What it is based on (read as abstracts or summaries, not in full):

- Cats gallop on a treadmill at 2.25 and 4.0 m/s, in the rotary and in the transverse form (J. L. Smith and others, *Exp. Brain Res.* 94, 1993, 308-322): 3.5 m/s is a gallop, and either order is right.
- The lower back adds much to the step in a gallop and a half-bound, little in a walk or trot (A. W. English, *J. Morphol.*, 1980).
- The back is roundest from the last third of the hind legs' swing to their landing and most stretched just after they leave the ground (small mammals: *J. Exp. Biol.* 209, 2006, 3925).
- Within a gallop the strides get longer, hardly quicker; small animals take more of them (Heglund and Taylor, *J. Exp. Biol.* 138, 1988, 301-318).
- On the ground a paw stays shorter the faster the cat goes (Halbertsma, *The stride cycle of the cat*, 1983).

**Not found:** measured stride rates or shares on the ground for a cat at just this speed. 3.75 strides a second and a fifth are chosen from the above and from what the rig's legs reach.

**Where the rig limits it:** a foreleg has no elbow, so it reaches less far ahead in the stretched flight than a real cat's, and folds only at the wrist; the hind paws stay flat until they leave the ground.

## Golden hamster (`GN_Hamster_01`, the school's science room)

A Syrian hamster, 13 cm nose to tail tip, 7 cm high, 7 cm wide (`species_small.py`: drawn four times that size, shrunk once its clips are keyed). Idle and Walk (about 6 cm/s).

| Part | What it is |
| --- | --- |
| Trunk | one plump egg, belly nearly on the floor, the haunch swelling into the thighs; its front sinks into the head |
| Head | nearly a ball, about as high as it is long; puffed cheeks, a blunt high muzzle, chin tucked under; bulging bead eyes |
| Ears | small, round, thick, out to the sides; backs a shade off the coat |
| Legs, tail | very short, pink four-fingered hands and feet; a stub tail |
| Coat | golden back and belt (paintable apart), white belly, muzzle and cheeks, a dark cheek stripe |

Limits: 1,200-2,000 triangles; a planted paw drifts at most 0.5 cm (`tests/test_paw_slide.py`). It has no row in the proportion table below, so its ratios are not checked. No whiskers, and the cheek pouches do not fill.

## Proportion table: the audit's ranges

These are the ranges in `animal_proportions.RANGES` (the test checks that the script and this table agree). Every four-legged animal fails the audit outside them. The horse's depth and elbow ranges start at 0.48 and 0.47: the horseman's rule is that the girth is as deep as the leg is long from the elbow, so both are about half the height (the first estimate of 0.50 and 0.55 was too high). The wildlife's rows (#125) are estimates from wildlife references and photographs, like the dogs'; the fawn has its own row (a short body on long legs, a broad short head). The breeds' rows (#125) are estimates from the American Kennel Club standards' heights and photographs, like the collie's; the stray is checked against the collie's row. The hen is a biped and has its own table below.

| | LH | width | depth | elbow | head | head_w | carry | leg_top | leg_low | paw |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cat | 1.05-1.65 | 0.43-0.66 | 0.46-0.66 | 0.36-0.52 | 0.28-0.44 | 0.64-1.60 | 1.05-1.45 | 0.13-0.26 | 0.07-0.16 | 0.15-0.31 |
| collie | 0.95-1.35 | 0.30-0.50 | 0.44-0.58 | 0.44-0.54 | 0.31-0.44 | 0.45-0.88 | 1.05-1.30 | 0.12-0.18 | 0.07-0.11 | 0.15-0.24 |
| husky | 0.95-1.30 | 0.32-0.52 | 0.44-0.58 | 0.44-0.54 | 0.32-0.42 | 0.50-1.10 | 1.05-1.30 | 0.12-0.18 | 0.07-0.11 | 0.15-0.24 |
| retriever | 1.00-1.35 | 0.34-0.54 | 0.44-0.58 | 0.44-0.54 | 0.31-0.42 | 0.52-0.98 | 1.05-1.30 | 0.13-0.19 | 0.08-0.12 | 0.16-0.25 |
| shepherd | 1.05-1.35 | 0.32-0.50 | 0.44-0.58 | 0.44-0.54 | 0.32-0.44 | 0.44-0.80 | 1.05-1.35 | 0.12-0.18 | 0.07-0.11 | 0.15-0.24 |
| beagle | 1.00-1.35 | 0.36-0.54 | 0.46-0.60 | 0.42-0.52 | 0.32-0.44 | 0.48-0.96 | 1.05-1.35 | 0.13-0.19 | 0.08-0.12 | 0.16-0.25 |
| bulldog | 1.05-1.35 | 0.65-0.95 | 0.55-0.75 | 0.28-0.42 | 0.22-0.34 | 1.15-2.15 | 1.00-1.30 | 0.20-0.30 | 0.13-0.20 | 0.26-0.40 |
| dachshund | 1.65-2.20 | 0.45-0.70 | 0.58-0.78 | 0.25-0.38 | 0.32-0.46 | 0.38-0.75 | 1.20-1.55 | 0.18-0.30 | 0.11-0.19 | 0.24-0.38 |
| raccoon | 1.15-1.60 | 0.55-0.80 | 0.60-0.82 | 0.22-0.38 | 0.24-0.36 | 0.80-1.15 | 0.90-1.15 | 0.15-0.24 | 0.09-0.16 | 0.18-0.30 |
| opossum | 1.15-1.60 | 0.50-0.75 | 0.55-0.80 | 0.22-0.38 | 0.36-0.52 | 0.42-0.62 | 0.78-1.00 | 0.15-0.24 | 0.10-0.17 | 0.18-0.30 |
| skunk | 1.15-1.60 | 0.55-0.80 | 0.60-0.85 | 0.18-0.34 | 0.26-0.38 | 0.62-0.90 | 0.82-1.05 | 0.16-0.26 | 0.10-0.18 | 0.18-0.30 |
| fox | 1.05-1.40 | 0.32-0.48 | 0.40-0.56 | 0.44-0.58 | 0.32-0.44 | 0.45-0.95 | 1.05-1.30 | 0.10-0.16 | 0.055-0.09 | 0.09-0.22 |
| deer | 0.95-1.25 | 0.26-0.38 | 0.40-0.52 | 0.52-0.62 | 0.28-0.40 | 0.32-0.48 | 1.20-1.50 | 0.08-0.13 | 0.04-0.065 | 0.06-0.10 |
| fawn | 0.75-1.00 | 0.24-0.38 | 0.36-0.50 | 0.54-0.66 | 0.26-0.40 | 0.45-0.68 | 1.20-1.55 | 0.07-0.13 | 0.035-0.065 | 0.055-0.10 |
| bear | 1.20-1.55 | 0.48-0.68 | 0.50-0.66 | 0.36-0.50 | 0.22-0.32 | 0.75-0.95 | 0.82-1.02 | 0.20-0.30 | 0.13-0.20 | 0.20-0.30 |
| cow | 1.10-1.45 | 0.34-0.54 | 0.50-0.66 | 0.42-0.52 | 0.27-0.38 | 0.40-0.62 | 0.95-1.20 | 0.10-0.16 | 0.05-0.09 | 0.07-0.15 |
| horse | 1.00-1.25 | 0.26-0.38 | 0.48-0.64 | 0.47-0.60 | 0.38-0.50 | 0.30-0.45 | 1.15-1.45 | 0.07-0.12 | 0.045-0.07 | 0.05-0.11 |
| pig | 1.30-1.70 | 0.55-0.78 | 0.60-0.80 | 0.28-0.40 | 0.28-0.38 | 0.55-0.75 | 0.85-1.05 | 0.12-0.20 | 0.07-0.12 | 0.08-0.14 |
| sheep | 1.00-1.30 | 0.40-0.58 | 0.50-0.68 | 0.38-0.48 | 0.26-0.36 | 0.38-0.55 | 1.00-1.25 | 0.09-0.15 | 0.05-0.09 | 0.07-0.12 |
| goat | 1.05-1.35 | 0.34-0.50 | 0.50-0.66 | 0.44-0.54 | 0.26-0.36 | 0.38-0.55 | 1.00-1.30 | 0.09-0.15 | 0.05-0.09 | 0.07-0.12 |

### The hen's ranges (`animal_proportions.HEN`)

Measured by `measure_bird` on `biped_bird.CHICKEN_HEN`: H is the top of the head, the body is the egg-shaped trunk. A laying hen (Rhode Island Red, 2-2.5 kg) is about 0.40 m to the top of the head, her body 0.25-0.32 m from breast to tail root, 0.14-0.18 m wide, the shank (the bare leg) about 1.5-2.5 cm wide and 10 cm long with a feathered thigh above it, the toes 6-8 cm. Extension-service poultry guides and the American Poultry Association's standard give the same shape: a deep, full breast, a back that slopes up to a raised tail, and a short, thick neck that rises to a small round head.

| | LH | width | depth | legs | carry | shank | toe | tail |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hen | 0.60-0.90 | 0.34-0.52 | 0.45-0.65 | 0.22-0.38 | 1.15-1.45 | 0.04-0.08 | 0.14-0.24 | 0.95-1.25 |

(LH body length / H; width, depth the body's, / H; legs the underside of the body / H; carry the top of the head / the top of the back; shank the leg's width at the ankle / H; toe the toes' length / H; tail the top of the tail / the top of the back.)

## Stylised: the low-poly direction (asset-brief step 3)

With the right sizes the cats and dogs still read as thin and generic next to published low-poly ones. Looked at: the low-poly cats and dogs the owner shared (two sitting cats, a standing cat, a retriever, a small dog), sold as prints and STL models, and the survey's pet and animal sections (`docs/assets/style-comparison.md`, sections 2 and 3). What they do, in common (the habits of the style, not any one model):

- the head larger than real and rounder, the ears 1.5 to 2 times real, the eyes large;
- the coat in a few large colour blocks along the facets: a pale bib and belly, a light muzzle, socks, a darker saddle or cap; never thin stripes round the body;
- legs that stay thick down to a distinct paw block;
- a short, full tail; a face that reads from the front (a muzzle block and a pink nose).

**How far ours goes (the cat, the pilot on `pets-stylise`).** Overall length and height stay real, so the cat still fits beside a person or a chair. The head is 1.18 times real (the kitten's 1.32), within the head range. The ears are about 1.4 times real, in the coat's colour with a smaller pink inside (two thirds of the front face, a separate plate 0.8 mm in front of it), as the references and the owner's two reference models have them. The eyes are about 1.6 times the first build's (eye 0.24 to 0.38; the kitten's 0.30 to 0.46), still round with a black pupil: at 256 px that reads better than eyes set in sockets or looking straight ahead, which were tried and dropped (blender-assets, "Matching the references"). The legs are about 15 % thicker at the top and 30 % at the ankle, and the paw block is about 1.3 times wider and longer. The tail is a quarter thicker. The tabby is white at the bib, belly, muzzle and socks, with two or three broad saddle stripes on the top of the back. The legs and paws go past the real spread, so the cat row's `leg_top`, `leg_low` and `paw` are widened (to 0.26, 0.16 and 0.31) in the table above and in `animal_proportions.RANGES`. This is a deliberate stylisation, recorded here; it is not a correction of the real numbers in "Per species". Nothing else in the cat row moves. The dogs follow once the cat is agreed.

**The planes rebuild (2026-12-21, all the cats and dogs).** The same direction taken further, on a kit of its own (`art/scripts/pet_shapes.py`); it replaces the cat pilot's numbers above. Every section is an octagon with a flat top, sides and underside, so the facets are a few planes that follow the form. The skull and muzzle are one part and the neck another, and the step from a wide brow to a narrow muzzle makes a plane that looks forward and out, which the eyes lie on. A coat gives each plane a colour, so a marking ends on an edge. What is pushed past the real animal, deliberately: the heads (a cat's as wide as its body, 1.5 times as wide as it is long from the ears forward; the kitten's larger still; the dogs' about 1.15 times real and broad at the brow), the ears, the eyes, the paws, the shepherd's falling croup, the husky's curled brush and the bulldog's lips. So the cat row's `head`, `head_w` and `carry` and every dog row's `head_w` have a higher top in the table above. The trunks and legs stay inside the real spread and the back heights are the real ones.

**The finer version, and the cow and the fox (2026-12-21).** The owner compared the planes at about 1,000 triangles with the same drawings at about 2,000 to 2,400 and chose the finer one as the style for all the animals. The extra triangles go only where they show: the trunk's bevels and sides broken in two with the shoulder and the haunch standing out and the flank tucked in (`pet_shapes.fine_points`, `_muscles`), rounder legs, a mouth (on a cat first lip pads and a chin, since replaced: see "The cats' faces" below; on a dog a lower jaw under a dark line), toes or a split hoof. The cats carry four tail shapes (curl, straight, question, sweep) and move them. The fox is the dogs' drawing with fine legs, a narrow muzzle, tall black-tipped ears and a brush; the cow has its own, with a muzzle wider than its bridge, and Holstein blotches that step from plane to plane. Their `head_w` and `paw` (the fox's `depth` and the cow's `head` a little) have a higher top in the table above.

**The cats' faces (2026-12-22).** The muzzle pads read as paw toes and the nose over them as a beak. The head is now one loft from the crown to a short blunt muzzle: the nose lies on its end and is the foremost point by a few mm, the mouth (a short stem and two soft arms) is cut into it, dark, or pink on the Siamese and on the black coats so it shows, with a little chin behind. The eyes are almonds with upright slits (a kitten's rounder), the ears are seated in the skull and come to a point (the Siamese's are single triangles), the tuxedo and the calico have a narrow white blaze and the Siamese a mask with one clean edge a side. The bones are where they were.

**The horse, the sheep, the pig and the goat (2026-12-21, `species_farm.py`).** On the same kit, all inside the real spread of the table above. The horse is a bay with black points and a blaze, withers, a dip in the back, a round croup and a belly that rises to the flank, a deep neck in one skin with the trunk, one crest of mane with an uneven edge and single round hooves. The sheep's fleece is the trunk's own surface with every other point pushed out 11 % of the half width (`_woolly`): separate lumps were tried twice and read as cobbles laid on its back. The pig has an arched back, no neck to speak of and a curl of a tail; the goat sharp withers, hip bones, a sloping rump and an upright tail. Their heads (`farm_heads.py`) follow photographs looked at, not traced: the horse a straight bony face tipped about 50 degrees, a jowl twice as deep as the muzzle with its edge showing against the neck, the widest point at the eyes, a forelock, a dark muzzle that widens at the nostrils and a separate lower lip; the pig a steep forehead that breaks into a short level snout, jowls wider than the skull, a darker disc of a snout, a mouth line that turns up and big cupped ears held up and out; the goat a narrow triangle of a face, two white stripes from the horns past the eyes to a white muzzle, slanted nostrils over a split lip, leaf ears out to the sides, horns that rise together and part, and a beard. Eyes and ears are a little larger than real. The sheep and the goat have yellow eyes with a level, slotted pupil.

## Recognisable features (kept, faked, dropped)

- **Cat**: round head with a short muzzle, two upright triangular ears set wide (kept); eyes large and forward (kept); whisker pads (faked: a lighter muzzle where the coat has one; the mouth is a line in it); a long tail carried up with a curve (kept); the arched, tucked back and the rounded rump (kept: the body sections rise at the hips); toe splits (kept since the finer version: three toes to a paw).
- **Collie / farm dog**: long narrow head with a stop and a muzzle as long as the skull, half-folded ears, a ruff at the neck (the farm dog of #275, already there), a deep chest with a tucked waist, a tail with a hook (kept); feathered legs (faked with a colour).
- **Husky**: wolf-like head with a blunt, full muzzle and a pale mask, erect triangular ears set close, a thick coat that makes the body look broad and the neck full, a tail carried in a sickle curve over the back (kept); the face mask in white (kept as a coat colour); eyes ice-blue or brown (a variant, below).
- **Golden retriever** (#125): a broad skull and a strong muzzle, drop ears hanging beside the cheeks, a golden coat with lighter feathering under the tail, a straight tail carried level or low (kept); the feathering on the legs and chest (faked with the tail's underside only).
- **German shepherd** (#125): large upright ears, a long muzzle with a black mask, a tan dog with a black saddle down its back and sides, a bushy tail hanging in a sabre curve (kept); the sloping topline (dropped: the shared rig's body is level).
- **Beagle** (#125): a hound's head with long drop ears to the muzzle, a white muzzle and blaze, tan with a black saddle and white legs and belly, a tail carried up with a white tip (kept).
- **Bulldog** (#125): a huge broad head on almost no neck, a very short muzzle, small rose ears, a wide chest on short, thick, wide-set legs and narrow hips, a stub of a tail, white with fawn patches (kept); the undershot jaw and the wrinkles (dropped).
- **Dachshund** (#125): a long low body with about a third of its height under the chest, short thick legs, a long head with long ears, a tail carried in line with the back (kept); the dark chocolate coat is the palette's `dark_brown`.
- **Stray** (#125): the farm dog's build at 0.88 of its size with a medium coat, folded ears and dark patches on tan: a dog with no breed in particular.
- **Raccoon** (#125): a black mask across a white-edged face, rounded ears, a grey-brown chunky body with a back that rises to the hips, a bushy ringed tail (kept); the hand-like paws (dropped: a foot shape).
- **Opossum** (#125): a long pointed white face with a pink nose, bare black ears, a shaggy grey body on short legs, a long bare pink tail (kept).
- **Skunk** (#125): black with a white stripe up the face and two down the back, a small pointed head, a big bushy tail carried up and white at the top (kept).
- **Red fox** (#125): orange with a white chest and cheeks, black stockings, tall pointed ears with black tips, a long bushy tail with a white tip (kept).
- **White-tailed deer** (#125): a slim barrel on long thin legs, a long neck carrying a small head high, large ears held out, a tail white underneath; the buck with antlers (a main beam and tines), the fawn spotted (kept); the pale throat patch (kept as the cream jaw).
- **Black bear** (#125): heavy, a level back (no hump: that is the grizzly), a big head carried low with a tan muzzle, small round ears, thick legs, a very short tail (kept); the plantigrade foot (kept: the hind heel low behind the shin, a long foot forward; the front foot is the wide last leg ring).
- **Cow**: a deep barrel, a broad head carried level and tipped down with a wide muzzle, the knee halfway down the leg, a hoof (the bottom of the leg flared and dark), an udder, two horns and the Holstein patches (kept); the cloven split of the hoof (kept since 2026-12-21: two claws).
- **Horse**: a long arched neck, a long head tipped 45 degrees, a body as deep as the legs are long, a mane and a full tail, tall ears (kept); the hoof is round and dark (kept as the dark flared foot).
- **Pig**: a long barrel as deep as it is wide, short legs, a big wedge head with jowls ending in a flat snout, floppy ears over the eyes, a curly tail (kept); the cloven hoof (dropped).
- **Sheep**: a woolly barrel wider than the legs are apart, thin dark legs, a narrow dark face with ears out to the sides, a tuft on the crown (kept); the fleece's texture (dropped).
- **Goat**: a slim straight-backed body, a narrow head with a beard and a pair of scimitar horns, ears out to the sides, a short tail up (kept); wattles and teats (dropped).
- **Hen**: an egg-shaped body, a raised tail, a comb and wattle, four toes (kept); feathers (dropped).
- **Feet** (all): a visible foot that is wider and longer than the leg above it, in the coat colour or a darker or lighter sock, never a dark stub; a hoof for the farm animals (the bottom of the leg flares into a dark foot: a separate shape would cost triangles for a detail nobody sees at 10 m).

## Variants as paints (see #48)

A variant is a recolour (the paint system, `tools/paints.py`), not a second model; a coat gets a model of its own when the shape differs too (the solid cats below). Existing ids keep their coat. None of these animals has a `catalog.PAINTS` entry yet: the coats below are what to declare there once a rebuilt animal's coat colours are separate swatches (a follow-up of #48, not part of the proportions work).

| Model | Coats (paints) |
| --- | --- |
| `GN_CatTabby_faceted_01` | orange tabby (default), grey tabby, orange, black, grey (declared in `catalog.PAINTS`, issue #125). Tuxedo, calico and Siamese put their colours on other faces, so they are models of their own (variants of the tabby), as is the kitten |
| `GN_CatOrange_faceted_01` | orange with a cream muzzle, chin and chest bib ending between the forelegs (default), red, cinnamon, cream, fawn; straight tail |
| `GN_CatBlack_faceted_01` | black with yellow eyes (default), chocolate, cream, white; sweeping tail |
| `GN_CatGrey_faceted_01` | blue-gray with green eyes (default), dark blue, silver, taupe; slimmer, question-mark tail |
| `GN_DogCollie_faceted_01` | black and tan with a white collar, chest, paws and tail tip (default), brown and white, blue merle, yellow, brindle (the farm dog's coats, already in `DOG_SKINS`) |
| `GN_DogHusky_faceted_01` | grey and white (default), black and white, red and white, all white; eyes blue or brown |

The kitten (`GN_CatKitten_faceted_01`, issue #125) is a 10-12 week kitten: 0.15 m to the back (estimated from photographs and growth charts: 0.13-0.18 m at that age), its head 1.15 times the adult's (37 % of the trunk; a kitten's head is larger for its body than a cat's, estimated 35-45 %) and its eyes about 1.44 times the adult's; it is checked against the adult cat's ranges, which it passes, but a head above 40 % of the trunk would need a kitten row of its own in `animal_proportions.RANGES`. The other dogs (retriever, shepherd, beagle, bulldog, dachshund, stray; issue #125) are models of their own, not paints: their shapes differ. They are built on the farm dog's builder by `species_farm_dog.make_breed` (the collie's sections moved and scaled, the rig scaled to the breed's height); the old `make_dog` failed nearly every ratio (a retriever 0.58 wide for its height and 0.35 to the elbow, a dachshund 2.5 times as long as tall) and was removed.

## Views to check

For every rebuilt animal, in Blender with `look` (mode `angles`) and again in the site's viewer:

1. **Side (right)**: the profile. Head carried above the back with a visible neck, a chest that hangs lower than the belly, a tucked waist, the hips rounder than the shoulders, four legs with a bend at the hock, feet longer than they are wide, a tail with a shape of its own. Lay it over the real animal's: `python tools/silhouette.py <model id> --facing right` (the reference saved as `out/reference/<model id>.png` with its head on the right; `--ref` for one shared by several models) with a side-view silhouette of the species in `out/reference/` (git-ignored; never commit it). Read the overlay (red: only the model, blue: only the real animal) for where the back line, belly, legs and head go wrong, not only the overlap number.
2. **Front**: the body wider at the chest than the legs are apart; the head wider than the neck; two ears and two eyes visible; the legs under the shoulders, not at the sides.
3. **Top**: the body a barrel (widest at the rib cage, narrower at the waist), the head a wedge that narrows to the muzzle, the tail laid along the body.
4. **Three-quarter**, and at 10 m (the size in the game): it reads as the animal in a silhouette.

## Checklist for every animal

- [ ] `audit_animals.py` has no problem (parts, joins, spacing, size and proportions).
- [ ] The ratios in the table above.
- [ ] The side outline laid over a real side view (`tools/silhouette.py`), and the differences it shows fixed or named.
- [ ] A neck and shoulder you can see from the side; the head is not a continuation of the spine.
- [ ] Barrel chest and tucked waist (dogs and cat); the legs are not longer than the trunk is deep.
- [ ] Feet (paws or hooves), not stubs.
- [ ] Faces -Y, origin on the floor, palette colours only, the same bone names and clips (dogs Idle / Walk / Trot / Run; the others Idle / Walk), the same ids.

## Budget and markers

The cats, the dogs, the fox, the cow, the horse, the sheep, the pig and the goat are about 1,670-2,700 triangles since 2026-12-21 (`pet_shapes.FINE`); the other faceted animals are 500-1500 triangles (`docs/from-game/asset-list.md` class table); the rebuild may add up to about 30 % for the head, chest and paws. No hinge, slide, light or sound markers: the animals are rigged (`quadruped_rig.py`), not marked.

## Verdicts

| Model | Verdict | Reason |
| --- | --- | --- |
| Cat | rebuilt (#88) | head too small, slab body, long thin legs |
| Collie | rebuilt (#88) | head short and wide, no shoulder, stub feet |
| Raccoon, opossum, skunk, fox, deer (doe, buck, fawn), bear | rebuilt (#125) | 8-sided slab bodies and 6-sided heads (now 10 and 8, as the farm animals'); the deer's trunk was shorter than it was tall, its chest shallow and its head carried low (LH 0.89, depth 0.38, carry 1.18), now a longer, deeper body, a long neck and big ears; the others were within their new ranges; then all eight got the shape rework's keels, legs that start inside the body and a bent hind leg |
| Retriever, shepherd, beagle, bulldog, dachshund, stray | rebuilt (#125) on the farm dog's builder | the old `make_dog` failed width, depth, elbow and head width on all six (and the length on the beagle and dachshund) |
| Husky | rebuilt (#88) | short and broad, chest hung too low (elbow at 35 % of the height, real 50 %) |
| Cow, horse, pig, sheep, goat | rebuild (done) | same causes (issue #87): bodies 8-sided slabs, thin legs with the knee too high, small wedge heads |
| Hen | rebuild (done), own check | a bird: the body is egg-shaped, the tail and wing shapes matter; it has its own table (`HEN`) |
