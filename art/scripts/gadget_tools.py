"""Tool gadgets (SG_): the two multi-tools, the plasma cutter, the lifting clamp, the field kit and the sample tube carrier.

Run:  blender --python art/scripts/gadget_tools.py
Sizes and parts are in docs/assets/briefs/gadgets.md. Front is -Y, everything stands on z = 0 with the origin under the middle.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Matrix, Vector

ORANGE, TRIM, GREY, LIME, RUBBER = "basket_orange", "office_dark", "metal_galv", "hi_vis", "rubber"
CYAN, GREEN, SCREEN, AMBER = "glow_cyan", "glow_green", "screen", "glow_amber"
GOLD, COPPER, LEATHER, DARK, BLACK = "gold", "copper", "leather_brown", "metal_dark", "black"
WHITE, TEAL, GLASS = "enamel_white", "trailer_teal", "clear_glass"
VALVE_RED = "label_red"
BLUE, OLIVE = "truck_blue", "fabric_green"

PIECES, piece = kit.lib.registry()


def _front(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the front."""
    kit.slab(p, colour, centre, (1, 0, 0), (0, 0, 1), outline, marks, depth)


def _back(p, colour, centre, outline, marks=(), depth=0.004):
    """A painted plate that looks to the back."""
    kit.slab(p, colour, centre, (-1, 0, 0), (0, 0, 1), outline, marks, depth)


def _panel(colour, width, height, cut=0.004):
    """The outline of a plate about its middle."""
    return kit.oblong(colour, 0.0, 0.0, width, height, cut)[1]


# ---- drum multi-tool ------------------------------------------------------------------------------------------------------------------

DRUM_Z = 0.186                  # m: where the drum turns on the gearbox
BIT_Z, BIT_R = 0.208, 0.0245    # m: where the bits stand, and how far out from the hub
BIT_LEAN, BIT_SIZE = 20, 1.25   # degrees each bit leans out from the hub, and how much larger than first drawn it is


def _multi_handle(p):
    """Pommel cell with its lit window, the wrapped grip, the pipe up the back, the gearbox and its index latch."""
    kit.turned(p, [(0.0, 0.029), (0.006, 0.032), (0.015, 0.029)], DARK, n=10)
    kit.turned(p, [(0.012, 0.0245), (0.019, 0.026), (0.032, 0.026), (0.04, 0.021)], [GOLD, AMBER, GOLD], n=10)
    kit.turned(p, [(0.038, 0.0175), (0.152, 0.0175)], LEATHER, n=10)
    kit.coil(p, "dark_brown", (0.0, 0.0), (0.0178, 0.0178), (0.052, 0.138), 4, 0.003, per_turn=7, n=3)
    pipe = [(0.0, 0.019, 0.028), (0.0, 0.033, 0.046), (0.0, 0.033, 0.15), (0.0, 0.024, 0.166)]
    kit.cable(p, COPPER, pipe, 0.0048, plug=GOLD, plug_radius=0.007)
    kit.turned(p, [(0.146, 0.02), (0.158, 0.03), (DRUM_Z - 0.008, 0.03), (DRUM_Z, 0.027)], [GOLD, DARK, GOLD], n=10)
    kit.disc(p, GOLD, (0.0, 0.0, 0.151), 0.0235, 0.008, n=10, bevel=0.002)
    kit.chip(p, GREY, (-0.008, -0.05, 0.155), (0.008, -0.026, 0.167), 0.003, plane="x")
    kit.chip(p, GREY, (-0.006, -0.05, 0.163), (0.006, -0.04, DRUM_Z + kit.SEAT), 0.002, plane="x")
    kit.disc(p, COPPER, (0.0, -0.034, 0.161), 0.0042, 0.022, axis=(1, 0, 0), n=6)


def _bit_spot(k, z=BIT_Z, out=1.0):
    """The foot of bit k (0 is the front one), `out` times as far from the hub."""
    a = (-90 + 72 * k) * pi / 180
    return Vector((BIT_R * out * cos(a), BIT_R * out * sin(a), z))


def _fan_out(point, k):
    """Where a point of bit k, drawn upright, ends up: the bit grown about its foot and leaning out."""
    foot = _bit_spot(k)
    outward = Vector((foot.x, foot.y, 0.0)).normalized()
    lean = Matrix.Rotation(BIT_LEAN * pi / 180, 3, Vector((0.0, 0.0, 1.0)).cross(outward))
    return foot + lean @ ((Vector(point) - foot) * BIT_SIZE)


def _bit(p, k, draw):
    """Draw bit k on the drum and fan it out."""
    meshes = p.groups["Drum"]["parts"]
    drawn = {colour: len(mesh.verts) for colour, mesh in meshes.items()}
    draw(p)
    for colour, mesh in meshes.items():
        for vert in list(mesh.verts)[drawn.get(colour, 0):]:
            vert.co = _fan_out(vert.co, k)


def _bit_blade(p):
    outline = [(-0.0075, BIT_Z), (0.0075, BIT_Z), (0.0125, 0.253), (-0.003, 0.283), (-0.0115, 0.261)]
    kit.prism(p, GREY, outline, -BIT_R - 0.0025, -BIT_R + 0.0025, bevel=0.001, plane="y")


