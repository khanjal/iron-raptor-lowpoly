# Worn accessories (`GW_`)

185 things a person wears over their clothes: hats, headphones, earrings, glasses, neckwear, pins, things for the back and the wrist. Each is one static model that a game hangs on a bone of any of the people; no rig and no clips. Scripts: `art/scripts/worn_hats.py`, `worn_head.py`, `worn_body.py`, `worn_fifties.py`, `worn_future.py`, `worn_playful.py`, `worn_everyday.py`, `worn_explorer.py`, `worn_jewelry.py`, `worn_earrings.py` and `worn_party.py`, with shared shapes in `worn_lib.py` and the fitted ones in `worn_forms.py`. Own designs, no brands. Sizes are typical ones of the real things, scaled to the people's heads, which are larger than life (the room in a hat is 0.28 x 0.32 m, against about 0.16 x 0.20 m for a real head).

## Where they go

An item's origin is its **wear point** (`wear` in `site/manifest.json`), and it is made for `GP_FbiAgent_01`. `art/data/wear_points.json` holds, for each body and point, the bone, the position, the scale and the turn. To put one on: load the body, leave it in its rest pose, place the item, attach it to the bone keeping its place in the world, and then play the clips. A point that is missing is one the body cannot wear (a hard hat, a brimmed hat or glasses are part of some bodies). `python tools/wear_points.py` measures the bodies and writes this table and the next (`--check` compares).

On the wardrobe bodies (`GP_Wardrobe_*`, `site/wardrobe.json`) the place depends on what is worn. `art/data/wear_points_wardrobe.json` has a level more: body, mesh, point.

| Points | Look under |
| --- | --- |
| `hat`, `brow`, `ears`, `top`, `lobes` | the hair style that shows (`Hair_*`), or `Body` without one |
| `face` | `Body` |
| `neck` | the top (`Top_*`), with a jacket on too: its collar is the one that shows |
| `hang`, `chest`, `back`, `wrist` | the jacket (`Outer_*`), or the top without one |

A top is always looked up by its own mesh, never by its `_Under` one. When the hair, the top or the jacket changes, place the items again. No hair needs hiding under a hat: every style has its own hat size. The points on the back do not make room for long hair or the braid. A bow tie, a scarf and a bandana take the place of the tie; a mustache, that of the beard.

| Point | Origin | Bone | Fits |
| --- | --- | --- | --- |
| `hat` | middle of the head at the hat's line | Head | the hair fits in the hat; a pony tail may come out under the back |
| `brow` | as `hat`, for what is open at the top | Head | the head at the hat's line only; hair above it stays outside |
| `ears` | middle of the head between the ears | Head | the band passes over the hair |
| `top` | as `ears`, moved so that a hair band lies on the hair | Head | the hair's top and sides |
| `lobes` | middle of the head between the earlobes | Head | the distance between the outer faces of the lobes, or of the hair that covers them |
| `face` | on the skin between the eyes | Head | the distance between the eyes |
| `neck` | middle of the neck where the collar lies | spine_03 | the collar |
| `hang` | the same, turned to lie on the chest | spine_03 | the strands lie on the chest |
| `chest` | the left breast | spine_03 | always full size, flat on the cloth |
| `back` | the back at the height of the collar | spine_03 | the straps clear shoulders and chest |
| `wrist` | middle of the left forearm just past the cuff | lowerarm_l | the cuff |

Print and paint (writing, faces, stars, spots) is flat: in the surface, or within 1 mm of it (`tests/test_worn.py`).

Limits: about 800 triangles; the materials `GlobalPalette` and `GlobalPaletteGlass` only; the first paint part is the main color, a swatch nothing else on the item uses; what stands behind a back is at most 0.45 wide, 0.56 tall and 0.19 deep, so that it can be hidden or cleared on a chair.

## Members, and what each is recognised by

