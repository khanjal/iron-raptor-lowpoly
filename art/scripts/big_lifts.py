"""The lifts of a walk-through building (a mixin of big_building.Building): a car that slides up and down with its own doors, and two sliding doors
with a frame on every storey.

A lift is {"tag", "shaft": (x0, x1, y0, y1) on the walls' centre lines, "door": the doors' middle along the door wall, "side": which side of the shaft
they are on ("-x", "+x", "-y", "+y"), "car": "passenger" or "bed", "top": the last storey it serves, counted from 0, the top one unless said}. Everything is worked out in the door's own axes: a along the door wall, b from the
wall's centre line into the shaft.
"""

import big_parts as bp

K_LIFTS, K_LIMIT, K_PARENT, K_SOLIDS, K_PIVOT = "lifts", "limit", "parent", "solids", "pivot"
K_FRAME = "frame"
K_DEPTH, K_PANEL, K_SLIDE, K_HARDWARE = "depth", "panel", "slide", "hardware"
PASSENGER = "passenger"
DOOR_HEIGHT = 2.1
CAR_GAP = 0.025              # between the landing's sill and the car's floor
# a car's half width and depth outside, its door's clear width, a door panel's width and how far it slides
CARS = {PASSENGER: {"half": 0.99, K_DEPTH: 1.825, "door": 0.9, K_PANEL: 0.47, K_SLIDE: 0.47},
        "bed": {"half": 0.915, K_DEPTH: 2.79, "door": 1.2, K_PANEL: 0.605, K_SLIDE: 0.56}}
SIDES = {"-x": (0, (0, 1), (1, 0)), "+x": (1, (0, 1), (-1, 0)), "-y": (2, (1, 0), (0, 1)), "+y": (3, (1, 0), (0, -1))}


