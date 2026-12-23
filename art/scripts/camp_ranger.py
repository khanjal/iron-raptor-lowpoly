"""GB_RangerCabin_01: a park ranger station of round logs, 9.0 x 6.6 m, one storey under a shake gable with a porch along the whole front and a
stone chimney and fireplace on the west end (docs/assets/briefs/campground-buildings.md).

The house of house_building.House with a log skin instead of clapboards, its own porch, chimney and fireplace, and boarded rooms. Run through
tools/build_site_assets.py, group "camp_buildings".
"""

import importlib
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import big_parts as bp
import big_building
import building_lamps
import fresh_inlay
import house_parts as hp
import house_caps as hc
import house_porch
import house_roof
import house_trim
import house_building as hb
import house_plan
import camp_build as cb

for _m in (common, props_lib, bp, big_building, building_lamps, fresh_inlay, hp, hc, house_porch, house_roof, house_trim, hb, house_plan, cb):
    importlib.reload(_m)

from house_plan import BACK, BATH, EAST, FRONT, FRONT_LEAF, K_GROUND, K_OUTER, LIVING, PANEL, ROOM, WEST, door, plan, style, window

NAME = "GB_RangerCabin_01"
FLOOR = 0.36
LEAF = (1.28, 2.22)          # 1.2 x 2.2 clear with the leaf open and the frame's stops
BUCK = 0.085                 # the window and door trim stands flush with the logs
STUB = 0.25                  # how far the logs cross past the corners
STUB_R = 0.11
LOG_END = 0.15               # where a course ends at a corner, out from the wall's line
PORCH_DEEP = 2.4
PORCH_SLOPE = 0.12
PORCH_HIGH = 3.2             # the top of the porch roof at the wall line y = -0.1
PORCH_EDGE = -2.75
POSTS = (0.0, 3.35, 5.65, 9.0)
POST_R = 0.11
STEP_WIDTH = 2.0
# the chimney: depth out of the west wall and the y it spans, below the shoulder and above
BASE = (0.55, (2.5, 4.1))
SHAFT = (0.42, (2.8, 3.8))
SHOULDER = FLOOR + 1.56
CHIMNEY_ABOVE = 0.6
# the fireplace on the west wall: the breast's depth and width, its opening, the hearth slab before it
HEARTH = ((0.1, 1.05), (2.45, 4.15))
BREAST = ((0.1, 0.55), (2.55, 4.05))
NICHE = ((2.9, 3.7), 0.8)
CHIMNEY_BREAST = ((0.1, 0.42), (2.8, 3.8))
BOARD_HIGH = 0.29            # an inside wall board
FLOOR_BOARD = 0.2
BOARDS = ("wood_light", "tan")
FLOOR_TONES = ("wood_dark", "bark")
CEILING_TONES = ("tan_uniform", "khaki_dark")
CEILING_BOARD = 0.25
CEILING_PROUD = 0.012        # the ceiling boards' underside, under the ceiling
BEAMS = (1.3, 2.55, 4.05, 5.3)          # the middles of the office's ceiling beams, clear of the chimney breast
BEAM = (0.14, 0.18)                     # across, deep
# the two looks of the fireplace, the one shown first
FIRE, FIRE_OUT, BURNING = "Fire", "Out", "Burning"
FIRE_AT = (0.51, 3.36, 0.36)            # the lamp and the crackle: just inside the firebox opening, before the flames; over the floor
SIGN = (2.2, (2.62, 2.98))   # its width and the heights it covers on the porch's eave
K_STONE, K_STONE_B, K_PLINTH, K_POST = "stone", "stone_b", "plinth", "post"
K_LOG, K_SAWN, K_BOARD, K_TRIM = "log", "log_end", "sign", "trim"
K_BOARD_BEAM = "beam"


