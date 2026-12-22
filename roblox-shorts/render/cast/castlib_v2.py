"""Blokko cast v2: cooler, layered looks (top Roblox story-channel style) on the SAME R6 rig and node names.

Imports castlib (v1) and only ADDS to it: new hair styles (big bold anime spikes, wolf cut, emo bangs, space buns...),
new garments (puffer vest, long coat, tunic, armour plates, robe, striped undersleeves, wallet chain, strap...) and new
accessories (goggles, bandana / blindfold, hair clips, round glasses, crown, sunglasses, crossbody bag, satchel,
glowing sword, wings...). Nothing in castlib / build_assets / r6 is edited, so every v1 asset builds byte-identically.

Specs: cast/v2/<id>.json  ->  assets/cast/v2/<id>.glb  (build: cast/v2/build_v2.py)
Outfit kits (medieval / winter / school / adventure) live in cast/v2/kits.json and are merged into a spec with "kits".
Coordinates: Blender, Z up, the character faces -Y, +X is the character's LEFT. 1 unit = 1 stud. Head centre z = HZ.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import castlib  # noqa: E402
from castlib import M, fixed, shade, HZ, A, lk, core  # noqa: E402
from r6 import box, cyl, empty, mat, sculpt, sphere, star, strands, torus, tri  # noqa: E402
import hair_clump  # noqa: E402  (blender/hair_clump.py: v3 clump hair)

EC, ER = core.EC, core.ER


# ------------------------------------------------------------------ hair: bold chunky spikes
def _vec(a, b, k=1.0):
    return tuple(a[i] + b[i] * k for i in range(3))


def _norm(v):
    L = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / L for c in v)


def _root(az, z):
    """Point on the hair volume at azimuth az (0 = front, +90 = character's left) and height z, plus its normal."""
    x, y, zz, _ = A(az, z, 0.0)
    p = core._snap(x, y, zz, 0.0)
    if p[2] >= EC[2]:
        n = _norm(tuple((p[i] - EC[i]) / ER[i] ** 2 for i in range(3)))
    else:
        n = _norm((p[0], p[1], 0.0))
    return p, n


def spike(az, z, L, up=0.6, out=1.0, back=0.0, side=0.0, w=0.62, t=0.36, curl=0.0, bury=0.12, n=12, tip=0.03):
    """One chunky flattened spike (a lock with a sharp tip). Direction = out * normal + up * Z + back * (+Y) + side * (+X);
    curl bends the tip towards -Z (down, like an anime fringe flick) or +Z when negative."""
    p, nrm = _root(az, z)
    d = _norm((nrm[0] * out + side, nrm[1] * out + back, nrm[2] * out + up))
    p0 = _vec(p, nrm, -bury)
    p1 = _vec(p, d, L * 0.34)
    p2 = _vec(p, d, L * 0.68)
    p2 = (p2[0], p2[1], p2[2] - curl * L * 0.15)
    p3 = _vec(p, d, L)
    p3 = (p3[0], p3[1], p3[2] - curl * L * 0.45)
    return dict(pts=[p0, p, p1, p2, p3], w=w, t=t, n=n, tip=tip)


def _cap(scale=1.0, back=True, low=0.0):
    """Smooth hair volume hugging the skull (the base under the spikes)."""
    B = [("ball", (1.46 * scale, 1.56 * scale, 1.04 * scale), (0, 0.1, HZ + 0.44), None)]
    if back:
        B.append(("ball", (1.38, 0.8, 1.06 + low), (0, 0.36, HZ + 0.12 - low / 2), None))
    return B


def hair_v2(style, o):
    """Return (locks, sculpt base) for a v2 style; (None, None) if unknown."""
    S, B = [], _cap()
    k = o.get("size", 1.0)
    if style == "anime_spiky":  # Blokko: big bold spikes, fringe flicks framing the face, crown fanning up and back
        hooded = o.get("hooded", False)
        capped = o.get("capped", False)
        if hooded:  # just the fringe peeking out of the hood, falling forward over the brow
            for i, az in enumerate((-34, -10, 14, 38)):
                S.append(spike(az, HZ + 0.6, 0.5, up=-0.5, out=1.0, side=0.15 * math.copysign(1, az), w=0.62, t=0.3, curl=0.4))
            return S, B
        for i, az in enumerate((-46, -16, 16, 46)):  # fringe: chunky flicks from the hairline, out then down over the brow corners
            S.append(spike(az, HZ + 0.7, 0.72 * k, up=0.35, out=1.0, side=0.18 * math.copysign(1, az), w=0.8, t=0.42, curl=1.3))
        for az in (-90, 90):  # side bangs down beside the face
            S.append(spike(az, HZ + 0.62, 0.78 * k, up=-1.6, out=0.55, w=0.6, t=0.32, curl=0.0))
        if not hooded:
            if not capped:
                for i, az in enumerate((-36, 0, 36)):  # top spikes standing up and a little forward
                    S.append(spike(az, HZ + 0.92, 1.0 * k, up=1.3, out=0.5, back=0.2, w=1.0, t=0.58))
                for az in (-80, 80, -125, 125, 180):  # crown fanning up/back
                    S.append(spike(az, HZ + 0.86, 1.05 * k, up=0.85, out=0.95, back=0.25, w=1.0, t=0.56))
            for az in (-110, 110, -150, 150, 180):  # sides + nape: out and down
                S.append(spike(az, HZ + 0.42, 0.7 * k, up=-0.7, out=1.0, back=0.2, w=0.78, t=0.42))
    elif style == "wild_spiky":  # Zack: huge wild spikes everywhere (super-hero anime energy)
        for i, az in enumerate((-50, -25, 0, 25, 50)):
            S.append(spike(az, HZ + 0.66, 0.62 * k, up=0.3, out=1.0, side=0.15 * math.copysign(1, az) * (az != 0), w=0.58, t=0.32, curl=0.7))
        for i, az in enumerate(range(-160, 181, 40)):
            S.append(spike(az, HZ + 0.92, 1.2 * k, up=1.25, out=0.75, back=0.15, w=0.8, t=0.46))
        for az in range(-150, 151, 50):
            S.append(spike(az + 180, HZ + 0.55, 0.85 * k, up=0.25, out=1.0, w=0.66, t=0.36))
        for az in (-80, 80):
            S.append(spike(az, HZ + 0.6, 0.8 * k, up=0.1, out=1.0, back=0.2, w=0.62, t=0.34))
    elif style == "gravity_up":  # Milo: white hair swept straight up and out (held up by the eye band)
        for az in range(0, 360, 30):
            S.append(spike(az, HZ + 0.72, 1.0 * k, up=1.7, out=0.6, w=0.66, t=0.36))
        for az in range(15, 360, 45):
            S.append(spike(az, HZ + 0.98, 1.05 * k, up=2.2, out=0.35, w=0.6, t=0.34))
        for az in (-100, 100, 140, -140, 180):
            S.append(spike(az, HZ + 0.4, 0.5, up=0.4, out=1.0, back=0.1, w=0.5, t=0.28))
    elif style == "emo_bangs":  # Theo: long side-swept bangs over his right eye, choppy layered back, crown spikes
        sg = o.get("over", -1)  # -1: over the character's right eye (-X)
        for i, (dx, end_z, w) in enumerate(((0.32, HZ + 0.36, 0.62), (0.12, HZ + 0.12, 0.66), (-0.08, HZ - 0.02, 0.62), (-0.26, HZ + 0.06, 0.52))):
            S.append(dict(pts=[(-sg * 0.35 + dx * 0.3, -0.05, HZ + 1.0), (-sg * 0.1 + dx * 0.6, -0.62, HZ + 0.86),
                               (sg * (0.05 - dx) * 1.0, -0.76, HZ + 0.55), (sg * (0.3 - dx * 0.6), -0.74, end_z + 0.12), (sg * (0.42 - dx * 0.5), -0.68, end_z)],
                          w=w, t=0.26, n=16, tip=0.05))
        for az in range(70, 300, 26):
            S.append(spike(az, HZ + 0.55, 0.75 * k, up=-0.9, out=0.8, back=0.1, w=0.6, t=0.3, curl=-0.2))
        for az in (150, 180, 210, 120, 240):
            S.append(spike(az, HZ + 0.92, 0.6 * k, up=0.9, out=0.9, back=0.3, w=0.66, t=0.36))
    elif style == "wolf_cut":  # Nova: shaggy layered wolf cut, curtain fringe, longer flicky layers at the nape
        for i, az in enumerate((-40, -14, 14, 40)):
            S.append(spike(az, HZ + 0.6, 0.55, up=-0.9, out=0.7, side=0.35 * math.copysign(1, az), w=0.52, t=0.26, curl=-0.3))
        for az in range(60, 301, 24):
            S.append(spike(az, HZ + 0.5, 1.0 * k, up=-1.3, out=0.6, back=0.1, w=0.6, t=0.3, curl=-0.6))
        for az in range(90, 271, 45):
            S.append(spike(az, HZ + 0.35, 0.55, up=-0.2, out=1.0, w=0.56, t=0.3))
    elif style == "space_buns":  # Mia: two buns up top + face-framing tendrils
        for sx in (-1, 1):
            c = (sx * 0.46, 0.18, HZ + 1.04)
            B.append(("ball", (0.66, 0.66, 0.62), c, None))
            B.append(("ball", (0.4, 0.4, 0.3), (c[0], c[1], c[2] - 0.28), None))
        for az in (-62, 62):
            S.append(spike(az, HZ + 0.62, 0.95, up=-1.2, out=0.4, w=0.36, t=0.2, curl=-0.4))
        for i, az in enumerate((-30, -10, 12, 32)):
            S.append(spike(az, HZ + 0.72, 0.42, up=-0.3, out=1.0, side=0.3 * math.copysign(1, az), w=0.46, t=0.22, curl=0.6))
    elif style == "slick_spikes":  # Rex: everything swept back into sharp spikes, one lock falling over the brow
        for i, az in enumerate((-50, -25, 0, 25, 50)):
            S.append(spike(az, HZ + 0.75, 1.05 * k, up=0.7, out=0.3, back=1.2, w=0.66, t=0.36))
        for az in (-90, 90, -130, 130, 180, -160, 160):
            S.append(spike(az, HZ + 0.7, 0.95 * k, up=0.35, out=0.7, back=1.0, w=0.62, t=0.34))
        S.append(spike(28, HZ + 0.78, 0.7, up=-0.9, out=0.8, side=0.25, w=0.34, t=0.2, curl=0.3))  # the loose lock
    elif style == "cap_fringe":  # Kai under a backwards cap: spikes poking out at the front and sides only
        for i, az in enumerate((-40, -14, 14, 40)):
            S.append(spike(az, HZ + 0.6, 0.5 * k, up=-0.3, out=1.0, side=0.12 * math.copysign(1, az), w=0.6, t=0.3, curl=0.6))
        for az in (-80, 80, -115, 115, -150, 150):
            S.append(spike(az, HZ + 0.5, 0.6 * k, up=-0.9, out=0.8, back=0.1, w=0.6, t=0.32))
    elif style == "neat_cowlick":  # Tim: neat side part + one cowlick spike sticking up
        for i, az in enumerate((-60, -36, -12, 12, 36, 60)):
            S.append(dict(pts=[_root(-50, HZ + 0.96)[0], A(az, HZ + 0.88, 0.12)[:3], A(az + 22, HZ + 0.66, 0.12)[:3], A(az + 30, HZ + 0.58, 0.08)[:3]],
                          w=0.5, t=0.22, n=12, tip=0.12))
        for az in range(80, 290, 30):
            S.append(spike(az, HZ + 0.6, 0.45, up=-1.0, out=0.5, w=0.5, t=0.24))
        S.append(spike(160, HZ + 0.98, 0.6, up=1.4, out=0.2, back=0.6, w=0.36, t=0.22, curl=-0.4))
    elif style == "curly_top":  # Leo: big curly top (round curl balls), short sides
        B = [("ball", (1.42, 1.5, 0.95), (0, 0.1, HZ + 0.58), None), ("ball", (1.34, 0.72, 0.9), (0, 0.38, HZ + 0.18), None)]
        for r, z, nn in ((0.64, HZ + 0.62, 13), (0.5, HZ + 0.92, 10), (0.26, HZ + 1.1, 5)):
            for i in range(nn):
                a = 2 * math.pi * (i + 0.5 * (z > HZ + 0.8)) / nn
                B.append(("ball", (0.52 * k, 0.52 * k, 0.5 * k), (math.sin(a) * r * 1.08, 0.1 - math.cos(a) * r * 1.08, z + 0.06), None))
        return S, B
    else:
        return None, None
    return S, B


def hair(spec, P):
    h = spec.get("hair", {})
    style = h.get("style", "short")
    color = spec.get("wear", {}).get("hair", "#4a2c1d")
    head = P["head"]
    m = mat("hair", color, 0.5)
    if style in hair_clump.STYLES or style in hair_clump.ALIASES:  # v3 clump hair (Roblox catalog look)
        o = dict(h)
        if "hat" not in o:
            o["hat"], o["hat_z"], o["hat_vol"] = hair_clump.hat_of(spec)
        if any(g["type"] == "hood_up" for g in spec.get("garments", [])):
            o["hooded"] = True
        hair_clump.build(style, o, m, head)
        if h.get("streak"):  # one dyed lock in a fixed colour (two-tone look)
            sc = hair_clump.Clumps(seed=7)
            hair_clump.bang(sc, h.get("streak_az", -30) * 0.5, 0.24, h.get("streak_az", -30), 4.9, w=0.36, th=0.2, flow=False)
            sc.locks = sc.locks[-1:]
            sc.build(fixed("streak", h["streak"], 0.45), head, name="HairStreak", shell=False)
        return
    L, B = hair_v2(style, h)
    if L is None and B is None:
        return castlib.hair(spec, P)
    sculpt("Hair", B, m, head, voxel=0.035, smooth=10)
    if L:
        strands("HairLocks", L, m, head, sides=8, center=(0, 0.1, HZ + 0.2))
    if h.get("streak"):  # one dyed chunky lock in a fixed colour (two-tone look)
        az = h.get("streak_az", -30)
        strands("HairStreak", [spike(az, HZ + 0.72, 0.66, up=h.get("streak_up", 0.15), out=1.0, w=0.5, t=0.34, curl=h.get("streak_curl", 0.9))],
                fixed("streak", h["streak"], 0.45), head, sides=8, center=(0, 0.1, HZ + 0.2))


# ------------------------------------------------------------------ garments
def g_vest(P, a):
    """Open vest (sleeveless) over the top: two front panels, back panel, shoulder yokes, armhole rims. puffy=True quilts it."""
    c = M(a, "vest", a["color"], 0.55 if a.get("puffy") else 0.8)
    t = P["torso"]
    gap = a.get("gap", 0.5)
    w = 1.0 - gap / 2
    bev = 0.12 if a.get("puffy") else 0.04
    th = 0.22 if a.get("puffy") else 0.1
    for sx in (-1, 1):
        x = sx * (gap / 2 + w / 2)
        if a.get("puffy"):
            for i, z in enumerate((2.3, 2.76, 3.22, 3.68)):
                box(f"VestFront{sx}_{i}", (w + 0.04, th, 0.5), (x, -0.56, z), c, t, bevel=bev)
        else:
            box(f"VestFront{sx}", (w, th, 1.98), (x, -0.55, 3.0), c, t, bevel=bev)
        box(f"VestYoke{sx}", (0.62, 1.12, 0.16), (sx * 0.72, 0, 4.0), c, t, bevel=0.06)
        box(f"VestSide{sx}", (0.12, 1.1, 1.5), (sx * 1.02, 0, 2.8), c, t, bevel=0.05)
    if a.get("puffy"):
        for i, z in enumerate((2.3, 2.76, 3.22, 3.68)):
            box(f"VestBack{i}", (2.1, th, 0.5), (0, 0.56, z), c, t, bevel=bev)
    else:
        box("VestBack", (2.06, th, 1.98), (0, 0.55, 3.0), c, t, bevel=bev)
    if a.get("trim"):
        tm = fixed("vesttrim", a["trim"], 0.6)
        for sx in (-1, 1):
            box(f"VestTrim{sx}", (0.07, 0.04, 1.96), (sx * (gap / 2 + 0.04), -0.56 - th / 2, 3.0), tm, t, bevel=0.0)
    if a.get("collar"):
        cm = M(a, "vestcollar", a["collar"], 0.7)
        box("VestCollarBack", (1.5, 0.24, 0.36), (0, 0.44, 4.14), cm, t, bevel=0.1, rot=(-12, 0, 0))
        for sx in (-1, 1):
            box(f"VestCollarSide{sx}", (0.24, 0.7, 0.34), (sx * 0.74, 0.04, 4.12), cm, t, bevel=0.1)


def g_jacket(P, a):
    """Open jacket with real sleeves: front panels, back, sleeve shells over the arms (with optional stripes down the
    outer sleeve and rolled cuffs), stand collar. long=L adds coat tails split per leg."""
    c = M(a, "jacket", a["color"], a.get("rough", 0.7))
    t = P["torso"]
    gap = a.get("gap", 0.42)
    w = 1.0 - gap / 2
    for sx in (-1, 1):
        box(f"JacketPanel{sx}", (w + 0.02, 0.1, 2.0), (sx * (gap / 2 + w / 2), -0.55, 3.0), c, t, bevel=0.04)
        box(f"JacketSidePanel{sx}", (0.1, 1.12, 2.0), (sx * 1.03, 0, 3.0), c, t, bevel=0.04)
    box("JacketBackPanel", (2.08, 0.1, 2.0), (0, 0.55, 3.0), c, t, bevel=0.04)
    box("JacketShoulders", (2.08, 1.12, 0.12), (0, 0, 3.98), c, t, bevel=0.05)
    if a.get("lining"):
        lm = fixed("lining", a["lining"], 0.6)
        for sx in (-1, 1):
            box(f"JacketLining{sx}", (0.1, 0.02, 1.96), (sx * (gap / 2 + 0.05), -0.61, 3.0), lm, t, bevel=0.0)
    sl = a.get("sleeve", 1.42)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        sx = 1 if x > 0 else -1
        arm = P[side + "Arm"]
        box(f"{side}Sleeve", (1.1, 1.1, sl), (x, 0, 4.02 - sl / 2), c, arm, bevel=0.08)
        if a.get("cuff"):
            box(f"{side}SleeveCuff", (1.16, 1.16, 0.2), (x, 0, 4.02 - sl + 0.08), fixed("jcuff", a["cuff"], 0.75), arm, bevel=0.06)
        for k, col in enumerate(a.get("stripes", [])):
            box(f"{side}SleeveStripe{k}", (0.03, 0.13, sl - 0.1), (x + sx * 0.56, -0.18 + 0.2 * k, 4.02 - sl / 2), fixed(f"jstripe{k}", col, 0.5), arm, bevel=0.0)
    if a.get("collar"):
        cm = fixed("jcollar", a["collar"], 0.7)
        hgt = a.get("collar_h", 0.38)
        box("JCollarBack", (1.6, 0.22, hgt), (0, 0.46, 4.0 + hgt / 2), cm, t, bevel=0.08, rot=(-12, 0, 0))
        for sx in (-1, 1):
            box(f"JCollarSide{sx}", (0.22, 0.78, hgt * 0.95), (sx * 0.78, 0.04, 4.0 + hgt / 2), cm, t, bevel=0.08, rot=(0, 0, sx * -10))
    L = a.get("long")
    if L:
        for side, x in (("Left", 0.5), ("Right", -0.5)):
            leg = P[side + "Leg"]
            box(f"{side}CoatTail", (1.16, 1.16, L), (x, 0.02, 2.02 - L / 2), c, leg, bevel=0.1)
    if a.get("pockets"):
        for sx in (-1, 1):
            box(f"JPocket{sx}", (0.42, 0.04, 0.3), (sx * 0.72, -0.62, 2.45), fixed("jpocket", shade(a["color"], -0.15), 0.7), t, bevel=0.02)


def g_tunic(P, a):
    """Medieval tunic: a layer over the torso with a V neck trim, a skirt split per leg, belt or sash."""
    c = M(a, "tunic", a["color"], 0.8)
    t = P["torso"]
    box("Tunic", (2.08, 1.08, 1.98), (0, 0, 3.0), c, t, bevel=0.06)
    trim = fixed("tunictrim", a.get("trim", "#e8c35a"), 0.4, 0.4)
    for sx in (-1, 1):
        box(f"TunicNeck{sx}", (0.08, 0.04, 0.62), (sx * 0.18, -0.56, 3.72), trim, t, bevel=0.0, rot=(0, sx * -24, 0))
    for side, x in (("Left", 0.5), ("Right", -0.5)):
        box(f"{side}TunicSkirt", (1.14, 1.14, 0.62), (x, 0.02, 1.72), c, P[side + "Leg"], bevel=0.08)
        box(f"{side}TunicHem", (1.17, 1.17, 0.08), (x, 0.02, 1.43), trim, P[side + "Leg"], bevel=0.03)
    if a.get("sash"):
        box("TunicSash", (2.14, 1.14, 0.26), (0, 0, 2.18), fixed("tunicsash", a["sash"], 0.5, 0.3), t, bevel=0.06)
        box("TunicSashTail", (0.24, 0.06, 0.6), (0.6, -0.6, 1.9), fixed("tunicsash", a["sash"], 0.5, 0.3), t, bevel=0.03, rot=(0, -10, 0))


def g_armor_plates(P, a):
    """Shoulder pauldrons (two stacked plates per shoulder), a chest plate and an emblem gem. No blades, no spikes."""
    m = fixed("plate", a.get("color", "#c9ced8"), 0.3, 0.75)
    g = fixed("plategold", a.get("trim", "#e2b443"), 0.3, 0.8)
    t = P["torso"]
    box("ChestPlate", (1.7, 0.16, 1.2), (0, -0.6, 3.35), m, t, bevel=0.12)
    box("ChestPlateTrim", (1.74, 0.17, 0.1), (0, -0.61, 2.78), g, t, bevel=0.03)
    if a.get("gem", True):
        cyl("ChestGem", 0.16, 0.08, (0, -0.7, 3.45), fixed("gem", a.get("gem_color", "#3fa8ff"), 0.15, 0.2, emit=a.get("gem_color", "#3fa8ff"), es=0.8),
            t, axis="Y", segs=6, bevel=0.02)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        sx = 1 if x > 0 else -1
        arm = P[side + "Arm"]
        box(f"{side}Pauldron", (1.3, 1.3, 0.5), (x + sx * 0.08, 0, 3.95), m, arm, bevel=0.2, rot=(0, sx * -12, 0))
        box(f"{side}Pauldron2", (1.2, 1.22, 0.3), (x + sx * 0.14, 0, 3.6), m, arm, bevel=0.12, rot=(0, sx * -16, 0))
        box(f"{side}PauldronTrim", (1.32, 1.32, 0.08), (x + sx * 0.08, 0, 3.72), g, arm, bevel=0.03, rot=(0, sx * -12, 0))
        if a.get("bracers", True):
            box(f"{side}Bracer", (1.1, 1.1, 0.45), (x, 0, 2.62), m, arm, bevel=0.08)


def g_cape_v2(P, a):
    """Flowing cape off the shoulders with a gold clasp at each shoulder; optional contrasting lining and high collar."""
    c = fixed("cape2", a["color"], 0.65)
    t = P["torso"]
    sculpt("Cape", [("box", (2.3, 0.16, 3.1), (0, 0.8, 2.6), (10, 0, 0)), ("box", (2.55, 0.16, 1.1), (0, 1.02, 1.2), (16, 0, 0)),
                    ("ball", (2.35, 1.22, 0.42), (0, 0.12, 4.02), None)], c, t, voxel=0.04, smooth=12, decimate=0.5)
    if a.get("lining"):
        sculpt("CapeLining", [("box", (2.2, 0.08, 3.0), (0, 0.7, 2.62), (10, 0, 0)), ("box", (2.45, 0.08, 1.0), (0, 0.92, 1.25), (16, 0, 0))],
               fixed("capelining", a["lining"], 0.6), t, voxel=0.04, smooth=8, decimate=0.5)
    gm = fixed("clasp", a.get("clasp", "#e2b443"), 0.3, 0.8)
    for sx in (-1, 1):
        cyl(f"CapeClasp{sx}", 0.17, 0.08, (sx * 0.7, -0.56, 3.9), gm, t, axis="Y", segs=20, bevel=0.02)
    if a.get("collar"):
        sculpt("CapeCollar", [("box", (1.9, 0.18, 0.7), (0, 0.5, 4.35), (-14, 0, 0)), ("box", (0.18, 0.8, 0.62), (0.92, 0.1, 4.3), (0, 0, -12)),
                              ("box", (0.18, 0.8, 0.62), (-0.92, 0.1, 4.3), (0, 0, 12))], fixed("capecollar", a.get("collar"), 0.6), t,
               voxel=0.04, smooth=6, decimate=0.5)


def g_robe(P, a):
    """Royal robe: long open robe to the ankles with a white fur trim (spotted) down the fronts and round the collar."""
    c = fixed("robe", a["color"], 0.7)
    fur = fixed("fur", a.get("fur", "#f6f3ea"), 0.95)
    dot = fixed("furdot", "#1d1e24", 0.8)
    t = P["torso"]
    for sx in (-1, 1):
        box(f"RobeSide{sx}", (0.14, 1.14, 2.0), (sx * 1.04, 0, 3.0), c, t, bevel=0.05)
        box(f"RobeFur{sx}", (0.3, 0.2, 2.0), (sx * 0.62, -0.58, 3.0), fur, t, bevel=0.08)
        for i, z in enumerate((2.3, 3.0, 3.7)):
            box(f"RobeFurDot{sx}{i}", (0.07, 0.03, 0.12), (sx * 0.62, -0.69, z), dot, t, bevel=0.0)
    box("RobeBack", (2.1, 0.14, 2.0), (0, 0.56, 3.0), c, t, bevel=0.05)
    torus("RobeCollar", 0.82, 0.2, (0, 0.05, 4.02), fur, t, segs=(36, 8))
    for side, x in (("Left", 0.5), ("Right", -0.5)):
        leg = P[side + "Leg"]
        box(f"{side}RobeTail", (1.18, 1.18, 1.6), (x, 0.03, 1.2), c, leg, bevel=0.1)
        box(f"{side}RobeHem", (1.22, 1.22, 0.16), (x, 0.03, 0.42), fur, leg, bevel=0.06)


def g_striped_sleeves(P, a):
    """Long striped undersleeves peeking out below a short sleeve (emo/grunge layering): bands round the forearm."""
    c1 = fixed("ssleeve1", a.get("color", "#16171c"), 0.8)
    c2 = fixed("ssleeve2", a.get("stripe", "#e9e9ee"), 0.8)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        arm = P[side + "Arm"]
        for i in range(a.get("n", 4)):
            z = 2.48 + 0.16 * i
            box(f"{side}SSleeve{i}", (1.05, 1.05, 0.16), (x, 0, z + 0.08), c2 if i % 2 == 0 else c1, arm, bevel=0.02)


def g_chain(P, a):
    """Silver wallet chain looping from the belt to the back pocket (links as little tori)."""
    m = fixed("chain", a.get("color", "#c9ccd2"), 0.25, 0.9)
    leg = P[a.get("side", "Left") + "Leg"]
    sx = 1 if a.get("side", "Left") == "Left" else -1
    n = 9
    for i in range(n):
        u = i / (n - 1)
        x = sx * (0.5 + 0.52)
        y = -0.35 + 0.75 * u
        z = 1.92 - 0.55 * math.sin(math.pi * u)
        torus(f"ChainLink{i}", 0.07, 0.022, (x, y, z), m, leg, rot=(0 if i % 2 else 90, 90, 0), segs=(10, 5))


def g_strap(P, a):
    """Diagonal strap across the chest (crossbody bag / satchel / sword strap) with a buckle."""
    c = fixed("strap", a.get("color", "#5a3a26"), 0.7)
    t = P["torso"]
    ang = a.get("angle", 38) * (1 if a.get("from", "Left") == "Left" else -1)
    box("StrapFront", (0.24, 0.05, 2.5), (0, -0.56, 3.0), c, t, bevel=0.02, rot=(0, ang, 0))
    box("StrapBack", (0.24, 0.05, 2.5), (0, 0.56, 3.0), c, t, bevel=0.02, rot=(0, -ang, 0))
    box("StrapBuckle", (0.3, 0.06, 0.24), (-0.2 * math.copysign(1, ang), -0.6, 3.25), fixed("buckle", a.get("buckle", "#d8c27a"), 0.3, 0.8), t,
        bevel=0.03, rot=(0, ang, 0))


def g_belt_v2(P, a):
    castlib.g_belt(P, a)
    t = P["torso"]
    for i, x in enumerate(a.get("pouches", [])):
        box(f"BeltPouch{i}", (0.42, 0.3, 0.42), (x, -0.62, 2.0), fixed("pouch", a.get("pouch", "#7a5234"), 0.75), t, bevel=0.08)
        box(f"BeltPouchFlap{i}", (0.44, 0.32, 0.12), (x, -0.63, 2.2), fixed("pouchflap", shade(a.get("pouch", "#7a5234"), -0.2), 0.75), t, bevel=0.04)


def g_hood_up(P, a):
    """Hood up over the head, open at the front (the face stays clear), drawstrings hanging down."""
    c = M(a, "hood", a["color"], 0.8)
    h = P["head"]
    sculpt("HoodUp", [("ball", (1.78, 1.8, 1.2), (0, 0.2, HZ + 0.56), None), ("ball", (1.7, 1.2, 1.6), (0, 0.48, HZ + 0.08), None),
                      ("ball", (0.36, 1.3, 1.55), (0.78, 0.1, HZ + 0.02), None), ("ball", (0.36, 1.3, 1.55), (-0.78, 0.1, HZ + 0.02), None),
                      ("ball", (0.6, 0.6, 0.6), (0, 0.85, HZ + 0.75), None)], c, h, voxel=0.035, smooth=10, decimate=0.5)
    torus("HoodRim", 0.7, 0.09, (0, -0.52, HZ + 0.2), c, h, rot=(90, 0, 0), segs=(32, 8))
    sm = fixed("string", a.get("string", "#f3efe6"), 0.6)
    for sx in (-1, 1):
        box(f"HoodUpString{sx}", (0.07, 0.07, 0.7), (sx * 0.28, -0.57, 3.62), sm, P["torso"], bevel=0.02)


def g_puffer_crop(P, a):
    """Cropped puffer jacket (streetwear): two fat quilted bands high on the torso, puffy sleeves, big collar."""
    c = M(a, "puffer", a["color"], 0.4)
    t = P["torso"]
    for i, z in enumerate((3.18, 3.64)):
        box(f"CPuff{i}", (2.26, 1.24, 0.54), (0, 0, z), c, t, bevel=0.25)
    box("CPuffCollar", (1.9, 1.3, 0.34), (0, 0.04, 4.02), c, t, bevel=0.16)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        arm = P[side + "Arm"]
        for i, z in enumerate((3.72, 3.26, 2.8)):
            box(f"{side}CArmPuff{i}", (1.18, 1.18, 0.5), (x, 0, z), c, arm, bevel=0.22)
    zm = fixed("zipmetal", a.get("zip", "#d9dbe0"), 0.3, 0.8)
    box("CPufferZip", (0.06, 0.04, 0.95), (0.0, -0.63, 3.42), zm, t, bevel=0.0)


GARMENTS = {"vest": g_vest, "jacket": g_jacket, "tunic": g_tunic, "armor_plates": g_armor_plates, "cape2": g_cape_v2,
            "robe": g_robe, "striped_sleeves": g_striped_sleeves, "chain": g_chain, "strap": g_strap, "belt2": g_belt_v2,
            "hood_up": g_hood_up, "puffer_crop": g_puffer_crop}


# ------------------------------------------------------------------ accessories
def a_goggles(P, a):
    """Steampunk goggles pushed up on the forehead/hair: a strap round the head, two chunky brass-rimmed lenses."""
    h = P["head"]
    z = HZ + a.get("z", 0.66)
    tilt = a.get("tilt", -24)
    band = fixed("gogband", a.get("band", "#3a2a20"), 0.7)
    rim = fixed("gogrim", a.get("rim", "#9a6a2a"), 0.35, 0.7)
    lens = fixed("goglens", a.get("lens", "#e0641c"), 0.08, 0.1)
    r = a.get("r", 0.78)
    torus("GogStrap", r, 0.07, (0, 0.06, z), band, h, rot=(tilt * 0.35, 0, 0), segs=(40, 6))
    for sx in (-1, 1):
        x = sx * 0.3
        y = -r + 0.02
        cyl(f"GogCup{sx}", 0.27, 0.26, (x, y, z + 0.05), rim, h, axis="Y", segs=24, bevel=0.04, rot=(tilt, 0, 0))
        cyl(f"GogLens{sx}", 0.2, 0.04, (x, y - 0.13, z + 0.1), lens, h, axis="Y", segs=24, bevel=0.01, rot=(tilt, 0, 0))
        sphere(f"GogShine{sx}", 0.05, (x - 0.07, y - 0.16, z + 0.17), fixed("gogshine", "#ffffff", 0.1, emit="#ffffff", es=0.6), h, scale=(1, 0.4, 1), segs=8)
        for k in range(4):  # rivets
            ang = math.pi / 4 + k * math.pi / 2
            sphere(f"GogRivet{sx}{k}", 0.035, (x + math.cos(ang) * 0.24, y - 0.1, z + 0.05 + math.sin(ang) * 0.24), rim, h, segs=6)
    box("GogBridge", (0.16, 0.1, 0.08), (0, -r + 0.02, z + 0.05), rim, h, bevel=0.02, rot=(tilt, 0, 0))


def a_bandana(P, a):
    """Tied bandana / headband round the head with a knot and two tails at the back. blind=True: a wide band right over
    the eyes (Milo), tails fluttering."""
    h = P["head"]
    blind = a.get("blind", False)
    z = HZ + a.get("z", 0.22 if blind else 0.6)
    r = a.get("r", 0.66 if blind else 0.74)
    hgt = a.get("h", 0.36 if blind else 0.24)
    c = M(a, "bandana", a["color"], 0.85)
    cyl("Bandana", r, hgt, (0, 0.0, z), c, h, segs=40, bevel=0.03)
    if a.get("dots"):
        dm = fixed("bandanadot", a["dots"], 0.85)
        for i in range(10):
            ang = 2 * math.pi * i / 10 + 0.3
            sphere(f"BandanaDot{i}", 0.045, (math.sin(ang) * (r + 0.005), 0.02 - math.cos(ang) * (r + 0.005), z + (0.05 if i % 2 else -0.05)), dm, h,
                   scale=(1, 1, 1), segs=6)
    sphere("BandanaKnot", 0.15, (0.1, r + 0.06, z), c, h, scale=(1.3, 0.9, 1.0), segs=12)
    for k, (dx, rz) in enumerate(((0.25, -28), (0.02, -8))):
        L = a.get("tail", 0.85 if blind else 0.6)
        box(f"BandanaTail{k}", (0.22, 0.05, L), (0.1 + dx, r + 0.16 + 0.08 * k, z - L / 2 + 0.05), c, h, bevel=0.02, rot=(-22 - 14 * k, rz, 0))


def a_hair_clips(P, a):
    """Two bright hair clips on one side: a star and a bar (plain shapes, no logos)."""
    h = P["head"]
    sx = a.get("side", 1)
    c1 = fixed("clip1", a.get("color", "#ffd23a"), 0.3, 0.2)
    c2 = fixed("clip2", a.get("color2", "#3fd0ff"), 0.3, 0.2)
    p, n = _root(sx * 52, HZ + 0.72)
    star("ClipStar", 0.17, 0.08, 0.06, _vec(p, n, 0.12), c1, h, rot=(80, 0, sx * 40))
    p2, n2 = _root(sx * 70, HZ + 0.6)
    box("ClipBar", (0.06, 0.34, 0.08), _vec(p2, n2, 0.1), c2, h, bevel=0.02, rot=(0, 0, sx * 30))
    p3, n3 = _root(sx * 64, HZ + 0.82)
    box("ClipBar2", (0.06, 0.3, 0.07), _vec(p3, n3, 0.1), c1, h, bevel=0.02, rot=(0, 0, sx * 36))


def a_glasses_round(P, a):
    """Round glasses on the face (3D rims + arms), clear lenses."""
    h = P["head"]
    c = fixed("rims", a.get("color", "#2b2b33"), 0.35, 0.3)
    z = HZ + a.get("z", 0.1)
    for sx in (-1, 1):
        torus(f"GlassRim{sx}", 0.2, 0.035, (sx * 0.24, -0.67, z), c, h, rot=(90, 0, 0), segs=(28, 6))
        box(f"GlassArm{sx}", (0.04, 0.6, 0.04), (sx * 0.5, -0.38, z + 0.04), c, h, bevel=0.0)
    box("GlassBridge", (0.12, 0.04, 0.04), (0, -0.68, z + 0.06), c, h, bevel=0.0)
    if a.get("lens"):
        for sx in (-1, 1):
            cyl(f"GlassLens{sx}", 0.19, 0.01, (sx * 0.24, -0.67, z), fixed("lens", a["lens"], 0.05, 0.1), h, axis="Y", segs=24, bevel=0.0)


def a_sunglasses(P, a):
    """Chunky streetwear sunglasses; on=eyes or pushed up (default)."""
    h = P["head"]
    up = a.get("up", True)
    c = fixed("sunglass", a.get("color", "#14151a"), 0.15, 0.3)
    fr = fixed("sunframe", a.get("frame", a.get("color", "#14151a")), 0.3, 0.3)
    z = HZ + (0.8 if up else 0.12)
    tilt = -35 if up else 0
    y = -0.62 if up else -0.69
    for sx in (-1, 1):
        box(f"SunLens{sx}", (0.44, 0.06, 0.26), (sx * 0.26, y, z), c, h, bevel=0.06, rot=(tilt, 0, 0))
    box("SunBridge", (0.16, 0.05, 0.06), (0, y - 0.01, z + 0.06), fr, h, bevel=0.0, rot=(tilt, 0, 0))
    box("SunTop", (1.04, 0.07, 0.07), (0, y, z + 0.14), fr, h, bevel=0.02, rot=(tilt, 0, 0))


def a_crown(P, a):
    """Gold crown with round gems (royal)."""
    h = P["head"]
    g = fixed("crowngold", a.get("color", "#f0c24a"), 0.25, 0.9)
    z = HZ + a.get("z", 1.0)
    r = a.get("r", 0.6)
    cyl("CrownBand", r, 0.26, (0, 0.05, z), g, h, segs=32, bevel=0.03)
    gems = a.get("gems", ["#e8283c", "#2f8cff", "#2fbf71"])
    for i in range(6):
        ang = 2 * math.pi * i / 6
        x, y = math.sin(ang) * r, 0.05 - math.cos(ang) * r
        cyl(f"CrownPoint{i}", 0.12, 0.34, (x, y, z + 0.28), g, h, segs=4, bevel=0.02, radius2=0.01)
        sphere(f"CrownTip{i}", 0.06, (x, y, z + 0.47), g, h, segs=8)
        gc = gems[i % len(gems)]
        sphere(f"CrownGem{i}", 0.08, (x * 1.06, 0.05 + (y - 0.05) * 1.06, z), fixed("gem_" + gc.lstrip("#"), gc, 0.1, 0.2, emit=gc, es=0.3), h,
               scale=(1, 0.6, 1), segs=10)


def a_wizard_hat(P, a):
    """Scholar / wizard hat: wide brim, tall bent cone, a band (plain, no symbols)."""
    h = P["head"]
    c = fixed("wizhat", a.get("color", "#3a3f8a"), 0.8)
    z = HZ + 0.72
    cyl("WizBrim", 1.0, 0.07, (0, 0.04, z), c, h, bevel=0.03)
    cyl("WizCone", 0.6, 1.0, (0, 0.1, z + 0.5), c, h, segs=24, bevel=0.0, radius2=0.18, rot=(-8, 0, 0))
    cyl("WizTip", 0.18, 0.4, (0, 0.28, z + 1.12), c, h, segs=16, bevel=0.0, radius2=0.02, rot=(-35, 0, 0))
    cyl("WizBand", 0.61, 0.14, (0, 0.05, z + 0.1), fixed("wizband", a.get("band", "#f0c24a"), 0.4, 0.5), h, segs=24, bevel=0.0)


def a_crossbody(P, a):
    """Small crossbody bag at the hip on a diagonal strap (streetwear)."""
    g_strap(P, dict(color=a.get("strap", "#1d1e24"), angle=a.get("angle", 40), **({"from": a.get("from", "Left")})))
    t = P["torso"]
    sx = -1 if a.get("from", "Left") == "Left" else 1
    c = fixed("crossbag", a.get("color", "#1d1e24"), 0.6)
    box("CrossBag", (0.75, 0.32, 0.48), (sx * 0.62, -0.66, 2.32), c, t, bevel=0.1)
    box("CrossBagZip", (0.6, 0.03, 0.04), (sx * 0.62, -0.83, 2.46), fixed("crosszip", a.get("zip", "#e9e9ee"), 0.4, 0.5), t, bevel=0.0)


def a_satchel(P, a):
    """Adventure satchel on the hip with a flap and buckle, hung from a strap."""
    g_strap(P, dict(color=a.get("strap", "#5a3a26"), angle=36))
    t = P["torso"]
    c = fixed("satchel", a.get("color", "#8a5a35"), 0.75)
    box("Satchel", (0.82, 0.42, 0.7), (-1.0, -0.2, 2.05), c, t, bevel=0.1)
    box("SatchelFlap", (0.84, 0.44, 0.3), (-1.0, -0.21, 2.3), fixed("satchelflap", shade(a.get("color", "#8a5a35"), -0.2), 0.75), t, bevel=0.06)
    box("SatchelBuckle", (0.14, 0.04, 0.14), (-1.0, -0.44, 2.2), fixed("buckle", "#d8c27a", 0.3, 0.8), t, bevel=0.02)


def a_sword_back(P, a):
    """A glowing sword in a sheath on the back (fantasy prop, worn, not drawn)."""
    t = P["torso"]
    g_strap(P, dict(color=a.get("strap", "#3a2a20"), angle=-34, **{"from": "Right"}))
    sh = fixed("sheath", a.get("sheath", "#2a2d36"), 0.6)
    gold = fixed("hilt", "#e2b443", 0.3, 0.8)
    rot = (0, 34, 0)
    box("Sheath", (0.3, 0.16, 2.0), (0.1, 0.72, 2.95), sh, t, bevel=0.06, rot=rot)
    box("Guard", (0.7, 0.2, 0.12), (-0.48, 0.72, 3.88), gold, t, bevel=0.04, rot=rot)
    box("Grip", (0.14, 0.14, 0.5), (-0.65, 0.72, 4.12), fixed("grip", "#5a3a26", 0.7), t, bevel=0.03, rot=rot)
    sphere("Pommel", 0.11, (-0.8, 0.72, 4.36), gold, t, segs=10)
    gc = a.get("glow", "#5fd4ff")
    box("BladeGlow", (0.18, 0.06, 1.6), (0.18, 0.62, 2.85), fixed("bladeglow", gc, 0.2, emit=gc, es=2.2), t, bevel=0.03, rot=rot)


def a_wand(P, a):
    """Little star-tipped wand in the hand (glows)."""
    side = a.get("side", "Right")
    x = 1.5 if side == "Left" else -1.5
    arm = P[side + "Arm"]
    cyl("Wand", 0.06, 1.1, (x, -0.55, 2.2), fixed("wand", a.get("color", "#3a2a20"), 0.5), arm, axis="Y", segs=8, bevel=0.0)
    gc = a.get("glow", "#ffd23a")
    star("WandStar", 0.22, 0.1, 0.08, (x, -1.15, 2.2), fixed("wandstar", gc, 0.3, emit=gc, es=1.6), arm, rot=(90, 0, 0))


def a_wings(P, a):
    """Soft feathered wings on the back (fantasy), three layered feathers per side."""
    t = P["torso"]
    c = fixed("wing", a.get("color", "#f4f6fb"), 0.6, emit=a.get("glow"), es=0.4)
    for sx in (-1, 1):
        for k, (L, z, ang) in enumerate(((1.9, 3.6, 22), (1.6, 3.2, 8), (1.25, 2.85, -6))):
            sculpt(f"Wing{sx}{k}", [("ball", (L, 0.16, 0.5), (sx * (0.4 + L / 2), 0.75, z), (0, sx * -ang, 0))], c, t, voxel=0.04, smooth=6, decimate=0.5)


def a_chain_necklace(P, a):
    m = fixed("necklace", a.get("color", "#d9dde3"), 0.25, 0.9)
    t = P["torso"]
    n = 12
    for i in range(n):
        u = i / (n - 1)
        x = -0.55 + 1.1 * u
        z = 3.98 - 0.5 * math.sin(math.pi * u)
        torus(f"NeckLink{i}", 0.06, 0.02, (x, -0.56, z), m, t, rot=(90, 90 * (i % 2), 0), segs=(10, 5))
    if a.get("pendant"):
        cyl("Pendant", 0.13, 0.05, (0, -0.58, 3.38), fixed("pendant", a["pendant"], 0.2, 0.6, emit=a.get("pendant_glow"), es=0.8), t, axis="Y", segs=6, bevel=0.01)


def a_mask(P, a):
    """Cloth face mask over the mouth (ninja / rogue look). Leaves the eyes clear."""
    h = P["head"]
    c = fixed("mask", a.get("color", "#1d1e24"), 0.85)
    cyl("Mask", 0.645, 0.42, (0, 0.0, HZ - 0.32), c, h, segs=40, bevel=0.03)


def a_scarf_long(P, a):
    """Long scarf with one tail flying behind (adventure / winter)."""
    castlib.a_scarf(P, a)
    c = M(a, "scarf", a["color"], 0.95)
    t = P["torso"]
    sculpt("ScarfTail", [("box", (0.44, 0.16, 1.6), (-0.4, 0.85, 3.55), (-60, 0, 10))], c, t, voxel=0.04, smooth=4, decimate=0.5)


def a_cap_v2(P, a):
    """Baseball cap sized to sit over v2 hair (backwards by default). Dec 22 fix: the old flat crown read as a beret, so the
    crown is now a snug dome with a top button; backwards, the long stiff brim sticks out
    behind the head and the snapback opening (dark arch + strap) sits over the forehead, so it reads from the front too."""
    h = P["head"]
    c = fixed("cap2", a["color"], 0.6)
    dk = fixed("capbrim2", a.get("brim", a["color"]), 0.6)
    back = a.get("backwards", True)
    s = 1 if back else -1          # +y = the back of the head
    sculpt("CapCrown", [("ball", (1.74, 1.8, 1.0), (0, 0.04, HZ + 0.62), None)], c, h, voxel=0.035, smooth=5, decimate=0.5)
    sphere("CapButton", 0.12, (0, 0.04, HZ + 1.12), dk, h)
    box("CapBrim", (1.3, 1.1, 0.1), (0, s * 1.3, HZ + 0.52), dk, h, bevel=0.04, rot=(s * -6, 0, 0))
    if back:                       # snapback opening over the forehead: dark arch, the strap across it, a little buckle
        box("CapGap", (0.62, 0.1, 0.34), (0, -0.86, HZ + 0.52), fixed("capgap", "#141419", 0.8), h, bevel=0.06)
        box("CapStrap", (0.76, 0.1, 0.1), (0, -0.9, HZ + 0.44), dk, h, bevel=0.02)
        box("CapBuckle", (0.16, 0.12, 0.14), (0.2, -0.94, HZ + 0.44), fixed("capbuckle", "#d8d8dc", 0.3, 0.8), h, bevel=0.02)


def a_beanie_v2(P, a):
    """Slouchy beanie sized to sit over v2 hair."""
    h = P["head"]
    c = fixed("beanie2", a["color"], 0.95)
    sculpt("Beanie", [("ball", (1.62, 1.68, 1.12), (0, 0.08, HZ + 0.66), None), ("ball", (1.0, 1.0, 0.7), (0, 0.4, HZ + 1.05), None)], c, h,
           voxel=0.04, smooth=6, decimate=0.5)
    torus("BeanieCuff", 0.8, 0.13, (0, 0.06, HZ + 0.46), fixed("beaniecuff2", a.get("cuff", shade(a["color"], -0.2)), 0.95), h, segs=(36, 8))
    if a.get("pom"):
        sphere("BeaniePom", 0.24, (0, 0.2, HZ + 1.28), fixed("pom2", a["pom"], 0.95), h)


ACCESSORIES = {"cap2": a_cap_v2, "beanie2": a_beanie_v2, "goggles": a_goggles, "bandana": a_bandana, "hair_clips": a_hair_clips, "glasses_round": a_glasses_round,
               "sunglasses": a_sunglasses, "crown": a_crown, "wizard_hat": a_wizard_hat, "crossbody": a_crossbody, "satchel": a_satchel,
               "sword_back": a_sword_back, "wand": a_wand, "wings": a_wings, "chain_necklace": a_chain_necklace, "mask": a_mask,
               "scarf_long": a_scarf_long}


# ------------------------------------------------------------------ build
def build(spec, out_path):
    import r6
    r6.reset()
    m = castlib._merged(spec)
    P = castlib.body(spec["id"], m)
    b = spec["build"]
    for g in b.get("garments", []):
        (GARMENTS.get(g["type"]) or castlib.GARMENTS[g["type"]])(P, g)
    hair(m, P)
    for a in b.get("accessories", []):
        (ACCESSORIES.get(a["type"]) or castlib.ACCESSORIES[a["type"]])(P, a)
    P["root"].scale = (b.get("scale", 1.0),) * 3
    r6.export(out_path)


# ------------------------------------------------------------------ neon pets (props, origin at the feet)
def pet(kind, out_path, color="#3ff5e0"):
    """Blocky glowing 'neon' pets: fox, dragon, owl, axolotl. Friendly, chunky, big eyes."""
    import r6
    r6.reset()
    root = empty(f"pet_{kind}")
    c = fixed("petbody", color, 0.4, emit=color, es=0.55)
    c2 = fixed("petlight", shade(color, 0.45), 0.4, emit=shade(color, 0.45), es=0.5)
    eye = fixed("peteye", "#14151a", 0.3)
    shine = fixed("petshine", "#ffffff", 0.2, emit="#ffffff", es=0.5)

    def eyes(y, z, sp=0.2, r=0.11):
        for sx in (-1, 1):
            sphere(f"Eye{sx}", r, (sx * sp, y, z), eye, root, scale=(1, 0.5, 1.2), segs=10)
            sphere(f"Shine{sx}", r * 0.35, (sx * sp - 0.03, y - 0.04, z + 0.05), shine, root, segs=6)

    if kind == "fox":
        box("Body", (0.8, 1.2, 0.7), (0, 0.1, 0.6), c, root, bevel=0.2)
        box("Head", (0.9, 0.8, 0.75), (0, -0.55, 1.15), c, root, bevel=0.22)
        box("Snout", (0.4, 0.35, 0.28), (0, -1.0, 1.02), c2, root, bevel=0.1)
        for sx in (-1, 1):
            cyl(f"Ear{sx}", 0.18, 0.4, (sx * 0.28, -0.5, 1.68), c, root, segs=4, bevel=0.02, radius2=0.01)
            box(f"Leg{sx}F", (0.24, 0.24, 0.3), (sx * 0.24, -0.3, 0.15), c, root, bevel=0.08)
            box(f"Leg{sx}B", (0.24, 0.24, 0.3), (sx * 0.24, 0.5, 0.15), c, root, bevel=0.08)
        sculpt("Tail", [("ball", (0.45, 0.9, 0.45), (0, 0.95, 0.95), (35, 0, 0)), ("ball", (0.3, 0.35, 0.3), (0, 1.32, 1.28), None)], c, root,
               voxel=0.04, smooth=6, decimate=0.5)
        sphere("TailTip", 0.17, (0, 1.36, 1.32), c2, root, segs=10)
        eyes(-0.96, 1.26)
    elif kind == "dragon":
        box("Body", (0.9, 1.2, 0.8), (0, 0.1, 0.65), c, root, bevel=0.25)
        box("Belly", (0.6, 0.06, 0.55), (0, -0.52, 0.62), c2, root, bevel=0.03)
        box("Head", (0.85, 0.85, 0.75), (0, -0.55, 1.3), c, root, bevel=0.25)
        box("Snout", (0.5, 0.35, 0.32), (0, -1.02, 1.18), c, root, bevel=0.12)
        for sx in (-1, 1):
            cyl(f"Horn{sx}", 0.09, 0.32, (sx * 0.24, -0.45, 1.82), c2, root, segs=8, bevel=0.0, radius2=0.01, rot=(-20, 0, 0))
            sculpt(f"Wing{sx}", [("ball", (1.0, 0.12, 0.55), (sx * 0.85, 0.15, 1.1), (0, sx * -25, 0))], c2, root, voxel=0.04, smooth=4, decimate=0.5)
            box(f"Leg{sx}", (0.28, 0.3, 0.3), (sx * 0.28, 0.1, 0.15), c, root, bevel=0.08)
        sculpt("Tail", [("ball", (0.3, 1.0, 0.3), (0, 0.95, 0.5), (-20, 0, 0))], c, root, voxel=0.04, smooth=6, decimate=0.5)
        eyes(-0.98, 1.4, sp=0.22)
    elif kind == "owl":
        sculpt("Body", [("ball", (0.95, 0.85, 1.1), (0, 0, 0.62), None)], c, root, voxel=0.04, smooth=6, decimate=0.5)
        sphere("Belly", 0.36, (0, -0.33, 0.5), c2, root, scale=(1, 0.4, 1.1), segs=14)
        for sx in (-1, 1):
            sphere(f"EyeRing{sx}", 0.2, (sx * 0.2, -0.36, 0.86), c2, root, scale=(1, 0.3, 1), segs=14)
            cyl(f"Tuft{sx}", 0.1, 0.25, (sx * 0.3, -0.05, 1.22), c, root, segs=4, bevel=0.0, radius2=0.01)
            sculpt(f"OWing{sx}", [("ball", (0.2, 0.6, 0.8), (sx * 0.46, 0.05, 0.62), None)], c, root, voxel=0.04, smooth=4, decimate=0.5)
        cyl("Beak", 0.07, 0.16, (0, -0.44, 0.72), fixed("beak", "#ffb02e", 0.5), root, axis="Y", segs=4, bevel=0.0, radius2=0.01)
        eyes(-0.43, 0.86, sp=0.2, r=0.1)
    elif kind == "axolotl":
        box("Body", (0.7, 1.4, 0.55), (0, 0.15, 0.4), c, root, bevel=0.22)
        box("Head", (1.0, 0.7, 0.6), (0, -0.62, 0.5), c, root, bevel=0.25)
        for sx in (-1, 1):
            for k, dz in enumerate((-0.15, 0.05, 0.25)):
                box(f"Gill{sx}{k}", (0.42, 0.1, 0.1), (sx * 0.62, -0.62, 0.55 + dz), c2, root, bevel=0.04, rot=(0, sx * (-20 + 20 * k), 0))
            box(f"Leg{sx}", (0.2, 0.2, 0.18), (sx * 0.38, -0.1, 0.09), c, root, bevel=0.06)
        sculpt("Tail", [("ball", (0.2, 0.9, 0.45), (0, 1.15, 0.45), None)], c2, root, voxel=0.04, smooth=4, decimate=0.5)
        eyes(-0.98, 0.6, sp=0.3, r=0.09)
        box("Smile", (0.22, 0.04, 0.04), (0, -0.98, 0.42), eye, root, bevel=0.0)
    r6.export(out_path)