def _bit_driver(p):
    foot = _bit_spot(1)
    kit.turned(p, [(BIT_Z, 0.0075), (0.222, 0.0075), (0.224, 0.0046), (0.268, 0.0046)], [GOLD, GOLD, GREY], origin=(foot.x, foot.y, 0), n=6)
    kit.chip(p, GREY, (foot.x - 0.006, foot.y - 0.002, 0.265), (foot.x + 0.006, foot.y + 0.002, 0.279), 0.002, plane="y")


def _bit_hook(p):
    path = [_bit_spot(2, BIT_Z), _bit_spot(2, 0.256, 1.1), _bit_spot(2, 0.278, 1.35), _bit_spot(2, 0.272, 1.85), _bit_spot(2, 0.247, 1.75)]
    kit.sweep(p, GREY, path, (0.0058, 0.0058, 0.0054, 0.0046, 0.002), n=5)


def _bit_torch(p):
    foot = _bit_spot(3)
    at = (foot.x, foot.y, 0.0)
    kit.turned(p, [(BIT_Z, 0.0078), (0.238, 0.0085), (0.246, 0.0125), (0.258, 0.0125)], COPPER, origin=at, n=8, caps=(COPPER, DARK))
    kit.turned(p, [(0.255, 0.0095), (0.263, 0.0065)], AMBER, origin=at, n=8)


def _bit_clamp(p):
    foot = _bit_spot(4)
    along = Vector((-foot.y, foot.x, 0.0)).normalized()
    kit.turned(p, [(BIT_Z, 0.0085), (0.224, 0.008)], GOLD, origin=(foot.x, foot.y, 0), n=6)
    for side in (-1, 1):
        path = [(foot.x + along.x * side * s, foot.y + along.y * side * s, z)
                for s, z in ((0.004, 0.218), (0.0125, 0.243), (0.0115, 0.262), (0.002, 0.272))]
        kit.sweep(p, DARK, path, (0.0042, 0.0042, 0.0036, 0.0022), n=4)


@piece("MultiTool01")
def drum_multi_tool():
    """Drum multi-tool, 0.11 x 0.12 x 0.29 with its bits fanned out. Pommel 0.064 across with a lit cell; grip 0.035 thick, 0.11 long, wound with cord; copper
    pipe up the back; gearbox with the index latch in front; drum r 0.036 with five bits round a hub (blade, driver, hook, torch,
    clamp) leaning out 20 degrees, which spins."""
    p = kit.Prop("SG_MultiTool_01")
    _multi_handle(p)
    with p.part("Drum", pivot=(0.0, 0.0, DRUM_Z), kind="spin", axis="z", limit=360):
        drum = [(DRUM_Z - kit.SEAT, 0.032), (0.191, 0.0365), (0.205, 0.0365), (BIT_Z + 0.002, 0.032)]
        kit.turned(p, drum, [GOLD, DARK, GOLD], n=10, caps=(GOLD, GOLD))
        kit.turned(p, [(0.207, 0.0125), (0.228, 0.0105), (0.236, 0.006)], [COPPER, GOLD], n=10)
        for k, draw in enumerate((_bit_blade, _bit_driver, _bit_hook, _bit_torch, _bit_clamp)):
            _bit(p, k, draw)
    kit.lamp(p, "Torch", tuple(_fan_out(_bit_spot(3, 0.265), 3)), "warm")
    return p


# ---- fold-out multi-tool ------------------------------------------------------------------------------------------------------------

PIN_X, PIN_Z = 0.074, 0.063     # m: the two pins the arms turn on
HALF_Y = 0.025                  # m: half the handle's depth
CASE_TOP, SLOT_FLOOR = 0.078, 0.049
SLOTS = ((-0.0188, -0.0082), (-0.0054, 0.0054), (0.0078, 0.0212))     # m: across the handle: cutter, pincer, probe
CUTTER_Y, PROBE_Y = -0.0135, 0.0145


def _slot_case(p):
    """The handle as one length of its cross section: a floor and three open slots, one for each arm, open at both ends."""
    outline = [(-HALF_Y, 0.006), (-HALF_Y + 0.006, 0.0), (HALF_Y - 0.006, 0.0), (HALF_Y, 0.006), (HALF_Y, CASE_TOP)]
    for near, far in reversed(SLOTS):
        outline += [(far, CASE_TOP), (far, SLOT_FLOOR), (near, SLOT_FLOOR), (near, CASE_TOP)]
    outline.append((-HALF_Y, CASE_TOP))
    kit.prism(p, ORANGE, outline, -0.087, 0.087, plane="x")