def _ground():
    return {
        "rooms": [("Office", LIVING, 0.0, 5.5, 0.0, 6.6), ("Bunk", ROOM, 5.5, 9.0, 0.0, 3.7), ("Bath", BATH, 5.5, 9.0, 3.7, 6.6)],
        "walls": [("y", 5.5, 0.0, 6.6, [door(2.7, 1, 1), door(4.7, 1, -1)]), ("x", 3.7, 5.5, 9.0, [])],
        K_OUTER: {
            FRONT: [window(1.9, 1.8, 0.8, 1.35, "picture"), door(4.5, 1, -1, FRONT_LEAF), window(7.3, 1.2, 0.9, 1.2)],
            BACK: [door(1.5, -1, -1, FRONT_LEAF), window(3.8, 1.2, 0.9, 1.2), window(7.3, 0.7, 1.4, 0.7)],
            WEST: [window(1.3, 1.0, 0.9, 1.2), window(5.3, 1.0, 0.9, 1.2)],
            EAST: [window(1.8, 1.2, 0.9, 1.2), window(5.2, 0.8, 1.2, 0.9)],
        },
    }


PLAN = plan((9.0, 6.6), FLOOR, {K_GROUND: _ground()}, [K_GROUND], {"kind": "gable", "ridge": "x", "slope": 0.55, "over": 0.6},
            porch_steps=[(BACK, 1.5)], board=cb.ROW, trim_proud=BUCK, inside_doors={PANEL: LEAF, FRONT_LEAF: LEAF})
STYLE = style(FLOOR, {"wall": "stucco", K_TRIM: "dark_brown", "roof": "roof_green", "front_door": "pine", K_PLINTH: "rock",
                      K_POST: "teddy", "deck": "wood_grey", K_LOG: "teddy", K_SAWN: "hair_blond", K_BOARD: "rust_dark", "letter": "cream",
                      "mortar": "grey_suit", K_BOARD_BEAM: "teddy", K_STONE_B: "concrete", "stone_c": "dead_wood"}, inside="wallpaper", floor=FLOOR_TONES[0])
STYLE["inside"].update(dict.fromkeys((LIVING, ROOM), BOARDS[0]))


def lamps(width, depth, ceiling):
    """The electric lamps: a dome in each room's ceiling, two in the office, and a porch lamp at both outer doors, on the crest of a log. Places are given in
    plan coordinates (from the house's corner) and moved to the model's; each switch is a plate by the latch side of its room's door."""
    out = building_lamps.Lamps()
    crest = FLOOR + 9 * cb.ROW + cb.LOG[2][1]
    logs = hb.HALF + cb.LOG[2][0]
    block = cb.LOG[2][0] + 0.02              # from a log's crest to 2 cm inside the wall
    high = FLOOR + 1.2
    # the office's two, side by side on the partition's face by the front door: the room's own nearer the door
    office, porch = (5.44, 0.24), (5.44, 0.34)

    def at(x, y, z):
        return x - width / 2, y - depth / 2, z
    for x, bay in ((3.4, 0), (2.0, 2)):          # in the front and the back bay between the beams, so that neither half is shaded
        out.add("Office", "dome", at(x, sum(BEAMS[bay:bay + 2]) / 2, ceiling - CEILING_PROUD), switch=at(*office, high), switch_face="-x")
    out.add("Bunk", "dome", at(7.25, 1.85, ceiling - CEILING_PROUD), switch=at(5.56, 1.87, high), switch_face="+x")
    out.add("Bath", "dome", at(7.25, 5.15, ceiling), switch=at(5.56, 5.52, high), switch_face="+x")
    out.add("Porch", "wall", at(3.45, -logs, crest), "-y", switch=at(*porch, high), switch_face="-x", mount=block)
    out.add("Porch", "wall", at(2.65, depth + logs, crest), "+y", mount=block)
    return out


