"""Build Blokko R6 characters, props and the fair set, export .glb to ../assets.

Run:  python blender/build_assets.py            (needs `pip install bpy`, Python 3.13)
  or: blender -b -P blender/build_assets.py
      python blender/build_assets.py -- kai max  (only some)

Every character is a hierarchy the Three.js side can pose:
  <id> -> Torso -> Head, LeftArm, RightArm, LeftLeg, RightLeg
Each part's origin sits on its joint (neck, shoulder, hip). Blender only builds SHAPES here.
Clothing colours, printed detail (seams, pockets, drawstrings, lapels, belts, laces) and faces are
painted in code on the Three.js side (web/wardrobe.js, web/clothes.js, web/faces.js), keyed by
material name: skin, top, trim, pants, shoes, hair, acc (recoloured per wearer); anything else is fixed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sculpt, sphere, star, strands, torus, tri  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
HZ = 4.62  # head centre height (head cylinder r=0.62, h=1.22)

# ---------------------------------------------------------------- characters
# hair: sculpted style name; extras: list of accessory builders. Colours here are only previews.
CHARACTERS = {
    # Part 1 cast, restyled in the Higgsfield-concept look (soft bevels, layered clothes, chunky sneakers, fuller spiky hair).
    # Kai = the "headphone guy" concept; Max = gold armour + cape + the gauntlet (button + counter); Gloom = grey coat, blue tips.
    "kai": dict(hair="spiky_white", scale=0.9, soft=True, chunky=True, baggy=True, cuffs=True, extras=["headphones", "zip_collar"]),
    "max": dict(hair="spiky_gold", scale=1.1, soft=True, chunky=True, cuffs=True, extras=["armor", "cape", "gold_glove"]),
    "gloom": dict(hair="fringe", scale=1.06, soft=True, chunky=True, cuffs=True, extras=["scarf", "zip_collar"]),
    "headband_girl": dict(hair="ponytail", scale=0.9, soft=True, chunky=True, cuffs=True, extras=["headband"]),
    "grandpa": dict(hair="bald", scale=1.0, soft=True, cuffs=True),
    "crossing_guard": dict(hair="guard_cap", scale=1.05, soft=True, chunky=True, cuffs=True),
    "spoiler_kid": dict(hair="messy", scale=0.88, soft=True, chunky=True, cuffs=True, extras=["phone"]),
    "jogger": dict(hair="buzz_band", scale=1.0, soft=True, chunky=True, natural=("short_crop", {"t": 0.6, "no_fringe": True})),
    "booed_man": dict(hair="fedora", scale=1.05, soft=True, cuffs=True),
    # crowd bodies: same build, colours/clothes randomised per instance in Three.js
    "ex_short": dict(hair="short", scale=1.0, natural=("messy_fringe", {"seed": 31})),
    "ex_bun": dict(hair="bun", scale=0.95, natural=("bun", {})),
    "ex_afro": dict(hair="afro", scale=1.0, natural=("curly_afro", {"size": 1.1})),
    "ex_pony": dict(hair="ponytail", scale=0.92, natural=("ponytail", {"high": 0.8, "bangs": True})),
    "ex_cap": dict(hair="ball_cap", scale=0.95, natural=("short_crop", {"t": 0.7, "under_hat": True})),
    "ex_long": dict(hair="long", scale=0.95, natural=("long_straight", {})),
    "ex_curly": dict(hair="curly", scale=0.9, hood=True, natural=("curly_afro", {"size": 0.8})),
    # Greywick extras: spiky hair family (fuller locks), same R6 build
    "ex_spiky": dict(hair="spiky_x", scale=0.95, natural=("messy_fluffy", {"seed": 32})),
    "ex_spiky2": dict(hair="spiky_up", scale=0.95, natural=("hero_messy", {"sweep": "up", "seed": 33, "spike": 0.8})),
    # ---- Greywick series leads (Higgsfield-concept style: soft bevels, layered clothes, chunky sneakers, volumetric spiky hair)
    "niko": dict(hair="spiky_white", scale=0.9, soft=True, chunky=True, baggy=True, cuffs=True,
                 extras=["headphones", "zip_collar"]),
    "ren": dict(hair="spiky_fringe_dark", scale=1.04, soft=True, chunky=True, cuffs=True, extras=["hood_up", "zip_collar"]),
    "halo": dict(hair="spiky_gold", scale=1.12, soft=True, chunky=True, cuffs=True,
                 extras=["armor", "coat_tails", "gold_hand"]),
    "mom": dict(hair="spiky_bob", scale=1.0, soft=True, chunky=False, cuffs=True, extras=["lanyard"]),
}


def character(cid, s):
    r6.reset()
    skin = mat("skin", "#e9b48f", 0.5)
    top = mat("top", "#d8352f", 0.75)
    pants = mat("pants", "#3d5f9e", 0.8)
    shoes = mat("shoes", "#f2f2f2", 0.6)
    hairm = mat("hair", "#4a2c1d", 0.42)

    root = empty(cid)
    bv = 0.16 if s.get("soft") else 0.08  # soft = puffier, toy-like bevels (concept style)
    torso = box("Torso", (2, 1, 2), (0, 0, 3), top, root, bevel=bv)
    head = empty("Head", (0, 0, 4.0), torso)  # neck joint; posed by Three.js
    cyl("HeadMesh", 0.62, 1.22, (0, 0, HZ), skin, head, bevel=0.26 if s.get("soft") else 0.24)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        arm = box(f"{side}Arm", (1, 1, 1.62), (x, 0, 3.19), top, torso, pivot=(x, 0, 3.5), bevel=bv)
        box(f"{side}Hand", (0.98, 0.98, 0.42), (x, 0, 2.2), skin, arm, bevel=0.16 if s.get("soft") else 0.12)
        if s.get("cuffs"):  # sleeve cuff ring: a layered jacket sleeve reads in silhouette
            box(f"{side}Cuff", (1.07, 1.07, 0.2), (x, 0, 2.47), mat("cuff", "#30343c", 0.8), arm, bevel=0.07)
        lx = x / 3
        leg = box(f"{side}Leg", (1, 1, 1.66), (lx, 0, 1.17), pants, torso, pivot=(lx, 0, 2), bevel=bv)
        if s.get("chunky"):  # chunky sneaker: taller upper + thick coloured sole that sticks out
            box(f"{side}Shoe", (1.08, 1.26, 0.42), (lx, -0.1, 0.36), shoes, leg, bevel=0.16)
            box(f"{side}Sole", (1.14, 1.34, 0.2), (lx, -0.1, 0.1), mat("sole", "#f08a1e", 0.6), leg, bevel=0.08)
        else:
            box(f"{side}Shoe", (1.04, 1.18, 0.38), (lx, -0.08, 0.19), shoes, leg, bevel=0.12)
        if s.get("baggy"):  # baggy jeans stacking over the sneaker
            box(f"{side}Hem", (1.12, 1.12, 0.34), (lx, 0, 0.66), pants, leg, bevel=0.12)
    if s.get("hood"):
        sculpt("Hood", [("ball", (1.9, 0.75, 0.75), (0, 0.5, 4.0), None),
                        ("ball", (1.5, 0.5, 0.6), (0, 0.15, 4.05), None)], top, torso, decimate=0.5)
    hair(s["hair"], hairm, head, natural=s.get("natural"))
    for e in s.get("extras", []):
        EXTRAS[e](torso, head)
    root.scale = (s["scale"],) * 3
    r6.export(os.path.join(OUT, f"{cid}.glb"))


# ----------------------------------------------------------------- hair (sculpted, smooth)
def _cap(dz=0.0, sx=1.36):
    return ("ball", (sx, 1.42, 0.9), (0, 0.08, HZ + 0.5 + dz), None)


# Locks: tapered, flattened clumps laid over a "hair volume" (ellipsoid over the crown, cylinder below),
# like modern Roblox UGC hair. A lock is a list of rough waypoints (x, y, z, lift): each is snapped onto
# the volume, then lifted off it along the normal, so spikes stand up and fringes hug the forehead.
# Front of the head is -Y; +X is the character's left. Tip colour comes from wardrobe `hairTip`.
EC, ER = (0.0, 0.12, HZ + 0.4), (0.7, 0.75, 0.5)  # high hairline: the forehead stays clear
RCYL = 0.64


def _snap(x, y, z, lift):
    v = (x - EC[0], y - EC[1], z - EC[2])
    q = [v[i] / ER[i] for i in range(3)]
    k = 1 / max(math.sqrt(sum(c * c for c in q)), 1e-6)
    sp = [EC[i] + v[i] * k for i in range(3)]
    if sp[2] >= EC[2]:
        n = [q[i] * k / ER[i] for i in range(3)]
    else:
        rr = max(math.hypot(x, y), 1e-6)
        sp = [x * RCYL / rr, y * RCYL / rr, z]
        n = [x, y, 0]
    L = math.sqrt(sum(c * c for c in n)) or 1
    return tuple(sp[i] + n[i] / L * lift for i in range(3))


def lk(wps, w=0.36, t=None, n=14):
    return dict(pts=[_snap(*wp) for wp in wps], w=w, t=t or w * 0.5, n=n)


def A(a, z, lift=0.04, r=0.7):
    """Waypoint by azimuth (deg, 0 = front, +90 = character's left) and height."""
    ar = math.radians(a)
    return (math.sin(ar) * r, -math.cos(ar) * r, z, lift)


def locks_for(style):
    S, Z = [], HZ
    if style == "swoop":  # Kai: spiky, swept to his left, red tips; crown spikes kick up at the back
        for i, a0 in enumerate((-55, -30, -5, 20, 45)):
            S.append(lk([A(a0 + 160, Z + 0.86, 0.0, 0.2), A(a0 * 0.8, Z + 0.7, 0.05), A(a0 + 18, Z + 0.42, 0.07),
                         A(a0 + 34, Z + 0.2 - 0.04 * (i % 2), 0.12)], w=0.42))
        for a0, z0 in ((-75, Z + 0.3), (75, Z + 0.35)):
            S.append(lk([A(a0, Z + 0.8, 0.02), A(a0, Z + 0.45, 0.05), A(a0 + 12 * (1 if a0 > 0 else -1), z0 - 0.35, 0.16)], w=0.36))
        for a0 in (120, 150, 180, 210, 240):
            S.append(lk([A(a0, Z + 0.7, 0.0, 0.4), A(a0, Z + 0.92, 0.12), A(a0, Z + 1.08, 0.42), A(a0 + 8, Z + 1.2, 0.72)], w=0.4))
        for a0 in (100, 260, 140, 220, 180):
            S.append(lk([A(a0, Z + 0.7, 0.02), A(a0, Z + 0.25, 0.05), A(a0, Z - 0.12, 0.2)], w=0.4))
        for a0 in (-110, 110):
            S.append(lk([A(a0, Z + 0.8, 0.02), A(a0, Z + 0.7, 0.25), A(a0 - 10 * (1 if a0 < 0 else -1), Z + 0.75, 0.55)], w=0.34))
    elif style == "quiff":  # Max: tall swept-back spikes, white with gold tips
        for x in (-0.36, -0.18, 0.0, 0.18, 0.36):
            S.append(lk([(x, -0.7, Z + 0.5, 0.02), (x * 1.05, -0.55, Z + 0.95, 0.22), (x * 1.1, 0.0, Z + 1.1, 0.34),
                         (x * 1.25, 0.6, Z + 1.0, 0.3), (x * 1.4, 1.0, Z + 1.1, 0.6)], w=0.46))
        for sx in (-1, 1):
            S.append(lk([(sx * 0.66, -0.35, Z + 0.4, 0.0), (sx * 0.7, 0.2, Z + 0.55, 0.06), (sx * 0.62, 0.8, Z + 0.55, 0.2),
                         (sx * 0.5, 1.0, Z + 0.7, 0.45)], w=0.36))
            S.append(lk([(sx * 0.55, -0.5, Z + 0.7, 0.05), (sx * 0.62, 0.1, Z + 0.95, 0.2), (sx * 0.6, 0.75, Z + 0.95, 0.28),
                         (sx * 0.7, 1.05, Z + 1.05, 0.55)], w=0.4))
        for a0 in (150, 180, 210):
            S.append(lk([A(a0, Z + 0.7, 0.02), A(a0, Z + 0.3, 0.05), A(a0, Z, 0.15)], w=0.42))
    elif style == "fringe":  # Gloom: black, heavy fringe over his right side, blue spiked tips
        for i, x in enumerate((0.42, 0.22, 0.02, -0.18)):
            S.append(lk([(x + 0.1, 0.25, Z + 0.95, 0.0), (x, -0.45, Z + 0.78, 0.05), (x - 0.25, -0.7, Z + 0.45, 0.07),
                         (x - 0.45, -0.72, Z + 0.22 - 0.05 * i, 0.1)], w=0.44))
        S.append(lk([A(-70, Z + 0.85, 0.02), A(-80, Z + 0.4, 0.06), A(-78, Z - 0.05, 0.1)], w=0.42))
        S.append(lk([A(70, Z + 0.85, 0.02), A(78, Z + 0.4, 0.05), A(82, Z + 0.02, 0.1)], w=0.36))
        for a0 in (110, 140, 165, 195, 220, 250):
            S.append(lk([A(a0, Z + 0.8, 0.02), A(a0, Z + 0.3, 0.05), A(a0 + 5, Z - 0.2, 0.12)], w=0.42))
        for a0 in (150, 180, 210):
            S.append(lk([A(a0, Z + 0.75, 0.0, 0.4), A(a0, Z + 0.95, 0.15), A(a0 + 6, Z + 1.05, 0.5)], w=0.38))
    elif style == "ponytail":  # headband girl: side-swept bangs, face-framing strands, high ponytail
        for i, a0 in enumerate((-45, -20, 5, 30)):
            S.append(lk([A(a0 + 150, Z + 0.86, 0.0, 0.2), A(a0, Z + 0.62, 0.05), A(a0 + 20, Z + 0.36, 0.07), A(a0 + 32, Z + 0.24, 0.1)], w=0.38))
        for sx in (-1, 1):
            S.append(lk([A(sx * 72, Z + 0.75, 0.02), A(sx * 78, Z + 0.3, 0.05), A(sx * 70, Z - 0.2, 0.06), A(sx * 62, Z - 0.4, 0.1)], w=0.3))
        tie = (0.0, 0.72, Z + 0.72)
        for dx, dz, sw in ((0, 0, 0), (-0.12, -0.04, -0.22), (0.12, -0.04, 0.22), (0.05, 0.1, 0.08), (-0.05, -0.12, -0.1)):
            S.append(dict(pts=[(tie[0] + dx * 0.3, tie[1] - 0.15, tie[2] + dz), (tie[0] + dx, tie[1] + 0.3, tie[2] + 0.15 + dz),
                               (tie[0] + dx + sw * 0.4, tie[1] + 0.62, tie[2] - 0.35 + dz), (tie[0] + dx + sw * 0.6, tie[1] + 0.6, tie[2] - 1.1),
                               (tie[0] + sw, tie[1] + 0.45, tie[2] - 1.7)], w=0.42, t=0.28, n=16))
    elif style == "messy":  # spoiler kid: spiky in every direction
        spikes = [(0, 0.75, 0.55), (-40, 0.8, 0.6), (40, 0.8, 0.6), (80, 0.65, 0.5), (-80, 0.65, 0.5), (120, 0.7, 0.55), (-120, 0.7, 0.55),
                  (160, 0.75, 0.6), (-160, 0.75, 0.6), (20, 0.95, 0.7), (-60, 0.95, 0.7), (100, 0.95, 0.65), (-140, 0.95, 0.7), (180, 0.6, 0.45)]
        for a0, zz, ln in spikes:
            S.append(lk([A(a0, Z + zz, 0.0), A(a0, Z + zz + 0.12, ln * 0.35), A(a0 + 10, Z + zz + 0.22, ln)], w=0.4, n=10))
        for a0 in (-30, 0, 30):
            S.append(lk([A(a0, Z + 0.8, 0.02), A(a0 + 5, Z + 0.45, 0.06), A(a0 + 15, Z + 0.26, 0.14)], w=0.36))
    elif style == "spiky_white":  # Niko (headphone-guy concept): big soft white spikes, messy fringe, crown kicking up and back
        for i, a0 in enumerate((-58, -34, -12, 10, 32, 54)):  # fringe: from the crown forward, tips flick out over the brow
            S.append(lk([A(a0 + 175, Z + 0.9, 0.0, 0.2), A(a0 * 0.8, Z + 0.78, 0.08), A(a0 * 0.9 + 8, Z + 0.5, 0.12),
                         A(a0 + 22 * (1 if i % 2 else -0.4), Z + 0.26 + 0.05 * (i % 2), 0.24)], w=0.56))
        for a0 in (-25, 15, 55, -65, 95, -105):  # top spikes, standing up
            S.append(lk([A(a0, Z + 0.78, 0.0), A(a0, Z + 1.0, 0.25), A(a0 + 6, Z + 1.18, 0.62)], w=0.6, n=12))
        for a0 in (130, 160, 190, 220, 250):  # crown: up and back
            S.append(lk([A(a0, Z + 0.72, 0.0, 0.5), A(a0, Z + 0.95, 0.18), A(a0, Z + 1.1, 0.5), A(a0 + 10, Z + 1.2, 0.85)], w=0.56))
        for a0 in (85, -85, 120, -120, 160, 200, 240):  # sides / nape
            S.append(lk([A(a0, Z + 0.75, 0.02), A(a0, Z + 0.32, 0.07), A(a0 + (12 if a0 > 0 else -12), Z - 0.05, 0.26)], w=0.5))
    elif style == "spiky_fringe_dark":  # Ren under his hood: heavy rain-plastered fringe, blue tips
        for i, a0 in enumerate((-50, -26, -4, 18, 40)):
            S.append(lk([A(a0 * 0.6, Z + 0.95, 0.04), A(a0, Z + 0.62, 0.1), A(a0 + 6, Z + 0.28, 0.13), A(a0 + 14, Z + 0.02 - 0.06 * (i % 2), 0.2)], w=0.54))
        for a0 in (-70, 70):
            S.append(lk([A(a0, Z + 0.7, 0.04), A(a0 + (8 if a0 > 0 else -8), Z + 0.2, 0.1), A(a0 + (14 if a0 > 0 else -14), Z - 0.25, 0.2)], w=0.46))
    elif style == "spiky_gold":  # Halo: tall swept-back golden flame spikes
        for x in (-0.44, -0.22, 0.0, 0.22, 0.44):
            S.append(lk([(x, -0.7, Z + 0.45, 0.02), (x * 1.05, -0.6, Z + 0.95, 0.25), (x * 1.1, -0.05, Z + 1.25, 0.42),
                         (x * 1.3, 0.6, Z + 1.25, 0.45), (x * 1.5, 1.05, Z + 1.5, 0.8)], w=0.56))
        for sx in (-1, 1):
            for k in range(2):
                S.append(lk([(sx * (0.62 - 0.06 * k), -0.4 + 0.25 * k, Z + 0.45 + 0.3 * k, 0.02), (sx * 0.7, 0.2, Z + 0.75 + 0.2 * k, 0.12),
                             (sx * 0.68, 0.85, Z + 0.85 + 0.15 * k, 0.32), (sx * 0.72, 1.15, Z + 1.1 + 0.2 * k, 0.6)], w=0.46))
        for a0 in (150, 180, 210):
            S.append(lk([A(a0, Z + 0.7, 0.02), A(a0, Z + 0.3, 0.06), A(a0, Z, 0.2)], w=0.5))
    elif style == "spiky_bob":  # Mom: soft orange spiky bob, side-swept fringe
        for i, a0 in enumerate((-40, -15, 10, 35)):
            S.append(lk([A(a0 + 160, Z + 0.9, 0.0, 0.2), A(a0, Z + 0.66, 0.06), A(a0 + 24, Z + 0.4, 0.1), A(a0 + 36, Z + 0.28, 0.16)], w=0.5))
        for a0 in range(65, 300, 26):
            S.append(lk([A(a0, Z + 0.82, 0.02), A(a0, Z + 0.3, 0.07), A(a0, Z - 0.22, 0.12), A(a0 + (10 if a0 < 180 else -10), Z - 0.42, 0.28)], w=0.5))
    elif style == "spiky_x":  # extras: spiky family, everyday
        for a0 in (-40, -12, 16, 44):
            S.append(lk([A(a0 + 170, Z + 0.86, 0.0, 0.2), A(a0, Z + 0.66, 0.07), A(a0 + 18, Z + 0.4, 0.2)], w=0.5))
        for a0 in (70, 110, 150, 180, 210, 250, 290, 0, 40, -40):
            S.append(lk([A(a0, Z + 0.78, 0.0), A(a0, Z + 0.95, 0.2), A(a0 + 8, Z + 1.05, 0.5)], w=0.52, n=10))
    elif style == "spiky_up":  # extras: tall up-spikes
        for a0 in range(0, 360, 36):
            S.append(lk([A(a0, Z + 0.8, 0.0), A(a0, Z + 1.05, 0.22), A(a0 + 5, Z + 1.3, 0.55)], w=0.52, n=10))
        for a0 in (-25, 25):
            S.append(lk([A(a0, Z + 0.75, 0.04), A(a0 + 8, Z + 0.45, 0.1), A(a0 + 18, Z + 0.3, 0.2)], w=0.44))
    elif style == "long":  # crowd: side-parted long hair
        for a0 in (-40, -15, 10, 35):
            S.append(lk([A(a0 + 160, Z + 0.86, 0.0, 0.2), A(a0, Z + 0.62, 0.05), A(a0 + 25, Z + 0.36, 0.08)], w=0.4))
        for a0 in range(70, 300, 30):
            S.append(lk([A(a0, Z + 0.8, 0.02), A(a0, Z + 0.2, 0.05), A(a0, Z - 0.5, 0.08), A(a0, Z - 0.85, 0.12)], w=0.42))
    elif style == "bun":
        for a0 in (-30, 0, 30):
            S.append(lk([A(a0, Z + 0.5, 0.02), A(a0 * 0.5, Z + 0.85, 0.06), A(a0 * 0.3 + 180, Z + 0.9, 0.08)], w=0.42))
        for a0 in range(60, 301, 40):
            S.append(lk([A(a0, Z + 0.45, 0.02), A(a0, Z + 0.8, 0.05), A(180, Z + 1.05, 0.1, 0.3)], w=0.42))
    elif style == "short":
        for a0 in (-30, 0, 30):
            S.append(lk([A(a0 + 170, Z + 0.86, 0.0, 0.2), A(a0, Z + 0.62, 0.06), A(a0 + 25, Z + 0.4, 0.14)], w=0.42))
        for a0 in range(70, 300, 45):
            S.append(lk([A(a0, Z + 0.75, 0.02), A(a0, Z + 0.35, 0.05), A(a0, Z + 0.05, 0.1)], w=0.44))
    return S


def hair(style, m, head, natural=None):
    z = HZ
    B = []
    if natural:  # v2 natural hair (hair_natural.py): matte clumps that hug the head; hats below still apply
        import hair_natural
        hair_natural.build(natural[0], natural[1], mat("hair", "#4a2c1d", 0.78), head)
        style_hat_only = True
    else:
        style_hat_only = False
    if style == "swoop":  # Kai: messy forward swoop, chunky clumps
        B = [_cap(), ("ball", (1.34, 0.8, 1.05), (0, 0.32, z + 0.2), None)]
        for i, x in enumerate((-0.42, -0.14, 0.14, 0.42)):
            B.append(("ball", (0.46, 0.34, 0.62), (x, -0.46, z + 0.58 - abs(x) * 0.2), (-38, 0, (i - 1.5) * -12)))
        for x, y, rx, ry in [(-0.35, -0.1, -20, -18), (0.05, -0.2, -28, 0), (0.4, -0.05, -18, 20), (-0.15, 0.25, 18, -6), (0.3, 0.3, 20, 10)]:
            B.append(("ball", (0.42, 0.42, 0.62), (x, y, z + 0.86), (rx, ry, 0)))
        for x in (-0.6, 0.6):
            B.append(("ball", (0.24, 0.55, 0.6), (x, 0.1, z + 0.2), None))
    elif style == "quiff":  # Max: big glossy blond quiff
        B = [_cap(-0.02), ("ball", (1.3, 0.6, 0.9), (0, 0.38, z + 0.25), None),
             ("ball", (1.15, 0.85, 0.62), (0.05, -0.28, z + 0.86), (-22, 0, -8)),
             ("ball", (0.8, 0.7, 0.5), (0.25, -0.5, z + 0.75), (-40, 10, -15)),
             ("ball", (0.95, 0.95, 0.5), (0.1, 0.05, z + 0.92), None)]
        for x in (-0.62, 0.62):
            B.append(("ball", (0.2, 0.85, 0.45), (x, 0.1, z + 0.32), None))
    elif style == "fringe":  # Gloom: flat dark hair with a heavy side fringe
        B = [_cap(-0.04), ("ball", (1.36, 0.72, 1.25), (0, 0.36, z + 0.05), None),
             ("ball", (0.95, 0.34, 0.62), (-0.24, -0.5, z + 0.52), (0, 12, -24)),
             ("ball", (0.55, 0.3, 0.5), (0.36, -0.5, z + 0.62), (0, -8, 18))]
        for x in (-0.62, 0.62):
            B.append(("ball", (0.24, 0.9, 0.85), (x, 0.12, z + 0.12), None))
    elif style == "ponytail":
        B = [_cap(), ("ball", (1.4, 0.62, 1.4), (0, 0.36, z - 0.05), None),
             ("ball", (1.22, 0.32, 0.42), (0, -0.5, z + 0.58), (-14, 0, 0)),
             ("ball", (0.5, 0.5, 0.5), (0, 0.72, z + 0.45), None),
             ("ball", (0.5, 0.52, 1.25), (0, 0.95, z - 0.15), (22, 0, 0))]
        for x in (-0.6, 0.6):
            B.append(("ball", (0.28, 0.5, 1.15), (x, -0.05, z - 0.05), None))
    elif style == "long":
        B = [_cap(), ("ball", (1.45, 0.66, 1.9), (0, 0.36, z - 0.35), None),
             ("ball", (0.75, 0.3, 0.42), (-0.25, -0.5, z + 0.58), (-10, 0, 12)),
             ("ball", (0.6, 0.3, 0.38), (0.32, -0.5, z + 0.6), (-10, 0, -15))]
        for x in (-0.6, 0.6):
            B.append(("ball", (0.3, 0.62, 1.6), (x, 0.0, z - 0.25), None))
    elif style == "bald":  # grandpa: white tufts round the sides and back
        B = [("ball", (1.25, 0.55, 0.5), (0, 0.45, z + 0.12), None)]
        for x in (-0.6, 0.6):
            B.append(("ball", (0.34, 0.75, 0.55), (x, 0.12, z + 0.2), None))
    elif style in ("short", "buzz_band", "guard_cap", "ball_cap", "fedora"):
        B = [_cap(-0.06 if style != "short" else 0), ("ball", (1.32, 0.6, 0.8), (0, 0.38, z + 0.2), None)]
        if style == "short":
            B += [("ball", (1.0, 0.32, 0.36), (0.1, -0.48, z + 0.62), (-20, 0, -10))]
        for x in (-0.6, 0.6):
            B.append(("ball", (0.2, 0.7, 0.45), (x, 0.12, z + 0.28), None))
    elif style == "bun":
        B = [_cap(), ("ball", (1.32, 0.6, 0.9), (0, 0.36, z + 0.15), None), ("ball", (0.62, 0.62, 0.58), (0, 0.25, z + 1.12), None),
             ("ball", (1.1, 0.3, 0.32), (0, -0.5, z + 0.6), (-10, 0, 0))]
    elif style == "afro":
        B = [("ball", (1.75, 1.7, 1.35), (0, 0.15, z + 0.72), None), ("ball", (1.6, 0.8, 1.2), (0, 0.45, z + 0.3), None)]
    elif style == "curly":
        B = [_cap()]
        for i in range(12):
            a = 2 * math.pi * i / 12
            B.append(("ball", (0.42, 0.42, 0.42), (math.cos(a) * 0.58, 0.1 + math.sin(a) * 0.55, z + 0.62 + 0.12 * math.sin(3 * a)), None))
        B += [("ball", (0.5, 0.5, 0.45), (x, y, z + 1.0), None) for x, y in ((-0.2, 0.0), (0.25, 0.15), (0.0, 0.4))]
    elif style == "messy":
        B = [_cap(), ("ball", (1.32, 0.7, 0.9), (0, 0.36, z + 0.2), None)]
        for x, y, rz in [(-0.4, -0.4, 25), (0.0, -0.45, 0), (0.4, -0.4, -25), (-0.3, 0.1, 40), (0.35, 0.15, -40), (0, 0.4, 0)]:
            B.append(("ball", (0.36, 0.36, 0.62), (x, y, z + 0.88), (-15 if y < 0 else 15, 0, rz)))
    L = [] if style_hat_only else locks_for(style)
    if L:  # a clean smooth volume under the locks instead of the old lumpy blob
        B = [("ball", tuple(2 * r * 0.97 for r in ER), EC, None), ("ball", (1.34, 0.72, 1.0), (0, 0.32, HZ + 0.12), None)]
    if not style_hat_only:
        sculpt("Hair", B, m, head)
    if L:
        strands("HairLocks", L, m, head, center=(0, 0.04, HZ + 0.1))

    acc = mat("acc", "#f2f2f2", 0.6)
    if style == "buzz_band":
        torus("Sweatband", 0.66, 0.1, (0, 0, z + 0.42), acc, head, rot=(0, 0, 0))
    if style == "guard_cap":
        cm = mat("acc", "#26324d", 0.6)
        cyl("CapCrown", 0.7, 0.5, (0, 0.02, z + 0.78), cm, head, bevel=0.15)
        box("CapBrim", (1.25, 0.8, 0.08), (0, -0.85, z + 0.58), cm, head, bevel=0.03, rot=(-8, 0, 0))
        box("CapBadge", (0.28, 0.06, 0.24), (0, -0.69, z + 0.8), mat("badge", "#f2c230", 0.3, 0.6), head, bevel=0.02)
    if style == "ball_cap":
        cyl("CapCrown", 0.7, 0.42, (0, 0.04, z + 0.72), acc, head, bevel=0.18)
        box("CapBrim", (1.15, 0.75, 0.08), (0, -0.82, z + 0.56), acc, head, bevel=0.03, rot=(-6, 0, 0))
    if style == "fedora":
        cyl("HatCrown", 0.6, 0.55, (0, 0.02, z + 0.95), acc, head, bevel=0.15, radius2=0.52)
        cyl("HatBrim", 0.98, 0.08, (0, 0.02, z + 0.7), acc, head, bevel=0.03)
        cyl("HatBand", 0.62, 0.14, (0, 0.02, z + 0.78), mat("band", "#2a1d14", 0.6), head, bevel=0.02)


# ----------------------------------------------------------------- accessories
def _hero_star(torso, head):
    gold = mat("star_gold", "#ffd04a", 0.22, 0.9, emit="#ffb52e", emit_strength=0.6)
    rim = mat("star_rim", "#fff1b0", 0.25, 0.6)
    star("Star", 0.98, 0.44, 0.16, (0, -0.6, 3.05), gold, torso)  # too big: wider than the chest is
    star("StarRim", 1.06, 0.5, 0.08, (0, -0.54, 3.05), rim, torso)


def _cape(torso, head):
    """Short cream hero cape, hanging off the shoulders and flaring back."""
    sculpt("Cape", [("box", (2.25, 0.16, 3.2), (0, 0.78, 2.55), (12, 0, 0)), ("box", (2.4, 0.16, 1.0), (0, 0.98, 1.1), (18, 0, 0)),
                    ("ball", (2.3, 1.2, 0.45), (0, 0.15, 4.0), None)],
           mat("cape", "#fff1cc", 0.65), torso, voxel=0.04, smooth=12, decimate=0.5)


def _gold_glove(torso, head):
    """Gold glove on Max's LEFT hand: button + tiny counter screen on the front of the cuff."""
    arm = next(o for o in torso.children if o.name.startswith("LeftArm"))
    gold = mat("glove_gold", "#ffd75a", 0.16, 1.0)
    # flared gauntlet cuff (reads as a glove, not a box) with a dark rim ring
    cyl("GloveCuff", 0.6, 0.5, (1.5, 0, 2.6), gold, arm, segs=40, bevel=0.05, radius2=0.76)
    torus("GloveBand", 0.75, 0.06, (1.5, 0, 2.86), mat("ring_dark", "#8a6a12", 0.4, 0.8), arm)
    box("GloveHand", (1.06, 1.06, 0.5), (1.5, 0, 2.18), gold, arm, bevel=0.2)
    box("GloveScreen", (0.56, 0.06, 0.26), (1.5, -0.66, 2.62), mat("screen", "#101a14", 0.3), arm, bevel=0.02, rot=(-16, 0, 0))
    cyl("GloveButton", 0.13, 0.12, (1.5, -0.55, 2.2), mat("button_gold", "#fff0a0", 0.2, 0.8, emit="#ffcf3a", emit_strength=1.5),
        arm, axis="Y", bevel=0.03)
    box("GloveButtonRing", (0.36, 0.05, 0.36), (1.5, -0.52, 2.2), mat("ring_dark", "#8a6a12", 0.4, 0.8), arm, bevel=0.03)


def _scarf(torso, head):
    sc = mat("scarf", "#2a2d3a", 0.9)
    sculpt("Scarf", [("ball", (1.7, 1.3, 0.55), (0, 0.0, 4.05), None),
                     ("box", (0.45, 0.18, 1.25), (0.52, -0.6, 3.35), (0, -6, 0)),
                     ("box", (0.4, 0.16, 0.85), (0.1, -0.64, 3.6), (0, 8, 0))], sc, torso, voxel=0.04, smooth=4, decimate=0.5)


def _headband(torso, head):
    torus("Headband", 0.72, 0.085, (0, 0.06, HZ + 0.5), mat("headband", "#ffd21f", 0.45), head, rot=(-24, 0, 0))
    sphere("HeadbandBow", 0.15, (0.5, -0.28, HZ + 0.72), mat("headband", "#ffd21f", 0.45), head, scale=(1.5, 0.7, 1))


def _phone(torso, head):
    arm = next(o for o in torso.children if o.name.startswith("RightArm"))
    box("Phone", (0.55, 0.12, 0.9), (-1.5, -0.62, 2.1), mat("phone", "#1f2128", 0.3), arm, bevel=0.06)
    box("PhoneScreen", (0.46, 0.04, 0.78), (-1.5, -0.69, 2.1), mat("phone_screen", "#9fd8ff", 0.2, emit="#7cc8ff", emit_strength=1.2), arm, bevel=0.01)


def _headphones(torso, head):
    """Over-ear headphones resting around the neck (concept: black band, orange ring cups)."""
    band = mat("acc2", "#16171c", 0.45)
    ring = mat("acc", "#f08a1e", 0.4)
    torus("PhonesBand", 0.86, 0.09, (0, 0.12, 4.02), band, torso, rot=(-12, 0, 0), segs=(40, 8))
    for sx in (-1, 1):
        cyl(f"PhonesCup{sx}", 0.36, 0.26, (sx * 0.78, -0.22, 3.98), band, torso, axis="X", segs=24, bevel=0.08, rot=(0, 0, sx * 28))
        torus(f"PhonesRing{sx}", 0.3, 0.05, (sx * 0.93, -0.3, 3.98), ring, torso, rot=(0, 90, sx * 28), segs=(24, 6))


def _zip_collar(torso, head):
    """Stand-up jacket collar around the neck (recoloured with the top)."""
    c = mat("collar", "#202228", 0.8)
    box("CollarBack", (1.5, 0.2, 0.34), (0, 0.42, 4.12), c, torso, bevel=0.08, rot=(-10, 0, 0))
    for sx in (-1, 1):
        box(f"CollarSide{sx}", (0.2, 0.72, 0.32), (sx * 0.74, 0.05, 4.1), c, torso, bevel=0.08, rot=(0, 0, sx * -8))


def _hood_up(torso, head):
    """Ren's rain hood, worn up: a soft shell over the head that leaves the face open, with a thick rim."""
    hood = mat("acc", "#1c2a4a", 0.7)
    sculpt("HoodUp", [("ball", (1.55, 1.5, 1.55), (0, 0.32, HZ + 0.18), None),
                      ("ball", (1.35, 1.1, 0.7), (0, 0.45, HZ - 0.55), None)], hood, head, voxel=0.04, smooth=8, decimate=0.5)
    torus("HoodRim", 0.72, 0.13, (0, -0.42, HZ + 0.12), hood, head, rot=(90, 0, 0), segs=(40, 8))
    sculpt("HoodDrape", [("ball", (2.0, 1.4, 0.55), (0, 0.25, 4.05), None)], hood, torso, voxel=0.04, smooth=6, decimate=0.5)
    for sx in (-1, 1):  # drawstrings
        box(f"HoodString{sx}", (0.07, 0.07, 0.7), (sx * 0.3, -0.56, 3.6), mat("string", "#d8e4f2", 0.6), torso, bevel=0.02)


def _armor(torso, head):
    """Halo: white-and-gold armoured coat top: shoulder pauldrons, chest plate with a sun emblem, gold trim."""
    gold = mat("gold", "#e8b443", 0.28, 0.85)
    white = mat("armorwhite", "#f3efe6", 0.35, 0.1)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        arm = next(o for o in torso.children if o.name.startswith(side + "Arm"))
        box(f"{side}Pauldron", (1.28, 1.24, 0.5), (x * 1.02, 0, 4.0), white, arm, bevel=0.2, rot=(0, x * 6, 0))
        box(f"{side}PauldronTrim", (1.32, 1.28, 0.14), (x * 1.02, 0, 3.74), gold, arm, bevel=0.06)
    box("ChestPlate", (1.6, 0.2, 1.0), (0, -0.52, 3.45), white, torso, bevel=0.12)
    box("ChestTrim", (1.66, 0.22, 0.12), (0, -0.53, 2.93), gold, torso, bevel=0.05)
    cyl("SunEmblem", 0.3, 0.1, (0, -0.64, 3.48), mat("emblem", "#ffe28a", 0.25, 0.6, emit="#ffc93a", emit_strength=2.5),
        torso, axis="Y", segs=32, bevel=0.03)
    torus("SunEmblemRing", 0.42, 0.05, (0, -0.64, 3.48), gold, torso, rot=(90, 0, 0), segs=(36, 6))
    box("Belt", (2.08, 1.08, 0.24), (0, 0, 2.12), gold, torso, bevel=0.08)


def _coat_tails(torso, head):
    """Long coat skirt split per leg (moves with the legs, so it never cuts through them)."""
    white = mat("armorwhite", "#f3efe6", 0.35, 0.1)
    gold = mat("gold", "#e8b443", 0.28, 0.85)
    for side, x in (("Left", 0.5), ("Right", -0.5)):
        leg = next(o for o in torso.children if o.name.startswith(side + "Leg"))
        box(f"{side}CoatTail", (1.14, 1.14, 1.15), (x, 0.02, 1.45), white, leg, bevel=0.1)
        box(f"{side}CoatHem", (1.18, 1.18, 0.12), (x, 0.02, 0.88), gold, leg, bevel=0.04)


def _gold_hand(torso, head):
    """Halo's one glowing gold hand (right): a gauntlet that emits light."""
    arm = next(o for o in torso.children if o.name.startswith("RightArm"))
    g = mat("gauntlet", "#ffd56a", 0.2, 0.7, emit="#ffb52e", emit_strength=4.0)
    box("Gauntlet", (1.08, 1.08, 0.52), (-1.5, 0, 2.18), g, arm, bevel=0.18)
    box("GauntletCuff", (1.14, 1.14, 0.22), (-1.5, 0, 2.52), mat("gold", "#e8b443", 0.28, 0.85), arm, bevel=0.07)


def _lanyard(torso, head):
    """Mom: work lanyard + ID badge (plain card, no text)."""
    strap = mat("acc", "#2f7a8a", 0.6)
    for sx in (-1, 1):
        box(f"Lanyard{sx}", (0.08, 0.06, 0.9), (sx * 0.28, -0.53, 3.55), strap, torso, bevel=0.02, rot=(0, sx * -14, 0))
    box("Badge", (0.42, 0.05, 0.55), (0, -0.56, 3.0), mat("badge_card", "#f4f4f2", 0.4), torso, bevel=0.04)
    box("BadgePhoto", (0.18, 0.02, 0.2), (-0.07, -0.59, 3.08), mat("badge_photo", "#8fb3c9", 0.4), torso, bevel=0.01)


EXTRAS = {"headphones": _headphones, "zip_collar": _zip_collar, "hood_up": _hood_up, "armor": _armor,
          "coat_tails": _coat_tails, "gold_hand": _gold_hand, "lanyard": _lanyard, "cape": _cape, "hero_star": _hero_star, "gold_glove": _gold_glove, "scarf": _scarf, "headband": _headband, "phone": _phone}


# ------------------------------------------------------------------- props
def foam_finger():
    r6.reset()
    red = mat("foam", "#e0262a", 0.85)
    root = empty("foam_finger")
    sculpt("Mitt", [("box", (1.25, 0.7, 1.3), (0, 0, 0.95), None), ("box", (0.48, 0.5, 1.55), (0.25, 0, 2.3), None),
                    ("box", (0.4, 0.45, 0.75), (-0.72, 0, 1.25), (0, 25, 0))], red, root, voxel=0.04, smooth=6, decimate=0.5)
    box("Cuff", (1.05, 0.62, 0.4), (0, 0, 0.2), mat("foamcuff", "#f3e6d0", 0.8), root, bevel=0.12)
    r6.export(os.path.join(OUT, "foam_finger.glb"))


def shadow_bat():
    """RETIRED: assets/shadow_bat.glb is now the in-game mesh (blender/import_game_bat.py). Kept for reference.
    Shadow Bat pet, matching the in-game Blokko Hero HQ pet: charcoal-black chubby body (big head on a
    small round body), tall pointed ears, big pale-yellow eyes, little pink tongue, a gold star on the belly,
    dark scalloped wings. WingL / WingR have their origin at the shoulder so Three.js can flap them
    (prop spec `flap`). Faces -Y (= +Z in Three.js)."""
    r6.reset()
    root = empty("shadow_bat")
    fur = mat("batfur", "#26252d", 0.55)
    wing = mat("batwing", "#1d1c23", 0.6)
    edge = mat("batedge", "#3a3944", 0.5)
    eye = mat("bateye", "#f6df6a", 0.25, emit="#f2d54e", emit_strength=0.5)
    pupil = mat("batshine", "#ffffff", 0.2)
    tongue = mat("battongue", "#f2a0b4", 0.45)
    gold = mat("batstar", "#f2c94c", 0.3, 0.6)
    sculpt("Body", [("box", (0.98, 0.84, 0.8), (0, 0, 0.18), None),
                    ("box", (0.66, 0.58, 0.56), (0, 0.02, -0.4), None)], fur, root, voxel=0.03, smooth=40, decimate=0.5)
    for sx in (-1, 1):
        side = "L" if sx > 0 else "R"
        tri("Ear" + side, 0.44, 0.48, 0.14, (sx * 0.27, 0.02, 0.46), fur, root, rot=(0, 180 + sx * 18, 0))
        sphere("Eye" + side, 0.155, (sx * 0.22, -0.4, 0.14), eye, root, scale=(1, 0.35, 1.05), segs=20)
        sphere("Shine" + side, 0.035, (sx * 0.22 - 0.05, -0.455, 0.2), pupil, root, scale=(1, 0.4, 1), segs=8)
        box("Foot" + side, (0.16, 0.18, 0.12), (sx * 0.17, -0.04, -0.7), fur, root, bevel=0.05)
        w = box("Wing" + side, (0.8, 0.06, 0.42), (sx * 0.72, 0.06, -0.12), wing, root, pivot=(sx * 0.32, 0.06, -0.1), bevel=0.03)
        box("WingBone" + side, (0.86, 0.09, 0.08), (sx * 0.74, 0.05, 0.1), edge, w, bevel=0.03)
        for k, (x, h) in enumerate(((0.5, 0.22), (0.78, 0.28), (1.06, 0.22))):
            tri("WingTip%s%d" % (side, k), 0.3, h, 0.06, (sx * x, 0.06, -0.32), wing, w)
    box("Tongue", (0.12, 0.04, 0.08), (0, -0.425, -0.04), tongue, root, bevel=0.03)
    star("Star", 0.11, 0.05, 0.04, (0, -0.33, -0.4), gold, root, bevel=0.012)
    r6.export(os.path.join(OUT, "shadow_bat.glb"))


def gondola():
    """Ferris-wheel cart. Origin = hanger pivot at the top, so Three.js can tip/swing it."""
    r6.reset()
    root = empty("gondola", (0, 0, 0))
    c = mat("cab", "#39b6a6", 0.45)
    white = mat("paintwhite", "#f4efe6", 0.5)
    steel = mat("steel", "#d9d2c6", 0.35, 0.5)
    dark = mat("seat", "#7a2f3f", 0.7)
    box("Hanger", (0.3, 0.3, 1.6), (0, 0, -0.8), steel, root, bevel=0.08)
    box("Roof", (3.4, 2.8, 0.4), (0, 0, -1.6), white, root, bevel=0.18)
    box("RoofTrim", (3.5, 2.9, 0.14), (0, 0, -1.84), c, root, bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("Post", 0.08, 1.3, (sx * 1.45, sy * 1.15, -2.5), steel, root, segs=10, bevel=0.02)
    box("Floor", (3.0, 2.4, 0.3), (0, 0, -4.4), c, root, bevel=0.1)
    box("Back", (3.0, 0.3, 1.3), (0, 1.05, -3.6), c, root, bevel=0.12)
    for sx in (-1, 1):
        box("Side", (0.3, 2.4, 1.0), (sx * 1.35, 0, -3.75), c, root, bevel=0.1)
    box("Seat", (2.4, 0.8, 0.35), (0, 0.55, -3.95), dark, root, bevel=0.12)
    box("FrontLow", (3.0, 0.25, 0.5), (0, -1.08, -4.05), c, root, bevel=0.08)
    cyl("Bar", 0.11, 3.0, (0, -1.15, -3.2), steel, root, axis="X", segs=14, bevel=0.03)  # Kai hangs from this
    for sx in (-1, 1):
        box("BarArm", (0.14, 0.14, 0.8), (sx * 1.4, -1.15, -3.6), steel, root, bevel=0.03)
    for i in range(8):
        sphere("CabBulb", 0.09, (-1.4 + i * 0.4, -1.42, -1.85), mat("bulb", "#ffd89a", 0.3, emit="#ffc46b", emit_strength=3.5), root, segs=8)
    r6.export(os.path.join(OUT, "gondola.glb"))


def sign_board():
    """Blank fair sign on a post (no text). Origin at the post foot so it can be tipped over."""
    r6.reset()
    root = empty("sign_board")
    wood = mat("wood", "#a0703f", 0.8)
    box("Post", (0.35, 0.35, 4.2), (0, 0, 2.1), wood, root, bevel=0.06)
    box("Board", (3.6, 0.25, 2.0), (0, -0.2, 4.6), mat("board", "#f7ecd2", 0.7), root, bevel=0.08)
    box("Border", (3.9, 0.22, 2.3), (0, -0.12, 4.6), mat("border", "#e94b3c", 0.6), root, bevel=0.08)
    for i, c in enumerate(("#f6b83c", "#39b6a6", "#4f7fe0")):
        sphere(f"Dot{i}", 0.22, (-0.9 + i * 0.9, -0.36, 4.6), mat(f"dot{i}", c, 0.5), root, scale=(1, 0.4, 1), segs=12)
    r6.export(os.path.join(OUT, "sign_board.glb"))


def truck():
    """Plain delivery truck, no logos. Origin at the front bumper, on the ground; drives towards Blender -X."""
    r6.reset()
    root = empty("truck")
    cab = mat("truck_cab", "#2f7fd8", 0.45)
    white = mat("truck_box", "#f4f1ea", 0.6)
    dark = mat("tyre", "#26262c", 0.8)
    glass = mat("glass", "#9fd3ff", 0.1, 0.2)
    chrome = mat("chrome", "#d9dde3", 0.25, 0.9)
    box("Cab", (3.2, 4.2, 3.6), (1.8, 0, 2.6), cab, root, bevel=0.35)
    box("Windshield", (0.12, 3.6, 1.5), (0.22, 0, 3.4), glass, root, bevel=0.05)
    for sy in (-1, 1):
        box(f"SideWin{sy}", (1.4, 0.1, 1.2), (1.6, sy * 2.1, 3.4), glass, root, bevel=0.05)
    box("Cargo", (6.4, 4.4, 5.0), (6.8, 0, 3.4), white, root, bevel=0.25)
    box("Stripe", (6.42, 4.42, 0.5), (6.8, 0, 2.2), cab, root, bevel=0.1)
    box("Bumper", (0.4, 4.4, 0.6), (0.1, 0, 1.0), chrome, root, bevel=0.12)
    for sy in (-1, 1):
        sphere(f"Headlight{sy}", 0.32, (0.12, sy * 1.5, 1.8), mat("headlamp", "#fff7d6", 0.2, emit="#fff1c0", emit_strength=1.5), root, scale=(0.5, 1, 1))
        for x in (1.8, 7.8):
            cyl(f"Wheel{sy}_{x}", 0.85, 0.7, (x, sy * 2.0, 0.85), dark, root, axis="Y", bevel=0.15)
            cyl(f"Hubcap{sy}_{x}", 0.4, 0.74, (x, sy * 2.0, 0.85), chrome, root, axis="Y", bevel=0.05)
    r6.export(os.path.join(OUT, "truck.glb"))


def movie_screen():
    """Outdoor movie screen showing a plain bright sky (no words). Faces the front (+Z in Three.js)."""
    r6.reset()
    root = empty("movie_screen")
    frame = mat("screen_frame", "#3b3a44", 0.5)
    for sx in (-1, 1):
        box(f"Post{sx}", (0.6, 0.6, 13), (sx * 8.6, 0.3, 6.5), frame, root, bevel=0.1)
    box("Frame", (17.6, 0.5, 10.0), (0, 0.25, 8.0), frame, root, bevel=0.15)
    box("Screen", (16.6, 0.2, 9.2), (0, -0.05, 8.0), mat("screen_sky", "#8fd0ff", 0.9, emit="#9cd6ff", emit_strength=1.2), root, bevel=0.02)
    cloud = mat("screen_cloud", "#ffffff", 0.9, emit="#ffffff", emit_strength=1.3)
    for i, (x, z, r) in enumerate([(-4.5, 9.5, 1.3), (-3.2, 9.8, 1.6), (-1.8, 9.4, 1.1), (3.5, 7.2, 1.2), (4.8, 7.5, 1.5), (6.0, 7.1, 1.0)]):
        sphere(f"Cloud{i}", r, (x, -0.2, z), cloud, root, scale=(1.2, 0.05, 0.7), segs=16)
    sphere("Sun", 0.9, (-6.5, -0.2, 11.0), mat("screen_sun", "#fff2a8", 0.9, emit="#fff0a0", emit_strength=1.6), root, scale=(1, 0.05, 1), segs=20)
    r6.export(os.path.join(OUT, "movie_screen.glb"))


def crosswalk():
    """Road strip with a zebra crossing and kerbs (runs along X)."""
    r6.reset()
    root = empty("crosswalk")
    box("Road", (70, 10, 0.08), (0, 0, 0.04), mat("asphalt", "#55575f", 0.9), root, bevel=0)
    for sy in (-1, 1):
        box(f"Kerb{sy}", (70, 0.6, 0.3), (0, sy * 5.3, 0.15), mat("kerb", "#d8d4cc", 0.8), root, bevel=0.05)
        box(f"Line{sy}", (70, 0.18, 0.02), (0, sy * 4.4, 0.09), mat("road_line", "#f2c230", 0.6), root, bevel=0)
    stripe = mat("zebra", "#f6f6f2", 0.7)
    for i in range(7):
        box(f"Zebra{i}", (0.9, 8.0, 0.03), (-6 + i * 2.0, 0, 0.1), stripe, root, bevel=0)
    r6.export(os.path.join(OUT, "crosswalk.glb"))


def hand_props():
    """Small held props: news camera, bingo card, cotton-candy fluff (worn on the head)."""
    r6.reset()
    root = empty("news_cam")
    gray = mat("cam_gray", "#7d828c", 0.5, 0.3)
    box("Body", (0.9, 1.6, 0.9), (0, 0, 0), gray, root, bevel=0.12)
    cyl("Lens", 0.32, 0.6, (0, -1.0, 0.05), mat("cam_dark", "#22232a", 0.4), root, axis="Y", bevel=0.05)
    box("Handle", (0.25, 1.0, 0.25), (0, 0.1, 0.65), gray, root, bevel=0.06)
    r6.export(os.path.join(OUT, "news_cam.glb"))
    r6.reset()
    root = empty("bingo_card")
    box("Card", (1.3, 0.06, 1.6), (0, 0, 0), mat("card", "#fbf8ef", 0.7), root, bevel=0.03)
    for i in range(9):
        sphere(f"Dab{i}", 0.13, (-0.4 + (i % 3) * 0.4, -0.05, -0.45 + (i // 3) * 0.45), mat(f"dab{i % 3}", ("#e94b3c", "#4f7fe0", "#39b6a6")[i % 3], 0.5),
               root, scale=(1, 0.3, 1), segs=10)
    r6.export(os.path.join(OUT, "bingo_card.glb"))
    r6.reset()
    root = empty("fluff")
    pink = mat("candy_floss", "#ffa6d3", 0.95)
    sculpt("Fluff", [("ball", (1.3, 1.2, 0.8), (0, 0, 0.2), None), ("ball", (0.7, 0.7, 0.6), (0.5, -0.2, 0.55), None),
                     ("ball", (0.6, 0.6, 0.5), (-0.45, 0.25, 0.6), None), ("ball", (0.55, 0.55, 0.5), (0.1, -0.6, 0.0), None)], pink, root,
           voxel=0.05, smooth=10, decimate=0.5)
    r6.export(os.path.join(OUT, "fluff.glb"))


# --------------------------------------------------------------------- set
WHEEL_C = (1.0, 22.0, 13.8)  # Ferris wheel hub (Blender coords, behind the actors)
WHEEL_R = 10.5


def fair_set():
    r6.reset()
    root = empty("fair_corner")
    pal = ["#e94b3c", "#f6b83c", "#39b6a6", "#4f7fe0", "#a45fd8", "#f17fb0"]
    pm = [mat(f"pal{i}", c, 0.45) for i, c in enumerate(pal)]
    white = mat("paintwhite", "#f4efe6", 0.5)
    steel = mat("steel", "#ece6dc", 0.35, 0.3)
    bulb = mat("bulb", "#ffd89a", 0.3, emit="#ffc46b", emit_strength=3.5)
    wire = mat("wire", "#2b2622", 0.6)

    # -- Ferris wheel
    cx, cy, cz = WHEEL_C
    wheel = empty("FerrisWheel", WHEEL_C, root)
    for k, dy in enumerate((-1.1, 1.1)):
        torus(f"Rim{k}", WHEEL_R, 0.28, (cx, cy + dy, cz), pm[3], wheel, rot=(90, 0, 0), segs=(96, 10))
        torus(f"RimIn{k}", WHEEL_R * 0.62, 0.18, (cx, cy + dy, cz), pm[1], wheel, rot=(90, 0, 0), segs=(72, 8))
        for i in range(16):
            a = 2 * math.pi * i / 16
            mx, mz = math.cos(a) * WHEEL_R / 2, math.sin(a) * WHEEL_R / 2
            box(f"Spoke{k}_{i}", (WHEEL_R, 0.22, 0.22), (cx + mx, cy + dy, cz + mz), pm[i % 2 * 2],
                wheel, bevel=0.06, rot=(0, -math.degrees(a), 0))
        for i in range(64):  # rim lights
            a = 2 * math.pi * i / 64
            sphere(f"RimBulb{k}_{i}", 0.2, (cx + math.cos(a) * (WHEEL_R + 0.35), cy + dy - 0.3 * (1 if dy < 0 else -1),
                                             cz + math.sin(a) * (WHEEL_R + 0.35)), bulb, wheel, segs=8)
    cyl("Hub", 1.3, 3.2, (cx, cy, cz), pm[1], wheel, axis="Y", bevel=0.25)
    cyl("HubCap", 0.8, 3.6, (cx, cy, cz), pm[0], wheel, axis="Y", bevel=0.2)
    for i in range(12):  # gondolas
        a = 2 * math.pi * i / 12 + 0.13
        gx, gz = cx + math.cos(a) * WHEEL_R, cz + math.sin(a) * WHEEL_R - 1.9
        c = pm[i % len(pm)]
        g = empty(f"Gondola{i}", (gx, cy, gz), wheel)
        box("Cab", (2.8, 2.4, 1.6), (gx, cy, gz - 0.2), c, g, bevel=0.3)
        box("Roof", (3.2, 2.8, 0.45), (gx, cy, gz + 1.25), white, g, bevel=0.2)
        for sx in (-1, 1):
            box("Post", (0.18, 0.18, 0.9), (gx + sx * 1.2, cy, gz + 0.6), steel, g, bevel=0.05)
    for dy in (-2.4, 2.4):  # A-frame legs
        for sx in (-1, 1):
            foot = (cx + sx * 7.5, cy + dy, 0)
            mid = ((foot[0] + cx) / 2, cy + dy, cz / 2)
            length = math.dist((foot[0], foot[2]), (cx, cz))
            ang = math.degrees(math.atan2(cx - foot[0], cz))
            box("Leg", (0.9, 0.9, length), mid, pm[4], wheel, bevel=0.2, rot=(0, ang, 0))
        box("Brace", (15.5, 0.5, 0.5), (cx, cy + dy, 5.5), pm[1], wheel, bevel=0.12)
    box("Platform", (12, 9, 1.4), (cx, cy - 1, 0.7), pm[4], root, bevel=0.25)
    box("PlatformTop", (12.3, 9.3, 0.25), (cx, cy - 1, 1.45), white, root, bevel=0.1)
    for i in range(3):
        box(f"Step{i}", (4, 1.2, 0.47 * (i + 1)), (cx, cy - 6.0 - 1.2 * (2 - i) + 0.6, 0.235 * (i + 1)), pm[1], root, bevel=0.1)
    for sx in (-1, 1):
        for i in range(6):
            x, y = cx + sx * 6, cy - 5 + i * 1.6
            cyl("Rail", 0.1, 1.6, (x, y, 2.3), white, root, segs=10, bevel=0.03)
            sphere("RailBulb", 0.18, (x, y, 3.2), bulb, root, segs=8)

    # -- stalls around the plaza (no lettering anywhere)
    cotton_candy_stand(root, -6.0, 8.0, white, pm)
    stall(root, "Popcorn", 11.0, 9.0, mat("pop_red", "#e94b3c", 0.5), white, "popcorn")
    stall(root, "Lemonade", -15.5, 2.5, mat("lem_yel", "#f6c83c", 0.5), white, "lemons", rot=70)
    stall(root, "RingToss", 16.5, 1.0, mat("toss_blue", "#4f7fe0", 0.5), white, "prizes", rot=-70)
    stall(root, "Candy", -12.0, 16.0, mat("candy_pur", "#a45fd8", 0.5), white, "candy", rot=20)
    bingo_tent(root, 19.0, 17.0, mat("bingo_purple", "#7b4fc9", 0.5), white)

    # -- string lights + bunting between poles
    poles = [(-13, 3), (-4, 15), (9, 4), (14, 15), (-2, -3), (6, -4), (-10, -6), (13, -7)]
    for i, (x, y) in enumerate(poles):
        cyl(f"LightPole{i}", 0.22, 9, (x, y, 4.5), mat("pole", "#3b3a44", 0.5), root, segs=12, bevel=0.05)
        sphere(f"PoleTop{i}", 0.35, (x, y, 9.1), pm[1], root, segs=10)
    spans = [(0, 1), (1, 3), (2, 3), (0, 4), (4, 5), (5, 2), (4, 1), (5, 3), (6, 4), (6, 0), (7, 5), (7, 2)]
    for si, (a, b) in enumerate(spans):
        (x0, y0), (x1, y1) = poles[a], poles[b]
        n = int(math.dist((x0, y0), (x1, y1)) / 1.1)
        prev = None
        bunting = si % 2 == 1
        for k in range(n + 1):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            z = (8.8 if not bunting else 8.2) - 1.6 * 4 * t * (1 - t)
            dx, dy = x1 - x0, y1 - y0
            yaw = math.degrees(math.atan2(dy, dx))
            if prev:
                mx, my, mz = [(p + q) / 2 for p, q in zip(prev, (x, y, z))]
                seg = math.dist(prev, (x, y, z))
                pitch = math.degrees(math.atan2(z - prev[2], math.hypot(x - prev[0], y - prev[1])))
                box("Wire", (seg, 0.05, 0.05), (mx, my, mz), wire, root, bevel=0, rot=(0, -pitch, yaw))
            if 0 < k < n:
                if bunting:
                    tri(f"Flag{si}_{k}", 0.75, 0.95, 0.04, (x, y, z - 0.03), pm[(k + si) % len(pm)], root, rot=(0, 0, yaw))
                else:
                    sphere(f"Bulb{si}_{k}", 0.17, (x, y, z - 0.25), bulb, root, segs=8)
            prev = (x, y, z)

    # -- balloons: bunches + an arch over the plaza entrance (left)
    for bi, (bx0, by0, bz0, n) in enumerate([(-9.2, 8, 8.0, 7), (8.5, 10, 7.5, 6), (-3.5, -6.5, 6.5, 5), (14.5, 3.5, 7.0, 6)]):
        for i in range(n):
            a = i * 2.4
            bx, by, bz = bx0 + math.cos(a) * 0.75, by0 + math.sin(a) * 0.55, bz0 + (i % 3) * 0.6
            sphere(f"Balloon{bi}_{i}", 0.55, (bx, by, bz), pm[(i + bi) % len(pm)], root, scale=(1, 1, 1.2), segs=16)
            box(f"BalloonString{bi}_{i}", (0.03, 0.03, bz - 3.0), ((bx + bx0 + 0.5) / 2, (by + by0) / 2, (bz + 3.0) / 2), wire, root, bevel=0)
    for i in range(26):  # arch
        a = math.pi * i / 25
        x, z = -20 + math.cos(a) * 5.5, math.sin(a) * 7.5
        sphere(f"Arch{i}", 0.62, (x, -2 + (i % 2) * 0.3, z + 0.4), pm[i % len(pm)], root, scale=(1, 1, 1.15), segs=14)

    # -- street furniture
    for i, (x, y, r) in enumerate([(-8, -1, 0), (5, 13, 90), (-17, 9, 30), (10, -2, -20)]):
        bench(root, x, y, r, i)
    for i, (x, y) in enumerate([(-11, 1), (4, -9), (12, 12), (-18, 12)]):
        cyl("Bin", 0.5, 1.4, (x, y, 0.7), pm[2], root, segs=16, bevel=0.06)
        cyl("BinLid", 0.56, 0.16, (x, y, 1.45), white, root, segs=16, bevel=0.04)
    flower = [mat("flower_p", "#ff8fb8", 0.6), mat("flower_y", "#ffd45a", 0.6), mat("flower_w", "#ffffff", 0.6)]
    leaf = mat("leaf", "#5fae4b", 0.7)
    leaf2 = mat("leaf2", "#4a9440", 0.7)
    for i, (x, y) in enumerate([(-6, -10), (7, -11), (-14, -3), (15, -4)]):
        box("Planter", (3, 1.4, 1.0), (x, y, 0.5), mat("planter", "#b3684a", 0.8), root, bevel=0.12)
        box("Soil", (2.7, 1.1, 0.2), (x, y, 1.0), leaf2, root, bevel=0.05)
        for k in range(7):
            sphere("Flower", 0.22, (x - 1.1 + k * 0.37, y + (k % 2) * 0.3 - 0.15, 1.25), flower[(i + k) % 3], root, segs=8)
    for i, (x, y) in enumerate([(-22, 6), (22, 7), (-21, 20)]):
        box("Hay", (2.2, 1.4, 1.2), (x, y, 0.6), mat("hay", "#e5bf5c", 0.9), root, bevel=0.15)

    # -- background: fence, puffy trees, hills, little town and stadium edge
    for i in range(14):
        box("FencePost", (0.4, 0.4, 2.2), (-28 + i * 4.3, 34, 1.1), white, root, bevel=0.08)
    box("FenceRail", (60, 0.25, 0.3), (2, 34, 1.7), white, root, bevel=0.06)
    box("FenceRail2", (60, 0.25, 0.3), (2, 34, 0.8), white, root, bevel=0.06)
    trunk = mat("trunk", "#7a5234", 0.8)
    for i, (x, y, h) in enumerate([(-30, 40, 7), (-14, 44, 8), (20, 42, 7.5), (32, 36, 6.5), (-36, 26, 6), (36, 24, 7),
                                   (-24, 46, 6), (8, 48, 8), (28, 50, 7), (-40, 40, 8), (42, 40, 7)]):
        box("Trunk", (0.9, 0.9, h * 0.6), (x, y, h * 0.3), trunk, root, bevel=0.15)
        for k, (ox, oy, oz, rr) in enumerate([(0, 0, 0.75, 0.42), (-0.25, 0.1, 0.95, 0.32), (0.28, -0.05, 0.98, 0.3), (0, 0.1, 1.15, 0.28)]):
            sphere("Crown", h * rr, (x + ox * h, y + oy * h, h * oz), leaf if (i + k) % 2 else leaf2, root, segs=14)
    hill = mat("hill", "#7cc25e", 0.9)
    for i, (x, y, r, s) in enumerate([(-60, 90, 40, 0.35), (10, 110, 55, 0.3), (75, 95, 45, 0.33)]):
        sphere("Hill", r, (x, y, -r * s * 0.2), hill, root, scale=(1.4, 1, s), segs=24)
    for i, (x, y, w, h, c) in enumerate([(-48, 62, 9, 14, "#e9d7b5"), (-36, 66, 7, 9, "#9fc3e8"), (40, 64, 10, 12, "#f0b49a"),
                                         (52, 70, 8, 18, "#c9d6c0"), (-58, 70, 8, 11, "#f2d27a")]):
        bm = mat(f"bld{i}", c, 0.8)
        box("Building", (w, 6, h), (x, y, h / 2), bm, root, bevel=0.2)
        win = mat("window", "#8fc4e8", 0.2, 0.3)
        for r in range(int(h // 3)):
            for k in range(int(w // 2.5)):
                box("Win", (1.1, 0.1, 1.3), (x - w / 2 + 1.6 + k * 2.5, y - 3.02, 2.2 + r * 3), win, root, bevel=0.03)
    stadium = mat("stadium", "#dfe3ea", 0.6)
    for i in range(9):
        a = math.radians(70 + i * 5)
        box("Stand", (12, 4, 9 + (i % 2) * 2), (math.cos(a) * 90 - 20, math.sin(a) * 90 + 40, 5), stadium, root, bevel=0.3,
            rot=(0, 0, math.degrees(a) + 90))

    r6.export(os.path.join(OUT, "fair_corner.glb"))


def cotton_candy_stand(root, sx, sy, white, pm):
    stand = empty("CottonCandyStand", (sx, sy, 0), root)
    pink = mat("candypink", "#f59cc3", 0.6)
    blue = mat("candyblue", "#8fd3f4", 0.6)
    box("Counter", (5.5, 2.6, 2.8), (sx, sy, 1.4), white, stand, bevel=0.2)
    for i in range(5):
        box(f"CounterStripe{i}", (0.6, 2.64, 2.4), (sx - 2.2 + i * 1.1, sy, 1.4), pink, stand, bevel=0.06)
    box("CounterTop", (5.9, 3.0, 0.3), (sx, sy, 2.95), pm[1], stand, bevel=0.1)
    for px in (-2.6, 2.6):
        for py in (-1.2, 1.2):
            cyl("Pole", 0.13, 3.2, (sx + px, sy + py, 4.6), white, stand, segs=12, bevel=0.03)
    for i in range(8):
        box(f"Awning{i}", (0.78, 3.8, 0.25), (sx - 2.75 + i * 0.78 + 0.39, sy - 0.2, 6.35), pink if i % 2 else white,
            stand, bevel=0.06, rot=(-12, 0, 0))
    for i in range(8):
        box(f"Scallop{i}", (0.7, 0.2, 0.5), (sx - 2.75 + i * 0.78 + 0.39, sy - 2.15, 5.85), white if i % 2 else pink, stand, bevel=0.08)
    cone = mat("cone", "#f3ead8", 0.7)
    for i, (dx, c) in enumerate([(-1.8, pink), (-0.6, blue), (0.6, pink), (1.8, blue)]):
        cyl(f"Stick{i}", 0.12, 0.9, (sx + dx, sy - 0.6, 3.5), cone, stand, segs=10, radius2=0.04, bevel=0.0)
        sphere(f"Candy{i}", 0.6, (sx + dx, sy - 0.6, 4.3), c, stand, scale=(1, 1, 1.15), segs=18)
    cyl("Machine", 1.0, 0.8, (sx + 2.3, sy + 0.4, 3.5), mat("steel2", "#c9ced6", 0.3, 0.7), stand, bevel=0.1)
    sphere("CandyCloud", 1.0, (sx + 2.3, sy + 0.4, 4.1), pink, stand, scale=(1, 1, 0.6), segs=18)


def stall(root, name, x, y, color, white, goods, rot=0):
    """Generic food/game stall: striped counter, scalloped awning, goods on top. Built at origin, then placed."""
    st = empty(name, (x, y, 0), root)
    parts = []
    parts.append(box("Counter", (5.0, 2.4, 2.6), (x, y, 1.3), white, st, bevel=0.18))
    for i in range(4):
        box("Stripe", (0.6, 2.44, 2.2), (x - 1.8 + i * 1.2, y, 1.3), color, st, bevel=0.06)
    box("Top", (5.4, 2.8, 0.28), (x, y, 2.75), color, st, bevel=0.1)
    for px in (-2.4, 2.4):
        cyl("Pole", 0.12, 3.4, (x + px, y + 1.0, 4.4), white, st, segs=12, bevel=0.03)
        cyl("Pole", 0.12, 3.4, (x + px, y - 1.0, 4.4), white, st, segs=12, bevel=0.03)
    for i in range(7):
        box("Awning", (0.8, 3.4, 0.22), (x - 2.4 + i * 0.8, y - 0.3, 6.2), color if i % 2 else white, st, bevel=0.06, rot=(-14, 0, 0))
        sphere("Scallop", 0.36, (x - 2.4 + i * 0.8, y - 2.05, 5.75), white if i % 2 else color, st, scale=(1, 0.4, 0.8), segs=10)
    if goods == "popcorn":
        for i in range(4):
            gx = x - 1.6 + i * 1.05
            cyl("Bucket", 0.36, 0.8, (gx, y - 0.6, 3.3), mat("bucket", "#e94b3c", 0.5), st, segs=16, radius2=0.46, bevel=0.04)
            for k in range(5):
                sphere("Pop", 0.16, (gx + math.cos(k * 1.3) * 0.22, y - 0.6 + math.sin(k * 1.3) * 0.22, 3.8 + (k % 2) * 0.12),
                       mat("pop", "#fff3c8", 0.8), st, segs=8)
    elif goods == "lemons":
        cyl("Jug", 0.6, 1.2, (x - 1.2, y - 0.4, 3.5), mat("glass", "#ffe680", 0.15, emit="#ffd23a", emit_strength=0.3), st, segs=20, bevel=0.1)
        for i in range(6):
            sphere("Lemon", 0.26, (x + 0.3 + (i % 3) * 0.5, y - 0.5 + (i // 3) * 0.4, 3.05), mat("lemon", "#ffd93a", 0.6), st, scale=(1.2, 1, 1), segs=10)
    elif goods == "prizes":
        pal = ["#f17fb0", "#39b6a6", "#f6b83c", "#a45fd8"]
        for i in range(4):
            px = x - 1.8 + i * 1.2
            m = mat(f"plush{i}", pal[i], 0.9)
            box("PlushBody", (0.7, 0.6, 0.7), (px, y + 0.5, 3.3), m, st, bevel=0.25)
            box("PlushHead", (0.6, 0.55, 0.55), (px, y + 0.5, 3.95), m, st, bevel=0.22)
        for i in range(6):
            cyl("Bottle", 0.16, 0.6, (x - 1.5 + i * 0.6, y - 0.7, 3.2), mat("bottle", "#7fd3a0", 0.2), st, segs=12, bevel=0.03)
    elif goods == "candy":
        pal = ["#ff6fa8", "#7ad3ff", "#ffe35a", "#9dff8a"]
        for i in range(5):
            cyl("Stick", 0.05, 1.0, (x - 1.8 + i * 0.9, y - 0.5, 3.3), white, st, segs=8, bevel=0)
            cyl("Lolly", 0.42, 0.14, (x - 1.8 + i * 0.9, y - 0.5, 4.0), mat(f"lolly{i % 4}", pal[i % 4], 0.4), st, axis="Y", segs=24, bevel=0.04)
    st.rotation_euler = (0, 0, math.radians(rot))


def bingo_tent(root, x, y, color, white):
    t = empty("BingoTent", (x, y, 0), root)
    for i in range(8):
        box("Wall", (1.0, 6.6, 3.6), (x - 3.5 + i * 1.0, y + 0.3, 1.8), color if i % 2 else white, t, bevel=0.04)
    cyl("Roof", 6.0, 3.6, (x, y, 5.4), color, t, segs=10, radius2=0.3, bevel=0.12)
    for i in range(10):
        a = 2 * math.pi * i / 10
        sphere("RoofScallop", 0.5, (x + math.cos(a) * 5.7, y + math.sin(a) * 5.7, 3.7), white, t, scale=(1, 1, 0.6), segs=10)
    cyl("Flagpole", 0.08, 2.0, (x, y, 8.0), white, t, segs=8, bevel=0)
    tri("Flag", 1.0, 0.8, 0.04, (x + 0.5, y, 9.0), mat("flag_y", "#f6b83c", 0.5), t, rot=(0, 90, 0))


def bench(root, x, y, r, i):
    b = empty(f"Bench{i}", (x, y, 0), root)
    wood = mat("benchwood", "#b97a45", 0.8)
    iron = mat("iron", "#2f3340", 0.5, 0.4)
    for k in range(3):
        box("Slat", (3.6, 0.38, 0.14), (x, y - 0.4 + k * 0.42, 1.2), wood, b, bevel=0.04)
    for k in range(2):
        box("BackSlat", (3.6, 0.12, 0.36), (x, y + 0.55, 1.65 + k * 0.45), wood, b, bevel=0.04)
    for sx in (-1.5, 1.5):
        box("BenchLeg", (0.18, 1.2, 1.2), (x + sx, y, 0.6), iron, b, bevel=0.04)
    b.rotation_euler = (0, 0, math.radians(r))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for cid, spec in CHARACTERS.items():
        if not only or cid in only:
            character(cid, spec)
    for name, fn in (("foam_finger", foam_finger), ("gondola", gondola), ("sign_board", sign_board), ("truck", truck),
                     ("movie_screen", movie_screen), ("crosswalk", crosswalk), ("hand_props", hand_props), ("fair_corner", fair_set)):
        if not only or name in only:
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