def _slab_handle(p):
    """The thick handle: bumpers, grip ribs and cell window in front, latch and vent behind, the two pins and their caps."""
    _slot_case(p)
    for x_out in (-1, 1):
        for y_out in (-1, 1):
            xs = sorted((x_out * 0.091, x_out * 0.067))
            ys = sorted((y_out * (HALF_Y + 0.004), y_out * (HALF_Y - 0.003)))
            kit.chip(p, RUBBER, (xs[0], ys[0], 0.001), (xs[1], ys[1], CASE_TOP - 0.006), 0.0028)
    marks = [*kit.bar_marks(RUBBER, -0.02, 0.0, 0.062, 0.03, 5, upright=True), kit.oblong(TRIM, 0.038, 0.0, 0.036, 0.024, 0.004),
             *kit.bar_marks(GREEN, 0.038, 0.0, 0.028, 0.012, 3, share=0.65, upright=True)]
    _front(p, TRIM, (0.0, -HALF_Y - 0.0015, 0.029), _panel(TRIM, 0.122, 0.038), marks)
    _back(p, TRIM, (0.0, HALF_Y + 0.0015, 0.029), _panel(TRIM, 0.122, 0.034),
          [*kit.bar_marks(BLACK, -0.02, 0.0, 0.046, 0.022, 4, upright=True), kit.oblong(LIME, 0.035, 0.0, 0.026, 0.01)])
    kit.chip(p, GREY, (0.028, HALF_Y - 0.001, 0.032), (0.042, HALF_Y + 0.004, 0.048), 0.0015, plane="y")
    for x in (-PIN_X, PIN_X):
        kit.disc(p, GREY, (x, 0.0, PIN_Z), 0.0048, 2 * HALF_Y + 0.001, axis=(0, 1, 0), n=8)
        for y in (-HALF_Y - 0.001, HALF_Y + 0.001):
            kit.disc(p, LIME, (x, y, PIN_Z), 0.0068, 0.0045, axis=(0, 1, 0), n=6)


def _arm_plate(p, colour, x, way, y, outline, thick):
    """A flat piece of a folded arm: (distance from its pin, height above it) points, lying toward +X or (way -1) -X."""
    kit.prism(p, colour, [(x + way * t, PIN_Z + h) for t, h in outline], y - thick / 2, y + thick / 2, plane="y")


def _hub(p, x, y):
    kit.disc(p, DARK, (x, y, PIN_Z), 0.0108, 0.0092, axis=(0, 1, 0), n=10)


def _cutter_arm(p):
    """The cutter: a flat shank and a hooked blade with a lit edge."""
    y = CUTTER_Y
    with p.part("Cutter", pivot=(-PIN_X, y, PIN_Z), kind="hinge", axis="y", limit=-150, rest=-105):
        _hub(p, -PIN_X, y)
        _arm_plate(p, GREY, -PIN_X, 1, y, [(0.004, -0.007), (0.052, -0.008), (0.052, 0.008), (0.004, 0.007)], 0.0086)
        blade = [(0.048, -0.007), (0.092, -0.0085), (0.108, 0.014), (0.075, 0.012), (0.048, 0.01)]
        _arm_plate(p, "paint_white", -PIN_X, 1, y, blade, 0.0058)
        edge = [(0.05, -0.0095), (0.0915, -0.0118), (0.1075, 0.0115), (0.104, 0.0125), (0.09, -0.007), (0.05, -0.0045)]
        _arm_plate(p, AMBER, -PIN_X, 1, y, edge, 0.0038)


def _pincer_arm(p):
    """The pincer: a shank, a collar and two curved jaws with a gap between."""
    with p.part("Pincer", pivot=(-PIN_X, 0.0, PIN_Z), kind="hinge", axis="y", limit=-140, rest=-66):
        _hub(p, -PIN_X, 0.0)
        _arm_plate(p, GREY, -PIN_X, 1, 0.0, [(0.004, -0.0055), (0.062, -0.0065), (0.062, 0.0065), (0.004, 0.0055)], 0.008)
        _arm_plate(p, LIME, -PIN_X, 1, 0.0, [(0.058, -0.0095), (0.072, -0.0095), (0.072, 0.0095), (0.058, 0.0095)], 0.0086)
        for side in (-1, 1):
            jaw = [(0.068, 0.002), (0.078, 0.012), (0.098, 0.0115), (0.108, 0.0015), (0.096, 0.0055), (0.08, 0.0055)]
            _arm_plate(p, DARK, -PIN_X, 1, 0.0, [(t, side * h) for t, h in jaw], 0.0068)


def _probe_arm(p):
    """The probe: a thin rod through two rings to a lit tip."""
    y = PROBE_Y
    with p.part("Probe", pivot=(PIN_X, y, PIN_Z), kind="hinge", axis="y", limit=150, rest=104):
        _hub(p, PIN_X, y)
        stem = [(0.004, 0.0062), (0.045, 0.0055), (0.047, 0.0032), (0.092, 0.003)]
        kit.turned(p, stem, [GREY, GREY, GREY], origin=(PIN_X, y, PIN_Z), axis=(-1, 0, 0), n=8)
        for t, radius in ((0.052, 0.0042), (0.07, 0.005), (0.089, 0.0062)):
            kit.disc(p, COPPER, (PIN_X - t, y, PIN_Z), radius, 0.0042, axis=(1, 0, 0), n=8)
        kit.ball(p, CYAN, (PIN_X - 0.098, y, PIN_Z), 0.0066, n=8, axis=(-1, 0, 0))