| Point | Items |
| --- | --- |
| hat | BaseballCap (six-panel crown, white front, curved peak, button), PompomBeanie (folded cuff), Fedora (pinched crown, band, brim turned down in front), CowboyHat (creased crown, brim rolled up at the sides), BucketHat (sloping brim), Beret (flat, pulled to one side, stem), FlatCap (low, stitched to a short peak), TopHat (flared tall crown), SunHat (wide straw brim), ChefHat (pleated band, puffed top), WizardHat (bent cone, stars), Crown (points with balls, stones), PropellerCap (panels of four colors), GraduationCap (square board, tassel), SantaHat (falls to one side, fur) |
| brow | Visor (no crown), FlowerCrown |
| ears | Headphones, Headset (one boom microphone on the left), CatHeadphones, Earmuffs |
| top | CatEars, BunnyEars (one folded) |
| face | GlassesRound, GlassesSquare, GlassesCatEye, GlassesHeart, GlassesStar, Aviators (drop lenses, double bridge), Sunglasses, Monocle (its chain hooks over the ear), EyePatch, Moustache (handlebar), ClownNose, and seven more moustaches: MoustacheClassic, MoustacheChevron, MoustacheWalrus, MoustacheHorseshoe, MoustachePencil, MoustacheImperial, MoustacheLong |
| neck | BowTie |
| hang | Lanyard (ID card), Medal, BeadNecklace, GoldChain (flat links, every second one on its edge; round pendant), FlowerLei, Scarf (wound twice, one fringed end), Bandana (three-cornered, knot at the nape) |
| chest | NameTag, SmileyBadge, Rosette (pleated, two tails), StarPin |
| back | Backpack, Cape, ButterflyWings, AngelWings, Jetpack |
| wrist | Smartwatch, DressWatch (ten past ten), BeadBracelet |

Left out: a messenger bag (its strap crosses the chest, which differs too much between bodies for one static model), and a party hat, a paper crown and a pumpkin head, which the `GD_` holiday set has.

## The 1950s (2027-01-02)

Eleven things for a floor in the style of the 1950s (`worn_fifties.py`), at the same wear points and with the same limits. Sizes by eye, scaled to the people's heads.

| Item | Point | What makes it that one |
| --- | --- | --- |
| PillboxHat | hat | straight sides, flat top, no brim, a flat bow in front; taller than a real one, because it has to hold the hair |
| Boater | hat | flat brim, flat crown, a ribbon in three stripes |
| BowlerHat | hat | round hard crown, a narrow brim rolled up at the sides |
| HairScarf | top | a dotted band over the hair, its knot and two ends standing up |
| GlassesBrowline | face | a heavy dark bar along the brow, wire below |
| GlassesReading | face | half lenses, flat on top, low on the nose |
| SilkScarf | hang | a thin roll round the neck, knotted at the wearer's left, two pointed ends with pale tips |
| BoloTie | hang | two thin cords through an oval clasp with a stone, tipped ends |
| Carnation | chest | three rings of ruffled petals, green cup, stem, one leaf |
| PocketPens | chest | a white pocket guard with a flap, two pens and a pencil |
| CharmBracelet | wrist | a link chain with a heart, a star, a coin and a bell |

## The neon future (2027-01-02)

Ten things for a floor in the style of a neon future (`worn_future.py`), at the same wear points and with the same limits. Dark, white and lines of light (`glow_` swatches).

| Item | Point | What makes it that one |
| --- | --- | --- |
| GlowVisor | face | a dark band bent round both eyes, a line of light across it |
| GlassesLightRim | face | plain glasses whose rims are light |
| AntennaFins | ears | a pod with a swept-back fin over each ear, a thin band over the hair |
| NeonCollar | neck | a stiff collar, higher at the nape, open at the throat with a clasp, two lines of light |
| LightTie | hang | a slim tie with a broken line of light down the middle |
| HoloBadge | chest | a clip that holds up a see-through card with a face, writing and a bar |
| WristScreen | wrist | a broad cuff with a screen along the arm |
| GlowBangles | wrist | three thin rings of light |
| LightWings | back | four see-through panes to each side, edged in light, from a narrow pack |
| ShoulderDrone | back | a ball with one eye and two ringed rotors that hovers beside the left shoulder, clear of head and arm |

