# Brief: the Shadows (variations of the Shadow alien race)

Stage 1: concepts. Nothing here is on the site yet; `GP_Shadow_01` keeps its id, file and look and counts as one of the six. The scripts are `art/scripts/shadow_variations.py` (the designs), `shadow_shapes.py` (cloth, smoke, tones), `shadow_sheets.py` (the sheets) and `flat_render.py` (draws them without a graphics card).

## Why

- The race has one model, and it reads as a stretched Grey: a bare body, thin limbs, a small oval head with two eyes.
- In the co-op game four players can all be Shadows. They must be told apart at a glance, at night, mostly from behind, and still be one people.

## Reference card (words only; no picture was saved or traced)

What people who report "shadow people" describe. These are anecdotes, collected mostly by paranormal sites, often tied to sleep paralysis; they are used as folklore, not as fact. The sources searched support the first two kinds well. The small one, the crawling one and the smoky edge are common in the genre but were not confirmed by them, so those are the project's own choice.

| Told of | What it gives a model |
| --- | --- |
| **The hat man**: always tall (1.8 m and far more), a wide-brimmed hat, a long coat, no face, stands and watches | the brim as the widest line of the figure; a void under it; upright and still |
| **The hooded one**: like a monk, a cowl, nothing to see inside, felt as angry | a deep hood with real depth; a broad, sloping outline |
| **The small one**: child sized, peeks round things | a big head low over a small body |
| **The crouching or crawling one** | a hump higher than the head, arms to the shins |
| **The edge**: like vapor, darker than the dark, never quite solid | torn hems, licks of smoke, no ground contact |
| **Eyes**: mostly none; red or white in a few reports | light is rare and small: a band, two points, a crack, a line |

