# Brief: the Shadows (variations of the Shadow alien race)

Six models: `GP_Shadow_01` (unchanged) and five more. The scripts are `art/scripts/shadow_variations.py` (the designs), `shadow_shapes.py` (cloth, smoke, tones), `shadow_sheets.py` (sheets drawn from the GLBs) and `flat_render.py` (draws them without a graphics card). The colors, names and presets are in `tools/catalog_shadow.py`.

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

| Name (id) | Height | Outline | Ends in | Light in front / behind | Who |
| --- | --- | --- | --- | --- | --- |
| **Brim** (`GP_Shadow_02`) | 2.20 m | wide flat hat, stand-up collar, long coat with two pointed tails | solid shoes | the hat's band, and two faint slits under the brim that show only from below or close by / the same band | Stands in the doorway and counts who is asleep; the crew's eldest. |
| **Cowl** (`GP_Shadow_03`) | 1.90 m | pointed hood, sloping mantle, bell sleeves, broad robe | a robe in long torn strips | two small eyes deep in the hood / a tear up the back of the robe | Carries what the others take; nobody has seen what is under the hood, the crew included. |
| **Wick** (`GP_Shadow_04`) | 1.32 m | a head that burns upwards like a candle, on a bell of a cape | a torn hem at the shins, small feet | two upright eyes / a tear up the back of the cape, the lit tip of the flame | The young one: goes in first, through the cat flap. |
| **Creep** (`GP_Shadow_05`) | 1.60 m | a hump with a mane of smoke, the head hung low in front of it, very long arms | bare two-toed feet | a crack down the chest / a crack in the small of the back; no eyes | Hunts by listening; the light is where something once got in. |
| **Plume** (`GP_Shadow_06`) | 2.12 m | horns of smoke, wide shoulders, tattered arms, wasp waist | legs like two flames upside down, each down to a curled point | one upright line down a blank face / a line between the shoulder blades | What is left when a Shadow gets old and stops pretending to have a body. |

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

Names from `common.PALETTE`. Every zone is a paint part of its own on the site: Cloth, Body, Hollows, Torn edges, Tips and Light on the three in cloth; Body, Wisps, Torn edges, Tips and Light on the two bare ones. All start in Midnight, so that they are one people; the presets give a crew member a light of their own.

| Preset | First zone (sides, fronts, tops) | Torn edges, tips | Light |
| --- | --- | --- | --- |
| Midnight | `shadow`, `black`, `screen` | `navy`, `curtain_dark` | `glow_cyan` |
| Ash | `rubber`, `alien_dark`, `metal_dark` | `office_dark`, `fur_grey` | `glow_white` |
| Ember | `shadow`, `hair_black`, `rubber` | `rust_dark`, `book_red` | `glow_red` |
| Dusk | `shadow`, `black`, `rubber` | `grape_purple`, `alien_violet` | `glow_violet` |
| Mire | `shadow`, `hair_black`, `rubber` | `roof_green`, `fabric_green` | `glow_green` |
| Unlit | as Midnight | as Midnight | `shoe_black` |

**Missing from the palette** (not added): a violet black between `shadow` and `grape_purple`, a blue between `screen` and `navy` with less green, and a cold rim between `navy` and `curtain_dark`.

## Build

- One mesh each, body and cloth, on the shared person skeleton with `GP_Shadow_01`'s clips, eye bones and hand slots. Creep and Plume show no eyes; their eye bones stand where eyes would be and hold nothing.
- Hands: `long_fingers` of `fresh_people.py` on the skeleton's own finger joints, so `grip`, `point` and `fist` work.
- **Cloth below the waist** has a row at every height where a leg bends and is weighted by the leg's own stops, as the long skirts of the people are. It is closed all round, both walls are cut along the same diagonal, and the body under it is left out. A coat in two halves was tried on Brim and dropped: its seat gaped in the crouch.
- **Tears of light in cloth and bodies** are columns of the mesh, not cut in: a cut makes corners on the edges next to it, which opened by up to 11 mm where the back bends. Only the heads, which do not bend, have cut-in lines.
- **Smoke** is a set of licks, each held by one bone, so that none can wind round a leg. On the legs they are few and broad (one down each thigh, one down each calf): four thin ones read as thorns.
- `skirted` is set on all but Creep: they crouch and stride less deeply, as the people in long skirts do.