## Costumes and jokes (2027-01-02)

Nineteen pieces for a costume day or a joke (`worn_playful.py`), at the same wear points and with the same limits.

| Item | Point | What makes it that one |
| --- | --- | --- |
| PirateHat | hat | the brim turned up at the front and the back, edged in gold, a skull and bones sewn on as a padded badge |
| HornedHelmet | hat | a riveted steel cap with a gold band and two curved horns; an opera's viking, not a real one |
| FrogHat | hat | two big eyes on top, a smile and pink cheeks |
| Toadstool | hat | a wide red cap with white spots |
| CakeHat | hat | icing running down a cake, sprinkles, three lit candles |
| JesterCap | hat | two colors, three horns that bend over, a bell on each |
| UnicornHorn | top | a spiral horn between two ears, flowers at its foot |
| DevilHorns | top | two small horns |
| Halo | top | a ring of light on a thin wire |
| StarBoppers | top | two stars on springs |
| BigBow | top | a bow nearly as wide as the head |
| Glasses3D | face | white card, one red and one blue lens |
| Disguise | face | round glasses, a big nose, brows and a moustache |
| BlockShades | face | dark glasses in square steps with a glint on each lens |
| DiveMask | face | one wide window, a pocket for the nose, a strap, a snorkel on the left that bends round to the mouth |
| BeeWings | back | two pairs of clear wings, a small striped body |
| TurtleShell | back | a dome of plates with a pale rim |
| DragonWings | back | three fingers with skin between them and a claw on each side |
| Parrot | back | sits on the left shoulder, clear of every head; fitted to the two agents, up to 15 mm over the shoulder of the others and 35 mm over a robot's |

## Everyday (2027-01-02)

Twenty pieces of an ordinary day (`worn_everyday.py`), at the same wear points and with the same limits. What people wear for their faith, their health or who they are is made as plainly and carefully as the rest: no jokes, no symbols, sober first colours.

| Item | Point | What makes it that one |
| --- | --- | --- |
| HeadScarf | hat | frames the face, covers hair, ears and neck and lies on the shoulders; pinned at the side. For a head whose hair a game leaves out |
| Turban | hat | five folds on each side that cross over the forehead, a small cloth of another colour under the crossing |
| HeadWrap | hat | tall patterned cloth with a big knot and two loops in front |
| Kippah | top | a small round cap towards the back of the crown, deep enough for its edge to reach low hair and sink into high hair, with an edge in a second colour |
| BikeHelmet | hat | five ribs, a rim, straps from both sides that meet under the chin |
| HardHat | hat | three ridges, a peak in front, a blank label |
| Sweatband | brow | a band of towel with two stripes; no crown |
| HearingAids | ears | one behind each ear: a curved case, a thin tube over the ear, a tip in it |
| Earbuds | ears | a round bud and a short stem in each ear |
| EarPencil | ears | a pencil behind the right ear, point forwards |
| FaceMask | face | pleats over nose and mouth, a loop round each ear |
| TravelPillow | neck | a thick U open in front, closed with a cord |
| NeckHeadphones | neck | headphones taken off, the cups on the collarbones |
| Stethoscope | hang | round the neck, chest piece on the left, ear tubes on the right |
| NeckCamera | hang | a camera on a broad strap |
| TapeMeasure | hang | a tailor's tape over the neck, marked every few centimetres, with metal ends |
| RainbowPin (3) | chest | a round pin with the stripes of the rainbow, the transgender or the bisexual flag; the rim is the part to recolour; the palette has no deep pink, so the last one has its red |
| RibbonPin | chest | a folded ribbon; the colour says for which cause |

## Explorer (2027-01-02)

Twenty pieces for places far from an office (`worn_explorer.py`): snow, sea, jungle, desert and space. Same wear points, same limits.