@piece("MultiTool02")
def fold_out_multi_tool():
    """Fold-out multi-tool, 0.20 x 0.06 x 0.17. Handle 0.174 x 0.05 x 0.078 with rubber corners and three slots along its top, a pin
    at each end; cutter and pincer share the left pin side by side and the probe turns on the right one, all half out; shut, each
    lies down in its slot."""
    p = kit.Prop("SG_MultiTool_02")
    _slab_handle(p)
    _cutter_arm(p)
    _pincer_arm(p)
    _probe_arm(p)
    kit.lamp(p, "Edge", (-0.11, CUTTER_Y, 0.14), "warm")
    return p


# ---- plasma cutter ------------------------------------------------------------------------------------------------------------------

TORCH_X = -0.105
TANK_X, TANK_Y = (0.035, 0.115), 0.015


def _cutter_base(p):
    """The plate with its bolts, and the socket the torch stands in."""
    kit.block(p, DARK, (-0.163, -0.066, 0.0), (0.167, 0.074, 0.017), cut=0.016)
    kit.bolts(p, GOLD, [(x, y, 0.017) for x in (-0.147, 0.151) for y in (-0.05, 0.058)], 0.0075, 0.006)
    kit.turned(p, [(0.015, 0.033), (0.034, 0.031), (0.046, 0.025)], [LEATHER, GOLD], origin=(TORCH_X, 0.015, 0.0), n=10)


def _torch(p):
    """The torch: wrapped grip, trigger and guard, wound body, bent neck, copper nozzle and its short flame."""
    x = TORCH_X
    kit.grip(p, LEATHER, (x, 0.0, 0.148), (x, 0.016, 0.036), 0.034, 0.038, ridges=4)
    kit.prism(p, DARK, kit.chamfered(x, 0.167, 0.027, 0.026, 0.01), -0.045, 0.042, bevel=0.004, plane="y")
    for y in (-0.028, -0.008, 0.012, 0.032):
        kit.prism(p, COPPER, kit.chamfered(x, 0.167, 0.0305, 0.0295, 0.012), y - 0.0045, y + 0.0045, plane="y")
    neck = [(x, -0.04, 0.17), (x, -0.066, 0.186), (x, -0.084, 0.184), (x, -0.094, 0.174)]
    kit.sweep(p, GREY, neck, 0.0105, n=6)
    way = Vector((0.0, -0.72, -0.69)).normalized()
    mouth = Vector((x, -0.09, 0.178))
    kit.turned(p, [(0.0, 0.0145), (0.008, 0.0175), (0.028, 0.0105)], COPPER, origin=mouth, axis=way, n=8, caps=(COPPER, BLACK))
    flame = [(0.025, 0.0065), (0.038, 0.0105), (0.056, 0.0065), (0.076, 0.0012)]
    kit.turned(p, flame, ["glow_white", CYAN, CYAN], origin=mouth, axis=way, n=6)
    kit.trigger_guard(p, GOLD, (x, -0.04, 0.146), (x, 0.002, 0.092))
    kit.prism(p, GOLD, [(-0.031, 0.144), (-0.018, 0.144), (-0.019, 0.128), (-0.015, 0.113), (-0.022, 0.112), (-0.029, 0.127)],
              x - 0.005, x + 0.005, bevel=0.0015, plane="x")


def _tanks(p):
    """Two tanks on the plate, strapped together, with the manifold across their necks and a gauge in front."""
    for x in TANK_X:
        at = (x, TANK_Y, 0.0)
        profile = [(0.015, 0.032), (0.028, 0.0385), (0.165, 0.0385), (0.186, 0.028), (0.197, 0.012), (0.21, 0.012)]
        kit.turned(p, profile, [DARK, COPPER, COPPER, COPPER, GOLD], origin=at, n=10)
        for z in (0.06, 0.142):
            kit.disc(p, DARK, (x, TANK_Y, z), 0.0398, 0.012, n=10)
    kit.chip(p, DARK, (0.05, TANK_Y - 0.008, 0.094), (0.1, TANK_Y + 0.008, 0.114), 0.003, plane="x")
    kit.turned(p, [(0.026, 0.0095), (0.124, 0.0095)], GOLD, origin=(0.0, TANK_Y, 0.212), axis=(1, 0, 0), n=8)
    kit.turned(p, [(0.205, 0.0105), (0.228, 0.0095), (0.234, 0.0055), (0.2618, 0.0055)], [GOLD, GOLD, GREY],
               origin=(0.075, TANK_Y, 0.0), n=8)
    kit.disc(p, GOLD, (0.075, 0.001, 0.212), 0.0245, 0.016, axis=(0, 1, 0), n=12, bevel=0.003)
    needle = [(-0.0028, 0.0), (0.0, -0.0028), (0.0115, 0.0085), (0.0085, 0.0115)]
    marks = [kit.dot_mark("label_white", 0.0, 0.0, 0.018, 12), (VALVE_RED, needle)]
    _front(p, GOLD, (0.075, -0.0078, 0.212), kit.circle(12, 0.021), marks)


