# Things of the 1950s for a desk, a wall or a hand

What an office worker of the 1950s had on the desk, on the wall or under the arm. First use: an office game with a 1950s floor, seen from half a metre to five metres, so the outline and two or three details carry each model. What people wore with them is in `worn.md` ("The 1950s").

Already in the library and not repeated: rotary phone, retro radio, tube television, retro lamps and fridge, the intercom, jukebox, `GO_Workstation_Fifties_01`, mugs, briefcase, lunchbox, a pen on a desk base.

## Limits

At most 1,600 triangles; origin on the floor under the middle (the wall clock: the middle of its back); front to -Y, where the user is; palette materials only; no maker's marks and no readable writing. Sizes are typical ones from memory, not looked up one by one, and no other artist's low-poly models were looked at.

## Parts, and what each is fixed to

| Model | Size, w x d x h in mm | Recognised by | Parts |
|---|---|---|---|
| `GO_Typewriter_01` | 340 x 295 x 300 | round keys in three staggered rows and a bar, the dark type basket, the page | body on four feet; keys on stems in its slope; `Carriage` (slides 9 cm along X on a rail): roller between two ends, knobs, return lever on the typist's left, page with typing in its surface, paper bail |
| `GO_CardWheel_01` | 180 x 110 x 135 | cards standing out all round, a gap at the top, two knobs | two bent legs joined by two bars; `Cards` (spins about X): axle, a knob on each end, 26 cards, four of them colored |
| `GO_AddingMachine_01` | 250 x 285 x 230 | columns of keys on a slope, number windows, crank, paper strip | body on feet; 25 keys sunk in the slope; windows in the surface; paper roll between two brackets at the back; `Crank` on the right (hinge about X, 70 degrees towards the user) |
| `GD_TapeRecorder_01` | 310 x 325 x 115 | two reels, one fuller | case, top, speaker grille in the front face, handle; `Reel_L` and `Reel_R` (spin about Z); tape from each reel round a post into the head block; five keys, the red one to record; lead and plug at the back |
| `GO_InkSet_01` | 220 x 100 x 69 | nib, gold bands, ink bottle | tray with a dark groove; the pen lies in it, its cap behind it; square-shouldered bottle, ink in its lower half |
| `GO_Blotter_01` | 606 x 416 x 10 | green pad, leather side strips | pad on a board, strips over both ends, a letter with lines in its surface |
| `GD_AlarmClock_01` | 100 x 68 x 159 | two bells, a hammer, four short legs | drum; face with marks and hands (ten past ten) in its surface; bells on posts; hammer between them; handle from bell to bell; two keys at the back |
| `GH_CoffeePot_01` | 216 x 125 x 200 | spout, glass knob with coffee in it | pot with a stripe in its wall, lid, knob, spout on the left and handle on the right; for a stove, so no lead |
| `GD_PressCamera_01` | 221 x 132 x 284 | bellows, flash dish | box; bed let down in front; eight-fold bellows to the lens board on the bed; wire sight; flash battery tube clamped to the camera's side, dish and bulb on it |
| `GD_Handbag_01` | 252 x 112 x 275 | brass frame with a ball snap | body, two frame bars, two balls, one handle on two rings |
| `GD_HatBox_01` | 332 x 310 x 319 | stripes, cord | box, lid over its rim, cord through a grommet on each side |
| `GD_Record_01` | 382 x 314 x 5 | the disc half out of a square sleeve | sleeve with a picture in its surface; the disc inside it, sticking out on the right |
| `FD_Milkshake_01` | 82 x 82 x 253 | fluted foot, cream, cherry, striped straw | glass, shake, three turns of cream, cherry with a stalk, straw in the cream |
| `GD_SunburstClock_01` | 530 x 33 x 530 | twelve rays and twelve balls | brass drum, face with marks and hands in its surface, rays and rods from under the drum |

## Where a hand goes

Metres above the floor: handbag 0.268, hatbox 0.315 (both by the handle), milkshake 0.09, camera 0.08. The record goes under an arm. In data: `CARRIED` in `tools/catalog_things.py`.

## Choices and limits

- The clocks' hands are painted: they do not run.
- The tape's path and the adding machine's keys are simplified; nobody who owns one has looked at them.
- Checked by `tests/test_things.py` and by eye from four sides in three.js. **Not checked:** FBX, another engine, the moving parts in an engine.
