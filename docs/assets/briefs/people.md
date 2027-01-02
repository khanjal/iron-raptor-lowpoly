# Brief: the people (civilians, law, aliens)

Issue [#90](https://github.com/khanjal/iron-raptor-lowpoly/issues/90). Written with the `asset-brief` skill before the rebuild. United States reference (the people of a US farm and town); the style stays the faceted low-poly of `gp_builder.py` (no bevels) on the shared 65-bone rig, so ids, bone names and the clips (Idle, Walk, Run, Sit) do not change.

Numbers are rounded from the US adult anthropometric surveys (CDC NHANES 2015-18 stature, ANSUR II body dimensions) and standard drawing references (the head is about 1/7.5 of an adult's height; a hand is about as long as the face; the arm hangs to mid-thigh). Women and men are given as a range. Anything finer than that (calf and wrist widths, ear size) is an estimate from those tables and photographs, not a published standard.

## What was wrong (the thumbnails, issue #90)

| Seen | Cause in the numbers |
| --- | --- |
| a stick figure from the side | the torso was 0.19-0.22 m deep (a real chest is 0.21-0.27 m, hips and seat 0.21-0.25 m) and dead straight from hip to shoulder: no seat, no chest |
| a shallow neck base | the top torso ring was 0.16 m deep (a real neck root is about 0.18 m); its 0.22 m width is kept: it is the shelf the shoulders slope down to |
| no hands | the hand was a 0.13 m paddle past the wrist (real 0.18-0.20 m, 0.08-0.09 m across) with a box for a thumb |
| thin legs | the calf was 0.116 m wide (real 0.10-0.13 m, 0.065-0.075 of the height); now 0.126 m |
| blank face | eyes and a nose box only: no brow, no ear shape, no mouth, a chin that is one ring |

## Real measurements (standing adult, rounded)

| Measure | Women | Men | In the model (1.84 m at scale 1) |
| --- | --- | --- | --- |
| Stature | 1.60-1.65 m | 1.74-1.78 m | `scale` 0.87-0.97 (1.0 is 1.84 m; the cast's taller people, 1.05, are above the survey) |
| Head height (chin to crown) | 0.21-0.22 m | 0.22-0.24 m | 1/7.5 of the height; children and aliens differ (below) |
| Head width / depth | 0.14-0.15 / 0.18-0.19 m | 0.15-0.16 / 0.19-0.20 m | width 0.60-0.85 of the head's height |
| Shoulder width, bone to bone (biacromial; with the deltoids 0.38-0.42 / 0.44-0.48 m) | 0.34-0.37 m | 0.38-0.41 m | the torso's shoulder ring, 0.205-0.265 of the height; the arms add the deltoids |
| Hip and seat depth | 0.21-0.24 m | 0.21-0.25 m | the torso's lowest ring, 0.118-0.150 of the height |
| Chest depth | 0.21-0.24 m | 0.23-0.27 m | 0.125-0.155 of the height |
| Thigh width at the top | 0.17-0.19 m | 0.17-0.20 m | 0.088-0.118 of the height |
| Calf width | 0.10-0.12 m | 0.11-0.13 m | 0.065-0.080 of the height |
| Upper arm | 0.08-0.10 m | 0.09-0.11 m | at the elbow ring, 0.045-0.068 of the height |
| Wrist width | 0.050-0.058 m | 0.055-0.065 m | 0.030-0.042 of the height (the model's wrist is a little wide: 0.074 m, the width of a wrist with the hand's thickness) |
| Hand, wrist to fingertip / across the knuckles | 0.17-0.18 / 0.07-0.08 m | 0.18-0.20 / 0.08-0.09 m | 0.095-0.125 / 0.040-0.058 of the height |
| Foot length / breadth | 0.23-0.24 / 0.09 m | 0.26-0.27 / 0.10 m | breadth 0.34-0.45 of the length (the length 0.12-0.165 of the height: `audit_bodies.py`) |
| Hip height (crotch) | about 0.45-0.47 of the height | about 0.46-0.48 | the legs' range of `audit_bodies.py` |
| Arm hanging | fingertips at mid-thigh | | arm island 0.33-0.47 of the height |

## Variants

| Variant | Differences from the adult |
| --- | --- |
| Child (6-8 years; the Farmer's kid) | 1.15-1.30 m; head 1/6.0-1/6.5 of the height (0.15-0.21: `audit_bodies.CHILD`); hands 0.13-0.15 m; round belly, thin neck |
| Elderly (the Grandparent) | 3-5 % shorter than in their prime, rounder shoulders, thinner arms (build mf 0.85); the model keeps the rig's upright pose, the shape is in the build |
| Builds | very slim to heavy: `art/data/content/builds.json` (mass factor mf) and the ranges of `audit_bodies.HUMAN_BUILD`; the people's body changes through `gp_builder`'s region factors, not through new meshes |
| Aliens | humanoid on the same rig: the Nordic and the Reptilian keep the human ranges (widened 25 %); the Grey's head (2.05x) and the Shadow Entity's long limbs are allowed deviations with a reason in `audit_bodies.ALLOWED`; aliens keep their own fingers (`alien_parts.HANDS`) |

Skin and hair are paints (palette names `skin*`, `hair*`, issue #48), never separate models. Clothing keeps its named parts (shirt, pants, shoes, hat).

## Proportion table

The ranges `art/scripts/people_proportions.py` checks on `gp_builder.py`'s tables (`tests/test_people_proportions.py` compares this table with the script).

| Measure | Low | High |
| --- | --- | --- |
| shoulder | 0.205 | 0.265 |
| chest_d | 0.125 | 0.155 |
| seat | 0.118 | 0.150 |
| thigh | 0.088 | 0.118 |
| calf | 0.065 | 0.080 |
| upper_arm | 0.045 | 0.068 |
| wrist | 0.030 | 0.042 |
| hand | 0.095 | 0.125 |
| hand_w | 0.040 | 0.058 |
| foot_w | 0.34 | 0.45 |
| head_w | 0.60 | 0.85 |

## Three-view checklist (Blender MCP `look`, before and after)

- **Side**: a chest and a seat: the torso is deeper than before (chest 0.24 m, seat 0.23 m), the back and hips bulge; the head sits over the shoulders; the hand is as long as the face is tall; the foot has a heel and a toe box.
- **Front**: shoulders wider than the hips; shoulders that slope into the neck; thighs wider than the calves, calves wider than the ankles; hands as long as the face.
- **Top**: the head is an oval deeper than it is wide; the torso an oval; arms start at the chest's side.
- Brows, ears, nose and mouth are relief, not only colour.

## Missing family members (not in this PR)

A teenager, a toddler, a woman in trousers and a heavier older man are the gaps; each is a few arguments to `gp_builder.build` once the body is right. Hair and hat shapes are untouched.

## The kit: bases and pieces (`art/scripts/kit_*.py`)

A person is a recipe: a base body (man, woman, elder, kid), a build (the mass factor of `builds.json`, its spread stretched by `kit_body.CONTRAST`), a skin and a list of pieces, on the one human skeleton. The kid is only ever built fully dressed.

- **One function per piece**, decorated `@piece`, in `kit_wardrobe_<group>.py`; its arguments are its colours and their defaults the default colours. `kit_pieces.load()` imports every such file, so a new piece or group edits no shared file. The function returns a `Piece`: the body stretches it `covers` (that skin is not exported), what it `fills` (two pieces filling the same thing cannot be worn together; a whole outfit fills `top` and `bottom`), its `layer`, `hat_line` and `rise`.
- **Layers**, inner to outer: skin, under, tucked top, bottom, top, outer, worn (head, hands, accessories). Each cloth layer has its own distance off the body (`UNDER_EASE` .. `OUTER_EASE`), so an outer piece clears any inner one. Faces of a lower layer wholly under a higher one are dropped. Footwear goes under the trousers, or over them with `over=True` (the trousers then end inside it, without turn-ups).
- **Hats and hair:** a hat states `hat_line`, the height above which hair is left out; `head_cover` cuts every hair there and makes it thin under a hat, so any hat fits any hair. A hat clears hair `HAT_ROOM` thick. Anything a hair adds beyond `head_cover` must check `head["hat"]`.
- **Sockets** (`Figure.socket`): `face`, `ear_l/r`, `neck`, `wrist_l/r`, `hand_l/r`, `belt_front/back/side`, `back`, each a point and the bone to weight to.
- **Hands:** thumb and four fingers on the skeleton's finger joints (`kit_hands.py`), with poses `open`, `point`, `fist`, `thumbs_up`, `vulcan`, `grip`. A glove is the same hand with ease. The wardrobe bodies, which a game shows from close by, have the detailed hand of `kit_hands_fine.py` on the same joints: real proportions (finger about 22 mm wide at its middle joint, thumb 25 mm, the webs 40% of the way up the first bone, where a real one has them on the back of the hand), six-sided fingers, a peak at each knuckle and a nail on the flat of each fingertip.
- **Check:** `python art/scripts/kit_check.py piece <name> ...` wears each piece on every base and build over a plain outfit through Idle, Walk, Run and Sit, and prints the worst clipping in mm (about 10 s a piece).
- **Swapping single garments** is built for the wardrobe bodies only ("The closet", below). **Swapping whole outfits on the cast (built for the Farmer and the Kid):** export each outfit as its own skinned mesh, visible skin included, as choices of one option group beside a shared head; the viewer's option switch already works on rigged models. Hidden faces then stay per outfit and no body regions need splitting. Cost, measured: about 195 KB for each extra outfit (608 KB with one, 803 KB with two, four clips included).
- **Clips still to add:** Wave (raise the upper arm, swing the forearm, `open`), Point (arm forward, `point`), Thumbs-up (forearm up, `thumbs_up`), Salute (forearm up, `vulcan`). Each is a pose function in `gp_clips.py` that sets the arm bones and calls `kit_hands.pose`; the clips are already keyed on every bone.

### Exports and outfits
`python art/scripts/kit_export.py` writes every piece as a rigged GLB of its own (no body, no clips) to `out/wardrobe/<base>/`, cut for man, woman, elder and, where sensible, the kid. On the site the Farmer and the Kid offer a second whole outfit as an option group; each outfit wears every swatch the person's paint parts name.

## The closet: clothes for a game that dresses people (`GP_Wardrobe_*`, `art/scripts/kit_closet.py`)

For a first-person office game whose players pick what they wear. Four bodies (man 1.80 m, woman 1.70 m, and a broad man of 1.84 m and woman of 1.68 m at builds 1.28 and 1.35), each with every garment.

| Slot | Garments |
| --- | --- |
| Hair | Short, side part, swept back, buzz cut, curls, shag, thinning, bob, long, ponytail, braid; or bald |
| Top | Dress shirt, rolled sleeves, flannel shirt, polo, T-shirt, striped jersey, flower shirt, turtleneck, V-neck sweater, argyle vest, festive sweater, quarter zip, hoodie, bow blouse, day dress top, wrap top, pajama top, coverall top, creature suit top |
| Jacket | Suit jacket, blazer, cardigan, fleece vest, puffer vest, zip hoodie, denim jacket, windbreaker; or none |
| Bottoms | Chinos, jeans, suit pants, cargo pants, wide-leg pants, joggers, shorts, leggings, pencil skirt, plaid skirt, day dress skirt, pajama bottoms, coverall legs, creature suit legs |
| Shoes | Dress shoes, loafers, sneakers, high tops, Chelsea boots, ballet flats, rain boots, socks, socks and sandals, bunny slippers |
| Tie | Tie; or none |
| Beard | Short beard, full beard, long beard, goatee, chin curtain, sideburns, moustache; or none |

**How any top goes with any bottom and any jacket**

- Each garment is cut without knowing what else is worn. Tucked tops lie inside the belt; a top that hangs over the waistband, and every jacket, stands 10 mm further off from the waist down, so the belt is always under it.
- A top brings the bare arms and neck beside it, a bottom the legs, shoes the feet. Long trousers end on the shoe (0.125 m), wide enough for the ankle boots.
- A dress or a one-piece suit is a top and a skirt or legs in the same color, each of which also works alone.
- A shirt's armpit folds come through a sleeved jacket when the arms hang. A roomier jacket did not cure it and looked bulky, so each top has a second mesh of what a jacket leaves to be seen: the front, the collar and the cuffs.
- Hooded tops leave no room for a jacket, and a tie goes only on the three collared shirts that are tucked in (`without` in the list). Long hair hangs 22 mm further back than on the cast and hoods are pressed flatter, so that the hair falls over them.

**Beards** (`kit_wardrobe_beards.py`; numbers from photographs and barbers' guides, an estimate and not a standard)

| Beard | Covers | Stands off the skin | Hangs below the chin |
| --- | --- | --- | --- |
| Short beard | jaw, chin and lip, up in front of the ear to the hair | 7 mm | no |
| Full beard | the same | 16 mm | 24 mm |
| Long beard | the same, 30% narrower at its end | 14 mm | 70 mm, in front of the collar |
| Goatee | chin and round the mouth, 33 degrees to either side | 8 mm | no |
| Chin curtain | the edge of the jaw from ear to ear, lip and cheeks bare | 9 mm | no |
| Sideburns | the cheek in front of the ear, chin bare | 7 mm | no |
| Moustache | under the nose, drooping past the corners of the mouth | 10 mm at its ridge, sloping to the lip | no |
| Stubble | as the short beard, in a shade of its own | 1.2 mm, so the face's own mouth stands out of it | no |
| Soul patch | 26 mm wide under the lower lip, down to 12 mm above the chin | 7.5 mm at its middle | no |
| Chin point | the chin below the mouth, 24 degrees to either side | 9 mm | 46 mm, 66% narrower at its end |
| Ducktail | as the full beard | 12 mm | 56 mm, 72% narrower at its end |
| Braided beard | as the full beard | 14 mm | 24 mm, then one braid of 160 mm with a ring |
| Mutton chops | the cheek from the ear to 40 degrees from the middle, down to the jaw; chin and lip bare | 14 mm | no |
| Short sideburns | a strip in front of the ear, to a point at the middle of the cheek | 6 mm | no |

Each is the head's own faces pushed out and cut to a cheek line, which dips below the cheekbone: cut straight across, as on the cast's full beard, it read as a mask. A strip in front of the ear joins every beard that reaches the ear to the haircut. What hangs below the chin is closed back to the jaw, and leans forward, clear of a collar or a lapel. All take the hair's swatch, but for the stubble, which has one of its own (a game can mix it from hair and skin; in the viewer each skin preset brings its own), and the braid's ring. Those that close round the mouth have a small mouth of their own on them.
The seven new ones (2027-01-02) are named styles whose sizes are an estimate by eye. Chin point, soul patch, stubble and the whiskers leave the lip bare, so that a game can put any moustache of `worn.md` with them (a chin point with a moustache is a Van Dyke).

**Sitting:** a skirt's back is pressed flat as on the cast, and its front is laid on the thighs, its lining just under it, so that the hands lie on the lap. The clips are measured on a plainly dressed person on the same rig, who is then taken away. The broad man's belly gives way 35 mm to his forearms (`soft_belly`): without that they are pushed aside and his hands miss his thighs.