def _valve(p):
    """The hand wheel on top, which spins."""
    centre = (0.075, TANK_Y, 0.268)
    with p.part("Valve", pivot=centre, kind="spin", axis="z", limit=360):
        kit.torus(p, VALVE_RED, centre, 0.028, 0.0064, n=10, m=4)
        for k in range(3):
            a = 2 * pi * k / 3 - pi / 2
            end = (centre[0] + 0.027 * cos(a), centre[1] + 0.027 * sin(a), centre[2])
            kit.lib.rod(p, VALVE_RED, centre, end, 0.0038, n=4)
        kit.disc(p, GOLD, (centre[0], centre[1], centre[2] - 0.0018), 0.009, 0.0094, n=6, bevel=0.002)


@piece("PlasmaCutter01")
def plasma_cutter():
    """Plasma cutter with tank, 0.34 x 0.22 x 0.28. Plate 0.33 x 0.14; torch standing in a socket at the left (grip 0.034 x 0.11,
    wound body, bent neck, copper nozzle, flame); two tanks r 0.0385 at the right with manifold, gauge and a spinning valve wheel; hose
    from the torch's back to the manifold."""
    p = kit.Prop("SG_PlasmaCutter_01")
    _cutter_base(p)
    _torch(p)
    _tanks(p)
    _valve(p)
    hose = [(TORCH_X, 0.038, 0.167), (-0.098, 0.074, 0.182), (-0.062, 0.079, 0.232), (-0.018, 0.055, 0.236), (0.008, 0.022, 0.218),
            (0.03, TANK_Y, 0.212)]
    kit.cable(p, RUBBER, hose, 0.0072, plug=GOLD, plug_radius=0.0115)
    kit.lamp(p, "Flame", (TORCH_X, -0.13, 0.14), flicker=True)
    return p


# ---- lifting clamp ------------------------------------------------------------------------------------------------------------------

CLAW_Z = 0.117                  # m: the claws' hinges


def _clamp_body(p):
    """The round body with its lit ring, a button and lamp in front, the cell latch and vent behind."""
    profile = [(0.126, 0.05), (0.141, 0.074), (0.165, 0.076), (0.182, 0.076), (0.204, 0.064), (0.214, 0.044)]
    kit.turned(p, profile, [TRIM, BLUE, CYAN, BLUE, TRIM], n=16, phase=pi / 16, caps=(TRIM, TRIM))
    _front(p, TRIM, (0.0, -0.0772, 0.153), _panel(TRIM, 0.05, 0.022),
           [kit.dot_mark(LIME, -0.011, 0.0, 0.0065, 8), kit.oblong(GREEN, 0.011, 0.0, 0.016, 0.007)])
    kit.chip(p, TRIM, (-0.028, 0.066, 0.142), (0.028, 0.084, 0.198), 0.008)
    kit.chip(p, LIME, (-0.012, 0.081, 0.182), (0.012, 0.089, 0.2), 0.003, plane="x")
    _back(p, GREY, (0.0, 0.0852, 0.161), _panel(GREY, 0.038, 0.026), kit.bar_marks(BLACK, 0.0, 0.0, 0.03, 0.018, 3), depth=0.003)


def _d_handle(p):
    """The D-handle: two bowed posts and a rubber grip across them."""
    for side in (-1, 1):
        post = [(side * 0.046, 0.0, 0.206), (side * 0.07, 0.0, 0.234), (side * 0.07, 0.0, 0.268), (side * 0.058, 0.0, 0.282)]
        kit.sweep(p, GREY, post, 0.0105, n=6)
        kit.chip(p, TRIM, (side * 0.048 - 0.015, -0.018, 0.198), (side * 0.048 + 0.015, 0.018, 0.218), 0.006)
    grip = [(-0.064, 0.013), (-0.054, 0.0175), (0.054, 0.0175), (0.064, 0.013)]
    kit.turned(p, grip, RUBBER, origin=(0.0, 0.0, 0.2825), axis=(1, 0, 0), n=10)


def _claw(p, role, x, y, way, lean):
    """One jointed claw on its two cheeks: hip pin, thigh, knee, shin, a hooked talon turned inward and a rubber heel. `way` is -1 to the front, +1 to
    the back; `lean` is how far the foot stands out in x."""
    for side in (-1, 1):
        kit.chip(p, TRIM, (x + side * 0.0172 - 0.0034, y - 0.013, CLAW_Z - 0.01), (x + side * 0.0172 + 0.0034, y + 0.013, 0.136), 0.008,
                 plane="x")
        kit.disc(p, LIME, (x + side * 0.0206, y, CLAW_Z), 0.0062, 0.004, axis=(1, 0, 0), n=6)
    knee = Vector((x + lean * 0.6, y + way * 0.038, 0.07))
    heel = Vector((x + lean, y + way * 0.03, 0.022))
    with p.part(role, pivot=(x, y, CLAW_Z), kind="hinge", axis="x", limit=25 * way):
        kit.disc(p, GREY, (x, y, CLAW_Z), 0.0118, 0.0286, axis=(1, 0, 0), n=10)
        kit.sweep(p, BLUE, [(x, y, CLAW_Z), knee], (0.0098, 0.0125), n=6)
        kit.disc(p, TRIM, knee, 0.0135, 0.029, axis=(1, 0, 0), n=8, bevel=0.002)
        kit.sweep(p, GREY, [knee, heel], (0.011, 0.01), n=6)
        talon = [(heel.y - way * u, z) for u, z in ((-0.012, 0.012), (0.006, 0.034), (0.022, 0.022), (0.04, 0.004), (0.02, 0.01),
                                                    (0.006, 0.01))]
        kit.prism(p, GREY, talon, heel.x - 0.0075, heel.x + 0.0075, bevel=0.0015, plane="x")
        ys = sorted((heel.y + way * 0.014, heel.y - way * 0.008))
        kit.chip(p, RUBBER, (heel.x - 0.015, ys[0], 0.0), (heel.x + 0.015, ys[1], 0.015), 0.005, plane="x")


