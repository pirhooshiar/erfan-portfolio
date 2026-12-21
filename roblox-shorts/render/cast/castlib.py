"""Blokko cast library: data-driven R6 characters (cast/<id>.json) built on blender/r6.py + blender/build_assets.py.

Nothing in the core is edited: this module imports the core toolkit (blocks, sculpted hair, hair locks, core hair
styles and accessories) and adds what the cast needs on top: layered garments (puffers, hoods, coats, collars, hem
bands), chunkier sneakers (tongue, heel tab, two-tone sole), shorts/boots, bigger heads, new hair styles and a
library of accessories and hand props.

Material names follow the core contract (web/scene.js dress()):
  skin, top, pants, shoes, sole, cuff, collar, hair, acc, acc2  -> recoloured per wearer from the JSON "wear" block
  anything else (we prefix "c_")                                  -> keeps the colour baked here from the JSON
Coordinates: Blender, Z up, the character faces -Y, +X is the character's LEFT. 1 unit = 1 stud.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "blender"))
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sculpt, sphere, star, strands, torus, tri  # noqa: E402
import build_assets as core  # noqa: E402
import hair_natural  # noqa: E402
from build_assets import HZ, A, lk  # noqa: E402

CORE_HAIR = {"swoop", "quiff", "fringe", "ponytail", "long", "bald", "short", "buzz_band", "guard_cap", "ball_cap",
             "fedora", "bun", "afro", "curly", "messy", "spiky_white", "spiky_fringe_dark", "spiky_gold", "spiky_bob",
             "spiky_x", "spiky_up"}


# ------------------------------------------------------------------ colour helpers
def shade(hexstr, k):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    c = [round(v * (1 + k)) if k < 0 else round(v + (255 - v) * k) for v in c]
    return "#" + "".join(f"{max(0, min(255, v)):02x}" for v in c)


def fixed(name, color, rough=0.6, metal=0.0, emit=None, es=1.0):
    """A material that keeps its baked colour in Three.js (name not in the recolour contract)."""
    return mat("c_" + name, color, rough, metal, emit, es)


def M(a, name, color, rough=0.6, metal=0.0, emit=None, es=1.0):
    """Fixed colour, unless the spec says "mat": "top"|"acc"|"acc2"|"pants" (then it follows the wearer's colours:
    crowd bodies use this so the randomiser recolours their layers)."""
    if a.get("mat"):
        return mat(a["mat"], color, rough)
    return fixed(name, color, rough, metal, emit, es)


def part(torso, prefix):
    return next(o for o in torso.children if o.name.startswith(prefix))


# ------------------------------------------------------------------ body
def body(cid, spec):
    """R6 body: Torso -> Head (neck empty), arms, legs. Returns dict of parts."""
    b = spec.get("body", {})
    wear = spec.get("wear", {})
    soft = b.get("soft", True)
    bv = 0.16 if soft else 0.08
    skin = mat("skin", wear.get("skin", "#e9b48f"), 0.5)
    top = mat("top", wear.get("top", {}).get("color", "#d8352f"), 0.75)
    pants = mat("pants", wear.get("pants", {}).get("color", "#3d5f9e"), 0.8)
    shoes = mat("shoes", wear.get("shoes", {}).get("color", "#f2f2f2"), 0.6)
    sole = mat("sole", wear.get("shoes", {}).get("sole", "#f2f2f2"), 0.6)
    cuffm = mat("cuff", wear.get("top", {}).get("cuff", "#30343c"), 0.8)

    root = empty(cid)
    torso = box("Torso", (2, 1, 2), (0, 0, 3), top, root, bevel=bv)
    head = empty("Head", (0, 0, 4.0), torso)
    cyl("HeadMesh", 0.62, 1.22, (0, 0, HZ), skin, head, bevel=0.26 if soft else 0.24)
    P = {"root": root, "torso": torso, "head": head}
    aw = b.get("arm_w", 1.0)  # chunkier arms (Otto) grow outwards, never into the torso
    legs = b.get("legs", "long")
    shoe = b.get("shoes", "chunky")
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        sx = 1 if x > 0 else -1
        xa = x + sx * (aw - 1) / 2
        arm = box(f"{side}Arm", (aw, aw if aw <= 1 else 1 + (aw - 1) * 0.6, 1.62), (xa, 0, 3.19), top, torso,
                  pivot=(xa, 0, 3.5), bevel=bv)
        hs = min(aw, 1.12)
        box(f"{side}Hand", (0.98 * hs, 0.98 * hs, 0.42), (xa, 0, 2.2), skin, arm, bevel=0.16 if soft else 0.12)
        if b.get("cuffs", True):
            box(f"{side}Cuff", (1.07 * aw, 1.07 * aw, 0.2), (xa, 0, 2.47), cuffm, arm, bevel=0.07)
        P[side + "Arm"] = arm
        lx = x / 3
        if legs == "shorts":  # shorts + bare shins (+ optional socks)
            leg = box(f"{side}Leg", (1, 1, 0.86), (lx, 0, 1.57), pants, torso, pivot=(lx, 0, 2), bevel=bv)
            box(f"{side}Shin", (0.9, 0.9, 0.9), (lx, 0, 0.82), skin, leg, bevel=0.12)
            if b.get("socks"):
                box(f"{side}Sock", (0.95, 0.95, 0.3), (lx, 0, 0.62), fixed("sock", b["socks"], 0.85), leg, bevel=0.1)
        else:
            leg = box(f"{side}Leg", (1, 1, 1.66), (lx, 0, 1.17), pants, torso, pivot=(lx, 0, 2), bevel=bv)
        P[side + "Leg"] = leg
        if legs == "baggy":  # baggy denim stacking over the sneaker
            box(f"{side}Hem", (1.12, 1.12, 0.34), (lx, 0, 0.66), pants, leg, bevel=0.12)
        if shoe == "chunky":  # chunky sneaker: upper, tongue, heel tab, two-tone sole sticking out
            sc = b.get("shoe_colors", {})
            box(f"{side}Shoe", (1.08, 1.26, 0.42), (lx, -0.1, 0.36), shoes, leg, bevel=0.16)
            box(f"{side}Sole", (1.14, 1.34, 0.18), (lx, -0.1, 0.12), sole, leg, bevel=0.08)
            box(f"{side}Outsole", (1.12, 1.32, 0.07), (lx, -0.1, 0.035), fixed("outsole", sc.get("outsole", "#3a3d44"), 0.8),
                leg, bevel=0.03)
            box(f"{side}Tongue", (0.52, 0.22, 0.2), (lx, -0.18, 0.6), fixed("tongue", sc.get("tongue", wear.get("shoes", {}).get("color", "#ffffff")), 0.7),
                leg, bevel=0.08, rot=(-18, 0, 0))
            box(f"{side}HeelTab", (0.42, 0.12, 0.3), (lx, 0.5, 0.56), fixed("heeltab", sc.get("heel", wear.get("shoes", {}).get("stripe", "#222222")), 0.6),
                leg, bevel=0.05)
        elif shoe == "boots":  # rain / ankle boots: tall shaft + thick sole + turned cuff
            box(f"{side}Shoe", (1.1, 1.24, 0.62), (lx, -0.08, 0.42), shoes, leg, bevel=0.16)
            box(f"{side}Sole", (1.16, 1.32, 0.16), (lx, -0.08, 0.08), sole, leg, bevel=0.06)
            box(f"{side}BootCuff", (1.16, 1.16, 0.14), (lx, 0, 0.76), shoes, leg, bevel=0.06)
        elif shoe == "booties":  # baby booties: soft round
            sculpt(f"{side}Bootie", [("ball", (1.12, 1.3, 0.6), (lx, -0.1, 0.28), None)], fixed("bootie", b.get("bootie", "#f4f4f2"), 0.85),
                   leg, voxel=0.04, smooth=6, decimate=0.5)
        else:  # flat everyday / dress shoe
            box(f"{side}Shoe", (1.04, 1.2, 0.38), (lx, -0.08, 0.2), shoes, leg, bevel=0.13)
            box(f"{side}Sole", (1.08, 1.24, 0.1), (lx, -0.08, 0.05), sole, leg, bevel=0.04)
    hs = b.get("head", 1.0)
    if hs != 1.0:
        head.scale = (hs, hs, hs)
    return P


# ------------------------------------------------------------------ garments (geometry layers)
def g_hem(P, a):
    """Ribbed hem band at the waist: reads as a separate jacket/hoodie layer."""
    box("HemBand", (2.08, 1.08, 0.22), (0, 0, 2.12), M(a, "hem", a["color"], 0.85), P["torso"], bevel=0.08)


def g_collar(P, a):
    """Stand-up collar (core shape), coloured from the JSON."""
    c = M(a, "collar_" + a.get("tag", "a"), a["color"], 0.8)
    h = a.get("h", 0.34)
    z = a.get("z", 4.12)
    box("CollarBack", (1.5, 0.2, h), (0, 0.42, z), c, P["torso"], bevel=0.08, rot=(-10, 0, 0))
    for sx in (-1, 1):
        box(f"CollarSide{sx}", (0.2, 0.72, h * 0.95), (sx * 0.74, 0.05, z - 0.02), c, P["torso"], bevel=0.08, rot=(0, 0, sx * -8))
    if a.get("zip"):
        box("ZipPull", (0.1, 0.06, 0.22), (a.get("zip_x", 0.0), -0.56, 3.72), fixed("zipmetal", a.get("zip", "#c9ccd2"), 0.3, 0.8), P["torso"], bevel=0.02)


def g_zip(P, a):
    """Zip line + pull on the torso front."""
    m = fixed("zipmetal", a.get("color", "#c9ccd2"), 0.3, 0.8)
    x = a.get("x", 0.0)
    box("ZipTape", (0.06, 0.03, a.get("len", 1.8)), (x, -0.515, 3.0 + (2.0 - a.get("len", 1.8)) / 2), m, P["torso"], bevel=0.01)
    box("ZipPull", (0.1, 0.06, 0.24), (x, -0.55, a.get("pull_z", 3.6)), m, P["torso"], bevel=0.02)


def g_open_jacket(P, a):
    """Open jacket fronts: two lapel panels proud of the torso, the tee showing between them."""
    c = fixed("jacketfront", a["color"], 0.75)
    gap = a.get("gap", 0.36)
    w = 1.0 - gap / 2
    for sx in (-1, 1):
        box(f"JacketFront{sx}", (w, 0.1, 1.98), (sx * (gap / 2 + w / 2), -0.53, 3.0), c, P["torso"], bevel=0.04)
        if a.get("stripe"):
            box(f"JacketStripe{sx}", (0.08, 0.02, 1.9), (sx * (gap / 2 + 0.06), -0.59, 3.0), fixed("jstripe", a["stripe"], 0.6), P["torso"], bevel=0.0)
    if a.get("teeth"):
        for sx in (-1, 1):
            box(f"ZipTeeth{sx}", (0.04, 0.03, 1.9), (sx * (gap / 2 + 0.02), -0.59, 3.0), fixed("zipmetal", a["teeth"], 0.3, 0.8), P["torso"], bevel=0.0)


def g_hood_down(P, a):
    """Hood lying on the upper back, a rolled rim round the neck, drawstrings with aglets in front."""
    c = M(a, "hood", a["color"], 0.8)
    sculpt("HoodDown", [("ball", (1.7, 0.7, 0.9), (0, 0.58, 3.95), None), ("ball", (1.3, 0.55, 0.85), (0, 0.72, 3.55), None),
                        ("ball", (1.9, 1.3, 0.42), (0, 0.12, 4.0), None)], c, P["torso"], voxel=0.035, smooth=10, decimate=0.5)
    if a.get("strings", True):
        sm = fixed("string", a.get("string", "#f3efe6"), 0.6)
        tip = fixed("aglet", a.get("aglet", "#c9ccd2"), 0.35, 0.6)
        for sx in (-1, 1):
            box(f"HoodString{sx}", (0.07, 0.07, 0.62), (sx * 0.26, -0.57, 3.6), sm, P["torso"], bevel=0.02, rot=(0, sx * 4, 0))
            box(f"HoodAglet{sx}", (0.09, 0.09, 0.12), (sx * 0.28, -0.58, 3.24), tip, P["torso"], bevel=0.03)


def g_pocket(P, a):
    """Kangaroo pocket (hoodie) as a raised panel."""
    c = M(a, "pocket", a["color"], 0.8)
    box("Pocket", (1.25, 0.08, 0.55), (0, -0.53, 2.48), c, P["torso"], bevel=0.04)


def g_puffer(P, a):
    """Puffy quilted jacket: inflated bands round the torso and sleeves, plus stacked collars of the jackets beneath."""
    c = M(a, "puffer", a["color"], 0.45)
    t = P["torso"]
    for i, z in enumerate((2.28, 2.74, 3.2, 3.66)):
        box(f"Puff{i}", (2.2, 1.2, 0.52), (0, 0, z), c, t, bevel=0.24)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        arm = P[side + "Arm"]
        for i, z in enumerate((3.72, 3.28, 2.84)):
            box(f"{side}ArmPuff{i}", (1.14, 1.14, 0.5), (x, 0, z), c, arm, bevel=0.22)
    zm = fixed("zipmetal", a.get("zip", "#d9dbe0"), 0.3, 0.8)
    box("PufferZip", (0.06, 0.04, 1.75), (0.0, -0.61, 3.0), zm, t, bevel=0.0)
    box("PufferPull", (0.12, 0.07, 0.26), (0.0, -0.64, 3.62), zm, t, bevel=0.02)
    for k, (col, h) in enumerate(a.get("collars", [])):  # jacket onion: each collar under the next
        cm = fixed(f"onion{k}", col, 0.7)
        z = 4.05 + 0.13 * (len(a.get("collars", [])) - k)
        w = 1.75 - 0.18 * k
        box(f"OnionBack{k}", (w, 0.22, 0.3), (0, 0.4 - 0.06 * k, z), cm, t, bevel=0.09, rot=(-10, 0, 0))
        for sx in (-1, 1):
            box(f"OnionSide{k}{sx}", (0.22, 0.74 - 0.08 * k, 0.28), (sx * (w / 2 - 0.08), 0.02, z - 0.02), cm, t, bevel=0.09)


def g_coat_tails(P, a):
    """Long coat skirt split per leg (moves with the legs, never cuts through them)."""
    c = M(a, "coattail", a["color"], 0.8)
    L = a.get("length", 1.15)
    for side, x in (("Left", 0.5), ("Right", -0.5)):
        leg = P[side + "Leg"]
        box(f"{side}CoatTail", (1.14, 1.14, L), (x, 0.02, 2.02 - L / 2), c, leg, bevel=0.1)
        if a.get("hem"):
            box(f"{side}CoatHem", (1.17, 1.17, 0.1), (x, 0.02, 2.02 - L + 0.06), fixed("coathem", a["hem"], 0.7), leg, bevel=0.04)


def g_lapels(P, a):
    c = fixed("lapel", a["color"], 0.8)
    for sx in (-1, 1):
        box(f"Lapel{sx}", (0.36, 0.08, 1.0), (sx * 0.32, -0.54, 3.45), c, P["torso"], bevel=0.03, rot=(0, sx * -16, 0))


def g_toggles(P, a):
    """Duffle/raincoat toggles down the front."""
    c = fixed("toggle", a.get("color", "#2a2d34"), 0.5)
    for i, z in enumerate((3.55, 3.0, 2.45)):
        box(f"Toggle{i}", (0.34, 0.08, 0.1), (0.1, -0.55, z), c, P["torso"], bevel=0.03)


def g_suspenders(P, a):
    c = fixed("suspender", a["color"], 0.6)
    t = P["torso"]
    for sx in (-1, 1):
        box(f"SuspFront{sx}", (0.2, 0.05, 2.0), (sx * 0.52, -0.53, 3.0), c, t, bevel=0.02)
        box(f"SuspBack{sx}", (0.2, 0.05, 2.0), (sx * 0.3, 0.53, 3.0), c, t, bevel=0.02, rot=(0, sx * 12, 0))
        box(f"SuspClip{sx}", (0.26, 0.06, 0.18), (sx * 0.52, -0.56, 2.25), fixed("clip", a.get("clip", "#c9ccd2"), 0.3, 0.7), t, bevel=0.02)


def g_belt(P, a):
    c = fixed("belt", a["color"], 0.6)
    box("Belt", (2.06, 1.06, 0.2), (0, 0, 2.1), c, P["torso"], bevel=0.06)
    box("Buckle", (0.36, 0.06, 0.26), (0, -0.55, 2.1), fixed("buckle", a.get("buckle", "#d8c27a"), 0.3, 0.8), P["torso"], bevel=0.03)


def g_vest_stripes(P, a):
    """Vertical stripes on vest fronts (fair ride vest)."""
    c = fixed("vstripe", a["color"], 0.6)
    for x in (-0.75, -0.45, 0.45, 0.75):
        box(f"VStripe{x}", (0.1, 0.02, 1.9), (x, -0.515, 3.0), c, P["torso"], bevel=0.0)


def g_arm_bolts(P, a):
    """Lightning bolts down the outer sleeves (zigzag of three blades)."""
    c = fixed("bolt", a["color"], 0.4, emit=a.get("emit"), es=0.6)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        sx = 1 if x > 0 else -1
        arm = P[side + "Arm"]
        X = x + sx * 0.51
        box(f"{side}Bolt0", (0.03, 0.22, 0.6), (X, -0.05, 3.7), c, arm, bevel=0.0, rot=(-28, 0, 0))
        box(f"{side}Bolt1", (0.03, 0.4, 0.12), (X, 0.0, 3.42), c, arm, bevel=0.0)
        box(f"{side}Bolt2", (0.03, 0.2, 0.62), (X, 0.06, 3.1), c, arm, bevel=0.0, rot=(-28, 0, 0))


def g_speed_streaks(P, a):
    """Motion streaks: angled slashes on sleeves and legs (speedster suit)."""
    c = fixed("streak", a["color"], 0.35, emit=a.get("emit"), es=0.8)
    for side, x in (("Left", 1.5), ("Right", -1.5)):
        sx = 1 if x > 0 else -1
        for k, z in enumerate((3.6, 3.15)):
            box(f"{side}ArmStreak{k}", (0.03, 0.85 - 0.2 * k, 0.1), (x + sx * 0.51, 0.08 * k, z), c, P[side + "Arm"], bevel=0.0, rot=(-20, 0, 0))
        lx = x / 3
        for k, z in enumerate((1.55, 1.2)):
            box(f"{side}LegStreak{k}", (0.03, 0.85 - 0.2 * k, 0.1), (lx + sx * 0.51, 0.05, z), c, P[side + "Leg"], bevel=0.0, rot=(-20, 0, 0))
    for k, z in enumerate((3.4, 2.9)):
        for sx in (-1, 1):
            box(f"TorsoStreak{k}{sx}", (0.03, 0.7, 0.1), (sx * 1.01, 0.0, z), c, P["torso"], bevel=0.0, rot=(-20, 0, 0))


def g_shawl(P, a):
    """Knitted shawl over the shoulders, pointed at the back, with a fringe."""
    c = fixed("shawl", a["color"], 0.95)
    sculpt("Shawl", [("ball", (2.35, 1.35, 0.5), (0, 0.0, 3.95), None), ("box", (1.6, 0.18, 0.9), (0, 0.56, 3.5), (8, 0, 0)),
                     ("box", (0.8, 0.18, 0.7), (0, 0.6, 3.0), (8, 0, 45)), ("box", (0.5, 0.16, 0.95), (0.55, -0.56, 3.45), (0, 0, -8)),
                     ("box", (0.5, 0.16, 0.95), (-0.55, -0.56, 3.45), (0, 0, 8))], c, P["torso"], voxel=0.04, smooth=6, decimate=0.5)
    if a.get("trim"):
        tm = fixed("shawltrim", a["trim"], 0.9)
        for i in range(5):
            box(f"Fringe{i}", (0.06, 0.06, 0.24), (-0.3 + 0.15 * i, 0.66, 2.66 + 0.05 * abs(i - 2)), tm, P["torso"], bevel=0.0)


def g_onesie(P, a):
    """Baby onesie: snap tab between the legs + round collar."""
    c = fixed("onesiecollar", a.get("collar", "#ffffff"), 0.8)
    torus("OnesieCollar", 0.55, 0.08, (0, 0.0, 4.02), c, P["torso"], segs=(32, 8))
    for i, x in enumerate((-0.25, 0.0, 0.25)):
        cyl(f"Snap{i}", 0.06, 0.04, (x, -0.52, 2.2), fixed("snap", a.get("snap", "#f2d16b"), 0.3, 0.6), P["torso"], axis="Y", bevel=0.01)


def g_sash(P, a):
    c = fixed("sash", a["color"], 0.6)
    box("Sash", (0.34, 1.08, 2.5), (0, 0, 3.0), c, P["torso"], bevel=0.04, rot=(0, 38, 0))


def g_armor(P, a):
    core.EXTRAS["armor"](P["torso"], P["head"])


def g_cape(P, a):
    if a.get("color"):  # own colour: rebuild the core cape shape
        sculpt("Cape", [("box", (2.25, 0.16, 3.2), (0, 0.78, 2.55), (12, 0, 0)), ("box", (2.4, 0.16, 1.0), (0, 0.98, 1.1), (18, 0, 0)),
                        ("ball", (2.3, 1.2, 0.45), (0, 0.15, 4.0), None)], fixed("cape", a["color"], 0.6), P["torso"], voxel=0.04, smooth=12, decimate=0.5)
    else:
        core.EXTRAS["cape"](P["torso"], P["head"])


GARMENTS = {"hem": g_hem, "collar": g_collar, "zip": g_zip, "open_jacket": g_open_jacket, "hood_down": g_hood_down,
            "pocket": g_pocket, "puffer": g_puffer, "coat_tails": g_coat_tails, "lapels": g_lapels, "toggles": g_toggles,
            "suspenders": g_suspenders, "belt": g_belt, "vest_stripes": g_vest_stripes, "arm_bolts": g_arm_bolts,
            "speed_streaks": g_speed_streaks, "shawl": g_shawl, "onesie": g_onesie, "sash": g_sash, "armor": g_armor, "cape": g_cape}


# ------------------------------------------------------------------ accessories
def a_core(P, a):
    core.EXTRAS[a["name"]](P["torso"], P["head"])


def a_headphones_neck(P, a):
    band = fixed("phonesband", a.get("band", "#16171c"), 0.45)
    ring = M(a, "phonesring", a.get("ring", "#f08a1e"), 0.4)
    t = P["torso"]
    strands("PhonesBand", [dict(pts=[(0.82, -0.12, 4.08), (0.74, 0.3, 4.26), (0.0, 0.62, 4.36), (-0.74, 0.3, 4.26), (-0.82, -0.12, 4.08)],
                                w=0.2, t=0.13, tip=1.0, n=24)], band, t, center=(0, 0, 3.6))
    for sx in (-1, 1):
        cyl(f"PhonesCup{sx}", 0.38, 0.28, (sx * 0.8, -0.22, 3.98), band, t, axis="X", segs=24, bevel=0.08, rot=(0, 0, sx * 28))
        torus(f"PhonesRing{sx}", 0.31, 0.055, (sx * 0.96, -0.3, 3.98), ring, t, rot=(0, 90, sx * 28), segs=(24, 6))
        cyl(f"PhonesPad{sx}", 0.27, 0.06, (sx * 0.66, -0.16, 3.98), fixed("phonespad", a.get("pad", "#2a2b31"), 0.9), t, axis="X", segs=20,
            bevel=0.02, rot=(0, 0, sx * 28))


def a_headphones_head(P, a):
    band = fixed("phonesband", a.get("band", "#16171c"), 0.45)
    ring = M(a, "phonesring", a.get("ring", "#2f8cff"), 0.4)
    h = P["head"]
    torus("PhonesBand", 0.78, 0.08, (0, 0.05, HZ + 0.25), band, h, rot=(0, 90, 0), segs=(40, 8))
    for sx in (-1, 1):
        cyl(f"PhonesCup{sx}", 0.36, 0.26, (sx * 0.76, 0.05, HZ + 0.05), band, h, axis="X", segs=24, bevel=0.08)
        torus(f"PhonesRing{sx}", 0.3, 0.05, (sx * 0.9, 0.05, HZ + 0.05), ring, h, rot=(0, 90, 0), segs=(24, 6))


def a_scarf(P, a):
    """Knitted scarf: a soft ring round the neck and two tails, with optional stripes and fringe."""
    c = M(a, "scarf", a["color"], 0.95)
    t = P["torso"]
    sculpt("Scarf", [("ball", (1.75, 1.35, 0.55), (0, 0.0, 4.05), None),
                     ("box", (0.46, 0.18, 1.25), (0.5, -0.62, 3.38), (0, -6, 0)),
                     ("box", (0.42, 0.16, 0.85), (0.08, -0.66, 3.6), (0, 8, 0))], c, t, voxel=0.04, smooth=4, decimate=0.5)
    if a.get("stripe"):
        s = fixed("scarfstripe", a["stripe"], 0.95)
        for i, z in enumerate((3.2, 3.5, 3.8)):
            box(f"ScarfStripe{i}", (0.5, 0.2, 0.09), (0.5 + 0.01 * i, -0.62, z), s, t, bevel=0.02, rot=(0, -6, 0))
        torus("ScarfRingStripe", 0.86, 0.07, (0, 0.0, 4.15), s, t, segs=(36, 6))
    if a.get("fringe", True):
        f = fixed("scarffringe", a.get("fringe_color", a.get("stripe", a["color"])), 0.95)
        for i in range(4):
            box(f"ScarfFringe{i}", (0.06, 0.06, 0.2), (0.36 + 0.09 * i, -0.64, 2.68), f, t, bevel=0.0)


def a_badge(P, a):
    """Pin badge on the chest: star or round, no text."""
    c = fixed("badge", a.get("color", "#d9dde3"), 0.25, 0.8)
    x, z = a.get("x", 0.55), a.get("z", 3.55)
    if a.get("shape", "star") == "star":
        star("BadgeStar", 0.16, 0.07, 0.05, (x, -0.6 - (0.06 if a.get("on_jacket") else 0), z), c, P["torso"])
    else:
        cyl("BadgeRound", 0.15, 0.05, (x, -0.55, z), c, P["torso"], axis="Y", bevel=0.01)
        cyl("BadgeDot", 0.08, 0.05, (x, -0.57, z), fixed("badgedot", a.get("dot", "#e8352c"), 0.4), P["torso"], axis="Y", bevel=0.01)


def a_backpack(P, a):
    c = M(a, "pack", a["color"], 0.7)
    d = fixed("packtrim", a.get("trim", shade(a["color"], -0.35)), 0.7)
    t = P["torso"]
    box("Backpack", (1.55, 0.6, 1.6), (0, 0.82, 3.05), c, t, bevel=0.2)
    box("BackpackPocket", (1.1, 0.25, 0.65), (0, 1.15, 2.7), d, t, bevel=0.1)
    box("BackpackTop", (1.2, 0.5, 0.18), (0, 0.85, 3.9), d, t, bevel=0.07)
    for sx in (-1, 1):
        box(f"PackStrap{sx}", (0.22, 0.06, 1.7), (sx * 0.55, -0.53, 3.1), d, t, bevel=0.02)
        box(f"PackStrapTop{sx}", (0.22, 1.05, 0.08), (sx * 0.55, 0.0, 4.02), d, t, bevel=0.02)
    for i, col in enumerate(a.get("charms", [])):  # keychains dangling off the side
        x = -0.55 + 0.32 * i
        box(f"CharmRing{i}", (0.03, 0.03, 0.22), (x, 1.47, 2.45), fixed("charmring", "#c9ccd2", 0.3, 0.8), t, bevel=0.0)
        sphere(f"Charm{i}", 0.12, (x, 1.47, 2.24), fixed(f"charm{i}", col, 0.4), t, scale=(1, 0.6, 1.1), segs=12)


def a_glasses3d(P, a):
    """Sunglasses pushed up on the head (3D)."""
    c = M(a, "shades", a.get("color", "#1d1f26"), 0.2, 0.3)
    h = P["head"]
    for sx in (-1, 1):
        box(f"ShadesLens{sx}", (0.42, 0.06, 0.24), (sx * 0.25, -0.6, HZ + 0.7), c, h, bevel=0.05, rot=(-30, 0, 0))
    box("ShadesBridge", (0.2, 0.05, 0.05), (0, -0.62, HZ + 0.74), c, h, bevel=0.0, rot=(-30, 0, 0))


def a_crown_cardboard(P, a):
    """Homemade cereal-box crown: a band with five points, one bent, colour patches inside (no text)."""
    cb = fixed("cardboard", a.get("color", "#c89458"), 0.9)
    inside = fixed("cereal", a.get("print", "#e5483a"), 0.7)
    h = P["head"]
    z = HZ + a.get("z", 0.72)
    r = a.get("r", 0.68)
    segs = 10
    for i in range(segs):  # band of flat panels
        ang = 2 * math.pi * i / segs
        box(f"CrownBand{i}", (2 * math.pi * r / segs + 0.03, 0.05, 0.3), (math.sin(ang) * r, -math.cos(ang) * r, z), cb, h,
            bevel=0.0, rot=(0, 0, math.degrees(ang)))
        if i % 2 == 0:
            box(f"CrownPrint{i}", (0.18, 0.02, 0.16), (math.sin(ang) * (r - 0.035), -math.cos(ang) * (r - 0.035), z), inside, h,
                bevel=0.0, rot=(0, 0, math.degrees(ang)))
    for i in range(5):
        ang = 2 * math.pi * i / 5
        bend = 22 if i == 1 else 0
        tri(f"CrownPoint{i}", 0.42, 0.42, 0.05, (math.sin(ang) * r, -math.cos(ang) * r, z + 0.14 + 0.42), cb, h,
            rot=(bend, 180, math.degrees(ang)))


def a_bonnet(P, a):
    c = fixed("bonnet", a["color"], 0.85)
    h = P["head"]
    sculpt("Bonnet", [("ball", (1.7, 1.55, 1.6), (0, 0.22, HZ + 0.18), None), ("ball", (1.4, 1.2, 0.8), (0, 0.4, HZ - 0.4), None)],
           c, h, voxel=0.04, smooth=8, decimate=0.5)
    torus("BonnetRuffle", 0.78, 0.14, (0, -0.4, HZ + 0.12), fixed("ruffle", a.get("ruffle", "#ffffff"), 0.9), h, rot=(90, 0, 0), segs=(40, 8))
    rib = fixed("ribbon", a.get("ribbon", "#ffd24a"), 0.6)
    for sx in (-1, 1):
        box(f"BonnetTie{sx}", (0.12, 0.08, 0.55), (sx * 0.42, -0.5, HZ - 0.62), rib, h, bevel=0.03, rot=(0, sx * 18, 0))
    sphere("BonnetBow", 0.16, (0, -0.58, HZ - 0.72), rib, h, scale=(1.8, 0.6, 1.0))


def a_pacifier(P, a):
    h = P["head"]
    sphere("PaciShield", 0.2, (0, -0.68, HZ - 0.3), fixed("paci", a.get("color", "#6fc3ff"), 0.35), h, scale=(1.4, 0.35, 1.0))
    torus("PaciRing", 0.13, 0.035, (0, -0.76, HZ - 0.38), fixed("paciring", a.get("ring", "#ffffff"), 0.4), h, rot=(90, 0, 0), segs=(20, 6))


def a_rain_cloud(P, a):
    """Tiny personal rain cloud floating above the head, with drops (Wren)."""
    c = fixed("cloud", a.get("color", "#c7ccd6"), 0.9)
    h = P["head"]
    z = HZ + 1.85
    sculpt("RainCloud", [("ball", (0.8, 0.6, 0.5), (0, 0, z), None), ("ball", (0.55, 0.5, 0.5), (0.35, 0, z + 0.1), None),
                         ("ball", (0.6, 0.5, 0.55), (-0.3, 0.05, z + 0.15), None), ("ball", (0.5, 0.45, 0.45), (0.05, 0.1, z + 0.32), None)],
           c, h, voxel=0.03, smooth=6, decimate=0.5)
    d = fixed("raindrop", a.get("drop", "#7fc4ff"), 0.2, emit="#7fc4ff", es=0.4)
    for i, (x, dz) in enumerate(((-0.25, -0.35), (0.05, -0.5), (0.3, -0.3))):
        sphere(f"Drop{i}", 0.05, (x, 0, z + dz), d, h, scale=(1, 1, 1.8), segs=8)


def a_pencil(P, a):
    h = P["head"]
    cyl("Pencil", 0.05, 0.9, (0.25, 0.45, HZ + 1.0), fixed("pencil", "#f2c230", 0.6), h, segs=6, bevel=0.0, rot=(60, 0, 25))


def a_moths(P, a):
    """Two little moths circling (Grandma). Soft cream wings, they catch her glow."""
    m = fixed("moth", "#efe6cf", 0.8, emit="#ffe9a8", es=0.25)
    h = P["head"]
    for i, (x, y, z) in enumerate(((0.95, -0.2, HZ + 1.1), (-0.8, 0.3, HZ + 1.35))):
        for sx in (-1, 1):
            sphere(f"Moth{i}Wing{sx}", 0.12, (x + sx * 0.1, y, z), m, h, scale=(1, 0.2, 0.8), segs=8)


def a_wrist_string(P, a):
    """Glowing gold string tied round a wrist, a short loose end trailing."""
    g = fixed("goldstring", a.get("color", "#ffcf4a"), 0.3, 0.2, emit=a.get("color", "#ffcf4a"), es=a.get("glow", 2.0))
    side = a.get("side", "Left")
    x = 1.5 if side == "Left" else -1.5
    arm = P[side + "Arm"]
    torus("WristString", 0.52, 0.035, (x, 0, 2.52), g, arm, segs=(32, 6))
    box("StringEnd", (0.03, 0.03, 0.45), (x + 0.3, -0.45, 2.32), g, arm, bevel=0.0, rot=(30, 0, 20))


def a_bracelet(P, a):
    """Woven friendship bracelet (Gold Door, Gray Door): a thick coloured cord round the wrist with chunky beads and a
    little knot with two short tails. Plain colours, no glow (it is not a power)."""
    side = a.get("side", "Left")
    x = 1.5 if side == "Left" else -1.5
    arm = P[side + "Arm"]
    z = a.get("z", 2.45)
    cord = fixed("braidcord", a.get("cord", "#e8352c"), 0.7)
    torus("Bracelet", 0.585, 0.075, (x, 0, z), cord, arm, segs=(36, 8))
    cols = a.get("beads", ["#2fb3e8", "#ffd34d", "#8b5cf6", "#ffffff", "#2fa36b", "#ff8a1e"])
    n = a.get("n", 12)
    for i in range(n):
        t = 2 * math.pi * i / n
        sphere(f"BraceletBead{i}", 0.105, (x + math.cos(t) * 0.6, math.sin(t) * 0.6, z), fixed("bead_" + cols[i % len(cols)].lstrip("#"), cols[i % len(cols)], 0.35),
               arm, segs=10)
    k = fixed("braidknot", a.get("knot", "#ffd34d"), 0.7)
    sphere("BraceletKnot", 0.13, (x + (0.62 if side == "Left" else -0.62), 0.0, z), k, arm, segs=10)
    for j, dz in enumerate((-0.18, -0.32)):
        box(f"BraceletTail{j}", (0.05, 0.05, 0.26), (x + (0.68 if side == "Left" else -0.68), -0.05 + j * 0.1, z + dz), k, arm, bevel=0.0, rot=(0, 18 if side == "Left" else -18, 0))


def a_whistle(P, a):
    t = P["torso"]
    for sx in (-1, 1):
        box(f"WhistleCord{sx}", (0.05, 0.04, 0.85), (sx * 0.24, -0.53, 3.6), fixed("cord", a.get("cord", "#e8352c"), 0.6), t, bevel=0.0, rot=(0, sx * -16, 0))
    box("Whistle", (0.26, 0.12, 0.14), (0, -0.58, 3.12), fixed("whistle", a.get("color", "#c9ccd2"), 0.25, 0.8), t, bevel=0.04)


def a_beanie(P, a):
    h = P["head"]
    c = M(a, "beanie", a["color"], 0.95)
    sculpt("Beanie", [("ball", (1.42, 1.48, 1.0), (0, 0.04, HZ + 0.52), None)], c, h, voxel=0.04, smooth=6, decimate=0.5)
    torus("BeanieCuff", 0.68, 0.12, (0, 0.04, HZ + 0.34), fixed("beaniecuff", a.get("cuff", shade(a["color"], -0.2)), 0.95), h, segs=(36, 8))
    if a.get("pom"):
        sphere("BeaniePom", 0.22, (0, 0.04, HZ + 1.08), fixed("pom", a["pom"], 0.95), h)


def a_bucket_hat(P, a):
    h = P["head"]
    c = M(a, "buckethat", a["color"], 0.85)
    cyl("BucketCrown", 0.66, 0.5, (0, 0.04, HZ + 0.72), c, h, bevel=0.15, radius2=0.58)
    cyl("BucketBrim", 0.95, 0.07, (0, 0.04, HZ + 0.46), c, h, bevel=0.03, radius2=0.8)


def a_cap(P, a):
    h = P["head"]
    c = M(a, "cap", a["color"], 0.6)
    back = a.get("backwards", False)
    cyl("CapCrown", 0.7, 0.42, (0, 0.04, HZ + 0.72), c, h, bevel=0.18)
    box("CapBrim", (1.15, 0.75, 0.08), (0, 0.82 if back else -0.82, HZ + 0.56), M(a, "capbrim", a.get("brim", a["color"]), 0.6), h,
        bevel=0.03, rot=(6 if back else -6, 0, 0))
    sphere("CapButton", 0.08, (0, 0.04, HZ + 0.95), c, h)


def a_hair_tie(P, a):
    h = P["head"]
    x, y, z = a.get("at", (0, 0.72, HZ + 0.72))
    torus("HairTie", a.get("r", 0.2), 0.06, (x, y, z), M(a, "hairtie", a["color"], 0.5), h, rot=a.get("rot", (70, 0, 0)), segs=(20, 6))


def a_gold_glove(P, a):
    core.EXTRAS["gold_glove"](P["torso"], P["head"])


def a_hero_emblem(P, a):
    """Round glowing chest emblem (no letters): a sun disc in a gold ring."""
    t = P["torso"]
    cyl("HeroEmblem", 0.28, 0.08, (0, -0.68, 3.42), fixed("emblem", a.get("color", "#fff2b0"), 0.25, 0.5, emit=a.get("emit", "#ffc93a"), es=1.8),
        t, axis="Y", segs=32, bevel=0.02)
    torus("HeroEmblemRing", 0.38, 0.05, (0, -0.68, 3.42), fixed("emblemring", a.get("ring", "#e9ac2a"), 0.25, 0.85), t, rot=(90, 0, 0), segs=(36, 6))


def a_lanyard(P, a):
    t = P["torso"]
    strap = fixed("lanyard", a.get("color", "#2f7a8a"), 0.6)
    for sx in (-1, 1):
        box(f"Lanyard{sx}", (0.08, 0.06, 0.9), (sx * 0.28, -0.53, 3.55), strap, t, bevel=0.02, rot=(0, sx * -14, 0))
    box("IDBadge", (0.42, 0.05, 0.55), (0, -0.56, 3.0), fixed("idcard", "#f4f4f2", 0.4), t, bevel=0.04)


def a_tall_hat(P, a):
    h = P["head"]
    c = fixed("tophat", a["color"], 0.5)
    cyl("HatCrown", 0.52, 1.0, (0, 0.04, HZ + 1.15), c, h, bevel=0.08)
    cyl("HatBrim", 0.88, 0.07, (0, 0.04, HZ + 0.66), c, h, bevel=0.03)
    cyl("HatBand", 0.54, 0.18, (0, 0.04, HZ + 0.78), fixed("hatband", a.get("band", "#b3263a"), 0.6), h, bevel=0.02)


def a_red_nose(P, a):
    """Cold-red nose tip (Wren)."""
    sphere("RedNose", 0.09, (0, -0.63, HZ - 0.05), fixed("rednose", a.get("color", "#e8645a"), 0.5), P["head"], scale=(1.1, 0.5, 0.9), segs=10)


ACCESSORIES = {"core": a_core, "headphones_neck": a_headphones_neck, "headphones_head": a_headphones_head, "scarf": a_scarf,
               "badge": a_badge, "backpack": a_backpack, "shades_up": a_glasses3d, "crown_cardboard": a_crown_cardboard,
               "bonnet": a_bonnet, "pacifier": a_pacifier, "rain_cloud": a_rain_cloud, "pencil": a_pencil, "moths": a_moths,
               "wrist_string": a_wrist_string, "whistle": a_whistle, "beanie": a_beanie, "bucket_hat": a_bucket_hat, "cap": a_cap,
               "hair_tie": a_hair_tie, "gold_glove": a_gold_glove, "hero_emblem": a_hero_emblem, "lanyard": a_lanyard,
               "tall_hat": a_tall_hat, "red_nose": a_red_nose, "bracelet": a_bracelet}


# ------------------------------------------------------------------ hair
EC, ER = core.EC, core.ER


def _base(extra=None, back=True):
    B = [("ball", tuple(2 * r * 0.97 for r in ER), EC, None)]
    if back:
        B.append(("ball", (1.34, 0.72, 1.0), (0, 0.32, HZ + 0.12), None))
    return B + (extra or [])


def locks_cast(style, o):
    """New lock styles. o = hair options from the JSON (e.g. part side, height)."""
    S, Z = [], HZ
    B = None
    if style == "spiky_hero":  # Kai (concept): big chunky white spikes, heavy layered fringe, crown fanning up/back
        W0 = o.get("w", 1.0)
        for i, a0 in enumerate((-56, -30, -4, 22, 48)):  # fringe: heavy clumps from the crown, flicking over the brow
            S.append(dict(lk([A(a0 * 0.5 + 180, Z + 0.95, 0.0, 0.25), A(a0 * 0.85, Z + 0.86, 0.14), A(a0 + 4, Z + 0.55, 0.2),
                              A(a0 + 18 * (1 if i % 2 else -0.6), Z + 0.3 + 0.07 * (i % 2), 0.32)], w=0.78 * W0, t=0.46 * W0), tip=0.08))
        for a0 in (-25, 20, 65, -70, 110, -115):  # top spikes standing up, chunky
            S.append(dict(lk([A(a0, Z + 0.82, 0.0, 0.5), A(a0, Z + 1.0, 0.3, 0.45), A(a0 + 10, Z + 1.18, 0.78, 0.45)], w=0.86 * W0, t=0.5 * W0, n=12), tip=0.06))
        for a0 in (150, 180, 210, 245):  # crown: up and back
            S.append(dict(lk([A(a0, Z + 0.74, 0.0, 0.55), A(a0, Z + 0.96, 0.22), A(a0, Z + 1.1, 0.58), A(a0 + 12, Z + 1.18, 0.95)],
                             w=0.8 * W0, t=0.48 * W0), tip=0.06))
        for a0 in (78, -78, 112, -112, 150, 180, 210):  # sides / nape: down and flicking out
            S.append(dict(lk([A(a0, Z + 0.8, 0.02), A(a0, Z + 0.36, 0.1), A(a0 + (16 if 0 < a0 < 180 else -16), Z - 0.04, 0.34)],
                             w=0.66 * W0, t=0.4 * W0), tip=0.08))
    elif style == "swept_up":  # Benji / Brock: front swept up and back, standing spikes, short sides
        hgt = o.get("height", 1.0)
        for i, a0 in enumerate((-56, -34, -12, 10, 32, 54)):
            S.append(lk([A(a0, Z + 0.46, 0.02), A(a0 * 0.9, Z + 0.78, 0.16 * hgt), A(a0 * 0.6, Z + 1.0, 0.42 * hgt, 0.45),
                         A(a0 * 0.4 + (180 if abs(a0) < 30 else 0), Z + 1.05, 0.75 * hgt, 0.15)], w=0.56))
        for a0 in (-80, 80, -40, 40, 0):
            S.append(lk([A(a0 + 180, Z + 0.7, 0.0, 0.45), A(a0 + 180, Z + 0.95, 0.25), A(a0 + 180, Z + 1.08, 0.6 * hgt)], w=0.52, n=10))
        for a0 in (90, -90, 125, -125, 160, 200, 235):
            S.append(lk([A(a0, Z + 0.72, 0.02), A(a0, Z + 0.35, 0.05), A(a0, Z + 0.05, 0.1)], w=0.5))
    elif style == "windswept":  # Jax: everything blown straight back, long tips trailing behind
        for i, a0 in enumerate((-60, -36, -12, 12, 36, 60)):
            S.append(lk([A(a0, Z + 0.5, 0.02), A(a0 * 0.85, Z + 0.86, 0.14), A(a0 * 0.6 + 180, Z + 0.95, 0.3, 0.45),
                         A(a0 * 0.5 + 180, Z + 0.95, 0.75, 0.7), A(a0 * 0.4 + 180, Z + 0.9, 1.15, 0.8)], w=0.5, n=16))
        for a0 in (90, -90, 120, -120):
            S.append(lk([A(a0, Z + 0.7, 0.02), A(a0 + (40 if a0 > 0 else -40), Z + 0.6, 0.2), A(a0 + (65 if a0 > 0 else -65), Z + 0.55, 0.65)], w=0.42))
        for a0 in (150, 180, 210):
            S.append(lk([A(a0, Z + 0.6, 0.02), A(a0, Z + 0.4, 0.15), A(a0, Z + 0.3, 0.6)], w=0.46))
    elif style == "side_bun":  # Mia: teal, shaved on her right side, swept left, bun on top
        for i, a0 in enumerate((-30, -10, 10, 30, 50)):
            S.append(lk([A(a0 - 30, Z + 0.95, 0.0, 0.3), A(a0, Z + 0.7, 0.06), A(a0 + 30, Z + 0.45, 0.1), A(a0 + 50, Z + 0.25, 0.16)], w=0.52))
        for a0 in (70, 100, 130, 160, 190):
            S.append(lk([A(a0, Z + 0.85, 0.02), A(a0, Z + 0.45, 0.06), A(a0 + 6, Z + 0.1, 0.12)], w=0.5))
        B = _base([("ball", (0.72, 0.72, 0.62), (0.05, 0.25, Z + 1.12), None)])
        B[0] = ("ball", (1.36, 1.45, 0.95), (0.03, 0.12, Z + 0.42), None)  # tighter on the shaved side
    elif style == "messy_fringe":  # Otto: thick messy fringe falling over the brow, tufts everywhere
        for i, a0 in enumerate((-55, -30, -8, 14, 36, 58)):
            S.append(lk([A(a0 * 0.4, Z + 0.98, 0.04), A(a0, Z + 0.66, 0.12), A(a0 + 6 * (-1) ** i, Z + 0.3, 0.16),
                         A(a0 + 12 * (-1) ** i, Z + 0.16, 0.24)], w=0.56))
        for a0 in (70, -70, 105, -105, 140, -140, 180):
            S.append(lk([A(a0, Z + 0.85, 0.02), A(a0, Z + 0.95, 0.25), A(a0 + 15, Z + 0.9, 0.5)], w=0.52, n=10))
        for a0 in (90, -90, 150, 210):
            S.append(lk([A(a0, Z + 0.7, 0.02), A(a0, Z + 0.3, 0.07), A(a0 + 10, Z - 0.02, 0.2)], w=0.48))
    elif style == "swoop_eye":  # Theo: tousled, a long swoop down over his right eye
        for i, a0 in enumerate((-70, -50, -30, -10)):
            S.append(lk([A(a0 + 150, Z + 0.95, 0.0, 0.3), A(a0 + 25, Z + 0.78, 0.08), A(a0, Z + 0.42, 0.12), A(a0 - 8, Z + 0.1 + 0.04 * i, 0.18)], w=0.56))
        for a0 in (12, 34, 56):
            S.append(lk([A(a0 - 40, Z + 0.95, 0.04), A(a0, Z + 0.7, 0.1), A(a0 + 22, Z + 0.52, 0.2)], w=0.5))
        for a0 in (80, 110, 140, 170, 200, 230, 260, -95):
            S.append(lk([A(a0, Z + 0.88, 0.02), A(a0, Z + 1.0, 0.18), A(a0 + 12, Z + 0.95, 0.38), A(a0 + 18, Z + 0.7, 0.42)], w=0.52))
    elif style == "tuft":  # Pip: short crop + ONE tall red spike tuft on top
        hgt = o.get("height", 1.0)
        for a0 in range(0, 360, 30):
            S.append(lk([A(a0, Z + 0.82, 0.02), A(a0, Z + 0.45, 0.05), A(a0 + 8, Z + 0.25, 0.1)], w=0.48, n=10))
        for k, (dx, dy, tilt) in enumerate(((0, 0, 0), (-0.14, 0.08, -0.12), (0.14, 0.06, 0.12))):
            S.append(dict(pts=[(dx, -0.05 + dy, Z + 0.92), (dx * 1.2, 0.0 + dy, Z + 1.35 * hgt), (dx * 1.5 + tilt, 0.05 + dy, Z + (1.9 - 0.15 * k) * hgt),
                               (dx * 1.8 + tilt * 2, 0.1 + dy, Z + (2.3 - 0.25 * k) * hgt)], w=0.5 - 0.08 * k, t=0.4 - 0.06 * k, n=14))
    elif style == "topknot":  # Lulu: baby curls + an orange curly top-knot
        for a0 in range(0, 360, 40):
            S.append(lk([A(a0, Z + 0.85, 0.02), A(a0 + 20, Z + 0.55, 0.12), A(a0 + 40, Z + 0.62, 0.16)], w=0.36, n=10))
        B = _base([("ball", (0.62, 0.62, 0.62), (0, 0.0, Z + 1.18), None), ("ball", (0.42, 0.42, 0.42), (0.12, 0.05, Z + 1.48), None)])
    elif style == "buzz_pony":  # Gus: grey buzz cut and a small low ponytail
        B = [("ball", (1.34, 1.42, 0.86), (0, 0.06, Z + 0.46), None), ("ball", (1.32, 0.6, 0.8), (0, 0.34, Z + 0.16), None),
             ("ball", (0.3, 0.3, 0.3), (0, 0.7, Z + 0.25), None), ("ball", (0.28, 0.34, 0.75), (0, 0.8, Z - 0.2), (15, 0, 0))]
        return S, B
    elif style == "high_pony":  # Mom / Kara / sister: sleek, pulled back into a high ponytail
        sleek = o.get("sleek", True)
        for i, a0 in enumerate((-50, -25, 0, 25, 50)):
            S.append(lk([A(a0, Z + 0.5, 0.02), A(a0 * 0.8, Z + 0.85, 0.06), A(a0 * 0.4 + 180, Z + 0.95, 0.05, 0.4)], w=0.6 if sleek else 0.5))
        if o.get("bangs"):
            for i, a0 in enumerate((-40, -15, 10, 35)):
                S.append(lk([A(a0 + 150, Z + 0.86, 0.0, 0.2), A(a0, Z + 0.62, 0.05), A(a0 + 20, Z + 0.36, 0.07), A(a0 + 32, Z + 0.24, 0.1)], w=0.4))
        for sx in (-1, 1):
            S.append(lk([A(sx * 75, Z + 0.7, 0.02), A(sx * 90, Z + 0.4, 0.04), A(sx * 120, Z + 0.55, 0.05)], w=0.5))
        tie = (0.0, 0.62, Z + 1.0)
        L = o.get("length", 1.0)
        for dx, dz, sw in ((0, 0, 0), (-0.12, -0.04, -0.2), (0.12, -0.04, 0.2), (0.05, 0.1, 0.08), (-0.05, -0.12, -0.1)):
            S.append(dict(pts=[(tie[0] + dx * 0.3, tie[1] - 0.15, tie[2] + dz), (tie[0] + dx, tie[1] + 0.32, tie[2] + 0.22 + dz),
                               (tie[0] + dx + sw * 0.4, tie[1] + 0.7, tie[2] - 0.3 * L + dz), (tie[0] + dx + sw * 0.6, tie[1] + 0.72, tie[2] - 1.0 * L),
                               (tie[0] + sw, tie[1] + 0.55, tie[2] - 1.6 * L)], w=0.44, t=0.3, n=16))
    elif style == "bob_streak":  # Nova: black bob, heavy side fringe, one purple streak lock (separate fixed material)
        for i, a0 in enumerate((-55, -32, -10, 12, 34)):
            S.append(lk([A(a0 + 160, Z + 0.95, 0.0, 0.2), A(a0, Z + 0.72, 0.06), A(a0 + 18, Z + 0.4, 0.1), A(a0 + 28, Z + 0.16 - 0.04 * (i % 2), 0.14)], w=0.52))
        for a0 in range(60, 310, 25):
            S.append(lk([A(a0, Z + 0.85, 0.02), A(a0, Z + 0.3, 0.08), A(a0, Z - 0.25, 0.14), A(a0 + (8 if a0 < 180 else -8), Z - 0.42, 0.24)], w=0.52))
    elif style == "side_part":  # Tim: neat side part, volume swept to one side
        for i, a0 in enumerate((-60, -40, -20, 0, 20, 40, 60)):
            S.append(lk([A(-40 + 150, Z + 0.92, 0.0, 0.3), A(a0, Z + 0.86, 0.12), A(a0 + 20, Z + 0.62, 0.12), A(a0 + 30, Z + 0.5, 0.1)], w=0.5))
        for a0 in (85, 120, 150, 180, 210, 240, 270):
            S.append(lk([A(a0, Z + 0.88, 0.02), A(a0, Z + 0.45, 0.06), A(a0, Z + 0.1, 0.08)], w=0.5))
    elif style == "pigtails":
        for i, a0 in enumerate((-40, -15, 10, 35)):
            S.append(lk([A(a0 + 160, Z + 0.9, 0.0, 0.2), A(a0, Z + 0.66, 0.06), A(a0 + 18, Z + 0.38, 0.08), A(a0 + 26, Z + 0.26, 0.12)], w=0.46))
        for a0 in range(70, 300, 30):
            S.append(lk([A(a0, Z + 0.85, 0.02), A(a0, Z + 0.4, 0.07), A(a0, Z + 0.05, 0.1)], w=0.5))
        for sx in (-1, 1):
            tie = (sx * 0.72, 0.25, Z + 0.62)
            for k in range(3):
                S.append(dict(pts=[(tie[0], tie[1], tie[2]), (tie[0] + sx * 0.35, tie[1] + 0.05 * k, tie[2] + 0.12 - 0.08 * k),
                                   (tie[0] + sx * 0.55, tie[1] + 0.1 * k, tie[2] - 0.25), (tie[0] + sx * 0.6, tie[1] + 0.12 * k, tie[2] - 0.7)],
                              w=0.34, t=0.26, n=12))
    elif style == "cloud":  # Wren: fluffy cloud hair (sculpted puffs)
        B = [("ball", (1.5, 1.55, 1.1), (0, 0.1, Z + 0.55), None)]
        for i in range(10):
            a = 2 * math.pi * i / 10
            B.append(("ball", (0.62, 0.62, 0.55), (math.sin(a) * 0.62, 0.1 - math.cos(a) * 0.62, Z + 0.62 + 0.1 * math.sin(2 * a)), None))
        B += [("ball", (0.7, 0.7, 0.6), (x, y, Z + 1.05), None) for x, y in ((-0.25, 0.0), (0.3, 0.15), (0.0, 0.45), (0.05, -0.3))]
        B[0] = ("ball", (1.4, 1.45, 1.0), (0, 0.2, Z + 0.55), None)
        return S, B
    elif style == "curly_big":  # Dax / Leo: big round curls
        B = [("ball", (1.45, 1.5, 0.95), (0, 0.1, Z + 0.55), None), ("ball", (1.35, 0.7, 1.0), (0, 0.38, Z + 0.15), None)]
        rings = [(0.66, Z + 0.45, 12), (0.6, Z + 0.78, 11), (0.38, Z + 1.0, 7), (0.0, Z + 1.12, 1)]
        for r, z, n in rings:
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * (z > Z + 0.6)) / n
                if r > 0.5 and abs(math.degrees(a) % 360 - 0) < 40 and z < Z + 0.6:
                    continue  # keep the brow clear
                B.append(("ball", (0.42, 0.42, 0.42), (math.sin(a) * r, 0.1 - math.cos(a) * r, z), None))
        return S, B
    elif style == "mohawk_soft":
        for k in range(7):
            y = -0.6 + 0.22 * k
            S.append(dict(pts=[_s(0, y, Z + 0.9), (0, y, Z + 1.3), (0, y + 0.1, Z + 1.6 - 0.04 * abs(k - 3))], w=0.46, t=0.3, n=10))
        B = [("ball", (1.3, 1.38, 0.7), (0, 0.06, Z + 0.52), None)]
    elif style == "braids":  # two long braids
        for i, a0 in enumerate((-30, -10, 10, 30)):
            S.append(lk([A(a0 * 0.3 + 180, Z + 0.95, 0.0, 0.2), A(a0, Z + 0.7, 0.05), A(a0 * 2.5, Z + 0.45, 0.07)], w=0.5))
        for sx in (-1, 1):
            for k in range(6):
                sphere_pts = (sx * 0.62, 0.15, Z + 0.1 - 0.28 * k)
                B = B or _base()
                B.append(("ball", (0.3, 0.3, 0.34), sphere_pts, None))
    return S, B


def _s(x, y, z):
    return core._snap(x, y, z, 0.0)


def hair(spec, P):
    """Build hair. Core styles go through the core builder; new styles through locks_cast."""
    h = spec.get("hair", {})
    style = h.get("style", "short")
    color = spec.get("wear", {}).get("hair", "#4a2c1d")
    head = P["head"]
    if style in hair_natural.STYLES:  # v2: natural avatar-shop hair (matte, hugs the head)
        hair_natural.build(style, h, mat("hair", color, 0.78), head)
        if h.get("hat"):
            hat(h["hat"], head, h)
        return
    m = mat("hair", color, 0.42)
    if style in CORE_HAIR:
        core.hair(style, m, head)
    else:
        L, B = locks_cast(style, h)
        if B is None:
            B = _base()
        sculpt("Hair", B, m, head, voxel=0.035 if style in ("curly_big", "cloud", "topknot") else 0.04,
               smooth=8 if style in ("curly_big", "cloud") else 28)
        if L:
            strands("HairLocks", L, m, head, center=(0, 0.04, HZ + 0.1))
    if h.get("streak"):  # one dyed lock in a fixed colour (Nova)
        Z = HZ
        sm = fixed("streak", h["streak"], 0.35)
        strands("HairStreak", [lk([A(-20 + 160, Z + 0.97, 0.0, 0.2), A(-28, Z + 0.74, 0.1), A(-12, Z + 0.42, 0.14), A(-4, Z + 0.15, 0.18)], w=0.36)],
                sm, head, center=(0, 0.04, HZ + 0.1))


def hat(kind, head, h):
    """Hats over natural hair (same shapes as the core hats in build_assets.hair)."""
    z = HZ
    acc = mat("acc", h.get("hat_color", "#f2f2f2"), 0.6)
    if kind == "sweatband":
        torus("Sweatband", 0.7, 0.1, (0, 0, z + 0.45), acc, head, rot=(0, 0, 0))
    elif kind == "guard_cap":
        cm = mat("acc", "#26324d", 0.6)
        cyl("CapCrown", 0.74, 0.5, (0, 0.02, z + 0.8), cm, head, bevel=0.15)
        box("CapBrim", (1.25, 0.8, 0.08), (0, -0.88, z + 0.6), cm, head, bevel=0.03, rot=(-8, 0, 0))
        box("CapBadge", (0.28, 0.06, 0.24), (0, -0.73, z + 0.82), mat("badge", "#f2c230", 0.3, 0.6), head, bevel=0.02)
    elif kind == "ball_cap":
        cyl("CapCrown", 0.74, 0.44, (0, 0.04, z + 0.74), acc, head, bevel=0.18)
        box("CapBrim", (1.15, 0.75, 0.08), (0, -0.86, z + 0.58), acc, head, bevel=0.03, rot=(-6, 0, 0))
    elif kind == "fedora":
        cyl("HatCrown", 0.62, 0.55, (0, 0.02, z + 0.97), acc, head, bevel=0.15, radius2=0.54)
        cyl("HatBrim", 1.0, 0.08, (0, 0.02, z + 0.72), acc, head, bevel=0.03)
        cyl("HatBand", 0.64, 0.14, (0, 0.02, z + 0.8), mat("band", "#2a1d14", 0.6), head, bevel=0.02)


# ------------------------------------------------------------------ whole character
def build(spec, out_path):
    r6.reset()
    P = body(spec["id"], _merged(spec))
    b = spec["build"]
    for g in b.get("garments", []):
        GARMENTS[g["type"]](P, g)
    hair(_merged(spec), P)
    for a in b.get("accessories", []):
        ACCESSORIES[a["type"]](P, a)
    P["root"].scale = (b.get("scale", 1.0),) * 3
    r6.export(out_path)


def _merged(spec):
    b = dict(spec["build"])
    b["wear"] = spec.get("wear") or {}
    return b


# ------------------------------------------------------------------ props (held items, built separately)
def prop(name, out_path):
    """Hand props: origin at the grip. Built Z-up, front -Y; attach with "rot": [0,0,0] and an offset near the hand."""
    r6.reset()
    root = empty(name)
    if name == "mug":
        cyl("Mug", 0.26, 0.5, (0, -0.5, 0), fixed("mug", "#f3efe6", 0.4), root, bevel=0.04)
        cyl("Coffee", 0.22, 0.02, (0, -0.5, 0.24), fixed("coffee", "#6b4630", 0.3), root, bevel=0.0)
        torus("MugHandle", 0.14, 0.04, (0.28, -0.5, 0), fixed("mug", "#f3efe6", 0.4), root, rot=(90, 0, 0), segs=(16, 6))
    elif name == "toast":
        box("Toast", (0.55, 0.1, 0.6), (0, -0.55, 0.15), fixed("toast", "#d9a25a", 0.8), root, bevel=0.06)
        box("ToastCrust", (0.6, 0.08, 0.65), (0, -0.52, 0.15), fixed("crust", "#9c5f2a", 0.8), root, bevel=0.06)
    elif name == "broccoli":
        cyl("Stalk", 0.08, 0.5, (0, -0.5, 0.1), fixed("stalk", "#8cc46a", 0.7), root, segs=10, bevel=0.0)
        for i, (x, z) in enumerate(((0, 0.5), (-0.14, 0.42), (0.14, 0.42), (0, 0.62))):
            sphere(f"Floret{i}", 0.17, (x, -0.5, z), fixed("floret", "#3f8f3a", 0.9), root, segs=10)
    elif name == "tissue":
        sculpt("Tissue", [("box", (0.4, 0.08, 0.45), (0, -0.55, 0.2), (0, 10, 5)), ("ball", (0.3, 0.15, 0.25), (0.05, -0.55, 0.45), None)],
               fixed("tissue", "#f7f7f7", 0.9), root, voxel=0.03, smooth=4, decimate=0.5)
    elif name == "measuring_stick":
        box("Stick", (0.12, 0.08, 3.2), (0, -0.5, 0.9), fixed("stick", "#e8c26a", 0.6), root, bevel=0.02)
        for i in range(12):
            box(f"Tick{i}", (0.14, 0.09, 0.03), (0, -0.5, -0.5 + 0.25 * i), fixed("tick", "#3a2a1a", 0.6), root, bevel=0.0)
    elif name == "stop_paddle":  # crossing guard paddle: red octagon, plain white border, no text
        cyl("PaddlePole", 0.05, 1.6, (0, -0.4, 0.5), fixed("pole", "#c9ccd2", 0.3, 0.8), root, segs=10, bevel=0.0)
        cyl("Paddle", 0.55, 0.06, (0, -0.4, 1.55), fixed("paddle", "#d9302a", 0.5), root, axis="Y", segs=8, bevel=0.01, rot=(0, 22.5, 0))
        cyl("PaddleRim", 0.6, 0.04, (0, -0.38, 1.55), fixed("paddlerim", "#f4f4f2", 0.5), root, axis="Y", segs=8, bevel=0.01, rot=(0, 22.5, 0))
    elif name == "cupcake":
        cyl("CupcakeCup", 0.2, 0.22, (0, -0.5, 0.05), fixed("cup", "#6fb8ff", 0.6), root, radius2=0.25, bevel=0.02)
        sphere("Frosting", 0.24, (0, -0.5, 0.25), fixed("frosting", "#fff1f4", 0.6), root, scale=(1, 1, 0.7))
        cyl("Candle", 0.03, 0.2, (0, -0.5, 0.46), fixed("candle", "#ffd24a", 0.5), root, segs=8, bevel=0.0)
    elif name in STORY_PROPS:
        STORY_PROPS[name](root)
    r6.export(out_path)


# ------------------------------------------------------------------ story props ('Mom Picks Your Power'): no text, no logos
def _jacket(root, col, s=1.0, collar2=None):
    """Puffy zip jacket laid out flat (held up, thrown, flying): quilted body, two sleeves, collar, zip. Origin = centre."""
    c, d = fixed("jacket_" + col[1:], col, 0.55), fixed("jacket_d_" + col[1:], shade(col, -0.18), 0.6)
    for i in range(4):  # quilted puff bands
        box(f"JPuff{i}", (2.0 * s, 0.7 * s, 0.5 * s), (0, 0, (-0.75 + i * 0.5) * s), c, root, bevel=0.22 * s)
    for sx in (-1, 1):
        box(f"JSleeve{sx}", (0.75 * s, 0.6 * s, 1.7 * s), (sx * 1.35 * s, 0, -0.1 * s), c, root, bevel=0.22 * s, rot=(0, sx * 28, 0))
        box(f"JCuff{sx}", (0.62 * s, 0.5 * s, 0.25 * s), (sx * 1.78 * s, 0, -0.82 * s), d, root, bevel=0.08 * s, rot=(0, sx * 28, 0))
    box("JCollar", (1.3 * s, 0.75 * s, 0.35 * s), (0, 0, 1.05 * s), d, root, bevel=0.12 * s)
    if collar2:
        box("JCollarIn", (1.0 * s, 0.6 * s, 0.25 * s), (0, -0.05 * s, 1.3 * s), fixed("jacket_" + collar2[1:], collar2, 0.55), root, bevel=0.08 * s)
    box("JZip", (0.08 * s, 0.1 * s, 1.9 * s), (0, -0.37 * s, 0), fixed("zip", "#d9dde3", 0.3, 0.8), root, bevel=0.0)
    box("JZipPull", (0.16 * s, 0.08 * s, 0.26 * s), (0, -0.42 * s, 0.75 * s), fixed("zip", "#d9dde3", 0.3, 0.8), root, bevel=0.03 * s)


def p_jacket(root):
    _jacket(root, "#ff8a1e", collar2="#2fa36b")


def p_jacket_green(root):
    _jacket(root, "#2fa36b", collar2="#3f6fd8")


def p_jacket_blue(root):
    _jacket(root, "#3f6fd8", collar2="#ffcf4a")


def p_pickle(root, jacket=False):
    """Pickle the dog: scruffy grey mutt, floppy ears, stubby tail. Faces -Y (towards the camera in Three.js), ~2.2 studs tall."""
    fur, fur2 = fixed("dogfur", "#8f939b", 0.95), fixed("dogfur2", "#c9ccd2", 0.95)
    sculpt("DogBody", [("box", (1.2, 2.2, 1.0), (0, 0.2, 1.1), None), ("ball", (1.1, 0.9, 1.0), (0, -0.7, 1.2), None)], fur, root, voxel=0.06, smooth=6)
    for sx in (-1, 1):
        for sy in (-0.6, 0.9):
            box(f"DogLeg{sx}{sy}", (0.34, 0.34, 0.8), (sx * 0.38, sy, 0.4), fur, root, bevel=0.1)
            box(f"DogPaw{sx}{sy}", (0.38, 0.44, 0.16), (sx * 0.38, sy - 0.05, 0.08), fur2, root, bevel=0.06)
    sculpt("DogHead", [("ball", (1.1, 1.0, 1.0), (0, -1.25, 1.95), None), ("box", (0.6, 0.7, 0.5), (0, -1.75, 1.8), None)], fur, root, voxel=0.05, smooth=6)
    box("DogMuzzle", (0.55, 0.3, 0.4), (0, -2.0, 1.78), fur2, root, bevel=0.12)
    sphere("DogNose", 0.12, (0, -2.16, 1.9), fixed("dognose", "#1b1c22", 0.3), root, segs=8)
    for sx in (-1, 1):
        sphere(f"DogEye{sx}", 0.09, (sx * 0.24, -1.72, 2.15), fixed("dogeye", "#1b1c22", 0.2), root, segs=8)
        sphere(f"DogEyeShine{sx}", 0.03, (sx * 0.22, -1.8, 2.19), fixed("dogshine", "#ffffff", 0.2), root, segs=6)
        box(f"DogEar{sx}", (0.28, 0.45, 0.75), (sx * 0.55, -1.2, 1.85), fixed("dogear", "#6b6f77", 0.95), root, bevel=0.1, rot=(0, sx * -18, 0))
    box("DogTail", (0.2, 0.7, 0.2), (0, 1.35, 1.55), fur, root, bevel=0.08, rot=(-40, 0, 0))
    box("DogTongue", (0.2, 0.08, 0.25), (0, -2.12, 1.55), fixed("dogtongue", "#e8707a", 0.5), root, bevel=0.04)
    if jacket:  # tiny orange dog jacket
        j = fixed("jacket_ff8a1e", "#ff8a1e", 0.55)
        box("DogJacket", (1.32, 1.6, 0.85), (0, 0.15, 1.35), j, root, bevel=0.25)
        box("DogJacketCollar", (1.0, 0.3, 0.5), (0, -0.7, 1.55), fixed("jacket_d_ff8a1e", shade("#ff8a1e", -0.18), 0.6), root, bevel=0.1)


def p_pickle_jacket(root):
    p_pickle(root, jacket=True)


def p_snowman(root, jacket=False, summer=False):
    """Snowman: three snowballs, coal eyes + smile, carrot nose, stick arms. Variants: in the orange jacket; summer (jacket,
    sunglasses, popsicle). ~6.5 studs tall, faces -Y."""
    sn = fixed("snowball", "#f7fbff", 0.7)
    sphere("SnowBase", 1.5, (0, 0, 1.35), sn, root, segs=18)
    sphere("SnowMid", 1.15, (0, 0, 3.35), sn, root, segs=18)
    sphere("SnowHead", 0.85, (0, 0, 4.95), sn, root, segs=16)
    coal = fixed("coal", "#1b1c22", 0.4)
    for sx in (-1, 1):
        sphere(f"SnowEye{sx}", 0.1, (sx * 0.3, -0.76, 5.15), coal, root, segs=8)
    for i in range(5):
        a = math.radians(-50 + i * 25)
        sphere(f"SnowSmile{i}", 0.065, (math.sin(a) * 0.42, -0.8, 4.78 - math.cos(a) * 0.18 + 0.18), coal, root, segs=6)
    cyl("Carrot", 0.12, 0.7, (0, -1.1, 4.98), fixed("carrot", "#ff8a1e", 0.6), root, axis="Y", segs=8, bevel=0.0, radius2=0.01, rot=(0, 0, 0))
    stick = fixed("stick", "#6b4a2e", 0.9)
    for sx in (-1, 1):
        box(f"SnowArm{sx}", (1.6, 0.12, 0.12), (sx * 1.75, 0, 3.75), stick, root, bevel=0.0, rot=(0, sx * -25, 0))
        box(f"SnowTwig{sx}", (0.5, 0.08, 0.08), (sx * 2.4, 0, 4.25), stick, root, bevel=0.0, rot=(0, sx * -70, 0))
    if not jacket:
        for i in range(3):
            sphere(f"SnowButton{i}", 0.09, (0, -1.1, 3.0 + i * 0.35), coal, root, segs=6)
    if jacket or summer:
        j, jd = fixed("jacket_ff8a1e", "#ff8a1e", 0.55), fixed("jacket_d_ff8a1e", shade("#ff8a1e", -0.18), 0.6)
        sphere("SnowJacket", 1.22, (0, 0, 3.35), j, root, segs=16, scale=(1, 1, 1.05))
        torus("SnowJacketCollar", 0.72, 0.2, (0, 0, 4.25), jd, root, segs=(24, 8))
        box("SnowZip", (0.07, 0.08, 1.9), (0, -1.24, 3.35), fixed("zip", "#d9dde3", 0.3, 0.8), root, bevel=0.0)
    if summer:
        g = fixed("shades", "#15171c", 0.2, 0.3)
        for sx in (-1, 1):
            box(f"Shade{sx}", (0.42, 0.08, 0.3), (sx * 0.3, -0.82, 5.15), g, root, bevel=0.06)
        box("ShadeBridge", (0.25, 0.06, 0.06), (0, -0.84, 5.2), g, root, bevel=0.0)
        cyl("PopStick", 0.04, 0.5, (1.9, -0.4, 3.5), fixed("popstick", "#e8c98a", 0.8), root, segs=6, bevel=0.0)
        box("Popsicle", (0.36, 0.2, 0.65), (1.9, -0.4, 4.0), fixed("popsicle", "#ff6b5a", 0.5), root, bevel=0.12)


def p_snowman_jacket(root):
    p_snowman(root, jacket=True)


def p_snowman_summer(root):
    p_snowman(root, jacket=True, summer=True)


def p_cricket(root):
    """A small green cricket (scaled up so it reads on stage: ~0.6 studs long)."""
    g, gd = fixed("cricket", "#5fae3a", 0.5), fixed("cricket_d", "#3f7f2a", 0.5)
    sphere("CricketBody", 0.18, (0, 0.05, 0.22), g, root, segs=10, scale=(0.8, 1.8, 0.8))
    sphere("CricketHead", 0.12, (0, -0.32, 0.27), g, root, segs=10)
    for sx in (-1, 1):
        sphere(f"CricketEye{sx}", 0.04, (sx * 0.08, -0.4, 0.33), fixed("coal", "#1b1c22", 0.4), root, segs=6)
        box(f"CricketLeg{sx}", (0.04, 0.42, 0.04), (sx * 0.17, 0.25, 0.2), gd, root, bevel=0.0, rot=(-35, 0, sx * 10))
        box(f"CricketAntenna{sx}", (0.02, 0.4, 0.02), (sx * 0.05, -0.6, 0.38), gd, root, bevel=0.0, rot=(25, 0, sx * 20))


def p_power_card(root):
    """Glowing power card (held up by a mom): gold-rimmed card with a star icon. Hand prop, grip at the bottom edge."""
    box("Card", (0.9, 0.06, 1.25), (0, -0.55, 0.65), fixed("card", "#fff3c4", 0.3, emit="#ffd25a", es=2.2), root, bevel=0.05)
    box("CardRim", (1.0, 0.05, 1.35), (0, -0.52, 0.65), fixed("cardrim", "#e8b84a", 0.3, 0.8), root, bevel=0.05)
    star("CardStar", 0.32, 0.14, 0.05, (0, -0.6, 0.65), fixed("cardstar", "#ffffff", 0.2, emit="#fff6dc", es=4.0), root)


def p_dodgeball(root):
    sphere("Dodgeball", 0.55, (0, 0, 0), fixed("dodgeball", "#e8453a", 0.5), root, segs=16)
    torus("DodgeballSeam", 0.55, 0.03, (0, 0, 0), fixed("dodgeseam", "#b8322a", 0.5), root, segs=(24, 4))


def p_trash_can(root):
    """Curbside bin (lid is a separate prop, trash_lid, so it can slam)."""
    m = fixed("bin_metal", "#8f99a6", 0.35, 0.7)
    cyl("Bin", 1.0, 2.6, (0, 0, 1.3), m, root, segs=16, bevel=0.0, radius2=0.9)
    for z in (0.5, 1.3, 2.1):
        torus("BinRib", 0.97, 0.05, (0, 0, z), fixed("bin_rib", "#6f7884", 0.4, 0.7), root, segs=(24, 4))
    for i in range(3):  # jacket sleeves poking out of the top
        box(f"BinJacket{i}", (0.6, 0.4, 0.8), (-0.4 + i * 0.4, 0, 2.6), fixed("jacket_ff8a1e", "#ff8a1e", 0.55), root, bevel=0.15, rot=(0, -20 + i * 20, 0))


def p_trash_lid(root):
    m = fixed("bin_metal", "#8f99a6", 0.35, 0.7)
    cyl("BinLid", 1.08, 0.2, (0, 0, 0.1), m, root, segs=16, bevel=0.0)
    cyl("BinLidTop", 0.6, 0.15, (0, 0, 0.27), m, root, segs=16, bevel=0.0, radius2=0.5)
    box("BinHandle", (0.6, 0.12, 0.12), (0, 0, 0.42), fixed("bin_rib", "#6f7884", 0.4, 0.7), root, bevel=0.03)


def p_jungle_gym(root):
    """Climbing frame Otto lifts one-handed: bright bars, a roof panel and a little platform. Origin = bottom centre."""
    bar = fixed("gymbar", "#2f7fb8", 0.4, 0.3)
    bar2 = fixed("gymbar2", "#f2b33d", 0.4, 0.3)
    W, D, H = 6.0, 4.0, 4.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"GymPost{sx}{sy}", (0.25, 0.25, H), (sx * W / 2, sy * D / 2, H / 2), bar, root, bevel=0.06)
    for z in (1.5, 3.0, H):
        for sy in (-1, 1):
            box("GymRail", (W, 0.18, 0.18), (0, sy * D / 2, z), bar2 if z < H else bar, root, bevel=0.05)
        for sx in (-1, 1):
            box("GymRail", (0.18, D, 0.18), (sx * W / 2, 0, z), bar2 if z < H else bar, root, bevel=0.05)
    for i in range(1, 5):
        box("GymRung", (0.16, D, 0.16), (-W / 2 + i * W / 5, 0, H), bar2, root, bevel=0.04)
    box("GymDeck", (W / 2, D, 0.2), (W / 4, 0, 3.0), fixed("gymdeck", "#e0453a", 0.6), root, bevel=0.05)


def p_bus_school(root):
    """Town bus (plain, no text): Otto lifts it on Power Day."""
    paint = fixed("buspaint", "#ffc23a", 0.4)
    box("BusBody", (3.8, 14.0, 4.0), (0, 0, 2.6), paint, root, bevel=0.35)
    box("BusStripe", (3.86, 13.6, 0.35), (0, 0, 1.4), fixed("busstripe", "#1d2026", 0.5), root, bevel=0.1)
    win = fixed("buswin", "#9fd4f0", 0.1, 0.2)
    for sx in (-1, 1):
        for k in range(5):
            box("BusWin", (0.1, 2.0, 1.4), (sx * 1.92, -5.0 + k * 2.5, 3.3), win, root, bevel=0.0)
    box("BusWindshield", (3.3, 0.1, 1.8), (0, -7.02, 3.3), win, root, bevel=0.0)
    for sy in (-4.6, 4.4):
        for sx in (-1.7, 1.7):
            cyl("BusWheel", 0.8, 0.5, (sx, sy, 0.8), fixed("tyre", "#1d2026", 0.8), root, axis="X", segs=14, bevel=0.0)


def p_snow_pile(root):
    """Snowbank Otto lands in: lumpy pile of snow, ~7 wide, 2.5 high."""
    sculpt("SnowPile", [("ball", (6.5, 4.5, 2.6), (0, 0, 0.6), None), ("ball", (3.5, 3.0, 2.2), (1.6, -0.5, 1.2), None),
                        ("ball", (3.0, 2.6, 2.0), (-1.8, 0.4, 1.0), None)], fixed("snowball", "#f7fbff", 0.7), root, voxel=0.12, smooth=6)


STORY_PROPS = {"snow_pile": p_snow_pile, "jacket": p_jacket, "jacket_green": p_jacket_green, "jacket_blue": p_jacket_blue, "pickle": p_pickle,
               "pickle_jacket": p_pickle_jacket, "snowman": p_snowman, "snowman_jacket": p_snowman_jacket,
               "snowman_summer": p_snowman_summer, "cricket": p_cricket, "power_card": p_power_card, "dodgeball": p_dodgeball,
               "trash_can": p_trash_can, "trash_lid": p_trash_lid, "jungle_gym": p_jungle_gym, "bus_town": p_bus_school}

PROPS = ["mug", "toast", "broccoli", "tissue", "measuring_stick", "stop_paddle", "cupcake"] + list(STORY_PROPS)


def backdrop(out_path):
    """Neutral turnaround studio: a grey cyclorama (floor curving up into a wall), no text."""
    r6.reset()
    root = empty("backdrop")
    m = fixed("cyc", "#c9ccd2", 0.9)
    box("CycFloor", (90, 70, 0.2), (0, -7, -0.08), m, root, bevel=0.0)
    for i in range(8):  # quarter-round sweep from floor to wall
        a0 = math.radians(90 * i / 8)
        a1 = math.radians(90 * (i + 1) / 8)
        R = 8.0
        y = 12 + R * (math.sin(a0) + math.sin(a1)) / 2
        z = R - R * (math.cos(a0) + math.cos(a1)) / 2
        box(f"CycSweep{i}", (60, R * (a1 - a0) + 0.05, 0.2), (0, y, z), m, root, bevel=0.0, rot=(math.degrees((a0 + a1) / 2), 0, 0))
    box("CycWall", (60, 0.2, 40), (0, 20, 28), m, root, bevel=0.0)
    r6.export(out_path)
