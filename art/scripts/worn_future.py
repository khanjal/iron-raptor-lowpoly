"""What people wear to an office of the neon future: a light visor, light-rimmed glasses, antenna fins, a neon collar, a tie with a strip of light, a
holographic badge, a wrist screen, glow bangles, wings of light and a small drone over the shoulder (docs/assets/briefs/worn.md, "The neon future").

Run:  python art/scripts/worn_future.py
Each item's origin is its wear point, as in worn_hats.py, worn_head.py and worn_body.py.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_body as body
import worn_forms as forms
import worn_head as head
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
CYAN, VIOLET, AMBER, RED, LIT = "glow_cyan", "glow_violet", "glow_amber", "glow_red", "glow_white"
CASE, DARK, SHELL, SCREEN, CLEAR, HAZE = "alien_dark", "metal_dark", "enamel_white", "screen", "clear_cyan", "clear_violet"


# ---- face and ears -------------------------------------------------------------------------------------------------------------------

# half of a visor's run from over the nose to behind the temple: (x, y)
WRAP = ((0.0, -.046), (.040, -.040), (.076, -.022), (.098, .006), (.114, .045), (.124, .090))


def wrapped(p, colour, low, high, out, thick):
    """A band bent round the eyes from temple to temple, between two heights that close in towards its ends."""
    half = [Vector((x, y, 0)) for x, y in WRAP]
    path = [Vector((-q.x, q.y, 0)) for q in half[:0:-1]] + half
    rings = []
    for k, here in enumerate(path):
        run = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        way = Vector((run.y, -run.x, 0))
        far = abs(k - len(half) + 1) / (len(half) - 1)
        near = 1 - .55 * far * far
        a, b = (here + way * d for d in (out - thick, out))
        rings.append([Vector((q.x, q.y, z * near)) for q, z in ((a, low), (b, low), (b, high), (a, high))])
    lib.skin(p, colour, rings)


@piece("GlowVisor")
def glow_visor():
    """A dark visor round both eyes with a line of light across it."""
    p = Prop("GW_GlowVisor_01")
    wrapped(p, CASE, -.022, .024, .004, .007)
    wrapped(p, CYAN, -.006, .008, .0062, .004)
    for side in (1, -1):
        lib.sweep(p, CASE, [(side * .124, .082, .002), (side * .131, .140, .000), (side * .129, .168, -.026)], .0042, n=4)
    return p


@piece("GlassesLightRim")
def glasses_light_rim():
    """Plain round-cornered glasses whose rims are a line of light."""
    p = Prop("GW_GlassesLightRim_01")
    head.rims(p, VIOLET, "clear_glass", lib.chamfered(.001, -.002, .037, .028, .012), thick=.0034)
    head.temples(p, CASE, thick=.0038)
    return p


@piece("AntennaFins")
def antenna_fins():
    """A pod over each ear with a swept-back fin and a ring of light, joined by a thin band over the hair."""
    p = Prop("GW_AntennaFins_01")
    hol.band(p, CASE, [(x * 1.05, 0, z * 1.03) for x, _y, z in forms.arch(low=.06)], .014, .006)
    for side in (1, -1):
        near = forms.EAR_X

        def turned(colour, rows):
            lib.lathe(p, colour, [(side * (near + x), r) for x, r in rows], axis="x", n=12)

        turned(SHELL, ((.000, .034), (.008, .040), (.022, .038), (.030, .026)))
        turned(CYAN, ((.0285, .0240), (.0325, .0225)))
        turned(SHELL, ((.0315, .0150), (.0360, .0130)))
        lib.sweep(p, CASE, [(side * .1440, 0, .100), (side * (near + .016), 0, .026)], .0055, n=5)
        fin = [(-.012, .020), (.010, .030), (.070, .150), (.074, .172), (.052, .150), (-.020, .040)]
        lib.prism(p, SHELL, fin, min(side * (near + .008), side * (near + .018)), max(side * (near + .008), side * (near + .018)), plane="x")
        strip = [(.004, .046), (.012, .048), (.058, .136), (.050, .132)]
        lib.prism(p, CYAN, strip, min(side * (near + .0165), side * (near + .0195)), max(side * (near + .0165), side * (near + .0195)), plane="x")
    return p


# ---- neck and chest ------------------------------------------------------------------------------------------------------------------

@piece("NeonCollar")
def neon_collar():
    """A stiff dark collar, open at the throat, with two lines of light round it and a clasp."""
    p = Prop("GW_NeonCollar_01")
    turns = [.34 + (2 * pi - .68) * k / 18 for k in range(19)]

    def strip(colour, rows):
        """A band round the neck through (radius, height) corners, lower at the throat than at the nape."""
        lib.skin(p, colour, [[(r * sin(t), .006 - r * cos(t), z * (1 - .30 * max(0.0, cos(t))) - .012 * max(0.0, cos(t))) for r, z in rows] for t in turns][::-1])
    strip(CASE, ((.078, -.012), (.084, -.012), (.096, .046), (.090, .046)))
    strip(CYAN, ((.084, .004), (.0892, .004), (.0905, .010), (.084, .010)))
    strip(VIOLET, ((.088, .038), (.0965, .038), (.0978, .044), (.088, .044)))
    for side in (1, -1):
        lib.sweep(p, DARK, [(side * .029, -.082, -.006), (side * .010, -.090, -.014)], .0040, n=5)
    lib.lathe(p, CYAN, [(-.096, .0090), (-.088, .0105)], centre=(0, -.014), axis="y", n=6)
    return p


@piece("LightTie")
def light_tie():
    """A slim dark tie with a broken line of light down its middle."""
    p = Prop("GW_LightTie_01")
    loop = [(.082 * sin(2 * pi * k / 14), .006 - .080 * cos(2 * pi * k / 14), .004 - .010 * cos(2 * pi * k / 14)) for k in range(14)]
    lib.sweep(p, CASE, loop, .0060, n=5, closed=True)
    rows = ((.000, -.076, .018), (-.040, -.104, .012), (-.048, -.108, .013), (-.120, -.150, .020), (-.200, -.184, .025), (-.290, -.192, .029), (-.350, -.192, .032), (-.382, -.192, .002))

    def front(z):
        return forms.table([(-a, b) for a, b, _w in rows], -z)
    lib.skin(p, CASE, [[(-w, y, z), (-w * .8, y - .006, z), (w * .8, y - .006, z), (w, y, z)] for z, y, w in rows])
    for k, (top, low, colour) in enumerate(((-.062, -.100, CYAN), (-.112, -.150, CYAN), (-.162, -.200, VIOLET), (-.212, -.250, VIOLET), (-.262, -.300, CYAN), (-.312, -.350, CYAN))):
        half = .0042 + .0006 * k
        lib.skin(p, colour, [[(-half, front(z) - .0050, z), (-half, front(z) - .0082, z), (half, front(z) - .0082, z), (half, front(z) - .0050, z)] for z in (top, low)])
    return p


@piece("HoloBadge")
def holo_badge():
    """A clip on the chest that throws a small card of light: a face, a line and a bar."""
    p = Prop("GW_HoloBadge_01")
    lib.block(p, CASE, (-.026, -.012, -.050), (.026, .002, -.038), cut=.003)
    lib.block(p, CYAN, (-.020, -.0105, -.0385), (.020, -.0065, -.0365))
    worn.flat(p, CLEAR, lib.chamfered(0, .004, .036, .042, .006), -.0065, .0040)
    at = -.0100
    for colour, outline in ((CYAN, lib.circle(10, .0115, -.014, .024)), (CYAN, [(-.030, -.004), (.002, -.004), (-.004, .008), (-.024, .008)]), (LIT, [(.010, .026), (.030, .026), (.030, .031), (.010, .031)]),
                            (LIT, [(.010, .014), (.024, .014), (.024, .019), (.010, .019)]), (VIOLET, [(-.030, -.022), (.030, -.022), (.030, -.015), (-.030, -.015)])):
        worn.flat(p, colour, outline, at, .0014)
    return p


# ---- wrist ---------------------------------------------------------------------------------------------------------------------------

@piece("WristScreen")
def wrist_screen():
    """A broad cuff with a screen along the arm: a map line, two keys and a lit edge."""
    p = Prop("GW_WristScreen_01")
    body.wristband(p, CASE, width=.050, thick=.006)
    top = forms.WRIST + .004
    lib.prism(p, CASE, lib.chamfered(0, 0, .036, .027, .006), top, top + .012, bevel=.003)
    lib.prism(p, CYAN, lib.chamfered(0, 0, .0325, .0235, .004), top + .0100, top + .0134)
    lib.prism(p, SCREEN, lib.chamfered(0, 0, .0300, .0210, .003), top + .0110, top + .0145)
    over = top + .0145 + worn.LIFT

    def lit(colour, outline):
        """A lit shape on the glass: one thin face."""
        hol.facet(p, colour, [(x, y, over) for x, y in (outline if lib.area(outline) > 0 else outline[::-1])])
    for stretch in worn.stroke([(-.026, -.010), (-.014, .004), (-.004, -.002), (.008, .012)], .0032):
        lit(LIT, stretch)
    lit(AMBER, lib.circle(6, .0034, .0105, .0145))
    for y, colour in ((.010, VIOLET), (-.002, CYAN), (-.014, RED)):
        lit(colour, [(.018, y - .004), (.027, y - .004), (.027, y + .004), (.018, y + .004)])
    return p


@piece("GlowBangles")
def glow_bangles():
    """Three thin rings of light round the wrist."""
    p = Prop("GW_GlowBangles_01")
    r = forms.WRIST
    for x, colour, lean in ((-.004, CYAN, .05), (.008, VIOLET, -.03), (.020, AMBER, .04)):
        lib.sweep(p, colour, [(x + lean * (r + .003) * cos(2 * pi * k / 16), (r + .0032) * cos(2 * pi * k / 16), (r + .0032) * sin(2 * pi * k / 16)) for k in range(16)], .0032, n=5, closed=True)
    return p


# ---- back ----------------------------------------------------------------------------------------------------------------------------

@piece("LightWings")
def light_wings():
    """Wings of light: four long panes to each side, edged in light, folding out of a pack between the shoulder blades."""
    p = Prop("GW_LightWings_01")
    body.thin_straps(p, CASE)
    lib.block(p, CASE, (-.040, .004, -.280), (.040, .032, -.060), cut=.010)
    lib.block(p, CYAN, (-.006, .030, -.240), (.006, .0345, -.100))
    panes = (((.014, -.095), (.090, -.010), (.215, .120), (.190, .030)), ((.014, -.128), (.110, -.050), (.223, .000), (.184, -.070)), ((.014, -.165), (.110, -.120), (.225, -.130), (.170, -.190)),
             ((.014, -.200), (.090, -.190), (.180, -.260), (.120, -.285)))
    for side in (1, -1):
        for k, pane in enumerate(panes):
            edge, fill = (CYAN, CLEAR) if k % 2 == 0 else (VIOLET, HAZE)
            body.sided(p, list(pane), worn.shrunk(pane, .80), edge, fill, body.wing_place(side, lean=.40, start=.012 + .002 * k), side)
    return p


@piece("ShoulderDrone")
def shoulder_drone():
    """A palm-sized drone that hovers beside the left shoulder: a white ball with one eye, two rotors in rings and a lamp below."""
    p = Prop("GW_ShoulderDrone_01")
    x, y, z = .370, -.060, .110
    lib.lathe(p, SHELL, [(z - .034, .014), (z - .022, .034), (z, .042), (z + .022, .034), (z + .034, .014)], centre=(x, y), n=12)
    lib.lathe(p, SCREEN, [(y - .036, .024), (y - .045, .019)], centre=(x, z), axis="y", n=12)
    lib.lathe(p, CYAN, [(y - .0445, .0095), (y - .0475, .0075)], centre=(x, z), axis="y", n=8)
    lib.lathe(p, AMBER, [(z - .041, .006), (z - .033, .010)], centre=(x, y), n=6)
    lib.sweep(p, DARK, [(x, y, z + .032), (x, y + .004, z + .062)], .0014, n=4)
    for side in (1, -1):
        mid = x + side * .082
        lib.sweep(p, DARK, [(x + side * .036, y, z + .006), (mid, y, z + .012)], .0050, n=5)
        lib.lathe(p, SHELL, [(z + .004, .034), (z + .004, .0385), (z + .016, .0385), (z + .016, .034)], centre=(mid, y), n=12, wrap=True)
        lib.lathe(p, DARK, [(z + .004, .0060), (z + .018, .0045)], centre=(mid, y), n=6)
        for blade in (1, -1):
            lib.skin(p, DARK, [[(mid + blade * u, y - w, z + .014 + lift), (mid + blade * u, y + w, z + .014 - lift), (mid + blade * u, y + w, z + .0155 - lift), (mid + blade * u, y - w, z + .0155 + lift)]
                               for u, w, lift in ((.003, .003, .0005), (.032, .006, .0015))])
        lib.sweep(p, DARK, [(mid, y - .035, z + .008), (mid, y + .035, z + .008)], .0018, n=4)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
