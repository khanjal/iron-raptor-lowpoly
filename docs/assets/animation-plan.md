# Animation plan: which clips each kind of body should have

Status: a proposal with samples (issue #143). The walking insects and arachnids have their first round in `site/models/`; the other groups not yet. Existing clip names do not change.

## What there is now (from `site/manifest.json`)

| Group | Models | Clips now | Bones | Made by |
|---|---|---|---|---|
| People and aliens | 11 + 4 | Idle, Walk, Run, Sit | 65, with fingers | `gp_clips.py` (Carry and CarryOne exist in code only) |
| Dogs | 8 | Idle, Walk, Trot, Run | 24 | `quadruped_idle.py`, `quadruped_walk.py` |
| Cats | 5 | Idle, Walk | 24 | same |
| Farm: cow, goat, horse, pig, sheep | 5 | Idle, Walk | 24 | same |
| Wild: bear, deer (3), fox, opossum, raccoon, skunk | 8 | Idle, Walk | 24 | same |
| Turkey tom | 1 | Display | 29 | `turkey_display.py` |
| Hens (chicken, turkey) | 2 | none | 18 | rig in `biped_bird.py`, no clips |
| Flying insects | 7 | Idle, Fly | 4 to 14 | `insect_anim.py` |
| Walking insects | 13 | Idle, Walk (ladybug also Open) | one per leg | same |
| Cricket, grasshopper | 2 | Idle, Hop | hind legs only | same |
| Spiders, scorpion | 5 | Idle, Walk | one per leg | same |

There are no snakes, frogs, fish, rabbits, rodents or robots yet (issues 76, 104, 124, 127, 141); their rows below are for when they come.
Every clip today is a loop. `tests/test_glb_clips.py` fails any clip whose last key is not its first.

## The samples (built on real rigs, exported as GLB, measured)

Four models: tabby cat, horse, wolf spider and the new farmer. Built by `tools/build_clip_samples.py` into `out/anim/` (not committed), checked by
`tools/clip_check.py`, drawn as film strips by `art/scripts/film_strip.py`, shown together in one page by `tools/build_clip_preview.py`.

| Model | Run | Attack | Death | Extra |
|---|---|---|---|---|
| Cat | rotary gallop, 3 strides a second, 1.9 m/s | claw swipe, 1.0 s | sinks, rolls onto its side, 1.6 s | Sit |
| Horse | transverse gallop, 2.1 strides a second, 7.2 m/s | hind kick, 1.2 s | front knees first, then onto its side, 2.2 s | Eat (graze) |
| Wolf spider | sets of four legs, 4 cycles a second | rears, lunges, grabs, 0.8 s | tumbles onto its back, legs curl in, 1.6 s | Threat display |
| Farmer | jog with two flights a cycle, 2.4 m/s | right cross, 0.9 s | falls backwards, 1.8 s | Jump, 0.41 m high |

What they showed:

- **The gallop is one engine with settings** (`clip_gallop.py`): cat and horse differ only in numbers, so the other four-legged animals can use it too.
- **Planted feet stay put**: at most 4 mm of slide in the new runs. For comparison, today's person Run slides 171 mm on the new body and sinks 64 mm into the floor; today's cat Walk slides its front paws 95 mm and never lifts them, and the horse's Walk slides 59 mm.
- **The spider clips ran unchanged on the house spider** and the person clips on the old farmer: writing them per body plan works.
- Known weak spots: shoulders stretch in the four-legged gallops (no shoulder blade or elbow bone); folding hooves and shins pass briefly into the thigh or belly; the farmer's Run is a jog, a sprint would need a longer stride; the spider's fangs do not move.

### What the rigs need first
| Rig | Missing | Needed for |
|---|---|---|
| Insects, spiders, scorpion | done: `crawler_rig.py` adds a knee (`Shin_`) and ankle (`Tip_`) joint to every leg from the leg's own rings of vertices | Run, Attack, Death |
| Flying insects (not the mosquito) | leg bones, an abdomen bone | Walk, Land, Death, sting |
| Scorpion, mantis, stag beetle, spider | done for tail, claw, foreleg and jaw bones (`crawler_rig.py`; ant and earwig too); spider fangs still to do | Attack |
| Four legs | hooves weighted to the foot bone only; later an elbow | kneeling, lying down |
| Hens, turkeys | nothing: they only need clips | all |
| Four legs, aliens | an ear bone each side (four legs); `Eye_L`, `Eye_R` where the eye is a part of its own | Look |

The walking insects, spiders, scorpion and hoppers have their round: `art/scripts/clips_crawlers.py` gives Run (not the hoppers: Hop is theirs), Attack, Hit and Death (spiders also Threat), keyed by the normal site build (`tools/build_site_assets.py`).

## Rules for the new clips

- **One clip name means one thing everywhere**: `Run`, `Attack`, `Hit`, `Death`, `Jump`, `Eat`, `Sleep`, `Sit`, `TurnL`, `TurnR`. A second kind of the same thing gets a suffix (`Attack2`, `Idle2`), so a game can ask any creature for `Attack`.
- **One-shots start and end at the first frame of `Idle`**, so any clip can follow any other and the loop test still holds for them. Only *held* clips (Death, and later KnockedDown) end elsewhere.
- **Death ends lying still**: the last 15% does not move, the body rests on the floor with its weight over what touches it.
- **In place.** The game moves the root. A pounce or a jump rises in place; `Jump` has its flight in the clip.
- **Written per body plan**, sizes measured from the rig (leg length, hip height, reach), so a new coat, breed or outfit gets the clips without extra work.

### In the test and the viewer
- `tools/catalog.py` holds two lists, `ONE_SHOT_CLIPS` and `HELD_CLIPS`; the manifest repeats them for the site.
- `tests/test_glb_clips.py`: held clips are exempt from "last key equals first" and get their own test instead (starts at Idle's first pose, still at the end, lowest point on the floor). All others stay under the present rule.
- Viewer: a loop plays as now. A one-shot plays once and holds its last pose (`LoopOnce`, `clampWhenFinished`), and the play button becomes **Replay**. Choosing it again also replays it. Reduced-motion visitors see the last pose.

## The clips, per body plan

P1 = a game needs it, P2 = makes the model useful in a scene, P3 = nice to have. "Loop" repeats; "once" returns to Idle; "held" stays.

### People and aliens (15 models, one rig)
| Clip | Kind, length | Notes | P |
|---|---|---|---|
| Run (new) | loop 0.7 s | The present Run never leaves the ground; a real run has two flights a cycle | 1 |
| Attack (punch) | once 0.9 s | Hips lead, then shoulder, then fist | 1 |
| Attack2 (swing), Throw | once 1.0 s | Swing needs a hand socket for tools; both hands for an axe | 1 |
| Hit | once 0.5 s | Chest and head thrown back, a half step | 1 |
| Death | held 1.8 s | | 1 |
| Jump | once 1.2 s | Real gravity | 1 |
| Crouch, CrouchWalk | loop 4 s, 1.1 s | | 2 |
| Carry, CarryOne | loop 4 s | Already written: only add to the site build | 2 |
| Wave, Point, ThumbsUp, Salute | once 1.5 to 2 s | Fingers must be weighted to the finger bones; true for the new people and the aliens | 2 |
| Eat or drink, Sleep, PickUp, Talk | loop / loop / once / loop | | 2 |
| Drive | loop 4 s | Seat height and wheel come from the vehicle | 2 |
| Climb | loop 1.2 s | Rungs 0.3 m apart; hands and feet pinned to them | 2 |
| Idle2, TurnL, TurnR, Work (hammer, dig, sweep), Cheer | mixed | | 3 |

### Four legs (26 models, one rig, four ways of running)
| Clip | Cats | Dogs, fox | Horse | Cow, pig, sheep, goat, deer, bear | P |
|---|---|---|---|---|---|
| Run | rotary gallop, very bendy back, two flights | has it | transverse gallop, stiff back, one flight | cow and sheep as the horse but slower and heavier; pig a rotary gallop with a stiff trunk; deer bounds; bear a heavy rolling gallop | 1 |
| Trot | yes | has it | yes, and a three-beat Canter | yes | 2 |
| Attack | claw swipe; Pounce later | bite with a head shake | hind kick; Rear later | cow, goat, sheep, deer: headbutt; pig: upward tusk swipe; bear: standing swipe; skunk: tail up and spray | 1 |
| Hit, Death | shared | shared | front end folds first | shared, pig and cow barrel shape changes the roll | 1 |
| Eat | head to bowl | head to bowl | graze | graze; pig roots; raccoon uses hands | 1 |
| Sit | yes | yes | no | bear only | 2 |
| Sleep | curled | curled | lying on the chest | cow, sheep, goat, deer on the chest with legs folded; pig on its side | 2 |
| Jump | yes | yes | yes | deer, goat | 2 |
| TurnL, TurnR, Idle2 (scratch, stretch, shake, ear flick) | yes | yes | yes | yes | 3 |

### Mouths (every animal with a mouth): priority 1
No animal can open its mouth today: the head is one piece and there is no jaw bone. A sample is being made on the Shepherd and the tabby cat.

**Rig.** A `Jaw` bone, child of `Head`, hinged below and a little behind the eye, with the head split along the painted lip line. Inside: a dark cavity, a tongue (own bone where it hangs out) and a few simple teeth, seen only when the mouth is open. Shut, the head looks exactly as it does now: no gap, no daylight. Birds get the same for the lower beak. Built on the redrawn heads, after pull request 210 has merged.

| Clip | Kind, length | Animals |
|---|---|---|
| Bark | once 0.9 s, two short snaps with a push of head and chest | dogs, fox (a single yap) |
| Meow | once 1.0 s, one slow opening | cats |
| Moo, Neigh, Bleat, Oink | once 1 to 2 s | cow; horse; sheep, goat, fawn; pig |
| Howl | once 3 s, head thrown back | dogs |
| Growl, Hiss | loop 2 s, the threat pose of this animal | dogs, bear; cats, opossum, raccoon |
| Pant | loop 2 s, tongue out | dogs |
| Yawn | once 2.5 s | all, P3 |
| Eat | loop 2 to 4 s, real chewing: sideways for cattle, sheep and goat; snaps for dogs; small bites for cats | all |
| Drink | loop 2 s, lapping (cats, dogs) or sucking with the lips in the water (horse, cattle) | all, P2 |
| Attack | the bite opens the jaw | dogs, fox, bear |
| Cluck, Gobble, Crow; Peck | once 0.6 to 2 s; loop | hens, turkeys, rooster |

**Sound.** Each clip lists the times at which the mouth starts to open, so that a game can start the sound there; the manifest would carry them beside the clip's name.

### Looking around (every animal with a head): `Look`

The head turns alone; the body and the feet stay in Idle. A loop of 6 to 8 s, not mirrored: look left and wait, back past the middle, look right and wait, then up or down. A real look starts with the eyes, and the head follows about a tenth of a second later, so where the eyes can move they lead.

| Body | Head | Eyes | P |
|---|---|---|---|
| People | made with the models (branch `fresh/people`): bones `Eye_L` and `Eye_R` under `Head`, and its own `Look`. The clips here do not key the eyes | yes | 1 |
| Aliens | 60 degrees each way, shared between neck and head; a slow tilt reads as alien | the same two bones where the eye is a separate ball with a pupil; not where it is one dark, flat shape | 2 |
| Cats, dogs, fox, bear and other hunters | 60 to 70 degrees each way, with short stops; one ear turns first (the ears need a bone each) | eyes face forward and are drawn in the surface: only where the pupil is a part of its own | 2 |
| Horse, cattle, sheep, goat, deer, pig | the neck lifts, then 40 to 50 degrees each way; their eyes sit at the sides and see nearly all round, so ears and a raised head say "alert" | no | 2 |
| Hens, turkeys, other birds | quick jerks with a full stop between, and a tilt to look with one eye; an owl turns much further (up to three quarters of a circle) | no: a bird's eye hardly moves, the head does the work | 2 |
| Spiders, insects | the head is joined to the body or nearly so: the whole body turns on its legs; the mantis is the exception and turns its head | no | 3 |

### Hopping animals (rabbit, later squirrel): not modelled yet
Hop loop 0.5 s (both hind feet land together, ahead of where the front feet stood), Run as a half-bound, Eat, Alert (sits up), Death.

### Birds (hens and turkeys now; owl, crow, duck, songbirds later)
| Clip | Kind, length | Notes | P |
|---|---|---|---|
| Idle, Walk | loop 4 s, 0.8 s | The hens have none: first job. The head stays still in space, then darts forward with each step | 1 |
| Eat (peck) | loop 2 s | | 1 |
| Run | loop 0.4 s | A foot is always down, or nearly ("grounded running") | 1 |
| Attack | once 0.7 s | Hen: peck; tom: jump and kick with spurs | 2 |
| Hit, Death | once, held | On the side or back, feet curled | 1 |
| TakeOff, Fly, Glide, Land | once, loop, loop, once | Wing has two bones: enough for a flap, folding needs a third. Hens only flutter | 2 for flyers |
| Sit (roost), Sleep (head under wing) | loop | | 3 |

### Six legs, eight legs
| Clip | Kind, length | Notes | P |
|---|---|---|---|
| Run | loop 0.25 to 0.4 s | Insects: tripods; spiders: sets of four | 1 |
| Attack | once 0.6 to 0.8 s | Spider: lunge and bite; scorpion: tail sting; mantis: foreleg strike; ant and stag beetle: jaws; beetle: butt | 1 |
| Death | held 1.6 s | On the back, legs curled in | 1 |
| Hit | once 0.4 s | Flinch and crouch | 2 |
| Eat, Groom | loop 2 to 3 s | | 2 |
| Threat | loop 3 s | Spider rears up; scorpion raises claws and tail | 2 |
| TurnL, TurnR | loop | Legs step round on the spot | 3 |

**The rig stops most of these.** A leg is one stiff bone: it cannot curl in death or plant a foot in a lunge. It needs a knee (`Shin_`) and an ankle (`Tip_`). Scorpion tail and claws, mantis forelegs, spider fangs and beetle jaws need bones too.

### Flying insects
TakeOff once 0.5 s, Fly (has it), Land once 0.6 s, Walk loop, Attack once 0.6 s (bee and wasp: abdomen curls under and stings; mosquito: probes), Death held 1.4 s (drops, on its back, legs folded). Only the mosquito has leg bones; the others need them for Walk, Land and Death. The abdomen needs a bone to sting. P1: Death and Attack; P2: the rest.

### Later bodies
Snake: Slither (a wave that travels back while the body follows its own track), Strike, Coil, Death on its back. Frog: Hop, Croak, Swim, tongue Attack. Fish: Swim, Death belly up. Robots: the people's clips if they get the people's rig.

## How the real ones move, and where that comes from

- Horse and cattle: transverse gallop (hind, hind, front, front, then one flight with the legs gathered); dogs, cats and pigs: rotary gallop with two flights. University of Minnesota veterinary anatomy, gait pages.
- Horse at 9 to 13 m/s: about 2.0 to 2.2 strides a second, each hind foot down for 28 to 32% of the stride. Measurements of Thoroughbreds published in the Journal of Experimental Biology.
- Horses lie down front end first. Articles in Equus magazine and The Horse.
- Rabbits: half-bound, hind feet landing nearly together. Study of galloping gaits in PubMed Central (domestic rabbit and jackrabbit).
- Wandering wolf spiders at speed: two alternating sets of four legs. Ward and Humphreys 1981, Journal of Experimental Biology; Weihmann's study of *Cupiennius*.
- Dead spiders curl up because their legs extend by fluid pressure and only the muscles that bend them remain. Rice University engineering news, Smithsonian magazine.
- Small ground birds often run without leaving the ground. Studies of grounded running in quail and tinamous.
- People: a run has two flights a cycle and less than half the cycle on each foot. Physiopedia, running biomechanics.
- From general knowledge, not looked up: the timing of the punch, the jump and the fall, the kick, the cat's swipe, and head movement in hens.

## Suggested order

1. **Every group, first round:** Run, Attack, Hit, Death. People also Jump; four legs also the jaw, Eat and the animal's call; hens Idle, Walk, Eat. Each group after its redraw has merged.
2. **Before that, for insects and spiders:** the knee and ankle bones, in the insect scripts.
3. **Second round:** Sit, Sleep, Trot and Canter, gestures, Carry, Crouch, Threat, TakeOff and Land.
4. **Third:** turns, idle variations, work motions.