What the genre does that this avoids: a plain black mannequin (today's fault), random spikes, a cartoon ghost, a grim reaper with a scythe, a devil.

## One people

All six share: near-black planes; torn edges that turn cold and blue as they thin out; one kind of light, always narrow, that comes from inside; three long fingers and a thumb; no mouth, nose or ears.

## The five designs

| Name (proposed id) | Height | Outline | Ends in | Light in front / behind | Who |
| --- | --- | --- | --- | --- | --- |
| **Brim** (`GP_Shadow_02`) | 2.20 m | wide flat hat, stand-up collar, long coat split in two | solid shoes | the hat's band / the same band; no face at all | Stands in the doorway and counts who is asleep; the crew's eldest. |
| **Cowl** (`GP_Shadow_03`) | 1.90 m | pointed hood, sloping mantle, bell sleeves, broad robe | a robe in long torn strips | two small eyes deep in the hood / a tear up the back of the robe | Carries what the others take; nobody has seen what is under the hood, the crew included. |
| **Wick** (`GP_Shadow_04`) | 1.32 m | a head that burns upwards like a candle, on a bell of a cape | a torn hem at the shins, small feet | two upright eyes / a tear up the back of the cape, the lit tip of the flame | The young one: goes in first, through the cat flap. |
| **Creep** (`GP_Shadow_05`) | 1.60 m | a hump with a mane of smoke, the head hung low in front of it, very long arms | bare two-toed feet | a crack down the chest / a crack in the small of the back; no eyes | Hunts by listening; the light is where something once got in. |
| **Plume** (`GP_Shadow_06`) | 2.12 m | horns of smoke, wide shoulders, tattered arms, wasp waist | a train of smoke, no feet | one upright line down a blank face / a line between the shoulder blades | What is left when a Shadow gets old and stops pretending to have a body. |

**Told apart from a Grey:** no design is a bare thin body with a bulb head and big slanted eyes. Four carry a big shape of cloth or smoke, Creep's head is lower than its back, and Wick (the one at risk: small, large head) has a flame for a skull and a bell for a body, so no thin neck, arms-and-legs figure or almond eye shows.

## Black at night

Tried on Cowl under a weak moon on dark ground (sheet d):

1. One black: a hole in the picture. It can be made out on grass, it sinks into a dark sky, and front and back look the same.
2. One black with lit eyes: the eyes and the tear are found at once, but the figure round them is still a hole.
3. Three dark tones by plane (`shadow` for sides and undersides, `black` for fronts and backs, `screen` for what faces the sky): the form comes back and it is still black by day.
4. **The same with torn edges in `navy` and their tips in `curtain_dark`: chosen.** The outline is drawn by the edge and not by gray planes; the middle stays black.
5. Blue all over: easy to see and harmless, a wizard's robe.

Rules that follow: no plane larger than a hand is lighter than `screen`; the cold colors only on edges that thin out; **each design has a light that shows from behind**, since that is the side its player and the followers see. See-through material was not used: a blended mesh this dark shows the ground through it and gets lighter, needs sorting between its own layers, and the torn outline already says "not solid".

## Colors

Names from `common.PALETTE`. The first scheme is the same for all, so that they are one people; the second gives a crew member a color of light of its own.

| Scheme | Planes (side, front, top) | Torn edge, tip | Light | Used by |
| --- | --- | --- | --- | --- |
| midnight | `shadow`, `black`, `screen` | `navy`, `curtain_dark` | `glow_cyan` | all |
| ash | `shadow`, `rubber`, `metal_dark` | `metal_dark`, `fur_grey` | `glow_white` | Brim |
| ember | `shadow`, `hair_black`, `rubber` | `rust_dark`, `book_red` | `glow_red` | Cowl, Creep |
| dusk | `shadow`, `black`, `rubber` | `grape_purple`, `alien_violet` | `glow_violet` | Wick, Plume |

**Missing from the palette** (not added): a violet black between `shadow` and `grape_purple` (about 2A2138), a blue between `screen` and `navy` with less green (about 1C2436), and a cold rim between `navy` and `curtain_dark` (about 34486B). `screen` is a little green for this.

## Build

- One mesh for the body and one for the cloth (hat, coat, robe, cape, mane, train), both on the shared 65-bone skeleton, so that the cloth can be exchanged later. Bodies face -Y.
- Hands: `long_fingers` of `fresh_people.py` on the skeleton's own finger joints, so `grip`, `point` and `fist` work.
- Cloth below the waist is weighted like the leg on its side, then like that shin. Coats are split; robes end at the knee and go on as separate strips.
- **Extra joints that would help, all optional:** `Wisp_Back_01..03` (Plume's train, Cowl's back strip), `Wisp_Head_01..02` (Wick's flame, Plume's horns), `Scarf_01..02` (Wick). Without them these parts are stiff with their bone.

## Checked in motion

Posed with the shared clips, four moments each of the walk and the run, one or two each of sitting, crouching, crouch-walking and carrying, plus the grip and the look round. Triangles are for body and cloth together.

| | Triangles | What the check showed |
| --- | --- | --- |
| Brim | 2,432 | Good throughout: the split coat follows each leg. Coat tails 3 cm into the floor in the crouch walk. |
| Cowl | 2,584 | Good in walk and run. The robe bunches between the knees in the crouch, strips up to 5 cm into the floor. |
| Wick | 2,282 | Good in walk and run, where the hem kicks up behind. Folds like paper in the crouch, 4 cm into the floor. |
| Creep | 2,184 | The best mover: no cloth to go wrong, and the crouch raises the mane into a fan. |
| Plume | 2,384 | The weakest: the strips tangle in the crouch, and tips go 5 to 7 cm into the floor in walk and crouch. |

To do when a design is chosen: shorten the strips that reach the floor, and give Plume's skirt its own joints or fewer, broader strips. This was judged by eye from pictures; no clipping test was run.

## Judged

- **Favorites:** Brim (known at once, reads at any size), Creep (nothing else in the library has this outline), then Cowl.
- **Weak:** Plume reads as a horned queen in a gown from the front, more person than smoke. Wick is more charming than eerie. Creep's legs are plain, and seen from the side at night only Brim's light shows well, and Wick's a little.
