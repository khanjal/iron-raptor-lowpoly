"""Eight more of the Nordic's race: GP_Nordic_02 to _09, on the builder of GP_Nordic_01 (nordic_body.py). Each is a face, a body, hair and clothes; the
skeleton and the clips are the Nordic's own. See docs/assets/briefs/nordic.md. tools/build_site_assets.py and gp_people.py build them.

Run headless:  python art/scripts/nordic_people.py [nordic_pilot,nordic_envoy,...]      (writes out/fresh/<id>.glb)
"""

import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nordic_body as body
import nordic_hair as hair
import nordic_wear as wear


def limbs(rows, grow):
    return tuple((row[0], *(v * grow for v in row[1:])) for row in rows)


def legs(rows, grow):
    return tuple((z, y, rx * grow, ry * grow) for z, y, rx, ry in rows)


# arms: x, radius. legs: z, centre y, radius x, radius y
ARM_F = ((.13, .044), (.195, .050), (.29, .039), (.42, .030), (.47, .031), (.54, .035), (.64, .027), (.74, .020))
ARM_M = ((.13, .052), (.195, .062), (.29, .049), (.42, .037), (.47, .038), (.54, .043), (.64, .033), (.74, .024))
LEG_F = ((.98, .006, .066, .078), (.88, .004, .082, .090), (.80, .004, .074, .081), (.70, .003, .062, .068), (.57, .000, .046, .050), (.53, -.004, .043, .047),
         (.49, .006, .042, .046), (.39, .020, .051, .057), (.27, .030, .036, .040), (.16, .034, .029, .032), (.10, .036, .031, .035))
LEG_M = ((.98, .006, .068, .082), (.88, .004, .082, .092), (.80, .004, .076, .084), (.70, .003, .065, .072), (.57, .000, .049, .054), (.53, -.004, .047, .052),
         (.49, .006, .046, .050), (.39, .020, .056, .062), (.27, .030, .040, .044), (.16, .034, .033, .037), (.10, .036, .035, .039))


def build(torso, arm, leg, neck, hand=.88, foot=1.0):
    return body.Build(torso=tuple(torso), arm=arm, leg=leg, neck=neck, hand=hand, foot=foot)


# torso: z, half width, front y, back y
BUILDS = {
    "pilot": build([(.86, .096, -.056, .078), (.94, .152, -.084, .116), (1.07, .098, -.070, .070), (1.20, .116, -.092, .080), (1.33, .144, -.132, .094),
                    (1.43, .160, -.082, .104), (1.505, .066, -.040, .066), (1.53, .044, -.036, .052)], ARM_F, LEG_F, .039, .84, .96),
    "envoy": build([(.86, .090, -.054, .074), (.94, .126, -.076, .096), (1.07, .100, -.070, .072), (1.20, .122, -.088, .086), (1.33, .154, -.108, .106),
                    (1.43, .172, -.078, .112), (1.505, .074, -.044, .070), (1.53, .048, -.038, .056)], limbs(ARM_M, .88), legs(LEG_M, .86), .044, .84),
    "elder": build([(.86, .096, -.058, .078), (.94, .146, -.086, .110), (1.07, .112, -.088, .078), (1.20, .120, -.096, .096), (1.33, .138, -.108, .116),
                    (1.43, .148, -.068, .130), (1.505, .066, -.034, .086), (1.53, .044, -.032, .060)], limbs(ARM_F, .94), legs(LEG_F, .92), .038, .82, .96),
    "scout": build([(.86, .090, -.052, .072), (.94, .136, -.078, .102), (1.07, .092, -.064, .064), (1.20, .108, -.084, .074), (1.33, .130, -.110, .084),
                    (1.43, .146, -.072, .094), (1.505, .062, -.038, .060), (1.53, .042, -.034, .050)], limbs(ARM_F, .92), legs(LEG_F, .92), .037, .82, .93),
    "guard": build([(.86, .104, -.062, .082), (.94, .154, -.096, .118), (1.07, .144, -.096, .094), (1.20, .176, -.124, .114), (1.33, .218, -.154, .146),
                    (1.43, .226, -.108, .150), (1.505, .116, -.064, .096), (1.53, .066, -.052, .070)], limbs(ARM_M, 1.26), legs(LEG_M, 1.16), .059, 1.0, 1.08),
    "robed": build([(.86, .098, -.058, .080), (.94, .134, -.084, .108), (1.07, .112, -.076, .078), (1.20, .132, -.098, .088), (1.33, .170, -.122, .112),
                    (1.43, .186, -.088, .118), (1.505, .086, -.050, .076), (1.53, .054, -.042, .060)], limbs(ARM_M, .94), legs(LEG_M, .94), .044),
    "captain": build(body.TORSO_ROWS, tuple(body.ARM_ROWS), tuple(body.LEG_ROWS), .047, .92),
    "healer": build([(.86, .096, -.056, .078), (.94, .148, -.084, .112), (1.07, .106, -.076, .074), (1.20, .122, -.094, .084), (1.33, .148, -.126, .098),
                     (1.43, .164, -.082, .106), (1.505, .070, -.040, .068), (1.53, .046, -.036, .052)], limbs(ARM_F, 1.04), legs(LEG_F, 1.02), .040, .85, .96),
}

