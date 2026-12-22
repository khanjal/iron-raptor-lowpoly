# Brief: variations of the Grey

Five Greys beside `GP_Grey_01`, which keeps its id, look and place as the plain one. In a co-op game four of them can be one crew, landing at night to sneak, grab and carry, so each is told from the others by its black outline first and its colors last, and all are still Greys: a big bald head on a thin body, large black eyes, almost no nose, a slit of a mouth, long hands. **Stage 1: concepts.** Nothing is on the site yet.

Scripts: `art/scripts/grey_forms.py` (heads, eyes, bodies, hands, feet), `grey_clothes.py` (the clothes), `grey_cast.py` (the five, their tables and colors), `grey_sheets.py` (the pictures, `python art/scripts/grey_sheets.py`).

## Reference card (in words)

What people who say they met Greys describe, from written summaries only ([Grey alien](https://en.wikipedia.org/wiki/Grey_alien), [Barney and Betty Hill incident](https://en.wikipedia.org/wiki/Barney_and_Betty_Hill_incident), [a taxonomy of reported entities](https://newspaceeconomy.ca/2025/11/29/a-taxonomy-of-reported-extraterrestrial-entities/)); no picture was saved or traced. This is folklore, used for shapes, not a claim.

| Reported | In the set |
| --- | --- |
| Two sizes: small ones of 0.9-1.2 m who do the work, tall ones of 1.5-2.1 m who watch and direct them | Worker 1.15 m, Leader 1.75 m |
| Very large black eyes without whites, almond shaped, slanted, sometimes reaching round to the sides of the head | every one; the Scout's reach furthest round |
| No nose, only nostrils; but "prominent noses" in one early account | nostrils on four; the Medic has the nose |
| A slit for a mouth, a weak chin; no ears; no hair | every one |
| Thin body, small chest, no visible muscle, long arms and fingers | every one, by degrees |
| Often bare; or a soft grey one-piece, or a uniform | bare with a harness, seamless suits |
| An examiner apart from the leader | the Medic |
| Wrinkled elders and hooded ones | common in popular retellings; the sources read here do not mention them, so the Elder and the Scout are our own designs |

## The five

| Id | Who | Height | Head | Eyes | Body and posture | Hands | Clothes | Outline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `GP_GreyWorker_01` | the small one who carries everything and is glad to | 1.15 m | a great round bulb, 30% of its height | huge, round, low in the face | pot belly, short neck, thick knees | three thick fingers | bare; tool harness: belt, two pouches, straps, a sample tank lying across the back | a balloon on a small body, the tank and pouches sticking out at both sides |
| `GP_GreyLeader_01` | the tall one who decides, and never hurries | 1.75 m | long, narrow, swept up and back | narrow, steep, under a straight lid | long neck, narrow waist, upright | four long thin fingers | seamless suit, boots; mantle: pointed shoulders, a high collar in two leaves, a stole | a swept egg between two points |
| `GP_GreyElder_01` | the old one who has been here before | 1.34 m | broad and heavy, overhanging a small lined face, carried forward and low | small, half shut under heavy lids | bent back, thin arms | three fingers | floor-length robe with bell sleeves, sash, shawl, cowl | a bell with a mushroom leaning out of it |
| `GP_GreyScout_01` | the first out of the door and the last seen | 1.45 m | low and wide, a wedge | the longest, reaching round the sides | wide shoulders, sturdy legs | three fingers, gloved | seamless suit with boots and gloves; hood that runs back into a drooping point, short cape | a pointed hood on a caped, booted figure |
| `GP_GreyMedic_01` | the examiner, curious about everyone | 1.58 m | high and narrow, with a long drooping nose | oval, wide apart, almost level | narrow, sloping shoulders | four very long fingers | knee-length flared coat, standing collar, turned-up cuffs, head band with a round mirror | a nose and an A-shaped coat over bare shins |

## Colors (palette names)

| | Skin, shade | Clothes |
| --- | --- | --- |
| Worker 1 / 2 | `alien_grey`, `fur_grey`, belly `siding_green` / `siding_blue`, `fabric_blue`, belly `egg_blue` | `leather_brown`, `tan`, `metal_dark`, `glow_cyan` / `alien_dark`, `fabric_mustard`, `metal_galv`, `glow_amber` |
| Leader 1 / 2 | `hair_grey`, `fur_grey` / `alien_grey`, `fur_grey` | `alien_dark`, `navy`, `alien_gold` / `alien_violet`, `grape_purple`, `office_grey` |
| Elder 1 / 2 | `wood_grey`, `dead_wood` / `siding_grey`, `fabric_grey` | `fabric_red`, `book_red`, `enamel_cream`, `alien_gold` / `fabric_blue`, `book_blue`, `office_grey`, `copper` |
| Scout 1 / 2 | `alien_grey`, `fur_grey` / `stucco`, `dead_wood` | `office_dark`, `roof_green`, `rubber`, `glow_green` / `fabric_brown`, `rust`, `dark_brown`, `glow_amber` |
| Medic 1 / 2 | `metal_galv`, `fabric_grey` / `siding_green`, `tile_green` | `enamel_white`, `trailer_teal`, `glow_white` / `trailer_teal`, `enamel_cream`, `copper`, `glow_amber` |

Missing from the palette (nothing was added): a Grey's shadow tone one step darker than `alien_grey` in the same hue (`fur_grey` is neutral), a pale and a brown Grey skin with names of their own, and a second black for the eyes, so that repainting `black` or `screen` leaves them alone.

## How they are made

- **One skeleton.** The 65 bones of `humanoid_rig.py` stay where they are; only the mesh and the whole rig's scale differ, so Idle, Walk, Run, Sit, Carry and the hand poses play on all five.
- **A head** is a table of slanted rings of 16 points. The mouth is a real slit: a lower and an upper lip with a dark strip between, which opens when the lower lip and chin are drawn down (a shape key later; the skeleton has no jaw bone). The Medic's nose is drawn out of the same skin.
- **An eye** lies on the head's own curve inside lids of skin. A flat or heavy upper lid gives the mood. One gleam under the upper lid, weighted to the eye bone, for the looking clip; the lower rim is one shade lighter than the black.
- **Creases, blotches, the belly and trims** are cut into the surface as color (`Skin.inlay`).
- **Clothes** are separate meshes built from the form's tables, so a piece can be cut for another form. Each says what it covers, and that skin is left out of the model.

## Where the proportions stress the skeleton

- **Leader:** the chin is 10 cm above the head's joint (at rig scale), so a nod turns low in the neck; the collar stands behind a skull that sweeps back, so looking up is limited to about 10 degrees.
- **Elder:** the head hangs 10 cm in front of its joint, so a turn swings it sideways; the bent back is in the mesh, not the pose. The robe needs the cloth checks of the walk and run.
- **Scout:** the hood turns with the head and its lower edge with the chest; look at the ends of the turn.
- **Medic and Leader:** fingers run 4-6 cm past the last joint; a fist needs its own curl angles.
- **All:** looked at in one key each of Walk, Run, Carry and Sit (`grey_sheets.py ... moves`), not measured. Seen there: the Elder's toes come through the hem in a run and on a seat; the shawl's lining shows at one shoulder in a walk; the Leader's stole is cut by the leading leg. The worker's tank has to be tried against arms swinging back.

## Triangles (body shown, clothes, all)

| Worker | Leader | Elder | Scout | Medic |
| --- | --- | --- | --- | --- |
| 1,902 + 476 = 2,378 | 1,138 + 1,255 = 2,393 | 1,567 + 810 = 2,377 | 582 + 1,797 = 2,379 | 1,482 + 907 = 2,389 |