class Cabin(hb.House):
    def __init__(self, name=NAME):
        super().__init__(name, PLAN, STYLE)

    def stones(self):
        """(the mortar, the stones' three tones)."""
        return self.colours["mortar"], [self.colours[key] for key in (K_PLINTH, K_STONE_B, "stone_c")]

    # ----- the boards inside -----------------------------------------------------------------------------------------
    def _wall_paint(self, *args, **more):
        base = super()._wall_paint(*args, **more)

        def paint(normal, centre):
            colour = base(normal, centre)
            odd = int((centre[2] - FLOOR) // BOARD_HIGH) % 2
            return BOARDS[1] if colour == BOARDS[0] and abs(normal[2]) < 0.5 and odd else colour
        return paint

    def _wall_piece(self, soup, run, piece, paint, inner, skin, split=None):
        rows = [FLOOR + BOARD_HIGH * i for i in range(1, 9)]
        super()._wall_piece(soup, run, piece, paint, (inner[0], [*inner[1], *rows]), skin, split)

    def _floor_cells(self, k, rooms, region, lights, top):
        """The ground floor's rooms but the bath are boards in two tones."""
        boarded = [room for room in rooms if k == 0 and room[1] != BATH]
        super()._floor_cells(k, [room for room in rooms if room not in boarded], region, lights, top)
        for _, _, x0, x1, y0, y1 in boarded:
            x, y = (max(x0, hb.HALF), min(x1, self.width - hb.HALF)), (max(y0, hb.HALF), min(y1, self.depth - hb.HALF))
            joints = [FLOOR_BOARD * i for i in range(1, int(self.depth / FLOOR_BOARD) + 1)]

            def paint(normal, centre, joints=joints):
                if normal[2] < 0.5:
                    return self.colours["ceiling"]
                return FLOOR_TONES[sum(j < centre[1] for j in joints) % 2]
            self.levels[k].box(x, y, (0.0, self.floor_z(k)), paint, cuts=((), joints, ()))

    # ----- the log skin ----------------------------------------------------------------------------------------------
    @staticmethod
    def _rows_from(side):
        """The logs of the side walls lie half a course off those of the front and back, as they cross at the corners."""
        return FLOOR - (cb.ROW / 2 if side in (WEST, EAST) else 0.0)

    def clad(self, soup, side, z, gable=False, bare=()):
        length, middle = self.length(side), self.depth / 2

        def span(height):
            if not gable:
                return -LOG_END, length + LOG_END
            y = min(max(-LOG_END, self.gable.y_of(height + 0.15)), middle - 0.01)
            return y, self.depth - y

        if gable:
            z = (z[0], min(z[1], self.gable.under(middle) - 0.18))
        cb.logs(soup, self.face(side), z, self._rows_from(side), span, [*self._bare(side), *bare], self.colours[K_LOG])

    def _bare(self, side):
        out = super()._bare(side)
        if side == WEST:
            out.append((*SHAFT[1], 0.0, self.floor_z(self.n + 1)))
        return out

    def _corners(self, soup, z):
        """The ends of the logs crossing past the four corners, each course in the node that holds its height."""
        top = self.floor_z(self.n) - 0.18
        paint, sawn = self.colours[K_LOG], self.colours[K_SAWN]
        for side in (FRONT, BACK, WEST, EAST):
            face, base = self.face(side), self._rows_from(side)
            heights = [base + cb.ROW * (k + 0.5) for k in range(14)]
            for h in (h for h in heights if z[0] <= h < z[1] and h <= top):
                for end, way in ((0.0, -1), (self.length(side), 1)):
                    corner = end + way * hb.HALF
                    cb.pole(soup, (face.at(corner - way * 0.06, -0.04, h), face.at(corner + way * STUB, -0.04, h)), STUB_R, paint, sawn, n=6)

    # ----- the porch -------------------------------------------------------------------------------------------------
    @staticmethod
    def _porch_top(y):
        return PORCH_HIGH + PORCH_SLOPE * (y + hb.HALF)

    def _beam_line(self):
        """(y, the height of the beam's middle) over the posts."""
        y = -hb.HALF - PORCH_DEEP + 0.25
        return y, self._porch_top(y) - 0.1 - POST_R

    def _porch_and_steps(self, top):
        self._deck(top)
        y, beam = self._beam_line()
        for x in POSTS:
            cb.pole(self.root, ((x, y, top - 0.002), (x, y, beam)), POST_R, self.colours[K_POST], self.colours[K_SAWN])
        for a, b in zip(POSTS, POSTS[1:]):
            if a != POSTS[1]:                                                   # the steps' bay is open
                self._rail(((a, y), (b, y)), top)
        for x in (POSTS[0], POSTS[-1]):
            self._rail(((x, y), (x, -hb.HALF - 0.05)), top)
        self._back_stoop(top)

    def _deck(self, top):
        x0, x1 = POSTS[0] - 0.25, POSTS[-1] + 0.25
        y0 = -hb.HALF - PORCH_DEEP
        boards = [y0 + 0.19 * (k + 1) for k in range(12)]

        def paint(normal, centre):
            if normal[2] < 0.5:
                return self.colours[K_PLINTH]
            return self.colours["deck" if sum(y < centre[1] for y in boards) % 3 else "stone_b"]
        self.root.box((x0, x1), (y0, -hb.HALF - 0.035), (-0.02, top - 0.001), paint, cuts=((), boards, ()))
        self.root.box((x0 - 0.03, x1 + 0.03), (y0 - 0.03, y0), (top - 0.09, top - 0.003), self.colours[K_BOARD])
        middle = (POSTS[1] + POSTS[2]) / 2
        self.root.box((middle - STEP_WIDTH / 2, middle + STEP_WIDTH / 2), (y0 - 0.32, y0 + 0.001), (-0.02, top / 2), self.colours[K_STONE])

    def _rail(self, run, floor):
        """A pole rail with pole balusters between two posts, run = ((x, y), (x, y))."""
        (x0, y0), (x1, y1) = run
        paint = self.colours[K_POST]
        for high, radius in ((0.9, 0.06), (0.16, 0.04)):
            cb.pole(self.root, ((x0, y0, floor + high), (x1, y1, floor + high)), radius, paint, n=6)
        count = max(2, int((abs(x1 - x0) + abs(y1 - y0)) / 0.23))
        for k in range(1, count):
            x, y = x0 + (x1 - x0) * k / count, y0 + (y1 - y0) * k / count
            cb.pole(self.root, ((x, y, floor + 0.16), (x, y, floor + 0.9)), 0.032, paint, n=4)

    def _back_stoop(self, top):
        u = self.plan["porch_steps"][0][1]
        y = self.depth + hb.HALF + hb.BASE_OUT
        self.root.box((u - 0.9, u + 0.9), (y - 0.03, y + 1.5), (-0.02, top - 0.002), self.colours[K_STONE])
        self.root.box((u - 0.9, u + 0.9), (y + 1.499, y + 1.8), (-0.02, top / 2), self.colours[K_STONE])

    def _porch_roof(self, body):
        x0, x1 = -hb.HALF - 0.6, self.width + hb.HALF + 0.6
        low, high = self._porch_top(PORCH_EDGE), self._porch_top(-hb.HALF)
        outline = [(PORCH_EDGE, low - 0.1), (-hb.HALF, high - 0.1), (-hb.HALF, high), (PORCH_EDGE, low)]
        roof, trim = self.colours["roof"], self.colours[K_TRIM]
        hp.prism_x(body, outline, (x0, x1), lambda normal: roof if normal[2] > 0.5 else trim)
        upper = -0.68
        hc.courses_on(body, ((x0 + 0.03, PORCH_EDGE + 0.02, low), (x1 - 0.03, PORCH_EDGE + 0.02, low)),
                      ((x0 + 0.03, upper, self._porch_top(upper)), (x1 - 0.03, upper, self._porch_top(upper))), roof, 0.36)
        inner = self._porch_top(-0.72)
        board = [(PORCH_EDGE - 0.02, low - 0.13), (-0.72, inner - 0.13), (-0.72, inner + 0.02), (PORCH_EDGE - 0.02, low + 0.02)]
        for x in (x0, x1):
            hp.prism_x(body, board, (x - 0.025, x + 0.025), trim)
        body.box((x0 + 0.025, x1 - 0.025), (PORCH_EDGE - 0.035, PORCH_EDGE + 0.005), (low - 0.12, low - 0.004), trim)

    def _beam_and_sign(self, body):
        y, beam = self._beam_line()
        paint, sawn = self.colours[K_POST], self.colours[K_SAWN]
        cb.pole(body, ((POSTS[0] - 0.25, y, beam), (POSTS[-1] + 0.25, y, beam)), POST_R, paint, sawn)
        for x in (POSTS[0], POSTS[-1]):
            cb.pole(body, ((x, y, beam), (x, -hb.HALF, beam + 0.01)), 0.09, paint)
        self._ranger_sign(body)

    def _ranger_sign(self, body):
        """The board over the steps, on the front of the porch's eave, held by two iron straps."""
        middle, (wide, z) = (POSTS[1] + POSTS[2]) / 2, SIGN
        y = (PORCH_EDGE - 0.08, PORCH_EDGE - 0.036)
        cb.sign_board(body, (middle - wide / 2, middle + wide / 2), y, z, "RANGER STATION", (self.colours[K_BOARD], self.colours["letter"]))
        low = self._porch_top(PORCH_EDGE)
        for x in (middle - 0.8, middle + 0.8):
            body.box((x - 0.025, x + 0.025), (y[1] - 0.004, PORCH_EDGE + 0.14), (low - 0.004, low + 0.03), self.colours["hardware"])

    def roof(self):
        body = self.levels[self.n]
        self._porch_roof(body)
        self._beam_and_sign(body)
        self._cap()

    # ----- the chimney and fireplace ---------------------------------------------------------------------------------
    def _chimney_block(self, soup, part, z):
        """The part = (depth out of the wall, y) of the chimney between the heights z, with its proud corner stones."""
        deep, y = part
        x = (-hb.HALF - deep, -hb.HALF)
        mortar, tones = self.stones()
        cb.stone_block(soup, x, y, z, (mortar, tones), {"-x": None, "-y": None, "+y": None})
        for corner, way in ((y[0], 1), (y[1], -1)):
            cb.corner_stones(soup, (x[0], corner), (1, way), z, tones)

    def _outer_chimneys(self, soup, z):
        if z[0] < SHOULDER:
            self._chimney_block(soup, BASE, (z[0], min(z[1], SHOULDER)))
        if z[0] < SHOULDER < z[1]:
            self._shoulders(soup)
        if z[1] > SHOULDER:
            self._chimney_block(soup, SHAFT, (max(z[0], SHOULDER), z[1]))

    def _shoulders(self, soup):
        """The sloped stones where the chimney narrows."""
        (deep, (y0, y1)), (slim, (a, b)) = BASE, SHAFT
        rise, stone = SHOULDER + 0.34, self.colours[K_STONE_B]
        for wide, narrow in ((y0, a), (y1, b)):
            hp.prism_x(soup, [(wide, SHOULDER), (narrow, SHOULDER), (narrow, rise)], (-hb.HALF - slim, -hb.HALF), stone)
        outline = [(-hb.HALF - deep, SHOULDER), (-hb.HALF - slim, SHOULDER), (-hb.HALF - slim, rise)]
        hp.prism_y(soup, outline, (y0, y1), stone)

    def _chimney_top(self, body):
        low = self.floor_z(self.n)
        top = self.gable.over_top(self.depth / 2) + CHIMNEY_ABOVE
        deep, (y0, y1) = SHAFT
        x = (-hb.HALF - deep, -hb.HALF)
        self._chimney_block(body, SHAFT, (low, top))
        flue_x, flue_y = (x[0] + 0.08, x[1] - 0.08), (self.depth / 2 - 0.2, self.depth / 2 + 0.2)

        def paint(normal, centre):
            open_flue = normal[2] > 0.5 and flue_x[0] < centre[0] < flue_x[1] and flue_y[0] < centre[1] < flue_y[1]
            return self.colours["soot" if open_flue else K_STONE]
        body.box((x[0] - 0.07, x[1] + 0.07), (y0 - 0.07, y1 + 0.07), (top, top + 0.1), paint, cuts=(flue_x, flue_y, ()))

    def foundation(self):
        super().foundation()
        self._chimney_block(self.root, BASE, (-0.3, self.plan[K_GROUND]))

    def _keep_out(self, k):
        return [*super()._keep_out(k), HEARTH]

    def _fireplace_stones(self, body, z):
        """The breast round a dark firebox, the chimney breast over it up to the ceiling."""
        x, (y0, y1) = BREAST
        (a, b), high = NICHE
        stones, soot = self.stones(), self.colours["soot"]
        head = z + high
        cb.stone_block(body, x, (y0, a), (z, head), stones, {"+x": None, "-y": None, "+y": soot})
        cb.stone_block(body, x, (b, y1), (z, head), stones, {"+x": None, "-y": soot, "+y": None})
        cb.stone_block(body, x, (y0, y1), (head, head + 0.34), stones, {"+x": None, "-y": None, "+y": None, "bottom": soot})
        deep, wide = CHIMNEY_BREAST
        cb.stone_block(body, deep, wide, (head + 0.34, z + self.ceiling), stones, {"+x": None, "-y": None, "+y": None})
        for corner, way in ((y0, 1), (y1, -1)):
            cb.corner_stones(body, (x[1], corner), (-1, way), (z, head + 0.34), stones[1])
        body.box((x[0], x[0] + 0.05), (a, b), (z, head), soot)

    def _fire(self, body, z):
        """The stone slabs of the hearth and two logs on the fire."""
        (_, x1), (y0, y1) = HEARTH
        front = BREAST[0][1]
        (a, b), _ = NICHE
        body.box((front - 0.03, x1), (y0, y1), (z, z + 0.07), self.colours[K_STONE_B])
        body.box((BREAST[0][0] + 0.05, front - 0.03), (a, b), (z, z + 0.05), self.colours["soot"])
        for x, high, lean in ((0.27, 0.1, 0.05), (0.42, 0.1, -0.05)):
            cb.pole(body, ((x - lean, a + 0.1, z + high), (x + lean, b - 0.1, z + high)), 0.055, "log", "tan_b", n=6)        # its cut ends no paint of the walls reaches

    def _flames(self, soup, z):
        for x, y, high, radius, colour in ((0.33, 3.18, 0.34, 0.09, "food_orange"), (0.36, 3.36, 0.46, 0.11, "glow_amber"),
                                           (0.32, 3.52, 0.3, 0.08, "food_orange")):
            rings = [[(x + radius * u, y + radius * v, z + 0.09) for u, v in ((0.7, 0), (0, 1), (-0.7, 0), (0, -1))],
                     [(x + 0.004 * u, y + 0.004 * v, z + high) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]]
            hp.solid(soup, rings, colour)

    def _ash(self, soup, z):
        """What lies under the logs while nothing burns."""
        (a, b), _ = NICHE
        soup.box((0.2, 0.5), (a + 0.08, b - 0.08), (z + 0.045, z + 0.062), "grey_suit")

    # ----- the ceiling ---------------------------------------------------------------------------------------------------
    def _ceiling_boards(self, body, z):
        """Boards under the ceiling at z over the office and the bunk room, and beams across the office from wall to wall."""
        for x, y in (((0.05, 5.5), (0.05, self.depth - 0.05)), ((5.5, self.width - 0.05), (0.05, 3.7))):
            joints = [x[0] + CEILING_BOARD * i for i in range(1, int((x[1] - x[0]) / CEILING_BOARD) + 1)]

            def paint(_normal, centre, joints=joints):
                return CEILING_TONES[sum(j < centre[0] for j in joints) % 2]
            body.box(x, y, (z - CEILING_PROUD, z + 0.004), paint, cuts=(joints, (), ()))
        for y in BEAMS:
            body.box((0.05, 5.5), (y - BEAM[0] / 2, y + BEAM[0] / 2), (z - BEAM[1], z - 0.008), self.colours[K_BOARD_BEAM])

    def _cap(self):
        super()._cap()
        self._ceiling_boards(self.levels[self.n], self.floor_z(0) + self.ceiling)
        self._chimney_top(self.levels[self.n])

    def storey(self, k):
        super().storey(k)
        body, z = self.fit[k], self.floor_z(k)
        self._fireplace_stones(body, z)
        self._fire(body, z)
        (_, x1), y = BREAST[0], BREAST[1]
        mantel = z + NICHE[1] + 0.34 + 0.08
        cb.pole(body, ((x1 + 0.02, y[0] - 0.15, mantel), (x1 + 0.02, y[1] + 0.15, mantel)), 0.1, self.colours[K_LOG], self.colours[K_SAWN])
        self.slot("Fireplace", (x1 + 0.3 - self.width / 2, sum(y) / 2 - self.depth / 2, z + 0.07), (0.4, 1.4, 0.5))

    # ----- the fire, which can be shown or hidden ------------------------------------------------------------------------
    def finish(self, collection_name=None):
        root, coll = super().finish(collection_name)
        pre = common.name_prefix()
        storey = next(o for o in coll.all_objects if o.get("storey") == 0)
        z = self.floor_z(0)
        for order, (choice, draw) in enumerate(((FIRE_OUT, self._ash), (BURNING, self._flames))):
            soup = bp.Solids()
            draw(soup, z)
            obj, _ = self._object(f"{FIRE}_{choice}", soup, (self.width / 2, self.depth / 2, z), coll)
            obj.parent, obj.location = storey, (0.0, 0.0, 0.0)
            obj["option_group"], obj["option"], obj["option_default"], obj["option_order"] = FIRE, choice, choice == FIRE_OUT, order
        self._fire_markers(root, coll, pre)
        roof = next(o for o in coll.all_objects if o.get("storey") == self.n)
        lamps(self.width, self.depth, z + self.ceiling).place(coll, root, props_lib.INTERACTIONS[self.name], walls=storey, ceiling=roof)
        return root, coll

    def _fire_markers(self, root, coll, pre):
        """The light and the crackle on the flames; `option` says which look they belong to."""
        x, y, high = FIRE_AT
        at = (round(x - self.width / 2, 4), round(y - self.depth / 2, 4), round(self.floor_z(0) + high, 4))
        common_fields = {"position": list(at), "when": "on", "option": [FIRE, BURNING]}
        emitters = {"Light_Fire": {"kind": "light", "colour": "flame", "range": 4, "intensity": 0.1, "flicker": True, "shape": "point",
                                   **common_fields},
                    "Sound_Crackle": {"kind": "sound", "event": "fire_crackle", "loop": True, "loudness": 0.2, **common_fields}}
        for name in emitters:
            marker = bpy.data.objects.new(pre + name, None)
            marker.empty_display_size = 0.05
            coll.objects.link(marker)
            marker.parent, marker.location = root, at
        reg = props_lib.INTERACTIONS[self.name]
        reg["emitters"] = emitters        # no "noisy" trait: only the fire makes noise, and it is an option


def build():
    return Cabin()


if __name__ == "__main__":
    if common.wanted(NAME):
        _, coll = build().finish()
        common.export_fbx(coll, f"Assets/Art/Global/Buildings/Camp/{NAME}.fbx")
    props_lib.write_interactions()
    print("camp buildings done")
