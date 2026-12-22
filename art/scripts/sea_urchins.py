"""The sea urchins (metres): a long-spined one, a slate-pencil one and the bare test. Sizes are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_forms as F
import sea_shapes as S

V, TAU = S.V, 2 * pi
GOLDEN_SHARE = 0.618034


def _spread(count, low):
    """`count` directions over the left half of a sphere above the height `low`, evened out as the seeds of a sunflower."""
    for i in range(count):
        z = low + (1 - low) * (i + .5) / count
        phi = pi * (.015 + .97 * ((i * GOLDEN_SHARE) % 1.0))
        flat = (1 - z * z) ** .5
        yield i, V((sin(phi) * flat, -cos(phi) * flat, z))


def _globe(sea, wide, high, colour, n=16):
    """The body: a flattened ball, its middle at the origin."""
    steps = [pi * k / 8 for k in range(1, 8)]
    rows = [F.around(n, wide * sin(t), -high * cos(t)) for t in steps]
    sea.add(F.closed(S.BODY, V((0, 0, -high)), rows, V((0, 0, high)), lambda i, j: colour))


def _on_skin(direction, wide, high, share):
    return V((direction.x * wide, direction.y * wide, direction.z * high)) * share


def urchin(ident):
    """Diadema: very long thin black needles all round, short violet spines between them."""
    sea = S.Sea(ident, .36)
    sea.centred = True
    wide, high = .0375, .020
    _globe(sea, wide, high, "shadow")
    for count, low, length, radius, colour in ((72, -.34, .146, .0019, "black"), (34, -.19, .038, .0016, "grape_purple")):
        for i, d in _spread(count, low):
            reach = length * (1.0 - .24 * ((i * 7) % 5) / 4)
            lean = d + V((sin(i * 2.3), sin(i * 3.7), sin(i * 5.1))) * .07
            base = _on_skin(d, wide, high, .86)
            tip = _on_skin(d, wide, high, 1.0) + lean.normalized() * reach
            F.pair(sea, F.spike(f"spine{count}_{i}", base, tip, radius, colour, S.BODY))
    return sea


PENCIL_SPINE = ((.0, .0030), (.14, .0026), (.34, .0050), (.78, .0046), (1.0, .0026))      # share of its length, radius
PENCIL_COLOURS = ("horn_cream", "rust", "rust", "rust_dark")


def _pencil(name, base, tip):
    """A thick blunt spine: a thin neck, a six-sided club and a rounded end."""
    a, b = F.frame_of(tip - base)
    rings = [[base.lerp(tip, s) + a * (r * cos(TAU * j / 6)) + b * (r * sin(TAU * j / 6)) for j in range(6)] for s, r in PENCIL_SPINE]
    return S.loft(name, rings, lambda i, j: PENCIL_COLOURS[max(0, min(i, 3))], on=S.BODY)


def pencil_urchin(ident):
    """The slate pencil urchin: few thick blunt spines."""
    sea = S.Sea(ident, .14)
    sea.centred = True
    wide, high = .030, .024
    _globe(sea, wide, high, "brown_coat")
    for i, d in _spread(15, -.22):
        base = _on_skin(d, wide, high, .84)
        tip = _on_skin(d, wide, high, 1.0) + d * (.042 - .007 * (i % 3))
        F.pair(sea, _pencil(f"spine{i}", base, tip))
    for i, d in _spread(22, -.30):
        turned = V((abs(d.x) * .9 + .06, d.y, d.z)).normalized()
        F.pair(sea, F.spike(f"stub{i}", _on_skin(turned, wide, high, .9), _on_skin(turned, wide, high, 1.3), .0030, "rust_dark", S.BODY, 4))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# The bare test
# ----------------------------------------------------------------------------------------------------------------------
TEST_ROWS = ((.022, .004), (.034, .0005), (.044, .007), (.046, .017), (.043, .029), (.036, .040), (.027, .048), (.016, .053), (.007, .055))
COLUMNS = 40                                          # eight to each of the five double bands
TEST_BASE, TEST_BAND, TEST_LINE, TEST_BUMP = "fabric_pink", "terracotta", "horn_cream", "cream"


def _test_colour(band, j):
    if band < 2:
        return TEST_BASE                          # underneath
    step = min(j % 8, 7 - j % 8)
    if step == 0:
        return TEST_BAND
    return TEST_LINE if step == 1 else TEST_BASE


def _bumps(sea, rows):
    """Rows of small round knobs where the spines stood, up and down the shell."""
    middle = V((0, 0, .022))
    columns = [(k * 8 + j, .0022 if j in (3, 4) else .0017) for j in (1, 3, 4, 6) for k in range(5) if k * 8 + j < COLUMNS // 2]
    for column, size in columns:
        for i in range(2, 7):
            pts = [rows[i][column], rows[i][column + 1], rows[i + 1][column + 1], rows[i + 1][column]]
            at = sum(pts, V()) / 4
            out = (pts[1] - pts[0]).cross(pts[3] - pts[0]).normalized()
            if out.dot(at - middle) < 0:
                out = -out
            F.pair(sea, F.spike(f"bump{column}_{i}", at - out * .0005, at + out * (size * .9), size, TEST_BUMP, S.BODY, 4))


def bare_test(ident):
    sea = S.Sea(ident, .092)
    sea.centred = True
    rows = [F.around(COLUMNS, r, z) for r, z in TEST_ROWS]
    sea.add(F.closed(S.BODY, V((0, 0, .008)), rows, V((0, 0, .0552)), _test_colour))
    _bumps(sea, rows)
    sea.add(F.closed("apex", V((0, 0, .053)), [F.around(10, .0085, .0553), F.around(10, .0035, .0574)], V((0, 0, .0578)),
                     lambda i, j: "brown_coat" if i == 1 else TEST_BAND, S.BODY))
    return sea
