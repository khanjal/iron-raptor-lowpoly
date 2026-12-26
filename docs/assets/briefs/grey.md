# Brief: variations of the Grey

Five Greys beside `GP_Grey_01`, which keeps its id, look and place as the plain one. In a co-op game four of them can be one crew, landing at night to sneak, grab and carry, so each is told from the others by its black outline first and its colors last, and all are still Greys: a big bald head on a thin body, large black eyes, almost no nose, a slit of a mouth, long hands. They differ in body as well as dress: height, head, build, eyes and posture.

Scripts: `art/scripts/grey_forms.py` (heads, eyes, bodies, hands, feet), `grey_clothes.py` (the clothes), `grey_cast.py` (the five, their tables and colors), `grey_sheets.py` (the pictures, `python art/scripts/grey_sheets.py`); names, types and paints in `tools/catalog_greys.py`; the site build is the group `greys` of `tools/build_site_assets.py`.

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

| Id | Who | Height | Head | Eyes | Body and posture | Clothes | Outline |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `GP_Grey_02` | the small one who carries everything and is glad to | 1.15 m | a great round bulb, 30% of its height | huge, round, low in the face | pot belly, short neck, short trunk of a child | bare; tool harness: belt, two pouches, straps, a sample tank lying across the back | a balloon on a small body, the tank and pouches sticking out at both sides |
| `GP_Grey_03` | the tall one who decides, and never hurries | 1.75 m | long, narrow, swept up and back | narrow, steep, under a straight lid | long neck, wide flat shoulders over a wasp waist, stick limbs, upright | seamless suit, boots; mantle: pointed shoulders, a high collar in two leaves; a panel edged in gold down the front, in the surface | a swept egg between two points |
| `GP_Grey_04` | the old one who has been here before | 1.34 m | broad and heavy, overhanging a small lined face, carried forward and low | small, half shut under heavy lids | bent back, thin arms | robe to the ankles in panels of two shades, the feet showing, with bell sleeves, sash, shawl, cowl | a bell with a mushroom leaning out of it |
| `GP_Grey_05` | the first out of the door and the last seen | 1.45 m | low and wide, a wedge | the longest, reaching round the sides | broad V of a chest, thick arms and legs | seamless suit with boots and gloves; hood that runs back into a drooping point, short cape | a pointed hood on a caped, booted figure |
| `GP_Grey_06` | the examiner, curious about everyone | 1.58 m | high and narrow, with a long drooping nose | oval, wide apart, almost level | a pear: narrow sloping shoulders, wide hips, thin shins | hip-length flared jacket closing down one side, over trousers with a cuff at the ankle; standing collar, turned-up cuffs, head band with a round mirror | a nose and an A-shaped jacket over thin legs |

## Colors (palette names)

As drawn; each has four more presets, in `tools/catalog_greys.py`.

| | Skin | Clothes |
| --- | --- | --- |
| Worker | `alien_grey`, `fur_grey`, belly `siding_green` | `leather_brown`, `tan`, `metal_dark`, `glow_cyan` |
| Leader | `hair_grey`, `fur_grey` | `alien_dark`, `navy`, `alien_gold` |
| Elder | `wood_grey`, `dead_wood` | `fabric_red`, `book_red`, `enamel_cream`, `alien_gold` |
| Scout | `alien_grey`, `fur_grey` | `office_dark`, `roof_green`, `rubber`, `glow_green` |
| Medic | `metal_galv`, `fabric_grey` | `enamel_white`, `trailer_teal`, `metal_dark`, `glow_white` |

Missing from the palette (nothing was added): a Grey's shadow tone one step darker than `alien_grey` in the same hue (`fur_grey` is neutral), a pale and a brown Grey skin with names of their own, and a second black for the eyes, so that repainting `black` or `screen` leaves them alone.

## How they are made

- **One skeleton.** The 65 bones of `humanoid_rig.py` stay where they are; only the mesh and the whole rig's scale differ, so Idle, Walk, Run, Sit, Carry and the hand poses play on all five.
- **A head** is a table of slanted rings of 16 points. The mouth is a real slit: a lower and an upper lip with a dark strip between, which opens when the lower lip and chin are drawn down (a shape key later; the skeleton has no jaw bone). The Medic's nose is drawn out of the same skin.
- **An eye** lies on the head's own curve inside lids of skin. A flat or heavy upper lid gives the mood. One gleam under the upper lid, weighted to the eye bone, for the looking clip; the lower rim is one shade lighter than the black.
- **Creases, blotches, the belly and trims** are cut into the surface as color (`Skin.inlay`).
- **Hands** are `GP_Grey_01`'s on all six, from the one function `fresh_people.grey_hand` (the Scout's are gloves, a hair larger): a new Grey hand is put in there and reaches every Grey. It is the cage hand's light version (`vr.md`, "Hands on the bodies").
- **Clothes** are drawn as pieces of their own from the form's tables, so a piece can be cut for another form. Each says what it covers, and that skin is left out. The model is one mesh.
- **The robe** hangs as the wardrobe's skirts do (`kit_wardrobe_bottoms`): two walls, a row where a leg bends, each side going with its leg. It carries the `skirted` mark, so the Elder crouches less deeply and runs with a shorter stride.
- **The Medic's jacket** ends at the hips, above the bend of the legs. A knee-length coat was tried first: its walls went through each other at the hips of a sitter and it looked torn.

## Where the proportions stress the skeleton

- **Leader:** the skull sweeps back over the collar, so the collar is low behind and its two leaves stand wide; it gives a little with the neck.
- **Elder:** the head hangs 10 cm in front of its joint, so a turn swings it sideways; the bent back is in the mesh, not the pose.
- **Scout:** the hood turns with the head and its lower edge with the chest; the suit stops under the cape, so no shoulder comes through when an arm lifts.
- **Worker:** the tank is short enough for the arms to swing past; the pouches sit behind the hips, out of the way of a lifted thigh.
- **Robe:** over a bent knee the two walls of the cloth pass through each other, as those of every skirt here do; both are painted alike, so it does not show.

## Triangles

| `GP_Grey_01` | Worker | Leader | Elder | Scout | Medic |
| --- | --- | --- | --- | --- | --- |
| 1,872 | 2,634 | 2,516 | 2,676 | 2,550 | 2,640 |