@piece("GripClamp01")
def lifting_clamp():
    """Lifting clamp, 0.20 x 0.20 x 0.30. D-handle with a grip 0.035 thick; round body r 0.076 with a lit ring; three jointed claws
    hung in cheeks under it, two to the front and one to the back, each on a hinge, which carry it on the floor."""
    p = kit.Prop("SG_GripClamp_01")
    _clamp_body(p)
    _d_handle(p)
    _claw(p, "ClawLeft", -0.049, -0.048, -1, -0.031)
    _claw(p, "ClawRight", 0.049, -0.048, -1, 0.031)
    _claw(p, "ClawBack", 0.0, 0.052, 1, 0.0)
    kit.lamp(p, "Ring", (0.0, -0.085, 0.173))
    return p


# ---- field kit ----------------------------------------------------------------------------------------------------------------------

DECK, HINGE_Y, HINGE_Z = 0.072, 0.133, 0.074
FLOOR = 0.0595                  # m: the bottom of the wells
LID_FOOT = 0.0728               # m: the underside of the shut lid


def _kit_case(p):
    """Tray, deck with the fitted wells, bumpers, latches, carry handle and the fixed hinge barrels."""
    kit.block(p, OLIVE, (-0.222, -0.135, 0.0), (0.222, 0.128, 0.06), cut=0.02)
    kit.lib.frame(p, OLIVE, kit.chamfered(0.0, -0.006, 0.2215, 0.1295, 0.02), kit.chamfered(0.0, -0.006, 0.208, 0.115, 0.014),
                  0.058, LID_FOOT + kit.SEAT, plane="z")
    wells = [(None, _well(-0.142, -0.005, 0.082, 0.19)), (None, _well(0.015, -0.085, 0.19, 0.038)),
             (None, _well(0.015, -0.028, 0.168, 0.034)), (None, _well(-0.035, 0.043, 0.04, 0.108)),
             (None, _well(0.032, 0.043, 0.04, 0.108)), (None, _well(0.15, -0.002, 0.082, 0.17))]
    kit.slab(p, TRIM, (0.0, -0.003, DECK), (1, 0, 0), (0, 1, 0), _panel(TRIM, 0.424, 0.252, 0.016), wells, depth=0.0135)
    for x in (-0.213, 0.213):
        for y in (-0.126, 0.119):
            kit.block(p, RUBBER, (x - 0.016, y - 0.016, 0.0), (x + 0.016, y + 0.016, 0.066))
    for x in (-0.13, 0.13):
        kit.chip(p, GREY, (x - 0.018, -0.146, 0.032), (x + 0.018, -0.133, 0.066), 0.005, plane="y")
    kit.sweep(p, GREY, [(-0.06, -0.133, 0.036), (-0.048, -0.16, 0.032), (0.048, -0.16, 0.032), (0.06, -0.133, 0.036)], 0.0085, n=4)
    kit.turned(p, [(-0.034, 0.0125), (0.034, 0.0125)], RUBBER, origin=(0.0, -0.16, 0.032), axis=(1, 0, 0), n=6)
    for x in (-0.15, 0.15):
        kit.chip(p, GREY, (x - 0.028, 0.124, 0.05), (x + 0.028, 0.14, 0.0722), 0.003, plane="x")
        kit.disc(p, GREY, (x, HINGE_Y, HINGE_Z), 0.0085, 0.06, axis=(1, 0, 0), n=6)
    kit.disc(p, GREY, (0.0, HINGE_Y, HINGE_Z), 0.0042, 0.31, axis=(1, 0, 0), n=6)


def _well(cx, cy, width, depth):
    return kit.oblong(TRIM, cx, cy + 0.003, width, depth)[1]


def _kit_scanner(p):
    """The small scanner: a handset with a screen, a sensor dome and a key row."""
    kit.block(p, LIME, (-0.178, -0.092, FLOOR), (-0.106, 0.072, 0.089), cut=0.012)
    marks = [kit.oblong(SCREEN, 0.0, 0.022, 0.052, 0.06), kit.wave_mark(CYAN, 0.0, 0.026, 0.044, 0.03, 0.004),
             *kit.key_marks(BLACK, 0.0, -0.036, 0.05, 0.018, 3, 1)]
    kit.slab(p, TRIM, (-0.142, -0.012, 0.0905), (1, 0, 0), (0, 1, 0), _panel(TRIM, 0.062, 0.128, 0.0), marks, depth=0.004)
    kit.ball(p, CYAN, (-0.142, 0.077, 0.08), 0.0125, n=6, axis=(0, 1, 0))