| Item | Point | What makes it that one |
| --- | --- | --- |
| TrapperHat | hat | a fur front turned up, flaps that hang over ears and neck, longest at the ears, edged with fur |
| BushHat | hat | a wide brim pinned up on the wearer's left, a cord under the chin |
| CaptainCap | hat | a white top wider than its band and higher in front, black peak, gold cord, gold anchor |
| SailorCap | hat | a round crown in a turned-up brim |
| RainHat | hat | eight seams, a brim short in front and long behind |
| NetHat | hat | a round brim with a see-through net down to the shoulders, a cord in its hem |
| BubbleHelmet | hat | a clear bubble with room for tall hair, on a ring over the shoulders; two hose sockets, a red catch, a light at the left |
| SkiGoggles | face | one curved lens with a streak of light, soft back, strap 34 mm wide |
| GlacierGlasses | face | round and black, leather shields at the sides and over the nose |
| TrekPack | back | lid with two straps, front pocket, a bottle on one side, a cup on the other, a rolled mat below |
| LifePack | back | a white box, two tanks, three lights and a dial, a hose down each side |
| BackSnowshoes | back | two snowshoes side by side (`explorer_shapes.py`, also on the wall as `GD_Snowshoes_01`) |
| KnitCollar | neck | three loose rolls |
| NeckBinoculars | hang | two barrels with a bridge and a wheel, on a strap |
| NeckCompass | hang | a round dial with a red and a blue needle, on a cord |
| Patch (3) | chest | a stitched rim; a mountain, a moon with a rocket, a sail |
| ChestRadio | chest | antenna, lit window, grille, clip behind |
| RopeBracelet | wrist | two cords wound round each other, a clasp |

## Moustaches (2027-01-02)

Seven named styles beside the handlebar, for a game where a moustache goes with any beard and any glasses. The lip of all ten people and the four wardrobe bodies lies within about 2 mm of one curve near the middle when measured from the `face` point, so one model fits everyone: each is a ridge along a path on that curve (`whisker` in `worn_head.py`), its back 3.5 mm under the skin. Sizes are an estimate by eye.

| Model | Half width | Height on the lip | Stands off | What makes it that one |
| --- | --- | --- | --- | --- |
| Classic | 57 mm | 23 mm | 11 mm | trimmed, pointed at the corners of the mouth |
| Chevron | 61 mm | 31 mm | 14 mm | covers the upper lip, ends cut square |
| Walrus | 69 mm | 44 mm | 20 mm | hides the mouth and droops past it |
| Horseshoe | 67 mm | 21 mm | 11 mm | two bars down to the jaw |
| Pencil | 54 mm | 7 mm | 4.5 mm | a thin line, parted under the nose |
| Imperial | 92 mm | 26 mm | 16 mm | brushed over the cheeks, tips turned up |
| Long | 62 mm | 15 mm | 10 mm | two thin ends hanging 50 mm below the chin, free of the face |

## Jewelry and watches (2027-01-02)

Twenty-one small pieces (`worn_jewelry.py`), at the same wear points and with the same limits. Small things are made a quarter larger than life, so that they read from two metres.

| Item | Point | What makes it that one |
| --- | --- | --- |
| PearlNecklace | hang | even pearls that touch, on a thread, a gold clasp at the nape |
| Locket | hang | a heart in two halves with a groove between them, an enamelled flower in its front |
| GemPendant | hang | a drop with eight facets, light and dark in turn, in a setting; a small clear stone over it |
| MoonPendant | hang | a crescent with a star between its points |
| KeyNecklace | hang | a key with three rings for a bow and two teeth, on a cord |
| Cameo | chest | a profile in the surface of a dark oval, balls round the frame |
| ButterflyBrooch, BeeBrooch | chest | wings with a field of color in a metal rim, standing off a little at the tips |
| LeafBrooch | chest | six folded leaves on a bent stem, three pearls |
| Tiara | top | a band over the hair with nine points, a stone in each, highest in the middle |
| VelvetBand | top | a padded band, thickest on top, pearls in two rows |
| DiverWatch | wrist | a toothed ring round a dark dial, lit marks |
| ChronoWatch | wrist | links on an inner band all the way round, three small dials in a pale one, two buttons beside the crown |
| DigitalWatch | wrist | 10:42 in seven-bar figures, four buttons |
| CalculatorWatch | wrist | sixteen keys under a small screen |
| NurseWatch | chest | hangs from a bar; its dial is upside down, for the one who wears it; a thin red second hand to count a pulse |
| PocketWatch | chest | an open watch on a chain that loops up to a bar |
| GoldCuff | wrist | broad, open underneath, a wave along it |
| Bangles | wrist | seven rings, the broad one in the middle with stones |
| PearlBracelet | wrist | a gold bead at every fourth place, a small heart |
| FriendshipBracelet | wrist | a woven band whose colors run to a point, its ends tied in a knot |