class Lifts:
    """Uses the building's plan, levels, moving parts and floor_z."""

    def lift_specs(self):
        return self.plan.get(K_LIFTS, [])

    def lift_of(self, tag):
        return next(lift for lift in self.lift_specs() if lift["tag"] == tag)

    def lift_local(self, lift, floor):
        index, du, dv = SIDES[lift["side"]]
        line = lift["shaft"][index]
        origin = (line, lift["door"]) if lift["side"].endswith("x") else (lift["door"], line)
        return bp.Local(origin, du, dv, floor)

    def lift_hole(self, opening, z):
        """(u0, u1, z0, z1) of a landing door's opening."""
        half = CARS[self.lift_of(opening[2]).get("car", PASSENGER)]["door"] / 2 + bp.LINING
        return opening[1] - half, opening[1] + half, z, z + DOOR_HEIGHT + bp.LINING

    def _panels(self, stem, loc, car, b, parent):
        """Two sliding leaves of a lift door meeting in the middle, their thickness over b, sliding apart."""
        for end, name in ((-1, "_L"), (1, "_R")):
            a = tuple(sorted((end * 0.0005, end * car[K_PANEL])))
            role = self.role(stem + name)
            x, y = loc.point((a[0] + a[1]) / 2, (b[0] + b[1]) / 2)
            axis = "y" if loc.du[1] else "x"
            soup = self.part_soup(role, (x, y, loc.floor), K_SLIDE, axis, end * car[K_SLIDE], parent)
            loc.box(soup, a, b, (bp.UNDER, DOOR_HEIGHT + 0.02), self.colours["car"])

    def landing(self, body, k, opening, thick):
        """A landing's frame, sill and doors."""
        lift = self.lift_of(opening[2])
        car = CARS[lift.get("car", PASSENGER)]
        loc = self.lift_local(lift, self.floor_z(k))
        half, face = car["door"] / 2, thick / 2
        across = (-face, face)
        for end in (-1, 1):
            loc.box(body, tuple(sorted((end * half, end * (half + bp.LINING)))), across, (0.0, DOOR_HEIGHT + bp.LINING), self.colours[K_FRAME])
        loc.box(body, (-half, half), across, (DOOR_HEIGHT, DOOR_HEIGHT + bp.LINING), self.colours[K_FRAME])
        loc.box(body, (-half - 0.05, half + 0.05), (0.0, face + 0.07), (-0.1, 0.0), self.colours[K_HARDWARE])
        self._panels(f"Lift{lift['tag']}{k + 1}", loc, car, (face, face + 0.04), k)
        beside = half + bp.LINING + 0.1                                                   # the call plate, on the side people wait on
        bp.button_plate(body, loc, (beside, beside + 0.12), (-face - 0.015, -face), (1.0, 1.26), (-loc.dv[0], -loc.dv[1]), self.colours)

    def car(self, lift):
        """The lift car with its own doors, at the first floor."""
        car = CARS[lift.get("car", PASSENGER)]
        front = self.inner_thickness / 2 + 0.07 + CAR_GAP
        loc = self.lift_local(lift, self.floor_z(0))
        travel = lift.get("top", self.n - 1) * self.rise
        body, parent = self.levels[0], 0
        if travel:
            x, y = loc.point(0.0, front)
            parent = f"LiftCar{lift['tag']}"
            body = self.part_soup(parent, (x, y, loc.floor), "lift", "z", travel, 0)
        self._car_shell(body, loc, car, front)
        self._panels(f"LiftCarDoor{lift['tag']}", loc, car, (front + 0.005, front + 0.04), parent)

    def _car_shell(self, body, loc, car, front):
        steel, rail = self.colours["car"], self.colours[K_FRAME]
        half, back, door = car["half"], front + car[K_DEPTH], car["door"] / 2
        inner = half - 0.04
        loc.box(body, (-half, half), (front, back), (-0.13, 0.0), self.colours[K_HARDWARE])
        for end in (-1, 1):
            loc.box(body, tuple(sorted((end * door, end * inner))), (front + 0.04, front + 0.085), (0.0, 2.3), steel)
            loc.box(body, tuple(sorted((end * inner, end * half))), (front + 0.04, back), (0.0, 2.3), steel)
        loc.box(body, (-door, door), (front + 0.04, front + 0.085), (DOOR_HEIGHT, 2.3), steel)
        loc.box(body, (-inner, inner), (back - 0.04, back), (0.0, 2.3), steel)
        (x0, y0), (x1, y1) = loc.point(-half, front), loc.point(half, back)
        x, y = tuple(sorted((x0, x1))), tuple(sorted((y0, y1)))
        body.cell(x, y, (loc.floor + 2.3, loc.floor + 2.36), steel, steel, [(sum(x) / 2, sum(y) / 2)], self.colours)
        loc.box(body, (-half + 0.24, half - 0.24), (back - 0.11, back - 0.07), (0.9, 0.94), rail)
        for end in (-half + 0.29, half - 0.29):
            loc.box(body, (end - 0.02, end + 0.02), (back - 0.07, back - 0.04), (0.9, 0.94), rail)
        bp.button_plate(body, loc, (inner - 0.015, inner), (front + 0.2, front + 0.42), (0.95, 1.45), (-loc.du[0], -loc.du[1]), self.colours)
        reach = car[K_PANEL] + car[K_SLIDE]
        if reach > half:                                    # doors wider than the car when open: their sill and the rail they hang from
            for end in (-1, 1):
                loc.box(body, tuple(sorted((end * half, end * reach))), (front, front + 0.04), (-0.06, 0.0), self.colours[K_HARDWARE])
            loc.box(body, (-reach, reach), (front, front + 0.045), (DOOR_HEIGHT + 0.022, DOOR_HEIGHT + 0.1), self.colours[K_HARDWARE])

    def lift_liners(self, k, height):
        """The shafts' walls run on up through the slab, to their centre lines; under a landing's sill they stop short of it."""
        body = self.levels[k]
        half = self.inner_thickness / 2
        for lift in self.lift_specs():
            if k > lift.get("top", self.n - 1):              # over the top storey a lift serves, its shaft has a floor
                continue
            x0, x1, y0, y1 = lift["shaft"]
            colour = self.style["inside"]["lift"]
            short = (height[0], height[1] - 0.1)
            rows = {side: short if side == lift["side"] else height for side in SIDES}
            body.box((x0, x0 + half), (y0, y1), rows["-x"], colour)
            body.box((x1 - half, x1), (y0, y1), rows["+x"], colour)
            body.box((x0 + half, x1 - half), (y0, y0 + half), rows["-y"], colour)
            body.box((x0 + half, x1 - half), (y1 - half, y1), rows["+y"], colour)