def _kit_tools(p):
    """The probe with its lit tip and the tweezers."""
    probe = [(0.0, 0.011), (0.006, 0.0155), (0.068, 0.0155), (0.076, 0.0085), (0.156, 0.007), (0.162, 0.012), (0.17, 0.011)]
    kit.turned(p, probe, [RUBBER, RUBBER, GREY, GREY, LIME, LIME], origin=(-0.076, -0.082, 0.074), axis=(1, 0, 0), n=6)
    kit.ball(p, CYAN, (0.1, -0.082, 0.074), 0.012, n=6, axis=(1, 0, 0))
    for side in (-1, 1):
        arm = [(-0.064, side * 0.001), (-0.04, side * 0.012), (0.04, side * 0.01), (0.094, side * 0.001), (0.094, side * 0.005),
               (0.04, side * 0.0165), (-0.04, side * 0.0185), (-0.068, side * 0.006)]
        kit.prism(p, GREY, [(x, y - 0.025) for x, y in arm], FLOOR, 0.0785 + side * 0.0004, plane="z")


def _kit_vials(p):
    """Two vials in their wells: glass round a sample, with metal caps at both ends."""
    for x, sample in ((-0.035, GREEN), (0.032, "glow_violet")):
        origin, ahead = (x, 0.001, 0.0775), (0, 1, 0)
        kit.turned(p, [(0.008, 0.0125), (0.09, 0.0125)], sample, origin=origin, axis=ahead, n=6)
        kit.turned(p, [(0.004, 0.018), (0.095, 0.018)], GLASS, origin=origin, axis=ahead, n=8)
        for t in (0.004, 0.094):
            kit.disc(p, GREY, (x, 0.001 + t, 0.0775), 0.0195, 0.016, axis=ahead, n=8)


def _kit_cell(p):
    """The spare cell: a block with a charge window and two posts."""
    kit.chip(p, GREY, (0.115, -0.064, FLOOR), (0.185, 0.064, 0.09), 0.01)
    marks = [kit.oblong(TRIM, 0.0, 0.0, 0.042, 0.072), *kit.bar_marks(GREEN, 0.0, 0.0, 0.03, 0.06, 3, share=0.65)]
    kit.slab(p, LIME, (0.15, -0.004, 0.0915), (1, 0, 0), (0, 1, 0), _panel(LIME, 0.054, 0.09, 0.0), marks, depth=0.004)
    for x in (0.134, 0.166):
        kit.disc(p, COPPER, (x, 0.069, 0.076), 0.0085, 0.018, axis=(0, 1, 0), n=6)


def _kit_lid(p):
    """The lid: walls and top, the screen and the zipped pocket inside, stripes and a badge outside."""
    with p.part("Lid", pivot=(0.0, HINGE_Y, HINGE_Z), kind="hinge", axis="x", limit=-96, rest=-96):
        for x in (-0.075, 0.075):
            kit.disc(p, OLIVE, (x, HINGE_Y, HINGE_Z), 0.0085, 0.07, axis=(1, 0, 0), n=6)
            kit.chip(p, OLIVE, (x - 0.033, 0.115, 0.076), (x + 0.033, HINGE_Y, 0.09), 0.003, plane="x")
        outer = kit.chamfered(0.0, -0.006, 0.222, 0.129, 0.02)
        kit.lib.frame(p, OLIVE, outer, kit.chamfered(0.0, -0.006, 0.208, 0.115, 0.014), LID_FOOT, 0.112, plane="z")
        kit.prism(p, OLIVE, kit.chamfered(0.0, -0.006, 0.224, 0.131, 0.021), 0.11, 0.122, bevel=0.003)
        screen = [kit.oblong(SCREEN, 0.0, 0.0, 0.176, 0.176), *kit.ring_marks(GREEN, SCREEN, -0.036, 0.03, 0.035, 0.006, n=8),
                  kit.wave_mark(CYAN, 0.0, -0.05, 0.15, 0.04, 0.006), *kit.bar_marks(CYAN, 0.045, 0.034, 0.05, 0.062, 3)]
        kit.slab(p, TRIM, (-0.104, -0.004, 0.104), (1, 0, 0), (0, -1, 0), _panel(TRIM, 0.19, 0.2, 0.012), screen, depth=0.008)
        pocket = [kit.oblong(GREY, 0.0, 0.05, 0.15, 0.007), kit.oblong(LIME, 0.066, 0.043, 0.01, 0.022),
                  *kit.bar_marks(TRIM, 0.0, -0.03, 0.14, 0.08, 2, share=0.1, upright=True)]
        kit.slab(p, "khaki_dark", (0.103, -0.004, 0.102), (1, 0, 0), (0, -1, 0), _panel("khaki_dark", 0.176, 0.19, 0.0), pocket,
                 depth=0.01)
        for x in (-0.14, 0.14):
            kit.block(p, LIME, (x - 0.022, -0.128, 0.1205), (x + 0.022, 0.12, 0.1255))
        kit.slab(p, TRIM, (0.0, -0.004, 0.125), (1, 0, 0), (0, 1, 0), _panel(TRIM, 0.11, 0.11, 0.028),
                 [kit.triangle_mark(LIME, 0.0, 0.004, 0.07, 0.062)], depth=0.005)