The dials: twelve is away from the wearer, three towards the hand.

## Earrings (2027-01-02)

Twelve pairs (`worn_earrings.py`) at a wear point of their own, `lobes`: headphones move out with the hair, an earring may not. The people share one ear, scaled with the head, so the point is measured at one place on it, .009 over its lowest point, for all sixteen bodies that have room for earrings (not GP_Grandparent_01). Where hair covers the ear, the pair lies on the hair: hidden under it, someone who picks a pair would see nothing. The pair is then up to a fifth larger, as the scale is what moves it outwards. A robot wears them under its ear discs. The outer face of a lobe is at x = `LOBE_X` in `worn_forms.py`; the model's post goes 10 mm into it. Made about half larger than life, like the ears.

| Item | Size, without the post | What makes it that one |
| --- | --- | --- |
| HoopEarrings | ring 60 mm | the plane of the hoop runs front to back, its front a little outwards, so it is clear of the jaw and of long hair |
| PearlEarrings | 20 mm | a pearl in a flared cup |
| DropEarrings | 52 mm long | a clear stone over a drop with facets, light and dark in turn |
| StarEarrings | 58 mm long | a small star on the lobe, a large one on three links |
| FeatherEarrings | 92 mm long | a long and a short feather with dark tips under a red bead |
| ClipEarrings | 33 mm | the 1950s: domed enamel in a fluted rim with six dots, a clip round the lobe and no post |
| TasselEarrings | 64 mm long | a fluted tassel, tied under a cap |
| LightEarrings | 66 mm long | three panes of light in a dark frame with a point, a lit stud |
| CherryEarrings | 54 mm long | two cherries on stalks of two lengths, a leaf |
| SunMoonEarrings | 54 mm long | a sun on the left ear; on the right a crescent with a star in it |
| DiceEarrings | cube 20 mm | dots in the surface, two opposite sides make seven, the chain in the middle of the one |
| DaisyEarrings | 37 mm | ten petals in two layers, a domed middle |

## For a party (2027-01-02)

Eleven pieces (`worn_party.py`) at the same wear points and with the same limits, sizes by eye.

| Item | Point | What makes it that one |
| --- | --- | --- |
| Fascinator | top | a round hat of 16 cm worn to one side on a thin band, a ribbon and a curled feather, stiff net over the brow |
| HairFlower | top | a hibiscus over the left ear: five cupped petals, a long pistil with five dots |
| ButterflyClips | top | four clips of the nineties, each on its own, on the sides where hair of every kind is as wide as a hair band |
| DuckBill | face | the upper half broad and flat with two nostrils, the lower one shorter |
| CarrotNose | face | a snowman's: a little crooked, with short lines across in the surface |
| PigSnout | face | flared towards a flat front, nostrils in the surface |
| Ruff | neck | 26 deep folds, a band round the neck |
| Corsage | wrist | a rose of two rings of petals and a bud, two more buds, two tails of ribbon hanging from the band |
| WindUpKey | back | a key with two rings on a shaft with a collar, a round plate on the back, no straps |
| FoamSwords | back | two toy swords crossed, points down, each in a loop on a belt plate |
| SlothPack | back | a bag in the shape of a sloth whose arms are the straps; the dark patches round its eyes slope down |

Left out: a sweatband for the wrist. Anything wider than a watch strap disappears in the sleeve at one end and in the hand at the other.