WOMAN = {"width": .95, "eye": .985, "jaw": .86, "brow_thick": .7, "lip": 1.25, "brow_arch": 1.3}
LOOKS = {
    "pilot": body.Look(skin="skin_tan", lips="terracotta", brow="wood_dark", iris="trailer_teal", iris_light="water_blue", tilt=.24, nose=-.003,
                       cheek=.0015, **WOMAN),
    "envoy": body.Look(skin="skin_deep", lips="skin_dark", brow="hair_grey", iris="copper", iris_light="golden", width=.93, jaw=.95, chin_drop=.008,
                       cheek=.004, nose=.003, lid=.0012, lip=1.15, brow_arch=.6, ears=True, eye=.985),
    "elder": body.Look(skin="skin", lips="fabric_pink", brow="hair_grey", iris="alien_violet", iris_light="siding_blue", width=.94, jaw=.88, cheek=.004,
                       lid=.0022, lip=.8, brow_thick=.65, brow_arch=.5, nose=.001, ears=True),
    "scout": body.Look(skin="skin_pale", lips="pink", brow="rust", iris="plant_green", iris_light="apple_green", width=1.0, jaw=.82, chin_drop=-.004,
                       nose=-.005, tilt=.08, lip=1.15, brow_thick=.75, brow_arch=1.0),
    "guard": body.Look(skin="skin_dark", lips="skin_tan", brow="hair_black", iris="trailer_teal", iris_light="water_blue", width=1.06, jaw=1.18,
                       chin_drop=.003, nose=.001, lid=.0018, brow_thick=1.55, brow_arch=.3, brow_low=.003, lip=.95, ears=True),
    "robed": body.Look(skin="skin_tan", lips="skin_dark", brow="wood_dark", iris="fabric_blue", iris_light="siding_blue", width=1.02, jaw=1.12,
                       chin_drop=.004, cheek=.001, lid=.0016, brow_thick=1.35, brow_arch=.4, brow_low=.002, lip=.9),
    "captain": body.Look(skin="skin", lips="skin_dark", brow="wood_dark", iris="wing_blue", iris_light="water_blue", width=1.02, jaw=1.08,
                         nose=.001, lid=.0014, brow_thick=1.25, brow_arch=.5, brow_low=.002, ears=True),
    "healer": body.Look(skin="skin_dark", lips="meat_red", brow="hair_black", iris="copper", iris_light="golden", tilt=.18, nose=-.004,
                        cheek=.002, **WOMAN),
}

HAIR = {
    "pilot": hair.long_straight("cream"),
    "envoy": hair.swept_back("porcelain"),
    "elder": hair.high_coil("egg_white", "alien_gold"),
    "scout": hair.braided_crown("copper", "rust"),
    "guard": hair.cropped("hair_black"),
    "robed": hair.waved_with_band("hair_blond", "gold"),
    "captain": hair.swept_to_shoulders("golden"),
    "healer": hair.bob("horn_cream"),
}

WEAR = {
    "pilot": wear.flight_suit(suit="siding_blue", yoke="screen", belt="alien_gold", trim="screen", line="glow_cyan", boot="screen", sole="rubber"),
    "envoy": wear.high_uniform(coat="alien_violet", trim="grape_purple", line="glow_amber", under="alien_dark", lining="shadow", boot="alien_dark", sole="rubber"),
    "elder": wear.slit_robe(robe="book_green", mantle="alien_gold", trim="alien_gold", sash="roof_green", line="glow_violet", under="roof_green",
                            lining="roof_green", boot="roof_green", sole="rubber"),
    "scout": wear.split_cloak(suit="alien_dark", tunic="siding_grey", cloak="trailer_teal", lining="roof_green", trim="roof_green", line="glow_green",
                              belt="rubber", boot="rubber", sole="black"),
    "guard": wear.light_armor(suit="alien_dark", shell="office_grey", trim="metal_dark", line="glow_cyan", boot="alien_dark", sole="rubber"),
    "robed": wear.gown(robe="paper", fold="cream", trim="gold", line="straw", under="porcelain", lining="straw", boot="alien_gold", sole="rubber"),
    "captain": wear.captain(suit="truck_blue", panel="fabric_blue", sash="straw", trim="screen", line="glow_white", boot="screen", sole="rubber", cape="screen",
                            lining="straw"),
    "healer": wear.long_coat(coat="enamel_white", trim="siding_blue", suit="trailer_teal", lining="siding_blue", line="glow_cyan", device="metal_dark",
                             boot="grey_suit", sole="rubber"),
}

PEOPLE = (("pilot", "GP_Nordic_02", 1.95), ("envoy", "GP_Nordic_03", 2.18), ("elder", "GP_Nordic_04", 1.86), ("scout", "GP_Nordic_05", 1.88),
          ("guard", "GP_Nordic_06", 2.08), ("robed", "GP_Nordic_07", 2.04), ("captain", "GP_Nordic_08", 2.12), ("healer", "GP_Nordic_09", 1.90))
CAST = {f"nordic_{key}": (pid, height, partial(body.draw, body.Who(LOOKS[key], BUILDS[key], HAIR[key], WEAR[key]))) for key, pid, height in PEOPLE}


def assemble(key, coll):
    """As nordic_body.assemble, for these."""
    return body.assemble(key, coll, CAST)


if __name__ == "__main__":
    clips = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("Idle",)
    for who in (sys.argv[1].split(",") if len(sys.argv) > 1 else CAST):
        body.export(who, body.fresh_people.ROOT / "out" / "fresh", clips, CAST)