@piece("FieldKit01")
def field_kit():
    """Field kit, 0.46 x 0.36 x 0.36 open. Tray 0.444 x 0.263 x 0.072 with rubber corners, two latches and a carry handle; fitted wells
    holding a small scanner, probe, tweezers, two vials and a cell; lid with a screen and a zipped pocket inside, open 96 degrees."""
    p = kit.Prop("SG_FieldKit_01")
    _kit_case(p)
    _kit_scanner(p)
    _kit_tools(p)
    _kit_vials(p)
    _kit_cell(p)
    _kit_lid(p)
    kit.lamp(p, "Screen", (-0.104, 0.158, 0.155))
    return p


# ---- sample tube carrier -----------------------------------------------------------------------------------------------------------

BAIL_Z, BAIL_X = 0.128, 0.1285
SAMPLES = ((GREEN, 0.12), ("berry_red", 0.092), ("tennis_yellow", 0.135), ("water_blue", 0.075), ("grape_purple", 0.11),
           ("food_orange", 0.098))


def _rack(p):
    """The cold tray with its readout and vents, the end posts, the rail round the tubes and the bail's pivots."""
    kit.block(p, WHITE, (-0.119, -0.058, 0.0), (0.119, 0.058, 0.036), cut=0.016)
    front = [kit.oblong(SCREEN, -0.04, 0.0, 0.07, 0.018, 0.003), kit.wave_mark(CYAN, -0.04, 0.0, 0.058, 0.012, 0.0028),
             kit.dot_mark(GREEN, 0.014, 0.0, 0.005, 8), *kit.bar_marks(WHITE, 0.055, 0.0, 0.04, 0.014, 3, upright=True)]
    _front(p, TEAL, (0.0, -0.0595, 0.018), _panel(TEAL, 0.19, 0.026), front)
    _back(p, TEAL, (0.0, 0.0595, 0.018), _panel(TEAL, 0.19, 0.026),
          kit.bar_marks(BLACK, 0.0, 0.0, 0.14, 0.016, 8, upright=True))
    for side in (-1, 1):
        x = side * 0.113
        kit.chip(p, WHITE, (x - 0.0075, -0.022, 0.03), (x + 0.0075, 0.022, 0.144), 0.007, plane="x")
        kit.disc(p, GREY, (side * 0.1225, 0.0, BAIL_Z), 0.009, 0.007, axis=(1, 0, 0), n=8)
    kit.chip(p, GREY, (-0.112, -0.022, 0.104), (0.112, 0.022, 0.116), 0.009)


def _tube(p, x, sample, level):
    """One tube: the sample, the glass round it and the cap."""
    at = (x, 0.0, 0.0)
    kit.turned(p, [(0.038, 0.0085), (0.044, 0.0126), (level, 0.0126)], sample, origin=at, n=8)
    kit.turned(p, [(0.03, 0.01), (0.041, 0.0152), (0.163, 0.0152)], GLASS, origin=at, n=8)
    kit.turned(p, [(0.159, 0.0164), (0.178, 0.0164), (0.184, 0.012)], [TEAL, TEAL], origin=at, n=8)


def _bail(p):
    """The carrying bail with its grip, which swings down to the front."""
    with p.part("Bail", pivot=(0.0, 0.0, BAIL_Z), kind="hinge", axis="x", limit=80):
        path = [(-BAIL_X, 0.0, BAIL_Z), (-BAIL_X, 0.0, 0.212), (-0.108, 0.0, 0.231), (0.108, 0.0, 0.231), (BAIL_X, 0.0, 0.212),
                (BAIL_X, 0.0, BAIL_Z)]
        kit.sweep(p, GREY, path, 0.0058, n=6)
        for side in (-1, 1):
            kit.disc(p, GREY, (side * BAIL_X, 0.0, BAIL_Z), 0.0105, 0.008, axis=(1, 0, 0), n=8)
        kit.turned(p, [(-0.056, 0.009), (-0.048, 0.0135), (0.048, 0.0135), (0.056, 0.009)], RUBBER, origin=(0.0, 0.0, 0.231),
                   axis=(1, 0, 0), n=10)


@piece("SampleTubes01")
def sample_tubes():
    """Sample tube carrier, 0.26 x 0.12 x 0.24. Cold tray 0.238 x 0.116 x 0.036 with a readout; six glass tubes r 0.015 with samples and
    caps, held by a rail between two end posts; carrying bail on the posts with a rubber grip."""
    p = kit.Prop("SG_SampleTubes_01")
    _rack(p)
    for i, (sample, level) in enumerate(SAMPLES):
        _tube(p, -0.0875 + 0.035 * i, sample, level)
    _bail(p)
    kit.lamp(p, "Readout", (-0.04, -0.064, 0.018))
    return p


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
