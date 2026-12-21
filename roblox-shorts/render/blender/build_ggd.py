"""Sets + story props for "Gold Door, Gray Door" (Roblox style, original, no text, no logos).

    blender -b --factory-startup -P blender/build_ggd.py                       # everything
    blender -b --factory-startup -P blender/build_ggd.py -- square sky_city    # only some
    (or bpyenv/bin/python blender/build_ggd.py -- ...)

Sets (assets/ggd/<set>.glb): square, vision, room, sky_city, cloud_house.
Props (assets/ggd/<prop>.glb): gold_l, gold_r (the Gold Door leaf in two halves, hinge = origin), gray_leaf (hinge = origin),
cloud_door (hinge = origin), crack (a jagged street crack, centre = origin, lies flat), cloud_chunk (a falling lump of
street), cloud_rush (a 160-stud column of cloud puffs for falling shots), rain_rush (rain streaks column), puff (one
cloud puff, Mia's building block), cloud_tower (Mia's half-built tower).

Same conventions as build_p1v4.py: positions written in THREE.JS coordinates through T(x, y, z); every set is built round
the origin with its own floor (shots: "ground": false). Key coordinates the shot generator uses are printed at the end.

Square: stage (top y 0.6) at z -17..-7; GOLD door opening x -8.5..-3.5, GRAY door opening x 3.5..8.5, both at z -12,
y 0.6..9.6. Gold hinge (-8.5, 0.6, -12) leaf towards +x; gray hinge (8.5, 0.6, -12) leaf towards -x. Each doorway is
backed by a glowing portal sheet at z -12.45 (GoldPortal / GrayPortal): anyone walking through the doorway vanishes
into the light. Crowd area z -4..16.
Sky city: cloud street floor y 0 along z +40..-70 (x -7..7), plaza disc r 15 at the origin, cross street at z -28.
Cloud sea at y -9. Cloud house: door opening x -1.5..1.5, y 0..5 in the front wall z -6 (door opens inwards).
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402,F401
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sphere, star, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (town kit: building, tree, lamp, room)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "ggd")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("gg_" + name, col, rough, metal, emit, es)


def puff(name, r, pos, m, root, flat=0.62, segs=8):
    """Soft cloud puff: a flattened low-poly sphere (Three pos)."""
    return sphere(name, r, T(*pos), m, root, scale=(1, 1, flat), segs=segs)


CLOUD = lambda: M("cloud", "#ffffff", 0.95, emit="#fff8f0", es=0.08)  # noqa: E731
CLOUD_P = lambda: M("cloud_pink", "#ffd6e8", 0.95, emit="#ffe4ef", es=0.06)  # noqa: E731
CLOUD_L = lambda: M("cloud_lilac", "#e2d6ff", 0.95, emit="#ece4ff", es=0.06)  # noqa: E731
GOLD = lambda: M("gold", "#e0a630", 0.3, 0.9)  # noqa: E731
GOLDGLOW = lambda: M("goldglow", "#ffe29a", 0.3, 0.2, emit="#ffc44a", es=2.2)  # noqa: E731
PASTEL = ["#f7c6d9", "#d9c8f5", "#c6efe0", "#ffd9b8", "#c8e2ff", "#fff1c8", "#f5d0f0", "#d0f0ff"]


# ------------------------------------------------------------------ the doors (frames are set pieces, leaves are props)
def gold_frame(root, cx, z, y0=0.6):
    g, g2 = GOLD(), M("gold_dark", "#b87a1c", 0.4, 0.6)
    for sx in (-1, 1):
        B(f"GoldPillar{sx}", (1.3, 9.8, 1.4), (cx + sx * 3.15, y0 + 4.9, z), g, root, bevel=0.12)
        B(f"GoldPillarBase{sx}", (1.8, 0.7, 1.9), (cx + sx * 3.15, y0 + 0.35, z), g2, root, bevel=0.1)
        for k in range(4):
            B(f"GoldPillarBand{sx}{k}", (1.45, 0.25, 1.55), (cx + sx * 3.15, y0 + 2.2 + k * 2.2, z), g2, root, bevel=0.06)
    B("GoldLintel", (7.8, 1.0, 1.6), (cx, y0 + 9.6 + 0.5, z), g, root, bevel=0.12)
    # arch crown with a sunburst (rays + a glowing disc)
    torus("GoldArch", 3.4, 0.45, T(cx, y0 + 10.4, z), g, root, rot=(90, 0, 0), segs=(40, 8))
    C("GoldSunDisc", 1.3, 0.5, (cx, y0 + 11.6, z), GOLDGLOW(), root, segs=24).rotation_euler = (math.radians(90), 0, 0)
    for i in range(11):
        a = math.radians(-75 + i * 15)
        L = 2.0 + (i % 2) * 0.8
        B(f"GoldRay{i}", (0.3, L, 0.25), (cx + math.sin(a) * (1.6 + L / 2), y0 + 11.6 + math.cos(a) * (1.6 + L / 2), z + 0.1), GOLDGLOW(), root,
          bevel=0.05, rot=(0, math.degrees(a), 0))
    # glowing trim round the opening
    for sx in (-1, 1):
        B(f"GoldTrim{sx}", (0.18, 9.0, 0.3), (cx + sx * 2.45, y0 + 4.5, z + 0.62), GOLDGLOW(), root, bevel=0.0)
    B("GoldTrimTop", (5.1, 0.18, 0.3), (cx, y0 + 9.05, z + 0.62), GOLDGLOW(), root, bevel=0.0)
    # the portal behind the leaf: warm light
    B("GoldPortal", (5.0, 9.0, 0.1), (cx, y0 + 4.5, z - 0.45), M("goldportal", "#fff0c0", 0.5, emit="#ffd060", es=3.0), root, bevel=0.0)
    B("GoldBack", (5.6, 9.6, 0.4), (cx, y0 + 4.8, z - 0.75), g2, root, bevel=0.05)


def gray_frame(root, cx, z, y0=0.6):
    st, st2 = M("stone_gray", "#6a6f78", 0.9), M("stone_gray_d", "#555a63", 0.9)
    rnd = random.Random(5)
    for sx in (-1, 1):  # rough stacked stone blocks
        for k in range(6):
            w = 1.5 + rnd.uniform(-0.15, 0.15)
            B(f"GrayBlock{sx}{k}", (w, 1.6, 1.5), (cx + sx * 3.25 + rnd.uniform(-0.08, 0.08), y0 + 0.8 + k * 1.63, z), st if k % 2 else st2, root, bevel=0.18)
    for k in range(5):
        B(f"GrayLintel{k}", (1.7, 1.3, 1.6), (cx - 3.4 + k * 1.7, y0 + 10.4, z), st2 if k % 2 else st, root, bevel=0.18)
    B("GrayKey", (1.3, 1.9, 1.8), (cx, y0 + 11.0, z), M("stone_key", "#7c818b", 0.85), root, bevel=0.2)
    torus("GrayRing", 0.5, 0.1, T(cx, y0 + 11.0, z + 0.95), M("stone_ring", "#b9c6dc", 0.6, emit="#9fb8e8", es=0.6), root, rot=(90, 0, 0), segs=(24, 6))
    # cool mist glowing round the gaps of the closed door (a faint line round the opening)
    mist = M("graymist", "#dfe8ff", 0.5, emit="#a8c0ff", es=1.4)
    for sx in (-1, 1):
        B(f"GrayGlow{sx}", (0.12, 9.0, 0.2), (cx + sx * 2.52, y0 + 4.5, z + 0.5), mist, root, bevel=0.0)
    B("GrayGlowTop", (5.1, 0.12, 0.2), (cx, y0 + 9.05, z + 0.5), mist, root, bevel=0.0)
    B("GrayPortal", (5.0, 9.0, 0.1), (cx, y0 + 4.5, z - 0.45), M("grayportal", "#eef3ff", 0.5, emit="#c8d8ff", es=2.6), root, bevel=0.0)
    B("GrayBack", (5.6, 9.6, 0.4), (cx, y0 + 4.8, z - 0.75), st2, root, bevel=0.05)


def leaf_gold(root, half):
    """Gold Door leaf (5 x 9 x 0.4), hinge at the origin on the left edge, leaf towards +x. half: 'l' | 'r' | None.
    The two halves meet on a jagged line down the middle (the crack of line 51)."""
    g, g2 = GOLD(), M("gold_dark", "#b87a1c", 0.4, 0.6)
    W, H, D = 5.0, 9.0, 0.4
    zig = [(0.0, 2.6), (1.0, 2.2), (2.0, 2.8), (3.0, 2.3), (4.0, 2.9), (5.0, 2.4), (6.0, 2.7), (7.0, 2.2), (8.0, 2.8), (9.0, 2.5)]
    n = 18
    for i in range(n):  # horizontal strips, each split at the zigzag x
        y = (i + 0.5) * H / n
        k = min(int(y), 8)
        f = y - k
        xs = zig[k][1] * (1 - f) + zig[k + 1][1] * f
        if half in (None, "l"):
            B(f"GLeafL{i}", (xs, H / n + 0.002, D), (xs / 2, y, 0), g, root, bevel=0.012)
        if half in (None, "r"):
            B(f"GLeafR{i}", (W - xs, H / n + 0.002, D), (xs + (W - xs) / 2, y, 0), g, root, bevel=0.012)
    # raised panels + star + handle (split between the halves by where they sit)
    for nm, (px, py, w, h) in {"P1": (1.3, 6.6, 1.6, 2.8), "P2": (3.7, 6.6, 1.6, 2.8), "P3": (1.3, 2.4, 1.6, 2.8), "P4": (3.7, 2.4, 1.6, 2.8)}.items():
        side = "l" if px < 2.5 else "r"
        if half in (None, side):
            B(f"GLeaf{nm}", (w, h, 0.12), (px, py, D / 2 + 0.06), g2, root, bevel=0.05)
    if half in (None, "l"):
        star("GLeafStar", 0.7, 0.3, 0.12, T(1.25, 4.6, D / 2 + 0.1), GOLDGLOW(), root)
    if half in (None, "r"):
        sphere("GLeafKnob", 0.28, T(4.3, 4.4, D / 2 + 0.25), GOLDGLOW(), root, segs=12)
        star("GLeafStar2", 0.7, 0.3, 0.12, T(3.75, 4.6, D / 2 + 0.1), GOLDGLOW(), root)


def leaf_gray(root):
    """Gray Door leaf (5 x 9 x 0.45), hinge at the origin on the RIGHT edge, leaf towards -x. Plain stone, iron ring."""
    st, st2 = M("stone_gray", "#6a6f78", 0.9), M("stone_gray_d", "#555a63", 0.9)
    for i in range(6):
        B(f"SLeaf{i}", (5.0, 1.5, 0.45), (-2.5, 0.75 + i * 1.5, 0), st if i % 2 else st2, root, bevel=0.04)
    C("SLeafCircle", 1.1, 0.12, (-2.5, 5.6, 0.28), M("stone_key", "#7c818b", 0.85), root, segs=28).rotation_euler = (math.radians(90), 0, 0)
    torus("SLeafRing", 0.45, 0.09, T(-0.9, 4.2, 0.4), M("iron", "#3a3f4a", 0.5, 0.6), root, rot=(90, 0, 0), segs=(20, 6))


# ------------------------------------------------------------------ town square
def square(name="square"):
    r6.reset()
    root = empty("ggd_square")
    pav, pav2 = bp.M("paving", "#e0d2b8", 0.85), bp.M("paving2", "#c9b898", 0.85)
    B("Plaza", (96, 0.2, 96), (0, -0.1, 0), pav, root, bevel=0.0)
    for i in range(-5, 6):
        B(f"PaveBandX{i}", (96, 0.02, 0.45), (0, 0.005, i * 8.0 + 2), pav2, root, bevel=0.0)
        B(f"PaveBandZ{i}", (0.45, 0.02, 96), (i * 8.0, 0.007, 0), pav2, root, bevel=0.0)
    B("Far", (500, 0.2, 500), (0, -0.25, 0), bp.M("asphalt", "#4a4d57", 0.9), root, bevel=0.0)
    # stage
    wood = bp.M("stagewood", "#a8743e", 0.75)
    B("Stage", (30, 0.6, 10), (0, 0.3, -12), wood, root, bevel=0.05)
    B("StageSkirt", (30.2, 0.5, 0.3), (0, 0.25, -6.9), M("stage_red", "#b8323a", 0.8), root, bevel=0.0)
    for i in range(-7, 8):
        B(f"StageBoard{i}", (0.05, 0.02, 10), (i * 2.0, 0.605, -12), M("board", "#8a5a32", 0.8), root, bevel=0.0)
    B("StageStep", (12, 0.3, 1.4), (0, 0.15, -6.3), wood, root, bevel=0.04)
    gold_frame(root, -6.0, -12.0)
    gray_frame(root, 6.0, -12.0)
    # bunting between the lamps over the crowd (pennants), lamps, trees
    lamp_pts = ((-14, -2), (14, -2), (-16, 12), (16, 12))
    for k, (lx, lz) in enumerate(lamp_pts):
        bp.lamp(root, f"Lamp{k}", lx, lz)
    cols = ["#e05a5a", "#ffd34d", "#3f8fd8", "#5fbf6a", "#ffffff", "#9b6ad6"]
    for k, ((x0, z0), (x1, z1)) in enumerate((((-16, 12), (16, 12)),)):
        n = 20
        for i in range(n):
            u = (i + 0.5) / n
            x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u
            y = 10.8 - math.sin(u * math.pi) * 0.6
            r6.tri(f"Flag{k}_{i}", 0.8, 1.0, 0.04, T(x, y, z), M("flag_" + cols[i % 6].lstrip("#"), cols[i % 6], 0.7), root)
        B(f"FlagCord{k}", (abs(x1 - x0), 0.06, 0.06), ((x0 + x1) / 2, 10.8, z0), M("cord", "#f4efe6", 0.6), root, bevel=0.0)
    for k, (tx, tz) in enumerate(((-24, -14), (24, -14), (-30, 6), (30, 6), (-28, 24), (28, 24))):
        B(f"Planter{k}", (3.4, 1.0, 3.4), (tx, 0.5, tz), bp.M("planter", "#b5a892", 0.7), root, bevel=0.15)
        bp.tree(root, f"Tree{k}", tx, tz, h=8 + (k % 3), r=2.5, col=["#5fae4a", "#4f9e3e", "#6dbb52"][k % 3])
    # buildings: back row behind the stage, two side rows, a front row (reverse angles)
    pal = [("#e8a86a", "#fff2dc"), ("#7fb6e0", "#f2f6fa"), ("#e57f7f", "#fff0e6"), ("#9fd08a", "#f4faee"), ("#c9a3e0", "#f8f0fc"),
           ("#f2d36b", "#fffaf0"), ("#86d0c8", "#f0fbfa"), ("#f0a0c0", "#fff2f8")]
    awn = [("#e05a5a", "#ffffff"), ("#3f8fd8", "#ffffff"), ("#5fbf6a", "#ffffff"), ("#f2b33d", "#ffffff")]
    _B = bp.B
    bp.B = lambda *a_, **k_: _B(*a_, **dict(k_, bevel=0.0))  # far buildings: no bevels (keeps the glb small)
    xs = [-46, -30, -16, 0, 16, 30, 46]
    for i in range(len(xs) - 1):
        c, t = pal[i % len(pal)]
        bp.building(root, f"BkBld{i}", xs[i] + 0.2, xs[i + 1] - 0.2, -38, 10, 15 + (i * 5) % 9, c, t, seed=i, face=1, awning=awn[i % 4])
    for sx in (-1, 1):
        zs = [-34, -14, 6, 30]
        for i in range(len(zs) - 1):
            c, t = pal[(i * 3 + (sx > 0)) % len(pal)]
            bp.building(root, f"SdBld{sx}_{i}", zs[i] + 0.2, zs[i + 1] - 0.2, sx * 42, 10, 14 + (i * 7 + (sx > 0) * 3) % 10, c, t,
                        seed=20 + i + (sx > 0) * 10, face=-sx, awning=awn[(i + (sx > 0)) % 4], axis="x")
    xs = [-46, -28, -10, 10, 28, 46]
    for i in range(len(xs) - 1):
        c, t = pal[(i + 5) % len(pal)]
        bp.building(root, f"FrBld{i}", xs[i] + 0.2, xs[i + 1] - 0.2, 42, 10, 14 + (i * 4) % 8, c, t, seed=40 + i, face=-1, awning=awn[(i + 2) % 4])
    bp.B = _B
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the Gold Door vision (mansion, race car, cheering school)
def vision(name="vision"):
    r6.reset()
    root = empty("ggd_vision")
    B("Floor", (160, 0.2, 160), (0, -0.1, -20), M("visionfloor", "#f6e3b0", 0.4, 0.3, emit="#ffd98a", es=0.25), root, bevel=0.0)
    for i in range(-8, 9):
        B(f"Ray{i}", (0.4, 0.02, 160), (i * 6.0, 0.01, -20), M("visionray", "#ffeec4", 0.4, emit="#ffe2a0", es=0.6), root, bevel=0.0)
    # mansion (back): white body, gold roof, columns, big windows, steps
    wh = M("mansion", "#fbf6ea", 0.5)
    B("Mansion", (40, 16, 12), (0, 8, -42), wh, root, bevel=0.15)
    B("MansionWingL", (14, 11, 10), (-26, 5.5, -40), wh, root, bevel=0.15)
    B("MansionWingR", (14, 11, 10), (26, 5.5, -40), wh, root, bevel=0.15)
    for sx in (-1, 0, 1):
        B(f"MRoof{sx}", (40 if sx == 0 else 15, 1.0, 13 if sx == 0 else 11), (sx * 26, 16.5 if sx == 0 else 11.5, -42 if sx == 0 else -40), GOLD(), root, bevel=0.2)
    r6.tri("MGable", 18, 5, 1.0, T(0, 21.5, -35.6), GOLD(), root, rot=(0, 180, 0))
    for i in range(6):
        C(f"MCol{i}", 0.7, 13, (-10 + i * 4, 7.0, -35.4), wh, root, segs=16)
    for i in range(4):
        B(f"MStep{i}", (24, 0.4, 1.2), (0, 0.2 + i * 0.4, -33 - i * 1.0), wh, root, bevel=0.05)
    bp.window_grid(root, "MW", -19, 19, 3.0, 15, -35.9, 8, 2, "#f0c04a", lit_frac=0.9, seed=2)
    # red race car (front right)
    red, blk, chrome = M("carred", "#e2262e", 0.25, 0.3), M("tyre", "#1b1c22", 0.8), M("chrome", "#e8ecf2", 0.2, 1.0)
    car = empty("Car")   # built at the origin, then moved (children are parented keep-transform)
    B("CarBody", (4.2, 1.1, 8.5), (0, 1.15, 0), red, car, bevel=0.35)
    B("CarNose", (3.0, 0.7, 2.6), (0, 0.95, 5.2), red, car, bevel=0.3)
    B("CarCockpit", (2.2, 0.9, 2.6), (0, 2.0, -0.6), M("glass", "#2a3a5a", 0.1, 0.4), car, bevel=0.3)
    B("CarWing", (4.8, 0.25, 1.4), (0, 2.6, -4.2), red, car, bevel=0.06)
    for sx in (-1, 1):
        B(f"CarWingPost{sx}", (0.25, 1.0, 0.4), (sx * 1.6, 2.0, -4.2), blk, car, bevel=0.04)
        B(f"CarStripe{sx}", (0.5, 0.05, 8.6), (sx * 0.7, 1.72, 0.2), M("stripe_w", "#ffffff", 0.4), car, bevel=0.0)
        for dz in (-2.8, 3.0):
            c = C(f"CarTyre{sx}{dz}", 1.0, 0.9, (sx * 2.35, 1.0, dz), blk, car, segs=20, bevel=0.15)
            c.rotation_euler = (0, math.radians(90), 0)
            c2 = C(f"CarRim{sx}{dz}", 0.5, 0.95, (sx * 2.38, 1.0, dz), chrome, car, segs=16, bevel=0.05)
            c2.rotation_euler = (0, math.radians(90), 0)
    car.location = T(7.5, 0, -8)
    car.rotation_euler = (0, 0, math.radians(-30))
    car.parent = root
    # school bleachers (left) for the cheering crowd: three rows, tops at y 1, 2, 3, x -22..-8, z -14..-8
    blu = M("bleacher", "#3f6fd8", 0.6)
    for i in range(3):
        B(f"Bleach{i}", (16, 1.0 + i, 2.0), (-15, (1.0 + i) / 2, -9 - i * 2.0), blu, root, bevel=0.06)
    for k in range(5):  # school pennants on poles
        x = -22 + k * 3.5
        C(f"PennPole{k}", 0.12, 7, (x, 3.5 + 3, -15.5), M("iron", "#3a3f4a", 0.5, 0.6), root, segs=8)
        r6.tri(f"Penn{k}", 1.4, 1.8, 0.05, T(x + 0.7, 9.4, -15.5), M("flag_" + ["e05a5a", "ffd34d"][k % 2], ["#e05a5a", "#ffd34d"][k % 2], 0.7), root, rot=(0, 90, 0))
    # gold confetti stars hanging in the air, a giant trophy, coins
    for i in range(24):
        rnd = random.Random(i)
        star(f"VStar{i}", 0.5, 0.22, 0.12, T(rnd.uniform(-30, 30), rnd.uniform(6, 22), rnd.uniform(-34, -4)), GOLDGLOW(), root,
             rot=(90, 0, rnd.uniform(0, 70)))
    C("TrophyBase", 1.6, 1.4, (-4, 0.7, -16), M("marble", "#f3ead8", 0.4), root, segs=20)
    C("TrophyCup", 2.4, 3.6, (-4, 4.2, -16), GOLD(), root, segs=24, r2=1.0)
    C("TrophyStem", 0.5, 1.4, (-4, 1.9, -16), GOLD(), root, segs=12)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ Blokko's bedroom (night)
def room(name="room"):
    bp.OUT = OUT
    bp.room(name, "#8fb3bd", "#6f939c", "#b8875a", "#d23a2e", "#d23a2e", seed=11)


# ------------------------------------------------------------------ sky city
def tower(root, n, x, z, h, r, col, seed, dome=True):
    """Pastel round tower: column, gold rings, little gold windows, cloud collar + dome (or a cloud crown)."""
    rnd = random.Random(seed)
    body = M("tw_" + col.lstrip("#"), col, 0.7)
    C(f"Tw{n}", r, h, (x, h / 2, z), body, root, segs=16, bevel=0.0)
    gold = GOLD()
    for k in range(int(h // 7)):
        torus(f"Tw{n}Ring{k}", r + 0.05, 0.18, T(x, 6 + k * 7, z), gold, root, segs=(20, 4))
    lit = M("skywin", "#fff2c8", 0.4, emit="#ffd98a", es=1.0)
    for k in range(max(1, int(h // 6))):
        for j in range(3):
            a = math.radians(rnd.uniform(0, 360)) if j else math.atan2(-x, -z + 40)  # one window faces the street
            y = 3.5 + k * 6 + rnd.uniform(-0.6, 0.6)
            if y > h - 1.5:
                continue
            wx, wz = x + math.sin(a) * (r + 0.02), z + math.cos(a) * (r + 0.02)
            B(f"Tw{n}Win{k}{j}", (1.0, 1.6, 0.2), (wx, y, wz), lit, root, bevel=0.0, rot=(0, 0, math.degrees(a)))
    cm = CLOUD()
    for j in range(7):  # cloud collar at the base
        a = 2 * math.pi * j / 7 + rnd.uniform(0, 0.5)
        puff(f"Tw{n}Base{j}", r * 0.55 + 0.8, (x + math.sin(a) * r, 0.6, z + math.cos(a) * r), cm, root)
    if dome:
        sphere(f"Tw{n}Dome", r, T(x, h, z), M("dome_" + col.lstrip("#"), col, 0.45), root, scale=(1, 1, 0.8), segs=20)
        C(f"Tw{n}Spire", 0.18, 2.6, (x, h + r * 0.8 + 1.2, z), gold, root, segs=8)
        sphere(f"Tw{n}Tip", 0.4, T(x, h + r * 0.8 + 2.6, z), GOLDGLOW(), root, segs=10)
    else:
        for j in range(5):
            a = 2 * math.pi * j / 5
            puff(f"Tw{n}Top{j}", r * 0.6, (x + math.sin(a) * r * 0.5, h + 0.4, z + math.cos(a) * r * 0.5), CLOUD_P() if seed % 2 else CLOUD_L(), root)


def cloud_sea(root, rad=260, y=-9.0, n=110, seed=1, hole=None):
    rnd = random.Random(seed)
    B("SeaBase", (rad * 2.2, 0.4, rad * 2.2), (0, y - 1.5, 0), M("seabase", "#fbf4f6", 0.95, emit="#fff0f4", es=0.2), root, bevel=0.0)
    mats = [CLOUD(), CLOUD_P(), CLOUD_L()]
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = math.sqrt(rnd.uniform(0.02, 1.0)) * rad
        px, pz = math.sin(a) * d, math.cos(a) * d
        if hole and abs(px - hole[0]) < hole[2] and abs(pz - hole[1]) < hole[2]:
            continue
        puff(f"Sea{i}", rnd.uniform(7, 16), (px, y + rnd.uniform(-1, 1.5), pz), mats[i % 3], root, flat=0.45, segs=8)


def street_edge(root, nm, x0, z0, x1, z1, step=2.6, seed=0):
    rnd = random.Random(seed)
    L = math.hypot(x1 - x0, z1 - z0)
    n = max(2, int(L / step))
    mats = [CLOUD(), CLOUD(), CLOUD_P()]
    for i in range(n + 1):
        u = i / n
        puff(f"{nm}{i}", rnd.uniform(1.2, 1.8), (x0 + (x1 - x0) * u, 0.2, z0 + (z1 - z0) * u), mats[i % 3], root, flat=0.55)


def floating_island(root, n, x, y, z, s, col, seed):
    rnd = random.Random(seed)
    for j in range(6):
        puff(f"Isl{n}_{j}", s * rnd.uniform(0.5, 0.9), (x + rnd.uniform(-s, s), y + rnd.uniform(-0.3, 0.3) * s, z + rnd.uniform(-s, s) * 0.6),
             [CLOUD(), CLOUD_P(), CLOUD_L()][j % 3], root, flat=0.5)
    C(f"Isl{n}Tw", s * 0.22, s * 1.6, (x, y + s * 0.8, z), M("tw_" + col.lstrip("#"), col, 0.7), root, segs=14, bevel=0.1)
    sphere(f"Isl{n}Dome", s * 0.22, T(x, y + s * 1.6, z), GOLD(), root, scale=(1, 1, 0.9), segs=12)


def sky_city(name="sky_city"):
    r6.reset()
    root = empty("ggd_sky_city")
    floor = M("cloudfloor", "#f8eef6", 0.95, emit="#fff0f6", es=0.05)
    goldtile = M("cloudgold", "#f5cf6a", 0.45, 0.4, emit="#ffc84a", es=0.4)
    # streets: main (z +40..-70, x -7..7), plaza disc, cross street (x -60..60 at z -28)
    B("MainStreet", (14, 0.6, 110), (0, -0.3, -15), floor, root, bevel=0.2)
    C("Plaza", 15, 0.6, (0, -0.3, 0), floor, root, segs=48, bevel=0.2)
    B("CrossStreet", (120, 0.6, 12), (0, -0.3, -28), floor, root, bevel=0.2)
    band = M("cloudband", "#efe0f4", 0.95, emit="#f4e8f8", es=0.04)
    for i in range(-22, 14):  # soft lilac bands across the street (the cloud 'paving')
        if abs(i * 3.0 + 1.5) < 15.5 or -34 < i * 3.0 + 1.5 < -22:
            continue
        B(f"Band{i}", (13.6, 0.03, 0.9), (0, 0.006, i * 3.0 + 1.5), band, root, bevel=0.0)
    for i in range(-16, 12):  # pale gold tiles down the middle of the main street
        if abs(i * 4.0) < 15:
            continue
        B(f"GoldTile{i}", (1.4, 0.06, 2.4), (0, 0.01, i * 4.0 + 2), goldtile, root, bevel=0.05)
    torus("PlazaRing", 11.5, 0.22, T(0, 0.02, 0), goldtile, root, segs=(64, 6), rot=(0, 0, 0))
    star("PlazaStar", 3.0, 1.3, 0.08, T(0, 0.04, 0), goldtile, root, rot=(0, 0, 0))
    # edges (cloud puff kerbs)
    street_edge(root, "EdgeL", -7.3, 40, -7.3, 14, seed=1)
    street_edge(root, "EdgeR", 7.3, 40, 7.3, 14, seed=2)
    street_edge(root, "EdgeL2", -7.3, -14, -7.3, -22, seed=3)
    street_edge(root, "EdgeR2", 7.3, -14, 7.3, -22, seed=4)
    street_edge(root, "EdgeL3", -7.3, -34, -7.3, -70, seed=5)
    street_edge(root, "EdgeR3", 7.3, -34, 7.3, -70, seed=6)
    for sz, sd in ((-22.3, 7), (-33.7, 8)):
        street_edge(root, f"EdgeXa{sd}", -60, sz, -7.3, sz, seed=sd)
        street_edge(root, f"EdgeXb{sd}", 7.3, sz, 60, sz, seed=sd + 10)
    for j in range(16):  # plaza rim puffs (leaving the street mouths open)
        a = 2 * math.pi * (j + 0.5) / 16
        if abs(math.sin(a)) < 0.45:
            continue
        puff(f"PlazaRim{j}", 1.6, (math.sin(a) * 15.2, 0.2, math.cos(a) * 15.2), CLOUD(), root, flat=0.55)
    # buildings along the street + the cross street, all pastel, big and small
    spots = [(-14, 30, 22, 4.0), (14, 26, 28, 4.5), (-20, 12, 34, 5.0), (21, 8, 18, 3.6), (-13, -12, 14, 3.0), (13, -14, 40, 5.5),
             (-16, -42, 30, 4.5), (15, -46, 22, 4.0), (-34, -40, 46, 6.0), (34, -38, 36, 5.0), (-40, -16, 26, 4.5), (42, -18, 50, 6.5),
             (0, -78, 60, 8.0), (-26, 44, 18, 3.6), (28, 46, 30, 4.5), (-52, -52, 34, 5.0), (52, -56, 28, 4.5)]
    for i, (x, z, h, r) in enumerate(spots):
        tower(root, i, x, z, h, r, PASTEL[i % len(PASTEL)], seed=i, dome=(i % 3 != 2))
        # a cloud footing under every tower that sits off the streets
        for j in range(3):
            puff(f"Foot{i}_{j}", r + 2.5, (x + (j - 1) * r * 0.8, -1.4, z + (j % 2) * 1.5), [CLOUD(), CLOUD_P(), CLOUD_L()][(i + j) % 3], root, flat=0.4)
    # golden arches over the main street
    for k, z in enumerate((24, -50)):
        torus(f"Arch{k}", 8.6, 0.55, T(0, 0, z), GOLD(), root, rot=(90, 0, 0), segs=(48, 8))
        for sx in (-1, 1):
            puff(f"ArchFoot{k}{sx}", 1.8, (sx * 8.6, 0.6, z), CLOUD(), root, flat=0.7)
    # little cloud lamps (glowing orbs on gold posts) along the street
    for k, z in enumerate((34, 18, -18, -40, -58)):
        for sx in (-1, 1):
            C(f"OrbPost{k}{sx}", 0.14, 5.0, (sx * 8.6, 2.5, z), GOLD(), root, segs=8)
            sphere(f"Orb{k}{sx}", 0.55, T(sx * 8.6, 5.4, z), M("orb", "#fff6dc", 0.3, emit="#ffe2a0", es=2.0), root, segs=12)
    # floating islands with tiny towers, near and far, at different heights
    rnd = random.Random(9)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(70, 170)
        floating_island(root, i, math.sin(a) * d, rnd.uniform(-4, 30), math.cos(a) * d - 20, rnd.uniform(5, 10), PASTEL[i % 8], seed=40 + i)
    cloud_sea(root, hole=None)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ Mia's cloud house
def cloud_house(name="cloud_house"):
    r6.reset()
    root = empty("ggd_cloud_house")
    floor = M("cloudfloor", "#f8eef6", 0.95, emit="#fff0f6", es=0.05)
    B("Lot", (40, 0.6, 30), (0, -0.3, -2), floor, root, bevel=0.2)
    B("Lane", (90, 0.6, 10), (0, -0.3, 7), floor, root, bevel=0.2)
    # house: walls round the doorway (x -1.5..1.5, y 0..5) in the front wall at z -6; a lit room behind it
    wall = M("house_mint", "#c9eee0", 0.75)
    trim = M("house_trim", "#fff6dc", 0.6)
    B("WallL", (5.5, 9.0, 0.8), (-4.25, 4.5, -6.4), wall, root, bevel=0.15)
    B("WallR", (5.5, 9.0, 0.8), (4.25, 4.5, -6.4), wall, root, bevel=0.15)
    B("WallTop", (3.0, 4.0, 0.8), (0, 7.0, -6.4), wall, root, bevel=0.1)
    for sx in (-1, 1):  # the body leaves a little hall behind the doorway (x -1.6..1.6, y 0..5, z -6..-10)
        B(f"HouseBody{sx}", (5.4, 9.0, 8.6), (sx * 4.3, 4.5, -11.1), wall, root, bevel=0.3)
    B("HouseBodyTop", (3.4, 4.0, 8.6), (0, 7.0, -11.1), wall, root, bevel=0.1)
    B("HouseBodyBack", (3.4, 5.2, 5.0), (0, 2.6, -12.9), wall, root, bevel=0.1)
    B("Inside", (3.2, 5.0, 0.1), (0, 2.5, -10.35), M("inside", "#ffe8c8", 0.8, emit="#ffd8a0", es=0.7), root, bevel=0.0)
    B("InsideRug", (2.6, 0.04, 3.4), (0, 0.02, -8.3), M("rug_in", "#f7c6d9", 0.9), root, bevel=0.0)
    for sx in (-1, 1):
        B(f"DoorTrim{sx}", (0.4, 5.4, 0.3), (sx * 1.7, 2.7, -5.92), trim, root, bevel=0.06)
    torus("DoorArch", 1.7, 0.2, T(0, 6.75, -5.92), trim, root, rot=(90, 0, 0), segs=(28, 6))
    B("DoorArchFill", (3.0, 1.6, 0.75), (0, 5.9, -6.38), wall, root, bevel=0.05)
    B("Step", (4.4, 0.3, 1.6), (0, 0.15, -5.2), trim, root, bevel=0.06)
    # round windows either side, lit warm
    for sx in (-1, 1):
        c = C(f"Win{sx}", 1.2, 0.3, (sx * 4.3, 5.0, -5.95), M("skywin", "#fff2c8", 0.4, emit="#ffd98a", es=1.0), root, segs=24)
        c.rotation_euler = (math.radians(90), 0, 0)
        torus(f"WinRim{sx}", 1.25, 0.15, T(sx * 4.3, 5.0, -5.85), trim, root, rot=(90, 0, 0), segs=(24, 6))
    # puffy cloud roof
    rnd = random.Random(3)
    for j in range(9):
        puff(f"Roof{j}", rnd.uniform(2.6, 3.6), (-6 + j * 1.5, 9.4 + rnd.uniform(0, 1.2), -9.0 + rnd.uniform(-2.5, 2.5)),
             [CLOUD(), CLOUD_P(), CLOUD_L()][j % 3], root, flat=0.7)
    puff("RoofTop", 3.4, (0, 11.4, -9.5), CLOUD(), root, flat=0.8)
    # cloud fence, flower puffs, a little gold mailbox post
    for i in range(12):
        for sx in (-1, 1):
            x = sx * (3.2 + i * 1.3)
            if abs(x) > 17:
                continue
            puff(f"Hedge{sx}{i}", 0.9, (x, 0.5, -3.2), CLOUD() if i % 3 else CLOUD_P(), root, flat=0.8)
    C("MailPost", 0.12, 3.0, (4.4, 1.5, -2.8), GOLD(), root, segs=8)
    B("Mailbox", (0.8, 0.8, 1.4), (4.4, 3.2, -2.8), M("mailbox", "#f7c6d9", 0.5), root, bevel=0.25)
    # backdrop: towers + islands, the cloud sea
    for i, (x, z, h, r) in enumerate([(-22, -26, 30, 4.5), (20, -30, 40, 5.5), (-38, -10, 22, 4.0), (40, -8, 26, 4.0), (0, -48, 54, 7.0)]):
        tower(root, i, x, z, h, r, PASTEL[(i + 3) % 8], seed=60 + i, dome=(i != 2))
        for j in range(3):
            puff(f"Foot{i}_{j}", r + 2.5, (x + (j - 1) * r * 0.8, -1.4, z), [CLOUD(), CLOUD_P(), CLOUD_L()][(i + j) % 3], root, flat=0.4)
    for i in range(8):
        a = random.Random(70 + i).uniform(-1.4, 1.4)
        d = 80 + i * 12
        floating_island(root, i, math.sin(a) * d, 4 + (i % 4) * 6, -math.cos(a) * d, 6 + (i % 3), PASTEL[i % 8], seed=80 + i)
    street_edge(root, "LaneEdge", -44, 12.4, 44, 12.4, seed=31)
    cloud_sea(root, rad=220, n=110, seed=4)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ props (origin as noted)
def props(only=None):
    def gold_l(root):
        leaf_gold(root, "l")

    def gold_r(root):
        leaf_gold(root, "r")

    def gray_leaf(root):
        leaf_gray(root)

    def cloud_door(root):
        """Round-topped cloud-house door, 3 x 5 x 0.3, hinge at the origin on the left edge, leaf towards +x."""
        d = M("door_lilac", "#d6c2f2", 0.6)
        B("CDoor", (3.0, 3.6, 0.3), (1.5, 1.8, 0), d, root, bevel=0.06)
        c = C("CDoorTop", 1.48, 0.3, (1.5, 3.6, 0), d, root, segs=24, bevel=0.06)
        c.rotation_euler = (math.radians(90), 0, 0)
        for i in range(3):
            B(f"CDoorPlank{i}", (0.06, 3.4, 0.05), (0.75 + i * 0.75, 1.9, 0.17), M("door_lilac_d", "#b8a2dc", 0.6), root, bevel=0.0)
        sphere("CDoorKnob", 0.2, T(2.55, 2.4, 0.3), GOLD(), root, segs=10)
        star("CDoorStar", 0.35, 0.15, 0.08, T(1.5, 4.1, 0.2), GOLDGLOW(), root)

    def crack(root):
        """Jagged dark crack lying flat on the street (centre at the origin, about 12 long along x), glowing blue-white
        from below; shards of street tipped up along it. Slide it up from y -0.5 to y 0 to 'open' it."""
        dark = M("crackdark", "#2a3050", 0.9)
        glow = M("crackglow", "#dfe8ff", 0.5, emit="#9fc0ff", es=2.4)
        rnd = random.Random(2)
        x, z = -6.0, 0.0
        for i in range(10):
            nx, nz = x + 1.25, rnd.uniform(-0.9, 0.9)
            L = math.hypot(nx - x, nz - z)
            a = math.degrees(math.atan2(nz - z, nx - x))
            B(f"CrackD{i}", (L + 0.35, 0.5, 0.7 - abs(i - 5) * 0.05), ((x + nx) / 2, 0.0, (z + nz) / 2), dark, root, bevel=0.0, rot=(0, 0, -a))
            B(f"CrackG{i}", (L + 0.3, 0.52, 0.26), ((x + nx) / 2, 0.0, (z + nz) / 2), glow, root, bevel=0.0, rot=(0, 0, -a))
            if i % 3 == 1:
                B(f"Shard{i}", (1.2, 0.35, 0.8), ((x + nx) / 2, 0.25, (z + nz) / 2 + 0.6), M("cloudfloor", "#fffaf6", 0.95, emit="#fff6ee", es=0.16), root,
                  bevel=0.1, rot=(20, 0, rnd.uniform(-30, 30)))
            x, z = nx, nz

    def cloud_chunk(root):
        f = M("cloudfloor", "#fffaf6", 0.95, emit="#fff6ee", es=0.16)
        B("ChunkTop", (4.0, 0.6, 3.0), (0, 0, 0), f, root, bevel=0.2)
        for j in range(4):
            puff(f"ChunkPuff{j}", 1.3, ((j - 1.5) * 1.0, -0.6, (j % 2 - 0.5) * 1.0), CLOUD(), root, flat=0.7)

    def cloud_rush(root):
        """A column of puffs from y -80 to +80 round the origin, clear of a 9-stud radius in the middle (the fallers)."""
        rnd = random.Random(12)
        mats = [CLOUD(), CLOUD_P(), CLOUD_L()]
        i = 0
        while i < 80:
            a = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(14, 46)
            y = rnd.uniform(-80, 80)
            puff(f"Rush{i}", rnd.uniform(3, 7), (math.sin(a) * d, y, math.cos(a) * d), mats[i % 3], root, flat=0.6)
            i += 1

    def rain_rush(root):
        rnd = random.Random(13)
        m = M("rain", "#dfeaff", 0.2, emit="#c8d8ff", es=1.6)
        for i in range(160):
            a = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(3.5, 22)
            B(f"Drop{i}", (0.09, rnd.uniform(2.0, 3.6), 0.09), (math.sin(a) * d, rnd.uniform(-40, 40), math.cos(a) * d), m, root, bevel=0.0)

    def puff1(root):
        puff("Puff", 1.0, (0, 0, 0), CLOUD(), root, flat=0.75, segs=12)

    def cloud_tower(root):
        """Mia's cloud tower: stacked puffs on the ground, origin at the base, about 6 tall."""
        mats = [CLOUD(), CLOUD_P(), CLOUD_L()]
        for j, (r, y, dx) in enumerate(((1.8, 0.6, 0), (1.6, 1.8, 0.3), (1.5, 2.9, -0.2), (1.3, 4.0, 0.2), (1.1, 5.0, 0.0))):
            puff(f"TPuff{j}", r, (dx, y, 0), mats[j % 3], root, flat=0.75, segs=12)
        star("TStar", 0.45, 0.2, 0.1, T(0, 5.9, 0), GOLDGLOW(), root)

    def bathtub(root):
        """Bubble bath (the 'not even in the bath' gag): white tub 6 x 2.2 x 3, foot at the origin, a heap of bubbles
        that hides whoever sits in it up to the chest."""
        tub = M("tub", "#f7f8fa", 0.3)
        B("Tub", (6.0, 2.0, 3.0), (0, 1.0, 0), tub, root, bevel=0.6)
        for sx in (-1, 1):
            for sz in (-1, 1):
                sphere(f"TubFoot{sx}{sz}", 0.3, T(sx * 2.4, 0.2, sz * 1.1), GOLD(), root, segs=8)
        bub = M("bubbles", "#ffffff", 0.4, emit="#f4f8ff", es=0.15)
        rnd = random.Random(21)
        for i in range(26):
            r = rnd.uniform(0.35, 0.7)
            sphere(f"Bubble{i}", r, T(rnd.uniform(-2.5, 2.5), 2.0 + rnd.uniform(0, 0.7), rnd.uniform(-1.1, 1.1)), bub, root, segs=10)
        for i in range(8):
            sphere(f"BubbleFloat{i}", rnd.uniform(0.12, 0.25), T(rnd.uniform(-3, 3), rnd.uniform(3.5, 6.5), rnd.uniform(-1, 1)),
                   M("bubble_glass", "#e8f4ff", 0.1, 0.2, emit="#e0f0ff", es=0.3), root, segs=10)
        C("Faucet", 0.15, 1.2, (-2.7, 2.6, 0), M("chrome", "#e8ecf2", 0.2, 1.0), root, segs=10)

    items = {"bathtub": bathtub, "gold_l": gold_l, "gold_r": gold_r, "gray_leaf": gray_leaf, "cloud_door": cloud_door, "crack": crack, "cloud_chunk": cloud_chunk,
             "cloud_rush": cloud_rush, "rain_rush": rain_rush, "puff": puff1, "cloud_tower": cloud_tower}
    for nm, fn in items.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = lambda k: not only or k in only  # noqa: E731
    if want("props"):
        props()
    for k, fn in (("square", square), ("vision", vision), ("room", room), ("sky_city", sky_city), ("cloud_house", cloud_house)):
        if want(k):
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:20s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
